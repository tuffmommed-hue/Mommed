#!/usr/bin/env python3
"""15-second vertical Reel (1080x1920, 30fps) for "The Case of the Missing Tree Star".
Pure code: PIL draws frames, numpy synthesises the bell, ffmpeg encodes.
Drop real art into reel/assets/ to replace the stand-ins:
  assets/cover.png    -> real product cover (shown 12-15s)
  assets/artwork.png  -> promo artwork with elf/reindeer/snowman (shown 3-7s)
Run:  python3 make_reel.py   ->  reel.mp4
"""
import math, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 15
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "reel.mp4")
TMPWAV = os.path.join(HERE, "reel_audio.wav")

BLACK = os.path.join("/usr/share/fonts/opentype/inter/Inter-Black.otf")
BOLD = os.path.join("/usr/share/fonts/opentype/inter/Inter-Bold.otf")
def F(size, black=False): return ImageFont.truetype(BLACK if black else BOLD, size)

CREAM = (255, 247, 230); GOLD = (255, 205, 60); RED = (214, 40, 57)
GREEN = (24, 120, 70); DGREEN = (14, 82, 52)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def back_out(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, t0, d): return clamp((t - t0) / d)

def gradient(top, bottom):
    a = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(top)[None, None, :] * (1 - a) + np.array(bottom)[None, None, :] * a)
    arr = np.repeat(arr, W, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB")

BG = {1: gradient((10, 24, 48), (22, 70, 60)), 2: gradient((70, 14, 28), (150, 30, 40)),
      3: gradient((12, 22, 60), (40, 60, 120)), 4: gradient((18, 90, 60), (8, 40, 40))}

random.seed(7)
SNOW = [(random.random() * W, random.random() * H, random.uniform(2, 6), random.uniform(60, 160), random.random() * 6) for _ in range(70)]
def snow(img, t, alpha=200):
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, r, v, ph in SNOW:
        yy = (y + t * v) % H; xx = x + math.sin(t * 1.2 + ph) * 22
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, alpha))

def text_c(img, xy, s, font, fill=CREAM, stroke=0, stroke_fill=(0, 0, 0), anchor="mm"):
    ImageDraw.Draw(img).text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)

def caption(img, lines, y, scale=1.0, size=64):
    """lines: list of (text, alpha 0..1). Rounded dark box, bold white text."""
    lines = [(s, a) for s, a in lines if a > 0.01]
    if not lines: return
    f = F(int(size * scale), True); lh = int(size * scale * 1.25)
    wmax = max(ImageDraw.Draw(img).textlength(s, font=f) for s, _ in lines)
    bw, bh = int(wmax + 80), int(lh * len(lines) + 50)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a_box = max(a for _, a in lines)
    d.rounded_rectangle([W / 2 - bw / 2, y - bh / 2, W / 2 + bw / 2, y + bh / 2], 36, fill=(0, 0, 0, int(150 * a_box)))
    top = y - (lh * len(lines)) / 2 + lh / 2
    for i, (s, a) in enumerate(lines):
        d.text((W / 2, top + i * lh), s, font=f, fill=(255, 255, 255, int(255 * a)), anchor="mm")
    img.paste(Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB"))

def star(d, cx, cy, R, fill=GOLD, rot=-math.pi / 2):
    pts = []
    for i in range(10):
        r = R if i % 2 == 0 else R * 0.45
        a = rot + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill)

