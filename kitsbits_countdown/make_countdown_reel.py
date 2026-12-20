"""Unlock the Countdown - 18s 9:16 Kits & Bits reel.
Stock footage (Pexels, gitignored in assets/footage) + Pip / Dot / Crumb cutaways.
Run: python3 make_countdown_reel.py  ->  out/Unlock_the_Countdown.mp4
"""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FOOT = os.path.join(HERE, "assets", "footage")
CHAR = os.path.join(HERE, "..", "kitsbits_inside", "assets", "characters")
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 30, 18.0
NF = int(DUR * FPS)

GOLD = (246, 184, 64); GOLD2 = (255, 214, 120); TEAL = (22, 128, 128); TEAL_D = (12, 70, 74)
CREAM = (255, 246, 226); INK = (34, 26, 20); WHITE = (255, 255, 255)

LILITA = os.path.join(HERE, "..", "robottown", "assets", "LilitaOne.ttf")
NUNITO = os.path.join(HERE, "..", "kitsbits_inside", "assets", "fonts", "Nunito.ttf")
_f = {}
def F(s, path=LILITA):
    k = (s, path)
    if k not in _f: _f[k] = ImageFont.truetype(path, s)
    return _f[k]
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
_e = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _e:
        im = Image.new("RGBA", (160, 160)); ImageDraw.Draw(im).text((80, 80), ch, font=EMO, embedded_color=True, anchor="mm")
        im = im.crop(im.getbbox()); _e[k] = im.resize((int(im.width * size / im.height), size), Image.LANCZOS)
    return _e[k]

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def pop(t, t0, d=0.35):
    x = (t - t0) / d
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    return 1 + 0.25 * math.sin(x * math.pi) * (1 - x) + (ease(x) - 1)

def paste(img, lay, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0.02: return
    if scale != 1: lay = lay.resize((max(1, int(lay.width * scale)), max(1, int(lay.height * scale))), Image.LANCZOS)
    if rot: lay = lay.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        a = lay.getchannel("A").point(lambda v: int(v * alpha)); lay = lay.copy(); lay.putalpha(a)
    img.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))

def text_lay(lines, size, fill=GOLD, stroke=10, sfill=INK, gap=1.08, path=LILITA):
    f = F(size, path); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bbs = [d.textbbox((0, 0), l, font=f, stroke_width=stroke) for l in lines]
    w = max(b[2] - b[0] for b in bbs) + 40; lh = int(size * gap); h = lh * len(lines) + 40
    lay = Image.new("RGBA", (w, h)); dd = ImageDraw.Draw(lay)
    for i, l in enumerate(lines):
        dd.text((w / 2, 20 + lh * i + lh / 2), l, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill, anchor="mm")
    return lay

def card_lay(lines, size, w, fill=CREAM, border=TEAL, color=INK, pad=60, rad=48, bw=12):
    f = F(size); lh = int(size * 1.15); h = lh * len(lines) + pad * 2
    lay = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((6, 14, w - 1, h - 1), rad, fill=(0, 0, 0, 90))
    d.rounded_rectangle((0, 0, w - 8, h - 14), rad, fill=fill, outline=border, width=bw)
    for i, l in enumerate(lines):
        d.text(((w - 8) / 2, pad + lh * i + lh / 2 - 7), l, font=f, fill=color, anchor="mm")
    return lay

def pill_lay(txt, size, bg, fg=WHITE, padx=44, pady=22):
    f = F(size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); b = d.textbbox((0, 0), txt, font=f)
    w, h = b[2] - b[0] + padx * 2, b[3] - b[1] + pady * 2
    lay = Image.new("RGBA", (w, h)); dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=bg)
    dd.text((w / 2, h / 2), txt, font=f, fill=fg, anchor="mm")
    return lay

def char(name, h):
    im = Image.open(os.path.join(CHAR, name + ".png")).convert("RGBA"); im = im.crop(im.getbbox())
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
PIP, DOT, CRUMB = char("pip", 520), char("dot", 400), char("crumb", 470)
DOT_S, CRUMB_S, PIP_S = char("dot", 230), char("crumb", 270), char("pip", 290)

