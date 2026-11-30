# Kaynak Kod – İstanbul Deprem Toplanma Alanı Atama Optimizasyonu

## Kurulum
```bash
python3 -m venv .venv
.venv/bin/pip install numpy matplotlib scipy highspy
```

## Çalıştırma sırası
| Adım | Komut | Çıktı |
|---|---|---|
| 1 | `.venv/bin/python 01_osm_aday_alanlar.py` | `veri/aday_toplanma_alanlari.csv` (OpenStreetMap; internet gerekir) |
| 2 | `.venv/bin/python 02_ornek_olustur.py` | `veri/ornekler/{kucuk,orta,buyuk}.npz` |
| 3 | `.venv/bin/python 03_deney.py` | `sonuclar/sonuclar.json` (~10 dk) |
| 4 | `.venv/bin/python 04_grafikler.py` | `../04_Gorseller/*.png`, `sonuclar/tablo1.md` |

Algoritmalar `algoritmalar.py` içindedir: naif en yakın, açgözlü, GA, SA, ACO, MILP (alt sınır) ve önerilen hibrit MILP+SA.

## Veri kaynakları (`veri/`)
| Dosya | Kaynak |
|---|---|
| `ibb_deprem_senaryosu_mahalle.csv` | İBB Açık Veri – Deprem Senaryosu Analiz Sonuçları |
| `ibb_ilce_nufus_2024.csv` | İBB Açık Veri – 2019–2024 Belediye Nüfusları |
| `ibb_mahalle_bina_sayilari_2017.csv` | İBB Açık Veri – 2017 Mahalle Bazlı Bina Sayıları |
| `istanbul_mahalle_sinirlari.geojson` | github.com/sahircansurmeli/istanbul-geojson (OSM, ODbL) |
| `aday_toplanma_alanlari.csv` | OpenStreetMap (Overpass API) |

**Resmî toplanma alanı listesi elde edilirse:** `aday_toplanma_alanlari.csv` dosyasını aynı sütunlarla (`ilce, ad, tur, lat, lon, alan_m2, kapasite`) değiştirip 2–4. adımları yeniden çalıştırmak yeterlidir.
