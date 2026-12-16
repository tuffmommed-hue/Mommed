"""Robot Town - 40 s vertical story reel. Original robots, original town, blocky game-style look.
Narration: assets/vo_robottown.mp3 (word timings in assets/vo_words.json).
  python3 make_robottown.py              -> out/Robot_Town.mp4 + out/first_frame.png
  python3 make_robottown.py preview 2 9  -> _preview/r_2.jpg ...
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "assets")
W, H, FPS, DUR = 1080, 1920, 30, 40.0
SS = 2; VO_AT = 0.3

BLUE = (60, 140, 240); ORANGE = (250, 150, 40); SILVER = (170, 178, 190); YELLOW = (255, 214, 64); WHITE = (255, 255, 255)
DARK = (22, 24, 40); RED = (230, 60, 60); GREEN = (60, 190, 90); CYAN = (90, 240, 255); PINK = (250, 110, 170)

_f = {}
def F(s):
    s = int(s)
    if s not in _f: _f[s] = ImageFont.truetype(os.path.join(A, "LilitaOne.ttf"), s)
    return _f[s]
EMOJI = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109); _e = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _e:
        im = Image.new("RGBA", (180, 180), (0, 0, 0, 0)); ImageDraw.Draw(im).text((90, 90), ch, font=EMOJI, embedded_color=True, anchor="mm")
        im = im.crop(im.getbbox()); _e[k] = im.resize((max(1, int(im.width * size / im.height)), size), Image.LANCZOS)
    return _e[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x ** 3
def back(x, s=2.0): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def lerp(a, b, p): return a + (b - a) * p
def shade(c, k): return tuple(int(clamp(v * k, 0, 255)) for v in c)

WORDS = json.load(open(os.path.join(A, "vo_words.json")))
def T(word, nth=1):
    k = 0
    for w, a, b in WORDS:
        if w.lower().strip("?!") == word.lower():
            k += 1
            if k == nth: return a + VO_AT
    raise KeyError(word)

# ---------------------------------------------------------------- text
def paste_fx(img, lay, xy, rot=0, scale=1.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0.02: return
    if scale != 1: lay = lay.resize((max(1, int(lay.width * scale)), max(1, int(lay.height * scale))), Image.LANCZOS)
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(lay, (int(xy[0] - lay.width / 2), int(xy[1] - lay.height / 2)))
def outlined(img, xy, text, size, fill=YELLOW, stroke=9, rot=0.0, scale=1.0, emo=None):
    if scale <= 0.02: return
    f = F(size); d0 = ImageDraw.Draw(img); bb = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
    ew = int(size * 1.05) if emo else 0; w, h = bb[2] - bb[0] + 30 + ew, bb[3] - bb[1] + 30
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text(((w - ew) / 2, h / 2), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=DARK, anchor="mm")
    if emo: e = emoji(emo, int(size * 0.9)); lay.alpha_composite(e, (w - ew - 4, int(h / 2 - e.height / 2)))
    paste_fx(img, lay, xy, rot, scale)
def pill(img, xy, text, bg, fg=WHITE, size=56, emo=None, rot=-3, scale=1.0):
    if scale <= 0.02: return
    f = F(size); tw = ImageDraw.Draw(img).textlength(text, font=f); ew = int(size * 1.05) if emo else 0
    w, h = int(tw + ew + 80 + (14 if emo else 0)), int(size * 1.6)
    lay = Image.new("RGBA", (w + 20, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([10, 16, w + 10, h + 16], h // 2, fill=(0, 0, 0, 90))
    d.rounded_rectangle([10, 8, w + 10, h + 8], h // 2, fill=bg, outline=(255, 255, 255, 90), width=4)
    d.text((50, h / 2 + 8), text, font=f, fill=fg, anchor="lm")
    if emo: e = emoji(emo, int(size * 0.95)); lay.alpha_composite(e, (int(50 + tw + 14), int(h / 2 + 8 - e.height / 2)))
    paste_fx(img, lay, xy, rot, scale)
def name_card(img, xy, name, col, scale=1.0):
    if scale <= 0.02: return
    f = F(96); tw = ImageDraw.Draw(img).textlength(name, font=f); w, h = int(tw + 90), 150
    lay = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([10, 18, w + 10, h + 10], 28, fill=shade(col, 0.6)); d.rounded_rectangle([10, 6, w + 10, h], 28, fill=col)
    d.text(((w + 20) / 2, h / 2 + 4), name, font=f, fill=WHITE, stroke_width=6, stroke_fill=shade(col, 0.45), anchor="mm")
    paste_fx(img, lay, xy, -4, scale)

def caption(img, t):
    v = t - VO_AT; cur = None
    for i, (w, a, b) in enumerate(WORDS):
        nxt = WORDS[i + 1][1] if i + 1 < len(WORDS) else b + 0.6
        if a - 0.02 <= v < max(b + 0.08, min(nxt, b + 0.5)): cur = (w, a)
    if cur:
        pop = 1 + 0.12 * (1 - eo((v - cur[1]) / 0.12))
        outlined(img, (W / 2, 1715), cur[0].lower(), 92, fill=WHITE, scale=pop)

# ---------------------------------------------------------------- blocky drawing helpers (on SS layer)
def box3d(d, x, y, w, h, col, depth=0.22, s=SS):
    """front face top-left (x,y) size w,h, plus top and right faces"""
    x, y, w, h = x * s, y * s, w * s, h * s; dx, dy = w * depth, -w * depth * 0.7
    d.polygon([(x, y), (x + dx, y + dy), (x + w + dx, y + dy), (x + w, y)], fill=shade(col, 1.18))
    d.polygon([(x + w, y), (x + w + dx, y + dy), (x + w + dx, y + h + dy), (x + w, y + h)], fill=shade(col, 0.72))
    d.rectangle([x, y, x + w, y + h], fill=col)
def rect(d, box, col, r=0, s=SS):
    b = [v * s for v in box]
    if r: d.rounded_rectangle(b, int(r * s), fill=col)
    else: d.rectangle(b, fill=col)
def ell(d, box, col, s=SS, outline=None, width=0): d.ellipse([v * s for v in box], fill=col, outline=outline, width=int(width * s))
def line(d, pts, col, w, s=SS): d.line([(x * s, y * s) for x, y in pts], fill=col, width=int(w * s), joint="curve")

# ---------------------------------------------------------------- robots
ROBOTS = {
    "bolt": dict(col=BLUE, w=1.0, h=1.0, antenna=1, extra="surf"),
    "gizmo": dict(col=ORANGE, w=1.25, h=0.92, antenna=2, extra=None),
    "tin": dict(col=SILVER, w=0.85, h=0.8, antenna=1, extra="plug"),
    "kid": dict(col=(255, 190, 90), w=1.0, h=1.0, antenna=1, extra=None),
}
def robot(d, kind, x, feet, size, t=0.0, face=1, mood="normal", arm=0.0, arm2=0.0, walk=0.0, jump=0.0, glow=1.0, lit=1.0, key=0):
    """x = centre, feet = ground y. size ~ total height in px. arm: 0 down .. 1 waving up"""
    R = ROBOTS[kind]; c = shade(R["col"], lit); hgt = size * R["h"]; wd = size * 0.5 * R["w"]
    feet = feet - jump - abs(math.sin(walk * 9)) * 10 * (walk > 0)
    leg_h = hgt * 0.18; body_h = hgt * 0.36; head_h = hgt * 0.34
    # legs
    for k, sgn in enumerate((-1, 1)):
        sw = math.sin(walk * 9 + k * math.pi) * 14 if walk > 0 else 0
        lx = x + sgn * wd * 0.22 - wd * 0.09 + sw
        box3d(d, lx, feet - leg_h, wd * 0.18, leg_h - 10, shade(c, 0.6), 0.2)
        rect(d, [lx - 8, feet - 16, lx + wd * 0.18 + 12, feet], shade(c, 0.45), 6)
    # body
    by = feet - leg_h - body_h; bx = x - wd / 2
    box3d(d, bx, by, wd, body_h, c, 0.2)
    rect(d, [bx + wd * 0.25, by + body_h * 0.25, bx + wd * 0.75, by + body_h * 0.7], shade(c, 0.8), 10)
    ell(d, [x - 12, by + body_h * 0.38, x + 12, by + body_h * 0.38 + 24], shade(YELLOW, lit) if glow > 0.5 else (90, 80, 40))
    if kind == "tin":
        for (px, py) in [(0.15, 0.2), (0.7, 0.75), (0.82, 0.3)]: ell(d, [bx + wd * px, by + body_h * py, bx + wd * px + 18, by + body_h * py + 14], (160, 96, 60))
    # arms
    def arm_draw(side, a):
        sx = x + side * wd * 0.5 + (side > 0) * wd * 0.2 * 0.5; sy = by + body_h * 0.18
        ang = lerp(0.15, 2.6, a) * side
        ex = sx + math.sin(ang) * hgt * 0.28; ey = sy + math.cos(ang) * hgt * 0.28
        line(d, [(sx, sy), (ex, ey)], shade(c, 0.7), max(12, wd * 0.12))
        ell(d, [ex - 16, ey - 16, ex + 16, ey + 16], shade(c, 0.55))
        return ex, ey
    hand_l = arm_draw(-1, arm2); hand_r = arm_draw(1, arm)
    # head
    hy = by - head_h - 6; hw = wd * 1.02; hx = x - hw / 2
    box3d(d, hx, hy, hw, head_h, c, 0.2)
    rect(d, [hx + hw * 0.1, hy + head_h * 0.14, hx + hw * 0.9, hy + head_h * 0.86], (24, 30, 44), 18)
    ec = shade(CYAN, 0.35 + 0.65 * glow) if glow > 0 else (40, 50, 60)
    blink = (math.sin(t * 1.7 + key) > 0.985)
    for sgn in (-1, 1):
        ex = x + sgn * hw * 0.2 + face * hw * 0.04; ey = hy + head_h * 0.42; r = hw * 0.09
        if mood == "happy": d.arc([(ex - r) * SS, (ey - r) * SS, (ex + r) * SS, (ey + r) * SS], 200, 340, fill=ec, width=int(9 * SS))
        elif mood == "wow": ell(d, [ex - r * 1.3, ey - r * 1.3, ex + r * 1.3, ey + r * 1.3], ec)
        elif blink: rect(d, [ex - r, ey - 3, ex + r, ey + 3], ec)
        else: rect(d, [ex - r * 0.8, ey - r * 1.1, ex + r * 0.8, ey + r * 1.1], ec, r * 0.7)
        if mood == "sad": line(d, [(ex - r, ey - r * 1.6 + sgn * 6), (ex + r, ey - r * 1.6 - sgn * 6)], ec, 6)
    my = hy + head_h * 0.68; mw = hw * 0.16
    if mood in ("happy", "normal"): d.arc([(x - mw) * SS, (my - mw * 0.6) * SS, (x + mw) * SS, (my + mw * 0.4) * SS], 20, 160, fill=ec, width=int(7 * SS))
    elif mood == "wow": ell(d, [x - mw * 0.4, my - mw * 0.3, x + mw * 0.4, my + mw * 0.5], ec)
    else: d.arc([(x - mw) * SS, (my) * SS, (x + mw) * SS, (my + mw) * SS], 200, 340, fill=ec, width=int(7 * SS))
    # antennas
    for k in range(R["antenna"]):
        ax = x + (0 if R["antenna"] == 1 else (-1 + 2 * k) * hw * 0.25); top = hy - 50 - 6 * math.sin(t * 6 + k)
        line(d, [(ax, hy), (ax + 4 * math.sin(t * 3 + k), top)], shade(c, 0.6), 7)
        ell(d, [ax - 13, top - 13, ax + 13, top + 13], shade(RED if kind != "tin" else YELLOW, 0.4 + 0.6 * glow))
    return hand_l, hand_r

def surfboard(d, x, y, rot=0.0):
    pts = []
    for k in range(40):
        a = k / 40 * 2 * math.pi; px, py = 36 * math.cos(a), 160 * math.sin(a)
        pts.append((x + px * math.cos(rot) - py * math.sin(rot), y + px * math.sin(rot) + py * math.cos(rot)))
    d.polygon([(px * SS, py * SS) for px, py in pts], fill=(255, 230, 120)); line(d, [pts[10], pts[30]], ORANGE, 8)

# ---------------------------------------------------------------- backgrounds (1x)
def sky(top=(110, 190, 255), bot=(200, 235, 255)):
    t = np.linspace(0, 1, H)[:, None]; g = np.array(top) * (1 - t) + np.array(bot) * t
    return Image.fromarray(np.repeat(g[:, None, :], W, 1).astype(np.uint8)).convert("RGB")
def bblock(d, x, y, w, h, col, depth=0.22):
    dx, dy = w * depth, -w * depth * 0.7
    d.polygon([(x, y), (x + dx, y + dy), (x + w + dx, y + dy), (x + w, y)], fill=shade(col, 1.15))
    d.polygon([(x + w, y), (x + w + dx, y + dy), (x + w + dx, y + h + dy), (x + w, y + h)], fill=shade(col, 0.72))
    d.rectangle([x, y, x + w, y + h], fill=col)
def house(d, x, y, w, h, wall, roof, door=True, windows=2, lit=False):
    bblock(d, x, y, w, h, wall)
    d.polygon([(x - 20, y), (x + w / 2, y - h * 0.55), (x + w + 20, y)], fill=roof); d.polygon([(x + w + 20, y), (x + w / 2, y - h * 0.55), (x + w / 2 + w * 0.22, y - h * 0.55 - w * 0.15), (x + w + 20 + w * 0.22, y - w * 0.15)], fill=shade(roof, 0.75))
    if door: d.rounded_rectangle([x + w * 0.4, y + h * 0.5, x + w * 0.6, y + h], 8, fill=shade(wall, 0.5))
    wc = (255, 230, 140) if lit else (150, 200, 240)
    for k in range(windows):
        wx = x + w * (0.12 if k == 0 else 0.68); d.rectangle([wx, y + h * 0.25, wx + w * 0.2, y + h * 0.45], fill=wc, outline=WHITE, width=4)
def ground(d, col=(110, 200, 90), y=1380):
    d.rectangle([0, y, W, H], fill=col)
    for k in range(0, W, 120): d.rectangle([k, y, k + 60, y + 14], fill=shade(col, 1.12))
    d.rectangle([0, y + 70, W, y + 230], fill=(120, 124, 140));
    for k in range(0, W, 160): d.rectangle([k + 30, y + 145, k + 110, y + 158], fill=(240, 240, 240))
def clouds(d, seed=1):
    rng = np.random.default_rng(seed)
    for _ in range(4):
        x, y = rng.uniform(80, 1000), rng.uniform(380, 800)
        for k in range(3): d.ellipse([x - 90 + k * 60, y - 40 - (k == 1) * 30, x + 30 + k * 60, y + 40], fill=WHITE)

def bg_town():
    im = sky(); d = ImageDraw.Draw(im); d.ellipse([820, 300, 960, 440], fill=(255, 230, 110)); clouds(d, 1)
    # factory towers, no homes: boxes robots sleep in
    for k, (x, h, c) in enumerate([(30, 520, (150, 160, 180)), (250, 380, (130, 140, 165)), (470, 600, (160, 168, 186)), (700, 430, (140, 148, 170)), (890, 560, (150, 158, 178))]):
        bblock(d, x, 1380 - h, 170, h, c)
        for r in range(int(h / 90)):
            for cc in range(2): d.rectangle([x + 25 + cc * 70, 1380 - h + 40 + r * 90, x + 75 + cc * 70, 1380 - h + 80 + r * 90], fill=(90, 100, 125))
    ground(d); return im
def bg_beach():
    im = sky((90, 200, 255), (210, 245, 255)); d = ImageDraw.Draw(im); d.ellipse([140, 300, 290, 450], fill=(255, 230, 110)); clouds(d, 2)
    d.rectangle([0, 1050, W, 1260], fill=(40, 170, 230))
    for k in range(0, W, 90): d.arc([k, 1040, k + 90, 1080], 0, 180, fill=WHITE, width=6)
    d.rectangle([0, 1260, W, H], fill=(250, 220, 150))
    for k in range(0, W, 70): d.ellipse([k, 1300 + (k % 3) * 40, k + 10, 1310 + (k % 3) * 40], fill=(230, 196, 120))
    # palm
    d.rectangle([880, 820, 910, 1300], fill=(140, 90, 50))
    for a in range(6):
        an = a * math.pi / 3 + 0.3; d.polygon([(895, 820), (895 + 170 * math.cos(an), 820 + 70 * math.sin(an) - 20), (895 + 150 * math.cos(an + 0.25), 820 + 70 * math.sin(an + 0.25))], fill=(60, 170, 80))
    return im
def bg_street(poles=False):
    im = sky(); d = ImageDraw.Draw(im); clouds(d, 3)
    for k, (x, wc, rc) in enumerate([(10, (255, 200, 200), (200, 70, 70)), (290, (200, 230, 255), (70, 110, 200)), (570, (255, 236, 180), (220, 140, 40)), (850, (210, 250, 210), (60, 150, 90))]):
        house(d, x, 1080, 200, 300, wc, rc)
    if poles:
        for px in (150, 930):
            d.rectangle([px - 10, 560, px + 10, 1380], fill=(110, 80, 60)); d.rectangle([px - 70, 580, px + 70, 600], fill=(110, 80, 60))
        for off in (-50, 0, 50): d.line([(150 + off, 590), (540, 660), (930 + off, 590)], fill=(40, 40, 50), width=5)
        d.rectangle([480, 640, 600, 760], fill=(90, 96, 110)); d.text((540, 700), "⚡", font=F(70), fill=YELLOW, anchor="mm")
    ground(d); return im
def bg_hill():
    im = sky((120, 180, 255), (255, 210, 170)); d = ImageDraw.Draw(im); d.ellipse([110, 330, 230, 450], fill=(255, 230, 110)); clouds(d, 4)
    d.ellipse([-300, 1050, 1380, 1900], fill=(110, 200, 90)); d.ellipse([-200, 1080, 1280, 1900], fill=(122, 210, 100))
    return im
BG = {"town": bg_town().convert("RGBA"), "beach": bg_beach().convert("RGBA"), "street": bg_street().convert("RGBA"),
      "poles": bg_street(True).convert("RGBA"), "hill": bg_hill().convert("RGBA")}

def the_house(d, cx, base, s=1.0, lit=False, stamp=0.0):
    """the last empty home, drawn on the SS layer"""
    w, h = 360 * s, 300 * s; x, y = cx - w / 2, base - h
    box3d(d, x, y, w, h, (250, 244, 230), 0.2)
    roof = [(x - 30 * s, y), (cx, y - 190 * s), (x + w + 30 * s, y)]
    d.polygon([(a * SS, b * SS) for a, b in roof], fill=(80, 120, 220))
    rect(d, [cx - 45 * s, base - 150 * s, cx + 45 * s, base], (140, 90, 60), 10)
    for wx in (x + 40 * s, x + w - 120 * s): rect(d, [wx, y + 60 * s, wx + 80 * s, y + 140 * s], (255, 230, 140) if lit else (160, 210, 250))
    ell(d, [cx + 24 * s, base - 80 * s, cx + 36 * s, base - 68 * s], YELLOW)

def new_layer(): lay = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); return lay, ImageDraw.Draw(lay, "RGBA")
def compose(bgname, lay, shake=(0, 0), dark=0.0):
    img = BG[bgname].copy()
    if dark > 0: img.alpha_composite(Image.new("RGBA", (W, H), (8, 10, 30, int(200 * dark))))
    img.alpha_composite(lay.resize((W, H), Image.LANCZOS), (int(shake[0]), int(shake[1]))); return img

def sparkles(img, t, cx, cy, n=8, r=160, seed=0):
    for k in range(n):
        a = k / n * 2 * math.pi + t * 1.5; rr = r * (0.7 + 0.3 * math.sin(t * 4 + k))
        e = emoji("✨", int(40 + 14 * math.sin(t * 6 + k))); img.alpha_composite(e, (int(cx + rr * math.cos(a) - e.width / 2), int(cy + rr * math.sin(a) - e.height / 2)))

# ---------------------------------------------------------------- scenes
def s_hook(t):
    lay, d = new_layer()
    for k, (kind, size) in enumerate([("bolt", 520), ("gizmo", 500), ("tin", 480)]):
        x = lerp(-300 + k * 300, 220 + k * 320, eo(t / 2.2)); robot(d, kind, x, 1560, size, t, walk=t if t < 2.2 else 0, key=k,
                                                                    mood="sad" if t < T("until") else "wow")
    img = compose("town", lay)
    outlined(img, (W / 2, 290), "ROBOT TOWN", 130, emo="🤖", scale=back(t / 0.35), rot=-3)
    if t >= T("nobody") - 0.05: pill(img, (W / 2, 470), "NOBODY OWNS A HOME", DARK, emo="🏚️", size=54, scale=back((t - T("nobody") + 0.05) / 0.3))
    if t >= T("until") - 0.05: pill(img, (W / 2, 630), "UNTIL TODAY...", YELLOW, fg=DARK, emo="✨", size=58, rot=3, scale=back((t - T("until") + 0.05) / 0.3))
    return img

def intro(t, t0, bg, kind, name, col, want, emo, want_t, extra=None):
    u = t - t0; lay, d = new_layer(); size = 760 if kind != "tin" else 720
    x = lerp(-400, 470, eo(u / 0.5)); mood = "happy" if u > 0.6 else "normal"
    if extra: extra(d, u, x)
    robot(d, kind, x, 1600, size, t, walk=u if u < 0.5 else 0, arm=0.5 + 0.5 * math.sin(u * 8) if 0.6 < u < 1.6 else 0.1, mood=mood, key=3)
    img = compose(bg, lay)
    name_card(img, (W / 2, 300), name, col, scale=back((u - 0.15) / 0.3))
    if t >= want_t - 0.05: pill(img, (W / 2, 480), want, DARK, emo=emo, size=50, scale=back((t - want_t + 0.05) / 0.3))
    return img
def s_bolt(t):
    def ex(d, u, x): surfboard(d, x + 230, 1290, 0.12)
    return intro(t, T("meet") - 0.1, "beach", "bolt", "BOLT", BLUE, "WANTS: A BEACH FLAT", "🏖️", T("flat"), ex)
def s_gizmo(t):
    def ex(d, u, x):
        for k in (0, 1): robot(d, "kid", x + 330 + k * 150, 1600, 260, t, jump=abs(math.sin(t * 6 + k * 1.5)) * 40, mood="happy", key=9 + k)
    return intro(t, T("this") - 0.1, "street", "gizmo", "GIZMO", ORANGE, "NEEDS: ROOM FOR FAMILY", "🏠", T("room"), ex)
def s_tin(t):
    u = t - (T("tin") - 0.1); lay, d = new_layer()
    box3d(d, 760, 1350, 130, 230, (90, 96, 110), 0.2); rect(d, [785, 1380, 865, 1440], (40, 40, 50), 8)
    x = lerp(-300, 470, eo(u / 0.5)); robot(d, "tin", x, 1600, 720, t, walk=u if u < 0.5 else 0, mood="sad" if u > 0.6 else "normal", arm=0.55 if u > 0.8 else 0.1, key=5)
    if u > 0.8:
        for k in range(5):
            a = t * 20 + k; line(d, [(800, 1420), (800 + 50 * math.cos(a), 1420 + 50 * math.sin(a))], YELLOW, 5)
    img = compose("street", lay)
    name_card(img, (W / 2, 300), "TIN", SILVER, scale=back((u - 0.15) / 0.3))
    if t >= T("charger") - 0.05: pill(img, (W / 2, 480), "WANTS: A CHARGER THAT WORKS", DARK, emo="🔌", size=44, scale=back((t - T("charger") + 0.05) / 0.3))
    if u > 0.6 and int(t * 3) % 2 == 0: e = emoji("🪫", 110); img.alpha_composite(e, (int(x - 55), 640))
    return img

def s_home(t):
    t0 = T("there's") - 0.1; u = t - t0; lay, d = new_layer()
    the_house(d, W / 2, 1260, 1.25 * eo(u / 0.5) + 0.01)
    if t >= T("rule"):
        for k, (kind, x) in enumerate([("bolt", 200), ("gizmo", 540), ("tin", 870)]): robot(d, kind, x, 1640, 380, t, mood="wow", key=k, jump=max(0, math.sin((t - T("rule")) * 5 + k)) * 20)
    img = compose("hill", lay)
    # spotlight
    sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp); sd.polygon([(W / 2 - 60, 0), (W / 2 + 60, 0), (W / 2 + 330, 1300), (W / 2 - 330, 1300)], fill=(255, 250, 200, 50)); img.alpha_composite(sp)
    sparkles(img, t, W / 2, 1020, 8, 280)
    if t < T("rule"): outlined(img, (W / 2, 300), "1 HOME LEFT", 120, emo="🏡", scale=back((t - T("one")) / 0.3))
    else:
        outlined(img, (W / 2, 280), "THE RULE", 110, scale=back((t - T("rule")) / 0.3), rot=-2)
        if t >= T("whoever") - 0.05: pill(img, (W / 2, 430), "HELP THE TOWN MOST", GREEN, emo="🤝", size=54, scale=back((t - T("whoever") + 0.05) / 0.3))
        if t >= T("gets") - 0.05: pill(img, (W / 2, 580), "GET THE KEYS", YELLOW, fg=DARK, emo="🔑", size=58, rot=3, scale=back((t - T("gets") + 0.05) / 0.3))
    return img

TRASH = [(180, 1450), (330, 1530), (520, 1420), (640, 1560), (800, 1470), (930, 1540)]
def s_clean(t):
    t0 = T("bolt", 2) - 0.1; u = t - t0; lay, d = new_layer(); dur = 2.0
    x = lerp(100, 980, clamp(u / dur))
    for k, (tx, ty) in enumerate(TRASH):
        if tx > x - 40: rect(d, [tx - 26, ty - 34, tx + 26, ty + 10], [(200, 60, 60), (90, 160, 90), (120, 120, 200)][k % 3], 6)
    robot(d, "bolt", x, 1620, 560, t, walk=u, arm=0.3 + 0.2 * math.sin(u * 14), mood="happy", key=1)
    img = compose("beach", lay)
    pill(img, (W / 2, 300), "BOLT CLEANS THE BEACH", BLUE, emo="🧹", size=52, scale=back(u / 0.3))
    for k, (tx, ty) in enumerate(TRASH):
        if x - 40 >= tx and x - 40 < tx + 140: outlined(img, (tx, ty - 120 - (x - 40 - tx)), "+1", 64, fill=GREEN, scale=1)
    return img

def s_power(t):
    t0 = T("gizmo", 2) - 0.1; u = t - t0; tb = T("blows") - 0.05; lay, d = new_layer()
    box3d(d, 440, 1250, 200, 150, (150, 110, 70), 0.2)
    robot(d, "gizmo", 540, 1250, 520, t, arm=0.92, arm2=0.2 if t < tb else 0.9, mood="normal" if t < tb else "wow", key=2, jump=0 if t < tb else 60 * math.sin(math.pi * clamp((t - tb) / 0.4)))
    if t < tb and u > 0.5:
        for k in range(4):
            a = t * 25 + k * 1.6; line(d, [(540, 700), (540 + 40 * math.cos(a), 700 + 40 * math.sin(a))], YELLOW, 5)
    shake = (14 * math.sin(t * 70), 8 * math.sin(t * 53)) if tb < t < tb + 0.5 else (0, 0)
    img = compose("poles", lay, shake)
    if t < tb: pill(img, (W / 2, 300), "GIZMO FIXES THE POWER", ORANGE, emo="🔧", size=50, scale=back(u / 0.3))
    else:
        fl = clamp(1 - (t - tb) / 0.35); img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 230, int(230 * fl))))
        outlined(img, (W / 2, 520), "BOOM!", 190, fill=(255, 120, 60), emo="💥", scale=back((t - tb) / 0.25, 3), rot=-6)
    return img

def s_dark(t):
    t0 = T("whole", 2) - 0.25; u = t - t0; fix = T("it", 2); lay, d = new_layer()
    darkness = clamp(u / 0.4) * (1 - clamp((t - fix) / 0.3))
    tin_x = lerp(-200, 470, eo((t - T("tin", 3) + 0.2) / 0.8)) if t > T("tin", 3) - 0.2 else -400
    for k, (kind, x) in enumerate([("bolt", 180), ("gizmo", 860)]): robot(d, kind, x, 1640, 420, t, mood="sad" if t < fix else "happy", glow=1.0, lit=1 - 0.6 * darkness, key=k)
    robot(d, "tin", tin_x, 1600, 560, t, walk=t if t < T("tin", 3) + 0.6 else 0, arm=0.85 if t > T("fixes", 2) - 0.6 else 0.2, mood="normal" if t < fix else "happy", lit=1 - 0.5 * darkness, key=7)
    img = compose("poles", lay, dark=darkness)
    if darkness > 0.05 and tin_x > 0:  # torch beam from Tin's eyes to the box
        bm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bm); bd.polygon([(tin_x + 20, 1170), (470, 640), (620, 640)], fill=(255, 250, 180, int(90 * darkness))); img.alpha_composite(bm)
    if T("fixes", 2) - 0.5 < t < fix:
        for k in range(6): e = emoji("⚡", 60); img.alpha_composite(e, (int(540 + 70 * math.cos(t * 9 + k) - 30), int(700 + 70 * math.sin(t * 9 + k) - 30)))
    if t < fix: pill(img, (W / 2, 300), "BLACKOUT", DARK, emo="😱", size=64, scale=back((t - T("dark")) / 0.3))
    elif t < T("loses") - 0.1:
        pill(img, (W / 2, 300), "TIN SAVES THE TOWN", GREEN, emo="⚡", size=54, scale=back((t - fix) / 0.3))
    else:
        v = t - T("loses") + 0.1; outlined(img, (W / 2, 270), "BUT HE LOSES", 100, fill=(255, 110, 110), scale=back(v / 0.3), emo="❌")
        board = Image.new("RGBA", (560, 300), (0, 0, 0, 0)); bd = ImageDraw.Draw(board)
        bd.rounded_rectangle([4, 4, 556, 296], 28, fill=(255, 255, 255, 235), outline=DARK, width=6)
        for k, (n, c) in enumerate([("1. BOLT", BLUE), ("2. GIZMO", ORANGE), ("3. TIN", (120, 126, 140))]): bd.text((60, 60 + k * 85), n, font=F(64), fill=c, anchor="lm")
        paste_fx(img, board, (W / 2, 600), rot=2, scale=back((v - 0.15) / 0.3))
    return img

def s_twist(t):
    t0 = T("but", 2) - 0.1; u = t - t0; lay, d = new_layer()
    the_house(d, W / 2, 1260, 1.25, lit=t > T("neighbour") - 0.2)
    if t > T("built") - 0.2: robot(d, "tin", 300, 1640, 520, t, arm=0.5 + 0.5 * math.sin(t * 8), mood="happy", key=7)
    img = compose("hill", lay)
    if t < T("built") - 0.1: outlined(img, (W / 2, 330), "THE TWIST", 140, emo="😱", scale=back(u / 0.3), rot=-4)
    else:
        v = t - T("built") + 0.1
        st = Image.new("RGBA", (640, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([6, 6, 634, 194], 24, outline=RED, width=14); sd.text((320, 100), "BUILT BY TIN", font=F(88), fill=RED, anchor="mm")
        paste_fx(img, st, (W / 2, 330), rot=-8, scale=lerp(2.2, 1.0, eo(v / 0.25)), alpha=clamp(v / 0.15))
        if t >= T("neighbour") - 0.1: pill(img, (W / 2, 560), "HE WANTED A NEIGHBOUR", PINK, emo="💛", size=50, scale=back((t - T("neighbour") + 0.1) / 0.3))
    return img

def s_end(t):
    t0 = T("who") - 0.1; u = t - t0; lay, d = new_layer()
    the_house(d, W / 2, 1160, 0.95, lit=True)
    for k, (kind, x) in enumerate([("bolt", 190), ("tin", 540), ("gizmo", 880)]): robot(d, kind, x, 1640, 430, t, mood="happy", key=k, jump=abs(math.sin(t * 4 + k)) * 25)
    img = compose("hill", lay)
    ky = 640 + 20 * math.sin(t * 3); e = emoji("🔑", int(120 + 10 * math.sin(t * 5))); img.alpha_composite(e, (int(W / 2 - e.width / 2), int(ky - e.height / 2)))
    sparkles(img, t, W / 2, ky, 6, 110)
    outlined(img, (W / 2, 290), "WHO GETS THE KEYS?", 92, scale=back(u / 0.3), rot=-2)
    if t >= T("comment") - 0.05: pill(img, (W / 2, 440), "COMMENT BELOW", YELLOW, fg=DARK, emo="👇", size=58, rot=0, scale=back((t - T("comment") + 0.05) / 0.3))
    return img

def edges():
    return [(0, s_hook), (T("meet") - 0.1, s_bolt), (T("this") - 0.1, s_gizmo), (T("tin") - 0.1, s_tin), (T("there's") - 0.1, s_home),
            (T("bolt", 2) - 0.1, s_clean), (T("gizmo", 2) - 0.1, s_power), (T("whole", 2) - 0.25, s_dark), (T("but", 2) - 0.1, s_twist), (T("who") - 0.1, s_end)]
SC = edges(); XF = 0.14
def frame(t):
    k = max(i for i, (a, _) in enumerate(SC) if t >= a); img = SC[k][1](t)
    if k > 0 and t < SC[k][0] + XF: img = Image.blend(SC[k - 1][1](SC[k][0] - 0.001), img, (t - SC[k][0]) / XF)
    caption(img, t); return img.convert("RGB")

# ---------------------------------------------------------------- audio: original light synth bed + sfx + VO
SR = 44100; N = int(SR * DUR)
def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X /= np.sqrt(1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def add(y, s, t0, g=1.0):
    i = int(t0 * SR); j = min(len(y), i + len(s))
    if 0 <= i < len(y): y[i:j] += g * s[: j - i]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(m, L=0.5, g=0.2):
    x = np.arange(int(L * SR)) / SR; f = hz(m)
    return g * (np.sin(2 * np.pi * f * x) + 0.3 * np.sign(np.sin(2 * np.pi * f * x)) * 0.3) * np.exp(-x * 7) * np.minimum(1, x / 0.003)
def pop():
    x = np.arange(int(0.12 * SR)) / SR; return np.sin(2 * np.pi * (500 + 900 * np.exp(-x * 40)) * x) * np.exp(-x * 30) * 0.25
def whoosh(L=0.35):
    x = np.arange(int(L * SR)) / SR; return lp(np.random.default_rng(4).standard_normal(len(x)), 3000) * np.sin(np.pi * x / L) ** 2 * 0.25
def boom():
    x = np.arange(int(1.2 * SR)) / SR; nz = lp(np.random.default_rng(5).standard_normal(len(x)), 500)
    return (np.sin(2 * np.pi * (50 + 80 * np.exp(-x * 8)) * x) * 0.8 + nz * 0.6) * np.exp(-x * 3.5)
def sweep(f0, f1, L=0.6, g=0.15):
    x = np.arange(int(L * SR)) / SR; f = f0 + (f1 - f0) * x / L; return g * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / L)
def crackle(L=0.7):
    rng = np.random.default_rng(6); y = np.zeros(int(L * SR))
    for _ in range(int(L * 60)): i = rng.integers(0, len(y) - 200); y[i:i + 200] += rng.standard_normal(200) * np.exp(-np.arange(200) / 30) * 0.4
    return y
def chime(g=0.15):
    out = np.zeros(int(1.5 * SR))
    for k, m in enumerate((84, 88, 91)): s = pluck(m, 1.2, g); out[int(k * 0.08 * SR):int(k * 0.08 * SR) + len(s)] += s
    return out

def make_audio(path):
    y = np.zeros(N)
    # original bouncy bed in C major, 112 bpm; drops out during the blackout
    beat = 60 / 112; prog = [(60, 64, 67), (57, 60, 64), (65, 69, 72), (67, 71, 74)]; dark0, dark1 = T("blows"), T("it", 2)
    k = 0; t = 0.0
    while t < DUR - 1.5:
        ch = prog[(k // 8) % 4]; g = 0.05 if not (dark0 < t < dark1) else 0.0
        add(y, pluck(ch[k % 3] + 12, 0.4, g), t)
        if k % 2 == 0: add(y, pluck(ch[0] - 12, 0.6, g * 1.2), t)
        k += 1; t += beat / 2
    for e in SC[1:]: add(y, whoosh(), e[0] - 0.15)
    for w in ("nobody", "until", "flat", "room", "charger", "one", "whoever", "gets", "built", "neighbour", "comment"): add(y, pop(), T(w))
    for k in range(len(TRASH)): add(y, pop(), T("bolt", 2) + 0.2 + k * 0.3, 0.7)
    add(y, crackle(1.0), T("fixes", 1) + 0.1, 0.4); add(y, boom(), T("blows") - 0.05, 0.9)
    add(y, sweep(600, 80, 0.9, 0.2), T("dark") - 0.3); add(y, crackle(0.8), T("fixes", 2) - 0.5, 0.4); add(y, sweep(120, 900, 0.6, 0.2), T("it", 2))
    add(y, sweep(300, 180, 0.6, 0.12), T("loses")); add(y, chime(), T("built")); add(y, chime(0.12), T("keys", 2))
    y = y / (np.abs(y).max() + 1e-9) * 0.32
    tmp = os.path.join(HERE, "_vo.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(A, "vo_robottown.mp3"), "-ac", "1", "-ar", str(SR), tmp], check=True)
    with wave.open(tmp) as w: vo = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    os.remove(tmp); add(y, vo, VO_AT, 1.0)
    tt = np.arange(N) / SR; y *= np.minimum(1, (DUR - tt) / 1.0); y = np.tanh(y * 1.1) / np.tanh(1.1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())

def main():
    out_dir = os.path.join(HERE, "out"); os.makedirs(out_dir, exist_ok=True); wav = os.path.join(HERE, "_audio.wav"); make_audio(wav)
    out = os.path.join(out_dir, "Robot_Town.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(FPS * DUR)):
        im = frame(i / FPS)
        if i == 0: im.save(os.path.join(out_dir, "first_frame.png"))
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print("wrote", out)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        os.makedirs(os.path.join(HERE, "_preview"), exist_ok=True)
        for s in sys.argv[2:]: frame(float(s)).save(os.path.join(HERE, "_preview", f"r_{s}.jpg"))
        sys.exit()
    main()
