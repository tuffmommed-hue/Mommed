"""Kits & Bits - The Case of the Missing Tree Star: 15 s vertical Reel (1080x1920, 30 fps).

Parent-filmed feel: real photos, handheld drift, Instagram-style text labels, soft sleigh-bell beat,
one bell ding when the hands go up, warm voiceover (ElevenLabs "Lyan") that says the on-screen text.
Drop the real cover in assets/cover.png (any size, portrait) to replace the stand-in cover everywhere.
Photos (Pexels, not committed) go in assets/photos/: phone.jpg 6278753, reading.jpg 5791699,
vote2.jpg 5778899, lights.jpg 1722968.

  python3 make_kitsbits_reel.py              -> Kits_and_Bits_Missing_Tree_Star.mp4
  python3 make_kitsbits_reel.py preview 1 5  -> _preview/k_1.jpg ...
"""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(HERE, "assets", "photos")
W, H, FPS, DUR = 1080, 1920, 30, 15.0
OUT = os.path.join(HERE, "Kits_and_Bits_Missing_Tree_Star.mp4")

BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_fc = {}
def F(path, size):
    k = (path, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]

RED, DEEP, GOLD, CREAM = (178, 22, 34), (92, 8, 16), (232, 186, 86), (255, 248, 235)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def back_out(x, s=1.7): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2

# ---------------- cover ----------------
def star(cx, cy, R, r=None):
    r = r or R * 0.42
    return [(cx + (R if k % 2 == 0 else r) * math.cos(-math.pi / 2 + k * math.pi / 5),
             cy + (R if k % 2 == 0 else r) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]

def cover_standin():
    """red-and-gold stand-in until the real cover is dropped in assets/cover.png"""
    cw, ch = 900, 1200
    y = np.linspace(0, 1, ch)[:, None]; x = np.linspace(-1, 1, cw)[None, :]
    g = np.clip(1 - 0.55 * (x ** 2 + (y - 0.35) ** 2), 0, 1)[..., None]
    arr = np.array(DEEP)[None, None] * (1 - g) + np.array(RED)[None, None] * g
    c = Image.fromarray(arr.astype(np.uint8)); d = ImageDraw.Draw(c, "RGBA")
    rng = np.random.default_rng(4)
    for _ in range(70):  # soft gold sparkles
        px, py, s = rng.uniform(0, cw), rng.uniform(0, ch), rng.uniform(2, 6)
        d.ellipse([px - s, py - s, px + s, py + s], fill=GOLD + (int(rng.uniform(40, 120)),))
    d.rounded_rectangle([22, 22, cw - 22, ch - 22], 36, outline=GOLD, width=10)
    d.rounded_rectangle([44, 44, cw - 44, ch - 44], 26, outline=GOLD + (120,), width=3)
    d.text((cw / 2, 120), "KITS & BITS", font=F(BOLD, 40), fill=GOLD, anchor="mm")
    d.text((cw / 2, 172), "A CHRISTMAS MYSTERY GAME", font=F(SEMI, 30), fill=CREAM, anchor="mm")
    # empty dashed star where the tree star should be
    pts = star(cw / 2, 430, 175)
    for k in range(10):
        a, b = pts[k], pts[(k + 1) % 10]
        for s in range(0, 10, 2):
            t0, t1 = s / 10, (s + 1) / 10
            d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=GOLD, width=9)
    d.text((cw / 2, 445), "?", font=F(BLACK, 150), fill=CREAM, anchor="mm")
    d.text((cw / 2, 720), "THE CASE OF THE", font=F(BOLD, 52), fill=CREAM, anchor="mm")
    d.text((cw / 2, 830), "MISSING", font=F(BLACK, 128), fill=GOLD, anchor="mm")
    d.text((cw / 2, 960), "TREE STAR", font=F(BLACK, 116), fill=GOLD, anchor="mm")
    d.text((cw / 2, 1080), "4 clues  ·  1 phone  ·  everyone votes", font=F(SEMI, 32), fill=CREAM, anchor="mm")
    return c

