"""
04 - Şekiller ve tablolar
--------------------------
sonuclar/sonuclar.json (ve varsa sonuclar/duyarlilik.json) dosyalarından bildiri şekillerini ve
tabloları üretir. Şekiller iki dilde üretilir: ../04_Gorseller/*.png (Türkçe) ve
../04_Gorseller/en/*.png (İngilizce, bildiri metninde kullanılan).
Sapma, dış yaklaşım (OA) ile elde edilen kanıtlanmış ALT SINIRA göre hesaplanır.
Çıktı: sonuclar/tablo1.csv, sonuclar/tablo1.md, sonuclar/istatistik.md, sonuclar/duyarlilik.md
"""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter
import numpy as np

import algoritmalar as alg

KOK = Path(__file__).parent
SONUC = KOK / "sonuclar"
GORSEL = KOK.parent / "04_Gorseller"

RENK = {"GA": "#2a78d6", "SA": "#eb6834", "ACO": "#1baf7a", "MILP+GA": "#7a5fd0", "MILP+ACO": "#c2417a",
        "Hibrit": "#eda100"}
NOTR = "#8a8984"
METIN, METIN2, IZGARA = "#0b0b0b", "#52514e", "#e4e3df"
ALG = ["GA", "SA", "ACO", "MILP+GA", "MILP+ACO", "Hibrit"]
ORNEKLER = ["kucuk", "orta", "buyuk"]

DIL = {
    "tr": dict(
        ad={"GA": "Genetik Algoritma", "SA": "Tavlama Benzetimi", "ACO": "Karınca Kolonisi", "MILP+GA": "Hibrit MILP+GA",
            "MILP+ACO": "Hibrit MILP+ACO", "Hibrit": "Hibrit MILP+SA (önerilen)", "Acgozlu": "Açgözlü (temel çizgi)",
            "MILP": "MILP (doğrusal model)", "Naif": "Naif en yakın", "OA": "Dış yaklaşım MILP (kesin)"},
        ornek={"kucuk": "Küçük\n(Avcılar)", "orta": "Orta\n(+Zeytinburnu)", "buyuk": "Büyük\n(+Bakırköy)"},
        acgozlu="Açgözlü temel çizgi", sapma="Alt sınıra sapma (%)", ort_sapma="Alt sınıra ortalama sapma (%)",
        sure="Süre (s, logaritmik)", milp_bitti="MILP çözümü",
        akis=[("İBB deprem senaryosu\n(959 mahalle, hasar)", "İlçe nüfusu (2024)\n+ bina sayıları", "OSM açık alanlar\n(park, okul, spor)"),
              ("Talep blokları\n(1000 kişi)", "Yol kapanma olasılığı\n(hasar → $p_{bj}$)", "Aday alan kapasitesi\n(1,5 m²/kişi)"),
              ("Beklenen mesafe matrisi E[d]\n+ kalabalık (BPR) maliyeti",),
              ("Açgözlü · GA · SA · ACO\n(10 koşu, eşit süre bütçesi)", "Doğrusal MILP → başlangıç\nDış yaklaşım → kesin sınır",
               "Hibrit MILP+SA (önerilen)\nMILP+GA · MILP+ACO"),
              ("Performans: sapma, süre, karşılanamayan talep, 1 km erişim, CVaR (200 senaryo),\nWilcoxon/Friedman testleri, duyarlılık (K, U, blok, kapasite, κ, β, γ, λ)",)],
        harita_a="(a) Talep blokları ve aday alanlar", harita_b="(b) Hibrit çözüm: atamalar",
        blok="Talep bloğu (1000 kişi)", aday="Aday toplanma alanı (boyut = kapasite)", kapanma="Ort. yol kapanma olasılığı",
        atanan="Atanan blok", kars="Karşılanamayan blok (ilçe dışı)", kul="Kullanılan alan", boylam="Boylam", enlem="Enlem"),
    "en": dict(
        ad={"GA": "Genetic Algorithm", "SA": "Simulated Annealing", "ACO": "Ant Colony Optimization", "MILP+GA": "Hybrid MILP+GA",
            "MILP+ACO": "Hybrid MILP+ACO", "Hibrit": "Hybrid MILP+SA (proposed)", "Acgozlu": "Greedy (baseline)",
            "MILP": "MILP (linear model)", "Naif": "Naive nearest", "OA": "Outer-approximation MILP (exact)"},
        ornek={"kucuk": "Small\n(Avcılar)", "orta": "Medium\n(+Zeytinburnu)", "buyuk": "Large\n(+Bakırköy)"},
        acgozlu="Greedy baseline", sapma="Gap to lower bound (%)", ort_sapma="Mean gap to lower bound (%)",
        sure="Time (s, log scale)", milp_bitti="MILP solved",
        akis=[("IMM earthquake scenario\n(959 neighborhoods)", "District population (2024)\n+ building counts", "OSM open spaces\n(parks, schools, sports)"),
              ("Demand blocks\n(1000 people)", "Road-blockage probability\n(damage → $p_{bj}$)", "Candidate area capacity\n(1.5 m²/person)"),
              ("Expected distance matrix E[d]\n+ crowding (BPR) cost",),
              ("Greedy · GA · SA · ACO\n(10 runs, equal time budget)", "Linear MILP → start\nOuter approx. → exact bound",
               "Hybrid MILP+SA (proposed)\nMILP+GA · MILP+ACO"),
              ("Performance: gap, runtime, unmet demand, 1 km access, CVaR (200 scenarios),\nWilcoxon/Friedman tests, sensitivity (K, U, block size, capacity, κ, β, γ, λ)",)],
        harita_a="(a) Demand blocks and candidate areas", harita_b="(b) Hybrid solution: assignments",
        blok="Demand block (1000 people)", aday="Candidate assembly area (size = capacity)", kapanma="Mean road-blockage probability",
        atanan="Assigned block", kars="Unmet block (outside district)", kul="Used area", boylam="Longitude", enlem="Latitude"),
}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": IZGARA, "axes.labelcolor": METIN2,
    "xtick.color": METIN2, "ytick.color": METIN2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": IZGARA, "grid.linewidth": 0.6, "figure.dpi": 200, "savefig.bbox": "tight",
})

