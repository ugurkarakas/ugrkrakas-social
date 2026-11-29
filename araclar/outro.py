#!/usr/bin/env python3
"""Reels sonu için 'Takip et / Kaydet' outrosu (1080x1920, 30 fps, ~4.6 sn).

Kullanım:  python3 araclar/outro.py kaynak/profil.jpg reels/outro.mp4 [--kare 1.9]
--kare N : video yerine N. saniyedeki kareyi PNG olarak yazar (kontrol için).
"""
import argparse, math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

sys.path.insert(0, os.path.dirname(__file__))
import sesefekt as sx

W, H, FPS = 1080, 1920, 30
SURE = 4.6
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda ad, b: ImageFont.truetype(os.path.join(KOK, "fonts", ad), b)

AD, KULLANICI = "Uğur Karakaş", "@ugrkrakas"
MAVI = (0, 149, 246)
IG = [(254, 218, 117), (250, 126, 30), (214, 41, 118), (150, 47, 191), (79, 91, 213)]

# zamanlama (sn)
T_AVATAR, T_YAZI, T_BUTON = 0.10, 0.55, 1.05
T_TAP1, T_TAP2, T_SON = 1.85, 2.75, 3.45


# ---------- yardımcılar ----------
def sat(x):
    return max(0.0, min(1.0, x))


def ease_out(x):
    x = sat(x); return 1 - (1 - x) ** 3


def spring(x):
    """0→1, hafif taşmalı (overshoot) yay."""
    x = sat(x)
    return 1 - math.exp(-6 * x) * math.cos(9 * x) if x < 1 else 1.0


def lerp(a, b, t):
    return a + (b - a) * t


def daire_maske(d, ss=4):
    m = Image.new("L", (d * ss, d * ss), 0)
    ImageDraw.Draw(m).ellipse((0, 0, d * ss - 1, d * ss - 1), fill=255)
    return m.resize((d, d), Image.LANCZOS)


def yuvarlak_dikdortgen(w, h, r, renk, ss=3):
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), r * ss, fill=renk)
    return im.resize((w, h), Image.LANCZOS)


def konik_gradyan(d):
    y, x = np.mgrid[0:d, 0:d] - d / 2
    a = (np.arctan2(y, x) + math.pi * 0.75) % (2 * math.pi) / (2 * math.pi)  # sol-alttan başla
    stops = np.linspace(0, 1, len(IG))
    out = np.zeros((d, d, 3))
    for c in range(3):
        out[..., c] = np.interp(a, stops, [k[c] for k in IG])
    return Image.fromarray(out.astype(np.uint8), "RGB")


def yer(img, katman, cx, cy, olcek=1.0, alfa=1.0):
    """katman (RGBA) ortası (cx,cy) olacak şekilde, ölçek ve opaklıkla yapıştır."""
    if alfa <= 0.003 or olcek <= 0.01:
        return
    k = katman
    if abs(olcek - 1) > 1e-3:
        k = k.resize((max(1, int(k.width * olcek)), max(1, int(k.height * olcek))), Image.LANCZOS)
    if alfa < 0.999:
        a = k.getchannel("A").point(lambda v: int(v * alfa))
        k = k.copy(); k.putalpha(a)
    img.alpha_composite(k, (int(round(cx - k.width / 2)), int(round(cy - k.height / 2))))


def yazi_katmani(metin, font, renk, golge=True):
    bb = font.getbbox(metin)
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if golge:
        g = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((20 - bb[0], 22 - bb[1]), metin, font=font, fill=(0, 0, 0, 110))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), metin, font=font, fill=renk)
    return im


# ---------- ikonlar ----------
def kisi_arti(boy, renk):
    ss = 4; s = boy * ss
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); lw = int(s * 0.09)
    d.ellipse((s * .12, s * .10, s * .50, s * .48), outline=renk, width=lw)
    d.arc((s * .0, s * .55, s * .62, s * 1.15), 200, 340, fill=renk, width=lw)
    d.line((s * .78, s * .30, s * .78, s * .66), fill=renk, width=lw)
    d.line((s * .60, s * .48, s * .96, s * .48), fill=renk, width=lw)
    return im.resize((boy, boy), Image.LANCZOS)


