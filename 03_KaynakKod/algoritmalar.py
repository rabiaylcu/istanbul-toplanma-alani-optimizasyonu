"""
Mahalle bloklarının toplanma alanlarına atanması için algoritmalar.

Gösterim: atama[b] = k  ->  b bloğu, aday listesinin k. alanına atanır.
           k == K       ->  "karşılanamayan talep" (ilçe dışına sevk, ceza maliyeti)

Amaç (en küçükle):
    Σ_b n_b · E[d_b,k]                                  (beklenen yürüme, kişi·km)
  + KARSILANAMAYAN · Σ_{k=K} n_b                       (ilçe dışına sevk cezası)
  + Σ_j KAPPA · BPR_A · yük_j · (yük_j / C_j)^BPR_B     (kalabalık etkisi, doğrusal değil)
  + ASIM · Σ_j max(0, yük_j − C_j)                     (kapasite aşımı cezası)

Kalabalık terimi BPR (Bureau of Public Roads) fonksiyonundan uyarlanmıştır: alan
doldukça kişi başına giriş/yerleşme gecikmesi hızla artar. Bu terim olmadan problem
bir Genelleştirilmiş Atama Problemidir ve kesin çözümü bir ALT SINIR verir.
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


class Problem:
    def __init__(self, veri):
        self.ed_tam = veri["ed"]
        self.d_tam = veri["d"]
        self.p_tam = veri["p"]
        self.n = veri["n"].astype(float)
        self.kap = veri["kap"].astype(float)
        self.lam = float(veri["lam"])
        self.B, self.J = self.ed_tam.shape
        K = min(K_ADAY, self.J)
        self.K = K
        self.aday = np.argsort(self.ed_tam, axis=1)[:, :K]                 # (B, K) alan indeksleri
        self.ed = np.take_along_axis(self.ed_tam, self.aday, axis=1)      # (B, K)
        # maliyet tablosu: son sütun karşılanamayan seçenek
        self.c = np.hstack([self.ed, np.full((self.B, 1), KARSILANAMAYAN)]) * self.n[:, None]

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
        """Kalabalık terimi olmadan (kesin çözümün amaç fonksiyonu)."""
        yuk = self.yukler(atama)
        return self.c[np.arange(self.B), atama].sum() + ASIM * np.maximum(0, yuk - self.kap).sum()

    def detay(self, atama):
        yuk = self.yukler(atama)
        atanan = atama < self.K
        ed_b = np.where(atanan, self.ed[np.arange(self.B), np.minimum(atama, self.K - 1)], np.nan)
        d_b = np.where(atanan, np.take_along_axis(self.d_tam, self.aday, 1)[np.arange(self.B), np.minimum(atama, self.K - 1)], np.nan)
        n = self.n
        return dict(
            maliyet=self.maliyet(atama),
            kalabalik=float(kalabalik(yuk, self.kap).sum()),
            ort_doluluk_kullanilan=float(np.mean((yuk / self.kap)[yuk > 0])) if (yuk > 0).any() else 0.0,
            kapasite_asimi=float(np.maximum(0, yuk - self.kap).sum()),
            karsilanamayan=float(n[~atanan].sum()),
            ort_beklenen_km=float(np.nansum(ed_b * n) / max(n[atanan].sum(), 1)),
            km1_icinde_oran=float(n[atanan & (d_b <= 1.0)].sum() / n.sum()),
        )

    def senaryo_dayaniklilik(self, atama, S=200, tohum=0):
        """Monte Carlo: her senaryoda yollar p olasılıkla kapanır; toplam mesafenin dağılımı."""
        rng = np.random.default_rng(tohum)
        atanan = atama < self.K
        b = np.arange(self.B)[atanan]
        j = self.aday[b, atama[atanan]]
        d, p, n = self.d_tam[b, j], self.p_tam[b, j], self.n[b]
        sonuc = []
        for _ in range(S):
            kapali = rng.random(len(b)) < p
            sonuc.append(float((n * d * np.where(kapali, self.lam, 1.0)).sum() + KARSILANAMAYAN * self.n[~atanan].sum()))
        sonuc = np.sort(sonuc)
        return dict(ortalama=float(sonuc.mean()), cvar10=float(sonuc[-max(1, S // 10):].mean()))


# ---------------------------------------------------------------- temel çizgiler
def naif_en_yakin(pr: Problem, **_):
    """Herkes en yakın (beklenen mesafe) alana gider; kapasite dikkate alınmaz."""
    t = time.perf_counter()
    atama = np.zeros(pr.B, dtype=int)
    return atama, time.perf_counter() - t, [pr.maliyet(atama)]


def acgozlu(pr: Problem, sira=None, **_):
    """Kapasiteye duyarlı en yakın: bloklar sırayla, yeri olan en yakın alana."""
    t = time.perf_counter()
    kalan = pr.kap.copy()
    atama = np.full(pr.B, pr.K, dtype=int)
    for b in (range(pr.B) if sira is None else sira):
        for k in range(pr.K):
            j = pr.aday[b, k]
            if kalan[j] >= pr.n[b]:
                atama[b] = k
                kalan[j] -= pr.n[b]
                break
    return atama, time.perf_counter() - t, [pr.maliyet(atama)]


# ---------------------------------------------------------------- Genetik Algoritma
def genetik(pr: Problem, tohum=0, pop=60, nesil=300, turnuva=3, mut=None, elit=2, **_):
    rng = np.random.default_rng(tohum)
    t = time.perf_counter()
    mut = mut if mut is not None else 1.0 / pr.B
    # başlangıç nüfusu: rastgele blok sırasıyla üretilmiş açgözlü çözümler (çeşitlilik + uygunluk)
    P = np.array([acgozlu(pr, sira=rng.permutation(pr.B))[0] for _ in range(pop)])
    fit = np.array([pr.maliyet(x) for x in P])
    gecmis = [fit.min()]
    for _ in range(nesil):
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
            yeni.append(cocuk)
        P = np.array(yeni)
        fit = np.array([pr.maliyet(x) for x in P])
        gecmis.append(min(gecmis[-1], fit.min()))
    return P[np.argmin(fit)], time.perf_counter() - t, gecmis


# ---------------------------------------------------------------- Tavlama Benzetimi
def tavlama(pr: Problem, tohum=0, iterasyon=400000, alfa=None, baslangic=None, T0_oran=0.02, **_):
    rng = np.random.default_rng(tohum)
    t = time.perf_counter()
    atama = (acgozlu(pr)[0] if baslangic is None else baslangic).copy()
    yuk = pr.yukler(atama)
    mevcut = pr.maliyet(atama)
    en_iyi, en_iyi_m = atama.copy(), mevcut

    def asim(j, y):  # alan j'nin yük y iken kapasite aşımı + kalabalık maliyeti
        return ASIM * max(0.0, y - pr.kap[j]) + kalabalik(y, pr.kap[j])

    T = T0_oran * mevcut / pr.B                   # başlangıç sıcaklığı: blok başına ort. maliyetin bir oranı
    T_son = T * 1e-4
    alfa = alfa or (T_son / T) ** (1 / iterasyon)
    gecmis = [mevcut]
    kayit = max(1, iterasyon // 300)
    for it in range(iterasyon):
        b = rng.integers(pr.B)
        eski_k = atama[b]
        yeni_k = rng.integers(pr.K + 1)
        if yeni_k == eski_k:
            continue
        delta = pr.c[b, yeni_k] - pr.c[b, eski_k]
        n = pr.n[b]
        # aday listesindeki alanlar farklı olduğundan eski ve yeni alan hiçbir zaman aynı değildir
        if eski_k < pr.K:
            j = pr.aday[b, eski_k]
            delta += asim(j, yuk[j] - n) - asim(j, yuk[j])
        if yeni_k < pr.K:
            j2 = pr.aday[b, yeni_k]
            delta += asim(j2, yuk[j2] + n) - asim(j2, yuk[j2])
        if delta < 0 or rng.random() < np.exp(-delta / T):
            if eski_k < pr.K:
                yuk[pr.aday[b, eski_k]] -= n
            if yeni_k < pr.K:
                yuk[pr.aday[b, yeni_k]] += n
            atama[b] = yeni_k
            mevcut += delta
            if mevcut < en_iyi_m:
                en_iyi, en_iyi_m = atama.copy(), mevcut
        T *= alfa
        if it % kayit == 0:
            gecmis.append(en_iyi_m)
    return en_iyi, time.perf_counter() - t, gecmis


# ---------------------------------------------------------------- Karınca Kolonisi
def karinca(pr: Problem, tohum=0, karinca_sayisi=20, iterasyon=100, a=1.0, b_=3.0, rho=0.1, **_):
    rng = np.random.default_rng(tohum)
    t = time.perf_counter()
    eta = 1.0 / (pr.c / pr.n[:, None])               # sezgisel bilgi: 1 / kişi başı maliyet
    tau = np.ones((pr.B, pr.K + 1))
    en_iyi, en_iyi_m = None, np.inf
    gecmis = []
    for _ in range(iterasyon):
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
        if iter_m < en_iyi_m:
            en_iyi, en_iyi_m = iter_en_iyi.copy(), iter_m
        # buharlaşma + en iyi karıncanın feromon bırakması (feromon alt/üst sınırlarla kırpılır)
        tau *= (1 - rho)
        tau[np.arange(pr.B), en_iyi] += rho * 1.0
        tau = np.clip(tau, 0.05, 1.0)
        gecmis.append(en_iyi_m)
    return en_iyi, time.perf_counter() - t, gecmis


# ---------------------------------------------------------------- Önerilen hibrit: MILP + SA
def hibrit(pr: Problem, tohum=0, milp_cozum=None, **kw):
    """Kalabalık terimsiz modelin kesin çözümünden başla, tam amaç fonksiyonunu SA ile iyileştir.
    Düşük başlangıç sıcaklığı: iyi bir çözümün çevresinde yoğunlaşan arama."""
    t = time.perf_counter()
    if milp_cozum is None:
        milp_cozum = kesin(pr)[0]
    atama, sure_sa, gecmis = tavlama(pr, tohum=tohum, baslangic=milp_cozum, T0_oran=0.002, **kw)
    return atama, time.perf_counter() - t, gecmis


# ---------------------------------------------------------------- Kesin çözüm (referans)
def kesin(pr: Problem, sure_siniri=600, **_):
    """Karma tamsayılı doğrusal programlama (SciPy milp -> HiGHS). x[b,k] ∈ {0,1}."""
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import coo_matrix
    t = time.perf_counter()
    K1 = pr.K + 1
    nx = pr.B * K1                      # atama değişkenleri x[b,k]
    nv = nx + pr.J                      # + kapasite aşımı değişkenleri s_j >= 0 (esnek kapasite)
    idx = lambda b, k: b * K1 + k
    # her blok tam olarak bir seçeneğe atanır
    satir = np.repeat(np.arange(pr.B), K1)
    A1 = coo_matrix((np.ones(nx), (satir, np.arange(nx))), shape=(pr.B, nv))
    # alan kapasiteleri:  Σ n_b x[b,k] − s_j <= C_j
    r, c, v = [], [], []
    for b in range(pr.B):
        for k in range(pr.K):
            r.append(pr.aday[b, k]); c.append(idx(b, k)); v.append(pr.n[b])
    r += list(range(pr.J)); c += list(range(nx, nv)); v += [-1.0] * pr.J
    A2 = coo_matrix((v, (r, c)), shape=(pr.J, nv))
    maliyet = np.concatenate([pr.c.ravel(), np.full(pr.J, ASIM)])
    tamsayi = np.concatenate([np.ones(nx), np.zeros(pr.J)])
    ust = np.concatenate([np.ones(nx), np.full(pr.J, np.inf)])
    sonuc = milp(c=maliyet, integrality=tamsayi, bounds=Bounds(0, ust),
                 constraints=[LinearConstraint(A1, 1, 1), LinearConstraint(A2, -np.inf, pr.kap)],
                 options=dict(time_limit=sure_siniri, disp=False))
    atama = sonuc.x[:nx].reshape(pr.B, K1).argmax(axis=1)
    durum = "Optimal" if sonuc.status == 0 else f"Zaman sınırı (durum={sonuc.status})"
    # sonuc.fun: kalabalık terimsiz problemin optimumu -> tam problem için ALT SINIR
    alt_sinir = float(sonuc.fun) if sonuc.status == 0 else float(getattr(sonuc, "mip_dual_bound", np.nan))
    return atama, time.perf_counter() - t, [pr.maliyet(atama)], durum, alt_sinir
