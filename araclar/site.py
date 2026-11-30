#!/usr/bin/env python3
"""Site küçük görselleri: post/<slug>.jpg (ya da carousel/<slug>/01.jpg) -> site/kucuk/<slug>.jpg (540 px, ~60 KB).
  python3 araclar/site.py            eksik olanları üretir
  python3 araclar/site.py --hepsi    hepsini yeniden üretir
Site ugrkrakaswebsite deposunda; veriyi (takvim.csv, icerik/*.json, site/kucuk/) bu depodan canlı okur, derleme gerekmez."""
import sys
from pathlib import Path
from PIL import Image
KOK = Path(__file__).resolve().parent.parent
hepsi = "--hepsi" in sys.argv
(KOK / "site/kucuk").mkdir(parents=True, exist_ok=True)
for j in sorted((KOK / "icerik").glob("*.json")):
    if j.name.startswith("_"): continue
    s = j.stem; hedef = KOK / "site/kucuk" / f"{s}.jpg"
    kaynak = next((p for p in [KOK / "post" / f"{s}.jpg", KOK / "carousel" / s / "01.jpg"] if p.exists()), None)
    if not kaynak or (hedef.exists() and not hepsi and hedef.stat().st_mtime >= kaynak.stat().st_mtime): continue
    im = Image.open(kaynak).convert("RGB"); im.thumbnail((540, 675), Image.LANCZOS)
    im.save(hedef, "JPEG", quality=82, optimize=True, progressive=True); print(hedef.relative_to(KOK))
