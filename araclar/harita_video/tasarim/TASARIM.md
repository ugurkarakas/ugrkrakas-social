# Harita videoları · tasarım şablonu

Mekan, bölge ve etkinlik öneren harita videoları bu tasarıma göre üretilir. `sablon.html` ve `sablon_pro.html` güncellenirken ya da yeni bir harita şablonu yazılırken bu dosyadaki kurallar esas alınır.

![Beş sahne](onizleme/hepsi.jpg)

- Referans kareler: `01-kapak.html` … `05-kapanis.html`. Tarayıcıda açılırlar, 1080×1920 boyutundadırlar.
- Önizlemeler: `onizleme/`
- Örnek fotoğraflar: `gorseller/` (Unsplash, krediler aşağıda)
- Düzenlenebilir tasarım kanvası: https://claude.ai/artifact/P3tBswJKFwdnSa5efLa1F9

## Temel fikir

Fotoğraf "burası nasıl bir yer" sorusunu, harita "şehrin neresinde" sorusunu cevaplar. Konum gösteren sahnelerde ekran ikiye bölünür: üstte fotoğraf, altta harita.

## Sahneler

| # | Sahne | Düzen | İçerik |
|---|---|---|---|
| 01 | Kapak | Tam ekran fotoğraf | Üst satır, mono etiket ("ŞEHİR REHBERİ"), büyük başlık, tek cümle |
| 02 | Mekan | Üstte fotoğraf, altta harita | Sıra ve kategori (`02 / 05 · MANZARA`), mekan adı, 1–2 cümle, 2 bilgi (Ne zaman, Metro), konum etiketi, pin |
| 03 | Bölge rotası | Üstte fotoğraf, altta harita | Bölge başlığı, 3 bilgi (Durak, Başlangıç, Bitiş), haritada numaralı rota ve durak adları |
| 04 | Etkinlik | Üstte fotoğraf, altta harita | Tarih satırı (`31 ARALIK · PERŞEMBE · YILBAŞI`), başlık, 1–2 cümle, Saat ve Metro, pin |
| 05 | Kapanış | Tam ekran fotoğraf | "Rotayı kaydet." başlığı, Kaydet ve Takip et butonları, "Sıradaki rota" kartı |

Mekan ve etkinlik sahneleri ihtiyaca göre tekrar eder. Sıra numarası (`02 / 05`) ve üstteki ilerleme çubuğu buna göre güncellenir.

## Izgara ve güvenli alan

- Kare: 1080×1920, 30 fps.
- Kenar boşluğu: yazılar için 72 px, kartlar için 56 px.
- Üst satır (`@ugrkrakas` ve `PARİS — 0N`): `top: 150px`.
- İlerleme çubuğu (mekan sahneleri): üst satırın 22 px üstünde, 5 eşit parça, 5 px yükseklik, 8 px aralık. Dolu parçalar beyaz, boş parçalar %35 beyaz.
- Bölünmüş sahnelerde fotoğraf `0–1080 px`, harita `1080–1920 px`.
- Alttaki 420 px'i Reels arayüzü kapatır. Pin, rota ve yer adları her zaman `1080–1500 px` bandında kalır. Haritanın alt kısmı bilerek sade bırakılır.
- Tam ekran sahnelerde yazı bloğu `bottom: 440px` hizasında biter.

## Renkler

| Ad | Değer | Kullanım |
|---|---|---|
| Vurgu | `#2B4BFF` (kobalt) | Pin, rota çizgisi, ilk durak, mono etiketler. Alternatifler: `#FF4F1F`, `#0E8A5F`, `#121212` |
| Mürekkep | `#121212` | Koyu metin, durak numaraları |
| Kağıt | `#F6F3EE` | Kartlar |
| İkincil metin | `#6B6760` | Kart üzerindeki etiketler |
| Beyaz | `#FFFFFF` | Fotoğraf üzerindeki metin, konum etiketi |

Fotoğraf üzerindeki metnin okunması için yalnızca fotoğrafın üst ve alt kenarında hafif karartma kullanılır: üstte `rgba(0,0,0,.4) → 0` (%20), altta `0 → rgba(0,0,0,.74)` (son %54). Tüm fotoğrafı kaplayan renkli degrade kullanılmaz.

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
- Sahne başlığı: 100–112 px, aynı ayarlar. Uzun mekan adlarında 100 px kullanılır.
- Gövde: 32–36 px, satır yüksekliği 1.35–1.4, %90 opaklık.
- Bilgi satırı: etiket 22 px %70 opaklık, değer 30 px ağırlık 600. Değerler arasında 56 px boşluk.
- Mono etiket: 20–22 px, harf aralığı 0.08em, büyük harf.

## Bileşenler

- **Konum etiketi:** Fotoğraf ile haritanın birleştiği yerde, `left: 72px; top: 1050px`. Beyaz, 60 px yükseklik, tam yuvarlak köşe, vurgu renginde konum ikonu. Örnek: "8. bölge · Seine kıyısı".
- **Mini şehir haritası:** Harita bölgesinin sağ üstünde, 176×134 px, 4 px beyaz çerçeve, 18 px köşe. Şehrin tamamını gösterir. Yakınlaştırılan alan vurgu renginde kutuyla işaretlenir (%15 dolgu).
- **Pin:** Vurgu renginde dolu daire, beyaz çerçeve, etrafında %16 opak hale. Adı pinin üstünde, ortalı yazılır.
- **Durak numarası:** Daire içinde beyaz rakam. İlk durak vurgu renginde, diğerleri `#121212`. Rota çizgisi vurgu renginde, düz, uçları yuvarlak (noktalı çizgi kullanılmaz).
- **Butonlar (kapanış):** 100 px yükseklik, 24 px köşe. Birincil beyaz dolgu ve koyu yazı, ikincil beyaz çerçeve.
- **Kartlar:** Kağıt rengi, 24–36 px köşe, gölgesiz ya da çok hafif gölgeli. Buzlu cam efekti kullanılmaz.

## Hareket (video)

- Toplam süre 15–20 sn. Kapak 2 sn, her mekan veya etkinlik 2.5–3.5 sn, kapanış 2 sn.
- Fotoğraf: Ken Burns, sahne boyunca %100'den %106'ya yavaş yakınlaşma.
- Harita: Sahne başında şehrin tamamını gösterir, 0.8 sn içinde bölgeye yakınlaşır (ease-in-out), ardından pin yukarıdan düşer ve hafifçe sekip oturur.
- Rota: Durak numaraları sırayla belirir, çizgi durakları birleştirerek çizilir.
- Yazılar: Başlık maskeli şekilde aşağıdan yukarı açılır, bilgi satırı 150 ms sonra solarak gelir.
- Geçiş: Sahneler arasında kesme ya da kısa itme (push). Uzun soldurma geçişleri kullanılmaz.
- İlk karede hareket olmalı. Videoya durağan bir kareyle başlanmaz.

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
