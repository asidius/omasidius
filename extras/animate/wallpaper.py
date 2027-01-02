#!/usr/bin/env python3
"""Render the wallpaper's intro (plays once) and loop from originals/.

The intro ends on the still, and the loop starts on it, so neither hand-over jumps.
Usage: python3 animate/wallpaper.py   (needs numpy, OpenCV and ffmpeg)"""
import math, subprocess
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent / "backgrounds"
W, H, FPS, INTRO, LOOP = 2560, 1440, 60, 6.5, 8.0
DW, DH = 1920, 1080  # positions below are in these units, whatever size is rendered
S = W / DW
LOOP_FPS = 30  # the loop runs all day, so it decodes half as many frames
TAU = 2 * math.pi

def load(name, flags=cv2.IMREAD_COLOR):
    img = cv2.imread(str(HERE / "originals" / name), flags)
    return cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)

still = load("solitude.jpg")
cut = load("cutout.png", cv2.IMREAD_UNCHANGED)
alpha = cut[..., 3:] / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / S

def px_(v):
    return round(v * S)

def ramp(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)

# petals fade out before they can cross her face
FACE = ramp((np.hypot((xx - 1220) / 120, (yy - 385) / 140) - 1) / .5)[..., None]

def petals():
    """Loose petals cut from the terminal art: small red blobs on their own."""
    art = cv2.imread(str(HERE / "originals/terminal.png"), cv2.IMREAD_UNCHANGED)
    n, labels, stats, _ = cv2.connectedComponentsWithStats((art[..., 3] > 40).astype(np.uint8))
    out = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if 250 < area < 6000 and w < 110 and h < 110 and y > 1200:
            p = art[y:y+h, x:x+w].copy()
            p[labels[y:y+h, x:x+w] != i] = 0
            if p[..., 2][p[..., 3] > 128].mean() > p[..., 1][p[..., 3] > 128].mean() + 40:
                out.append(cv2.copyMakeBorder(p, 8, 8, 8, 8, cv2.BORDER_CONSTANT))
    assert out, "no petals found"
    return out

PETALS = petals()
rng = np.random.default_rng(5)
FLAKES = [(int(rng.integers(len(PETALS))), rng.uniform(380, 1700), rng.uniform(0, DH + 160),
           int(rng.integers(1, 2 + 1)), rng.uniform(25, 70), rng.uniform(0, TAU),
           int(rng.choice([-1, 1])), rng.uniform(.45, .9)) for _ in range(26)]


def drift(img, t, power):
    for k, x, y, falls, sway, ph, spin, size in FLAKES:
        u = t / LOOP
        py = (y + (DH + 160) * falls * u) % (DH + 160) - 80
        px = x + sway * math.sin(TAU * u + ph) - sway * math.sin(ph)
        p = PETALS[k]
        h, w = p.shape[:2]
        px, py, size = px * S, py * S, size * S
        side = int(math.hypot(w, h) * size) + 2
        m = cv2.getRotationMatrix2D((w / 2, h / 2), math.degrees(ph) + 360 * spin * u, size)
        m[:, 2] += (side / 2 - w / 2, side / 2 - h / 2)
        p = cv2.warpAffine(p, m, (side, side), flags=cv2.INTER_LINEAR).astype(np.float32)
        x0, y0 = int(px) - side // 2, int(py) - side // 2
        ax, ay, bx, by = max(x0, 0), max(y0, 0), min(x0 + side, W), min(y0 + side, H)
        if ax < bx and ay < by:
            s = p[ay-y0:by-y0, ax-x0:bx-x0]
            a = s[..., 3:] / 255 * .85 * power * FACE[ay:by, ax:bx]
            img[ay:by, ax:bx] = img[ay:by, ax:bx] * (1 - a) + s[..., :3] * a

# Red pixels (the lilies) breathe; the pale outline lettering catches a passing light.
b, g, r = still[..., 0], still[..., 1], still[..., 2]
RED = ramp((r - np.maximum(g, b) - 45) / 60)[..., None]
text = ((np.minimum(np.minimum(b, g), r) > 70) & (alpha[..., 0] < .2)).astype(np.float32)
TEXT = cv2.GaussianBlur(text, (0, 0), .8 * S)[..., None]

