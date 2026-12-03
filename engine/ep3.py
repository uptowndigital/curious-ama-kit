"""The Curious Past — "The Game That Taught Computers to Learn"
Code-animated vertical episode. Narration: script3.py · timing: timeline3.py · sound: sound3.py
Usage:
  python3 ep3.py still 3.0 40.0 ...
  python3 ep3.py render F0 F1 out.mp4
  python3 ep3.py srt
"""
import math, random, sys, os, subprocess
import cairo
from gfx import *
import timeline3 as T
import pilot as P
import episode as E
import ep2 as X
from pilot import (text, text_w, font, pop, grain, vignette, stick, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI,
                   TERRA, TEAL, SANS, TITLE, HAND, MONO, SEPIA_INK)
from ep2 import chip, wrap

W, H, FPS = T.W, T.H, T.FPS
GREEN = hx('#3FAE6A')
V = T.VO


def S(ctx, s):
    s = max(s, 0.02); ctx.scale(s, s)


def scene_at(t):
    name, t0 = T.SCENES[0]
    for n, s in T.SCENES:
        if t >= s: name, t0 = n, s
    return name, t0


# ================================================================ captions
def caption_cues():
    cues = []
    c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 10, 10))
    for key, t0 in sorted(V.items(), key=lambda kv: kv[1]):
        if key == 'k24': continue
        lines = wrap(c, T.TEXT[key], SANS, 54, 780, True)
        chunks = [lines[i:i + 2] for i in range(0, len(lines), 2)]
        total = sum(len(" ".join(ch)) for ch in chunks); d = T.DUR[key]; tt = t0
        for i, ch in enumerate(chunks):
            dd = d * len(" ".join(ch)) / total
            cues.append((tt, tt + dd + (0.25 if i == len(chunks) - 1 else 0.0), ch)); tt += dd
    return cues


CAP_X, CAP_Y = 510, 1390
CUES = caption_cues()


def captions(ctx, t):
    for (a, b, lines) in CUES:
        if a <= t < b:
            al = ss(a, a + 0.12, t) * (1 - ss(b - 0.1, b, t))
            h = 76 * len(lines) + 34
            wmax = max(text_w(ctx, l, SANS, 54, True) for l in lines) + 70
            y0 = CAP_Y - h / 2      # platform safe zone: clear of TikTok/Reels captions, buttons and ads
            for i, l in enumerate(lines):
                P.text_outline(ctx, l, CAP_X, y0 + 75 + i * 76, SANS, 58, (1, 1, 1), al)
            return


def srt():
    def ts(x):
        return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round((x % 1) * 1000)) % 1000:03d}"
    out = [f"{i}\n{ts(a)} --> {ts(b)}\n" + "\n".join(l) + "\n" for i, (a, b, l) in enumerate(CUES, 1)]
    out.append(f"{len(CUES) + 1}\n{ts(V['k24'])} --> {ts(V['k24'] + 1.4)}\nStay curious.\n")
    open('captions3.srt', 'w').write("\n".join(out))


# ================================================================ helpers
def mini_board(ctx, x0, y0, sq, t, gray=False, highlight=None, hk=0.0, moving=True):
    cA = hx('#E9E2D0') if gray else CREAM; cB = hx('#4C524E') if gray else FOREST
    rrect(ctx, x0 - 18, y0 - 18, 8 * sq + 36, 8 * sq + 36, 14); col(ctx, hx('#3A2A20') if gray else hx('#6B3E22')); ctx.fill()
    for r in range(8):
        for c in range(8):
            ctx.rectangle(x0 + c * sq, y0 + r * sq, sq, sq); col(ctx, cA if (r + c) % 2 == 0 else cB); ctx.fill()
    if highlight == 'center' and hk > 0:
        for (r, c) in ((3, 2), (3, 4), (4, 3), (4, 5)):
            ctx.rectangle(x0 + c * sq, y0 + r * sq, sq, sq); col(ctx, GOLD_HI, 0.6 * hk); ctx.fill()
    pcs = {(r, c): ('b' if r < 3 else 'r') for r in range(8) for c in range(8) if (r + c) % 2 and (r < 3 or r > 4)}
    kings = {(2, 3), (5, 4)}
    if moving:   # one piece hopping back and forth
        k = (t * 0.8) % 2; k = k if k < 1 else 2 - k; e = ease_io(k)
        pcs.pop((5, 2), None)
        mx, my = lerp(2, 3, e), lerp(5, 4, e)
        extra = [((my, mx), 'r')]
    else:
        extra = []
    for (r, c), kd in list(pcs.items()) + extra:
        px, py = x0 + c * sq + sq / 2, y0 + r * sq + sq / 2
        s_ = sq / 104
        glow = (highlight == 'pieces') * hk
        if glow > 0:
            circle(ctx, px, py, sq * 0.52); col(ctx, GOLD_HI, 0.55 * glow); ctx.fill()
        cc = (hx('#9A9A9A') if kd == 'r' else hx('#2A2A2A')) if gray else None
        E.piece(ctx, px, py, kd, s_) if not gray else (circle(ctx, px, py, 38 * s_), col(ctx, cc), ctx.fill())
        if (int(r), int(c)) in kings and isinstance(r, int):
            kg = (highlight == 'kings') * hk
            ctx.save(); ctx.translate(px, py); sc = s_ * (1 + 0.3 * kg)
            poly(ctx, [(-18 * sc, 8 * sc), (-18 * sc, -10 * sc), (-9 * sc, 0), (0, -16 * sc), (9 * sc, 0), (18 * sc, -10 * sc), (18 * sc, 8 * sc)])
            col(ctx, GOLD); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(2.5); ctx.stroke(); ctx.restore()


