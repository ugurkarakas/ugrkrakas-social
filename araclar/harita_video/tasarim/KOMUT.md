# Harita videosu isteme komutu

Claude'dan harita videosu isterken bu metni kopyala, köşeli parantezleri doldur. Boş bırakılan satırlarda Claude karar verir ve ne seçtiğini söyler.

```
ugrkrakas-social reposunda araclar/harita_video/tasarim/TASARIM.md tasarımına göre harita videosu yap.

Konu: [ör. Paris'te bir gün / Strasbourg Noel pazarı]
Tür: [mekan / bölge rotası / etkinlik / karışık]
Duraklar: [ör. Notre-Dame, Pont Neuf, Louvre … ya da "sen seç, 5 durak"]
Görseller: [stok fotoğraf / kaynak/video/<klasör> içindeki kendi videolarım]

Bitiş: [normal / yorum]
  - normal: 05 Kapanış sahnesi ("Rotayı kaydet." + Kaydet / Takip et + sıradaki rota)
  - yorum: 06 Yorum çağrısı sahnesi ("Yorumlara <KELİME> yaz, haritanın tamamını DM'den atayım.")
Yorum kelimesi: [ör. NOEL]  (yalnızca bitiş "yorum" ise)
Sıradaki rota: [ör. Amsterdam]  (yalnızca bitiş "normal" ise)

Vurgu rengi: [kobalt / turuncu / yeşil / siyah]  (boşsa kobalt)
Önce önizleme: [evet / hayır]  (evet ise önce sahne karelerini göster, onaylarsam videoyu üret)
Takvim: [ör. 12 Aralık akşam / sadece video üret]
```

## Kısa hâlleri

- **Normal bitiş:** "TASARIM.md'ye göre Roma için 5 duraklı harita videosu yap, normal bitir, önce önizleme göster."
- **Yorum bitişi:** "TASARIM.md'ye göre Strasbourg Noel pazarı videosu yap, yorumlarda NOEL yazsın, önce önizleme göster."

## Claude'un uyacağı kurallar

- "yorumlarda X yazsın", "yorum bitişi", "yoruma X yazdır" gibi bir ifade varsa video 06 Yorum çağrısı sahnesiyle biter. X, büyük harfle anahtar kelime olur.
- Yorum bitişinde caption'ın ilk satırı aynı çağrıdır: "Yorumlara X yaz, haritanın tamamını DM'den atayım." Kelime videoda, caption'da ve DM otomasyonunda birebir aynıdır.
- Bitiş belirtilmemişse "normal" kabul edilir ve 05 Kapanış kullanılır.
- İki bitiş aynı videoda kullanılmaz.
- Tüm sahneler TASARIM.md'deki ölçülere ve Instagram güvenli alanına uyar.
