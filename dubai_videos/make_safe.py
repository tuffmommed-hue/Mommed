"""Safe streets reel. Run: python3 make_safe.py"""
import make_viral3 as V
from make_viral3 import *
E_ = lambda t, a, b: ease(min(1, max(0, (t - a) / (b - a))))

def box(text, size, *a):
    im = V.box(text, size, *a)
    while im.width > 950: size -= 3; im = V.box(text, size, *a)
    return im

def main():
    T = 37.1; L = []
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    src = lambda *l: fit(list(l), 40, WHITE, 940)
    fire = os.path.join(ST, "p_fire_crop.jpg")          # fire only: no people, no flags
    if not os.path.exists(fire): im = Image.open(P(16024872)).convert("RGB"); w, h = im.size; im.crop((int(w * .22), int(h * .58), int(w * .95), h)).save(fire, quality=92)
    put(box("SHOPS SMASHED", 150), 0, 1.5, 480); put(box("STORES ROBBED", 150), 1.5, 2.97, 480); put(box("THOUSANDS ARRESTED", 150), 2.97, 4.67, 480)
    put(fit(["This is what some of", "the world's big cities"], 92, WHITE), 4.67, 7.93, 440); put(box("WENT THROUGH RECENTLY", 100, INK, WHITE), 6.55, 7.93, 640)
    put(box("ONE QUESTION", 140, INK, GOLD), 7.93, 9.72, 480)
    put(box("CAN YOU WALK HOME", 110, INK, WHITE), 9.72, 11.65, 420); put(box("ALONE AT NIGHT?", 130), 10.6, 11.65, 580)
    dim = Image.new("RGBA", (W, H), (6, 8, 14, 85)); L.append(lambda img, t: img.alpha_composite(dim) if 11.65 <= t < 26.6 else None)
    put(box("IN THE UAE", 120, INK, WHITE), 11.65, 18.3, 380)
    pc = [fit([f"{round(96 * i / 30)}%"], 400, GOLD, 960) for i in range(31)]
    L.append(lambda img, t: show(img, pc[int(30 * E_(t, 12.7, 13.6))], CX, 680, t, 12.7) if 12.7 <= t < 18.3 else None)
    put(fit(["feel safe walking", "alone at night"], 92, WHITE), 13.8, 18.3, 980); put(box("NUMBER 1 IN THE WORLD", 100), 15.5, 18.3, 1190); put(fit(["together with Singapore"], 62, WHITE), 17.0, 18.3, 1310)
    put(src("Gallup Global Safety Report 2026.", "Survey of residents, done in 2025."), 13.8, 18.3, 1470)
    put(box("NUMBEO SAFETY INDEX", 100, INK, WHITE), 18.35, 21.97, 420); put(fit(["#1"], 430, GOLD), 20.75, 21.97, 740); put(box("UAE", 150, INK, GOLD), 20.05, 21.97, 1040)
    put(src("Mid-2026, by country.", "Based on website user answers."), 18.9, 21.97, 1470)
    put(box("DUBAI POLICE", 140, INK, WHITE), 21.97, 26.6, 380); put(fit(["answer emergency calls"], 74, WHITE), 22.95, 26.6, 510); put(box("WITHIN 10 SECONDS", 120, INK, GOLD), 24.9, 26.6, 1230)
    put(src("99.8% of calls, April to June 2026."), 23.4, 26.6, 1470)
    put(box("SAFE STREETS", 160, INK, GOLD), 26.6, 29.95, 260); put(fit(["That is what", "every family wants"], 100, WHITE), 27.9, 29.95, 1420)
    put(fit(["Want to invest"], 116, WHITE), 29.95, 32.1, 620); put(box("IN THE UAE?", 160, INK, GOLD), 31.0, 32.1, 800)
    L.append(message_cta(32.1)); v = load(os.path.join(A, "vo_safe.mp3")); V.voice = lambda *_: v
    V.build("safe", "13_Safe_Streets_UAE.mp4", T, None, None, [
        vclip(S(6175379), 1, 1.5, cx=.6), pic(fire, 1.47, cx=.5, z0=1.0, z1=1.1), vclip(S(6581006), 2, 1.7, cx=.75), vclip(S(11387588), 1, 3.26, cx=.6),
        vclip(S(3795117), 1, 1.79, cx=.55), vclip(S(16538871), 2, 1.93), vclip(S(19120397), 1, 3.85, cx=.5), vclip(S(27152549), 2, 2.8, cx=.7), vclip(S(30905167), 1, 3.67),
        pic(P(32624139), 4.63, cx=.42, z0=1.0, z1=1.12), vclip(S(31209845), 2, 1.95), vclip(S(7348159), 2, 1.4), vclip(S(28947949), 1, 2.15), vclip(S(10964524), 1, 5.1)],
        L, [12.8, 20.8, 25.0], [], (0.05, 1.5, 2.97, 7.93, 11.65, 18.35, 21.97, 26.6, 32.1), 100, 83)
if __name__ == "__main__": main()
