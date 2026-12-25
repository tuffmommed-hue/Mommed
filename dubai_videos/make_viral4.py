"""Three more 9:16 guess-the-number-1 reels. Run: python3 make_viral4.py growth|yields|million
yields and million are cut together from vo_guess.mp3 and vo_rank.mp3, same voice."""
import make_viral3 as V
from make_viral3 import *
DIM = Image.new("RGBA", (W, H), (6, 8, 14, 65))
def seg(f, a, b):
    v = load(os.path.join(A, f))[int(a * SR):int(b * SR)].copy(); n = int(.02 * SR); v[:n] *= np.linspace(0, 1, n); v[-n:] *= np.linspace(1, 0, n)
    return v * .1 / np.sqrt(np.mean(v[np.abs(v) > .02] ** 2))
def lay(parts):
    """parts: (at, file, a, b) -> one track"""
    segs = [(int(t * SR), seg(f, a, b)) for t, f, a, b in parts]; o = np.zeros(max(i + len(s) for i, s in segs))
    for i, s in segs: o[i:i + len(s)] += s
    return o
def make(track, *a): V.voice = lambda *_: track; V.build(*a[:4], None, *a[4:])

def board(title, rows, src, t0, t1):
    """rows top-down: (rank, name, value, t_on). Rank 1 stays hidden as ???"""
    def row(n, nm, pc, on):
        im = Image.new("RGBA", (940, 138)); d = ImageDraw.Draw(im); top = n == "1"; hot = on and top
        d.rounded_rectangle((0, 0, 939, 137), 30, fill=(GOLD + (255,)) if hot else (14, 18, 28, 235), outline=GOLD + (255,), width=4 if on else 2)
        d.text((66, 69), n, font=K.F(80), fill=INK if hot else GOLD, anchor="mm")
        if on:
            s = 66
            while K.F(s).getlength(nm) > 560: s -= 2
            d.text((130, 69), nm, font=K.F(s), fill=INK if hot else WHITE, anchor="lm"); d.text((908, 69), pc, font=K.F(68), fill=INK if hot else GOLD, anchor="rm")
        return im
    R = [(row(n, a, b, 0), row(n, a, b, 1), t) for n, a, b, t in rows]; ti = fit([title], 72, WHITE, 960); sr = fit([src], 32, WHITE, 1000)
    def f(img, t):
        if not t0 <= t < t1: return
        img.alpha_composite(DIM); show(img, ti, CX, 330, t, t0)
        for i, (off, on, a) in enumerate(R):
            y = 480 + i * 160
            if t < a: show(img, off, CX, y, t, t0)
            else:
                z = 1 + .14 * max(0, 1 - (t - a) / .25) + (.025 * math.sin((t - a) * 9) if i == 0 else 0)
                l = on.resize((int(940 * z), int(138 * z)), Image.LANCZOS); img.alpha_composite(l, (int(CX - l.width / 2), int(y - l.height / 2)))
        show(img, sr, CX, 1235, t, t0)
    return f
def hook(b1, b2, t1, y=700):
    def f(img, t):
        if t < t1: show(img, b1, CX, y, t, -1); show(img, b2, CX, y + 155, t, -1)
    return f

def growth():
    o = VO_AT; on = [22.8, 18.9, 15.3, 11.95, 7.45]; val = [23.95, 20.5, 16.3, 12.8, 8.5]
    rows = [("1", "? ? ?", "+153%", 24.0 + o), ("2", "JUM. GOLF ESTATES", "+119%", 18.9 + o), ("3", "JLT", "+115%", 15.3 + o), ("4", "THE MEADOWS", "+110%", 11.95 + o), ("5", "THE SPRINGS", "+109%", 7.45 + o)]
    c = caps([(3.36, 4.3, "In 5 years"), (4.44, 6.3, "prices more than|DOUBLED", 1), (22.24, 23.9, "And number 1..."), (24.0, 26.4, "up 153%", 1), (26.48, 27.75, "Guess it in|the comments", 1),
              (27.84, 29.6, "Nobody can promise|the next one"), (29.64, 31.2, "But the people|who waited..."), (31.28, 32.3, "paid DOUBLE.", 1)], cy=1400)
    v = np.concatenate([seg("vo_growth.mp3", 0, 32.3), np.zeros(int(.1 * SR)), seg("vo_cta.mp3", 0, 3.28)])
    make(v, "growth", "4_Which_Area_Made_Owners_Most.mp4", 37.0, "", [
        vclip(S(18637270), 8, 3.4), vclip(S(6754115), .3, 3.05), vclip(S(11630726), 1, 4.6, cx=.45), vclip(S(10614138), 1, 3.4), vclip(S(11209727), 4, 3.7), vclip(S(18073365), 5, 4.1),
        vclip(S(18637270), 1, 5.55), vclip(S(12605297), 6, 1.85, cx=.55), vclip(S("7647436b"), 3, 2.75), vclip(S(10964524), 2, 5)],
        [hook(box("WHICH DUBAI AREA", 90, INK, WHITE), box("MADE THE MOST?", 104), 3.35), board("PRICE GROWTH 2021 TO 2026", rows, "Advertised price per sq ft, May 2021 vs April 2026. Source: Bayut", 6.45, 27.85), c, message_cta(32.45)],
        [r[3] for r in rows[1:]], (), (0.05, 5.6, 24.05, 31.35, 32.45), 106, 21)

