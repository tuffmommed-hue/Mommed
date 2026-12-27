"""Top 7 UAE attractions + travel voucher reel. Run: python3 make_seven.py"""
import make_viral3 as V
from make_viral3 import *
E_ = lambda t, a, b: ease(min(1, max(0, (t - a) / (b - a))))

def box(text, size, *a):
    im = V.box(text, size, *a)
    while im.width > 950: size -= 3; im = V.box(text, size, *a)
    return im

def badge(n):
    im = Image.new("RGBA", (230, 230)); d = ImageDraw.Draw(im); d.ellipse((4, 4, 226, 226), fill=GOLD + (255,), outline=WHITE + (255,) if len(WHITE) == 3 else WHITE, width=8)
    d.text((115, 115), n, font=K.F(150), fill=INK, anchor="mm"); return im

def voucher():
    w, h = 980, 520; im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); m = lambda *a, **k: d.text(*a, anchor="mm", **k)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 44, fill=(252, 247, 235, 255)); d.rounded_rectangle((16, 16, w - 17, h - 17), 34, outline=GOLD + (255,), width=5)
    d.rounded_rectangle((16, 16, w - 17, 116), 34, fill=INK + (255,)); d.rectangle((16, 80, w - 17, 116), fill=INK + (255,)); m((w / 2, 66), "TRAVEL VOUCHER", font=K.F(62), fill=GOLD)
    m((w / 2, 232), "AED 10,000", font=K.F(142), fill=RED); m((w / 2, 338), "FOR 7 UAE ATTRACTIONS", font=K.F(48), fill=INK)
    for x in range(60, w - 50, 26): d.line((x, 390, x + 13, 390), fill=(170, 150, 110, 255), width=4)
    m((w / 2, 446), "BHP PROPERTIES", font=K.F(46), fill=INK)
    for y in (390,):
        for x in (0, w): d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=(0, 0, 0, 0))
    return im

def main():
    T = 41.3; L = []
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    put(box("7 PLACES", 170), 0, 3.1, 330); put(box("YOU MUST SEE IN THE UAE", 90, INK, WHITE), 0, 3.1, 510)
    put(box("STAY TO THE END", 110, INK, WHITE), 3.1, 7.65, 330); put(fit(["It is worth"], 96, WHITE), 4.4, 7.65, 480); put(box("AED 10,000", 150, INK, GOLD), 5.55, 7.65, 640)
    P7 = [("7", "DESERT SAFARI", "at sunset", 7.65, 10.95), ("6", "DUBAI FRAME", "Old Dubai on one side,|new Dubai on the other", 10.95, 16.05), ("5", "LOUVRE", "Abu Dhabi", 16.05, 18.3), ("4", "PALM JUMEIRAH", "Dubai", 18.3, 20.15),
          ("3", "FERRARI WORLD", "Yas Island, Abu Dhabi", 20.15, 23.02), ("2", "GRAND MOSQUE", "Sheikh Zayed, Abu Dhabi", 23.02, 25.35), ("1", "BURJ KHALIFA", "The tallest building in the world", 25.35, 30.0)]
    for n, name, sub, a, b in P7:
        y = 270 if n in "34" else 1110                 # keep the landmark itself uncovered
        put(badge(n), a, b, y); put(box(name, 124, INK, WHITE), a + .3, b, y + 210); put(fit(sub.split("|"), 72, WHITE, 960), a + .6, b, y + (385 if "|" in sub else 350))
    def bar(img, t):                                   # 7-step progress bar
        if not 7.65 <= t < 30.0: return
        d = ImageDraw.Draw(img); w = 128
        for i, p in enumerate(P7):
            x = 62 + i * (w + 10); d.rounded_rectangle((x, 122, x + w, 134), 6, fill=(255, 255, 255, 110)); k = min(1, max(0, (t - p[3]) / (p[4] - p[3])))
            if k > .1: d.rounded_rectangle((x, 122, x + w * k, 134), 6, fill=GOLD + (255,))
    L.append(bar); put(fit(["Photo: Floness, CC BY-SA 4.0, cropped"], 34, WHITE, 960), 20.15, 23.02, 1500)
    dim = Image.new("RGBA", (W, H), (6, 8, 14, 130)); L.append(lambda img, t: img.alpha_composite(dim) if 31.25 <= t < 35.25 else None)
    put(box("WANT TO SEE", 130, INK, WHITE), 30.0, 31.25, 640); put(box("ALL 7?", 170), 30.35, 31.25, 830)
    put(box("BUY YOUR PROPERTY", 100, INK, WHITE), 31.25, 35.25, 380); put(box("WITH US", 120, INK, GOLD), 31.9, 35.25, 530)
    TK = voucher()
    def tick(img, t):
        if not 32.75 <= t < 35.25: return
        k = E_(t, 32.75, 33.25); z = 1.35 - .35 * k; l = TK.resize((int(980 * z), int(520 * z)), Image.LANCZOS).rotate(-3 + 9 * (1 - k), expand=True, resample=Image.BICUBIC)
        l.putalpha(l.getchannel("A").point(lambda v: int(v * min(1, k * 1.6)))); x, y = int(CX - l.width / 2), int(960 - l.height / 2)
        c = (max(0, -x), 0, min(l.width, W - x), l.height); img.alpha_composite(l.crop(c), (max(0, x), y))
    L.append(tick); put(fit(["Terms apply. Ask us for details."], 48, WHITE), 33.2, 35.25, 1300)
    put(fit(["Looking to invest"], 110, WHITE), 35.25, 36.75, 680); put(box("IN DUBAI?", 150, INK, GOLD), 35.6, 36.75, 860)
    L.append(message_cta(36.78)); v = load(os.path.join(A, "vo_seven.mp3")); V.voice = lambda *_: v
    V.build("seven", "10_Top_7_UAE_Attractions.mp4", T, None, None, [
        vclip(S(17452857), 1, 1.1), vclip(S(5087985), 2, 1.0, cx=.55), pic(P(35039929), 1.0, cx=.5, z0=1.0, z1=1.08), vclip(S(18455890), 1, 4.55),
        vclip(S(18985341), 3.2, 3.3, cx=.57), vclip(S(17864278), 1, 2.4), vclip(S(10569097), 2, 2.7, cx=.42),
        pic(P(21856196), 1.2, cx=.5, z0=1.0, z1=1.08), pic(P(15127415), 1.05, cx=.5, z0=1.1, z1=1.0), vclip(S(29794534), 1, 1.85), pic(os.path.join(A, "cc", "ferrari_world_floness.jpg"), 2.87, cx=.47, z0=1.0, z1=1.18),
        vclip(S(29720315), 5, 2.33), vclip(S(17452857), 2.5, 2.5), vclip(S(18647269), 1, 2.15), vclip(S(35548964), 5, 1.25), vclip(S(18455890), 6, 4.0), vclip(S(14918326), 1, 1.5, cx=.45), vclip(S(10964524), 1, 4.7)],
        L, [5.6, 33.2], [], (0.05, 7.7, 11.0, 16.1, 18.35, 20.2, 23.07, 25.4, 33.0, 36.78), 112, 57)
if __name__ == "__main__": main()
