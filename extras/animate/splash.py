#!/usr/bin/env python3
"""Her picture for the boot unlock, login and shutdown screens, cut from originals/.

One still each: Omarchy allows 512 KiB, which animation frames would only fit by
blurring. Run from anywhere (needs numpy and OpenCV)."""
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "splash"

art = cv2.imread(str(HERE / "originals/cutout.png"), cv2.IMREAD_UNCHANGED)
ys, xs = np.nonzero(art[..., 3] > 20)
art = art[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32)
# the drawing is cropped at its foot, so it fades out there instead of ending flat
art[..., 3] *= np.clip((1 - np.linspace(0, 1, len(art))) / .14, 0, 1)[:, None]
art[..., :3] *= art[..., 3:] / 255

OUT.mkdir(exist_ok=True)
for name, height in (("unlock", 480), ("shutdown", 420)):
    small = cv2.resize(art, (round(art.shape[1] * height / len(art)), height), interpolation=cv2.INTER_AREA)
    small[..., :3] *= 255 / np.maximum(small[..., 3:], 1)
    cv2.imwrite(str(OUT / f"{name}.png"), np.clip(np.rint(small), 0, 255).astype(np.uint8))
