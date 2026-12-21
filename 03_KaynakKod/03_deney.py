"""
03 - Deneylerin çalıştırılması
-------------------------------
Aşama 1 (her örnek için bir kez): naif en yakın, açgözlü, doğrusal MILP (kalabalık terimsiz,
         MIP boşluğu 0, dual sınır) ve dış yaklaşım (OA) ile kalabalık terimini de içeren kesin çözüm.
Aşama 2: GA, SA, ACO ve MILP ile başlatılan hibritler (MILP+SA önerilen, MILP+GA, MILP+ACO);
         her biri 10 bağımsız koşu (tohum 0-9) ve EŞİT duvar saati bütçesiyle. Bütçe örnek başına
         T = MILP süresi + EK_SURE saniyedir; hibritlerde MILP süresi bütçeye dahildir.
Aşama 3: özet, Wilcoxon işaretli sıra testi (tohuma göre eşli) ve Friedman testi.
Sonuçlar sonuclar/sonuclar.json dosyasına yazılır.

Kullanım:  python 03_deney.py [isçi_sayısı]
"""
import json
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import algoritmalar as alg

KOK = Path(__file__).parent
ORNEK = KOK / "veri" / "ornekler"
SONUC = KOK / "sonuclar"
ORNEKLER = ("kucuk", "orta", "buyuk")
KOSU = 10
EK_SURE = 30.0      # saniye; tüm stokastik yöntemler için ortak bütçe = MILP süresi + EK_SURE
STOKASTIK = {"GA": alg.genetik, "SA": alg.tavlama, "ACO": alg.karinca,
             "MILP+GA": alg.hibrit_ga, "MILP+ACO": alg.hibrit_aco, "Hibrit": alg.hibrit}


def problem(ad):
    return alg.Problem(np.load(ORNEK / f"{ad}.npz"))


def asama1(ad):
    pr = problem(ad)
    r = {}
    for isim, f in (("Naif", alg.naif_en_yakin), ("Acgozlu", alg.acgozlu)):
        atama, sure, gecmis = f(pr)
        r[isim] = dict(maliyetler=[pr.maliyet(atama)], sureler=[sure], detay=pr.detay(atama),
                       dayaniklilik=pr.senaryo_dayaniklilik(atama))
    atama, sure, _, durum, alt = alg.kesin(pr)
    r["MILP"] = dict(maliyetler=[pr.maliyet(atama)], sureler=[sure], durum=durum, alt_sinir=alt,
                     detay=pr.detay(atama), dayaniklilik=pr.senaryo_dayaniklilik(atama), atama=atama.tolist())
    atama, sure, gecmis, alt_oa, ust_oa, turlar = alg.kesin_dis_yaklasim(pr)
    r["OA"] = dict(maliyetler=[pr.maliyet(atama)], sureler=[sure], alt_sinir=alt_oa, ust_sinir=ust_oa,
                   turlar=turlar, gecmis=gecmis, detay=pr.detay(atama), dayaniklilik=pr.senaryo_dayaniklilik(atama))
    print(f"[{ad}] MILP {r['MILP']['sureler'][0]:.1f} s, LB0={r['MILP']['alt_sinir']:.0f} | "
          f"OA {sure:.1f} s, LB={alt_oa:.0f}, UB={ust_oa:.0f}", flush=True)
    return ad, dict(B=pr.B, J=pr.J, talep=float(pr.n.sum()), kapasite=float(pr.kap.sum()), sonuc=r)


def kosu(gorev):
    ad, isim, tohum, butce, milp_atama, milp_sure = gorev
    pr = problem(ad)
    f = STOKASTIK[isim]
    if isim.startswith("MILP+") or isim == "Hibrit":
        atama, sure, gecmis = f(pr, tohum=tohum, milp_cozum=np.array(milp_atama), milp_sure=milp_sure, sure=butce)
    else:
        atama, sure, gecmis = f(pr, tohum=tohum, sure=butce)
    return ad, isim, tohum, dict(maliyet=pr.maliyet(atama), sure=sure, gecmis=gecmis, detay=pr.detay(atama),
                                 dayaniklilik=pr.senaryo_dayaniklilik(atama, tohum=tohum))


def istatistik(o):
    from scipy.stats import friedmanchisquare, wilcoxon
    yontem = list(STOKASTIK)
    M = {i: np.array(o["sonuc"][i]["maliyetler"]) for i in yontem}
    eniyi = min(yontem, key=lambda i: M[i].mean())
    w = {}
    for i in yontem:
        if i == eniyi:
            continue
        fark = M[i] - M[eniyi]
        w[i] = float(wilcoxon(M[i], M[eniyi]).pvalue) if np.any(fark != 0) else 1.0
    fr = friedmanchisquare(*[M[i] for i in yontem])
    return dict(en_iyi=eniyi, wilcoxon_p=w, friedman_chi2=float(fr.statistic), friedman_p=float(fr.pvalue))


def main(isci=6):
    SONUC.mkdir(exist_ok=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=min(isci, len(ORNEKLER))) as ex:
        tum = dict(ex.map(asama1, ORNEKLER))
    tum = {ad: tum[ad] for ad in ORNEKLER}
    gorevler = []
    for ad in ORNEKLER:
        m = tum[ad]["sonuc"]["MILP"]
        butce = float(np.ceil((m["sureler"][0] + EK_SURE) / 10) * 10)
        tum[ad]["butce_s"] = butce
        for isim in STOKASTIK:
            for tohum in range(KOSU):
                gorevler.append((ad, isim, tohum, butce, m["atama"], m["sureler"][0]))
    print(f"Aşama 2: {len(gorevler)} koşu, {isci} işçi", flush=True)
    sonuc = {}
    with ProcessPoolExecutor(max_workers=isci) as ex:
        for ad, isim, tohum, r in ex.map(kosu, gorevler):
            sonuc.setdefault((ad, isim), {})[tohum] = r
    for (ad, isim), d in sonuc.items():
        rs = [d[t] for t in sorted(d)]
        m = [r["maliyet"] for r in rs]
        i = int(np.argmin(m))
        tum[ad]["sonuc"][isim] = dict(maliyetler=m, sureler=[r["sure"] for r in rs],
                                      gecmisler=[r["gecmis"] for r in rs], detay=rs[i]["detay"],
                                      detaylar=[r["detay"] for r in rs], dayaniklilik=rs[i]["dayaniklilik"])
    for ad in ORNEKLER:
        tum[ad]["istatistik"] = istatistik(tum[ad])
        tum[ad]["sonuc"]["MILP"].pop("atama", None)
    import scipy
    tum["_ortam"] = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__,
                         cozucu="HiGHS (scipy.optimize.milp)", isletim=platform.platform(),
                         islemci=platform.processor(), cekirdek=os.cpu_count(), isci=isci,
                         toplam_sure_dk=round((time.time() - t0) / 60, 1))
    json.dump(tum, open(SONUC / "sonuclar.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Bitti:", tum["_ortam"])


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 6)
