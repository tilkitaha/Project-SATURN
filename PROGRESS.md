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
