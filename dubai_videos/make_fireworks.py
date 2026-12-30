"""New Year fireworks reel: don't drive there, live next to it. Run: python3 make_fireworks.py <3d city video>
The city video comes from nye3d/ (open map data drawn in 3D). Times and sources are in CAPTIONS_fireworks.md."""
import make_viral3 as V
from make_viral3 import *
from make_safe import box

def noentry(d):
    im = Image.new("RGBA", (d * 4, d * 4)); g = ImageDraw.Draw(im); e = d * 4
    g.ellipse((0, 0, e - 1, e - 1), fill=WHITE + (255,)); k = e * .06; g.ellipse((k, k, e - k, e - k), fill=RED + (255,)); g.rectangle((e * .2, e * .41, e * .8, e * .59), fill=WHITE + (255,))
    return im.resize((d, d), Image.LANCZOS)

def main(city):
    T = 39.2; L = []
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    def road(s, a, b, y, size=58):
        t = fit([s], size, WHITE, 860); i = noentry(62); im = Image.new("RGBA", (t.width + 50, max(t.height, 70)))
        im.alpha_composite(t, (50, (im.height - t.height) // 2)); im.alpha_composite(i, (6, (im.height - 62) // 2)); put(im, a, b, y)
    small = lambda s: fit([s], 32, WHITE, 960)
    put(fit(["BURJ KHALIFA, DECEMBER 31"], 58, WHITE), 0, 2.6, 260); put(box("DON'T DRIVE", 165), 0, 2.6, 400)
    put(box("LIVE NEXT TO THEM", 140, INK, GOLD), 2.6, 4.05, 370)
    for tm, a, b, r, sub in (("4 PM", 5.4, 8.45, "ROADS AROUND THE TOWER", "Closing starts"), ("5 PM", 8.45, 11.45, "DUBAI MALL METRO STATION", "Or earlier if it fills up"), ("8 PM", 11.7, 13.62, "AL SUKOOK STREET", None),
                             ("9 PM", 13.75, 16.7, "FINANCIAL CENTRE STREET", "Upper deck"), ("11 PM", 16.9, 19.8, "SHEIKH ZAYED ROAD", "Al Meydan Street to Trade Centre")):
        put(fit([tm], 230, WHITE), a, b, 330); road(r, a + .25, b, 490)
        if sub: put(fit([sub], 46, WHITE), a + .6, b, 570)
    put(fit(["DECEMBER 31"], 130, WHITE), 4.05, 5.4, 330)
    put(small("Planned times. They can change, so check RTA."), 5.4, 19.8, 1480)
    put(fit(["But these people?"], 100, WHITE), 19.8, 21.0, 300); put(box("ALREADY HOME", 150, INK, GOLD), 21.0, 23.95, 300)
    put(box("DOWNTOWN DUBAI", 130, INK, GOLD), 24.0, 25.9, 330); put(box("BUSINESS BAY", 150, INK, GOLD), 26.4, 28.7, 330); put(fit(["Right next door"], 80, WHITE), 27.6, 28.7, 480)
    put(fit(["Next New Year"], 90, WHITE), 28.7, 30.95, 300); put(box("DON'T SIT IN TRAFFIC", 120), 29.6, 30.95, 440)
    put(box("OWN THE VIEW", 150, INK, GOLD), 30.95, 32.1, 300)
    put(fit(["Want a home near the"], 86, WHITE), 32.1, 33.9, 270); put(box("BURJ KHALIFA?", 150, INK, GOLD), 32.7, 33.9, 420)
    put(small("3D map view. Views differ by home."), 19.8, 33.9, 1480); put(small("Map: © OpenStreetMap contributors, Overture Maps"), 0, 33.9, 1540)
    L.append(message_cta(33.9)); v = load(os.path.join(A, "vo_nye.mp3")); V.voice = lambda *_: v
    g0 = V.grad; V.grad = lambda img, top, h, a: g0(img, top, h, a) if top else None
    V.build("fireworks", "16_Live_Next_To_The_Fireworks.mp4", T, None, None, [vclip(city, 0, 33.9), vclip(S(10964524), 1, T - 33.9)], L, [2.6, 21.0, 24.0, 26.4, 30.95], [],
            (0.05, 4.05, 5.4, 8.45, 11.7, 13.75, 16.9, 19.8, 28.7, 33.9), 118, 31)

if __name__ == "__main__": main(sys.argv[1])
