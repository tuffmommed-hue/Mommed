"""BuildForBrandsCo - 25 s Instagram Reel (1080x1920, 30 fps).

All websites shown are fictional design concepts drawn in sites.py (not client work).
Voiceover: ElevenLabs "Lowell" (voice/bfb_vo_lowell.mp3). Music and effects are synthesised here.

  python3 make_bfb_reel.py              -> BuildForBrandsCo_Reel.mp4
  python3 make_bfb_reel.py preview 1 5  -> _preview/b_1.jpg ...
"""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops
import sites as S
from sites import F

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1080, 1920, 30, 25.0
OUT = os.path.join(HERE, "BuildForBrandsCo_Reel.mp4")
SAFE_W = 920
BLUE = (40, 120, 255); WHITE = (255, 255, 255); GREY = (170, 176, 190); BG = (14, 15, 18)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def lerp(a, b, p): return a + (b - a) * p

# ---------------------------------------------------------------- backgrounds
def make_bg(glow=0.22, cy=0.55, dark=1.0):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / (W * 0.8)) ** 2 + ((y - H * cy) / (H * 0.45)) ** 2)
    g = np.clip(1 - r, 0, 1) ** 2 * glow
    base = np.array(BG, np.float32) * dark
    arr = base[None, None] * (1 - g[..., None]) + np.array(BLUE, np.float32)[None, None] * g[..., None] * 0.55 + base * g[..., None]
    vig = np.clip(1 - 0.5 * (((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2) * 2.2, 0, 1)
    return Image.fromarray(np.clip(arr * vig[..., None], 0, 255).astype(np.uint8))
BG1 = make_bg(0.30, 0.55); BG_DARK = make_bg(0.18, 0.58, 0.55)

# ---------------------------------------------------------------- devices
def _shadowed(canvas, box, radius, blur, alpha, dy):
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([box[0], box[1] + dy, box[2], box[3] + dy], radius, fill=(0, 0, 0, alpha))
    return sh.filter(ImageFilter.GaussianBlur(blur))

# laptop: screen 1256x785 at (152, 82) inside a 1560x1080 canvas (room for the shadow)
LSX, LSY, LSW, LSH = 152, 82, 1256, 785
def _laptop_template():
    c = Image.new("RGBA", (1560, 1080), (0, 0, 0, 0))
    c.alpha_composite(_shadowed(c, (90, 860, 1470, 930), 40, 36, 190, 24))
    c.alpha_composite(_shadowed(c, (130, 60, 1430, 900), 30, 40, 120, 30))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([130, 60, 1430, 900], 30, fill=(30, 31, 36), outline=(70, 72, 80), width=3)
    d.ellipse([776, 68, 784, 76], fill=(60, 62, 70))
    # aluminium base with a soft gradient
    base = Image.new("RGBA", (1440, 46), (0, 0, 0, 0)); bd = ImageDraw.Draw(base)
    for y in range(46):
        v = int(205 - y * 2.4); bd.line([(0, y), (1440, y)], fill=(v, v + 2, v + 6, 255))
    m = Image.new("L", (1440, 46), 0); ImageDraw.Draw(m).rounded_rectangle([0, -30, 1440, 46], 30, fill=255)
    c.paste(base, (60, 896), m)
    d.rounded_rectangle([700, 896, 860, 908], 6, fill=(150, 152, 158))
    d.line([(60, 897), (1500, 897)], fill=(235, 237, 242), width=2)
    return c
LAPTOP = _laptop_template()
_sheen = None
def laptop(content):
    global _sheen
    c = LAPTOP.copy(); c.paste(content.resize((LSW, LSH), Image.BICUBIC), (LSX, LSY))
    if _sheen is None:
        y, x = np.mgrid[0:LSH, 0:LSW]; s = np.clip(1 - np.abs((x / LSW) - (y / LSH) * 0.55 - 0.18) * 3.2, 0, 1) * 26
        _sheen = Image.fromarray(np.dstack([np.full_like(s, 255), np.full_like(s, 255), np.full_like(s, 255), s]).astype(np.uint8), "RGBA")
    c.alpha_composite(_sheen, (LSX, LSY)); return c

# phone: screen 780x1688 at (80, 80) inside a 940x1880 canvas
PSX, PSY = 80, 80
def _phone_template():
    c = Image.new("RGBA", (940, 1880), (0, 0, 0, 0))
    c.alpha_composite(_shadowed(c, (60, 60, 880, 1828), 130, 40, 200, 30))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([60, 60, 880, 1828], 130, fill=(20, 20, 23), outline=(84, 86, 94), width=4)
    d.rounded_rectangle([54, 360, 62, 460], 4, fill=(70, 72, 80)); d.rounded_rectangle([878, 420, 886, 580], 4, fill=(70, 72, 80))
    return c
PHONE = _phone_template()
_pm = Image.new("L", (S.MW, S.MH), 0); ImageDraw.Draw(_pm).rounded_rectangle([0, 0, S.MW, S.MH], 110, fill=255)
def phone(content):
    c = PHONE.copy(); c.paste(content, (PSX, PSY), _pm)
    d = ImageDraw.Draw(c); d.rounded_rectangle([PSX + 280, PSY + 26, PSX + 500, PSY + 86], 30, fill=(0, 0, 0))
    sh = Image.new("RGBA", (S.MW, S.MH), (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(0, 0), (380, 0), (0, 900)], fill=(255, 255, 255, 16))
    c.paste(sh, (PSX, PSY), Image.fromarray(np.minimum(np.asarray(sh.getchannel("A")), np.asarray(_pm))))
    return c

def place(img, dev, cx, cy, scale):
    """paste a device canvas centred at (cx, cy); (cx, cy) is the centre of the device's screen"""
    w, h = max(1, int(dev.width * scale)), max(1, int(dev.height * scale))
    d = dev.resize((w, h), Image.BICUBIC)
    if dev.size == LAPTOP.size: ox, oy = (LSX + LSW / 2) * scale, (LSY + LSH / 2) * scale
    else: ox, oy = (PSX + S.MW / 2) * scale, (PSY + S.MH / 2) * scale
    img.paste(d, (int(cx - ox), int(cy - oy)), d)

def screen_point(cx, cy, scale, kind, sx, sy):
    """frame coordinates of a point (sx, sy) given in screen-content pixels"""
    if kind == "laptop": return cx + (sx * LSW / S.DW - LSW / 2) * scale, cy + (sy * LSH / S.DH - LSH / 2) * scale
    return cx + (sx - S.MW / 2) * scale, cy + (sy - S.MH / 2) * scale

# ---------------------------------------------------------------- UI overlays
def cursor(img, x, y, click=0.0):
    lay = Image.new("RGBA", (70, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = [(6, 4), (6, 62), (20, 49), (30, 72), (40, 68), (30, 45), (48, 45)]
    d.polygon(pts, fill=(255, 255, 255), outline=(10, 10, 10)); d.line(pts + [pts[0]], fill=(10, 10, 10), width=3)
    if click > 0:
        r = 10 + 30 * click; ring = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse([60 - r, 60 - r, 60 + r, 60 + r], outline=BLUE + (int(220 * (1 - click)),), width=5)
        img.paste(ring, (int(x - 60), int(y - 60)), ring)
    img.paste(lay, (int(x - 6), int(y - 4)), lay)

def tap(img, x, y, p):
    """touch indicator used in screen recordings: a soft circle that fades"""
    if not 0 <= p <= 1: return
    r = 34 + 26 * p; a = int(150 * (1 - p))
    lay = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([80 - r, 80 - r, 80 + r, 80 + r], fill=(255, 255, 255, a // 2), outline=(255, 255, 255, a), width=4)
    img.paste(lay, (int(x - 80), int(y - 80)), lay)

def text_line(img, words, cx, cy, size, t, t0, font="InterDisplay-Black", stagger=0.06, dur=0.35, rise=36, spacing=0, alpha=1.0):
    """words: list of (word, colour). Each word rises and fades in, one after another."""
    dd = ImageDraw.Draw(Image.new("L", (1, 1)))
    while True:  # shrink to stay inside the safe width
        f = F(font, size); sp = dd.textlength(" ", font=f)
        def wlen(s): return dd.textlength(s, font=f) + spacing * max(0, len(s) - 1)
        if sum(wlen(w) for w, _ in words) + sp * (len(words) - 1) <= SAFE_W or size < 20: break
        size -= 2
    widths = [wlen(w) for w, _ in words]; total = sum(widths) + sp * (len(words) - 1)
    x = cx - total / 2
    for k, ((w, col), ww) in enumerate(zip(words, widths)):
        p = eo((t - t0 - k * stagger) / dur) * alpha
        if p > 0.01:
            lay = Image.new("RGBA", (int(ww + 20), int(size * 1.5)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            if spacing:
                xx = 0
                for ch in w: ld.text((xx, size * 0.2), ch, font=f, fill=col + (int(255 * p),)); xx += dd.textlength(ch, font=f) + spacing
            else: ld.text((0, size * 0.2), w, font=f, fill=col + (int(255 * p),))
            img.paste(lay, (int(x), int(cy - size * 0.75 + rise * (1 - p))), lay)
        x += ww + sp

def words(s, hi=(), col=WHITE, hcol=BLUE): return [(w, hcol if w in hi else col) for w in s.split()]

def glitch(img, amt, seed):
    if amt <= 0: return img
    rng = np.random.default_rng(seed); a = np.asarray(img).copy()
    sh = int(26 * amt)
    a[..., 0] = np.roll(a[..., 0], sh, 1); a[..., 2] = np.roll(a[..., 2], -sh, 1)
    for _ in range(int(14 * amt) + 2):
        y0 = rng.integers(0, H - 40); hh = rng.integers(8, 90); dx = int(rng.integers(-140, 140) * amt)
        a[y0:y0 + hh] = np.roll(a[y0:y0 + hh], dx, 1)
        if rng.random() < 0.35: a[y0:y0 + hh, :, 2] = np.clip(a[y0:y0 + hh, :, 2].astype(int) + 90, 0, 255)
    noise = (rng.random((H, W)) < 0.015 * amt)[..., None] * 255
    a = np.clip(a.astype(int) + noise, 0, 255).astype(np.uint8)
    a[::3] = (a[::3] * (1 - 0.25 * amt)).astype(np.uint8)
    return Image.fromarray(a)

def whip(a_img, b_img, p):
    """fast push from one shot to the next with motion blur"""
    e = eio(p); off = int(W * e)
    out = Image.new("RGB", (W, H)); out.paste(a_img, (-off, 0)); out.paste(b_img, (W - off, 0))
    blur = math.sin(math.pi * p) * 28
    if blur > 1:
        k = int(blur); arr = np.asarray(out).astype(np.float32); acc = np.zeros_like(arr)
        for s in range(-k, k + 1, max(1, k // 4)): acc += np.roll(arr, s, 1)
        out = Image.fromarray((acc / len(range(-k, k + 1, max(1, k // 4)))).astype(np.uint8))
    return out

# ---------------------------------------------------------------- page caches
OLD = S.old_site(); AUTO_D = S.auto_desktop(); AUTO_M = S.auto_mobile(); GLOW_D = S.glow_desktop()
def auto_view(scroll): return AUTO_D.crop((0, int(scroll), S.DW, int(scroll) + S.DH))
def auto_mview(scroll): return AUTO_M.crop((0, int(scroll), S.MW, int(scroll) + S.MH))

# ---------------------------------------------------------------- scenes
def s1(t):  # 0-3 hook: dated site -> glitch -> premium redesign
    img = BG1.copy()
    if t < 1.55: content, push = OLD, 1.0 + 0.03 * t
    else: content, push = auto_view(70 * eio((t - 1.55) / 1.45)), 1.05 + 0.17 * eio((t - 1.55) / 1.45)
    sc = 0.92 * push; place(img, laptop(content), W / 2, 1060 + 40 * (push - 1), sc)
    if t < 1.55:  # visitor gets lost on the old site
        cx, cy = lerp(420, 700, eio(t / 1.2)), lerp(1000, 900, eio(t / 1.2)) + 30 * math.sin(t * 5)
        cursor(img, cx, cy)
    text_line(img, words("YOUR BUSINESS"), W / 2, 300, 92, t, -0.3, stagger=0.07)
    text_line(img, words("DESERVES BETTER.", hi=("BETTER.",)), W / 2, 410, 92, t, -0.16, stagger=0.07)
    if 1.40 <= t < 1.75:
        g = 1 - abs(t - 1.55) / 0.2; img = glitch(img, clamp(g) * 1.0, int(t * 1000))
    if 1.55 <= t < 1.68: img = Image.blend(img, Image.new("RGB", (W, H), (210, 225, 255)), 0.35 * (1 - (t - 1.55) / 0.13))
    return img

def s2a(t):  # 3.0-4.6 colourful product site
    img = BG1.copy(); cx, cy, sc = W / 2, 1060, 0.8 + 0.02 * t
    place(img, laptop(S.bloom_desktop(t + 3, scroll=int(40 * eio(t / 1.6)))), cx, cy, sc)
    px, py = screen_point(cx, cy, sc, "laptop", lerp(700, 180, eio(t / 1.0)), lerp(800, 610, eio(t / 1.0)))
    cursor(img, px, py, clamp((t - 1.1) / 0.35) if t > 1.1 else 0)
    text_line(img, words("MODERN WEBSITES.", hi=("WEBSITES.",)), W / 2, 330, 92, t, 0.0)
    return img

def s2b(t):  # 4.6-6.3 automotive site on laptop + phone
    img = BG1.copy()
    place(img, laptop(auto_view(780 * eio(t / 1.7))), 470, 1000, 0.66)
    place(img, phone(auto_mview(900 * eio((t - 0.1) / 1.6))), 860, 1180, 0.40 + 0.01 * t)
    text_line(img, words("MOBILE-FRIENDLY"), W / 2, 290, 92, t, 0.0)
    text_line(img, words("DESIGNS.", hi=("DESIGNS.",)), W / 2, 400, 92, t, 0.12)
    return img

def s2c(t):  # 6.3-8.0 online shop with a hover state
    img = BG1.copy(); cx, cy, sc = W / 2, 1060, 0.8 + 0.02 * t
    hv = eio((t - 0.95) / 0.3)
    place(img, laptop(S.lune_desktop(hover=hv, scroll=int(560 * eio(t / 0.9)))), cx, cy, sc)
    px, py = screen_point(cx, cy, sc, "laptop", lerp(1200, 560, eio((t - 0.3) / 0.7)), lerp(300, 440, eio((t - 0.3) / 0.7)))
    cursor(img, px, py)
    text_line(img, words("BUILT FOR YOUR BRAND.", hi=("BRAND.",)), W / 2, 330, 88, t, 0.0)
    return img

def s3(t):  # 8-14 mobile booking flow on a phone
    img = BG1.copy(); sc = 0.64 + 0.015 * t / 6; cx, cy = W / 2, 1110
    sel_p = eio((t - 0.65) / 0.2) if t > 0.6 else 0; sel = 0 if t > 0.6 else -1
    date_p = eio((t - 1.35) / 0.2) if t > 1.3 else 0; date = 1 if t > 1.3 else -1
    base = S.glow_mobile(sel, sel_p, date, date_p, menu=eio((t - 4.38) / 0.35) if t > 4.35 else 0.0,
                         contact_pulse=math.sin(math.pi * clamp((t - 5.05) / 0.35)))
    if t < 2.05: content = base
    elif t < 2.4:  # chat app slides up
        p = eio((t - 2.05) / 0.35); content = base.copy(); ch = S.chat_screen(); content.paste(ch, (0, int(S.MH * (1 - p))))
    elif t < 3.7: content = S.chat_screen()
    elif t < 4.0:  # back to the site
        p = eio((t - 3.7) / 0.3); content = S.chat_screen().copy(); content.paste(base, (int(S.MW * (1 - p)), 0))
    else: content = base
    place(img, phone(content), cx, cy, sc)
    # taps
    for t0, (sx, sy) in [(0.6, (390, 445)), (1.3, (296, 1150)), (1.85, (390, S.MH - 150)), (4.3, (705, 150)), (5.0, (420, 960))]:
        x, y = screen_point(cx, cy, sc, "phone", sx, sy); tap(img, x, y, (t - t0) / 0.45)
    if 2.5 < t < 3.7:  # the message is pre-filled, not sent
        a = eo((t - 2.5) / 0.3) * clamp((3.7 - t) / 0.2)
        text_line(img, [("Pre-filled", GREY), ("message.", GREY), ("Ready", WHITE), ("to", WHITE), ("send.", WHITE)], W / 2, 410, 40, t, 2.5, font="Inter-SemiBold", stagger=0.03, rise=10, alpha=a)
    for t0, t1, s, hi in [(0.0, 1.95, "EASY ENQUIRIES.", "ENQUIRIES."), (1.95, 3.9, "WHATSAPP BOOKINGS.", "BOOKINGS."), (3.9, 6.1, "SMOOTH EXPERIENCE.", "EXPERIENCE.")]:
        if t0 <= t < t1: text_line(img, words(s, hi=(hi,)), W / 2, 300, 84, t, t0 + 0.02, alpha=clamp((t1 - t) / 0.15))
    return img

def s4(t):  # 14-20 wireframe -> design -> laptop + phone
    img = BG1.copy()
    if t < 1.0: content = S.glow_wireframe(eio(t / 0.95))
    elif t < 1.8:  # scan line reveals the finished design
        p = eio((t - 1.0) / 0.8); y = int(S.DH * p)
        content = S.glow_wireframe(1.0); content.paste(GLOW_D.crop((0, 0, S.DW, y)), (0, 0))
        ImageDraw.Draw(content).rectangle([0, y - 3, S.DW, y + 3], fill=BLUE)
    else: content = GLOW_D
    m = eio((t - 1.85) / 0.75)
    lx, ly, ls = lerp(W / 2, 455, m), lerp(1040, 1010, m), lerp(0.8, 0.64, m) + 0.012 * max(0, t - 2.6)
    place(img, laptop(content), lx, ly, ls)
    if 1.75 < t < 2.3:  # soft finishing bloom
        g = math.sin(math.pi * (t - 1.75) / 0.55); glow = Image.new("RGB", (W, H), (120, 170, 255))
        img = Image.blend(img, glow, 0.10 * g)
    if m > 0:
        place(img, phone(S.glow_mobile(0, 1, 1, 1)), lerp(1350, 865, m), 1180, 0.40 + 0.008 * max(0, t - 2.6))
    if t > 2.3:  # "PREVIEW" badge on the screen
        a = eo((t - 2.3) / 0.3); x, y = screen_point(lx, ly, ls, "laptop", 60, 110)
        lay = Image.new("RGBA", (190, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([0, 0, 189, 55], 28, fill=BLUE + (int(240 * a),)); d.text((95, 28), "PREVIEW", font=F("Inter-Bold", 24), fill=(255, 255, 255, int(255 * a)), anchor="mm")
        img.paste(lay, (int(x), int(y)), lay)
    text_line(img, words("SEE YOUR"), W / 2, 290, 100, t, 1.45)
    text_line(img, words("WEBSITE FIRST.", hi=("FIRST.",)), W / 2, 405, 100, t, 1.6)
    text_line(img, words("Custom preview before you decide.", col=GREY), W / 2, 530, 44, t, 2.1, font="Inter-Medium", stagger=0.04, rise=16)
    return img

def wordmark(img, cy, t, t0, size=82, a=1.0):
    text_line(img, [("BUILD", WHITE), ("FOR", WHITE), ("BRANDS", WHITE), ("CO.", BLUE)], W / 2, cy, size, t, t0, stagger=0.08, spacing=2, alpha=a)

def cta(img, cy, t, t0, scale=1.0):
    p = eo((t - t0) / 0.4)
    if p <= 0: return
    label = "BOOK YOUR WEBSITE NOW"; f = F("Inter-Black", int(46 * scale))
    tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(label, font=f); bw, bh = int(tw + 90 * scale), int(118 * scale)
    lay = Image.new("RGBA", (bw + 80, bh + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([40, 40, 40 + bw, 40 + bh], bh // 2, fill=BLUE + (150,)); lay = lay.filter(ImageFilter.GaussianBlur(22)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([40, 40, 40 + bw, 40 + bh], bh // 2, fill=BLUE + (255,))
    d.text((40 + bw / 2, 40 + bh / 2), label, font=f, fill=WHITE, anchor="mm")
    s = 0.85 + 0.15 * p; lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.BICUBIC)
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * p)))
    img.paste(lay, (int(W / 2 - lay.width / 2), int(cy - lay.height / 2)), lay)

def s5(t):  # 20-25 final call to action
    img = BG_DARK.copy(); push = 1.0 + 0.05 * eio(t / 3.6)
    fade = 1 - eio((t - 3.0) / 0.45)
    if fade > 0:
        dev = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tmp = Image.new("RGB", (W, H)); tmp.paste(img)
        place(tmp, laptop(S.bloom_desktop(t + 20)), W / 2 - 60 * push, 930, 0.70 * push)
        place(tmp, phone(auto_mview(0)), W / 2 + 290 * push, 1010, 0.38 * push)
        img = Image.blend(img, tmp, fade)
    final = eio((t - 3.0) / 0.5)
    wy = lerp(290, 820, final); wordmark(img, wy, t, 0.25, size=int(lerp(80, 92, final)))
    text_line(img, words("YOUR BRAND. YOUR WEBSITE.", col=GREY), W / 2, wy + 105, 40, t, 0.75, font="Inter-SemiBold", stagger=0.05, rise=14, spacing=3)
    cta(img, lerp(1455, 1100, final), t, 1.55)
    if final > 0:  # contact details on the closing card
        text_line(img, [("BuildForBrandsCo.com", WHITE)], W / 2, 1255, 46, t, 3.3, font="Inter-Bold", stagger=0, rise=12)
        text_line(img, [("buildforbrandsco@gmail.com", GREY)], W / 2, 1325, 38, t, 3.45, font="Inter-Medium", stagger=0, rise=12)
    if final > 0:  # underline sweep under the wordmark
        d = ImageDraw.Draw(img); x0 = W / 2 - 380; d.rounded_rectangle([x0, wy + 160, x0 + 760 * eio((t - 3.25) / 0.5), wy + 166], 3, fill=BLUE)
    return img

SHOTS = [(0.0, 3.0, s1), (3.0, 4.6, s2a), (4.6, 6.3, s2b), (6.3, 8.0, s2c), (8.0, 14.0, s3), (14.0, 20.0, s4), (20.0, 25.0, s5)]
WHIPS = {3.0, 4.6, 6.3, 8.0}   # fast pushes between the opening shots
XF = 0.24
def frame(t):
    for k, (a, b, fn) in enumerate(SHOTS):
        if a <= t < b or (k == len(SHOTS) - 1 and t >= a):
            img = fn(t - a)
            if k + 1 < len(SHOTS) and b in WHIPS and t > b - XF / 2:
                p = (t - (b - XF / 2)) / XF; n = SHOTS[k + 1]; img = whip(img, n[2](t - n[0]), p)
            elif k > 0 and a in WHIPS and t < a + XF / 2:
                p = (t - (a - XF / 2)) / XF; pv = SHOTS[k - 1]; img = whip(pv[2](t - pv[0]), img, p)
            elif k > 0 and a == 20.0 and t < a + 0.25:  # fade through black into the final card
                img = Image.blend(Image.new("RGB", (W, H)), img, eio((t - a) / 0.25))
            elif k + 1 < len(SHOTS) and b == 20.0 and t > b - 0.25:
                img = Image.blend(Image.new("RGB", (W, H)), img, eio((b - t) / 0.25))
            elif k > 0 and a not in WHIPS and t < a + 0.3:  # soft dissolve for the slower scenes
                pv = SHOTS[k - 1]; img = Image.blend(pv[2](t - pv[0]), img, eio((t - a) / 0.3))
            return img

# ---------------------------------------------------------------- audio
SR = 44100; N = int(SR * DUR)
def add(y, s, t0, g=1.0):
    i = int(t0 * SR); j = min(len(y), i + len(s))
    if 0 <= i < len(y): y[i:j] += g * s[: j - i]
def lowpass(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / np.sqrt(1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def env(L, a=0.005, d=0.3):
    t = np.arange(L) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def saw(f, L, det=0.0):
    t = np.arange(L) / SR; return 2 * np.mod(t * f * (1 + det), 1) - 1
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def music():
    y = np.zeros(N); beat = 0.5; rng = np.random.default_rng(5)
    prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]   # Am F C G
    pad = np.zeros(N); bass = np.zeros(N)
    for k in range(int(DUR / 2) + 1):
        ch = prog[k % 4]; t0 = k * 2.0; L = int(2.2 * SR)
        if t0 >= DUR: break
        e = np.minimum(1, np.arange(L) / SR / 0.15) * np.minimum(1, (2.2 - np.arange(L) / SR) / 0.25)
        for m in ch:
            for dt in (-0.004, 0.004): add(pad, saw(hz(m), L, dt) * e * 0.05, t0)
        for b in range(4):  # 8th-note sub pulse, sidechain feel
            bt = t0 + b * beat
            for h in (0, 0.25):
                L2 = int(0.24 * SR); tt = np.arange(L2) / SR
                add(bass, np.sin(2 * np.pi * hz(ch[0] - 24) * tt) * np.minimum(1, tt / 0.03) * np.exp(-tt / 0.18) * 0.32, bt + h)
    pad = lowpass(pad, 1400)
    pump = np.ones(N); t = np.arange(N) / SR
    ph = np.mod(t, beat) / beat; pump = 0.45 + 0.55 * np.minimum(1, ph / 0.35)
    y += pad * pump + bass
    # arp plucks (16ths) from the reveal on
    for k in range(int((DUR - 1.55) / 0.125)):
        tt0 = 1.55 + k * 0.125; ch = prog[int(tt0 // 2) % 4]; m = ch[[0, 1, 2, 1][k % 4]] + 12 + (12 if k % 8 == 7 else 0)
        L = int(0.2 * SR); x = np.arange(L) / SR
        add(y, (np.sin(2 * np.pi * hz(m) * x) + 0.3 * np.sin(4 * np.pi * hz(m) * x)) * env(L, 0.002, 0.06) * 0.06, tt0)
    # drums
    for k in range(int(DUR / beat)):
        bt = k * beat
        if bt < 1.5:  # tense ticking before the redesign
            n = int(0.03 * SR); add(y, rng.standard_normal(n) * env(n, 0.001, 0.008) * 0.06, bt); continue
        L = int(0.3 * SR); x = np.arange(L) / SR
        add(y, np.sin(2 * np.pi * (48 + 110 * np.exp(-x * 40)) * x) * np.exp(-x * 9) * 0.55, bt)          # kick
        n = int(0.05 * SR); hh = np.diff(np.concatenate([[0], rng.standard_normal(n)])) * env(n, 0.001, 0.012) * 0.09
        add(y, hh, bt + beat / 2); add(y, hh * 0.5, bt + beat / 4); add(y, hh * 0.5, bt + 3 * beat / 4)
        if k % 2 == 1:
            n = int(0.18 * SR); add(y, lowpass(rng.standard_normal(n), 5000) * env(n, 0.001, 0.05) * 0.22, bt)  # clap
    return y

def impact(g=1.0, L=2.2):
    x = np.arange(int(L * SR)) / SR; rng = np.random.default_rng(1)
    boom = np.sin(2 * np.pi * (38 + 70 * np.exp(-x * 12)) * x) * np.exp(-x * 2.2)
    hit = lowpass(rng.standard_normal(len(x)), 900) * np.exp(-x * 10) * 0.6
    return (boom + hit) * g

def whoosh(L=0.45, g=0.25, rise=True):
    x = np.arange(int(L * SR)) / SR; nz = np.random.default_rng(9).standard_normal(len(x))
    e = np.exp(-((x - L * (0.7 if rise else 0.3)) / (L * 0.22)) ** 2)
    return lowpass(nz, 2600) * e * g * 2.5

def glitch_sfx():
    L = int(0.35 * SR); rng = np.random.default_rng(3); s = np.zeros(L)
    for k in range(9):
        i = rng.integers(0, L - 2000); n = rng.integers(600, 2400); f = rng.uniform(300, 3000)
        seg = np.sign(np.sin(2 * np.pi * f * np.arange(n) / SR)) * 0.25 + rng.standard_normal(n) * 0.2
        s[i:i + n] += np.round(seg * 4) / 4
    return s * 0.5

def click(g=0.25):
    L = int(0.04 * SR); x = np.arange(L) / SR
    return (np.sin(2 * np.pi * 2400 * x) * np.exp(-x * 160) + np.random.default_rng(4).standard_normal(L) * np.exp(-x * 300) * 0.3) * g

def chime(g=0.18):
    L = int(1.6 * SR); x = np.arange(L) / SR
    return sum(np.sin(2 * np.pi * hz(m) * x) * np.exp(-x * 2.5) for m in (76, 81, 88)) * g * np.minimum(1, x / 0.004)

VO = os.path.join(HERE, "voice", "bfb_vo_lowell.mp3")
VO_PARTS = [(0.00, 2.70, 0.15), (3.00, 7.32, 3.25), (7.60, 12.25, 8.35), (12.56, 16.13, 14.40), (16.48, 19.75, 20.60)]
def make_audio(path):
    y = music()
    for t0 in (3.0, 4.6, 6.3, 8.0): add(y, whoosh(), t0 - 0.32)
    add(y, whoosh(0.6, 0.2), 13.75); add(y, whoosh(0.8, 0.22), 19.6); add(y, whoosh(0.7, 0.15, False), 15.0)
    add(y, glitch_sfx(), 1.38); add(y, impact(0.9), 1.55); add(y, impact(0.55), 23.05)
    for t0 in (4.1, 8.6, 9.3, 9.85, 12.3, 13.0): add(y, click(), t0)
    add(y, chime(), 15.8)
    y[: int(1.55 * SR)] *= 0.8
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VO, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    src = np.frombuffer(raw, "<i2").astype(np.float64) / 32768
    vo = np.zeros(N); act = np.zeros(N)
    for s0, s1, at in VO_PARTS:
        seg = src[int(s0 * SR):int(s1 * SR)].copy(); f = int(0.015 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        i = int(at * SR); j = min(N, i + len(seg)); vo[i:j] += seg[: j - i]; act[i:j] = 1
    k = int(0.25 * SR); e = np.convolve(act, np.ones(k) / k, mode="same")
    y = y / (np.abs(y).max() + 1e-9) * 0.55
    y = y * (1 - 0.55 * np.clip(e * 1.4, 0, 1))
    t = np.arange(N) / SR; y *= np.minimum(1, (DUR - t) / 0.9)
    vo = vo / (np.abs(vo).max() + 1e-9) * 0.9
    out = np.tanh((y + vo) * 1.1) * 0.92
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes())

def main():
    wav = os.path.join(HERE, "_audio.wav"); make_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-t", str(DUR), "-movflags", "+faststart", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(FPS * DUR)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print("wrote", OUT)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        os.makedirs(os.path.join(HERE, "_preview"), exist_ok=True)
        for s in sys.argv[2:]: frame(float(s)).save(os.path.join(HERE, "_preview", f"b_{s}.jpg"))
        sys.exit()
    main()
