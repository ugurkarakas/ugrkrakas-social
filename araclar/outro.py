#!/usr/bin/env python3
"""Reels sonu için sade 'Takip et / Kaydet' outrosu (1080x1920, 30 fps, 4 sn).

Hesabın görsel diliyle aynı: harita zeminiyle aynı sıcak açık zemin (#F2EEE6), Inter, geniş aralıklı küçük
başlıklar, turuncu vurgu (#FF9F0A), yumuşak gölgeli beyaz kart. Zıplama, parıltı,
sahte dokunma efekti yok; sadece sakin, kısa hareketler.

Kullanım:  python3 araclar/outro.py kaynak/profil.jpg reels/outro.mp4 [--kare 2.5]
--kare N : video yerine N. saniyedeki kareyi PNG olarak yazar (kontrol için).
"""
import argparse, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))

W, H, FPS = 1080, 1920, 30
SURE = 4.0
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda ad, b: ImageFont.truetype(os.path.join(KOK, "fonts", ad), b)

AD, KULLANICI = "Uğur Karakaş", "@ugrkrakas"
UST = "SEYAHAT · ROTA · HARİTA"
ZEMIN = (242, 238, 230)  # harita zemini (#F2EEE6) ile aynı: geçiş dikiş yapmaz
SIYAH = (29, 29, 31)
GRI = (110, 110, 115)
TURUNCU = (255, 159, 10)

# zamanlama (sn)
T_FOTO, T_YAZI, T_KART = 0.00, 0.35, 0.95
T_TAKIP, T_KAYDET = 1.90, 2.55


def sat(x):
    return max(0.0, min(1.0, x))


def eo(x):  # ease-out quint: hızlı başlar, çok yumuşak oturur
    x = sat(x); return 1 - (1 - x) ** 5


def eio(x):
    x = sat(x); return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return tuple(int(round(lerp(a, b, t))) for a, b in zip(c1, c2))


def daire_maske(d, ss=4):
    m = Image.new("L", (d * ss, d * ss), 0)
    ImageDraw.Draw(m).ellipse((0, 0, d * ss - 1, d * ss - 1), fill=255)
    return m.resize((d, d), Image.LANCZOS)


def solgun(k, alfa):
    if alfa >= 0.999:
        return k
    k = k.copy(); k.putalpha(k.getchannel("A").point(lambda v: int(v * alfa)))
    return k


def yer(img, k, cx, cy, alfa=1.0):
    if alfa <= 0.003:
        return
    k = solgun(k, alfa)
    img.alpha_composite(k, (int(round(cx - k.width / 2)), int(round(cy - k.height / 2))))


def yazi(metin, font, renk, aralik=0):
    """aralik: harf aralığı (px) — küçük başlıklar için."""
    gen = sum(font.getlength(c) for c in metin) + aralik * (len(metin) - 1) if aralik else font.getlength(metin)
    asc, desc = font.getmetrics()
    im = Image.new("RGBA", (int(gen) + 8, asc + desc + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if aralik:
        x = 4
        for c in metin:
            d.text((x, 4), c, font=font, fill=renk); x += font.getlength(c) + aralik
    else:
        d.text((4, 4), metin, font=font, fill=renk)
    return im


def golge(w, h, r, bulanik=40, opak=34, dy=20):
    p = 120
    g = Image.new("RGBA", (w + p * 2, h + p * 2), (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle((p, p + dy, p + w, p + h + dy), r, fill=(0, 0, 0, opak))
    return g.filter(ImageFilter.GaussianBlur(bulanik))


def kutu(w, h, r, dolgu, kenar=None, ss=3):
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), r * ss, fill=dolgu,
                                         outline=kenar, width=(2 * ss if kenar else 0))
    return im.resize((w, h), Image.LANCZOS)


def arti_ikon(boy, renk):
    ss = 4; s = boy * ss
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); lw = int(s * .11)
    d.line((s / 2, s * .14, s / 2, s * .86), fill=renk, width=lw)
    d.line((s * .14, s / 2, s * .86, s / 2), fill=renk, width=lw)
    return im.resize((boy, boy), Image.LANCZOS)


def tik_ikon(boy, renk):
    ss = 4; s = boy * ss
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); lw = int(s * .12)
    d.line([(s * .12, s * .52), (s * .40, s * .80), (s * .90, s * .22)], fill=renk, width=lw, joint="curve")
    return im.resize((boy, boy), Image.LANCZOS)


