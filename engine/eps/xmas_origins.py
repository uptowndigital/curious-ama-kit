"""Curious Ama · "Is Christmas Really a Pagan Holiday?" (Curiosities of Christmas). Approved brief 2026-12-05_Christmas_Origins.md.
Narration kept as approved; voice formatting only ("December 25" spoken as "December twenty-fifth"); the script's own "Stay curious!"
is dropped because the kit sign-off supplies it. Per the brief, nothing on screen implies that ancient winter customs were borrowed
directly into Christmas: Saturnalia and evergreens are shown side by side with Christmas, never with arrows "becoming" Christmas.
Shorts rules (guide section 14): slow camera drift + zoom, soft crossfades, no whooshes or synthetic sound effects, all visuals code-drawn."""
import math, random
import cairo
from gfx import *
import pilot as P
import episode as E
import series
from pilot import text, text_w, pop, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI, TERRA, TEAL, SANS, TITLE, HAND
from series import chip, stamp, label, S, W, H, warm_bg
from eps.eliza import bubble
import people

SLUG = 'CuriousAma_Ep_IsChristmasPagan'
TITLE_LINES = [("Is Christmas", 'ink'), ("Really a", 'ink'), ("Pagan Holiday?", 'terra')]
CAPTION_STYLE = 'wordpop'
TRANSITION = 'crossfade'
KEYWORDS = {"christmas", "half", "pagan", "rome", "december", "saturnalia", "gifts", "feasts", "familiar", "evergreen", "life",
            "endurance", "christianity", "centuries", "intertwined", "new", "exactly", "jesus's", "christian", "cultural", "religion",
            "culture", "tradition", "mystery", "bible", "25", "surprise", "curiosities", "backstory"}
QUESTION = "Which Christmas tradition does your family never skip?"
SO_GAP = 0.8

LINES = [
    ("c0", "What you think you know about Christmas might only be half the story.", 0.1, "hook"),
    ("c1", "Christmas is one of the most widely celebrated Christian holidays in the world.", 0.35, "world"),
    ("c2", "But some of its familiar traditions existed long before Christmas itself.", 0.3, "older"),
    ("c3", "So, is Christmas really a pagan holiday?", 0.4, "question"),
    ("c4", "Let's travel back to ancient Rome.", 0.8, "travel"),
    ("c5", "Every December, Romans celebrated a festival called Saturnalia.", 1.1, None),
    ("c6", "People exchanged gifts, held elaborate feasts and gathered with friends and family.", 0.35, "feast"),
    ("c7", "Sound familiar?", 0.4, "familiar"),
    ("c8", "Across parts of Europe, people also used evergreen plants during winter, symbolizing life and endurance during the darkest days of the year.", 1.3, "evergreen"),
    ("c9", "As Christianity spread, people didn't simply abandon their cultural traditions.", 0.5, "braid"),
    ("c10", "Over centuries, older seasonal customs became intertwined with Christian celebrations, while new traditions emerged.", 0.35, None),
    ("c11", "But does that make Christmas a pagan holiday?", 0.5, "verdict"),
    ("c12", "Not exactly.", 0.45, None),
    ("c13", "The celebration of Jesus's birth is distinctly Christian.", 0.6, "birth"),
    ("c14", "However, many of the traditions surrounding it reflect a much broader cultural history.", 0.3, None),
    ("c15", "Christmas, as we know it today, is the result of centuries of religion, culture and tradition coming together.", 0.45, "together"),
    ("c16", "But here's another mystery.", 0.6, "mystery"),
    ("c17", "If the Bible never tells us when Jesus was born, why do we celebrate his birthday on December 25?", 0.3, None),
    ("c18", "The answer might surprise you.", 0.45, None),
    ("c19", "Like and follow for more Curiosities of Christmas!", 0.45, "follow"),
    ("c20", "I'm Ama, and remember, everything has a backstory.", 0.4, "end"),
]
SEGMAP = {"c0": [0, 1], "c1": [2, 2], "c2": [3, 3], "c3": [4, 5], "c4": [6, 6], "c5": [7, 8], "c6": [9, 10], "c7": [11, 11],
          "c8": [12, 14], "c9": [15, 16], "c10": [17, 19], "c11": [20, 20], "c12": [21, 21], "c13": [22, 22], "c14": [23, 24],
          "c15": [25, 27], "c16": [28, 28], "c17": [29, 30], "c18": [31, 31], "c19": [32, 32], "c20": [33, 35]}

SPOKEN = {"25?": "twenty fifth"}
SPOKEN_ALIGN = {"25": "twenty fifth", "saturnalia": "saturn ally a"}


def wt(R, key, word, occ=0):
    words = R.TEXT[key].split()
    sp = [SPOKEN.get(w.lower(), w) for w in words]
    tot = sum(len(s) + 1 for s in sp); acc = 0; n = 0
    for w, s in zip(words, sp):
        if w.lower().strip('.,!?:;') == word.lower():
            if n == occ: return R.V[key] + R.DUR[key] * acc / tot
            n += 1
        acc += len(s) + 1
    raise KeyError(word)


def camera(ctx, z, cx, cy):
    """Zoom z toward (cx, cy) while keeping the frame filled."""
    w, h = W / z, H / z
    x = min(max(cx - w / 2, 0), W - w); y = min(max(cy - h / 2, 0), H - h)
    ctx.scale(z, z); ctx.translate(-x, -y)


TREE, TREE_D = hx('#2E7D4F'), hx('#1F5B39')
RED, BLUE = hx('#B3263A'), hx('#2F5DA8')
MARBLE, MARBLE_D = hx('#EFE6D2'), hx('#CDBF9F')
WOOD, WOOD_D = hx('#8A5A36'), hx('#6E4528')


