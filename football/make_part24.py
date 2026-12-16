"""Part 24 - VAR says GOAL, we go through, quarter-final vs La Liga's 4th place team, we win 2-1.
Flat cartoon football style to continue Part 23. Python + Pillow -> ffmpeg.
  python3 make_part24.py               -> out/Part24.mp4 + out/first_frame.png
  python3 make_part24.py preview 2 9   -> _preview/p_2.jpg ...
"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "assets")
W, H, FPS, DUR = 1080, 1920, 30, 26.5
SS = 2  # supersampling for the moving layer
VO_AT = 0.3

ORANGE = (240, 122, 30); NAVY = (36, 48, 110); PURPLE = (112, 36, 160); YELLOW = (255, 214, 64)
WHITE = (255, 255, 255); RED = (222, 40, 52); GREEN = (40, 160, 70); LIME = (160, 226, 60); DARK = (18, 20, 42)
ESP_RED = (200, 30, 44)

_f = {}
def F(s):
    s = int(s)
    if s not in _f: _f[s] = ImageFont.truetype(os.path.join(A, "LilitaOne.ttf"), s)
    return _f[s]
EMOJI = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
_e = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _e:
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).text((80, 80), ch, font=EMOJI, embedded_color=True, anchor="mm")
        im = im.crop(im.getbbox()); _e[k] = im.resize((int(im.width * size / im.height), size), Image.LANCZOS)
    return _e[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x ** 3
def back(x, s=2.0): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def lerp(a, b, p): return a + (b - a) * p

# ---------------------------------------------------------------- backgrounds
def gradient(top, bot, h=H):
    t = np.linspace(0, 1, h)[:, None]
    g = np.array(top)[None] * (1 - t) + np.array(bot)[None] * t
    return np.repeat(g[:, None, :], W, 1)

def stadium(mode="night"):
    if mode == "night": arr = gradient((14, 18, 52), (34, 40, 96))
    else:
        t = np.linspace(0, 1, H)[:, None]
        c1, c2, c3 = np.array((52, 34, 110)), np.array((140, 70, 150)), np.array((246, 140, 80))
        g = np.where(t < 0.35, c1 + (c2 - c1) * (t / 0.35), c2 + (c3 - c2) * clamp_arr((t - 0.35) / 0.25))
        arr = np.repeat(g[:, None, :], W, 1)
    im = Image.fromarray(arr.astype(np.uint8)).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    rng = np.random.default_rng(3)
    if mode == "night":
        for _ in range(90):
            x, y = rng.uniform(0, W), rng.uniform(0, 900); r = rng.uniform(1, 2.6); d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rng.uniform(90, 230))))
        d.ellipse([850, 150, 950, 250], fill=(226, 230, 240))
    cc = (255, 255, 255, 46) if mode == "night" else (255, 210, 210, 80)
    for (x, y, w) in [(140, 330, 300), (780, 560, 330), (420, 760, 260), (-60, 640, 280)]:
        d.ellipse([x - w / 2, y - 40, x + w / 2, y + 40], fill=cc); d.ellipse([x - w / 4, y - 70, x + w / 4, y + 10], fill=cc)
    # floodlights
    for k in range(4):
        x = 135 + k * 270; d.ellipse([x - 115, 760, x + 115, 1080], fill=(255, 255, 255, 34))
        d.rectangle([x - 4, 900, x + 4, 1160], fill=(30, 30, 40)); d.rounded_rectangle([x - 62, 860, x + 62, 940], 6, fill=(40, 40, 52))
        for r in range(2):
            for c in range(6): cx, cy = x - 45 + c * 18, 882 + r * 34; d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 250, 220))
    # crowd stand
    pts = [(x, 1050 + 40 * math.sin(x / 300)) for x in range(0, W + 30, 30)]
    d.polygon(pts + [(W, 1200), (0, 1200)], fill=(24, 22, 52))
    for _ in range(900):
        x, y = rng.uniform(0, W), rng.uniform(1080, 1190); c = [(240, 122, 30), (230, 230, 240), (150, 60, 200), (90, 100, 160)][int(rng.integers(4))]
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=c + (170,))
    d.rectangle([0, 1185, W, 1215], fill=(20, 40, 30))
    # pitch with stripes
    for k in range(12):
        y0 = 1215 + k * 60; col = (52, 150, 64) if k % 2 == 0 else (60, 164, 72)
        if mode == "night": col = (36, 112, 70) if k % 2 == 0 else (42, 124, 78)
        d.rectangle([0, y0, W, y0 + 60], fill=col)
    return im.convert("RGBA")
def clamp_arr(x): return np.clip(x, 0, 1)
BG_NIGHT = stadium("night"); BG_DUSK = stadium("dusk")

def goal_net(d, x0, y0, w, h, s=1):
    """goal seen from the side-front: frame + net grid. drawn on 2x layer"""
    x0, y0, w, h = x0 * s, y0 * s, w * s, h * s
    for i in range(0, int(w), 22 * s): d.line([(x0 + i, y0), (x0 + i, y0 + h)], fill=(255, 255, 255, 120), width=2 * s)
    for j in range(0, int(h), 22 * s): d.line([(x0, y0 + j), (x0 + w, y0 + j)], fill=(255, 255, 255, 120), width=2 * s)
    d.line([(x0, y0 + h), (x0, y0), (x0 + w + 40 * s, y0)], fill=WHITE, width=9 * s)

# ---------------------------------------------------------------- players
SKIN = {"dark": (120, 74, 46), "brown": (176, 118, 78), "light": (236, 190, 150), "tan": (212, 156, 110)}
KITS = {"san": dict(shirt=ORANGE, shorts=NAVY, socks=ORANGE, num=NAVY), "esp": dict(shirt=WHITE, shorts=WHITE, socks=ESP_RED, num=ESP_RED),
        "gk": dict(shirt=LIME, shorts=(40, 60, 30), socks=LIME, num=(30, 60, 20)), "gk2": dict(shirt=(30, 30, 36), shorts=(30, 30, 36), socks=(30, 30, 36), num=WHITE)}

def limb(d, p0, p1, w, col):
    d.line([p0, p1], fill=col, width=int(w)); r = w / 2
    for p in (p0, p1): d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)

def player(d, x, feet, h, kit="san", skin="light", hair="short", hc=(80, 50, 30), num="", face=1,
           legA=0.0, legB=0.0, armA=0.15, armB=-0.15, lean=0.0, jump=0.0, gloves=False):
    """side-view cartoon player. angles in radians from straight down; face 1 = looks right"""
    s = SS; k = KITS[kit]; x *= s; feet = (feet - jump) * s; h *= s * PS; f = face
    hip = (x + lean * 0.3 * h * f, feet - 0.36 * h); sh = (x + lean * 0.55 * h * f, feet - 0.70 * h)
    L = 0.36 * h; lw = 0.06 * h
    def leg(a, col_front):
        foot = (hip[0] + math.sin(a) * L * f, hip[1] + math.cos(a) * L)
        sock_top = (hip[0] + math.sin(a) * L * 0.55 * f, hip[1] + math.cos(a) * L * 0.55)
        limb(d, hip, foot, lw, SKIN[skin]); limb(d, sock_top, foot, lw * 1.1, k["socks"])
        d.ellipse([foot[0] - lw * 0.8 + f * lw * 0.4, foot[1] - lw * 0.55, foot[0] + lw * 0.8 + f * lw * 0.7, foot[1] + lw * 0.45], fill=(20, 20, 24))
    leg(legB, False)
    def arm(a):
        hand = (sh[0] + math.sin(a) * 0.3 * h * f, sh[1] + 0.04 * h + math.cos(a) * 0.3 * h)
        limb(d, (sh[0], sh[1] + 0.04 * h), hand, lw * 0.85, SKIN[skin])
        sl = (sh[0] + math.sin(a) * 0.1 * h * f, sh[1] + 0.04 * h + math.cos(a) * 0.1 * h); limb(d, (sh[0], sh[1] + 0.04 * h), sl, lw * 1.25, k["shirt"])
        if gloves: r = lw * 0.9; d.ellipse([hand[0] - r, hand[1] - r, hand[0] + r, hand[1] + r], fill=(230, 50, 50))
    arm(armB)
    # shorts + torso
    d.polygon([(hip[0] - 0.08 * h, hip[1] - 0.04 * h), (hip[0] + 0.08 * h, hip[1] - 0.04 * h), (hip[0] + 0.085 * h, hip[1] + 0.09 * h), (hip[0] - 0.085 * h, hip[1] + 0.09 * h)], fill=k["shorts"])
    leg(legA, True)
    tw = 0.085 * h
    d.polygon([(sh[0] - tw, sh[1]), (sh[0] + tw, sh[1]), (hip[0] + tw * 0.95, hip[1]), (hip[0] - tw * 0.95, hip[1])], fill=k["shirt"])
    if num:
        cx, cy = (sh[0] + hip[0]) / 2, (sh[1] + hip[1]) / 2; d.text((cx, cy), num, font=F(0.11 * h), fill=k["num"], anchor="mm")
    arm(armA)
    # head
    hr = 0.1 * h; hc_ = (sh[0] + f * 0.01 * h, sh[1] - 0.115 * h)
    limb(d, sh, (hc_[0], hc_[1] + hr * 0.6), lw * 1.1, SKIN[skin])
    if hair == "long": d.rounded_rectangle([hc_[0] - hr * 1.1 - f * hr * 0.2, hc_[1] - hr * 1.05, hc_[0] + hr * 1.1 - f * hr * 0.5, hc_[1] + hr * 1.5], int(hr * 0.6), fill=hc)
    d.ellipse([hc_[0] - hr, hc_[1] - hr, hc_[0] + hr, hc_[1] + hr * 1.05], fill=SKIN[skin])
    if hair in ("short", "long"):
        d.chord([hc_[0] - hr * 1.04, hc_[1] - hr * 1.1, hc_[0] + hr * 1.04, hc_[1] + hr * 0.6], 180, 360, fill=hc)
        if hair == "long": xa, xb = sorted((hc_[0] - f * hr * 1.08, hc_[0] - f * hr * 0.25)); d.rectangle([xa, hc_[1] - hr * 0.4, xb, hc_[1] + hr * 1.2], fill=hc)
    elif hair == "cap":
        d.chord([hc_[0] - hr * 1.05, hc_[1] - hr * 1.15, hc_[0] + hr * 1.05, hc_[1] + hr * 0.5], 180, 360, fill=NAVY)
        d.rectangle([hc_[0], hc_[1] - hr * 0.42, hc_[0] + f * hr * 1.55, hc_[1] - hr * 0.22] if f > 0 else [hc_[0] - hr * 1.55, hc_[1] - hr * 0.42, hc_[0], hc_[1] - hr * 0.22], fill=NAVY)
    elif hair == "buzz":
        d.chord([hc_[0] - hr * 1.02, hc_[1] - hr * 1.05, hc_[0] + hr * 1.02, hc_[1] + hr * 0.3], 180, 360, fill=hc)
    ex = hc_[0] + f * hr * 0.45; ey = hc_[1] + hr * 0.05
    d.ellipse([ex - hr * 0.14, ey - hr * 0.16, ex + hr * 0.14, ey + hr * 0.16], fill=(20, 16, 14))
    d.line([(hc_[0] + f * hr * 0.25, hc_[1] + hr * 0.55), (hc_[0] + f * hr * 0.62, hc_[1] + hr * 0.5)], fill=(90, 30, 30), width=max(2, int(hr * 0.1)))

PS = 1.15  # player scale
def ball(d, x, y, r=17, rot=0.0):
    s = SS; x, y, r = x * s, y * s, r * s
    d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=(30, 30, 30), width=int(2 * s))
    for k in range(5):
        a = rot + k * 2 * math.pi / 5; px, py = x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a); q = r * 0.22
        d.ellipse([px - q, py - q, px + q, py + q], fill=(30, 30, 30))
    q = r * 0.25; d.ellipse([x - q, y - q, x + q, y + q], fill=(30, 30, 30))

def run_pose(t, speed=9.0, amp=0.55):
    p = t * speed
    return dict(legA=amp * math.sin(p), legB=-amp * math.sin(p), armA=-0.6 * math.sin(p), armB=0.6 * math.sin(p), lean=0.12)
STAND = dict(legA=0.06, legB=-0.06, armA=0.12, armB=-0.12)
def cheer(t, k=0):
    b = abs(math.sin(t * 7 + k)); return dict(legA=0.1, legB=-0.1, armA=math.pi * 0.92, armB=math.pi * 0.85, jump=40 * b)

ZAYN = dict(skin="dark", hair="cap", num="10"); MODRIC = dict(skin="light", hair="long", hc=(176, 130, 80), num="14")
ZAC = dict(skin="light", hair="short", hc=(240, 205, 110), num="5"); SEVEN = dict(skin="tan", hair="buzz", hc=(30, 24, 20), num="17")
E9 = dict(kit="esp", skin="tan", hair="buzz", hc=(40, 30, 20), num="9"); E4 = dict(kit="esp", skin="light", hair="short", hc=(60, 40, 24), num="4")
E8 = dict(kit="esp", skin="brown", hair="short", hc=(26, 20, 16), num="8"); OURGK = dict(kit="gk", skin="brown", hair="short", hc=(26, 20, 16), num="1", gloves=True)
THEIRGK = dict(kit="gk2", skin="light", hair="short", hc=(60, 40, 30), num="1", gloves=True)

# ---------------------------------------------------------------- overlay text (1x, on final frame)
def outlined(img, xy, text, size, fill=YELLOW, stroke=8, anchor="mm", rot=0.0, scale=1.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0.02: return
    f = F(size); bb = ImageDraw.Draw(img).textbbox((0, 0), text, font=f, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 20, bb[3] - bb[1] + 20
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(lay).text((w / 2, h / 2), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(22, 18, 40), anchor="mm")
    paste_fx(img, lay, xy, rot, scale, alpha)
def paste_fx(img, lay, xy, rot=0, scale=1.0, alpha=1.0):
    if scale != 1: lay = lay.resize((max(1, int(lay.width * scale)), max(1, int(lay.height * scale))), Image.LANCZOS)
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(lay, (int(xy[0] - lay.width / 2), int(xy[1] - lay.height / 2)))
def pill(img, xy, text, bg, fg=WHITE, size=58, emo=None, rot=-3, scale=1.0, alpha=1.0):
    if scale <= 0.02: return
    f = F(size); tw = ImageDraw.Draw(img).textlength(text, font=f); ew = int(size * 1.05) if emo else 0
    w, h = int(tw + ew + 80 + (14 if emo else 0)), int(size * 1.6)
    lay = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([10, 14, w + 10, h + 14], h // 2, fill=(0, 0, 0, 90))
    d.rounded_rectangle([10, 8, w + 10, h + 8], h // 2, fill=bg, outline=(255, 255, 255, 60), width=3)
    d.text((50, h / 2 + 8), text, font=f, fill=fg, anchor="lm")
    if emo: e = emoji(emo, int(size * 0.95)); lay.alpha_composite(e, (int(50 + tw + 14), int(h / 2 + 8 - e.height / 2)))
    paste_fx(img, lay, xy, rot, scale, alpha)
def title_emoji(img, xy, text, emo, size=110, scale=1.0, rot=-2, fill=YELLOW):
    if scale <= 0.02: return
    f = F(size); tw = ImageDraw.Draw(img).textlength(text, font=f)
    w = int(tw + size * 1.2 + 50); h = int(size * 1.5)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((20, h / 2), text, font=f, fill=fill, stroke_width=8, stroke_fill=(22, 18, 40), anchor="lm")
    if emo: e = emoji(emo, int(size * 0.9)); lay.alpha_composite(e, (int(30 + tw + 10), int(h / 2 - e.height / 2)))
    paste_fx(img, lay, xy, rot, scale)

def scoreboard(img, san, opp, minute, oppname="OPP", oppcol=PURPLE):
    d = ImageDraw.Draw(img); x0, y0, h = 300, 92, 76; f = F(46)
    segs = [("SAN", ORANGE, 150, WHITE), (f"{san} - {opp}", (26, 26, 52), 150, WHITE), (oppname, oppcol, 150, WHITE if oppcol != WHITE else ESP_RED), (minute, (26, 26, 52), 110, YELLOW)]
    tot = sum(s[2] for s in segs); x = (W - tot) / 2
    d.rounded_rectangle([x - 4, y0 - 4, x + tot + 4, y0 + h + 4], 16, fill=(60, 60, 90))
    for i, (t, c, w, fc) in enumerate(segs):
        r = [x, y0, x + w, y0 + h]
        if i == 0: d.rounded_rectangle(r, 14, fill=c); d.rectangle([x + 20, y0, x + w, y0 + h], fill=c)
        elif i == 3: d.rounded_rectangle(r, 14, fill=c); d.rectangle([x, y0, x + w - 20, y0 + h], fill=c)
        else: d.rectangle(r, fill=c)
        d.text((x + w / 2, y0 + h / 2 + 2), t, font=f if i != 3 else F(38), fill=fc, anchor="mm"); x += w

def confetti(img, t0, t, n=70, seed=1):
    if t < t0: return
    d = ImageDraw.Draw(img); rng = np.random.default_rng(seed); u = t - t0
    for k in range(n):
        x = rng.uniform(0, W) + 40 * math.sin(u * 2 + k); y = rng.uniform(-300, 700) + u * rng.uniform(260, 520)
        if y > H: continue
        c = [(255, 214, 64), (240, 122, 30), (80, 200, 255), (255, 80, 120), (120, 230, 90), WHITE][k % 6]; a = u * 5 + k
        d.polygon([(x + 12 * math.cos(a), y + 5 * math.sin(a)), (x - 12 * math.cos(a), y - 5 * math.sin(a)), (x - 8 * math.cos(a) + 5, y + 9), (x + 8 * math.cos(a) + 5, y + 9)], fill=c)

# ---------------------------------------------------------------- captions (word by word, like Part 23)
WORDS = [("var", .08, .32), ("check", .40, .56), ("is", .64, .80), ("done", .96, 1.44), ("it's", 1.52, 1.64), ("a", 1.68, 1.84), ("goal", 1.96, 2.64),
         ("four", 2.76, 2.88), ("nil", 3.04, 3.6), ("we're", 3.64, 3.84), ("through", 3.96, 4.08), ("to", 4.16, 4.24), ("the", 4.28, 4.32), ("quarter-final", 4.4, 5.52),
         ("next", 5.6, 5.84), ("up", 5.92, 6.4), ("la", 6.48, 6.56), ("liga's", 6.64, 7.12), ("fourth", 7.2, 7.36), ("place", 7.44, 7.68), ("team", 7.76, 8.4),
         ("they", 8.48, 8.56), ("score", 8.64, 8.88), ("first", 8.96, 9.68), ("one", 9.72, 9.76), ("nil", 9.84, 10.0), ("down", 10.08, 10.8),
         ("zayn", 10.84, 11.36), ("one", 11.4, 11.44), ("on", 11.52, 11.68), ("one", 11.76, 12.4), ("one", 12.48, 12.56), ("all", 12.64, 13.28),
         ("ninetieth", 13.36, 13.76), ("minute", 13.84, 14.48), ("corner", 14.68, 15.2), ("modric", 15.32, 15.6), ("rises", 15.68, 16.56), ("goal", 16.68, 17.28),
         ("two", 17.36, 17.44), ("one", 17.68, 18.24), ("first", 18.53, 18.77), ("leg", 18.85, 19.01), ("is", 19.09, 19.25), ("ours", 19.33, 19.97), ("but", 20.13, 20.21), ("it's", 20.29, 20.41), ("not", 20.45, 20.61), ("over", 20.69, 21.21), ("second", 21.41, 21.65), ("leg", 21.73, 21.89), ("next", 21.97, 22.37), ("can", 22.61, 22.77), ("we", 22.85, 22.93), ("finish", 23.01, 23.25), ("the", 23.29, 23.33), ("job", 23.41, 23.73), ("comment", 24.05, 24.29), ("below", 24.37, 25.09)]
def caption(img, t):
    v = t - VO_AT; cur = None
    for i, (w, a, b) in enumerate(WORDS):
        nxt = WORDS[i + 1][1] if i + 1 < len(WORDS) else b + 0.6
        if a - 0.02 <= v < max(b + 0.08, min(nxt, b + 0.5)): cur = (w, a)
    if cur:
        pop = 1 + 0.12 * (1 - eo((v - cur[1]) / 0.12))
        outlined(img, (W / 2, 1720), cur[0], 92, fill=WHITE, stroke=9, scale=pop)

# ---------------------------------------------------------------- scenes (t = absolute seconds)
def new_layer(): lay = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); return lay, ImageDraw.Draw(lay, "RGBA")
def flatten(bg, lay, shake=(0, 0)):
    img = bg.copy(); small = lay.resize((W, H), Image.LANCZOS); img.alpha_composite(small, (int(shake[0]), int(shake[1])) if shake != (0, 0) else (0, 0)); return img

def s_var(t):
    img = Image.fromarray(gradient((16, 18, 48), (28, 30, 74)).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(img, "RGBA")
    outlined(img, (W / 2, 250), "PART 24", 120, scale=back(t / 0.3))
    title_emoji(img, (W / 2, 420), "VAR CHECK", "🖥️", 96, scale=1, rot=0, fill=WHITE)
    if t < 2.1:
        blink = (int(t * 4) % 2 == 0)
        f = F(40); d.text((W / 2, 510), "CHECKING...", font=f, fill=RED if blink else (150, 40, 50), anchor="mm")
    # monitor with pitch
    d.rounded_rectangle([90, 570, 990, 1150], 30, fill=(60, 64, 100)); d.rounded_rectangle([118, 598, 962, 1122], 18, fill=(46, 150, 70))
    d.line([(540, 598), (540, 1122)], fill=(255, 255, 255, 170), width=4); d.ellipse([430, 750, 650, 970], outline=(255, 255, 255, 170), width=4)
    # offside line slides to the last defender, Modric is level -> onside
    lx = lerp(700, 612, eio((t - 0.2) / 1.2)); d.line([(lx, 598), (lx, 1122)], fill=RED, width=7)
    for (x, y, c) in [(610, 820, PURPLE), (660, 960, PURPLE)]: d.ellipse([x - 26, y - 26, x + 26, y + 26], fill=c, outline=WHITE, width=4)
    mx, my = 604, 760; d.ellipse([mx - 26, my - 26, mx + 26, my + 26], fill=ORANGE, outline=WHITE, width=4)
    rr = 44 + 6 * math.sin(t * 8); d.ellipse([mx - rr, my - rr, mx + rr, my + rr], outline=YELLOW, width=5)
    d.text((mx, my - 62), "MODRIC", font=F(34), fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=DARK)
    if t >= 1.45: pill(img, (W / 2, 1080), "ONSIDE", GREEN, emo="✅", size=50, rot=0, scale=back((t - 1.45) / 0.25))
    if t >= 2.15:
        img2 = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(img2).rectangle([0, 0, W, H], fill=(10, 60, 20, int(110 * clamp((t - 2.15) / 0.2))))
        img.alpha_composite(img2); title_emoji(img, (W / 2, 860), "GOAL", "✅", 230, scale=back((t - 2.15) / 0.3, 2.6), rot=-4)
        confetti(img, 2.2, t, 80, 2)
    return img

def s_through(t):  # 2.9 - 4.6
    u = t - 2.9; lay, d = new_layer()
    goal_net(d, 820, 1290, 300, 330, SS)
    player(d, 330, 1640, 500, **MODRIC, **cheer(u, 0)); player(d, 560, 1650, 480, **ZAYN, **cheer(u, 1.2), face=-1)
    player(d, 170, 1660, 470, **ZAC, **cheer(u, 2.3))
    img = flatten(BG_NIGHT, lay)
    scoreboard(img, 4, 0, "90'")
    title_emoji(img, (W / 2, 330), "4 - 0", "🔥", 170, scale=back(u / 0.3), rot=-3)
    if t >= 3.95: pill(img, (W / 2, 560), "THROUGH  4-3 AGG", GREEN, emo="✅", size=60, scale=back((t - 3.95) / 0.3))
    confetti(img, 2.9, t, 70, 3)
    return img

def s_qf(t):  # 4.6 - 9.0
    u = t - 4.6; lay, d = new_layer()
    # line-up: SAN on the left looking right, ESP on the right looking left
    for k, p in enumerate([ZAC, MODRIC, ZAYN]):
        x = lerp(-200, 120 + k * 140, eo((u - 0.1 * k) / 0.6)); player(d, x, 1650, 470, **p, **STAND)
    for k, p in enumerate([E8, E4, E9]):
        x = lerp(1300, 960 - (2 - k) * 140, eo((u - 1.6 - 0.1 * k) / 0.6)); player(d, x, 1650, 470, **p, **STAND, face=-1)
    img = flatten(BG_DUSK, lay)
    scoreboard(img, 0, 0, "QF", "ESP", WHITE)
    title_emoji(img, (W / 2, 300), "QUARTER-FINAL", "🏆", 104, scale=back((t - 4.65) / 0.3), rot=-2)
    pill(img, (W / 2, 450), "1ST LEG", RED, size=54, rot=3, scale=back((t - 5.2) / 0.3))
    if t >= 6.25: pill(img, (W / 2, 600), "vs LA LIGA 4TH PLACE", NAVY, emo="🇪🇸", size=58, scale=back((t - 6.25) / 0.3))
    return img

def s_they(t):  # 9.0 - 11.1
    u = t - 9.0; lay, d = new_layer()
    goal_net(d, 830, 1300, 300, 330, SS)
    kick = 0.25
    ex = lerp(180, 430, eo(u / kick)); pose = run_pose(u) if u < kick else dict(legA=-0.9 * (1 - eo((u - kick) / 0.3)) + 0.1, legB=0.25, armA=0.5, armB=-0.6, lean=0.08)
    if u > 1.0: pose = cheer(u, 0.4)
    player(d, ex, 1650, 480, **E9, **pose)
    # our keeper dives the wrong way
    dv = eo((u - 0.3) / 0.35); player(d, lerp(880, 930, dv), 1650 - 80 * math.sin(math.pi * clamp((u - 0.3) / 0.6)), 470, **OURGK, face=-1,
                                     legA=0.2, legB=-0.2, armA=lerp(0.3, 2.8, dv), armB=lerp(-0.3, 2.4, dv), lean=-0.5 * dv)
    if u < kick: ball(d, ex + 40, 1640, rot=u * 10)
    else:
        q = clamp((u - kick) / 0.3); bx, by = lerp(ex + 40, 1010, q), lerp(1640, 1380, q) - 60 * math.sin(math.pi * q)
        if q >= 1: bx, by = 1010 + 6 * math.sin(u * 20), 1400 + 200 * eo((u - kick - 0.3) / 0.4)
        ball(d, bx, by, rot=u * 14)
    sh = (8 * math.sin(u * 60) * (1 - clamp((u - 0.55) / 0.4)), 0) if 0.55 < u < 0.95 else (0, 0)
    img = flatten(BG_DUSK, lay, sh)
    scored = u >= 0.55
    scoreboard(img, 0, 1 if scored else 0, "23'", "ESP", WHITE)
    if u >= 0.0: pill(img, (W / 2, 330), "THEY SCORE", RED, emo="😱", size=62, scale=back(u / 0.3))
    if u >= 1.0: outlined(img, (W / 2, 560), "0 - 1", 170, fill=WHITE, scale=back((u - 1.0) / 0.3), rot=3)
    return img

def s_zayn(t):  # 11.1 - 13.6
    u = t - 11.1; lay, d = new_layer()
    goal_net(d, 830, 1300, 300, 330, SS)
    shot = 1.35
    zx = lerp(120, 520, clamp(u / shot)); pose = run_pose(u, 10) if u < shot else dict(legA=-1.0 * (1 - eo((u - shot) / 0.3)) + 0.1, legB=0.25, armA=0.6, armB=-0.6, lean=0.1)
    if u > 1.9: pose = cheer(u, 0.2)
    player(d, zx, 1650, 490, **ZAYN, **pose)
    gx = lerp(930, 780, eo(u / 1.2)); dv = eo((u - shot - 0.05) / 0.3)
    player(d, gx, 1650 - 60 * math.sin(math.pi * clamp((u - shot) / 0.6)), 470, **THEIRGK, face=-1, legA=0.3, legB=-0.3,
           armA=lerp(0.4, 2.8, dv), armB=lerp(-0.4, 2.6, dv), lean=lerp(0.1, -0.45, dv))
    if u < shot: ball(d, zx + 45 + 10 * math.sin(u * 20), 1640, rot=u * 10)
    else:
        q = clamp((u - shot) / 0.28); bx, by = lerp(zx + 45, 1020, q), lerp(1640, 1360, q) - 90 * math.sin(math.pi * q)
        if q >= 1: bx, by = 1020, 1380 + 230 * eo((u - shot - 0.28) / 0.4)
        ball(d, bx, by, rot=u * 14)
    img = flatten(BG_DUSK, lay)
    scored = u >= shot + 0.28
    scoreboard(img, 1 if scored else 0, 1, "58'", "ESP", WHITE)
    if u < shot + 0.28: pill(img, (W / 2, 340), "ONE ON ONE", NAVY, emo="⚡", size=62, scale=back((u - 0.2) / 0.3))
    else:
        v = u - shot - 0.28; title_emoji(img, (W / 2, 300), "ZAYN", "⚽", 140, scale=back(v / 0.3))
        outlined(img, (W / 2, 470), "1 - 1", 130, fill=WHITE, scale=back((v - 0.15) / 0.3)); confetti(img, t - v, t, 70, 5)
    return img

def s_modric(t):  # 13.6 - 18.6
    u = t - 13.6; lay, d = new_layer()
    goal_net(d, 830, 1300, 300, 330, SS)
    jump_t = 2.35; head_t = 2.9
    jp = math.sin(math.pi * clamp((u - jump_t) / 0.85)) * 170
    mx = lerp(300, 560, eo((u - 1.4) / 1.0))
    if u < jump_t: mpose = run_pose(u, 8, 0.4) if u > 1.4 else dict(STAND)
    elif u < jump_t + 0.85: mpose = dict(legA=0.5, legB=-0.3, armA=-0.9, armB=0.9, lean=-0.1, jump=jp)
    else: mpose = cheer(u, 0)
    # defender jumps late, keeper flaps
    player(d, mx + 120, 1650, 470, **E4, legA=0.3, legB=-0.2, armA=2.6, armB=2.4, face=-1, jump=math.sin(math.pi * clamp((u - jump_t - 0.1) / 0.8)) * 90)
    player(d, 150, 1650, 470, **ZAC, **(cheer(u, 1) if u > head_t + 0.3 else STAND))
    player(d, mx, 1650, 500, **MODRIC, **mpose)
    player(d, 930, 1650, 470, **THEIRGK, face=-1, legA=0.2, legB=-0.2, armA=2.8 if u > head_t else 0.4, armB=2.6 if u > head_t else -0.4, jump=60 * math.sin(math.pi * clamp((u - head_t) / 0.5)))
    # corner: ball arcs in from top-left, meets Modric's head, flies into the net
    if 1.45 < u < head_t:
        q = (u - 1.45) / (head_t - 1.45); hx, hy = mx + 30, 1650 - 170 - 0.815 * 500 * PS
        ball(d, lerp(-30, hx, q), lerp(1250, hy, q) - 420 * math.sin(math.pi * q * 0.9), rot=u * 9)
    elif u >= head_t:
        q = clamp((u - head_t) / 0.3); bx, by = lerp(mx + 40, 1015, q), lerp(1650 - 170 - 0.815 * 500 * PS, 1390, q)
        if q >= 1: bx, by = 1015, 1400 + 220 * eo((u - head_t - 0.3) / 0.4)
        ball(d, bx, by, rot=u * 15)
    scored = u >= head_t + 0.3
    sh = (10 * math.sin(u * 70), 4 * math.sin(u * 53)) if head_t + 0.3 < u < head_t + 0.7 else (0, 0)
    img = flatten(BG_NIGHT, lay, sh)
    scoreboard(img, 2 if scored else 1, 1, "90'", "ESP", WHITE)
    if not scored:
        pill(img, (W / 2, 340), "90 MIN", RED, emo="⏱️", size=62, scale=back((u - 0.05) / 0.3))
        if u >= 1.35: pill(img, (W / 2, 520), "CORNER", NAVY, emo="🚩", size=58, rot=3, scale=back((u - 1.35) / 0.3))
    else:
        v = u - head_t - 0.3
        if v < 0.7: title_emoji(img, (W / 2, 330), "GOALLL!!!", "⚽", 130, scale=back(v / 0.3))
        else:
            title_emoji(img, (W / 2, 300), "MODRIC", "🎯", 130, scale=back((v - 0.7) / 0.3)); outlined(img, (W / 2, 470), "2 - 1", 140, fill=WHITE, scale=back((v - 0.8) / 0.3))
        confetti(img, t - v, t, 90, 7)
    return img

def s_end(t):  # 18.6 - 24
    u = t - 18.6; lay, d = new_layer()
    player(d, 250, 1650, 480, **ZAYN, **cheer(u, 0)); player(d, 470, 1650, 500, **MODRIC, **cheer(u, 1.4))
    player(d, 690, 1650, 470, **ZAC, **cheer(u, 2.6), face=-1); player(d, 880, 1650, 460, **SEVEN, **cheer(u, 3.3), face=-1)
    img = flatten(BG_NIGHT, lay)
    scoreboard(img, 2, 1, "FT", "ESP", WHITE)
    if t < 21.65:
        title_emoji(img, (W / 2, 300), "FIRST LEG", "✅", 120, scale=back((t - 18.75) / 0.3))
        if t >= 19.2: pill(img, (W / 2, 490), "SAN 2-1 ESP", ORANGE, size=62, scale=back((t - 19.2) / 0.3))
        if t >= 20.4: pill(img, (W / 2, 650), "NOT OVER YET", RED, emo="⚠️", size=56, rot=3, scale=back((t - 20.4) / 0.3))
    else:
        v = t - 21.65; outlined(img, (W / 2, 280), "PART 25", 120, scale=back(v / 0.3)); outlined(img, (W / 2, 420), "SECOND LEG", 110, fill=WHITE, scale=back((v - 0.1) / 0.3))
        pill(img, (W / 2, 600), "CAN WE FINISH IT?", YELLOW, fg=DARK, emo="👇", size=60, rot=0, scale=back((v - 0.9) / 0.3))
    confetti(img, 18.6, t, 60, 9)
    return img

SCENES = [(0, 2.9, s_var), (2.9, 4.6, s_through), (4.6, 9.0, s_qf), (9.0, 11.1, s_they), (11.1, 13.6, s_zayn), (13.6, 18.6, s_modric), (18.6, 26.51, s_end)]
XF = 0.12
def frame(t):
    for k, (a, b, fn) in enumerate(SCENES):
        if a <= t < b:
            img = fn(t)
            if k > 0 and t < a + XF:
                prev = SCENES[k - 1][2](a - 0.001); img = Image.blend(prev, img, (t - a) / XF)
            break
    caption(img, t)
    return img.convert("RGB")

# ---------------------------------------------------------------- audio: VO + crowd + whistle + kicks + cheers
SR = 44100; N = int(SR * DUR)
def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X /= np.sqrt(1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def add(y, s, t0, g=1.0):
    i = int(t0 * SR); j = min(len(y), i + len(s))
    if 0 <= i < len(y): y[i:j] += g * s[: j - i]
def env(L, a=0.05, r=0.6):
    x = np.arange(int(L * SR)) / SR; return np.minimum(1, x / a) * np.minimum(1, (L - x) / r)
def roar(L, g):
    nz = np.random.default_rng(int(L * 100)).standard_normal(int(L * SR)); return lp(nz, 1800) * env(L, 0.15, L * 0.6) * g
def kick():
    x = np.arange(int(0.12 * SR)) / SR; return np.sin(2 * np.pi * (140 + 200 * np.exp(-x * 40)) * x) * np.exp(-x * 35) * 0.8
def whistle(L=0.7):
    x = np.arange(int(L * SR)) / SR; return 0.25 * np.sin(2 * np.pi * (2900 + 120 * np.sin(2 * np.pi * 28 * x)) * x) * env(L, 0.02, 0.1)
def beep(f=880, L=0.12):
    x = np.arange(int(L * SR)) / SR; return 0.2 * np.sin(2 * np.pi * f * x) * env(L, 0.005, 0.03)
def make_audio(path):
    tmp = os.path.join(HERE, "_vo.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(A, "vo_part24.mp3"), "-ac", "1", "-ar", str(SR), tmp], check=True)
    with wave.open(tmp) as w: vo = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    os.remove(tmp); vo = vo[: int(18.30 * SR)]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(A, "vo_part24_tail.mp3"), "-ac", "1", "-ar", str(SR), tmp], check=True)
    with wave.open(tmp) as w: tail = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    os.remove(tmp); vo = np.concatenate([vo, np.zeros(int(0.15 * SR)), tail])
    y = np.zeros(N)
    bed = lp(np.random.default_rng(1).standard_normal(N), 900); bed *= 0.05 / (np.abs(bed).mean() + 1e-9) * 0.4
    y += bed
    for k in range(6): add(y, beep(880 if k % 2 == 0 else 660), 0.2 + k * 0.32)
    for t0, L, g in [(2.2, 2.4, 0.5), (9.55, 1.6, 0.18), (12.75, 2.0, 0.45), (16.8, 3.2, 0.6), (18.6, 4.5, 0.35)]: add(y, roar(L, 1.0), t0, g)
    add(y, whistle(0.8), 4.65); add(y, whistle(0.35), 18.62); add(y, whistle(0.35), 19.05); add(y, whistle(0.9), 19.5)
    for t0 in (9.25, 12.45, 14.95, 16.5): add(y, kick(), t0)
    y = y / (np.abs(y).max() + 1e-9) * 0.35
    add(y, vo, VO_AT, 1.0)
    tt = np.arange(N) / SR; y *= np.minimum(1, (DUR - tt) / 0.8)
    y = np.tanh(y * 1.1) / np.tanh(1.1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())

def main():
    out_dir = os.path.join(HERE, "out"); os.makedirs(out_dir, exist_ok=True); wav = os.path.join(HERE, "_audio.wav"); make_audio(wav)
    out = os.path.join(out_dir, "Part24.mp4")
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
        for s in sys.argv[2:]: frame(float(s)).save(os.path.join(HERE, "_preview", f"p_{s}.jpg"))
        sys.exit()
    main()
