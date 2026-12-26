"""Wynn Al Marjan Island and UAE property reel. Run: python3 make_wynn.py"""
import make_viral3 as V
from make_viral3 import *
from PIL import ImageFilter
ST2 = os.path.join(A, "stock")
E_ = lambda t, a, b: ease(min(1, max(0, (t - a) / (b - a))))

def box(text, size, *a):
    im = V.box(text, size, *a)
    while im.width > 950: size -= 3; im = V.box(text, size, *a)
    return im

def backdrop():
    """Dusk sky and sea, drawn."""
    y = np.linspace(0, 1, 1920)[:, None]; k = [0, .35, .6, .74, .745, 1]
    c = np.array([[14, 18, 48], [52, 40, 92], [206, 112, 96], [250, 182, 112], [70, 62, 96], [10, 16, 38]], float)
    a = np.stack([np.interp(y[:, 0], k, c[:, i]) for i in range(3)], 1)[:, None].repeat(1080, 1); r = np.random.default_rng(4)
    for _ in range(900):
        yy = int(r.uniform(1432, 1919)); w = int(r.uniform(20, 120) * (yy - 1380) / 300); x = int(r.normal(540, 190)); a[yy:yy + 2, max(0, x - w):max(0, x + w)] += np.array([60, 40, 22]) * r.uniform(.2, .9)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(ST2, "p_dusk.jpg"), quality=95)

def tower(h=900, floors=70):
    """Generic curved tower, not the real design."""
    q = 2; H_ = h * q; im = Image.new("RGBA", (700 * q, H_)); d = ImageDraw.Draw(im); r = np.random.default_rng(8); fh = H_ / floors
    for i in range(floors):
        u = i / (floors - 1); w = 300 * math.sqrt(max(.02, 1 - (max(0, u - .55) / .47) ** 2)) * q; x = (335 + 34 * math.sin(u * math.pi)) * q - w / 2; y = H_ - (i + 1) * fh
        for j in range(26):
            s = j / 25; b = .55 + .6 * math.sin(s * math.pi * .9 + .3); col = tuple(int(min(255, v * b)) for v in (150, 98, 58))
            if r.random() < .3: col = (255, 220, 150)
            d.rectangle((x + s * w, y, x + (j + 1) / 25 * w, y + fh * .72), fill=col + (255,))
        d.rectangle((x, y + fh * .72, x + w * 1.04, y + fh), fill=(58, 36, 30, 255))
    d.rectangle((40 * q, H_ - 46 * q, 660 * q, H_), fill=(70, 46, 40, 255))
    for x in range(52, 650, 18): d.rectangle((x * q, H_ - 34 * q, (x + 9) * q, H_ - 14 * q), fill=(255, 214, 140, 255))
    return im.resize((700, h), Image.LANCZOS)

