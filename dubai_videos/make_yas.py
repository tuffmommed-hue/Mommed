"""Yas Island reel. Run: python3 make_yas.py"""
import make_viral3 as V
from make_viral3 import *
from make_safe import box, E_

def main():
    T = 40.7; L = []; cc = lambda n: os.path.join(A, "cc", n)
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    small = lambda s: fit([s], 34, WHITE, 960)
    put(box("DISNEY IS COMING", 140), 0, 2.17, 420); put(box("TO THIS ISLAND", 130, INK, WHITE), 1.1, 2.17, 590)
    put(fit(["And you can still"], 100, WHITE), 2.17, 4.2, 420); put(box("BUY A HOME HERE", 140, INK, GOLD), 2.9, 4.2, 580)
    put(box("YAS ISLAND", 170, INK, GOLD), 4.2, 6.72, 420); put(box("ABU DHABI", 110, INK, WHITE), 5.8, 6.72, 610)
    put(small("Photo: Floness, CC BY-SA 4.0, cropped"), 0, 2.17, 1500)
    put(fit(["It already has"], 90, WHITE), 6.72, 13.72, 330)
    for i, (n, a, b) in enumerate([("FERRARI WORLD", 7.55, 8.68), ("WARNER BROS. WORLD", 8.68, 9.96), ("SEAWORLD", 9.96, 10.8), ("YAS WATERWORLD", 10.8, 12.0), ("FORMULA 1 TRACK", 12.0, 13.72)]):
        put(box(n, 140, INK, GOLD), a, b, 490); put(fit([f"{i + 1} of 5"], 60, WHITE), a, b, 640)
    put(small("Photo: Floness, CC BY-SA 4.0, cropped"), 6.72, 8.68, 1500); put(small("Photo: Nepenthes, CC BY-SA 2.5, cropped"), 12.0, 13.72, 1500)
    pc = [fit([f"{round(85 * i / 30)}%"], 400, GOLD, 960) for i in range(31)]
    put(box("SUMMER 2025", 110, INK, WHITE), 13.72, 18.28, 330); put(box("OF HOTEL ROOMS FULL", 120), 15.35, 18.28, 1330)
    L.append(lambda img, t: show(img, pc[int(30 * E_(t, 16.2, 17.2))], CX, 1130, t, 16.2) if 16.2 <= t < 18.28 else None)
    put(small("Yas Island hotels, average. Source: Miral"), 15.35, 18.28, 1500)
    put(fit(["Now think like an"], 100, WHITE), 18.28, 19.88, 420); put(box("INVESTOR", 170, INK, GOLD), 18.85, 19.88, 590)
    put(box("THESE VISITORS", 125, INK, WHITE), 19.88, 22.08, 380); put(fit(["need a place to stay"], 100, WHITE), 20.75, 22.08, 540)
    put(box("HOLIDAY HOME LICENCE", 100, INK, WHITE), 22.08, 23.5, 420)
    put(box("RENT YOUR HOME", 135, INK, GOLD), 23.5, 25.8, 380); put(fit(["to them by the night"], 100, WHITE), 24.45, 25.8, 540)
    put(small("Licence needed: DCT Abu Dhabi. Check the building rules too."), 22.08, 25.8, 1500)
    put(box("SHORT-TERM", 150), 25.8, 28.6, 380); put(box("RENTAL INCOME", 140, INK, GOLD), 27.0, 28.6, 560)
    put(small("Income is not guaranteed. Costs and seasons apply."), 25.8, 28.6, 1500)
    put(box("DISNEYLAND", 150), 28.6, 31.0, 400); put(fit(["is not even open yet"], 100, WHITE), 29.3, 31.0, 570)
    put(small("Announced May 2025. No opening date yet."), 28.6, 31.0, 1500)
    put(fit(["Want to invest in"], 100, WHITE), 31.0, 32.68, 420); put(box("YAS ISLAND?", 160, INK, GOLD), 31.7, 32.68, 590)
    put(fit(["We have"], 100, WHITE), 32.68, 35.64, 340)
    for n, a, y in (("VILLAS", 33.0, 500), ("TOWNHOUSES", 33.72, 680), ("APARTMENTS", 34.6, 860)): put(box(n, 135, INK, GOLD), a, 35.64, y)
    L.append(message_cta(35.64)); v = load(os.path.join(A, "vo_yas.mp3")); V.voice = lambda *_: v
    f = cc("ferrari_world_floness.jpg"); h = P(30070539); room = S(7533207)
    plan = [(0, lambda d: pic(f, d, cx=.47, z0=1.0, z1=1.15)), (2.17, lambda d: vclip(S(7646757), 0, d, cx=.55)), (4.2, lambda d: pic(h, d, cx=.35, z0=1.0, z1=1.12)),
        (6.72, lambda d: pic(f, d, cx=.47, z0=1.25, z1=1.5)), (8.68, lambda d: pic(P(38345453), d, cx=.5, z0=1.0, z1=1.12)), (9.96, lambda d: vclip(S(2386935), 1, d, cx=.72)),
        (10.8, lambda d: vclip(S(32950328), 2, d)), (12.0, lambda d: pic(cc("yas_track.jpg"), d, cx=.2, z0=1.0, z1=1.12)), (13.72, lambda d: pic(h, d, cx=.6, z0=1.12, z1=1.0)),
        (18.28, lambda d: pic(P(28448972), d, cx=.5, z0=1.0, z1=1.1)), (19.88, lambda d: vclip(S(7429363), 1, d, cx=.6)), (22.08, lambda d: vclip(room, 1, d, cx=.8)),
        (25.8, lambda d: vclip(room, 6, d, cx=.8)), (28.6, lambda d: pic(f, d, cx=.47, z0=1.2, z1=1.0)), (31.0, lambda d: pic(h, d, cx=.35, z0=1.12, z1=1.0)),
        (32.68, lambda d: pic(P(28448972), d, cx=.5, z0=1.12, z1=1.0)), (35.64, lambda d: vclip(S(10964524), 1, d))]
    ends = [p[0] for p in plan[1:]] + [T]
    V.build("yas", "14_Yas_Island_Invest.mp4", T, None, None, [g(e - a) for (a, g), e in zip(plan, ends)], L, [16.25, 27.0, 33.0, 33.72, 34.6], [],
            (0.05, 2.17, 7.55, 8.68, 9.96, 10.8, 12.0, 18.28, 28.6, 35.64), 114, 91)

if __name__ == "__main__": main()
