"""The Curious Past — "How Did AI Start?" full 60-second episode.
Reuses beats 1–2 from pilot.py (shifted by INTRO_LEN) and adds the Ama intro,
beats 3–5 and the Ama outro.
Usage:
  python3 episode.py still 2.0 30.5 ...
  python3 episode.py render F0 F1 out.mp4
"""
BRAND_NAME = "Curious Ama"
import math, random, sys, os, subprocess
import cairo
from gfx import *
import timeline as TL
import pilot as P
from pilot import text, text_w, font, pop, grain, vignette, stick, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI, TERRA, TEAL, BROWN, SANS, TITLE, HAND, MONO

W, H, FPS = TL.W, TL.H, TL.FPS
END = 60.0

# ---------------------------------------------------------------- master timeline (seconds)
INTRO_LEN = 4.4                     # beats 1–2 run on pilot timing shifted by this
B3, B4, B5 = 26.4, 38.0, 49.5       # starts of beats 3, 4, 5
OUTRO = 57.0                        # cut to Ama portrait
VO = [("0a", 0.50), ("0b", 1.70)] + [(k, t + INTRO_LEN) for k, t in TL.VO] + [
    ("3a", B3 + 0.50), ("3b", B3 + 6.60),
    ("4a", B4 + 0.40), ("4b", B4 + 3.00), ("4c", B4 + 5.50),
    ("5a", B5 + 0.40), ("5b", B5 + 4.70), ("5c", OUTRO + 0.70)]

HERE = os.path.dirname(os.path.abspath(__file__))
AMA_WAIST = cairo.ImageSurface.create_from_png(os.path.join(HERE, 'assets/ama_waist.png'))
AMA_BUST = cairo.ImageSurface.create_from_png(os.path.join(HERE, 'assets/ama_bust.png'))
WATCH_IN_IMG = (545, 300)           # pocket-watch centre inside ama_waist.png


def draw_img(ctx, surf, x, y, scale, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale)
    ctx.set_source_surface(surf, 0, 0); ctx.get_source().set_filter(cairo.FILTER_BEST)
    ctx.paint_with_alpha(alpha); ctx.restore()


# ---------------------------------------------------------------- brand backdrop
def brand_bg(ctx, t, warm=0.0):
    vgrad(ctx, 0, 0, H, [(0, mix(hx('#163F44'), hx('#5A3A2A'), warm)), (0.55, mix(hx('#2F7D7A'), hx('#C07A48'), warm)),
                         (1, mix(hx('#1B4E4C'), hx('#7A4A2E'), warm))])
    # faint map grid + meridians
    ctx.set_line_width(2)
    for i in range(-2, 14):
        ctx.move_to(i * 100 + 20 * math.sin(t * .2), 0); ctx.curve_to(i * 100 + 60, 640, i * 100 - 60, 1280, i * 100, H)
    for j in range(0, 21):
        ctx.move_to(0, j * 100); ctx.curve_to(360, j * 100 - 30, 720, j * 100 + 30, W, j * 100)
    col(ctx, CREAM, 0.06); ctx.stroke()
    # slowly turning compass rose
    ctx.save(); ctx.translate(540, 1020); ctx.rotate(t * 0.08)
    for k in range(16):
        L = 760 if k % 4 == 0 else (520 if k % 2 == 0 else 340)
        ctx.save(); ctx.rotate(k * math.pi / 8)
        poly(ctx, [(0, -L), (L * 0.05, 0), (0, L * 0.04), (-L * 0.05, 0)]); col(ctx, GOLD_HI, 0.07); ctx.fill()
        ctx.restore()
    for r in (300, 470, 640):
        circle(ctx, 0, 0, r); col(ctx, GOLD_HI, 0.08); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()
    radial_glow(ctx, 540, 900, 900, hx('#FFE2A0'), 0.18)
    rng = random.Random(11)
    for i in range(40):
        x = (rng.uniform(0, W) + 12 * math.sin(t * .6 + i)) % W; y = (rng.uniform(0, H) - t * rng.uniform(8, 30)) % H
        circle(ctx, x, y, rng.uniform(1.5, 4)); col(ctx, GOLD_HI, rng.uniform(.2, .6)); ctx.fill()


