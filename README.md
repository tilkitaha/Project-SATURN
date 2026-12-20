# Project SATURN • Yörüngede yakın geçiş uyarıları
20 Aralık 2026 | Araştırma prototipi | Uçuş ve manevra kararlarında kullanılamaz

## Manevra simülasyonu

[Deneyin kapsamı ve sonuçları](PROGRESS.md) · [Yörünge modeli](planner.py) · [Belirsizlik deneyi](dispersion.py)

Bağımlılıklar kurulduktan sonra `sh simulate.sh` ile sentetik deneyi yeniden üretin. Ham ESA dosyaları gerekmez. `python -m unittest -v` ile testleri çalıştırın. Bu deney aşağıdaki tarihsel ESA analizinden ayrıdır.

## ESA kayıtlarında temel sonuç

Bir yakın geçişin son risk tahmini, daha önceki bir uyarıyı gizleyebilir. ESA kayıtlarında son 72 saatte en az bir mesajı bulunan 10.639 olayın 645'inde bildirilen olasılık en az milyonda bire ulaştı. SQLite kaydı her iki oynatmada da 645 benzersiz olay sakladı. Bu sayı fiziksel çarpışma sayısı veya tahmin doğruluğu değildir.

| Son mesajı kontrol aralığı | Geçişten 72 saat önce başlarsa kaçan | Başlangıç saati değişince kaçan | İlk düzende yakalananların ortanca gecikmesi |
|---|---:|---:|---:|
| 1 saat | 0 | 0 | 29 dk |
| 3 saat | 3 | 0–3 | 97 dk |
| 6 saat | 8 | 1–9 | 211 dk |
| 12 saat | 70 | 30–70 | 404 dk |

monitor.py ve phase.py son 72 saati, geçiş anı hariç, her olayın kendi tahmini geçiş zamanına göre oynatır. Başlangıç kayması beş dakika aralıklıdır. Altı saatlik ilk düzende altı olay son kontrolden sonra yükseldi, iki olayda yüksek ölçüm bir sonraki kontrolde görünmedi. Bu yapay karşılaştırma ESA'nın çalışma düzeni hakkında bilgi vermez. Tüm mesajları sırayla okuyan bir periyodik sistem de uyarıları saklayabilir. Gerçek teslim saatleri, iletişim kayıpları ve müdahale süresi bilinmiyor.

## Kayıt özelliğinin kanıtı

Boş bir veritabanı, tek bir kaynak, benzersiz ve tutarlı mesaj kimlikleri, geçerli veriler ve başarılı işlemler varsayılır. İlk n mesajdan sonra uyarı tablosundaki olaylar tam olarak en az bir log10 risk değeri −6 veya üstü olan olaylardır. Başlangıçta iki küme de boştur. Sonraki mesaj eşik altındaysa veya aynen yinelenirse küme değişmez. Eşiğe ulaşırsa olay kimliği eklenir. Birincil anahtar ikinci bir satırı önler. Mesaj ve uyarı aynı işlemde yazılır. Böylece tümevarımla özellik her n için geçerlidir. Geliş sırası olay kümesini değiştirmez. İlk kaydedilen mesajın kimliği değişebilir. Kaybolan veya hatalı mesajlar kapsam dışıdır. Kayıt bir operatöre teslim garantisi vermez.

latch.py iki sırada da 7.401 yinelenen girdi ekler ve bağlantıyı kapatıp açar. Süreç çökmesi veya disk arızası test edilmedi. Uyarı kaydı geometriden ve modelden bağımsızdır. Araştırma kodu tam bir CCSDS mesaj alıcısı değildir.

## Geometri ve sınırları

Her cisim için konum kovaryansı C, standart sapma ve korelasyonlardan kurulur. geometry.py rasyonel aritmetikle C ve m²I−C matrislerinin tüm asal minörlerini denetler. İkinci matrisi pozitif yarı tanımlı yapan en küçük negatif olmayan tamsayı m, en büyük eksenin standart sapmasını metre cinsinden yukarı yuvarlar. Dönme bu sınırı değiştirmez.

Bağıl konum x ve sabit bağıl hız v için nominal en küçük mesafenin karesi d² = x·x − (x·v)²/(v·v). Her konum hatasının normu tüm karşılaşma boyunca k mᵢ ile sınırlıysa ters üçgen eşitsizliği gerçek mesafeyi en az d − k(m₁+m₂) yapar. Dolayısıyla d > R + k(m₁+m₂) ve birleşik temas yarıçapı en fazla R ise bu modelde temas olamaz. R için iki span değerinin toplamı varsayıldı. Gerçek araç geometrisi doğrulanmadı. k=6 deneysel bir seçimdir.