def yer_imi(boy, renk, dolgu=0.0):
    """dolgu 0..1: alttan yukarı dolar."""
    ss = 4; s = boy * ss
    pts = [(s * .24, s * .10), (s * .76, s * .10), (s * .76, s * .90), (s * .50, s * .68), (s * .24, s * .90)]
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    if dolgu > 0:
        dl = Image.new("L", (s, s), 0); ImageDraw.Draw(dl).polygon(pts, fill=255)
        m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).rectangle((0, s * (1 - dolgu), s, s), fill=255)
        im.paste(renk, (0, 0), Image.fromarray(np.minimum(np.array(dl), np.array(m))))
    ImageDraw.Draw(im).line(pts + [pts[0], pts[1]], fill=renk, width=int(s * .085), joint="curve")
    return im.resize((boy, boy), Image.LANCZOS)


def hazirla(foto):
    src = Image.open(foto).convert("RGB")
    s = min(src.width, src.height)
    k = int(s * 0.66); cx, cy = src.width * 0.52, src.height * 0.56
    kir = src.crop((int(cx - k / 2), int(cy - k / 2), int(cx + k / 2), int(cy + k / 2)))
    AV = 400
    buyuk = kir.resize((int(AV * 1.08), int(AV * 1.08)), Image.LANCZOS)  # içten yavaş zoom için pay
    sb = lambda b: F("Inter-SemiBold.otf", b)
    f = dict(
        ust=yazi(UST, sb(26), GRI + (255,), aralik=7),
        ad=yazi(AD, F("InterDisplay-SemiBold.otf", 84), SIYAH + (255,)),
        kul=yazi(KULLANICI, F("Inter-Medium.otf", 38), GRI + (255,)),
        cta=yazi("BİR SONRAKİ DURAKTA GÖRÜŞÜRÜZ", sb(24), GRI + (255,), aralik=6),
        takip=yazi("Takip et", sb(38), (255, 255, 255, 255)),
        takipte=yazi("Takiptesin", sb(38), SIYAH + (255,)),
        kaydet=yazi("Kaydet", sb(38), SIYAH + (255,)),
    )
    return dict(AV=AV, foto=buyuk, maske=daire_maske(AV), cer=daire_maske(AV + 20), f=f)


