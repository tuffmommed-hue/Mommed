"""Dubai new rent laws reel (Laws 25 and 31 of 2026). Run: python3 make_law.py"""
import make_viral3 as V
from make_viral3 import *

from make_videos import HERE
BHP = lambda i: os.path.join(HERE, "..", "bhp_reel", "assets", "stock", i)

def box(text, size, *a):
    """Boxed text that always keeps a margin from the screen edges."""
    im = V.box(text, size, *a)
    while im.width > 950: size -= 3; im = V.box(text, size, *a)
    return im

def main():
    T = 35.2; o = VO_AT; L = []
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    dim = Image.new("RGBA", (W, H), (6, 8, 14, 95)); L.append(lambda img, t: img.alpha_composite(dim) if 4.2 <= t < 27.35 else None)
    def badge(n):
        im = Image.new("RGBA", (190, 190)); d = ImageDraw.Draw(im); d.ellipse((4, 4, 186, 186), fill=GOLD + (255,)); d.text((95, 95), n, font=K.F(120), fill=INK, anchor="mm"); return im
    # hook: 12 crossed out, 3 slams in
    put(box("DO YOU RENT IN DUBAI?", 80, INK, WHITE), 0, 4.2, 330)
    twelve = text_img(["12 MONTHS"], 170, WHITE); three = box("3 MONTHS", 170); u = fit(["eviction notice"], 104, GOLD)
    def hk(img, t):
        if t >= 4.2: return
        show(img, twelve, CX, 640, t, -1)
        k = ease(min(1, max(0, (t - 2.85) / .3)))
        if k: ImageDraw.Draw(img).line((90, 655, 90 + 900 * k, 625), fill=RED + (255,), width=24)
        if t >= 3.4:
            z = 1 + .5 * max(0, 1 - (t - 3.4) / .18); l = three.resize((int(three.width * z), int(three.height * z)), Image.LANCZOS); img.alpha_composite(l, (int(CX - l.width / 2), int(880 - l.height / 2)))
        show(img, u, CX, 800 if t < 3.4 else 1060, t, -1)
    L.append(hk)
    put(badge("1"), 4.2, 11.2, 330); put(box("3 MONTHS NOTICE", 100), 4.2, 7.55, 560); put(fit(["is the new minimum", "before eviction"], 96, WHITE), 4.5, 7.55, 760); put(fit(["It was 12 months"], 76, GOLD), 5.6, 7.55, 930)
    put(box("LEGAL REASON", 110, INK, WHITE), 7.55, 11.2, 540); put(fit(["still needed. For example:"], 72, WHITE), 7.8, 11.2, 670)
    for i, s in enumerate(("Selling the home", "Moving in themselves", "Demolition or major works")):
        im = Image.new("RGBA", (900, 124)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, 899, 123), 30, fill=(14, 18, 28, 235), outline=GOLD + (255,), width=4); d.text((450, 62), s, font=K.F(54), fill=WHITE, anchor="mm")
        put(im, 8.9 + i * .55, 11.2, 810 + i * 145)
    put(badge("2"), 11.2, 17.2, 330); put(box("REGISTER YOUR CONTRACT", 70, INK, WHITE), 12.1, 14.45, 560); put(fit(["It is now a MUST"], 104, GOLD), 13.0, 14.45, 720)
    put(box("NOT REGISTERED?", 106), 14.45, 17.2, 560); put(fit(["You can't claim", "rent or compensation"], 100, WHITE), 15.5, 17.2, 750)
    put(badge("3"), 17.2, 23.6, 330); put(box("JUDGES", 150, INK, WHITE), 18.1, 21.15, 560); put(fit(["hear every rent case"], 90, WHITE), 19.4, 21.15, 730); put(fit(["From 1 January 2027"], 78, GOLD), 18.3, 21.15, 850)
    put(box("15 DAYS", 170), 21.15, 23.6, 580); put(fit(["to appeal"], 100, WHITE), 21.6, 23.6, 750); put(fit(["Eviction cases, or claims", "over AED 100,000"], 66, GOLD), 21.8, 23.6, 890)
    put(box("CHECK YOUR", 120, INK, WHITE), 23.6, 25.45, 640); put(box("CONTRACT TODAY", 104), 23.8, 25.45, 800)
    put(box("SEND THIS", 150, INK, GOLD), 25.45, 27.35, 640); put(fit(["to someone who rents"], 92, WHITE), 25.8, 27.35, 820)
    put(fit(["Tired of notices?"], 100, WHITE), 27.35, 29.3, 1300); put(box("OWN YOUR HOME", 108, INK, GOLD), 29.3, 30.75, 1300)
    put(fit(["Law 31 of 2026. Starts when published", "in the Official Gazette."], 42, WHITE, 960), 4.3, 17.2, 1310); put(fit(["Law 25 of 2026, Rental Disputes Center"], 42, WHITE, 1000), 17.3, 23.6, 1330)
    put(fit(["Sources: Gulf News, Khaleej Times. Not legal advice."], 40, WHITE, 960), 4.3, 23.6, 1405)
    L.append(message_cta(30.78)); v = load(os.path.join(A, "vo_law.mp3")); V.voice = lambda *_: v
    V.build("law", "8_Dubai_New_Rent_Law.mp4", T, None, None, [
        vclip(S(30841197), 1, 4.2), vclip(S(7918627), 1, 3.35), vclip(BHP("v_7646764.mp4"), 1, 3.65, cx=.45), vclip(S(8440326), 8, 3.25, cx=.55), vclip(S(8440326), 15, 2.75, cx=.4), vclip(S(5636977), 1, 6.4, cx=.42),
        vclip(S(29586631), 1, 1.85), vclip(S(35027116), 4, 1.9, cx=.62), vclip(S(7646757), .8, 1.95, cx=.55), vclip(S(10614138), 1, 1.45), vclip(S(10964524), 1, 4.6)],
        L, [8.9, 9.45, 10.0, 12.1, 29.3], [], (0.05, 3.42, 4.25, 14.5, 21.2, 30.78), 108, 91)
if __name__ == "__main__": main()
