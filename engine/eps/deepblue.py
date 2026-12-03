"""Curious Ama · "The Computer That Beat the Chess Champion" (Deep Blue, 1997). Rewritten 2026-12-03 around the game-1 bug, the cheating accusation and Kasparov's human+computer idea."""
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
QUESTION = "Coolest problem AI helped you solve?"
SO_GAP = 0.8
ASSETS = os.path.join(KIT, 'engine', 'assets', 'history')
PH_DB = os.path.join(ASSETS, 'deep-blue-chm.jpg')
PH_GK = os.path.join(ASSETS, 'kasparov-1988.jpg')
GLYPH = "DejaVu Sans"

LINES = [
    ("a1", "A computer beat the world chess champion…", 0.12, "hook"),
    ("a2", "…and the game of chess was never the same.", 0.2, None),
    ("a3", "Here's how it happened.", 0.5, "title"),
    ("b1", "May, 1997. New York.", 1.6, "rematch"),
    ("b2", "World champion Garry Kasparov sits down for a rematch with IBM's Deep Blue.", 0.2, None),
    ("b3", "He'd beaten it just one year before.", 0.2, None),
    ("c1", "Game one. Kasparov is winning.", 0.5, "game1"),
    ("c2", "Then Deep Blue plays a move that makes no sense.", 0.2, None),
    ("c3", "Kasparov may have figured a move that weird must be genius, like the machine saw something he couldn't.", 0.4, "genius"),
    ("c4", "Years later, a Deep Blue engineer said it was likely a bug.", 0.45, None),
    ("d1", "In game two, Kasparov gave up in a position experts later found he could have saved.", 0.55, "game2"),
    ("d2", "He was so rattled, he accused IBM of secretly having a human help.", 0.35, "accuse"),
    ("d3", "IBM said no.", 0.2, None),
    ("e1", "Deep Blue won the match.", 0.5, "result"),
    ("e2", "The first time a computer beat a reigning world champion in a match.", 0.2, None),
    ("f1", "But here's the twist.", 0.6, "twist"),
    ("f2", "Kasparov didn't quit on computers.", 0.2, None),
    ("f3", "A year later, he invented a new kind of chess: a human and a computer on the same team.", 0.3, None),
    ("g1", "Today, players from beginners to world champions train with a computer partner.", 0.45, "today"),
    ("g2", "And that's how most of us use AI now. Not against it. With it.", 0.3, None),
    ("q1", "What's the coolest problem AI has helped you solve?", 1.0, "question"),
    ("q2", "Drop it in the comments.", 0.3, None),
]
SEGMAP = {"a1": [0, 0], "a2": [1, 1], "a3": [2, 2], "b1": [3, 5], "b2": [6, 6], "b3": [7, 7], "c1": [8, 9], "c2": [10, 10],
          "c3": [11, 12], "c4": [13, 13], "d1": [14, 15], "d2": [16, 17], "d3": [18, 18], "e1": [19, 19], "e2": [20, 20],
          "f1": [21, 21], "f2": [22, 22], "f3": [23, 24], "g1": [25, 25], "g2": [26, 28], "q1": [29, 29], "q2": [30, 30]}

NAVY0, NAVY1 = hx('#0C1A2E'), hx('#16304F')
BLUE, BLUE_HI = hx('#1E64C8'), hx('#7FB2FF')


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
def navy(ctx): vgrad(ctx, 0, 0, H, [(0, NAVY0), (1, NAVY1)])


BOARD_POS = {(0, 6): '♜', (1, 3): '♛', (2, 5): '♚', (4, 2): '♙', (5, 6): '♔', (6, 0): '♖', (6, 4): '♕', (3, 7): '♟', (2, 1): '♟', (4, 5): '♘'}


