"""Global companies moving into the UAE. Run: python3 make_companies.py
Timing comes from assets/vo_companies.json: [[word, start seconds], ...] from the ElevenLabs result."""
import json
import make_viral3 as V
from make_viral3 import *

SCRIPT = ("The region is going through difficult times. So why are the world's biggest companies moving into the UAE? Number five. Robinhood. Its Middle East headquarters will be in Dubai. "
          "Number four. Citadel. One of the biggest hedge funds in the world. Now approved to work from Dubai. Number three. J.P. Morgan Private Bank. A new Dubai branch, and a team more than three times bigger. "
          "Number two. Blackstone. One point four trillion dollars under management. New office in Dubai. And number one. Microsoft. Fifteen point two billion dollars into the UAE, by twenty twenty nine. "
          "Dubai's financial centre has now passed ten thousand companies. When companies come, people come. And people need homes. Looking to invest in Dubai? Message BHP Properties for what you need.")

def box(text, size, *a):
    im = V.box(text, size, *a)
    while im.width > 950: size -= 3; im = V.box(text, size, *a)
    return im

def badge(n):
    im = Image.new("RGBA", (190, 190)); d = ImageDraw.Draw(im); d.ellipse((4, 4, 186, 186), fill=GOLD + (255,), outline=(255, 255, 255, 255), width=8)
    d.text((95, 95), n, font=K.F(124), fill=INK, anchor="mm"); return im