# ---------------- footage ----------------
# (start_in_output, dur, file, src_start, crop_center_x_frac, blur, darken)
SEGS = [
    (0.0, 2.0, "6976598.mp4", 3.45, 0.56, 0, 0.0),    # clock + hand tap
    (2.0, 5.0, "5722538.mp4", 0.0, 0.5, 14, 0.35),   # candle-lit table (blurred) behind Dot's riddle
    (7.0, 3.0, "8524227.mp4", 1.2, 0.5, 0, 0.0),     # family laughing (flip blurs it from 8.5)
    (10.0, 2.0, "6603417.mp4", 8.0, 0.50, 3, 0.0),   # adult on phone, screen soft
    (12.0, 2.0, "4298588.mp4", 1.0, 0.62, 0, 0.18),  # family round the dinner table
    (14.0, 4.0, "5617394.mp4", 2.0, 0.5, 10, 0.45),  # warm string-light dinner, end card
]
def seg_frames(start, dur, fn, ss, cx, blur, dark):
    path = os.path.join(FOOT, fn)
    sw, sh = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                                "stream=width,height", "-of", "csv=p=0", path]).decode().split(","))
    cw = min(sw, int(sh * 9 / 16)); ch = int(cw * 16 / 9)
    x0 = int(min(max(0, sw * cx - cw / 2), sw - cw)); y0 = (sh - ch) // 2
    vf = (f"crop={cw}:{ch}:{x0}:{y0},scale={W}:{H}:flags=lanczos,fps={FPS},"
          "colorbalance=rs=0.05:gs=0.01:bs=-0.06:rm=0.04:bm=-0.04,eq=saturation=1.12:contrast=1.04")
    if blur: vf += f",gblur=sigma={blur}"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", path, "-t", str(dur + 0.2), "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = int(round(dur * FPS)); last = None
    for i in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        fr = last.astype(np.float32)
        if dark: fr *= (1 - dark)
        yield fr.astype(np.uint8)
    p.stdout.close(); p.wait()

def footage():
    for s in SEGS:
        yield from seg_frames(*s)

def grad_shade(img, top=True, h=700, a=170):
    g = Image.new("L", (1, h)); g.putdata([int(a * (1 - i / h) ** 1.6) for i in range(h)])
    g = g.resize((W, h)); sh = Image.new("RGBA", (W, h), (20, 12, 6, 255)); sh.putalpha(g)
    if top: img.alpha_composite(sh, (0, 0))
    else: img.alpha_composite(sh.transpose(Image.FLIP_TOP_BOTTOM), (0, H - h))

def sparkle(d, x, y, r, col):
    d.polygon([(x, y - r), (x + r * .25, y - r * .25), (x + r, y), (x + r * .25, y + r * .25), (x, y + r),
               (x - r * .25, y + r * .25), (x - r, y), (x - r * .25, y - r * .25)], fill=col)

# ---------------- overlays per scene ----------------
HOOK = text_lay(["Can your family", "unlock midnight?"], 118, GOLD2, 12)
RIDDLE = card_lay(["I have hands", "but can't clap.", "What am I?"], 104, 900)
DOT_TAG = pill_lay("Dot's riddle", 54, TEAL)
GUESS = text_lay(["Any guesses?"], 120, CREAM, 12)
ANSWER_FRONT = card_lay(["A CLOCK!"], 150, 860, fill=GOLD, border=CREAM, color=INK, pad=90)
ANSWER_BACK = card_lay(["?"], 180, 860, fill=TEAL, border=CREAM, color=CREAM, pad=78)
PHONE_T = text_lay(["One phone", "reads the clues"], 112, GOLD2, 12)
TOGETHER = text_lay(["Everyone guesses", "together"], 96, CREAM, 10)
CODE_T = text_lay(["Crack the", "3-digit code"], 112, GOLD2, 12)
TITLE = text_lay(["Unlock the", "Countdown"], 150, GOLD2, 14)
SUB = text_lay(["New Year family mystery"], 76, CREAM, 9)
PRICE = pill_lay("$4", 170, GOLD, INK, 80, 24)
NOPRINT = text_lay(["One phone.", "No printing."], 100, CREAM, 11)
LINK = pill_lay("Link in bio", 100, TEAL, WHITE, 60, 28)

