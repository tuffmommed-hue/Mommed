"""AED 10 million: Dubai vs Abu Dhabi. Run: python3 make_vs.py <work folder>
Split screen, two rounds, most bedrooms wins, RAK as the surprise. Real places only."""
import subprocess
import make_viral3 as V
from make_viral3 import *
from make_safe import box

def split(work):
    """Three split-screen scenes (Dubai on top, Abu Dhabi below) as one clip."""
    vid = lambda f, ss, d: (["-ss", str(ss), "-t", str(d), "-i", f], "scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960,fps=30,setsar=1")
    pho = lambda f, d, cy: (["-i", f], f"scale=2160:1920:force_original_aspect_ratio=increase,crop=2160:1920:(iw-2160)/2:(ih-1920)*{cy},zoompan=z='1+0.0011*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={int(d * 30) + 2}:s=1080x960:fps=30,setsar=1")
    sc = [(5.1, vid(S(18455890), 8, 5.3), pho(P(28448972), 5.1, .5)), (4.4, vid(S("v_8243345"), 1, 4.6), pho(P(21856196), 4.4, .42)), (5.6, vid(S(17452857), 1, 5.8), pho(P(30070539), 5.6, .5))]
    ps, outs = [], []
    for i, (d, (ia, fa), (ib, fb)) in enumerate(sc):
        o = os.path.join(work, f"vs{i}.mp4"); outs.append(o)
        ps.append(subprocess.Popen(["ffmpeg", "-v", "error", "-y", *ia, *ib, "-filter_complex", f"[0:v]{fa}[a];[1:v]{fb}[b];[a][b]vstack,format=yuv420p", "-t", str(d), "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", o]))
    assert not any(p.wait() for p in ps); return outs

def voice_track():
    """Main read, then the ending from vo_getyours (same voice)."""
    v, n = (load(os.path.join(A, f)).astype(np.float32) for f in ("vo_vs.mp3", "vo_getyours.mp3")); rms = lambda x: float(np.sqrt((x[np.abs(x) > .02] ** 2).mean())); n = n * rms(v) / rms(n); k = int(.012 * SR)
    def cut(x, a, b): c = x[int(a * SR):int(b * SR)].copy(); c[:k] *= np.linspace(0, 1, k); c[-k:] *= np.linspace(1, 0, k); return c
    return np.concatenate([cut(v, 0, 23.78), np.zeros(int(.06 * SR), np.float32), cut(n, 0, len(n) / SR)])