# ---------------------------------------------------------------- props
def xmas_tree(ctx, x, y, s, t, a=1.0, star=True, lights=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-30, 0, 60, 70); col(ctx, hx('#6B4430'), a); ctx.fill()
    for i, (w_, y0) in enumerate(((300, 20), (240, -110), (170, -230))):
        poly(ctx, [(-w_, y0), (w_, y0), (0, y0 - 220)]); col(ctx, TREE if i % 2 == 0 else TREE_D, a); ctx.fill()
    if lights:
        for k, (bx, by, c) in enumerate(((-120, -30, TERRA), (90, -60, GOLD_HI), (-40, -160, BLUE), (60, -250, TERRA), (150, 0, BLUE),
                                         (-180, 10, GOLD_HI), (0, -330, GOLD_HI), (-90, -260, hx('#5FBF7A')))):
            circle(ctx, bx, by, 18); col(ctx, c, a * (0.7 + 0.3 * math.sin(t * 2.2 + k))); ctx.fill()
    if star:
        ctx.save(); ctx.translate(0, -470); ctx.rotate(0.15 * math.sin(t * 0.8))
        star_path(ctx, 0, 0, 52, 22); col(ctx, GOLD_HI, a); ctx.fill(); ctx.restore()
    ctx.restore()


def star_path(ctx, x, y, r1, r2, n=5):
    pts = []
    for k in range(2 * n):
        r = r1 if k % 2 == 0 else r2; an = -math.pi / 2 + k * math.pi / n; pts.append((x + r * math.cos(an), y + r * math.sin(an)))
    poly(ctx, pts)


def gift(ctx, x, y, w, c, a=1.0, rib=GOLD_HI, bow=True):
    ctx.rectangle(x - w / 2, y - w / 2, w, w); col(ctx, c, a); ctx.fill()
    ctx.rectangle(x - w * 0.08, y - w / 2, w * 0.16, w); ctx.rectangle(x - w / 2, y - w * 0.08, w, w * 0.16); col(ctx, rib, a); ctx.fill()
    if bow:
        ellipse(ctx, x - w * 0.15, y - w / 2 - 12, w * 0.16, w * 0.09); ellipse(ctx, x + w * 0.15, y - w / 2 - 12, w * 0.16, w * 0.09); col(ctx, rib, a); ctx.fill()


def wreath(ctx, x, y, r, a=1.0, t=0.0):
    for k in range(22):
        an = k * 2 * math.pi / 22
        ctx.save(); ctx.translate(x + r * math.cos(an), y + r * math.sin(an)); ctx.rotate(an + 0.6)
        ellipse(ctx, 0, 0, r * 0.32, r * 0.14); col(ctx, TREE if k % 2 else TREE_D, a); ctx.fill(); ctx.restore()
    for k in range(6):
        an = k * 2 * math.pi / 6 + 0.3; circle(ctx, x + r * math.cos(an), y + r * math.sin(an), r * 0.08); col(ctx, RED, a); ctx.fill()
    poly(ctx, [(x - r * 0.3, y + r + 6), (x, y + r - 12), (x + r * 0.3, y + r + 6), (x, y + r + 26)]); col(ctx, RED, a); ctx.fill()


def platter(ctx, x, y, s, a=1.0):
    """A feast platter: roast, bread loaf and grapes."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ellipse(ctx, 0, 30, 190, 55); col(ctx, hx('#C9B48A'), a); ctx.fill()
    ellipse(ctx, -40, 0, 100, 60); col(ctx, hx('#A45A2A'), a); ctx.fill()                   # roast
    ellipse(ctx, -60, -18, 50, 22); col(ctx, hx('#C77A3C'), a); ctx.fill()
    ellipse(ctx, 90, 4, 62, 36); col(ctx, hx('#D9A050'), a); ctx.fill()                       # round loaf
    for k in range(4): ctx.move_to(60 + k * 18, -20); ctx.line_to(66 + k * 18, 28)
    col(ctx, hx('#9C6A2A'), a); ctx.set_line_width(4); ctx.stroke()
    for k, (gx, gy) in enumerate(((140, 30), (160, 20), (150, 44), (170, 40), (160, 58), (178, 56))):
        circle(ctx, gx, gy, 12); col(ctx, hx('#6B2E6E'), a); ctx.fill()
    ctx.restore()


def candle(ctx, x, y, s, t, a=1.0, c=CREAM, seed=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -14, -90, 28, 90, 6); col(ctx, c, a); ctx.fill()
    f = 1 + 0.12 * math.sin(t * 11 + seed * 5)
    radial_glow(ctx, 0, -110, 46, GOLD_HI, 0.35 * a)
    ctx.save(); ctx.translate(0, -94); ctx.scale(1, f)
    ctx.move_to(0, -36); ctx.curve_to(14, -18, 12, 0, 0, 2); ctx.curve_to(-12, 0, -14, -18, 0, -36); col(ctx, hx('#FFB23E'), a); ctx.fill()
    ctx.restore(); ctx.restore()


def figurine(ctx, x, y, s, a=1.0):
    """Small wax/clay figurine (sigillaria gifts)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    circle(ctx, 0, -78, 18); col(ctx, hx('#E7C98E'), a); ctx.fill()
    poly(ctx, [(-24, 0), (24, 0), (16, -60), (-16, -60)]); col(ctx, hx('#E7C98E'), a); ctx.fill()
    ctx.rectangle(-30, 0, 60, 10); col(ctx, hx('#C9A76A'), a); ctx.fill()
    ctx.restore()


