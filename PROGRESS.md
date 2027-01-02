# SATURN • Manevra deneyi 01

20 Aralık 2026 | Çevrimdışı, sentetik araştırma | Uçuş için kullanılamaz

## Bulgular

Üç saatlik yapay bir geçişte, hareket yönündeki bir manevra ilk cismi yaklaşık 276 metreyle geçerken ikinci cisimle neredeyse aynı konuma geliyor. İkinci cisim bu hatayı sınamak için özellikle bu noktaya yerleştirildi. Manevrasız geçiş de ilk cisimle çakışacak şekilde kuruldu. Bu deney iki tehlikenin birlikte taranmasını test ediyor. ESA olaylarının yeniden inşası veya sahada sağlanan bir kazanç değildir.

| Başlangıç hız değişimi (m/s) | İdeal yakıt (g) | 128 örnekte 150 m altı | Ayrı 512 örnekte 150 m altı |
|---:|---:|---:|---:|
| 0 | 0 | 102 | 426 |
| +0,02 | 4,64 | 88 | 312 |
| −0,02 | 4,64 | 23 | 65 |
| +0,04 | 9,27 | 6 | 35 |
| −0,04 | 9,27 | 0 | 0 |

Yalnızca atmosfer yoğunluğu değiştirilince üç senaryodan geçen en ucuz seçenek −0,02 m/s oldu. Başlangıç ve uygulama hataları eklendiğinde bu seçenek elendi. 128 örnekle seçilen −0,04 m/s seçeneği ayrı 512 örnekte de sınırı geçti. En küçük doğrusal parça mesafesi sırasıyla 223,98 m ve 244,71 m idi. Aşağıdaki 15 m pay her iki değerden düşüldüğünde de sınır korundu. Sıfır ihlal gelecek için güvence sağlamaz. Sonuçlar aynı model ve dağılımdan gelir.

## Yöntem ve tekrar

