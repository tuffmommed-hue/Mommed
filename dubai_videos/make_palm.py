"""Palm Jumeirah story -> Palm Jebel Ali reel. Run: python3 make_palm.py
Voice: assets/vo_palmstory.mp3."""
import make_viral3 as V
from make_viral3 import *
from PIL import ImageFilter
N = os.path.join(A, "nasa"); ST2 = os.path.join(A, "stock")
SAND = (236, 214, 170); ROCK = (150, 140, 128)

def prep():
    rng = np.random.default_rng(3); y = np.linspace(0, 1, 1920)[:, None, None]
    a = np.array([10, 52, 92]) * (1 - y) + np.array([8, 34, 66]) * y; a = np.repeat(a, 1080, 1)
    nz = Image.fromarray(rng.integers(0, 255, (240, 135), np.uint8)).resize((1080, 1920), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))
    a = a + (np.asarray(nz)[..., None].astype(float) - 128) * .12
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(ST2, "p_sea.jpg"), quality=95)
    im = Image.open(os.path.join(N, "n_2003.jpg")).convert("RGB"); im.crop((752, 225, 1167, 963)).resize((1080, 1920), Image.LANCZOS).save(os.path.join(ST2, "p_n2003.jpg"), quality=95)
    im = Image.open(os.path.join(N, "n_2005.jpg")).convert("RGB"); im.crop((362, 0, 839, 848)).resize((1080, 1920), Image.LANCZOS).save(os.path.join(ST2, "p_n2005.jpg"), quality=95)
    im = Image.open(os.path.join(N, "n_2010.jpg")).convert("RGB"); s = im.resize((1180, int(1180 * im.height / im.width)), Image.LANCZOS); y0 = 400
    bg = Image.new("RGB", (1080, 1920)); top = s.crop((50, 0, 1130, 6)).resize((1080, y0 + 60)); bot = s.crop((50, s.height - 260, 1130, s.height)).resize((1080, 1920 - y0 - s.height + 60)).filter(ImageFilter.GaussianBlur(10))
    bg.paste(top, (0, 0)); bg.paste(bot, (0, y0 + s.height - 60)); m = Image.new("L", (1080, s.height), 255); d = ImageDraw.Draw(m)
    for i in range(60): d.line((0, i, 1080, i), fill=int(i * 4.25)); d.line((0, s.height - 1 - i, 1080, s.height - 1 - i), fill=int(i * 4.25))
    bg.paste(s.crop((50, 0, 1130, s.height)), (0, y0), m); bg.save(os.path.join(ST2, "p_n2010.jpg"), quality=95)