V = json.load(open(SONUC / "sonuclar.json", encoding="utf-8"))
L = DIL["tr"]
HEDEF = GORSEL


def dil_ayarla(dil):
    global L, HEDEF
    L = DIL[dil]
    HEDEF = GORSEL if dil == "tr" else GORSEL / "en"
    HEDEF.mkdir(parents=True, exist_ok=True)
    plt.rcParams["axes.formatter.use_locale"] = False


def sayi(v, basamak=1):
    s = f"{v:.{basamak}f}"
    return s.replace(".", ",") if L is DIL["tr"] else s


def yuzde_bicim(ax):
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: sayi(v, 0 if v >= 1 else (1 if v >= 0.1 else 2)).rstrip("0").rstrip(",.") if v < 1 else sayi(v, 0)))


def alt(ad):
    return V[ad]["sonuc"]["OA"]["alt_sinir"]


def sapma(m, a):
    return 100 * (np.asarray(m, dtype=float) - a) / a


# ---------------------------------------------------------------- Tablolar
def tablo():
    satirlar = []
    for ad in ORNEKLER:
        o = V[ad]
        a = alt(ad)
        for isim in ["Naif", "Acgozlu", "MILP", "OA"] + ALG:
            r = o["sonuc"][isim]
            m = np.array(r["maliyetler"])
            d = r["detay"]
            satirlar.append([ad, DIL["tr"]["ad"][isim], m.min(), m.mean(), m.std(), sapma(m.mean(), a), np.mean(r["sureler"]),
                             d["karsilanamayan"], d["kapasite_asimi"], 100 * d["km1_icinde_oran"], r["dayaniklilik"]["cvar10"]])
    baslik = ["Örnek", "Algoritma", "En iyi", "Ortalama", "Std", "Alt sınıra sapma (%)", "Süre (s)",
              "Karşılanamayan (kişi)", "Kapasite aşımı (kişi)", "1 km içinde (%)", "CVaR10"]
    with open(SONUC / "tablo1.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(baslik); w.writerows(satirlar)
    with open(SONUC / "tablo1.md", "w", encoding="utf-8") as f:
        f.write("| " + " | ".join(baslik) + " |\n|" + "---|" * len(baslik) + "\n")
        for s in satirlar:
            f.write(f"| {s[0]} | {s[1]} | {s[2]:,.0f} | {s[3]:,.0f} | {s[4]:,.0f} | {s[5]:,.3f} | {s[6]:.1f} | "
                    f"{s[7]:,.0f} | {s[8]:,.0f} | {s[9]:.1f} | {s[10]:,.0f} |\n")
        f.write("\nSapma, dış yaklaşım MILP'in kanıtlanmış alt sınırına göredir. Stokastik yöntemlerde ‘detay’ sütunları "
                "en iyi koşuya aittir. CVaR10: yürüme + karşılanamayan talep cezası + kapasite aşımı cezası.\n")
        for ad in ORNEKLER:
            o = V[ad]; s = o["sonuc"]
            f.write(f"\n{ad}: blok={o['B']}, alan={o['J']}, talep={o['talep']:,.0f}, kapasite={o['kapasite']:,.0f}, "
                    f"bütçe={o['butce_s']:.0f} s, doğrusal MILP alt sınırı={s['MILP']['alt_sinir']:,.0f} ({s['MILP']['durum']}, "
                    f"{s['MILP']['sureler'][0]:.1f} s), OA alt/üst sınır={s['OA']['alt_sinir']:,.0f}/{s['OA']['ust_sinir']:,.0f} "
                    f"({len(s['OA']['turlar'])} tur, {s['OA']['sureler'][0]:.1f} s)")
        f.write(f"\n\nOrtam: {json.dumps(V.get('_ortam', {}), ensure_ascii=False)}\n")
    with open(SONUC / "istatistik.md", "w", encoding="utf-8") as f:
        for ad in ORNEKLER:
            st = V[ad]["istatistik"]
            f.write(f"## {ad}\nEn iyi ortalama: {st['en_iyi']}; Friedman χ²={st['friedman_chi2']:.2f}, p={st['friedman_p']:.2e}\n\n")
            f.write("| Yöntem | Ortalama | Std | Wilcoxon p (en iyiye karşı) |\n|---|---|---|---|\n")
            for i in ALG:
                m = np.array(V[ad]["sonuc"][i]["maliyetler"])
                f.write(f"| {i} | {m.mean():,.0f} | {m.std():,.0f} | {st['wilcoxon_p'].get(i, '—') if i != st['en_iyi'] else '—'} |\n")
            f.write("\n")


def duyarlilik_tablo():
    yol = SONUC / "duyarlilik.json"
    if not yol.exists():
        return
    D = json.load(open(yol, encoding="utf-8"))
    taban = {ad: dict(ornek=ad, parametre="taban", deger="-", K_etkin=alg.K_ADAY, B=V[ad]["B"],
                      milp_sure=V[ad]["sonuc"]["MILP"]["sureler"][0], alt_sinir=V[ad]["sonuc"]["MILP"]["alt_sinir"],
                      hibrit_maliyet=min(V[ad]["sonuc"]["Hibrit"]["maliyetler"]),
                      karsilanamayan=V[ad]["sonuc"]["Hibrit"]["detay"]["karsilanamayan"],
                      kapasite_asimi=V[ad]["sonuc"]["Hibrit"]["detay"]["kapasite_asimi"],
                      km1=V[ad]["sonuc"]["Hibrit"]["detay"]["km1_icinde_oran"],
                      karsilanamayan_oran=V[ad]["sonuc"]["Hibrit"]["detay"]["karsilanamayan"] / V[ad]["talep"])
             for ad in ORNEKLER}
    with open(SONUC / "duyarlilik.md", "w", encoding="utf-8") as f:
        f.write("| Örnek | Parametre | Değer | B | K | MILP süre (s) | Doğrusal alt sınır | Hibrit maliyet | "
                "Karşılanamayan | Oran (%) | Aşım | 1 km (%) |\n|" + "---|" * 12 + "\n")
        for r in [taban[a] for a in ORNEKLER] + D:
            f.write(f"| {r['ornek']} | {r['parametre']} | {r['deger']} | {r['B']} | {r['K_etkin']} | {r['milp_sure']:.1f} | "
                    f"{r['alt_sinir']:,.0f} | {r['hibrit_maliyet']:,.0f} | {r['karsilanamayan']:,.0f} | "
                    f"{100 * r['karsilanamayan_oran']:.1f} | {r['kapasite_asimi']:,.0f} | {100 * r['km1']:.1f} |\n")


# ---------------------------------------------------------------- Şekil 1: akış şeması
def akis():
    adimlar = L["akis"]
    fig, ax = plt.subplots(figsize=(8.4, 7.2))
    ax.set_xlim(0, 3); ax.set_ylim(-0.3, len(adimlar)); ax.axis("off")
    for i, satir in enumerate(adimlar):
        y = len(adimlar) - 1 - i + 0.1
        n = len(satir)
        for j, metin in enumerate(satir):
            g = 2.7 / n
            x = 0.15 + j * g
            vurgu = "MILP+SA" in metin
            ax.add_patch(FancyBboxPatch((x + 0.04, y), g - 0.08, 0.62, boxstyle="round,pad=0.02,rounding_size=0.06",
                                        fc="#fdf3dc" if vurgu else "#eef4fc", ec=RENK["Hibrit"] if vurgu else RENK["GA"], lw=1.2))
            ax.text(x + g / 2, y + 0.31, metin, ha="center", va="center", fontsize=8.6, color=METIN)
        if i < len(adimlar) - 1:
            ax.annotate("", xy=(1.5, y - 0.28), xytext=(1.5, y - 0.02),
                        arrowprops=dict(arrowstyle="-|>", color=METIN2, lw=1.2))
    fig.savefig(HEDEF / "Sekil1_Akis_Semasi.png"); plt.close(fig)


# ---------------------------------------------------------------- Şekil 2: harita
_HARITA = {}


def harita():
    veri = np.load(KOK / "veri" / "ornekler" / "kucuk.npz")
    pr = alg.Problem(veri)
    if "atama" not in _HARITA:
        m, ms = alg.kesin(pr)[:2]
        _HARITA["atama"] = alg.hibrit(pr, tohum=0, milp_cozum=m, milp_sure=ms, sure=V["kucuk"]["butce_s"])[0]
    atama = _HARITA["atama"]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 6.4), sharex=True, sharey=True, constrained_layout=True)
    for ax in axs:
        ax.set_aspect(1 / np.cos(np.radians(41.0))); ax.grid(False)
        ax.set_xlabel(L["boylam"]); ax.tick_params(labelsize=8)
    axs[0].set_ylabel(L["enlem"])
    h = veri["p"].mean(axis=1)
    sc = axs[0].scatter(veri["b_lon"], veri["b_lat"], c=h, cmap="Blues", s=10, vmin=h.min() - 0.1, label=L["blok"])
    axs[0].scatter(veri["a_lon"], veri["a_lat"], s=np.clip(veri["kap"] / 400, 6, 300), facecolors="none",
                   edgecolors=RENK["SA"], linewidths=0.9, label=L["aday"])
    axs[0].set_title(L["harita_a"], fontsize=10, color=METIN, loc="left")
    axs[0].legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=8, frameon=False)
    cb = fig.colorbar(sc, ax=axs[0], shrink=0.6, location="left", pad=0.12); cb.set_label(L["kapanma"], fontsize=8)
    for b in range(pr.B):
        k = atama[b]
        if k < pr.K:
            j = pr.aday[b, k]
            axs[1].plot([veri["b_lon"][b], veri["a_lon"][j]], [veri["b_lat"][b], veri["a_lat"][j]],
                        color=RENK["GA"], lw=0.5, alpha=0.5)
    kars = atama == pr.K
    axs[1].scatter(veri["b_lon"][~kars], veri["b_lat"][~kars], s=6, color=RENK["GA"], label=L["atanan"])
    axs[1].scatter(veri["b_lon"][kars], veri["b_lat"][kars], s=14, marker="x", color="#d03b3b", label=L["kars"])
    kul = pr.yukler(atama) > 0
    axs[1].scatter(veri["a_lon"][kul], veri["a_lat"][kul], s=np.clip(veri["kap"][kul] / 400, 6, 300),
                   facecolors="none", edgecolors=RENK["SA"], linewidths=0.9, label=L["kul"])
    axs[1].set_title(L["harita_b"], fontsize=10, color=METIN, loc="left")
    axs[1].legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=8, frameon=False)
    fig.savefig(HEDEF / "Sekil2_Avcilar_Harita.png"); plt.close(fig)


