"""Seven fireworks places reel. Run: python3 make_seven_fireworks.py <folder with the 3D shots as mp4>
The voice is cut from earlier recordings of the same voice (vo_nye, vo_seven)."""
import make_viral3 as V
from make_viral3 import *
from make_safe import box

def voice_track(T):
    n = load(os.path.join(A, "vo_nye.mp3")); s = load(os.path.join(A, "vo_seven.mp3")); out = np.zeros(int(T * SR), np.float32)
    def put(src, a, b, at):
        c = src[int(a * SR):int(b * SR)].astype(np.float32).copy(); k = int(.012 * SR); c[:k] *= np.linspace(0, 1, k); c[-k:] *= np.linspace(1, 0, k); i = int(at * SR); out[i:i + len(c)] += c[:len(out) - i]
    rms = lambda x: float(np.sqrt((x[np.abs(x) > .02] ** 2).mean())); s = s * (rms(n) / rms(s))
    put(n, 0, .955, 0); put(n, 1.555, 3.95, .97); put(s, 0, 2.86, 3.4)
    for i, (a, b) in enumerate([(7.58, 8.1), (10.8, 11.4), (16.05, 16.5), (18.27, 18.7), (20.08, 20.58), (22.97, 23.42)]): put(s, a, b, 6.3 + i * 1.6)
    put(s, 25.33, 27.45, 15.85); put(n, 19.72, 23.88, 18.4); put(n, 28.64, 32.0, 22.7); put(n, 33.8, 36.2, 27.6)
    return out

def main(d):
    T = 32.7; L = []; c = lambda n: os.path.join(d, n + ".mp4")
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    small = lambda s: fit([s], 32, WHITE, 960)
    put(box("DON'T DRIVE", 165), 0, 1.85, 300); put(fit(["to the fireworks"], 100, WHITE), .75, 1.85, 460); put(box("LIVE NEXT TO THEM", 135, INK, GOLD), 1.85, 3.4, 330)
    put(box("7 PLACES", 190, INK, GOLD), 3.4, 6.3, 300); put(fit(["UAE fireworks, December 31"], 74, WHITE), 4.6, 6.3, 470)
    names = [("RAS AL KHAIMAH", "Al Marjan Island"), ("GLOBAL VILLAGE", "Dubai"), ("SAADIYAT ISLAND", "Abu Dhabi"), ("ATLANTIS", "Palm Jumeirah"), ("YAS ISLAND", "Abu Dhabi"), ("BURJ AL ARAB", "Jumeirah"), ("DOWNTOWN DUBAI", "Burj Khalifa")]
    for i, (n, s) in enumerate(names):
        a = 6.3 + i * 1.6; b = a + 1.6 if i < 6 else 18.35
        put(fit([str(7 - i)], 250, WHITE), a, b, 270); put(box(n, 130, INK, GOLD), a + .12, b, 470); put(fit([s], 66, WHITE), a + .25, b, 600)
    put(fit(["But these people?"], 100, WHITE), 18.35, 19.6, 330); put(box("ALREADY HOME", 150, INK, GOLD), 19.6, 22.65, 330); put(fit(["Fireworks from the balcony"], 74, WHITE), 20.9, 22.65, 490)
    put(fit(["Next New Year"], 90, WHITE), 22.65, 24.95, 300); put(box("DON'T SIT IN TRAFFIC", 120), 23.55, 24.95, 440)
    put(box("LUXURY HOMES", 150, INK, GOLD), 24.95, 27.65, 330); put(box("NEAR ALL 7 PLACES", 105, INK, WHITE), 25.4, 27.65, 500)
    put(small("3D map view, simplified. Views differ by home."), 0, 24.95, 1480); put(small("Map: © OpenStreetMap contributors, Overture Maps"), 0, 24.95, 1540)
    L.append(message_cta(27.65)); v = voice_track(T); V.voice = lambda *_: v; g0 = V.grad; V.grad = lambda img, top, h, a: g0(img, top, h, a) if top else None
    plan = [(0, c("dt"), 0), (3.4, c("palm2"), 0)] + [(6.3 + i * 1.6, c(n), 0) for i, n in enumerate(["rak", "gv", "saad", "palm", "yas", "baa", "one"])] + [(18.35, c("balcony"), 0), (22.65, c("traffic"), 0), (24.95, S(7533207), 1), (26.3, S(7646757), 0), (27.65, S(10964524), 1)]
    ends = [p[0] for p in plan[1:]] + [T]
    V.build("seven_fireworks", "17_Seven_Fireworks_Places.mp4", T, None, None, [vclip(f, s, e - a) for (a, f, s), e in zip(plan, ends)], L, [1.85, 19.6, 24.95], [6.3 + i * 1.6 for i in range(6)], (.05, 3.4, *[6.3 + i * 1.6 for i in range(7)], 18.35, 22.65, 27.65), 118, 47)

if __name__ == "__main__":
    if sys.argv[1] == "voice":
        import wave
        v = voice_track(31.4); w = wave.open(sys.argv[2], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(v, -1, 1) * 32767).astype("<i2").tobytes())
    else: main(sys.argv[1])
