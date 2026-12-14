#!/usr/bin/env python3
"""15s vertical Reel (1080x1920, 30fps) – "The Case of the Missing Tree Star".
Real photos: stills from Pexels videos (Pexels licence: free for commercial use, no credit needed).
They download automatically into assets/photos/ on first run.
Drop your real cover in assets/cover.png to replace the stand-in cover on the end card.
Run:  python3 make_reel.py   ->  reel.mp4
"""
import math, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS, DUR = 1080, 1920, 30, 15
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets"); PH = os.path.join(ASSETS, "photos")
OUT = os.path.join(HERE, "reel.mp4"); TMPWAV = os.path.join(HERE, "_audio.wav")

PX = "https://images.pexels.com/videos/"
PHOTOS = {  # stills from Pexels videos
    "dinner": "5842391/christmas-party-dinner-friends-new-year-5842391.jpeg", "tree": "6308497/pexels-photo-6308497.jpeg",
    "shock": "8626657/pexels-photo-8626657.jpeg", "elf": "https://images.pexels.com/photos/6211888/pexels-photo-6211888.jpeg",
    "reindeer": "https://images.pexels.com/photos/6613569/pexels-photo-6613569.jpeg", "snowman": "10015914/pexels-photo-10015914.jpeg",
    "phone": "6113039/pexels-photo-6113039.jpeg", "party": "6519701/pexels-photo-6519701.jpeg", "lights": "1722968/pexels-photo-1722968.jpeg",
}
def fetch():
    os.makedirs(PH, exist_ok=True)
    for name, path in PHOTOS.items():
        p = os.path.join(PH, f"{name}.jpg")
        if os.path.exists(p): continue
        url = (path if path.startswith("http") else PX + path) + "?auto=compress&cs=tinysrgb&h=2400"
        try:
            subprocess.run(["curl", "-sSfL", "-o", p, url], check=True); Image.open(p).verify()
        except Exception:
            if os.path.exists(p): os.remove(p)
            raise SystemExit(f"Could not download {name} ({url})")

BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"; BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
_fc = {}
def F(size, black=True):
    k = (int(size), black)
    if k not in _fc: _fc[k] = ImageFont.truetype(BLACK if black else BOLD, int(size))
    return _fc[k]

GOLD = (255, 208, 50); RED = (230, 36, 52); WHITE = (255, 255, 255); INK = (20, 12, 12)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def back_out(x, s=1.9):
    x = clamp(x); c3 = s + 1
    return 1 + c3 * (x - 1) ** 3 + s * (x - 1) ** 2
def prog(t, t0, d): return clamp((t - t0) / d)

# ---------- image helpers ----------
_img = {}
def photo(name):
    if name not in _img: _img[name] = Image.open(os.path.join(PH, f"{name}.jpg")).convert("RGB")
    return _img[name]

def kb(name, cx0, cy0, z0, cx1, cy1, z1, p, out=(W, H), punch=0.0):
    """Ken Burns: crop of aspect `out` centred (cx,cy) as fraction of image, zoom z (1 = largest fit)."""
    im = photo(name); iw, ih = im.size; ar = out[0] / out[1]
    e = ease_io(p); cx = cx0 + (cx1 - cx0) * e; cy = cy0 + (cy1 - cy0) * e; z = (z0 + (z1 - z0) * e) * (1 + punch)
    ch = min(ih, iw / ar) / z; cw = ch * ar
    x0 = clamp(cx * iw - cw / 2, 0, iw - cw); y0 = clamp(cy * ih - ch / 2, 0, ih - ch)
    return im.resize(out, Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))

def grade(img, warm=1.0, sat=1.15, con=1.08, vignette=0.45):
    img = ImageEnhance.Color(img).enhance(sat); img = ImageEnhance.Contrast(img).enhance(con)
    if warm != 1.0:
        r, g, b = img.split(); r = r.point(lambda v: min(255, int(v * warm))); b = b.point(lambda v: int(v / warm)); img = Image.merge("RGB", (r, g, b))
    if vignette: img = Image.composite(img, Image.new("RGB", img.size, (0, 0, 0)), VIG(vignette))
    return img
