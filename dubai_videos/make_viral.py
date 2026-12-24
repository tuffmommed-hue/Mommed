"""Three lead-gen reels for BHP Properties, built from vidIQ outlier patterns (budget/price hook, skit-less direct hook,
'comment KEYWORD' CTA answered manually - no auto-reply). Voice: ElevenLabs Abhinav.
  python3 make_viral.py rent|visa|launch|all
"""
import os, sys
import numpy as np
from PIL import Image
import make_videos as M
from make_videos import *
BS = M.BST

def build(name, dur, shots, cuts, L, vo_file, impacts, bpm, seed, out, amb=None, end_t=None, extra=None, cta_end=None):
    T = lambda s, **k: tag(s if isinstance(s, list) else [s], k.get("size", 120), k.get("fill", WHITE))
    layers = [(T(*a, **k) if isinstance(a, tuple) else a, t0, t1, cy) for a, k, t0, t1, cy in [(x[0], x[1], x[2], x[3], x[4]) for x in L]] if False else None
    lay = []
    for txt, kw, t0, t1, cy in L: lay.append((txt if isinstance(txt, Image.Image) else T(txt, **kw), t0, t1, cy))
    small = tag([extra[0]], 40, WHITE, b"SemiBold") if extra else None
    def ov(img, t):
        img.alpha_composite(K.VIG)
        if t < end_t - 0.1: grad(img, False, 950, 190)
        for l, a, b, c in lay:
            if a <= t < b: show(img, l, W / 2, c, t, a, b, 34)
        if extra and extra[1] <= t < extra[2]: show(img, small, W / 2, 1830, t, extra[1], extra[2], 8)
        if t >= end_t:
            img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 40))); end_card(img, t, end_t + 0.05)
        cuts_flash(img, t, cuts)
    vo = load(os.path.join(A, vo_file))
    wav = mix_and_write(vo, 0.2, music(dur, bpm, cuts, impacts, end_drop=None, seed=seed), dur, amb=amb, amb_g=0.45 if amb is not None else 0, name=f"_{name}.wav")
    render(shots, ov, wav, dur, os.path.join(OUT, out), name)

def rent():
    S = lambda f: os.path.join(BS, f)
    shots = [vclip(S("v_6189268.mp4"), 0.5, 2.7), vclip(S("v_6189270.mp4"), 1.0, 2.6), vclip(S("v_7169446.mp4"), 3.0, 3.4),
             pic(S("p_19212098.jpg"), 3.0, cx=0.5, z0=1.0, z1=1.1), vclip(S("v_7646757.mp4"), 0.5, 2.2), vclip(S("v_12109183.mp4"), 1.0, 2.1)]
    # 0-2.7 | 2.7-5.3 | 5.3-8.7 | 8.7-11.7 | 11.7-13.9 | 13.9-16.0
    CUTS = (2.7, 5.3, 8.7, 11.7, 13.9)
    cy = 1100
    L = [(["PAYING RENT", "IN DUBAI?"], dict(size=140), 0.1, 2.65, 960),
         (["WHAT DO", "YOU OWN?"], dict(size=150, fill=GOLD), 2.75, 4.4, 960), ("NOTHING.", dict(size=170), 4.45, 5.3, 960),
         (["EVERY MONTH,", "GONE."], dict(size=130), 5.4, 8.6, cy),
         (["PAY IN", "INSTALMENTS"], dict(size=136, fill=GOLD), 8.8, 11.0, cy), (["WHILE IT'S", "BEING BUILT"], dict(size=126), 8.8, 8.8, cy),
         (["THEN IT'S", "YOURS."], dict(size=160, fill=GOLD), 11.0, 13.8, cy),
         (["COMMENT", "“PLAN”"], dict(size=170, fill=GOLD), 13.9, 15.6, 1000)]
    L = [x for x in L if x[2] < x[3]]
    build("rent", 17.5, shots + [vclip(S("v_12109183.mp4"), 3.2, 1.6)], CUTS + (15.6,), L, "vo_rent.mp3", (0.1, 8.7, 15.6), 110, 5,
          "Rent_vs_Own_Dubai.mp4", end_t=15.6, extra=("Payment plans vary by project.", 8.8, 13.8))

