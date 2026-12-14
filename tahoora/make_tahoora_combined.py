#!/usr/bin/env python3
"""One combined Tahoora reel: a walkthrough from the street to the bedroom.
Same rules as the brief: original photos only, subtle 2D moves, captions,
no voiceover, generated instrumental, TAHOORA end overlay, H.264 30fps.
Run: python3 make_tahoora_combined.py
"""
import os, subprocess, wave
import numpy as np
from PIL import Image
import make_tahoora as T

W, H, FPS = T.W, T.H, T.FPS
HERE = T.HERE
XF = 0.4
SHOT = 2.4

# hook on the strongest image, then street -> front -> ground floor -> up the stairs -> bathrooms -> bedroom
STORY = [
    ("7307", "Planning your next project?", "tilt_up"),
    ("7288", "Built with purpose.", "pan_lateral"),
    ("7284", "Modern living, elevated.", "push"),
    ("7316", "Light-filled interiors.", "pan"),
    ("7306", "Space to live.", "push_gentle"),
    ("7313", "Contemporary finishes.", "push_gentle"),
    ("7305", "Lighting with character.", "tilt_up"),
    ("7300", "Refined in every detail.", "push"),
    ("7293", "Details that matter.", "push"),
    ("7302", "Spaces to make your own.", "push"),
]
LAST_LEN = 7.0                                  # final shot holds for the end card
STARTS = [i * SHOT for i in range(len(STORY))]
DUR = STARTS[-1] + LAST_LEN                     # 28.6 s
END_AT = DUR - 4.5                              # end card (logo, headline, phone) for the last 4.5 s
HEADLINE = ["Ready to build", "your dream home?"]
PHONE = "056 831 0921"
PHONE_INTL = "+971 56 831 0921"
GREEN = (25, 56, 16)
CREAM = (247, 245, 240)
LOGO = Image.open(os.path.join(HERE, "logo_clean.png")).convert("RGBA")

# ElevenLabs voiceover (voice: Jacob L.), cut by word timings and placed on the matching shots
VO_FILE = os.path.join(HERE, "voice", "tahoora_vo_jacob.mp3")
# each spoken phrase: (source start, source end, place at, caption = exactly what is said)
PHRASES = [
    (0.00, 1.34, 0.30, "Planning your next project?"),                              # lit stairs (hook)
    (1.77, 3.52, 2.90, "Discover modern architecture,"),                            # street
    (3.67, 4.70, 5.00, "striking lighting,"),                                       # front
    (4.82, 6.44, 7.35, "and light-filled interiors."),                              # living / pool
    (6.83, 9.77, 12.15, "From contemporary finishes to architectural lighting..."), # kitchen -> lit stairs
    (10.09, 12.19, 17.60, "every space has its own character."),                    # bathroom -> shower
    (12.57, 15.63, END_AT + 0.10, None),  # "Tahoora. Contact us to discuss your project." -> end card text
]
VO_SEGMENTS = [(a, b, at) for a, b, at, _ in PHRASES]

def length(i): return LAST_LEN if i == len(STORY) - 1 else SHOT

def scene(i, lt):
    pid, cap, kind = STORY[i]
    img = T.shot(pid, kind, lt / length(i))
    if i == 0:   # hook is on screen from the very first frame (thumbnail)
        a = T.clamp((2.1 - lt) / 0.25)
        T.caption_big = True
        f = T.font(T.FONT_SEMI, 76)
        lines = T.wrap(cap, f, W - 2 * T.SAFE_X)
        m = Image.fromarray(T.band_mask(), "L")
        img.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), m.point(lambda v: int(v * a)))
        for k, ln in enumerate(lines):
            T.text_shadow(img, (W / 2, T.CAP_Y + (k - (len(lines) - 1) / 2) * 92), ln, f, a)
        return img
    return img

def spoken_caption(img, t):
    """caption = the phrase being spoken, on screen only while it is said"""
    for k, (a0, a1, at, txt) in enumerate(PHRASES[1:], 1):
        if txt is None: continue
        end = at + (a1 - a0) + 0.45
        if k + 1 < len(PHRASES): end = min(end, PHRASES[k + 1][2] - 0.1)
        if at - 0.15 <= t <= end:
            T.caption(img, txt, T.clamp((t - at + 0.15) / 0.2) * T.clamp((end - t) / 0.2))
    return img

def _logo(width):
    return LOGO.resize((width, int(LOGO.height * width / LOGO.width)), Image.LANCZOS)
_LOGO_W = _logo(760)

