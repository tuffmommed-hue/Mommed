#!/usr/bin/env python3
"""Two 15s 1080x1920 Tahoora reels from the original photos in originals/.
Brief: subtle 2D pan/zoom only, landscape photos fitted over a blurred copy,
white sans-serif captions with a subtle shadow inside safe margins, short
dissolves, instrumental music generated here (no copyrighted track),
no voiceover, TAHOORA end overlay at 13-15s. H.264, 30fps.
Run: python3 make_tahoora.py
"""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 15
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "originals")
FONT_SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FONT_REG = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
FONT_DISP = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
SAFE_X = 90            # left/right caption margin
CAP_Y = 1440           # caption centre, above the Reels UI zone
XFADE = 0.4            # dissolve length (s)

REELS = {
    "Tahoora_Reel1_Modern_Living": [
        ("7284", "Modern living, elevated.", "push"),
        ("7307", "A striking first impression.", "tilt_up"),
        ("7306", "Space to live.", "push_gentle"),
        ("7316", "Light-filled interiors.", "pan"),
        ("7300", "Refined in every detail.", "push"),
    ],
    "Tahoora_Reel2_Craftsmanship": [
        ("7288", "Built with purpose.", "pan_lateral"),
        ("7305", "Lighting with character.", "tilt_up"),
        ("7313", "Contemporary finishes.", "push_gentle"),
        ("7293", "Details that matter.", "push"),
        ("7302", "Spaces to make your own.", "push"),
    ],
}

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)

_cache = {}
def load(pid):
    if pid not in _cache:
        im = Image.open(os.path.join(SRC, f"{pid}.jpg")).convert("RGB")
        landscape = im.width > im.height
        bg = None
        if landscape:  # blurred copy of the same photo fills the frame
            s = max(W / im.width, H / im.height)
            bg = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.BICUBIC)
            l, t = (bg.width - W) // 2, (bg.height - H) // 2
            bg = bg.crop((l, t, l + W, t + H)).filter(ImageFilter.GaussianBlur(40))
            bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.35)
        _cache[pid] = (im, landscape, bg)
    return _cache[pid]

def move(kind, p):
    """returns zoom, cx, cy (crop centre as fraction) for progress p 0..1"""
    e = ease(p)
    if kind == "push":        return 1.00 + 0.08 * e, 0.5, 0.5
    if kind == "push_gentle": return 1.00 + 0.05 * e, 0.5, 0.5
    if kind == "tilt_up":     return 1.10, 0.5, 0.62 - 0.24 * e
    if kind == "pan":         return 1.10, 0.40 + 0.20 * e, 0.5
    if kind == "pan_lateral": return 1.12, 0.38 + 0.24 * e, 0.5
    return 1.0, 0.5, 0.5

def crop_to(im, out_w, out_h, z, cx, cy):
    ar = out_w / out_h
    ch = min(im.height, im.width / ar) / z; cw = ch * ar
    x0 = clamp(cx * im.width - cw / 2, 0, im.width - cw)
    y0 = clamp(cy * im.height - ch / 2, 0, im.height - ch)
    return im.resize((out_w, out_h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))

def shot(pid, kind, p):
    im, landscape, bg = load(pid)
    z, cx, cy = move(kind, p)
    if not landscape:  # portrait 3:4 -> fill 9:16
        return crop_to(im, W, H, z, cx, cy)
    frame = bg.copy()
    fh = int(W * im.height / im.width)          # full photo width, no architecture cropped
    fg = crop_to(im, W, fh, z, cx, cy)
    frame.paste(fg, (0, (H - fh) // 2 - 60))
    return frame

_fonts = {}
def font(path, size):
    k = (path, size)
    if k not in _fonts: _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]

def text_shadow(img, xy, s, f, alpha, fill=(255, 255, 255), spacing=0):
    if alpha <= 0.01: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if spacing:
        tw = sum(d.textlength(c, font=f) for c in s) + spacing * (len(s) - 1)
        x = xy[0] - tw / 2
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        for c in s:
            sd.text((x + 2, xy[1] + 3), c, font=f, fill=(0, 0, 0, 160), anchor="lm")
            d.text((x, xy[1]), c, font=f, fill=fill + (255,), anchor="lm"); x += d.textlength(c, font=f) + spacing
    else:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((xy[0] + 2, xy[1] + 3), s, font=f, fill=(0, 0, 0, 160), anchor="mm")
        d.text(xy, s, font=f, fill=fill + (255,), anchor="mm")
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    lay = Image.alpha_composite(sh, lay)
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(lay, (0, 0), lay)

def wrap(s, f, maxw):
    d = ImageDraw.Draw(Image.new("L", (1, 1))); words = s.split(); lines = [""]
    for w in words:
        t = (lines[-1] + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: lines[-1] = t
        else: lines.append(w)
    return lines

_band = None
def band_mask():
    global _band
    if _band is None:
        y = np.arange(H)[:, None]; d = np.abs(y - CAP_Y) / 230.0
        _band = np.repeat((150 * np.clip(1 - d, 0, 1) ** 1.5).astype(np.uint8), W, axis=1)
    return _band

def caption(img, s, alpha):
    if alpha > 0.01:  # soft dark band so white text reads on bright floors
        m = Image.fromarray((band_mask() * alpha).astype(np.uint8), "L")
        img.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), m)
    f = font(FONT_SEMI, 66); lines = wrap(s, f, W - 2 * SAFE_X)
    for i, ln in enumerate(lines):
        text_shadow(img, (W / 2, CAP_Y + (i - (len(lines) - 1) / 2) * 82), ln, f, alpha)

