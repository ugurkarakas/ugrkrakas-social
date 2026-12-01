#!/usr/bin/env python3
"""Seslendirmeyi harita videosuna oturtur.

icerik JSON'undaki harita.ses = {"dosya": "ses/x.mp3", "satirlar": [[bas, bit], ...]}
(satır sırası: giriş, her kategori için [kategori, durakları...], kapanış)
Seslendirmede okunmayan bir bölüm (ör. kategori adı) için satır yerine null yazılır: o bölüm sessiz kalır.

1. Her satırın süresine göre bölüm sürelerini hesaplar ve harita.sureler'e yazar.
2. Satırları bu zamanlara yerleştirip tek bir ses izi (wav) üretir.
3. Müzikle karıştırır (müzik, konuşma sırasında kısılır).

  python3 araclar/harita_video/seslendirme.py icerik/<slug>.json zaman   -> sadece süreleri yazar
  python3 araclar/harita_video/seslendirme.py icerik/<slug>.json ses <sessiz.mp4> <cikis.mp4> [efekt.wav|-] [outro.mp4]
  harita.muzik = {"dosya": "muzik/x.mp3", "bas": 0, "seviye": 0.3} ile hazır parça kullanılır
  (yoksa {"tarz": ..., "tohum": ...} ile araclar/muzik.py sentezler).
  outro.mp4 (isteğe bağlı): sona yumuşak geçişle eklenir, müzik outro boyunca sürer.
  efekt.wav (isteğe bağlı): efektler.py çıktısı; geçiş sesleri müziğin üstüne eklenir.
"""
import json, subprocess, sys, tempfile, os
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent.parent
yol = Path(sys.argv[1]); mod = sys.argv[2]
v = json.loads(yol.read_text(encoding="utf-8")); h = v["harita"]
satir = h["ses"]["satirlar"]
kat_sira = []
for s in h["duraklar"]:
    if s["kat"] not in kat_sira: kat_sira.append(s["kat"])

# bölüm listesi ve her bölümde konuşmanın başlayacağı an (bölüm içi)
kat_ekrani = h.get("kategori_ekrani", len(kat_sira) > 1)  # sablon.html ile aynı kural
OFS = {"giris": 0.2, "kat": 0.15, "durak": 0.75, **h.get("ses_ofs", {})}  # harita.ses_ofs ile değiştirilebilir
plan = [("giris", OFS["giris"])]
for k in kat_sira:
    if kat_ekrani:
        plan.append(("kat", OFS["kat"]))
    plan += [("durak", OFS["durak"])] * sum(1 for s in h["duraklar"] if s["kat"] == k)
plan.append(("son", 1.35))
assert len(plan) == len(satir), f"{len(plan)} bölüm ama {len(satir)} satır"

ENAZ = {"giris": 4.4, "kat": 1.35, "durak": 3.3, "son": 4.0}
SON_BOSLUK = {"giris": 0.1, "kat": 0.1, "durak": 0.12, "son": 1.0}
sureler, yerler, t = [], [], 0.0
for (tip, ofs), ab in zip(plan, satir):
    a, b = ab if ab else (0.0, 0.0)
    d = max(ENAZ[tip], ofs + (b - a) + SON_BOSLUK[tip]) if ab else ENAZ[tip]
    sureler.append(round(d, 3)); yerler.append(round(t + ofs, 3)); t += d
h["sureler"] = sureler
yol.write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("toplam", round(t, 2), "sn")
if mod == "zaman": sys.exit()

