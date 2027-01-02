#!/usr/bin/env python3
"""Put her picture into vencord.theme.css, cut from originals/ and otherwise untouched.

Run from anywhere (needs numpy and OpenCV)."""
import base64, re
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
CSS = HERE.parent.parent / "vencord.theme.css"

art = cv2.imread(str(HERE / "originals/cutout.png"), cv2.IMREAD_UNCHANGED)
ys, xs = np.nonzero(art[..., 3] > 20)
whole = art[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
face = art[250:730, 1390:1870]


def webp(img, height, quality):
    pre = img.astype(np.float32)
    pre[..., :3] *= pre[..., 3:] / 255
    pre = cv2.resize(pre, (round(img.shape[1] * height / len(img)), height), interpolation=cv2.INTER_AREA)
    pre[..., :3] *= 255 / np.maximum(pre[..., 3:], 1)
    out = np.clip(np.rint(pre), 0, 255).astype(np.uint8)
    out[out[..., 3] == 0] = 0
    data = cv2.imencode(".webp", out, [cv2.IMWRITE_WEBP_QUALITY, quality])[1]
    return "data:image/webp;base64," + base64.b64encode(data).decode()


css = CSS.read_text()
for name, uri in (("her", webp(whole, 900, 84)), ("face", webp(face, 128, 88))):
    css, n = re.subn(rf"(--oma-{name}: url\()[^)]*\)", lambda m: f'{m[1]}"{uri}")', css)
    assert n == 1, name
CSS.write_text(css)
print(f"{CSS.name}: {len(css) // 1024} KB")
