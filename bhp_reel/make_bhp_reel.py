"""BHP Properties - 20s 9:16 Instagram Reel ad.
Stock (Pexels, gitignored in assets/stock) + ElevenLabs VO (Abhinav) + synthesized beat.
Run: python3 make_bhp_reel.py  ->  out/BHP_Properties_Reel.mp4
"""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.join(HERE, "assets", "stock")
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 30, 20.0
NF = int(DUR * FPS)
VO_AT = 0.2
PHONE = "+971 54 768 1521"

WHITE = (255, 255, 255); GOLD = (222, 184, 110); INK = (12, 14, 20); GREEN = (37, 211, 102)
FONT = os.path.join(HERE, "assets", "Montserrat.ttf")
_f = {}
def F(size, weight=b"ExtraBold"):
    k = (size, weight)
    if k not in _f:
        f = ImageFont.truetype(FONT, size); f.set_variation_by_name(weight); _f[k] = f
    return _f[k]

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

# ---------------- shots ----------------
# (t0, t1, kind, file, src_start, crop_center_x, zoom_from, zoom_to)
SHOTS = [
    (0.0, 1.6, "v", "v_6189268.mp4", 0.5, 0.62, 1.00, 1.06),   # stressed at laptop
    (1.6, 3.3, "v", "v_6189269.mp4", 4.0, 0.50, 1.00, 1.05),   # hands on head
    (3.3, 4.6, "v", "v_6189270.mp4", 1.0, 0.50, 1.00, 1.04),   # same woman scrolling phone
    (4.6, 5.3, "p", "p_19894545.jpg", 0, 0.66, 1.10, 1.00),    # Dubai sunset skyline
    (5.3, 6.1, "p", "p_14985634.jpg", 0, 0.42, 1.00, 1.10),    # Yas Island, Abu Dhabi
    (6.1, 7.0, "p", "p_19570244.jpg", 0, 0.50, 1.10, 1.00),    # Sharjah, Khalid Lake towers
    (7.0, 8.3, "p", "p_19212098.jpg", 0, 0.47, 1.00, 1.10),    # Dubai skyline dusk
    (8.3, 9.1, "v", "v_7533207.mp4", 1.0, 0.45, 1.00, 1.05),   # modern apartment
    (9.1, 9.9, "v", "v_12109183.mp4", 1.0, 0.50, 1.00, 1.04),  # villa infinity pool
    (9.9, 10.8, "v", "v_7169071.mp4", 2.0, 0.50, 1.00, 1.05),  # towers
    (10.8, 11.6, "v", "v_5644364.mp4", 2.0, 0.55, 1.00, 1.05), # ready living room
    (11.6, 12.8, "v", "v_7646764.mp4", 0.5, 0.55, 1.00, 1.04), # agent talking to couple
    (12.8, 14.3, "v", "v_7646762.mp4", 3.0, 0.50, 1.00, 1.04), # keys handed over
    (14.3, 16.3, "v", "v_7646757.mp4", 0.2, 0.62, 1.00, 1.05), # couple smiling with keys
    (16.3, 20.0, "p", "p_19894545.jpg", 0, 0.62, 1.00, 1.08),  # end card bg, Burj sunset
]

def probe(path):
    return map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                             "stream=width,height", "-of", "csv=p=0", path]).decode().split(","))

GRADE = "eq=contrast=1.06:saturation=1.15:brightness=0.02,colorbalance=rs=0.03:bs=-0.02:rh=0.03:bh=-0.03"

def video_shot(t0, t1, fn, ss, cx, z0, z1):
    path = os.path.join(ST, fn); sw, sh = probe(path)
    # oversize by z1 so we can zoom by cropping in python
    ow, oh = int(W * z1) + 2, int(H * z1) + 2
    cw = min(sw, int(sh * 9 / 16)); ch = int(cw * 16 / 9)
    x0 = int(min(max(0, sw * cx - cw / 2), sw - cw)); y0 = (sh - ch) // 2
    vf = f"crop={cw}:{ch}:{x0}:{y0},scale={ow}:{oh}:flags=lanczos,fps={FPS},{GRADE}"
    dur = t1 - t0
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", path, "-t", str(dur + 0.3), "-an", "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = int(round(dur * FPS)); last = None
    for i in range(n):
        b = p.stdout.read(ow * oh * 3)
        if len(b) == ow * oh * 3: last = Image.frombuffer("RGB", (ow, oh), b)
        z = z0 + (z1 - z0) * i / max(1, n - 1)
        vw, vh = W * z1 / z, H * z1 / z   # visible window in oversized coords
        x = (ow - vw) / 2; y = (oh - vh) / 2
        yield last.resize((W, H), Image.BICUBIC, box=(x, y, x + vw, y + vh))
    p.stdout.close(); p.wait()