def island(size, cres, trunk, fr, pairs=8, sand=SAND):
    """Drawn palm island. cres/trunk/fr = 0..1 build progress."""
    q = size * 2; c = q / 2; R = q * .47; im = Image.new("RGBA", (q, q)); d = ImageDraw.Draw(im)
    def dots(pts, w, col):
        for x, y in pts: d.ellipse((c + x * R - w, c + y * R - w, c + x * R + w, c + y * R + w), fill=col)
    if cres > 0:
        for k in range(int(230 * cres) + 1):
            for s in (-1, 1):
                a = math.radians(90 + s * k * .57)
                if 76 < k < 82: continue
                dots([(math.cos(a) * .95, -math.sin(a) * .95)], R * .045, (tuple(int(ROCK[i] * .45 + sand[i] * .55) for i in range(3)) if fr > 0 else ROCK) + (255,))
    if trunk > 0:
        dots([(0, 1.0 - 1.6 * trunk * j / 90) for j in range(91)], R * .035, sand + (255,))
        dots([(0, 1.0 - min(.55, 1.6 * trunk) * j / 60) for j in range(61)], R * .075, sand + (255,))
    if fr > 0:
        for i in range(pairs):
            p = min(1, max(0, fr * (1 + .12 * pairs) - i * .12)); th = math.radians(-24 + i * 100 / (pairs - 1)); ys = .34 - i * .84 / (pairs - 1)
            ex, ey = .74 * math.cos(th), -.74 * math.sin(th); cx, cy = ex * .5, min(ys, ey) - .1
            pts = [((2 * (1 - u) * u * cx + u * u * ex), ((1 - u) ** 2 * ys + 2 * (1 - u) * u * cy + u * u * ey)) for u in np.linspace(0, p, 60)] if p else []
            for s in (-1, 1): dots([(s * x, y) for x, y in pts], R * .032, sand + (255,))
    glow = Image.new("RGBA", (q, q), (70, 200, 205, 0)); g = im.getchannel("A").resize((q // 8, q // 8)).filter(ImageFilter.GaussianBlur(q / 8 * .03)).resize((q, q)); glow.putalpha(g.point(lambda v: int(min(255, v * 1.3) * .6)))
    glow.alpha_composite(im); return glow.resize((size, size), Image.LANCZOS)

E_ = lambda t, a, b: ease(min(1, max(0, (t - a) / (b - a))))
def between(lay, a, b, y, x=CX):
    return lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None
def bld(img, t):
    if not 3.8 <= t < 15.4: return
    k = (E_(t, 6.5, 8.9), E_(t, 9.4, 10.3), E_(t, 10.0, 14.6))
    if k[0] > 0: show(img, island(940, *k), CX, 900, t, 3.8)

def main():
    prep(); T = 51.0
    src = lambda s: fit([s], 32, WHITE, 1000); L = [bld]; put = lambda *a: L.append(between(*a))
    put(box("THIS ISLAND", 104, INK, WHITE), 0, 3.8, 230); put(box("SHOULD NOT EXIST", 88), 0, 3.8, 385)
    put(box("2001", 120, INK, GOLD), 3.8, 6.4, 330); put(fit(["There was no island.", "Only SEA."], 104, WHITE), 3.9, 6.4, 900)
    put(box("STEP 1: ROCK", 88, INK, WHITE), 6.4, 9.3, 300); put(fit(["7 million tonnes"], 116, GOLD), 6.8, 9.3, 1500); put(fit(["An 11 km wall against the waves"], 62, WHITE), 7.4, 9.3, 1610)
    put(box("STEP 2: SAND", 88, INK, WHITE), 9.3, 15.4, 300); put(fit(["94 million m³ of sand"], 104, GOLD), 9.6, 12.4, 1500); put(fit(["from the bottom of the sea"], 66, WHITE), 10.2, 12.4, 1610)
    put(fit(["Ships sprayed it", "into shape using GPS"], 88, WHITE), 12.4, 15.4, 1540)
    for a, b, s, x in ((15.4, 18.2, "MARCH 2003", "Some branches are still missing"), (18.2, 20.5, "2005", "The shape is finished"), (20.5, 23.0, "2010", "Homes, hotels, a new coastline")):
        put(box(s, 104, INK, GOLD), a, b, 300); put(fit([x], 72, WHITE), a + .3, b, 1560); put(src("Real photo from space. NASA"), a, b, 1660)
    put(box("SALES OPENED IN 2002", 74, INK, WHITE), 23.0, 26.4, 560); put(fit(["About 4,000 homes"], 104, WHITE), 23.4, 26.4, 730); put(box("SOLD IN 3 DAYS", 116), 24.2, 26.4, 900); put(src("As reported from Nakheel"), 23.4, 26.4, 1040)
    # launch price board
    def row(n, p):
        im = Image.new("RGBA", (960, 150)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, 959, 149), 32, fill=(14, 18, 28, 235), outline=GOLD + (255,), width=4)
        d.text((40, 75), n, font=K.F(46), fill=WHITE, anchor="lm"); d.text((920, 75), p, font=K.F(64), fill=GOLD, anchor="rm"); return im
    put(box("ORIGINAL PRICES", 96, INK, WHITE), 26.4, 31.4, 500)
    for i, (n, p) in enumerate((("TOWNHOUSE", "AED 1.7M"), ("GARDEN HOME", "AED 2.6M"), ("SIGNATURE VILLA", "AED 4.65M"))): put(row(n, p), 26.9 + i * .9, 31.4, 700 + i * 175)
    put(src("Original prices reported by Gulf News, 2005, via EQT"), 26.9, 31.4, 1190)
    put(box("2008: THE CRASH", 100), 31.4, 34.4, 600); put(fit(["Prices fell about 50%", "in a few months"], 96, WHITE), 31.9, 34.4, 800); put(src("Agent estimate, Feb 2009"), 31.9, 34.4, 960)
    put(box("TODAY", 104, INK, WHITE), 34.4, 38.8, 440); put(fit(["A typical Palm villa sale"], 72, WHITE), 34.7, 38.8, 590)
    num = [text_img([f"AED {n}M"], 190, GOLD) for n in range(5, 46)]
    L.append(lambda img, t: show(img, num[int(40 * E_(t, 34.9, 36.6))], CX, 760, t, 34.8) if 34.8 <= t < 38.8 else None)
    put(src("Median villa sale 2026, all villa types. DLD sales via EQT"), 35.0, 38.8, 900)
    put(box("MISSED IT?", 150), 38.8, 40.6, 740); put(fit(["Don't miss the next Palm"], 84, WHITE), 39.3, 40.6, 910)
    J, B = island(400, 1, 1, 1), island(566, 1, 1, 1, sand=(240, 196, 96))
    a, b = 40.6, 47.0
    put(box("THE NEXT PALM", 100, INK, WHITE), a, b, 280); put(box("PALM JEBEL ALI", 100, INK, GOLD), a + .4, b, 420)
    put(J, a, b, 870, 225); put(B, a + .5, b, 800, 755); put(fit(["Palm Jumeirah"], 44, WHITE, 380), a, b, 1130, 225); put(fit(["Palm Jebel Ali"], 54, GOLD, 480), a + .5, b, 1130, 755)
    put(fit(["About 2x the size"], 92, WHITE), 41.6, 43.4, 1300); put(fit(["16 fronds, 90+ km of beach"], 72, WHITE), 43.4, 45.2, 1300)
    put(fit(["First homes planned from", "late 2026 into 2027"], 72, WHITE), 45.2, b, 1310)
    put(src("Simple graphic, not the master plan. Prices can go up or down."), a, b, 1450)
    L.append(message_cta(47.0, "to invest in Palm Jebel Ali"))
    # layers are written on the OLD clock; warp them so each scene starts with its spoken line
    OLD = [0, 3.8, 6.4, 9.3, 12.4, 15.4, 18.2, 20.5, 23.0, 26.4, 31.4, 34.4, 38.8, 40.6, 47.0, 51.0]
    NEW = [0, 3.22, 6.2, 8.86, 12.5, 15.65, 18.65, 21.4, 24.1, 27.4, 32.05, 35.9, 39.8, 41.4, 47.9, 52.2]
    L = [(lambda f: lambda img, t: f(img, float(np.interp(t, NEW, OLD))))(f) for f in L]
    n = lambda xs: [float(np.interp(x, OLD, NEW)) for x in xs]; D = lambda a, b: NEW[b] - NEW[a]
    v = load(os.path.join(A, "vo_palmstory.mp3")); h = load(os.path.join(A, "vo_palmhook.mp3"))[:int(6.12 * SR)]
    lvl = lambda x: np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)); v[:int(6.12 * SR)] = 0; v[:len(h)] = h * lvl(v) / lvl(h)   # new opening, same length
    c = int(40.41 * SR); v = np.concatenate([v[:c], np.zeros(int(.92 * SR)), v[c:]])   # pause after "Missed it?"
    V.voice = lambda *_: v
    V.build("palm", "7_Palm_Jumeirah_Story.mp4", NEW[-1], None, None, [
        pic(P("n2010"), D(0, 1), cx=.5, z0=1.0, z1=1.14), pic(P("sea"), D(1, 5), cx=.5, z0=1.0, z1=1.08), pic(P("n2003"), D(5, 6), cx=.5, z0=1.0, z1=1.15), pic(P("n2005"), D(6, 7), cx=.5, z0=1.0, z1=1.12), pic(P("n2010"), D(7, 8), cx=.5, z0=1.0, z1=1.06),
        vclip(S(35548964), 8, D(8, 9)), vclip(S(19444055), 6, D(9, 10), cx=.4), pic(P(33348996), D(10, 11), cx=.5, z0=1.12, z1=1.0), vclip(S(8396972), 6, D(11, 12)), vclip(S("v_8243345"), 2, D(12, 13)), pic(P("sea"), D(13, 14), cx=.5, z0=1.0, z1=1.05), pic(P(19407884), D(14, 15) + .1, cx=.5, z0=1.0, z1=1.1)],
        L, n([26.9, 27.8, 28.7, 36.6, 41.0]), n([6.8, 9.6]), n([0.05, 6.45, 24.25, 31.45, 36.6, 38.85, 47.0]), 104, 77)
if __name__ == "__main__": main()