def tik_ikon(boy, renk, ilerleme=1.0):
    ss = 4; s = boy * ss
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); lw = int(s * 0.12)
    p = [(s * .12, s * .52), (s * .40, s * .80), (s * .90, s * .22)]
    l1 = math.dist(p[0], p[1]); l2 = math.dist(p[1], p[2]); L = (l1 + l2) * ilerleme
    if L > 0:
        t = min(1, L / l1)
        d.line([p[0], (lerp(p[0][0], p[1][0], t), lerp(p[0][1], p[1][1], t))], fill=renk, width=lw, joint="curve")
        if L > l1:
            t = (L - l1) / l2
            d.line([p[1], (lerp(p[1][0], p[2][0], t), lerp(p[1][1], p[2][1], t))], fill=renk, width=lw, joint="curve")
        for q in [p[0]] + ([p[1]] if L > l1 else []):
            d.ellipse((q[0] - lw / 2, q[1] - lw / 2, q[0] + lw / 2, q[1] + lw / 2), fill=renk)
    return im.resize((boy, boy), Image.LANCZOS)


def yer_imi(boy, renk, dolu):
    ss = 4; s = boy * ss
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(s * .22, s * .08), (s * .78, s * .08), (s * .78, s * .92), (s * .50, s * .68), (s * .22, s * .92)]
    if dolu:
        d.polygon(pts, fill=renk)
    d.line(pts + [pts[0]], fill=renk, width=int(s * .09), joint="curve")
    return im.resize((boy, boy), Image.LANCZOS)


def kalp(boy, renk):
    ss = 4; s = boy * ss
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, s * .05, s * .55, s * .58), fill=renk)
    d.ellipse((s * .45, s * .05, s, s * .58), fill=renk)
    d.polygon([(s * .04, s * .42), (s * .96, s * .42), (s * .5, s * .95)], fill=renk)
    return im.resize((boy, boy), Image.LANCZOS)


# ---------- sahne hazırlığı ----------
def hazirla(foto):
    src = Image.open(foto).convert("RGB")
    # arka plan: kapla, bulanıklaştır, karart
    oran = max(W * 1.15 / src.width, H * 1.15 / src.height)
    bg = src.resize((int(src.width * oran), int(src.height * oran)), Image.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(38))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (12, 10, 9)), 0.52)
    # alttan/üstten hafif vinyet
    v = Image.new("L", (1, 256))
    for i in range(256):
        v.putpixel((0, i), int(70 * abs(i - 128) / 128))
    bg.paste((0, 0, 0), (0, 0), v.resize(bg.size))

    # avatar: yüze odaklı kare kırpım
    s = min(src.width, src.height)
    k = int(s * 0.63); cx, cy = src.width * 0.515, src.height * 0.55
    av = src.crop((int(cx - k / 2), int(cy - k / 2), int(cx + k / 2), int(cy + k / 2)))
    AV = 460
    av = av.resize((AV, AV), Image.LANCZOS).convert("RGBA")
    av.putalpha(daire_maske(AV))
    RING = AV + 64
    return dict(bg=bg, av=av, RING=RING, grad=konik_gradyan(RING * 2))


def halka(R, grad, ilerleme, donus):
    """Instagram hikaye halkası; ilerleme 0..1 çizim, donus derece."""
    ss = 2; D = R * ss
    g = grad.rotate(-donus, resample=Image.BICUBIC) if donus else grad
    m = Image.new("L", (D, D), 0); d = ImageDraw.Draw(m)
    d.pieslice((0, 0, D - 1, D - 1), 135, 135 + 360 * ilerleme, fill=255)
    ic = Image.new("L", (D, D), 0)
    t = int(14 * ss)
    ImageDraw.Draw(ic).ellipse((t, t, D - 1 - t, D - 1 - t), fill=255)
    m = ImageChops.subtract(m, ic)
    im = g.convert("RGBA"); im.putalpha(m)
    return im.resize((R, R), Image.LANCZOS)