def slider(ctx, x, y, w, val, label, color=TEAL, a=1.0, delta=0.0):
    text(ctx, label, x, y - 22, SANS, 44, INK, a, bold=True)
    rrect(ctx, x, y, w, 30, 15); col(ctx, hx('#E4D7BE'), a); ctx.fill()
    rrect(ctx, x, y, max(30, w * val), 30, 15); col(ctx, color, a); ctx.fill()
    circle(ctx, x + w * val, y + 15, 26); col(ctx, PAPER, a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
    text(ctx, f"{val:.2f}", x + w + 30, y + 26, MONO, 40, INK, a, bold=True)
    if abs(delta) > 0.01:
        arrow = "▲" if delta > 0 else "▼"
        text(ctx, arrow, x + w * val, y - 34, SANS, 40, GREEN if delta > 0 else TERRA, a * min(1, abs(delta) * 8), align='c', bold=True)


def tv_set(ctx, cx, cy, w, h, inner):
    rrect(ctx, cx - w / 2 - 40, cy - h / 2 - 40, w + 80, h + 200, 40); col(ctx, hx('#7A4A2A')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
    for lx in (cx - w / 2 + 40, cx + w / 2 - 40):
        ctx.move_to(lx, cy + h / 2 + 160); ctx.line_to(lx - 20 if lx < cx else lx + 20, cy + h / 2 + 260); col(ctx, INK); ctx.set_line_width(14); ctx.stroke()
    ctx.save(); rrect(ctx, cx - w / 2, cy - h / 2, w, h, 60); ctx.clip()
    inner(); ctx.restore()
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, 60); col(ctx, INK); ctx.set_line_width(10); ctx.stroke()
    g = cairo.RadialGradient(cx - w * .25, cy - h * .3, 10, cx, cy, w * .8)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.18); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(g); rrect(ctx, cx - w / 2, cy - h / 2, w, h, 60); ctx.fill()
    for i, kx in enumerate((cx - 120, cx + 120)):
        circle(ctx, kx, cy + h / 2 + 90, 34); col(ctx, hx('#D9C39A')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()


# ================================================================ scenes
def sc_tv(ctx, t, lt):
    P.sepia_bg(ctx, t)
    ctx.rectangle(0, 1450, W, 500); col(ctx, hx('#B89466')); ctx.fill()
    def inner():
        col(ctx, hx('#1C1F1D')); ctx.paint()
        mini_board(ctx, 260, 560, 70, t, gray=True)
        rng = random.Random(int(t * 24))
        for i in range(30):
            y = rng.uniform(450, 1250); ctx.rectangle(140, y, 800, 2); col(ctx, (1, 1, 1), rng.uniform(.03, .1)); ctx.fill()
    tv_set(ctx, 540, 840, 820, 700, inner)
    # LIVE badge
    if (t % 1.0) < 0.7:
        chip(ctx, 800, 560, "● LIVE", 40, TERRA, (1, 1, 1), pop(lt, 0.3, 0.3), outline=None)
    chip(ctx, 540, 290, "February 24, 1956", 52, PAPER, SEPIA_INK, pop(lt, 0.6, 0.4), outline=SEPIA_INK, fam=TITLE, bold=False)
    # stock ticker
    ts_ = V['k1'] + 3.6
    s_ = pop(t, ts_, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 1460); S(ctx, s_)
        rrect(ctx, -380, -110, 760, 220, 26); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(7); ctx.stroke()
        text(ctx, "IBM stock", -340, -40, SANS, 44, SEPIA_INK, bold=True)
        text(ctx, "▲ +15 points", -340, 40, SANS, 56, GREEN, bold=True)
        k = ss(ts_ + 0.3, ts_ + 1.3, t)
        pts = [(100, 60), (150, 40), (190, 50), (240, 10), (290, -10), (340, -70)]
        n = max(2, int(2 + k * (len(pts) - 2)))
        poly(ctx, pts[:n], close=False); col(ctx, GREEN); ctx.set_line_width(9); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
        ctx.restore()
    P.grain(ctx, t, 0.12); P.film_fx(ctx, t, 0.8); vignette(ctx, (0.25, 0.12, 0.04), 0.5, 520, 1200)


def sc_title(ctx, t, lt):
    E.brand_bg(ctx, t)
    E.logo_small(ctx, 540, 190, ss(0.1, 0.5, lt))
    E.ama_waist(ctx, t, T.SCENES[1][1] + 0.05, 540, H + 40, 1250)
    s_ = pop(lt, 0.35, 0.45)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 450); S(ctx, s_); ctx.rotate(-0.02)
        rrect(ctx, -460, -150, 920, 300, 30); col(ctx, (0, 0, 0), 0.3); ctx.fill()
        rrect(ctx, -460, -160, 920, 300, 30); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "The Game That", 0, -60, TITLE, 82, INK, align='c')
        text(ctx, "Taught Computers", 0, 30, TITLE, 82, INK, align='c')
        text(ctx, "to Learn", 0, 115, TITLE, 82, TERRA, align='c')
        ctx.restore()
    if lt < 0.2:
        col(ctx, (1, 0.96, 0.85), 1 - lt / 0.2); ctx.paint()