def main():
    words = json.load(open(os.path.join(A, "vo_companies.json"))); L = []; pos = [0]
    def at(w):                                       # start time of the next spoken word that begins with w
        for i in range(pos[0], len(words)):
            if words[i][0].lower().startswith(w.lower()): pos[0] = i + 1; return words[i][1] + VO_AT - .03
        raise SystemExit(f"word not found: {w}")
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    dif = at("difficult"); so = at("So"); big = at("world"); mov = at("moving")
    n5 = at("Number"); r1 = at("Robinhood"); r2 = at("headquarters")
    n4 = at("Number"); c1 = at("Citadel"); c2 = at("biggest"); c3 = at("approved")
    n3 = at("Number"); j1 = at("J"); j2 = at("new"); j3 = at("three")
    n2 = at("Number"); b1 = at("Blackstone"); b2 = at("One"); b3 = at("New")
    n1 = at("And"); m1 = at("Microsoft"); m2 = at("Fifteen"); m3 = at("by")
    d0 = at("Dubai's"); d1 = at("ten"); w0 = at("When"); w1 = at("people"); w2 = at("And"); lk = at("Looking"); inv = at("Dubai"); msg = at("Message"); T = msg + 5.0
    put(box("DIFFICULT TIMES", 130, INK, WHITE), 0, so, 430); put(fit(["in the region"], 90, WHITE), dif, so, 580)
    put(box("SO WHY ARE THE", 90, INK, WHITE), so, n5, 330); put(box("WORLD'S BIGGEST", 124), big, n5, 480); put(box("COMPANIES", 124), big + .3, n5, 650); put(box("MOVING INTO THE UAE?", 90, INK, GOLD), mov, n5, 810)
    dim = Image.new("RGBA", (W, H), (6, 8, 14, 95)); L.append(lambda img, t: img.alpha_composite(dim) if n5 <= t < w0 else None)
    P5 = [("5", "ROBINHOOD", "Stock trading app, USA", n5, n4, r1, [("MIDDLE EAST HQ", 120, r2 - .5), ("IN DUBAI", 120, r2 + .5)], "Approved Oct 2026. Launch planned for 2027."),
          ("4", "CITADEL", "Hedge fund, USA", n4, n3, c1, [("ONE OF THE BIGGEST", 104, c2 - .3), ("APPROVED IN DUBAI", 104, c3)], "DFSA approval, April 2026."),
          ("3", "J.P. MORGAN", "Private Bank, USA", n3, n2, j1, [("NEW DUBAI BRANCH", 104, j2), ("TEAM 3X BIGGER", 120, j3)], "Announced 2 Nov 2026. Dubai private banking team, in 12 months."),
          ("2", "BLACKSTONE", "Investment giant, USA", n2, n1, b1, [("$1.4 TRILLION", 140, b2), ("NEW OFFICE IN DUBAI", 100, b3)], "Assets under management. DIFC office opened Nov 2026."),
          ("1", "MICROSOFT", "Technology, USA", n1, d0, m1, [("$15.2 BILLION", 140, m2), ("INTO THE UAE BY 2029", 100, m3 - .9)], "Company plan for 2023 to 2029, whole UAE.")]
    for n, name, sub, a, b, tn, facts, src in P5:
        put(badge(n), a, b, 330); put(box(name, 136, INK, WHITE), tn, b, 510); put(fit([sub], 62, WHITE, 960), tn + .3, b, 640)
        put(box(facts[0][0], facts[0][1]), facts[0][2], b, 1130); put(box(facts[1][0], facts[1][1], INK, GOLD), facts[1][2], b, 1300)
        put(fit([src], 38, WHITE, 960), tn + .5, b, 1450)
    def bar(img, t):
        if not n5 <= t < d0: return
        d = ImageDraw.Draw(img); w = 180
        for i, p in enumerate(P5):
            x = 62 + i * (w + 14); d.rounded_rectangle((x, 122, x + w, 134), 6, fill=(255, 255, 255, 110)); k = min(1, max(0, (t - p[3]) / (p[4] - p[3])))
            if k > .08: d.rounded_rectangle((x, 122, x + w * k, 134), 6, fill=GOLD + (255,))
    L.append(bar)
    put(box("DUBAI'S FINANCIAL CENTRE", 80, INK, WHITE), d0, w0, 480); put(fit(["10,000+"], 250, GOLD, 960), d1, w0, 720); put(fit(["companies"], 110, WHITE), d1 + .4, w0, 900)
    put(fit(["DIFC: 10,018 active companies, June 2026"], 40, WHITE, 960), d0 + .3, w0, 1450)
    put(box("COMPANIES COME", 116, INK, WHITE), w0, w2, 560); put(box("PEOPLE COME", 130), w1, w2, 730)
    put(box("PEOPLE NEED", 130, INK, WHITE), w2, lk, 560); put(box("HOMES", 190, INK, GOLD), w2 + .6, lk, 760)
    put(fit(["Looking to invest"], 110, WHITE), lk, msg, 620); put(box("IN DUBAI?", 160, INK, GOLD), inv, msg, 800)
    L.append(message_cta(msg)); vo = os.path.join(A, "vo_companies.mp3")
    v = load(vo) if os.path.exists(vo) else np.zeros(int((msg + 3) * SR)); V.voice = lambda *_: v
    mid = lambda a, b, k=.5: a + (b - a) * k
    plan = [(0, lambda d: vclip(S(35027116), 2, d)), (so, lambda d: vclip(S(27607591), 1, d, cx=.5)), (big + .4, lambda d: vclip(S(31257782), 1, d)),
            (n5, lambda d: vclip(S(6799742), 1, d)), (mid(n5, n4, .6), lambda d: vclip(S(30905167), .5, d)),
            (n4, lambda d: vclip(S(7693403), 2, d, cx=.45)), (mid(n4, n3), lambda d: vclip(S(14918326), 1, d, cx=.45)),
            (n3, lambda d: vclip(S(8034687), 1, d)), (mid(n3, n2), lambda d: vclip(S(18637270), 8, d)),
            (n2, lambda d: vclip(S(7643320), 1, d, cx=.6)), (mid(n2, n1), lambda d: vclip(S(27607591), 3, d, cx=.4)),
            (n1, lambda d: vclip(S(7147176), 1, d, cx=.7)), (mid(n1, d0), lambda d: vclip(S(31257782), 3, d)),
            (d0, lambda d: vclip(S(30905167), 1, d)), (w0, lambda d: vclip(S(8034687), 5, d)), (w2, lambda d: vclip(S(7348159), 2, d)), (lk, lambda d: vclip(S(28947949), 1, d)), (msg, lambda d: vclip(S(10964524), 1, d + .1))]
    ends = [p[0] for p in plan[1:]] + [T]
    V.build("companies", "12_Global_Companies_Moving_To_UAE.mp4", T, None, None, [f(e - a) for (a, f), e in zip(plan, ends)],
            L, [p[6][0][2] for p in P5] + [d1], [], (0.05, so, n5, n4, n3, n2, n1, d0, w2, msg), 114, 73)
if __name__ == "__main__": main()
