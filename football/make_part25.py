"""Part 25 - quarter-final second leg. Spencer left, Hareesh starts. 0-3 at half time, Coach Mo loses it,
two subs, we score 3 (3-3, 5-4 on aggregate) and go to the semi-final.
Reuses the drawing kit from make_part24.py.
  python3 make_part25.py              -> out/Part25.mp4 + out/part25_first_frame.png
  python3 make_part25.py preview 8 15 -> _preview/q_8.jpg ...
"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import make_part24 as P
from make_part24 import (W, H, FPS, SS, PS, ORANGE, NAVY, YELLOW, WHITE, RED, GREEN, DARK, ESP_RED, clamp, eo, eio, back, lerp,
                         player, ball, goal_net, new_layer, flatten, pill, title_emoji, outlined, confetti, scoreboard, cheer, run_pose, STAND,
                         BG_NIGHT, F, emoji)

HERE = P.HERE; A = P.A
DUR = 38.0
P.KITS["coach"] = dict(shirt=(34, 34, 44), shorts=(34, 34, 44), socks=(34, 34, 44), num=ORANGE)
P.KITS["track"] = dict(shirt=NAVY, shorts=NAVY, socks=NAVY, num=WHITE)

# our squad (names from the line-up reel). Looks are our own picks.
GABRIEL = dict(kit="gk", skin="brown", hair="short", hc=(26, 20, 16), num="1", gloves=True)
HAREESH = dict(skin="brown", hair="short", hc=(20, 16, 14), num="7")
THWAHIR = dict(skin="tan", hair="buzz", hc=(24, 18, 14), num="19")
LATEEF = dict(skin="light", hair="short", hc=(60, 40, 24), num="8")
ARKA = dict(skin="tan", hair="short", hc=(20, 16, 14), num="9"); IOANNIS = dict(skin="light", hair="long", hc=(120, 80, 40), num="11")
ANAS = dict(skin="brown", hair="buzz", hc=(20, 16, 14), num="10"); RAFAY = dict(skin="tan", hair="short", hc=(30, 24, 20), num="6")
E9 = dict(kit="esp", skin="tan", hair="buzz", hc=(40, 30, 20), num="9"); E7 = dict(kit="esp", skin="light", hair="short", hc=(90, 60, 30), num="7")
E10 = dict(kit="esp", skin="brown", hair="short", hc=(26, 20, 16), num="10"); THEIRGK = P.THEIRGK

# ---------------------------------------------------------------- voice timeline
# narrator A (source 0-13.0) at 0.3 | Coach Mo at 13.45 | narrator B (source 12.99-) at 18.45
NA, COACH_AT, NB_SRC, NB_AT = 0.3, 13.45, 12.99, 18.45
WA = [("second", .16, .4), ("leg", .56, .96), ("spencer's", 1.12, 1.6), ("gone", 1.68, 2.16), ("hareesh", 2.32, 2.72), ("starts", 2.8, 3.04), ("on", 3.08, 3.12),
      ("the", 3.2, 3.28), ("left", 3.44, 3.72), ("and", 3.84, 4.0), ("they", 4.08, 4.32), ("are", 4.4, 4.64), ("cooking", 4.72, 5.2), ("us", 5.28, 5.8),
      ("one", 5.84, 6.0), ("nil", 6.12, 6.56), ("two", 6.64, 6.72), ("nil", 6.8, 7.36), ("three", 7.44, 7.68), ("nil", 7.76, 7.84), ("at", 7.92, 8.0),
      ("half", 8.08, 8.24), ("time", 8.32, 9.04), ("four", 9.2, 9.36), ("two", 9.44, 9.6), ("down", 9.76, 10.0), ("on", 10.04, 10.08), ("aggregate", 10.16, 10.96),
      ("coach", 11.12, 11.28), ("mo", 11.36, 11.6), ("is", 11.68, 12.0), ("furious", 12.08, 12.96)]
WC = [("WHAT", .16, .32), ("IS", .4, .56), ("THIS?!", .72, 1.04), ("THREE", 1.2, 1.44), ("NIL?!", 1.52, 2.08), ("WAKE", 2.32, 2.56), ("UP!", 2.64, 3.0),
      ("ALL", 3.2, 3.36), ("OF", 3.44, 3.52), ("YOU,", 3.6, 3.84), ("WAKE", 3.92, 4.16), ("UP!", 4.24, 4.8)]
WB = [("he", 13.0, 13.04), ("makes", 13.12, 13.36), ("changes", 13.6, 14.08), ("thwahir", 14.12, 14.56), ("on", 14.64, 15.04), ("lateef", 15.16, 15.52),
      ("on", 15.6, 16.16), ("fifty-second", 16.24, 16.72), ("minute", 16.8, 17.36), ("thwahir", 17.4, 18.24), ("three", 18.36, 18.48), ("one", 18.64, 19.28),
      ("seventy-first", 19.32, 20.32), ("lateef", 20.48, 21.12), ("three", 21.24, 21.36), ("two", 21.52, 22.24), ("stoppage", 22.36, 22.64), ("time", 22.72, 23.28),
      ("hareesh", 23.36, 24.08), ("goal", 24.2, 24.8), ("three", 24.92, 25.04), ("three", 25.28, 25.92), ("five", 26.0, 26.32), ("four", 26.48, 26.72),
      ("on", 26.8, 26.88), ("aggregate", 27.12, 27.6), ("we're", 27.64, 27.76), ("in", 27.84, 27.92), ("the", 28.0, 28.08), ("semi-final", 28.2, 29.2),
      ("who", 29.24, 29.28), ("do", 29.32, 29.36), ("we", 29.44, 29.52), ("face", 29.64, 29.76), ("next", 29.84, 30.4), ("comment", 30.56, 30.72), ("below", 30.92, 31.44)]
WORDS = ([(w, a + NA, b + NA, False) for w, a, b in WA] + [(w, a + COACH_AT, b + COACH_AT, True) for w, a, b in WC] +
         [(w, a - NB_SRC + NB_AT, b - NB_SRC + NB_AT, False) for w, a, b in WB])
def T(word, nth=1):  # absolute time a narrator word starts
    k = 0
    for w, a, b, c in WORDS:
        if w == word and not c:
            k += 1
            if k == nth: return a
    raise KeyError(word)

def caption(img, t):
    cur = None
    for i, (w, a, b, coach) in enumerate(WORDS):
        nxt = WORDS[i + 1][1] if i + 1 < len(WORDS) else b + 0.6
        if a - 0.02 <= t < max(b + 0.08, min(nxt, b + 0.5)): cur = (w, a, coach)
    if cur:
        pop = 1 + 0.12 * (1 - eo((t - cur[1]) / 0.12))
        if cur[2]: outlined(img, (W / 2, 1720), cur[0], 120, fill=(255, 70, 70), stroke=10, scale=pop * (1 + 0.04 * math.sin(t * 60)), rot=2 * math.sin(t * 37))
        else: outlined(img, (W / 2, 1720), cur[0].lower(), 92, fill=WHITE, stroke=9, scale=pop)

# loudness of Coach Mo's line drives his mouth
def _load(name):
    tmp = os.path.join(HERE, "_tmp25.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(A, name), "-ac", "1", "-ar", "44100", tmp], check=True)
    with wave.open(tmp) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    os.remove(tmp); return x
COACH_WAV = _load("coach_mo_part25.mp3")
_hop = 44100 // 30; COACH_ENV = np.array([np.abs(COACH_WAV[i:i + _hop]).mean() for i in range(0, len(COACH_WAV), _hop)]); COACH_ENV /= COACH_ENV.max()
def coach_open(t):
    i = int((t - COACH_AT) * 30)
    return float(COACH_ENV[i]) if 0 <= i < len(COACH_ENV) else 0.0

# ---------------------------------------------------------------- coach Mo (big, close)
def coach(d, x, feet, h, mouth=0.0, rage=1.0, face=1, arms=None, t=0.0):
    a = arms or dict(armA=0.3, armB=-0.3)
    player(d, x, feet, h, kit="coach", skin="brown", hair="buzz", hc=(30, 24, 20), num="", face=face, legA=0.08, legB=-0.08, **a)
    s = SS; hh = h * s * PS; f = face
    sh = (x * s, feet * s - 0.70 * hh); hc = (sh[0] + f * 0.01 * hh, sh[1] - 0.115 * hh); hr = 0.1 * hh
    # orange tracksuit stripe + "COACH" badge
    d.line([(sh[0] - 0.085 * hh, sh[1] + 0.02 * hh), (sh[0] - 0.08 * hh, sh[1] + 0.34 * hh)], fill=ORANGE, width=int(0.018 * hh))
    # beard
    d.chord([hc[0] - hr * 1.0, hc[1] - hr * 0.05, hc[0] + hr * 1.0, hc[1] + hr * 1.3], 0, 180, fill=(30, 24, 20))
    # angry brow + red face when raging
    ex = hc[0] + f * hr * 0.45; ey = hc[1] + hr * 0.05
    d.line([(ex - f * hr * 0.35, ey - hr * 0.42), (ex + f * hr * 0.3, ey - hr * 0.22)], fill=(20, 16, 14), width=int(hr * 0.16))
    # mouth: open with the audio
    mx, my = hc[0] + f * hr * 0.45, hc[1] + hr * 0.62; mw = hr * (0.28 + 0.22 * mouth); mh = hr * (0.08 + 0.55 * mouth)
    d.ellipse([mx - mw, my - mh, mx + mw, my + mh], fill=(70, 10, 16))
    if mouth > 0.3: d.rectangle([mx - mw * 0.7, my - mh, mx + mw * 0.7, my - mh * 0.6], fill=WHITE)

def vignette(img, a):
    if a <= 0: return
    v = Image.new("RGBA", img.size, (0, 0, 0, 0)); dv = ImageDraw.Draw(v)
    for k in range(10): dv.rectangle([k * 18, k * 18, W - k * 18, H - k * 18], outline=(200, 0, 0, int(26 * a)), width=18)
    img.alpha_composite(v)

# ---------------------------------------------------------------- generic shot into the goal on the right
def shot_play(d, u, shooter, keeper, t_shot, run_from=150, run_to=500, high=False, keeper_x=900):
    sx = lerp(run_from, run_to, clamp(u / t_shot))
    if u < t_shot: pose = run_pose(u, 10)
    elif u < t_shot + 0.9: pose = dict(legA=-1.0 * (1 - eo((u - t_shot) / 0.3)) + 0.1, legB=0.25, armA=0.6, armB=-0.6, lean=0.1)
    else: pose = cheer(u, 0.3)
    player(d, sx, 1650, 490, **shooter, **pose)
    dv = eo((u - t_shot - 0.05) / 0.3)
    player(d, keeper_x + 30 * dv, 1650 - 70 * math.sin(math.pi * clamp((u - t_shot) / 0.6)), 470, **keeper, face=-1, legA=0.3, legB=-0.3,
           armA=lerp(0.4, 2.8, dv), armB=lerp(-0.4, 2.6, dv), lean=lerp(0.05, -0.45, dv))
    if u < t_shot: ball(d, sx + 45 + 10 * math.sin(u * 20), 1640, rot=u * 10)
    else:
        q = clamp((u - t_shot) / 0.3); ty = 1340 if high else 1450
        bx, by = lerp(sx + 45, 1020, q), lerp(1640, ty, q) - (160 if high else 70) * math.sin(math.pi * q)
        if q >= 1: bx, by = 1020, ty + (1600 - ty) * eo((u - t_shot - 0.3) / 0.4)
        ball(d, bx, by, rot=u * 14)
    return u >= t_shot + 0.3

# ---------------------------------------------------------------- scenes
def s_intro(t):  # 0 - 2.5
    lay, d = new_layer()
    for k, p in enumerate([ARKA, ANAS, IOANNIS]): player(d, 200 + k * 150, 1650, 470, **p, **STAND)
    for k, p in enumerate([E10, E7, E9]): player(d, 640 + k * 150, 1650, 470, **p, **STAND, face=-1)
    img = flatten(BG_NIGHT, lay); scoreboard(img, 0, 0, "0'", "ESP", WHITE)
    outlined(img, (W / 2, 270), "PART 25", 120, scale=back(t / 0.3))
    pill(img, (W / 2, 430), "SECOND LEG", NAVY, emo="🏟️", size=60, scale=back((t - 0.25) / 0.3))
    pill(img, (W / 2, 570), "AGG 2-1", ORANGE, size=54, rot=3, scale=back((t - 0.5) / 0.3))
    if t >= 1.4:
        q = back((t - 1.4) / 0.3); lay2 = Image.new("RGBA", (560, 170), (0, 0, 0, 0)); d2 = ImageDraw.Draw(lay2)
        d2.rounded_rectangle([6, 6, 554, 164], 24, fill=WHITE, outline=RED, width=8)
        d2.text((280, 62), "SPENCER", font=F(64), fill=DARK, anchor="mm"); d2.text((280, 124), "LEFT THE CLUB", font=F(40), fill=RED, anchor="mm")
        P.paste_fx(img, lay2, (W / 2, 820), rot=-5, scale=q)
        e = emoji("👋", 90); img.alpha_composite(e, (W // 2 + 230, 700))
    return img

def s_hareesh(t):  # 2.5 - 4.1
    u = t - 2.5; lay, d = new_layer()
    player(d, lerp(-200, 420, eo(u / 0.5)), 1650, 520, **HAREESH, **(run_pose(u) if u < 0.5 else STAND))
    player(d, 760, 1650, 470, **ARKA, **STAND, face=-1)
    img = flatten(BG_NIGHT, lay); scoreboard(img, 0, 0, "0'", "ESP", WHITE)
    title_emoji(img, (W / 2, 300), "HAREESH", "🔄", 130, scale=back(u / 0.3))
    pill(img, (W / 2, 480), "STARTS AT LW", GREEN, size=58, scale=back((u - 0.35) / 0.3))
    return img

def s_cook(t):  # 4.1 - 9.4 three goals against us
    lay, d = new_layer(); goal_net(d, 830, 1300, 300, 330, SS)
    goals = [T("one"), T("two"), T("three")]   # VO says the score as each goes in
    k = max([i for i, g in enumerate(goals) if t >= g - 0.75] + [0]); start = goals[k] - 0.75
    u = t - start; shooter = [E9, E10, E7][k]
    scored_now = shot_play(d, u, shooter, GABRIEL, 0.4, 160, 470, high=(k == 1), keeper_x=900)
    n = sum(1 for i, g in enumerate(goals) if t >= g - 0.75 + 0.7)
    sh = (9 * math.sin(t * 60), 0) if any(0.7 <= t - (g - 0.75) < 1.0 for g in goals) else (0, 0)
    img = flatten(P.BG_DUSK if False else BG_NIGHT, lay, sh)
    mins = ["12'", "29'", "41'"]
    scoreboard(img, 0, n, "HT" if t >= T("half") else (mins[max(0, n - 1)] if n else "8'"), "ESP", WHITE)
    pill(img, (W / 2, 300), "THEY'RE COOKING US", RED, emo="🔥", size=58, scale=back((t - 4.15) / 0.3))
    if n: outlined(img, (W / 2, 500), f"0 - {n}", 170, fill=WHITE, scale=back((t - (goals[n - 1] - 0.05)) / 0.25), rot=3)
    if t >= T("half"): pill(img, (W / 2, 690), "HALF TIME", DARK, emo="😱", size=60, rot=-2, scale=back((t - T("half")) / 0.3))
    return img

def s_agg(t):  # 9.4 - 11.3
    u = t - 9.4; lay, d = new_layer()
    sad = dict(legA=0.04, legB=-0.04, armA=0.02, armB=-0.02, lean=0.18)
    for k, p in enumerate([HAREESH, ANAS, ARKA, IOANNIS]): player(d, 170 + k * 240, 1650, 470, **p, **sad, face=1 if k % 2 == 0 else -1)
    img = flatten(BG_NIGHT, lay); scoreboard(img, 0, 3, "HT", "ESP", WHITE)
    outlined(img, (W / 2, 330), "AGG 2 - 4", 150, fill=(255, 90, 90), scale=back(u / 0.3), rot=-2)
    pill(img, (W / 2, 520), "WE'RE OUT?", DARK, emo="💀", size=60, scale=back((u - 0.5) / 0.3))
    return img

def s_coach(t):  # 11.3 - 18.4
    u = t - 11.3; lay, d = new_layer()
    m = coach_open(t); rage = clamp((t - COACH_AT + 0.3) / 0.3) * (1 if t < COACH_AT + 5.2 else 0.4)
    arms = dict(armA=2.4 + 0.5 * math.sin(t * 9) * (m > 0.2), armB=-0.4 + 0.3 * math.sin(t * 7)) if t > COACH_AT else dict(armA=0.5, armB=-0.5)
    # players sitting / standing small behind him, heads down
    for k, p in enumerate([ARKA, ANAS, HAREESH]): player(d, 760 + k * 120, 1500, 330, **p, legA=0.04, legB=-0.04, armA=0.02, armB=-0.02, lean=0.2, face=-1)
    sx = 6 * math.sin(t * 50) * m; coach(d, 380 + sx, 1720, 820, mouth=m, rage=rage, arms=arms, t=t)
    img = flatten(BG_NIGHT, lay, (6 * math.sin(t * 61) * m, 4 * math.sin(t * 47) * m))
    vignette(img, rage * (0.6 + 0.4 * m))
    scoreboard(img, 0, 3, "HT", "ESP", WHITE)
    title_emoji(img, (W / 2, 280), "COACH MO", "😡", 120, scale=back(u / 0.3), rot=-3)
    if t > COACH_AT + 0.1:
        e = emoji("💢", 110); img.alpha_composite(e, (int(560 + 20 * math.sin(t * 11)), int(470 + 15 * math.cos(t * 13))))
        e = emoji("😤", 90); img.alpha_composite(e, (120, 470))
    return img

def s_subs(t):  # 18.4 - 21.7
    u = t - 18.4; lay, d = new_layer()
    on1, on2 = T("thwahir") - 0.15, T("lateef") - 0.15
    if t >= on1: player(d, lerp(-200, 260, eo((t - on1) / 0.5)), 1650, 480, **THWAHIR, **(run_pose(t) if t < on1 + 0.5 else STAND))
    if t >= on2: player(d, lerp(1300, 800, eo((t - on2) / 0.5)), 1650, 480, **LATEEF, **(run_pose(t) if t < on2 + 0.5 else STAND), face=-1)
    coach(d, 540, 1650, 470, mouth=0.15, rage=0, arms=dict(armA=2.2, armB=-0.3))
    img = flatten(BG_NIGHT, lay); scoreboard(img, 0, 3, "46'", "ESP", WHITE)
    title_emoji(img, (W / 2, 270), "CHANGES", "🔁", 120, scale=back(u / 0.3))
    def board(y, on, off, tt):
        if t < tt: return
        lay2 = Image.new("RGBA", (760, 150), (0, 0, 0, 0)); d2 = ImageDraw.Draw(lay2)
        d2.rounded_rectangle([4, 4, 756, 146], 22, fill=(16, 16, 24), outline=(90, 90, 110), width=5)
        d2.polygon([(40, 60), (66, 26), (92, 60)], fill=(60, 220, 90)); d2.text((112, 44), on, font=F(52), fill=(60, 220, 90), anchor="lm")
        d2.polygon([(420, 26), (446, 60), (472, 26)], fill=(240, 60, 60)); d2.text((492, 44), off, font=F(52), fill=(240, 60, 60), anchor="lm")
        d2.text((380, 114), "SUBSTITUTION", font=F(34), fill=YELLOW, anchor="mm")
        P.paste_fx(img, lay2, (W / 2, y), rot=0, scale=back((t - tt) / 0.25))
    board(450, "THWAHIR", "ARKA", on1); board(620, "LATEEF", "NDREU", on2)
    return img

def s_goal(t, t0, shooter, name, emo, us, tag, minute, high=False, t_shot=0.9):
    u = t - t0; lay, d = new_layer(); goal_net(d, 830, 1300, 300, 330, SS)
    scored = shot_play(d, u, shooter, THEIRGK, t_shot, 140, 480, high=high, keeper_x=910)
    sh = (9 * math.sin(u * 60), 4 * math.sin(u * 47)) if t_shot + 0.3 < u < t_shot + 0.7 else (0, 0)
    img = flatten(BG_NIGHT, lay, sh)
    scoreboard(img, us if scored else us - 1, 3, minute, "ESP", WHITE)
    if not scored: pill(img, (W / 2, 320), tag, NAVY, emo="⏱️", size=60, scale=back(u / 0.3))
    else:
        v = u - t_shot - 0.3; title_emoji(img, (W / 2, 300), name, emo, 130, scale=back(v / 0.3))
        outlined(img, (W / 2, 470), f"{us} - 3", 140, fill=WHITE, scale=back((v - 0.1) / 0.3)); confetti(img, t - v, t, 80, us)
    return img
def s_g1(t): return s_goal(t, 21.7, THWAHIR, "THWAHIR", "⚽", 1, "52 MIN", "52'", t_shot=T("thwahir") - 0.3 - 21.7)
def s_g2(t): return s_goal(t, 24.8, LATEEF, "LATEEF", "🚀", 2, "71 MIN", "71'", high=True, t_shot=T("lateef") - 0.3 - 24.8)
def s_g3(t):  # stoppage time winner + aggregate
    t0 = 27.8; gt = T("goal") - 0.3 - t0
    img = s_goal(t, t0, HAREESH, "HAREESH", "🔥", 3, "90+4 MIN", "90+4", t_shot=gt)
    if t >= T("five") - 0.05: pill(img, (W / 2, 650), "AGG 5-4", GREEN, emo="✅", size=64, scale=back((t - T("five") + 0.05) / 0.3))
    return img

def s_end(t):  # 33.1 - 38
    u = t - 33.1; lay, d = new_layer()
    for k, (p, x) in enumerate([(HAREESH, 150), (THWAHIR, 330), (LATEEF, 750), (GABRIEL, 930)]): player(d, x, 1650, 450, **p, **cheer(u, k * 1.1), face=1 if x < 540 else -1)
    coach(d, 540, 1660, 520, mouth=0.5 + 0.3 * math.sin(u * 8), rage=0, arms=dict(armA=math.pi * 0.9, armB=math.pi * 0.85))
    img = flatten(BG_NIGHT, lay); scoreboard(img, 3, 3, "FT", "ESP", WHITE)
    if t < T("who") - 0.05:
        title_emoji(img, (W / 2, 290), "SEMI-FINAL", "🏆", 120, scale=back(u / 0.3))
        pill(img, (W / 2, 470), "AGG 5-4", GREEN, emo="✅", size=60, scale=back((u - 0.3) / 0.3))
    else:
        v = t - T("who") + 0.05; outlined(img, (W / 2, 270), "PART 26", 120, scale=back(v / 0.3)); outlined(img, (W / 2, 410), "COMING SOON", 110, fill=WHITE, scale=back((v - 0.1) / 0.3))
        pill(img, (W / 2, 590), "WHO'S NEXT?", YELLOW, fg=DARK, emo="👇", size=62, rot=0, scale=back((v - 0.5) / 0.3))
    confetti(img, 33.1, t, 70, 11)
    return img

SCENES = [(0, 2.5, s_intro), (2.5, 4.1, s_hareesh), (4.1, 9.4, s_cook), (9.4, 11.3, s_agg), (11.3, 18.4, s_coach), (18.4, 21.7, s_subs),
          (21.7, 24.8, s_g1), (24.8, 27.8, s_g2), (27.8, 33.1, s_g3), (33.1, DUR + 0.01, s_end)]
XF = 0.12
def frame(t):
    for k, (a, b, fn) in enumerate(SCENES):
        if a <= t < b:
            img = fn(t)
            if k > 0 and t < a + XF: img = Image.blend(SCENES[k - 1][2](a - 0.001), img, (t - a) / XF)
            break
    caption(img, t); return img.convert("RGB")

# ---------------------------------------------------------------- audio
SR = 44100; N = int(SR * DUR)
def make_audio(path):
    nar = _load("vo_part25.mp3"); y = np.zeros(N)
    bed = P.lp(np.random.default_rng(1).standard_normal(N), 900); y += bed * (0.02 / (np.abs(bed).mean() + 1e-9))
    P.add(y, P.whistle(0.8), 0.15)
    for g in (T("one"), T("two"), T("three")): P.add(y, P.kick(), g - 0.35); P.add(y, P.roar(1.2, 1), g - 0.1, 0.12)
    P.add(y, P.whistle(0.35), T("half") - 0.1); P.add(y, P.whistle(0.9), T("half") + 0.4)
    for g, L, gn in [(T("thwahir", 2), 2.2, 0.45), (T("lateef", 2), 2.2, 0.5), (T("goal"), 3.5, 0.7), (33.1, 4.5, 0.35)]:
        P.add(y, P.kick(), g - 0.6); P.add(y, P.roar(L, 1), g - 0.3, gn)
    P.add(y, P.whistle(0.35), 33.15); P.add(y, P.whistle(0.35), 33.6); P.add(y, P.whistle(1.0), 34.05)
    y = y / (np.abs(y).max() + 1e-9) * 0.3
    i = int(COACH_AT * SR); y[int(11.4 * SR):int(18.3 * SR)] *= 0.35   # crowd dips under the rant
    P.add(y, nar[: int(13.0 * SR)], NA); P.add(y, COACH_WAV * 1.05, COACH_AT); P.add(y, nar[int(NB_SRC * SR):], NB_AT)
    tt = np.arange(N) / SR; y *= np.minimum(1, (DUR - tt) / 0.8); y = np.tanh(y * 1.1) / np.tanh(1.1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())

def main():
    out_dir = os.path.join(HERE, "out"); os.makedirs(out_dir, exist_ok=True); wav = os.path.join(HERE, "_audio25.wav"); make_audio(wav)
    out = os.path.join(out_dir, "Part25.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(FPS * DUR)):
        im = frame(i / FPS)
        if i == 0: im.save(os.path.join(out_dir, "part25_first_frame.png"))
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); os.remove(wav); print("wrote", out)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        os.makedirs(os.path.join(HERE, "_preview"), exist_ok=True)
        for s in sys.argv[2:]: frame(float(s)).save(os.path.join(HERE, "_preview", f"q_{s}.jpg"))
        sys.exit()
    main()