# ---------------------------------------------------------------- Şekil 3: yakınsama (süreye göre)
def yakinsama(ad="orta"):
    o = V[ad]; a = alt(ad)
    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    tmin = 0.05
    for isim in ALG:
        g = np.array(o["sonuc"][isim]["gecmisler"][0], dtype=float)
        if isim.startswith("MILP+") or isim == "Hibrit":   # hibritlerde çizgi MILP çözüldüğünde başlar
            g = g[g[:, 0] >= o["sonuc"]["MILP"]["sureler"][0] - 1e-9]
        x = np.maximum(g[:, 0], tmin)
        y = np.maximum(sapma(g[:, 1], a), 1e-3)
        ax.step(x, y, where="post", color=RENK[isim], lw=2, label=L["ad"][isim])
    ms = o["sonuc"]["MILP"]["sureler"][0]
    ax.axvline(ms, color=NOTR, lw=1, ls=":")
    ax.text(ms, ax.get_ylim()[1] if False else 60, " " + L["milp_bitti"], fontsize=8, color=METIN2, va="top")
    acg = o["sonuc"]["Acgozlu"]["maliyetler"][0]
    ax.axhline(sapma(acg, a), color=NOTR, lw=1.2, ls="--")
    ax.text(tmin * 1.1, sapma(acg, a), " " + L["acgozlu"], va="bottom", fontsize=8, color=METIN2)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(tmin, o["butce_s"] * 1.05); ax.set_ylim(1e-3, 100)
    ax.set_xlabel(L["sure"]); ax.set_ylabel(L["sapma"].replace(" (%)", ", % (log)" if L is DIL["tr"] else ", % (log scale)"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: sayi(v, max(0, int(-np.floor(np.log10(v))))) if v < 1 else sayi(v, 0)))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: sayi(v, max(0, int(-np.floor(np.log10(v))))) if v < 1 else sayi(v, 0)))
    ax.legend(loc="lower left", fontsize=8, frameon=False, ncol=2)
    fig.savefig(HEDEF / "Sekil3_Yakinsama.png"); plt.close(fig)