# ---------- kare çizimi ----------
def kare(t, S, fonts):
    # arka plan yavaş zoom
    z = 1 + 0.05 * (t / SURE)
    bw, bh = S["bg"].size
    cw, ch = W * 1.1 / z, H * 1.1 / z
    x0, y0 = (bw - cw) / 2, (bh - ch) / 2
    img = S["bg"].crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR).convert("RGBA")

    CX, AY = W // 2, 690
    # avatar + halka
    a = spring((t - T_AVATAR) / 0.9)
    if a > 0:
        R = S["RING"]
        hl = halka(R, S["grad"], ease_out((t - T_AVATAR - 0.05) / 0.85), donus=t * 40)
        # arka beyaz boşluk (IG'deki gibi)
        bos = Image.new("RGBA", (R - 20, R - 20), (0, 0, 0, 0))
        ImageDraw.Draw(bos).ellipse((0, 0, R - 21, R - 21), fill=(18, 16, 15, 255))
        bos = bos.resize(bos.size)
        bos.putalpha(daire_maske(R - 20))
        # gölge
        gl = Image.new("RGBA", (R + 120, R + 120), (0, 0, 0, 0))
        ImageDraw.Draw(gl).ellipse((60, 80, R + 60, R + 100), fill=(0, 0, 0, 120))
        gl = gl.filter(ImageFilter.GaussianBlur(30))
        yer(img, gl, CX, AY, a, sat(a))
        yer(img, hl, CX, AY, a)
        yer(img, bos, CX, AY, a)
        yer(img, S["av"], CX, AY, a * (1 + 0.015 * math.sin(max(0, t - 1.2) * 2.2)))

    # isim + kullanıcı adı
    for i, (kat, yy) in enumerate([(fonts["ad"], 1060), (fonts["kul"], 1135)]):
        p = ease_out((t - T_YAZI - i * 0.12) / 0.55)
        yer(img, kat, CX, yy + 40 * (1 - p), 1, p)
    p = ease_out((t - T_YAZI - 0.3) / 0.6)
    yer(img, fonts["alt"], CX, 1205 + 30 * (1 - p), 1, p * 0.85)

    # butonlar
    BW, BH, BY = 600, 124, 1360
    takip = t >= T_TAP1 + 0.12
    for i, by in enumerate([BY, BY + BH + 30]):
        p = spring((t - T_BUTON - i * 0.15) / 0.8)
        if p <= 0:
            continue
        basma = 0
        tt = T_TAP1 if i == 0 else T_TAP2
        if tt - 0.05 < t < tt + 0.25:
            basma = math.sin(math.pi * sat((t - tt + 0.05) / 0.3))
        sc = p * (1 - 0.06 * basma)
        if i == 0:
            if not takip:
                bt = yuvarlak_dikdortgen(BW, BH, 30, MAVI + (255,))
                ik = kisi_arti(54, (255, 255, 255, 255)); yz = fonts["takip"]
            else:
                q = ease_out((t - T_TAP1 - 0.12) / 0.3)
                c = tuple(int(lerp(MAVI[j], 255, q)) for j in range(3))
                bt = yuvarlak_dikdortgen(BW, BH, 30, c + (int(lerp(255, 46, q)),))
                bt2 = yuvarlak_dikdortgen(BW, BH, 30, (255, 255, 255, 0))
                ImageDraw.Draw(bt2).rounded_rectangle((1, 1, BW - 2, BH - 2), 30, outline=(255, 255, 255, int(110 * q)), width=3)
                bt.alpha_composite(bt2)
                ik = tik_ikon(50, (255, 255, 255, 255), ease_out((t - T_TAP1 - 0.15) / 0.35)); yz = fonts["takipte"]
        else:
            dolu = t >= T_TAP2 + 0.12
            bt = yuvarlak_dikdortgen(BW, BH, 30, (255, 255, 255, 46))
            ImageDraw.Draw(bt).rounded_rectangle((1, 1, BW - 2, BH - 2), 30, outline=(255, 255, 255, 110), width=3)
            ik = yer_imi(52, (255, 255, 255, 255), dolu)
            if dolu:
                pop = 1 + 0.35 * math.sin(math.pi * sat((t - T_TAP2 - 0.12) / 0.3))
                ik = ik.resize((int(52 * pop), int(52 * pop)), Image.LANCZOS)
            yz = fonts["kaydedildi"] if dolu else fonts["kaydet"]
        tw = yz.width - 40
        gw = ik.width + 22 + tw
        sx0 = (BW - gw) / 2
        bt.alpha_composite(ik, (int(sx0 + (52 - ik.width) / 2), int(BH / 2 - ik.height / 2)))
        bt.alpha_composite(yz, (int(sx0 + 52 + 22 - 20), int(BH / 2 - yz.height / 2)))
        yer(img, bt, CX, by + BH / 2, sc, sat(p * 1.5))

        # dokunma halkası
        if tt - 0.05 < t < tt + 0.5:
            q = sat((t - tt + 0.05) / 0.55)
            r = int(60 + 140 * ease_out(q))
            hd = Image.new("RGBA", (r * 2 + 8, r * 2 + 8), (0, 0, 0, 0))
            ImageDraw.Draw(hd).ellipse((4, 4, r * 2 + 4, r * 2 + 4), outline=(255, 255, 255, int(200 * (1 - q))), width=6)
            ImageDraw.Draw(hd).ellipse((r - 40 + 4, r - 40 + 4, r + 44, r + 44), fill=(255, 255, 255, int(120 * (1 - q))))
            yer(img, hd, CX + 150, by + BH / 2)

    # kayıt sonrası küçük kalpler
    if t > T_TAP2 + 0.1:
        rng = np.random.default_rng(3)
        for k in range(9):
            q = (t - T_TAP2 - 0.1 - k * 0.05) / 1.3
            if 0 < q < 1:
                x = CX + 365 + rng.uniform(-35, 45) + 30 * math.sin(q * 6 + k)
                y = BY + BH + 30 + BH / 2 - 420 * ease_out(q) - rng.uniform(0, 60)
                renk = IG[k % len(IG)]
                yer(img, kalp(int(rng.uniform(34, 56)), renk + (255,)), x, y, 1 - 0.3 * q, 1 - q ** 2)

    # kapanış: hafif kararma
    if t > SURE - 0.35:
        k = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * ease_out((t - SURE + 0.35) / 0.35))))
        img.alpha_composite(k)
    return img.convert("RGB")