TITLE_LINES = [("The Game That", "ink"), ("Taught Computers", "ink"), ("to Learn", "terra")]

STEPS = ["IF PIECE AT 12 MOVE TO 16", "IF ENEMY AT 15 JUMP TO 19", "IF NO MOVE GO TO STEP 41", "CHECK SQUARE 22", "MOVE PIECE 9 TO 13",
         "IF KING AT 5 MOVE TO 1", "REPEAT FROM STEP 3", "IF PIECE AT 30 STAY", "CHECK SQUARE 18", "IF ENEMY AT 26 JUMP"]


def sc_rules(ctx, t, lt):
    P.sepia_bg(ctx, t)
    # cabinet
    rrect(ctx, 600, 330, 380, 820, 16); col(ctx, hx('#BFC3BA')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(7); ctx.stroke()
    for ry in (450, 640):
        circle(ctx, 790, ry, 70); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.stroke()
        ctx.save(); ctx.translate(790, ry); ctx.rotate(t * 2)
        for k in range(3):
            ctx.rotate(2 * math.pi / 3); circle(ctx, 0, -36, 12); col(ctx, SEPIA_INK); ctx.fill()
        ctx.restore()
    # printout unrolling
    n = min(len(STEPS), int(lt * 2.2) + 1)
    ctx.save(); ctx.translate(140, 360); ctx.rotate(-0.04)
    hh = 70 + n * 62
    ctx.rectangle(0, 0, 430, hh); col(ctx, hx('#FBF5E6')); ctx.fill_preserve(); col(ctx, SEPIA_INK, 0.6); ctx.set_line_width(3); ctx.stroke()
    for i in range(int(hh / 40)):
        circle(ctx, 18, 20 + i * 40, 7); circle(ctx, 412, 20 + i * 40, 7); col(ctx, SEPIA_INK, 0.25); ctx.fill()
    for i in range(n):
        text(ctx, f"{i + 1:02d} {STEPS[i]}", 40, 60 + i * 62, MONO, 26, SEPIA_INK, bold=True)
    ctx.restore()
    # programmer writing
    stick(ctx, 380, 1350 + 0, 1.05, pose=dict(lean=0.1, la1=0.9, la2=1.6 + 0.15 * math.sin(t * 14), ra1=1.1, ra2=1.6, ll1=0.2, rl1=-0.2, tilt=0.1),
          t=t, accent=hx('#8A5A34'), hair='curl', look=(8, 6), mouth='hmm', ink=SEPIA_INK, head_fill=hx('#F4E7CB'))
    ctx.rectangle(0, 1340, W, 600); col(ctx, hx('#C9A877')); ctx.fill()
    ctx.move_to(0, 1340); ctx.line_to(W, 1340); col(ctx, SEPIA_INK); ctx.set_line_width(6); ctx.stroke()
    chip(ctx, 540, 230, "Every step written by hand", 50, PAPER, SEPIA_INK, pop(t, V['k3'] + 2.9, 0.4), outline=SEPIA_INK)
    P.grain(ctx, t, 0.12); P.film_fx(ctx, t, 0.6); vignette(ctx, (0.25, 0.12, 0.04), 0.5, 520, 1200)


def sc_samuel(ctx, t, lt):
    X.s_samuel(ctx, t, lt)
    s_ = pop(t, V['k5'] + 2.4, 0.45)
    if s_ > 0:
        ctx.save(); ctx.translate(780, 640); S(ctx, s_); ctx.rotate(0.04)
        rrect(ctx, -230, -120, 460, 240, 20); col(ctx, hx('#2B2420')); ctx.fill_preserve(); col(ctx, GOLD); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "SCORE", 0, -40, SANS, 54, GOLD_HI, align='c', bold=True)
        sc = int(ss(V['k5'] + 2.6, V['k5'] + 3.6, t) * 12)
        text(ctx, f"{sc:+d}", 0, 70, MONO, 96, GREEN, align='c', bold=True)
        ctx.restore()