def visa():
    S = lambda f: os.path.join(BS, f)
    shots = [vclip(S("v_7169071.mp4"), 2.0, 3.4), vclip(S("v_1660911.mp4"), 4.0, 3.0), vclip(S("v_7646762.mp4"), 1.0, 2.4),
             vclip(S("v_7533207.mp4"), 1.0, 3.1), pic(S("p_19894545.jpg"), 2.6, cx=0.62, z0=1.0, z1=1.1), vclip(S("v_7169446.mp4"), 6.0, 2.0), vclip(S("v_7169071.mp4"), 7.0, 1.6)]
    # 0-3.4 | 3.4-6.4 | 6.4-8.8 | 8.8-11.9 | 11.9-14.5 | 14.5-16.5
    CUTS = (3.4, 6.4, 8.8, 11.9, 14.5)
    cy = 1100
    L = [(["AED", "2,000,000"], dict(size=190, fill=GOLD), 0.1, 3.3, 980),
         (["UAE", "GOLDEN VISA"], dict(size=140), 3.6, 6.3, cy), (["10 YEARS"], dict(size=170, fill=GOLD), 4.9, 6.3, cy + 250),
         ("NOT RENT.", dict(size=150), 6.5, 7.7, cy), ("OWNERSHIP.", dict(size=150, fill=GOLD), 7.7, 8.75, cy),
         (["RULES APPLY.", "CHECK THE LATEST."], dict(size=116), 8.9, 11.8, cy),
         (["COMMENT", "“VISA”"], dict(size=170, fill=GOLD), 12.0, 14.4, 1000)]
    build("visa", 18.0, shots, CUTS + (14.5,), L, "vo_visa.mp3", (0.1, 6.4, 14.5), 108, 7, "Golden_Visa_2M.mp4", end_t=14.5,
          extra=("Property value that can qualify. Eligibility rules apply.", 3.6, 14.4))

def launch():
    C = lambda n: os.path.join(CL, n)
    shots = [vclip(C("V7.mp4"), 0.6, 2.2, mode="fit"), vclip(C("V4.mp4"), 9.2, 2.0, mode="fit"), vclip(C("V3.mp4"), 0.8, 1.4, mode="fit", rot="ccw"),
             vclip(C("V1.mp4"), 13.2, 2.0), vclip(C("V6.mp4"), 5.6, 2.4), vclip(C("V4.mp4"), 12.0, 2.0, mode="fit"), vclip(C("V1.mp4"), 0.5, 2.6)]
    # 0-2.2 | 2.2-4.2 | 4.2-5.6 | 5.6-7.6 | 7.6-10.0 | 10.0-12.0 | 12.0-14.6
    CUTS = (2.2, 4.2, 5.6, 7.6, 10.0, 12.0)
    cy = 1230
    sold = tag(["SOLD OUT"], 190, GOLD).rotate(5, Image.BICUBIC, expand=True)
    L = [(["WHY THIS", "CROWD?"], dict(size=170), 0.1, 2.15, cy),
         (["NAKHEEL", "PALM SPRINGS"], dict(size=124, fill=GOLD), 2.3, 4.1, cy), ("PHASE 2", dict(size=170), 4.3, 5.6, cy),
         (["LAUNCH", "DAY"], dict(size=140), 5.7, 6.55, 1560),
         (["NEXT LAUNCH:", "BE EARLY."], dict(size=120, fill=GOLD), 7.7, 10.0, cy),
         (["COMMENT", "“LAUNCH”"], dict(size=170, fill=GOLD), 10.1, 12.0, 1000)]
    amb = np.concatenate([load(C("V4.mp4"), 9.0), load(C("V7.mp4"), 7.6)])
    build("launch", 16.0, shots + [vclip(C("V1.mp4"), 3.5, 1.6)], CUTS + (12.2,), L + [(sold, {}, 6.6, 7.7, cy)], "vo_launch.mp3", (0.1, 5.7, 12.2), 108, 3,
          "Palm_Springs_Crowd_Launch.mp4", amb=amb, end_t=12.2)

if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    for n, f in (("rent", rent), ("visa", visa), ("launch", launch)):
        if w in (n, "all"): f()
