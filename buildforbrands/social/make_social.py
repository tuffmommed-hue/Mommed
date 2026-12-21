"""BuildForBrandsCo social set - Post 1, Reel 2, Reel 3 (fictional demo UI, not client work).
All voice: ElevenLabs "Lowell" (social/voice/*.mp3). Music/SFX synthesised.
  python3 make_social.py p1|r2|r3 [preview t t ...]
"""
import os, sys, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import sites as S
import make_bfb_reel as R
from sites import F, rr
HERE = os.path.dirname(os.path.abspath(__file__)); VD = os.path.join(HERE, "voice"); OUTD = os.path.join(HERE, "out")
W, H, FPS = 1080, 1920, 30
BLUE, WHITE, GREY, BG = R.BLUE, R.WHITE, R.GREY, R.BG
clamp, eo, eio, lerp = R.clamp, R.eo, R.eio, R.lerp
MW, MH = S.MW, S.MH
RED = (255, 90, 90)

def home_mobile(menu=0.0, pulse=0.0, scroll=0):
    """brochure-style homepage where contact is hidden behind the menu"""
    im = Image.new("RGB", (MW, MH), (250, 249, 246)); d = ImageDraw.Draw(im)
    im.paste(S.cover(S.photo("facial"), MW, 760, 0.5, 0.4), (0, 190 - scroll))
    d = ImageDraw.Draw(im)
    d.text((50, 130), "GLOW STUDIO", font=F("InterDisplay-Black", 36), fill=S.DARK, anchor="lm")
    for k in range(3): rr(d, [680, 114 + k * 14, 730, 120 + k * 14], 3, fill=S.DARK)
    d.text((50, 1010), "Beauty, made simple.", font=F("InterDisplay-Bold", 56), fill=S.DARK)
    for k, s in enumerate(["Our story  ·  Our team  ·  Journal", "Treatments, products, gift cards and more.", "Follow us on Instagram and TikTok."]):
        d.text((50, 1110 + k * 56), s, font=F("Inter-Regular", 28), fill=(110, 120, 115))
    for k in range(4): rr(d, [50 + k * 175, 1370, 205 + k * 175, 1450], 20, fill=(236, 238, 234))
    S.status_bar(d)
    if menu > 0:
        ov = Image.new("RGBA", (MW, MH), (0, 0, 0, int(110 * menu))); im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
        pw = 620; x0 = int(MW - pw * menu); d.rectangle([x0, 0, MW, MH], fill=(255, 255, 255))
        for k, s in enumerate(["Home", "About", "Treatments", "Journal", "Gallery", "Contact"]):
            col = BLUE if (s == "Contact" and pulse > 0) else S.DARK
            d.text((x0 + 60, 290 + k * 110), s, font=F("InterDisplay-Bold", 50), fill=col, anchor="lm")
    return im

def phone(content): return R.phone(content)
def tap(img, x, y, t, t0): R.tap(img, x, y, (t - t0) / 0.45)
def sp(cx, cy, sc, sx, sy): return R.screen_point(cx, cy, sc, "phone", sx, sy)

def end_card(img, t, t0, dim=0.0):
    """closing card: wordmark + SEE OUR WORK (no 'link in bio' until the bio points to the portfolio)"""
    p = eo((t - t0) / 0.4)
    if p <= 0: return img
    bg = R.BG_DARK.copy(); img = Image.blend(img, bg, p * 0.92) if p < 1 else bg
    R.text_line(img, [("BUILD", WHITE), ("FOR", WHITE), ("BRANDS", WHITE), ("CO.", BLUE)], W / 2, 760, 90, t, t0 + 0.1, stagger=0.08, spacing=2)
    R.text_line(img, R.words("YOUR BRAND. YOUR WEBSITE.", col=GREY), W / 2, 870, 40, t, t0 + 0.5, font="Inter-SemiBold", stagger=0.05, rise=14, spacing=3)
    lab = "SEE OUR WORK"; f = F("Inter-Black", 54); tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(lab, font=f)
    a = eo((t - t0 - 0.9) / 0.4)
    if a > 0:
        lay = Image.new("RGBA", (int(tw + 190), 190), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([45, 35, 45 + tw + 100, 155], 60, fill=BLUE + (int(255 * a),)); d.text((95 + tw / 2, 95), lab, font=f, fill=WHITE + (int(255 * a),), anchor="mm")
        img.paste(lay, (int(W / 2 - lay.width / 2), 1120), lay)
    R.text_line(img, [("buildforbrandsco.com", WHITE)], W / 2, 1400, 44, t, t0 + 1.3, font="Inter-Bold", stagger=0, rise=12)
    return img

# ---------------------------------------------------------------- audio
SR = R.SR
def pad_music(dur):
    N = int(SR * dur); y = np.zeros(N); prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
    for k in range(int(dur / 2) + 1):
        ch = prog[k % 4]; L = int(2.4 * SR); x = np.arange(L) / SR
        s = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * x) for m in ch) * np.minimum(1, x / 0.4) * np.minimum(1, (2.4 - x) / 0.8)
        R.add(y, s * 0.10, k * 2.0)
    for b in range(int(dur / 0.5)):  # soft hat tick
        L = int(0.03 * SR); R.add(y, np.random.default_rng(b).standard_normal(L) * np.exp(-np.arange(L) / SR * 180) * 0.05, b * 0.5 + 0.25)
    return y