def tree(img, t, cx=540, base=1020, glow=True):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([cx - 36, base - 10, cx + 36, base + 90], fill=(100, 62, 30))
    tiers = [(base, 500, 260), (base - 190, 410, 230), (base - 360, 320, 210), (base - 510, 230, 190)]
    for i, (yb, wd, ht) in enumerate(tiers):
        d.polygon([(cx - wd / 2, yb), (cx + wd / 2, yb), (cx, yb - ht)], fill=GREEN if i % 2 == 0 else DGREEN)
    rnd = random.Random(3); cols = [(255, 70, 70), (255, 210, 70), (90, 170, 255), (255, 255, 255), (255, 120, 220)]
    for k in range(26):
        yy = rnd.uniform(base - 640, base - 30); frac = (yy - (base - 700)) / 700
        half = max(8, 230 * frac * 1.05); xx = cx + rnd.uniform(-half, half) * 0.8
        tw = 0.5 + 0.5 * math.sin(t * 5 + k)
        c = cols[k % len(cols)]; r = 9 + 3 * tw
        d.ellipse([xx - r * 2.2, yy - r * 2.2, xx + r * 2.2, yy + r * 2.2], fill=c + (int(40 * tw),))
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=c + (255,))
    return cx, base - 510 - 190  # top of tree

# ---------- characters (stand-ins; real artwork overrides) ----------
def elf(d, cx, cy, s=1.0):
    d.polygon([(cx - 70 * s, cy - 50 * s), (cx + 70 * s, cy - 50 * s), (cx + 20 * s, cy - 190 * s)], fill=(30, 150, 80))
    d.ellipse([cx + 5 * s, cy - 215 * s, cx + 45 * s, cy - 175 * s], fill=(255, 255, 255))
    d.polygon([(cx - 80 * s, cy - 10 * s), (cx - 135 * s, cy - 50 * s), (cx - 70 * s, cy + 25 * s)], fill=(250, 205, 170))
    d.polygon([(cx + 80 * s, cy - 10 * s), (cx + 135 * s, cy - 50 * s), (cx + 70 * s, cy + 25 * s)], fill=(250, 205, 170))
    d.ellipse([cx - 85 * s, cy - 80 * s, cx + 85 * s, cy + 90 * s], fill=(250, 205, 170))
    d.ellipse([cx - 38 * s, cy - 15 * s, cx - 20 * s, cy + 5 * s], fill=(40, 30, 30))
    d.ellipse([cx + 20 * s, cy - 15 * s, cx + 38 * s, cy + 5 * s], fill=(40, 30, 30))
    d.arc([cx - 35 * s, cy + 10 * s, cx + 35 * s, cy + 60 * s], 20, 160, fill=(150, 50, 50), width=int(6 * s))
    d.polygon([(cx - 90 * s, cy + 90 * s), (cx + 90 * s, cy + 90 * s), (cx + 60 * s, cy + 150 * s), (cx - 60 * s, cy + 150 * s)], fill=RED)
def reindeer(d, cx, cy, s=1.0):
    for sx in (-1, 1):
        x0 = cx + sx * 55 * s
        d.line([(x0, cy - 70 * s), (cx + sx * 95 * s, cy - 170 * s)], fill=(110, 75, 40), width=int(14 * s))
        d.line([(cx + sx * 80 * s, cy - 140 * s), (cx + sx * 30 * s, cy - 190 * s)], fill=(110, 75, 40), width=int(12 * s))
        d.line([(cx + sx * 95 * s, cy - 170 * s), (cx + sx * 130 * s, cy - 215 * s)], fill=(110, 75, 40), width=int(12 * s))
        d.ellipse([cx + sx * 95 * s - 25 * s, cy - 20 * s, cx + sx * 95 * s + 25 * s, cy + 30 * s], fill=(150, 100, 60))
    d.ellipse([cx - 80 * s, cy - 90 * s, cx + 80 * s, cy + 95 * s], fill=(160, 108, 64))
    d.ellipse([cx - 45 * s, cy + 25 * s, cx + 45 * s, cy + 100 * s], fill=(215, 170, 120))
    d.ellipse([cx - 22 * s, cy + 35 * s, cx + 22 * s, cy + 72 * s], fill=(235, 40, 50))
    d.ellipse([cx - 45 * s, cy - 25 * s, cx - 25 * s, cy - 3 * s], fill=(30, 20, 20))
    d.ellipse([cx + 25 * s, cy - 25 * s, cx + 45 * s, cy - 3 * s], fill=(30, 20, 20))