def digit_box(highlight=0.0):
    lay = Image.new("RGBA", (220, 270)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((8, 14, 219, 269), 34, fill=(0, 0, 0, 90))
    d.rounded_rectangle((0, 0, 210, 255), 34, fill=CREAM, outline=TEAL, width=12)
    d.text((105, 128), "?", font=F(150), fill=(200, 180, 150) if highlight < 1 else TEAL, anchor="mm")
    return lay
BOX, BOX_ON = digit_box(0), digit_box(1)

rng = np.random.default_rng(7)
CONF = [(rng.uniform(-1, 1), rng.uniform(0.6, 1.2), rng.uniform(0, 6.28), [GOLD, TEAL, CREAM, (230, 90, 70)][i % 4])
        for i in range(70)]

def overlay(img, t):
    d = ImageDraw.Draw(img)
    if t < 2.0:                                   # 0-2 hook
        grad_shade(img, True, 760, 190)
        paste(img, HOOK, W / 2, 330, pop(t, 0.05))
        if t > 1.6:                              # tap ring when the hand hits the clock
            k = (t - 1.6) / 0.4
            if k < 1:
                r = 80 + 260 * ease(k); a = int(255 * (1 - k))
                ring = Image.new("RGBA", (W, H)); ImageDraw.Draw(ring).ellipse((610 - r, 1150 - r, 610 + r, 1150 + r), outline=GOLD2 + (a,), width=14)
                img.alpha_composite(ring)
    elif t < 7.0:                                 # 2-7 Dot's riddle
        lt = t - 2.0
        paste(img, DOT_TAG, W / 2, 420, pop(lt, 0.1))
        paste(img, RIDDLE, W / 2, 760, pop(lt, 0.15))
        bob = math.sin(lt * 4) * 10
        paste(img, DOT, 300, 1440 + bob, pop(lt, 0.3), rot=math.sin(lt * 3) * 4)
        for i, (t0, n) in enumerate([(4.4, "3"), (5.2, "2"), (6.0, "1")]):
            if t0 <= t < t0 + 0.8:
                k = (t - t0) / 0.8
                b = Image.new("RGBA", (260, 260)); bd = ImageDraw.Draw(b)
                bd.ellipse((0, 0, 259, 259), fill=GOLD, outline=CREAM, width=12)
                bd.text((130, 132), n, font=F(170), fill=INK, anchor="mm")
                paste(img, b, 800, 1450, pop(t, t0, 0.25) * 0.9, alpha=1 - max(0, k - 0.75) * 4)
    elif t < 10.0:                                # 7-10 guess, then flip
        if t < 8.5:
            grad_shade(img, False, 700, 200)
            paste(img, GUESS, W / 2, 1560, pop(t, 7.1))
            paste(img, emoji("🤔", 130), W / 2, 1360, pop(t, 7.35))
        else:
            dim = Image.new("RGBA", (W, H), (20, 12, 6, 110)); img.alpha_composite(dim)
            k = (t - 8.5) / 0.6                    # flip 8.5-9.1, front shows at 8.8
            sx = abs(math.cos(min(1, k) * math.pi)) if k < 1 else 1
            lay = ANSWER_BACK if k < 0.5 else ANSWER_FRONT
            sq = lay.resize((max(2, int(lay.width * max(0.03, sx))), lay.height), Image.LANCZOS)
            s = 1 + (0.12 * math.sin(min(1, max(0, (t - 8.8) / 0.35)) * math.pi) if t > 8.8 else 0)
            paste(img, sq, W / 2, 1300, s)
            if t > 8.8:
                paste(img, emoji("⏰", 170), W / 2, 1040, pop(t, 8.85))
                for j in range(10):
                    ang = j / 10 * 6.28 + t; r = 470 + 30 * math.sin(t * 5 + j)
                    sparkle(d, W / 2 + math.cos(ang) * r, 1300 + math.sin(ang) * r * 0.75, 22, GOLD2)
    elif t < 12.0:                                # 10-12 phone
        grad_shade(img, True, 700, 190); grad_shade(img, False, 600, 190)
        paste(img, PHONE_T, W / 2, 300, pop(t, 10.05))
        paste(img, TOGETHER, W / 2, 1620, pop(t, 10.8))
    elif t < 14.0:                                # 12-14 code, Pip circles, Crumb celebrates
        grad_shade(img, True, 700, 200)
        paste(img, CODE_T, W / 2, 300, pop(t, 12.05))
        on = t > 13.1
        for i, x in enumerate([290, 540, 790]):
            paste(img, BOX_ON if (on and i == 1) else BOX, x, 860, pop(t, 12.15 + i * 0.1))
        if t > 12.45:                             # Pip's gold circle around the middle digit
            k = ease((t - 12.45) / 0.6)
            ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
            od.arc((540 - 175, 860 - 195, 540 + 175, 860 + 195), -90, -90 + 360 * k, fill=GOLD, width=18)
            img.alpha_composite(ov)
        paste(img, PIP_S, 870, 1300 + math.sin(t * 5) * 8, pop(t, 12.3), rot=-8)
        if t > 13.1:
            lt = t - 13.1; jump = abs(math.sin(lt * 9)) * 50
            paste(img, CRUMB, 300, 1500 - jump, pop(t, 13.1), rot=math.sin(lt * 9) * 6)
            paste(img, text_lay(["YES!"], 120, GOLD2, 12), 700, 1600, pop(t, 13.2))
            for (vx, vy, ph, c) in CONF:
                x = W / 2 + vx * 600 * lt; y = 860 - 900 * vy * lt + 1400 * lt * lt
                d.rectangle((x - 9, y - 5, x + 9, y + 5), fill=c)
    else:                                         # 14-18 end card (no cover image exists on Gumroad yet)
        lt = t - 14.0
        paste(img, TITLE, W / 2, 470, pop(lt, 0.05))
        paste(img, SUB, W / 2, 700, pop(lt, 0.3))
        paste(img, PRICE, W / 2, 920, pop(lt, 0.55), rot=-3)
        paste(img, NOPRINT, W / 2, 1160, pop(lt, 0.8))
        paste(img, LINK, W / 2, 1390, pop(lt, 1.05) * (1 + 0.04 * math.sin(lt * 6)))
        paste(img, DOT_S, 250, 1640 + math.sin(lt * 4) * 8, pop(lt, 1.2))
        paste(img, CRUMB_S, W / 2, 1630 + math.sin(lt * 4 + 1) * 8, pop(lt, 1.3))
        paste(img, PIP_S, 830, 1620 + math.sin(lt * 4 + 2) * 8, pop(lt, 1.4))
        for j in range(14):
            sparkle(d, (j * 173 + lt * 40) % W, 120 + (j * 97) % 260, 10 + 8 * abs(math.sin(lt * 3 + j)), GOLD2)
    # cut flash
    for c in (2.0, 7.0, 10.0, 12.0, 14.0):
        if c <= t < c + 0.12:
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 210, int(60 * (1 - (t - c) / 0.12)))))

