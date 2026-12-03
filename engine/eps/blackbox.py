"""Curious Ama · "Why Are Airplane Black Boxes Actually Orange?" """
import math, random, os
import cairo
from gfx import *
import pilot as P
import episode as E
from pilot import text, text_w, pop, grain, vignette, stick, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI, TERRA, TEAL, SANS, TITLE, HAND, MONO, SEPIA_INK
from series import chip, wrap, stamp, label, photo, S, ama, W, H, KIT
from eps.eliza import bubble

SLUG = 'CuriousAma_Ep_BlackBox'
TITLE_LINES = [("Why Are Black", 'ink'), ("Boxes Actually", 'ink'), ("Orange?", 'terra')]
QUESTION = "What everyday object has a secret backstory?"
SO_GAP = 0.8
ASSETS = os.path.join(KIT, 'engine', 'assets', 'history')
PH_FDR = os.path.join(ASSETS, 'orange-flight-recorder.jpg')
PH_WARREN = os.path.join(ASSETS, 'warren-prototype.jpg')

LINES = [
    ("a1", "Airplane black boxes aren't black.", 0.12, "hook"),
    ("a2", "They're bright orange!", 0.2, None),
    ("a3", "Stick around and you'll know why, and who came up with the idea.", 0.5, "title"),
    ("b1", "Rewind to the 1950s.", 0.45, "folder"),
    ("b2", "In Australia, scientist David Warren was helping experts figure out a mysterious airliner crash,", 0.25, None),
    ("b3", "and the final moments of the flight were a mystery.", 0.15, None),
    ("c1", "Then he remembered a tiny wire recorder he'd seen at a trade show.", 0.5, "wire"),
    ("c2", "What if a plane could record the voices in the cockpit, and how it was flying?", 0.3, None),
    ("d1", "Warren built a prototype.", 0.6, "prototype"),
    ("d2", "At first, hardly anyone was interested.", 0.25, None),
    ("d3", "But by 1962,", 0.4, "team"),
    ("d4", "Ken Fraser, Lane Sear and Walter Boswell had helped build a version ready for test flights.", 0.15, None),
    ("e1", "Today, the cockpit voice recorder saves sounds and conversations.", 0.55, "recorders"),
    ("e2", "The flight data recorder tracks things like altitude and speed.", 0.3, None),
    ("e3", "Together, they help investigators work out what happened, and make flying safer.", 0.3, None),
    ("f1", "So why “black box”?", 0.6, "name"),
    ("f2", "Nobody's totally sure. There are a few theories.", 0.3, None),
    ("f3", "But the orange? Easy.", 0.5, "orange"),
    ("f4", "When you need to find something fast, make it stand out.", 0.25, None),
    ("q1", "What everyday object do you think has a secret backstory?", 0.6, "question"),
    ("q2", "Drop it below. It might be our next episode!", 0.3, None),
]
SEGMAP = {"a1": [0, 0], "a2": [1, 1], "a3": [2, 3], "b1": [4, 4], "b2": [5, 5], "b3": [6, 6], "c1": [7, 7], "c2": [8, 9],
          "d1": [10, 10], "d2": [11, 11], "d3": [12, 12], "d4": [13, 14], "e1": [15, 15], "e2": [16, 16], "e3": [17, 18],
          "f1": [19, 19], "f2": [20, 21], "f3": [22, 23], "f4": [24, 24], "q1": [25, 25], "q2": [26, 27]}

ORANGE, ORANGE_D = hx('#FF6A13'), hx('#C24A0A')
CHAR0, CHAR1 = hx('#22262A'), hx('#3A4046')


