"""
04b - English figures (BILSEL full paper)
-----------------------------------------
English-label copy of 04_grafikler.py. Reads sonuclar/sonuclar.json and writes
../04_Gorseller/EN/Figure*.png. The Turkish figures and Tablo 1 are not touched.
"""
import csv
import json
import sys
import locale
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK))
import algoritmalar as alg

SONUC = KOK / "sonuclar"
GORSEL = KOK.parent / "04_Gorseller" / "EN"
GORSEL.mkdir(exist_ok=True)

# Renk paleti (sabit sıra): GA, SA, ACO, Hibrit
RENK = {"GA": "#2a78d6", "SA": "#eb6834", "ACO": "#1baf7a", "Hibrit": "#eda100"}
NOTR = "#8a8984"          # temel çizgiler / referans
METIN, METIN2, IZGARA = "#0b0b0b", "#52514e", "#e4e3df"
ETIKET = {"GA": "Genetic Algorithm", "SA": "Simulated Annealing", "ACO": "Ant Colony Optimization",
          "Hibrit": "Hybrid MILP+SA (proposed)", "Acgozlu": "Greedy (baseline)", "MILP": "MILP (linear model)",
          "Naif": "Naive nearest"}
ORNEK_AD = {"kucuk": "Small\n(Avcılar)", "orta": "Medium\n(+Zeytinburnu)", "buyuk": "Large\n(+Bakırköy)"}
ALG = ["GA", "SA", "ACO", "Hibrit"]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": IZGARA, "axes.labelcolor": METIN2,
    "xtick.color": METIN2, "ytick.color": METIN2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": IZGARA, "grid.linewidth": 0.6, "figure.dpi": 200, "savefig.bbox": "tight",
})

# Türkçe ondalık ayırıcı (virgül) eksen etiketlerinde
plt.rcParams["axes.formatter.use_locale"] = False  # English: decimal point

V = json.load(open(SONUC / "sonuclar.json", encoding="utf-8"))


def sapma(m, alt):
    return 100 * (np.asarray(m) - alt) / alt


