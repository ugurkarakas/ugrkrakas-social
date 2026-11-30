#!/usr/bin/env python3
"""Sinematik harita videosu için geçiş sesleri (uret.js --olaylar çıktısından).

  python3 araclar/harita_video/efektler.py olaylar.json efekt.wav

Olaylar: baslik (açılış vuruşu), gecis (harita <-> fotoğraf), kesme (fotoğraf kesmesi),
pin (pin düşüşü), son (kapanış kartı). Hepsi araclar/sesefekt.py ile sentezlenir; telif yok.
Seviyeler düşük tutulur: efekt hissedilir ama seslendirmenin önüne geçmez.
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import sesefekt as sx

veri = json.loads(Path(sys.argv[1]).read_text())
N = int((veri["toplam"] + 1) * sx.SR)
iz = np.zeros((N, 2))
for k, o in enumerate(veri["olaylar"]):
    t, tip = o["t"], o["tip"]
    if tip == "baslik":
        sx.ekle(iz, sx.darbe(2.6, tohum=2, derin=0.8), t - 0.02, 0.55)
    elif tip == "gecis":
        # whoosh'un tepe noktası geçiş anına denk gelsin
        sx.ekle(iz, sx.whoosh(0.8, tohum=10 + k, parlak=0.7), t - 0.42, 0.42)
    elif tip == "kesme":
        sx.ekle(iz, sx.whoosh(0.45, tohum=40 + k, parlak=0.9), t - 0.2, 0.22)
    elif tip == "tren":
        # rota çizilirken yumuşak, uzun bir geçiş sesi
        sx.ekle(iz, sx.whoosh(1.3, tohum=80 + k, parlak=0.35), t, 0.3)
    elif tip == "pin":
        sx.ekle(iz, sx.tik(tohum=60 + k, ton=1500), t, 0.28)
    elif tip == "son":
        sx.ekle(iz, sx.darbe(2.2, tohum=5, derin=0.5), t, 0.3)
iz = iz / (np.max(np.abs(iz)) or 1) * 0.8
wavfile.write(sys.argv[2], sx.SR, (iz * 32767).astype(np.int16))
print(sys.argv[2])