def oil_lamp(ctx, x, y, s, t, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ellipse(ctx, 0, 0, 60, 24); col(ctx, hx('#B86A3C'), a); ctx.fill()
    poly(ctx, [(40, -10), (86, -18), (86, 2), (40, 10)]); col(ctx, hx('#B86A3C'), a); ctx.fill()
    radial_glow(ctx, 92, -30, 60, GOLD_HI, 0.35 * a)
    f = 1 + 0.15 * math.sin(t * 12 + x)
    ctx.save(); ctx.translate(92, -16); ctx.scale(1, f)
    ctx.move_to(0, -34); ctx.curve_to(12, -16, 10, 0, 0, 2); ctx.curve_to(-10, 0, -12, -16, 0, -34); col(ctx, hx('#FFB23E'), a); ctx.fill()
    ctx.restore(); ctx.restore()


def column(ctx, x, top, bot, w, a=1.0):
    ctx.rectangle(x - w / 2, top, w, bot - top); col(ctx, MARBLE, a); ctx.fill()
    for k in range(-2, 3): ctx.move_to(x + k * w / 6, top + 30); ctx.line_to(x + k * w / 6, bot - 20)
    col(ctx, MARBLE_D, a); ctx.set_line_width(3); ctx.stroke()
    ctx.rectangle(x - w / 2 - 16, top - 26, w + 32, 30); ctx.rectangle(x - w / 2 - 12, bot - 10, w + 24, 26); col(ctx, MARBLE_D, a); ctx.fill()
    for sx in (-1, 1): circle(ctx, x + sx * (w / 2 + 8), top - 14, 13); col(ctx, MARBLE_D, a); ctx.fill()   # Ionic volutes


def roman_temple(ctx, x, y, s, a=1.0):
    """A Roman temple front on a high podium (style of the Temple of Saturn in the Forum)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-440, -120, 880, 120); col(ctx, MARBLE_D, a); ctx.fill()                      # podium
    for k in range(5): ctx.rectangle(-200 + k * 0, -120 + k * 24, 400, 24)
    for i in range(6): column(ctx, -375 + i * 150, -640, -130, 66, a)
    ctx.rectangle(-430, -720, 860, 80); col(ctx, MARBLE, a); ctx.fill()                         # entablature
    ctx.move_to(-430, -700); ctx.line_to(-410, -700)
    ctx.rectangle(-430, -660, 860, 10); col(ctx, MARBLE_D, a); ctx.fill()
    poly(ctx, [(-460, -720), (460, -720), (0, -900)]); col(ctx, MARBLE, a); ctx.fill_preserve()   # pediment
    col(ctx, MARBLE_D, a); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()


def rome_bg(ctx, t, dusk=0.0):
    vgrad(ctx, 0, 0, H, [(0, mix(hx('#F0B878'), hx('#3B2A4A'), dusk)), (0.55, mix(hx('#E58C64'), hx('#2A2238'), dusk)), (1, hx('#7A4E36'))])
    circle(ctx, 860, 420, 80); col(ctx, hx('#FFE7A8'), 0.8 * (1 - dusk)); ctx.fill()
    rng = random.Random(5)                                                                       # distant rooftops and cypresses
    for k in range(9):
        bx = k * 130 - 20; bh = rng.uniform(120, 260)
        ctx.rectangle(bx, 1150 - bh, 120, bh); col(ctx, mix(hx('#C9875A'), hx('#3A2C38'), dusk), 0.8); ctx.fill()
        poly(ctx, [(bx - 10, 1150 - bh), (bx + 130, 1150 - bh), (bx + 60, 1150 - bh - 50)]); col(ctx, mix(hx('#A4553A'), hx('#2E2230'), dusk), 0.9); ctx.fill()
    for cx in (70, 1010):
        ellipse(ctx, cx, 960, 34, 170); col(ctx, mix(hx('#3E5A34'), hx('#1E2A22'), dusk)); ctx.fill()
    ctx.rectangle(0, 1150, W, 770); col(ctx, mix(hx('#C9A877'), hx('#3A2C30'), dusk)); ctx.fill()
    for k in range(10): ctx.move_to(0, 1190 + k * 70); ctx.line_to(W, 1190 + k * 70)
    col(ctx, hx('#8A6A44'), 0.25); ctx.set_line_width(2); ctx.stroke()
    P.grain(ctx, t, 0.07)


def snow(ctx, t, x0, y0, w, h, n=80, seed=4, a=0.85):
    rng = random.Random(seed)
    for i in range(n):
        sx = x0 + (rng.uniform(0, w) + 18 * math.sin(t * 0.8 + i)) % w
        sy = y0 + (rng.uniform(0, h) + t * rng.uniform(30, 70)) % h
        circle(ctx, sx, sy, rng.uniform(2, 5)); col(ctx, (1, 1, 1), a); ctx.fill()


def fir(ctx, x, y, s, c=TREE_D, a=1.0, snowy=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-14, 0, 28, 50); col(ctx, hx('#4A3020'), a); ctx.fill()
    for i, (w_, y0) in enumerate(((140, 10), (110, -80), (78, -160))):
        poly(ctx, [(-w_, y0), (w_, y0), (0, y0 - 150)]); col(ctx, c, a); ctx.fill()
        if snowy:
            poly(ctx, [(-w_ * 0.45, y0 - 80), (0, y0 - 150), (w_ * 0.45, y0 - 80), (0, y0 - 100)]); col(ctx, hx('#EAF0F6'), 0.9 * a); ctx.fill()
    ctx.restore()


ROMANS = [dict(skin=hx('#C68E62'), hair=hx('#2A1C14'), hs='short', shirt=hx('#F1E6CF'), pants=hx('#D8C9A8')),
          dict(skin=hx('#A26B48'), hair=hx('#1E1410'), hs='long', shirt=hx('#B86A3C'), pants=hx('#8E4E2C')),
          dict(skin=hx('#D8A47E'), hair=hx('#5B3A22'), hs='short', shirt=hx('#5A6E8C'), pants=hx('#43536B')),
          dict(skin=hx('#8D5A3B'), hair=hx('#1E1410'), hs='puffs', shirt=hx('#6B7A3A'), pants=hx('#4E5A2A'))]
MODERN = dict(skin=hx('#F1C9A5'), hair=hx('#7A4A28'), hs='long', shirt=RED, pants=hx('#2F3A55'))


def sash(ctx, x, g, s, c=TERRA, a=1.0):
    """Toga-style drape across a style-E body (shoulder to hip)."""
    ctx.save(); ctx.translate(x, g); ctx.scale(s, s)
    poly(ctx, [(-56, -340), (-20, -340), (60, -200), (30, -190)]); col(ctx, c, a); ctx.fill(); ctx.restore()


def card(ctx, x, y, w, h, lines, s_=1.0, rot=-0.02, size=72):
    if s_ <= 0: return
    ctx.save(); ctx.translate(x, y); S(ctx, s_); ctx.rotate(rot)
    rrect(ctx, -w / 2, -h / 2 + 10, w, h, 30); col(ctx, (0, 0, 0), 0.25); ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, 30); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
    n = len(lines)
    for i, (l, c) in enumerate(lines):
        text(ctx, l, 0, (i - (n - 1) / 2) * size * 1.1 + size * 0.35, TITLE, size, c, align='c')
    ctx.restore()


# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t, lt, R):
    """An open storybook: the left page shows a Christmas tree, the right page is blank until a '?' appears on 'half'."""
    th = wt(R, 'c0', 'half')
    z = 1.0 + 0.10 * ease_io(ss(0, R.end('c0'), t))
    ctx.save(); camera(ctx, z, 540, 820)
    warm_bg(ctx, t, 'wall')
    ctx.save(); ctx.translate(540, 830)
    rrect(ctx, -470, -330, 940, 640, 24); col(ctx, hx('#5A2E1E')); ctx.fill()                     # cover
    for sx in (-1, 1):
        ctx.save(); ctx.scale(sx, 1)
        ctx.move_to(0, -290); ctx.curve_to(150, -320, 300, -300, 440, -290); ctx.line_to(440, 290); ctx.curve_to(300, 280, 150, 300, 0, 290); ctx.close_path()
        col(ctx, hx('#FBF3E2')); ctx.fill(); ctx.restore()
    ctx.move_to(0, -290); ctx.line_to(0, 290); col(ctx, hx('#C9B48A')); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()
    xmas_tree(ctx, 320, 960, 0.5, t)
    text(ctx, "Christmas", 320, 680, HAND, 58, INK, align='c')
    k = ss(th - 0.1, th + 0.4, t)
    if k > 0:
        ctx.save(); ctx.translate(760, 860); S(ctx, 0.6 + 0.4 * ease_io(k))
        text(ctx, "?", 0, 80, TITLE, 260, TERRA, k, align='c'); ctx.restore()
    ctx.restore()
    chip(ctx, 540, 300, "Half the story?", 56, GOLD, INK, pop(t, th, 0.3))


def sc_world(ctx, t, lt, R):
    """A snowy street at night, a tree glowing in every window."""
    z = 1.04 - 0.04 * ease_io(ss(R.SC['world'], R.end('c1'), t))
    ctx.save(); camera(ctx, z, 540, 900)
    vgrad(ctx, 0, 0, H, [(0, hx('#0E1C33')), (0.7, hx('#25406A')), (1, hx('#33507A'))])
    rng = random.Random(9)
    for i in range(60): circle(ctx, rng.uniform(0, W), rng.uniform(0, 600), rng.uniform(1, 3)); col(ctx, (1, 1, 1), 0.6); ctx.fill()
    cols = [hx('#B86A3C'), hx('#5A6E8C'), hx('#6B7A3A'), hx('#8A5A7A'), hx('#C99B62')]
    for i in range(4):
        hx0 = 20 + i * 265; hw = 250; hh = 420 + (i % 2) * 80; base = 1260
        ctx.rectangle(hx0, base - hh, hw, hh); col(ctx, cols[i]); ctx.fill()
        poly(ctx, [(hx0 - 14, base - hh), (hx0 + hw + 14, base - hh), (hx0 + hw / 2, base - hh - 130)]); col(ctx, hx('#2A2238')); ctx.fill()
        poly(ctx, [(hx0 - 14, base - hh), (hx0 + hw + 14, base - hh), (hx0 + hw / 2, base - hh - 130)], ); ctx.set_line_width(10); col(ctx, hx('#EAF0F6')); ctx.stroke()
        wx, wy = hx0 + 40, base - hh + 90
        rrect(ctx, wx, wy, 170, 200, 8); col(ctx, hx('#FFD58A')); ctx.fill()
        a = pop(t, R.SC['world'] + 0.3 + i * 0.35, 0.3)
        if a > 0: xmas_tree(ctx, wx + 85, wy + 175, 0.3 * min(a, 1.05), t + i, star=True)
        ctx.rectangle(wx + 80, wy, 10, 200); ctx.rectangle(wx, wy + 95, 170, 10); col(ctx, hx('#3E2716')); ctx.fill()
        rrect(ctx, hx0 + 90, base - 150, 70, 150, 6); col(ctx, hx('#3E2716')); ctx.fill()
        wreath(ctx, hx0 + 125, base - 100, 22)
    ctx.rectangle(0, 1260, W, 660); col(ctx, hx('#E8EEF5')); ctx.fill()
    snow(ctx, t, 0, 0, W, 1300, 90)
    ctx.restore()
    chip(ctx, 540, 300, "a Christian holiday", 52, GOLD, INK, pop(t, wt(R, 'c1', 'christian'), 0.3))
    chip(ctx, 540, 1150, "celebrated around the world", 40, PAPER, INK, pop(t, wt(R, 'c1', 'world') - 0.2, 0.3))


def sc_older(ctx, t, lt, R):
    """Familiar things: gifts, evergreens, a feast. Their roots run older."""
    v = R.V['c2']
    z = 1.0 + 0.05 * ease_io(ss(v, R.end('c2'), t))
    ctx.save(); camera(ctx, z, 540, 860)
    warm_bg(ctx, t, 'paper')
    items = [(270, 700, 'gift'), (810, 700, 'wreath'), (540, 1010, 'feast')]
    for i, (x, y, kind) in enumerate(items):
        a = pop(t, wt(R, 'c2', 'familiar') - 0.2 + i * 0.3, 0.35)
        if a <= 0: continue
        ctx.save(); ctx.translate(x, y); S(ctx, min(a, 1.05))
        if kind == 'gift': gift(ctx, -60, 20, 150, RED); gift(ctx, 80, 50, 100, TREE, rib=CREAM)
        elif kind == 'wreath': wreath(ctx, 0, 0, 120)
        else: platter(ctx, 0, 0, 1.25)
        ctx.restore()
    ctx.restore()
    chip(ctx, 540, 300, "familiar traditions", 52, GOLD, INK, pop(t, wt(R, 'c2', 'familiar'), 0.3))
    stamp(ctx, t, wt(R, 'c2', 'long') - 0.05, 540, 1160, "OLDER ROOTS", fill=TERRA, ink=CREAM, size=70, w=560, rot=-0.04)


def sc_question(ctx, t, lt, R):
    v = R.V['c3']
    z = 1.0 + 0.08 * ease_io(ss(v, R.end('c3') + 0.6, t))
    ctx.save(); camera(ctx, z, 540, 800)
    warm_bg(ctx, t, 'night')
    xmas_tree(ctx, 250, 1180, 0.55, t)
    column(ctx, 850, 640, 1230, 110)
    ctx.rectangle(0, 1230, W, 40); col(ctx, hx('#3A2440')); ctx.fill()
    ctx.restore()
    tp = wt(R, 'c3', 'pagan')
    card(ctx, 540, 520, 820, 300, [("Is Christmas", INK), ("really PAGAN?", TERRA)], pop(t, v + 0.3, 0.4) * (1 + 0.02 * math.sin(t * 3)), size=78)
    if t > tp: chip(ctx, 540, 760, "?", 80, GOLD, INK, pop(t, tp, 0.3), pad=40)


def sc_travel(ctx, t, lt, R):
    if lt < 3.0:
        series.scene_title(ctx, t, lt, R); return
    sc_rome(ctx, t, lt, R)


def sc_rome(ctx, t, lt, R):
    v = R.V['c5']
    t0 = R.SC['travel'] + 3.0
    z = lerp(1.0, 1.12, ease_io(ss(t0, R.end('c5') + 0.3, t)))
    ctx.save(); camera(ctx, z, 540, 760)
    rome_bg(ctx, t, 0.15)
    roman_temple(ctx, 540, 1170, 0.95)
    for i in range(3):                                                                           # garlands across the columns
        x0 = 540 + (-375 + i * 300) * 0.95; x1 = x0 + 285
        ctx.move_to(x0, 560); ctx.curve_to(x0 + 90, 640, x1 - 90, 640, x1, 560); col(ctx, TREE, ss(v + 0.6, v + 1.2, t)); ctx.set_line_width(18); ctx.stroke()
    ctx.restore()
    if t > t0:
        k = min(1, (t - t0) / 0.35); ctx.save(); col(ctx, (1, 0.96, 0.85), 1 - k); ctx.paint(); ctx.restore()
    chip(ctx, 540, 300, "Ancient Rome", 56, GOLD, INK, pop(t, t0 + 0.1, 0.3) * (1 - ss(v - 0.2, v, t)))
    chip(ctx, 540, 300, "every December", 52, PAPER, INK, pop(t, v, 0.3))
    ts = wt(R, 'c5', 'saturnalia')
    stamp(ctx, t, ts - 0.05, 540, 1110, "SATURNALIA", "festival of the god Saturn", fill=GOLD, ink=INK, size=78, w=700, rot=-0.03)


def sc_feast(ctx, t, lt, R):
    v = R.V['c6']
    tg, tf, tfr = wt(R, 'c6', 'gifts'), wt(R, 'c6', 'feasts'), wt(R, 'c6', 'friends')
    z = lerp(1.0, 1.08, ease_io(ss(v, R.end('c6'), t)))
    ctx.save(); camera(ctx, z, 540, 900)
    warm_bg(ctx, t, 'spot')
    for i in range(4):                                                                            # diners stand behind the table
        a = pop(t, tfr - 0.4 + i * 0.15, 0.3) if i in (0, 3) else 1.0
        if a <= 0.02: continue
        x = 180 + i * 240
        people.person(ctx, x, 1060, 1.1, ROMANS[i], t, pose='wave' if (i == 3 and t > tfr) else 'stand', look=(0.4 if i < 2 else -0.4, 0),
                      mouth='grin' if t > tfr else 'smile', seed=i * 0.9, face_dir=1 if i < 2 else -1, a=min(a, 1))
        sash(ctx, x, 1060 + 3 * math.sin(t * 1.7 + i * 0.9), 1.1, [TERRA, GOLD, CREAM, TERRA][i], min(a, 1))
    rrect(ctx, 60, 900, 960, 60, 14); col(ctx, WOOD); ctx.fill()                                  # table
    ctx.rectangle(90, 960, 900, 220); col(ctx, WOOD_D); ctx.fill()
    a = pop(t, tf - 0.2, 0.35)
    if a > 0: platter(ctx, 540, 860, 1.0 * min(a, 1.05))
    oil_lamp(ctx, 170, 880, 0.9, t); oil_lamp(ctx, 880, 880, 0.9, t)
    for i in range(3):
        b = pop(t, tg - 0.1 + i * 0.2, 0.3)
        if b <= 0: continue
        if i == 1: figurine(ctx, 330, 890, 1.0 * min(b, 1.05))
        else: candle(ctx, 280 + i * 60, 895, 0.9 * min(b, 1.05), t, seed=i)
    ctx.restore()
    chip(ctx, 540, 300, "gifts", 56, GOLD, INK, pop(t, tg, 0.3) * (1 - ss(tf - 0.2, tf, t)))
    chip(ctx, 540, 300, "feasts", 56, GOLD, INK, pop(t, tf, 0.3) * (1 - ss(tfr - 0.2, tfr, t)))
    chip(ctx, 540, 300, "friends & family", 56, GOLD, INK, pop(t, tfr, 0.3))
    label(ctx, "Saturnalia gifts: candles and little figurines", 540, 1240, ss(tg + 0.4, tg + 0.7, t), size=28)


def sc_familiar(ctx, t, lt, R):
    """Gag: a Roman guest and a modern Christmas guest, each holding a gift, turn to each other. Slow double blink."""
    v = R.V['c7']; e = R.end('c7')
    b1, b2 = e + 0.25, e + 0.55
    z = 1.0 + 0.05 * ease_io(ss(R.SC['familiar'], R.V['c8'], t))
    ctx.save(); camera(ctx, z, 540, 1000)
    ctx.save(); ctx.rectangle(0, 0, 540, H); ctx.clip(); rome_bg(ctx, t, 0.25); column(ctx, 120, 500, 1150, 90); ctx.restore()
    ctx.save(); ctx.rectangle(540, 0, 540, H); ctx.clip()
    warm_bg(ctx, t, 'wall'); xmas_tree(ctx, 940, 1120, 0.55, t); ctx.restore()
    ctx.rectangle(534, 0, 12, H); col(ctx, GOLD); ctx.fill()
    turn = ss(v - 0.1, v + 0.4, t)
    ctx.save(); ctx.rectangle(0, 0, W, 1300); ctx.clip()
    people.person(ctx, 300, 1640, 1.5, ROMANS[0], t, pose='stand', look=(turn, -0.1), mouth='smile' if t < e else 'flat', brow=0.3 * turn,
                  blinks=(b1, b2), seed=0.3, face_dir=1 if turn > 0.5 else 0)
    sash(ctx, 300, 1640 + 3 * math.sin(t * 1.7 + 0.3), 1.5, TERRA)
    people.person(ctx, 790, 1640, 1.5, MODERN, t, pose='stand', look=(-turn, -0.1), mouth='smile' if t < e else 'flat', brow=0.3 * turn,
                  blinks=(b1 + 0.05, b2 + 0.05), seed=1.4, face_dir=-1 if turn > 0.5 else 0)
    gift(ctx, 390, 1210, 110, hx('#C9A76A'), rib=TERRA, bow=False)
    gift(ctx, 700, 1210, 110, RED, rib=GOLD_HI)
    ctx.restore()
    ctx.restore()
    label(ctx, "Rome · Saturnalia", 270, 300, 1.0, size=30)
    label(ctx, "Today · Christmas", 810, 300, 1.0, size=30)


def sc_evergreen(ctx, t, lt, R):
    v = R.V['c8']
    te, tl, td = wt(R, 'c8', 'evergreen'), wt(R, 'c8', 'life'), wt(R, 'c8', 'darkest')
    dark = ss(td - 0.3, td + 0.8, t)
    zk = ease_io(ss(te - 0.3, te + 1.4, t))
    z = lerp(1.0, 1.18, zk); cx = lerp(540, 540, zk); cy = lerp(900, 960, zk)
    ctx.save(); camera(ctx, z, cx, cy)
    vgrad(ctx, 0, 0, H, [(0, mix(hx('#1A2B4A'), hx('#0A1020'), dark)), (0.7, mix(hx('#3A5680'), hx('#162236'), dark)), (1, hx('#40597E'))])
    circle(ctx, 820, 380, 70); col(ctx, hx('#F6EFD8'), 0.9); ctx.fill()
    for i, x in enumerate((60, 200, 900, 1040)): fir(ctx, x, 1180 + (i % 2) * 30, 1.2 - 0.15 * (i % 2))
    ctx.rectangle(330, 760, 420, 440); col(ctx, hx('#6E4528')); ctx.fill()                       # timber house
    for k in range(9): ctx.move_to(330, 780 + k * 48); ctx.line_to(750, 780 + k * 48)
    col(ctx, hx('#4A2E1A'), 0.6); ctx.set_line_width(4); ctx.stroke()
    poly(ctx, [(300, 770), (780, 770), (540, 560)]); col(ctx, hx('#3A2418')); ctx.fill()
    poly(ctx, [(300, 770), (780, 770), (540, 560)]); col(ctx, hx('#EAF0F6')); ctx.set_line_width(14); ctx.stroke()
    rrect(ctx, 480, 980, 120, 220, 8); col(ctx, hx('#3E2716')); ctx.fill()                        # door
    rrect(ctx, 370, 860, 90, 90, 6); col(ctx, hx('#FFD58A')); ctx.fill()
    radial_glow(ctx, 415, 905, 120, hx('#FFD58A'), 0.3)
    g = pop(t, te - 0.1, 0.4)                                                                     # evergreen boughs over the door
    if g > 0:
        for k in range(9):
            bx = 450 + k * 22; by = 965 - 18 * math.sin(k / 8 * math.pi)
            ctx.save(); ctx.translate(bx, by); ctx.rotate(-0.6 + k * 0.15); S(ctx, min(g, 1.05))
            ellipse(ctx, 0, 0, 34, 12); col(ctx, TREE if k % 2 else hx('#3E8E5A')); ctx.fill(); ctx.restore()
    ctx.rectangle(0, 1200, W, 720); col(ctx, hx('#E8EEF5')); ctx.fill()
    snow(ctx, t, 0, 0, W, 1250, 110)
    ctx.restore()
    chip(ctx, 540, 300, "parts of Europe", 52, PAPER, INK, pop(t, v + 0.1, 0.3) * (1 - ss(te - 0.2, te, t)))
    chip(ctx, 540, 300, "evergreens in winter", 52, GOLD, INK, pop(t, te, 0.3) * (1 - ss(tl - 0.2, tl, t)))
    chip(ctx, 540, 300, "life & endurance", 52, hx('#3E8E5A'), CREAM, pop(t, tl, 0.3))


def sc_braid(ctx, t, lt, R):
    """Two strands, older seasonal customs (gold) and Christian celebrations (green), twist together over centuries;
    new traditions bud along the braid."""
    v9, v10 = R.V['c9'], R.V['c10']
    ti, tn = wt(R, 'c10', 'intertwined'), wt(R, 'c10', 'new')
    warm_bg(ctx, t, 'paper')
    grow = ease_io(ss(v9 + 0.3, ti + 0.6, t))
    twist = ss(v10, ti + 0.4, t)
    y0, y1 = 470, 1250
    for strand, c in ((0, GOLD), (1, TREE)):
        ctx.move_to(540 + (-200 if strand == 0 else 200), y0)
        N = 60
        for k in range(1, N + 1):
            u = k / N
            if u > grow: break
            y = lerp(y0, y1, u)
            sep = lerp(200, 0, twist * min(1, u * 1.6))
            ph = u * 6 * math.pi * twist
            x = 540 + (sep if strand else -sep) + (1 if strand else -1) * 90 * math.sin(ph) * twist
            ctx.line_to(x, y)
        col(ctx, c); ctx.set_line_width(30); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    text(ctx, "older seasonal customs", 300, 430, SANS, 38, hx('#8A6A1E'), ss(v9 + 0.4, v9 + 0.8, t), align='c', bold=True)
    text(ctx, "Christian celebrations", 780, 430, SANS, 38, TREE_D, ss(v9 + 0.4, v9 + 0.8, t), align='c', bold=True)
    for i, (u, kind) in enumerate(((0.45, 'star'), (0.62, 'gift'), (0.8, 'wreath'), (0.95, 'candle'))):   # new traditions bud
        a = pop(t, tn + i * 0.3, 0.35)
        if a <= 0: continue
        y = lerp(y0, y1, u); x = 540 + (1 if i % 2 else -1) * 170
        ctx.save(); ctx.translate(x, y); S(ctx, min(a, 1.05))
        if kind == 'star': star_path(ctx, 0, 0, 44, 18); col(ctx, GOLD_HI); ctx.fill()
        elif kind == 'gift': gift(ctx, 0, 0, 70, RED)
        elif kind == 'wreath': wreath(ctx, 0, 0, 38)
        else: candle(ctx, 0, 40, 0.7, t)
        ctx.restore()
    chip(ctx, 540, 300, "as Christianity spread", 48, TREE, CREAM, pop(t, v9, 0.3) * (1 - ss(v10 - 0.2, v10, t)))
    chip(ctx, 540, 300, "over centuries", 52, GOLD, INK, pop(t, v10, 0.3) * (1 - ss(tn - 0.2, tn, t)))
    chip(ctx, 540, 300, "new traditions, too", 52, TERRA, CREAM, pop(t, tn, 0.3))


def sc_verdict(ctx, t, lt, R):
    v11, v12 = R.V['c11'], R.V['c12']
    warm_bg(ctx, t, 'night')
    tilt = ss(v12, v12 + 0.3, t)
    card(ctx, 540, 640, 820, 300, [("A pagan", INK), ("holiday?", TERRA)], pop(t, v11 + 0.1, 0.4), rot=lerp(-0.02, -0.12, tilt), size=84)
    stamp(ctx, t, v12 + 0.05, 540, 1020, "NOT EXACTLY", fill=GOLD, ink=INK, size=84, w=640, rot=0.04)


def sc_birth(ctx, t, lt, R):
    """A stable under a bright star (distinctly Christian), then the wider circle of customs around it."""
    v13, v14 = R.V['c13'], R.V['c14']
    tb = wt(R, 'c14', 'broader')
    out = ease_io(ss(v14, tb + 0.6, t))
    z = lerp(1.18, 1.0, out)
    ctx.save(); camera(ctx, z, 540, 820)
    vgrad(ctx, 0, 0, H, [(0, hx('#101A36')), (0.75, hx('#2A3460')), (1, hx('#3A3060'))])
    rng = random.Random(3)
    for i in range(70): circle(ctx, rng.uniform(0, W), rng.uniform(0, 1100), rng.uniform(1, 3)); col(ctx, (1, 1, 1), 0.5 + 0.3 * math.sin(t * 2 + i)); ctx.fill()
    radial_glow(ctx, 540, 420, 260, GOLD_HI, 0.45)
    star_path(ctx, 540, 420, 70, 26); col(ctx, GOLD_HI); ctx.fill()
    ctx.move_to(540, 490); ctx.line_to(540, 700); col(ctx, GOLD_HI, 0.35); ctx.set_line_width(6); ctx.stroke()
    ctx.move_to(0, 1060)
    for k in range(12): ctx.line_to(k * 100, 1010 - 40 * math.sin(k * 0.8))
    ctx.line_to(W, 1300); ctx.line_to(0, 1300); ctx.close_path(); col(ctx, hx('#1C1A30')); ctx.fill()
    poly(ctx, [(360, 1000), (720, 1000), (720, 790), (540, 700), (360, 790)]); col(ctx, hx('#4A3020')); ctx.fill()   # stable
    rrect(ctx, 470, 860, 140, 140, 6); col(ctx, hx('#FFD58A')); ctx.fill(); radial_glow(ctx, 540, 930, 180, hx('#FFD58A'), 0.35)
    poly(ctx, [(340, 800), (540, 690), (740, 800)], close=False); col(ctx, hx('#2A1A10')); ctx.set_line_width(18); ctx.stroke()
    ctx.rectangle(0, 1200, W, 720); col(ctx, hx('#1C1A30')); ctx.fill()
    if out > 0:                                                                                  # ring of customs around it
        for i, kind in enumerate(('tree', 'gift', 'wreath', 'feast', 'candle', 'lights')):
            a = pop(t, tb + i * 0.15, 0.3)
            if a <= 0: continue
            an = -math.pi + i * math.pi / 5; x = 540 + 340 * math.cos(an); y = 900 - 330 * abs(math.sin(an))
            ctx.save(); ctx.translate(x, y); S(ctx, min(a, 1.05))
            circle(ctx, 0, 0, 78); col(ctx, PAPER, 0.92); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
            if kind == 'tree': xmas_tree(ctx, 0, 34, 0.16, t)
            elif kind == 'gift': gift(ctx, 0, 6, 64, RED)
            elif kind == 'wreath': wreath(ctx, 0, 0, 36)
            elif kind == 'feast': platter(ctx, -8, 0, 0.36)
            elif kind == 'candle': candle(ctx, 0, 38, 0.6, t)
            else: fir(ctx, 0, 40, 0.3, snowy=True)
            ctx.restore()
    ctx.restore()
    chip(ctx, 540, 300, "distinctly Christian", 52, GOLD, INK, pop(t, wt(R, 'c13', 'distinctly'), 0.3) * (1 - ss(tb - 0.3, tb, t)))
    chip(ctx, 540, 300, "a broader cultural history", 46, PAPER, INK, pop(t, tb, 0.3))


def sc_together(ctx, t, lt, R):
    v = R.V['c15']
    tr, tc, tt = wt(R, 'c15', 'religion'), wt(R, 'c15', 'culture'), wt(R, 'c15', 'tradition')
    warm_bg(ctx, t, 'wall')
    joined = ss(tt + 0.3, tt + 1.0, t)
    xmas_tree(ctx, 540, 1120, 0.85, t, a=1.0)
    for i, (word, tw, c, fx, fy) in enumerate((("religion", tr, GOLD, 250, 520), ("culture", tc, TERRA, 830, 640), ("tradition", tt, TEAL, 250, 780))):
        a = pop(t, tw - 0.1, 0.3)
        if a <= 0: continue
        x = lerp(fx, 540, ease_io(joined)); y = lerp(fy, 740 + i * 0, ease_io(joined))
        chip(ctx, x, y, word, 58, c, CREAM if c != GOLD else INK, min(a, 1.0) * (1 - joined))
    if joined > 0: radial_glow(ctx, 540, 650, 300, GOLD_HI, 0.5 * joined * (1 - ss(tt + 1.0, tt + 1.6, t)))
    chip(ctx, 540, 300, "Christmas as we know it", 50, GOLD, INK, pop(t, v + 0.1, 0.3))
    label(ctx, "centuries in the making", 540, 1240, ss(wt(R, 'c15', 'centuries') - 0.1, wt(R, 'c15', 'centuries') + 0.2, t), size=32)


def sc_mystery(ctx, t, lt, R):
    v16, v17, v18 = R.V['c16'], R.V['c17'], R.V['c18']
    td = wt(R, 'c17', 'december')
    zk = ease_io(ss(td - 0.3, td + 1.2, t))
    ctx.save(); camera(ctx, lerp(1.0, 1.32, zk), lerp(540, 680, zk), lerp(900, 860, zk))
    warm_bg(ctx, t, 'spot')
    # a closed book with a ribbon (the Bible), then a December calendar
    ctx.save(); ctx.translate(300, 860); ctx.rotate(-0.06)
    rrect(ctx, -170, -230, 340, 460, 16); col(ctx, hx('#4A2418')); ctx.fill()
    rrect(ctx, -150, -210, 300, 420, 10); col(ctx, hx('#5E3020')); ctx.fill()
    ctx.rectangle(100, -200, 10, 380); col(ctx, GOLD); ctx.fill()
    text(ctx, "Bible", 0, -110, TITLE, 52, GOLD_HI, align='c')
    ctx.rectangle(40, 230, 20, 70); col(ctx, RED); ctx.fill()
    ctx.restore()
    ctx.save(); ctx.translate(730, 880)
    rrect(ctx, -230, -260, 460, 520, 24); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    rrect(ctx, -230, -260, 460, 110, 24); col(ctx, RED); ctx.fill(); ctx.rectangle(-230, -190, 460, 40); col(ctx, RED); ctx.fill()
    text(ctx, "DECEMBER", 0, -186, TITLE, 52, CREAM, align='c')
    text(ctx, "25", 0, 120, TITLE, 230, INK, align='c')
    k = ss(td + 0.3, td + 1.0, t)
    if k > 0:
        ctx.new_sub_path(); ctx.arc(0, 40, 150, -math.pi / 2, -math.pi / 2 + 2 * math.pi * k); col(ctx, TERRA); ctx.set_line_width(12); ctx.stroke()
    ctx.restore()
    ctx.restore()
    s = pop(t, wt(R, 'c17', 'bible'), 0.35) * (1 - ss(td - 0.3, td, t))
    if s > 0: chip(ctx, 300, 1180, "no date given", 42, PAPER, INK, s)
    chip(ctx, 540, 300, "another mystery", 54, GOLD, INK, pop(t, v16, 0.3) * (1 - ss(v17 - 0.2, v17, t)))
    chip(ctx, 540, 300, "Why December 25?", 54, TERRA, CREAM, pop(t, td, 0.3) * (1 - ss(v18 - 0.2, v18, t)))
    stamp(ctx, t, v18 + 0.1, 540, 330, "NEXT EPISODE", fill=GOLD, ink=INK, size=66, w=600, rot=-0.03)


def sc_follow(ctx, t, lt, R):
    v = R.V['c19']
    E.brand_bg(ctx, t)
    E.logo_small(ctx, 540, 300, ss(v - 0.1, v + 0.3, t))
    xmas_tree(ctx, 540, 1120, 0.7, t)
    card(ctx, 540, 640, 820, 230, [("Curiosities", INK), ("of Christmas", TERRA)], pop(t, wt(R, 'c19', 'curiosities') - 0.1, 0.4), size=74)
    chip(ctx, 540, 1230, "Follow @CuriousAma", 46, GOLD, INK, pop(t, wt(R, 'c19', 'follow'), 0.3))


def sc_end(ctx, t, lt, R):
    v = R.V['c20']
    warm_bg(ctx, t, 'night')
    xmas_tree(ctx, 540, 1150, 0.6, t)
    tb = wt(R, 'c20', 'everything')
    card(ctx, 540, 560, 860, 230, [("Everything has", INK), ("a backstory.", TERRA)], pop(t, tb - 0.1, 0.4) * 1.05, rot=-0.03, size=66)


SCENES = {"hook": sc_hook, "world": sc_world, "older": sc_older, "question": sc_question, "travel": sc_travel, "feast": sc_feast,
          "familiar": sc_familiar, "evergreen": sc_evergreen, "braid": sc_braid, "verdict": sc_verdict, "birth": sc_birth,
          "together": sc_together, "mystery": sc_mystery, "follow": sc_follow, "end": sc_end}


def DIPS(R):
    return [(R.end('c3') + 0.05, R.V['c4'] - 0.05), (R.end('c7') + 0.05, R.V['c8'] - 0.1)]


def sfx(R, X):
    """Shorts rule (guide section 14): voice and music only."""
    return None
