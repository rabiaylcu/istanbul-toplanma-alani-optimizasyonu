# Hakem değerlendirmesi sonrası değişiklikler (Aralık 2026)

Bu sürüm, bildirinin hakem düzeltmeleri için yeniden çalıştırılan koddur. Tüm sonuçlar ve şekiller bu kodla üretilmiştir.

## Kod
- **02_ornek_olustur.py**
  - Hasar düzeyi h artık örnek içi maksimuma göre değil, İstanbul genelindeki 959 mahallenin en yüksek değerine (511 bina) göre normalize ediliyor. Böylece aynı mahallenin h değeri her örnekte aynı.
  - `ornek_olustur` fonksiyonuna `tohum`, `blok_kisi` ve `cikti` parametreleri eklendi; duyarlılık analizi bunları kullanıyor.
- **algoritmalar.py**
  - `kesin`: MIP göreli boşluğu 0. Alt sınır olarak çözücünün dual sınırı döndürülüyor.
  - Yeni `kesin_dis_yaklasim`: dış yaklaşım (teğet kesmeler). Dışbükey kalabalık terimi teğetlerle MILP'e ekleniyor ve tam problem kesin çözülüyor. Bu, kanıtlanmış ve sıkı bir alt sınır veriyor.
  - GA: Chu & Beasley (1997) tarzı onarım + iyileştirme operatörü eklendi.
  - SA: takas (swap) hamlesi eklendi (olasılık 0,3).
  - Tüm stokastik yöntemlerde `sure` parametresiyle eşit duvar saati bütçesi kullanılabiliyor. Yakınsama geçmişi artık (saniye, maliyet) çiftleri.
  - Yeni hibritler: `hibrit_ga` (MILP+GA) ve `hibrit_aco` (MILP+ACO).
  - `senaryo_dayaniklilik`: Monte Carlo maliyetine kapasite aşımı cezası eklendi. Eski sürümde eksikti ve CVaR'ın alt sınırın altında görünmesine yol açıyordu.
  - `Problem` sınıfına duyarlılık analizi için `K`, `U` ve `kap_carpani` parametreleri eklendi.
- **03_deney.py**
  - Paralel çalışıyor ve eşit bütçe kullanıyor: bütçe = MILP süresi + 30 s, 10 s'ye yuvarlanıyor.
  - Friedman ve Wilcoxon testleri eklendi.
  - Ortam bilgisi `sonuclar.json` içindeki `_ortam` alanına yazılıyor.
- **05_duyarlilik.py (yeni)**: K, U, blok büyüklüğü, kapasite çarpanı, κ, β, γ, λ ve yerleşim tohumu için tek-parametreli duyarlılık analizi (58 yapılandırma). Yalnız bazı parametreleri çalıştırmak için: `python 05_duyarlilik.py 4 beta gamma lambda`; sonuçlar mevcut dosyayla birleştirilir.
- **04_grafikler.py**
  - Şekiller iki dilde üretiliyor: `04_Gorseller/` (Türkçe) ve `04_Gorseller/en/` (bildirideki İngilizce sürüm).
  - Sapma artık dış yaklaşım alt sınırına göre hesaplanıyor.
  - Şekil 3 süreye göre (log eksen) çiziliyor.
  - Yeni tablolar: `istatistik.md` ve `duyarlilik.md`.

## Temel sonuçlar (yeni)
- Saf metasezgisellerin alt sınıra sapması: GA %6,3–11,8; SA %4,1–4,5; ACO %21,3–25,9.
- Önerilen hibrit MILP+SA'nın sapması %0,007–0,058. Bu, dış yaklaşımla bulunan kesin çözümün %0,003–0,056 üzerinde; hibrit buna 5–20 dakika yerine 70–110 saniyede ulaşıyor.
- MILP+GA ve MILP+ACO, MILP başlangıcını iyileştiremiyor.
- β, γ, λ'nın etkisi küçük: amaç −%1,8 ile +%3,8 arasında değişiyor, karşılanamayan talep %21,8–22,2 aralığında kalıyor.
- K = 40 iken Avcılar'da karşılanamayan talep 97.077 kişi (%22,0). K = tümü iken bu sayı 21.000'e (%4,8) iniyor. Bildirideki iddia buna göre yumuşatıldı.
