"""Curious Ama · "Why We Say 'Thank You' to Chatbots" (the ELIZA effect, 1966)."""
import math, random, os
import cairo
from gfx import *
import pilot as P
import episode as E
from pilot import text, text_w, pop, grain, vignette, stick, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI, TERRA, TEAL, SANS, TITLE, HAND, MONO, SEPIA_INK
from series import chip, wrap, stamp, label, S, ama, W, H

SLUG = 'CuriousAma_Ep_ELIZA'
TITLE_LINES = [("Why We Say", 'ink'), ("“Thank You” to", 'ink'), ("Chatbots", 'terra')]
QUESTION = 'When did you last thank a chatbot?'
SO_GAP = 0.8

LINES = [
    ("k1", "Ever said “thank you” to a chatbot?", 0.12, "hook"),
    ("k2", "Yeah… me too.", 0.6, None),
    ("k3", "That's called the ELIZA effect, and it goes back to 1966.", 0.2, None),
    ("t1", "Here's the story, and why it happens to all of us.", 0.5, "title"),
    ("c1", "Remember our checkers episode? A computer learned to play a game.", 0.4, "checkers"),
    ("m1", "At MIT, Joseph Weizenbaum tried something different:", 0.45, "mit"),
    ("m2", "could a computer hold a conversation?", 0.2, None),
    ("e1", "His program, ELIZA, ran a script called DOCTOR that copied the style of a therapist.", 0.45, "eliza"),
    ("x1", "Type, “I'm worried about my family,”", 0.4, "exchange"),
    ("x2", "and it might answer, “Tell me more about your family.”", 0.3, None),
    ("r1", "Sounds like listening, right?", 0.55, "rules"),
    ("r2", "Underneath, it was spotting key words and using rules to turn your words back into a question.", 0.75, None),
    ("s1", "Here's the part that stuck with Weizenbaum.", 0.55, "secretary"),
    ("s2", "His secretary had watched him build it for months.", 0.25, None),
    ("s3", "She knew it was just a program.", 0.25, None),
    ("s4", "After only a few exchanges, she asked him to leave the room.", 0.35, None),
    ("f1", "Today we call that the ELIZA effect:", 0.75, "effect"),
    ("f2", "when a machine starts to feel like someone, like it gets you.", 0.2, None),
    ("f3", "And it didn't stay in 1966.", 0.45, None),
    ("p1", "So next time a friend thanks their chatbot, you can tell them,", 0.55, "friends"),
    ("p2", "“That's the ELIZA effect.”", 0.15, None),
    ("q1", "When did you last catch yourself doing it?", 0.6, "question"),
    ("q2", "Tell me in the comments.", 0.3, None),
]
SEGMAP = {"c1": [4, 5], "m1": [6, 6], "m2": [7, 7], "e1": [8, 9], "x1": [10, 11],
          "x2": [12, 13], "r1": [14, 14], "r2": [15, 16], "s1": [17, 17], "s2": [18, 18], "s3": [19, 19], "s4": [20, 20],
          }   # f1..q2 come from the second take (ending rewritten 2026-12-03): see TAILMAP
# k1..k3 and t1 come from a third take (new opening, 2026-12-03). Line WAVs live in the episode's vo/ folder.

USER_LINE = "I'M WORRIED ABOUT MY FAMILY"
BOT_LINE = "TELL ME MORE ABOUT YOUR FAMILY"
BEIGE, BEIGE_D = hx('#DCCDA8'), hx('#B7A47A')
WALL0, WALL1 = hx('#E9D7B4'), hx('#D2B88C')