def yields():
    r, g = "vo_rank.mp3", "vo_guess.mp3"
    T = [2.6, 4.7, 6.8, 8.9, 11.0]
    v = lay([(0, g, 0, 2.42), (T[0], r, 2.54, 3.48), (T[1], r, 4.46, 5.32), (T[2], r, 6.34, 7.24), (T[3], r, 8.1, 8.92), (T[4], r, 9.82, 11.12),
             (T[0] + 1, g, 2.68, 3.42), (T[1] + 1, g, 3.48, 4.4), (T[2] + 1, g, 4.52, 5.5), (T[3] + 1, g, 5.62, 6.56),
             (12.4, g, 6.68, 8.28), (14.1, g, 8.36, 9.5), (15.35, g, 9.56, 10.5), (16.45, r, 12.94, 14.38), (18.1, "vo_cta.mp3", 0, 3.28)])
    names = [("ARJAN", "6.95%"), ("AL FURJAN", "7.08%"), ("DUBAI SOUTH", "7.21%"), ("SPORTS CITY", "7.76%"), ("? ? ?", "8.93%")]
    rows = [(str(5 - i), n, p, T[i] + 1.08 + (.4 if i == 4 else 0)) for i, (n, p) in enumerate(names)][::-1]
    c = caps([(11.0, 12.35, "And number 1..."), (12.4, 14.05, "Almost 9% a year|before costs", 1), (14.1, 15.3, "NOT Downtown."), (15.35, 16.4, "NOT the Marina."), (16.45, 17.95, "Guess it in|the comments", 1)], cy=1400)
    make(v, "yields", "5_Which_Area_Pays_Most_Rent.mp4", 22.8, "", [
        vclip(S(10964524), 5, 1.3), vclip(S(10567969), .5, 1.3), vclip(S(16482584), .5, 2.1), vclip(S(7169073), 9, 2.1), vclip(S(11209727), 9, 2.1), vclip(S(6754115), 3, 2.1), vclip(S(11284796), .2, 4.5),
        vclip(S(18637270), 8, 2.55), vclip(S(8396982), 11, 5)],
        [hook(box("WHICH DUBAI AREA", 90, INK, WHITE), box("PAYS THE MOST RENT?", 78), 2.6), board("YEARLY RENT RETURN", rows, "Gross yield, apartments, Aug 2026. Source: Property Monitor", 2.6, 18.05), c, message_cta(18.18)],
        [x[3] for x in rows[1:]], [], (0.05, 12.5, 18.18), 112, 33)