def logo_small(ctx, x, y, a, s=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    font(ctx, TITLE, 74)
    for (dx, dy, c, aa) in ((4, 5, (0, 0, 0), 0.35), (0, 0, None, 1)):
        e = ctx.text_extents(BRAND_NAME)
        ctx.move_to(-e.width / 2 - e.x_bearing + dx, dy); ctx.text_path(BRAND_NAME)
        if c:
            col(ctx, c, aa * a); ctx.fill()
        else:
            col(ctx, hx('#4A2412'), a); ctx.set_line_width(10); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
            col(ctx, CREAM, a); ctx.fill()
    text(ctx, "Everything has a backstory.", 0, 58, "Lora", 34, GOLD_HI, a, align='c', italic=True, bold=True)
    ctx.restore()


def ama_waist(ctx, t, t_in, x_c, bottom, h_target):
    sc = h_target / AMA_WAIST.get_height()
    k = pop(t, t_in, 0.6)
    breathe = 1 + 0.007 * math.sin(2 * math.pi * t / 3.2)
    sway = 0.008 * math.sin(2 * math.pi * t / 4.1)
    w = AMA_WAIST.get_width() * sc
    ctx.save()
    ctx.translate(x_c, bottom + 340 * (1 - k))
    ctx.rotate(sway); ctx.scale(1, breathe)
    ctx.translate(-w / 2, -h_target)
    draw_img(ctx, AMA_WAIST, 0, 0, sc)
    ctx.restore()
    # watch position on screen (approx; ignores tiny sway)
    wx = x_c - w / 2 + WATCH_IN_IMG[0] * sc
    wy = bottom + 340 * (1 - k) - (h_target - WATCH_IN_IMG[1] * sc) * breathe
    return wx, wy


# ---------------------------------------------------------------- INTRO 0 – 4.4
def intro(ctx, t):
    zk = ss(3.75, INTRO_LEN, t)
    brand_bg(ctx, t)
    wx, wy = 0, 0
    ctx.save()
    # dive into the watch at the end
    if zk > 0:
        z = math.exp(math.log(14) * zk ** 2)
        wx0, wy0 = 540 + 230, 1920 - 1250 + 318 * 1250 / AMA_WAIST.get_height()
        ctx.translate(lerp(wx0, 540, zk), lerp(wy0, 960, zk)); ctx.scale(z, z); ctx.translate(-wx0, -wy0)
    logo_small(ctx, 540, 190, ss(0.15, 0.6, t))
    wx, wy = ama_waist(ctx, t, 0.05, 540, H + 40, 1250)
    # pocket-watch glow
    g = ss(2.9, 3.6, t)
    if g > 0:
        radial_glow(ctx, wx, wy, 120 + 360 * g, hx('#FFE09A'), 0.75 * g)
        ctx.save(); ctx.translate(wx, wy); ctx.rotate(t * 0.8)
        for i in range(12):
            ctx.rotate(math.pi / 6); L = (160 + 70 * math.sin(t * 6 + i)) * g
            poly(ctx, [(-6, 50), (0, 50 + L), (6, 50)]); col(ctx, hx('#FFF0C0'), 0.45 * g); ctx.fill()
        ctx.restore()
    # title card
    s_ = pop(t, 2.55, 0.45)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 420); ctx.scale(s_, s_); ctx.rotate(-0.03)
        rrect(ctx, -440, -95, 880, 190, 26); col(ctx, (0, 0, 0), 0.25); ctx.fill()
        rrect(ctx, -440, -105, 880, 190, 26); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "How Did AI Start?", 0, 22, TITLE, 92, INK, align='c')
        ctx.restore()
    ctx.restore()
    if zk > 0:
        col(ctx, hx('#FFF2CC'), ss(0.5, 1.0, zk)); ctx.paint()


# ---------------------------------------------------------------- BEAT 3: 1955 proposal + Dartmouth
PROPOSAL = ["A PROPOSAL FOR THE", "DARTMOUTH SUMMER", "RESEARCH PROJECT ON", "ARTIFICIAL INTELLIGENCE"]


