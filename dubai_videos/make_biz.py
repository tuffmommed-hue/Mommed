"""Growing businesses in the UAE, top 5 countdown. Run: python3 make_biz.py
Figures: UAE growth by sector, first half of 2026 (FCSC via Khaleej Times). See CAPTIONS_biz.md.
The read is assets/vo_biz.mp3 and C holds its word times."""
import make_viral3 as V
from make_viral3 import *
from make_safe import box

# hook lines, five ranks (start, name, number), people line, home line, ending, comment question, length
C = dict(h2=2.35, guess=4.05, r=[(5.35, 6.3, 7.65), (8.7, 9.75, 10.55), (11.65, 12.5, 13.4), (14.45, 15.25, 16.0), (17.05, 20.2, 21.3)], people=23.35, home=25.2, end=26.85, ask=30.05, T=32.0)
ROWS = [("5", "REAL ESTATE", 2.3, "Agencies, holiday homes, management"), ("4", "CONSTRUCTION", 5.1, "Contracting, fit-out, maintenance"),
        ("3", "HEALTHCARE", 6.0, "Clinics, home care, wellness"), ("2", "TECH", 7.3, "Apps, AI, software"), ("1", "FINANCE", 14.8, "Fintech, insurance, advisory")]

def main():
    T, L = C["T"], []; r = C["r"]; ends = [x[0] for x in r[1:]] + [C["people"]]
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    put(box("START A BUSINESS", 130, INK, WHITE), 0, r[0][0], 560); put(box("IN THE UAE?", 150), 0, r[0][0], 735)
    put(box("5 THAT ARE GROWING", 105, INK, GOLD), C["h2"], r[0][0], 930)
    put(box("GUESS NUMBER 1", 90, INK, WHITE), C["guess"], r[0][0], 1080)
    for (n, name, pc, eg), (a, at, hit), e in zip(ROWS, r, ends):
        top = n == "1"
        put(box(f"NUMBER {n}", 150 if top else 110), a, e, 330)
        if top:
            put(box("NOT OIL", 130, INK, WHITE), a + 1.1, at, 640); put(box("NOT TOURISM", 130, INK, WHITE), a + 2.05, at, 820)
        put(box(name, 165 if top else 150, INK, GOLD if top else WHITE), at, e, 530)
        put(box(eg, 50, WHITE, (14, 18, 28)), hit + .35, e, 1270)
        def num(img, t, hit=hit, e=e, pc=pc, top=top):
            if hit <= t < e:
                k = ease(min(1, (t - hit) / .7)); show(img, fit([f"+{pc * k:.1f}%"], 300 if top else 250, GOLD), CX, 800, t, hit)
                d = ImageDraw.Draw(img); d.rounded_rectangle((110, 990, 970, 1060), 35, fill=(14, 18, 28, 215))   # bar: full width is 15%
                d.rounded_rectangle((110, 990, 110 + max(70, 860 * pc / 15 * k), 1060), 35, fill=GOLD + (255,))
        L.append(num)
        put(text_img(["GROWTH, FIRST HALF OF 2026"], 46), hit, e, 1130)
    src = text_img(["Source: FCSC, UAE sector growth, via Khaleej Times"], 30, WHITE, b"SemiBold"); put(src, r[0][0], C["people"], 1400)
    p = C["people"]; put(box("NEW BUSINESS", 130, INK, WHITE), p, C["end"], 560); put(box("BRINGS NEW PEOPLE", 105, INK, WHITE), p + .35, C["end"], 720)
    put(box("THEY ALL NEED A HOME", 95, INK, GOLD), C["home"], C["end"], 900)
    e = C["end"]; L.append(message_cta(e, sub=1.4)); put(box("WHICH ONE WOULD YOU START?", 78), C["ask"], T, 1440)
    v = load(os.path.join(A, "vo_biz.mp3"))
    V.voice = lambda *_: v
    plan = [(0, lambda d: vclip(S(27607591), 1, d, cx=.5)), (C["h2"], lambda d: vclip(S(8034687), 1, d)),
            (r[0][0], lambda d: vclip(S(28947949), 1, d)), (r[1][0], lambda d: vclip(S(34945428), 1, d)), (r[2][0], lambda d: vclip(S(5453575), 2.2, d)),
            (r[3][0], lambda d: vclip(S(36628017), 2, d)), (r[4][0], lambda d: vclip(S(35027116), 2, d)), (r[4][1], lambda d: vclip(S(6799742), 1, d)),
            (p, lambda d: vclip(S(7348159), 2, d)), (e, lambda d: vclip(S(10964524), 0, d + .05))]
    at = [x[0] for x in plan] + [T]; shots = [f(at[i + 1] - at[i]) for i, (_, f) in enumerate(plan)]
    V.build("biz", "21_Growing_Businesses_in_the_UAE.mp4", T, None, None, shots, L, [x[2] for x in r], [], [.05] + [x[0] for x in r] + [r[4][1], e], 118, 91)

if __name__ == "__main__": main()