def main(work):
    T = 31.6; L = []
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    dark = Image.new("RGBA", (W, H // 2), (6, 8, 14, 170))
    def shade(y, a, b): L.append(lambda img, t: img.alpha_composite(dark, (0, y)) if a <= t < b else None)
    def win(y, a, b):
        f = Image.new("RGBA", (W, H // 2)); ImageDraw.Draw(f).rectangle((8, 8, W - 9, H // 2 - 9), outline=GOLD + (255,), width=16)
        L.append(lambda img, t: img.alpha_composite(f, (0, y)) if a <= t < b else None)
    # hook
    put(box("DUBAI", 190, INK, WHITE), 0, 5.1, 480); put(box("ABU DHABI", 170, INK, WHITE), 0, 5.1, 1290)
    put(box("AED 10 MILLION", 140), 0, 5.1, 900); put(box("MORE BEDROOMS WINS", 90, INK, GOLD), 3.65, 5.1, 1060)
    # rounds: a, end, top (place, landmark, beds, name at, beds at), bottom
    for n, a, e, (p1, b1, t1, r1), (p2, b2, t2, r2) in [
        ("ROUND 1", 5.1, 9.5, ("PALM JUMEIRAH", "2 BED", 6.05, 7.0), ("SAADIYAT ISLAND", "3 BED", 7.65, 8.7)),
        ("ROUND 2", 9.5, 15.0, ("DOWNTOWN DUBAI", "4 BED", 10.5, 11.65), ("YAS ISLAND", "5 BED", 12.38, 13.4))]:
        shade(0, a, t1); shade(H // 2, a, t2)
        put(fit(["?"], 300, WHITE), a, r1, 640); put(fit(["?"], 300, WHITE), a, r2, 1370)
        put(box(p1, 105, INK, WHITE), t1, e, 330); put(box(p2, 105, INK, WHITE), t2, e, 1130)
        put(fit([b1], 250, GOLD), r1, e, 560); put(box("APARTMENT", 84, INK, GOLD), r1 + .12, e, 760)
        put(fit([b2], 250, GOLD), r2, e, 1350)
        put(box("APARTMENT" if n[-1] == "1" else "VILLA", 84, INK, GOLD), r2 + .12 if n[-1] == "1" else 14.25, e, 1540); win(H // 2, r2, e)
        put(box(f"{n}  |  AED 10 MILLION", 62), a, e, 930)
    # surprise
    put(box("BUT WAIT...", 150), 15.0, 15.8, 420)
    put(box("AED 10 MILLION", 66), 15.8, 19.55, 250); put(box("RAS AL KHAIMAH", 120, INK, WHITE), 15.8, 19.55, 385)
    put(fit(["2 HOMES"], 215, GOLD), 16.78, 19.55, 600); put(box("3 BED EACH, BY THE SEA", 88, INK, GOLD), 17.5, 19.55, 790); put(box("6 BEDROOMS", 150), 18.75, 19.55, 1010)
    # recap
    L.append(lambda img, t: img.alpha_composite(K.END_BG) if t >= 19.55 else None)
    put(box("SAME AED 10 MILLION", 105), 19.55, 23.9, 270)
    for i, (p, s, a) in enumerate([("DUBAI", "2 bed Palm or 4 bed Downtown", 21.4), ("ABU DHABI", "3 bed Saadiyat or 5 bed Yas villa", 22.05), ("RAS AL KHAIMAH", "2 homes by the sea", 22.95)]):
        for on in (0, 1):
            im = Image.new("RGBA", (980, 250)); d = ImageDraw.Draw(im); d.rounded_rectangle((3, 3, 976, 246), 40, fill=GOLD + (255,) if on else (14, 18, 28, 235), outline=GOLD + (255,), width=5)
            d.text((80, 125), str(i + 1), font=K.F(130), fill=INK if on else GOLD, anchor="mm"); d.text((165, 88), p, font=K.F(84), fill=INK if on else WHITE, anchor="lm"); d.text((165, 180), s, font=K.F(42), fill=INK if on else GOLD, anchor="lm")
            put(im, a if on else 19.7 + i * .12, 23.9 if on else a, 520 + i * 285)
    put(box("WHO WINS? COMMENT 1, 2 OR 3", 78, INK, WHITE), 22.95, 23.9, 1340)
    # ending
    e = 23.95  # "Get yours now, across the UAE. Message BHP Properties. And send this to a rich friend."
    put(box("GET YOURS NOW", 145, INK, GOLD), e, T, 330); put(box("ACROSS THE UAE", 120, INK, WHITE), e + 1.2, T, 500)
    put(box("MESSAGE", 80, INK, WHITE), e + 2.8, T, 740); put(box("BHP PROPERTIES", 125, INK, GOLD), e + 3.36, T, 885); put(fit([K.PHONE], 90, WHITE), e + 3.9, T, 1040)
    put(box("SEND THIS TO", 105), e + 5.28, T, 1240); put(box("A RICH FRIEND", 130), e + 5.92, T, 1400)
    put(fit(["Example prices from 2026 listings"], 32, WHITE, 960), 15.8, 23.9, 1540); put(fit(["Example prices from 2026 listings"], 30, WHITE, 960), 5.1, 15.0, 1660)
    v = voice_track(); V.voice = lambda *_: v; V.grad = lambda *_: None
    a, b, c = split(work)
    V.build("vs", "20_10_Million_Dubai_vs_Abu_Dhabi.mp4", T, None, None, [vclip(a, 0, 5.1), vclip(b, 0, 4.4), vclip(c, 0, 5.5), pic(P(10484113), 4.55, cx=.62, z0=1.0, z1=1.12), vclip(S(10964524), 0, 12.3)],
            L, [7.0, 8.7, 11.65, 13.4, 18.75], [21.4, 22.05, 22.95], (.05, 5.1, 9.5, 15.0, 18.75, 19.55, 23.9), 120, 88)

if __name__ == "__main__": main(sys.argv[1])