def paper(ctx, t, hl):
    ctx.save()
    rrect(ctx, -380, -540, 760, 1080, 8); col(ctx, (0, 0, 0), 0.25); ctx.fill()
    ctx.translate(-8, -10)
    rrect(ctx, -380, -540, 760, 1080, 8); col(ctx, hx('#FBF5E6')); ctx.fill_preserve(); col(ctx, INK, 0.5); ctx.set_line_width(3); ctx.stroke()
    text(ctx, "August 31, 1955", 320, -470, MONO, 30, INK, 0.8, align='r')
    for i, line in enumerate(PROPOSAL):
        y = -340 + i * 62
        if i == 3 and hl > 0:
            e_w = text_w(ctx, line, MONO, 46, True)
            ctx.save()
            ctx.move_to(-e_w / 2 - 14, y - 40); ctx.line_to(-e_w / 2 - 14 + (e_w + 28) * hl, y - 44)
            ctx.line_to(-e_w / 2 - 14 + (e_w + 28) * hl, y + 14); ctx.line_to(-e_w / 2 - 14, y + 12); ctx.close_path()
            col(ctx, hx('#F6D24A'), 0.85); ctx.fill(); ctx.restore()
        text(ctx, line, 0, y, MONO, 46, INK, align='c', bold=True)
    rng = random.Random(5)
    for r in range(14):
        y = -40 + r * 40
        w = rng.uniform(420, 620) if r % 5 != 4 else rng.uniform(200, 320)
        ctx.rectangle(-310, y, w, 12); col(ctx, INK, 0.18); ctx.fill()
    ctx.restore()


def researchers(ctx, t, lt):
    vgrad(ctx, 0, 0, H, [(0, hx('#E9D6B0')), (1, hx('#D2B27E'))])
    # chalkboard with doodles
    ctx.rectangle(110, 260, 860, 520); col(ctx, hx('#6B4424')); ctx.fill()
    ctx.rectangle(135, 285, 810, 470); col(ctx, hx('#23392F')); ctx.fill()
    chalk = hx('#F1EEE3')
    text(ctx, "What could machines do?", 540, 360, HAND, 62, chalk, ss(0.2, 0.6, lt), align='c')
    icons = [("talk", 260), ("solve", 440), ("play", 620), ("learn", 800)]
    for i, (lab, x) in enumerate(icons):
        a = pop(lt, 1.0 + i * 0.45, 0.35)
        if a <= 0: continue
        ctx.save(); ctx.translate(x, 560); ctx.scale(a, a)
        col(ctx, chalk); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if lab == "talk":
            rrect(ctx, -60, -70, 120, 80, 22); ctx.stroke(); poly(ctx, [(-20, 10), (-36, 40), (0, 10)], False); ctx.stroke()
        elif lab == "solve":
            text(ctx, "2+2", 0, -12, HAND, 64, chalk, align='c')
        elif lab == "play":
            for r in range(3):
                for c in range(3):
                    if (r + c) % 2 == 0:
                        ctx.rectangle(-45 + c * 30, -75 + r * 30, 30, 30); ctx.fill()
            ctx.rectangle(-45, -75, 90, 90); ctx.stroke()
        else:
            circle(ctx, 0, -32, 40); ctx.stroke()
            ctx.move_to(-14, 10); ctx.line_to(14, 10); ctx.move_to(-10, 22); ctx.line_to(10, 22); ctx.stroke()
        text(ctx, lab, 0, 80, HAND, 44, hx('#F3D27E'), align='c')
        ctx.restore()
    # table + four researchers
    bob = lambda i: 4 * math.sin(lt * 2.2 + i)
    specs = [(250, 'curl', hx('#8A5A34'), (4, -4)), (430, 'glasses', TEAL, (6, -2)), (650, None, TERRA, (-4, -2)), (830, 'glasses', GOLD, (-6, -4))]
    for i, (x, hair, acc, look) in enumerate(specs):
        talk = (int(lt * 3) + i) % 4 == 0
        stick(ctx, x, 1330 + bob(i), 0.95, pose=dict(lean=0.0, la1=0.9 if i < 2 else -0.9, la2=1.5 if i < 2 else -1.5,
                                                     ra1=0.7 if i < 2 else -0.7, ra2=1.4 if i < 2 else -1.4, ll1=0.2, rl1=-0.2, tilt=0.05 * math.sin(lt + i)),
              t=t, accent=acc, hair=hair, look=look, mouth='o' if talk else 'smile', blink=1.0 if (lt + i * .7) % 3 < .1 else 0.0)
    ctx.rectangle(130, 1310, 820, 46); col(ctx, hx('#8A5A34')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
    ctx.rectangle(150, 1356, 780, 300); col(ctx, hx('#7A4C2A')); ctx.fill_preserve(); ctx.stroke()
    for px, rot in ((330, -0.1), (560, 0.06), (760, -0.05)):
        ctx.save(); ctx.translate(px, 1300); ctx.rotate(rot); ctx.rectangle(-60, -18, 120, 26); col(ctx, PAPER); ctx.fill_preserve()
        col(ctx, INK); ctx.set_line_width(3); ctx.stroke(); ctx.restore()
    ctx.rectangle(0, 1656, W, 264); col(ctx, hx('#C9A877')); ctx.fill()
    # place/date tag
    s_ = pop(lt, 0.3, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 1780); ctx.scale(s_, s_)
        rrect(ctx, -380, -58, 760, 116, 58); col(ctx, FOREST); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "Dartmouth College · Summer 1956", 0, 16, SANS, 44, CREAM, align='c', bold=True)
        ctx.restore()
    grain(ctx, t, 0.08); vignette(ctx, (0.25, 0.12, 0.04), 0.4, 600, 1250)