def spot(x, y, rx, ry):
    return np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2))

pale = ramp((still.min(axis=2) - 45) / 50)  # the printed marks, not the backdrop
CROSSES = [(spot(x, y, 26, 26) * pale)[..., None] for x, y in
           ((33, 33), (1887, 33), (33, 540), (1887, 540), (33, 1047), (1887, 1047), (601, 54), (75, 896), (1843, 845))]
KANJI = [(spot(1821, y, 34, 24) * pale)[..., None] for y in (202, 251, 300)]
BARS = pale * ((xx >= 70) & (xx < 272) & (yy >= 978) & (yy < 1000))
CURSOR = ((xx >= 246) & (xx < 263) & (yy >= 123) & (yy < 134))
under = np.median(still[px_(136):px_(150), px_(246):px_(263)], axis=(0, 1))

# dust drifting up through the dark, slower than the petals
dust = np.random.default_rng(11)
MOTES = [(dust.uniform(40, DW - 40), dust.uniform(0, DH), dust.uniform(0, TAU), dust.uniform(.9, 2.2),
          int(dust.integers(1, 3))) for _ in range(70)]

def motes(img, t):
    u = t / LOOP
    for x, y, ph, radius, beat in MOTES:
        px, py = x + 18 * math.sin(TAU * u + ph), (y - DH * u) % DH
        ix, iy, n = px_(px), px_(py), px_(5)
        if not (n < ix < W - n - 1 and n < iy < H - n - 1) or alpha[iy, ix, 0] > .1:
            continue  # behind her
        light = .25 + .35 * (1 + math.sin(TAU * beat * 2 * u + ph)) / 2
        at = (slice(iy - n, iy + n + 1), slice(ix - n, ix + n + 1))
        d = np.hypot(xx[at] - px, yy[at] - py)
        a = (np.exp(-(d / radius) ** 2) * light)[..., None]
        img[at] += (np.float32((205, 210, 225)) - img[at]) * a

def blip(t, at, width):
    return math.exp(-((t - at) / width) ** 2)

def loop_frame(t):
    u = t / LOOP
    moved = still * (1 + .16 * (1 - math.cos(TAU * 2 * u)) / 2 * RED * FACE)
    # the cursor blinks, a reader runs over the barcode, the kanji light one by one
    if int(t * 2) % 2:
        moved[CURSOR] = under
    moved += (110 * np.exp(-((xx - (-60 + 640 * ((u * 2) % 1))) / 14) ** 2) * BARS)[..., None]
    for i, mark in enumerate(KANJI):
        moved += 85 * blip(t, 2.2 + .45 * i, .32) * mark
    for i, mark in enumerate(CROSSES):
        moved += 120 * blip(t, .8 + (i * 5 % len(CROSSES)) * .72, .22) * mark
    # a small red "active" light beside the status line
    beat = (1 - math.cos(TAU * 4 * u)) / 2
    a = (np.clip(4.5 - np.hypot(xx - 878, yy - 1034), 0, 1) * (.45 + .55 * beat)
         + spot(878, 1034, 9, 9) * .35 * beat)[..., None]
    moved += (np.float32((60, 60, 220)) - moved) * np.clip(a, 0, 1)
    motes(moved, t)
    band = np.exp(-(((xx + yy * .35) - (-600 + 3400 * u)) / 110) ** 2)[..., None]
    moved += 130 * band * TEXT
    drift(moved, t, 1)
    return np.clip(moved, 0, 255).astype(np.uint8)

BG = np.median(still[px_(300):px_(700), px_(20):px_(300)], axis=(0, 1))
GIRL = cut[..., :3] * alpha + BG * (1 - alpha)
# corners, title block and status lines
HUD = np.zeros((H, W), np.float32)
for x0, y0, x1, y1 in ((0, 0, 420, 250), (1700, 0, DW, 370), (0, 920, 320, DH),
                       (0, 480, 80, 610), (1840, 480, DW, 940), (1780, 920, DW, DH)):
    HUD[px_(y0):px_(y1), px_(x0):px_(x1)] = 1
