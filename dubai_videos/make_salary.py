"""What home can your salary buy in the UAE? Run: python3 make_salary.py
Maths: 50% of salary for the loan, 25 years, tested at 6.5%, 20% down, then rounded down. See CAPTIONS_salary.md."""
import make_viral3 as V
from make_viral3 import *
from make_safe import box

def note(amount):
    """Phone notification, no bank named."""
    im = Image.new("RGBA", (960, 230)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 959, 229), 50, fill=(245, 246, 250, 250)); d.rounded_rectangle((38, 50, 168, 180), 34, fill=(30, 160, 90, 255))
    d.text((103, 115), "AED", font=K.F(48), fill=WHITE, anchor="mm")
    d.text((205, 78), "Salary received", font=K.F(46), fill=(90, 96, 110), anchor="lm"); d.text((205, 152), amount, font=K.F(80), fill=INK, anchor="lm")
    d.text((920, 78), "now", font=K.F(36), fill=(140, 146, 158), anchor="rm"); return im

def main():
    T, L = 23.6, []
    def put(lay, a, b, y, x=CX): L.append(lambda img, t: show(img, lay, x, y, t, a if a > 0 else -1) if a <= t < b else None)
    def drop(lay, a, b, y):                       # notification slides in from the top
        def f(img, t):
            if a <= t < b:
                k = 1 if a <= 0 else ease(min(1, (t - a) / .28)); yy = int(-240 + (y + 125) * k); img.alpha_composite(lay, (60, max(0, yy))) if yy >= 0 else img.alpha_composite(lay.crop((0, -yy, 960, 230)), (60, 0))
        L.append(f)
    # hook
    drop(note("AED ? ? ?"), 0, 2.95, 430); put(box("WHAT HOME CAN", 120, INK, WHITE), 0, 2.95, 800); put(box("YOUR SALARY BUY?", 125), 0, 2.95, 950)
    # three salaries: start, price word, end, price, down payment
    for a, h, e, sal, price, cash in [(2.95, 5.7, 7.35, "10,000", 900, "180,000"), (7.35, 8.7, 10.45, "20,000", 1800, "360,000"), (10.45, 11.85, 13.6, "40,000", 3600, "720,000")]:
        drop(note(f"AED {sal}"), a, e, 430); put(box("YOU CAN BUY UP TO", 88, INK, WHITE), h - 1.0 if a < 3 else h - .4, e, 760)
        def num(img, t, h=h, e=e, p=price):
            if h <= t < e:
                v = p * ease(min(1, (t - h) / .55)); s = f"{v:.0f}K" if p < 1000 else f"{v / 1000:.1f}M"
                show(img, fit([s], 330, GOLD), CX, 970, t, h)
        L.append(num); put(box(f"Cash needed: about AED {cash} + fees", 46, WHITE, (14, 18, 28)), h + .45, e, 1190)
    put(box("CASH YOU NEED", 110, INK, WHITE), 13.6, 16.75, 560); put(fit(["20%"], 360, GOLD), 14.5, 16.75, 800); put(box("+ FEES", 130), 15.9, 16.75, 1050)
    put(text_img(["Estimate for a first home, expat, no other loans, 25 years."], 32, WHITE, b"SemiBold"), 2.95, 16.75, 1340)
    put(text_img(["The bank makes the final decision."], 32, WHITE, b"SemiBold"), 2.95, 16.75, 1390)
    put(box("WANT TO KNOW", 120, INK, WHITE), 16.75, 18.1, 720); put(box("YOUR NUMBER?", 130), 17.25, 18.1, 880)
    L.append(message_cta(18.1, "your salary", sub=1.5)); put(box("SEND TO SOMEONE PAYING RENT", 74), 20.9, T, 1440)
    v = load(os.path.join(A, "vo_salary.mp3")); V.voice = lambda *_: v
    V.build("salary", "22_What_Home_Can_Your_Salary_Buy.mp4", T, None, None, [
        vclip(S(14918326), 0, 2.95, cx=.5), vclip(S(7533207), 1, 4.4, cx=.6), vclip(S(30841197), 1, 3.1), vclip(S(11630726), 2, 3.15, cx=.5),
        vclip(S(7646757), .5, 3.15, cx=.55), vclip(S(7348159), 2, 1.35), vclip(S(10964524), 1, 5.6)],
        L, [.05, 2.95, 7.35, 10.45], [5.7, 8.7, 11.85, 14.5], (.05, 2.95, 7.35, 10.45, 11.85, 13.6, 18.1), 116, 104)

if __name__ == "__main__": main()