# ---------------------------------------------------------------- props
def teletype(ctx, cx, cy, s, lines, t, caret=True):
    """Paper terminal. lines = [(prefix, text, nchars_shown, color)]; newest at the bottom, just above the platen."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    # paper
    ph = 120 + 74 * max(1, len(lines))
    ctx.save(); ctx.rotate(-0.01)
    ctx.rectangle(-320, -150 - ph, 640, ph + 30); col(ctx, hx('#FBF6EA')); ctx.fill_preserve(); col(ctx, SEPIA_INK, 0.5); ctx.set_line_width(3); ctx.stroke()
    for i in range(int(ph / 38)):
        circle(ctx, -302, -150 - ph + 22 + i * 38, 6); circle(ctx, 302, -150 - ph + 22 + i * 38, 6); col(ctx, SEPIA_INK, 0.22); ctx.fill()
    y = -150 - ph + 90
    for (pre, tx, n, c) in lines:
        shown = tx[:max(0, int(n))]
        text(ctx, pre, -280, y, MONO, 24, SEPIA_INK, 0.6, bold=True)
        text(ctx, shown, -280 + text_w(ctx, pre, MONO, 24, True), y, MONO, 24, c, bold=True)
        last = (pre, tx, n, c)
        y += 74
    if caret and (t % 0.8) < 0.45:
        pre, tx, n, c = lines[-1] if lines else ("", "", 0, INK)
        xx = -280 + text_w(ctx, pre + tx[:max(0, int(n))], MONO, 24, True) + 4
        ctx.rectangle(xx, y - 74 - 22, 14, 26); col(ctx, SEPIA_INK, 0.8); ctx.fill()
    ctx.restore()
    # body
    rrect(ctx, -320, -160, 640, 300, 40); col(ctx, BEIGE); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(8); ctx.stroke()
    rrect(ctx, -300, -180, 600, 70, 30); col(ctx, hx('#4A4A44')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.stroke()   # platen
    for k in range(4):
        for j in range(11):
            kx = -250 + j * 50 + (k % 2) * 16; ky = -40 + k * 44
            circle(ctx, kx, ky, 17); col(ctx, hx('#2F2B26')); ctx.fill_preserve(); col(ctx, hx('#EDE3CC'), 0.6); ctx.set_line_width(2); ctx.stroke()
    ctx.restore()


def mainframe(ctx, x, y, s, t):
    """IBM 7094-style row: tape drives + console (drawn, not the photo)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for i in range(2):
        cx = -330 + i * 230
        rrect(ctx, cx - 100, -420, 200, 560, 10); col(ctx, hx('#C9CDC6')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(7); ctx.stroke()
        rrect(ctx, cx - 82, -395, 164, 260, 8); col(ctx, hx('#A9B0A8')); ctx.fill()
        for ry, sp in ((-325, 1.3 + i * .2), (-205, -1.1 - i * .2)):
            circle(ctx, cx, ry, 52); col(ctx, hx('#3C3F3B')); ctx.fill()
            ctx.save(); ctx.translate(cx, ry); ctx.rotate(t * sp)
            for k in range(3):
                ctx.rotate(2 * math.pi / 3); circle(ctx, 0, -28, 9); col(ctx, hx('#C9CDC6')); ctx.fill()
            ctx.restore(); circle(ctx, cx, ry, 10); col(ctx, hx('#C9CDC6')); ctx.fill()
    # console
    rrect(ctx, 140, -260, 300, 400, 12); col(ctx, hx('#BFC4BC')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(7); ctx.stroke()
    rng = random.Random(int(t * 6))
    for r in range(6):
        for c in range(7):
            on = rng.random() < 0.45
            circle(ctx, 175 + c * 38, -215 + r * 34, 9); col(ctx, hx('#F6C451') if on else hx('#6B6A60')); ctx.fill()
    ctx.rectangle(160, -10, 260, 120); col(ctx, hx('#9FA69C')); ctx.fill()
    ctx.restore()


def office_bg(ctx, t, dark=0.0):
    vgrad(ctx, 0, 0, H, [(0, mix(WALL0, hx('#4A3A2A'), dark)), (1, mix(WALL1, hx('#2E2218'), dark))])
    ctx.rectangle(0, 1240, W, 700); col(ctx, mix(hx('#A57E52'), hx('#3A2A1C'), dark)); ctx.fill()
    ctx.move_to(0, 1240); ctx.line_to(W, 1240); col(ctx, SEPIA_INK); ctx.set_line_width(6); ctx.stroke()


def door(ctx, x, y, w, h, openk, sign=None, sign_a=1.0):
    """Door in its frame; (x, y) top-left of frame. openk 0 closed -> 1 open (swings toward viewer)."""
    ctx.rectangle(x - 18, y - 18, w + 36, h + 18); col(ctx, hx('#6B4A2E')); ctx.fill()
    ctx.rectangle(x, y, w, h); col(ctx, hx('#24190F')); ctx.fill()
    pw = w * (1 - 0.82 * openk)
    poly(ctx, [(x, y), (x + pw, y - 30 * openk), (x + pw, y + h + 30 * openk), (x, y + h)])
    col(ctx, hx('#9A6B42')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(6); ctx.stroke()
    if openk < 0.6:
        circle(ctx, x + pw - 28, y + h * 0.55, 10); col(ctx, GOLD); ctx.fill()
        for (yy, hh) in ((y + 60, h * 0.35), (y + h * 0.5, h * 0.4)):
            ctx.rectangle(x + 30 * (1 - openk), yy, pw - 60 * (1 - openk), hh); col(ctx, SEPIA_INK, 0.35); ctx.set_line_width(4); ctx.stroke()
    if sign and openk < 0.3 and sign_a > 0:
        rrect(ctx, x + pw / 2 - 110, y + 120, 220, 70, 10); col(ctx, PAPER, sign_a); ctx.fill_preserve(); col(ctx, SEPIA_INK, sign_a); ctx.set_line_width(4); ctx.stroke()
        text(ctx, sign, x + pw / 2, y + 168, SANS, 34, TERRA, sign_a, align='c', bold=True)


def mustache(ctx):
    ctx.move_to(0, 12); ctx.curve_to(-10, 4, -26, 6, -32, 16); ctx.curve_to(-20, 14, -8, 18, 0, 15)
    ctx.curve_to(8, 18, 20, 14, 32, 16); ctx.curve_to(26, 6, 10, 4, 0, 12); ctx.close_path(); col(ctx, SEPIA_INK); ctx.fill()


def joe(ctx, x, y, s, t, pose=None, mouth='smile', look=(0, 0)):
    """Joseph Weizenbaum (drawn stand-in): glasses, mustache, bushy hair."""
    def extra(c):
        mustache(c)
        for i in range(6):
            c.new_sub_path(); c.arc(-38 + i * 15, -48, 14, math.pi, 2 * math.pi)
        col(c, SEPIA_INK); c.set_line_width(8); c.stroke()
    return stick(ctx, x, y, s, pose=pose, t=t, accent=hx('#7A5A3A'), hair='glasses', look=look, mouth=mouth, ink=SEPIA_INK,
                 head_fill=hx('#F4E7CB'), extra=extra)


def typist_back(ctx, x, y, s, t, turn=0.0, point=0.0):
    """Woman seated at a desk, seen from behind (bun, cardigan). turn: head turns toward the viewer's right."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # chair
    rrect(ctx, -110, -20, 220, 40, 14); col(ctx, hx('#5B3B26')); ctx.fill()
    ctx.rectangle(-12, 20, 24, 150); ctx.fill()
    # torso
    poly(ctx, [(-95, -10), (-70, -230), (70, -230), (95, -10)]); col(ctx, hx('#7A8F6A')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(7); ctx.stroke()
    # arms toward the keyboard, typing jitter
    for sx in (-1, 1):
        jy = 4 * math.sin(t * 22 + sx) * (1 - point)
        ctx.move_to(sx * 72, -210); ctx.line_to(sx * 120, -110 + jy); ctx.line_to(sx * 70, -140 + jy)
        col(ctx, hx('#7A8F6A')); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    if point > 0:     # right arm lifts and points to the door
        a = lerp(0.2, -1.25, point)
        ctx.move_to(72, -210); ctx.line_to(72 + 150 * math.cos(a), -210 + 150 * math.sin(a))
        col(ctx, hx('#7A8F6A')); ctx.set_line_width(26); ctx.stroke()
        circle(ctx, 72 + 165 * math.cos(a), -210 + 165 * math.sin(a), 16); col(ctx, hx('#8A5A3C')); ctx.fill()
    # head + bun, turning
    ctx.save(); ctx.translate(18 * turn, -300)
    circle(ctx, 0, 0, 66); col(ctx, hx('#3A2416')); ctx.fill()
    if turn > 0.2:
        ellipse(ctx, 40 * turn, 10, 30 * turn, 46); col(ctx, hx('#8A5A3C')); ctx.fill()
        circle(ctx, 30 + 22 * turn, 0, 6); col(ctx, SEPIA_INK, min(1, turn * 2)); ctx.fill()
    circle(ctx, -10 * turn, -66, 30); col(ctx, hx('#2A190E')); ctx.fill()
    ctx.restore()
    ctx.restore()


def bubble(ctx, x, y, w, h, fill, lines, tc, a=1.0, tail=None, size=40):
    if a <= 0: return
    rrect(ctx, x, y, w, h, 36); col(ctx, fill, a); ctx.fill()
    if tail == 'l': poly(ctx, [(x + 40, y + h - 4), (x + 18, y + h + 34), (x + 90, y + h - 4)]); col(ctx, fill, a); ctx.fill()
    if tail == 'r': poly(ctx, [(x + w - 40, y + h - 4), (x + w - 18, y + h + 34), (x + w - 90, y + h - 4)]); col(ctx, fill, a); ctx.fill()
    for i, l in enumerate(lines):
        text(ctx, l, x + 34, y + 62 + i * (size + 14), SANS, size, tc, a, bold=True)


def board(ctx, x0, y0, sq, t, slide=0.0):
    rrect(ctx, x0 - 18, y0 - 18, 8 * sq + 36, 8 * sq + 36, 14); col(ctx, hx('#6B3E22')); ctx.fill()
    for r in range(8):
        for c in range(8):
            ctx.rectangle(x0 + c * sq, y0 + r * sq, sq, sq); col(ctx, CREAM if (r + c) % 2 == 0 else FOREST); ctx.fill()
    pcs = [((r, c), ('b' if r < 3 else 'r')) for r in range(8) for c in range(8) if (r + c) % 2 and (r < 3 or r > 4)]
    for (r, c), kd in pcs:
        E.piece(ctx, x0 + c * sq + sq / 2, y0 + r * sq + sq / 2, kd, sq / 104)
    k = (t * 0.9) % 2; k = k if k < 1 else 2 - k; e = ease_io(k)
    mx, my = lerp(3, 4, e), lerp(4, 3, e)
    px = x0 + mx * sq + sq / 2 + slide * 900; py = y0 + my * sq + sq / 2 - slide * 120
    E.piece(ctx, px, py, 'r', sq / 104 * (1 + 0.3 * slide))


# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t, lt, R):
    """Opens on the viewer's own habit: a chat where they've just typed 'Thank you!!'."""
    V = R.V
    E.brand_bg(ctx, t)
    phone(ctx, 540, 800, 560, 860, "Chatbot")
    say(ctx, 790, 520, 1.0, "Thank you!!", TEAL, (1, 1, 1), 'r', size=50)            # on screen from frame 0
    say(ctx, 290, 680, pop(t, V['k1'] + 1.0, 0.3), "Anytime!", hx('#E8DFCC'), INK, 'l', size=46)
    chip(ctx, 540, 1180, "Me too!", 56, GOLD, INK, pop(t, V['k2'] + 0.05, 0.35) * (1 - ss(V['k3'] + 0.2, V['k3'] + 0.4, t)))
    stamp(ctx, t, V['k3'] + 0.5, 540, 820, "THE ELIZA EFFECT", fill=GOLD, ink=INK, size=78, w=900, rot=-0.05)
    stamp(ctx, t, R.end('k3') - 1.0, 540, 1150, "1966", fill=TERRA, ink=CREAM, size=100, w=380, rot=0.06)
    if t < 0.12: chip(ctx, 540, 280, "Be honest…", 50, CREAM, INK, 1.0)
    else: chip(ctx, 540, 280, "Be honest…", 50, CREAM, INK, 1 - ss(V['k3'], V['k3'] + 0.3, t))


def sc_checkers(ctx, t, lt, R):
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#EBD7B2'))])
    slide = ss(R.end('c1') - 0.8, R.end('c1') + 0.4, t)
    board(ctx, 220, 420, 80, t, slide)
    chip(ctx, 540, 290, "Last time: a computer learns checkers", 40, TEAL, (1, 1, 1), pop(lt, 0.2, 0.35), outline=None)
    grain(ctx, t, 0.05)


def sc_mit(ctx, t, lt, R):
    V = R.V
    P.sepia_bg(ctx, t)
    mainframe(ctx, 640, 880, 0.82, t)
    ctx.rectangle(0, 1240, W, 700); col(ctx, hx('#C9A877')); ctx.fill()
    joe(ctx, 200, 1090, 1.15, t, pose=dict(ll1=0.12, rl1=-0.12, ll2=0, rl2=0, la1=0.4, la2=0.3, ra1=-0.6 - 0.3 * ss(V['m2'], V['m2'] + .3, t), ra2=-1.6 * ss(V['m2'], V['m2'] + .3, t), tilt=0.06),
        mouth='hmm' if t < V['m2'] else 'smile', look=(8, -4))
    chip(ctx, 540, 280, "MIT · 1966", 54, PAPER, SEPIA_INK, pop(lt, 0.2, 0.35), outline=SEPIA_INK)
    label(ctx, "Joseph Weizenbaum", 210, 720, ss(V['m1'] + 0.8, V['m1'] + 1.1, t), size=34)
    s_ = pop(t, V['m2'] - 0.05, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(560, 420); S(ctx, s_)
        bubble(ctx, -330, -90, 660, 190, PAPER, ["Can a computer hold", "a conversation?"], SEPIA_INK, tail='l', size=46)
        ctx.restore()
    label(ctx, "Drawn after the IBM 7094 system named in the 1966 paper", 540, 1290, ss(lt - 0.5, lt, 1.0) * 0.9, size=26)
    P.grain(ctx, t, 0.12); P.film_fx(ctx, t, 0.6); vignette(ctx, (0.25, 0.12, 0.04), 0.5, 520, 1200)


def sc_eliza(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#E8D2A8'))])
    a0 = V['e1']
    s_ = pop(t, a0 + 0.3, 0.45)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 470); S(ctx, s_); ctx.rotate(-0.03)
        rrect(ctx, -400, -150, 800, 300, 30); col(ctx, INK); ctx.fill()
        text(ctx, "ELIZA", 0, 55, TITLE, 190, GOLD_HI, align='c')
        ctx.restore()
    # script card: DOCTOR with a little couch
    s_ = pop(t, a0 + 1.6, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 870); S(ctx, s_); ctx.rotate(0.02)
        rrect(ctx, -330, -170, 660, 340, 24); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
        text(ctx, "SCRIPT:", -280, -95, MONO, 40, INK, 0.6, bold=True)
        text(ctx, "DOCTOR", -280, -20, MONO, 76, TERRA, bold=True)
        # couch
        ctx.translate(140, 85)
        rrect(ctx, -150, -40, 300, 70, 26); col(ctx, hx('#7A3B2E')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
        rrect(ctx, -170, -80, 70, 110, 26); col(ctx, hx('#8E4A3A')); ctx.fill_preserve(); col(ctx, INK); ctx.stroke()
        ctx.rectangle(-140, 30, 14, 30); ctx.rectangle(120, 30, 14, 30); col(ctx, INK); ctx.fill()
        ctx.restore()
    chip(ctx, 540, 1170, "Style: a therapist asking questions", 40, TEAL, (1, 1, 1), pop(t, a0 + 3.4, 0.35), outline=None)


def sc_exchange(ctx, t, lt, R):
    V = R.V
    P.sepia_bg(ctx, t)
    nu = len(USER_LINE) * ss(V['x1'] + 0.35, R.end('x1') - 0.1, t)
    nb = len(BOT_LINE) * ss(V['x2'] + 0.9, R.end('x2') + 0.1, t)
    lines = [("YOU: ", USER_LINE, nu, hx('#1F4B3A'))]
    if t > V['x2'] + 0.5: lines.append(("ELIZA: ", BOT_LINE, nb, TERRA))
    teletype(ctx, 540, 1060, 1.3, lines, t)
    label(ctx, "Illustrative exchange", 540, 280, ss(lt - .2, lt + .1, 1.0) * 0.95, size=34)
    P.grain(ctx, t, 0.10); vignette(ctx, (0.25, 0.12, 0.04), 0.45, 520, 1200)


def sc_rules(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, hx('#163F44')), (1, hx('#1E5A5A'))])
    # beat 1: "Sounds like listening?" ear + question mark
    a1 = 1 - ss(V['r2'] - 0.2, V['r2'] + 0.2, t)
    if a1 > 0:
        s_ = pop(t, V['r1'] + 0.05, 0.4) * a1
        ctx.save(); ctx.translate(540, 760); S(ctx, max(s_, .02))
        ctx.new_sub_path(); ctx.arc(0, -40, 150, math.pi * 0.95, math.pi * 2.25)
        ctx.curve_to(150, 120, 40, 120, 30, 220); col(ctx, CREAM); ctx.set_line_width(34); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.new_sub_path(); ctx.arc(10, -30, 60, math.pi, math.pi * 2.1); col(ctx, CREAM); ctx.set_line_width(22); ctx.stroke()
        text(ctx, "?", 230, -80, TITLE, 200, GOLD_HI, s_ * (0.6 + 0.4 * math.sin(t * 5)), align='c')
        ctx.restore()
        chip(ctx, 540, 1110, "Listening?", 56, GOLD, INK, pop(t, V['r1'] + 0.3, 0.35) * a1)
    # beat 2: pattern -> reply rule
    a2 = ss(V['r2'] - 0.1, V['r2'] + 0.3, t)
    if a2 > 0:
        t0 = V['r2']
        # the user's line with FAMILY lit up
        ctx.save(); ctx.translate(540, 390)
        rrect(ctx, -470, -70, 940, 140, 20); col(ctx, hx('#FBF6EA'), a2); ctx.fill()
        pre = "I'M WORRIED ABOUT MY "; wpre = text_w(ctx, pre, MONO, 44, True); wfam = text_w(ctx, "FAMILY", MONO, 44, True)
        x0 = -(wpre + wfam) / 2
        text(ctx, pre, x0, 16, MONO, 44, SEPIA_INK, a2, bold=True)
        hk = ss(t0 + 0.9, t0 + 1.2, t)
        if hk > 0:
            rrect(ctx, x0 + wpre - 8, -36, wfam + 16, 70, 10); col(ctx, GOLD_HI, hk); ctx.fill()
        text(ctx, "FAMILY", x0 + wpre, 16, MONO, 44, TERRA, a2, bold=True)
        ctx.restore()
        chip(ctx, 540, 520, "key word spotted", 38, GOLD, INK, pop(t, t0 + 1.0, 0.3), outline=None)
        # rule card
        s_ = pop(t, t0 + 1.9, 0.4)
        if s_ > 0:
            ctx.save(); ctx.translate(540, 820); S(ctx, s_)
            rrect(ctx, -470, -170, 940, 340, 24); col(ctx, hx('#2B2420')); ctx.fill_preserve(); col(ctx, GOLD); ctx.set_line_width(7); ctx.stroke()
            text(ctx, "RULE", 0, -105, SANS, 40, GOLD_HI, align='c', bold=True)
            text(ctx, "IF: … MY ____", -420, -30, MONO, 44, CREAM, bold=True)
            text(ctx, "SAY: TELL ME MORE", -420, 50, MONO, 44, CREAM, bold=True)
            text(ctx, "ABOUT YOUR ____", -420, 120, MONO, 44, CREAM, bold=True)
            ctx.restore()
        # FAMILY flies from the line into the blank
        k = ss(t0 + 3.0, t0 + 3.8, t)
        if k > 0:
            sx, sy = 540 + (-(wpre + wfam) / 2 + wpre + wfam / 2), 390
            ex, ey = 540 - 420 + text_w(ctx, "ABOUT YOUR ", MONO, 44, True) + wfam / 2, 820 + 120 - 15
            e = ease_io(k); x = lerp(sx, ex, e); y = lerp(sy, ey, e) - 160 * math.sin(math.pi * e)
            rrect(ctx, x - wfam / 2 - 8, y - 36, wfam + 16, 66, 10); col(ctx, GOLD_HI); ctx.fill()
            text(ctx, "FAMILY", x, y + 16, MONO, 44, TERRA, align='c', bold=True)
        chip(ctx, 540, 1110, "Pattern → reply rule", 48, CREAM, INK, pop(t, t0 + 3.9, 0.35))


def sc_secretary(ctx, t, lt, R):
    V = R.V
    office_bg(ctx, t)
    t_leave = V['s4'] + 1.4; t_shut = R.end('s4') + 0.35
    door(ctx, 780, 520, 240, 720, ss(t_leave - 0.4, t_leave, t) * (1 - ss(t_shut - 0.3, t_shut, t)), sign="PRIVATE",
         sign_a=ss(t_shut, t_shut + 0.25, t))
    ctx.rectangle(40, 1000, 640, 40); col(ctx, hx('#6B4A2E')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(6); ctx.stroke()
    n = len(USER_LINE) * ((lt * 0.4) % 1)
    teletype(ctx, 330, 860, 0.72, [("> ", "TELL ME MORE ABOUT THAT", 99, SEPIA_INK), ("", USER_LINE, n, hx('#1F4B3A'))], t)
    turn = ss(V['s4'] + 0.4, V['s4'] + 0.8, t) * (1 - ss(t_shut, t_shut + 0.4, t))
    typist_back(ctx, 300, 1250, 0.9, t, turn=turn, point=ss(V['s4'] + 0.7, V['s4'] + 1.1, t) * (1 - ss(t_leave + 0.4, t_leave + 0.8, t)))
    # Weizenbaum watching, then walking out
    if t < t_shut - 0.15:
        k = ss(t_leave - 0.5, t_shut - 0.25, t); wx = lerp(640, 920, k)
        walking = 0 < k < 1
        joe(ctx, wx, 1020, 0.95, t, pose=dict(ll1=(0.4 * math.sin(t * 10) if walking else 0) + 0.15, rl1=(-0.4 * math.sin(t * 10) if walking else 0) - 0.15,
                                              ll2=0, rl2=0, la1=0.3, ra1=-0.3, tilt=-0.08 if not walking else 0.05),
            mouth='o' if t > V['s4'] + 0.6 else 'smile', look=(-10 if not walking else 10, 2))
    # "for months": flipping calendar
    a = ss(V['s2'] + 0.8, V['s2'] + 1.1, t) * (1 - ss(R.end('s2') + 0.2, R.end('s2') + 0.5, t))
    if a > 0:
        mo = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG"][min(7, int((t - V['s2'] - 0.8) * 4))]
        ctx.save(); ctx.translate(880, 370)
        rrect(ctx, -100, -90, 200, 190, 16); col(ctx, PAPER, a); ctx.fill_preserve(); col(ctx, SEPIA_INK, a); ctx.set_line_width(5); ctx.stroke()
        ctx.rectangle(-100, -90, 200, 56); col(ctx, TERRA, a); ctx.fill()
        text(ctx, mo, 0, 50, TITLE, 64, SEPIA_INK, a, align='c'); ctx.restore()
        chip(ctx, 880, 540, "for months", 38, GOLD, INK, a, outline=None)
    # "just a program" thought bubble
    a = ss(V['s3'], V['s3'] + 0.25, t) * (1 - ss(R.end('s3') + 0.2, R.end('s3') + 0.4, t))
    if a > 0:
        ctx.save(); ctx.translate(300, 470)
        for (dx, dy, r) in ((-60, 230, 14), (-40, 190, 22)):
            circle(ctx, dx, dy, r); col(ctx, PAPER, a); ctx.fill()
        rrect(ctx, -230, -90, 460, 220, 90); col(ctx, PAPER, a); ctx.fill_preserve(); col(ctx, SEPIA_INK, a); ctx.set_line_width(5); ctx.stroke()
        text(ctx, "IF … THEN …", 0, -10, MONO, 44, SEPIA_INK, a, align='c', bold=True)
        text(ctx, "just a program", 0, 60, SANS, 40, TERRA, a, align='c', bold=True)
        ctx.restore()
    label(ctx, "Dramatization · Weizenbaum's account", 540, 260, 0.95, size=32)
    P.grain(ctx, t, 0.08); vignette(ctx, (0.2, 0.1, 0.04), 0.4, 520, 1200)


def sc_effect(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, hx('#163F44')), (1, hx('#2F7D7A'))])
    stamp(ctx, t, V['f1'] + 0.5, 540, 360, "THE ELIZA EFFECT", fill=GOLD, ink=INK, size=78, w=900)
    # paper cursor match-cuts to a modern chat on "it didn't stay in 1966"
    k = ss(V['f3'] + 0.3, V['f3'] + 0.9, t)
    ctx.save(); ctx.translate(510, 760)
    if k < 1:
        rrect(ctx, -400, -130, 800, 260, 14); col(ctx, hx('#FBF6EA'), 1 - k); ctx.fill()
        text(ctx, "> TELL ME MORE", -350, 15, MONO, 54, SEPIA_INK, 1 - k, bold=True)
        if (t % 0.8) < 0.45: ctx.rectangle(90, -30, 26, 52); col(ctx, SEPIA_INK, 1 - k); ctx.fill()
    if k > 0:
        rrect(ctx, -420, -110, 640, 200, 60); col(ctx, hx('#E8DFCC'), k); ctx.fill()
        text(ctx, "Tell me more…", -370, 15, SANS, 56, INK, k, bold=True)
        rrect(ctx, -60, 130, 480, 130, 60); col(ctx, TEAL, k); ctx.fill()
        for i in range(3):
            circle(ctx, 90 + i * 60, 195, 14 + 4 * math.sin(t * 8 + i)); col(ctx, (1, 1, 1), k); ctx.fill()
    ctx.restore()
    # "feels like someone": heart + chip, then "1966 -> today"
    a = pop(t, V['f2'] + 0.6, 0.4) * (1 - ss(V['f3'] + 0.2, V['f3'] + 0.5, t))
    if a > 0:
        ctx.save(); ctx.translate(540, 1080); S(ctx, a)
        ctx.move_to(0, 40); ctx.curve_to(-110, -40, -60, -120, 0, -60); ctx.curve_to(60, -120, 110, -40, 0, 40)
        col(ctx, TERRA); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        ctx.restore()
        chip(ctx, 540, 1215, "It feels like someone", 48, CREAM, INK, a)
    chip(ctx, 540, 1150, "1966  →  today", 56, GOLD, INK, pop(t, V['f3'] + 0.5, 0.35))


def phone(ctx, cx, cy, w, h, title, a=1.0):
    rrect(ctx, cx - w / 2 - 18, cy - h / 2 - 18, w + 36, h + 36, 70); col(ctx, hx('#111317'), a); ctx.fill()
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, 54); col(ctx, hx('#FBF8F0'), a); ctx.fill()
    ctx.save(); rrect(ctx, cx - w / 2, cy - h / 2, w, h, 54); ctx.clip()
    ctx.rectangle(cx - w / 2, cy - h / 2, w, 130); col(ctx, hx('#E8DFCC'), a); ctx.fill(); ctx.restore()
    rrect(ctx, cx - 70, cy - h / 2 + 18, 140, 30, 15); col(ctx, hx('#111317'), a); ctx.fill()
    text(ctx, title, cx, cy - h / 2 + 100, SANS, 34, INK, a, align='c', bold=True)


def say(ctx, x, y, s_, words, fill, tc, side, size=42, name=None):
    """Chat bubble anchored at its outer edge: side 'r' anchors the right edge at x, 'l' the left edge."""
    if s_ <= 0: return
    w = text_w(ctx, words, SANS, size, True) + 68; h = size + 64
    x0 = x - w if side == 'r' else x
    ctx.save(); ctx.translate(x0 + w / 2, y + h / 2); S(ctx, s_); ctx.translate(-w / 2, -h / 2)
    if name: text(ctx, name, 18, -14, SANS, 28, INK, 0.6, bold=True)
    bubble(ctx, 0, 0, w, h, fill, [words], tc, tail=side, size=size)
    ctx.restore()


def sc_friends(ctx, t, lt, R):
    V = R.V
    E.brand_bg(ctx, t)
    phone(ctx, 510, 790, 700, 720, "Group chat")
    say(ctx, 190, 600, pop(t, V['p1'] + 1.2, 0.3), "thanks chatbot, ur the best", hx('#E8DFCC'), INK, 'l', size=44, name="Jay")
    say(ctx, 830, 800, pop(t, V['p2'] + 0.05, 0.35), "that's the ELIZA effect", TEAL, (1, 1, 1), 'r', size=46, name=None)
    a = ss(V['p2'] + 0.9, V['p2'] + 1.2, t)
    if a > 0: text(ctx, "Seen", 820, 960, SANS, 28, INK, 0.5 * a, align='r', bold=True)
    chip(ctx, 540, 285, "Now you can call it out", 50, GOLD, INK, pop(t, V['p1'] + 0.2, 0.35))


def sc_question(ctx, t, lt, R):
    V = R.V
    E.brand_bg(ctx, t)
    ama(ctx, t, R.SC['question'] + 0.05, 600, H + 40, 1100)
    s_ = pop(t, V['q1'] + 0.5, 0.35)
    if s_ > 0:
        ctx.save(); ctx.translate(340, 470); S(ctx, s_)
        bubble(ctx, -230, -70, 420, 120, TEAL, ["Thank you!"], (1, 1, 1), tail='r', size=50)
        ctx.restore()
    s_ = pop(t, V['q1'] + 1.3, 0.35)
    if s_ > 0:
        ctx.save(); ctx.translate(330, 700); S(ctx, s_)
        bubble(ctx, -250, -70, 500, 120, hx('#E8DFCC'), ["You're welcome!"], INK, tail='l', size=46)
        ctx.restore()


SCENES = {"hook": sc_hook, "checkers": sc_checkers, "mit": sc_mit, "eliza": sc_eliza, "exchange": sc_exchange,
          "rules": sc_rules, "secretary": sc_secretary, "effect": sc_effect, "friends": sc_friends,
          "question": sc_question}


def DIPS(R):
    return [(R.end('k1') + 0.05, R.V['k2'] - 0.05), (R.end('r1') + 0.05, R.V['r2'] - 0.05)]


def sfx(R, X):
    V = R.V
    X.add(X.blip(900, .08), V['k1'] + 1.0, .07)
    X.add(X.thump(240, .1), V['k2'] + 0.05, .2)
    X.add(X.thump(80, .4), V['k3'] + 0.5, .45)                            # ELIZA EFFECT stamp
    X.add(X.thump(90, .35), R.end('k3') - 1.0, .4)                         # 1966 stamp
    X.add(X.whoosh(.6), R.SC['title'] - 0.2, .25)
    X.add(X.whoosh(.5), R.end('c1') - 0.6, .2)                            # checker slides off
    X.typing(V['x1'] + 0.35, R.end('x1') - 0.1, 11, .10)
    X.teletype(V['x2'] + 0.9, R.end('x2') + 0.1, .09)
    for k, m in enumerate((76, 81)): X.add(X.bell(X.midi(m), .7), V['r2'] + 0.9 + k * .08, .06)
    X.add(X.whoosh(.7), V['r2'] + 3.0, .2)
    X.add(X.thump(240, .1), V['r2'] + 3.8, .25)
    X.add(X.thump(70, .5), R.end('s4') + 0.35, .35)                       # door shuts
    X.add(X.thump(80, .4), V['f1'] + 0.5, .4)                             # stamp
    X.add(X.whoosh(.6), V['f3'] + 0.3, .2)
    for k in range(3): X.add(X.blip(1400 + 150 * k, .05), V['f3'] + 0.9 + k * .2, .05)
    X.add(X.blip(900, .08), V['p1'] + 1.2, .07); X.add(X.blip(1200, .08), V['p2'] + 0.05, .08)
    X.add(X.blip(1200, .08), V['q1'] + 0.5, .07); X.add(X.blip(900, .08), V['q1'] + 1.3, .07)
    for k, m in enumerate((74, 78, 81, 86)): X.add(X.bell(X.midi(m), 1.2), R.LT + .05 + k * .1, .035)