_cp = os.path.join(HERE, "assets", "cover.png")
COVER = Image.open(_cp).convert("RGB") if os.path.exists(_cp) else cover_standin()

# ---------------- photos ----------------
_img = {}
def photo(name):
    if name not in _img: _img[name] = Image.open(os.path.join(PH, name + ".jpg")).convert("RGB")
    return _img[name]

def persp_coeffs(dst, src):
    """coefficients for Image.transform(PERSPECTIVE): maps output (dst) points to input (src) points"""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def phone_with_cover():
    """put the cover on the real phone's blank screen (perspective-matched, keeps notch and rounded corners)"""
    im = photo("phone"); iw, ih = im.size
    quad = [(1321.0, 108.1), (1694.2, 84.7), (1814.2, 864.1), (1412.4, 896.0)]  # screen corners in phone.jpg
    sw, sh = 460, 960  # screen content: dark viewer with the cover
    scr = Image.new("RGB", (sw, sh), (16, 10, 12))
    cv = COVER.copy(); cv.thumbnail((sw - 30, sh - 200), Image.LANCZOS)
    scr.paste(cv, ((sw - cv.width) // 2, (sh - cv.height) // 2 + 20))
    dd = ImageDraw.Draw(scr)
    dd.text((sw / 2, 95), "The Case of the Missing Tree Star", font=F(SEMI, 19), fill=(235, 225, 215), anchor="mm")
    dd.text((sw / 2, sh - 70), "Tap to start", font=F(BOLD, 22), fill=GOLD, anchor="mm")
    warped = scr.transform((iw, ih), Image.PERSPECTIVE, persp_coeffs(quad, [(0, 0), (sw, 0), (sw, sh), (0, sh)]), Image.BICUBIC)
    poly = Image.new("L", (iw, ih), 0); ImageDraw.Draw(poly).polygon(quad, fill=255)
    white = im.convert("L").point(lambda v: 255 if v > 170 else 0)
    mask = Image.fromarray(np.minimum(np.asarray(poly), np.asarray(white))).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    warped = ImageEnhance.Brightness(warped).enhance(0.95)
    out = im.copy(); out.paste(warped, (0, 0), mask)
    # faint glass sheen so it reads as a screen
    sheen = Image.new("L", (iw, ih), 0); ImageDraw.Draw(sheen).polygon([(1321, 108), (1560, 92), (1380, 520), (1340, 520)], fill=22)
    out.paste(Image.new("RGB", (iw, ih), (255, 255, 255)), (0, 0), Image.fromarray(np.minimum(np.asarray(sheen), np.asarray(mask))))
    return out

def kb(im, cx, cy, z):
    """9:16 crop centred at (cx, cy) (fractions), zoom z (1 = tallest fit)"""
    iw, ih = im.size; ar = W / H
    ch = min(ih, iw / ar) / z; cw = ch * ar
    x0 = clamp(cx * iw - cw / 2, 0, iw - cw); y0 = clamp(cy * ih - ch / 2, 0, ih - ch)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))

def hand(t, amt=1.0):
    """slow handheld drift (phone camera)"""
    return (amt * 0.004 * (math.sin(t * 1.3) + 0.5 * math.sin(t * 2.9 + 1)),
            amt * 0.004 * (math.sin(t * 1.1 + 2) + 0.5 * math.sin(t * 3.4)))

def warm(img, k=1.04):
    r, g, b = img.split()
    return Image.merge("RGB", (r.point(lambda v: min(255, int(v * k))), g, b.point(lambda v: int(v / k))))

