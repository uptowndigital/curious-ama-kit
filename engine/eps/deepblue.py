"""Curious Ama · "The Computer That Beat the World Chess Champion" (Deep Blue, 1996–1997)."""
import math, random, os
import cairo
from gfx import *
import pilot as P
import episode as E
from pilot import text, text_w, font, pop, grain, vignette, stick, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI, TERRA, TEAL, SANS, TITLE, HAND, MONO
from series import chip, wrap, stamp, label, photo, S, ama, W, H, KIT
from eps.eliza import bubble

SLUG = 'CuriousAma_Ep_DeepBlue'
TITLE_LINES = [("The Computer", 'ink'), ("That Beat the", 'ink'), ("Chess Champion", 'terra')]
QUESTION = "Who taught you to play chess?"
SO_GAP = 0.8
ASSETS = os.path.join(KIT, 'engine', 'assets', 'history')
PH_DB = os.path.join(ASSETS, 'deep-blue-chm.jpg')
PH_GK = os.path.join(ASSETS, 'kasparov-1988.jpg')
GLYPH = "DejaVu Sans"

LINES = [
    ("a1", "The world chess champion beat this computer.", 0.12, "hook"),
    ("a2", "One year later… it came back for revenge.", 0.2, None),
    ("a3", "This is the rematch that made headlines in 1997.", 0.5, "title"),
    ("b1", "Rewind to 1996.", 0.45, "y1996"),
    ("b2", "Garry Kasparov faced IBM's Deep Blue.", 0.2, None),
    ("b3", "Deep Blue won the very first game!", 0.3, None),
    ("b4", "But Kasparov came back and won the match, four to two.", 0.3, None),
    ("c1", "So IBM's team, including Feng-hsiung Hsu, Murray Campbell and Joe Hoane, upgraded the machine.", 0.55, "team"),
    ("c2", "Special chess chips helped it check about 200 million positions every second, then score which moves looked best.", 0.45, "search"),
    ("d1", "May, 1997. New York.", 0.6, "rematch"),
    ("d2", "After five games, the match was tied.", 0.3, None),
    ("d3", "On May 11, in game six, Kasparov resigned.", 0.45, None),
    ("d4", "Deep Blue won, three and a half to two and a half.", 0.3, None),
    ("e1", "Remember our checkers episode?", 0.6, "compare"),
    ("e2", "Games gave researchers a clear way to test machines.", 0.2, None),
    ("e3", "But Deep Blue did just one thing: play chess.", 0.3, None),
    ("e4", "Today's AI can write stories and make pictures.", 0.3, None),
    ("e5", "Deep Blue couldn't even say hello.", 0.25, None),
    ("q1", "Who taught you to play chess?", 0.6, "question"),
    ("q2", "Tell me the story in the comments.", 0.4, None),
]
SEGMAP = {"a1": [0, 0], "a2": [1, 2], "a3": [3, 3], "b1": [4, 4], "b2": [5, 5], "b3": [6, 6], "b4": [7, 7], "c1": [8, 9],
          "c2": [10, 11], "d1": [12, 14], "d2": [15, 15], "d3": [16, 17], "d4": [18, 19], "e1": [20, 20], "e2": [21, 21],
          "e3": [22, 23], "e4": [24, 24], "e5": [25, 25], "q1": [26, 26], "q2": [27, 27]}

NAVY0, NAVY1 = hx('#0C1A2E'), hx('#16304F')
BLUE, BLUE_HI = hx('#1E64C8'), hx('#7FB2FF')
DB_RESULTS_97 = ['L', 'W', 'D', 'D', 'D', 'W']      # 1997, from Deep Blue's side