def ikon_yazi(kart, ik, k, bx, by, bw, bh, al=1.0, bosluk=14):
    if al <= 0.01:
        return
    gw = ik.width + bosluk + k.width - 8
    x0 = bx + (bw - gw) // 2
    kart.alpha_composite(solgun(ik, al), (int(x0), by + (bh - ik.height) // 2))
    kart.alpha_composite(solgun(k, al), (int(x0 + ik.width + bosluk - 4), by + (bh - k.height) // 2))


def kare(t, S):
    img = Image.new("RGBA", (W, H), ZEMIN + (255,))
    f = S["f"]; CX = W // 2

    # fotoğraf: hafif yükselerek gelir, içte çok yavaş zoom
    AV = S["AV"]; FY = 640
    p = eo((t - T_FOTO) / 1.0)
    z = lerp(1.08, 1.0, eio(t / SURE))
    fw = int(AV * z)
    fot = S["foto"].resize((fw, fw), Image.BILINEAR)
    o = (fw - AV) // 2
    fot = fot.crop((o, o, o + AV, o + AV)).convert("RGBA"); fot.putalpha(S["maske"])
    cy = FY + 50 * (1 - p)
    g = Image.new("RGBA", (AV + 240, AV + 240), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((120, 146, AV + 120, AV + 146), fill=(0, 0, 0, 44))
    yer(img, g.filter(ImageFilter.GaussianBlur(34)), CX, cy, p)
    cer = Image.new("RGBA", (AV + 20, AV + 20), (255, 255, 255, 255)); cer.putalpha(S["cer"])
    yer(img, cer, CX, cy, p)
    yer(img, fot, CX, cy, p)

    # yazılar
    for i, (k, y) in enumerate([(f["ust"], 950), (f["ad"], 1040), (f["kul"], 1115)]):
        q = eo((t - T_YAZI - i * 0.09) / 0.9)
        yer(img, k, CX, y + 28 * (1 - q), q)

    # kart
    q = eo((t - T_KART) / 0.9)
    if q > 0:
        KW, KH, KY, P = 820, 290, 1390, 120
        kart = golge(KW, KH, 44)
        kart.alpha_composite(kutu(KW, KH, 44, (255, 255, 255, 255)), (P, P))
        c = f["cta"]; kart.alpha_composite(c, (P + (KW - c.width) // 2, P + 50))
        BW, BH, BY = 350, 100, P + 130
        # Takip et: siyah dolgu → açık kenarlı "Takiptesin"
        s1 = eio((t - T_TAKIP) / 0.35)
        b1x = P + KW // 2 - BW - 12
        kart.alpha_composite(kutu(BW, BH, 50, mix(SIYAH, (255, 255, 255), s1) + (255,),
                                  mix(SIYAH, (214, 214, 218), s1) + (255,)), (b1x, BY))
        ikon_yazi(kart, arti_ikon(28, (255, 255, 255, 255)), f["takip"], b1x, BY, BW, BH, 1 - s1)
        ikon_yazi(kart, tik_ikon(30, TURUNCU + (255,)), f["takipte"], b1x, BY, BW, BH, s1)
        # Kaydet: yer imi turuncu dolar
        s2 = eio((t - T_KAYDET) / 0.45)
        b2x = P + KW // 2 + 12
        kart.alpha_composite(kutu(BW, BH, 50, (255, 255, 255, 255), (214, 214, 218, 255)), (b2x, BY))
        ikon_yazi(kart, yer_imi(36, mix(SIYAH, TURUNCU, s2) + (255,), s2), f["kaydet"], b2x, BY, BW, BH, 1, 10)
        yer(img, kart, CX, KY + KH / 2 + 40 * (1 - q), q)

    # son 0.25 sn zemine yumuşak geçiş
    if t > SURE - 0.25:
        img.alpha_composite(Image.new("RGBA", (W, H), ZEMIN + (int(255 * eio((t - SURE + 0.25) / 0.25)),)))
    return img.convert("RGB")


def ses(yol):
    """Kısa müzikal imza (sting): sıcak elektrik piyano akoru + yumuşak pad,
    butonlarda iki ince marimba notası. Tamamı sentez, telif yok."""
    import muzik as mz
    SR = mz.SR; N = int(SURE * SR); t = np.arange(N) / SR
    rng = np.random.default_rng(5)
    L = np.zeros(N); R = np.zeros(N)

    def ekle(iz, x, zaman, g=1.0):
        b = int(zaman * SR); x = x[: N - b]; iz[b:b + len(x)] += x * g

    def epiyano(nota, sure, guc):
        n = int(sure * SR); tt = np.arange(n) / SR; f = mz.frek(nota)
        x = np.sin(2 * np.pi * f * tt + 0.6 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3)) * np.exp(-tt * 1.1)
        x += 0.18 * np.sin(2 * np.pi * f * 7 * tt) * np.exp(-tt * 18)  # tine parıltısı
        x[: int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
        return mz.filtre(x, 3800) * guc

    akor = [50, 57, 61, 64, 66]  # Dmaj9: D3 A3 C#4 E4 F#4
    for i, nt in enumerate(akor):
        x = epiyano(nt, SURE, 0.22); pan = (i - 2) * 0.18
        ekle(L, x, 0.04 + i * 0.012, 1 - pan); ekle(R, x, 0.04 + i * 0.012, 1 + pan)
    # alt bas ve pad
    bas = np.sin(2 * np.pi * mz.frek(38) * t) * np.minimum(1, t / 0.05) * np.exp(-t * 0.9) * 0.28
    L += bas; R += bas
    pd = mz.pad([62, 66, 69, 73], N, 0.10) * np.minimum(1, t / 1.2)
    L += pd; R += np.roll(pd, int(0.011 * SR))
    # butonlarda notalar (A5, sonra D6: akoru çözer)
    for zaman, nt, pan in [(T_TAKIP, 81, -0.3), (T_KAYDET + 0.05, 86, 0.3)]:
        x = mz.marimba(nt, 0.9, 0.16)
        ekle(L, x, zaman, 1 - pan); ekle(R, x, zaman, 1 + pan)
    ir = mz.yanki_ir(2.2, rng)
    L = mz.yanki(L, ir, 0.35); R = mz.yanki(R, np.roll(ir, 97), 0.35)
    iz = np.stack([L, R], 1)
    iz = iz / (np.max(np.abs(iz)) or 1) * 0.84
    fd = int(0.6 * SR); iz[-fd:] *= np.linspace(1, 0, fd)[:, None] ** 1.5
    from scipy.io import wavfile
    wavfile.write(yol, SR, (iz * 32767).astype(np.int16))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("foto"); ap.add_argument("cikti"); ap.add_argument("--kare", type=float)
    a = ap.parse_args()
    S = hazirla(a.foto)
    if a.kare is not None:
        kare(a.kare, S).save(a.cikti); return
    wav = a.cikti + ".wav"; ses(wav)
    gecici = a.cikti[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-profile:v", "high",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", gecici], stdin=subprocess.PIPE)
    for i in range(int(SURE * FPS)):
        p.stdin.write(kare(i / FPS, S).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(gecici, a.cikti)
    os.remove(wav)


if __name__ == "__main__":
    main()