sessiz, cikis = sys.argv[3], sys.argv[4]
kaynak = KOK / "kaynak" / h["ses"]["dosya"]
m = h.get("muzik", {})
with tempfile.TemporaryDirectory() as td:
    muz = os.path.join(td, "m.wav")
    efekt = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != "-" else None
    outro = sys.argv[6] if len(sys.argv) > 6 else None
    # outro'ya geçiş: video son 0.45 sn'de outro'nun zemin rengine (#F2EEE6) söner, outro ardından kesmeyle başlar.
    # İki görüntü üst üste binmez (çift pozlama/kayma olmaz). Eski çapraz geçiş için harita.outro_gecis = "fade".
    ESKI_GECIS = h.get("outro_gecis") == "fade"
    XF = 0.5 if ESKI_GECIS else 0.0
    SONME = 0.45
    od = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", outro],
                              capture_output=True, text=True, check=True).stdout) if outro else 0.0
    T = t + od - XF if outro else t   # toplam süre; müzik outro boyunca devam eder
    if m.get("dosya"):
        # hazır, telifsiz parça (ör. Pixabay Music): kaynak/<dosya>, "bas" sn'den itibaren
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(m.get("bas", 0)), "-i", str(KOK / "kaynak" / m["dosya"]),
                        "-t", str(int(T) + 2), "-ar", "48000", "-ac", "2", muz], check=True)
    else:
        subprocess.run([sys.executable, str(KOK / "araclar" / "muzik.py"), muz, str(int(T) + 2), m.get("tarz", "yaz"), str(m.get("tohum", 7))], check=True, capture_output=True)
    girdiler, fc = ["-i", str(kaynak)], []
    dolu = [(ab, y) for ab, y in zip(satir, yerler) if ab]
    satir = [ab for ab, _ in dolu]
    for i, ((a, b), y) in enumerate(dolu):
        fc.append(f"[1:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={max(0, b - a - 0.04):.3f}:d=0.04,adelay={int(y * 1000)}:all=1[s{i}]")
    fc.append("".join(f"[s{i}]" for i in range(len(satir))) + f"amix=inputs={len(satir)}:normalize=0,aresample=48000,pan=stereo|c0=c0|c1=c0,"
              "highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-16:TP=-1.5:LRA=7[ses]")
    fc.append(f"[ses]apad,atrim=0:{T:.3f},asplit=2[ses1][ses2]")
    fc.append(f"[2:a]aresample=48000,volume={m.get('seviye', 0.32)},afade=t=in:d=0.6,afade=t=out:st={T - 1.8:.2f}:d=1.7[muz]")
    fc.append("[muz][ses2]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450[muzk]")
    girisler = ["-i", sessiz, *girdiler, "-i", muz]
    karisim = "[ses1][muzk]"
    if efekt:
        girisler += ["-i", efekt]; fc.append("[3:a]aresample=48000,volume=0.55[efk]"); karisim += "[efk]"
    fc.append(f"{karisim}amix=inputs={karisim.count('[')}:normalize=0:duration=longest,apad,atrim=0:{T:.3f}[a]")
    if outro:
        oi = 4 if efekt else 3
        girisler += ["-i", outro]
        # outro'nun kendi sesi kullanılmaz: videonun müziği outro boyunca sürer (ton/ritim uyumu)
        if ESKI_GECIS:
            fc.append(f"[0:v]settb=AVTB,fps=30,setsar=1[v0];[{oi}:v]settb=AVTB,fps=30,setsar=1[v1];"
                      f"[v0][v1]xfade=transition=fade:duration={XF}:offset={t - XF:.3f}[v]")
        else:
            fc.append(f"color=c=0xF2EEE6:s=1080x1920:r=30:d={t:.3f},format=rgba,fade=t=in:st={t - SONME:.3f}:d={SONME}:alpha=1[zem];"
                      f"[0:v]settb=AVTB,fps=30,setsar=1,trim=0:{t:.3f}[v0a];[v0a][zem]overlay=shortest=1,format=yuv420p[v0];"
                      f"[{oi}:v]settb=AVTB,fps=30,setsar=1,format=yuv420p[v1];[v0][v1]concat=n=2:v=1:a=0[v]")
        vmap = "[v]"
    else:
        vmap = "0:v"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *girisler, "-filter_complex", ";".join(fc),
                    "-map", vmap, "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-b:v", "11M", "-maxrate", "14M", "-bufsize", "22M",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{T:.3f}", "-movflags", "+faststart", cikis], check=True)
print(cikis)
