"""5 Dubai projects that grew the most since launch. Run: python3 make_projects.py"""
import make_viral3 as V
from make_viral3 import *
E_ = lambda t, a, b: ease(min(1, max(0, (t - a) / (b - a))))

def box(text, size, *a):
    im = V.box(text, size, *a)
    while im.width > 950: size -= 3; im = V.box(text, size, *a)
    return im

def badge(n):
    im = Image.new("RGBA", (190, 190)); d = ImageDraw.Draw(im); d.ellipse((4, 4, 186, 186), fill=GOLD + (255,), outline=(255, 255, 255, 255), width=8)
    d.text((95, 95), n, font=K.F(124), fill=INK, anchor="mm"); return im

# name, place, growth %, start, end, time % is said, time value is said
P5 = [("5", "PENINSULA TWO", "Business Bay, Dubai", 54, 9.13, 16.22, 12.3, 14.2), ("4", "MUDON AL RANIM 4", "Mudon, Dubai", 56, 16.22, 22.3, 18.7, 20.5),
      ("3", "ORANIA", "The Valley, Dubai", 68, 22.3, 28.42, 24.8, 26.6), ("2", "AURA", "Tilal Al Ghaf, Dubai", 127, 28.42, 35.47, 31.15, 33.6),
      ("1", "RUKAN 3", "Dubailand, Dubai", 139, 35.47, 42.1, 37.7, 40.2)]

def main():
    T = 55.6; L = []; BY = 1440; U = 205; M = 2      # bars: floor, pixels for the launch bar, AED millions at launch
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    put(box("AED 2 MILLION", 150), 0, 5.05, 380); put(box("GOLDEN VISA AMOUNT", 90, INK, GOLD), 1.7, 5.05, 550); put(box("IN A DUBAI PROJECT", 90, INK, WHITE), 3.0, 5.05, 690); put(fit(["at launch"], 100, WHITE), 4.05, 5.05, 820)
    put(fit(["Golden Visa rules apply."], 40, WHITE), 1.7, 5.05, 1590)
    put(box("WORTH TODAY?", 160, INK, GOLD), 5.05, 6.6, 480)
    put(box("5 OF THE", 120, INK, WHITE), 6.6, 9.13, 400); put(box("BIGGEST WINNERS", 120), 7.15, 9.13, 560)
    dim = Image.new("RGBA", (W, H), (6, 8, 14, 105)); L.append(lambda img, t: img.alpha_composite(dim) if 9.13 <= t < 42.1 else None)
    fl, fv, fs = K.F(46), K.F(84), K.F(64)
    def bars(n, name, place, g, a, b, tp, tv):
        put(badge(n), a, b, 285); put(box(name, 128, INK, WHITE), a + .25, b, 455); put(fit([place], 64, WHITE), a + .5, b, 580)
        pc = [fit([f"+{round(g * i / 30)}%"], 220, GOLD, 900) for i in range(31)]
        L.append(lambda img, t: show(img, pc[int(30 * E_(t, tp, tp + .9))], CX, 755, t, tp) if tp <= t < b else None)
        def f(img, t):
            if not a + .5 <= t < b: return
            d = ImageDraw.Draw(img); h0 = U * E_(t, a + .5, a + .95); h1 = U * (1 + g / 100 * E_(t, tp, tv + .5)) * E_(t, tp - .2, tp + .2)
            d.rounded_rectangle((150, BY - h0, 490, BY), 18, fill=(225, 228, 235, 255)); d.text((320, BY + 40), "AT LAUNCH", font=fl, fill=(255, 255, 255), anchor="mm")
            if h0 > 150: d.text((320, BY - h0 / 2), f"AED {M}M", font=fs, fill=INK, anchor="mm")
            if h1 > 5:
                d.rounded_rectangle((590, BY - h1, 930, BY), 18, fill=GOLD + (255,)); d.text((760, BY + 40), "NOW", font=fl, fill=(255, 255, 255), anchor="mm")
            if t >= tv: d.text((760, BY - h1 / 2 - 34), "AED", font=fs, fill=INK, anchor="mm"); d.text((760, BY - h1 / 2 + 40), f"{M * (1 + g / 100):.2f}M", font=fv, fill=INK, anchor="mm")
        L.append(f)
    for p in P5: bars(*p)
    put(fit(["Price per sq ft, same number of bedrooms, first sales", "vs Apr to Oct 2026. Before fees. Source: Dubai Land", "Department records, Continental Club study."], 36, WHITE, 960), 9.5, 42.1, 1590)
    put(box("BE CAREFUL", 150), 42.1, 48.65, 420)
    put(fit(["The typical project", "grew only about"], 92, WHITE), 43.15, 46.05, 640); put(fit(["10%"], 380, GOLD), 45.1, 46.05, 950)
    put(fit(["The project you pick"], 92, WHITE), 46.1, 48.65, 640); put(box("IS EVERYTHING", 130, INK, GOLD), 47.4, 48.65, 800)
    put(box("YOUR NEXT", 130, INK, WHITE), 48.65, 49.93, 700); put(box("INVESTMENT?", 140, INK, GOLD), 49.2, 49.93, 880)
    L.append(message_cta(49.93, "for the right off-plan")); v = load(os.path.join(A, "vo_projects.mp3")); V.voice = lambda *_: v
    V.build("projects", "11_5_Dubai_Projects_That_Grew_Most.mp4", T, None, None, [
        vclip(S(34945428), 1, 5.05), vclip(S(28947949), 0, 1.55), vclip(S(18637270), 8, 2.53),
        vclip(S(14918326), 1, 3.6, cx=.45), vclip(S(18637270), 1, 3.49), pic(P(31771223), 3.0, cx=.5, z0=1.1, z1=1.0), vclip(S(10614138), 1, 3.08),
        pic(P(31771226), 3.0, cx=.6, z0=1.0, z1=1.1), vclip(S(11630726), 5, 3.12, cx=.5), vclip(S(28947949), 1.5, 5.2), vclip(S(13023865), 3, 1.85),
        pic(P(31771223), 3.3, cx=.8, z0=1.0, z1=1.12), pic(P(31771221), 3.33, cx=.75, z0=1.12, z1=1.0),
        vclip(S(34945428), 6.5, 4.0), vclip(S(28947949), 3, 2.55), vclip(S(7348159), 2, 1.28), vclip(S(10964524), 1, 6)],
        L, [p[7] for p in P5], [], (0.05, 5.05, 9.13, 16.22, 22.3, 28.42, 35.47, 42.1, 49.93), 112, 61)
if __name__ == "__main__": main()
