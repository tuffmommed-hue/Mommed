"""Kits & Bits - "What's inside Kits & Bits?" 32 s vertical Reel, handmade paper stop-motion look.

Characters (assets/characters/*.png, cut out from the supplied art, designs unchanged):
  Pip  - the fox who spots clues      Dot  - the robin who makes guesses
  Crumb - the gingerbread who demonstrates each game
Everything else (tree, suspects, bingo squares, scenery, room, desk, tiles) is drawn here as cut paper.
No voice. Soft original bell and paper sounds are synthesised below. Every scene reads muted.

Renderer: Python + Pillow frames piped to ffmpeg (H.264, 30 fps). Animation steps at 15 fps ("on twos")
for the stop-motion feel.
  python3 make_whats_inside.py                -> out/Kits_and_Bits_Whats_Inside.mp4 + out/first_frame.png
  python3 make_whats_inside.py preview 1 8.5  -> _preview/w_1.jpg ...
Safe area for critical content: x 80-900, y 260-1450.
"""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
W, H, FPS, DUR = 1080, 1920, 30, 32.0
STEP = 15                       # animation steps per second (stop-motion "on twos")
OUTDIR = os.path.join(HERE, "out")

# palette: warm cream, fir green, cranberry, mustard, small cobalt accents
CREAM = (246, 238, 222); PAPER = (253, 249, 240); FIR = (36, 88, 64); CRAN = (168, 34, 52)
MUST = (228, 170, 52); COBALT = (46, 88, 200); INK = (54, 42, 36); BROWN = (122, 74, 44); SKY = (236, 230, 214)

_fc = {}
def F(size, weight="Black", hand=False):
    k = (int(size), weight, hand)
    if k not in _fc:
        if hand: _fc[k] = ImageFont.truetype(os.path.join(A, "fonts", "PatrickHand.ttf"), int(size))
        else:
            f = ImageFont.truetype(os.path.join(A, "fonts", "Nunito.ttf"), int(size)); f.set_variation_by_name(weight); _fc[k] = f
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def back(x, s=1.8): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def lerp(a, b, p): return a + (b - a) * p
def hsh(*k):  # deterministic pseudo-random in [-1, 1]
    v = math.sin(sum((i + 1) * 12.9898 * x for i, x in enumerate(k)) + 78.233) * 43758.5453
    return (v - math.floor(v)) * 2 - 1