def snowman(d, cx, cy, s=1.0):
    d.ellipse([cx - 95 * s, cy + 20 * s, cx + 95 * s, cy + 210 * s], fill=(245, 250, 255))
    d.ellipse([cx - 68 * s, cy - 90 * s, cx + 68 * s, cy + 50 * s], fill=(250, 253, 255))
    d.rectangle([cx - 70 * s, cy - 110 * s, cx + 70 * s, cy - 92 * s], fill=(25, 25, 30))
    d.rectangle([cx - 42 * s, cy - 190 * s, cx + 42 * s, cy - 105 * s], fill=(25, 25, 30))
    d.ellipse([cx - 28 * s, cy - 62 * s, cx - 12 * s, cy - 46 * s], fill=(20, 20, 20))
    d.ellipse([cx + 12 * s, cy - 62 * s, cx + 28 * s, cy - 46 * s], fill=(20, 20, 20))
    d.polygon([(cx, cy - 38 * s), (cx + 62 * s, cy - 22 * s), (cx, cy - 12 * s)], fill=(255, 140, 30))
    for k in range(3): d.ellipse([cx - 9 * s, cy + 70 * s + k * 42 * s, cx + 9 * s, cy + 88 * s + k * 42 * s], fill=(30, 30, 30))
    d.rectangle([cx - 68 * s, cy + 18 * s, cx + 68 * s, cy + 40 * s], fill=RED)

def magnifier(d, cx, cy, s=1.0):
    d.line([(cx + 55 * s, cy + 55 * s), (cx + 120 * s, cy + 125 * s)], fill=(90, 60, 30), width=int(20 * s))
    d.ellipse([cx - 70 * s, cy - 70 * s, cx + 70 * s, cy + 70 * s], outline=GOLD, width=int(14 * s), fill=(255, 255, 255, 40))

# ---------- scenes ----------
def scene1(t):  # 0-3
    img = BG[1].copy(); snow(img, t)
    topx, topy = tree(img, t)
    d = ImageDraw.Draw(img, "RGBA")
    # table glow
    d.ellipse([140, 1050, 940, 1250], fill=(120, 70, 40, 255)); d.ellipse([170, 1060, 910, 1210], fill=(160, 100, 60, 255))
    star_y = topy - 6
    if t < 0.9:
        s = 1 + 0.06 * math.sin(t * 8)
        star(d, topx, star_y, 70 * s)
    elif t < 1.5:
        p = (t - 0.9) / 0.6
        star(d, topx + math.sin(p * 6) * 14, star_y - 330 * ease_out(p), 70 * (1 - 0.6 * p), fill=GOLD + (int(255 * (1 - p)),))
        for k in range(10):
            a = k / 10 * math.tau + p; r = 40 + 190 * p
            d.ellipse([topx + r * math.cos(a) - 6, star_y + r * math.sin(a) - 6, topx + r * math.cos(a) + 6, star_y + r * math.sin(a) + 6], fill=(255, 235, 150, int(255 * (1 - p))))
    else:
        pul = 0.5 + 0.5 * math.sin((t - 1.5) * 6)
        for k in range(14):  # dashed empty slot
            a0 = k / 14 * 360; d.arc([topx - 68, star_y - 68, topx + 68, star_y + 68], a0, a0 + 14, fill=(255, 255, 255, int(110 + 120 * pul)), width=6)
        text_c(img, (topx, star_y), "?", F(90, True), fill=(255, 255, 255, int(170 + 80 * pul))[:3])
    a1 = ease_out(prog(t, 0.1, 0.4)); a2 = ease_out(prog(t, 1.5, 0.4))
    caption(img, [("Christmas dinner was", a1), ("going fine…", a1), ("until the tree star vanished.", a2)] if False else
            [("Christmas dinner was going fine…", a1 * (1 if t < 1.5 else 0.55)), ("…until the tree star vanished.", a2)], 1450, size=52)
    return img

