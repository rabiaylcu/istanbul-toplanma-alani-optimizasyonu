"""
Mahalle bloklarının toplanma alanlarına atanması için algoritmalar.

Gösterim: atama[b] = k  ->  b bloğu, aday listesinin k. alanına atanır.
           k == K       ->  "karşılanamayan talep" (ilçe dışına sevk, ceza maliyeti)

Amaç (en küçükle):
    Σ_b n_b · E[d_b,k]                                  (beklenen yürüme, kişi·km)
  + U · Σ_{k=K} n_b                                    (ilçe dışına sevk cezası)
  + Σ_j KAPPA · BPR_A · yük_j · (yük_j / C_j)^BPR_B     (kalabalık etkisi, doğrusal değil ama DIŞBÜKEY)
  + ASIM · Σ_j max(0, yük_j − C_j)                     (kapasite aşımı cezası)

Kalabalık terimi BPR (Bureau of Public Roads) fonksiyonundan uyarlanmıştır. Bu terim
olmadan problem bir Genelleştirilmiş Atama Problemidir; kesin çözümü bir ALT SINIR verir.
Kalabalık terimi ayrışabilir ve dışbükey olduğundan teğet kesmelerle (dış yaklaşım)
MILP içinde alttan yaklaşıklanabilir; bu hem tam problem için çok daha sıkı bir alt
sınır hem de optimuma yakın bir çözüm verir (kesin_dis_yaklasim).

Tüm metasezgiseller (ve MILP ile başlatılan hibritler) isteğe bağlı bir duvar saati
bütçesiyle (`sure`, saniye) çalışır; böylece eşit süre bütçesiyle karşılaştırılabilirler.
Her yöntem (geçen süre, en iyi maliyet) çiftlerinden oluşan bir yakınsama geçmişi döndürür.
"""
import time

import numpy as np

K_ADAY = 40               # her blok için en yakın aday alan sayısı
KARSILANAMAYAN = 10.0     # karşılanamayan kişi başına ceza (km eşdeğeri)
ASIM = 50.0               # kapasite aşımı kişi başına ceza (km eşdeğeri)
KAPPA = 2.0               # tam dolu alanda kişi başı ek gecikme ölçeği (km eşdeğeri)
BPR_A, BPR_B = 0.15, 4    # BPR parametreleri


def kalabalik(yuk, kap):
    """Kalabalık maliyeti (kişi·km eşdeğeri); yuk ve kap aynı boyutta dizi ya da sayı."""
    return KAPPA * BPR_A * yuk * (yuk / kap) ** BPR_B


def kalabalik_turev(yuk, kap):
    return KAPPA * BPR_A * (BPR_B + 1) * (yuk / kap) ** BPR_B