def board_with_pieces(ctx, x0, y0, sq, t, rook_move=0.0, flash=0.0):
    mini_board(ctx, x0, y0, sq, CREAM, hx('#3D5A80'))
    rrect(ctx, x0 - 10, y0 - 10, sq * 8 + 20, sq * 8 + 20, 10); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
    for (c, r), ch in BOARD_POS.items():
        if (c, r) == (0, 6): continue
        white = ch in '♙♔♖♕♘'
        piece(ctx, ch, x0 + c * sq + sq / 2, y0 + r * sq + sq * 0.82, sq * 0.85, (1, 1, 1) if white else hx('#1A1A1A'), outline=INK if white else CREAM)
    # Deep Blue's (black) rook: slides from a7... to an odd square
    k = ease_io(rook_move); c = lerp(0, 3, k); r = lerp(6, 7, k)
    piece(ctx, '♜', x0 + c * sq + sq / 2, y0 + r * sq + sq * 0.82, sq * 0.85, hx('#1A1A1A'), outline=CREAM)
    if flash > 0:
        rrect(ctx, x0 + 3 * sq, y0 + 7 * sq, sq, sq, 6); col(ctx, TERRA, 0.5 * flash); ctx.fill()


def eval_bar(ctx, x, y, h, v, a=1.0):
    """v in [-1, 1]: + favours white (Kasparov)."""
    rrect(ctx, x, y, 44, h, 10); col(ctx, hx('#1A1A1A'), a); ctx.fill()
    hw = h * (0.5 + 0.45 * v)
    rrect(ctx, x, y + h - hw, 44, hw, 10); col(ctx, (1, 1, 1), a); ctx.fill()


def sc_hook(ctx, t, lt, R):
    V = R.V
    navy(ctx)
    radial_glow(ctx, 760, 760, 600, BLUE, 0.35)
    cabinet(ctx, 780, 880, 0.78, t)
    ctx.save(); ctx.translate(260, 900)
    circle(ctx, 0, -230, 80); col(ctx, hx('#05080D')); ctx.fill()
    poly(ctx, [(-150, 170), (-120, -120), (120, -120), (150, 170)]); ctx.fill()
    ctx.restore()
    ctx.rectangle(60, 1080, 960, 30); col(ctx, hx('#2A1A10')); ctx.fill()
    chess_clock(ctx, 420, 1000, 0.5, t)
    # the champion's king tips over on "beat"
    k = ss(V['a1'] + 0.9, V['a1'] + 1.6, t)
    ctx.save(); ctx.translate(640, 1060); ctx.rotate(1.45 * ease_io(k)); piece(ctx, '♔', 0, 0, 150, (1, 1, 1)); ctx.restore()
    chip(ctx, 540, 300, "CHAMPION vs. COMPUTER", 58, CREAM, INK, 1.0)
    stamp(ctx, t, V['a2'] + 1.2, 540, 500, "NEVER THE SAME", fill=BLUE, ink=(1, 1, 1), size=84, w=820, rot=-0.05)
    label(ctx, "Dramatization", 160, 1180, 0.9, size=28)
    grain(ctx, t, 0.05)


def sc_rematch(ctx, t, lt, R):
    V = R.V
    navy(ctx)
    chip(ctx, 540, 280, "New York · May 1997", 50, CREAM, INK, pop(lt, 0.15, 0.35))
    a = pop(t, V['b2'] + 0.1, 0.4)
    if a > 0:
        photo(ctx, PH_GK, 300, 660, 380, 440, a=min(1, a), rot=-0.03)
        label(ctx, "Garry Kasparov, 1988", 300, 925, min(1, a), size=28)
        label(ctx, "Photo: Rob Croes / Anefo, Nationaal Archief · CC0", 300, 970, min(1, a) * 0.9, size=20)
        cabinet(ctx, 790, 780, 0.55, t)
        label(ctx, "IBM Deep Blue (drawn)", 790, 970, min(1, a), size=28)
        text(ctx, "vs", 610, 720, TITLE, 80, GOLD_HI, min(1, a), align='c')
    chip(ctx, 540, 1170, "1996: Kasparov won, 4–2", 46, GOLD, INK, pop(t, V['b3'] + 0.2, 0.35))


