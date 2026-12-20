# Kaynak Kod / Source Code

[Türkçe](#türkçe) | [English](#english)

---

## Türkçe

### Kurulum
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```
Bildirideki sonuçlar Python 3.14.0 ile, `requirements.txt` dosyasındaki sürümlerle üretilmiştir.

### Çalıştırma sırası
| Adım | Komut | Çıktı |
|---|---|---|
| 1 | `.venv/bin/python 01_osm_aday_alanlar.py` | `veri/aday_toplanma_alanlari.csv` (OpenStreetMap; internet gerekir) |
| 2 | `.venv/bin/python 02_ornek_olustur.py` | `veri/ornekler/{kucuk,orta,buyuk}.npz` |
| 3 | `.venv/bin/python 03_deney.py` | `sonuclar/sonuclar.json` (~10 dk) |
| 4 | `.venv/bin/python 04_grafikler.py` | `../04_Gorseller/*.png` (Türkçe şekiller), `sonuclar/tablo1.md` |
| 4b | `.venv/bin/python 04b_grafikler_en.py` | `../04_Gorseller/EN/*.png` (bildirideki İngilizce şekiller) |

> **Bildirideki sonuçları yeniden üretmek için 1. adımı atlayın.** OpenStreetMap verisi zamanla değiştiği için 1. adım bugün çalıştırılırsa farklı aday alanlar gelebilir. Bildirideki sonuçlar depodaki `veri/aday_toplanma_alanlari.csv` dosyasıyla üretilmiştir. Adım 2'den başlamak yeterlidir.

Algoritmalar `algoritmalar.py` içindedir: naif en yakın, açgözlü, GA, SA, ACO, MILP (alt sınır) ve önerilen hibrit MILP+SA.

### Deney düzeni
- Rastgele yöntemler (GA, SA, ACO, hibrit) her örnek için 10 bağımsız kez çalıştırılır (tohumlar 0–9).
- Deneyler tek iş parçacığında çalıştırılmıştır. Süreler donanıma göre değişebilir.
- Alt sınır: kalabalık etkisi olmayan doğrusal modelin MILP optimumu (SciPy `milp`, HiGHS çözücüsü).
- `sonuclar/tablo1.md`, bildirideki Tablo 1'e karşılık gelir.

### Veri kaynakları (`veri/`)
| Dosya | Kaynak |
|---|---|
| `ibb_deprem_senaryosu_mahalle.csv` | İBB Açık Veri – Deprem Senaryosu Analiz Sonuçları |
| `ibb_ilce_nufus_2024.csv` | İBB Açık Veri – 2019–2024 Belediye Nüfusları |
| `ibb_mahalle_bina_sayilari_2017.csv` | İBB Açık Veri – 2017 Mahalle Bazlı Bina Sayıları |
| `istanbul_mahalle_sinirlari.geojson` | github.com/sahircansurmeli/istanbul-geojson (OSM, ODbL) |
| `aday_toplanma_alanlari.csv` | OpenStreetMap (Overpass API), © OpenStreetMap contributors, ODbL |

**Resmî toplanma alanı listesi elde edilirse:** `aday_toplanma_alanlari.csv` dosyasını aynı sütunlarla (`ilce, ad, tur, lat, lon, alan_m2, kapasite`) değiştirip 2–4. adımları yeniden çalıştırmak yeterlidir.

---

## English

### Installation
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```
The results in the paper were produced with Python 3.14.0 and the package versions in `requirements.txt`.

### Run order
| Step | Command | Output |
|---|---|---|
| 1 | `.venv/bin/python 01_osm_aday_alanlar.py` | `veri/aday_toplanma_alanlari.csv` (OpenStreetMap; needs internet) |
| 2 | `.venv/bin/python 02_ornek_olustur.py` | `veri/ornekler/{kucuk,orta,buyuk}.npz` (small, medium, large instances) |
| 3 | `.venv/bin/python 03_deney.py` | `sonuclar/sonuclar.json` (~10 min) |
| 4 | `.venv/bin/python 04_grafikler.py` | `../04_Gorseller/*.png` (Turkish figures), `sonuclar/tablo1.md` |
| 4b | `.venv/bin/python 04b_grafikler_en.py` | `../04_Gorseller/EN/*.png` (English figures used in the paper) |

> **To reproduce the paper, skip step 1.** OpenStreetMap data changes over time, so running step 1 today may return different candidate areas. The results in the paper were produced with the committed `veri/aday_toplanma_alanlari.csv`. Start from step 2.

The algorithms are in `algoritmalar.py`: naive nearest, greedy, GA, SA, ACO, MILP (lower bound) and the proposed hybrid MILP+SA.

### Experimental setup
- Stochastic methods (GA, SA, ACO, hybrid) are run 10 independent times per instance (seeds 0–9).
- Experiments were run on a single thread. Runtimes depend on hardware.
- Lower bound: MILP optimum of the crowding-free linear model (SciPy `milp`, HiGHS solver).
- `sonuclar/tablo1.md` corresponds to Table 1 of the paper (column headers are in Turkish).

### Data sources (`veri/`)
| File | Source |
|---|---|
| `ibb_deprem_senaryosu_mahalle.csv` | IMM Open Data – Earthquake Scenario Analysis Results |
| `ibb_ilce_nufus_2024.csv` | IMM Open Data – 2019–2024 Municipal Population |
| `ibb_mahalle_bina_sayilari_2017.csv` | IMM Open Data – 2017 Building Counts by Neighborhood |
| `istanbul_mahalle_sinirlari.geojson` | github.com/sahircansurmeli/istanbul-geojson (OSM, ODbL) |
| `aday_toplanma_alanlari.csv` | OpenStreetMap (Overpass API), © OpenStreetMap contributors, ODbL |

**If the official list of assembly areas becomes available:** replace `aday_toplanma_alanlari.csv` with a file that has the same columns (`ilce, ad, tur, lat, lon, alan_m2, kapasite` = district, name, type, latitude, longitude, area in m², capacity) and rerun steps 2–4.