def photo_shot(t0, t1, fn, cx, z0, z1):
    im = Image.open(os.path.join(ST, fn)).convert("RGB")
    sw, sh = im.size
    cw = min(sw, int(sh * 9 / 16)); ch = int(cw * 16 / 9)
    x0 = int(min(max(0, sw * cx - cw / 2), sw - cw)); y0 = (sh - ch) // 2
    im = im.crop((x0, y0, x0 + cw, y0 + ch))
    scale = (W * 1.12) / cw
    im = im.resize((int(cw * scale), int(ch * scale)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    a = (a - 128) * 1.06 + 128 + 4; a[..., 0] *= 1.03; a[..., 2] *= 0.98
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    n = int(round((t1 - t0) * FPS)); bw, bh = im.size
    for i in range(n):
        z = z0 + (z1 - z0) * i / max(1, n - 1)
        vw, vh = bw / 1.12 / z, bh / 1.12 / z
        x = (bw - vw) / 2; y = (bh - vh) / 2
        yield im.resize((W, H), Image.BICUBIC, box=(x, y, x + vw, y + vh))

def frames():
    for (t0, t1, kind, fn, ss, cx, z0, z1) in SHOTS:
        if kind == "v": yield from video_shot(t0, t1, fn, ss, cx, z0, z1)
        else: yield from photo_shot(t0, t1, fn, cx, z0, z1)

# ---------------- text ----------------
def text_img(lines, size, fill=WHITE, weight=b"ExtraBold", gap=1.12, shadow=True):
    f = F(size, weight); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    ws = [d.textbbox((0, 0), l, font=f)[2] for l in lines]
    w = max(ws) + 80; lh = int(size * gap); h = lh * len(lines) + 80
    lay = Image.new("RGBA", (w, h)); dd = ImageDraw.Draw(lay)
    for i, l in enumerate(lines):
        dd.text((w / 2, 40 + lh * i + lh / 2), l, font=f, fill=fill + (255,), anchor="mm", stroke_width=max(3, size // 26), stroke_fill=(10, 12, 18, 235))
    if shadow:
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); a = lay.getchannel("A").filter(ImageFilter.GaussianBlur(10))
        sh.putalpha(a.point(lambda v: int(min(255, v * 1.1)))); base = Image.new("RGBA", lay.size); base.alpha_composite(sh, (0, 4)); base.alpha_composite(lay)
        return base
    return lay

def show(img, lay, cx, cy, t, t_in, t_out=None, rise=40):
    if t < t_in: return
    k = ease((t - t_in) / 0.28); a = k
    if t_out is not None and t > t_out - 0.18: a *= max(0, (t_out - t) / 0.18)
    if a <= 0.01: return
    s = 0.92 + 0.08 * k
    l = lay.resize((int(lay.width * s), int(lay.height * s)), Image.LANCZOS)
    if a < 1:
        al = l.getchannel("A").point(lambda v: int(v * a)); l.putalpha(al)
    img.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2 + rise * (1 - k))))

T_INV = text_img(["INVESTORS..."], 128)
T_STRUG = [text_img([s], 104) for s in ["Struggling to find", "the right property", "in the UAE?"]]
T_CITY = [text_img([s], 150) for s in ["Dubai.", "Abu Dhabi.", "Sharjah.", "Any city."]]
T_TYPE = [text_img([s], 140) for s in ["Apartments.", "Villas.", "Off-plan.", "Ready."]]
T_BUDGET = text_img(["Tell us", "your budget."], 130)
T_BEST = text_img(["We find the", "best options", "for you."], 118)

def vignette():
    y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H / 2) / (H * 0.7)) ** 2)
    a = np.clip((r - 0.55) * 1.4, 0, 1) * 150
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(Image.fromarray(a.astype(np.uint8))); return im
VIG = vignette()
def band(alpha=120, h=760):
    g = np.linspace(0, 1, h); g = np.sin(g * math.pi) ** 0.7 * alpha
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0)); im.putalpha(Image.fromarray(np.repeat(g[:, None], W, 1).astype(np.uint8))); return im

def end_card():
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    d.rectangle((0, 0, W, H), fill=(6, 8, 14, 150))
    return lay
