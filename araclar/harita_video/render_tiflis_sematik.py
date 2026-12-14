#!/usr/bin/env python3
"""Tiflis Noel reel: sablon_tasarim.html (Paris 2027) düzeninin PIL + ffmpeg kopyası.
Harita karosu indirilemediği için harita kartı şematik olarak çizilir (nehir ve ana caddeler yaklaşık)."""
import json, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = '/home/claude/ugrkrakas-social'
W, H, FPS = 1080, 1920, 30
V = json.load(open(f'{REPO}/icerik/tiflis-noel-harita.json'))
HM = V['harita']; D = HM['duraklar']; K = HM['kapak']; B = HM['bitis']
ACC = (0x2B, 0x4B, 0xFF)
F = lambda n, s: ImageFont.truetype(f'{REPO}/fonts/{n}.ttf', s)
SEMI, MED, REG, MONO = 'Geist-SemiBold', 'Geist-Medium', 'Geist-Regular', 'GeistMono-Medium'

cl = lambda x: max(0.0, min(1.0, x))
eOut = lambda u: 1 - (1 - u) ** 3
def bez(p1x, p1y, p2x, p2y):
    def f(u):
        lo, hi, t = 0, 1, u
        for _ in range(24):
            t = (lo + hi) / 2
            x = 3*(1-t)*(1-t)*t*p1x + 3*(1-t)*t*t*p2x + t**3
            if x < u: lo = t
            else: hi = t
        return 3*(1-t)*(1-t)*t*p1y + 3*(1-t)*t*t*p2y + t**3
    return f
eKart = bez(.2, .8, .2, 1)

# ---------------- metin yardımcıları ----------------
def line_img(text, font, track=0.0, color=(255, 255, 255), lh=None):
    """Tek satır, harf aralıklı. lh: satır kutusu yüksekliği (CSS line-height). Döner: RGBA, genişlik."""
    a, d = font.getmetrics()
    lh = lh or (a + d)
    w = 0
    for i, ch in enumerate(text):
        w += font.getlength(ch) + (track if i < len(text) - 1 else 0)
    # kerning için çift uzunluk düzeltmesi
    if track == 0: w = font.getlength(text)
    img = Image.new('RGBA', (int(math.ceil(w)) + 8, int(math.ceil(lh)) + 4), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    base = (lh - (a + d)) / 2 + a
    if track == 0:
        dr.text((0, base), text, font=font, fill=color + (255,), anchor='ls')
    else:
        x = 0
        for ch in text:
            dr.text((x, base), ch, font=font, fill=color + (255,), anchor='ls')
            x += font.getlength(ch) + track
    return img, w

def wrap(text, font, maxw):
    words, lines, cur = text.split(' '), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if font.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def para_img(text, font, maxw, lh_mult, color=(255, 255, 255)):
    lines = wrap(text, font, maxw)
    lh = font.size * lh_mult
    img = Image.new('RGBA', (int(maxw) + 10, int(math.ceil(lh * len(lines))) + 4), (0, 0, 0, 0))
    for i, l in enumerate(lines):
        li, _ = line_img(l, font, 0, color, lh)
        img.alpha_composite(li, (0, int(round(i * lh))))
    return img

def with_opacity(img, op):
    if op >= 0.999: return img
    im = img.copy(); a = im.getchannel('A').point(lambda p: int(p * op)); im.putalpha(a); return im

# ---------------- sahne öğeleri ----------------
BL, BW = 72, 1080 - 72 - 120   # blok sol ve genişlik
GAP = 22

class Fade:   # opaklık + 12px yükselme
    def __init__(s, img, x, y): s.img, s.x, s.y = img, x, y
class Title:  # satır satır maske
    def __init__(s, lines, x, y): s.lines, s.x, s.y = lines, x, y  # lines: [(img, box_h)]

def title_block(text, fs):
    while fs > 60 and max(line_img(l, F(SEMI, fs), -.05 * fs)[1] for l in text.split('\n')) > BW:
        fs -= 2
    font = F(SEMI, fs); lh = fs * .92; box = fs * .98
    out = []
    for l in text.split('\n'):
        img, _ = line_img(l, font, -.05 * fs, lh=lh)
        out.append((img, lh, box))
    return out, sum(b for _, _, b in out)

def mono_img(t):
    img, _ = line_img(t, F(MONO, 22), .08 * 22); return img

def bilgi_img(pairs):
    lf, vf = F(REG, 22), F(SEMI, 30)
    cols = []
    for k, v in pairs:
        ki, kw = line_img(k, lf); ki = with_opacity(ki, .7)
        vi, vw = line_img(v, vf)
        h = ki.height - 4 + 4 + vi.height - 4
        c = Image.new('RGBA', (int(max(kw, vw)) + 8, h + 4), (0, 0, 0, 0))
        c.alpha_composite(ki, (0, 0)); c.alpha_composite(vi, (0, ki.height - 4 + 4))
        cols.append((c, max(kw, vw)))
    w = int(sum(cw for _, cw in cols) + 48 * (len(cols) - 1)) + 10
    h = max(c.height for c, _ in cols)
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); x = 0
    for c, cw in cols: img.alpha_composite(c, (int(x), 0)); x += cw + 48
    return img