# ---------------------------------------------------------------- props
def recorder(ctx, cx, cy, s, orange=1.0, rot=0.0, glow=0.0):
    """Drawn flight recorder: crash-protected cylinder on a chassis, reflective stripes. orange 0 = black, 1 = orange."""
    body = mix(hx('#151515'), ORANGE, orange); dark = mix(hx('#050505'), ORANGE_D, orange)
    edge = mix(hx('#8E979C'), INK, orange)
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(s, s)
    if glow > 0: radial_glow(ctx, 0, 0, 420, hx('#FFB070'), 0.45 * glow)
    rrect(ctx, -300, 66, 600, 106, 18); col(ctx, dark); ctx.fill_preserve(); col(ctx, edge); ctx.set_line_width(8); ctx.stroke()   # chassis
    rrect(ctx, -200, -170, 400, 240, 30); col(ctx, body); ctx.fill_preserve(); col(ctx, edge); ctx.stroke()                         # box
    ellipse(ctx, 120, -50, 110, 120); col(ctx, dark); ctx.fill_preserve(); col(ctx, edge); ctx.set_line_width(7); ctx.stroke()       # memory unit
    for i in range(3):
        ctx.rectangle(-180, -130 + i * 64, 150, 26); col(ctx, mix(hx('#555555'), hx('#F5F5F0'), orange)); ctx.fill()             # reflective stripes
    if orange > 0.5:
        text(ctx, "FLIGHT RECORDER", 0, 118, SANS, 40, INK, (orange - 0.5) * 2, align='c', bold=True)
        text(ctx, "DO NOT OPEN", 0, 156, SANS, 28, INK, (orange - 0.5) * 2, align='c', bold=True)
    ctx.restore()