# ------------------------------------------------------------------ paper look
def grain(w, h, seed, amt=14):
    rng = np.random.default_rng(seed)
    lo = Image.fromarray((rng.random((h // 24 + 2, w // 24 + 2)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    fine = rng.normal(0, 1, (h, w))
    g = (np.asarray(lo).astype(np.float32) / 255 - 0.5) * amt * 0.9 + fine * amt * 0.35
    return g
def paper_bg(color, seed=1, fibers=True):
    g = grain(W, H, seed, 16); arr = np.array(color, np.float32)[None, None] + g[..., None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if fibers:
        d = ImageDraw.Draw(img, "RGBA"); rng = np.random.default_rng(seed + 7)
        for _ in range(260):
            x, y = rng.uniform(0, W), rng.uniform(0, H); a = rng.uniform(0, math.pi); L = rng.uniform(8, 26)
            d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=(255, 255, 255, 40) if rng.random() < .5 else (120, 90, 60, 22), width=1)
    return img

def rough(mask, amt=34, blur=2.2, seed=0):
    """make a hard mask look hand-cut: wobbly edge"""
    m = mask.filter(ImageFilter.GaussianBlur(blur)); a = np.asarray(m).astype(np.float32)
    rng = np.random.default_rng(seed); n = rng.normal(0, amt, a.shape)
    n = np.asarray(Image.fromarray(np.clip(n + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) - 128
    out = np.clip((a + n * 1.6 - 128) * 4 + 128, 0, 255)
    return Image.fromarray(out.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))

def cutout(w, h, draw_fn, seed=0, tex=12, edge=True):
    """draw_fn(draw) paints RGBA shapes; result gets paper grain + hand-cut edges"""
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(lay))
    rgb = np.asarray(lay.convert("RGB")).astype(np.float32) + grain(w, h, seed + 3, tex)[..., None]
    al = lay.getchannel("A")
    if edge: al = Image.fromarray(np.minimum(np.asarray(rough(al, seed=seed)), np.asarray(al.filter(ImageFilter.MaxFilter(3)))))
    out = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA"); out.putalpha(al)
    return out

def put(img, el, cx, cy, scale=1.0, rot=0.0, key=0, boil=True, shadow=True, anchor="center", alpha=1.0, sh_off=(7, 11)):
    """paste a paper element with drop shadow and stop-motion jitter ("boil")"""
    if scale <= 0.01 or alpha <= 0.01: return
    s = STEP_NOW[0]
    if boil and BOIL_ON[0]:
        cx += 1.6 * hsh(key, s, 1); cy += 1.6 * hsh(key, s, 2); rot += 0.45 * hsh(key, s, 3)
    e = el if scale == 1 else el.resize((max(1, int(el.width * scale)), max(1, int(el.height * scale))), Image.LANCZOS)
    if rot: e = e.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: e = e.copy(); e.putalpha(e.getchannel("A").point(lambda v: int(v * alpha)))
    x = cx - e.width / 2; y = cy - e.height / 2 if anchor == "center" else cy - e.height
    if shadow:
        sh = Image.new("RGBA", e.size, (60, 36, 20, 0)); sh.putalpha(e.getchannel("A").point(lambda v: int(v * 0.32)).filter(ImageFilter.GaussianBlur(6)))
        img.paste(sh, (int(x + sh_off[0]), int(y + sh_off[1])), sh)
    img.paste(e, (int(x), int(y)), e)

# ------------------------------------------------------------------ characters
CH = {n: Image.open(os.path.join(A, "characters", n + ".png")).convert("RGBA") for n in ("pip", "dot", "crumb")}
for n in CH: CH[n] = CH[n].crop(CH[n].getbbox())
_chs = {}
def char(name, height):
    k = (name, int(height))
    if k not in _chs:
        im = CH[name]; _chs[k] = im.resize((int(im.width * height / im.height), int(height)), Image.LANCZOS)
    return _chs[k]
def put_char(img, name, cx, bottom, height, rot=0.0, key=0, alpha=1.0, squash=0.0):
    c = char(name, height)
    if squash: c = c.resize((int(c.width * (1 + squash * 0.5)), int(c.height * (1 - squash))), Image.LANCZOS)
    put(img, c, cx, bottom, 1.0, rot, key=key, anchor="bottom", alpha=alpha, sh_off=(10, 6))

# ------------------------------------------------------------------ text: same rounded font, same banner + price label everywhere
TEXT_CX = 490                      # centre of the safe area (x 80-900)
def banner(img, lines, cy, size=68, p=1.0, key=50, color=FIR, parts=None):
    """cream paper strip with big rounded text. parts: list of str or ('arrow',) for drawn arrows"""
    if p <= 0.01: return
    f = F(size); dd = ImageDraw.Draw(Image.new("L", (1, 1)))
    rows = parts if parts else [[s] for s in lines]
    def rw(row): return sum(dd.textlength(s, font=f) if isinstance(s, str) else size * 1.0 for s in row) + 14 * (len(row) - 1)
    bw = int(max(rw(r) for r in rows) + 90); lh = int(size * 1.22); bh = int(len(rows) * lh + 50)
    def dr(d):
        d.rounded_rectangle([8, 8, bw - 8, bh - 8], 30, fill=PAPER)
        for k, row in enumerate(rows):
            x = (bw - rw(row)) / 2; y = 25 + k * lh + lh / 2
            for s in row:
                if isinstance(s, str): d.text((x, y), s, font=f, fill=color, anchor="lm"); x += dd.textlength(s, font=f) + 14
                else:
                    a = size * 0.9; d.line([(x + 4, y), (x + a - 10, y)], fill=CRAN, width=int(size * 0.14))
                    d.polygon([(x + a, y), (x + a - size * 0.32, y - size * 0.24), (x + a - size * 0.32, y + size * 0.24)], fill=CRAN); x += size + 14
    el = cutout(bw, bh, dr, seed=key, tex=8)
    put(img, el, TEXT_CX, cy, back(p, 1.4), key=key, shadow=True)

LABEL_Y = 1392                     # price label: same place, same size in every shot
LABEL_SIZE = 38
def price_label(img, text, p=1.0, key=70):
    if p <= 0.01: return
    f = F(LABEL_SIZE); tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f)
    bw, bh = int(tw + 76), 88
    def dr(d):
        d.rounded_rectangle([6, 6, bw - 6, bh - 6], 40, fill=CRAN)
        d.rounded_rectangle([14, 14, bw - 14, bh - 14], 34, outline=(232, 190, 120), width=2)
        d.text((bw / 2, bh / 2 + 1), text, font=f, fill=PAPER, anchor="mm")
    put(img, cutout(bw, bh, dr, seed=key, tex=8), TEXT_CX, LABEL_Y, back(p, 1.3), key=key)

# ------------------------------------------------------------------ props (all cut paper)
def star_pts(cx, cy, R, r=None, rot=-math.pi / 2):
    r = r or R * 0.45
    return [(cx + (R if k % 2 == 0 else r) * math.cos(rot + k * math.pi / 5), cy + (R if k % 2 == 0 else r) * math.sin(rot + k * math.pi / 5)) for k in range(10)]

def make_tree(w=460, h=720):
    def dr(d):
        d.rectangle([w / 2 - 34, h - 150, w / 2 + 34, h - 70], fill=BROWN)
        d.polygon([(w / 2 - 95, h - 85), (w / 2 + 95, h - 85), (w / 2 + 75, h - 4), (w / 2 - 75, h - 4)], fill=CRAN)
        for k, (yt, yb, hw) in enumerate([(150, 330, 120), (240, 470, 170), (350, 600, 220)]):
            col = FIR if k % 2 == 0 else (46, 104, 76)
            d.polygon([(w / 2, yt), (w / 2 + hw, yb), (w / 2 - hw, yb)], fill=col)
        d.line([(w / 2 - 150, 520), (w / 2 + 120, 470)], fill=MUST, width=8); d.line([(w / 2 - 110, 400), (w / 2 + 95, 360)], fill=MUST, width=7)
        for (x, y, c) in [(-70, 300, CRAN), (60, 420, COBALT), (-120, 540, MUST), (110, 560, CRAN), (-20, 470, MUST), (20, 250, COBALT), (-60, 410, CRAN)]:
            d.ellipse([w / 2 + x - 17, y - 17, w / 2 + x + 17, y + 17], fill=c)
    return cutout(w, h, dr, seed=11)
TREE = make_tree()
def dashed_star(img, cx, cy, R, step):
    d = ImageDraw.Draw(img); pts = star_pts(cx, cy, R)
    for k in range(10):
        a, b = pts[k], pts[(k + 1) % 10]
        for s in range(0, 8, 2):
            t0, t1 = s / 8, (s + 1) / 8
            d.line([(lerp(a[0], b[0], t0), lerp(a[1], b[1], t0)), (lerp(a[0], b[0], t1), lerp(a[1], b[1], t1))], fill=MUST, width=6)
    d.text((cx, cy + 4 + 2 * hsh(step, 9)), "?", font=F(int(R * 0.9)), fill=CRAN, anchor="mm")

def suspect_card(kind):
    w, h = 220, 262
    def dr(d):
        d.rounded_rectangle([4, 4, w - 4, h - 4], 24, fill=PAPER, outline=(222, 206, 180), width=3)
        cx, cy = w / 2, 108
        if kind == "elf":
            d.polygon([(cx - 70, cy - 4), (cx - 98, cy - 40), (cx - 54, cy - 24)], fill=(240, 196, 156))
            d.polygon([(cx + 70, cy - 4), (cx + 98, cy - 40), (cx + 54, cy - 24)], fill=(240, 196, 156))
            d.ellipse([cx - 62, cy - 50, cx + 62, cy + 66], fill=(244, 204, 166))
            d.polygon([(cx - 70, cy - 28), (cx + 70, cy - 28), (cx + 30, cy - 104)], fill=FIR); d.ellipse([cx + 18, cy - 118, cx + 44, cy - 92], fill=MUST)
            d.rectangle([cx - 72, cy - 40, cx + 72, cy - 20], fill=CRAN)
            for ex in (-24, 24): d.ellipse([cx + ex - 8, cy - 2, cx + ex + 8, cy + 14], fill=INK)
            d.arc([cx - 26, cy + 8, cx + 26, cy + 44], 20, 160, fill=INK, width=5); d.ellipse([cx - 52, cy + 16, cx - 34, cy + 32], fill=(236, 150, 140)); d.ellipse([cx + 34, cy + 16, cx + 52, cy + 32], fill=(236, 150, 140))
            label = "Elf"
        elif kind == "reindeer":
            for sgn in (-1, 1):
                x0 = cx + sgn * 36; d.line([(x0, cy - 40), (x0 + sgn * 26, cy - 100)], fill=BROWN, width=11)
                d.line([(x0 + sgn * 14, cy - 70), (x0 + sgn * 50, cy - 82)], fill=BROWN, width=9); d.line([(x0 + sgn * 22, cy - 92), (x0 + sgn * 6, cy - 118)], fill=BROWN, width=8)
                d.ellipse([cx + sgn * 62 - 20, cy - 40, cx + sgn * 62 + 20, cy - 6], fill=(150, 96, 60))
            d.ellipse([cx - 54, cy - 52, cx + 54, cy + 70], fill=(160, 104, 64)); d.ellipse([cx - 32, cy + 16, cx + 32, cy + 70], fill=(214, 176, 132))
            d.ellipse([cx - 15, cy + 30, cx + 15, cy + 58], fill=CRAN)
            for ex in (-24, 24): d.ellipse([cx + ex - 8, cy - 8, cx + ex + 8, cy + 8], fill=INK)
            label = "Reindeer"
        else:
            d.ellipse([cx - 58, cy - 8, cx + 58, cy + 96], fill=(252, 252, 248), outline=(214, 214, 220), width=3)
            d.ellipse([cx - 44, cy - 78, cx + 44, cy + 4], fill=(252, 252, 248), outline=(214, 214, 220), width=3)
            d.rectangle([cx - 46, cy - 92, cx + 46, cy - 76], fill=INK); d.rectangle([cx - 30, cy - 136, cx + 30, cy - 90], fill=INK); d.rectangle([cx - 30, cy - 104, cx + 30, cy - 94], fill=CRAN)
            for ex in (-16, 16): d.ellipse([cx + ex - 6, cy - 50, cx + ex + 6, cy - 38], fill=INK)
            d.polygon([(cx - 4, cy - 30), (cx + 4, cy - 20), (cx + 40, cy - 22)], fill=(234, 128, 40))
            d.rectangle([cx - 44, cy - 8, cx + 44, cy + 4], fill=CRAN)
            for by in (26, 52): d.ellipse([cx - 6, cy + by, cx + 6, cy + by + 12], fill=INK)
            label = "Snowman"
        d.text((w / 2, h - 36), label, font=F(32), fill=INK, anchor="mm")
    return cutout(w, h, dr, seed=hash(kind) % 1000)
CARDS = [suspect_card(k) for k in ("elf", "reindeer", "snowman")]

def make_box():
    w, h = 230, 170
    def dr(d):
        d.polygon([(10, 40), (w - 10, 40), (w - 22, h - 6), (22, h - 6)], fill=MUST)
        d.rectangle([4, 26, w - 4, 52], fill=(240, 190, 80)); d.rounded_rectangle([60, 32, w - 60, 44], 6, fill=INK)
        d.text((w / 2, 108), "VOTES", font=F(36), fill=CRAN, anchor="mm")
    return cutout(w, h, dr, seed=21)
BOX = make_box()
def make_slip():
    def dr(d):
        d.rectangle([4, 4, 106, 76], fill=PAPER, outline=(210, 200, 180), width=2)
        d.line([(30, 42), (48, 58), (80, 22)], fill=COBALT, width=8)
    return cutout(110, 80, dr, seed=22)
SLIP = make_slip()

# bingo squares
def bingo_icon(kind, s=200):
    def dr(d):
        d.rounded_rectangle([4, 4, s - 4, s - 4], 26, fill=PAPER, outline=(222, 206, 180), width=4)
        c = s / 2
        if kind == "bell":
            d.polygon([(c - 54, c + 40), (c + 54, c + 40), (c + 40, c - 20), (c, c - 56), (c - 40, c - 20)], fill=MUST)
            d.ellipse([c - 40, c - 66, c + 40, c + 0], fill=MUST); d.ellipse([c - 14, c + 34, c + 14, c + 62], fill=BROWN); d.ellipse([c - 10, c - 82, c + 10, c - 62], fill=CRAN)
        elif kind == "stocking":
            d.polygon([(c - 34, c - 50), (c + 22, c - 50), (c + 22, c + 22), (c + 56, c + 40), (c + 40, c + 74), (c - 20, c + 60), (c - 34, c + 30)], fill=CRAN)
            d.rounded_rectangle([c - 44, c - 76, c + 32, c - 44], 10, fill=(252, 252, 248))
        else:
            d.polygon([(c, c - 78), (c + 60, c + 40), (c - 60, c + 40)], fill=FIR); d.rectangle([c - 12, c + 40, c + 12, c + 70], fill=BROWN)
            d.polygon(star_pts(c, c - 78, 18), fill=MUST)
    return cutout(s, s, dr, seed=hash(kind) % 997)
BINGO = [bingo_icon(k) for k in ("bell", "stocking", "tree")]
def stamp():
    def dr(d): d.ellipse([6, 6, 174, 174], fill=COBALT + (70,)); d.ellipse([10, 10, 170, 170], outline=COBALT + (235,), width=12)
    return cutout(180, 180, dr, seed=31, edge=False)
STAMP = stamp()
def make_word(text, size, fill, outline=None, seed=40, pad=40):
    f = F(size); tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f)
    w, h = int(tw + pad * 2), int(size * 1.4 + pad)
    def dr(d):
        d.rounded_rectangle([6, 6, w - 6, h - 6], 30, fill=MUST)
        d.text((w / 2, h / 2), text, font=f, fill=fill, anchor="mm")
    return cutout(w, h, dr, seed=seed)
BINGO_WORD = make_word("BINGO!", 100, CRAN, seed=41)

# road trip scenery
def scenery_strip():
    w, h = 3000, 680; im = Image.new("RGBA", (w, h), SKY + (255,)); d = ImageDraw.Draw(im)
    d.ellipse([2300, 60, 2420, 180], fill=MUST)
    pts = [(x, 300 + 40 * math.sin(x / 260) + 25 * math.sin(x / 97)) for x in range(0, w + 20, 20)]
    d.polygon(pts + [(w, h), (0, h)], fill=(170, 196, 170))
    pts = [(x, 420 + 30 * math.sin(x / 180 + 1) + 14 * math.sin(x / 61)) for x in range(0, w + 20, 20)]
    d.polygon(pts + [(w, h), (0, h)], fill=(108, 160, 120))
    rng = np.random.default_rng(5)
    for k in range(34):  # snowy trees and red cottages
        x = 40 + k * 88 + rng.uniform(-20, 20); y = 470 + rng.uniform(-10, 30)
        if k % 5 == 2:
            d.rectangle([x - 40, y - 60, x + 40, y + 10], fill=CRAN); d.polygon([(x - 50, y - 60), (x + 50, y - 60), (x, y - 110)], fill=(250, 250, 246))
            d.rectangle([x - 12, y - 30, x + 12, y + 10], fill=MUST)
        else:
            s = rng.uniform(0.8, 1.2)
            d.polygon([(x, y - 130 * s), (x + 46 * s, y), (x - 46 * s, y)], fill=FIR); d.polygon([(x, y - 130 * s), (x + 18 * s, y - 80 * s), (x - 18 * s, y - 80 * s)], fill=(250, 250, 246))
            if rng.random() < 0.45: d.ellipse([x - 10, y - 50, x + 10, y - 30], fill=CRAN)  # red baubles help hide the cane
    d.rectangle([0, 560, w, h], fill=(250, 250, 246))
    for x in range(0, w, 70): d.rectangle([x, 520, x + 14, 600], fill=BROWN)
    d.rectangle([0, 540, w, 552], fill=BROWN)
    return im
SCENE3 = scenery_strip()
def candy_cane(size=96):
    s = size * 4; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    path = [(s * 0.6, s * 0.95)] + [(s * 0.6, s * 0.95 - (s * 0.6) * k / 20) for k in range(1, 21)]
    cx, cy, r = s * 0.42, s * 0.35, s * 0.18
    path += [(cx + r * math.cos(a), cy - r * math.sin(a)) for a in np.linspace(0, math.pi, 20)]
    wdt = int(s * 0.12)
    for k in range(len(path) - 1):
        col = CRAN if (k // 3) % 2 == 0 else (252, 252, 248)
        d.line([path[k], path[k + 1]], fill=col, width=wdt)
        d.ellipse([path[k][0] - wdt / 2, path[k][1] - wdt / 2, path[k][0] + wdt / 2, path[k][1] + wdt / 2], fill=col)
    return im.resize((size, size), Image.LANCZOS)
CANE = candy_cane(90)

# gift hunt props
def make_room_props():
    out = {}
    def mantel(d): d.rectangle([0, 0, 640, 46], fill=BROWN); d.rectangle([20, 46, 620, 60], fill=(96, 56, 32))
    out["mantel"] = cutout(640, 60, mantel, seed=51)
    def fire(d):
        d.rectangle([0, 0, 520, 440], fill=CRAN)
        for r in range(0, 440, 44):
            for c in range(0 if (r // 44) % 2 == 0 else -40, 520, 80): d.rectangle([c + 3, r + 3, c + 77, r + 41], outline=(140, 26, 42), width=3)
        d.rounded_rectangle([110, 140, 410, 440], 120, fill=(52, 36, 30)); d.polygon([(200, 440), (260, 290), (320, 440)], fill=MUST); d.polygon([(230, 440), (262, 350), (290, 440)], fill=(240, 120, 50))
    out["fire"] = cutout(520, 440, fire, seed=52)
    def stocking(d):
        d.polygon([(30, 50), (130, 50), (130, 200), (196, 240), (170, 300), (60, 270), (30, 210)], fill=CRAN); d.rounded_rectangle([14, 6, 146, 62], 14, fill=(252, 252, 248))
    out["stocking"] = cutout(210, 310, stocking, seed=53)
    def env(d):
        d.rectangle([4, 4, 176, 116], fill=PAPER, outline=(205, 190, 165), width=3); d.line([(4, 4), (90, 70), (176, 4)], fill=(205, 190, 165), width=4)
        d.ellipse([74, 54, 106, 86], fill=CRAN)
    out["env"] = cutout(180, 120, env, seed=54)
    def chair(d):
        d.rounded_rectangle([30, 0, 290, 230], 50, fill=MUST); d.rounded_rectangle([0, 150, 70, 330], 30, fill=(214, 150, 40)); d.rounded_rectangle([250, 150, 320, 330], 30, fill=(214, 150, 40))
        d.rounded_rectangle([40, 200, 280, 320], 26, fill=(236, 186, 70)); d.rectangle([40, 320, 60, 370], fill=BROWN); d.rectangle([260, 320, 280, 370], fill=BROWN)
    out["chair"] = cutout(320, 370, chair, seed=55)
    def present(d):
        d.rectangle([10, 60, 190, 200], fill=COBALT); d.rectangle([88, 60, 112, 200], fill=MUST); d.rectangle([0, 40, 200, 80], fill=(60, 104, 216)); d.rectangle([88, 40, 112, 80], fill=MUST)
        d.ellipse([46, 6, 100, 50], outline=MUST, width=12); d.ellipse([100, 6, 154, 50], outline=MUST, width=12)
    out["present"] = cutout(200, 200, present, seed=56)
    def spark(d): d.polygon(star_pts(40, 40, 38, 14), fill=MUST)
    out["spark"] = cutout(80, 80, spark, seed=57)
    return out
ROOM = make_room_props()

# school desk props
def make_sheet():
    w, h = 800, 520
    def dr(d):
        d.rectangle([0, 0, w, h], fill=(252, 252, 248))
        for y in range(90, h, 70): d.line([(30, y), (w - 30, y)], fill=(208, 222, 240), width=2)
        d.line([(80, 0), (80, h)], fill=(236, 170, 170), width=2)
    return cutout(w, h, dr, seed=61, tex=6)
SHEET = make_sheet()
def make_pen():
    def dr(d):
        d.polygon([(0, 30), (40, 12), (40, 48)], fill=(230, 200, 150)); d.polygon([(0, 30), (12, 25), (12, 35)], fill=INK)
        d.rounded_rectangle([38, 10, 300, 50], 14, fill=COBALT); d.rectangle([250, 10, 266, 50], fill=MUST)
    return cutout(300, 60, dr, seed=62)
PEN = make_pen()

def tile(title, price, col, txt=PAPER, seed=0):
    w, h = 256, 236
    def dr(d):
        d.rounded_rectangle([4, 4, w - 4, h - 4], 24, fill=col)
        f = F(30); words = title.split(); lines = []; cur = ""
        for wd in words:
            if d.textlength((cur + " " + wd).strip(), font=f) > w - 40: lines.append(cur); cur = wd
            else: cur = (cur + " " + wd).strip()
        lines.append(cur); y0 = 96 - (len(lines) - 1) * 19
        for k, ln in enumerate(lines): d.text((w / 2, y0 + k * 38), ln, font=f, fill=txt, anchor="mm")
        d.rounded_rectangle([w / 2 - 52, h - 66, w / 2 + 52, h - 18], 24, fill=PAPER); d.text((w / 2, h - 42), price, font=F(32), fill=CRAN, anchor="mm")
    return cutout(w, h, dr, seed=seed)
TILES = [tile("The Case of the Missing Tree Star", "$5", CRAN, seed=71), tile("10-Minute Christmas Party Kit", "$9", FIR, seed=72),
         tile("Christmas Road Trip Activity Pack", "$4", COBALT, seed=73), tile("Christmas Morning Gift Hunt", "$4", MUST, txt=INK, seed=74),
         tile("7-Day School Reset Kit", "$6", (96, 64, 48), seed=75)]

# ------------------------------------------------------------------ backgrounds
BG_CREAM = paper_bg(CREAM, 1)
def with_table(bg, col=(214, 186, 150), y=1180):
    im = bg.copy(); d = ImageDraw.Draw(im); d.rectangle([0, y, W, H], fill=col)
    g = grain(W, H - y, 9, 12); a = np.asarray(im).astype(np.float32); a[y:] += g[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
BG1 = with_table(BG_CREAM); BG2 = with_table(paper_bg((242, 232, 214), 2), (190, 60, 70)); BG4 = with_table(paper_bg((240, 226, 204), 4), (150, 104, 70), 1200)
def desk_bg():
    im = paper_bg((196, 146, 92), 5, fibers=False); d = ImageDraw.Draw(im, "RGBA"); rng = np.random.default_rng(3)
    for k in range(70):
        y = rng.uniform(0, H); d.line([(0, y), (W, y + rng.uniform(-30, 30))], fill=(150, 100, 60, 60), width=int(rng.uniform(1, 4)))
    return im
BG5 = desk_bg()
def car_bg():
    im = paper_bg((58, 74, 66), 6, fibers=False); return im
BG3 = car_bg()

# ------------------------------------------------------------------ scenes (u = local seconds)
def s1(u):
    img = BG1.copy()
    if u < 2.3:  # tree with an empty top, Pip slides in with his glass
        put(img, TREE, 650, 1215, 1.0, key=1, anchor="bottom")
        dashed_star(img, 650, 548, 58, STEP_NOW[0])
        px = lerp(-260, 230, eo((u - 0.4) / 0.6)); put_char(img, "pip", px, 1330, 520, rot=2 * math.sin(u * 3), key=2)
        if u > 2.0: pass
    else:
        b = eo((u - 2.3) / 0.45)
        if b < 1:
            put(img, TREE, lerp(650, 1300, b), 1215, 1.0, key=1, anchor="bottom"); dashed_star(img, lerp(650, 1300, b), 548, 58, STEP_NOW[0])
        for k, cx in enumerate((230, 490, 750)):
            put(img, CARDS[k], cx, 650, back((u - 2.45 - 0.18 * k) / 0.3), rot=(-3, 1.5, 3)[k], key=10 + k)
        put_char(img, "pip", lerp(230, 165, b), 1340, lerp(520, 330, b), key=2)
        put(img, BOX, 500, 1340, 1.0 * back((u - 2.6) / 0.3), key=15, anchor="bottom")
        # Dot hops from suspect to suspect (pointing with a lean)
        hops = [(3.0, 230), (3.65, 490), (4.3, 750), (4.95, 490)]
        dx = lerp(1250, 230, eo((u - 2.7) / 0.35)); lean = 0; jump = 0
        for k, (t0, x) in enumerate(hops):
            if u >= t0:
                q = clamp((u - t0) / 0.3); dx = lerp(hops[k - 1][1], x, eio(q)) if k else x; jump = math.sin(math.pi * q) * 70; lean = 8 * math.sin(math.pi * q)
        put_char(img, "dot", dx, 975 - jump, 185, rot=-lean, key=3)
        # Crumb drops a paper vote (no answer shown)
        cx = lerp(1300, 800, eo((u - 3.9) / 0.45)); put_char(img, "crumb", cx, 1340, 400, key=4)
        if 4.6 <= u < 5.25:
            q = (u - 4.6) / 0.65; sx = lerp(700, 500, q); sy = lerp(1050, 1185, q) - 120 * math.sin(math.pi * q)
            put(img, SLIP, sx, sy, 1.0 - 0.3 * q, rot=lerp(-20, 0, q), key=16)
    if u < 5.2: banner(img, ["The tree star is gone.", "Who moved it?"], 350, 64, p=1.0 if u > 0 else 1.0, key=51)
    else: banner(img, ["One phone.", "Everyone votes."], 350, 70, p=(u - 5.2) / 0.3, key=52)
    price_label(img, "Missing Tree Star · $5", (u - 0.25) / 0.3)
    return img

def s2(u):
    img = BG2.copy()
    banner(img, ["Three in a row wins!"], 340, 64, p=(u - 0.05) / 0.3, key=53)
    marks = [1.0, 1.7, 2.4]
    for k, cx in enumerate((245, 490, 735)):
        pop = 1 + 0.16 * math.sin(math.pi * clamp((u - marks[k]) / 0.3)) if u >= marks[k] else 1
        put(img, BINGO[k], cx, 650, 1.1 * pop * back((u - 0.2 - 0.12 * k) / 0.3), key=20 + k)
        if u >= marks[k]: put(img, STAMP, cx, 650, 1.05 * back((u - marks[k]) / 0.22, 2.4), key=24 + k, shadow=False)
    # Crumb hops under each square to mark it
    pos = 245
    for k, t0 in enumerate(marks):
        if u >= t0 - 0.35: pos = lerp((245, 245, 490)[k], (245, 490, 735)[k], eio((u - t0 + 0.35) / 0.3))
    hop = max([math.sin(math.pi * clamp((u - t0 + 0.12) / 0.3)) for t0 in marks] + [0]) * 70
    cx = lerp(-200, pos, eo((u - 0.15) / 0.45)); put_char(img, "crumb", cx, 1340 - hop, 380, key=4)
    if u >= 3.0:  # BINGO!
        q = (u - 3.0) / 0.35; put(img, BINGO_WORD, TEXT_CX, 868, back(q, 2.2), rot=-6 + 2 * math.sin(u * 6), key=27)
        for k in range(26):  # paper confetti
            x = 120 + (k * 137) % 780; y = 520 + ((u - 3.0) * (260 + 60 * (k % 4))) + 40 * math.sin(k + u * 3)
            if y < 1330:
                d = ImageDraw.Draw(img); c = (CRAN, MUST, COBALT, FIR)[k % 4]; a = (u * 3 + k) % math.pi
                d.polygon([(x + 14 * math.cos(a), y + 6 * math.sin(a)), (x - 14 * math.cos(a), y - 6 * math.sin(a)), (x - 10 * math.cos(a), y + 10), (x + 10 * math.cos(a), y + 10)], fill=c)
        put_char(img, "pip", 150, 1340 - 40 * abs(math.sin((u - 3) * 5)), 300, key=2, alpha=eo((u - 3.05) / 0.2))
        put_char(img, "dot", 335, 1340 - 40 * abs(math.sin((u - 3) * 5 + 1)), 170, key=3, alpha=eo((u - 3.1) / 0.2))
    price_label(img, "Christmas Party Kit · $9", (u - 0.25) / 0.3)
    return img

def s3(u):
    img = BG3.copy()
    wx0, wy0, wx1, wy1 = 110, 470, 870, 1150
    # scenery slides past, then stops for the search
    dist = 900 * eo(u / 1.8) + 300 * clamp(u / 1.8)
    view = SCENE3.crop((int(dist), 0, int(dist) + (wx1 - wx0), wy1 - wy0)).convert("RGB")
    cane_x = 1680 - dist + wx0; cane_y = wy0 + 430
    v = Image.new("RGB", (wx1 - wx0, wy1 - wy0)); v.paste(view)
    vv = Image.new("RGBA", v.size); vv.paste(v)
    vv.paste(CANE, (int(cane_x - wx0 - 45), int(cane_y - wy0 - 70)), CANE)
    m = Image.new("L", v.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, v.width, v.height], 80, fill=255)
    img.paste(vv.convert("RGB"), (wx0, wy0), m)
    # window frame (paper)
    def frame(d):
        d.rounded_rectangle([0, 0, 840, 760], 110, fill=(214, 200, 176)); d.rounded_rectangle([40, 40, 800, 720], 80, fill=(0, 0, 0, 0))
    fr = cutout(840, 760, frame, seed=81); put(img, fr, (wx0 + wx1) / 2, (wy0 + wy1) / 2, 1.0, key=30, shadow=True)
    ImageDraw.Draw(img).rounded_rectangle([60, 1250, 1020, 1300], 20, fill=(44, 56, 50))
    banner(img, ["Spot the candy cane!"], 345, 64, p=(u - 0.25) / 0.3, key=54)
    if u >= 3.6:  # Pip finds it
        put_char(img, "pip", lerp(-250, 210, eo((u - 3.6) / 0.4)), 1345, 420, key=2)
        q = clamp((u - 3.9) / 0.5); d = ImageDraw.Draw(img)
        if q > 0:
            r = 74; pts = [(cane_x + (r + 4 * math.sin(a * 3)) * math.cos(a), cane_y - 25 + (r * 0.95) * math.sin(a)) for a in np.linspace(-0.6, -0.6 + 2 * math.pi * 1.08 * q, 60)]
            d.line(pts, fill=COBALT, width=12, joint="curve")
    price_label(img, "Christmas Road Trip Activity Pack · $4", (u - 0.25) / 0.3)
    return img

def s4(u):
    img = BG4.copy()
    put(img, ROOM["fire"], 360, 1200, 1.0, key=40, anchor="bottom")
    put(img, ROOM["mantel"], 360, 760, 1.0, key=41, anchor="bottom")
    put(img, ROOM["stocking"], 250, 770, 1.0, rot=2 * math.sin(u * 2), key=42, anchor="center" if False else "center")
    # envelope by the stocking: peeks, then Dot finds it
    ey = 860 if u < 1.2 else lerp(860, 800, eo((u - 1.2) / 0.3)); er = -14 + (8 * math.sin(u * 18) if 1.0 < u < 1.4 else 0)
    put(img, ROOM["env"], 400, ey, 1.0, rot=er, key=43)
    put_char(img, "dot", lerp(-200, 470, eo((u - 0.3) / 0.5)), 712, 200, key=3)
    if u > 1.2:
        ImageDraw.Draw(img).text((540, 470 - 10 * eo((u - 1.2) / 0.2)), "!", font=F(90), fill=CRAN, anchor="mm")
    # paper trail to the chair
    q = clamp((u - 1.7) / 0.8); d = ImageDraw.Draw(img)
    for k in range(int(10 * q)):
        x = lerp(450, 760, k / 9); y = 940 + 220 * (k / 9) + 30 * math.sin(k * 1.3)
        d.ellipse([x - 12, y - 8, x + 12, y + 8], fill=COBALT)
    put(img, ROOM["chair"], 800, 1300, 1.0, key=44, anchor="bottom")
    if u >= 2.9:
        pq = eo((u - 2.9) / 0.35); put(img, ROOM["present"], lerp(860, 660, pq), 1300 - 60 * math.sin(math.pi * clamp((u - 3.25) / 0.3)), 1.0, key=45, anchor="bottom")
        for k, (sx, sy) in enumerate([(560, 1060), (760, 1020), (690, 960)]):
            put(img, ROOM["spark"], sx, sy, back((u - 3.2 - 0.1 * k) / 0.25) * (0.8 + 0.2 * math.sin(u * 8 + k)), key=46 + k, shadow=False)
    put_char(img, "crumb", lerp(1300, 900, eo((u - 2.3) / 0.45)), 1340, 380, key=4)
    banner(img, ["Follow the clues", "to the gifts."], 350, 64, p=(u - 0.2) / 0.3, key=55)
    price_label(img, "Christmas Morning Gift Hunt · $4", (u - 0.25) / 0.3)
    return img

EQ = "24 g ÷ 8 cm³ = 3"
def s5(u):
    img = BG5.copy()
    sheet = SHEET.copy(); d = ImageDraw.Draw(sheet); f = F(80, hand=True)
    d.text((92, 260), EQ, font=f, fill=INK, anchor="lm"); x3 = 92 + d.textlength(EQ, font=f)
    unit = "g/cm³"; wfull = d.textlength(" " + unit, font=f)
    q = clamp((u - 2.1) / 0.9)
    if q > 0:
        lay = Image.new("RGBA", sheet.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((x3 + d.textlength(" ", font=f), 260), unit, font=f, fill=CRAN, anchor="lm")
        mk = Image.new("L", sheet.size, 0); ImageDraw.Draw(mk).rectangle([x3, 0, x3 + wfull * q + 4, sheet.height], fill=255)
        sheet.paste(lay, (0, 0), ImageChops.multiply(lay.getchannel("A"), mk))
    c = clamp((u - 1.4) / 0.5)  # Pip circles the missing unit
    if c > 0:
        cx, cy, rx, ry = x3 + wfull / 2 + 14, 262, wfull / 2 + 8, 70
        pts = [(cx + rx * math.cos(a), cy + ry * math.sin(a) + 3 * math.sin(a * 5)) for a in np.linspace(-2.4, -2.4 + 2 * math.pi * 1.06 * c, 70)]
        d.line(pts, fill=COBALT, width=9, joint="curve")
    scx, scy = 490, 790
    put(img, sheet, scx, scy, 0.98, rot=-2.5, key=60, sh_off=(10, 16))
    if 2.0 <= u < 3.2:  # pen writes the unit
        px = scx - 0.98 * 400 + 0.98 * (x3 + wfull * q); py = scy - 0.98 * 260 + 0.98 * 262 + 10 * math.sin(u * 30)
        put(img, PEN, px + 140, py - 30, 1.0, rot=28, key=61)
    put_char(img, "pip", lerp(-250, 190, eo((u - 1.0) / 0.4)), 1345, 400, key=2)
    if u < 3.3: banner(img, ["Find the missing unit."], 345, 62, p=(u - 0.2) / 0.3, key=56)
    else: banner(img, None, 345, 66, p=(u - 3.3) / 0.25, key=57, parts=[["Test", ("a",), "Fix", ("a",), "Retest."]])
    price_label(img, "7-Day School Reset Kit · $6", (u - 0.25) / 0.3)
    return img

def s6(u):
    img = BG1.copy()
    BOIL_ON[0] = u < 1.2      # final 4 s are completely still and readable
    banner(img, ["Pick your kit"], 345, 78, p=(u - 0.05) / 0.3, key=58)
    pos = [(225, 570), (490, 570), (755, 570), (357, 835), (623, 835)]
    for k, (x, y) in enumerate(pos):
        put(img, TILES[k], x, y, back((u - 0.15 - 0.1 * k) / 0.3), rot=(-2, 1.5, -1, 2, -1.5)[k], key=80 + k)
    put_char(img, "pip", lerp(-250, 190, eo((u - 0.4) / 0.45)), 1335, 360, key=2)
    put_char(img, "dot", 490, lerp(1700, 1335, eo((u - 0.55) / 0.45)), 210, key=3)
    put_char(img, "crumb", lerp(1300, 790, eo((u - 0.5) / 0.45)), 1335, 360, key=4)
    price_label(img, "Kits & Bits · Link in bio.", (u - 0.0) / 0.3)
    return img

SCENES = [(0, 7, s1), (7, 12, s2), (12, 17, s3), (17, 22, s4), (22, 27, s5), (27, 32, s6)]
STEP_NOW = [0]; BOIL_ON = [True]
FLIP = 0.5
def scene_at(t):
    for k, (a, b, fn) in enumerate(SCENES):
        if a <= t < b or (k == len(SCENES) - 1 and t >= a): return k
def render_scene(k, t):
    a, b, fn = SCENES[k]; BOIL_ON[0] = True; return fn(t - a)

def page_flip(A_img, B_img, p):
    """single paper page-turn: page A lifts from the right edge and swings over to the left"""
    out = B_img.copy()
    ang = math.pi * eio(p); c = math.cos(ang)
    if c > 0.01:
        x1 = W * c; lift = 70 * math.sin(ang)
        quad = [(0, 0), (x1, -lift), (x1, H + lift), (0, H)]
        coeffs = _persp(quad, [(0, 0), (W, 0), (W, H), (0, H)])
        page = A_img.transform((W, H), Image.PERSPECTIVE, coeffs, Image.BICUBIC)
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(quad, fill=255)
        shade = Image.new("RGB", (W, H), (40, 30, 20)); page = Image.blend(page, shade, 0.35 * (1 - c))
        sh = m.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * 0.45 * math.sin(ang)))
        out.paste(Image.new("RGB", (W, H), (50, 36, 24)), (24, 0), sh)
        out.paste(page, (0, 0), m)
    elif c < -0.01:  # back of the page passing over
        x1 = W * c; quad = [(0, 0), (x1, -40 * math.sin(ang)), (x1, H), (0, H)]
    return out
def _persp(dst, src):
    Am, Bv = [], []
    for (x, y), (u, v) in zip(dst, src):
        Am += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; Bv += [u, v]
    return np.linalg.solve(np.array(Am, float), np.array(Bv, float)).tolist()

def frame(t):
    step = int(t * STEP); tq = step / STEP; STEP_NOW[0] = step
    for k, (a, b, fn) in enumerate(SCENES[1:], 1):
        if a - FLIP / 2 <= tq < a + FLIP / 2:
            pA = render_scene(k - 1, min(tq, a - 1 / STEP)); pB = render_scene(k, max(tq, a))
            return page_flip(pA, pB, (tq - (a - FLIP / 2)) / FLIP)
    return render_scene(scene_at(tq), tq)

# ------------------------------------------------------------------ audio: soft original bells + paper sounds
SR = 44100; N = int(SR * DUR)
def add(y, s, t0, g=1.0):
    i = int(t0 * SR); j = min(len(y), i + len(s))
    if 0 <= i < len(y): y[i:j] += g * s[: j - i]
def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X /= np.sqrt(1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def bell(m, g=0.2, decay=2.2, L=2.5):
    x = np.arange(int(L * SR)) / SR; f = hz(m)
    return g * sum(a * np.sin(2 * np.pi * f * r * x) * np.exp(-x * decay * (1 + 0.5 * k)) for k, (r, a) in enumerate([(1, 1), (2.0, .3), (3.01, .14), (4.2, .06)])) * np.minimum(1, x / 0.004)
def swish(L=0.35, g=0.12, fc=2500):
    x = np.arange(int(L * SR)) / SR; nz = np.random.default_rng(int(L * 1000 + fc)).standard_normal(len(x))
    return lp(nz, fc) * np.sin(np.pi * x / L) ** 2 * g * 3
def flip_sfx():
    s = swish(0.45, 0.16, 3500); x = np.arange(int(0.08 * SR)) / SR
    tap = np.random.default_rng(2).standard_normal(len(x)) * np.exp(-x * 60) * 0.25
    out = s.copy(); out[int(0.33 * SR):int(0.33 * SR) + len(tap)] += tap[: len(out) - int(0.33 * SR)]; return out
def pop(g=0.18):
    x = np.arange(int(0.12 * SR)) / SR
    return np.sin(2 * np.pi * (500 + 900 * np.exp(-x * 40)) * x) * np.exp(-x * 30) * g
def thunk(g=0.3):
    x = np.arange(int(0.25 * SR)) / SR; return (np.sin(2 * np.pi * (90 + 120 * np.exp(-x * 25)) * x) * np.exp(-x * 18)) * g
def scribble(L=0.9, g=0.05):
    x = np.arange(int(L * SR)) / SR; nz = lp(np.random.default_rng(8).standard_normal(len(x)), 4500)
    return nz * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * x)) ** 2 * g * 3

def make_audio(path):
    y = np.zeros(N)
    # gentle music-box bed (original pattern, D major pentatonic), quiet
    scale = [62, 64, 66, 69, 71, 74, 76, 78]; rng = np.random.default_rng(12); beat = 0.42
    pattern = [0, 2, 4, 3, 5, 4, 2, 1, 0, 2, 4, 6, 5, 3, 4, 2]
    k = 0; t = 0.3
    while t < DUR - 1.5:
        m = scale[pattern[k % 16]] + (12 if (k // 16) % 2 else 0) * 0
        add(y, bell(m, 0.05, 3.0, 1.8), t);
        if k % 4 == 0: add(y, bell(m - 12, 0.035, 1.6, 2.4), t)
        k += 1; t += beat
    # paper slides, pops, bells
    for t0 in (0.45, 2.3, 2.75, 3.9, 7.2, 12.0, 15.6, 17.3, 19.3, 23.0, 27.4, 27.55): add(y, swish(), t0)
    for b in (7.0, 12.0, 17.0, 22.0, 27.0): add(y, flip_sfx(), b - 0.25)
    for t0 in (2.45, 2.63, 2.81, 7.25, 7.37, 7.49, 25.3, 27.15, 27.25, 27.35, 27.45, 27.55): add(y, pop(0.14), t0)
    for t0 in (3.0, 3.65, 4.3, 4.95): add(y, pop(0.08), t0 + 0.28)
    add(y, thunk(), 5.22)
    for k2, t0 in enumerate((8.0, 8.7, 9.4)): add(y, bell((74, 78, 81)[k2], 0.16), t0)
    for m in (74, 78, 81, 86): add(y, bell(m, 0.13, 1.8, 3.0), 10.0)   # BINGO
    add(y, bell(86, 0.12), 15.95)
    add(y, bell(81, 0.12), 18.2); add(y, swish(0.25, 0.08, 5000), 18.2)
    for m in (78, 83, 86): add(y, bell(m, 0.1, 2.0), 19.95)
    add(y, bell(81, 0.1), 23.45); add(y, scribble(), 24.1)
    add(y, bell(74, 0.12, 1.4, 3.5), 28.0); add(y, bell(81, 0.09, 1.4, 3.5), 28.0)
    tt = np.arange(N) / SR; y *= np.minimum(1, (DUR - tt) / 1.2)
    y = np.tanh(y / (np.abs(y).max() + 1e-9) * 1.2) * 0.8
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())

def main():
    os.makedirs(OUTDIR, exist_ok=True); wav = os.path.join(HERE, "_audio.wav"); make_audio(wav)
    out = os.path.join(OUTDIR, "Kits_and_Bits_Whats_Inside.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-t", str(DUR), "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE); last = None; cache = None
    for i in range(int(FPS * DUR)):
        t = i / FPS; s = int(t * STEP)
        if s != last: cache = frame(t).tobytes(); last = s
        if i == 0: Image.frombytes("RGB", (W, H), cache).save(os.path.join(OUTDIR, "first_frame.png"))
        p.stdin.write(cache)
    p.stdin.close(); p.wait(); os.remove(wav); print("wrote", out)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        os.makedirs(os.path.join(HERE, "_preview"), exist_ok=True)
        for s in sys.argv[2:]: frame(float(s)).save(os.path.join(HERE, "_preview", f"w_{s}.jpg"))
        sys.exit()
    main()
