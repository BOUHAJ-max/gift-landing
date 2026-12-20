#!/usr/bin/env python3
"""Turn TajerCod gallery close-ups (2x region screenshots of the main image) into store images.
    grab.py out-name:/path/to/shot.jpg [...]
Removes the round bookmark button TajerCod draws in the top-right corner (inpaint),
crops to a centred square and saves matjar/media/<out-name>.webp at up to 900px."""
import sys, pathlib, cv2, numpy as np
M = pathlib.Path(__file__).resolve().parents[2] / "matjar" / "media"
for arg in sys.argv[1:]:
    name, path = arg.split(":", 1)
    im = cv2.imread(path)
    h, w = im.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    cv2.circle(mask, (w - 47, 44), 34, 255, -1)
    im = cv2.inpaint(im, mask, 9, cv2.INPAINT_TELEA)
    s = min(w, h); x = (w - s) // 2; y = (h - s) // 2
    im = im[y:y + s, x:x + s]
    if s > 900: im = cv2.resize(im, (900, 900), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(M / f"{name}.webp"), im, [cv2.IMWRITE_WEBP_QUALITY, 86])
    print(name, im.shape[:2])
