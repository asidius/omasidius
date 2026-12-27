# Renders the animated fastfetch art from the still art: a gentle float, music
# notes drifting up and, for On Air, a pulsing green ring. Loops seamlessly.
# Run from the repo root: python3 animate/fastfetch.py
import math, subprocess, tempfile
from PIL import Image, ImageDraw

W, H, N, FPS, S = 480, 440, 36, 12, 4
CREAM, GREEN, EDGE = (232, 222, 196), (143, 202, 92), (17, 16, 14)

def note(d, x, y, k, col):
    def pen(c, g):
        for dx in (0, 15) if k else (0,):
            d.ellipse([(x+dx-g)*S, (y-g)*S, (x+dx+9+g)*S, (y+7+g)*S], fill=c)
            d.line([((x+dx+8)*S, (y+3)*S), ((x+dx+8)*S, (y-18)*S)], fill=c, width=(2+2*g)*S)
        end = (x+23, y-18) if k else (x+14, y-11)
        d.line([((x+8)*S, (y-18)*S), (end[0]*S, end[1]*S)], fill=c, width=(4+2*g)*S)
    pen(EDGE, 2)
    pen(col, 0)

def frame(t, fig, ring):
    big = Image.new('RGBA', (W*S, H*S))
    d = ImageDraw.Draw(big)
    if ring:
        p = (1 - math.cos(2*math.pi*t)) / 2
        r, cx, cy = 196 + 3*p, W/2, H/2
        col = tuple(int(a*(.7 + .3*p)) for a in GREEN)
        d.ellipse([(cx-r)*S, (cy-r)*S, (cx+r)*S, (cy+r)*S],
                  fill=(26, 25, 22, 255), outline=col, width=int((4 + 2*p)*S))
    out = big.resize((W, H), Image.LANCZOS)
    dy = 5*math.sin(2*math.pi*t)
    moved = fig.transform((W, H), Image.AFFINE,
                          (1, 0, -(W-fig.width)/2, 0, 1, -(H-fig.height)/2 - dy), Image.BICUBIC)
    out.alpha_composite(moved)
    notes = Image.new('RGBA', (W*S, H*S))
    d = ImageDraw.Draw(notes)
    # x, y, double note, phase: each rises and shrinks in and out once a loop
    for x, y, k, ph in ((45, 130, 1, 0), (418, 340, 0, .33), (80, 80, 0, .66)):
        u = (t + ph) % 1
        a = min(1, math.sin(math.pi*u)*1.8)
        if a > .25:
            one = Image.new('RGBA', (60*S, 60*S))
            note(ImageDraw.Draw(one), 14, 36, k, (GREEN if ring else CREAM) + (255,))
            one = one.resize((int(60*S*a), int(60*S*a)), Image.LANCZOS)
            notes.alpha_composite(one, (int((x + 6*math.sin(2*math.pi*u) - 30*a)*S),
                                        int((y - 34*u + 10 - 30*a)*S)))
    out.alpha_composite(notes.resize((W, H), Image.LANCZOS))
    return out

def build(src, dest, ring):
    fig = Image.open(src).convert('RGBA')
    if ring:  # the still already has its ring, so take the figure from the main art
        fig = Image.open('fastfetch/omasidius.png').convert('RGBA')
    size = 420 if ring else 390
    fig.thumbnail((size, size), Image.LANCZOS)
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(N):
            frame(i/N, fig, ring).save(f'{tmp}/{i:02}.png')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%02d.png',
            '-filter_complex', 'split[a][b];[a]palettegen=reserve_transparent=1[p];'
            '[b][p]paletteuse=dither=bayer:bayer_scale=4:alpha_threshold=128',
            '-gifflags', '-offsetting-transdiff', '-loop', '0', dest], check=True)

build('fastfetch/omasidius.png', 'fastfetch/omasidius.gif', False)
build('on-air/omasidius.png', 'on-air/omasidius.gif', True)
