| Örnek | Algoritma | En iyi | Ortalama | Std | Alt sınıra sapma (%) | Süre (s) | Karşılanamayan (kişi) | Kapasite aşımı (kişi) | 1 km içinde (%) | CVaR10 |
|---|---|---|---|---|---|---|---|---|---|---|
| kucuk | Naif en yakın | 6,266,291,246 | 6,266,291,246 | 0 | 428,549.458 | 0.0 | 0 | 275,603 | 87.5 | 14,072,021 |
| kucuk | Açgözlü (temel çizgi) | 1,881,258 | 1,881,258 | 0 | 28.689 | 0.0 | 141,030 | 0 | 38.4 | 1,857,113 |
| kucuk | MILP (doğrusal model) | 1,463,478 | 1,463,478 | 0 | 0.110 | 50.5 | 97,077 | 1,499 | 51.5 | 1,423,463 |
| kucuk | Dış yaklaşım MILP (kesin) | 1,461,937 | 1,461,937 | 0 | 0.005 | 320.4 | 97,077 | 1,499 | 50.8 | 1,425,335 |
| kucuk | Genetik Algoritma | 1,550,081 | 1,554,362 | 3,739 | 6.327 | 90.1 | 116,077 | 0 | 47.4 | 1,519,497 |
| kucuk | Tavlama Benzetimi | 1,519,218 | 1,525,163 | 5,173 | 4.330 | 90.0 | 108,077 | 1,254 | 52.0 | 1,483,265 |
| kucuk | Karınca Kolonisi | 1,756,091 | 1,773,109 | 8,259 | 21.291 | 90.0 | 128,000 | 0 | 39.7 | 1,727,190 |
| kucuk | Hibrit MILP+GA | 1,463,478 | 1,463,478 | 0 | 0.110 | 90.2 | 97,077 | 1,499 | 51.5 | 1,423,463 |
| kucuk | Hibrit MILP+ACO | 1,463,478 | 1,463,478 | 0 | 0.110 | 90.0 | 97,077 | 1,499 | 51.5 | 1,423,463 |
| kucuk | Hibrit MILP+SA (önerilen) | 1,461,937 | 1,461,974 | 49 | 0.007 | 90.0 | 97,077 | 1,499 | 50.8 | 1,425,335 |
| orta | Naif en yakın | 29,512,705,472 | 29,512,705,472 | 0 | 1,647,876.681 | 0.0 | 0 | 456,644 | 92.4 | 23,207,487 |
| orta | Açgözlü (temel çizgi) | 2,475,698 | 2,475,698 | 0 | 38.242 | 0.0 | 170,017 | 0 | 45.1 | 2,402,194 |
| orta | MILP (doğrusal model) | 1,800,040 | 1,800,040 | 0 | 0.513 | 77.5 | 97,077 | 1,499 | 55.1 | 1,703,568 |
| orta | Dış yaklaşım MILP (kesin) | 1,790,885 | 1,790,885 | 0 | 0.002 | 1192.4 | 97,077 | 1,499 | 53.4 | 1,714,809 |
| orta | Genetik Algoritma | 1,956,462 | 1,969,256 | 9,693 | 9.962 | 110.2 | 117,077 | 0 | 49.7 | 1,874,687 |
| orta | Tavlama Benzetimi | 1,851,481 | 1,863,749 | 8,271 | 4.071 | 110.0 | 108,077 | 1,320 | 55.1 | 1,775,530 |
| orta | Karınca Kolonisi | 2,238,369 | 2,254,619 | 10,392 | 25.897 | 110.0 | 144,000 | 0 | 44.8 | 2,163,330 |
| orta | Hibrit MILP+GA | 1,800,040 | 1,800,040 | 0 | 0.513 | 110.2 | 97,077 | 1,499 | 55.1 | 1,703,568 |
| orta | Hibrit MILP+ACO | 1,800,040 | 1,800,040 | 0 | 0.513 | 110.0 | 97,077 | 1,499 | 55.1 | 1,703,568 |
| orta | Hibrit MILP+SA (önerilen) | 1,791,806 | 1,791,883 | 84 | 0.058 | 110.0 | 97,077 | 1,499 | 53.5 | 1,713,722 |
| buyuk | Naif en yakın | 18,017,248,161 | 18,017,248,161 | 0 | 950,179.321 | 0.0 | 0 | 580,453 | 93.6 | 29,486,217 |
| buyuk | Açgözlü (temel çizgi) | 2,491,581 | 2,491,581 | 0 | 31.413 | 0.0 | 155,030 | 0 | 57.0 | 2,415,780 |
| buyuk | MILP (doğrusal model) | 1,915,410 | 1,915,410 | 0 | 1.024 | 30.4 | 97,077 | 1,542 | 67.3 | 1,814,811 |
| buyuk | Dış yaklaşım MILP (kesin) | 1,896,139 | 1,896,139 | 0 | 0.008 | 952.6 | 97,077 | 1,542 | 66.0 | 1,830,568 |
| buyuk | Genetik Algoritma | 2,099,193 | 2,120,622 | 12,460 | 11.847 | 70.2 | 117,000 | 0 | 60.6 | 2,015,997 |
| buyuk | Tavlama Benzetimi | 1,975,312 | 1,981,388 | 4,734 | 4.504 | 70.0 | 110,077 | 1,365 | 66.6 | 1,908,758 |
| buyuk | Karınca Kolonisi | 2,343,156 | 2,361,244 | 10,072 | 24.539 | 70.0 | 139,077 | 0 | 56.3 | 2,266,043 |
| buyuk | Hibrit MILP+GA | 1,915,410 | 1,915,410 | 0 | 1.024 | 70.2 | 97,077 | 1,542 | 67.3 | 1,814,811 |
| buyuk | Hibrit MILP+ACO | 1,915,410 | 1,915,410 | 0 | 1.024 | 70.0 | 97,077 | 1,542 | 67.3 | 1,814,811 |
| buyuk | Hibrit MILP+SA (önerilen) | 1,896,766 | 1,896,908 | 121 | 0.048 | 70.0 | 97,077 | 1,542 | 66.6 | 1,826,856 |

Sapma, dış yaklaşım MILP'in kanıtlanmış alt sınırına göredir. Stokastik yöntemlerde ‘detay’ sütunları en iyi koşuya aittir. CVaR10: yürüme + karşılanamayan talep cezası + kapasite aşımı cezası.

kucuk: blok=444, alan=196, talep=440,934, kapasite=546,179, bütçe=90 s, doğrusal MILP alt sınırı=1,407,462 (Optimal, 50.5 s), OA alt/üst sınır=1,461,868/1,461,937 (2 tur, 320.4 s)
orta: blok=726, alan=318, talep=719,278, kapasite=1,041,081, bütçe=110 s, doğrusal MILP alt sınırı=1,684,466 (Optimal, 77.5 s), OA alt/üst sınır=1,790,845/1,790,885 (4 tur, 1192.4 s)
buyuk: blok=952, alan=624, talep=939,170, kapasite=2,895,475, bütçe=70 s, doğrusal MILP alt sınırı=1,794,862 (Optimal, 30.4 s), OA alt/üst sınır=1,895,995/1,896,139 (3 tur, 952.6 s)

Ortam: {"python": "3.11.9", "numpy": "2.4.6", "scipy": "1.17.1", "cozucu": "HiGHS (scipy.optimize.milp)", "isletim": "Windows-10-10.0.26300-SP0", "islemci": "Intel64 Family 6 Model 189 Stepping 1, GenuineIntel", "cekirdek": 8, "isci": 6, "toplam_sure_dk": 53.1}