# ---------------------------------------------------------------- Şekil 4: örnek boyutuna göre sapma
def sapma_cubuk():
    fig, ax = plt.subplots(figsize=(8.6, 4.5))
    w = 0.13
    for i, isim in enumerate(ALG):
        ort, std = [], []
        for ad in ORNEKLER:
            s = sapma(V[ad]["sonuc"][isim]["maliyetler"], alt(ad))
            ort.append(max(s.mean(), 1e-3)); std.append(s.std())
        x = np.arange(len(ORNEKLER)) + (i - (len(ALG) - 1) / 2) * w
        ax.bar(x, ort, w - 0.02, color=RENK[isim], label=L["ad"][isim])
        for xi, v in zip(x, ort):
            ax.text(xi, v * 1.15, sayi(v, 1 if v >= 1 else (2 if v >= 0.01 else 3)), ha="center", va="bottom",
                    fontsize=6.3, color=METIN2, rotation=90)
    for k, ad in enumerate(ORNEKLER):
        s = sapma(V[ad]["sonuc"]["Acgozlu"]["maliyetler"][0], alt(ad))
        ax.plot([k - 0.45, k + 0.45], [s, s], color=NOTR, ls="--", lw=1.2, label=L["acgozlu"] if k == 0 else None)
    ax.set_yscale("log"); ax.set_ylim(1e-3, 400)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: sayi(v, max(0, int(-np.floor(np.log10(v))))) if v < 1 else sayi(v, 0)))
    ax.set_xticks(range(len(ORNEKLER)), [L["ornek"][a] for a in ORNEKLER])
    ax.set_ylabel(L["ort_sapma"].replace(" (%)", ", % (log)" if L is DIL["tr"] else ", % (log scale)"))
    ax.legend(fontsize=7.5, frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.13))
    fig.savefig(HEDEF / "Sekil4_Sapma_Orneklere_Gore.png"); plt.close(fig)