def scene_frame(reel, i, lt, last):
    pid, cap, kind = reel[i]
    img = shot(pid, kind, lt / 3.0)
    # caption fades in/out inside the shot; last shot's caption gives way to TAHOORA at 13s
    a = clamp((lt - 0.25) / 0.35) * clamp(((1.0 if last else 3.0) - lt) / 0.3 + (0.0 if last else 0.0))
    if last: a = clamp((lt - 0.25) / 0.35) * clamp((1.05 - lt) / 0.3)
    caption(img, cap, a)
    return img

def end_overlay(img, t):
    a = clamp((t - 13.0) / 0.5)
    if a <= 0: return img
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    img = Image.blend(img, dark, 0.45 * a)
    text_shadow(img, (W / 2, 900), "TAHOORA", font(FONT_DISP, 120), a, spacing=18)
    ImageDraw.Draw(img)
    text_shadow(img, (W / 2, 1030), "Contact us to discuss your project.", font(FONT_REG, 46), clamp((t - 13.25) / 0.5))
    return img

def frame(reel, t):
    i = min(4, int(t // 3)); lt = t - 3 * i
    img = scene_frame(reel, i, lt, i == 4)
    # short dissolve centred on each cut
    if i < 4 and lt > 3 - XFADE / 2:
        nxt = scene_frame(reel, i + 1, lt - 3, i + 1 == 4)
        img = Image.blend(img, nxt, ease((lt - (3 - XFADE / 2)) / XFADE))
    elif i > 0 and lt < XFADE / 2:
        prv = scene_frame(reel, i - 1, lt + 3, False)
        img = Image.blend(prv, img, ease((lt + XFADE / 2) / XFADE))
    return end_overlay(img, t)

# ---------- calm instrumental (generated, royalty-free) ----------
SR = 44100
def music(path, seed):
    n = SR * DUR; t = np.arange(n) / SR; y = np.zeros(n)
    prog = [(57, 60, 64, 67), (53, 57, 60, 64), (48, 52, 55, 60), (55, 59, 62, 67)]  # Am7 Fmaj7 C G
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    seg = DUR / 4
    for k, ch in enumerate(prog):
        i0, i1 = int(k * seg * SR), int((k + 1) * seg * SR) + int(0.8 * SR)
        i1 = min(i1, n); x = t[i0:i1] - k * seg
        env = np.minimum(1, x / 1.2) * np.exp(-np.maximum(0, x - seg) * 3)
        for m in ch:
            f = hz(m)
            y[i0:i1] += env * 0.05 * (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * f * 2 * x + 0.4))
    rng = np.random.default_rng(seed)
    for k, ch in enumerate(prog):  # soft piano-like arpeggio
        for j in range(6):
            st = k * seg + j * seg / 6 + 0.05
            m = ch[(j * 2 + (seed % 2)) % 4] + 12
            i0 = int(st * SR); L = min(int(1.6 * SR), n - i0); x = np.arange(L) / SR; f = hz(m)
            tone = (np.sin(2 * np.pi * f * x) + 0.25 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 3.2) * np.minimum(1, x / 0.01)
            y[i0:i0 + L] += 0.06 * tone * (0.85 + 0.3 * rng.random())
    y *= np.minimum(1, t / 1.0) * np.minimum(1, (DUR - t) / 1.5)
    y = y / (np.abs(y).max() + 1e-9) * 0.5
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())

def render(name, reel, seed):
    out = os.path.join(HERE, f"{name}.mp4"); wav = os.path.join(HERE, f"_{name}.wav")
    music(wav, seed)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(FPS * DUR): p.stdin.write(frame(reel, k / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print("wrote", out)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        os.makedirs(os.path.join(HERE, "_preview"), exist_ok=True)
        for r, (name, reel) in enumerate(REELS.items()):
            for s in sys.argv[2:]:
                frame(reel, float(s)).save(os.path.join(HERE, "_preview", f"r{r + 1}_{s}.jpg"))
    else:
        for seed, (name, reel) in enumerate(REELS.items()):
            render(name, reel, seed)