END_BG = end_card()
def wa_pill():
    f = F(78); d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = d.textbbox((0, 0), "WhatsApp now", font=f)[2]
    w, h = tw + 200, 150; lay = Image.new("RGBA", (w, h)); dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle((0, 0, w - 1, h - 1), 75, fill=GREEN)
    cx, cy = 85, 75; dd.ellipse((cx - 38, cy - 38, cx + 38, cy + 38), outline=WHITE, width=9)
    dd.polygon([(cx - 34, cy + 22), (cx - 46, cy + 46), (cx - 18, cy + 36)], fill=WHITE)
    dd.text((150 + tw / 2, h / 2), "WhatsApp now", font=f, fill=WHITE, anchor="mm")
    return lay
E_WA = wa_pill()
E_NUM = text_img([PHONE], 104)
E_BRAND = text_img(["BHP PROPERTIES"], 86, GOLD)
E_SUB = text_img(["Dubai  •  Abu Dhabi  •  Sharjah"], 46, WHITE, b"SemiBold")

def overlay(img, t):
    img.alpha_composite(VIG)
    cy = 960
    if t < 1.6: show(img, T_INV, W / 2, cy, t, 0.25, 1.6)
    elif t < 4.55:
        for i, (lay, ti) in enumerate(zip(T_STRUG, [1.64, 2.36, 3.3])):
            show(img, lay, W / 2, cy - 145 + i * 145, t, ti, 4.55)
    elif t < 8.3:
        for i, (lay, ti) in enumerate(zip(T_CITY, [4.6, 5.32, 6.12, 7.0])):
            on = t >= ti and (i == 3 or t < [5.32, 6.12, 7.0][i])
            if on: show(img, lay, W / 2, cy, t, ti, [5.32, 6.12, 7.0, 8.3][i], 30)
    elif t < 11.55:
        for i, (lay, ti) in enumerate(zip(T_TYPE, [8.33, 9.1, 9.9, 10.8])):
            te = [9.1, 9.9, 10.8, 11.55][i]
            if ti <= t < te: show(img, lay, W / 2, cy, t, ti, te, 30)
    elif t < 12.75: show(img, T_BUDGET, W / 2, cy, t, 11.6, 12.75)
    elif t < 16.3: show(img, T_BEST, W / 2, cy, t, 12.8, 16.3)
    else:
        img.alpha_composite(END_BG)
        show(img, E_BRAND, W / 2, 640, t, 16.35)
        d = ImageDraw.Draw(img)
        if t > 16.5:
            k = ease((t - 16.5) / 0.5); d.line((W / 2 - 230 * k, 720, W / 2 + 230 * k, 720), fill=GOLD, width=4)
        show(img, E_WA, W / 2, 900, t, 16.6)
        pulse = 1 + 0.025 * math.sin((t - 17) * 5) if t > 17.2 else 1
        if t > 16.85:
            lay = E_NUM if pulse == 1 else E_NUM.resize((int(E_NUM.width * pulse), int(E_NUM.height * pulse)), Image.LANCZOS)
            show(img, lay, W / 2, 1080, t, 16.85)
        show(img, E_SUB, W / 2, 1230, t, 17.1)
    # quick white flash on city cuts
    for c in (4.6, 5.3, 6.1, 7.0, 8.3, 9.1, 9.9, 10.8):
        if c <= t < c + 0.08: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - (t - c) / 0.08)))))

# ---------------- audio ----------------
SR = 44100
def load_vo():
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "assets", "vo.mp3"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
    return np.frombuffer(raw, np.float32).astype(np.float64)