Merkezlenmiş, doğru kalibre edilmiş üç boyutlu Gauss hataları tek bir sabit konum ötelemesi olarak uygulanırsa iki hata sınırından en az birinin aşılma olasılığı en fazla 2 Pr(χ²₃ > 36) ≈ 1,50 × 10⁻⁷ olur. Bu hesap bağımsızlık gerektirmez. Zamanla değişen hata, yörünge eğriliği, hız hatası ve manevra bu hesabı geçersiz kılabilir. Bu değer ölçülmüş bir uçuş güvenliği oranı değildir.

| Ön bilgi kesimi | Değerlendirilen | Koşulu sağlayan | Bu grupta sonraki herhangi bir eşik aşımı | Bu grupta son mesajda yüksek |
|---|---:|---:|---:|---:|
| 48 saat | 8.287 | 3.242 | 0 | 0 |
| 72 saat | 7.741 | 1.935 | 4 | 0 |

1567, 6006, 8524 ve 8597 numaralı olaylar, 72 saatte takibi durdurma fikrine karşı örnektir. 48 saatteki sıfır sonuç da güvence sağlamaz. Bağımsız ve aynı dağılımlı örnek varsayımıyla 0/3.242 için tek taraflı %95 üst sınır yaklaşık %0,0924 olur. Görevler ve seçilmiş örnekler bu varsayımı zayıflatır. İki pencere örtüşür. Hiçbir koşul uyarı silmez.

## Öğrenme deneyi

saturn.py son 24 saatte geçiş öncesi veya tam geçiş anında bir mesajı ve kesimden önce en az bir mesajı olan olayları alır. Negatif kalan süreli satırlar dışarıda kalır. Son geçerli mesaj hedefi belirler. 19 görev 5 gruba ayrıldı. Her görev bir kez doğrulamada, o turda eğitim dışında kaldı. Aynı ikincil cismin farklı görevlerde bulunması dışlanamaz. Veri zaman sıralı bağımsız doğrulama sağlamaz.

48 saatte eşik tek başına 308 olay seçerek 67 yüksek sonucun 48'ini kapsadı. Her grupta %2 ek kapasiteyle 471 seçimde son risk sırası 56, ExtraTrees 54, geçmiş tepe 49, ölçeklenmiş risk 51 yüksek sonucu buldu. 72 saatte 593 seçimde son risk ve ExtraTrees 56 yüksek sonucun 46'sını buldu. Model skorları kalibre olasılık değildir. Kör dosyadaki 2.167 olaydan 788'i geometrik koşulu sağladı. Son etiketleri yoktur. Bu dosyadan başarı oranı çıkarılamaz.

## Yeniden çalıştırma

Python 3.12 ortamında paketi açıp bu klasörde çalıştırın.

    python -m pip install -r requirements.txt
    sh run.sh

Ham dosyalar dağıtıma dahil edilmedi. İlk çalıştırma ESA'dan iki dosyayı indirir ve hashes ile doğrular. Mevcut kopyalar için ESA_DIR ortam değişkenini klasörün mutlak yoluna ayarlayın. Python doğrulamalarını kapatmayın. CSV dosyalarında event_id yalnızca kendi veri kümesi içinde anlamlıdır. replay dosyalarında latest2 ve trees2 temel uyarılara %2 ek inceleme kapasitesi ile yapılan seçimleri gösterir. alerts.csv içinde boş poll_hours altı saatlik ilk düzende olayın görülmediğini gösterir. Ayrıntılar audit.txt, stress.txt, phase.csv, spikes72.csv ve tests.txt içindedir.

## Açık doğrulama ihtiyacı

Kuralı değiştirmeden bağımsız tarihli, gerçek teslim saatleri ve manevraları bilinen kayıtlarda sınamak gerekir. Kayıp ve geciken mesajlar, yanlış uyarı yükü ve karar için kalan süre birlikte ölçülmelidir. Gerçek araç boyutları ve bağımsız yörünge çözümü olmadan güvenli geçiş ilan edilemez. Yöntemin literatürde ilk olduğu ileri sürülmüyor.

## Kaynaklar

- [ESA Kelvins veri tanımı ve dosyalar](https://kelvins.esa.int/collision-avoidance-challenge/data/)
- [ESA yarışma eşiği](https://kelvins.esa.int/collision-avoidance-challenge/scoring/)
- [ESA yarışma sonuçları ve araştırma makalesi](https://kelvins.esa.int/collision-avoidance-challenge/results/)
- [NASA CARA risk değerlendirmesi](https://www.nasa.gov/cara/step-2-close-approach-risk-assessment/)