# ---------------------------------------------------------------- props
def cabinet(ctx, x, y, s, t, lights=1.0):
    """Drawn Deep Blue-style cabinet (dark tower with blue panel lights)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -160, -520, 320, 820, 18); col(ctx, hx('#101418')); ctx.fill_preserve(); col(ctx, hx('#3A4A60')); ctx.set_line_width(6); ctx.stroke()
    rrect(ctx, -130, -490, 260, 120, 10); col(ctx, BLUE); ctx.fill()
    text(ctx, "IBM", 0, -410, SANS, 60, (1, 1, 1), align='c', bold=True)
    rng = random.Random(int(t * 8))
    for r in range(16):
        for c in range(6):
            on = rng.random() < 0.5 * lights + 0.1
            ctx.rectangle(-110 + c * 38, -330 + r * 36, 24, 14); col(ctx, BLUE_HI if on else hx('#22324A')); ctx.fill()
    ctx.restore()


def piece(ctx, ch, x, y, size, c=(1, 1, 1), a=1.0, outline=INK):
    font(ctx, GLYPH, size)
    e = ctx.text_extents(ch)
    ctx.move_to(x - e.width / 2 - e.x_bearing, y); ctx.text_path(ch)
    col(ctx, c, a); ctx.fill_preserve(); col(ctx, outline, a); ctx.set_line_width(3); ctx.stroke()


def chess_clock(ctx, x, y, s, t, run=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -230, -110, 460, 220, 26); col(ctx, hx('#6B3E22')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
    for i, sx in enumerate((-110, 110)):
        circle(ctx, sx, 0, 82); col(ctx, CREAM); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        an = t * (1.2 if i == 0 else 0.2) * run
        ctx.move_to(sx, 0); ctx.line_to(sx + 60 * math.sin(an), -60 * math.cos(an)); col(ctx, TERRA if i == 0 else INK); ctx.set_line_width(6); ctx.stroke()
        rrect(ctx, sx - 30, -140, 60, 30, 8); col(ctx, INK); ctx.fill()
    ctx.restore()


def mini_board(ctx, x0, y0, sq, light=CREAM, dark=hx('#3D5A80')):
    for r in range(8):
        for c in range(8):
            ctx.rectangle(x0 + c * sq, y0 + r * sq, sq, sq); col(ctx, light if (r + c) % 2 == 0 else dark); ctx.fill()


def tile(ctx, x, y, n, res, a=1.0, s=1.0):
    """Game result tile from Deep Blue's side: W (blue), L (gray), D (half)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fill = {'W': BLUE, 'L': hx('#5B6470'), 'D': hx('#8C7A4E')}[res]
    rrect(ctx, -70, -90, 140, 180, 18); col(ctx, fill, a); ctx.fill_preserve(); col(ctx, CREAM, a); ctx.set_line_width(5); ctx.stroke()
    text(ctx, f"G{n}", 0, -40, SANS, 34, CREAM, a * 0.85, align='c', bold=True)
    text(ctx, {'W': "WIN", 'L': "LOSS", 'D': "DRAW"}[res], 0, 40, SANS, 34, (1, 1, 1), a, align='c', bold=True)
    ctx.restore()


# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, NAVY0), (1, NAVY1)])
    radial_glow(ctx, 760, 760, 600, BLUE, 0.35)
    cabinet(ctx, 780, 880, 0.78, t)
    # player silhouette at the board (left)
    ctx.save(); ctx.translate(260, 900)
    circle(ctx, 0, -230, 80); col(ctx, hx('#05080D')); ctx.fill()
    poly(ctx, [(-150, 170), (-120, -120), (120, -120), (150, 170)]); ctx.fill()
    ctx.restore()
    ctx.rectangle(60, 1080, 960, 30); col(ctx, hx('#2A1A10')); ctx.fill()
    chess_clock(ctx, 540, 1000, 0.62, t)
    chip(ctx, 540, 300, "CHAMPION vs. COMPUTER", 58, CREAM, INK, 1.0)
    # 1996 result appears, then REMATCH
    a = ss(V['a1'] + 0.8, V['a1'] + 1.1, t) * (1 - ss(V['a2'] - 0.1, V['a2'] + 0.2, t))
    label(ctx, "1996: Kasparov wins the match", 540, 440, a, size=40)
    stamp(ctx, t, V['a2'] + 1.0, 540, 470, "REMATCH", fill=TERRA, ink=CREAM, size=96, w=600, rot=-0.06)
    label(ctx, "Dramatization", 160, 1180, 0.9, size=28)
    grain(ctx, t, 0.05)