def end_overlay(img, t):
    a = T.clamp((t - END_AT) / 0.5)
    if a <= 0: return img
    from PIL import ImageDraw
    card = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(card)
    def fade(t0): return T.ease((t - END_AT - t0) / 0.45)
    # logo
    la = fade(0.2)
    if la > 0:
        lg = _LOGO_W.copy(); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * la)))
        card.paste(lg, ((W - lg.width) // 2, 470 - int(20 * (1 - la))), lg)
    # headline
    ha = fade(0.6)
    if ha > 0:
        f = T.font(T.FONT_SEMI, 70); col = tuple(int(c * ha + cr * (1 - ha)) for c, cr in zip((28, 28, 28), CREAM))
        for k, ln in enumerate(HEADLINE): d.text((W / 2, 930 + k * 88), ln, font=f, fill=col, anchor="mm")
        sub = tuple(int(c * ha + cr * (1 - ha)) for c, cr in zip((110, 110, 110), CREAM))
        d.text((W / 2, 1125), "Contact us to discuss your project.", font=T.font(T.FONT_REG, 40), fill=sub, anchor="mm")
    # call button with the number
    pa = fade(1.0)
    if pa > 0:
        s = 0.9 + 0.1 * pa; bw, bh = int(720 * s), int(140 * s); cx, cy = W // 2, 1300
        btn = tuple(int(c * pa + cr * (1 - pa)) for c, cr in zip(GREEN, CREAM))
        d.rounded_rectangle([cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2], bh // 2, fill=btn)
        txt = tuple(int(255 * pa + cr * (1 - pa)) for cr in CREAM)
        d.text((cx, cy), "Call " + PHONE, font=T.font(T.FONT_SEMI, int(62 * s)), fill=txt, anchor="mm")
        intl = tuple(int(c * pa + cr * (1 - pa)) for c, cr in zip((110, 110, 110), CREAM))
        d.text((cx, cy + 115), PHONE_INTL, font=T.font(T.FONT_REG, 38), fill=intl, anchor="mm")
    return Image.blend(img, card, a)

def frame(t):
    i = max(k for k, s in enumerate(STARTS) if s <= t); lt = t - STARTS[i]
    img = scene(i, lt)
    if i < len(STORY) - 1 and lt > length(i) - XF / 2:
        img = Image.blend(img, scene(i + 1, lt - length(i)), T.ease((lt - (length(i) - XF / 2)) / XF))
    elif i > 0 and lt < XF / 2:
        img = Image.blend(scene(i - 1, lt + length(i - 1)), img, T.ease((lt + XF / 2) / XF))
    return end_overlay(spoken_caption(img, t), t)

def music(path):
    SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR; y = np.zeros(n)
    prog = [(57, 60, 64, 67), (53, 57, 60, 64), (48, 52, 55, 60), (55, 59, 62, 67),
            (57, 60, 64, 67), (53, 57, 60, 64), (48, 52, 55, 60), (55, 59, 62, 67)]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    seg = DUR / len(prog); rng = np.random.default_rng(3)
    for k, ch in enumerate(prog):
        i0 = int(k * seg * SR); i1 = min(n, int((k + 1) * seg * SR) + int(0.8 * SR)); x = t[i0:i1] - k * seg
        env = np.minimum(1, x / 1.2) * np.exp(-np.maximum(0, x - seg) * 3)
        for m in ch:
            f = hz(m); y[i0:i1] += env * 0.05 * (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x + 0.4))
        for j in range(6):
            st = k * seg + j * seg / 6 + 0.05; m = ch[(j * 2 + k) % 4] + 12
            a0 = int(st * SR); L = min(int(1.6 * SR), n - a0); x2 = np.arange(L) / SR; f = hz(m)
            tone = (np.sin(2 * np.pi * f * x2) + 0.25 * np.sin(4 * np.pi * f * x2)) * np.exp(-x2 * 3.2) * np.minimum(1, x2 / 0.01)
            y[a0:a0 + L] += 0.06 * tone * (0.85 + 0.3 * rng.random())
    y *= np.minimum(1, t / 1.0) * np.minimum(1, (DUR - t) / 1.8)
    y = y / (np.abs(y).max() + 1e-9) * 0.5
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())

def mix_voice(wav):
    """lay the voiceover over the music and duck the music under the narration"""
    SR = 44100
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VO_FILE, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    vo_src = np.frombuffer(raw, "<i2").astype(np.float64) / 32768
    with wave.open(wav) as w: mus = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768
    vo = np.zeros_like(mus); active = np.zeros_like(mus)
    for s0, s1, at in VO_SEGMENTS:
        seg = vo_src[int(s0 * SR):int(s1 * SR)].copy(); f = int(0.02 * SR)
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        i = int(at * SR); j = min(len(vo), i + len(seg)); vo[i:j] += seg[: j - i]; active[i:j] = 1
    k = int(0.35 * SR); env = np.convolve(active, np.ones(k) / k, mode="same")  # smooth duck in/out
    duck = 1 - 0.65 * np.clip(env * 1.5, 0, 1)
    y = mus * duck + vo * 0.95
    y = y / max(1.0, np.abs(y).max() / 0.95)
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        os.makedirs(os.path.join(HERE, "_preview"), exist_ok=True)
        for s in sys.argv[2:]: frame(float(s)).save(os.path.join(HERE, "_preview", f"c_{s}.jpg"))
        sys.exit()
    out = os.path.join(HERE, "Tahoora_Combined_Walkthrough_VO.mp4"); wav = os.path.join(HERE, "_combined.wav")
    music(wav); mix_voice(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(int(FPS * DUR)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print("wrote", out, f"({DUR:.1f}s)")