def scene2(t):  # 3-7 (t local 0..4)
    img = BG[2].copy(); snow(img, t + 3)
    art = os.path.join(ASSETS, "artwork.png")
    d = ImageDraw.Draw(img, "RGBA")
    text_c(img, (W / 2, 230), "SUSPECTS", F(84, True), fill=GOLD, stroke=4, stroke_fill=(60, 10, 20))
    if os.path.exists(art):
        a = Image.open(art).convert("RGB"); a.thumbnail((960, 1000))
        p = back_out(prog(t, 0.2, 0.5)); a = a.resize((max(1, int(a.width * p)), max(1, int(a.height * p))))
        img.paste(a, (W // 2 - a.width // 2, 800 - a.height // 2))
    else:
        cards = [("ELF", elf, 0.2), ("REINDEER", reindeer, 0.7), ("SNOWMAN", snowman, 1.2)]
        for i, (name, fn, t0) in enumerate(cards):
            p = back_out(prog(t, t0, 0.45)); cx = 205 + i * 335; cy = 640 + (1 - p) * 500
            if p <= 0.01: continue
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle([cx - 150, cy - 250, cx + 150, cy + 300], 40, fill=(255, 247, 230, 255))
            ld.rounded_rectangle([cx - 150, cy - 250, cx + 150, cy + 300], 40, outline=GOLD, width=8)
            fn(ld, cx, cy + 20, 1.0 if name != "SNOWMAN" else 0.95)
            ld.text((cx, cy + 255), name, font=F(40, True), fill=(120, 30, 40), anchor="mm")
            img.paste(Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB"))
        # magnifier sweeps across
        if t > 1.9:
            mp = prog(t, 1.9, 1.6); mx = 150 + 780 * (0.5 - 0.5 * math.cos(mp * math.pi * 1.0)); my = 1000 + 40 * math.sin(mp * 6)
            d = ImageDraw.Draw(img, "RGBA"); magnifier(d, mx, my, 1.4)
    a = ease_out(prog(t, 2.0, 0.4)); bounce = 1 + 0.04 * math.sin(t * 9)
    caption(img, [("Who do you question first?", a)], 1450, scale=bounce * 1.05, size=68)
    return img

def phone(img, t, x, y, w=420, h=760):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 60, fill=(20, 20, 26), outline=(200, 200, 215), width=6)
    sx0, sy0, sx1, sy1 = x - w / 2 + 22, y - h / 2 + 60, x + w / 2 - 22, y + h / 2 - 40
    d.rounded_rectangle([sx0, sy0, sx1, sy1], 30, fill=(250, 244, 228))
    d.text((x, sy0 + 50), "CASE FILE", font=F(40, True), fill=(120, 30, 40), anchor="mm")
    for i in range(4):
        a = ease_out(prog(t, 0.4 + i * 0.7, 0.35)); yy = sy0 + 140 + i * 130
        if a <= 0: continue
        d.rounded_rectangle([sx0 + 24, yy, sx1 - 24, yy + 100], 20, fill=(255, 255, 255), outline=(214, 40, 57), width=4)
        d.text((sx0 + 48, yy + 26), f"CLUE {i + 1}", font=F(30, True), fill=(214, 40, 57), anchor="lm")
        for k, wd in enumerate((0.8, 0.55)):  # blurred-text stand-in: grey bars, no real clues shown
            d.rounded_rectangle([sx0 + 48, yy + 52 + k * 20, sx0 + 48 + (sx1 - sx0 - 96) * wd * a, yy + 62 + k * 20], 5, fill=(190, 190, 195))
    img.paste(Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB"))

def person(d, cx, cy, up, col, label=None):
    d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=(250, 205, 170))
    d.rounded_rectangle([cx - 55, cy + 45, cx + 55, cy + 190], 40, fill=col)
    arm = 70 + 130 * up
    for sx in (-1, 1):
        d.line([(cx + sx * 50, cy + 80), (cx + sx * 85, cy + 80 - arm)], fill=col, width=30)
        d.ellipse([cx + sx * 85 - 22, cy + 80 - arm - 22, cx + sx * 85 + 22, cy + 80 - arm + 22], fill=(250, 205, 170))
    if label and up > 0.6:
        d.ellipse([cx - 34, cy - 130, cx + 34, cy - 62], fill=GOLD)
        d.text((cx, cy - 96), label, font=F(46, True), fill=(60, 20, 20), anchor="mm")

def scene3(t):  # 7-12 (local 0..5)
    img = BG[3].copy(); snow(img, t + 7, 150)
    phone(img, t, 540, 560, h=700)
    text_c(img, (540, 130), "ONE PERSON READS", F(70, True), fill=GOLD, stroke=4, stroke_fill=(10, 20, 60))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([60, 1200, 1020, 1580], fill=(120, 70, 40, 255)); d.ellipse([90, 1215, 990, 1540], fill=(165, 105, 62, 255))
    cols = [(214, 40, 57), (24, 120, 70), (60, 110, 200), (200, 120, 30), (150, 70, 160)]
    labs = ["E", "R", "S", "R", "E"]
    for i in range(5):
        up = ease_out(prog(t, 3.0 + i * 0.18, 0.4))
        cx = 160 + i * 190; person(d, cx, 1260 + (20 if i % 2 else 0), up, cols[i], labs[i])
    a3 = ease_out(prog(t, 2.6, 0.4))
    if a3 > 0: text_c(img, (540, 960), "EVERYONE VOTES", F(66, True), fill=(255, 255, 255, 255)[:3], stroke=4, stroke_fill=(10, 20, 60))
    a = back_out(prog(t, 4.0, 0.45))
    if a > 0.02:
        caption(img, [("No printer needed.", 1)], 1730, scale=1.0 * a, size=72)
    return img

def cover_standin():
    c = Image.new("RGB", (640, 860), (16, 60, 50)); d = ImageDraw.Draw(c)
    c.paste(gradient((10, 40, 70), (20, 100, 70)).resize((640, 860)), (0, 0)); d = ImageDraw.Draw(c, "RGBA")
    d.rounded_rectangle([14, 14, 626, 846], 28, outline=GOLD, width=8)
    d.text((320, 90), "A CHRISTMAS MYSTERY", font=F(34, True), fill=GOLD, anchor="mm")
    for i, (yb, wd, ht) in enumerate([(640, 340, 190), (530, 280, 170), (430, 220, 150)]):
        d.polygon([(320 - wd / 2, yb), (320 + wd / 2, yb), (320, yb - ht)], fill=GREEN if i % 2 == 0 else DGREEN)
    d.ellipse([290, 215, 350, 275], outline=(255, 255, 255, 200), width=5)
    d.text((320, 245), "?", font=F(50, True), fill=(255, 255, 255), anchor="mm")
    d.text((320, 720), "The Case of the", font=F(46, True), fill=CREAM, anchor="mm")
    d.text((320, 780), "MISSING TREE STAR", font=F(52, True), fill=GOLD, anchor="mm")
    return c

def scene4(t):  # 12-15 (local 0..3)
    img = BG[4].copy(); snow(img, t + 12)
    cp = os.path.join(ASSETS, "cover.png")
    cov = Image.open(cp).convert("RGB") if os.path.exists(cp) else cover_standin()
    cov.thumbnail((640, 860))
    p = back_out(prog(t, 0.1, 0.55)); rot = (1 - ease_out(prog(t, 0.1, 0.6))) * -12
    cw, ch = max(1, int(cov.width * p)), max(1, int(cov.height * p))
    c = cov.resize((cw, ch)).convert("RGBA")
    shadow = Image.new("RGBA", (cw + 80, ch + 80), (0, 0, 0, 0)); ImageDraw.Draw(shadow).rounded_rectangle([40, 55, cw + 40, ch + 55], 30, fill=(0, 0, 0, 140))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18)); shadow.paste(c, (40, 40), c)
    shadow = shadow.rotate(rot, expand=True, resample=Image.BICUBIC)
    img.paste(shadow, (W // 2 - shadow.width // 2, 560 - shadow.height // 2), shadow)
    a = ease_out(prog(t, 0.7, 0.4))
    if a > 0:
        d = ImageDraw.Draw(img, "RGBA")
        text_c(img, (W / 2, 1140), "The Case of the Missing Tree Star", F(50, True), fill=CREAM, stroke=3, stroke_fill=(0, 30, 20))
        pp = back_out(prog(t, 1.0, 0.45)); w2, h2 = 190 * pp, 110 * pp
        d.rounded_rectangle([W / 2 - w2 / 2, 1290 - h2 / 2, W / 2 + w2 / 2, 1290 + h2 / 2], 40, fill=GOLD)
        if pp > 0.6: text_c(img, (W / 2, 1290), "$5", F(int(84 * pp), True), fill=(60, 20, 20))
    b = ease_out(prog(t, 1.6, 0.4))
    if b > 0:
        pulse = 1 + 0.03 * math.sin(t * 8)
        caption(img, [("Link in bio", b)], 1480, scale=1.2 * pulse, size=70)
    return img

CUTS = [0, 3, 7, 12]
def frame(i):
    t = i / FPS
    if t < 3: img = scene1(t)
    elif t < 7: img = scene2(t - 3)
    elif t < 12: img = scene3(t - 7)
    else: img = scene4(t - 12)
    for c in CUTS[1:]:  # quick white flash on each cut
        f = (t - c) / 0.18
        if 0 <= f < 1:
            img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), (1 - f) * 0.7)
    return img