_vig = {}
def VIG(s):
    if s not in _vig:
        y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H / 2) / (H * 0.7)) ** 2)
        _vig[s] = Image.fromarray((255 * np.clip(1 - s * d ** 2.2, 0, 1)).astype(np.uint8), "L")
    return _vig[s]

def shade(img, y0, y1, a=170):
    """dark gradient band for text legibility"""
    lay = Image.new("L", (1, H), 0); px = lay.load()
    for y in range(H):
        if y0 <= y <= y1: px[0, y] = int(a * math.sin(math.pi * (y - y0) / (y1 - y0)) ** 0.6)
    lay = lay.resize((W, H)); img.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), lay)

# ---------- text ----------
def rich_line(img, parts, cx, cy, size, scale=1.0, alpha=1.0, stroke=10, rot=0):
    """parts: list of (text, color). Big TikTok-style caption with black outline, pops with scale."""
    if alpha <= 0.01 or scale <= 0.01: return
    f = F(size)
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    widths = [tmp.textlength(s, font=f) for s, _ in parts]; tw = sum(widths); th = size * 1.3
    pad = stroke * 2 + 20
    lay = Image.new("RGBA", (int(tw + pad * 2), int(th + pad * 2)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x = pad
    for (s, col), w in zip(parts, widths):
        d.text((x, pad + th / 2), s, font=f, fill=col + (255,), anchor="lm", stroke_width=stroke, stroke_fill=(0, 0, 0, 255)); x += w
    if rot: lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    if scale != 1.0: lay = lay.resize((max(1, int(lay.width * scale)), max(1, int(lay.height * scale))), Image.BICUBIC)
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)

def pop(t, t0, d=0.28): return back_out(prog(t, t0, d), 2.4) if t >= t0 else 0.0

def stamp(img, text, cx, cy, size, t, t0, color=RED, rot=-12):
    p = prog(t, t0, 0.22)
    if p <= 0: return
    sc = 2.2 - 1.2 * ease_out(p); a = ease_out(p)
    f = F(size); tmp = ImageDraw.Draw(Image.new("L", (1, 1))); tw = tmp.textlength(text, font=f)
    w, h = int(tw + 80), int(size * 1.55)
    lay = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([20, 20, 20 + w, 20 + h], 18, outline=color + (255,), width=12, fill=(255, 255, 255, 150))
    d.text((20 + w / 2, 20 + h / 2), text, font=f, fill=color + (255,), anchor="mm")
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    lay = lay.resize((int(lay.width * sc), int(lay.height * sc)), Image.BICUBIC)
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)

def bubble(img, text, cx, cy, t, t0, col=WHITE, tc=INK, tail=1):
    s = pop(t, t0, 0.3)
    if s <= 0.01: return
    f = F(54); tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f)
    w, h = int(tw + 70), 100
    lay = Image.new("RGBA", (w + 60, h + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([30, 10, 30 + w, 10 + h], 50, fill=col + (255,), outline=(0, 0, 0, 255), width=6)
    bx = 30 + w * (0.25 if tail > 0 else 0.75)
    d.polygon([(bx - 18, 10 + h - 4), (bx + 18, 10 + h - 4), (bx - 10 * tail, 10 + h + 40)], fill=col + (255,), outline=(0, 0, 0, 255))
    d.line([(bx - 15, 10 + h - 3), (bx + 15, 10 + h - 3)], fill=col + (255,), width=8)
    d.text((30 + w / 2, 10 + h / 2), text, font=f, fill=tc + (255,), anchor="mm")
    lay = lay.resize((max(1, int(lay.width * s)), max(1, int(lay.height * s))), Image.BICUBIC)
    img.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)

def star_pts(cx, cy, R, rot=-math.pi / 2):
    return [(cx + (R if i % 2 == 0 else R * 0.45) * math.cos(rot + i * math.pi / 5), cy + (R if i % 2 == 0 else R * 0.45) * math.sin(rot + i * math.pi / 5)) for i in range(10)]

random.seed(4)
SNOW = [(random.random() * W, random.random() * H, random.uniform(2, 7), random.uniform(80, 220), random.random() * 6) for _ in range(90)]
def snow(img, t, a=210):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, r, v, ph in SNOW:
        yy = (y + t * v) % H; xx = x + math.sin(t * 1.3 + ph) * 25
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, a))
    img.paste(lay, (0, 0), lay)

