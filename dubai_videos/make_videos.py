"""Two 9:16 reels for BHP Properties.
  history : Dubai real estate - before, boom, today, future (stock + user's launch footage)
  palm    : Nakheel Palm Springs launch (user's own event clips)
Run: python3 make_videos.py history|palm|both
"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bhp_reel"))
import make_bhp_reel as K            # reuse text_img / show / end-card layers (same brand look)
from make_bhp_reel import text_img, show, ease, WHITE, GOLD

A = os.path.join(HERE, "assets"); ST = os.path.join(A, "stock"); CL = os.path.join(A, "clips")
BST = os.path.join(HERE, "..", "bhp_reel", "assets", "stock")
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
SR = 44100

# ---------------------------------------------------------------- footage
GRADE = "eq=contrast=1.05:saturation=1.12:brightness=0.01"
def probe(p):
    return list(map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                "stream=width,height", "-of", "csv=p=0", p]).decode().split(",")))

def clip_frames(path, ss, dur, mode="fill", cx=0.5, rot=None, blur_bg=True):
    """mode fill: crop to 9:16.  mode fit: whole frame at full width over a blurred copy."""
    pre = {"ccw": "transpose=2,", "cw": "transpose=1,"}.get(rot, "")
    if mode == "fill":
        # crop window (after any rotation) done in ffmpeg via expressions
        fg = (f"{pre}crop='min(iw,ih*9/16)':ih:'max(0,min(iw-min(iw,ih*9/16),iw*{cx}-min(iw,ih*9/16)/2))':0,"
              f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.7,{GRADE}[v]")
        fc = f"[0:v]{fg}"
    else:
        fc = (f"[0:v]{pre}split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=28,"
              f"eq=brightness=-0.15:saturation=1.1[bg];[b]scale=1400:-2:flags=lanczos,unsharp=5:5:0.5,{GRADE}[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2[v]")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", path, "-t", str(dur + 0.4), "-an", "-r", str(FPS),
                          "-filter_complex", fc, "-map", "[v]", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = int(round(dur * FPS)); last = None
    for i in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = Image.frombuffer("RGB", (W, H), b)
        if last is None: last = Image.new("RGB", (W, H))
        yield last
    p.stdout.close(); p.wait()

def photo_frames(path, dur, cx=0.5, z0=1.0, z1=1.12, pan=0.0):
    im = Image.open(path).convert("RGB"); sw, sh = im.size
    cw = min(sw, int(sh * 9 / 16)); ch = int(cw * 16 / 9)
    # when the photo is landscape-ish keep full height, pan across it
    sc = (W * 1.2) / cw
    big = im.resize((int(sw * sc), int(sh * sc)), Image.LANCZOS)
    a = np.asarray(big).astype(np.float32); a = (a - 128) * 1.05 + 128 + 3
    big = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); bw, bh = big.size
    ww = W * 1.2; hh = ww * 16 / 9
    n = int(round(dur * FPS))
    for i in range(n):
        k = i / max(1, n - 1); z = z0 + (z1 - z0) * k
        vw, vh = ww / z, hh / z
        xc = bw * (cx + pan * (k - 0.5)); yc = bh / 2
        x = min(max(0, xc - vw / 2), bw - vw); y = min(max(0, yc - vh / 2), bh - vh)
        yield big.resize((W, H), Image.BICUBIC, box=(x, y, x + vw, y + vh))

def vclip(f, ss, dur, **kw): return ("clip", f, ss, dur, kw)
def pic(f, dur, **kw): return ("pic", f, dur, kw)

def frames_for(shots):
    for s in shots:
        if s[0] == "clip":
            _, f, ss, dur, kw = s; yield from clip_frames(f, ss, dur, **kw)
        else:
            _, f, dur, kw = s; yield from photo_frames(f, dur, **kw)

# ---------------------------------------------------------------- overlays
def grad(img, top, h=820, a=170):
    g = np.linspace(1, 0, h) ** 1.5 * a
    if not top: g = g[::-1]
    lay = Image.new("RGBA", (W, h), (6, 8, 14, 0)); lay.putalpha(Image.fromarray(np.repeat(g[:, None], W, 1).astype(np.uint8)))
    img.alpha_composite(lay, (0, 0 if top else H - h))

def tag(lines, size, fill=WHITE, weight=b"ExtraBold"): return text_img(lines, size, fill, weight)

def end_card(img, t, t0):
    img.alpha_composite(K.END_BG)
    show(img, K.E_BRAND, W / 2, 640, t, t0 + 0.05)
    if t > t0 + 0.2:
        k = ease((t - t0 - 0.2) / 0.5); ImageDraw.Draw(img).line((W / 2 - 230 * k, 720, W / 2 + 230 * k, 720), fill=GOLD, width=4)
    show(img, K.E_WA, W / 2, 900, t, t0 + 0.3)
    if t > t0 + 0.55:
        p = 1 + 0.025 * math.sin((t - t0) * 5)
        lay = K.E_NUM.resize((int(K.E_NUM.width * p), int(K.E_NUM.height * p)), Image.LANCZOS)
        show(img, lay, W / 2, 1080, t, t0 + 0.55)
    show(img, K.E_SUB, W / 2, 1230, t, t0 + 0.8)

def cuts_flash(img, t, cuts):
    for c in cuts:
        if c <= t < c + 0.08:
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(80 * (1 - (t - c) / 0.08)))))

# ---------------------------------------------------------------- audio
def load(path, secs=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-t", str(secs)] if secs else []) + ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.check_output(cmd), np.float32).astype(np.float64)

def music(dur, bpm, cuts=(), impacts=(), end_drop=None, seed=1):
    n = int(dur * SR); m = np.zeros(n); rng = np.random.default_rng(seed); beat = 60 / bpm
    def add(sig, at, g):
        i = int(at * SR); j = min(n, i + len(sig))
        if 0 <= i < n: m[i:j] += sig[:j - i] * g
    kt = np.arange(int(0.35 * SR)) / SR
    kick = np.sin(2 * np.pi * np.cumsum(50 + 110 * np.exp(-kt / 0.025)) / SR) * np.exp(-kt / 0.14)
    hn = int(0.05 * SR); hat = np.diff(rng.normal(0, 1, hn), prepend=0) * np.exp(-np.arange(hn) / SR / 0.012)
    cn = int(0.2 * SR); clap = np.convolve(rng.normal(0, 1, cn) * np.exp(-np.arange(cn) / SR / 0.05), [1, -0.6], "same")
    chords = [(55.0, [220, 277.2, 329.6]), (46.25, [185, 220, 277.2]), (36.71, [146.8, 185, 220]), (41.2, [164.8, 207.7, 246.9])]
    for b in range(int(dur / beat) + 1):
        tb = b * beat
        if tb > dur - 0.8: break
        bf, ch = chords[(b // 8) % 4]
        calm = end_drop is not None and tb >= end_drop
        if not calm:
            add(kick, tb, 0.5)
            if b % 4 in (1, 3): add(clap, tb, 0.16)
            add(hat, tb + beat / 2, 0.09)
            bn = int(beat / 2 * SR); bt = np.arange(bn) / SR
            add(np.sin(2 * np.pi * bf * 2 * bt) * np.minimum(1, bt / 0.01) * np.exp(-bt / 0.18), tb + beat / 2, 0.26)
        if b % 8 == 0:
            pn = int(beat * 8 * SR); pt = np.arange(pn) / SR
            pad = sum(np.sin(2 * np.pi * f * pt) + 0.3 * np.sin(2 * np.pi * f * 2.003 * pt) for f in ch)
            pad *= np.minimum(1, pt / 0.4) * np.minimum(1, (pn / SR - pt) / 0.4); add(pad, tb, 0.04)
    it = np.arange(int(1.0 * SR)) / SR
    imp = np.sin(2 * np.pi * 42 * it) * np.exp(-it / 0.35) + rng.normal(0, 0.3, len(it)) * np.exp(-it / 0.05)
    for c in impacts: add(imp, c, 0.45)
    for c in cuts:
        wn = int(0.16 * SR); add(np.convolve(rng.normal(0, 1, wn), np.ones(20) / 20, "same") * np.hanning(wn), c - 0.08, 0.22)
    return m

def mix_and_write(vo, vo_at, mus, dur, amb=None, amb_g=0.0, name="_a.wav"):
    n = int(dur * SR); voice = np.zeros(n); i = int(vo_at * SR); voice[i:i + len(vo)] = vo[:n - i]
    env = np.convolve(np.abs(voice), np.ones(2205) / 2205, "same"); duck = 1 - 0.5 * np.clip(env / max(1e-9, env.max() * 0.25), 0, 1)
    mus = mus * duck
    if amb is not None:
        a = np.resize(amb, n) * amb_g; mus = mus + a * np.minimum(1, (dur - np.arange(n) / SR) / 1.0)
    fade = np.ones(n); fl = int(1.0 * SR); fade[-fl:] = np.linspace(1, 0, fl); mus *= fade
    mix = voice / max(1e-6, np.abs(voice).max()) * 0.8 + mus
    mix = np.tanh(mix * 1.2) / np.tanh(1.2); mix *= 0.72 / np.abs(mix).max()
    p = os.path.join(HERE, name)
    with wave.open(p, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())
    return p

def render(shots, overlay_fn, wav, dur, out, preview_name):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    nf = int(dur * FPS)
    for i, fr in enumerate(frames_for(shots)):
        if i >= nf: break
        t = i / FPS; img = fr.convert("RGBA"); overlay_fn(img, t); rgb = img.convert("RGB")
        if i == 20: rgb.save(os.path.join(OUT, preview_name + "_first_frame.png"))
        if os.environ.get("PREVIEW") and i % 15 == 7:
            d = os.path.join(HERE, "_preview", preview_name); os.makedirs(d, exist_ok=True); rgb.resize((216, 384)).save(os.path.join(d, f"{i:04d}.jpg"))
        ff.stdin.write(rgb.tobytes())
    ff.stdin.close(); ff.wait(); os.remove(wav); print(out)

# ================================================================ VIDEO 1: history
def history():
    DUR = 31.5; VO_AT = 0.2
    S = lambda f: os.path.join(ST, f)
    shots = [
        vclip(S("v_14918327.mp4"), 2.0, 5.9, cx=0.5),                         # 0-5.9  creek
        pic(S("p_1572223.jpg"), 1.4, cx=0.5, z0=1.0, z1=1.1),                  # 5.9-7.3 desert (oil)
        vclip(os.path.join(BST, "v_1660911.mp4"), 3.0, 1.1, cx=0.5),           # 7.3-8.4 sea/ports
        vclip(S("v_8243345.mp4"), 0.5, 4.9, cx=0.5),                           # 8.4-13.3 Palm
        vclip(os.path.join(BST, "v_7169071.mp4"), 2.0, 3.0, cx=0.5),           # 13.3-16.3 Burj
        vclip(os.path.join(BST, "v_7169446.mp4"), 3.0, 3.1, cx=0.5),           # 16.3-19.4 marina night
        vclip(os.path.join(CL, "V1.mp4"), 13.4, 5.9, cx=0.5),                  # 19.4-25.3 master plan model (user's footage)
        pic(os.path.join(BST, "p_19894545.jpg"), 6.2, cx=0.62, z0=1.0, z1=1.1),# 25.3-31.5 sunset end
    ]
    CUTS = (5.9, 7.3, 8.4, 13.3, 16.3, 19.4, 25.3)
    T = lambda s, **k: tag(s if isinstance(s, list) else [s], k.get("size", 120), k.get("fill", WHITE))
    L = [  # (layer, t_in, t_out, cy)
        (T("BEFORE 1966", size=132), 0.3, 3.3, 1180), (T(["Pearl divers.", "Traders."], size=118), 3.4, 5.8, 1180),
        (T("1966: OIL", size=140, fill=GOLD), 6.0, 7.25, 1180), (T("1979: PORTS", size=130, fill=GOLD), 7.4, 8.35, 1180),
        (T(["EARLY 2000s"], size=128), 8.5, 9.9, 1180), (T(["FREEHOLD", "OPENS"], size=130, fill=GOLD), 9.9, 11.6, 1180),
        (T(["THE PALM", "RISES"], size=134), 11.7, 13.25, 1180),
        (T("2010", size=190, fill=GOLD), 13.8, 14.65, 1180), (T(["BURJ KHALIFA", "OPENS"], size=116), 14.7, 16.25, 1180),
        (T("TODAY", size=150, fill=GOLD), 16.45, 17.7, 1180), (T(["RECORD", "YEARS"], size=150), 17.8, 19.35, 1180),
        (T("NEXT: 2040", size=140, fill=GOLD), 19.5, 21.0, 1180), (T(["MASTER", "PLAN"], size=140), 21.0, 22.8, 1180),
        (T(["5.8 MILLION", "PEOPLE"], size=124, fill=GOLD), 22.9, 25.25, 1180),
        (T(["STILL BEING", "BUILT"], size=140), 25.4, 27.15, 1180),
    ]
    small = [(tag(["Dubai Creek, today"], 44, WHITE, b"SemiBold"), 0.4, 5.8, 1790)]
    foot = tag(["Palm Springs by Nakheel, scale model"], 44, WHITE, b"SemiBold")
    def ov(img, t):
        img.alpha_composite(K.VIG)
        if t < 27.1: grad(img, False, 900, 175)
        for lay, a, b, cy in L:
            if a <= t < b: show(img, lay, W / 2, cy, t, a, b, 34)
        for lay, a, b, cy in small:
            if a <= t < b: show(img, lay, W / 2, cy, t, a, b, 10)
        if 19.5 <= t < 25.2: show(img, foot, W / 2, 1790, t, 19.5, 25.2, 10)
        if t >= 27.2: end_card(img, t, 27.2)
        cuts_flash(img, t, CUTS)
    vo = load(os.path.join(A, "vo_history.mp3"))
    wav = mix_and_write(vo, VO_AT, music(DUR, 112, CUTS, (0.1, 13.3, 27.2), end_drop=27.4), DUR, name="_hist.wav")
    render(shots, ov, wav, DUR, os.path.join(OUT, "Dubai_Real_Estate_History.mp4"), "history")

# ================================================================ VIDEO 2: Palm Springs
def palm():
    """Palm Springs Phase 2 is SOLD OUT (per the broker). Message: proof + missed-it CTA for the next launch."""
    DUR = 22.5; VO_AT = 0.2
    C = lambda n: os.path.join(CL, n)
    shots = [
        vclip(C("V7.mp4"), 0.6, 3.0, mode="fit"),                              # 0-3.0 wide waterfront crowd
        vclip(C("V3.mp4"), 0.8, 1.4, mode="fit", rot="ccw"),                   # 3.0-4.4 unit board (shot sideways -> rotated)
        vclip(C("V4.mp4"), 9.2, 2.2, mode="fit"),                              # 4.4-6.6 crowd
        vclip(C("V1.mp4"), 13.2, 2.0, cx=0.5),                                 # 6.6-8.6 scale model
        vclip(C("V1.mp4"), 19.2, 1.9, cx=0.5),                                 # 8.6-10.5 model, green landscape
        vclip(C("V6.mp4"), 5.6, 3.6, cx=0.5),                                  # 10.5-14.1 lawn / community
        vclip(C("V4.mp4"), 12.0, 1.8, mode="fit"),                             # 14.1-15.9 crowd again
        vclip(C("V1.mp4"), 0.5, 6.6, cx=0.5),                                  # 15.9-22.5 sales hall (end)
    ]
    CUTS = (3.0, 4.4, 6.6, 8.6, 10.5, 14.1, 15.9)
    T = lambda s, **k: tag(s if isinstance(s, list) else [s], k.get("size", 120), k.get("fill", WHITE))
    cy = 1230
    sold = T("SOLD OUT", size=190, fill=GOLD).rotate(5, Image.BICUBIC, expand=True)
    L = [
        (T("NAKHEEL", size=100, fill=GOLD), 0.3, 1.25, cy), (T(["PALM", "SPRINGS"], size=170), 1.15, 2.2, cy - 40),
        (T("PHASE 2", size=170), 2.1, 3.15, cy),
        (sold, 3.2, 6.55, cy),
        (T(["LAUNCH", "DAY"], size=130), 4.5, 6.55, 1560),
        (T(["VILLAS &", "TOWNHOUSES"], size=124), 6.9, 9.3, cy), (T(["CANYON", "PARK"], size=150, fill=GOLD), 9.35, 10.45, cy),
        (T(["CYCLING.", "POOLS."], size=140), 10.6, 12.3, cy), (T(["COURTS.", "SCHOOL."], size=140, fill=GOLD), 12.4, 14.05, cy),
        (T(["EVERYONE", "WANTED IN"], size=130), 14.2, 15.85, cy),
        (T(["MISSED", "IT?"], size=170, fill=GOLD), 16.0, 16.9, cy), (T(["BE FIRST ON", "THE NEXT LAUNCH"], size=92), 16.95, 18.25, cy),
    ]
    note = tag(["Source: nakheel.com, Palm Springs"], 40, WHITE, b"SemiBold")
    def ov(img, t):
        img.alpha_composite(K.VIG)
        if t < 18.2: grad(img, False, 950, 190)
        for lay, a, b, c in L:
            if a <= t < b: show(img, lay, W / 2, c, t, a, b, 34)
        if 6.7 <= t < 14.1: show(img, note, W / 2, 1830, t, 6.7, 14.1, 8)
        if t >= 18.3:
            img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 40)))
            end_card(img, t, 18.35)
        cuts_flash(img, t, CUTS)
    vo = load(os.path.join(A, "vo_palm2.mp3"))
    amb = np.concatenate([load(C("V4.mp4"), 16.9), load(C("V7.mp4"), 7.6)])
    wav = mix_and_write(vo, VO_AT, music(DUR, 108, CUTS, (0.1, 3.2, 18.3), end_drop=None, seed=3), DUR, amb=amb, amb_g=0.45, name="_palm.wav")
    render(shots, ov, wav, DUR, os.path.join(OUT, "Palm_Springs_Phase2_SoldOut.mp4"), "palm")

if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "both"
    if w in ("history", "both"): history()
    if w in ("palm", "both"): palm()