def stack(items, bottom):
    """items: ('fade', img) veya ('title', lines, h). Alttan yerleşir, gap 22."""
    hs = [it[1].height - 4 if it[0] == 'fade' else it[2] for it in items]
    total = sum(hs) + GAP * (len(items) - 1)
    y = H - bottom - total
    fades, titles = [], []
    for it, h in zip(items, hs):
        if it[0] == 'fade': fades.append(Fade(it[1], BL, int(round(y))))
        else: titles.append(Title(it[1], BL, y))
        y += h + GAP
    return fades, titles

def kar(stops):
    ys = np.arange(H) / (H - 1)
    pts = sorted(stops)
    a = np.interp(ys, [p for p, _ in pts], [v for _, v in pts])
    arr = np.zeros((H, W, 4), np.uint8); arr[..., :3] = 18
    arr[..., 3] = (a * 255).astype(np.uint8)[:, None]
    return Image.fromarray(arr, 'RGBA')
KAR_TAM = kar([(0, .45), (.12, .05), (.36, .05), (.50, .62), (.66, .62), (.82, .15), (1, .15)])
KAR_ALT = kar([(0, .45), (.14, .05), (.40, .05), (1, .70)])

def ust_bar(n, bar):
    img = Image.new('RGBA', (W, 120), (0, 0, 0, 0)); y = 0
    if bar: y = 5 + 18
    hi, _ = line_img('@ugrkrakas', F(SEMI, 30))
    ki, kw = line_img(f"{HM['sehir']} — 0{n}", F(MONO, 22), .08 * 22)
    rowh = max(hi.height, ki.height)
    img.alpha_composite(hi, (BL, y + (rowh - hi.height) // 2))
    img.alpha_composite(ki, (int(1080 - 120 - kw), y + (rowh - ki.height) // 2))
    return img

def foto(name, parlak=1.0):
    im = Image.open(f'/home/claude/is/foto/{name}').convert('RGB')
    if parlak != 1.0: im = im.point(lambda p: int(p * parlak))
    s = max(W / im.width, H / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((l, t, l + W, t + H))

MEDYA = {'kapak': 'kapak.png', 0: 'noelkoy.png', 1: 'isiklar.png', 2: 'fabrika.png',
         3: 'bitpazari.png', 4: 'cicilaki.png', 'bitis': 'karli_eski.png'}

SAH = []; t0 = 0.0
def add(S, d):
    global t0
    S['t'], S['d'] = t0, d; t0 += d; SAH.append(S)

# kapak
it = [('fade', mono_img(K['ust']))]
tl, th = title_block(K['baslik'], 108); it.append(('title', tl, th))
it.append(('fade', para_img(K['alt'], F(REG, 36), BW, 1.38)))
fa, ti = stack(it, 672)
add(dict(tip='kapak', foto=foto(MEDYA['kapak']), kar=KAR_ALT, ust=ust_bar(1, False), fades=fa, titles=ti), K.get('sure', 2.8))
for i, s in enumerate(D):
    it = [('fade', mono_img(s['ust']))]
    tl, th = title_block(s['ad'], 92 if len(s['ad']) > 15 else 104); it.append(('title', tl, th))
    it.append(('fade', para_img(s['metin'], F(REG, 32), BW, 1.38)))
    it.append(('fade', bilgi_img(s['bilgiler'])))
    fa, ti = stack(it, 720)
    add(dict(tip='durak', i=i, s=s, foto=foto(MEDYA[i]), kar=KAR_TAM, ust=ust_bar(i + 2, True), fades=fa, titles=ti), s.get('sure', 3.3))
# bitiş
yi, _ = line_img('Yorumlara', F(MED, 52), -.02 * 52); yi = with_opacity(yi, .92)
ci = para_img(B['cumle'], F(MED, 44), 780, 1.2)
KFS = 300; kf = F(SEMI, KFS)
kel = str(B['kelime'])
while line_img(kel, kf, -.06 * KFS)[1] + 14 + 14 > BW - 40 and KFS > 120:
    KFS -= 10; kf = F(SEMI, KFS)
kel_h = KFS * .82
yh, chh = yi.height - 4, ci.height - 4
total = yh + 8 + kel_h + 8 + 24 + chh
by = H - 720 - total
add(dict(tip='bitis', foto=foto(MEDYA['bitis'], .62), kar=KAR_ALT, ust=ust_bar(len(D) + 2, False),
         fades=[Fade(yi, BL, int(by)), Fade(ci, BL, int(by + yh + 8 + kel_h + 8 + 24))], titles=[],
         kel_y=by + yh + 8), B.get('sure', 3.4))
TOPLAM = t0
DUR = [S for S in SAH if S['tip'] == 'durak']; HT0 = DUR[0]['t']; HT1 = DUR[-1]['t'] + DUR[-1]['d']

# ---------------- şematik harita ----------------
LAT0 = 41.705; MX = 111320 * math.cos(math.radians(LAT0)); MY = 110540
BBOX = (44.772, 41.681, 44.826, 41.734)   # lon0, lat0, lon1, lat1
RES = .75   # m/px
WW = int((BBOX[2] - BBOX[0]) * MX / RES); WH = int((BBOX[3] - BBOX[1]) * MY / RES)
def wxy(lo, la): return ((lo - BBOX[0]) * MX / RES, (BBOX[3] - la) * MY / RES)

def build_world():
    random.seed(7)
    im = Image.new('RGB', (WW, WH), '#F2EEE7'); dr = ImageDraw.Draw(im)
    m = lambda x: x / RES
    # nehir (Mtkvari, yaklaşık)
    river = [(44.772, 41.744), (44.779, 41.733), (44.784, 41.724), (44.7875, 41.716), (44.7905, 41.709),
             (44.7935, 41.7048), (44.7985, 41.7012), (44.8035, 41.6990), (44.8075, 41.6962), (44.8105, 41.6922),
             (44.8135, 41.6875), (44.8190, 41.6835), (44.830, 41.678)]
    def smooth(pts, n=12):
        P = [wxy(*p) for p in pts]; out = []
        for i in range(len(P) - 1):
            p0 = P[max(i - 1, 0)]; p1, p2 = P[i], P[i + 1]; p3 = P[min(i + 2, len(P) - 1)]
            for k in range(n):
                t = k / n; t2, t3 = t * t, t * t * t
                out.append(tuple(.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
        out.append(P[-1]); return out
    rv = smooth(river)
    # parklar
    parks = [((44.8040, 41.6990), 170, 90), ((44.8108, 41.6935), 200, 120), ((44.7960, 41.7075), 90, 70),
             ((44.7880, 41.7000), 160, 120), ((44.8000, 41.6890), 140, 90), ((44.7930, 41.7180), 120, 80),
             ((44.7830, 41.7120), 150, 110), ((44.8150, 41.7050), 180, 120)]
    # sokak ağı: bölgelere göre dönük, oynatılmış ızgara
    def grid(c, ang, sp, rad, keep=.82):
        cx, cy = wxy(*c); a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
        n = int(rad / sp) + 1; P = {}
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                u, v = i * sp + random.uniform(-.18, .18) * sp, j * sp + random.uniform(-.18, .18) * sp
                if u * u + v * v > rad * rad: continue
                P[(i, j)] = (cx + m(u * ca - v * sa), cy + m(u * sa + v * ca))
        segs = []
        for (i, j), p in P.items():
            for q in ((i + 1, j), (i, j + 1)):
                if q in P and random.random() < keep: segs.append((p, P[q]))
        return segs
    minor = []
    for c, ang, sp, rad in [((44.7950, 41.6990), 38, 115, 900), ((44.8020, 41.6930), 20, 100, 650),
                            ((44.7860, 41.7060), 30, 125, 950), ((44.8010, 41.7120), -28, 110, 900),
                            ((44.7940, 41.7230), -15, 120, 900), ((44.8130, 41.6990), 10, 105, 900),
                            ((44.8150, 41.6860), 52, 95, 700), ((44.7800, 41.7200), 25, 130, 900)]:
        minor += grid(c, ang, sp, rad)
    # nehrin içindeki sokakları at
    rva = np.array(rv)
    def near_river(p, d):
        return np.min(np.hypot(rva[:, 0] - p[0], rva[:, 1] - p[1])) < m(d)
    minor = [s for s in minor if not near_river(s[0], 60) and not near_river(s[1], 60)
             and not near_river(((s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2), 55)]
    for (c, w_, h_) in parks:
        x, y = wxy(*c); dr.rounded_rectangle((x - m(w_), y - m(h_), x + m(w_), y + m(h_)), radius=m(40), fill='#D3DCC6')
    # yapı adaları: hafif ton
    for _ in range(900):
        x, y = random.uniform(0, WW), random.uniform(0, WH)
        if near_river((x, y), 90): continue
        w_, h_ = m(random.uniform(25, 60)), m(random.uniform(20, 50))
        dr.rectangle((x, y, x + w_, y + h_), fill='#ECE7DE')
    dr.line(rv, fill='#B7CDD6', width=int(m(85)), joint='curve')
    for p in (rv[0], rv[-1]): pass
    for a_, b_ in minor: dr.line((a_, b_), fill='#FFFFFF', width=int(m(7)))
    majors = [
        [(44.8017, 41.6933), (44.7985, 41.6975), (44.7950, 41.7010), (44.7922, 41.7039), (44.7830, 41.7085), (44.7760, 41.7120)],  # Rustaveli-Kostava
        [(44.7990, 41.7020), (44.8020, 41.7060), (44.8015, 41.7095), (44.7985, 41.7150), (44.7960, 41.7215), (44.7930, 41.7300)],  # Aghmashenebeli (yakl.)
        [(44.8017, 41.6933), (44.8060, 41.6905), (44.8100, 41.6880), (44.8140, 41.6840)],
        [(44.7922, 41.7039), (44.7960, 41.7055), (44.8000, 41.7010), (44.8065, 41.6985), (44.8150, 41.6990), (44.8250, 41.7000)],
        [(44.7800, 41.6950), (44.7880, 41.6985), (44.7950, 41.7010)],
    ]
    for L in majors:
        pts = [wxy(*p) for p in L]
        dr.line(pts, fill='#E6E0D6', width=int(m(17)), joint='curve')
    for L in majors:
        pts = [wxy(*p) for p in L]
        dr.line(pts, fill='#FFFFFF', width=int(m(13)), joint='curve')
    # rıhtım yolları
    for off in (-62, 62):
        pts = []
        for i in range(len(rv) - 1):
            (x1, y1), (x2, y2) = rv[i], rv[i + 1]; L = math.hypot(x2 - x1, y2 - y1) or 1
            pts.append((x1 - (y2 - y1) / L * m(off), y1 + (x2 - x1) / L * m(off)))
        dr.line(pts, fill='#FFFFFF', width=int(m(11)), joint='curve')
    return im
print('harita çiziliyor', WW, WH, file=sys.stderr)
WORLD = build_world()

CW, CHh, CX, CY, CR = 984, 592, 48, 1250, 24
def mpp(z): return 78271.517 * math.cos(math.radians(LAT0)) / (2 ** z)
def map_view(lonlat, z):
    s = mpp(z) / RES  # world px per screen px
    cx, cy = wxy(*lonlat)
    box = (cx - CW / 2 * s, cy - CHh / 2 * s, cx + CW / 2 * s, cy + CHh / 2 * s)
    return WORLD.resize((CW, CHh), Image.BILINEAR, box=box, reducing_gap=None if s < 1.5 else 2.0)

card_mask = Image.new('L', (CW, CHh), 0); ImageDraw.Draw(card_mask).rounded_rectangle((0, 0, CW - 1, CHh - 1), CR, fill=255)
sh = Image.new('L', (CW + 160, CHh + 160), 0); ImageDraw.Draw(sh).rounded_rectangle((80, 90, 80 + CW, 90 + CHh), CR, fill=int(255 * .35))
SHADOW = sh.filter(ImageFilter.GaussianBlur(20))

# mini harita
MB = HM['mini_sinir']
def mini_img(lonlat):
    S = 4; im = Image.new('RGBA', (440 * S, 340 * S), '#E4DFD5'); dr = ImageDraw.Draw(im)
    def P(path):
        toks = path.replace('M', ' ').replace('L', ' ').replace('Z', ' ').split()
        return [(float(toks[k]) * S, float(toks[k + 1]) * S) for k in range(0, len(toks), 2)]
    peri = P(HM['mini_cevre']); dr.polygon(peri, fill='#F2EEE7'); dr.line(peri + [peri[0]], fill='#FFFFFF', width=5 * S, joint='curve')
    dr.line(P(HM['mini_nehir']), fill='#B7CDD6', width=10 * S, joint='curve')
    x = 20 + (lonlat[0] - MB[0]) / (MB[2] - MB[0]) * 400; y = 14 + (MB[3] - lonlat[1]) / (MB[3] - MB[1]) * 312
    x, y = x * S, y * S
    halo = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(halo).ellipse((x - 34 * S, y - 34 * S, x + 34 * S, y + 34 * S), fill=ACC + (46,))
    im.alpha_composite(halo); dr = ImageDraw.Draw(im)
    dr.ellipse((x - 18 * S, y - 18 * S, x + 18 * S, y + 18 * S), fill='#FFFFFF')
    dr.ellipse((x - 12 * S, y - 12 * S, x + 12 * S, y + 12 * S), fill=ACC)
    sc = max(140 / 420, 106 / 320); cw, ch = 140 / sc, 106 / sc
    ox, oy = 20 + (420 - cw) / 2, 20 + (320 - ch) / 2
    im = im.crop((int(ox * S), int(oy * S), int((ox + cw) * S), int((oy + ch) * S))).resize((140, 106), Image.LANCZOS)
    out = Image.new('RGBA', (146, 112), (0, 0, 0, 0))
    m_ = Image.new('L', (146, 112), 0); ImageDraw.Draw(m_).rounded_rectangle((0, 0, 145, 111), 14, fill=255)
    bg = Image.new('RGBA', (146, 112), (255, 255, 255, 255)); out.paste(bg, (0, 0), m_)
    m2 = Image.new('L', (140, 106), 0); ImageDraw.Draw(m2).rounded_rectangle((0, 0, 139, 105), 11, fill=255)
    out.paste(im, (3, 3), m2)
    return out
MINI = [mini_img(s['konum']) for s in D]

def pin_name(text):
    f = F(SEMI, 32); img, w = line_img(text, f, -.01 * 32, color=(0x12, 0x12, 0x12))
    pad = 24; big = Image.new('RGBA', (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    a, d = f.getmetrics(); glow = Image.new('L', big.size, 0); gd = ImageDraw.Draw(glow)
    gd.text((pad, pad + a), text, font=f, fill=255, anchor='ls', stroke_width=7, stroke_fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(4)).point(lambda p: min(255, p * 2))
    gl = Image.new('RGBA', big.size, (0xF2, 0xEE, 0xE7, 255)); gl.putalpha(glow)
    big.alpha_composite(gl); big.alpha_composite(img, (pad, pad))
    return big, w, pad
PINAD = [pin_name(s.get('pin_adi') or s['ad']) for s in D]

def dot_img():
    S = 4; r = 17 * S; im = Image.new('RGBA', (60 * S, 60 * S), (0, 0, 0, 0))
    shd = Image.new('L', im.size, 0); ImageDraw.Draw(shd).ellipse((30 * S - r, 32 * S - r, 30 * S + r, 32 * S + r), fill=64)
    shd = shd.filter(ImageFilter.GaussianBlur(4 * S)); sh_ = Image.new('RGBA', im.size, (0, 0, 0, 255)); sh_.putalpha(shd)
    im.alpha_composite(sh_); dr = ImageDraw.Draw(im)
    dr.ellipse((30 * S - r, 30 * S - r, 30 * S + r, 30 * S + r), fill='#FFFFFF')
    r2 = r - 6 * S; dr.ellipse((30 * S - r2, 30 * S - r2, 30 * S + r2, 30 * S + r2), fill=ACC)
    return im.resize((60, 60), Image.LANCZOS)
DOT = dot_img()

def draw_card(fr, t):
    if t < HT0 or t >= HT1: return
    g = eKart(cl((t - HT0) / .5))
    S = next((x for x in DUR if x['t'] <= t < x['t'] + x['d']), DUR[-1])
    u = t - S['t']; s = S['s']; z = s.get('zoom', 15.5)
    zu = eOut(cl(u / 1.2)); drift = .1 * cl((u - 1.2) / max(.1, S['d'] - 1.2))
    card = map_view(s['konum'], z - 1 + zu + drift).convert('RGBA')
    px, py = CW // 2, CHh // 2
    hu = cl((u - 1.3) / 1.2)
    if 0 < hu < 1:
        r = 60 * (.3 + hu * .9); hl = Image.new('RGBA', card.size, (0, 0, 0, 0))
        ImageDraw.Draw(hl).ellipse((px - r, py - r, px + r, py + r), fill=ACC + (int(255 * .35 * (1 - hu)),))
        card.alpha_composite(hl)
    if u >= 1.05:
        pu = cl((u - 1.05) / .3)
        sek = (1 - eOut(pu)) * -12 if pu < 1 else math.sin(cl((u - 1.35) / .18) * math.pi) * -3
        card.alpha_composite(DOT, (px - 30, int(round(py - 30 + sek))))
    po = eOut(cl((u - 1.2) / .35))
    if po > 0:
        img, w, pad = PINAD[S['i']]
        card.alpha_composite(with_opacity(img, po), (int(px - w / 2 - pad), int(py - 86 - pad)))
    card.alpha_composite(MINI[S['i']], (CW - 20 - 146 + 3, 20 - 3))
    dy = int(round((1 - g) * 24))
    full = Image.new('RGBA', (CW, CHh), (0, 0, 0, 0)); full.paste(card, (0, 0), card_mask)
    shadow = Image.new('RGBA', SHADOW.size, (0, 0, 0, 255)); shadow.putalpha(SHADOW.point(lambda p: int(p * g)))
    fr.alpha_composite(shadow, (CX - 80, CY - 80 + dy))
    fr.alpha_composite(with_opacity(full, g), (CX, CY + dy))

ARROW1 = [(12, 14), (90, 18), (140, 60), (150, 128)]; ARROW2 = [(124, 104), (151, 132), (168, 98)]
def bez_pts(P, n=60):
    return [tuple((1 - t) ** 3 * P[0][j] + 3 * (1 - t) ** 2 * t * P[1][j] + 3 * (1 - t) * t * t * P[2][j] + t ** 3 * P[3][j] for j in (0, 1)) for t in [k / n for k in range(n + 1)]]
def partial(pts, L):
    out = [pts[0]]; acc = 0
    for a, b in zip(pts, pts[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if acc + d >= L:
            f = (L - acc) / d if d else 0; out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); return out
        acc += d; out.append(b)
    return out

def render(t):
    S = next(x for x in SAH if x['t'] <= t < x['t'] + x['d'] + 1e-9)
    u = t - S['t']
    sc = 1 + .05 * cl(u / S['d']); ox, oy = W * .5, H * .45
    bg = S['foto'].transform((W, H), Image.AFFINE, (1 / sc, 0, ox - ox / sc, 0, 1 / sc, oy - oy / sc), Image.BILINEAR)
    fr = bg.convert('RGBA'); fr.alpha_composite(S['kar'])
    # üst satır + ilerleme çubuğu
    if S['tip'] == 'durak':
        dr = ImageDraw.Draw(fr); sw = (BW - 8 * 4) / 5
        for j in range(5):
            x0 = BL + j * (sw + 8)
            seg = Image.new('RGBA', (int(sw) + 1, 5), (0, 0, 0, 0)); sd = ImageDraw.Draw(seg)
            sd.rounded_rectangle((0, 0, sw, 4), 3, fill=(255, 255, 255, 89))
            p = 1 if j < S['i'] else (cl(u / S['d']) if j == S['i'] else 0)
            if p > 0: sd.rounded_rectangle((0, 0, max(1, sw * p), 4), 3, fill=(255, 255, 255, 255))
            fr.alpha_composite(seg, (int(x0), 276))
    fr.alpha_composite(S['ust'], (0, 276))
    T0 = .2
    j = 0
    for Ti in S['titles']:
        y = Ti.y
        for img, lh, box in Ti.lines:
            v = eOut(cl((u - T0 - j * .1) / .6)); off = (1 - v) * 1.10 * lh
            clip = Image.new('RGBA', (img.width, int(math.ceil(box))), (0, 0, 0, 0))
            clip.alpha_composite(img, (0, 0)) if off == 0 else clip.paste(img, (0, int(round(off))))
            if off > 0:
                clip2 = Image.new('RGBA', clip.size, (0, 0, 0, 0)); clip2.alpha_composite(img.crop((0, 0, img.width, max(1, int(box - off)))), (0, int(round(off)))) if box - off >= 1 else None; clip = clip2
            fr.alpha_composite(clip, (Ti.x, int(round(y)))); y += box; j += 1
    v = eOut(cl((u - T0 - .25) / .55))
    for f_ in S['fades']:
        if v > 0: fr.alpha_composite(with_opacity(f_.img, v), (f_.x, int(round(f_.y + (1 - v) * 12))))
    if S['tip'] == 'bitis':
        n = int(math.floor(cl((u - .35) / (len(kel) * .12)) * len(kel) + 1e-6))
        txt = kel[:min(len(kel), 0 if u < .35 else n)]
        x = BL; ky = S['kel_y']
        if txt:
            ki, kw = line_img(txt, kf, -.06 * KFS, lh=kel_h); fr.alpha_composite(ki, (BL, int(ky))); x = BL + kw
        if math.floor(u / .45) % 2 == 0 or u < .35 + len(kel) * .12:
            ImageDraw.Draw(fr).rectangle((x + 14, ky + kel_h - 6 - 220, x + 14 + 14, ky + kel_h - 6), fill=ACC)
        okU = eOut(cl((u - (.35 + len(kel) * .12 + .2)) / .6))
        if okU > 0:
            S4 = 3; ar = Image.new('RGBA', (170 * S4, 150 * S4), (0, 0, 0, 0)); ad = ImageDraw.Draw(ar)
            for P in (bez_pts(ARROW1), ARROW2):
                pp = partial(P, 400 * okU); pp = [(a * S4, b * S4) for a, b in pp]
                if len(pp) > 1: ad.line(pp, fill='#FFFFFF', width=6 * S4, joint='curve')
                for q in (pp[0], pp[-1]): ad.ellipse((q[0] - 3 * S4, q[1] - 3 * S4, q[0] + 3 * S4, q[1] + 3 * S4), fill='#FFFFFF')
            fr.alpha_composite(ar.resize((170, 150), Image.LANCZOS), (790, 1215))
    draw_card(fr, t)
    return fr.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == 'kare':
        for tt in [float(x) for x in sys.argv[3:]]: render(tt).save(f'{out}_{tt:05.2f}.png')
        sys.exit()
    N = int(round(TOPLAM * FPS))
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for k in range(N):
        p.stdin.write(render(k / FPS).tobytes())
        if k % 60 == 0: print(f'{k}/{N}', file=sys.stderr, flush=True)
    p.stdin.close(); p.wait(); print('bitti', TOPLAM, file=sys.stderr)
