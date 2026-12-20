#!/usr/bin/env python3
"""Cut clean square tiles out of supplier collage images: crops.py <spec.json>
spec: {"out-name": ["src-name", x0, y0, x1, y1], ...}   (names without .webp, in matjar/media)
Each crop is cut to a square (cover) and saved at 640px."""
import json, sys, pathlib
from PIL import Image, ImageFilter
M = pathlib.Path(__file__).resolve().parents[2] / "matjar" / "media"
spec = json.load(open(sys.argv[1]))
for out, (src, x0, y0, x1, y1) in spec.items():
    im = Image.open(M / f"{src}.webp").convert("RGB").crop((x0, y0, x1, y1))
    w, h = im.size; r = w / h
    s = min(w, h)                             # cover: square crop (centred; tall ones keep the top)
    x = (w - s) // 2; y = 0 if h > w else (h - s) // 2
    im = im.crop((x, y, x + s, y + s))
    im = im.resize((640, 640), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    im.save(M / f"{out}.webp", quality=84, method=6)
    print(out, (x1 - x0, y1 - y0))