CLUES = [("Pieces", 0.55, 'pieces'), ("Kings", 0.80, 'kings'), ("Center", 0.35, 'center')]


def clue_times():
    a = V['k6']
    return {'pieces': a + 2.2, 'kings': a + 3.2, 'center': a + 4.2}


def sc_clues(ctx, t, lt, vals=None, deltas=None, banner=None):
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#EBD7B2'))])
    ct = clue_times()
    hl, hk = None, 0.0
    for k_, t0 in ct.items():
        if t0 <= t < t0 + 1.0 and t < V['k7']:
            hl, hk = k_, ss(t0, t0 + 0.2, t) * (1 - ss(t0 + 0.8, t0 + 1.0, t))
    mini_board(ctx, 260, 170, 70, t, highlight=hl, hk=hk)
    for i, (lab, val, key) in enumerate(CLUES):
        a = ss(ct[key], ct[key] + 0.3, t) if vals is None else 1.0
        y = 930 + i * 170
        if a <= 0: continue
        wa = ss(V['k7'] + 0.3 + i * 0.3, V['k7'] + 0.8 + i * 0.3, t) if vals is None else 1.0
        v = (vals[i] if vals else val) * (wa if vals is None else 1)
        slider(ctx, 150, y, 600, max(0.02, v), lab, a=a, delta=(deltas[i] if deltas else 0))
    if vals is None:
        chip(ctx, 540, 1430, "weight = how much it matters", 40, TEAL, (1, 1, 1), pop(t, V['k7'] + 1.2, 0.35), outline=None)
    if banner:
        txt, c, s_ = banner
        chip(ctx, 540, 830, txt, 60, c, (1, 1, 1), s_, outline=INK)


def sc_adjust(ctx, t, lt):
    # alternate WIN / LOSS results; nudge weights accordingly
    base = [0.55, 0.80, 0.35]
    events = [(V['k8'] + 0.9, 'WIN', [+.08, +.06, +.10]), (V['k9'] + 1.6, 'LOSS', [-.12, +.0, -.05]),
              (V['k9'] + 3.0, 'WIN', [+.05, +.04, +.12])]
    vals = base[:]; deltas = [0, 0, 0]; banner = None
    for (te, res, d) in events:
        if t >= te:
            k = ss(te + 0.25, te + 0.75, t)
            for i in range(3):
                vals[i] = clamp(vals[i] + d[i] * k, 0.05, 0.98)
                deltas[i] = d[i] if t < te + 1.2 else 0
            if t < te + 1.3:
                banner = (res + "!" if res == 'WIN' else res, GREEN if res == 'WIN' else TERRA, pop(t, te, 0.3))
    sc_clues(ctx, t, lt, vals=vals, deltas=deltas, banner=banner)
    gnum = 1 + sum(1 for (te, _, _) in events if t >= te)
    chip(ctx, 540, 1430, f"Game {gnum}", 44, INK, CREAM, 1.0, outline=None)


def sc_selfplay(ctx, t, lt):
    E.beat4(ctx, E.B4 + 5.4 + lt * 1.15)


