"""
02 - Deney örneklerinin (instance) oluşturulması
-------------------------------------------------
İBB deprem senaryosu (talep + hasar), mahalle sınırları ve aday toplanma
alanlarını birleştirir; her örnek için talep bloklarını, aday alan listesini,
beklenen mesafe ve yol kapanma olasılığı matrislerini üretir.

Çıktı: veri/ornekler/<ad>.npz  ve  veri/ornekler/<ad>_ozet.json
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

KOK = Path(__file__).parent
VERI = KOK / "veri"
CIKTI = VERI / "ornekler"

ORNEKLER = {
    "kucuk": ["Avcılar"],
    "orta": ["Avcılar", "Zeytinburnu"],
    "buyuk": ["Avcılar", "Zeytinburnu", "Bakırköy"],
}
BLOK_KISI = 1000      # bir talep bloğundaki kişi sayısı
DOLANMA = 1.3         # kuş uçuşu -> yol mesafesi katsayısı
BETA = 0.30           # en ağır hasarlı mahallenin içinde yolun kapanma olasılığı (çıkış/varış)
GAMMA = 0.05          # ortalama hasarda, güzergâhın her km'si için ek kapanma olasılığı
LAMBDA = 2.0          # kapanan yolda mesafe çarpanı (alternatif güzergâh)
# mahalle nüfusu tahmini için ortalama kat sayısı (bina sayısı -> kat alanı göstergesi)
KAT_AGIRLIK = {"1-4 kat_arasi": 2.5, "5-9 kat_arasi": 7.0, "9-19 kat_arasi": 14.0}
TOHUM = 2026
# Hasar düzeyi normalizasyonu: İstanbul genelindeki en yüksek ağır hasarlı bina sayısı (959 mahalle).
# Böylece aynı mahallenin hasar düzeyi her örnekte aynıdır (hakem önerisi).

TR_BUYUK = str.maketrans("abcçdefgğhıijklmnoöprsştuüvyzâîû", "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZAİU")


def normal(ad: str) -> str:
    ad = ad.translate(TR_BUYUK).upper()
    for ek in (" MAHALLESİ", " MAH.", " MAH"):
        ad = ad.replace(ek, "")
    ad = ad.replace(" ", "")
    # İBB ve OpenStreetMap arasındaki isim farkları
    return {"BEŞTELSİZ": "TELSİZ", "ŞENLİK": "ŞENLİKKÖY"}.get(ad, ad)


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp, dl = p2 - p1, np.radians(lon2 - lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))


def dis_halkalar(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    return [poly[0] for poly in geom["coordinates"]]


def icinde_mi(x, y, halka):
    ic = False
    j = len(halka) - 1
    for i in range(len(halka)):
        xi, yi = halka[i]
        xj, yj = halka[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-15) + xi:
            ic = not ic
        j = i
    return ic


def poligonda_nokta(rng, halkalar, n):
    tum = [p for h in halkalar for p in h]
    xs, ys = [p[0] for p in tum], [p[1] for p in tum]
    noktalar = []
    deneme = 0
    while len(noktalar) < n and deneme < 20000:
        deneme += 1
        x, y = rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys))
        if any(icinde_mi(x, y, h) for h in halkalar):
            noktalar.append((y, x))  # (lat, lon)
    while len(noktalar) < n:  # güvenlik: merkez noktası
        noktalar.append((sum(ys) / len(ys), sum(xs) / len(xs)))
    return noktalar


def yukle():
    senaryo = {}
    with open(VERI / "ibb_deprem_senaryosu_mahalle.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            senaryo[(normal(r["ilce_adi"]), normal(r["mahalle_adi"]))] = r
    g = json.load(open(VERI / "istanbul_mahalle_sinirlari.geojson", encoding="utf-8"))
    poligonlar = {}
    for ft in g["features"]:
        if not ft.get("geometry") or ft["geometry"]["type"] not in ("Polygon", "MultiPolygon"):
            continue
        parca = ft["properties"].get("display_name", "").split(", ")
        if len(parca) < 2:
            continue
        poligonlar[(normal(parca[1]), normal(parca[0]))] = dis_halkalar(ft["geometry"])
    alanlar = list(csv.DictReader(open(VERI / "aday_toplanma_alanlari.csv", encoding="utf-8")))

    # Mahalle nüfusu: ilçe nüfusu (2024), kat ağırlıklı bina sayısı payına göre dağıtılır
    ilce_nufus = {normal(r["ilce"]): int(r["nufus_2024"])
                  for r in csv.DictReader(open(VERI / "ibb_ilce_nufus_2024.csv", encoding="utf-8"))}
    agirlik = {}
    for r in csv.DictReader(open(VERI / "ibb_mahalle_bina_sayilari_2017.csv", encoding="utf-8"), delimiter=";"):
        agirlik[(normal(r["ilce_adi"]), normal(r["mahalle_adi"]))] = sum(
            int(r[k] or 0) * w for k, w in KAT_AGIRLIK.items())
    ilce_top = {}
    for (ilce, _), w in agirlik.items():
        ilce_top[ilce] = ilce_top.get(ilce, 0) + w
    nufus = {k: int(round(ilce_nufus.get(k[0], 0) * w / ilce_top[k[0]])) for k, w in agirlik.items() if ilce_top[k[0]]}
    return senaryo, poligonlar, alanlar, nufus


def istanbul_maks_agir(senaryo):
    return max(int(r["cok_agir_hasarli_bina_sayisi"]) + int(r["agir_hasarli_bina_sayisi"]) for r in senaryo.values())


def ornek_olustur(ad, ilceler, senaryo, poligonlar, alanlar, nufus, tohum=TOHUM, blok_kisi=BLOK_KISI, cikti=None):
    """tohum ve blok_kisi duyarlılık analizinde değiştirilir; cikti verilirse oraya yazılır."""
    rng = np.random.default_rng(tohum)
    ilce_n = {normal(i) for i in ilceler}

    # --- mahalleler ---
    mahalleler = []
    eslesmeyen = []
    for (ilce, mah), r in senaryo.items():
        if ilce not in ilce_n:
            continue
        if (ilce, mah) not in poligonlar:
            eslesmeyen.append(f"{ilce}/{mah}")
            continue
        halkalar = poligonlar[(ilce, mah)]
        tum = [p for h in halkalar for p in h]
        agir = int(r["cok_agir_hasarli_bina_sayisi"]) + int(r["agir_hasarli_bina_sayisi"])
        mahalleler.append(dict(ilce=ilce, ad=mah, talep=nufus.get((ilce, mah), 0), barinma=int(r["gecici_barinma"]),
                               agir=agir, halkalar=halkalar,
                               lat=sum(p[1] for p in tum) / len(tum), lon=sum(p[0] for p in tum) / len(tum)))
    maks_agir = istanbul_maks_agir(senaryo)
    for m in mahalleler:
        m["h"] = m["agir"] / maks_agir
    h_ort = float(np.mean([m["h"] for m in mahalleler]))

    # --- talep blokları ---
    bloklar = []  # (lat, lon, kisi, mahalle_idx)
    for mi, m in enumerate(mahalleler):
        tam, kalan = divmod(m["talep"], blok_kisi)
        boyutlar = [blok_kisi] * tam + ([kalan] if kalan >= 100 else [])
        if kalan and kalan < 100 and boyutlar:
            boyutlar[-1] += kalan
        for (lat, lon), n in zip(poligonda_nokta(rng, m["halkalar"], len(boyutlar)), boyutlar):
            bloklar.append((lat, lon, n, mi))

    # --- toplanma alanları ---
    A = [a for a in alanlar if normal(a["ilce"]) in ilce_n]
    a_lat = np.array([float(a["lat"]) for a in A])
    a_lon = np.array([float(a["lon"]) for a in A])
    kap = np.array([int(a["kapasite"]) for a in A])
    m_lat = np.array([m["lat"] for m in mahalleler])
    m_lon = np.array([m["lon"] for m in mahalleler])
    # her alanın bulunduğu mahalle (en yakın mahalle merkezi) -> hasar düzeyi
    a_mah = np.array([int(np.argmin(haversine_km(la, lo, m_lat, m_lon))) for la, lo in zip(a_lat, a_lon)])
    h = np.array([m["h"] for m in mahalleler])

    b_lat = np.array([b[0] for b in bloklar])
    b_lon = np.array([b[1] for b in bloklar])
    n_b = np.array([b[2] for b in bloklar])
    b_mah = np.array([b[3] for b in bloklar])

    d = DOLANMA * haversine_km(b_lat[:, None], b_lon[:, None], a_lat[None, :], a_lon[None, :])
    p = 1 - (1 - BETA * h[b_mah])[:, None] * (1 - BETA * h[a_mah])[None, :] * (1 - GAMMA * h_ort / max(h_ort, 1e-9)) ** d
    ed = d * (1 + p * (LAMBDA - 1))

    hedef = Path(cikti) if cikti else CIKTI
    hedef.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(hedef / f"{ad}.npz", d=d, p=p, ed=ed, n=n_b, kap=kap, b_lat=b_lat, b_lon=b_lon,
                        a_lat=a_lat, a_lon=a_lon, b_mah=b_mah, lam=LAMBDA)
    ozet = dict(ad=ad, ilceler=ilceler, mahalle=len(mahalleler), blok=len(bloklar), alan=len(A),
                toplam_talep=int(n_b.sum()), toplam_kapasite=int(kap.sum()),
                kapasite_orani=round(float(kap.sum() / n_b.sum()), 3), eslesmeyen_mahalleler=eslesmeyen,
                hasar_normalizasyon_maks=int(maks_agir), h_maks_ornek=round(float(h.max()), 3),
                gecici_barinma=int(sum(m["barinma"] for m in mahalleler)),
                yakin20_ort_mesafe_km=round(float(np.take_along_axis(d, np.argsort(ed, 1)[:, :20], 1).mean()), 3),
                yakin20_ort_kapanma_olasiligi=round(float(np.take_along_axis(p, np.argsort(ed, 1)[:, :20], 1).mean()), 3))
    json.dump(ozet, open(hedef / f"{ad}_ozet.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return ozet


def main():
    senaryo, poligonlar, alanlar, nufus = yukle()
    for ad, ilceler in ORNEKLER.items():
        o = ornek_olustur(ad, ilceler, senaryo, poligonlar, alanlar, nufus)
        print(json.dumps(o, ensure_ascii=False))


if __name__ == "__main__":
    main()
