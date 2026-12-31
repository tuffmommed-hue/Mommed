"""What AED 10 million gets you in Dubai. Run: python3 make_tenmil.py
Price in the first second, homes get bigger, then "if you have it / if you don't" ending."""
import glob
import make_viral3 as V
from make_viral3 import *
from make_safe import box

HOMES = [("PALM JUMEIRAH", "2 BED", "APARTMENT", 3.5, 4.55), ("DOWNTOWN", "4 BED", "APARTMENT", 5.98, 7.0), ("DUBAI HILLS", "4 BED", "VILLA", 8.45, 9.65), ("AL FURJAN", "5 BED", "VILLA", 11.0, 12.22), ("SHAHRUKHZ BY DANUBE", "6", "STUDIOS", 13.6, 14.22)]

def recap(i, place, big, kind):
    im = Image.new("RGBA", (960, 150)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, 957, 147), 34, fill=(14, 18, 28, 235), outline=GOLD + (255,), width=4)
    d.text((62, 75), str(i), font=K.F(80), fill=GOLD, anchor="mm"); d.text((125, 45), f"{big} {kind}", font=K.F(58), fill=WHITE, anchor="lm"); d.text((125, 108), place, font=K.F(38), fill=GOLD, anchor="lm")
    return im

def main():
    T = 27.4; L = []
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    put(box("AED 10 MILLION", 150), 0, 3.5, 330); put(fit(["in Dubai"], 110, WHITE), 0, 3.5, 490); put(box("WHAT DO YOU GET?", 115, INK, GOLD), 2.5, 3.5, 650)
    ends = [h[3] for h in HOMES[1:]] + [16.95]
    for (p, n, k, a, b), e in zip(HOMES, ends):
        put(box("AED 10 MILLION", 62), a, e, 235); put(box(p, 125, INK, WHITE), a, e, 370)
        put(fit([n], 330 if n == "6" else 270, GOLD), b, e, 620); put(box(k, 125, INK, GOLD), b + .12, e, 850)
    put(fit(["from AED 1.65 million each"], 62, WHITE), 14.6, 16.95, 980)
    L.append(lambda img, t: img.alpha_composite(K.END_BG) if 16.95 <= t < 19.95 else None)
    put(box("SAME AED 10 MILLION", 105), 16.95, 19.95, 270)
    for i, h in enumerate(HOMES): put(recap(i + 1, *h[:3]), 17.0 + i * .13, 19.95, 440 + i * 172)
    put(box("WHICH ONE?", 130, INK, GOLD), 18.55, 19.95, 1350)
    L.append(lambda img, t: img.alpha_composite(K.END_BG) if t >= 19.95 else None)
    put(fit(["If you have it"], 90, WHITE), 19.95, T, 330); put(box("MESSAGE", 90, INK, WHITE), 20.9, T, 460); put(box("BHP PROPERTIES", 125, INK, GOLD), 21.3, T, 620); put(fit([K.PHONE], 90, WHITE), 21.8, T, 780)
    put(fit(["If you don't"], 90, WHITE), 22.68, T, 1000); put(box("SEND THIS TO", 115), 23.62, T, 1130); put(box("A RICH FRIEND", 135), 24.15, T, 1300)
    put(fit(["Example prices, 2026. Homes shown are examples."], 32, WHITE, 960), 3.5, 19.95, 1520)
    v = load(os.path.join(A, "vo_tenmil.mp3")); V.voice = lambda *_: v; g0 = V.grad; V.grad = lambda img, top, h, a: g0(img, top, h, a) if top else None
    palm = glob.glob(os.path.join(ST, "*243345.mp4"))[0]
    V.build("tenmil", "19_What_AED_10_Million_Gets_You.mp4", T, None, None, [vclip(S(27607591), 0, 3.5), vclip(palm, 1, 2.48), vclip(S(18455890), 2, 2.47), vclip(S(11630726), 1, 2.55), pic(P(34378030), 2.6, z1=1.12), vclip(S(7533207), 1, 3.35), vclip(S(10964524), 1, 11)],
            L, [h[4] for h in HOMES], [17.0 + i * .13 for i in range(5)], (.05, 3.5, 5.98, 8.45, 11.0, 13.6, 16.95, 23.65), 112, 77)

if __name__ == "__main__": main()
