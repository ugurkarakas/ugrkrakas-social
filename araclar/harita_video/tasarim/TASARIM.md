# Harita videoları · tasarım şablonu

Mekan, bölge ve etkinlik öneren harita videoları bu tasarıma göre üretilir. `sablon.html` ve `sablon_pro.html` güncellenirken ya da yeni bir harita şablonu yazılırken bu dosyadaki kurallar esas alınır.

![Beş sahne](onizleme/hepsi.jpg)

- Referans kareler: `01-kapak.html` … `06-yorum.html`. Tarayıcıda açılırlar, 1080×1920 boyutundadırlar.
- Önizlemeler: `onizleme/`
- Örnek fotoğraflar: `gorseller/` (Unsplash, krediler aşağıda)
- Video isteme komutu (normal ya da yorum bitişi): [`KOMUT.md`](KOMUT.md)
- Düzenlenebilir tasarım kanvası: https://claude.ai/artifact/P3tBswJKFwdnSa5efLa1F9

## Temel fikir

Fotoğraf "burası nasıl bir yer" sorusunu, harita "şehrin neresinde" sorusunu cevaplar. Konum gösteren sahnelerde fotoğraf ekranı doldurur, harita ekranın alttaki üçte birinde, kenarlardan 48 px, alttan 78 px boşluklu, köşeleri yuvarlak bir kart olarak durur; boşluklardan arkadaki fotoğraf görünür. Pin bu kartın tam ortasındadır. İkisinin birleştiği yer sert bir çizgi değil, şeffaf bir geçiştir: harita yukarı doğru silinerek fotoğrafa karışır. Öncelik her zaman fotoğraftadır; harita yalnızca konumu göstermeye yetecek kadar yer kaplar. Gösterilen yer (pin ya da rota) haritada ortalanır.

## Sahneler

| # | Sahne | Düzen | İçerik |
|---|---|---|---|
| 01 | Kapak | Tam ekran fotoğraf | Üst satır, mono etiket ("ŞEHİR REHBERİ"), büyük başlık, tek cümle |
| 02 | Mekan | Tam ekran fotoğraf + alttaki 1/3 harita | Sıra ve kategori (`02 / 05 · MANZARA`), mekan adı, tek cümle, 3 bilgi (Konum, Ne zaman, Metro), pin |
| 03 | Bölge rotası | Tam ekran fotoğraf + alttaki 1/3 harita | Sıra ve durak sayısı (`03 / 05 · BÖLGE ROTASI · 4 DURAK`), başlık, 3 bilgi (Bölge, Başlangıç, Bitiş), haritada numaralı rota ve durak adları |
| 04 | Etkinlik | Tam ekran fotoğraf + alttaki 1/3 harita | Tarih satırı (`31 ARALIK · PERŞEMBE · YILBAŞI`), başlık, tek cümle, 3 bilgi (Konum, Saat, Metro), pin |
| 05 | Kapanış | Tam ekran fotoğraf | "Rotayı kaydet." başlığı, Kaydet ve Takip et butonları, "Sıradaki rota" kartı |
| 06 | Yorum çağrısı | Tam ekran fotoğraf | "Yorumlara" + dev anahtar kelime (`NOEL`) + "yaz, haritanın tamamını DM'den atayım.", yorum butonuna inen ok |

Mekan ve etkinlik sahneleri ihtiyaca göre tekrar eder. Sıra numarası (`02 / 05`) ve üstteki ilerleme çubuğu buna göre güncellenir.

## Instagram güvenli alanı (zorunlu)

Videodaki her yazı, pin, yer adı ve buton Instagram'ın güvenli alanında durur. Ölçüler Meta'nın 9:16 Reels kuralıdır (üst %14, alt %35, kenarlar %6):

| Kenar | Boş bırakılan | Orada ne var |
|---|---|---|
| Üst | 270 px | Durum çubuğu, "Reels" başlığı, kamera |
| Alt | 672 px | Kullanıcı adı, açıklama, müzik adı |
| Sol | 65 px | Ekran kenarı |
| Sağ | 120 px | Beğen, yorum, paylaş, kaydet butonları |

**Güvenli kutu: x 65–960, y 270–1248 (895×978 px).** Bu kutunun dışına yalnızca fotoğraf ve en alttaki harita taşar. Başlık, açıklama ve bilgi satırı çıkmaz.

Kontrol: Referans kareleri adresin sonuna `?guvenli` ekleyerek açınca kapalı bölgeler pembe, güvenli kutu sarı çizgiyle görünür (`onizleme/guvenli-alan.jpg`). Yeni şablon ya da video karesi yayından önce bu şekilde kontrol edilir.