def shake(img, amt, t):
    if amt <= 0: return img
    dx = int(math.sin(t * 91) * amt); dy = int(math.cos(t * 77) * amt)
    return img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BILINEAR, fillcolor=(0, 0, 0))

# ---------- scenes ----------
CAP_Y = 1380  # keep captions above the Reels UI

def s_dinner(t):  # 0.0 – 1.4
    img = grade(kb("dinner", 0.66, 0.40, 1.0, 0.70, 0.38, 1.12, t / 1.4), warm=1.04)
    shade(img, CAP_Y - 260, CAP_Y + 260, 150)
    rich_line(img, [("Christmas dinner was", WHITE)], W / 2, CAP_Y - 50, 74, pop(t, 0.05))
    rich_line(img, [("going ", WHITE), ("fine…", GOLD)], W / 2, CAP_Y + 55, 74, pop(t, 0.35))
    return img

def s_tree(t):  # 1.4 – 2.3  (local 0 – 0.9)
    img = grade(kb("tree", 0.5, 0.30, 1.0, 0.5, 0.22, 1.35, t / 0.9), warm=1.03, vignette=0.6)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = 540, 430; pul = 0.5 + 0.5 * math.sin(t * 18)
    d.polygon(star_pts(cx, cy, 150), fill=(255, 255, 255, int(40 + 40 * pul)))
    pts = star_pts(cx, cy, 150) + [star_pts(cx, cy, 150)[0]]
    for i in range(len(pts) - 1):  # dashed outline
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        for k in range(0, 6, 2):
            a, b = k / 6, (k + 1) / 6
            d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=(255, 255, 255, 235), width=9)
    img.paste(lay, (0, 0), lay)
    rich_line(img, [("?", WHITE)], cx, cy + 8, 120, pop(t, 0.05))
    stamp(img, "MISSING!", 540, 760, 110, t, 0.15)
    shade(img, CAP_Y - 200, CAP_Y + 230, 150)
    rich_line(img, [("…until the tree star", WHITE)], W / 2, CAP_Y - 20, 70, 1.0)
    rich_line(img, [("VANISHED.", RED)], W / 2, CAP_Y + 85, 92, pop(t, 0.1, 0.25))
    return shake(img, 14 * (1 - prog(t, 0.0, 0.35)), t)

def s_shock(t):  # 2.3 – 3.0 (local 0 – 0.7)
    punch = 0.18 * (1 - ease_out(prog(t, 0, 0.25)))
    img = grade(kb("shock", 0.55, 0.42, 1.25, 0.55, 0.40, 1.55, t / 0.7, punch=punch), sat=1.2)
    rich_line(img, [("WAIT…", WHITE)], 330, 330, 110, pop(t, 0.05), rot=8)
    rich_line(img, [("WHO DID IT?!", GOLD)], 600, 470, 96, pop(t, 0.3), rot=-5)
    return shake(img, 8 * (1 - prog(t, 0, 0.3)), t)

