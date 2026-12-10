"""
01 - Aday toplanma alanlarının OpenStreetMap'ten çekilmesi
-----------------------------------------------------------
Pilot ilçelerdeki açık alanlar (park, oyun alanı, spor sahası, okul/üniversite
bahçesi) ve OSM'de AFAD etiketli toplanma noktaları çekilir. Her poligonun alanı
hesaplanır ve kişi başı 1,5 m² standardı (JICA, 2002; Uyar ve Töre, 2023) ile
kapasite tahmin edilir.

Kapasite = alan (m²) x kullanılabilirlik oranı / 1,5

Çıktı: veri/aday_toplanma_alanlari.csv
Not: İBB'nin resmî toplanma alanı listesi elde edildiğinde bu dosya onunla
değiştirilecektir (aynı sütunlar: ilce, ad, tur, lat, lon, alan_m2, kapasite).
"""
import csv
import json
import math
import subprocess
import time
from pathlib import Path

ILCELER = ["Avcılar", "Bakırköy", "Zeytinburnu"]
KISI_BASI_M2 = 1.5          # JICA (2002) toplanma alanı standardı (Uyar ve Töre, 2023)
MIN_ALAN_M2 = 400           # çok küçük alanlar elenir
KULLANILABILIRLIK = {       # alanın ne kadarının insan toplanmasına uygun olduğu (varsayım)
    "assembly_point": 0.9,
    "park": 0.7,
    "playground": 0.9,
    "pitch": 0.9,
    "sports_centre": 0.6,
    "stadium": 0.6,
    "school": 0.4,
    "university": 0.4,
    "college": 0.4,
}
SUNUCULAR = [
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
VERI = Path(__file__).parent / "veri"


def overpass(sorgu: str) -> dict:
    """Sırayla sunucuları dener, yoğunlukta bekleyip tekrar dener."""
    # İstekler sistemdeki curl aracıyla gönderilir
    for deneme in range(4):
        for url in SUNUCULAR:
            try:
                cikti = subprocess.run(
                    ["curl", "-s", "--max-time", "150", "-A", "yzp-proje/1.0", "--data-urlencode", f"data={sorgu}", url],
                    capture_output=True, text=True, check=True).stdout
                return json.loads(cikti)
            except Exception as e:  # sunucu meşgul / zaman aşımı
                print(f"  {url.split('/')[2]} başarısız: {type(e).__name__}", flush=True)
        bekle = 15 * (2 ** deneme)
        print(f"  {bekle} sn bekleniyor...")
        time.sleep(bekle)
    raise RuntimeError("Overpass sunucularına ulaşılamadı")


def poligon_alani_m2(koordinatlar) -> float:
    """Küçük alanlar için eşdikdörtgen izdüşümle shoelace formülü."""
    if len(koordinatlar) < 3:
        return 0.0
    lat0 = math.radians(sum(p["lat"] for p in koordinatlar) / len(koordinatlar))
    R = 6371000.0
    xy = [(math.radians(p["lon"]) * R * math.cos(lat0), math.radians(p["lat"]) * R) for p in koordinatlar]
    a = 0.0
    for (x1, y1), (x2, y2) in zip(xy, xy[1:] + xy[:1]):
        a += x1 * y2 - x2 * y1
    return abs(a) / 2


def main():
    satirlar = []
    for ilce in ILCELER:
        print(f"{ilce} çekiliyor...")
        sorgu = f"""
        [out:json][timeout:120];
        area["name"="{ilce}"]["boundary"="administrative"]["admin_level"="6"]->.a;
        (
          way(area.a)["leisure"~"^(park|playground|pitch|sports_centre|stadium)$"];
          way(area.a)["amenity"~"^(school|university|college)$"];
          nwr(area.a)["emergency"="assembly_point"];
        );
        out geom tags;
        """
        sonuc = overpass(sorgu)
        for el in sonuc["elements"]:
            t = el.get("tags", {})
            tur = "assembly_point" if t.get("emergency") == "assembly_point" else (t.get("leisure") or t.get("amenity"))
            if el["type"] == "way" and "geometry" in el:
                g = el["geometry"]
                alan = poligon_alani_m2(g)
                lat = sum(p["lat"] for p in g) / len(g)
                lon = sum(p["lon"] for p in g) / len(g)
            elif el["type"] == "node":
                alan, lat, lon = 2000.0, el["lat"], el["lon"]  # nokta etiketli AFAD alanı: varsayılan 2000 m²
            else:
                continue
            if alan < MIN_ALAN_M2:
                continue
            kapasite = int(alan * KULLANILABILIRLIK.get(tur, 0.5) / KISI_BASI_M2)
            satirlar.append([ilce, t.get("name", ""), tur, round(lat, 6), round(lon, 6), round(alan), kapasite, f"{el['type']}/{el['id']}"])
        print(f"  {sum(1 for s in satirlar if s[0] == ilce)} aday alan")
        time.sleep(5)

    VERI.mkdir(exist_ok=True)
    with open(VERI / "aday_toplanma_alanlari.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ilce", "ad", "tur", "lat", "lon", "alan_m2", "kapasite", "osm_id"])
        w.writerows(satirlar)
    print(f"Toplam {len(satirlar)} aday alan kaydedildi.")


if __name__ == "__main__":
    main()