def main():
    backdrop(); T = 44.2; L = []
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    src = lambda *s: fit(list(s), 40, WHITE, 960)
    dim = Image.new("RGBA", (W, H), (6, 8, 14, 105)); L.append(lambda img, t: img.alpha_composite(dim) if 16.5 <= t < 39.75 else None)
    TW = tower()
    def tw(img, t):
        if not (9.6 <= t < 16.5): return
        n = int(900 * E_(t, 9.6, 13.8))
        if n > 4: img.alpha_composite(TW.crop((0, 900 - n, 700, 900)), (190, 1425 - n))
    L.append(tw)
    put(box("THE UAE'S FIRST", 100, INK, WHITE), 0, 3.45, 300); put(box("CASINO RESORT", 112), 0, 3.45, 460)
    put(box("HOME PRICES", 120, INK, WHITE), 3.45, 6.05, 300); put(box("ARE ALREADY MOVING", 100, INK, GOLD), 3.7, 6.05, 460)
    put(box("WYNN", 150, INK, GOLD), 6.05, 9.6, 300); put(fit(["Al Marjan Island"], 104, WHITE), 7.0, 9.6, 470); put(fit(["Ras Al Khaimah, UAE"], 72, WHITE), 8.3, 9.6, 580)
    put(box("$5.7 BILLION", 140, INK, GOLD), 9.6, 12.0, 300)
    put(box("1,530 ROOMS", 130, INK, WHITE), 12.0, 14.25, 300)
    put(fit(["OPENS"], 90, WHITE), 14.25, 16.5, 240); put(box("SEPTEMBER 2027", 110), 14.25, 16.5, 370)
    put(src("Drawing only, not the real design.", "Opening date set by Wynn. It can change."), 9.7, 16.5, 1520)
    def count(txt, n, a, b, a1, y=720, size=300, col=GOLD):
        im = [fit([txt.format(int(round(n * i / 30)))], size, col, 980) for i in range(31)]
        L.append(lambda img, t: show(img, im[int(30 * E_(t, a1, a1 + 1.0))], CX, y, t, a) if a <= t < b else None)
    put(box("APARTMENT PRICES", 88, INK, WHITE), 16.5, 21.2, 420); put(fit(["Al Marjan Island, in 1 year"], 72, WHITE), 16.9, 21.2, 540); count("+{}%", 23, 19.1, 21.2, 19.1)
    put(src("CBRE, first half of 2026.", "Another index (ValuStrat) shows +9.4%."), 16.9, 21.2, 1000)
    put(box("RENTS", 130, INK, WHITE), 21.2, 24.05, 420); put(fit(["Ras Al Khaimah apartments"], 72, WHITE), 21.4, 24.05, 560); count("+{}%", 14, 22.5, 24.05, 22.3)
    put(src("In 1 year. CBRE, first half of 2026."), 21.4, 24.05, 960)
    put(fit(["And it is"], 90, WHITE), 24.05, 26.0, 640); put(box("NOT EVEN OPEN YET", 110), 24.4, 26.0, 790)
    put(fit(["What many brokers"], 104, WHITE), 26.0, 28.65, 660); put(box("WON'T TELL YOU", 116), 26.9, 28.65, 820)
    # wall of new homes
    hs = Image.new("RGBA", (62, 62)); d = ImageDraw.Draw(hs); d.polygon([(31, 4), (60, 30), (2, 30)], fill=GOLD + (255,)); d.rectangle((9, 28, 53, 59), fill=GOLD + (255,)); d.rectangle((25, 40, 37, 59), fill=INK + (255,))
    def homes(img, t):
        if 28.65 <= t < 32.25:
            for i in range(int(100 * E_(t, 28.8, 31.0))): img.alpha_composite(hs, (90 + (i % 10) * 92, 830 + (i // 10) * 72))
    L.append(homes)
    count("{:,}", 25600, 28.65, 32.25, 28.65, 430, 230); put(box("NEW HOMES BY 2030", 88), 30.0, 32.25, 610); put(fit(["planned in Ras Al Khaimah"], 66, WHITE), 30.3, 32.25, 730)
    put(src("Cavendish Maxwell, July 2026"), 28.9, 32.25, 1590)
    put(box("DON'T BUY", 150), 32.25, 34.2, 660); put(fit(["just anything"], 116, WHITE), 33.1, 34.2, 840)
    put(box("THE RIGHT HOME", 104, INK, GOLD), 34.2, 35.8, 640); put(fit(["can win"], 120, WHITE), 34.9, 35.8, 810)
    put(box("THE WRONG ONE", 110), 35.8, 38.3, 640); put(fit(["can wait for years"], 104, WHITE), 36.8, 38.3, 810)
    put(box("WHICH IS WHICH?", 116, INK, WHITE), 38.3, 39.75, 740)
    L.append(message_cta(39.75)); v = load(os.path.join(A, "vo_wynn.mp3")); V.voice = lambda *_: v
    V.build("wynn", "9_Wynn_Changes_UAE_Property.mp4", T, None, None, [
        pic(P(10483833), 3.45, cx=.55, z0=1.0, z1=1.16), pic(P(10483826), 2.6, cx=.62, z0=1.16, z1=1.0), pic(P(10484113), 3.55, cx=.45, z0=1.0, z1=1.14), pic(P("dusk"), 6.9, cx=.5, z0=1.0, z1=1.03),
        pic(P(10484113), 4.7, cx=.85, z0=1.1, z1=1.0), pic(P(10484113), 2.85, cx=.25, z0=1.0, z1=1.12), pic(P(10483833), 1.95, cx=.45, z0=1.1, z1=1.2), vclip(os.path.join(A, "..", "..", "bhp_reel", "assets", "stock", "v_7646764.mp4"), 1, 2.65, cx=.45), pic(P("sea"), 3.6, cx=.5, z0=1.0, z1=1.05),
        vclip(S(39108740), 2, 1.95, cx=.6), vclip(S(10614138), 1, 1.6), vclip(S(16482584), 1, 2.5, cx=.45), vclip(S(41646068), 2, 1.45), vclip(S(10964524), 1, 4.6)],
        L, [9.7, 12.05, 14.3, 20.1, 23.3], [28.8 + i * .11 for i in range(20)], (0.05, 3.5, 9.65, 24.45, 26.95, 32.3, 39.75), 108, 119)
if __name__ == "__main__": main()