def polaroid(name, crop, size=420, label="", num=1):
    ph = kb(name, *crop, 1.0, out=(size, size)) if False else None
    cx, cy, z = crop
    im = photo(name); iw, ih = im.size; side = min(iw, ih) / z
    x0 = clamp(cx * iw - side / 2, 0, iw - side); y0 = clamp(cy * ih - side / 2, 0, ih - side)
    ph = grade_small(im.resize((size, size), Image.BICUBIC, box=(x0, y0, x0 + side, y0 + side)))
    card = Image.new("RGBA", (size + 50, size + 170), (252, 250, 244, 255)); d = ImageDraw.Draw(card)
    card.paste(ph, (25, 25))
    d.text((card.width / 2, size + 62), f"SUSPECT #{num}", font=F(30, False), fill=(140, 140, 140), anchor="mm")
    d.text((card.width / 2, size + 115), label, font=F(52), fill=INK, anchor="mm")
    sh = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([30, 42, 30 + card.width, 42 + card.height], fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.paste(card, (30, 30), card)
    ImageDraw.Draw(sh).rectangle([sh.width / 2 - 70, 14, sh.width / 2 + 70, 58], fill=(255, 236, 170, 210))  # tape
    return sh
def grade_small(im): return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.06)

LINEUP_BG = None
def lineup_bg():
    global LINEUP_BG
    if LINEUP_BG is None:
        bg = kb("lights", 0.5, 0.5, 1.0, 0.5, 0.5, 1.0, 0).filter(ImageFilter.GaussianBlur(22))
        bg = ImageEnhance.Brightness(bg).enhance(0.45)
        d = ImageDraw.Draw(bg, "RGBA")
        for k, y in enumerate(range(380, 1300, 92)):  # police line-up height chart
            d.line([(0, y), (W, y)], fill=(255, 255, 255, 70), width=4)
            d.text((24, y - 8), f"{7 - k * 0.5:.1f}ft" if k < 11 else "", font=F(28, False), fill=(255, 255, 255, 120), anchor="ls")
        LINEUP_BG = bg
    return LINEUP_BG.copy()

POLS = None
def s_suspects(t):  # 3.0 – 7.0 (local 0 – 4)
    global POLS
    if POLS is None:
        POLS = [polaroid("elf", (0.50, 0.30, 1.35), 300, "ELF", 1), polaroid("reindeer", (0.52, 0.42, 1.25), 300, "REINDEER", 2),
                polaroid("snowman", (0.25, 0.55, 1.0), 300, "SNOWMAN", 3)]
    img = lineup_bg(); snow(img, t + 3, 140)
    rich_line(img, [("THE ", WHITE), ("SUSPECTS", GOLD)], W / 2, 250, 96, pop(t, 0.0))
    spots = [(185, 830, -6, 0.15), (540, 770, 3, 0.45), (895, 840, 6, 0.75)]
    focus = int(((t - 1.6) / 0.55)) % 3 if t > 1.6 else -1
    for i, (pol, (x, y, r, t0)) in enumerate(zip(POLS, spots)):
        p = prog(t, t0, 0.35)
        if p <= 0: continue
        yy = y - (1 - back_out(p, 1.5)) * 900
        rr = r + (1 - ease_out(p)) * 25 + (math.sin(t * 10) * 2.5 if focus == i else 0)
        sc = 1.0 + (0.07 if focus == i else 0)
        pl = pol.rotate(rr, expand=True, resample=Image.BICUBIC)
        if sc != 1: pl = pl.resize((int(pl.width * sc), int(pl.height * sc)), Image.BICUBIC)
        img.paste(pl, (int(x - pl.width / 2), int(yy - pl.height / 2)), pl)
    if t > 1.6 and focus >= 0:
        x, y = spots[focus][0], spots[focus][1]
        rich_line(img, [("?", GOLD)], x + 95, y - 250, 120, 1.0 + 0.08 * math.sin(t * 14), rot=-10)
    shade(img, CAP_Y - 70, CAP_Y + 320, 180)
    rich_line(img, [("Who do you ", WHITE), ("question first?", GOLD)], W / 2, CAP_Y + 110, 66, pop(t, 1.4))
    rich_line(img, [("Comment your suspect ↓", WHITE)], W / 2, CAP_Y + 225, 46, pop(t, 2.6), stroke=7)
    return img