def sc_1996(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, NAVY0), (1, NAVY1)])
    chip(ctx, 540, 280, "Philadelphia · February 1996", 46, CREAM, INK, pop(lt, 0.15, 0.35))
    a = pop(t, V['b2'] + 0.1, 0.4)
    if a > 0:
        photo(ctx, PH_GK, 300, 640, 380, 440, a=min(1, a), rot=-0.03)
        label(ctx, "Garry Kasparov, 1988", 300, 905, min(1, a), size=28)
        label(ctx, "Photo: Rob Croes / Anefo, Nationaal Archief · CC0", 300, 950, min(1, a) * 0.9, size=20)
        cabinet(ctx, 790, 760, 0.55, t)
        label(ctx, "IBM Deep Blue (drawn)", 790, 950, min(1, a), size=28)
        text(ctx, "vs", 610, 700, TITLE, 80, GOLD_HI, min(1, a), align='c')
    # game 1 marker, then match card
    a1 = ss(V['b3'] + 0.2, V['b3'] + 0.5, t) * (1 - ss(V['b4'] + 1.2, V['b4'] + 1.5, t))
    tile(ctx, 540, 1150, 1, 'W', a1)
    if a1 > 0: label(ctx, "Game 1 · Deep Blue wins", 540, 1275, a1, size=30)
    s_ = pop(t, V['b4'] + 1.3, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 1160); S(ctx, s_)
        rrect(ctx, -400, -110, 800, 220, 24); col(ctx, CREAM); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
        text(ctx, "MATCH", 0, -45, SANS, 36, INK, 0.7, align='c', bold=True)
        text(ctx, "Kasparov 4 – 2", 0, 50, TITLE, 76, TERRA, align='c')
        ctx.restore()


def sc_team(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, NAVY0), (1, NAVY1)])
    photo(ctx, PH_DB, 540, 620, 640, 600, a=pop(lt, 0.1, 0.4), rot=0.02)
    label(ctx, "Deep Blue on display, 2007 (cropped)", 540, 965, ss(0.3, 0.6, lt), size=28)
    label(ctx, "Photo: James the photographer · CC BY 2.0", 540, 1010, ss(0.3, 0.6, lt) * 0.9, size=22)
    a = ss(V['c1'] + 1.6, V['c1'] + 2.0, t)
    if a > 0:
        names = "Feng-hsiung Hsu · Murray Campbell · Joe Hoane"
        rrect(ctx, 80, 1090, 920, 150, 20); col(ctx, CREAM, a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
        text(ctx, "IBM TEAM INCLUDED", 540, 1140, SANS, 30, INK, a * 0.7, align='c', bold=True)
        text(ctx, names, 540, 1200, SANS, 34, INK, a, align='c', bold=True)
    stamp(ctx, t, R.end('c1') - 0.9, 540, 300, "UPGRADED", fill=BLUE, ink=(1, 1, 1), size=80, w=560)


def sc_search(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, NAVY0), (1, NAVY1)])
    t0 = V['c2']
    # chip
    s_ = pop(t, t0 + 0.2, 0.35)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 360); S(ctx, s_)
        rrect(ctx, -130, -130, 260, 260, 20); col(ctx, hx('#1A1F26')); ctx.fill_preserve(); col(ctx, GOLD); ctx.set_line_width(6); ctx.stroke()
        for k in range(8):
            ctx.rectangle(-150, -112 + k * 30, 20, 12); ctx.rectangle(130, -112 + k * 30, 20, 12)
        col(ctx, GOLD); ctx.fill()
        piece(ctx, "♞", 0, 50, 140, CREAM, outline=GOLD)
        ctx.restore()
    # move tree fans out then narrows
    root = (540, 600)
    fan = ss(t0 + 1.5, t0 + 3.5, t); narrow = ss(t0 + 5.2, t0 + 6.6, t)
    rng = random.Random(3)
    best = (2, 1)
    for i in range(5):
        x1 = 140 + i * 200; y1 = 820
        a = fan * (1 - 0.8 * narrow * (i != best[0]))
        if a <= 0.02: continue
        ctx.move_to(*root); ctx.line_to(x1, y1); col(ctx, BLUE_HI, a); ctx.set_line_width(4); ctx.stroke()
        circle(ctx, x1, y1, 16); col(ctx, BLUE_HI, a); ctx.fill()
        for j in range(3):
            x2 = x1 - 60 + j * 60; y2 = 1020
            b = a * ss(0.4, 1.0, fan) * (1 - 0.8 * narrow * ((i, j) != best))
            ctx.move_to(x1, y1); ctx.line_to(x2, y2); col(ctx, BLUE_HI, b); ctx.set_line_width(3); ctx.stroke()
            circle(ctx, x2, y2, 10); col(ctx, BLUE_HI, b); ctx.fill()
            sc = f"{rng.uniform(-2, 2):+.1f}" if (i, j) != best else "+1.4"
            if b > 0.3: text(ctx, sc, x2, y2 + 46, MONO, 24, GOLD_HI if (i, j) == best else CREAM, b, align='c', bold=True)
    if narrow > 0.5:
        circle(ctx, 140 + best[0] * 200 - 60 + best[1] * 60, 1020, 24); col(ctx, GOLD_HI, narrow); ctx.set_line_width(6); ctx.stroke()
    circle(ctx, *root, 22); col(ctx, GOLD); ctx.fill()
    # counter
    c = int(200_000_000 * ss(t0 + 2.0, t0 + 3.6, t))
    if t > t0 + 2.0:
        chip(ctx, 540, 1200, f"~{c:,} positions / second", 40, BLUE, (1, 1, 1), 1.0, outline=None)
    label(ctx, "Illustrative move tree", 540, 270, 0.9, size=26)