![Güvenli alan](onizleme/guvenli-alan.jpg)

## Izgara

- Kare: 1080×1920, 30 fps.
- Yazı kenarları: solda 72 px, sağda 120 px.
- Üst satır (`@ugrkrakas` ve `PARİS — 0N`): `top: 276px`. Mekan sahnelerinde ilerleme çubuğu bu satırın hemen üstündedir (5 eşit parça, 5 px yükseklik, 8 px aralık; dolu parçalar beyaz, boş parçalar %35 beyaz).
- Fotoğraf tam ekrandır (`object-fit: cover`, 1080×1920).
- **Harita kartı:** `left: 48px; right: 48px; top: 1250px` (984×592 px; alttan 78 px boşluk), `border-radius: 24px`, `box-shadow: 0 10px 40px rgba(0,0,0,.35)`. Kartın etrafındaki 48 px'lik boşluklarda fotoğraf görünür.
- **Ortalama (zorunlu):** Haritada gösterilen pin, haritanın hem yatay hem dikey ortasındadır: x 540, y 1546 (kartın kendi içinde 492, 296). Haritanın `viewBox`'ı buna göre hesaplanır: en-boy oranı 984:592, `x0 = pin.x − genişlik/2`, `y0 = pin.y − yükseklik/2`. Rotada durakların ve adlarının kapladığı alanın ortası bu noktaya getirilir.
- Mini şehir haritası kartın sağ üst köşesinde, 20 px içeride: `right: 68px; top: 1270px`, 140×106 px.
- Fotoğraf üzerindeki yazı bloğu `bottom: 720px` hizasında, yani 1200 px'te biter.
- Ayrı bir konum etiketi yoktur. Semt ya da bölge bilgi satırında "Konum" olarak yazılır.
- Not: Haritanın alt kısmı Instagram'ın kullanıcı adı ve açıklama satırlarıyla bilerek üst üste gelir. Bu bir istisnadır; yazılar yine güvenli kutunun içinde kalır, harita kartı 1250 px'te, güvenli kutunun hemen altında başlar.
- Tam ekran sahnelerde (kapak, kapanış) yazı bloğu `bottom: 672px` hizasında biter.
- Her sahnede tek ana cümle olur. Güvenli kutu dar olduğu için uzun açıklama videoya değil caption'a yazılır.

## Yorum çağrısı (anahtar kelime)

Etkileşimi artırmak için izleyiciden yoruma tek bir kelime yazması istenir; karşılığında rotanın tamamı DM'den gönderilir. Bu sahne kapanışın yerine ya da hemen önüne konur.

Sahne bir arayüz parçası (yorum kutusu, avatar, buton, ikon, bilgi satırı) gibi görünmez. Tamamen tipografiyle, senin ağzından konuşan tek bir cümle olarak kurulur:

- **"Yorumlara"**: 52 px, ağırlık 500.
- **Anahtar kelime**: 300 px, ağırlık 700, harf aralığı −0.06em, beyaz. Sağında vurgu renginde 14 px genişliğinde imleç çizgisi. Ekrandaki en büyük öğe budur.
- **Cümlenin devamı**: 44 px, ağırlık 500, küçük harfle başlar: "yaz, haritanın tamamını DM'den atayım."
- **Ok**: Cümlenin altından sağ alta, Instagram'ın yorum butonuna doğru inen beyaz, el çizimi hissi veren tek bir kavisli ok (6 px çizgi).
- **Yerleşim**: Yazı bloğu `bottom: 720px` hizasında, güvenli kutunun içinde biter. Ok güvenli kutunun altına taşabilir, çünkü yorum butonunu göstermesi gerekir.
- **Anahtar kelime seçimi**: Tek kelime, büyük harf, videonun konusuyla ilgili ve kolay yazılır (`NOEL`, `PARİS`, `ROTA`). Caption'daki ve DM otomasyonundaki kelimeyle birebir aynıdır. Uzun kelimelerde (6 harften fazla) boyut 300 px'ten aşağı inilerek tek satıra sığdırılır.
- **Hareket**: Kelime harf harf yazılır (harf başına 0.12 sn), imleç yanıp söner, ardından ok çizilerek belirir. Sahne 3 sn sürer.
- **Caption**: İlk satırda aynı çağrı tekrarlanır: "Yorumlara NOEL yaz, haritanın tamamını DM'den atayım."

## Renkler