def s_phone(t):  # 7.0 – 9.6 (local 0 – 2.6)
    img = grade(kb("phone", 0.42, 0.36, 1.25, 0.40, 0.35, 1.45, t / 2.6), warm=1.02, vignette=0.35)
    for i in range(4):
        s = pop(t, 0.35 + i * 0.38, 0.28)
        if s <= 0.01: continue
        cw, ch = 330, 96; lay = Image.new("RGBA", (cw + 20, ch + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([10, 10, 10 + cw, 10 + ch], 26, fill=(255, 255, 255, 245), outline=RED + (255,), width=6)
        d.text((36, 10 + ch / 2), f"CLUE {i + 1}", font=F(38), fill=RED, anchor="lm")
        d.text((cw - 20, 10 + ch / 2), "?", font=F(44), fill=INK, anchor="mm")
        lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.BICUBIC)
        x = 820 if i % 2 == 0 else 250; y = 320 + i * 130
        img.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)
    shade(img, CAP_Y - 200, CAP_Y + 230, 170)
    rich_line(img, [("One person reads", WHITE)], W / 2, CAP_Y - 30, 74, pop(t, 0.05))
    rich_line(img, [("4 clues", GOLD)], W / 2, CAP_Y + 75, 96, pop(t, 0.35))
    return img

def s_party(t):  # 9.6 – 12.0 (local 0 – 2.4)
    img = grade(kb("party", 0.44, 0.40, 1.0, 0.70, 0.38, 1.08, t / 2.4), warm=1.03, vignette=0.35)
    bubble(img, "ELF!", 260, 300, t, 0.2, GOLD, tail=1)
    bubble(img, "SNOWMAN!", 760, 220, t, 0.45, WHITE, tail=-1)
    bubble(img, "NO, REINDEER!", 290, 560, t, 0.7, (120, 220, 150), tail=1)
    shade(img, CAP_Y - 220, CAP_Y + 260, 170)
    rich_line(img, [("Everyone ", WHITE), ("votes!", GOLD)], W / 2, CAP_Y - 80, 84, pop(t, 0.05))
    stamp(img, "NO PRINTER NEEDED", W / 2, CAP_Y + 80, 76, t, 1.05, color=GOLD, rot=-6)
    return shake(img, 10 * (1 - prog(t, 1.05, 0.25)) if t > 1.05 else 0, t)

def cover_standin():
    c = Image.new("RGB", (640, 860)); bg = kb("tree", 0.5, 0.3, 1.0, 0.5, 0.3, 1.0, 0, out=(640, 860))
    c.paste(ImageEnhance.Brightness(bg).enhance(0.55)); d = ImageDraw.Draw(c, "RGBA")
    d.rectangle([0, 560, 640, 860], fill=(10, 20, 30, 200))
    d.rounded_rectangle([14, 14, 626, 846], 28, outline=GOLD, width=8)
    d.text((320, 80), "A CHRISTMAS MYSTERY GAME", font=F(30, False), fill=GOLD, anchor="mm")
    d.polygon(star_pts(320, 280, 90), outline=WHITE, fill=(255, 255, 255, 50), width=6)
    d.text((320, 285), "?", font=F(80), fill=WHITE, anchor="mm")
    d.text((320, 640), "The Case of the", font=F(46, False), fill=WHITE, anchor="mm")
    d.text((320, 720), "MISSING", font=F(70), fill=GOLD, anchor="mm")
    d.text((320, 790), "TREE STAR", font=F(70), fill=GOLD, anchor="mm")
    return c