def sc_rematch(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, NAVY0), (1, NAVY1)])
    chip(ctx, 540, 290, "New York · May 1997", 50, CREAM, INK, pop(lt, 0.2, 0.35))
    for i, res in enumerate(DB_RESULTS_97):
        tt = (V['d2'] + 0.1 + i * 0.3) if i < 5 else (V['d3'] + 1.6)
        x = 220 + (i % 3) * 310; y = 560 + (i // 3) * 240
        sc_ = pop(t, tt, 0.3)
        tile(ctx, x, y, i + 1, res, a=min(1, sc_ * 3), s=max(sc_, 0.02))
    # tied after five: 2.5 – 2.5
    a = ss(V['d2'] + 1.8, V['d2'] + 2.1, t) * (1 - ss(V['d3'] + 0.3, V['d3'] + 0.6, t))
    if a > 0:
        rrect(ctx, 200, 1000, 680, 140, 20); col(ctx, CREAM, a); ctx.fill()
        text(ctx, "Tied: 2½ – 2½", 540, 1092, TITLE, 64, INK, a, align='c')
    s_ = pop(t, V['d4'] + 0.3, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(520, 1080); S(ctx, s_)
        rrect(ctx, -400, -130, 800, 260, 24); col(ctx, BLUE); ctx.fill_preserve(); col(ctx, CREAM); ctx.set_line_width(7); ctx.stroke()
        text(ctx, "Deep Blue 3½", 0, -15, TITLE, 76, (1, 1, 1), align='c')
        text(ctx, "Kasparov 2½", 0, 80, TITLE, 60, CREAM, 0.85, align='c')
        ctx.restore()
    if V['d3'] + 0.6 < t < V['d4'] + 0.3:       # resignation beat: king tips over
        k = ss(V['d3'] + 0.6, V['d3'] + 1.4, t)
        ctx.save(); ctx.translate(540, 1120); ctx.rotate(1.4 * ease_io(k))
        piece(ctx, "♚", 0, 0, 220, CREAM, outline=INK); ctx.restore()
        label(ctx, "Game 6 · May 11 · Kasparov resigns", 540, 1260, 1.0, size=30)


def sc_compare(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#EBD7B2'))])
    # checker -> chess piece match cut
    k = ss(V['e2'] - 0.2, V['e2'] + 0.3, t)
    a0 = 1 - ss(V['e3'] - 0.2, V['e3'] + 0.2, t)
    if a0 > 0:
        ctx.save(); ctx.translate(540, 620)
        if k < 0.5:
            E.piece(ctx, 0, 0, 'r', 2.6 * (1 - 2 * k) + 0.05)
        else:
            piece(ctx, "♛", 0, 90, 320 * (2 * k - 1), hx('#2A2A2A'), a=a0, outline=GOLD)
        ctx.restore()
        chip(ctx, 540, 960, "Games = clear tests", 46, TEAL, (1, 1, 1), pop(t, V['e2'] + 0.8, 0.35) * a0, outline=None)
    # two panels
    a1 = ss(V['e3'] - 0.1, V['e3'] + 0.3, t)
    if a1 > 0:
        rrect(ctx, 70, 290, 420, 640, 26); col(ctx, NAVY1, a1); ctx.fill_preserve(); col(ctx, INK, a1); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "Deep Blue", 280, 360, TITLE, 54, CREAM, a1, align='c')
        mini_board(ctx, 128, 420, 38)
        text(ctx, "Chess. Only chess.", 280, 830, SANS, 34, GOLD_HI, a1, align='c', bold=True)
    a2 = ss(V['e4'] - 0.1, V['e4'] + 0.3, t)
    if a2 > 0:
        rrect(ctx, 520, 290, 420, 640, 26); col(ctx, PAPER, a2); ctx.fill_preserve(); col(ctx, INK, a2); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "Generative AI", 730, 360, TITLE, 46, INK, a2, align='c')
        for i in range(5):
            rrect(ctx, 565, 420 + i * 36, 330 - (i == 4) * 130, 16, 8); col(ctx, hx('#BFB29A'), a2); ctx.fill()
        rrect(ctx, 565, 620, 330, 180, 16); col(ctx, hx('#9CC7C3'), a2); ctx.fill()
        poly(ctx, [(585, 790), (670, 690), (740, 760), (800, 710), (880, 790)]); col(ctx, TEAL, a2); ctx.fill()
        circle(ctx, 845, 660, 22); col(ctx, GOLD, a2); ctx.fill()
        text(ctx, "Text, images & more", 730, 860, SANS, 32, INK, a2, align='c', bold=True)
    a3 = ss(V['e5'] - 0.1, V['e5'] + 0.2, t)
    if a3 > 0:
        bubble(ctx, 120, 990, 330, 110, CREAM, ["Hello?"], INK, a=a3, tail='l', size=46)
        bubble(ctx, 620, 1040, 300, 110, NAVY1, ["…"], CREAM, a=ss(V['e5'] + 0.6, V['e5'] + 0.8, t), tail='r', size=60)


def sc_question(ctx, t, lt, R):
    V = R.V
    E.brand_bg(ctx, t)
    ama(ctx, t, R.SC['question'] + 0.05, 600, H + 40, 1100)
    s_ = pop(t, V['q1'] + 0.3, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 450); S(ctx, s_); ctx.rotate(-0.03)
        mini_board(ctx, -160, -160, 40, CREAM, FOREST)
        rrect(ctx, -170, -170, 340, 340, 8); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        piece(ctx, "♔", -60, 50, 130, (1, 1, 1)); piece(ctx, "♚", 70, 50, 130, hx('#222222'), outline=CREAM)
        ctx.restore()


SCENES = {"hook": sc_hook, "y1996": sc_1996, "team": sc_team, "search": sc_search, "rematch": sc_rematch,
          "compare": sc_compare, "question": sc_question}


def DIPS(R):
    return [(R.end('d3') + 0.05, R.V['d4'] - 0.05)]


def sfx(R, X):
    V = R.V
    for i in range(int((R.end('a2')) * 1.0)): X.add(X.click(.03, 1500, 5000, 150), 0.2 + i * 1.0, .12, -.2)   # clock ticks
    X.add(X.thump(90, .35), V['a2'] + 1.0, .45)                                   # REMATCH stamp
    X.add(X.whoosh(.6), R.SC['title'] - 0.2, .25)
    X.add(X.thump(240, .12), V['b3'] + 0.2, .25)
    X.add(X.thump(80, .4), V['b4'] + 1.3, .35)
    X.add(X.thump(90, .35), R.end('c1') - 0.9, .4)                                # UPGRADED
    for k in range(12): X.add(X.blip(900 + 60 * k, .04), V['c2'] + 2.0 + k * 0.13, .04)
    for k, m in enumerate((76, 81)): X.add(X.bell(X.midi(m), .7), V['c2'] + 6.6 + k * .08, .06)
    for i in range(5): X.add(X.thump(220, .1), V['d2'] + 0.1 + i * 0.3, .2)
    X.add(X.thump(60, .6), V['d3'] + 1.4, .4)                                     # king falls
    X.add(X.thump(240, .1), V['d3'] + 1.6, .25)
    for k, m in enumerate((72, 76, 79, 84)): X.add(X.bell(X.midi(m), 1.0), V['d4'] + 0.3 + k * .08, .06)
    X.add(X.blip(700, .1), V['e5'] + 0.6, .05)
    for k, m in enumerate((74, 78, 81, 86)): X.add(X.bell(X.midi(m), 1.2), R.LT + .05 + k * .1, .035)