def million():
    M2 = 62   # px per metre, every square drawn to the same scale
    st = [(3.3, 6.2, "MONACO", 16, "172 sq ft"), (6.2, 8.7, "HONG KONG", 23, "248 sq ft"), (8.7, 11.9, "NEW YORK + LONDON", 33, "around 355 sq ft"), (14.6, 17.6, "DUBAI", 62, "667 sq ft"), (17.6, 21.0, "DUBAI IN 2020", 183, "1,970 sq ft")]
    def sq(m, gold):
        n = int(math.sqrt(m) * M2); im = Image.new("RGBA", (n, n)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, n - 1, n - 1), fill=(GOLD if gold else (245, 245, 245)) + (228,), outline=INK + (255,), width=8)
        bw, bh = int(1.8 * M2), int(2 * M2); x, y = 20, 20   # double bed 1.8 x 2.0 m for scale
        d.rounded_rectangle((x, y, x + bw, y + bh), 10, fill=(70, 84, 110, 255)); d.rounded_rectangle((x, y + 36, x + bw, y + bh), 10, fill=(120, 140, 175, 255))
        for k in (0, 1): d.rounded_rectangle((x + 8 + k * bw // 2, y + 7, x + bw // 2 - 8 + k * bw // 2, y + 31), 6, fill=(255, 255, 255, 255))
        return im
    L = [(a, b, box(c, 84 if len(c) < 15 else 74, *((INK, GOLD) if "DUBAI" in c else (WHITE, RED))), sq(m, "DUBAI" in c), fit([f"{'~' if m == 33 else ''}{m} m²"], 170, GOLD), fit([s], 76, WHITE)) for a, b, c, m, s in st]
    h1, h2, h3 = box("$1,000,000", 140), box("HOW BIG A HOME", 88, INK, WHITE), box("DOES IT BUY?", 88, INK, WHITE)
    top = box("$1,000,000 BUYS", 60, INK, WHITE); src = fit(["Prime homes. Source: Knight Frank Wealth Report 2026"], 32, WHITE, 1000)
    q = box("AND DUBAI?", 120); g = fit(["Guess now"], 100, WHITE); D = [text_img([str(n)], 380, GOLD) for n in (3, 2, 1)]
    up = fit(["Almost double", "New York and London"], 80, WHITE); dn = fit(["Same money.", "3x less home."], 90, WHITE)
    e1 = fit(["Which city", "would you pick?"], 120, WHITE); e2 = box("COMMENT IT", 100)
    def f(img, t):
        if t < 3.3: show(img, h1, CX, 620, t, -1); show(img, h2, CX, 800, t, -1); show(img, h3, CX, 935, t, -1)
        if 3.3 <= t < 21.0: show(img, src, CX, 1520, t, 3.3)
        for i, (a, b, nm, s, big, ft) in enumerate(L):
            if not a <= t < b: continue
            show(img, top, CX, 240, t, 3.3 if i < 3 else 14.6); show(img, nm, CX, 350, t, a)
            k = ease((t - a) / .45); big_sq = s.width > 700; cy = 850 if big_sq else 700
            p = s.resize((max(2, int(s.width * k)),) * 2, Image.LANCZOS); img.alpha_composite(p, (int(CX - p.width / 2), int(cy - p.height / 2)))
            if big_sq: show(img, big, CX + 60, 880, t, a + 1.6); show(img, ft, CX + 60, 1010, t, a + 1.7); show(img, dn, CX, 1390, t, a + 2.2)
            else:
                show(img, big, CX, 1060, t, a + .4); show(img, ft, CX, 1190, t, a + .5)
                if i == 3: show(img, up, CX, 1360, t, a + .9)
        if 11.9 <= t < 14.6:
            img.alpha_composite(DIM); show(img, q, CX, 520, t, 11.9); show(img, g, CX, 1180, t, 12.0); n = min(2, int((t - 11.9) / .9)); show(img, D[n], CX, 850, t, 11.9 + n * .9)
        if 21.0 <= t < 23.4: show(img, e1, CX, 700, t, 21.0); show(img, e2, CX, 960, t, 21.5)
    vg = "vo_guess.mp3"
    v = lay([(0, vg, 10.76, 13.98), (3.35, vg, 14.2, 16.46), (6.25, vg, 16.52, 18.28), (8.75, vg, 18.3, 20.6), (11.9, vg, 20.62, 21.35), (14.62, vg, 21.56, 22.88), (16.1, vg, 23.0, 24.09),
             (17.55, vg, 24.1, 27.55), (21.05, vg, 27.58, 28.96), (23.5, "vo_cta.mp3", 0, 3.28)])
    make(v, "million", "6_What_1_Million_Buys.mp4", 28.4, "", [
        vclip(S(18647269), 7, 3.3), vclip(S(11957605), 1, 2.9), vclip(S(2865279), 1, 2.5), vclip(S(5834625), 1, 1.6), vclip(S(2880734), 5, 1.6), vclip(S(11284796), .2, 2.7),
        vclip(S(17452857), 2, 3.0), vclip(S(8464868), 9, 3.4), vclip(S(10567969), .5, 2.5), vclip(S(10964524), 3, 6)],
        [f, message_cta(23.58)], [3.4, 6.3, 8.8, 17.7], [11.9, 12.8, 13.7], (0.05, 14.65, 23.58), 116, 44)

if __name__ == "__main__": {"growth": growth, "yields": yields, "million": million}[sys.argv[1]]()