class Problem:
    def __init__(self, veri, K=K_ADAY, U=KARSILANAMAYAN, kap_carpani=1.0):
        self.ed_tam = veri["ed"]
        self.d_tam = veri["d"]
        self.p_tam = veri["p"]
        self.n = veri["n"].astype(float)
        self.kap = veri["kap"].astype(float) * kap_carpani
        self.lam = float(veri["lam"])
        self.U = float(U)
        self.B, self.J = self.ed_tam.shape
        K = min(K, self.J)
        self.K = K
        self.aday = np.argsort(self.ed_tam, axis=1)[:, :K]                 # (B, K) alan indeksleri
        self.ed = np.take_along_axis(self.ed_tam, self.aday, axis=1)      # (B, K)
        # maliyet tablosu: son sütun karşılanamayan seçenek
        self.c = np.hstack([self.ed, np.full((self.B, 1), self.U)]) * self.n[:, None]
        # konum[b, j] = alan j'nin b bloğunun aday listesindeki sırası (yoksa -1); takas hamlesi için
        self.konum = np.full((self.B, self.J), -1, dtype=np.int32)
        self.konum[np.arange(self.B)[:, None], self.aday] = np.arange(K)[None, :]

    def alan(self, b, k):
        return -1 if k >= self.K else self.aday[b, k]

    # ---- değerlendirme ----
    def yukler(self, atama):
        alan = self.aday[np.arange(self.B), np.minimum(atama, self.K - 1)]
        mask = atama < self.K
        return np.bincount(alan[mask], weights=self.n[mask], minlength=self.J)

    def maliyet(self, atama):
        mesafe = self.c[np.arange(self.B), atama].sum()
        yuk = self.yukler(atama)
        asim = np.maximum(0, yuk - self.kap).sum()
        return mesafe + kalabalik(yuk, self.kap).sum() + ASIM * asim

    def dogrusal_maliyet(self, atama):
        """Kalabalık terimi olmadan (doğrusal modelin amaç fonksiyonu)."""
        yuk = self.yukler(atama)
        return self.c[np.arange(self.B), atama].sum() + ASIM * np.maximum(0, yuk - self.kap).sum()

    def detay(self, atama):
        yuk = self.yukler(atama)
        atanan = atama < self.K
        kk = np.minimum(atama, self.K - 1)
        ed_b = np.where(atanan, self.ed[np.arange(self.B), kk], np.nan)
        d_b = np.where(atanan, np.take_along_axis(self.d_tam, self.aday, 1)[np.arange(self.B), kk], np.nan)
        n = self.n
        return dict(
            maliyet=self.maliyet(atama),
            kalabalik=float(kalabalik(yuk, self.kap).sum()),
            ort_doluluk_kullanilan=float(np.mean((yuk / self.kap)[yuk > 0])) if (yuk > 0).any() else 0.0,
            kapasite_asimi=float(np.maximum(0, yuk - self.kap).sum()),
            asim_alan_sayisi=int((yuk > self.kap + 1e-9).sum()),
            karsilanamayan=float(n[~atanan].sum()),
            ort_beklenen_km=float(np.nansum(ed_b * n) / max(n[atanan].sum(), 1)),
            km1_icinde_oran=float(n[atanan & (d_b <= 1.0)].sum() / n.sum()),
        )

    def senaryo_dayaniklilik(self, atama, S=200, tohum=0):
        """Monte Carlo: her senaryoda yollar p olasılıkla kapanır (kapanan yolda mesafe λ ile çarpılır).
        Senaryo maliyeti = yürüme mesafesi + karşılanamayan talep cezası + kapasite aşımı cezası
        (kalabalık terimi hariç). CVaR10: en kötü %10 senaryonun ortalaması."""
        rng = np.random.default_rng(tohum)
        atanan = atama < self.K
        b = np.arange(self.B)[atanan]
        j = self.aday[b, atama[atanan]]
        d, p, n = self.d_tam[b, j], self.p_tam[b, j], self.n[b]
        sabit = self.U * self.n[~atanan].sum() + ASIM * np.maximum(0, self.yukler(atama) - self.kap).sum()
        sonuc = []
        for _ in range(S):
            kapali = rng.random(len(b)) < p
            sonuc.append(float((n * d * np.where(kapali, self.lam, 1.0)).sum() + sabit))
        sonuc = np.sort(sonuc)
        return dict(ortalama=float(sonuc.mean()), cvar10=float(sonuc[-max(1, S // 10):].mean()))


class Saat:
    """Duvar saati bütçesi ve (süre, en iyi maliyet) yakınsama kaydı. `ofset`: önceki aşamaların süresi."""

    def __init__(self, sure=None, ofset=0.0):
        self.t0 = time.perf_counter()
        self.sure = sure
        self.ofset = ofset
        self.gecmis = []

    def gecen(self):
        return time.perf_counter() - self.t0

    def bitti(self):
        return self.sure is not None and self.gecen() >= self.sure

    def kaydet(self, deger):
        self.gecmis.append((self.ofset + self.gecen(), float(deger)))


# ---------------------------------------------------------------- temel çizgiler
def naif_en_yakin(pr: Problem, **_):
    """Herkes en yakın (beklenen mesafe) alana gider; kapasite dikkate alınmaz."""
    t = time.perf_counter()
    atama = np.zeros(pr.B, dtype=int)
    return atama, time.perf_counter() - t, [(0.0, pr.maliyet(atama))]


def acgozlu(pr: Problem, sira=None, **_):
    """Kapasiteye duyarlı en yakın: bloklar sırayla, yeri olan en yakın alana."""
    t = time.perf_counter()
    kalan = pr.kap.copy()
    atama = np.full(pr.B, pr.K, dtype=int)
    for b in (range(pr.B) if sira is None else sira):
        uygun = np.nonzero(kalan[pr.aday[b]] >= pr.n[b])[0]
        if len(uygun):
            k = uygun[0]
            atama[b] = k
            kalan[pr.aday[b, k]] -= pr.n[b]
    return atama, time.perf_counter() - t, [(0.0, pr.maliyet(atama))]


# ---------------------------------------------------------------- GA için onarım + iyileştirme
def onar_iyilestir(pr: Problem, x, rng):
    """Chu ve Beasley (1997) tarzı: (1) kapasitesi aşılan alanlardan rastgele blokları, yeri olan en
    ucuz adaya ya da karşılanamayan seçeneğine taşı; (2) her bloğu, yeri olan daha ucuz bir seçeneğe kaydır."""
    yuk = pr.yukler(x)
    for j in np.nonzero(yuk > pr.kap + 1e-9)[0]:
        bloklar = [b for b in rng.permutation(np.nonzero((x < pr.K) & (pr.aday[np.arange(pr.B), np.minimum(x, pr.K - 1)] == j))[0])]
        while yuk[j] > pr.kap[j] + 1e-9 and bloklar:
            b = bloklar.pop()
            yuk[j] -= pr.n[b]
            uygun = np.nonzero(yuk[pr.aday[b]] + pr.n[b] <= pr.kap[pr.aday[b]])[0]
            if len(uygun):
                k = uygun[np.argmin(pr.c[b, uygun])]
                x[b] = k
                yuk[pr.aday[b, k]] += pr.n[b]
            else:
                x[b] = pr.K
    for b in rng.permutation(pr.B):
        mevcut = pr.c[b, x[b]]
        j0 = pr.alan(b, x[b])
        bos = yuk[pr.aday[b]] + pr.n[b] <= pr.kap[pr.aday[b]]
        aday_m = np.where(bos, pr.c[b, :pr.K], np.inf)
        k = int(np.argmin(aday_m))
        if aday_m[k] < mevcut - 1e-9 and pr.aday[b, k] != j0:
            if j0 >= 0:
                yuk[j0] -= pr.n[b]
            x[b] = k
            yuk[pr.aday[b, k]] += pr.n[b]
    return x


# ---------------------------------------------------------------- Genetik Algoritma
def genetik(pr: Problem, tohum=0, sure=None, pop=60, nesil=300, turnuva=3, mut=None, elit=2,
            baslangic=None, ofset=0.0, **_):
    """Onarım ve iyileştirme operatörlü GA. `sure` verilirse nesil sayısı yerine süre bütçesiyle durur.
    `baslangic` verilirse (ör. MILP çözümü) başlangıç nüfusu bu çözümün mutasyonlu kopyalarıdır."""
    rng = np.random.default_rng(tohum)
    s = Saat(sure, ofset)
    mut = mut if mut is not None else 1.0 / pr.B
    if baslangic is None:
        P = [onar_iyilestir(pr, acgozlu(pr, sira=rng.permutation(pr.B))[0], rng) for _ in range(pop)]
    else:
        P = [baslangic.copy()]
        while len(P) < pop:
            x = baslangic.copy()
            m = rng.random(pr.B) < 5.0 / pr.B
            x[m] = rng.integers(0, pr.K + 1, m.sum())
            P.append(onar_iyilestir(pr, x, rng))
    P = np.array(P)
    fit = np.array([pr.maliyet(x) for x in P])
    s.kaydet(fit.min())
    g = 0
    while (g < nesil if sure is None else not s.bitti()):
        g += 1
        sira = np.argsort(fit)
        yeni = [P[i].copy() for i in sira[:elit]]
        while len(yeni) < pop:
            ebeveyn = []
            for _ in range(2):
                adaylar = rng.integers(0, pop, turnuva)
                ebeveyn.append(P[adaylar[np.argmin(fit[adaylar])]])
            maske = rng.random(pr.B) < 0.5                         # tek tip çaprazlama
            cocuk = np.where(maske, ebeveyn[0], ebeveyn[1])
            m = rng.random(pr.B) < mut                              # mutasyon: yeniden atama
            cocuk[m] = rng.integers(0, pr.K + 1, m.sum())
            yeni.append(onar_iyilestir(pr, cocuk, rng))
        P = np.array(yeni)
        fit = np.array([pr.maliyet(x) for x in P])
        s.kaydet(min(s.gecmis[-1][1], fit.min()))
    return P[np.argmin(fit)], s.gecen(), s.gecmis


# ---------------------------------------------------------------- Tavlama Benzetimi
def tavlama(pr: Problem, tohum=0, sure=None, iterasyon=400000, baslangic=None, T0_oran=0.02, takas=0.3,
            ofset=0.0, **_):
    """SA: taşıma hamlesi (bir bloğu başka bir seçeneğe) ve takas hamlesi (iki bloğun alanlarını
    değiştirme; kapasiteyle birbirine bağlı atamaları birlikte yeniden düzenler). `sure` verilirse
    sıcaklık süreye göre geometrik olarak düşürülür ve arama bütçe bitince durur."""
    rng = np.random.default_rng(tohum)
    s = Saat(sure, ofset)
    atama = (acgozlu(pr)[0] if baslangic is None else baslangic).copy()
    yuk = pr.yukler(atama)
    mevcut = pr.maliyet(atama)
    en_iyi, en_iyi_m = atama.copy(), mevcut
    kap, c, n_, aday, konum, K = pr.kap, pr.c, pr.n, pr.aday, pr.konum, pr.K

    def ek(j, y):  # alan j'nin yük y iken kapasite aşımı + kalabalık maliyeti
        return ASIM * max(0.0, y - kap[j]) + kalabalik(y, kap[j])

    T0 = T0_oran * mevcut / pr.B
    T = T0
    alfa = (1e-4) ** (1 / iterasyon)
    s.kaydet(mevcut)
    it = 0
    kayit = 2000
    while True:
        if sure is None:
            if it >= iterasyon:
                break
            T *= alfa
        elif it % 1000 == 0:
            f = s.gecen() / sure
            if f >= 1:
                break
            T = T0 * (1e-4) ** f
        it += 1
        b = rng.integers(pr.B)
        k1 = atama[b]
        if rng.random() < takas:
            b2 = rng.integers(pr.B)
            k2 = atama[b2]
            j1, j2 = (aday[b, k1] if k1 < K else -1), (aday[b2, k2] if k2 < K else -1)
            if j1 == j2:
                continue
            y1 = K if j2 < 0 else konum[b, j2]
            y2 = K if j1 < 0 else konum[b2, j1]
            if y1 < 0 or y2 < 0:
                continue
            n1, n2 = n_[b], n_[b2]
            delta = c[b, y1] - c[b, k1] + c[b2, y2] - c[b2, k2]
            if j1 >= 0:
                delta += ek(j1, yuk[j1] - n1 + n2) - ek(j1, yuk[j1])
            if j2 >= 0:
                delta += ek(j2, yuk[j2] - n2 + n1) - ek(j2, yuk[j2])
            if delta < 0 or rng.random() < np.exp(-delta / T):
                if j1 >= 0:
                    yuk[j1] += n2 - n1
                if j2 >= 0:
                    yuk[j2] += n1 - n2
                atama[b], atama[b2] = y1, y2
                mevcut += delta
        else:
            k2 = rng.integers(K + 1)
            if k2 == k1:
                continue
            n = n_[b]
            delta = c[b, k2] - c[b, k1]
            if k1 < K:
                j = aday[b, k1]
                delta += ek(j, yuk[j] - n) - ek(j, yuk[j])
            if k2 < K:
                j2 = aday[b, k2]
                delta += ek(j2, yuk[j2] + n) - ek(j2, yuk[j2])
            if delta < 0 or rng.random() < np.exp(-delta / T):
                if k1 < K:
                    yuk[aday[b, k1]] -= n
                if k2 < K:
                    yuk[aday[b, k2]] += n
                atama[b] = k2
                mevcut += delta
        if mevcut < en_iyi_m - 1e-9:
            en_iyi, en_iyi_m = atama.copy(), mevcut
        if it % kayit == 0:
            s.kaydet(en_iyi_m)
    s.kaydet(en_iyi_m)
    return en_iyi, s.gecen(), s.gecmis


# ---------------------------------------------------------------- Karınca Kolonisi
def karinca(pr: Problem, tohum=0, sure=None, karinca_sayisi=20, iterasyon=100, a=1.0, b_=3.0, rho=0.1,
            baslangic=None, ofset=0.0, **_):
    """ACO (MAX-MIN tarzı feromon sınırları). `baslangic` verilirse en iyi çözüm olarak alınır ve
    feromon izleri bu çözümle başlatılır."""
    rng = np.random.default_rng(tohum)
    s = Saat(sure, ofset)
    eta = 1.0 / (pr.c / pr.n[:, None])               # sezgisel bilgi: 1 / kişi başı maliyet
    tau = np.ones((pr.B, pr.K + 1))
    en_iyi, en_iyi_m = None, np.inf
    if baslangic is not None:
        en_iyi, en_iyi_m = baslangic.copy(), pr.maliyet(baslangic)
        tau[:] = 0.3
        tau[np.arange(pr.B), en_iyi] = 1.0
        s.kaydet(en_iyi_m)
    it = 0
    while (it < iterasyon if sure is None else not s.bitti()):
        it += 1
        iter_en_iyi, iter_m = None, np.inf
        for _ in range(karinca_sayisi):
            kalan = pr.kap.copy()
            atama = np.full(pr.B, pr.K, dtype=int)
            for b in rng.permutation(pr.B):
                uygun = np.append(kalan[pr.aday[b]] >= pr.n[b], True)   # karşılanamayan her zaman uygun
                w = (tau[b] ** a) * (eta[b] ** b_) * uygun
                k = rng.choice(pr.K + 1, p=w / w.sum())
                atama[b] = k
                if k < pr.K:
                    kalan[pr.aday[b, k]] -= pr.n[b]
            m = pr.maliyet(atama)
            if m < iter_m:
                iter_en_iyi, iter_m = atama, m
            if sure is not None and s.bitti():
                break
        if iter_m < en_iyi_m:
            en_iyi, en_iyi_m = iter_en_iyi.copy(), iter_m
        tau *= (1 - rho)
        tau[np.arange(pr.B), en_iyi] += rho * 1.0
        tau = np.clip(tau, 0.05, 1.0)
        s.kaydet(en_iyi_m)
    return en_iyi, s.gecen(), s.gecmis


# ---------------------------------------------------------------- Hibritler: MILP + metasezgisel
def _hibrit(f, pr, tohum, milp_cozum, milp_sure, sure, **kw):
    if milp_cozum is None:
        r = kesin(pr)
        milp_cozum, milp_sure = r[0], r[1]
    kalan = None if sure is None else max(0.0, sure - milp_sure)
    atama, t, gecmis = f(pr, tohum=tohum, baslangic=milp_cozum, sure=kalan, ofset=milp_sure, **kw)
    return atama, milp_sure + t, [(0.0, pr.maliyet(milp_cozum))] + gecmis


def hibrit(pr: Problem, tohum=0, milp_cozum=None, milp_sure=0.0, sure=None, **kw):
    """Önerilen hibrit MILP+SA: kalabalık terimsiz modelin kesin çözümünden başlayıp tam amaç
    fonksiyonunu düşük sıcaklıklı SA (taşıma + takas) ile iyileştirir."""
    return _hibrit(tavlama, pr, tohum, milp_cozum, milp_sure, sure, T0_oran=0.002, **kw)


def hibrit_ga(pr: Problem, tohum=0, milp_cozum=None, milp_sure=0.0, sure=None, **kw):
    return _hibrit(genetik, pr, tohum, milp_cozum, milp_sure, sure, **kw)


def hibrit_aco(pr: Problem, tohum=0, milp_cozum=None, milp_sure=0.0, sure=None, **kw):
    return _hibrit(karinca, pr, tohum, milp_cozum, milp_sure, sure, **kw)


# ---------------------------------------------------------------- Kesin yöntemler (HiGHS)
def _milp_kur(pr: Problem, kesmeler=None):
    """Değişkenler: x[b,k] (B·(K+1), ikili), s_j (J, aşım ≥ 0) ve kesmeler verilirse z_j (J, kalabalık).
    kesmeler: [(j, y0), ...] -> z_j ≥ g_j(y0) + g_j'(y0)·(y_j − y0)."""
    from scipy.optimize import LinearConstraint
    from scipy.sparse import coo_matrix
    K1 = pr.K + 1
    nx = pr.B * K1
    oa = kesmeler is not None
    nv = nx + pr.J + (pr.J if oa else 0)
    satir = np.repeat(np.arange(pr.B), K1)
    A1 = coo_matrix((np.ones(nx), (satir, np.arange(nx))), shape=(pr.B, nv))
    bb = np.repeat(np.arange(pr.B), pr.K)
    kk = np.tile(np.arange(pr.K), pr.B)
    jj = pr.aday[bb, kk]
    xi = bb * K1 + kk
    nn = pr.n[bb]
    # kapasite:  y_j − s_j ≤ C_j
    A2 = coo_matrix((np.concatenate([nn, -np.ones(pr.J)]),
                     (np.concatenate([jj, np.arange(pr.J)]), np.concatenate([xi, nx + np.arange(pr.J)]))),
                    shape=(pr.J, nv))
    kisitlar = [LinearConstraint(A1, 1, 1), LinearConstraint(A2, -np.inf, pr.kap)]
    maliyet = np.concatenate([pr.c.ravel(), np.full(pr.J, ASIM)] + ([np.ones(pr.J)] if oa else []))
    tamsayi = np.concatenate([np.ones(nx), np.zeros(pr.J)] + ([np.zeros(pr.J)] if oa else []))
    ust = np.concatenate([np.ones(nx), np.full(pr.J, np.inf)] + ([np.full(pr.J, np.inf)] if oa else []))
    if oa and kesmeler:
        # g'(y0)·Σ n_b x_bj − z_j ≤ g'(y0)·y0 − g(y0)
        sira = {}
        for j in range(pr.J):
            sira[j] = np.nonzero(jj == j)[0]
        r, c, v, sag = [], [], [], []
        for i, (j, y0) in enumerate(kesmeler):
            eg = kalabalik_turev(y0, pr.kap[j])
            idx = sira[j]
            r.append(np.full(len(idx) + 1, i)); c.append(np.concatenate([xi[idx], [nx + pr.J + j]]))
            v.append(np.concatenate([eg * nn[idx], [-1.0]]))
            sag.append(eg * y0 - kalabalik(y0, pr.kap[j]))
        A3 = coo_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(c))), shape=(len(kesmeler), nv))
        kisitlar.append(LinearConstraint(A3, -np.inf, np.array(sag)))
    return maliyet, tamsayi, ust, kisitlar, nx


def _coz(pr, maliyet, tamsayi, ust, kisitlar, nx, sure_siniri, bosluk):
    from scipy.optimize import Bounds, milp
    sonuc = milp(c=maliyet, integrality=tamsayi, bounds=Bounds(0, ust), constraints=kisitlar,
                 options=dict(time_limit=sure_siniri, disp=False, mip_rel_gap=bosluk))
    atama = np.round(sonuc.x[:nx]).reshape(pr.B, pr.K + 1).argmax(axis=1)
    alt = float(getattr(sonuc, "mip_dual_bound", np.nan))
    if not np.isfinite(alt):
        alt = float(sonuc.fun)
    return atama, sonuc, alt


def kesin(pr: Problem, sure_siniri=1800, bosluk=0.0, **_):
    """Kalabalık terimsiz doğrusal model (MILP, HiGHS). Göreli MIP boşluğu varsayılan olarak 0'dır;
    alt sınır olarak çözücünün DUAL sınırı döndürülür (tam problem için kanıtlanmış alt sınır)."""
    t = time.perf_counter()
    atama, sonuc, alt = _coz(pr, *_milp_kur(pr), sure_siniri, bosluk)
    durum = "Optimal" if sonuc.status == 0 else f"Zaman sınırı (durum={sonuc.status})"
    return atama, time.perf_counter() - t, [(0.0, pr.maliyet(atama))], durum, alt


def kesin_dis_yaklasim(pr: Problem, tolerans=1e-4, en_fazla_tur=30, sure_siniri=3600, bosluk=1e-5, **_):
    """Dış yaklaşım (Kelley kesmeleri): dışbükey kalabalık terimi her alan için teğet doğrularla alttan
    yaklaşıklanır. Her turda MILP çözülür; çözümdeki yüklerde yeni teğetler eklenir. Her turun dual
    sınırı tam problem için geçerli bir alt sınırdır; çözümün gerçek maliyeti üst sınırdır.
    Döndürür: atama, süre, geçmiş [(süre, en iyi üst sınır)], alt sınır, üst sınır, tur sayısı."""
    t = time.perf_counter()
    kesmeler = [(j, f * pr.kap[j]) for j in range(pr.J) for f in (0.5, 0.8, 1.0, 1.2)]
    en_iyi, ust, alt = None, np.inf, -np.inf
    gecmis, turlar = [], []
    for tur in range(1, en_fazla_tur + 1):
        kalan = max(10.0, sure_siniri - (time.perf_counter() - t))
        atama, sonuc, a = _coz(pr, *_milp_kur(pr, kesmeler), kalan, bosluk)
        alt = max(alt, a)
        m = pr.maliyet(atama)
        if m < ust:
            en_iyi, ust = atama.copy(), m
        gecmis.append((time.perf_counter() - t, ust))
        turlar.append(dict(tur=tur, alt=a, ust=m, kesme=len(kesmeler)))
        yuk = pr.yukler(atama)
        z = sonuc.x[-pr.J:]
        hata = kalabalik(yuk, pr.kap) - z
        yeni = [(j, yuk[j]) for j in np.nonzero((hata > 1e-6 * max(1.0, ust / pr.J)) & (yuk > 0))[0]]
        if (ust - alt) / alt <= tolerans or not yeni or time.perf_counter() - t > sure_siniri:
            break
        kesmeler += yeni
    return en_iyi, time.perf_counter() - t, gecmis, alt, ust, turlar