# ---------------- audio ----------------
SR = 44100
def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def tone(f, d, r=0.25, a=0.005, harm=(1, .4, .15)):
    n = int(d * SR); t = np.arange(n) / SR
    return sum(h * np.sin(2 * np.pi * f * (i + 1) * t) for i, h in enumerate(harm)) * env(n, a, r)
def click(d=0.03, f=3200):
    n = int(d * SR); return np.random.default_rng(1).normal(0, 1, n) * np.exp(-np.arange(n) / SR / 0.004) + 0.5 * np.sin(2 * np.pi * f * np.arange(n) / SR) * np.exp(-np.arange(n) / SR / 0.01)
def audio():
    n = int(DUR * SR); mix = np.zeros(n)
    def add(sig, at, g):
        i = int(at * SR); j = min(n, i + len(sig))
        if i < n: mix[i:j] += sig[:j - i] * g
    # warm pluck bed: C - Am - F - G, 104 bpm
    beat = 60 / 104; prog = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
    b = 0; tt = 0.0
    while tt < DUR - 0.5:
        ch = prog[(b // 4) % 4]
        if not (8.45 < tt < 8.9):            # little drop before the reveal
            add(tone(ch[b % 3] * 2, 0.5, 0.18), tt, 0.10)
            if b % 2 == 0: add(tone(ch[0] / 2, 0.9, 0.45, harm=(1, .2)), tt, 0.16)
        b += 1; tt += beat / 2 * 2 if False else beat / 2
    # clock ticking under hook + riddle
    for k in range(int(7.0 / 0.5)):
        add(click(0.03, 2600 if k % 2 else 3400), 0.05 + k * 0.5, 0.18)
    add(click(0.05, 1800), 1.62, 0.6)                      # hand tap
    add(tone(1046.5, 0.6, 0.3), 1.64, 0.12)
    for t0 in (4.4, 5.2, 6.0): add(tone(880, 0.25, 0.08, harm=(1, .1)), t0, 0.22)
    add(tone(1320, 0.4, 0.12, harm=(1, .1)), 6.8, 0.2)
    # reveal: whoosh + clock click + chime
    nz = np.random.default_rng(3).normal(0, 1, int(0.5 * SR)); nz = np.convolve(nz, np.ones(30) / 30, "same")
    add(nz * np.hanning(len(nz)), 8.35, 0.35)
    add(click(0.06, 1500), 8.8, 0.8)
    for i, f in enumerate([523.3, 659.3, 784.0, 1046.5]): add(tone(f, 1.2, 0.5), 8.82 + i * 0.07, 0.16)
    for c in (2.0, 7.0, 10.0, 12.0, 14.0): add(nz[:int(0.25 * SR)] * np.hanning(int(0.25 * SR)), c - 0.12, 0.18)
    add(tone(660, 0.3, 0.1), 13.1, 0.2); add(tone(990, 0.4, 0.15), 13.18, 0.2)   # Crumb pop
    for i, f in enumerate([392.0, 523.3, 659.3, 784.0]): add(tone(f, 1.8, 0.8), 14.05 + i * 0.09, 0.12)
    fade = np.ones(n); fl = int(0.8 * SR); fade[-fl:] = np.linspace(1, 0, fl); mix *= fade
    mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix *= 0.7 / max(1e-6, np.abs(mix).max())
    st = np.stack([mix, mix], 1); pcm = (st * 32767).astype(np.int16)
    p = os.path.join(HERE, "_audio.wav")
    with wave.open(p, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return p

def main():
    wav = audio(); out = os.path.join(OUT, "Unlock_the_Countdown.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i, fr in enumerate(footage()):
        if i >= NF: break
        t = i / FPS; img = Image.fromarray(fr).convert("RGBA"); overlay(img, t)
        rgb = img.convert("RGB")
        if i == 3: rgb.save(os.path.join(OUT, "first_frame.png"))
        if os.environ.get("PREVIEW") and i % 15 == 0:
            os.makedirs(os.path.join(HERE, "_preview"), exist_ok=True); rgb.resize((270, 480)).save(os.path.join(HERE, "_preview", f"{i:04d}.jpg"))
        ff.stdin.write(rgb.tobytes())
    ff.stdin.close(); ff.wait(); os.remove(wav); print(out)

if __name__ == "__main__":
    main()