# ---------------------------------------------------------------- Tablo 1
def tablo():
    satirlar = []
    for ad, o in V.items():
        alt = o["sonuc"]["MILP"]["alt_sinir"]
        for isim in ["Naif", "Acgozlu", "MILP"] + ALG:
            r = o["sonuc"][isim]
            m = np.array(r["maliyetler"])
            d = r["detay"]
            satirlar.append([ad, ETIKET[isim], m.min(), m.mean(), m.std(), sapma(m.mean(), alt), np.mean(r["sureler"]),
                             d["karsilanamayan"], d["kapasite_asimi"], 100 * d["km1_icinde_oran"],
                             r["dayaniklilik"]["cvar10"]])
    baslik = ["Örnek", "Algoritma", "En iyi", "Ortalama", "Std", "Alt sınıra sapma (%)", "Süre (s)",
              "Karşılanamayan (kişi)", "Kapasite aşımı (kişi)", "1 km içinde (%)", "CVaR10"]
    with open(SONUC / "tablo1.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(baslik); w.writerows(satirlar)
    with open(SONUC / "tablo1.md", "w", encoding="utf-8") as f:
        f.write("| " + " | ".join(baslik) + " |\n|" + "---|" * len(baslik) + "\n")
        for s in satirlar:
            f.write(f"| {s[0]} | {s[1]} | {s[2]:,.0f} | {s[3]:,.0f} | {s[4]:,.0f} | {s[5]:,.2f} | {s[6]:.2f} | "
                    f"{s[7]:,.0f} | {s[8]:,.0f} | {s[9]:.1f} | {s[10]:,.0f} |\n")
        for ad, o in V.items():
            f.write(f"\n{ad}: blok={o['B']}, alan={o['J']}, talep={o['talep']:,.0f}, kapasite={o['kapasite']:,.0f}, "
                    f"alt sınır={o['sonuc']['MILP']['alt_sinir']:,.0f} ({o['sonuc']['MILP']['durum']})")


# ---------------------------------------------------------------- Şekil 1: akış şeması
def akis():
    adimlar = [
        ("IMM earthquake scenario\n(959 neighborhoods)", "District population (2024)\n+ building counts", "OSM open spaces\n(parks, schools, sports)"),
        ("Demand blocks\n(1000 people)", "Road-blockage probability\n(damage → $p_{bj}$)", "Candidate area capacity\n(1.5 m²/person)"),
        ("Expected distance matrix E[d]\n+ crowding (BPR) cost",),
        ("Greedy · GA · SA · ACO\n(10 runs)", "MILP (linear)\n→ lower bound", "Hybrid MILP+SA\n(proposed)"),
        ("Performance: gap, runtime, unmet demand,\n1 km access, CVaR (200 Monte Carlo scenarios)",),
    ]
    fig, ax = plt.subplots(figsize=(8, 7.2))
    ax.set_xlim(0, 3); ax.set_ylim(-0.3, len(adimlar)); ax.axis("off")
    for i, satir in enumerate(adimlar):
        y = len(adimlar) - 1 - i + 0.1
        n = len(satir)
        for j, metin in enumerate(satir):
            g = 2.7 / n
            x = 0.15 + j * g
            vurgu = "Hybrid" in metin
            ax.add_patch(FancyBboxPatch((x + 0.04, y), g - 0.08, 0.62, boxstyle="round,pad=0.02,rounding_size=0.06",
                                        fc="#fdf3dc" if vurgu else "#eef4fc", ec=RENK["Hibrit"] if vurgu else RENK["GA"], lw=1.2))
            ax.text(x + g / 2, y + 0.31, metin, ha="center", va="center", fontsize=9, color=METIN)
        if i < len(adimlar) - 1:
            ax.annotate("", xy=(1.5, y - 0.28), xytext=(1.5, y - 0.02),
                        arrowprops=dict(arrowstyle="-|>", color=METIN2, lw=1.2))
    fig.savefig(GORSEL / "Figure1_Flowchart.png"); plt.close(fig)


# ---------------------------------------------------------------- Şekil 2: harita
def harita():
    veri = np.load(KOK / "veri" / "ornekler" / "kucuk.npz")
    pr = alg.Problem(veri)
    m = alg.kesin(pr)[0]
    atama, _, _ = alg.hibrit(pr, tohum=0, milp_cozum=m)
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 6.4), sharex=True, sharey=True, constrained_layout=True)
    for ax in axs:
        ax.set_aspect(1 / np.cos(np.radians(41.0))); ax.grid(False)
        ax.set_xlabel("Longitude"); ax.tick_params(labelsize=8)
    axs[0].set_ylabel("Latitude")
    # (a) örnek: bloklar renk = mahalle hasar düzeyi, alanlar boyut = kapasite
    h = veri["p"].mean(axis=1)
    sc = axs[0].scatter(veri["b_lon"], veri["b_lat"], c=h, cmap="Blues", s=10, vmin=h.min() - 0.1, label="Demand block (1000 people)")
    axs[0].scatter(veri["a_lon"], veri["a_lat"], s=np.clip(veri["kap"] / 400, 6, 300), facecolors="none",
                   edgecolors=RENK["SA"], linewidths=0.9, label="Candidate assembly area (size = capacity)")
    axs[0].set_title("(a) Demand blocks and candidate areas", fontsize=9, color=METIN, loc="left")
    axs[0].legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=8, frameon=False)
    cb = fig.colorbar(sc, ax=axs[0], shrink=0.6, location="left", pad=0.12); cb.set_label("Mean road-blockage probability", fontsize=8)
    # (b) hibrit çözümün atamaları
    for b in range(pr.B):
        k = atama[b]
        if k < pr.K:
            j = pr.aday[b, k]
            axs[1].plot([veri["b_lon"][b], veri["a_lon"][j]], [veri["b_lat"][b], veri["a_lat"][j]],
                        color=RENK["GA"], lw=0.5, alpha=0.5)
    kars = atama == pr.K
    axs[1].scatter(veri["b_lon"][~kars], veri["b_lat"][~kars], s=6, color=RENK["GA"], label="Assigned block")
    axs[1].scatter(veri["b_lon"][kars], veri["b_lat"][kars], s=14, marker="x", color="#d03b3b",
                   label="Unmet block (outside district)")
    yuk = pr.yukler(atama)
    kul = yuk > 0
    axs[1].scatter(veri["a_lon"][kul], veri["a_lat"][kul], s=np.clip(veri["kap"][kul] / 400, 6, 300),
                   facecolors="none", edgecolors=RENK["SA"], linewidths=0.9, label="Used area")
    axs[1].set_title("(b) Hybrid solution: assignments", fontsize=9, color=METIN, loc="left")
    axs[1].legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=8, frameon=False)
    fig.savefig(GORSEL / "Figure2_Avcilar_Map.png"); plt.close(fig)