def sc_game1(ctx, t, lt, R):
    V = R.V
    navy(ctx)
    chip(ctx, 540, 280, "Game 1", 52, CREAM, INK, pop(lt, 0.1, 0.35))
    sq = 92; x0 = 540 - 4 * sq - 30; y0 = 400
    board_with_pieces(ctx, x0, y0, sq, t, rook_move=ss(V['c2'] + 1.4, V['c2'] + 2.0, t), flash=ss(V['c2'] + 2.0, V['c2'] + 2.3, t))
    eval_bar(ctx, x0 + 8 * sq + 30, y0, 8 * sq, lerp(0.2, 0.85, ss(V['c1'] + 0.6, V['c1'] + 1.8, t)))
    a = ss(V['c2'] + 2.1, V['c2'] + 2.4, t)
    if a > 0:
        text(ctx, "??", x0 + 3.5 * sq, y0 + 7 * sq - 10, TITLE, 90, TERRA, a, align='c')
        chip(ctx, 540, 1200, "A move that makes no sense", 44, TERRA, CREAM, pop(t, V['c2'] + 2.2, 0.35))
    elif t > V['c1'] + 1.0:
        chip(ctx, 540, 1200, "Kasparov is winning", 44, CREAM, INK, pop(t, V['c1'] + 1.0, 0.35))
    label(ctx, "Illustrative position", 540, 1290, 0.85, size=24)


