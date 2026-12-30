#!/usr/bin/env python3
"""Animate the fastfetch art. The drawing itself never moves or bends: petals fall
past it and the lilies glow. Run from anywhere (needs numpy, OpenCV and ffmpeg)."""
import math, subprocess, tempfile
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "fastfetch"
N, FPS, SIZE, TAU = 36, 12, 400, 2 * math.pi

art = cv2.imread(str(HERE / "originals/terminal.png"), cv2.IMREAD_UNCHANGED)
ys, xs = np.nonzero(art[..., 3] > 20)
x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1

yy, xx = np.mgrid[0:art.shape[0], 0:art.shape[1]].astype(np.float32)
# 0 on her face, 1 elsewhere
face = np.clip((np.hypot((xx - 1085) / 190, (yy - 720) / 240) - 1) / .4, 0, 1)
b, g, r = [art[..., i].astype(np.float32) for i in range(3)]
red = np.clip((r - np.maximum(g, b) - 45) / 60, 0, 1) * face

pre = art.astype(np.float32)
pre[..., :3] *= pre[..., 3:] / 255  # premultiplied, so edges stay clean

def shrink(img):
    crop = img[y0:y1, x0:x1]
    k = SIZE / max(crop.shape[:2])
    return cv2.resize(crop, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)

base, glow, clear = shrink(pre), shrink(red)[..., None], shrink(face)[..., None]

def petals():
    """The loose petals already in the drawing."""
    n, labels, stats, _ = cv2.connectedComponentsWithStats((art[..., 3] > 40).astype(np.uint8))
    out = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if 250 < area < 6000 and w < 110 and h < 110 and y > 1200:
            p = pre[y:y+h, x:x+w].copy()
            p[labels[y:y+h, x:x+w] != i] = 0
            if p[..., 2].sum() > 1.4 * p[..., 1].sum():
                out.append(cv2.copyMakeBorder(p, 8, 8, 8, 8, cv2.BORDER_CONSTANT))
    assert out, "no petals found"
    return out

PETALS = petals()
SCALE = SIZE / max(y1 - y0, x1 - x0)

def frame(t):
    wave = TAU * t
    img = base.copy()
    img[..., :3] = np.minimum(img[..., :3] * (1 + .2 * (1 - math.cos(wave)) / 2 * glow), img[..., 3:])
    h, w = img.shape[:2]
    rng = np.random.default_rng(9)
    for _ in range(12):
        px, py, ph = rng.uniform(.06, .94) * w, rng.uniform(0, 1), rng.uniform(0, TAU)
        u = (py + t) % 1
        cx = px + 14 * math.sin(wave + ph)
        cy = u * h
        p = PETALS[int(ph * 97) % len(PETALS)]
        side = int(math.hypot(*p.shape[:2]) * SCALE * 1.2) + 2
        m = cv2.getRotationMatrix2D((p.shape[1] / 2, p.shape[0] / 2), math.degrees(ph + wave), SCALE * 1.2)
        m[:, 2] += (side / 2 - p.shape[1] / 2, side / 2 - p.shape[0] / 2)
        m2 = np.float32([[1, 0, cx - side / 2], [0, 1, cy - side / 2]])
        petal = cv2.warpAffine(cv2.warpAffine(p, m, (side, side)), m2, (w, h))
        a = petal[..., 3:] / 255 * min(1, 4 * math.sin(math.pi * u)) * clear
        img = img * (1 - a) + petal * min(1, 4 * math.sin(math.pi * u)) * clear
    out = img.copy()
    out[..., :3] = np.clip(out[..., :3] * 255 / np.maximum(out[..., 3:], 1), 0, 255)
    # A GIF pixel is solid or clear: blend soft edges into the theme's background first.
    a = out[..., 3:] / 255
    out[..., :3] = out[..., :3] * a + 16 * (1 - a)
    out[..., 3:] = np.where(a > .06, 255, 0)
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    cv2.imwrite(str(OUT / "omasidius.png"), np.clip(shrink(art), 0, 255))
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(N):
            cv2.imwrite(f"{tmp}/{i:02}.png", frame(i / N))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%02d.png",
            "-filter_complex", "split[a][b];[a]palettegen=reserve_transparent=1[p];"
            "[b][p]paletteuse=dither=sierra2_4a:alpha_threshold=128",
            "-loop", "0", str(OUT / "omasidius.gif")], check=True)