# only the pale marks themselves, so no box shows against the plain backdrop
HUD = (HUD * ramp((still.min(axis=2) - BG.max() - 12) / 25))[..., None]

# She is drawn the way the art was made: pencil lines, then shading, then colour.
# The stages overlap and every edge is wide, so it reads as one continuous bloom.
grey = cv2.cvtColor(cut[..., :3], cv2.COLOR_BGR2GRAY)
ink = np.clip((cv2.GaussianBlur(grey, (0, 0), 2.0 * S) - grey - 4) / 22, 0, 1)
rim = cv2.morphologyEx(cut[..., 3], cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) / 255
ink = cv2.GaussianBlur(np.clip(ink + rim * .35, 0, 1) * alpha[..., 0], (0, 0), .6 * S)[..., None]
SKETCH = BG + (np.float32((200, 207, 212)) - BG) * ink * .8
SHADED = np.repeat(grey[..., None], 3, axis=2) * alpha + BG * (1 - alpha)
noise = cv2.resize(np.random.default_rng(3).random((9, 16)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
SPREAD = np.clip(np.hypot(xx - 1205, yy - 390) / 900 + .1 * (noise - .5), 0, 1.1)  # out from her face

def ease(t, start, end):
    x = min(max((t - start) / (end - start), 0), 1)
    return x * x * x * (x * (6 * x - 15) + 10)

def front(k, soft):
    return ramp((k * (1.1 + soft) - SPREAD) / soft)[..., None]

CRIMSON = np.median(still[(RED[..., 0] > .9) & (still[..., 2] > 120)], axis=0).astype(np.float32)
END = loop_frame(0).astype(np.float32)
# breaks up 8 bit banding in the slow fades
GRAIN = np.random.default_rng(9).random((H, W, 1)).astype(np.float32) - .5

def intro_frame(t):
    img = np.empty_like(still)
    img[:] = BG
    img += (still - img) * HUD * ease(t, 0, 1.4)
    img += (SKETCH - img) * front(ease(t, .2, 2.8), .55) * alpha
    img += (SHADED - img) * front(ease(t, 1.3, 3.9), .65) * alpha
    img += (GIRL - img) * front(ease(t, 2.4, 5.0), .7) * alpha
    # the lettering follows the colour in, under a faint crimson light
    p = ease(t, 3.3, 5.6)
    edge = -300 + (DW + 900) * p
    img += (still - img) * ramp((edge - xx) / 520)[..., None]
    glow = np.exp(-((xx - edge + 260) / 120) ** 2)[..., None]
    img += (CRIMSON - img) * glow * .16 * math.sin(math.pi * p)
    img += (END - img) * ease(t, 4.9, INTRO - 1 / FPS)
    if t < INTRO - 2 / FPS:
        img += GRAIN
    return np.clip(np.rint(img), 0, 255).astype(np.uint8)

def encode(path, frames, fps):
    """H.264 with one keyframe and no B-frames, as Omarchy asks, so any GPU decodes it cheaply."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
        "-r", str(fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-g", "600", "-keyint_min", "600",
        "-sc_threshold", "0", "-bf", "0", "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", "-an", str(path)],
        stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(f.tobytes())
    p.stdin.close()
    assert p.wait() == 0

if __name__ == "__main__":
    for d in ("intros", "loops"):
        (ROOT / d).mkdir(parents=True, exist_ok=True)
    encode(ROOT / "intros/solitude.mp4", (intro_frame(i / FPS) for i in range(int(INTRO * FPS))), FPS)
    encode(ROOT / "loops/solitude.mp4", (loop_frame(i / LOOP_FPS) for i in range(int(LOOP * LOOP_FPS))), LOOP_FPS)
    cv2.imwrite(str(ROOT / "solitude.jpg"), loop_frame(0), [cv2.IMWRITE_JPEG_QUALITY, 95])
