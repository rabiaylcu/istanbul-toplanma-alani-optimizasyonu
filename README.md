# İstanbul Deprem Toplanma Alanı Atama Optimizasyonu

Yapay Zekânın Prensipleri dersi (yüksek lisans) proje çalışması. Rabia Yolcu.

Olası bir İstanbul depreminden sonra mahalle nüfusunun toplanma alanlarına atanması problemi ele alınmıştır. Model yol kapanma riskini, alan kapasitesini ve kalabalık etkisini birlikte hesaba katar. Problem GA, SA ve ACO metasezgiselleriyle ve önerilen hibrit MILP+SA yöntemiyle çözülmüştür.

- **Veri:** İBB Açık Veri Portalı (deprem senaryosu, nüfus, bina sayıları) ve OpenStreetMap (mahalle sınırları, aday toplanma alanları)
- **Örnekler:** Avcılar; Avcılar + Zeytinburnu; Avcılar + Zeytinburnu + Bakırköy
- **Sonuç:** Klasik metasezgiseller kanıtlanmış alt sınırdan %24–35 uzakta kalırken, hibrit MILP+SA yöntemi alt sınıra %3,8–6,3 yaklaşmaktadır.

## Klasör yapısı
```text
03_KaynakKod/   betikler, veri (veri/), sonuçlar (sonuclar/)
04_Gorseller/   bildiride kullanılan şekiller
```

Kurulum ve çalıştırma sırası: [`03_KaynakKod/README.md`](03_KaynakKod/README.md)

Bildiri ve sunum, ders teslim klasöründe (Google Drive) yer almaktadır.
