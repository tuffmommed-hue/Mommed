"""Fictional website design concepts drawn for the BuildForBrandsCo reel.

Every business here (Brightline Auto Care, Bloom Bowls, Maison Lune, Glow Studio) is made up,
shown only as a design concept - not a client project. Photos are Pexels stock.
Desktop viewports are 1440x900, mobile screens 780x1688 (390x844 @2x).
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(HERE, "assets", "photos")
FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def F(name, size):
    k = (name, int(size))
    if k not in _fc:
        path = name if name.startswith("/") else FD + name + ".otf"
        _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

DW, DH = 1440, 900       # desktop viewport
MW, MH = 780, 1688       # mobile screen

_img = {}
def photo(name):
    if name not in _img: _img[name] = Image.open(os.path.join(PH, name + ".jpg")).convert("RGB")
    return _img[name]

def cover(im, w, h, cx=0.5, cy=0.5):
    """crop-to-fill"""
    iw, ih = im.size; s = max(w / iw, h / ih); cw, ch = w / s, h / s
    x0 = min(max(cx * iw - cw / 2, 0), iw - cw); y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
    return im.resize((w, h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))

def grad_h(w, h, c0, c1, a0=255, a1=0):
    """horizontal RGBA gradient"""
    x = np.linspace(0, 1, w)[None, :, None]
    rgb = np.array(c0)[None, None] * (1 - x) + np.array(c1)[None, None] * x
    a = (a0 * (1 - x) + a1 * x)
    arr = np.concatenate([np.repeat(rgb, h, 0), np.repeat(a, h, 0)], 2)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")

def rr(d, box, r, **kw): d.rounded_rectangle(box, r, **kw)

def button(d, x, y, label, font, fill, color=(255, 255, 255), pad=(34, 18), r=None, outline=None, w=None):
    tw = d.textlength(label, font=font); bw = w or tw + 2 * pad[0]; bh = font.size + 2 * pad[1]
    rr(d, [x, y, x + bw, y + bh], r if r is not None else bh // 2, fill=fill, outline=outline, width=2 if outline else 0)
    d.text((x + bw / 2, y + bh / 2), label, font=font, fill=color, anchor="mm")
    return (x, y, x + bw, y + bh)

# =========================================================== 1. the "before" site
def old_site():
    im = Image.new("RGB", (DW, DH), (214, 214, 210)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, DW, 120], fill=(250, 232, 110)); d.rectangle([0, 118, DW, 124], fill=(160, 0, 0))
    d.text((DW / 2, 52), "WELCOME TO BRIGHTLINE AUTO CARE!!!", font=F(SERIF_B, 50), fill=(190, 0, 0), anchor="mm")
    d.text((DW / 2, 98), "*** Best Prices In Town *** Call Now *** Open 7 Days ***", font=F(SERIF, 21), fill=(0, 0, 160), anchor="mm")
    nav = "Home | About Us | Services | Our Services | Prices | Contact | Contact Us | Links | FAQ | Gallery | News"
    d.text((DW / 2, 146), nav, font=F(SERIF, 20), fill=(0, 0, 210), anchor="mm")
    d.line([(150, 158), (1290, 158)], fill=(0, 0, 210), width=1)
    # sidebar
    d.rectangle([16, 180, 270, 880], fill=(190, 190, 186), outline=(120, 120, 120))
    for k, s in enumerate(["Main Page", "Car Wash", "Oil Change", "Tyres", "Polish", "Special Offer!!", "Hours",
                           "Directions", "Email Us", "Guestbook", "Site Map"]):
        d.text((30, 196 + k * 30), "> " + s, font=F(SERIF, 19), fill=(0, 0, 200))
    d.text((30, 560), "Visitors: 004213", font=F(SERIF_B, 18), fill=(0, 0, 0))
    d.text((30, 590), "Last updated: 03/2011", font=F(SERIF, 16), fill=(60, 60, 60))
    # tiny pixelated photo
    pic = cover(photo("car"), 1920, 1200, 0.5, 0.70).resize((90, 56)).resize((300, 188), Image.NEAREST)
    im.paste(pic, (300, 190)); d.rectangle([298, 188, 601, 379], outline=(0, 0, 0), width=2)
    txt = ("We are a family business offering car washing, polishing and general servicing for all makes and "
           "models. Please call us for prices because our prices change often. We also do tyres and oil change. "
           "Our team has many years of experience and we always try our best. Please visit our shop or send us "
           "an email and we will reply when we can. Click on the links on the left to see more pages about our "
           "services. Thank you for visiting our website and please come again soon. Special offer this month "
           "only, ask at the counter for details. Opening hours are listed on the Hours page.")
    f = F(SERIF, 17); words = txt.split(); lines = []; cur = ""
    for w in words:
        if d.textlength(cur + " " + w, font=f) > 790: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur)
    for k, ln in enumerate(lines * 2): d.text((620, 192 + k * 19), ln, font=f, fill=(20, 20, 20))
    d.text((300, 410), "OUR SERVICES:", font=F(SERIF_B, 24), fill=(160, 0, 0))
    for k, s in enumerate(["Car wash - call for price", "Polish - call for price", "Oil change - call for price",
                           "Tyres - call for price", "Interior clean - call for price"]):
        d.text((320, 448 + k * 26), "• " + s, font=F(SERIF, 19), fill=(20, 20, 20))
    d.rectangle([300, 600, 1420, 880], fill=(230, 230, 226), outline=(120, 120, 120))
    d.text((320, 615), "CONTACT US: please email or call during opening hours", font=F(SERIF, 19), fill=(0, 0, 0))
    for k in range(5):
        d.rectangle([320, 650 + k * 42, 900, 680 + k * 42], fill=(255, 255, 255), outline=(90, 90, 90))
    d.rectangle([920, 818, 1040, 848], fill=(200, 200, 200), outline=(60, 60, 60))
    d.text((980, 833), "Submit", font=F(SERIF, 17), fill=(0, 0, 0), anchor="mm")
    return im

# =========================================================== 2. Brightline redesigned (premium automotive)
INK = (12, 13, 16); BLUE = (40, 120, 255)
def auto_desktop():
    H = 2100; im = Image.new("RGB", (DW, H), INK); d = ImageDraw.Draw(im)
    hero = ImageEnhance.Brightness(cover(photo("car"), DW, 900, 0.5, 0.70)).enhance(0.95)
    im.paste(hero, (0, 0)); g = grad_h(DW, 900, INK, INK, 250, 0); im.paste(g, (0, 0), g)
    d.text((80, 44), "BRIGHTLINE", font=F("InterDisplay-Black", 30), fill="white", anchor="lm")
    for k, s in enumerate(["Services", "Packages", "Gallery", "Contact"]):
        d.text((640 + k * 150, 44), s, font=F("Inter-Medium", 21), fill=(200, 205, 215), anchor="lm")
    button(d, 1180, 20, "Book a Service", F("Inter-SemiBold", 20), BLUE, pad=(26, 14))
    d.text((80, 250), "PREMIUM CAR CARE", font=F("Inter-SemiBold", 20), fill=BLUE)
    d.text((80, 290), "Every car deserves", font=F("InterDisplay-Bold", 84), fill="white")
    d.text((80, 385), "to look its best.", font=F("InterDisplay-Bold", 84), fill="white")
    d.text((80, 505), "Detailing, ceramic coating and servicing,", font=F("Inter-Regular", 26), fill=(185, 190, 200))
    d.text((80, 542), "handled with care.", font=F("Inter-Regular", 26), fill=(185, 190, 200))
    button(d, 80, 620, "Book a Service", F("Inter-SemiBold", 22), BLUE)
    button(d, 330, 620, "View Packages", F("Inter-SemiBold", 22), None, outline=(255, 255, 255))
    d.text((80, 990), "Our services", font=F("InterDisplay-Bold", 56), fill="white")
    cards = [("Full Detailing", "Inside and out, by hand.", "From AED 349"), ("Ceramic Coating", "Long-lasting gloss and protection.", "From AED 1,499"),
             ("Interior Deep Clean", "Seats, carpets and trims refreshed.", "From AED 249")]
    for k, (a, b, c) in enumerate(cards):
        x = 80 + k * 440; rr(d, [x, 1090, x + 410, 1520], 26, fill=(24, 26, 32))
        crop = cover(photo("car"), 410, 220, 0.25 + 0.25 * k, 0.6 + 0.08 * k); m = Image.new("L", (410, 220), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, 410, 260], 26, fill=255); im.paste(crop, (x, 1090), m)
        d.text((x + 30, 1340), a, font=F("Inter-Bold", 30), fill="white")
        d.text((x + 30, 1385), b, font=F("Inter-Regular", 21), fill=(160, 165, 175))
        d.text((x + 30, 1450), c, font=F("Inter-SemiBold", 22), fill=BLUE)
    rr(d, [80, 1620, DW - 80, 1900], 30, fill=BLUE)
    d.text((140, 1700), "Ready when you are.", font=F("InterDisplay-Bold", 54), fill="white")
    d.text((140, 1775), "Send a quick WhatsApp enquiry and we will get back to you.", font=F("Inter-Regular", 24), fill=(225, 235, 255))
    button(d, 1010, 1720, "Message us", F("Inter-SemiBold", 24), "white", color=BLUE)
    return im

def auto_mobile():
    H = 3000; im = Image.new("RGB", (MW, H), INK); d = ImageDraw.Draw(im)
    hero = cover(photo("car"), MW, 1300, 0.5, 0.68); im.paste(hero, (0, 0))
    g = Image.new("L", (1, 1300)); g.putdata([int(255 * max(0, (y - 500) / 800) ** 1.2) for y in range(1300)])
    im.paste(Image.new("RGB", (MW, 1300), INK), (0, 0), g.resize((MW, 1300)))
    top = Image.new("L", (1, 300)); top.putdata([int(200 * (1 - y / 300)) for y in range(300)])
    im.paste(Image.new("RGB", (MW, 300), INK), (0, 0), top.resize((MW, 300)))
    d.text((50, 150), "BRIGHTLINE", font=F("InterDisplay-Black", 38), fill="white", anchor="lm")
    for k in range(3): rr(d, [680, 134 + k * 14, 730, 140 + k * 14], 3, fill="white")
    d.text((50, 980), "Every car deserves", font=F("InterDisplay-Bold", 64), fill="white")
    d.text((50, 1055), "to look its best.", font=F("InterDisplay-Bold", 64), fill="white")
    d.text((50, 1150), "Detailing, coating and servicing.", font=F("Inter-Regular", 30), fill=(185, 190, 200))
    button(d, 50, 1230, "Book a Service", F("Inter-SemiBold", 32), BLUE, w=680)
    button(d, 50, 1350, "View Packages", F("Inter-SemiBold", 32), None, outline=(255, 255, 255), w=680)
    d.text((50, 1540), "Our services", font=F("InterDisplay-Bold", 52), fill="white")
    for k, (a, c) in enumerate([("Full Detailing", "From AED 349"), ("Ceramic Coating", "From AED 1,499"), ("Interior Deep Clean", "From AED 249")]):
        y = 1640 + k * 300; rr(d, [50, y, 730, y + 260], 30, fill=(24, 26, 32))
        crop = cover(photo("car"), 220, 220, 0.3 + 0.2 * k, 0.65); m = Image.new("L", (220, 220), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, 220, 220], 22, fill=255); im.paste(crop, (70, y + 20), m)
        d.text((320, y + 85), a, font=F("Inter-Bold", 34), fill="white")
        d.text((320, y + 145), c, font=F("Inter-SemiBold", 28), fill=BLUE)
    return im

# =========================================================== 3. Bloom Bowls (colourful product site, animated)
CREAM = (255, 246, 236); CORAL = (255, 106, 77); LEAF = (40, 150, 90)
BOWLS = [(435, 1152, 430), (1459, 1056, 455), (736, 2195, 505)]  # centres/radii in bowls.jpg
_bowl = {}
def bowl(k, size):
    key = (k, size)
    if key not in _bowl:
        cx, cy, r = BOWLS[k]
        c = photo("bowls").crop((cx - r, cy - r, cx + r, cy + r)).resize((size, size), Image.LANCZOS)
        m = Image.new("L", (size * 4, size * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, size * 4, size * 4], fill=255)
        c.putalpha(m.resize((size, size), Image.LANCZOS)); _bowl[key] = c
    return _bowl[key]

def bloom_desktop(t, scroll=0):
    im = Image.new("RGB", (DW, DH), CREAM); d = ImageDraw.Draw(im)
    d.ellipse([820, -260, 1700, 620], fill=(255, 222, 200)); d.ellipse([1000, 420, 1560, 980], fill=(214, 240, 220))
    d.text((80, 48), "bloom.", font=F("InterDisplay-Black", 40), fill=CORAL, anchor="lm")
    for k, s in enumerate(["Menu", "Subscriptions", "About", "Contact"]):
        d.text((520 + k * 175 + (25 if k > 1 else 0) + (25 if k > 2 else 0), 48), s, font=F("Inter-Medium", 21), fill=(70, 50, 40), anchor="lm")
    button(d, 1210, 24, "Order now", F("Inter-SemiBold", 20), CORAL, pad=(26, 14))
    y0 = 230 - scroll
    d.text((80, y0), "FRESH EVERY MORNING", font=F("Inter-SemiBold", 20), fill=LEAF)
    d.text((80, y0 + 40), "Bowls that taste", font=F("InterDisplay-Black", 86), fill=(40, 26, 20))
    d.text((80, y0 + 135), "as good as they look.", font=F("InterDisplay-Black", 86), fill=CORAL)
    d.text((80, y0 + 255), "Smoothie bowls made to order, packed with real fruit.", font=F("Inter-Regular", 26), fill=(110, 90, 80))
    button(d, 80, y0 + 330, "Order now", F("Inter-SemiBold", 22), CORAL)
    button(d, 290, y0 + 330, "See the menu", F("Inter-SemiBold", 22), None, color=(40, 26, 20), outline=(40, 26, 20))
    # floating, slowly spinning bowls (product animation)
    for k, (bx, by, sz, ph) in enumerate([(1000, 150, 430, 0.0), (1210, 520, 260, 1.7), (870, 560, 220, 3.1)]):
        b = bowl(k, sz).rotate(t * 18 * (1 if k != 1 else -1) + ph * 30, resample=Image.BICUBIC)
        fy = by + 14 * math.sin(t * 2.2 + ph) - scroll * 0.6
        sh = Image.new("RGBA", (sz + 80, sz + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([40, 70, sz + 40, sz + 70], fill=(120, 60, 30, 70))
        sh = sh.filter(ImageFilter.GaussianBlur(18)); im.paste(sh, (int(bx - 40), int(fy - 40)), sh)
        im.paste(b, (int(bx), int(fy)), b)
    return im

# =========================================================== 4. Maison Lune (online shop)
BLUSH = (250, 238, 236); PLUM = (60, 30, 40)
def bottle(w, h, body, cap, label):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, [w * 0.42, 0, w * 0.58, h * 0.22], 10, fill=cap)
    rr(d, [w * 0.30, h * 0.18, w * 0.70, h * 0.30], 8, fill=(40, 40, 40))
    rr(d, [w * 0.12, h * 0.28, w * 0.88, h], 36, fill=body)
    rr(d, [w * 0.22, h * 0.52, w * 0.78, h * 0.80], 8, fill=(255, 255, 255, 230))
    d.text((w / 2, h * 0.62), "MAISON", font=F("Inter-SemiBold", int(w * 0.09)), fill=PLUM, anchor="mm")
    d.text((w / 2, h * 0.71), label, font=F("Inter-Regular", int(w * 0.075)), fill=PLUM, anchor="mm")
    sheen = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sheen).rounded_rectangle([w * 0.18, h * 0.32, w * 0.28, h * 0.95], 20, fill=(255, 255, 255, 70))
    im.alpha_composite(sheen); return im

PRODUCTS = [("Glow Serum", "AED 120", (230, 160, 120), (200, 170, 120)), ("Hydra Cream", "AED 95", (240, 210, 215), (220, 190, 160)),
            ("Night Oil", "AED 140", (120, 60, 70), (200, 170, 120)), ("Clean Gel", "AED 70", (200, 225, 230), (200, 200, 200))]
def lune_desktop(hover=0.0, scroll=0):
    H = 1800; im = Image.new("RGB", (DW, H), (255, 252, 250)); d = ImageDraw.Draw(im)
    d.text((DW / 2, 48), "M A I S O N   L U N E", font=F(SERIF, 30), fill=PLUM, anchor="mm")
    for k, s in enumerate(["Shop", "Skincare", "Sets"]): d.text((80 + k * 120, 48), s, font=F("Inter-Medium", 20), fill=PLUM, anchor="lm")
    d.text((1240, 48), "Cart (0)", font=F("Inter-Medium", 20), fill=PLUM, anchor="lm")
    rr(d, [60, 100, DW - 60, 600], 28, fill=BLUSH)
    ser = cover(photo("serum"), 640, 500, 0.5, 0.45); m = Image.new("L", (640, 500), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 680, 500], 28, fill=255)
    im.paste(ser, (DW - 60 - 640, 100), m)
    d.text((120, 220), "Skincare,", font=F(SERIF, 86), fill=PLUM); d.text((120, 315), "simplified.", font=F(SERIF, 86), fill=PLUM)
    d.text((120, 435), "Clean formulas for every skin type.", font=F("Inter-Regular", 24), fill=(120, 90, 95))
    button(d, 120, 490, "Shop the collection", F("Inter-SemiBold", 21), PLUM, r=8)
    d.text((80, 680), "Best sellers", font=F(SERIF, 48), fill=PLUM)
    for k, (n, p, body, cap) in enumerate(PRODUCTS):
        x = 80 + k * 330; lift = int(18 * hover) if k == 1 else 0; y = 760 - lift
        if k == 1 and hover > 0:
            sh = Image.new("RGBA", (330, 520), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([20, 40, 310, 500], 24, fill=(60, 30, 40, int(60 * hover)))
            sh = sh.filter(ImageFilter.GaussianBlur(20)); im.paste(sh, (x - 20, y - 10), sh)
        rr(d, [x, y, x + 300, y + 470], 22, fill=(248, 241, 239))
        b = bottle(170, 260, body, cap, n.split()[0].upper()); im.paste(b, (x + 65, y + 40), b)
        d.text((x + 24, y + 335), n, font=F("Inter-SemiBold", 24), fill=PLUM)
        d.text((x + 24, y + 372), p, font=F("Inter-Regular", 21), fill=(120, 90, 95))
        on = k == 1 and hover > 0.5
        button(d, x + 24, y + 408, "Add to cart", F("Inter-SemiBold", 18), BLUE if on else PLUM, pad=(20, 10), r=8)
    return im.crop((0, scroll, DW, scroll + DH))

# =========================================================== 5. Glow Studio (salon): desktop home + wireframe, mobile booking flow
SAGE = (233, 238, 232); DARK = (24, 32, 28); GREEN = (37, 170, 95)
def glow_desktop():
    im = Image.new("RGB", (DW, DH), (250, 249, 246)); d = ImageDraw.Draw(im)
    d.text((80, 48), "GLOW STUDIO", font=F("InterDisplay-Black", 30), fill=DARK, anchor="lm")
    for k, s in enumerate(["Services", "Prices", "Gallery", "Contact"]): d.text((620 + k * 140, 48), s, font=F("Inter-Medium", 21), fill=(80, 90, 85), anchor="lm")
    button(d, 1180, 24, "Book now", F("Inter-SemiBold", 20), DARK, pad=(30, 14))
    ph = cover(photo("facial"), 600, 640, 0.62, 0.45); m = Image.new("L", (600, 640), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 600, 640], 40, fill=255)
    im.paste(ph, (760, 120), m)
    d.text((80, 190), "SKIN · HAIR · NAILS", font=F("Inter-SemiBold", 20), fill=GREEN)
    d.text((80, 230), "Feel your best.", font=F("InterDisplay-Bold", 78), fill=DARK)
    d.text((80, 325), "Book in seconds.", font=F("InterDisplay-Bold", 78), fill=DARK)
    d.text((80, 445), "Choose a treatment and send a booking", font=F("Inter-Regular", 26), fill=(100, 110, 105))
    d.text((80, 482), "request on WhatsApp.", font=F("Inter-Regular", 26), fill=(100, 110, 105))
    button(d, 80, 560, "Book on WhatsApp", F("Inter-SemiBold", 22), GREEN)
    button(d, 370, 560, "View services", F("Inter-SemiBold", 22), None, color=DARK, outline=DARK)
    for k, (a, b) in enumerate([("Signature Facial", "60 min"), ("Hair Styling", "45 min"), ("Brow Shaping", "30 min")]):
        x = 80 + k * 210; rr(d, [x, 680, x + 195, 800], 18, fill=SAGE)
        d.text((x + 18, 712), a, font=F("Inter-SemiBold", 18), fill=DARK); d.text((x + 18, 750), b, font=F("Inter-Regular", 17), fill=(100, 110, 105))
    return im

def glow_wireframe(p):
    """the same layout as boxes and lines, drawn in progressively (p 0..1)"""
    im = Image.new("RGB", (DW, DH), (246, 247, 250)); d = ImageDraw.Draw(im)
    for x in range(0, DW, 40): d.line([(x, 0), (x, DH)], fill=(234, 236, 242))
    for y in range(0, DH, 40): d.line([(0, y), (DW, y)], fill=(234, 236, 242))
    L = (150, 160, 180); B = (40, 120, 255)
    els = [("box", [60, 20, DW - 60, 80]), ("bar", [80, 40, 280, 60]), ("bar", [620, 42, 1150, 56]), ("pill", [1180, 28, 1360, 72]),
           ("img", [760, 120, 1360, 760]), ("bar", [80, 192, 330, 212]), ("bigbar", [80, 240, 620, 300]), ("bigbar", [80, 335, 660, 395]),
           ("bar", [80, 450, 560, 470]), ("bar", [80, 487, 380, 507]), ("pill", [80, 560, 340, 626]), ("pillo", [370, 560, 600, 626]),
           ("box", [80, 680, 275, 800]), ("box", [290, 680, 485, 800]), ("box", [500, 680, 695, 800])]
    n = len(els)
    for k, (kind, b) in enumerate(els):
        q = min(1, max(0, p * (n + 2) - k))
        if q <= 0: continue
        x0, y0, x1, y1 = b; x1q = x0 + (x1 - x0) * q
        if kind == "img":
            d.rounded_rectangle([x0, y0, x0 + (x1 - x0) * q, y1], 30, outline=L, width=4)
            if q >= 1: d.line([(x0, y0), (x1, y1)], fill=L, width=3); d.line([(x0, y1), (x1, y0)], fill=L, width=3)
        elif kind in ("bar", "bigbar"): d.rounded_rectangle([x0, y0, x1q, y1], 8, fill=(205, 210, 222))
        elif kind == "pill": d.rounded_rectangle([x0, y0, x1q, y1], 33, fill=B)
        elif kind == "pillo": d.rounded_rectangle([x0, y0, x1q, y1], 33, outline=B, width=4)
        else: d.rounded_rectangle([x0, y0, x1q, y1], 16, outline=L, width=3)
    return im

def status_bar(d, dark=True):
    c = (20, 20, 20) if dark else (255, 255, 255)
    d.text((80, 62), "9:41", font=F("Inter-SemiBold", 32), fill=c, anchor="lm")
    for k in range(4): d.rectangle([600 + k * 14, 70 - k * 6, 610 + k * 14, 76], fill=c)
    rr(d, [672, 52, 730, 76], 7, outline=c, width=3); rr(d, [677, 57, 715, 71], 3, fill=c)

SERVICES = [("Signature Facial", "60 min", "AED 250"), ("Hair Styling", "45 min", "AED 180"), ("Brow Shaping", "30 min", "AED 90"), ("Gel Manicure", "40 min", "AED 120")]
DATES = [("Wed", "17"), ("Thu", "18"), ("Fri", "19"), ("Sat", "20")]
def glow_mobile(sel=-1, sel_p=1.0, date=-1, date_p=1.0, scroll=0, menu=0.0, contact_pulse=0.0):
    im = Image.new("RGB", (MW, MH), (250, 249, 246)); d = ImageDraw.Draw(im)
    y = 130 - scroll
    d.text((50, y + 20), "GLOW STUDIO", font=F("InterDisplay-Black", 36), fill=DARK, anchor="lm")
    for k in range(3): rr(d, [680, y + 4 + k * 14, 730, y + 10 + k * 14], 3, fill=DARK)
    d.text((50, y + 110), "Book a treatment", font=F("InterDisplay-Bold", 58), fill=DARK)
    d.text((50, y + 190), "1. Choose a service", font=F("Inter-SemiBold", 30), fill=(100, 110, 105))
    for k, (a, b, c) in enumerate(SERVICES):
        yy = y + 250 + k * 150; on = k == sel; q = sel_p if on else 0
        fill = tuple(int(255 * (1 - q) + v * q) for v in (232, 241, 255)); out = tuple(int(225 * (1 - q) + v * q) for v in BLUE)
        rr(d, [50, yy, 730, yy + 130], 26, fill=fill, outline=out, width=3)
        d.text((90, yy + 45), a, font=F("Inter-SemiBold", 32), fill=DARK, anchor="lm")
        d.text((90, yy + 90), b + "  ·  " + c, font=F("Inter-Regular", 26), fill=(110, 120, 115), anchor="lm")
        cx = 680; rr(d, [cx - 22, yy + 43, cx + 22, yy + 87], 22, outline=BLUE if on else (190, 195, 192), width=3, fill=BLUE if q > 0.5 else None)
        if q > 0.5: d.line([(cx - 10, yy + 66), (cx - 2, yy + 75), (cx + 12, yy + 56)], fill="white", width=5)
    yd = y + 880
    d.text((50, yd), "2. Preferred date", font=F("Inter-SemiBold", 30), fill=(100, 110, 105))
    for k, (a, b) in enumerate(DATES):
        x = 50 + k * 172; on = k == date; q = date_p if on else 0
        fill = tuple(int(v0 * (1 - q) + v1 * q) for v0, v1 in zip((238, 240, 237), BLUE))
        rr(d, [x, yd + 60, x + 152, yd + 220], 26, fill=fill)
        col = (255, 255, 255) if q > 0.5 else DARK
        d.text((x + 76, yd + 105), a, font=F("Inter-Medium", 26), fill=col, anchor="mm"); d.text((x + 76, yd + 165), b, font=F("InterDisplay-Bold", 48), fill=col, anchor="mm")
    d.text((50, yd + 290), "Preferred time: 4:00 PM", font=F("Inter-Medium", 28), fill=(100, 110, 105))
    status_bar(d)
    # sticky booking button
    rr(d, [0, MH - 220, MW, MH], 0, fill=(250, 249, 246)); d.line([(0, MH - 220), (MW, MH - 220)], fill=(230, 232, 228), width=2)
    bt = button(d, 50, MH - 190, "Request booking on WhatsApp", F("Inter-SemiBold", 30), GREEN, w=680)
    rr(d, [290, MH - 30, 490, MH - 20], 5, fill=(30, 30, 30))
    if menu > 0:  # mobile navigation slides in
        ov = Image.new("RGBA", (MW, MH), (0, 0, 0, int(110 * menu))); im.paste(ov, (0, 0), ov)
        pw = 620; x0 = int(MW - pw * menu)
        d.rectangle([x0, 0, MW, MH], fill=(255, 255, 255))
        d.line([(x0 + 600 - 20, 120), (x0 + 600 + 20, 160)], fill=DARK, width=5); d.line([(x0 + 600 - 20, 160), (x0 + 600 + 20, 120)], fill=DARK, width=5)
        for k, s in enumerate(["Home", "Services", "Prices", "Gallery", "Contact"]):
            d.text((x0 + 60, 290 + k * 110), s, font=F("InterDisplay-Bold", 50), fill=DARK, anchor="lm")
        pr = 1 + 0.06 * contact_pulse
        bw, bh = 500 * pr, 110 * pr; cx, cy = x0 + 60 + 250, 960
        rr(d, [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], int(bh / 2), fill=BLUE)
        d.text((cx, cy), "Contact us", font=F("Inter-SemiBold", int(34 * pr)), fill="white", anchor="mm")
        d.text((x0 + 60, 1080), "Call  ·  WhatsApp  ·  Email", font=F("Inter-Regular", 28), fill=(110, 120, 115))
        for k, s in enumerate(["Instagram", "Facebook", "TikTok"]):
            rr(d, [x0 + 60 + k * 175, 1150, x0 + 220 + k * 175, 1210], 30, outline=(200, 205, 202), width=2)
            d.text((x0 + 140 + k * 175, 1180), s, font=F("Inter-Medium", 22), fill=DARK, anchor="mm")
    return im

CHAT_MSG = ["Hi Glow Studio! I'd like to request", "a Signature Facial on Thu 18 Dec", "at 4:00 PM. Is this time available?"]
def chat_screen(type_p=1.0):
    """a generic chat app opened with the pre-filled enquiry (not sent - nothing is confirmed)"""
    im = Image.new("RGB", (MW, MH), (236, 229, 221)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(2)
    for _ in range(60):
        x, y, s = rng.uniform(0, MW), rng.uniform(200, MH - 300), rng.uniform(8, 20)
        d.ellipse([x, y, x + s, y + s], outline=(225, 216, 205), width=2)
    d.rectangle([0, 0, MW, 220], fill=(18, 110, 90)); status_bar(d, dark=False)
    d.text((70, 160), "<", font=F("Inter-Medium", 44), fill="white", anchor="mm")
    d.ellipse([110, 125, 180, 195], fill=(220, 235, 228)); d.text((145, 160), "GS", font=F("Inter-Bold", 26), fill=(18, 110, 90), anchor="mm")
    d.text((200, 145), "Glow Studio", font=F("Inter-SemiBold", 32), fill="white", anchor="lm")
    d.text((200, 182), "Business account", font=F("Inter-Regular", 22), fill=(200, 235, 225), anchor="lm")
    rr(d, [190, 300, 590, 350], 14, fill=(255, 246, 210)); d.text((390, 325), "Messages to this business", font=F("Inter-Regular", 21), fill=(110, 100, 80), anchor="mm")
    # input field with the pre-filled text
    rr(d, [30, MH - 330, 640, MH - 110], 40, fill="white")
    full = " ".join(CHAT_MSG); n = int(len(full) * type_p); shown = full[:n]; lines = []; cur = ""
    for w in shown.split(" "):
        if d.textlength((cur + " " + w).strip(), font=F("Inter-Regular", 29)) > 560: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur)
    for k, ln in enumerate(lines[:4]): d.text((60, MH - 305 + k * 44), ln, font=F("Inter-Regular", 29), fill=(25, 25, 25))
    d.ellipse([655, MH - 205, 750, MH - 110], fill=(18, 140, 110))
    d.polygon([(682, MH - 178), (728, MH - 158), (682, MH - 136), (690, MH - 158)], fill="white")
    rr(d, [290, MH - 30, 490, MH - 20], 5, fill=(30, 30, 30))
    return im

def bloom_mobile(t):
    im = Image.new("RGB", (MW, MH), CREAM); d = ImageDraw.Draw(im)
    d.ellipse([200, 200, 1100, 1100], fill=(255, 222, 200))
    status_bar(d); d.text((50, 160), "bloom.", font=F("InterDisplay-Black", 46), fill=CORAL, anchor="lm")
    for k in range(3): rr(d, [680, 146 + k * 14, 730, 152 + k * 14], 3, fill=(40, 26, 20))
    b = bowl(0, 560).rotate(t * 18, resample=Image.BICUBIC); im.paste(b, (190, int(290 + 12 * math.sin(t * 2))), b)
    d.text((50, 960), "Bowls that taste", font=F("InterDisplay-Black", 62), fill=(40, 26, 20))
    d.text((50, 1035), "as good as they look.", font=F("InterDisplay-Black", 62), fill=CORAL)
    d.text((50, 1130), "Made to order with real fruit.", font=F("Inter-Regular", 30), fill=(110, 90, 80))
    button(d, 50, 1220, "Order now", F("Inter-SemiBold", 32), CORAL, w=680)
    button(d, 50, 1340, "See the menu", F("Inter-SemiBold", 32), None, color=(40, 26, 20), outline=(40, 26, 20), w=680)
    rr(d, [290, MH - 30, 490, MH - 20], 5, fill=(30, 30, 30))
    return im