def sc_genius(ctx, t, lt, R):
    V = R.V
    navy(ctx)
    # Kasparov silhouette thinking, with a "genius?" thought cloud
    ctx.save(); ctx.translate(320, 1000)
    circle(ctx, 0, -230, 90); col(ctx, hx('#05080D')); ctx.fill()
    poly(ctx, [(-170, 200), (-130, -120), (130, -120), (170, 200)]); ctx.fill()
    ctx.restore()
    a = ss(V['c3'] + 0.3, V['c3'] + 0.6, t) * (1 - ss(V['c4'] - 0.2, V['c4'] + 0.1, t))
    if a > 0:
        for (dx, dy, r) in ((420, 700, 18), (470, 640, 28)):
            circle(ctx, dx, dy, r); col(ctx, CREAM, a); ctx.fill()
        rrect(ctx, 400, 300, 520, 300, 120); col(ctx, CREAM, a); ctx.fill()
        piece(ctx, '♜', 560, 520, 170, hx('#1A1A1A'), a=a, outline=GOLD)
        text(ctx, "genius?", 760, 470, TITLE, 64, BLUE, a, align='c')
        # little sparkles
        for k in range(5):
            an = t * 2 + k * 1.25; circle(ctx, 660 + 200 * math.cos(an), 450 + 110 * math.sin(an), 7); col(ctx, GOLD_HI, a); ctx.fill()
    # reveal: it was likely a bug
    s_ = pop(t, V['c4'] + 0.6, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(590, 470); S(ctx, s_); ctx.rotate(-0.05)
        rrect(ctx, -260, -150, 520, 300, 30); col(ctx, TERRA); ctx.fill_preserve(); col(ctx, CREAM); ctx.set_line_width(8); ctx.stroke()
        # bug icon
        ellipse(ctx, -130, 0, 60, 80); col(ctx, CREAM); ctx.fill()
        for sgn in (-1, 1):
            for k in range(3):
                ctx.move_to(-130 + sgn * 50, -40 + k * 40); ctx.line_to(-130 + sgn * 100, -60 + k * 50)
        ctx.move_to(-150, -78); ctx.line_to(-170, -120); ctx.move_to(-110, -78); ctx.line_to(-90, -120)
        col(ctx, CREAM); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        text(ctx, "BUG", 90, 40, TITLE, 110, CREAM, align='c')
        ctx.restore()
        label(ctx, "Murray Campbell, Deep Blue team, interview (2012)", 540, 1210, s_, size=26)


def sc_game2(ctx, t, lt, R):
    V = R.V
    navy(ctx)
    chip(ctx, 540, 280, "Game 2", 52, CREAM, INK, pop(lt, 0.1, 0.35))
    k = ss(V['d1'] + 1.2, V['d1'] + 2.0, t)
    ctx.save(); ctx.translate(540, 820); ctx.rotate(1.45 * ease_io(k)); piece(ctx, '♔', 0, 0, 320, (1, 1, 1)); ctx.restore()
    chip(ctx, 540, 1000, "Kasparov resigns", 46, CREAM, INK, pop(t, V['d1'] + 2.0, 0.35))
    s_ = pop(t, V['d1'] + 3.4, 0.35)
    if s_ > 0:
        chip(ctx, 540, 1120, "Later analysis: he could have drawn", 40, GOLD, INK, s_)


def sc_accuse(ctx, t, lt, R):
    V = R.V
    navy(ctx)
    cabinet(ctx, 540, 900, 0.8, t, lights=0.6)
    # a hidden human peeking out from behind the cabinet
    a = ss(V['d2'] + 1.2, V['d2'] + 1.6, t) * (1 - ss(V['d3'], V['d3'] + 0.3, t))
    if a > 0:
        ctx.save(); ctx.translate(700 + 40 * a, 560)
        circle(ctx, 0, 0, 60); col(ctx, hx('#E6C9A8'), a); ctx.fill()
        circle(ctx, -18, -6, 7); circle(ctx, 18, -6, 7); col(ctx, INK, a); ctx.fill()
        ctx.restore()
        text(ctx, "?", 860, 520, TITLE, 140, GOLD_HI, a, align='c')
        chip(ctx, 540, 300, "A human helping?", 52, GOLD, INK, a)
    stamp(ctx, t, V['d3'] + 0.1, 540, 330, "IBM: NO", fill=CREAM, ink=INK, size=92, w=520, rot=0.05)
    label(ctx, "Dramatization · IBM denied any human help during games", 540, 1240, 0.9, size=26)


def sc_result(ctx, t, lt, R):
    V = R.V
    navy(ctx)
    chip(ctx, 540, 290, "Final score", 50, CREAM, INK, pop(lt, 0.15, 0.35))
    s_ = pop(t, V['e1'] + 0.2, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(520, 640); S(ctx, s_)
        rrect(ctx, -400, -130, 800, 260, 24); col(ctx, BLUE); ctx.fill_preserve(); col(ctx, CREAM); ctx.set_line_width(7); ctx.stroke()
        text(ctx, "Deep Blue 3½", 0, -15, TITLE, 76, (1, 1, 1), align='c')
        text(ctx, "Kasparov 2½", 0, 80, TITLE, 60, CREAM, 0.85, align='c')
        ctx.restore()
    stamp(ctx, t, V['e2'] + 1.0, 540, 1020, "A FIRST", fill=GOLD, ink=INK, size=96, w=520, rot=-0.05)


def sc_twist(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#EBD7B2'))])
    stamp(ctx, t, V['f1'] + 0.3, 540, 320, "THE TWIST", fill=TERRA, ink=CREAM, size=84, w=620, rot=-0.04)
    a = ss(V['f3'] + 0.6, V['f3'] + 1.0, t)
    if a > 0:
        chip(ctx, 540, 470, "1998 · “Advanced chess”", 46, GOLD, INK, pop(t, V['f3'] + 0.6, 0.35))
        # human + laptop on the same side of the board
        sq = 54; x0 = 540 - 4 * sq; y0 = 900
        mini_board(ctx, x0, y0, sq, CREAM, FOREST)
        stick(ctx, 330, 840, 0.75, pose=dict(ll1=1.4, rl1=1.4, ll2=-1.4, rl2=-1.4, la1=0.6, ra1=-0.9, ra2=-0.6, tilt=0.0), t=t,
              accent=TEAL, hair='curl', look=(10, 4), mouth='smile')
        ctx.save(); ctx.translate(760, 760)
        rrect(ctx, -110, -80, 220, 150, 12); col(ctx, hx('#2B2E33')); ctx.fill()
        rrect(ctx, -96, -66, 192, 122, 8); col(ctx, hx('#7FB2FF')); ctx.fill()
        piece(ctx, '♞', 0, 40, 90, (1, 1, 1))
        poly(ctx, [(-140, 70), (140, 70), (170, 100), (-170, 100)]); col(ctx, hx('#3A3E44')); ctx.fill()
        ctx.restore()
        chip(ctx, 540, 1240 - 0, "Same team", 54, TEAL, (1, 1, 1), pop(t, V['f3'] + 2.4, 0.35), outline=None)


def sc_today(ctx, t, lt, R):
    V = R.V
    E.brand_bg(ctx, t)
    # phone with a board and an engine panel
    ctx.save(); ctx.translate(540, 760)
    rrect(ctx, -250, -430, 500, 860, 60); col(ctx, hx('#111317')); ctx.fill()
    rrect(ctx, -232, -412, 464, 824, 46); col(ctx, hx('#FBF8F0')); ctx.fill()
    ctx.restore()
    mini_board(ctx, 540 - 200, 420, 50, CREAM, hx('#3D5A80'))
    eval_bar(ctx, 540 + 210 - 4, 420, 400, 0.3 + 0.2 * math.sin(t))
    rrect(ctx, 330, 860, 420, 110, 20); col(ctx, hx('#E8DFCC')); ctx.fill()
    text(ctx, "Best move: Nf3", 540, 930, MONO, 36, INK, align='c', bold=True)
    chip(ctx, 330, 1060, "beginners", 40, CREAM, INK, pop(t, V['g1'] + 0.9, 0.3))
    chip(ctx, 750, 1060, "champions", 40, GOLD, INK, pop(t, V['g1'] + 2.2, 0.3))
    # "Not against it. With it."
    a = ss(V['g2'] + 2.2, V['g2'] + 2.5, t)
    if a > 0:
        col(ctx, hx('#0C1A2E'), 0.88 * a); ctx.paint()
        text(ctx, "NOT against it.", 540, 620, TITLE, 84, CREAM, a, align='c')
        ctx.move_to(260, 595); ctx.line_to(820, 595); col(ctx, TERRA, a); ctx.set_line_width(10); ctx.stroke()
    stamp(ctx, t, V['g2'] + 3.3, 540, 820, "WITH IT.", fill=TEAL, ink=(1, 1, 1), size=110, w=560, rot=-0.04)


def sc_question(ctx, t, lt, R):
    V = R.V
    E.brand_bg(ctx, t)
    ama(ctx, t, R.SC['question'] + 0.05, 600, H + 40, 1100)
    s_ = pop(t, V['q1'] + 0.4, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 470); S(ctx, s_); ctx.rotate(-0.03)
        rrect(ctx, -330, -120, 660, 240, 30); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "Problem? Solved!", 0, -20, TITLE, 64, INK, align='c')
        text(ctx, "with AI as a teammate", 0, 60, SANS, 38, TERRA, align='c', bold=True)
        ctx.restore()


SCENES = {"hook": sc_hook, "rematch": sc_rematch, "game1": sc_game1, "genius": sc_genius, "game2": sc_game2,
          "accuse": sc_accuse, "result": sc_result, "twist": sc_twist, "today": sc_today, "question": sc_question}


def DIPS(R):
    return [(R.end('d1') + 0.05, R.V['d2'] - 0.05)]


def sfx(R, X):
    V = R.V
    for i in range(int(R.end('a2'))): X.add(X.click(.03, 1500, 5000, 150), 0.2 + i * 1.0, .12, -.2)   # clock ticks
    X.add(X.thump(70, .5), V['a1'] + 1.5, .35)                                    # king falls
    X.add(X.thump(90, .35), V['a2'] + 1.2, .45)                                   # NEVER THE SAME
    X.add(X.whoosh(.6), R.SC['title'] - 0.2, .25)
    X.add(X.thump(240, .12), V['b3'] + 0.2, .2)
    X.add(X.whoosh(.5), V['c2'] + 1.4, .2); X.add(X.thump(200, .12), V['c2'] + 2.0, .25)
    for k, m in enumerate((76, 81)): X.add(X.bell(X.midi(m), .7), V['c3'] + 0.5 + k * .08, .05)
    X.add(X.thump(90, .35), V['c4'] + 0.6, .4)                                    # BUG
    X.add(X.thump(60, .6), V['d1'] + 1.9, .4)                                     # king falls
    X.add(X.thump(90, .35), V['d3'] + 0.1, .45)                                   # IBM: NO
    X.add(X.thump(80, .4), V['e1'] + 0.2, .35)
    X.add(X.thump(90, .35), V['e2'] + 1.0, .4)                                    # A FIRST
    X.add(X.thump(90, .35), V['f1'] + 0.3, .4)                                    # THE TWIST
    for k, m in enumerate((72, 76, 79)): X.add(X.bell(X.midi(m), .9), V['f3'] + 2.4 + k * .08, .05)
    X.add(X.blip(1000, .06), V['g1'] + 0.9, .06); X.add(X.blip(1300, .06), V['g1'] + 2.2, .06)
    X.add(X.thump(90, .35), V['g2'] + 3.3, .45)                                   # WITH IT
    for k, m in enumerate((74, 78, 81, 86)): X.add(X.bell(X.midi(m), 1.2), R.LT + .05 + k * .1, .035)