END_BG = None; COVER = None
def s_end(t):  # 12 – 15 (local 0 – 3)
    global END_BG, COVER
    if END_BG is None:
        END_BG = ImageEnhance.Brightness(kb("lights", 0.5, 0.5, 1.2, 0.5, 0.5, 1.2, 0).filter(ImageFilter.GaussianBlur(10))).enhance(0.7)
        cp = os.path.join(ASSETS, "cover.png")
        COVER = Image.open(cp).convert("RGB") if os.path.exists(cp) else cover_standin(); COVER.thumbnail((600, 800))
    img = END_BG.copy(); snow(img, t + 12)
    p = back_out(prog(t, 0.05, 0.5), 1.6); rot = (1 - ease_out(prog(t, 0.05, 0.6))) * -14 + math.sin(t * 2) * 1.2
    cw, ch = max(1, int(COVER.width * p)), max(1, int(COVER.height * p))
    c = COVER.resize((cw, ch)).convert("RGBA")
    sh = Image.new("RGBA", (cw + 100, ch + 100), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([50, 70, cw + 50, ch + 70], 30, fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(20)); sh.paste(c, (50, 50), c); sh = sh.rotate(rot, expand=True, resample=Image.BICUBIC)
    img.paste(sh, (W // 2 - sh.width // 2, 620 - sh.height // 2), sh)
    rich_line(img, [("Tonight's game is ", WHITE), ("sorted.", GOLD)], W / 2, 1150, 62, pop(t, 0.6))
    s = pop(t, 0.9, 0.35)
    if s > 0.01:
        lay = Image.new("RGBA", (300, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([10, 10, 290, 160], 70, fill=RED + (255,), outline=WHITE + (255,), width=8)
        d.text((150, 88), "$5", font=F(110), fill=WHITE, anchor="mm")
        lay = lay.rotate(-6, expand=True, resample=Image.BICUBIC)
        lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.BICUBIC); img.paste(lay, (int(W / 2 - lay.width / 2), int(1300 - lay.height / 2)), lay)
    pul = 1 + 0.05 * math.sin(t * 9) * (t > 1.6)
    rich_line(img, [("LINK IN BIO", GOLD)], W / 2, 1480, 92, pop(t, 1.4) * pul)
    return img

SCENES = [(0.0, 1.4, s_dinner), (1.4, 2.3, s_tree), (2.3, 3.0, s_shock), (3.0, 7.0, s_suspects),
          (7.0, 9.6, s_phone), (9.6, 12.0, s_party), (12.0, 15.0, s_end)]
def frame(i):
    t = i / FPS
    for a, b, fn in SCENES:
        if a <= t < b: img = fn(t - a); break
    for a, _, _ in SCENES[1:]:
        f = (t - a) / 0.12
        if 0 <= f < 1: img = Image.blend(img, Image.new("RGB", (W, H), WHITE), (1 - f) * (0.85 if a == 3.0 else 0.45))
    return img

# ---------- audio ----------
SR = 44100
def tone(f, d, kind="pluck", vol=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    if kind == "pluck":
        s = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 5)
    elif kind == "bass":
        s = np.sin(2 * np.pi * f * t) * np.exp(-t * 4) + 0.2 * np.sin(4 * np.pi * f * t) * np.exp(-t * 7)
    return s * np.minimum(1, t / 0.004) * vol
def bell(f0, gain, decay=2.0, L=3.0):
    t = np.arange(int(L * SR)) / SR
    return gain * sum(a * np.sin(2 * np.pi * f0 * m * t) * np.exp(-t * decay * (1 + 0.6 * k)) for k, (m, a) in enumerate([(1, 1), (2.76, .45), (5.4, .25), (8.9, .12)])) * np.minimum(1, t / 0.003)
def add(y, s, t0):
    i = int(t0 * SR); j = min(len(y), i + len(s))
    if i < len(y): y[i:j] += s[: j - i]

def music(y, t0, t1, beat=0.3):
    """Jingle Bells (public domain) – bright pluck + bass + sleigh bells, between t0 and t1."""
    N = {"C5": 523.3, "D5": 587.3, "E5": 659.3, "F5": 698.5, "G5": 784.0, "A5": 880, "B4": 493.9, "C6": 1046.5}
    mel = [("E5", 1), ("E5", 1), ("E5", 2), ("E5", 1), ("E5", 1), ("E5", 2), ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", .5), ("E5", 4),
           ("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", .5), ("F5", 1), ("E5", 1), ("E5", 1), ("E5", .5), ("E5", .5),
           ("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1), ("D5", 2), ("G5", 2)]
    bass = [130.8, 196.0, 130.8, 196.0, 174.6, 130.8, 196.0, 130.8]
    t = t0; k = 0
    while t < t1:
        for nme, d in mel:
            if t >= t1: break
            add(y, tone(N[nme], min(d * beat, t1 - t) + 0.25, vol=0.16), t); t += d * beat
    t = t0
    while t < t1:  # bass on beats, sleigh bells on 8ths
        add(y, tone(bass[k % len(bass)] / 2 * 2, beat * 1.8, "bass", 0.20), t); k += 1
        for h in (0, 0.5):
            n = int(0.09 * SR); nz = np.random.default_rng(int(t * 1000 + h * 7)).standard_normal(n)
            nz = np.diff(np.concatenate([[0], nz])) * np.exp(-np.arange(n) / SR * 40) * (0.05 if h else 0.08)
            add(y, nz, t + h * beat)
        t += beat

def whoosh(d=0.32, vol=0.22):
    n = int(d * SR); t = np.arange(n) / SR; nz = np.random.default_rng(9).standard_normal(n)
    k = np.exp(-((t - d * 0.6) / (d * 0.25)) ** 2)  # swell into the cut
    lp = np.convolve(nz, np.ones(12) / 12, mode="same")
    return (lp * 2.2 + 0.25 * nz) * k * vol

def make_audio():
    n = SR * DUR; y = np.zeros(n)
    music(y, 0.0, 1.4)
    # record scratch at 1.4 (music stops when the star vanishes)
    L = int(0.35 * SR); tt = np.arange(L) / SR
    sweep = np.sin(2 * np.pi * np.cumsum(np.interp(tt, [0, .1, .2, .35], [900, 200, 700, 80])) / SR)
    scratch = (0.5 * sweep + 0.4 * np.random.default_rng(1).standard_normal(L)) * np.exp(-tt * 6) * 0.35
    add(y, scratch, 1.4)
    for k in range(5): add(y, tone(110 - k * 6, 0.25, "bass", 0.25), 1.55 + k * 0.28)  # suspense thumps
    add(y, -0.5 * tone(70, 0.4, "bass", 0.6), 2.3)  # hit on shocked face
    add(y, bell(1318.5, 0.55), 3.0)  # THE ding on the first big cut
    music(y, 3.0, 14.6, beat=0.3)
    for k, t0 in enumerate([3.15, 3.45, 3.75]): add(y, tone(1568 + k * 200, 0.25, vol=0.18), t0)  # suspect pops
    for t0 in [7.35, 7.73, 8.11, 8.49]: add(y, tone(1975, 0.18, vol=0.15), t0)  # clue pops
    for t0 in [9.8, 10.05, 10.3]: add(y, tone(1318, 0.2, vol=0.15), t0)  # vote bubbles
    add(y, -0.6 * tone(80, 0.4, "bass", 0.7), 10.65)  # stamp thud
    add(y, bell(1568, 0.35), 12.0); add(y, bell(2093, 0.2), 12.95)
    for t0 in (1.4, 2.3, 7.0, 9.6, 12.0): add(y, whoosh(), t0 - 0.18)
    tt = np.arange(n) / SR; y *= np.minimum(1, (DUR - tt) / 0.6)
    y = np.tanh(y * 1.3) * 0.85
    with wave.open(TMPWAV, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())

def main():
    fetch(); make_audio()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", TMPWAV, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-shortest", "-movflags", "+faststart", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(FPS * DUR): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); os.remove(TMPWAV); print("wrote", OUT)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":  # python3 make_reel.py preview 0.5 2 5 ...
        fetch(); os.makedirs(os.path.join(HERE, "_preview"), exist_ok=True)
        for s in sys.argv[2:]:
            frame(int(float(s) * FPS)).save(os.path.join(HERE, "_preview", f"{s}.jpg"))
    else:
        main()