# ---------------- text (Instagram-style label, kept clear of bottom & right UI) ----------------
TEXT_CX = W / 2 - 30          # nudged left, away from the right-hand buttons
MAX_W = 860
def label(img, lines, cy, a=1.0, size=58, scale=1.0):
    if a <= 0.01 or scale <= 0.01: return
    f = F(BLACK, size); pad_x, pad_y, gap = 34, 18, 6
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    ws = [tmp.textlength(s, font=f) for s in lines]; lh = size * 1.18
    bw = int(max(ws) + 2 * pad_x); bh = int(len(lines) * lh + 2 * pad_y + (len(lines) - 1) * gap)
    lay = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([20, 26, 20 + bw, 26 + bh], 22, fill=(0, 0, 0, 70))  # soft drop shadow
    lay = lay.filter(ImageFilter.GaussianBlur(6)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([20, 20, 20 + bw, 20 + bh], 22, fill=(255, 255, 255, 245))
    for k, s in enumerate(lines):
        d.text((20 + bw / 2, 20 + pad_y + lh / 2 + k * (lh + gap)), s, font=f, fill=(18, 18, 18), anchor="mm")
    if scale != 1.0: lay = lay.resize((max(1, int(lay.width * scale)), max(1, int(lay.height * scale))), Image.BICUBIC)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.paste(lay, (int(TEXT_CX - lay.width / 2), int(cy - lay.height / 2)), lay)

def pop(t, t0, d=0.3): return back_out((t - t0) / d) if t >= t0 else 0.0

def emoji(ch, size):
    f = F(EMOJI, 109); im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
    im = im.crop(im.getbbox()); return im.resize((size, int(im.height * size / im.width)), Image.LANCZOS)
SUSPECTS = None
def suspect_chip(ch, name):
    cw, chh = 250, 250
    c = Image.new("RGBA", (cw + 30, chh + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([15, 21, 15 + cw, 21 + chh], 30, fill=(0, 0, 0, 80)); c = c.filter(ImageFilter.GaussianBlur(6)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([15, 15, 15 + cw, 15 + chh], 30, fill=(255, 255, 255, 240))
    e = emoji(ch, 120); c.paste(e, (15 + (cw - e.width) // 2, 40), e)
    d.text((15 + cw / 2, 15 + chh - 48), name, font=F(BLACK, 32), fill=(18, 18, 18), anchor="mm")
    return c

# ---------------- scenes ----------------
PHONE_IMG = None
def s_phone(t):  # 0 - 3: phone with the cover comes up into frame at the table
    global PHONE_IMG
    if PHONE_IMG is None: PHONE_IMG = warm(phone_with_cover(), 1.03)
    e = ease_out(t / 0.8); dx, dy = hand(t)
    img = kb(PHONE_IMG, 0.640 + dx, 0.5 + dy, 1.0 + 0.12 * (1 - e) + 0.012 * t)
    if e < 1:  # phone is lifted into frame: picture rises from below
        sh = int(260 * (1 - e)); img = Image.fromarray(np.roll(np.asarray(img), sh, axis=0)); img.paste(img.crop((0, sh, W, sh + 1)).resize((W, max(1, sh))), (0, 0)) if sh else None
    label(img, ["Christmas dinner game.", "No printer needed."], 1400, 1.0, 58)
    return img

def s_read(t):  # 3 - 7: one person reads the clues to the table (screen faces her)
    dx, dy = hand(t + 3)
    img = warm(kb(photo("reading"), 0.715 + dx, 0.52 + dy, 1.0 + 0.06 * ease_io(t / 4)), 1.02)
    label(img, ["One person reads 4 clues."], 300, 1, 58, pop(t, 0.0, 0.3))
    return img

def s_vote(t):  # 7 - 11: hands up to vote + three suspects (no culprit shown)
    global SUSPECTS
    if SUSPECTS is None: SUSPECTS = [suspect_chip("🧝", "Elf"), suspect_chip("🦌", "Reindeer"), suspect_chip("⛄", "Snowman")]
    dx, dy = hand(t + 7, 1.3)
    z = 1.0 + 0.06 * (1 - ease_out(t / 0.35)) + 0.03 * ease_io(t / 4)  # quick punch as the hands go up
    img = warm(kb(photo("vote2"), 0.615 + dx, 0.5 + dy, z), 1.02)
    if t < 0.12: img = Image.blend(img, Image.new("RGB", (W, H), (255, 250, 235)), 0.35 * (1 - t / 0.12))
    label(img, ["Everyone votes", "before the reveal."], 300, 1, 58, pop(t, 0.12, 0.3))
    xs = [TEXT_CX - 280, TEXT_CX, TEXT_CX + 280]
    for k, (chip, x) in enumerate(zip(SUSPECTS, xs)):
        s = pop(t, 0.55 + 0.2 * k, 0.32)
        if s > 0.01:
            c = chip.resize((max(1, int(chip.width * s)), max(1, int(chip.height * s))), Image.BICUBIC)
            img.paste(c, (int(x - c.width / 2), int(1290 - c.height / 2)), c)
    return img

END_BG = None; END_COVER = None
def s_cover(t):  # 11 - 15: hold on the cover, last ~1.5 s completely still
    global END_BG, END_COVER
    if END_BG is None:
        bg = kb(photo("vote2"), 0.2, 0.35, 1.0).filter(ImageFilter.GaussianBlur(28))
        END_BG = ImageEnhance.Brightness(warm(bg, 1.04)).enhance(0.62)
        cv = COVER.copy(); cv.thumbnail((700, 930), Image.LANCZOS)
        sh = Image.new("RGBA", (cv.width + 120, cv.height + 120), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([60, 78, cv.width + 60, cv.height + 78], 24, fill=(0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(22)); sh.paste(cv, (60, 60)); END_COVER = sh
    img = END_BG.copy()
    s = 0.92 + 0.08 * ease_out(t / 0.6)
    c = END_COVER if s >= 0.999 else END_COVER.resize((int(END_COVER.width * s), int(END_COVER.height * s)), Image.BICUBIC)
    img.paste(c, (int(TEXT_CX - c.width / 2), int(1020 - c.height / 2)), c)
    label(img, ["15 min · Ages 7+"], 255, 1, 60, pop(t, 0.05, 0.3))
    label(img, ["$5 · Link in bio."], 395, 1, 60, pop(t, 2.25, 0.3))
    return img

SCENES = [(0.0, 3.0, s_phone), (3.0, 7.0, s_read), (7.0, 11.0, s_vote), (11.0, 15.0, s_cover)]
def frame(t):
    for a, b, fn in SCENES:
        if a <= t < b or (fn is s_cover and t >= a): return fn(t - a)

# ---------------- audio ----------------
SR = 44100
VO = os.path.join(HERE, "voice", "kb_vo_lyan.mp3")
VO_PARTS = [  # (source start, source end, place at, tempo)
    (0.00, 2.95, 0.25, 1.0),    # Christmas dinner game. No printer needed.
    (3.05, 5.02, 3.25, 1.0),    # One person reads four clues.
    (5.10, 7.20, 7.25, 1.0),    # Everyone votes before the reveal!
    (7.40, 11.96, 10.95, 1.12), # Fifteen minutes. Ages seven and up. Five dollars, link in bio.
]
def add(y, s, t0):
    i = int(t0 * SR); j = min(len(y), i + len(s))
    if i < len(y): y[i:j] += s[: j - i]

def bell(f0, gain, decay=1.6, L=3.5):
    t = np.arange(int(L * SR)) / SR
    return gain * sum(a * np.sin(2 * np.pi * f0 * m * t) * np.exp(-t * decay * (1 + 0.6 * k))
                      for k, (m, a) in enumerate([(1, 1), (2.76, .45), (5.4, .22), (8.9, .1)])) * np.minimum(1, t / 0.003)

def music():
    n = int(SR * DUR); t = np.arange(n) / SR; y = np.zeros(n)
    beat = 0.6  # 100 bpm
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [(60, 64, 67, 72), (57, 60, 64, 69), (53, 57, 60, 65), (55, 59, 62, 67)]  # C Am F G
    bar = beat * 4
    for k in range(int(DUR / bar) + 1):  # soft warm pad + celesta-ish arpeggio
        ch = chords[k % 4]; i0 = int(k * bar * SR); L = min(n - i0, int((bar + 0.8) * SR))
        if L <= 0: break
        x = np.arange(L) / SR; env = np.minimum(1, x / 0.5) * np.exp(-np.maximum(0, x - bar) * 4)
        for m in ch: add(y, env * 0.035 * (np.sin(2 * np.pi * hz(m) * x) + 0.2 * np.sin(4 * np.pi * hz(m) * x)), k * bar)
        for j in range(8):
            m = ch[[0, 2, 1, 3, 2, 1, 3, 2][j]] + 12; L2 = int(1.2 * SR); x2 = np.arange(L2) / SR
            add(y, 0.05 * np.sin(2 * np.pi * hz(m) * x2) * np.exp(-x2 * 4) * np.minimum(1, x2 / 0.005), k * bar + j * beat / 2)
    rng = np.random.default_rng(7)
    b = 0.0
    while b < DUR:  # sleigh bells on 8ths, soft kick on 1 and 3
        for h in range(2):
            m = int(0.12 * SR); nz = rng.standard_normal(m); x = np.arange(m) / SR
            jingle = np.diff(np.concatenate([[0], nz])) * np.exp(-x * 30) * (0.05 if h == 0 else 0.032)
            jingle += 0.02 * np.sin(2 * np.pi * 5200 * x) * np.exp(-x * 40)
            add(y, jingle, b + h * beat / 2)
        if int(round(b / beat)) % 2 == 0:
            x = np.arange(int(0.25 * SR)) / SR
            add(y, 0.12 * np.sin(2 * np.pi * (55 + 60 * np.exp(-x * 30)) * x) * np.exp(-x * 14), b)
        b += beat
    y *= np.minimum(1, t / 0.4) * np.minimum(1, (DUR - t) / 0.8)
    return y

def voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VO, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    src = np.frombuffer(raw, "<i2").astype(np.float64) / 32768
    n = int(SR * DUR); vo = np.zeros(n); act = np.zeros(n)
    for s0, s1, at, tempo in VO_PARTS:
        seg = src[int(s0 * SR):int(s1 * SR)].copy()
        if tempo != 1.0:  # speed up without changing pitch
            r = subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={tempo}",
                                "-f", "s16le", "-"], input=(np.clip(seg, -1, 1) * 32767).astype("<i2").tobytes(), capture_output=True, check=True).stdout
            seg = np.frombuffer(r, "<i2").astype(np.float64) / 32768
        f = int(0.015 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        i = int(at * SR); j = min(n, i + len(seg)); vo[i:j] += seg[: j - i]; act[i:j] = 1
        if i + len(seg) > n: print("warning: VO part runs past the end", at, len(seg) / SR)
    return vo, act

def make_audio(path):
    y = music(); vo, act = voice()
    k = int(0.3 * SR); env = np.convolve(act, np.ones(k) / k, mode="same")
    y = y * (1 - 0.6 * np.clip(env * 1.5, 0, 1))
    add(y, bell(1568, 0.32), 7.0)  # the single ding when the hands go up
    y = y / (np.abs(y).max() + 1e-9) * 0.42 + vo * 0.95
    y = y / max(1.0, np.abs(y).max() / 0.95)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())

def main():
    wav = os.path.join(HERE, "_audio.wav"); make_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-shortest", "-movflags", "+faststart", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(FPS * DUR)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print("wrote", OUT)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        os.makedirs(os.path.join(HERE, "_preview"), exist_ok=True)
        for s in sys.argv[2:]: frame(float(s)).save(os.path.join(HERE, "_preview", f"k_{s}.jpg"))
        sys.exit()
    main()