def beat3(ctx, t):
    lt = t - B3
    if lt < 6.3:
        vgrad(ctx, 0, 0, H, [(0, hx('#8A5A34')), (1, hx('#6B4424'))])
        rng = random.Random(1)
        for i in range(30):       # wood grain
            y = rng.uniform(0, H); ctx.move_to(0, y); ctx.curve_to(360, y + rng.uniform(-30, 30), 720, y + rng.uniform(-30, 30), W, y + rng.uniform(-20, 20))
            col(ctx, (0, 0, 0), 0.06); ctx.set_line_width(rng.uniform(2, 8)); ctx.stroke()
        sk = ss(0.05, 0.8, lt)
        z = 1 + 0.32 * ss(3.1, 5.2, lt)
        ctx.save(); ctx.translate(540, 960)
        ctx.translate(0, -60 * ss(3.1, 5.2, lt) * 4)
        ctx.scale(z, z)
        ctx.translate(900 * (1 - sk), 0); ctx.rotate(0.25 * (1 - sk) - 0.02)
        paper(ctx, t, ss(3.4, 4.3, lt))
        ctx.restore()
        st = clamp((lt - 0.6) / 0.22)
        if st > 0:
            sc = lerp(1.7, 1.0, 1 - (1 - st) ** 3)
            ctx.save(); ctx.translate(540, 1730); ctx.scale(sc, sc); ctx.rotate(-0.05)
            rrect(ctx, -230, -100, 460, 150, 18); col(ctx, TERRA, st); ctx.set_line_width(10); ctx.stroke()
            text(ctx, "1955", 0, 20, TITLE, 130, TERRA, st, align='c')
            ctx.restore()
        grain(ctx, t, 0.08); vignette(ctx, (0.2, 0.1, 0.04), 0.5, 550, 1200)
    else:
        researchers(ctx, t, lt - 6.3)
        if lt < 6.55:
            col(ctx, (1, 0.96, 0.85), 1 - ss(6.3, 6.55, lt)); ctx.paint()


# ---------------------------------------------------------------- BEAT 4: checkers, self-play
SQ = 104
BX0, BY0 = 540 - 4 * SQ, 640


def checker_moves():
    """A scripted, plausible sequence of diagonal moves. (r0,c0,r1,c1)"""
    return [(5, 0, 4, 1), (2, 1, 3, 2), (5, 2, 4, 3), (2, 3, 3, 4), (6, 1, 5, 0), (1, 2, 2, 1),
            (4, 3, 3, 4), (2, 5, 3, 6), (5, 4, 4, 5), (1, 4, 2, 3), (6, 3, 5, 2), (2, 7, 3, 6),
            (4, 1, 3, 0), (3, 2, 4, 1), (5, 6, 4, 7), (1, 0, 2, 1)]


def initial_pieces():
    P_ = {}
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 1:
                if r < 3: P_[(r, c)] = 'b'
                elif r > 4: P_[(r, c)] = 'r'
    return P_


MOVES = checker_moves()[:8]          # one short practice game, replayed faster and faster


