"""Günde 3 bağımsız konum hikayesi (Yunanistan v2 stili).

hikaye/plan.json'daki her gün için sabah/öğle/akşam görsellerini üretir:
  python3 araclar/konum_hikaye.py            # hepsi
  python3 araclar/konum_hikaye.py 2026-12-14 # tek gün
Çıktı: story/konum/<tarih>-<slot>.jpg (1080x1920)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uret as u  # noqa: E402
from bilgi_story import bilgi_story  # noqa: E402

KOK = Path(__file__).resolve().parent.parent


def main(secili=None):
    plan = json.loads((KOK / "hikaye" / "plan.json").read_text())
    cikti = KOK / "story" / "konum"
    cikti.mkdir(parents=True, exist_ok=True)
    for gun in plan["gunler"]:
        if secili and gun["tarih"] not in secili:
            continue
        for slot, h in gun["hikayeler"].items():
            img = bilgi_story(KOK / "kaynak" / h["foto"], h["ust"], h["metin"], h["kredi"],
                              tuple(h.get("odak", (0.5, 0.5))))
            yol = cikti / f"{gun['tarih']}-{slot}.jpg"
            u.kaydet(img, yol)
            print(yol.relative_to(KOK))


if __name__ == "__main__":
    main(sys.argv[1:] or None)
