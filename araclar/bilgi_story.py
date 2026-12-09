"""Görsel ön planda, kısa yazılı "Biliyor muydun?" hikayesi (Yunanistan v2 stili).

Kullanım:
  python3 araclar/bilgi_story.py <foto> <çıktı.jpg> "<ÜST · YER>" "<kısa cümle>" "<kredi>" [odak_x odak_y]
"""
import sys
from pathlib import Path
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uret as u  # noqa: E402

W, H = u.STORY
KENAR = 90
GENIS = W - 2 * KENAR


def bilgi_story(foto, ust, metin, kredi, odak=(0.5, 0.5)):
    img = u.doldur(foto, (W, H), odak)
    img = u.karartma(img, ust=0.0, alt=0.86)
    k = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f_ust, f_metin, f_kredi = u.font(u.ARA, 25), u.font(u.BASLIK, 54), u.font(u.GOVDE, 21)
    metin_h = u.blok_yuksekligi(metin, f_metin, GENIS, 1.16)
    y_kredi = 1665  # alt güvenli alanın üstünde
    y_metin = y_kredi - 50 - metin_h
    y_ust = y_metin - 62
    u.harfli(k, (KENAR, y_ust), ust, f_ust, u.BEYAZ, seffaflik=215)
    u.yaz(k, (KENAR, y_metin), metin, f_metin, u.BEYAZ, GENIS, aralik=1.16)
    u.yaz(k, (KENAR, y_kredi), kredi, f_kredi, u.BEYAZ, GENIS, seffaflik=170)
    # yumuşak gölge: yazı yoğun fotoğraflarda da okunur, görünmez
    golge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    golge.putalpha(k.getchannel("A").point(lambda a: int(a * 0.55)))
    golge = golge.filter(ImageFilter.GaussianBlur(10))
    return u.birlestir(u.birlestir(img, golge), k)


if __name__ == "__main__":
    a = sys.argv[1:]
    odak = (float(a[5]), float(a[6])) if len(a) >= 7 else (0.5, 0.5)
    u.kaydet(bilgi_story(a[0], a[2], a[3], a[4], odak), Path(a[1]).resolve())