def move_times(lt):
    # slow at first, then faster and faster
    times = []; tt_ = 0.7; d = 0.75
    for i in range(160):
        times.append(tt_); tt_ += d; d = max(0.06, d * (0.7 if tt_ > 2.9 else 1.0))
    return times


TIMES = move_times(0)


def board_state(lt):
    pcs = initial_pieces(); anim = None
    for i, t0 in enumerate(TIMES):
        mv = MOVES[i % len(MOVES)]
        if i >= len(MOVES) and i % len(MOVES) == 0:
            pcs = initial_pieces()           # new practice game
        dur = min(0.45, (TIMES[i + 1] - t0) * 0.9 if i + 1 < len(TIMES) else 0.45)
        if lt < t0:
            break
        r0, c0, r1, c1 = mv
        if (r0, c0) not in pcs:
            continue
        if lt < t0 + dur:
            anim = ((r0, c0), (r1, c1), pcs[(r0, c0)], ease_io((lt - t0) / dur))
            pcs = dict(pcs); del pcs[(r0, c0)]
            break
        pcs = dict(pcs); pcs[(r1, c1)] = pcs.pop((r0, c0))
    games = sum(1 for i, t0 in enumerate(TIMES) if t0 <= lt and i % len(MOVES) == 0)
    return pcs, anim, games


def piece(ctx, x, y, kind, s=1.0):
    c = TERRA if kind == 'r' else hx('#2B2420')
    ellipse(ctx, x, y + 8 * s, 40 * s, 36 * s); col(ctx, (0, 0, 0), 0.35); ctx.fill()
    circle(ctx, x, y + 4 * s, 40 * s); col(ctx, mix(c, (0, 0, 0), 0.3)); ctx.fill()
    circle(ctx, x, y, 40 * s); col(ctx, c); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(4 * s); ctx.stroke()
    circle(ctx, x, y, 26 * s); col(ctx, (1, 1, 1), 0.15); ctx.set_line_width(4 * s); ctx.stroke()


def checkers_board(ctx, lt):
    rrect(ctx, BX0 - 40, BY0 - 40, 8 * SQ + 80, 8 * SQ + 80, 24); col(ctx, hx('#6B3E22')); ctx.fill_preserve()
    col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
    for r in range(8):
        for c in range(8):
            ctx.rectangle(BX0 + c * SQ, BY0 + r * SQ, SQ, SQ)
            col(ctx, CREAM if (r + c) % 2 == 0 else FOREST); ctx.fill()
    pcs, anim, games = board_state(lt)
    for (r, c), k in pcs.items():
        piece(ctx, BX0 + c * SQ + SQ / 2, BY0 + r * SQ + SQ / 2, k)
    if anim:
        (r0, c0), (r1, c1), k, e = anim
        x = lerp(BX0 + c0 * SQ, BX0 + c1 * SQ, e) + SQ / 2; y = lerp(BY0 + r0 * SQ, BY0 + r1 * SQ, e) + SQ / 2 - 30 * math.sin(e * math.pi)
        piece(ctx, x, y, k, 1 + 0.12 * math.sin(e * math.pi))
    return games