def plane(ctx, x, y, s, rot=0.0, c=None, a=1.0):
    """Generic airliner silhouette, nose up (rot rotates)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    pts = [(0, -200), (18, -170), (22, -40), (200, 30), (200, 55), (22, 25), (18, 140), (70, 180), (70, 198), (0, 185),
           (-70, 198), (-70, 180), (-18, 140), (-22, 25), (-200, 55), (-200, 30), (-22, -40), (-18, -170)]
    poly(ctx, pts); col(ctx, c or INK, a); ctx.fill(); ctx.restore()


def spool(ctx, x, y, r, t, sp=2.0, c=SEPIA_INK):
    circle(ctx, x, y, r); col(ctx, hx('#B9B2A2')); ctx.fill_preserve(); col(ctx, c); ctx.set_line_width(6); ctx.stroke()
    circle(ctx, x, y, r * 0.62); col(ctx, hx('#8A7F6A')); ctx.fill()
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * sp)
    for k in range(3):
        ctx.rotate(2 * math.pi / 3); circle(ctx, 0, -r * 0.38, r * 0.12); col(ctx, hx('#EDE6D6')); ctx.fill()
    ctx.restore()


def wave(ctx, x0, y0, w, amp, t, n=60, c=TEAL, lw=7, prog=1.0, seed=1):
    rng = random.Random(seed)
    m = max(2, int(n * prog))
    for i in range(m):
        x = x0 + w * i / n; h = amp * (0.25 + 0.75 * abs(math.sin(i * 0.7 + t * 6 + rng.random() * 2))) * rng.uniform(.4, 1)
        ctx.move_to(x, y0 - h); ctx.line_to(x, y0 + h)
    col(ctx, c); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()


def trace(ctx, x0, y0, w, amp, prog=1.0, c=GOLD, lw=8, phase=0.0):
    m = max(2, int(80 * prog))
    for i in range(m):
        x = x0 + w * i / 80; y = y0 - amp * (math.sin(i * 0.08 + phase) * 0.6 + math.sin(i * 0.21 + phase) * 0.25)
        ctx.line_to(x, y) if i else ctx.move_to(x, y)
    col(ctx, c); ctx.set_line_width(lw); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()


def dial(ctx, x, y, r, val, lab, a=1.0):
    circle(ctx, x, y, r); col(ctx, hx('#1C2226'), a); ctx.fill_preserve(); col(ctx, CREAM, a); ctx.set_line_width(5); ctx.stroke()
    for k in range(12):
        an = -math.pi * 1.25 + k * math.pi * 1.5 / 11
        ctx.move_to(x + math.cos(an) * r * .78, y + math.sin(an) * r * .78); ctx.line_to(x + math.cos(an) * r * .92, y + math.sin(an) * r * .92)
    col(ctx, CREAM, a); ctx.set_line_width(4); ctx.stroke()
    an = -math.pi * 1.25 + val * math.pi * 1.5
    ctx.move_to(x, y); ctx.line_to(x + math.cos(an) * r * .75, y + math.sin(an) * r * .75); col(ctx, ORANGE, a); ctx.set_line_width(7); ctx.stroke()
    text(ctx, lab, x, y + r + 46, SANS, 34, CREAM, a, align='c', bold=True)


# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, CHAR0), (1, CHAR1)])
    k = ss(V['a2'] - 0.25, V['a2'] + 0.25, t)                     # black -> orange on "bright orange"
    rot = 0.25 * math.sin(t * 1.6) * (1 - k) + (1 - ease_io(k)) * 0.0
    sq = 1 - 0.85 * math.sin(math.pi * k)                           # flip squash
    ctx.save(); ctx.translate(540, 820); ctx.scale(sq, 1); ctx.translate(-540, -820)
    recorder(ctx, 540, 820, 1.25, orange=1.0 if k > 0.5 else 0.0, rot=rot * 0.3, glow=ss(V['a2'], V['a2'] + 0.4, t))
    ctx.restore()
    chip(ctx, 540, 320, "THAT'S A BLACK BOX?!", 62, ORANGE if k > 0.5 else CREAM, INK, 1.0 + 0.05 * pop(t, V['a2'], 0.3) * (1 - ss(V['a2'] + .3, V['a2'] + .6, t)))
    if k > 0.5:
        rng = random.Random(1); age = t - V['a2']
        if age < 1.4:
            for i in range(30):
                a = rng.uniform(0, 2 * math.pi); v = rng.uniform(300, 800)
                circle(ctx, 540 + math.cos(a) * v * age, 820 + math.sin(a) * v * age, 8); col(ctx, [ORANGE, GOLD_HI, CREAM][i % 3], 1 - age / 1.4); ctx.fill()
    grain(ctx, t, 0.05)


def sc_folder(ctx, t, lt, R):
    V = R.V
    P.sepia_bg(ctx, t)
    # investigation folder
    ctx.save(); ctx.translate(540, 780); ctx.rotate(-0.03)
    rrect(ctx, -420, -330, 300, 80, 16); col(ctx, hx('#C79A5A')); ctx.fill()
    rrect(ctx, -420, -280, 840, 620, 20); col(ctx, hx('#D8AE6E')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(7); ctx.stroke()
    ctx.rectangle(-380, -240, 760, 540); col(ctx, hx('#FBF6EA')); ctx.fill()
    text(ctx, "ACCIDENT INVESTIGATION", 0, -180, MONO, 40, SEPIA_INK, align='c', bold=True)
    # flight path ending in a blank
    prog = ss(V['b2'] + 1.0, V['b3'] + 0.5, t)
    pts = [(-320, 200), (-200, 60), (-60, -20), (80, -60), (220, -80)]
    n = max(2, int(2 + prog * (len(pts) - 2)))
    poly(ctx, pts[:n], close=False); col(ctx, SEPIA_INK); ctx.set_line_width(8); ctx.set_dash([20, 14]); ctx.stroke(); ctx.set_dash([])
    if prog > 0.98:
        a = ss(V['b3'] + 0.5, V['b3'] + 0.9, t)
        rrect(ctx, 230, -150, 140, 140, 16); col(ctx, TERRA, a); ctx.set_dash([14, 10]); ctx.set_line_width(7); ctx.stroke(); ctx.set_dash([])
        text(ctx, "?", 300, -40, TITLE, 110, TERRA, a, align='c')
        text(ctx, "final moments", 300, 50, SANS, 30, TERRA, a, align='c', bold=True)
    plane(ctx, -320 + 20, 200 - 20, 0.28, rot=0.9, c=SEPIA_INK, a=0.9)
    ctx.restore()
    chip(ctx, 540, 290, "Australia · 1950s", 54, PAPER, SEPIA_INK, pop(lt, 0.2, 0.35), outline=SEPIA_INK)
    chip(ctx, 540, 1200, "Scientist David Warren", 44, CREAM, SEPIA_INK, pop(t, V['b2'] + 0.4, 0.35), outline=SEPIA_INK)
    P.grain(ctx, t, 0.12); P.film_fx(ctx, t, 0.6); vignette(ctx, (0.25, 0.12, 0.04), 0.5, 520, 1200)


def sc_wire(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#E8D2A8'))])
    # pocket wire recorder
    s_ = pop(t, V['c1'] + 0.6, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 560); S(ctx, s_); ctx.rotate(-0.04)
        rrect(ctx, -250, -160, 500, 320, 30); col(ctx, hx('#3B3A36')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
        spool(ctx, -110, -20, 80, t, 2.5); spool(ctx, 110, -20, 80, t, 2.5)
        ctx.move_to(-110, -100); ctx.curve_to(-40, -120, 40, -120, 110, -100); col(ctx, hx('#C9C2B0')); ctx.set_line_width(3); ctx.stroke()
        rrect(ctx, -200, 90, 400, 44, 10); col(ctx, hx('#6E6A60')); ctx.fill()
        ctx.restore()
        chip(ctx, 540, 300, "Tiny wire recorder", 48, PAPER, INK, s_)
        label(ctx, "Sound stored on thin steel wire", 540, 820, ss(V['c1'] + 1.4, V['c1'] + 1.8, t) * (1 - ss(V['c2'], V['c2'] + .3, t)), size=32)
    # what if: voices + flight info
    for i, (lab, y, kind, t0) in enumerate((("Voices in the cockpit", 900, 'wave', V['c2'] + 1.2), ("How it was flying", 1120, 'trace', V['c2'] + 2.6))):
        a = ss(t0, t0 + 0.3, t)
        if a <= 0: continue
        rrect(ctx, 110, y - 80, 860, 170, 26); col(ctx, hx('#1C2226'), a); ctx.fill()
        text(ctx, lab, 150, y - 34, SANS, 36, GOLD_HI, a, bold=True)
        if kind == 'wave': wave(ctx, 150, y + 30, 760, 34, t, prog=ss(t0, t0 + 1.0, t), c=hx('#7FD0C8'))
        else: trace(ctx, 150, y + 40, 780, 50, prog=ss(t0, t0 + 1.0, t), c=ORANGE, phase=t * 0.5)


def sc_prototype(ctx, t, lt, R):
    V = R.V
    P.sepia_bg(ctx, t)
    a = ss(lt, lt + 0.01, 1.0)
    photo(ctx, PH_WARREN, 540, 640, 760, 620, a=pop(lt, 0.1, 0.4), rot=-0.02)
    label(ctx, "David Warren with an early flight recorder prototype", 540, 1010, ss(0.4, 0.8, lt), size=28)
    label(ctx, "Photo: Australian Dept. of Defence (DSTO) · public domain", 540, 1060, ss(0.4, 0.8, lt) * 0.9, size=24)
    a = ss(V['d2'], V['d2'] + 0.3, t)
    if a > 0:
        for i, (x, sc) in enumerate(((240, .7), (540, .75), (840, .7))):
            ctx.save(); ctx.translate(x, 1230); ctx.scale(sc, sc)
            text(ctx, "?", 0, -40, TITLE, 120, TERRA, a * (0.6 + 0.4 * math.sin(t * 4 + i)), align='c')
            ctx.restore()
        chip(ctx, 540, 255, "Early support: limited", 46, CREAM, INK, pop(t, V['d2'] + 0.2, 0.35))
    P.grain(ctx, t, 0.08); vignette(ctx, (0.25, 0.12, 0.04), 0.45, 520, 1200)


def sc_team(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#E8D2A8'))])
    stamp(ctx, t, V['d3'] + 0.3, 540, 320, "1962", fill=ORANGE, ink=INK, size=110, w=420)
    # workbench with the boxed prototype
    ctx.rectangle(120, 760, 840, 34); col(ctx, hx('#6B4A2E')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    recorder(ctx, 540, 640, 0.55, orange=0.0, glow=0)
    names = ["Ken Fraser", "Lane Sear", "Walter Boswell"]
    for i, nm in enumerate(names):
        tt = V['d4'] + 0.1 + i * 0.9
        chip(ctx, 540, 900 + i * 100, nm, 50, PAPER, INK, pop(t, tt, 0.35))
    # test flight
    k = ss(R.end('d4') - 1.6, R.end('d4') + 0.4, t)
    if k > 0:
        plane(ctx, lerp(120, 980, k), lerp(1230, 1150, k), 0.3, rot=1.45, c=TEAL)
        chip(ctx, 540, 1240 - 0, "Ready for test flights", 40, TEAL, (1, 1, 1), pop(t, R.end('d4') - 1.4, 0.3), outline=None)


def sc_recorders(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, CHAR0), (1, hx('#2E363C'))])
    # panel 1: cockpit voice recorder
    a1 = ss(V['e1'], V['e1'] + 0.3, t)
    rrect(ctx, 80, 270, 920, 380, 26); col(ctx, hx('#1C2226'), a1); ctx.fill_preserve(); col(ctx, hx('#7FD0C8'), a1); ctx.set_line_width(5); ctx.stroke()
    text(ctx, "COCKPIT VOICE RECORDER", 130, 340, SANS, 40, hx('#7FD0C8'), a1, bold=True)
    text(ctx, "→ sounds + conversations", 130, 395, SANS, 34, CREAM, a1 * 0.85, bold=True)
    if a1 > 0: wave(ctx, 130, 530, 820, 60, t, prog=ss(V['e1'] + .3, V['e1'] + 1.5, t), c=hx('#7FD0C8'), seed=3)
    # panel 2: flight data recorder
    a2 = ss(V['e2'], V['e2'] + 0.3, t)
    rrect(ctx, 80, 690, 920, 420, 26); col(ctx, hx('#1C2226'), a2); ctx.fill_preserve(); col(ctx, ORANGE, a2); ctx.set_line_width(5); ctx.stroke()
    text(ctx, "FLIGHT DATA RECORDER", 130, 760, SANS, 40, ORANGE, a2, bold=True)
    text(ctx, "→ altitude, speed and more", 130, 815, SANS, 34, CREAM, a2 * 0.85, bold=True)
    if a2 > 0:
        dial(ctx, 260, 940, 90, 0.45 + 0.1 * math.sin(t), "ALTITUDE", a2)
        dial(ctx, 520, 940, 90, 0.6 + 0.08 * math.sin(t * 1.3), "SPEED", a2)
        trace(ctx, 660, 990, 300, 60, prog=ss(V['e2'] + .3, V['e2'] + 1.5, t), c=ORANGE, phase=t * 0.4)
    # together -> real recorder photo
    a3 = ss(V['e3'], V['e3'] + 0.4, t)
    if a3 > 0:
        col(ctx, (0, 0, 0), 0.55 * a3); ctx.paint()
        photo(ctx, PH_FDR, 540, 700, 720, 520, a=a3, rot=0.02)
        label(ctx, "Real flight data recorder · Photo: NTSB, public domain", 540, 1010, a3, size=28)
        chip(ctx, 540, 1150, "Clues for investigators", 46, ORANGE, INK, pop(t, V['e3'] + 1.2, 0.35))


def sc_name(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, CHAR0), (1, CHAR1)])
    s_ = pop(t, V['f1'] + 0.1, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 450); S(ctx, s_)
        text(ctx, "“BLACK BOX”", 0, 40, TITLE, 120, CREAM, align='c')
        ctx.restore()
    for i in range(3):
        tt = V['f2'] + 1.0 + i * 0.35
        s_ = pop(t, tt, 0.35)
        if s_ <= 0: continue
        ctx.save(); ctx.translate(230 + i * 310, 860); S(ctx, s_); ctx.rotate(0.05 * (i - 1) + 0.03 * math.sin(t * 2 + i))
        rrect(ctx, -120, -170, 240, 340, 22); col(ctx, hx('#2B2420')); ctx.fill_preserve(); col(ctx, GOLD); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "?", 0, 40, TITLE, 150, GOLD_HI, align='c')
        text(ctx, f"Theory {i + 1}", 0, 130, SANS, 30, CREAM, 0.8, align='c', bold=True)
        ctx.restore()
    chip(ctx, 540, 1170, "Nobody's totally sure", 46, CREAM, INK, pop(t, V['f2'] + 0.1, 0.35))


def sc_orange(ctx, t, lt, R):
    V = R.V
    vgrad(ctx, 0, 0, H, [(0, hx('#6F7B83')), (1, hx('#4A535A'))])
    rng = random.Random(7)
    for i in range(70):                     # abstract gray debris (no aircraft)
        x, y = rng.uniform(40, 1040), rng.uniform(260, 1250); s = rng.uniform(30, 110)
        ctx.save(); ctx.translate(x, y); ctx.rotate(rng.uniform(0, 3))
        poly(ctx, [(-s / 2, -s / 3), (s / 2, -s / 4), (s / 3, s / 3), (-s / 3, s / 2)])
        col(ctx, mix(hx('#8C969C'), hx('#3E464C'), rng.random())); ctx.fill(); ctx.restore()
    pulse = 0.5 + 0.5 * math.sin(t * 4)
    recorder(ctx, 640, 760, 0.42, orange=1.0, rot=-0.3, glow=0.6 + 0.4 * pulse)
    # search ring finds it
    k = ss(V['f3'] + 0.6, V['f3'] + 1.4, t)
    if k > 0:
        circle(ctx, 640, 760, lerp(500, 190, ease_io(k))); col(ctx, GOLD_HI, k); ctx.set_line_width(10); ctx.stroke()
    chip(ctx, 540, 300, "Easy to spot", 56, ORANGE, INK, pop(t, V['f4'] + 0.6, 0.35))


def sc_question(ctx, t, lt, R):
    V = R.V
    E.brand_bg(ctx, t)
    ama(ctx, t, R.SC['question'] + 0.05, 600, H + 40, 1100)
    s_ = pop(t, V['q1'] + 0.4, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 470); S(ctx, s_); ctx.rotate(-0.03)
        rrect(ctx, -170, -150, 340, 300, 30); col(ctx, ORANGE); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "?", 0, 60, TITLE, 200, PAPER, align='c')
        ctx.restore()


SCENES = {"hook": sc_hook, "folder": sc_folder, "wire": sc_wire, "prototype": sc_prototype, "team": sc_team,
          "recorders": sc_recorders, "name": sc_name, "orange": sc_orange, "question": sc_question}


def DIPS(R):
    return [(R.end('f1') + 0.05, R.V['f2'] - 0.05)]


def sfx(R, X):
    V = R.V
    X.add(X.whoosh(.5), V['a2'] - 0.3, .3)
    for k, m in enumerate((72, 76, 79)): X.add(X.bell(X.midi(m), .9), V['a2'] + k * .07, .06)
    X.add(X.whoosh(.6), R.SC['title'] - 0.2, .25)
    X.add(X.thump(70, .4), V['c1'] + 0.6, .3)
    X.add(X.thump(90, .35), V['d3'] + 0.3, .45)                            # 1962 stamp
    for i in range(3): X.add(X.thump(240, .1), V['d4'] + 0.1 + i * 0.9, .2)
    X.add(X.whoosh(1.6), R.end('d4') - 1.6, .25)                           # test flight
    X.add(X.thump(80, .4), V['e3'], .3)
    for i in range(3): X.add(X.thump(200, .12), V['f2'] + 1.0 + i * .35, .2)
    for k, m in enumerate((76, 81)): X.add(X.bell(X.midi(m), .7), V['f3'] + 1.4 + k * .08, .07)
    for k, m in enumerate((74, 78, 81, 86)): X.add(X.bell(X.midi(m), 1.2), R.LT + .05 + k * .1, .035)