# ---------- audio ----------
def make_audio():
    sr = 44100; n = sr * DUR; y = np.zeros(n)
    def bell(t0, f0, gain, decay=2.2):
        i0 = int(t0 * sr); L = int(3.0 * sr); tt = np.arange(L) / sr
        s = sum(a * np.sin(2 * np.pi * f0 * m * tt) * np.exp(-tt * decay * (1 + 0.6 * k))
                for k, (m, a) in enumerate([(1, 1.0), (2.76, 0.45), (5.4, 0.25), (8.9, 0.12)]))
        s *= np.minimum(1, tt / 0.003)
        y[i0:i0 + L] += (gain * s)[: n - i0]
    bell(3.0, 1318.5, 0.55)           # main ding on first cut
    bell(7.0, 987.8, 0.22); bell(12.0, 1568, 0.25)
    for t0 in (3.3, 3.8, 4.3): bell(t0, 1760, 0.07, decay=8)       # suspect pops
    for i in range(5): bell(10.0 + i * 0.18, 1174.7 + i * 80, 0.06, decay=9)  # hands up ticks
    # soft pad underneath (Am - F - C - G, low and quiet)
    tt = np.arange(n) / sr
    for (st, dur, notes) in [(0, 3.75, (220, 261.6, 329.6)), (3.75, 3.75, (174.6, 220, 261.6)), (7.5, 3.75, (130.8, 196, 261.6)), (11.25, 3.75, (196, 246.9, 293.7))]:
        i0, i1 = int(st * sr), int((st + dur) * sr); seg = np.zeros(i1 - i0); x = tt[i0:i1] - st
        for f in notes: seg += np.sin(2 * np.pi * f * x) * 0.5
        env = np.minimum(1, x / 0.4) * np.minimum(1, (dur - x) / 0.4)
        y[i0:i1] += seg * env * 0.035
    y *= np.minimum(1, (DUR - tt) / 0.5)  # fade out
    y = np.tanh(y * 1.2) * 0.9
    pcm = (y * 32767).astype("<i2")
    with wave.open(TMPWAV, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())

def main():
    make_audio()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", TMPWAV, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-shortest", "-movflags", "+faststart", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(FPS * DUR):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); os.remove(TMPWAV)
    print("wrote", OUT)

if __name__ == "__main__":
    main()