def beat4(ctx, t):
    lt = t - B4
    pull = ss(5.7, 7.3, lt)
    # room (visible as we pull back): night window, computer
    vgrad(ctx, 0, 0, H, [(0, hx('#24404A')), (1, hx('#15282E'))])
    z = lerp(1.38, 0.55, pull)
    ctx.save(); ctx.translate(540, 1000); ctx.scale(z, z); ctx.translate(-540, -(BY0 + 4 * SQ))
    ctx.translate(0, 0)
    # window with moon (behind)
    ctx.save(); ctx.translate(540, -520)
    rrect(ctx, -300, -300, 600, 520, 20); col(ctx, hx('#0E1D33')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(10); ctx.stroke()
    circle(ctx, 140, -150, 70); col(ctx, hx('#FFF0C0')); ctx.fill(); circle(ctx, 170, -170, 62); col(ctx, hx('#0E1D33')); ctx.fill()
    rng = random.Random(3)
    for i in range(18):
        circle(ctx, rng.uniform(-280, 280), rng.uniform(-280, 200), rng.uniform(2, 4)); col(ctx, (1, 1, 1), 0.5 + 0.5 * math.sin(t * 3 + i)); ctx.fill()
    ctx.restore()
    # computer cabinet behind the board, with two arms reaching to each side
    ctx.save(); ctx.translate(540, 150)
    rrect(ctx, -330, -260, 660, 380, 24); col(ctx, hx('#B9C4BE')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(9); ctx.stroke()
    for i, rx in enumerate((-200, 200)):
        circle(ctx, rx, -120, 80); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.stroke()
        ctx.save(); ctx.translate(rx, -120); ctx.rotate(t * (3 + i))
        for k in range(3):
            ctx.rotate(2 * math.pi / 3); circle(ctx, 0, -40, 14); col(ctx, INK); ctx.fill()
        ctx.restore()
    rrect(ctx, -110, -200, 220, 150, 14); col(ctx, hx('#2F5F5A')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
    blink = (t % 2.5) < 0.12
    for ex in (-45, 45):
        if blink:
            ctx.move_to(ex - 16, -125); ctx.line_to(ex + 16, -125); col(ctx, hx('#BFF2D8')); ctx.set_line_width(6); ctx.stroke()
        else:
            circle(ctx, ex, -128, 14); col(ctx, hx('#BFF2D8')); ctx.fill()
    ctx.new_sub_path(); ctx.arc(0, -100, 34, 0.3, math.pi - 0.3); col(ctx, hx('#BFF2D8')); ctx.set_line_width(6); ctx.stroke()
    rng = random.Random(int(t * 6))
    for c in range(10):
        circle(ctx, -280 + c * 62, 60, 12); col(ctx, [TERRA, GOLD, TEAL][c % 3] if rng.random() < .5 else hx('#6E7A74')); ctx.fill()
    ctx.restore()
    # two arms: one plays the black side (top), one plays the red side (bottom)
    for side in (-1, 1):
        reach = 0.5 + 0.5 * math.sin(t * (5 + 9 * ss(3, 5, lt)) + (0 if side < 0 else math.pi))
        sx_, sy_ = 540 + side * 330, 190
        if side < 0:
            ex_, ey_ = 60, 420
            hx_, hy_ = BX0 + 60 + 180 * reach, BY0 + 40 + 120 * reach
        else:
            ex_, ey_ = 1060, 1000
            hx_, hy_ = BX0 + 8 * SQ - 60 - 180 * reach, BY0 + 8 * SQ - 40 - 120 * reach
        limb(ctx, [(sx_, sy_), (ex_, ey_), (hx_, hy_)], 26, hx('#8E9A94'), 7)
        circle(ctx, hx_, hy_, 30); col(ctx, GOLD); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    games = checkers_board(ctx, lt)
    ctx.restore()
    # labels after pull-back
    for side, lab, c, pos in ((-1, "ME", hx('#2B2420'), (235, 690)), (1, "ALSO ME", TERRA, (835, 1300))):
        s_ = pop(lt, 7.6 + (0.35 if side > 0 else 0), 0.35)
        if s_ > 0:
            ctx.save(); ctx.translate(*pos); ctx.scale(s_, s_)
            wpill = text_w(ctx, lab, SANS, 48, True) + 70
            rrect(ctx, -wpill / 2, -45, wpill, 90, 45); col(ctx, c); ctx.fill_preserve(); col(ctx, CREAM); ctx.set_line_width(5); ctx.stroke()
            text(ctx, lab, 0, 17, SANS, 48, CREAM, align='c', bold=True)
            ctx.restore()
    # Zzz
    if pull > 0.5:
        for i in range(3):
            ph = ((t * 0.6) + i / 3) % 1
            text(ctx, "z", 790 + 60 * ph + i * 10, 520 - 160 * ph - i * 20, HAND, 50 + 30 * ph, CREAM, (1 - ph) * ss(0.5, 1, pull))
    # practice-game counter (illustrative) during speed-up
    ca = ss(3.0, 3.4, lt) * (1 - ss(5.6, 6.0, lt))
    if ca > 0:
        rrect(ctx, 290, 330, 500, 100, 50); col(ctx, PAPER, ca); ctx.fill_preserve(); col(ctx, INK, ca); ctx.set_line_width(6); ctx.stroke()
        text(ctx, f"Practice game {max(1, games)}", 540, 397, SANS, 46, INK, ca, align='c', bold=True)
    # caption
    text(ctx, "Arthur Samuel’s checkers program, 1950s", 540, 1870, SANS, 34, CREAM, 0.75 * ss(0.3, 0.8, lt), align='c')
    grain(ctx, t, 0.05); vignette(ctx, (0, 0, 0), 0.45, 600, 1250)
    if lt < 0.25:
        col(ctx, (1, 0.96, 0.85), 1 - lt / 0.25); ctx.paint()


# ---------------------------------------------------------------- BEAT 5: back to chat, then Ama
def beat5_chat(ctx, t):
    lt = t - B5
    vgrad(ctx, 0, 0, H, [(0, hx('#0E2B32')), (1, hx('#1C4A50'))])
    ctx.save(); ctx.translate(0, 14); rrect(ctx, 80, 360, 920, 1150, 48); col(ctx, (0, 0, 0), 0.25); ctx.fill(); ctx.restore()
    rrect(ctx, 80, 360, 920, 1150, 48); col(ctx, PAPER); ctx.fill()
    ctx.save(); rrect(ctx, 80, 360, 920, 1150, 48); ctx.clip()
    ctx.rectangle(80, 360, 920, 130); col(ctx, hx('#EFE5D1')); ctx.fill(); ctx.restore()
    circle(ctx, 160, 425, 34); col(ctx, TEAL); ctx.fill()
    text(ctx, "Chat", 215, 418, SANS, 44, INK, bold=True)
    circle(ctx, 222, 446, 7); col(ctx, hx('#3FAE6A')); ctx.fill()
    text(ctx, "online", 236, 455, SANS, 28, INK, 0.55)
    # previous message
    bw = text_w(ctx, "Hello.", SANS, 44) + 70
    rrect(ctx, 950 - bw, 540, bw, 90, 45); col(ctx, TEAL); ctx.fill()
    text(ctx, "Hello.", 950 - 35, 600, SANS, 44, (1, 1, 1), align='r')
    q = "Are you a human?"
    n = int(clamp((lt - 0.4) / 1.1) * len(q) + 0.999) if lt > 0.4 else 0
    sent = lt > 1.7
    if sent:
        s_ = pop(lt, 1.7, 0.3)
        bw = text_w(ctx, q, SANS, 44) + 70
        ctx.save(); ctx.translate(950, 705); ctx.scale(s_, s_); ctx.translate(-950, -705)
        rrect(ctx, 950 - bw, 660, bw, 90, 45); col(ctx, TEAL); ctx.fill()
        text(ctx, q, 950 - 35, 720, SANS, 44, (1, 1, 1), align='r'); ctx.restore()
    if 2.0 < lt < 2.9:
        rrect(ctx, 130, 790, 190, 90, 45); col(ctx, hx('#E8DFCC')); ctx.fill()
        for i in range(3):
            b = max(0.0, math.sin(t * 7 - i * .9)); circle(ctx, 180 + i * 45, 835 - 10 * b, 11); col(ctx, INK, .35 + .4 * b); ctx.fill()
    if lt >= 2.9:
        r = "What do you think? :)"
        s_ = pop(lt, 2.9, 0.3); bw = text_w(ctx, r, SANS, 44) + 70
        ctx.save(); ctx.translate(130, 835); ctx.scale(s_, s_); ctx.translate(-130, -835)
        rrect(ctx, 130, 790, bw, 90, 45); col(ctx, hx('#E8DFCC')); ctx.fill()
        text(ctx, r, 165, 850, SANS, 44, INK); ctx.restore()
    # input bar
    rrect(ctx, 120, 1380, 840, 100, 50); col(ctx, (1, 1, 1)); ctx.fill_preserve(); col(ctx, hx('#D8D0BE')); ctx.set_line_width(3); ctx.stroke()
    typed = q[:n] if not sent else ""
    if typed:
        text(ctx, typed, 165, 1447, SANS, 46, INK)
    else:
        text(ctx, "Message", 165, 1447, SANS, 46, INK, 0.3)
    cx = 165 + (text_w(ctx, typed, SANS, 46) + 4 if typed else 0)
    if (lt % 1.0) < 0.55 or not sent:
        ctx.rectangle(cx, 1402, 5, 58); col(ctx, FOREST); ctx.fill()
    # the big question, then a held beat
    qa = ss(5.2, 5.6, lt)
    if qa > 0:
        col(ctx, (0.05, 0.1, 0.1), 0.55 * qa); ctx.paint()
        sc = 0.9 + 0.1 * qa + 0.03 * math.sin(t * 3)
        ctx.save(); ctx.translate(540, 1100); ctx.scale(sc, sc)
        text(ctx, "Could you tell?", 0, 0, TITLE, 104, CREAM, qa, align='c')
        ctx.restore()
    if lt < 0.25:
        col(ctx, (0, 0, 0), 1 - lt / 0.25); ctx.paint()


def outro(ctx, t):
    lt = t - OUTRO
    brand_bg(ctx, t, warm=0.35)
    push = 1 + 0.07 * ss(0, END - OUTRO, lt)
    sc = 1180 / AMA_BUST.get_width()
    ctx.save(); ctx.translate(540, H); ctx.scale(push, push)
    breathe = 1 + 0.006 * math.sin(2 * math.pi * t / 3.2)
    ctx.scale(1, breathe)
    draw_img(ctx, AMA_BUST, -AMA_BUST.get_width() * sc / 2, -AMA_BUST.get_height() * sc, sc)
    ctx.restore()
    s_ = pop(lt, 0.8, 0.45)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 470); ctx.scale(s_, s_); ctx.rotate(-0.03)
        text(ctx, "Stay curious.", 4, 6, HAND, 150, (0, 0, 0), 0.35, align='c')
        text(ctx, "Stay curious.", 0, 0, HAND, 150, CREAM, align='c')
        ctx.move_to(-300, 40); ctx.curve_to(-100, 24, 120, 30, 300, 44); col(ctx, TERRA); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.restore()
    logo_small(ctx, 540, 190, ss(1.4, 1.9, lt), 0.9)
    if lt < 0.2:
        col(ctx, (1, 0.96, 0.85), 1 - lt / 0.2); ctx.paint()


# ---------------------------------------------------------------- master
def frame(f):
    t = f / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    if t < INTRO_LEN:
        intro(ctx, t)
    elif t < B3:
        lt = t - INTRO_LEN
        if lt < TL.ZOOM_END + 0.15:
            P.beat1_chat(ctx, lt)
            if lt > TL.ZOOM_END - 0.15:
                col(ctx, hx('#12241E'), ss(TL.ZOOM_END - 0.15, TL.ZOOM_END, lt)); ctx.paint()
        elif lt < TL.CARD_IN:
            P.iris(ctx, lt, P.beat1_1950)
        elif lt < TL.CARD_OUT[0]:
            k = ss(TL.CARD_IN, TL.CARD_IN + 0.3, lt)
            P.beat1_1950(ctx, lt)
            ctx.save(); ctx.translate(W * (1 - k), 0); P.chalkboard(ctx, lt); ctx.restore()
        else:
            a, b = TL.CARD_OUT
            k = ss(a, b, lt)
            if k < 1:
                P.chalkboard(ctx, lt, -H * k)
            ctx.save(); ctx.translate(0, H * (1 - k)); P.beat2_game(ctx, lt); ctx.restore()
        if lt < 0.3:
            col(ctx, hx('#FFF2CC'), 1 - lt / 0.3); ctx.paint()
        if t > B3 - 0.3:   # page-turn to the proposal
            col(ctx, (1, 0.96, 0.85), ss(B3 - 0.3, B3, t)); ctx.paint()
    elif t < B4:
        beat3(ctx, t)
        if t > B4 - 0.3:
            col(ctx, (1, 0.96, 0.85), ss(B4 - 0.3, B4, t)); ctx.paint()
    elif t < B5:
        beat4(ctx, t)
        if t > B5 - 0.3:
            col(ctx, (0, 0, 0), ss(B5 - 0.3, B5, t)); ctx.paint()
    elif t < OUTRO:
        beat5_chat(ctx, t)
        if t > OUTRO - 0.15:
            col(ctx, (1, 0.96, 0.85), ss(OUTRO - 0.15, OUTRO, t)); ctx.paint()
    else:
        outro(ctx, t)
    if t < 0.2:
        col(ctx, (0, 0, 0), 1 - t / 0.2); ctx.paint()
    if t > END - 0.5:
        col(ctx, (0, 0, 0), ss(END - 0.5, END, t)); ctx.paint()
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
            frame(int(round(float(a) * FPS))).write_to_png(f'ep_{a}.png')
    else:
        render(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
