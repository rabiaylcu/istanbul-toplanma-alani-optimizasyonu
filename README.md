# İstanbul Deprem Toplanma Alanı Atama Optimizasyonu

*Earthquake Assembly Area Assignment Optimization for Istanbul*

[Türkçe](#türkçe) | [English](#english)

---

## Türkçe

Bu depo, aşağıdaki BİLSEL kongre bildirisinin kaynak kodunu, verisini ve sonuçlarını içerir:

> **Yolcu, R., Aksın, M., Demiral, E.** *Optimization of Neighborhood–Assembly Area Assignment after a Potential Istanbul Earthquake under Road-Blockage Risk Using Metaheuristic and Hybrid Methods.* 5. BİLSEL Uluslararası Safranbolu Bilimsel Araştırma Kongresi (5th BİLSEL International Safranbolu Scientific Research Congress), 19–20 Aralık 2026, Karabük, Türkiye. Sözlü bildiri. https://bilselkongreleri.com/

Çalışma, Karabük Üniversitesi Yapay Zekâ Mühendisliği yüksek lisans programında, Yapay Zekânın Prensipleri dersi kapsamında hazırlanmıştır.

### Özet
Olası bir İstanbul depreminden sonra mahalle nüfusunun toplanma alanlarına atanması problemi ele alınmıştır. Model yol kapanma olasılığını, alan kapasitesini ve doğrusal olmayan kalabalık etkisini birlikte hesaba katar. Problem Genetik Algoritma (GA), Tavlama Benzetimi (SA) ve Karınca Kolonisi Optimizasyonu (ACO) ile ve önerilen hibrit MILP+SA yöntemiyle çözülmüştür. Kalabalık etkisi olmayan modelin MILP optimumu, tüm yöntemler için kanıtlanmış alt sınır olarak kullanılmıştır.

- **Veri:** İBB Açık Veri Portalı (deprem senaryosu, nüfus, bina sayıları) ve OpenStreetMap (mahalle sınırları, aday toplanma alanları)
- **Örnekler:** Küçük (Avcılar), Orta (Avcılar + Zeytinburnu), Büyük (Avcılar + Zeytinburnu + Bakırköy)
- **Sonuç:** Klasik metasezgiseller alt sınırdan ortalama %24–35 uzakta kalırken, hibrit MILP+SA yöntemi bu farkı %3,8–6,3'e indirmektedir.

### Klasör yapısı
```text
03_KaynakKod/            betikler
03_KaynakKod/veri/       veri dosyaları ve oluşturulan örnekler
03_KaynakKod/sonuclar/   deney sonuçları (tablo1.md = bildirideki Tablo 1)
04_Gorseller/            Türkçe şekiller
04_Gorseller/EN/         bildirideki İngilizce şekiller
```

Kurulum ve çalıştırma sırası: [`03_KaynakKod/README.md`](03_KaynakKod/README.md)

### Lisans
Kod MIT lisansı ile paylaşılmıştır ([`LICENSE`](LICENSE)). Veriler kendi lisanslarına tabidir:
- OpenStreetMap'ten türetilen veriler (`istanbul_mahalle_sinirlari.geojson`, `aday_toplanma_alanlari.csv`): © OpenStreetMap contributors, [ODbL](https://opendatacommons.org/licenses/odbl/)
- İBB verileri (`ibb_*` dosyaları): [İBB Açık Veri Portalı](https://data.ibb.gov.tr/) lisans koşulları

---

## English

This repository contains the source code, data and results of the following BİLSEL congress paper:

> **Yolcu, R., Aksın, M., Demiral, E.** *Optimization of Neighborhood–Assembly Area Assignment after a Potential Istanbul Earthquake under Road-Blockage Risk Using Metaheuristic and Hybrid Methods.* 5th BİLSEL International Safranbolu Scientific Research Congress, 19–20 December 2026, Karabük, Türkiye. Oral presentation. https://bilselkongreleri.com/

The work was carried out in the Artificial Intelligence Engineering MSc program at Karabük University, as part of the Principles of Artificial Intelligence course.

### Summary
The study assigns neighborhood populations to assembly areas after a potential Istanbul earthquake. The model jointly accounts for road-blockage probability, area capacity and a nonlinear crowding effect. The problem is solved with a Genetic Algorithm (GA), Simulated Annealing (SA) and Ant Colony Optimization (ACO), and with a proposed hybrid MILP+SA method. The MILP optimum of the crowding-free model serves as a proven lower bound for all methods.

- **Data:** Istanbul Metropolitan Municipality (IMM) Open Data Portal (earthquake scenario, population, building counts) and OpenStreetMap (neighborhood boundaries, candidate assembly areas)
- **Instances:** Small (Avcılar), Medium (Avcılar + Zeytinburnu), Large (Avcılar + Zeytinburnu + Bakırköy)
- **Result:** The classical metaheuristics remain 24–35% above the lower bound on average, whereas the hybrid MILP+SA method reduces the gap to 3.8–6.3%.

### Folder structure
```text
03_KaynakKod/            scripts ("source code")
03_KaynakKod/veri/       data files and generated instances ("data")
03_KaynakKod/sonuclar/   experiment results ("results"; tablo1.md = Table 1 of the paper)
04_Gorseller/            figures with Turkish labels ("figures")
04_Gorseller/EN/         English figures used in the paper
```
File and folder names are in Turkish. The instance files `kucuk`, `orta` and `buyuk` are the small, medium and large instances.

Installation and run order: [`03_KaynakKod/README.md`](03_KaynakKod/README.md#english)

### License
The code is released under the MIT License ([`LICENSE`](LICENSE)). Data files remain under their own licenses:
- OpenStreetMap-derived data (`istanbul_mahalle_sinirlari.geojson`, `aday_toplanma_alanlari.csv`): © OpenStreetMap contributors, [ODbL](https://opendatacommons.org/licenses/odbl/)
- IMM data (`ibb_*` files): [IMM Open Data Portal](https://data.ibb.gov.tr/) license terms
