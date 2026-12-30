#!/usr/bin/env python3
"""Animate the fastfetch art: hair and lilies sway and petals fall. Her face, body and
hand are left exactly as drawn. Run from anywhere (needs numpy, OpenCV and ffmpeg)."""
import math, subprocess, tempfile
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "fastfetch"
N, FPS, SIZE, TAU = 36, 12, 480, 2 * math.pi

art = cv2.imread(str(HERE / "originals/terminal.png"), cv2.IMREAD_UNCHANGED)
ys, xs = np.nonzero(art[..., 3] > 20)
x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1

# 0 = never moves (face, body, hand), 1 = free to sway. Coordinates are the original's.
still = np.zeros(art.shape[:2], np.uint8)
for centre, axes in (((1080, 740), (210, 270)), ((1020, 1120), (330, 360)), ((1150, 1500), (300, 330))):
    cv2.ellipse(still, centre, axes, 0, 0, 360, 255, -1)
free = 1 - cv2.GaussianBlur(still, (0, 0), 60).astype(np.float32) / 255
free[still > 0] = 0
yy, xx = np.mgrid[0:art.shape[0], 0:art.shape[1]].astype(np.float32)

pre = art.astype(np.float32)
pre[..., :3] *= pre[..., 3:] / 255  # premultiplied, so edges stay clean

def shrink(img):
    crop = img[y0:y1, x0:x1]
    k = SIZE / max(crop.shape[:2])
    return cv2.resize(crop, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)

def frame(t):
    wave = TAU * t
    dx = 13 * free * (np.sin(wave + yy / 210) - np.sin(yy / 210))
    dy = 5 * free * (np.sin(wave + xx / 260) - np.sin(xx / 260))
    img = shrink(cv2.remap(pre, xx + dx, yy + dy, cv2.INTER_LINEAR))
    face = shrink(np.clip((np.hypot((xx - 1085) / 190, (yy - 720) / 240) - 1) / .4, 0, 1))[..., None]
    h, w = img.shape[:2]
    rng = np.random.default_rng(9)
    for _ in range(12):
        px, py, ph = rng.uniform(.06, .94) * w, rng.uniform(0, 1), rng.uniform(0, TAU)
        u = (py + t) % 1
        cx = px + 14 * math.sin(wave + ph)
        cy = u * h
        angle = math.degrees(ph + wave)
        petal = np.zeros_like(img)
        cv2.ellipse(petal, (int(cx * 8), int(cy * 8)), (56, 22), angle, 0, 360, (70, 48, 200, 255), -1, cv2.LINE_AA, 3)
        a = petal[..., 3:] / 255 * min(1, 4 * math.sin(math.pi * u)) * face
        img = img * (1 - a) + petal * a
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