def mix(dur, vo_parts, vo_file, sfx, path, end_t):
    N = int(SR * dur); y = pad_music(dur)
    for kind, t0 in sfx:
        R.add(y, {"click": R.click(), "whoosh": R.whoosh(0.5, 0.2), "chime": R.chime(), "impact": R.impact(0.5)}[kind], t0)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(VD, vo_file), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    src = np.frombuffer(raw, "<i2").astype(np.float64) / 32768
    vo = np.zeros(N); act = np.zeros(N)
    for s0, s1, at in vo_parts:
        seg = src[int(s0 * SR):int(s1 * SR)].copy(); f = int(0.02 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        i = int(at * SR); j = min(N, i + len(seg)); vo[i:j] += seg[: j - i]; act[i:j] = 1
    k = int(0.25 * SR); e = np.convolve(act, np.ones(k) / k, mode="same")
    y = y / (np.abs(y).max() + 1e-9) * 0.5; y = y * (1 - 0.5 * np.clip(e * 1.4, 0, 1))
    t = np.arange(N) / SR; y *= np.minimum(1, (dur - t) / 0.8)
    vo = vo / (np.abs(vo).max() + 1e-9) * 0.9
    out = np.tanh((y + vo) * 1.1) * 0.92
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes())

def render(frame, dur, wav, out):
    os.makedirs(OUTD, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(dur), "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(FPS * dur)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print("wrote", out)

# ---------------------------------------------------------------- POST 1 : two phones
P1_DUR = 9.8
def p1(t):
    img = R.BG1.copy(); sc = 0.5; cy = 1130; lx, rx = 285, 795
    R.text_line(img, R.words("BOOKING SHOULD BE", hi=()), W / 2, 270, 74, t, 0.1)
    R.text_line(img, R.words("EASY TO FIND.", hi=("FIND.",)), W / 2, 365, 74, t, 0.35)
    # left phone: hunt for contact (menu -> contact)
    m = eio((t - 3.3) / 0.35) if t > 3.3 else 0.0
    left = home_mobile(menu=m, pulse=1 if t > 4.4 else 0)
    if t > 5.0:  # contact opens a form-like page, still no booking
        p = eio((t - 5.0) / 0.3); pg = Image.new("RGB", (MW, MH), (250, 249, 246)); d = ImageDraw.Draw(pg)
        d.text((50, 190), "Contact", font=F("InterDisplay-Bold", 62), fill=S.DARK)
        for k, s in enumerate(["Name", "Email", "Message"]): rr(d, [50, 320 + k * 190, 730, 470 + k * 190], 20, outline=(210, 214, 210), width=3); d.text((80, 395 + k * 190), s, font=F("Inter-Regular", 30), fill=(150, 156, 152), anchor="lm")
        d.text((50, 960), "...then pick a service somewhere else?", font=F("Inter-Regular", 30), fill=(150, 156, 152)); S.status_bar(d)
        left = left.copy(); left.paste(pg, (int(MW * (1 - p)), 0))
    place = lambda c, x: R.place(img, phone(c), x, cy, sc)
    place(left, lx)
    for t0, (sx, sy) in [(3.0, (705, 150)), (4.5, (200, 950))]:
        x, y = sp(lx, cy, sc, sx, sy); tap(img, x, y, t, t0)
    # right phone: choose a service -> Book
    sel_t = 5.5; bt = 6.4
    sel = 0 if t > sel_t else -1; sp_ = eio((t - sel_t) / 0.2) if t > sel_t else 0
    right = S.glow_mobile(sel, sp_, -1, 1.0)
    if t > bt + 0.2:
        p = eio((t - bt - 0.2) / 0.35); right = right.copy(); right.paste(S.chat_screen(), (0, int(MH * (1 - p))))
    place(right, rx)
    for t0, (sx, sy) in [(sel_t - 0.05, (390, 445)), (bt, (390, MH - 150))]:
        x, y = sp(rx, cy, sc, sx, sy); tap(img, x, y, t, t0)
    for x0, lab, col, t0 in [(lx, "HUNT FOR CONTACT", RED, 2.2), (rx, "CHOOSE A SERVICE  >  BOOK", (90, 220, 150), 4.3)]:
        a = eo((t - t0) / 0.3)
        if a > 0:
            f = F("Inter-Black", 30); tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(lab, font=f)
            lay = Image.new("RGBA", (int(tw + 60), 80), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle([0, 0, tw + 59, 79], 40, fill=(15, 15, 18, int(235 * a)), outline=col + (int(255 * a),), width=3); d.text((30 + tw / 2, 40), lab, font=f, fill=col + (int(255 * a),), anchor="mm")
            img.paste(lay, (int(x0 - lay.width / 2), 590), lay)
    if t > 7.0:
        R.text_line(img, R.words("TWO TAPS.", hi=("TAPS.",)), W / 2, 1720, 64, t, 7.0)
    return end_card(img, t, 8.0)
P1_SFX = [("click", 3.0), ("whoosh", 3.2), ("click", 4.5), ("click", 5.45), ("click", 6.4), ("whoosh", 6.6), ("chime", 7.2), ("impact", 8.0), ("whoosh", 7.8)]
P1_VO = [(0, 8.8, 0.3)]

# ---------------------------------------------------------------- REEL 2 : two taps
R2_DUR = 12.0
def r2(t):
    img = R.BG1.copy(); sc = 0.72; cx, cy = W / 2, 1235
    sel_t, bk_t = 3.5, 6.0
    sel = 0 if t > sel_t else -1; q = eio((t - sel_t) / 0.2) if t > sel_t else 0
    c = S.glow_mobile(sel, q, -1, 1.0)
    if t > bk_t + 0.2:
        p = eio((t - bk_t - 0.2) / 0.35); c = c.copy(); c.paste(S.chat_screen(), (0, int(MH * (1 - p))))
    R.place(img, phone(c), cx, cy, sc)
    for t0, (sx, sy) in [(sel_t - 0.05, (390, 445)), (bk_t, (390, MH - 150))]:
        x, y = sp(cx, cy, sc, sx, sy); tap(img, x, y, t, t0)
    n = (1 if t > sel_t else 0) + (1 if t > bk_t else 0)
    R.text_line(img, R.words("CAN YOU BOOK", col=WHITE), W / 2, 230, 78, t, 0.1)
    R.text_line(img, R.words("IN TWO TAPS?", hi=("TWO", "TAPS?")), W / 2, 335, 78, t, 0.3)
    # tap counter pill
    lay = Image.new("RGBA", (520, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, 519, 119], 60, fill=(15, 15, 18, 235), outline=BLUE + (255,), width=4)
    d.text((70, 60), "TAPS", font=F("Inter-Black", 40), fill=GREY, anchor="lm"); d.text((380, 60), f"{n} / 2", font=F("InterDisplay-Black", 64), fill=WHITE if n < 2 else (90, 220, 150), anchor="mm")
    pop = 1 + 0.18 * math.sin(math.pi * clamp(min(abs(t - sel_t), abs(t - bk_t)) < 0.3 and 1 - min(abs(t - sel_t), abs(t - bk_t)) / 0.3 or 0))
    lay = lay.resize((int(520 * pop), int(120 * pop)), Image.BICUBIC)
    img.paste(lay, (int(W / 2 - lay.width / 2), int(455 - lay.height / 2)), lay)
    return end_card(img, t, 9.6)
R2_SFX = [("click", sel_t := 3.45), ("click", 6.0), ("whoosh", 6.2), ("chime", 6.9), ("whoosh", 9.3), ("impact", 9.6)]
R2_VO = [(0, 1.7, 0.3), (1.84, 2.84, 2.4), (2.96, 3.92, 5.1), (4.04, 5.62, 7.0), (5.78, 6.9, 9.8)]
# tap 1 lands with "service", tap 2 with "book"
R2_VO = [(0, 1.7, 0.3), (1.84, 2.84, 2.6), (2.96, 3.92, 5.3), (4.04, 5.62, 7.0), (5.78, 6.9, 9.8)]

# ---------------------------------------------------------------- REEL 3 : fix the first screen
R3_DUR = 15.0
def first_screen(a, b, c):
    """a: headline swap, b: location swap, c: button swap (0..1)"""
    im = Image.new("RGB", (MW, MH), (250, 249, 246)); d = ImageDraw.Draw(im)
    ph = S.cover(S.photo("facial"), MW, 720, 0.5, 0.4); grey = Image.new("RGB", ph.size, (205, 208, 206)); im.paste(Image.blend(grey, ph, c * 0 + b), (0, 190))
    d = ImageDraw.Draw(im); d.text((50, 130), "GLOW STUDIO" if b > 0.5 else "LOGO", font=F("InterDisplay-Black", 36), fill=S.DARK, anchor="lm")
    def mix_text(y, old, new, fo, fn, p, col):
        if p < 1: d.text((50, y), old, font=fo, fill=tuple(int(v + (250 - v) * p) for v in col))
        if p > 0: d.text((50, y), new, font=fn, fill=tuple(int(250 + (v - 250) * p) for v in col))
    mix_text(1000, "Welcome.", "Signature facials.", F("InterDisplay-Bold", 92), F("InterDisplay-Bold", 78), a, S.DARK)
    mix_text(1130, "Lorem ipsum dolor sit amet.", "Dubai Marina  ·  Book same week", F("Inter-Regular", 30), F("Inter-SemiBold", 34), b, (100, 110, 105))
    if c < 0.5: rr(d, [50, 1260, 360, 1350], 45, fill=(225, 228, 224)); d.text((205, 1305), "Learn more", font=F("Inter-Medium", 30), fill=(150, 156, 152), anchor="mm")
    else:
        pr = 1 + 0.08 * math.sin(math.pi * clamp((c - 0.5) * 2)); w_, h_ = 680 * pr, 104 * pr
        rr(d, [50, 1260, 50 + w_, 1260 + h_], int(h_ / 2), fill=S.GREEN); d.text((50 + w_ / 2, 1260 + h_ / 2), "Book on WhatsApp", font=F("Inter-Bold", 36), fill="white", anchor="mm")
    S.status_bar(d)
    return im
def r3(t):
    img = R.BG1.copy(); sc = 0.78; cx, cy = W / 2, 1110
    a = eio((t - 4.9) / 0.5); b = eio((t - 7.0) / 0.5); c = eio((t - 9.0) / 0.6)
    R.place(img, phone(first_screen(a, b, c)), cx, cy, sc)
    heads = [(0.2, 4.6, "FIX THE", "FIRST SCREEN.", ("FIRST", "SCREEN.")), (4.6, 7.0, "SAY WHAT", "YOU DO.", ("DO.",)), (7.0, 8.9, "SAY", "WHERE.", ("WHERE.",)), (8.9, 13.0, "ONE CLEAR", "BUTTON.", ("BUTTON.",))]
    for t0, t1, l1, l2, hi in heads:
        if t0 <= t < t1 + 0.0:
            al = clamp((t1 - t) / 0.15)
            R.text_line(img, R.words(l1), W / 2, 240, 80, t, t0 + 0.02, alpha=al); R.text_line(img, R.words(l2, hi=hi), W / 2, 345, 80, t, t0 + 0.15, alpha=al)
    if 11.0 < t < 13.0:
        al = clamp((13.0 - t) / 0.2); R.text_line(img, R.words("Now that's a first screen.", col=WHITE), W / 2, 1830, 44, t, 11.0, font="Inter-SemiBold", stagger=0.05, rise=12, alpha=al)
    return end_card(img, t, 13.0)
R3_SFX = [("whoosh", 4.8), ("click", 5.0), ("whoosh", 6.9), ("click", 7.1), ("click", 9.0), ("chime", 9.4), ("whoosh", 12.7), ("impact", 13.0)]
R3_VO = [(0, .8, 0.4), (.92, 2.34, 2.4), (2.44, 3.54, 5.0), (3.64, 4.58, 7.0), (4.68, 6.46, 8.8), (6.52, 8.4, 11.0), (8.5, 9.48, 13.1)]

JOBS = {"p1": (p1, P1_DUR, P1_VO, "p1.mp3", P1_SFX, "Post1_Booking_Where_People_Find_It.mp4"),
        "r2": (r2, R2_DUR, R2_VO, "r2.mp3", R2_SFX, "Reel2_Book_In_Two_Taps.mp4"),
        "r3": (r3, R3_DUR, R3_VO, "r3.mp3", R3_SFX, "Reel3_Fix_The_First_Screen.mp4")}
if __name__ == "__main__":
    fr, dur, vo, vf, sfx, name = JOBS[sys.argv[1]]
    if len(sys.argv) > 2 and sys.argv[2] == "preview":
        os.makedirs(os.path.join(HERE, "_preview"), exist_ok=True)
        for s in sys.argv[3:]: fr(float(s)).save(os.path.join(HERE, "_preview", f"{sys.argv[1]}_{s}.jpg"))
        sys.exit()
    wav = os.path.join(HERE, f"_{sys.argv[1]}.wav"); mix(dur, vo, vf, sfx, wav, dur)
    render(fr, dur, wav, os.path.join(OUTD, name))