| Ad | Değer | Kullanım |
|---|---|---|
| Vurgu | `#2B4BFF` (kobalt) | Pin, rota çizgisi, ilk durak, mono etiketler. Alternatifler: `#FF4F1F`, `#0E8A5F`, `#121212` |
| Mürekkep | `#121212` | Koyu metin, durak numaraları |
| Kağıt | `#F6F3EE` | Kartlar |
| İkincil metin | `#6B6760` | Kart üzerindeki etiketler |
| Beyaz | `#FFFFFF` | Fotoğraf üzerindeki metin, konum etiketi |

Fotoğraf üzerindeki metnin okunması için yalnızca fotoğrafın üst ve alt kenarında karartma kullanılır. Üstte `rgba(18,18,18,.45) → .05` (ilk %12), yazının arkasında `.62` (%50–66), haritaya doğru `.15`'e iner. Böylece geçişte fotoğraf kararmadan haritaya karışır. Tüm fotoğrafı kaplayan renkli degrade kullanılmaz.

### Harita renkleri (açık, sade)

| Öğe | Renk |
|---|---|
| Şehir dışı zemin | `#E4DFD5` |
| Şehir içi zemin | `#F2EEE7` |
| Yollar ve çevre yolu | `#FFFFFF` |
| Su (nehir, deniz) | `#B7CDD6` |
| Park ve orman | `#D3DCC6` |
| Yer adları | `#121212`, ikincil adlar `#8A857C`. Etrafında `#F2EEE7` hale olur (paint-order: stroke) |

MapLibre ile gerçek harita kullanırken `positron` stilinin katmanları bu renklere boyanır. Bina, POI ikonu ve kalabalık etiketler kapatılır. Yalnızca su, park, ana yollar ve şehir sınırı kalır.

## Yazı

- Yazı tipi: **Geist** (`fonts/Geist-*.ttf`), etiketler için **Geist Mono** (`fonts/GeistMono-Medium.ttf`). Lisans: SIL OFL, `fonts/LICENSE-Geist.txt`.
- Kapak başlığı: 150–168 px, ağırlık 600, satır yüksekliği 0.9, harf aralığı −0.05em.
- Sahne başlığı: 92–104 px, aynı ayarlar. Başlık güvenli kutunun 895 px genişliğine sığmalıdır; uzun adlarda 92 px kullanılır.
- Gövde: 32–36 px, satır yüksekliği 1.35–1.4, %90 opaklık.
- Bilgi satırı: etiket 22 px %70 opaklık, değer 30 px ağırlık 600. Değerler arasında 56 px boşluk.
- Mono etiket: 20–22 px, harf aralığı 0.08em, büyük harf.

## Bileşenler

- **Mini şehir haritası:** Harita kartının sağ üstünde, 140×106 px, 3 px beyaz çerçeve, 14 px köşe. Şehrin tamamını gösterir. Yakınlaştırılan alan vurgu renginde kutuyla işaretlenir (%15 dolgu).
- **Pin:** Vurgu renginde dolu daire, beyaz çerçeve, etrafında %16 opak hale. Adı pinin üstünde, ortalı yazılır.
- **Durak numarası:** Daire içinde beyaz rakam. İlk durak vurgu renginde, diğerleri `#121212`. Rota çizgisi vurgu renginde, düz, uçları yuvarlak (noktalı çizgi kullanılmaz).
- **Butonlar (kapanış):** 100 px yükseklik, 24 px köşe. Birincil beyaz dolgu ve koyu yazı, ikincil beyaz çerçeve.
- **Kartlar:** Kağıt rengi, 24–36 px köşe, gölgesiz ya da çok hafif gölgeli. Buzlu cam efekti kullanılmaz. Harita kartı bunun istisnasıdır: 24 px köşe ve fotoğraftan ayrılması için belirgin gölge.

## Harita detayı (video)

Tasarımdaki çizim harita yalnızca yerleşimi gösterir. Videoda harita kartının içi **gerçek haritadır**: `uret.js` ile aynı kaynak (OpenFreeMap `positron` stili, MapLibre), bu dosyadaki harita renklerine boyanır.

- **Görünenler:** Su ve nehirler, parklar, bina tabanları (düz, 2D, `#E9E4DA`, kenar çizgisi yok), ana ve ara sokaklar, metro durağı simgeleri (yalnızca sahnede adı geçen durak, vurgu renginde küçük daire).
- **Yazılar:** Sadece gösterilen yerin adı (pin üstünde) ve en fazla 2–3 önemli sokak ya da semt adı, `#8A857C`. Haritanın kendi etiketlerinin geri kalanı kapatılır. POI ikonları, otobüs durakları, tek yönlü ok işaretleri gösterilmez.
- **Yakınlık:** Mekan ve etkinlikte zoom 15.5–16 (sokaklar ve bina tabanları okunur), bölge rotasında 14–14.5. Mini şehir haritası her zaman şehrin tamamı.
- **Kamera düz kalır:** `pitch: 0`, `bearing: 0`. 3D binalar, eğik kamera ve yörünge (dönme) bu şablonda kullanılmaz; küçük bir kartın içinde baş döndürür ve yapay durur.
- **Ortalama:** Kamera merkezi her karede pinin koordinatıdır; pin kartın tam ortasında kalır.

