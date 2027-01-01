"""Three 9:16 lead-gen reels for BHP Properties. Run: python3 make_viral3.py rent|rank|two
Formats follow outlier Dubai reels (rent question, buyer ranking, "what does X get you").
Pexels footage lives in assets/stock (gitignored). Numbers and sources are in the captions file."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
import make_videos as M
from make_videos import *
S = lambda i: os.path.join(ST, f"{i}.mp4")
P = lambda i: os.path.join(ST, f"p_{i}.jpg")
RED = (226, 38, 46); INK = (12, 14, 20); CX = W / 2; VO_AT = 0.08

def box(text, size, fg=WHITE, bg=RED, px=34, py=16, r=20):
    f = K.F(size); l, t, rr, b = f.getbbox(text)
    im = Image.new("RGBA", (int(rr - l + 2 * px), int(size * 1.12 + 2 * py))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=bg + (255,))
    d.text((im.width / 2, im.height / 2), text, font=f, fill=fg, anchor="mm"); return im

def fit(lines, size, fill, maxw=1000):
    im = text_img(lines, size, fill)
    while im.width - 80 > maxw: size -= 4; im = text_img(lines, size, fill)
    return im

def caps(rows, cy=1300):
    """rows: (t_in, t_out, text, gold?)"""
    L = [(fit(x[2].split("|"), 112, GOLD if len(x) > 3 else WHITE), x[0] + VO_AT, x[1] + VO_AT) for x in rows]
    def f(img, t):
        for lay, a, b in L:
            if a <= t < b: show(img, lay, CX, cy, t, a, b, 18)
    return f

def message_cta(t0, tail="for what you need", sub=2.2):
    """End card, in time with vo_cta.mp3: Message / BHP Properties / for what you need."""
    sub_at = sub; head = box("MESSAGE", 84, INK, WHITE); sub = fit([tail], 88, WHITE, 940)
    wa = K.E_WA.resize((int(K.E_WA.width * .8), int(K.E_WA.height * .8)), Image.LANCZOS); num = text_img([K.PHONE], 92)
    name = "BHP PROPERTIES"; fw = K.F(96); x0 = 480 - fw.getlength(name) / 2
    card = Image.new("RGBA", (960, 220)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, 959, 219), 60, fill=(255, 255, 255, 255), outline=GOLD + (255,), width=8)
    def f(img, t):
        if t < t0: return
        img.alpha_composite(K.END_BG)
        show(img, head, CX, 520, t, t0)
        c = card.copy(); n = min(len(name), max(0, int((t - t0 - 0.45) / 0.09)))
        ImageDraw.Draw(c).text((x0, 110), name[:n], font=fw, fill=INK, anchor="lm")
        if n == len(name):
            z = 1 + 0.02 * math.sin((t - t0) * 7); c = c.resize((int(960 * z), int(220 * z)), Image.LANCZOS)
        show(img, c, CX, 720, t, t0 + 0.05); show(img, sub, CX, 920, t, t0 + sub_at)
        show(img, wa, CX, 1130, t, t0 + 0.9); show(img, num, CX, 1270, t, t0 + 1.0)
    return f

def voice(path, cut):
    """Keep the read up to `cut` seconds, then the shared sign-off line at the same loudness."""
    v = load(os.path.join(A, path))[:int(cut * SR)].copy(); c = load(os.path.join(A, "vo_cta.mp3"))
    n = int(.02 * SR); v[-n:] *= np.linspace(1, 0, n)
    lvl = lambda x: np.sqrt(np.mean(x[np.abs(x) > .02] ** 2))
    return np.concatenate([v, np.zeros(int(.1 * SR)), c * lvl(v) / lvl(c)])

def build(name, out, dur, vo, cut, shots, layers, dings, ticks, impacts, bpm, seed):
    cuts, x = [], 0
    for s in shots: x += s[3] if s[0] == "clip" else s[2]; cuts.append(x)
    assert x >= dur, (x, dur)
    cuts = tuple(cuts[:-1])
    m = music(dur, bpm, cuts, impacts, seed=seed)
    def add(freq, at, g, d):
        n = np.arange(int(d * SR)) / SR; s = (np.sin(2 * np.pi * freq * n) + .4 * np.sin(2 * np.pi * freq * 2.01 * n)) * np.exp(-n / (d / 5))
        i = int(at * SR); s = s[:max(0, len(m) - i)]; m[i:i + len(s)] += s * g
    for a in dings: add(1174, a, 0.32, 0.5)
    for a in ticks: add(2300, a, 0.12, 0.05)
    wav = mix_and_write(voice(vo, cut), VO_AT, m, dur, name=f"_{name}.wav")
    def ov(img, t):
        img.alpha_composite(K.VIG); grad(img, True, 760, 150); grad(img, False, 900, 160)
        for f in layers: f(img, t)
        cuts_flash(img, t, cuts)
    render(shots, ov, wav, dur, os.path.join(OUT, out), name)

def rent():
    hook1, hook2 = box("HOW MUCH RENT", 98), box("DO YOU PAY?", 98, INK, WHITE)
    lab, own = text_img(["RENT YOU PAID"], 58), text_img(["WHAT YOU OWN"], 58)
    zero = text_img(["0"], 330, RED); f = K.F(140)
    def ov(img, t):
        if t < 1.75: 
            show(img, hook1, CX, 700, t, -1); show(img, hook2, CX, 850, t, -0.2)
        if 10.15 <= t < 13.25: img.alpha_composite(K.END_BG)
        if 4.2 <= t < 13.2:                       # running rent counter
            v = 62000 * ease((t - 4.2) / 1.2) if t < 6.45 else 62000 + 248000 * min(1, (t - 6.45) / 3.0)
            show(img, lab, CX, 330, t, 4.2, 13.2)
            show(img, text_img([f"AED {int(round(v, -2)):,}"], 132, GOLD if t < 6.45 else (255, 92, 92)), CX, 450, t, 4.2, 13.2)
            if t >= 6.45: show(img, text_img([f"YEAR {min(5, int(v / 62000 + 1e-6))}"], 70), CX, 570, t, 6.45, 10.2)
        if 10.3 <= t < 13.2: show(img, own, CX, 740, t, 10.3, 13.2); show(img, zero, CX, 930, t, 11.72, 13.2, 80)
    c = caps([(1.68, 3.6, "In Dubai, the|average 1-bed"), (3.68, 6.3, "is about 62,000|a year", 1), (6.4, 7.8, "Stay 5 years..."), (7.88, 10.15, "That's 310,000", 1),
              (10.24, 11.62, "And what do|you own?"), (11.68, 13.0, "ZERO.", 1), (13.36, 14.98, "Now, same city."), (15.08, 15.88, "Same view."),
              (15.92, 17.5, "But YOUR name|on the door", 1), (17.6, 18.52, "Many new projects"), (18.56, 20.3, "let you pay|while they build", 1)])
    build("rent", "1_How_Much_Rent_Do_You_Pay.mp4", 25.2, "vo_rent2.mp3", 20.36, [
        pic(P(19797110), 1.75, z0=1.0, z1=1.14), vclip(S(7169073), 1, 2.4), pic(P(19872816), 2.3, z1=1.1), vclip(S("7647436b"), 1.5, 3.8),
        vclip(S(7533207), 1, 3.1, cx=.6), vclip(S(17452857), 2.5, 2.6), vclip(S(7646757), .8, 1.7, cx=.55),
        pic(P(17087547), 1.4, z1=1.1), pic(P(17735412), 1.45, z1=1.1), vclip(S(10964524), 1, 5)],
        [ov, c, message_cta(20.5)], (15.95,), [6.45 + i * .15 for i in range(20)], (0.05, 11.75, 20.5), 104, 5)

def rank():
    hook1, hook2 = box("WHO IS BUYING", 104), box("THE MOST IN DUBAI?", 80, INK, WHITE)
    rows = [("1", None, "? ? ?", "", 10.1), ("2", "gb", "UK", "13.3%", 8.95), ("3", "eg", "EGYPT", "12.6%", 7.3), ("4", "us", "USA", "9.0%", 5.4), ("5", "pk", "PAKISTAN", "6.9%", 3.55)]
    def row(n, fl, nm, pc, on):
        im = Image.new("RGBA", (920, 138)); d = ImageDraw.Draw(im); top = n == "1"
        d.rounded_rectangle((0, 0, 919, 137), 30, fill=(GOLD + (255,)) if on and top else (14, 18, 28, 225), outline=GOLD + (255,), width=4 if on else 2)
        col = INK if on and top else WHITE
        d.text((70, 69), n, font=K.F(80), fill=col if top else GOLD, anchor="mm")
        if on:
            if fl: im.alpha_composite(Image.open(os.path.join(A, "flags", fl + ".png")).convert("RGBA").resize((120, 90)), (140, 24))
            d.text((290 if fl else 460, 69), nm, font=K.F(72), fill=col, anchor="lm" if fl else "mm"); d.text((885, 69), pc, font=K.F(64), fill=GOLD, anchor="rm")
        return im
    R = [(row(n, f, a, b, 0), row(n, f, a, b, 1), t + VO_AT) for n, f, a, b, t in rows]
    title = fit(["TOP BUYERS IN DUBAI 2026"], 66, WHITE); src = text_img(["Source: DXBinteract data via Harbor Real Estate, Feb-May 2026"], 30, WHITE, b"SemiBold")
    def ov(img, t):
        if t < 2.55: show(img, hook1, CX, 700, t, -1); show(img, hook2, CX, 850, t, -.2)
        if 2.55 <= t < 14.45:
            img.alpha_composite(K.END_BG); show(img, title, CX, 330, t, 2.55, 14.45)
            for i, (off, on, a) in enumerate(R):
                y = 480 + i * 160
                if t < a: show(img, off, CX, y, t, 2.55)
                else:
                    z = 1 + .12 * max(0, 1 - (t - a) / .25) + (.025 * math.sin((t - a) * 9) if i == 0 else 0)
                    l = on.resize((int(920 * z), int(138 * z)), Image.LANCZOS); img.alpha_composite(l, (int(CX - l.width / 2), int(y - l.height / 2)))
            show(img, src, CX, 1235, t, 2.55, 14.45)
        if 17.4 <= t < 19.75: show(img, SEVEN, CX, 640, t, 17.4, 19.75)
        if 20.6 <= t < 22.65: show(img, ZERO, CX, 640, t, 20.6, 22.65)
    SEVEN = text_img(["~7%"], 330, GOLD); ZERO = text_img(["0%"], 360, GOLD)
    c = caps([(9.84, 11.1, "And number 1..."), (11.16, 12.9, "is WAY ahead|of everyone", 1), (12.96, 14.35, "Guess it in|the comments", 1),
              (14.44, 16.1, "So why are they|all buying here?"), (16.24, 17.4, "Apartments return"), (17.44, 18.7, "around 7% a year", 1), (18.8, 19.7, "before costs"),
              (19.72, 20.6, "And Dubai takes"), (20.64, 22.55, "zero income tax|on your rent", 1), (22.64, 23.75, "They already|moved.")], cy=1400)
    build("rank", "2_Who_Is_Buying_Dubai.mp4", 28.4, "vo_rank.mp3", 23.76, [
        vclip(S(18647269), 1, 2.55), vclip(S(14918326), 0, 10.4, cx=.5), vclip(S(14918326), 9, 1.5), vclip(S(12605297), 3, 1.75, cx=.55), vclip(S(7169073), 6, 1.8),
        pic(P(17735412), 1.7, cx=.6, z1=1.1), pic(P(16574493), 2.95, z1=1.15), vclip(S("7647436b"), 5, 1.15), vclip(S(8396982), 11, 5)],
        [ov, c, message_cta(23.85)], (3.6, 5.45, 7.35, 9.0), (), (0.05, 10.55, 23.85), 108, 9)

def two():
    h0, h1 = box("WHAT DOES", 84, INK, WHITE), box("AED 2,000,000", 118); h2 = box("REALLY GET YOU?", 84, INK, WHITE)
    IT = [("1", "A HOME", 5.1), ("2", "RENT INCOME", 7.5), ("3", "10-YEAR VISA", 16.5)]
    def item(n, s, on):
        im = Image.new("RGBA", (860, 96)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 859, 95), 26, fill=(GOLD + (255,)) if on else (14, 18, 28, 225), outline=GOLD + (255,), width=3)
        d.text((66, 48), n, font=K.F(60), fill=INK if on else GOLD, anchor="mm"); d.text((140, 48), s if on else "? ? ?", font=K.F(56), fill=INK if on else WHITE, anchor="lm")
        if on: d.line([(760, 50), (785, 72), (828, 26)], fill=INK, width=12, joint="curve")
        return im
    I = [(item(n, s, 0), item(n, s, 1), t + VO_AT) for n, s, t in IT]; rule = text_img(["Eligibility rules apply. Check current requirements."], 34, WHITE, b"SemiBold")
    big = text_img(["~140,000"], 190, GOLD); per = text_img(["AED a year, at 7% gross"], 56)
    def ov(img, t):
        if t < 3.35: show(img, h0, CX, 600, t, -1); show(img, h1, CX, 760, t, -1); show(img, h2, CX, 920, t, -1)
        if 3.4 <= t < 23.85:
            for i, (off, on, a) in enumerate(I):
                y = 215 + i * 106
                if t < a: show(img, off, CX, y, t, 3.4 + i * .15)
                else:
                    z = 1 + .12 * max(0, 1 - (t - a) / .25); l = on.resize((int(860 * z), int(96 * z)), Image.LANCZOS); img.alpha_composite(l, (int(CX - l.width / 2), int(y - l.height / 2)))
        if 9.9 <= t < 13.05: show(img, big, CX, 880, t, 9.9, 13.05); show(img, per, CX, 1030, t, 10.1, 13.05)
        if 16.5 <= t < 23.85: show(img, rule, CX, 1500, t, 16.5, 23.85)
    c = caps([(3.36, 4.4, "3 things."), (4.96, 6.85, "A home,|in your name"), (7.52, 8.2, "Rent.", 1), (8.24, 9.25, "At 7%, that's"), (9.28, 11.8, "around 140,000|a year", 1), (11.88, 12.98, "before costs"),
              (13.04, 13.94, "And 3..."), (13.96, 15.62, "the one most|people miss", 1), (15.64, 16.5, "You can apply for"), (16.56, 18.2, "a 10-year|Golden Visa", 1), (18.24, 20.1, "For you, and|your family"),
              (20.16, 21.14, "One purchase."), (21.16, 21.9, "A home."), (21.92, 22.76, "An income."), (22.8, 23.8, "A future.", 1)])
    build("two", "3_What_2_Million_Gets_You.mp4", 28.4, "vo_2m.mp3", 23.84, [
        vclip(S(17452857), 1.5, 3.4), vclip(S(18455890), 3, 1.5), pic(P(17087547), 2.05, z1=1.12), vclip(S(7277163), 2, 2.4), pic(P(19872816), 3.7, z1=1.15), vclip(S(11630726), 5, 2.6, cx=.45),
        vclip(S(7348159), 14, 4.5), vclip(S(10614138), 1, 1.0), pic(P(17735412), .8, z1=1.08), pic(P(16574493), .85, z1=1.08), vclip(S(7348159), 36, 1.1), vclip(S(18647269), 5, 5)],
        [ov, c, message_cta(23.95)], (5.18, 7.58, 16.58), (), (0.05, 14.0, 23.95), 100, 12)

if __name__ == "__main__": {"rent": rent, "rank": rank, "two": two}[sys.argv[1]]()