def audio():
    n = int(DUR * SR); music = np.zeros(n); t = np.arange(n) / SR
    bpm = 122; beat = 60 / bpm
    rng = np.random.default_rng(5)
    def add(sig, at, g, buf=music):
        i = int(at * SR); j = min(n, i + len(sig))
        if 0 <= i < n: buf[i:j] += sig[:j - i] * g
    kn = int(0.35 * SR); kt = np.arange(kn) / SR
    kick = np.sin(2 * np.pi * np.cumsum(50 + 110 * np.exp(-kt / 0.025)) / SR) * np.exp(-kt / 0.14)
    hn = int(0.05 * SR); hat = rng.normal(0, 1, hn); hat = np.diff(hat, prepend=0) * np.exp(-np.arange(hn) / SR / 0.012)
    cn = int(0.2 * SR); clap = rng.normal(0, 1, cn) * np.exp(-np.arange(cn) / SR / 0.05)
    clap = np.convolve(clap, [1, -0.6], "same")
    chords = [(55.0, [220, 277.2, 329.6]), (46.25, [185, 220, 277.2]), (36.71, [146.8, 185, 220]), (41.2, [164.8, 207.7, 246.9])]  # A F#m D E
    nb = int(DUR / beat) + 1
    for b in range(nb):
        tb = b * beat
        if tb > 19.2: break
        intro = tb < 1.6
        bass_f, ch = chords[(b // 8) % 4]
        if not intro or b % 2 == 0: add(kick, tb, 0.55 if not intro else 0.35)
        if b % 4 in (1, 3) and not intro: add(clap, tb, 0.18)
        if not intro:
            add(hat, tb + beat / 2, 0.10); add(hat, tb, 0.05)
        # sub bass offbeat
        bn = int(beat / 2 * SR); bt = np.arange(bn) / SR
        if not intro: add(np.sin(2 * np.pi * bass_f * 2 * bt) * np.minimum(1, bt / 0.01) * np.exp(-bt / 0.18), tb + beat / 2, 0.28)
        if b % 8 == 0:
            pn = int(beat * 8 * SR); pt = np.arange(pn) / SR
            pad = sum(np.sin(2 * np.pi * f * pt) + 0.3 * np.sin(2 * np.pi * f * 2.003 * pt) for f in ch)
            pad *= np.minimum(1, pt / 0.4) * np.minimum(1, (pn / SR - pt) / 0.4)
            add(pad, tb, 0.035)
    # risers / impacts
    rn = int(1.2 * SR); rt = np.arange(rn) / SR; noise = rng.normal(0, 1, rn)
    riser = np.convolve(noise, np.ones(8) / 8, "same") * (rt / 1.2) ** 2
    add(riser, 3.4, 0.12); add(riser, 15.1, 0.14)
    imp_n = int(1.0 * SR); it = np.arange(imp_n) / SR
    impact = np.sin(2 * np.pi * 42 * it) * np.exp(-it / 0.35) + rng.normal(0, 0.3, imp_n) * np.exp(-it / 0.05)
    for c in (4.6, 16.3): add(impact, c, 0.5)
    for c in (5.3, 6.1, 7.0, 8.3, 9.1, 9.9, 10.8):
        wn = int(0.18 * SR); add(np.convolve(rng.normal(0, 1, wn), np.ones(20) / 20, "same") * np.hanning(wn), c - 0.09, 0.25)
    # end: drop to pad + soft chime under number
    for i, f in enumerate([880, 1108.7, 1318.5]): add(np.sin(2 * np.pi * f * np.arange(int(1.5 * SR)) / SR) * np.exp(-np.arange(int(1.5 * SR)) / SR / 0.5), 16.9 + i * 0.08, 0.05)
    vo = load_vo(); voice = np.zeros(n); add(vo, VO_AT, 1.0, voice)
    # sidechain-ish duck music under voice
    envv = np.convolve(np.abs(voice), np.ones(2205) / 2205, "same"); duck = 1 - 0.45 * np.clip(envv / (envv.max() * 0.25), 0, 1)
    music *= duck
    fade = np.ones(n); fl = int(1.0 * SR); fade[-fl:] = np.linspace(1, 0, fl); music *= fade
    mix = voice / max(1e-6, np.abs(voice).max()) * 0.8 + music
    mix = np.tanh(mix * 1.2) / np.tanh(1.2); mix *= 0.72 / np.abs(mix).max()
    pcm = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
    p = os.path.join(HERE, "_audio.wav")
    with wave.open(p, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return p

def main():
    wav = audio(); out = os.path.join(OUT, "BHP_Properties_Reel.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i, fr in enumerate(frames()):
        if i >= NF: break
        t = i / FPS; img = fr.convert("RGBA"); overlay(img, t); rgb = img.convert("RGB")
        if i == 15: rgb.save(os.path.join(OUT, "first_frame.png"))
        if os.environ.get("PREVIEW") and i % 12 == 6:
            os.makedirs(os.path.join(HERE, "_preview"), exist_ok=True); rgb.resize((216, 384)).save(os.path.join(HERE, "_preview", f"{i:04d}.jpg"))
        ff.stdin.write(rgb.tobytes())
    ff.stdin.close(); ff.wait(); os.remove(wav); print(out)

if __name__ == "__main__":
    main()
