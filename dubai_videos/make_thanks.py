"""Thank you and Happy New Year reel. Run: python3 make_thanks.py <3d city video>
Greeting only: names as text, no photos of rulers, no developer logos, no phone number."""
import make_viral3 as V
from make_viral3 import *
from make_safe import box

GAP, CUT, IN = 1.0, 33.42, 4.62

def voice_track():
    """Main read with "Binghatti" (same voice, second take) set between Modon and Aldar."""
    v, w = load(os.path.join(A, "vo_thanks.mp3")).astype(np.float32), load(os.path.join(A, "vo_binghatti.mp3")).astype(np.float32); rms = lambda x: float(np.sqrt((x[np.abs(x) > .02] ** 2).mean()))
    w = w * rms(v) / rms(w); f = lambda x: (lambda k: np.concatenate([x[:k] * np.linspace(0, 1, k), x[k:-k], x[-k:] * np.linspace(1, 0, k)]))(int(.008 * SR)); c = int(CUT * SR); i = int(IN * SR)
    return np.concatenate([f(v[:c]), f(w[i:i + int(GAP * SR)]), f(v[c:])]).astype(np.float32)

def panel(top, name, title):
    a, b, c = fit([top], 50, GOLD, 900), fit(name, 78, WHITE, 900), fit([title], 56, WHITE, 900); h = a.height + b.height + c.height - 60
    im = Image.new("RGBA", (980, h + 50)); d = ImageDraw.Draw(im); d.rounded_rectangle((3, 3, 976, h + 46), 36, fill=INK + (225,), outline=GOLD + (255,), width=5); y = 25
    for t in (a, b, c): im.alpha_composite(t, ((980 - t.width) // 2, y)); y += t.height - 30
    return im

def main(city):
    T = 50.4; L = []; late = lambda t: t + GAP if 33.44 <= t < T else t  # room for "Binghatti"
    def put(lay, a, b, y, x=CX):
        a, b = late(a), late(b)
        L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    put(fit(["It has been a"], 100, WHITE), 0, 1.88, 380); put(box("TOUGH YEAR", 170, INK, WHITE), .75, 1.88, 560)
    put(fit(["But our rulers"], 100, WHITE), 1.88, 4.15, 380); put(box("STOOD WITH US", 150, INK, GOLD), 2.8, 4.15, 550)
    put(panel("THANK YOU", ["H.H. Sheikh Mohamed bin", "Zayed Al Nahyan"], "President of the UAE"), 4.15, 8.45, 470)
    put(fit(["Thank you to the"], 96, WHITE), 8.45, 11.0, 380); put(box("RULERS OF THE EMIRATES", 100, INK, GOLD), 9.4, 11.0, 530)
    R = [(11.0, "DUBAI", ["H.H. Sheikh Mohammed bin", "Rashid Al Maktoum"], "Vice President, PM, Ruler of Dubai"), (13.15, "SHARJAH", ["H.H. Sheikh Dr. Sultan bin", "Muhammad Al Qasimi"], "Ruler of Sharjah"),
         (15.48, "AJMAN", ["H.H. Sheikh Humaid bin", "Rashid Al Nuaimi"], "Ruler of Ajman"), (17.66, "UMM AL QUWAIN", ["H.H. Sheikh Saud bin", "Rashid Al Mualla"], "Ruler of Umm Al Quwain"),
         (20.2, "RAS AL KHAIMAH", ["H.H. Sheikh Saud bin", "Saqr Al Qasimi"], "Ruler of Ras Al Khaimah"), (22.52, "FUJAIRAH", ["H.H. Sheikh Hamad bin", "Mohammed Al Sharqi"], "Ruler of Fujairah")]
    for (a, *p), b in zip(R, [r[0] for r in R[1:]] + [25.12]): put(panel(*p), a, b, 470)
    put(box("THANK YOU, DEVELOPERS", 105, INK, WHITE), 25.12, 34.6, 270)
    D = [("EMAAR", 26.88), ("DUBAI HOLDING", 27.6), ("NAKHEEL", 28.68), ("MERAAS", 29.52), ("DAMAC", 30.32), ("DANUBE", 31.12), ("OHANA", 32.04), ("MODON", 32.8), ("BINGHATTI", 33.43), ("ALDAR", 33.6)]
    for i, (n, a) in enumerate(D): put(V.box(n, 78, INK, GOLD, py=8), a, 34.6, 420 + i * 112)
    put(fit(["With all your support"], 92, WHITE), 34.6, 37.5, 380); put(box("THIS MARKET KEPT GOING", 100, INK, GOLD), 35.9, 37.5, 530)
    put(fit(["To every client who", "bought a home with us"], 92, WHITE), 37.5, 41.35, 400); put(box("THANK YOU", 180, INK, GOLD), 39.95, 41.35, 650)
    put(fit(["We will be here to"], 96, WHITE), 41.35, 43.65, 380); put(box("SERVE YOU NEXT YEAR", 115, INK, GOLD), 42.3, 43.65, 530)
    put(box("HAPPY NEW YEAR", 135, INK, GOLD), 45.2, T, 330); put(fit(["2027"], 300, WHITE), 45.75, T, 560); put(box("BHP PROPERTIES", 100, INK, WHITE), 43.8, T, 1330)
    put(fit(["3D map: © OpenStreetMap contributors, Overture Maps"], 30, WHITE, 960), 0, T, 1580)
    v = voice_track(); V.voice = lambda *_: v; g0 = V.grad; V.grad = lambda img, top, h, a: g0(img, top, h, a) if top else None
    V.build("thanks", "18_Thank_You_Happy_New_Year.mp4", T, None, None, [vclip(city, 0, T)], L, [late(45.2)], [], (late(45.2),), 92, 63)

if __name__ == "__main__": main(sys.argv[1])
