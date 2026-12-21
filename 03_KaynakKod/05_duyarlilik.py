"""
05 - Duyarlılık analizleri
---------------------------
Varsayılan yapılandırmadan (K=40, U=10, blok=1000 kişi, kapasite çarpanı 1, κ=2, yerleşim tohumu 2026)
her seferinde tek bir parametre değiştirilir. Her yapılandırma için doğrusal MILP (alt sınır, MIP
boşluğu 0) ve önerilen hibrit MILP+SA (tek koşu, MILP süresi + 30 s bütçe) çalıştırılır.

  K      : 20, 40, 80, tümü (aday alan listesi uzunluğu)
  U      : 5, 10, 20 (karşılanamayan talep cezası, km eşdeğeri)
  blok   : 500, 1000, 2000 kişi (talep bloğu büyüklüğü)
  kap    : 0,8 / 1,0 / 1,2 (kullanılabilirlik oranlarının birlikte ölçeklenmesi)
  kappa  : 1, 2, 4 (kalabalık ağırlığı)
  tohum  : 2026, 1, 2, 3, 4 (blok konumlarının rastgele yerleşimi; yalnız küçük örnek)
  beta   : 0,15 / 0,30 / 0,45 (hasarlı mahallede yol kapanma ağırlığı)
  gamma  : 0,025 / 0,05 / 0,10 (km başına kapanma olasılığı)
  lambda : 1,5 / 2 / 3 (kapanan yolda mesafe çarpanı)

Çıktı: sonuclar/duyarlilik.json, sonuclar/duyarlilik.csv
Kullanım:  python 05_duyarlilik.py [isçi_sayısı] [parametre ...]
           (parametre verilirse yalnız onlar çalıştırılır ve mevcut duyarlilik.json ile birleştirilir)
"""
import csv
import importlib
import json
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import algoritmalar as alg

KOK = Path(__file__).parent
ORNEK = KOK / "veri" / "ornekler"
SONUC = KOK / "sonuclar"
ORNEKLER = ("kucuk", "orta", "buyuk")
EK_SURE = 30.0


def yapilandirmalar():
    g = []
    for ad in ORNEKLER:
        for K in (20, 40, 80, 10000):
            g.append(dict(ornek=ad, parametre="K", deger=K))
        for U in (5.0, 20.0):
            g.append(dict(ornek=ad, parametre="U", deger=U))
        for blok in (500, 2000):
            g.append(dict(ornek=ad, parametre="blok", deger=blok))
        for kap in (0.8, 1.2):
            g.append(dict(ornek=ad, parametre="kap", deger=kap))
        for kappa in (1.0, 4.0):
            g.append(dict(ornek=ad, parametre="kappa", deger=kappa))
        for beta in (0.15, 0.45):
            g.append(dict(ornek=ad, parametre="beta", deger=beta))
        for gamma in (0.025, 0.10):
            g.append(dict(ornek=ad, parametre="gamma", deger=gamma))
        for lam in (1.5, 3.0):
            g.append(dict(ornek=ad, parametre="lambda", deger=lam))
    for tohum in (1, 2, 3, 4):
        g.append(dict(ornek="kucuk", parametre="tohum", deger=tohum))
    return g


VARSAYILAN = dict(BETA=0.30, GAMMA=0.05, LAMBDA=2.0)


def veri_uret(ad, tohum=None, blok=None, **sabit):
    """sabit: 02_ornek_olustur modül sabitlerinin geçici değerleri (BETA, GAMMA, LAMBDA)."""
    oo = importlib.import_module("02_ornek_olustur")
    for k, v in {**VARSAYILAN, **sabit}.items():
        setattr(oo, k, v)
    gecici = tempfile.mkdtemp()
    senaryo, poligonlar, alanlar, nufus = oo.yukle()
    oo.ornek_olustur(ad, oo.ORNEKLER[ad], senaryo, poligonlar, alanlar, nufus,
                     tohum=tohum if tohum is not None else oo.TOHUM,
                     blok_kisi=blok if blok is not None else oo.BLOK_KISI, cikti=gecici)
    return np.load(Path(gecici) / f"{ad}.npz")


def calistir(y):
    ad, par, deger = y["ornek"], y["parametre"], y["deger"]
    alg.KAPPA = float(deger) if par == "kappa" else 2.0   # süreç yeniden kullanıldığında varsayılana dön
    if par in ("blok", "tohum"):
        veri = veri_uret(ad, **{par: int(deger)})
    elif par in ("beta", "gamma", "lambda"):
        veri = veri_uret(ad, **{par.upper(): float(deger)})
    else:
        veri = np.load(ORNEK / f"{ad}.npz")
    kw = {}
    if par == "K":
        kw["K"] = int(deger)
    elif par == "U":
        kw["U"] = float(deger)
    elif par == "kap":
        kw["kap_carpani"] = float(deger)
    pr = alg.Problem(veri, **kw)
    atama, ms, _, durum, alt = alg.kesin(pr, sure_siniri=1200)
    d_milp = pr.detay(atama)
    h, hs, _ = alg.hibrit(pr, tohum=0, milp_cozum=atama, milp_sure=ms, sure=ms + EK_SURE)
    d = pr.detay(h)
    sonuc = dict(y, B=pr.B, J=pr.J, K_etkin=pr.K, milp_sure=ms, milp_durum=durum, alt_sinir=alt,
                 milp_maliyet=d_milp["maliyet"], milp_karsilanamayan=d_milp["karsilanamayan"],
                 hibrit_maliyet=d["maliyet"], karsilanamayan=d["karsilanamayan"], kapasite_asimi=d["kapasite_asimi"],
                 km1=d["km1_icinde_oran"], ort_km=d["ort_beklenen_km"], kalabalik=d["kalabalik"],
                 karsilanamayan_oran=d["karsilanamayan"] / pr.n.sum())
    print(f"{ad:6s} {par:6s}={deger:<7} B={pr.B} K={pr.K} MILP {ms:6.1f}s ({durum}) "
          f"hibrit={d['maliyet']:.0f} unmet={d['karsilanamayan']:.0f} aşım={d['kapasite_asimi']:.0f}", flush=True)
    return sonuc


def main(isci=4, secim=()):
    t0 = time.time()
    gorev = [y for y in yapilandirmalar() if not secim or y["parametre"] in secim]
    with ProcessPoolExecutor(max_workers=isci) as ex:
        sonuc = list(ex.map(calistir, gorev))
    SONUC.mkdir(exist_ok=True)
    yol = SONUC / "duyarlilik.json"
    if secim and yol.exists():
        eski = [r for r in json.load(open(yol, encoding="utf-8")) if r["parametre"] not in secim]
        sira = {(y["ornek"], y["parametre"], y["deger"]): i for i, y in enumerate(yapilandirmalar())}
        sonuc = sorted(eski + sonuc, key=lambda r: sira[(r["ornek"], r["parametre"], r["deger"])])
    json.dump(sonuc, open(SONUC / "duyarlilik.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(SONUC / "duyarlilik.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sonuc[0].keys()))
        w.writeheader(); w.writerows(sonuc)
    print(f"Bitti: {len(sonuc)} yapılandırma, {(time.time() - t0) / 60:.1f} dk")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4, tuple(sys.argv[2:]))