# ---------------------------------------------------------------- Şekil 3: yakınsama
def yakinsama(ad="orta"):
    o = V[ad]; alt = o["sonuc"]["MILP"]["alt_sinir"]
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    for isim in ALG:
        g = np.array(o["sonuc"][isim]["gecmisler"][0])
        x = np.linspace(0, 1, len(g))
        ax.plot(x, sapma(g, alt), color=RENK[isim], lw=2, label=ETIKET[isim])
        ax.annotate(ETIKET[isim].split(" (")[0], (1.0, sapma(g[-1], alt)), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=8, color=METIN2)
    acg = o["sonuc"]["Acgozlu"]["maliyetler"][0]
    ax.axhline(sapma(acg, alt), color=NOTR, lw=1.2, ls="--")
    ax.text(0.01, sapma(acg, alt), " Greedy baseline", va="bottom", fontsize=8, color=METIN2)
    ax.set_xlabel("Normalized search progress"); ax.set_ylabel("Gap to lower bound (%)")
    ax.set_xlim(0, 1.18); ax.set_ylim(bottom=0)
    ax.legend(loc="center right", bbox_to_anchor=(0.86, 0.32), fontsize=8, frameon=False)
    fig.savefig(GORSEL / "Figure3_Convergence.png"); plt.close(fig)


# ---------------------------------------------------------------- Şekil 4: örnek boyutuna göre sapma
def sapma_cubuk():
    ornekler = list(V.keys())
    fig, ax = plt.subplots(figsize=(8, 4.3))
    w = 0.19
    for i, isim in enumerate(ALG):
        ort, std = [], []
        for ad in ornekler:
            alt = V[ad]["sonuc"]["MILP"]["alt_sinir"]
            s = sapma(V[ad]["sonuc"][isim]["maliyetler"], alt)
            ort.append(s.mean()); std.append(s.std())
        x = np.arange(len(ornekler)) + (i - 1.5) * w
        ax.bar(x, ort, w - 0.03, yerr=std, color=RENK[isim], label=ETIKET[isim], error_kw=dict(ecolor=METIN2, lw=0.8, capsize=2))
        for xi, v in zip(x, ort):
            ax.text(xi, v + 1, f"{v:.1f}", ha="center", va="bottom", fontsize=7, color=METIN2)
    for k, ad in enumerate(ornekler):
        alt = V[ad]["sonuc"]["MILP"]["alt_sinir"]
        s = sapma(V[ad]["sonuc"]["Acgozlu"]["maliyetler"][0], alt)
        ax.plot([k - 0.45, k + 0.45], [s, s], color=NOTR, ls="--", lw=1.2, label="Greedy baseline" if k == 0 else None)
    ax.set_xticks(range(len(ornekler)), [ORNEK_AD[a] for a in ornekler])
    ax.set_ylabel("Mean gap to lower bound (%)")
    ax.legend(fontsize=8, frameon=False, ncol=2, loc="upper left")
    ax.set_ylim(0, ax.get_ylim()[1] * 1.15)
    fig.savefig(GORSEL / "Figure4_Gap_by_Instance.png"); plt.close(fig)


# ---------------------------------------------------------------- Şekil 5: dağılım (kutu grafiği)
def kutu(ad="orta"):
    o = V[ad]; alt = o["sonuc"]["MILP"]["alt_sinir"]
    fig, ax = plt.subplots(figsize=(7, 4))
    veri = [sapma(o["sonuc"][i]["maliyetler"], alt) for i in ALG]
    bp = ax.boxplot(veri, patch_artist=True, widths=0.5, medianprops=dict(color=METIN, lw=1.5))
    for p, isim in zip(bp["boxes"], ALG):
        p.set_facecolor(RENK[isim]); p.set_alpha(0.85); p.set_edgecolor(METIN2)
    for i, v in enumerate(veri, start=1):
        ax.scatter(np.full(len(v), i) + np.random.default_rng(i).uniform(-0.08, 0.08, len(v)), v, s=10, color=METIN, zorder=3)
    ax.set_xticks(range(1, len(ALG) + 1), [ETIKET[i].replace(" (proposed)", "\n(proposed)") for i in ALG], fontsize=8)
    ax.set_ylabel("Gap to lower bound (%)")
    fig.savefig(GORSEL / "Figure5_Boxplot.png"); plt.close(fig)


if __name__ == "__main__":
    akis(); harita(); yakinsama(); sapma_cubuk(); kutu()
    print("Figures:", sorted(p.name for p in GORSEL.glob("*.png")))
