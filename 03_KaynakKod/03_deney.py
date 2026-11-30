"""
03 - Deneylerin çalıştırılması
-------------------------------
Her örnek için: naif en yakın, açgözlü, kesin çözüm (1 kez) ve GA / SA / ACO
(10 bağımsız koşu, sabit tohumlar). Sonuçlar sonuclar/ klasörüne yazılır.
"""
import json
import sys
from pathlib import Path

import numpy as np

import algoritmalar as alg

KOK = Path(__file__).parent
ORNEK = KOK / "veri" / "ornekler"
SONUC = KOK / "sonuclar"
KOSU = 10
METASEZGISEL = {"GA": alg.genetik, "SA": alg.tavlama, "ACO": alg.karinca}


def main(ornekler=("kucuk", "orta", "buyuk")):
    SONUC.mkdir(exist_ok=True)
    tum = {}
    for ad in ornekler:
        pr = alg.Problem(np.load(ORNEK / f"{ad}.npz"))
        print(f"\n=== {ad}: {pr.B} blok, {pr.J} alan, toplam talep {int(pr.n.sum())}, kapasite {int(pr.kap.sum())}")
        r = {}
        for isim, f in (("Naif", alg.naif_en_yakin), ("Acgozlu", alg.acgozlu)):
            atama, sure, gecmis = f(pr)
            r[isim] = dict(maliyetler=[pr.maliyet(atama)], sureler=[sure], detay=pr.detay(atama),
                           dayaniklilik=pr.senaryo_dayaniklilik(atama))
            print(f"  {isim:8s} maliyet={r[isim]['maliyetler'][0]:.0f}")
        atama, sure, _, durum, alt = alg.kesin(pr)
        r["MILP"] = dict(maliyetler=[pr.maliyet(atama)], sureler=[sure], durum=durum, alt_sinir=alt,
                         detay=pr.detay(atama), dayaniklilik=pr.senaryo_dayaniklilik(atama))
        print(f"  MILP     maliyet={r['MILP']['maliyetler'][0]:.0f}  alt sınır={alt:.0f} ({durum}, {sure:.1f} sn)")
        milp_atama, milp_sure = atama, sure
        for isim, f in list(METASEZGISEL.items()) + [("Hibrit", alg.hibrit)]:
            maliyetler, sureler, gecmisler, detaylar, dayan = [], [], [], [], []
            for tohum in range(KOSU):
                if isim == "Hibrit":   # MILP bir kez çözülür; süresi hibritin süresine eklenir
                    atama, sure, gecmis = f(pr, tohum=tohum, milp_cozum=milp_atama)
                    sure += milp_sure
                else:
                    atama, sure, gecmis = f(pr, tohum=tohum)
                maliyetler.append(pr.maliyet(atama))
                sureler.append(sure)
                gecmisler.append([float(g) for g in gecmis])
                detaylar.append(pr.detay(atama))
                dayan.append(pr.senaryo_dayaniklilik(atama, tohum=tohum))
            r[isim] = dict(maliyetler=maliyetler, sureler=sureler, gecmisler=gecmisler,
                           detay=detaylar[int(np.argmin(maliyetler))], dayaniklilik=dayan[int(np.argmin(maliyetler))])
            print(f"  {isim:8s} en iyi={min(maliyetler):.0f} ort={np.mean(maliyetler):.0f} "
                  f"std={np.std(maliyetler):.0f} süre={np.mean(sureler):.1f} sn")
        tum[ad] = dict(B=pr.B, J=pr.J, talep=float(pr.n.sum()), kapasite=float(pr.kap.sum()), sonuc=r)
        json.dump(tum, open(SONUC / "sonuclar.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(tuple(sys.argv[1:]) or ("kucuk", "orta", "buyuk"))
