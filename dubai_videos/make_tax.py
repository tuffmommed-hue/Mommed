"""Tax comparison reel. Run: python3 make_tax.py"""
import make_viral3 as V
from make_viral3 import *
from make_safe import box, E_

def main():
    T = 45.3; L = []
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    small = lambda s: fit([s], 36, WHITE, 960)
    put(fit(["How much"], 110, WHITE), 0, 3.15, 360); put(box("TAX DO YOU PAY", 145), 0, 3.15, 520); put(fit(["every time you buy?"], 100, WHITE), 1.45, 3.15, 690)
    def card(name, n, a, b, at, sub, gold=False):
        big = [fit([f"{round(n * i / 20)}%"], 420, GOLD if gold else WHITE, 960) for i in range(21)]
        put(box(name, 130, INK, WHITE), a, b, 380); put(box(sub, 90, *((INK, GOLD) if gold else ())), at, b, 980)
        L.append(lambda img, t: show(img, big[int(20 * E_(t, at, at + .5))], CX, 700, t, at) if at <= t < b else None)
    card("HUNGARY", 27, 3.15, 5.4, 4.05, "VAT"); card("FRANCE + UK", 20, 5.4, 7.88, 6.85, "VAT"); card("GERMANY", 19, 7.88, 9.72, 8.77, "VAT")
    card("INDIA", 18, 9.72, 12.6, 11.4, "MAIN GST RATE"); card("PARTS OF USA", 10, 12.6, 15.2, 13.95, "SALES TAX"); card("DUBAI", 5, 15.2, 19.8, 16.4, "VAT", True)
    put(box("ONE OF THE LOWEST IN THE WORLD", 90, INK, WHITE), 17.85, 19.8, 1140); put(small("Standard rates, 2026. Some goods have lower rates."), 3.15, 19.8, 1500)
    put(fit(["Now look at"], 100, WHITE), 19.8, 21.2, 420); put(box("PROPERTY", 170, INK, GOLD), 20.2, 21.2, 590)
    dim = Image.new("RGBA", (W, H), (6, 8, 14, 110)); L.append(lambda img, t: img.alpha_composite(dim) if 21.2 <= t < 37.0 else None)
    put(box("TAX ON RENTAL INCOME", 105, INK, WHITE), 21.2, 30.52, 330); put(fit(["can reach"], 80, WHITE), 22.45, 28.6, 460)
    for n, p, a, y in (("UK", "45%", 23.05, 640), ("USA", "37%", 25.13, 820), ("INDIA", "30%", 27.0, 1000)):
        put(fit([n], 120, WHITE, 420), a, 30.52, y, 300); put(fit([p], 170, WHITE, 420), a, 30.52, y, 760)
    put(box("DUBAI", 130, INK, GOLD), 28.6, 30.52, 1210, 300); put(fit(["0%"], 230, GOLD), 29.65, 30.52, 1210, 760)
    put(small("Top income tax rates (US: federal). Yours may be lower."), 23.05, 30.52, 1500)
    put(box("IN DUBAI YOU PAY", 115, INK, WHITE), 30.52, 37.0, 330)
    for n, a, y in (("tax on rental income", 30.52, 560), ("yearly property tax", 32.68, 830), ("tax on profit when you sell", 34.68, 1100)):
        put(fit(["0%"], 200, GOLD), a, 37.0, y); put(fit([n], 74, WHITE), a, 37.0, y + 125)
    put(fit(["For individuals. A one-time 4% transfer", "fee applies when you buy."], 40, WHITE, 960), 30.52, 37.0, 1480)
    put(fit(["You keep more"], 120, WHITE), 37.0, 38.95, 440); put(box("OF WHAT YOU EARN", 130, INK, GOLD), 37.9, 38.95, 610)
    put(fit(["For your next"], 110, WHITE), 38.95, 40.2, 440); put(box("INVESTMENT", 160, INK, GOLD), 39.45, 40.2, 610)
    b0 = V.box; V.box = lambda s, *a: b0("CONTACT" if s == "MESSAGE" else s, *a)  # the voice says "contact"
    L.append(message_cta(40.2, "for your next investment")); V.box = b0
    v = load(os.path.join(A, "vo_tax.mp3")); V.voice = lambda *_: v
    plan = [(0, lambda d: vclip(S(6540557), 1, d, cx=.6)), (3.15, lambda d: vclip(S(34783228), 2, d)), (5.4, lambda d: vclip(S(32801413), 2, d)), (6.12, lambda d: vclip(S(2880734), 2, d, cx=.6)),
        (7.88, lambda d: vclip(S(29955338), 2, d, cx=.45)), (9.72, lambda d: vclip(S(30400506), 1, d, cx=.75)), (12.6, lambda d: vclip(S(37493554), 2, d, cx=.6)), (15.2, lambda d: vclip(S(18637270), 1, d)),
        (19.8, lambda d: vclip(S(28947949), 1, d)), (21.2, lambda d: vclip(S(2880734), 20, d, cx=.6)), (25.08, lambda d: vclip(S(5796436), 5, d, cx=.6)), (27.0, lambda d: vclip(S(5438278), 1, d, cx=.6)),
        (28.6, lambda d: vclip(S(27607591), 1, d)), (30.52, lambda d: vclip(S(31257782), 1, d)), (37.0, lambda d: vclip(S(7646757), 0, d, cx=.55)), (38.95, lambda d: vclip(S(30905167), 1, d)),
        (40.2, lambda d: vclip(S(10964524), 1, d))]
    ends = [p[0] for p in plan[1:]] + [T]
    V.build("tax", "15_Tax_Dubai_vs_World.mp4", T, None, None, [g(e - a) for (a, g), e in zip(plan, ends)], L, [16.4, 29.65, 30.52, 32.68, 34.68], [],
            (0.05, 3.15, 5.4, 7.88, 9.72, 12.6, 15.2, 19.8, 23.05, 25.13, 27.0, 37.0, 40.2), 104, 97)

if __name__ == "__main__": main()