## Hareket (video)

Hareketler kısa, yavaş ve az sayıdadır. Her sahnede aynı anda en fazla iki şey hareket eder.

- Toplam süre 15–20 sn. Kapak 2 sn, her mekan veya etkinlik 2.5–3.5 sn, kapanış ya da yorum sahnesi 2–3 sn.
- **Fotoğraf:** Sahne boyunca %100'den %105'e çok yavaş yakınlaşma (lineer). Kaydırma, dönme yok.
- **Harita kartı:** Sahne başında 24 px aşağıdan, opaklık 0'dan 1'e gelir (0.5 sn, `cubic-bezier(.2,.8,.2,1)`). Kart sabit kalır; içindeki harita hareket eder.
- **Harita kamerası:** Bir önceki zoomun 1 seviye gerisinden hedef zooma yakınlaşır (1.2 sn, ease-out). Sonra sahne bitene kadar 0.1 zoom daha süzülür. Pin hep merkezde kalır.
- **Pin:** Kamera durunca belirir: 12 px yukarıdan iner, 0.3 sn, tek ve küçük bir sekmeyle oturur. Etrafındaki hale bir kez yavaşça genişleyip solar (1.2 sn). Sürekli nabız atan hale yok.
- **Rota:** Çizgi durakları sırayla birleştirerek çizilir (durak başına 0.35 sn). Numara, çizgi o durağa vardığında belirir.
- **Yazılar:** Başlık satır satır, 20 px aşağıdan maskeyle açılır (0.45 sn, satırlar arası 0.08 sn). Açıklama ve bilgi satırı 0.15 sn sonra solarak gelir. Harf harf animasyon yalnızca yorum sahnesindeki anahtar kelimede kullanılır.
- **Geçiş:** Sahneler arasında düz kesme. İsteğe bağlı olarak yeni fotoğraf 0.25 sn'lik kısa bir itmeyle (push) gelir. Soldurma, bulanıklaştırma, ışık sızması, zoom-blur geçişleri kullanılmaz.
- İlk karede hareket olur (fotoğraf yakınlaşması zaten başlamış). Videoya durağan bir kareyle başlanmaz.

### Kaçınılacaklar (yapay görünmemesi için)

- Film greni, vinyet, ışık sızması, parlama (glow), neon, renkli degrade arka planlar.
- 3D binalar, eğik ya da dönen kamera, harita üzerinde parlayan çizgiler, sürekli nabız atan pinler.
- Zıplayan, sekip duran, aşırı yaylanan (elastik) yazılar; her öğenin ayrı ayrı uçarak gelmesi.
- Emoji, çıkartma, hazır ikon setleri, sahte arayüz parçaları (bildirim, sohbet balonu, buton taklidi).
- Aynı anda ikiden fazla hareket eden öğe.

## İçerik kuralları

- Her sahnede ana fikir tek cümledir. Detaylar caption'a ve sitedeki yazıya taşınır.
- Fiyat, ücret ve bütçe yazılmaz.
- Mekan ve etkinlik bilgileri (tarih, metro durağı, açık olma durumu) yayından önce güncel kaynaktan doğrulanır.
- Kendi fotoğrafların önceliklidir. Stok fotoğraf kullanılırsa `fotograf_kredisi` doldurulur.
- Kapanışta net bir çağrı olur ("Rotayı kaydet.") ve sıradaki şehir duyurulur.

## Örnek fotoğrafların kaynağı

Hepsi [Unsplash lisansı](https://unsplash.com/license) ile kullanılır. Yalnızca tasarım örneğidir, yayında kullanılacaksa `fotograf_kredisi` doldurulur.

| Dosya | Unsplash |
|---|---|
| `kapak.jpg` | https://images.unsplash.com/photo-1549144511-f099e773c147 |
| `mekan.jpg` | https://images.unsplash.com/photo-1499856871958-5b9627545d1a |
| `rota.jpg` | https://images.unsplash.com/photo-1503917988258-f87a78e3c995 |
| `etkinlik.jpg` | https://images.unsplash.com/photo-1509439581779-6298f75bf6e5 |
| `kapanis.jpg` | https://images.unsplash.com/photo-1500313830540-7b6650a74fd0 |
