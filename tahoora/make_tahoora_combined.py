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
LAST_LEN = 5.4                                  # final shot holds for the end card
STARTS = [i * SHOT for i in range(len(STORY))]
DUR = STARTS[-1] + LAST_LEN                     # 27.0 s
END_AT = DUR - 3.0                              # TAHOORA overlay for the last 3 s

def length(i): return LAST_LEN if i == len(STORY) - 1 else SHOT

def scene(i, lt):
    pid, cap, kind = STORY[i]
    img = T.shot(pid, kind, lt / length(i))
    if i == 0:   # hook is on screen from the very first frame (thumbnail)
        a = T.clamp((length(i) - lt) / 0.3)
        T.caption_big = True
        f = T.font(T.FONT_SEMI, 76)
        lines = T.wrap(cap, f, W - 2 * T.SAFE_X)
        m = Image.fromarray(T.band_mask(), "L")
        img.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), m.point(lambda v: int(v * a)))
        for k, ln in enumerate(lines):
            T.text_shadow(img, (W / 2, T.CAP_Y + (k - (len(lines) - 1) / 2) * 92), ln, f, a)
        return img
    if i == len(STORY) - 1:
        a = T.clamp((lt - 0.25) / 0.35) * T.clamp((END_AT - STARTS[i] - 0.1 - lt) / 0.3)
    else:
        a = T.clamp((lt - 0.25) / 0.35) * T.clamp((length(i) - lt) / 0.3)
    T.caption(img, cap, a)
    return img

def end_overlay(img, t):
    a = T.clamp((t - END_AT) / 0.5)
    if a <= 0: return img
    img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.45 * a)
    T.text_shadow(img, (W / 2, 900), "TAHOORA", T.font(T.FONT_DISP, 120), a, spacing=18)
    T.text_shadow(img, (W / 2, 1030), "Contact us to discuss your project.", T.font(T.FONT_REG, 46), T.clamp((t - END_AT - 0.25) / 0.5))
    return img

def frame(t):
    i = max(k for k, s in enumerate(STARTS) if s <= t); lt = t - STARTS[i]
    img = scene(i, lt)
    if i < len(STORY) - 1 and lt > length(i) - XF / 2:
        img = Image.blend(img, scene(i + 1, lt - length(i)), T.ease((lt - (length(i) - XF / 2)) / XF))
    elif i > 0 and lt < XF / 2:
        img = Image.blend(scene(i - 1, lt + length(i - 1)), img, T.ease((lt + XF / 2) / XF))
    return end_overlay(img, t)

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

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        os.makedirs(os.path.join(HERE, "_preview"), exist_ok=True)
        for s in sys.argv[2:]: frame(float(s)).save(os.path.join(HERE, "_preview", f"c_{s}.jpg"))
        sys.exit()
    out = os.path.join(HERE, "Tahoora_Combined_Walkthrough.mp4"); wav = os.path.join(HERE, "_combined.wav")
    music(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(int(FPS * DUR)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print("wrote", out, f"({DUR:.1f}s)")