# ---------------------------------------------------------------- Şekil 5: dağılım (kutu grafiği)
def kutu(ad="orta"):
    o = V[ad]; a = alt(ad)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    veri = [np.maximum(sapma(o["sonuc"][i]["maliyetler"], a), 1e-3) for i in ALG]
    bp = ax.boxplot(veri, patch_artist=True, widths=0.5, medianprops=dict(color=METIN, lw=1.5))
    for p, isim in zip(bp["boxes"], ALG):
        p.set_facecolor(RENK[isim]); p.set_alpha(0.85); p.set_edgecolor(METIN2)
    for i, v in enumerate(veri, start=1):
        ax.scatter(np.full(len(v), i) + np.random.default_rng(i).uniform(-0.08, 0.08, len(v)), v, s=10, color=METIN, zorder=3)
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: sayi(v, max(0, int(-np.floor(np.log10(v))))) if v < 1 else sayi(v, 0)))
    ax.set_xticks(range(1, len(ALG) + 1), [L["ad"][i].replace(" (", "\n(").replace(" ", "\n", 1) for i in ALG], fontsize=7.5)
    ax.set_ylabel(L["sapma"].replace(" (%)", ", % (log)" if L is DIL["tr"] else ", % (log scale)"))
    fig.savefig(HEDEF / "Sekil5_Kutu_Grafigi.png"); plt.close(fig)


if __name__ == "__main__":
    tablo(); duyarlilik_tablo()
    for dil in ("tr", "en"):
        dil_ayarla(dil)
        akis(); harita(); yakinsama(); sapma_cubuk(); kutu()
    print("Şekiller:", sorted(str(p.relative_to(GORSEL)) for p in GORSEL.rglob("*.png")))
