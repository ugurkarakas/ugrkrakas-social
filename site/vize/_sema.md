# Vize sayfaları veri şeması

Her ülke için bir dosya: `site/vize/<slug>.json`. Slug: ülke adı + `-vizesi`, Türkçe karakterler sadeleştirilir (ör. `fransa-vizesi`, `abd-vizesi`, `guney-kibris-vizesi`).
`site/vize/index.json` ise `python3 araclar/vize.py` ile tüm dosyalardan üretilir (elle yazılmaz).

Hedef okuyucu: Türkiye'de yaşayan, umuma mahsus (bordo) pasaportlu Türk vatandaşı. Sayfalar Türkçe, sade, "sen" diliyle.

```jsonc
{
  "slug": "fransa-vizesi",
  "ulke": "Fransa",                 // sayfada görünen ad
  "ulke_en": "France",
  "iso": "FR",                       // ISO 3166-1 alpha-2 (bayrak için)
  "bolge": "Avrupa",                 // Avrupa | Asya | Orta Doğu | Afrika | Kuzey Amerika | Orta ve Güney Amerika | Karayipler | Okyanusya
  "grup": "Schengen",                // isteğe bağlı: Schengen | yok
  "populer": true,                   // en çok aranan ~20 ülke için true
  "vize_sekli": "konsolosluk",       // konsolosluk | e-vize | kapida | eta  (ana yol)
  "seyahat_uyarisi": "",             // isteğe bağlı: Dışişleri'nin seyahat uyarısı varsa tek cümle

  "seo_baslik": "Fransa Vizesi 2026: Evraklar, Randevu, Ücret ve Süreç",   // 50-60 karakter
  "seo_aciklama": "…",               // 140-160 karakter
  "ozet": "…",                       // 2-3 cümle giriş: ne vizesi, nereden, ne kadar sürer

  "hizli": {                         // sayfanın tepesindeki bilgi kartları; bilinmeyen alan boş string
    "vize_tipi": "Schengen C tipi (kısa süreli)",
    "kalis": "180 günde en fazla 90 gün",
    "islem_suresi": "Genellikle 15 gün, yoğun dönemde 45 güne kadar",
    "ucret": "90 € harç + aracı kurum hizmet bedeli",
    "basvuru": "VFS Global (İstanbul, Ankara, İzmir, Gaziantep)",
    "en_erken_basvuru": "Seyahatten 6 ay önce"
  },

  "surec": [                         // adım adım süreç (4-8 adım)
    { "baslik": "Formu doldur", "metin": "…" }
  ],

  "evraklar": [                      // gruplar halinde
    { "grup": "Herkes için", "liste": ["…", "…"] },
    { "grup": "Çalışanlar", "liste": ["…"] }
  ],

  "randevu": {
    "kurum": "VFS Global",
    "url": "https://…",              // resmi randevu/başvuru adresi
    "merkezler": ["İstanbul", "Ankara"],
    "not": "…"                       // bekleme listesi, kontenjan vb.
  },

  "ucretler": [                      // tutarlar kaynağın verdiği para birimiyle
    { "kalem": "Vize harcı (12 yaş üstü)", "tutar": "90 €", "not": "" }
  ],

  "vize_turleri": [                  // turistik, ticari, çok girişli, transit vb.
    { "ad": "Turistik", "aciklama": "…" }
  ],

  "uzun_sureli": {                   // "Çok girişli / 1 yıllık vize alınır mı?" bölümü
    "cevap": "Evet",                 // Evet | Mümkün | Nadiren | Hayır
    "metin": "…"                     // kaç yıllığa kadar, hangi koşulda (ör. kaskad kuralı)
  },

  "ipuclari": ["…"],                 // 3-6 pratik ipucu (ret sebepleri, en iyi zaman vb.)

  "sss": [                           // 4-8 soru; Google'da aranan sorular
    { "soru": "Fransa vizesi kaç günde çıkar?", "cevap": "…" }
  ],

  "kaynaklar": [                     // resmi kaynaklar önce; her bilgi en az bir kaynağa dayanmalı
    { "ad": "France-Visas (resmi)", "url": "https://france-visas.gouv.fr" }
  ],
  "son_kontrol": "2026-12-02"        // bilgilerin doğrulandığı tarih
}
```

Kurallar:
- Bilgiler güncel resmi kaynaktan (büyükelçilik, dışişleri, resmi e-vize portalı, yetkili aracı kurum) doğrulanır. Haber ve vize ajansı siteleri yalnızca destek kaynağıdır.
- Emin olunamayan rakam yazılmaz; "yaklaşık" denir ya da resmi sayfaya yönlendirilir.
- Ücretler resmi para birimiyle yazılır; TL karşılığı yazılmaz (kur değişir).
- Fiyat, ücret ve bütçe konuşmama kuralı vize sayfaları için geçerli değildir (Uğur onayladı).