- `sh simulate.sh` sentetik başlangıç durumlarını, sonuç tablolarını ve testleri üretir. Python 3.12 ile çalıştırıldı. Hazır veriler [simulation.json](simulation.json), [ensemble.json](ensemble.json) ve [holdout.json](holdout.json) dosyalarındadır. checks dizileri alt mesafe tahmini, örneklenmiş en küçük mesafe ve başlangıçtan itibaren saniye içerir.
- Yer merkezli eylemsiz eksenler ve SI birimleri kullanıldı. 400 km başlangıç irtifası, merkezî çekim, J2 ve dönen üstel atmosfer varsayıldı. 400 km yoğunluğu 4 × 10⁻¹² kg/m³, ölçek yüksekliği 60 km ve tüm cisimler için Cd A/m = 0,02 m²/kg seçildi. Sayılar örnek girdilerdir. Gerçek atmosfer ve araç ölçümleri yoktur.
- 11 seçenek başlangıç anında tek teğetsel hız değişimiyle sınırlıdır. 500 kg ve 220 s özgül itki varsayımıyla yakıt 500 × (1 − exp(−|Δv|/(9,80665 × 220))) kg olarak hesaplandı. Seçim tüm kontrollerden geçen listedeki en düşük tüketime dayanır. Eşitlikte liste sırası geçerlidir. Uygun seçenek yoksa sonuç null olur. Küresel optimum veya eski yörüngeye dönüş maliyeti hesaplanmadı.
- DOP853 ile yoğunluk çarpanları 0,5, 1 ve 2 için her iki cismin tüm zaman aralığı tarandı. Bağıl ivme normu en fazla 30 m/s² varsayımıyla h saniyelik bir kirişin sapması en fazla 30 h²/8 metredir. Bu, ikinci türevi sınırlı fonksiyonun doğrusal enterpolasyon hata sınırıdır. En iyi örnekten 0,1 m daha iyi olabilecek aralıklar ikiye bölündü. Bu koşullu sınır integratör, ölçüm veya model hatalarını kapsamaz.
- Aynı kuvvet denklemlerinin ayrı RK4 çözümü 2 s adım ve 15 m kiriş payı kullandı. Tablodaki ham sayımlar kiriş mesafesi 150 m altındaki örneklerdir. Seçim ayrıca pay düşüldükten sonra da 150 m ister. 150 m deney tercihidir. Bir kurum standardı değildir.
- Her cisimde eksen başına bağımsız 5 m ve 0,002 m/s normal başlangıç hatası, manevra büyüklüğünde %2 standart sapmalı normal hata ve tüm cisimler için ortak [0,5, 2] düzgün yoğunluk çarpanı kullanıldı. Adaylar aynı rastgele durumlarda karşılaştırıldı. Tohumlar 2026 ve 3051. İkinci örneklem ilk seçimden sonra üretildi. Eşik aşımı fiziksel temas anlamına gelmez.
- [Kuvvet modelleri](https://docs.poliastro.space/en/stable/autoapi/poliastro/core/perturbations/index.html) · [Özgül itki](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/specific-impulse/) · [NASA risk değerlendirmesi](https://www.nasa.gov/cara/step-2-close-approach-risk-assessment/)

## Sıradaki doğrulama

1. Bağımsız, zaman etiketli açık bir yörünge serisini kaynak, zaman ölçeği ve koordinat dönüşümleriyle sabitle. Gelecek ölçümlerini başlangıç koşullarından ayır. Tahmin hatalarını farklı süreler için raporla.
2. Sabit sentetik örneğe ek olarak farklı eğimler, yaklaşma geometrileri, manevra zamanları, katalog eksikleri ve hiçbir adayın geçmediği örnekler ekle. Daha sık zaman adımlarıyla karşılaştır.
3. Karar ölçütünü önceden kaydet. Konum ve hız kovaryanslarını, taşıt sınırlarını, geri dönüş maliyetini ve uzun vadeli ikincil yakınlaşmaları ayrı test verisiyle sına. Bu doğrulamalar tamamlanmadı.


## Manevra deneyi 02 — 21 Aralık 2026

[Senaryo kodu](scenario_validation.py) · [Ham çıktı](scenario_validation.json) · [Testler](test_scenario_validation.py)

Dört sabit sentetik senaryo ve yedi başlangıç teğetsel hız değişimi adayı (toplam 28 çift cisim taraması) eklendi. Seçim, yalnızca nominal yoğunlukta ve seçilmiş aday listesinde 150 m koşulunu sağlayan en düşük ideal yakıt tüketimidir. Vaka parametreleri kodda sabittir; önceden kayıtlı bağımsız veri değildir.

| Senaryo | Eğim | Seçilen Δv (m/s) | Sadece ilk cisim kontrolüyle seçilen Δv (m/s) |
|---|---:|---:|---:|
| Eğik | 51,6° | +0,04 | +0,04 |
| Kutupsal | 87° | −0,02 | +0,02 |
| Retrograd | 120° | +0,08 | +0,08 |
| Çok geç uyarı | 35° | Uygun aday yok | Uygun aday yok |

Kutupsal örnekte ikinci cisim çıkarıldığında seçilen seçenek ikinci cismi sentetik modelde yaklaşık 7 mm mesafeyle geçer. Bu yakınlaşma özellikle oluşturulmuştur. Çok geç uyarı örneğinde (yapay ilk geçiş 5,37 s sonra) planlayıcı sonuç üretemediğini null ile bildirir; tüm mümkün manevraların başarısız olduğu anlamına gelmez.

Aynı kuvvet denklemleri için ayrı sabit adımlı RK4 ve değişken adımlı DOP853 karşılaştırıldı. 56 cisim-aday çifti boyunca yarım saniye RK4 kiriş tahmini ile DOP853 örneklenmiş minimum mesafesi arasındaki en büyük fark 0,01998 m; 1 s ve 0,5 s RK4 kiriş tahminleri arasındaki en büyük fark 0,000205 m'den az. Koşullu yarım saniyelik kiriş hata payı 0,9375 m'dir. Bu farklar gerçek yörünge tahmin hatası değildir: iki integratör aynı basit kuvvet modelini kullanır, sentetik başlangıç durumları DOP853 ile inşa edilmiştir.

Tekrar: `python scenario_validation.py > scenario_validation.json` ve `python -m unittest -v test_planner test_scenario_validation`. 8/8 test başarılı (6 mevcut, 2 yeni). Yeni testler kaydedilmiş sonuçların seçim kurallarını ve karşı örneklerini, ayrıca RK4 şekli ve geçersiz adımı kontrol eder.

Sonraki öncelik değişmedi: bağımsız, zaman etiketli gerçek yörünge verisiyle geçmişten geleceğe tahmin hatasının ölçülmesi; ardından farklı geometrilerde belirsizlik ve daha uzun vadeli yakınlaşmalar. Uçuş için kullanılamaz.

## 22 Aralık 2026 • ISS efemerisiyle ileri tahmin

[Arşivdeki NASA/JSC/FOD/TOPO OEM](https://gist.github.com/djflux/5061eae243d62c9fadefe610db729ad8) 27 Nisan 2022 15:05:27 UTC'de üretildi. [12 satırlık kesit](iss_oem.txt) ve testte SHA-256 sabitlendi. Aynı gün 16:00, 18:20 ve 20:40 UTC başlangıçlı üç ayrık pencerede yalnızca ilk durum ilerletildi. Diğer dokuz nokta yalnızca karşılaştırmada kullanıldı. Dünya merkezli EME2000 eksenleri doğrudan kullanıldı, km ve km/s değerleri 1000 ile çarpıldı. UTC farkları saniye cinsinden alındı. J2 ve atmosfer dönüş ekseni sabit EME2000 z kabul edildi. Presesyon, nütasyon ve kutup hareketi uygulanmadı.

`planner.orbit` artık Cd A/m parametresi alıyor. Eski varsayılan korundu. ISS için OEM başlığından 3 × 1980,39 / 459692 m²/kg kullanıldı. Mevcut üstel atmosferin yoğunluk çarpanları 0,5, 1 ve 2. Sonuçlara göre ayar yapılmadı.

| Ufuk | Nominal üç boyutlu konum farkı, medyan (m) | En büyük fark (m) | 0,5× ve 2× tahminleri arası medyan mesafe (m) |
|---|---:|---:|---:|
| 20 dk | 18,49 | 58,65 | 0,91 |
| 60 dk | 232,63 | 233,62 | 22,70 |
| 120 dk | 384,05 | 534,16 | 118,32 |

İki saatte yalnız merkezî çekimle medyan fark 53,41 km, J2 eklenince 324,27 m. Nominal sürüklenme ilk pencerede farkı 286,49 m'den 233,65 m'ye indirdi. Sonraki ikisinde 455,71 → 534,16 m ve 324,27 → 384,05 m oldu. Yoğunluk duyarlılığı güven aralığı değildir. Tek araç ve tek güne ait harici efemeris de bir tahmindir. Bağımsız ölçüm hatası veya yakın geçiş riski buradan çıkarılamaz.

Tekrar için `python iss_validation.py` çıktısını [kayıtla](iss_validation.json) karşılaştır. `python -m unittest discover` ile 19/19 geçti (4 yeni test, Python 3.12, NumPy 2.3.5, SciPy 1.17.0). Sonraki adım bağımsız hassas yörünge ölçümleriyle farklı günlerde eksen bazlı hataları sınamak ve bu sapmaları ikincil cisim taramasına taşımak. Kaçış, yakıt seçimi ve katalog taraması hâlâ sentetik deneylerle sınırlı. Dört bağımsız doğrulama açık. Uçuş için kullanılamaz.

## 23 Aralık 2026 • İkinci cisim taramasında karşı örnek

[Aynı NASA/JSC OEM arşivinden](https://gist.github.com/djflux/5061eae243d62c9fadefe610db729ad8) 28–30 Nisan 2022 için her gün 17:03 UTC başlangıçlı dört durum alındı ([kesit](iss_later.txt), SHA-256 testte). Önceki birimler, eksenler ve sabit sürüklenme parametreleri korundu. Referans eksi tahmin vektörü tahminin radyal, teğetsel ve yörünge düzlemine dik eksenlerine (RTN) yansıtıldı. Bu üç günde nominal mutlak bileşenlerin medyanları metre olarak:

| Dakika | R | T | N |
|---|---:|---:|---:|
| 20 | 47,78 | 17,30 | 17,96 |
| 60 | 33,80 | 50,97 | 68,73 |
| 120 | 70,44 | 334,17 | 118,40 |

Sentetik ikinci cismin 7200. saniyedeki konumuna kendi RTN eksenlerinde iki saatlik sapma eklendi. O andaki hız sabit tutularak başlangıca geri, sonra üç saat ileri gidildi. Birinci cisim değiştirilmedi. 11 aday arasından 150 m koşullu alt sınırını geçen en düşük ideal yakıt seçildi. Eşitlikte liste sırası geçerli. 27 Nisan'ın üç penceresi × üç yoğunluk çarpanı (0,5 / 1 / 2) yalnızca sapmaların üretiminde kullanıldı. Sentetik taramada yoğunluk nominal. Sonraki günlerde seçim tekrarlanmadı.

- İlk geometride nominal ve dokuz ek senaryolu seçim −0,02 m/s (4,635 g). Sonraki üç sapmada ikinci cisme en küçük örneklenmiş mesafe 595,91 m.
- İlk sonuç incelendikten sonra ikinci cismin kesişimi +0,02 yerine +0,03 m/s yolunda kuruldu. İki seçim de +0,02 m/s (4,635 g). Nominal 229,34 m ve tasarım sapmalarında en az 223,50 m görüldü. 28 Nisan sapmasıyla 146,28 m, sonraki günlerde 569,68 ve 472,29 m görüldü. 30 s azami integrasyon adımı ve 8537,87 ± 1 s içinde ayrı yerel minimizasyon 146,2765 m verdi. Aynı dinamikler kullanıldı.

Tekrar: `python rtn_screen.py` ve `python -m unittest discover` (23/23 geçti). [Kayıtta](rtn_screen.json) cases sırası ilk ve değiştirilmiş geometri, selected_dv sırası nominal ve genişletilmiş seçim. checks sırası birinci cisim, nominal ikinci cisim, sonra değiştirilmiş ikinci cisimler (tasarımda önce yoğunluk sonra pencere, sonraki günlerde tarih sırası). Her üçlü koşullu alt mesafe, örneklenmiş mesafe ve saniyedir.

Bu keşif deneyi kör doğrulama değildir. Tek efemerisin farklı günleri bağımsız ölçüm sağlamaz. Başka cisme sapma taşıma yalnızca stres testidir, olasılık veya uçuş güvenliği göstermez. Dört hedef açık. Sırada ayrı hassas yörünge ürününde konum ve hız sapmalarını birlikte ölçmek ve iki geometriyi değiştirmeden yeni tarihlerde sınamak var.

## 24 Aralık 2026 • Sentinel-1A hassas yörüngesi ve hız sapması

ISS ürününden bağımsız [Copernicus Sentinel-1A AUX_POEORB dosyasından](https://github.com/isce-framework/s1-reader/blob/5a78c32608b493df32ae9c336d85af88b092aab5/tests/data/orbits/S1A_OPER_AUX_POEORB_OPOD_20210318T120818_V20200510T225942_20200512T005942.EOF) 24 NOMINAL durum alındı. Kaynak Git blobu f41b2f6fd359deb299bb83a8ce6ff4165ab5cd8b. Değiştirilmiş Copernicus Sentinel verileri (2020). [Kesit](s1a.txt) UTC, Dünya'ya sabit XYZ (m) ve hız (m/s) içerir. 11 Mayıs 2020 saat 00:00:02, 06:00:02, 12:00:02 ve 18:00:02 UTC'den iki saat ileri gidildi. Her başlangıç ve bitişin ±10 s komşuları sadece hız kontrolünde kullanıldı. Sabit kutup ve açısal hızla r ve v + ω×r aynı açıyla döndürüldü. Eksenler ilk başlangıçta çakışıyor. Merkezî farkla hız kontrolünde en büyük fark 0,142 m/s altında. Tam Dünya yönelimi dönüşümü yapılmadı.

| Yoğunluk çarpanı | Medyan konum farkı (m) | Medyan hız farkı (m/s) |
|---|---:|---:|
| 0 | 356,48 | 0,51120 |
| 0,5 | 356,43 | 0,51116 |
| 1 | 356,37 | 0,51113 |
| 2 | 356,26 | 0,51106 |

Nominal en büyük farklar 835,94 m ve 0,760 m/s. Cd A/m = 0,02 m²/kg varsayıldı. Bu dört pencere atmosfer kalibrasyonu için yetersiz. Referans bir hassas yörünge ürünüdür ve ham gözlem değildir.

Önceki iki geometri ve seçim sabit kaldı. İki saatlik referans eksi tahmin konum ve eylemsiz hız farkları aynı tahmin RTN bazına yansıtıldı. İkinci cismin o andaki bazında yalnız konum veya aynı pencerenin iki farkı birlikte uygulandı. Hız bileşenleri dönen koordinatların türevi değildir. Üç saatlik taramada ilk cisim, nominal ikinci cisim ve dört ayrı ikinci cisim varyantı kontrol edildi.

11 adayın tekrar taramasında 150 m koşullu alt sınırını geçen en düşük ideal yakıt iki geometride de 4,635 g (sırasıyla −0,02 ve +0,02 m/s). Bu yalnızca sonlu listedeki seçimdir. İkinci geometride seçilmeyen +0,04 m/s adayının yalnız konumla en düşük alt sınırı 229,2 m iken hız eklenince ilk pencerede eşik ihlali görüldü. 30 s azami adım ve 0,001 m arama toleransıyla örneklenmiş en yakın mesafe 55,858 m oldu. Önceki ISS karşı örneği geçerliliğini koruyor.

Tekrar için `python sentinel_check.py` çıktısını [kayıtla](sentinel_check.json) karşılaştır. checks üçlüleri önceki kayıtla aynı düzende. `python -m unittest discover` ile 28/28 geçti (5 yeni). Tek günlük başka araçtan sentetik cisme taşınan farklar olasılık modeli değildir. Gerçek kaçış, yakıt tüketimi ve katalog taraması bağımsız doğrulanmadı. Uçuş için kullanılamaz. Sonraki adım, bağımsız bir analitik iki cisim örneğinde manevra ve yakıt seçimini sınamak, ardından başka günlerden hassas verilerle taramayı tekrarlamak.

## 25 Aralık 2026 • İki cisim modelinde bağımsız hesap

`planner.evaluate` için süre ve J2 artık ayarlanabiliyor. Varsayılanlar korundu. `execution_sweep` yalnızca örneklenen tüm uygulama çarpanlarında her cisim için alt mesafe sınırını geçen adayları uygun sayıyor. Maliyet nominal ideal yakıt.

[Deney](kepler_check.py) 2600 saniye, başlangıç yarıçapı 6778137 m, iki eğimli dairesel hedef, tek teğetsel hız değişimi. Analitik karşılaştırma için J2 ve sürüklenme kapatıldı. DOP853 ve kiriş taramasından ayrı olarak işaretli dışmerkezlik ile Kepler denklemi çözüldü. Bağıl konum ve hızın iç çarpımının negatiften pozitife geçişleri 5 s aralıklarla aranıp Brent yöntemiyle inceltildi. Uç noktalar da kontrol edildi. Dört adayda 0,5 s taraması aynı minimumları verdi. Bu yöntem genel durumda tüm kökleri bulmayı garanti etmez.

| Adaylar ve koşul | Seçilen Δv (m/s) | İdeal yakıt (g) |
|---|---:|---:|
| İlk 11, nominal | −0,040 | 9,2701 |
| 85, nominal | −0,033 | 7,6478 |
| 85, %98 / %100 / %102 birlikte | −0,034 | 7,8796 |

İlk listeye ±0,039 m/s aralığında 0,001 m/s adımlı değerler eklendi. 170 nominal aday-cisim çiftinde en büyük minimum mesafe farkı 0,00985 m, zaman farkı 0,351 ms altında. 255 aday-çarpan kararında uyuşmazlık yok. Ayrı seçim hesabı uygun adaylar arasında en küçük mutlak Δv değerini aldı. Aynı ideal roket denkleminin Decimal hesabıyla yakıt farkı 3 × 10⁻¹⁵ g altında. Bu sayısal tutarlılık gerçek tüketim doğrulaması değildir.

+0,040 m/s ilk cisimden 181,89 m ile geçerken ikinci cisme 135,40 m yaklaştı. −0,033 m/s %2 eksik uygulanınca ilk cisme uzaklık 147,06 m oldu. −0,034 m/s aynı koşulda 151,52 m verdi. Üç noktada geçen bu seçimin nominal yakıtı ilk listeye göre yaklaşık %15 düşük. Bu fark yalnız bu sentetik deney ve sonlu adaylar için geçerli.

Tekrar için `python kepler_check.py` çıktısını [kayıtla](kepler_check.json) karşılaştır. `python -m unittest discover` ile 32/32 geçti. Aynı fizik varsayımları paylaşılıyor. Sürekli hata aralığı, gerçek manevra ve katalog kapsamı doğrulanmadı. Dört hedefin bağımsız doğrulaması açık. Sonraki adım sabit seçimleri farklı günlere ait hassas konum ve hız sapmalarıyla, J2 ve sürüklenmeyi içeren önceki geometrilerde sınamak. Uçuş için kullanılamaz.

## 26 Aralık 2026 • Sabit manevraların farklı tarihlerde sınanması

Kaynaklar [POEORB](https://github.com/isce-framework/s1-reader/blob/5a78c32608b493df32ae9c336d85af88b092aab5/tests/data/orbits/S1A_OPER_AUX_POEORB_OPOD_20210318T120818_V20200510T225942_20200512T005942.EOF) · [RESORB 1](https://github.com/isce-framework/s1-reader/blob/5a78c32608b493df32ae9c336d85af88b092aab5/tests/data/orbits/S1A_OPER_AUX_RESORB_OPOD_20230823T162050_V20230823T123139_20230823T154909.EOF) · [RESORB 2](https://github.com/isce-framework/s1-reader/blob/5a78c32608b493df32ae9c336d85af88b092aab5/tests/data/orbits/S1A_OPER_AUX_RESORB_OPOD_20230823T174849_V20230823T141024_20230823T172754.EOF). [Değiştirilmiş Copernicus Sentinel-1A verileri (2020, 2023)](s1a_replay.txt) UTC ve Dünya'ya sabit SI durumlarını içeriyor. 24 NOMINAL satırın özeti testte sabitlendi. Her pencere kendi başlangıcında hizalanan sabit kutuplu dönüşümü kullanır. ±10 s komşuları sadece hız kontrolüne girer. İlk iki aralık 24 Aralık'taki aynı hassas ürünün farklı bölümleri. Son ikisi ayrı restitüsyon ürünleri. Ürün farkları doğrudan doğruluk sıralaması vermez.

| Başlangıç UTC | Ürün | 2 saatlik nominal konum farkı (m) | Hız farkı (m/s) |
|---|---|---:|---:|
| 11 Mayıs 2020 02:30:02 | POEORB | 494,17 | 0,550 |
| 11 Mayıs 2020 22:30:02 | POEORB | 656,80 | 0,548 |
| 23 Ağustos 2023 12:32:09,035127 | RESORB | 1590,49 | 1,824 |
| 23 Ağustos 2023 15:10:23,657814 | RESORB | 246,43 | 0,128 |

`rtn_screen` artık aynı yoğunluk çarpanını tüm ileri ve geri yayılımlara uygulayabiliyor. Geometriler nominal başlangıç koşullarında sabit. J2 açık. Her 0,5 / 1 / 2 çarpanında Sentinel referansı ile tahminin eşlenmiş RTN konum ve hız farkı yeniden hesaplanıp ikinci cisme +7200 s anında aktarıldı. Çarpan aynı zamanda sentetik uçuşta kullanıldı. Bu eşleme bir stres varsayımıdır. Her aday %98, %100 ve %102 uygulamada üç saat tarandı.

- Sabit −0,02 ve +0,02 m/s seçimlerinde en düşük koşullu alt sınırlar sırasıyla 269,33 ve 220,07 m. İdeal nominal maliyet her biri için 4,635 g. Kepler deneyinden −0,034 m/s de iki geometride geçti (7,880 g). Yeniden optimizasyon yapılmadı.
- +0,04 m/s karşılaştırma adayı kaydırılmamış iki cisimde geçti. İlk geometride birinci pencere, ikinci geometride dördüncü pencere dokuzar yoğunluk ve uygulama birleşiminde 150 m eşiğini ihlal etti. 30 s azami adım ve 0,001 m arama toleransı ile ilkinde 47,603 m (2×, %98), ikincisinde 112,133 m (0,5×, %102) bulundu.
- [Sonuçlarda](joint_replay.json) lower_m satırları uygulama sırası, sütunlar birinci cisim, nominal ikinci cisim ve tablodaki dört alternatif ikinci cisimdir. failed_indices sıfırdan başlar. Tekrar için `python joint_replay.py` çalıştırılır.

`python -m unittest discover` ile 35/35 geçti. Bu örnekler önceki ISS karşı örneğini geçersiz kılmaz. Gerçek katalog bütünlüğü, kaçış ve yakıt ölçümleri doğrulanmadı. Dört hedef birlikte tamamlanmadı. Uçuş için kullanılamaz. Sonraki adım, her iki cismin kendi zaman etiketli yörünge ürünlerinden eşzamanlı geçişleri çıkarıp tarama zaman ve mesafe hatasını doğrudan karşılaştırmak.

## 27 Aralık 2026 • İki GPS uydusuyla eşzamanlı tarama

14 Şubat 2017, G20 ve G29. [GeoRinex test arşivindeki IGS14 SP3 kopyası](https://github.com/geospace-code/georinex/blob/8d1210a0f1ada71ff7b8d0484cfaf22ff154a38e/src/georinex/tests/data/igs19362.sp3c) dış kaynaklı bir yörünge ürünüdür. Başlık 2 epok bildiriyor, gövdede 96 var. Arşiv aslının değişmediği varsayılmadı. `python extract_pair.py igs19362.sp3c > check.txt` ve `cmp check.txt gps_pair.txt` ile tekrarlanabilir. Çıkarıcı Git nesne özetini, 96 GPS zamanını ve iki kimliği kontrol eder. [Kesit](gps_pair.txt) GPS zamanı, G20 XYZ ve G29 XYZ (km). G04 hariç 16–85 arası sıfır tabanlı epoklarda en küçük örnek mesafesini gördüğümüz çifti seçtik. Bu geriye dönük seçim kör doğrulama değildir.

03:45–05:45 GPS aralığında 9 kayıt arasındaki en düşük ayrım 04:45'te 1121,214 km. Eksenleri başlangıçta hizalayan sabit dönüşten sonra 15 noktalı bağıl konum polinomunun karesel uzaklık türevinin gerçek kökleri ve uçlar tarandı. Minimum 04:41:26,024'te 114,452 km. 13 noktaya inmek ve 04:45 kaydını dışarıda bırakmak sonucu 0,002 m'den az değiştirdi. Bu iç tutarlılık ölçüsüdür. Örnekler arasında bağımsız mesafe ölçümü yoktur.

- İki başlangıç hızı ayrı ayrı son dokuz konumdan geri farkla hesaplandı. 03:45 sonrası kayıtlar tahmine girmedi. J2 açık, orta Dünya yörüngesinde sürüklenme kapalı. [Sonuçlar](pair_check.json) için `python pair_check.py`.
- DOP853 ve mevcut tarayıcı 114,440 km buldu. Enterpolasyona göre fark −11,55 m ve yaklaşık −0,001 s. Arama toleransı 0,001 m sadece koşullu mesafe sınırıdır, zaman garantisi vermez. 120 s yerine 30 s azami adımda mesafe değişimi 0,001 m altında. Sekiz geçmiş konumla fark −12,19 m. İlerideki sekiz epokta en büyük konum farkları dokuzlu modelde G20 için 120,26 m ve G29 için 107,06 m.
- `python -m unittest discover` 39/39 geçti. Analitik iç ve uç minimumlar, hatalı zaman/birim, veri özeti ve tekrar sınandı. 114 km ölçeği bir çarpışma vakası değildir. Gerçek manevra, yakıt, LEO sürüklenmesi ve katalog kapsamı bu testte doğrulanmadı. Uçuş amaçlı değildir.
- Sonraki adım, seçimden önce sabitlenmiş farklı çiftlerde daha sık örnekli bağımsız bir ürünle zaman ve mesafe farklarını sınamak, ardından düşük yörüngede sürüklenme belirsizliğini iki cisme ayrı uygulamak. Dört hedef açık.

## 28 Aralık 2026 • Sürüklenme çarpanını ortak seçmenin etkisi

[Deney](differential_drag.py) ve [çıktı](differential_drag.json) tümüyle sentetik. Önceki 400 km başlangıcı, iki hedef, üç saat, J2 ve 11 aday sabit. Başlangıç durumu kaydırılmadı. 0,5 / 1 / 2 etkin sürüklenme çarpanları önce üç cisme ortak, sonra her cisme ayrı uygulandı. %98 / %100 / %102 manevra uygulamasıyla aday başına 9 ve bunları içeren 81 durum oluştu. JSON sırası araç, birinci ve ikinci cisim. Aynı çiftin sonucu üçüncü cismin çarpanından bağımsız olduğundan yeniden kullanıldı.

- +0,04 m/s için en küçük örnek uzaklığı ortak çarpanla 440,22 m, ayrı çarpanlarla 115,89 m. 150 m altında sırasıyla 0/9 ve 6/81 durum var. İkinci cisimle en yakın örnek 8537,895 s, uygulama %98, çarpanlar (2, 0,5, 0,5). Ortak çarpan karşılaştırmasında üçü de 0,5. Bu iki durumda yalnız aracın çarpanı değişiyor.
- Her iki taramada tüm koşullu alt sınırları geçen en düşük ideal yakıtlı aday −0,02 m/s (4,635 g). En küçük örnek mesafesi 269,38 m'den 178,86 m'ye indi. Kiriş arama toleransı 0,01 m, 30 m/s² bağıl ivme varsayımı altında. Eşiği belirsiz bırakan aralık yok.
- Python ile tekrar için `python differential_drag.py` ve `python -m unittest discover` (42/42). [Yerel kontrol](test_differential_drag.py) aynı kuvvet yasasında yoğunluk yerine Cd A/m değerini ölçekledi. RK45 (en çok 5 s adım) ve 8537,87 ±1 s içinde sınırlı minimizasyon iki kritik mesafeyi 0,02 m içinde yeniden üretti. Bu sayısal kontrol bağımsız fizik doğrulaması sağlamaz.

Çarpanlar gerçek atmosfer ölçümü veya olasılık dağılımı değildir. Sayımlar çarpışma olasılığı vermez. Yakıt optimumu ayrık adaylarla sınırlı. Uçuş için kullanılamaz. Dört hedef açık. Sonraki adım, daha sık ve bağımsız bir yörünge ürününde önceden seçilen G01/G02 ve G03/G05 çiftleri için zaman ve mesafe farklarını ölçmek. Eksik çiftler sonuçlara göre değiştirilmeyecek.


## 29 Aralık 2026 • Beş dakikalık bağımsız GNSS ürün kaynağı belirlendi

Önceki adımda önceden seçilmiş G01/G02 ve G03/G05 çiftleri için daha sık örnekli bağımsız ürün aranıyordu. CNES/CLS IGS Analysis Center kataloğu `GRG0OPSFIN_YYYYDDD0000_01D_05M_ORB.SP3` günlük final ürün ailesini GPS/GLONASS/Galileo için 5 dakikalık örnekleme ile belgeliyor. IGS, final birleşik yörüngeleri en tutarlı/yüksek kaliteli ürün sınıfı olarak tanımlıyor. Kaynakların erişim noktaları ve sabit deney protokolü [igs_5min_source.md](igs_5min_source.md) içinde kaydedildi.

Bu, mevcut 15 dakikalık GeoRinex test arşivinden daha sık bir aday kaynak sağlar. Ancak bu çalışmada günlük SP3 dosyasının baytları indirilmedi, hash sabitlenmedi ve G01/G02/G03/G05 kayıtları ayrıştırılmadı. Dolayısıyla yeni yörünge doğruluğu, yakın geçiş sonucu veya test başarısı iddia edilmiyor. Kaynak keşfi tek başına bağımsız doğrulama değildir.

Sonraki adım: tek bir günlük 5 dakikalık final SP3 dosyasını indirip orijinal dosya özeti, zaman sistemi, koordinat çerçevesi ve ürün başlığıyla sabitlemek; dört önceden seçilmiş uydu kaydını eksik/tekrarlı epoch kontrolleriyle çıkarmak; geçmiş veriden tahmin edip gelecekteki epoch'larda konum, RTN ve çift menzil hatasını raporlamak. Farklı analiz merkezi ürünü varsa yalnızca ürünler arası kıyas olarak kullanılacak. Dört hedefin bağımsız doğrulaması hâlâ açık. Uçuş için kullanılamaz.

## 29 Aralık 2026 • Beş dakikalık iki GNSS ürünüyle sabit çiftlerin tekrarı

Tam günlük CNES/CLS dosyası yerine aynı tarihe ait iki dış kaynaklı SP3 arşiv kesiti bulundu: CODE/AIUB MGEX final (dosya adı) ve CNES/CLS/GRGS (başlık; dağıtım sınıfı teyit edilmedi). [Kaynak ve SHA-256 tutanakları](gnss_dense_source.md) ham Git nesne özetleriyle doğrulandı. İki başlık GPS zamanı, IGb14 ve 300 s aralık içeriyor. Başlıklar 289 ve 288 epok bildirirken kesit gövdeleri sırasıyla 73 ve 55 epok içeriyor; tam günlük ürün değil. Özgün veri merkezi baytları ve üretim zamanı teyit edilmedi. Yalnız bu sabit arşiv özetlerine izin veren çıkarıcı [CODE](gnss_code.txt) ve [GRGS](gnss_grgs.txt) kesitlerini oluşturdu. G01/G02 ve G03/G05 çiftleri değiştirilmedi. Ortak 18:00–22:30 GPST desteğinden 28 Nisan 2021 19:00–22:00 sabit değerlendirme aralığı seçildi.

Başlangıç hızları yalnız başlangıç ve geçmiş konumlardan geri polinom türeviyle hesaplandı. Sabit kutup ve dönüş, başlangıçta hizalanmış eksenler; merkezî çekim + J2; MEO'da sürüklenme yok. 36 sonraki 5 dakikalık kayıt tahmine girmedi. RTN referans eksi tahmin olarak hesaplandı. Her çiftin bağıl ECEF konum polinomunda mesafe karesinin yerel türev kökleri ve uçlar aranarak referans minimum oluşturuldu; 9 ve 7 noktalı 5 dk ve 7 noktalı 15 dk aralıklı polinomlar karşılaştırıldı.

| Başlangıç modeli | CODE en büyük konum farkı (m) | GRGS en büyük konum farkı (m) | İki üründe en büyük çift menzil hatası (m) |
|---|---:|---:|---:|
| 9 konum, 5 dk (40 dk geçmiş) | 403,94 | 404,44 | 337,74 |
| 13 konum, 5 dk (60 dk geçmiş) | 377,66 | 393,77 | 326,26 |
| 5 konum, 15 dk (60 dk geçmiş) | 5021,22 | 5021,26 | 7426,25 |
| 5 konum, 5 dk (20 dk geçmiş) | 453,64 | 453,33 | 417,33 |

Aynı süreli karşılaştırmada polinom derecesi, aynı dereceli karşılaştırmada geçmiş süre de değişiyor; bu saf örnekleme aralığı deneyi değil. 9 konumlu modelde 120 s yerine 30 s azami adımda en büyük konum farkı değişimi 0,001 m altında. İki dış ürünün 37 ortak epoktaki en büyük konum farkı dört uydu boyunca 0,03444 m; en büyük çift menzil farkı 0,02179 m. Ürünler ortak gözlemlerden yararlanabilir; bu fark gerçek hata veya bağımsız fiziksel ölçüm değildir.

Önemli karşı örnek: iki çift için de 19:00'daki başlangıç epoku minimum (yaklaşık 45.798 ve 49.903 km; yakın geçiş değil). Tüm modeller bu minimumu başlangıç konumunu doğrudan girdikleri için tutturdu; buna rağmen sonraki menzil farkı yüzlerce metre ile 7,4 km arasında. Sıfıra yakın minimum farkı bu veri üzerinde öngörü başarısını göstermez. Geometri değiştirilmedi; anlamlı gelecek iç minimum taraması doğrulanmış sayılamaz.

Tekrar: `python gnss_dense.py` ve [çıktı](gnss_dense.json); `python -m unittest discover -v` 47/47 geçti (5 yeni, 42,107 s; Python ortamında NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, scikit-learn 1.8.0). Yeni testler kaynak kesit özetleri, eksik/tekrarlı epoch ve uydu kayıtları, bozuk GPS metadata, gelecek kayıtlarına kör başlangıç, analitik iç ve uç minimumlar ve replay sonuçlarını kapsıyor.

Dört ana hedef ayrı ayrı açık: yörünge tahmini dış ürün karşılaştırmasıyla kısmen sınandı; gerçek kaçış ve gerçek yakıt ölçümü yok; iki çiftin gelecekteki iç minimumu ve katalog kapsamı henüz doğrulanmadı. Sonraki adım: bu iki çift korunarak daha uzun, tam günlük 5 dk ürünlerini edinmek (veya başka bir tarihi sonuçları görmeden sabitlemek), başlangıçtan sonraki iç minimumları test etmek. Eş zamanlı LEO ürünleriyle ayrı sürüklenme belirsizliği, daha geniş manevra zamanları ve dönüş maliyeti ayrıca açık. Uçuş için kullanılamaz.

## 30 Aralık 2026 • Önceden sabitlenmiş çoklu başlangıçla ileri tahmin

Tam günlük dosya sanılan CODE kaynağının gövdesi aslında 73 epoch (18:00–00:00) içeriyor; başlık 289 epoch bildiriyor. Bu nedenle tam gün doğrulaması iddia edilmedi. Bunun yerine aynı sabit CODE/IGb14/5 dakika kesitinde, aralık seçimi yapılmadan 19:00, 20:00 ve 21:00 GPST başlangıçları belirlendi. G01/G02 ve G03/G05 çiftleri korunarak her başlangıçta yalnız 9 geçmiş konumdan hız tahmini yapıldı ve 1 saat ileriye 12 epoch yayıldı. MEO sürüklenmesi kapalı, merkezî çekim + J2, DOP853 ve 30 s azami adım kullanıldı.

- 19:00 başlangıcında uydu başına en büyük ileri konum hatası 21,29–32,69 m, çift menzil hatası 29,97 m (G01/G02) ve 31,34 m (G03/G05).
- 20:00 başlangıcında değerler 22,49–40,66 m, çift menzil hatası 18,63 m ve 37,66 m.
- 21:00 başlangıcında değerler 25,76–41,65 m, çift menzil hatası 66,73 m ve 19,77 m. G03/G05 için en küçük örneklenmiş menzil başlangıçta değil, 3600 s sonra oluştu. Buna rağmen mesafe yaklaşık 49.939 milyon metreydi; bu bir yakın geçiş veya çarpışma vakası değildir.

Tekrar: `python gnss_windows.py`; `python -m unittest discover -v` 49/49 geçti. Yeni testler başlangıçların geçmiş/future sınırlarını, yalnız geçmiş konumla başlatmayı, çoklu başlangıç metriklerini ve 21:00'daki gelecek iç minimum karşı örneğini kapsıyor. Bu deney aynı analiz ürününün iç tekrarıdır, fiziksel ölçüm veya bağımsız doğruluk gerçeği değildir. Atmosferik sürüklenme MEO için kapalıdır. Kaçış ve yakıt hedefleri hâlâ doğrulanmadı. Sonraki adım, eksiksiz ve üretim zamanı doğrulanmış ikinci analiz merkezi ürününde aynı üç başlangıcı byte hash ile karşılaştırmak; ürün yoksa bu sonucu genişletilmiş katalog doğrulaması olarak etiketlemektir. Uçuş için kullanılamaz.

### Yayın kaydı — 29 Aralık 2026

[İngilizce LinkedIn araştırma paylaşımı ve teknik ilk yorum](https://www.linkedin.com/feed/update/urn:li:activity:7543633280043237376/) Taha Can Tilkioğlu'nun kişisel profilinde doğrulandı. 42 saniyelik 1080×1350 araştırma videosu, özgün enstrümantal ses ve İngilizce görseller ile özel kapak yüklendi. Bu kayıt 28 Aralık sürüklenme paylaşımından farklıdır; aynı GNSS bulgusunu yeniden paylaşma. Deney verisi ve kodu [c5daccea](https://github.com/tilkitaha/Project-SATURN/commit/c5daccea6068de6b0740307ca1e502419ae9e8d0) commit'inde. Sonraki araştırma adımı yukarıdaki gibi açık.

## 30 Aralık 2026 • Yayın paketi

Çoklu başlangıç karşı örneği için İngilizce birinci tekil kişi gönderisi, teknik ilk yorum, 42 saniyelik 1080×1350 hareketli veri videosu, özgün ses ve sinematik kapak hazırlandı ve yerel olarak çözümlendi. Bu otomasyon çalışmasında kişisel LinkedIn tarayıcı oturumu veya bağlı LinkedIn yayın aracı mevcut değildi. Bu nedenle gönderi yayınlanmış ya da doğrulanmış olarak kaydedilmedi. Taslak [SATURN-Windows-LinkedIn-EN.txt](SATURN-Windows-LinkedIn-EN.txt) içindedir. Yayın, doğrulanabilir bir LinkedIn oturumu bağlandığında yapılmalıdır.

## 31 Aralık 2026 • CODE–GRGS aynı-protokol karşılaştırması

Önceden sabitlenen G01/G02 ve G03/G05 çiftleri ile 19:00, 20:00 ve 21:00 GPST başlangıçları GRGS kesitinde de çalıştırıldı. Her ürün için 9 geçmiş 5 dakikalık konumdan başlangıç hızı çıkarıldı, bir saat ileriye DOP853 + merkezî çekim + J2 ile yayıldı ve 30 s azami adım kullanıldı. CODE gövdesi 73, GRGS gövdesi 55 epoch; üç başlangıç için her ikisinde de tam gelecek penceresi var.

- Üç başlangıçta da G01/G02 minimumu 0 s, G03/G05 minimumu sırasıyla 0 s, 0 s ve 3600 s olarak kaldı. 21:00'daki gelecekteki minimum karşı örneği ikinci üründe de tekrarlandı.
- GRGS–CODE maksimum uydu konum-hatası farklarının mutlak üst sınırı 0,357 m.
- Çift menzil-hatası farklarının mutlak üst sınırı 0,848 m. Bu, ürünler arası sonuç farkının aynı protokolde bir metreden küçük olduğunu gösterir.
- İki ürünün başlangıç minimum menzilleri farkı 0,018 m'den küçük kaldı. Çiftler hâlâ yaklaşık 45,8–49,9 milyon metre ölçeğinde, yakın geçiş değildir.

Tekrar: `python gnss_windows_compare.py`; `python -m unittest discover -v` 50/50 geçti. Yeni karşılaştırma, aynı başlangıç ve çift anahtarlarının korunmasını ve ürünler arası metrik farklarını sınar. GRGS dağıtım sınıfı başlıktan kesinleştirilmedi, ürünler ortak izleme gözlemlerini ve standartları paylaşabilir. Bu nedenle bu sonuç bağımsız fiziksel truth veya operasyonel doğruluk değildir. MEO sürüklenmesi kapalıdır. Kaçış ve yakıt hedefleri hâlâ doğrulanmadı. Sonraki adım, üretim zamanı ve tam günlük kapsamı doğrulanmış ikinci ürünle aynı üç başlangıcı yeniden çalıştırmak veya mevcut ürün sınırlamasını açıkça sonlandırmaktır. Uçuş için kullanılamaz.

## 31 Aralık 2026 • Yayın paketi

CODE–GRGS karşılaştırması için önceki GNSS paylaşımını tekrarlamayan İngilizce gönderi, teknik ilk yorum, 42 saniyelik 1080×1350 özgün müzikli veri videosu ve sinematik kapak hazırlandı; video ve ses akışı çözümlendi. Bu çalıştırmada kişisel LinkedIn tarayıcı oturumu veya bağlı LinkedIn yayın aracı mevcut olmadığı için yayın yapılmış olarak kaydedilmedi. Taslak [SATURN-Compare-LinkedIn-EN.txt](SATURN-Compare-LinkedIn-EN.txt) içindedir.

## 1 Ocak 2027 • SP3 kapsam denetimi

Tam günlük ürün bekleyen adım için `sp3_audit.py` eklendi. Denetleyici SP3 başlık epoch sayısını, gerçek gövde epoch sayısını, aralığı, ardışıklığı ve G01/G02/G03/G05 kayıt bütünlüğünü kontrol ediyor. Pinned CODE dosyası başlıkta 289, gövdede 73 epoch içeriyor ve 18:00–00:00 UTC arasında ardışık. Pinned GRGS dosyası başlıkta 288, gövdede 55 epoch içeriyor ve 18:00–22:30 UTC arasında ardışık. İki dosya da 300 s aralıklı, fakat `complete_daily=false` ve başlık-gövde eşleşmesi yok.

Bu denetim, kesitlerin tam günlük ürün gibi yanlış yorumlanmasını kod seviyesinde engelleyen bir sınır koyuyor. `python sp3_audit.py` ile tekrar edilir. `python -m unittest discover -v` sonucu 53/53 geçti. Yeni testler eksik EOF, seçilen uydu kayıtları, bozuk metadata ve iki pinned kaynağın gerçek kapsamını kapsıyor. Yeni bilimsel doğruluk iddiası yok. Sonraki adım, tam günlük ve üretim zamanı doğrulanmış ikinci ürün baytları bulunana kadar mevcut ürünlerle yapılan sonucun kapsamını bu açık kesit sınırıyla korumak. Uçuş için kullanılamaz.

## 2 Ocak 2027 • Kaçış eşiği ve yakıt hesabının bağımsız integratör kontrolü

`escape_check.py`, mevcut yakın geçiş taramasından ayrı bir iki-cisimli kaçış testi ekliyor. 6778137 m yarıçaplı dairesel yörüngede analitik parabolik eşik 3176,420800 m/s. 500 kg araç ve 220 s özgül itki varsayımıyla Tsiolkovsky hesabı 385300,731 g itici yakıt veriyor. Eşiğin −0,01 m/s altında özgül enerji −108,45 J/kg, +0,01 m/s üstünde +108,45 J/kg oldu. Eşik toleransı 1e−6 J/kg ile sınırlı.

DOP853 ve RK45, 7200 s boyunca iki-cisimli merkezi çekimde 5 s azami adımla karşılaştırıldı. En büyük enerji korunumu sapmaları sırasıyla 2,02e−7 ve 2,12e−7 J/kg, integratörler arası son enerji farkı 2,61e−7 J/kg. `python escape_check.py` ile tekrar edilir. Tüm testler 57/57 geçti.

Bu, gerçek kaçış manevrası veya yakıt kapasitesi değildir. Atmosfer, J2, üçüncü cisimler, kütle değişiminin yörüngeye etkisi, yönlendirme, kayıplar ve görev kısıtları modellenmedi. Sonraki adım, bu analitik eşiği J2 + sürüklenme modeline yalnızca offline duyarlılık testi olarak bağlamak ve kaçış sonrası sentetik cisim taramasında yakıt/mesafe Pareto tablosu üretmek. Uçuş için kullanılamaz.