def sc_better(ctx, t, lt):
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#E6CFA3'))])
    # table with board between Samuel and the computer
    ctx.rectangle(80, 1080, 920, 40); col(ctx, hx('#8A5A34')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
    P.computer_box(ctx, 790, 870, 1.8, t, screen_txt="I WIN!" if lt > 0.6 else None)
    ctx.save(); ctx.translate(540, 1050); ctx.scale(1, 0.35)
    for r in range(4):
        for c in range(4):
            ctx.rectangle(-140 + c * 70, -140 + r * 70, 70, 70); col(ctx, CREAM if (r + c) % 2 == 0 else FOREST); ctx.fill()
    ctx.restore()
    surprised = lt > 0.8
    stick(ctx, 250, 1080, 1.15, pose=dict(lean=0.05, la1=-2.0 if surprised else 0.6, la2=-2.6 if surprised else 1.0, ra1=0.9, ra2=1.3,
                                         ll1=0.2, rl1=-0.2, tilt=-0.1 if surprised else 0.05),
          t=t, accent=hx('#2F5F66'), hair='glasses', look=(10, -4), mouth='o' if surprised else 'smile')
    chip(ctx, 250, 650, "Arthur Samuel", 40, PAPER, INK, pop(lt, 0.2, 0.3))
    chip(ctx, 790, 590, "His program", 40, PAPER, INK, pop(lt, 0.3, 0.3))
    # 1959 stamp
    st = clamp((t - (V['k12'] + 2.2)) / 0.22)
    if st > 0:
        sc = lerp(1.8, 1.0, 1 - (1 - st) ** 3)
        ctx.save(); ctx.translate(540, 330); ctx.scale(sc, sc); ctx.rotate(-0.05)
        rrect(ctx, -430, -120, 860, 230, 24); col(ctx, GOLD, st); ctx.fill_preserve(); col(ctx, INK, st); ctx.set_line_width(10); ctx.stroke()
        text(ctx, "MACHINE LEARNING", 0, -5, TITLE, 82, INK, st, align='c')
        text(ctx, "named by Samuel · 1959", 0, 70, SANS, 40, INK, 0.85 * st, align='c', bold=True)
        ctx.restore()
    grain(ctx, t, 0.05)


def sc_scale(ctx, t, lt):
    vgrad(ctx, 0, 0, H, [(0, hx('#0E2B32')), (1, hx('#1C4A50'))])
    z = 3.0 * math.exp(-math.log(16) * ss(0.8, 5.0, lt))     # zoom out from a few sliders
    # scrolling text background (huge amounts of text)
    words = "the and of to a in is it you that was for on are with as I his they be at one have this from by hot word but what some we can out other were all there when up use your how said an each she".split()
    ta = ss(V['k14'] + 2.5, V['k14'] + 3.5, t)
    if ta > 0:
        rng = random.Random(2)
        for row in range(40):
            y = row * 50 + 20
            off = (t * (60 + 25 * (row % 5))) % 1600
            x = -off
            line = " ".join(rng.choice(words) for _ in range(40))
            text(ctx, line, x, y, MONO, 30, CREAM, 0.10 * ta)
    ctx.save(); ctx.translate(540, 900); ctx.scale(z, z)
    # grid of sliders (each a little bar with knob)
    n = 61
    rng = random.Random(5)
    for gy in range(-n // 2, n // 2 + 1):
        for gx in range(-n // 2, n // 2 + 1):
            x, y = gx * 260, gy * 150
            if abs(x) * z > 900 or abs(y) * z > 1100: continue
            v = 0.5 + 0.4 * math.sin(t * (1.5 + rng.random()) + gx * 0.7 + gy * 1.3)
            rrect(ctx, x - 100, y - 10, 200, 20, 10); col(ctx, (1, 1, 1), 0.18); ctx.fill()
            rrect(ctx, x - 100, y - 10, 200 * v, 20, 10); col(ctx, GOLD if (gx + gy) % 3 else hx('#7FB6B0')); ctx.fill()
            circle(ctx, x - 100 + 200 * v, y, 18); col(ctx, PAPER); ctx.fill()
    ctx.restore()
    if lt < 1.2:
        chip(ctx, 540, 300, "Checkers: a few weights", 46, PAPER, INK, pop(lt, 0.1, 0.3) * (1 - ss(1.0, 1.2, lt)))
    s_ = pop(t, V['k14'] + 1.9, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 300); S(ctx, s_)
        rrect(ctx, -420, -100, 840, 200, 40); col(ctx, GOLD); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
        text(ctx, "Chatbots: billions", 0, 0, TITLE, 70, INK, align='c')
        text(ctx, "of numbers", 0, 70, SANS, 42, INK, 0.8, align='c', bold=True)
        ctx.restore()


def scoreboard(ctx, x, y, title, body, color, s_, icon):
    if s_ <= 0: return
    ctx.save(); ctx.translate(x, y); S(ctx, s_)
    rrect(ctx, -230, -330, 460, 660, 30); col(ctx, hx('#2B2420')); ctx.fill_preserve(); col(ctx, GOLD); ctx.set_line_width(8); ctx.stroke()
    text(ctx, title, 0, -250, SANS, 46, GOLD_HI, align='c', bold=True)
    icon()
    for i, (b, c) in enumerate(body):
        text(ctx, b, 0, 140 + i * 80, SANS, 54, c, align='c', bold=True)
    ctx.restore()


def sc_twist(ctx, t, lt):
    vgrad(ctx, 0, 0, H, [(0, hx('#163F44')), (1, hx('#1E5A5A'))])
    def ic_board():
        for r in range(4):
            for c in range(4):
                ctx.rectangle(-120 + c * 60, -170 + r * 60, 60, 60); col(ctx, CREAM if (r + c) % 2 == 0 else FOREST); ctx.fill()
    def ic_chat():
        rrect(ctx, -150, -160, 300, 170, 40); col(ctx, PAPER); ctx.fill()
        poly(ctx, [(-80, 5), (-110, 60), (-30, 5)]); ctx.fill()
        for i in range(3):
            circle(ctx, -60 + i * 60, -75, 14); col(ctx, INK, 0.5); ctx.fill()
    scoreboard(ctx, 285, 860, "CHECKERS", [("WIN", GREEN), ("or LOSE", TERRA)], GREEN, pop(t, V['k15'] + 2.4, 0.4), ic_board)
    a = pop(t, V['k16'] + 0.1, 0.4)
    scoreboard(ctx, 795, 860, "CHATBOT", [("Next", GOLD_HI), ("word?", GOLD_HI)], GOLD, a, ic_chat)
    chip(ctx, 540, 330, "The twist", 60, TERRA, (1, 1, 1), pop(lt, 0.15, 0.35), outline=None)
    chip(ctx, 285, 1280, "Clear answer", 38, GREEN, (1, 1, 1), pop(t, V['k15'] + 3.4, 0.3), outline=None)
    chip(ctx, 795, 1280, "Practice: guessing", 38, GOLD, INK, pop(t, V['k16'] + 1.4, 0.3), outline=None)


def sc_jelly(ctx, t, lt):
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#EBD7B2'))])
    t3 = V['k17']; blank = T.end('k17') - 0.1; jelly_t = V['k18']
    x = 105; y = 760
    for i, wd in enumerate(["peanut", "butter", "and"]):
        s_ = pop(t, t3 + i * 0.3, 0.3)
        wdt = text_w(ctx, wd, SANS, 72, True) + 60
        if s_ > 0:
            ctx.save(); ctx.translate(x + wdt / 2, y); S(ctx, s_)
            rrect(ctx, -wdt / 2, -56, wdt, 112, 28); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
            text(ctx, wd, 0, 25, SANS, 72, INK, align='c', bold=True); ctx.restore()
        x += wdt + 20
    jel = t >= jelly_t
    ctx.save(); ctx.translate(540, 960)
    if t > blank and not jel:
        rrect(ctx, -150, -62, 300, 124, 30); col(ctx, TERRA, 0.6 + 0.4 * math.sin(t * 5)); ctx.set_dash([16, 12]); ctx.set_line_width(8); ctx.stroke(); ctx.set_dash([])
        text(ctx, "?", 0, 30, TITLE, 96, TERRA, align='c')
    if jel:
        S(ctx, pop(t, jelly_t, 0.4))
        rrect(ctx, -170, -66, 340, 132, 32); col(ctx, hx('#8E2D5A')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "jelly", 0, 30, SANS, 84, (1, 1, 1), align='c', bold=True)
    ctx.restore()
    if blank < t < jelly_t:
        k = (t - blank) / (jelly_t - blank)
        text(ctx, "Your guess?", 540, 1230, TITLE, 76, INK, ss(blank, blank + 0.3, t), align='c')
        ctx.new_sub_path(); ctx.arc(540, 1370, 50, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - k)); col(ctx, GOLD); ctx.set_line_width(14); ctx.stroke()
    if jel:
        age = t - jelly_t; rng = random.Random(4)
        for i in range(40):
            a = rng.uniform(0, 2 * math.pi); v = rng.uniform(300, 700)
            if age < 1.6:
                ctx.save(); ctx.translate(540 + math.cos(a) * v * age, 960 + math.sin(a) * v * age + 500 * age * age); ctx.rotate(age * 8 + i)
                ctx.rectangle(-8, -4, 16, 8); col(ctx, [TERRA, GOLD, TEAL, FOREST][i % 4], 1 - age / 1.6); ctx.fill(); ctx.restore()
    grain(ctx, t, 0.05)


def sc_scoreboards(ctx, t, lt):
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#EBD7B2'))])
    t19, t20 = V['k19'], V['k20']
    for i, (lab, val, c, y, ta) in enumerate((("Sounds right", 1.0, GREEN, 600, t19), ("Is it true?", 0.0, TERRA, 1000, t20))):
        a = ss(ta, ta + 0.3, t)
        text(ctx, lab, 540, y - 80, TITLE, 74, INK, a, align='c')
        rrect(ctx, 150, y - 40, 780, 90, 45); col(ctx, PAPER, a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(6); ctx.stroke()
        k = ss(ta + 0.3, ta + 1.3, t) * val
        if k > 0:
            rrect(ctx, 158, y - 32, 764 * k, 74, 37); col(ctx, c); ctx.fill()
        if i == 0 and k > 0.95:
            text(ctx, "✓", 870, y + 26, SANS, 70, (1, 1, 1), align='c', bold=True)
        if i == 1 and a > 0.5:
            text(ctx, "not scored", 540, y + 24, SANS, 44, TERRA, ss(ta + 0.8, ta + 1.2, t), align='c', bold=True)
    chip(ctx, 540, 1250, "Different scoreboards", 54, INK, CREAM, pop(t, t20 + 1.6, 0.35), outline=None)


def sc_confident(ctx, t, lt):
    X.chat_frame(ctx)
    q = "Where is the Eiffel Tower?"
    bw = text_w(ctx, q, SANS, 46) + 70
    s_ = pop(lt, 0.1, 0.3)
    ctx.save(); ctx.translate(960, 470); S(ctx, s_); ctx.translate(-960, -470)
    rrect(ctx, 960 - bw, 425, bw, 92, 46); col(ctx, TEAL); ctx.fill(); text(ctx, q, 960 - 35, 488, SANS, 46, (1, 1, 1), align='r'); ctx.restore()
    s_ = pop(lt, 0.8, 0.35)
    if s_ > 0:
        ctx.save(); ctx.translate(110, 620); S(ctx, s_)
        rrect(ctx, 0, 0, 780, 170, 40); col(ctx, hx('#E8DFCC')); ctx.fill()
        text(ctx, "It's definitely in Rome!", 40, 70, SANS, 50, INK, bold=True)
        text(ctx, "Great question.", 40, 132, SANS, 42, INK, 0.7)
        ctx.restore()
        chip(ctx, 790, 610, "Sounds sure!", 40, GOLD, INK, pop(lt, 1.5, 0.3))
    st = clamp((t - (V['k21'] + 2.0)) / 0.22)
    if st > 0:
        sc = lerp(1.7, 1.0, 1 - (1 - st) ** 3)
        ctx.save(); ctx.translate(540, 1000); ctx.scale(sc, sc); ctx.rotate(-0.07)
        rrect(ctx, -330, -90, 660, 180, 18); col(ctx, TERRA, st); ctx.set_line_width(12); ctx.stroke()
        text(ctx, "WRONG", 0, 10, TITLE, 96, TERRA, st, align='c')
        text(ctx, "It's in Paris.", 0, 70, SANS, 40, TERRA, st, align='c', bold=True)
        ctx.restore()


def sc_sources(ctx, t, lt):
    X.chat_frame(ctx)
    q = "Where is the Eiffel Tower?"
    bw = text_w(ctx, q, SANS, 46) + 70
    rrect(ctx, 960 - bw, 425, bw, 92, 46); col(ctx, TEAL); ctx.fill(); text(ctx, q, 960 - 35, 488, SANS, 46, (1, 1, 1), align='r')
    t0 = V['k21b']
    # searching...
    if t < t0 + 1.6:
        rrect(ctx, 110, 560, 420, 90, 45); col(ctx, hx('#E8DFCC')); ctx.fill()
        gx = 160 + 10 * math.sin(t * 6)
        circle(ctx, gx, 600, 18); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
        ctx.move_to(gx + 13, 613); ctx.line_to(gx + 27, 627); ctx.stroke()
        text(ctx, "Searching" + "." * (int(t * 3) % 4), 200, 618, SANS, 42, INK, 0.8)
    else:
        s_ = pop(t, t0 + 1.6, 0.35)
        ctx.save(); ctx.translate(110, 560); S(ctx, s_)
        rrect(ctx, 0, 0, 820, 300, 40); col(ctx, hx('#E8DFCC')); ctx.fill()
        text(ctx, "It's in Paris, France.", 40, 75, SANS, 50, INK, bold=True)
        text(ctx, "Sources:", 40, 150, SANS, 36, INK, 0.7)
        for i, (lab, x) in enumerate((("[1] Official site", 40), ("[2] Encyclopedia", 360))):
            a = ss(t0 + 2.0 + i * 0.3, t0 + 2.3 + i * 0.3, t)
            rrect(ctx, x, 185, 300, 70, 35); col(ctx, PAPER, a); ctx.fill_preserve(); col(ctx, TEAL, a); ctx.set_line_width(4); ctx.stroke()
            text(ctx, lab, x + 150, 232, SANS, 32, TEAL, a, align='c', bold=True)
        ctx.restore()
        chip(ctx, 540, 960, "Helps a lot \u2713", 52, GREEN, (1, 1, 1), pop(t, t0 + 2.6, 0.35), outline=None)
    # ...but can still slip
    ts = t0 + 3.6
    s_ = pop(t, ts, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 1200); S(ctx, s_)
        # banana peel
        ctx.save(); ctx.translate(-250, 40); ctx.rotate(-0.2)
        ellipse(ctx, 0, 0, 70, 22); col(ctx, hx('#F2C94C')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
        for a in (-0.9, 0.0, 0.9):
            ctx.save(); ctx.rotate(a); ellipse(ctx, 0, -38, 18, 42); col(ctx, hx('#F2C94C')); ctx.fill_preserve(); col(ctx, INK); ctx.stroke(); ctx.restore()
        ctx.restore()
        rrect(ctx, -140, -55, 460, 110, 55); col(ctx, GOLD); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "Can still slip", 90, 18, SANS, 52, INK, align='c', bold=True)
        ctx.restore()
    if lt < 0.2:
        col(ctx, (1, 1, 1), 0.6 * (1 - lt / 0.2)); ctx.paint()


def sc_tips(ctx, t, lt):
    E.brand_bg(ctx, t)
    for i, (ta, y, head, sub, fill, good) in enumerate(((V['k22'], 520, "Ideas & wording", "Great practice partner", hx('#F6EAD2'), True),
                                                       (V['k23'], 1100, "Names, dates, numbers", "Check the source", hx('#FCE6D8'), False))):
        s_ = pop(t, ta - 0.05, 0.45)
        if s_ <= 0: continue
        ctx.save(); ctx.translate(540, y); S(ctx, s_)
        rrect(ctx, -460, -220, 920, 440, 36); col(ctx, (0, 0, 0), 0.25); ctx.fill()
        ctx.translate(-6, -8)
        rrect(ctx, -460, -220, 920, 440, 36); col(ctx, fill); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, head, 0, -100, TITLE, 64, INK, align='c')
        text(ctx, sub, 0, 125 if good else 115, SANS, 50, FOREST if good else TERRA, align='c', bold=True)
        if not good:
            text(ctx, "or ask where it found it", 0, 180, SANS, 40, INK, 0.75 * ss(V['k23'] + 3.0, V['k23'] + 3.4, t), align='c', bold=True)
        if good:
            circle(ctx, 0, 15, 58); col(ctx, GREEN); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
            text(ctx, "✓", 0, 42, SANS, 76, (1, 1, 1), align='c', bold=True)
        else:
            gx = 25 * math.sin(t * 2.5)
            circle(ctx, gx, 0, 56); col(ctx, (1, 1, 1), 0.35); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(11); ctx.stroke()
            ctx.move_to(gx + 40, 40); ctx.line_to(gx + 95, 95); ctx.set_line_width(20); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.restore()


def sc_signoff(ctx, t, lt):
    E.brand_bg(ctx, t, warm=0.35)
    span = T.END - T.SCENES[-1][1]
    push = 1 + 0.07 * ss(0, span, lt)
    sc = 1180 / E.AMA_BUST.get_width()
    ctx.save(); ctx.translate(540, H); ctx.scale(push, push); ctx.scale(1, 1 + 0.006 * math.sin(2 * math.pi * t / 3.2))
    E.draw_img(ctx, E.AMA_BUST, -E.AMA_BUST.get_width() * sc / 2, -E.AMA_BUST.get_height() * sc, sc)
    ctx.restore()
    s_ = pop(t, V['k24'] + 0.05, 0.45)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 470); S(ctx, s_); ctx.rotate(-0.03)
        text(ctx, "Stay curious.", 4, 6, HAND, 150, (0, 0, 0), 0.35, align='c')
        text(ctx, "Stay curious.", 0, 0, HAND, 150, CREAM, align='c')
        ctx.move_to(-300, 40); ctx.curve_to(-100, 24, 120, 30, 300, 44); col(ctx, TERRA); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.restore()
    E.logo_small(ctx, 540, 190, ss(V['k24'] + 0.5, V['k24'] + 1.0, t), 0.9)
    chip(ctx, 540, 640, "Follow for more stories", 48, GOLD, INK, pop(t, V['k24'] + 1.1, 0.35))
    a = ss(V['k24'] + 1.6, V['k24'] + 1.9, t)
    if a > 0:
        lines = wrap(ctx, "What's the wildest thing AI told you with total confidence?", SANS, 50, 860, True)
        h = 70 * len(lines) + 100
        rrect(ctx, 80, 1580 - h / 2, 920, h, 30); col(ctx, (0.06, 0.04, 0.03), 0.8 * a); ctx.fill()
        text(ctx, "COMMENT BELOW", 540, 1580 - h / 2 + 58, SANS, 34, GOLD, a, align='c', bold=True)
        for i, l in enumerate(lines):
            text(ctx, l, 540, 1580 - h / 2 + 120 + i * 70, SANS, 50, (1, 1, 1), a, align='c', bold=True)
    if lt < 0.2:
        col(ctx, (1, 0.96, 0.85), 1 - lt / 0.2); ctx.paint()


FN = {"tv": sc_tv, "title": sc_title, "rules": sc_rules, "samuel": sc_samuel, "clues": sc_clues, "adjust": sc_adjust,
      "selfplay": sc_selfplay, "better": sc_better, "scale": sc_scale, "twist": sc_twist, "jelly": sc_jelly,
      "scoreboards": sc_scoreboards, "confident": sc_confident, "sources": sc_sources, "tips": sc_tips, "signoff": sc_signoff}


def frame(f):
    t = f / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    name, t0 = scene_at(t)
    FN[name](ctx, t, t - t0)
    for n, s in T.SCENES[1:]:
        if s - 0.12 < t < s:
            col(ctx, (1, 0.97, 0.88), ss(s - 0.12, s, t) * 0.8); ctx.paint()
    captions(ctx, t)
    if t < 0.25:
        col(ctx, (0, 0, 0), 1 - t / 0.25); ctx.paint()
    if t > T.END - 0.6:
        col(ctx, (0, 0, 0), ss(T.END - 0.6, T.END, t)); ctx.paint()
    return surf


def render(f0, f1, out):
    tmp = out[:-4] + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                          '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        s = frame(f); s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        for a in sys.argv[2:]:
            frame(int(round(float(a) * FPS))).write_to_png(f'e3_{a}.png')
    elif sys.argv[1] == 'srt':
        srt()
    else:
        render(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
