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
P5 = [("5", "ELORA", "The Valley, Dubai", 54, 7.5, 13.62, 10.05, 11.85), ("4", "MUDON AL RANIM 4", "Mudon, Dubai", 56, 13.62, 19.9, 16.25, 17.95),
      ("3", "ORANIA", "The Valley, Dubai", 68, 19.9, 25.95, 22.3, 24.1), ("2", "AURA", "Tilal Al Ghaf, Dubai", 127, 25.95, 33.0, 28.75, 31.1),
      ("1", "RUKAN 3", "Dubailand, Dubai", 139, 33.0, 39.38, 35.2, 37.5)]

def main():
    T = 52.6; L = []; BY = 1440; U = 205             # bars: floor, pixels per AED 1M
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    put(box("AED 1 MILLION", 150), 0, 3.45, 380); put(box("IN A DUBAI PROJECT", 90, INK, WHITE), 0, 3.45, 550); put(fit(["at launch"], 100, WHITE), 2.45, 3.45, 690)
    put(box("WORTH TODAY?", 160, INK, GOLD), 3.45, 4.92, 480)
    put(box("5 OF THE", 120, INK, WHITE), 4.92, 7.5, 400); put(box("BIGGEST WINNERS", 120), 5.5, 7.5, 560)
    dim = Image.new("RGBA", (W, H), (6, 8, 14, 105)); L.append(lambda img, t: img.alpha_composite(dim) if 7.5 <= t < 39.38 else None)
    fl, fv, fs = K.F(46), K.F(84), K.F(64)
    def bars(n, name, place, g, a, b, tp, tv):
        put(badge(n), a, b, 285); put(box(name, 128, INK, WHITE), a + .25, b, 455); put(fit([place], 64, WHITE), a + .5, b, 580)
        pc = [fit([f"+{round(g * i / 30)}%"], 220, GOLD, 900) for i in range(31)]
        L.append(lambda img, t: show(img, pc[int(30 * E_(t, tp, tp + .9))], CX, 755, t, tp) if tp <= t < b else None)
        def f(img, t):
            if not a + .5 <= t < b: return
            d = ImageDraw.Draw(img); h0 = U * E_(t, a + .5, a + .95); h1 = U * (1 + g / 100 * E_(t, tp, tv + .5)) * E_(t, tp - .2, tp + .2)
            d.rounded_rectangle((150, BY - h0, 490, BY), 18, fill=(225, 228, 235, 255)); d.text((320, BY + 40), "AT LAUNCH", font=fl, fill=(255, 255, 255), anchor="mm")
            if h0 > 150: d.text((320, BY - h0 / 2), "AED 1M", font=fs, fill=INK, anchor="mm")
            if h1 > 5:
                d.rounded_rectangle((590, BY - h1, 930, BY), 18, fill=GOLD + (255,)); d.text((760, BY + 40), "NOW", font=fl, fill=(255, 255, 255), anchor="mm")
            if t >= tv: d.text((760, BY - h1 / 2 - 34), "AED", font=fs, fill=INK, anchor="mm"); d.text((760, BY - h1 / 2 + 40), f"{1 + g / 100:.2f}M", font=fv, fill=INK, anchor="mm")
        L.append(f)
    for p in P5: bars(*p)
    put(fit(["Price per sq ft, same number of bedrooms, first sales", "vs Apr to Oct 2026. Before fees. Source: Dubai Land", "Department records, Continental Club study."], 36, WHITE, 960), 7.9, 39.38, 1590)
    put(box("BE CAREFUL", 150), 39.38, 45.9, 420)
    put(fit(["The typical project", "grew only about"], 92, WHITE), 40.5, 43.35, 640); put(fit(["10%"], 380, GOLD), 42.45, 43.35, 950)
    put(fit(["The project you pick"], 92, WHITE), 43.4, 45.9, 640); put(box("IS EVERYTHING", 130, INK, GOLD), 44.8, 45.9, 800)
    put(box("YOUR NEXT", 130, INK, WHITE), 45.92, 47.25, 700); put(box("INVESTMENT?", 140, INK, GOLD), 46.25, 47.25, 880)
    L.append(message_cta(47.25, "for the right off-plan")); v = load(os.path.join(A, "vo_projects.mp3")); V.voice = lambda *_: v
    V.build("projects", "11_5_Dubai_Projects_That_Grew_Most.mp4", T, None, None, [
        vclip(S(34945428), 3, 3.45), vclip(S(28947949), 0, 1.47), vclip(S(14918326), 1, 2.58, cx=.45),
        pic(P(31771221), 3.1, cx=.35, z0=1.0, z1=1.1), vclip(S(11630726), 1, 3.02, cx=.45), pic(P(31771223), 3.1, cx=.5, z0=1.1, z1=1.0), vclip(S(10614138), 1, 3.18),
        pic(P(31771226), 3.0, cx=.6, z0=1.0, z1=1.1), vclip(S(11630726), 5, 3.05, cx=.5), vclip(S(28947949), 1.5, 5.2), vclip(S(13023865), 3, 1.85),
        pic(P(31771223), 3.2, cx=.8, z0=1.0, z1=1.12), pic(P(31771221), 3.18, cx=.75, z0=1.12, z1=1.0),
        vclip(S(34945428), 9, 4.0), vclip(S(28947949), 3, 2.52), vclip(S(7348159), 2, 1.35), vclip(S(10964524), 1, 5.6)],
        L, [p[7] for p in P5], [], (0.05, 3.5, 7.5, 13.62, 19.9, 25.95, 33.0, 39.38, 47.25), 112, 61)
if __name__ == "__main__": main()
