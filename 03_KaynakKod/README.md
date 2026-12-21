# Kaynak Kod / Source Code

[Türkçe](#türkçe) | [English](#english)

---

## Türkçe

### Kurulum
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```
Bildirideki sonuçlar Python 3.11.9 ile, `requirements.txt` dosyasındaki sürümlerle üretilmiştir. MILP modelleri SciPy'ın içindeki HiGHS 1.12.0 çözücüsüyle çözülür (SciPy ≥ 1.17).

### Çalıştırma sırası
| Adım | Komut | Çıktı |
|---|---|---|
| 1 | `.venv/bin/python 01_osm_aday_alanlar.py` | `veri/aday_toplanma_alanlari.csv` (OpenStreetMap; internet gerekir) |
| 2 | `.venv/bin/python 02_ornek_olustur.py` | `veri/ornekler/{kucuk,orta,buyuk}.npz` |
| 3 | `.venv/bin/python 03_deney.py 6` | `sonuclar/sonuclar.json` (6 paralel işçi; 8 çekirdekte ~55 dk) |
| 4 | `.venv/bin/python 05_duyarlilik.py 2` | `sonuclar/duyarlilik.{json,csv}` (~20 dk) |
| 5 | `.venv/bin/python 04_grafikler.py` | `../04_Gorseller/*.png` (Türkçe), `../04_Gorseller/en/*.png` (bildirideki İngilizce şekiller), `sonuclar/tablo1.md`, `istatistik.md`, `duyarlilik.md` |

Duyarlılık analizinde yalnızca bazı parametreleri çalıştırmak için örneğin `python 05_duyarlilik.py 4 beta gamma lambda`; sonuçlar mevcut dosyaya eklenir.

> **Bildirideki sonuçları yeniden üretmek için 1. adımı atlayın.** OpenStreetMap verisi zamanla değiştiği için 1. adım bugün çalıştırılırsa farklı aday alanlar gelebilir. Bildirideki sonuçlar depodaki `veri/aday_toplanma_alanlari.csv` dosyasıyla üretilmiştir. Adım 2'den başlamak yeterlidir.

Algoritmalar `algoritmalar.py` içindedir: naif en yakın, açgözlü, GA (onarım operatörlü), SA (taşıma + takas hamlesi), ACO, doğrusal MILP, dış yaklaşım MILP (kalabalık terimiyle kesin çözüm ve kanıtlanmış alt sınır), hibritler MILP+GA, MILP+ACO ve önerilen MILP+SA.

Hakem değerlendirmesinden sonra yapılan değişiklikler: [`DEGISIKLIKLER.md`](DEGISIKLIKLER.md).

### Deney düzeni
- Rastgele yöntemler (GA, SA, ACO ve hibritler) her örnek için 10 bağımsız kez çalıştırılır (tohumlar 0–9).
- Tüm rastgele yöntemlere eşit duvar saati bütçesi verilir: MILP süresi + 30 s, 10 s'ye yukarı yuvarlanır (küçük/orta/büyük: 90/110/70 s). Hibritlerde MILP süresi bütçeye dahildir.
- Her koşu tek iş parçacığında çalışır, 6 koşu paralel yürütülür (8 çekirdekli Intel işlemci, Windows 11). Süreler donanıma göre değişebilir; ortam bilgisi `sonuclar.json` içindeki `_ortam` alanındadır.
- Alt sınır: dış yaklaşım MILP'inin dual sınırı (SciPy `milp`, HiGHS çözücüsü, MIP göreli boşluğu 0).
- Yöntemler arası farklar Friedman ve tohuma göre eşli Wilcoxon testleriyle sınanır (`sonuclar/istatistik.md`).
- `sonuclar/tablo1.md` bildirideki Tablo 1'e, `sonuclar/duyarlilik.md` Tablo 2'nin tüm örnekler için hâline karşılık gelir.

### Veri kaynakları (`veri/`)
| Dosya | Kaynak |
|---|---|
| `ibb_deprem_senaryosu_mahalle.csv` | İBB Açık Veri – Deprem Senaryosu Analiz Sonuçları |
| `ibb_ilce_nufus_2024.csv` | İBB Açık Veri – 2019–2024 Belediye Nüfusları |
| `ibb_mahalle_bina_sayilari_2017.csv` | İBB Açık Veri – 2017 Mahalle Bazlı Bina Sayıları |
| `istanbul_mahalle_sinirlari.geojson` | github.com/sahircansurmeli/istanbul-geojson (OSM, ODbL) |
| `aday_toplanma_alanlari.csv` | OpenStreetMap (Overpass API), © OpenStreetMap contributors, ODbL |

**Resmî toplanma alanı listesi elde edilirse:** `aday_toplanma_alanlari.csv` dosyasını aynı sütunlarla (`ilce, ad, tur, lat, lon, alan_m2, kapasite`) değiştirip 2–5. adımları yeniden çalıştırmak yeterlidir.

---

## English

### Installation
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```
The results in the paper were produced with Python 3.11.9 and the package versions in `requirements.txt`. The MILP models are solved with HiGHS 1.12.0, which ships with SciPy (SciPy ≥ 1.17).

### Run order
| Step | Command | Output |
|---|---|---|
| 1 | `.venv/bin/python 01_osm_aday_alanlar.py` | `veri/aday_toplanma_alanlari.csv` (OpenStreetMap; needs internet) |
| 2 | `.venv/bin/python 02_ornek_olustur.py` | `veri/ornekler/{kucuk,orta,buyuk}.npz` (small, medium, large instances) |
| 3 | `.venv/bin/python 03_deney.py 6` | `sonuclar/sonuclar.json` (6 parallel workers; ~55 min on 8 cores) |
| 4 | `.venv/bin/python 05_duyarlilik.py 2` | `sonuclar/duyarlilik.{json,csv}` (sensitivity analysis; ~20 min) |
| 5 | `.venv/bin/python 04_grafikler.py` | `../04_Gorseller/*.png` (Turkish), `../04_Gorseller/en/*.png` (English figures used in the paper), `sonuclar/tablo1.md`, `istatistik.md`, `duyarlilik.md` |

To run the sensitivity analysis for selected parameters only, use e.g. `python 05_duyarlilik.py 4 beta gamma lambda`; the results are merged into the existing file.

> **To reproduce the paper, skip step 1.** OpenStreetMap data changes over time, so running step 1 today may return different candidate areas. The results in the paper were produced with the committed `veri/aday_toplanma_alanlari.csv`. Start from step 2.

The algorithms are in `algoritmalar.py`: naive nearest, greedy, GA (with a repair operator), SA (shift and swap moves), ACO, linear MILP, outer-approximation MILP (exact solution including the crowding term and a proven lower bound), the hybrids MILP+GA and MILP+ACO, and the proposed MILP+SA.

Changes made after peer review (in Turkish): [`DEGISIKLIKLER.md`](DEGISIKLIKLER.md).

### Experimental setup
- Stochastic methods (GA, SA, ACO and the hybrids) are run 10 independent times per instance (seeds 0–9).
- All stochastic methods get the same wall-clock budget: MILP time + 30 s, rounded up to 10 s (small/medium/large: 90/110/70 s). For the hybrids, the MILP time counts toward the budget.
- Each run uses a single thread and six runs are executed in parallel (8-core Intel processor, Windows 11). Runtimes depend on hardware; the environment is recorded in the `_ortam` field of `sonuclar.json`.
- Lower bound: dual bound of the outer-approximation MILP (SciPy `milp`, HiGHS solver, relative MIP gap 0).
- Differences between methods are tested with the Friedman test and seed-paired Wilcoxon tests (`sonuclar/istatistik.md`).
- `sonuclar/tablo1.md` corresponds to Table 1 of the paper and `sonuclar/duyarlilik.md` to Table 2 for all instances (column headers are in Turkish).

### Data sources (`veri/`)
| File | Source |
|---|---|
| `ibb_deprem_senaryosu_mahalle.csv` | IMM Open Data – Earthquake Scenario Analysis Results |
| `ibb_ilce_nufus_2024.csv` | IMM Open Data – 2019–2024 Municipal Population |
| `ibb_mahalle_bina_sayilari_2017.csv` | IMM Open Data – 2017 Building Counts by Neighborhood |
| `istanbul_mahalle_sinirlari.geojson` | github.com/sahircansurmeli/istanbul-geojson (OSM, ODbL) |
| `aday_toplanma_alanlari.csv` | OpenStreetMap (Overpass API), © OpenStreetMap contributors, ODbL |

**If the official list of assembly areas becomes available:** replace `aday_toplanma_alanlari.csv` with a file that has the same columns (`ilce, ad, tur, lat, lon, alan_m2, kapasite` = district, name, type, latitude, longitude, area in m², capacity) and rerun steps 2–5.