def ses(yol):
    N = int(SURE * sx.SR)
    iz = np.zeros((N, 2))
    sx.ekle(iz, sx.whoosh(0.8, tohum=11, parlak=0.8), T_AVATAR - 0.15, 0.35)
    sx.ekle(iz, sx.nefes(0.6, tohum=12), T_YAZI, 0.25)
    for tt, ton in [(T_TAP1, 2600), (T_TAP2, 3400)]:
        sx.ekle(iz, sx.tik(tohum=int(ton), ton=ton), tt, 0.7)
    # kayıtta yumuşak "pop" (kısa sinüs çan)
    n = int(0.35 * sx.SR); tt = np.arange(n) / sx.SR
    pop = (np.sin(2 * np.pi * 880 * tt) + 0.5 * np.sin(2 * np.pi * 1320 * tt)) * np.exp(-tt * 14)
    sx.ekle(iz, np.stack([pop, pop], 1) / 1.5, T_TAP2 + 0.1, 0.35)
    m = np.max(np.abs(iz)) or 1
    iz = iz / m * 0.6
    fade = int(0.3 * sx.SR); iz[-fade:] *= np.linspace(1, 0, fade)[:, None]
    from scipy.io import wavfile
    wavfile.write(yol, sx.SR, (iz * 32767).astype(np.int16))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("foto"); ap.add_argument("cikti"); ap.add_argument("--kare", type=float)
    a = ap.parse_args()
    S = hazirla(a.foto)
    fonts = dict(
        ad=yazi_katmani(AD, F("InterDisplay-SemiBold.otf", 72), (255, 255, 255, 255)),
        kul=yazi_katmani(KULLANICI, F("Inter-Medium.otf", 44), (255, 255, 255, 215)),
        alt=yazi_katmani("Yeni rotalar için", F("CormorantGaramond-Italic.ttf", 54), (255, 255, 255, 235)),
        takip=yazi_katmani("Takip et", F("Inter-SemiBold.otf", 46), (255, 255, 255, 255), False),
        takipte=yazi_katmani("Takip ediliyor", F("Inter-SemiBold.otf", 46), (255, 255, 255, 255), False),
        kaydet=yazi_katmani("Kaydet", F("Inter-SemiBold.otf", 46), (255, 255, 255, 255), False),
        kaydedildi=yazi_katmani("Kaydedildi", F("Inter-SemiBold.otf", 46), (255, 255, 255, 255), False),
    )
    if a.kare is not None:
        kare(a.kare, S, fonts).save(a.cikti); return
    wav = a.cikti + ".wav"; ses(wav)
    gecici = a.cikti[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-profile:v", "high",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", gecici], stdin=subprocess.PIPE)
    for i in range(int(SURE * FPS)):
        p.stdin.write(kare(i / FPS, S, fonts).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(gecici, a.cikti)
    os.remove(wav)


if __name__ == "__main__":
    main()
