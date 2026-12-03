"""The Curious Past — "How Did AI Start?" code-animated pilot.
Usage:
  python3 pilot.py still 1.0 4.5 ...        # PNG stills at given seconds
  python3 pilot.py render F0 F1 out.mp4     # render frame range to MP4 (video only)
"""
import math, random, sys, os, subprocess
import numpy as np
import cairo
from gfx import *
import timeline as TL

W, H, FPS = TL.W, TL.H, TL.FPS

# ------------------------------------------------------------ palette & type
INK = hx('#2A160C'); CREAM = hx('#F7E7D0'); PAPER = hx('#FBF4E6')
FOREST = hx('#1F4B3A'); GOLD = hx('#D4A44A'); GOLD_HI = hx('#F3D27E')
TERRA = hx('#C2353B'); TEAL = hx('#2F7D7A'); BROWN = hx('#6B3E2E')
SEPIA_HI = hx('#EEDDBA'); SEPIA = hx('#D9BF8F'); SEPIA_INK = hx('#4A2E18')
SANS, TITLE, HAND, MONO = "Inter", "Caprasimo", "Caveat Brush", "Courier 10 Pitch"


def font(ctx, fam, size, bold=False, italic=False):
    ctx.select_font_face(fam, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def text(ctx, s, x, y, fam, size, c, a=1.0, align='l', bold=False, italic=False):
    font(ctx, fam, size, bold, italic)
    e = ctx.text_extents(s)
    if align == 'c':
        x = x - e.width / 2 - e.x_bearing
    elif align == 'r':
        x = x - e.width - e.x_bearing
    ctx.move_to(x, y); col(ctx, c, a); ctx.show_text(s)
    return e


def text_w(ctx, s, fam, size, bold=False):
    font(ctx, fam, size, bold)
    return ctx.text_extents(s).x_advance


def pop(t, t0, d=0.35):
    """ease-out-back 0..1 starting at t0"""
    x = clamp((t - t0) / d)
    c1 = 1.9
    return max(0.02, 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2) if x > 0 else 0.0


# ------------------------------------------------------------ textures
_rng = np.random.default_rng(3)
_g = (_rng.random((480, 270)) * 255).astype(np.uint8)
_gr = np.dstack([_g, _g, _g, np.full_like(_g, 255)])
GRAIN = cairo.ImageSurface.create_for_data(bytearray(_gr.tobytes()), cairo.FORMAT_RGB24, 270, 480)


def grain(ctx, t, a=0.08):
    pat = cairo.SurfacePattern(GRAIN)
    pat.set_extend(cairo.EXTEND_REPEAT)
    m = cairo.Matrix()
    m.scale(0.5, 0.5)
    k = int(t * 12)
    m.translate(-(k * 37) % 270, -(k * 61) % 480)
    pat.set_matrix(m)
    ctx.save(); ctx.set_source(pat)
    ctx.set_operator(cairo.OPERATOR_OVERLAY); ctx.paint_with_alpha(a); ctx.restore()


def vignette(ctx, c=(0.15, 0.08, 0.03), a=0.45, r0=650, r1=1250):
    g = cairo.RadialGradient(540, 960, r0, 540, 960, r1)
    g.add_color_stop_rgba(0, *c, 0); g.add_color_stop_rgba(1, *c, a)
    ctx.set_source(g); ctx.paint()


# ------------------------------------------------------------ stick figures
def stick(ctx, x, y, s=1.0, pose=None, t=0.0, accent=TEAL, hair=None, look=(0, 0),
          mouth='smile', blink=0.0, lw=11, ink=INK, head_fill=PAPER, seated=True, extra=None):
    """Stick figure; (x, y) = hip point. pose: dict of limb angles (radians, 0 = down)."""
    p = dict(lean=0.0, la1=0.3, la2=0.2, ra1=-0.3, ra2=-0.2, ll1=1.4, ll2=0.0, rl1=1.5, rl2=0.0, tilt=0.0)
    if pose: p.update(pose)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    col(ctx, ink); ctx.set_line_width(lw)

    def seg(px, py, a, L):
        return px + L * math.sin(a), py + L * math.cos(a)
    # legs
    for (a1, a2) in ((p['ll1'], p['ll2']), (p['rl1'], p['rl2'])):
        kx, ky = seg(0, 0, a1, 85)
        fx, fy = seg(kx, ky, a2, 85)
        ctx.move_to(0, 0); ctx.line_to(kx, ky); ctx.line_to(fx, fy); ctx.line_to(fx + 22, fy)
        ctx.stroke()
    # torso
    nx, ny = 150 * math.sin(p['lean']), -150 * math.cos(p['lean'])
    ctx.move_to(0, 0); ctx.line_to(nx, ny); ctx.stroke()
    sx, sy = nx * 0.82, ny * 0.82
    # scarf / accent
    if accent is not None:
        ctx.save(); ctx.translate(sx, sy + 6)
        rrect(ctx, -26, -10, 52, 22, 10); col(ctx, accent); ctx.fill_preserve()
        col(ctx, ink); ctx.set_line_width(5); ctx.stroke()
        ctx.move_to(10, 10); ctx.line_to(20, 46); ctx.line_to(4, 44); ctx.close_path()
        col(ctx, accent); ctx.fill_preserve(); col(ctx, ink); ctx.stroke()
        ctx.restore(); col(ctx, ink); ctx.set_line_width(lw)
    # arms
    hands = []
    for (a1, a2) in ((p['la1'], p['la2']), (p['ra1'], p['ra2'])):
        ex, ey = seg(sx, sy, a1, 70)
        hx_, hy_ = seg(ex, ey, a2, 66)
        ctx.move_to(sx, sy); ctx.line_to(ex, ey); ctx.line_to(hx_, hy_); ctx.stroke()
        circle(ctx, hx_, hy_, 8); ctx.fill()
        hands.append((hx_, hy_))
    # head
    hxp, hyp = nx + 56 * math.sin(p['lean'] + p['tilt']), ny - 56 * math.cos(p['lean'] + p['tilt'])
    ctx.save(); ctx.translate(hxp, hyp); ctx.rotate(p['tilt'])
    if hair == 'curl':      # mathematician tuft
        col(ctx, ink)
        for i in range(5):
            ctx.new_sub_path(); ctx.arc(-30 + i * 15, -50, 13, math.pi, 2 * math.pi); ctx.stroke()
    elif hair == 'bun':
        circle(ctx, 30, -48, 20); col(ctx, ink); ctx.fill()
    circle(ctx, 0, 0, 56); col(ctx, head_fill); ctx.fill_preserve(); col(ctx, ink); ctx.set_line_width(lw); ctx.stroke()
    if hair == 'bun':
        ctx.new_sub_path(); ctx.arc(0, 0, 56, math.pi * 1.05, math.pi * 1.95); ctx.set_line_width(lw + 8); ctx.stroke()
        ctx.set_line_width(lw)
    if hair == 'glasses' or hair == 'bun':
        ctx.set_line_width(4)
        for gx in (-20, 20):
            circle(ctx, gx + look[0], -4 + look[1], 15); ctx.stroke()
        ctx.move_to(-5 + look[0], -6 + look[1]); ctx.line_to(5 + look[0], -6 + look[1]); ctx.stroke()
        ctx.set_line_width(lw)
    # eyes
    ex0, ey0 = look
    for gx in (-20, 20):
        if blink > 0.5:
            ctx.move_to(gx - 8 + ex0, -4 + ey0); ctx.line_to(gx + 8 + ex0, -4 + ey0)
            ctx.set_line_width(5); ctx.stroke()
        else:
            circle(ctx, gx + ex0, -4 + ey0, 7); col(ctx, ink); ctx.fill()
    # mouth
    ctx.set_line_width(6)
    mx, my = ex0 * 0.6, 22 + ey0 * 0.4
    if mouth == 'smile':
        ctx.new_sub_path(); ctx.arc(mx, my - 8, 16, 0.25, math.pi - 0.25); ctx.stroke()
    elif mouth == 'grin':
        ctx.new_sub_path(); ctx.arc(mx, my - 8, 20, 0.1, math.pi - 0.1); ctx.close_path()
        col(ctx, ink); ctx.fill()
    elif mouth == 'o':
        ellipse(ctx, mx, my, 9, 12); ctx.fill()
    elif mouth == 'hmm':
        ctx.move_to(mx - 14, my + 2); ctx.curve_to(mx - 4, my - 4, mx + 4, my + 6, mx + 14, my - 2); ctx.stroke()
    else:
        ctx.move_to(mx - 12, my); ctx.line_to(mx + 12, my); ctx.stroke()
    if extra:
        extra(ctx)
    ctx.restore()
    ctx.restore()
    return hands


# ------------------------------------------------------------ BEAT 1A: modern chat
def chat_ui(ctx, t, typed, caret_on, bot_dots=True):
    vgrad(ctx, 0, 0, H, [(0, hx('#0E2B32')), (1, hx('#1C4A50'))])
    rng = random.Random(4)
    for i in range(26):
        x = rng.uniform(0, W); y = (rng.uniform(0, H) - t * rng.uniform(10, 30)) % H
        circle(ctx, x, y, rng.uniform(2, 5)); col(ctx, GOLD_HI, rng.uniform(0.1, 0.35)); ctx.fill()
    # card
    ctx.save(); ctx.translate(0, 14); rrect(ctx, 80, 360, 920, 1150, 48); col(ctx, (0, 0, 0), 0.25); ctx.fill(); ctx.restore()
    rrect(ctx, 80, 360, 920, 1150, 48); col(ctx, PAPER); ctx.fill()
    # header
    ctx.save(); rrect(ctx, 80, 360, 920, 1150, 48); ctx.clip()
    ctx.rectangle(80, 360, 920, 130); col(ctx, hx('#EFE5D1')); ctx.fill(); ctx.restore()
    circle(ctx, 160, 425, 34); col(ctx, TEAL); ctx.fill()
    ctx.save(); ctx.translate(160, 425)
    for k in range(4):
        ctx.rotate(math.pi / 2); poly(ctx, [(0, -20), (5, 0), (0, 5), (-5, 0)]); col(ctx, CREAM); ctx.fill()
    ctx.restore()
    text(ctx, "Chat", 215, 418, SANS, 44, INK, bold=True)
    circle(ctx, 222, 446, 7); col(ctx, hx('#3FAE6A')); ctx.fill()
    text(ctx, "online", 236, 455, SANS, 28, INK, 0.55)
    # bot "typing" bubble
    if bot_dots:
        rrect(ctx, 130, 560, 190, 90, 45); col(ctx, hx('#E8DFCC')); ctx.fill()
        for i in range(3):
            b = max(0.0, math.sin(t * 7 - i * 0.9))
            circle(ctx, 180 + i * 45, 605 - 10 * b, 11); col(ctx, INK, 0.35 + 0.4 * b); ctx.fill()
    # input bar
    rrect(ctx, 120, 1380, 840, 100, 50); col(ctx, (1, 1, 1)); ctx.fill_preserve()
    col(ctx, hx('#D8D0BE')); ctx.set_line_width(3); ctx.stroke()
    circle(ctx, 905, 1430, 36); col(ctx, TEAL if typed else hx('#B9C9C6')); ctx.fill()
    poly(ctx, [(890, 1412), (925, 1430), (890, 1448), (897, 1430)]); col(ctx, (1, 1, 1)); ctx.fill()
    if not typed:
        text(ctx, "Message", 165, 1447, SANS, 46, INK, 0.3)
    e = text(ctx, typed, 165, 1447, SANS, 46, INK)
    cx = 165 + text_w(ctx, typed, SANS, 46) + 4
    if caret_on:
        ctx.rectangle(cx, 1402, 5, 58); col(ctx, FOREST); ctx.fill()
    return (cx + 2.5, 1431)


def beat1_chat(ctx, t):
    n = int(clamp((t - TL.HELLO_START) / TL.HELLO_STEP + 1, 0, len(TL.HELLO)))
    typed = TL.HELLO[:n] if t >= TL.HELLO_START else ""
    done = n >= len(TL.HELLO)
    caret_on = (not done) or ((t - TL.HELLO_START) % 1.0 < 0.55) or t >= TL.ZOOM_START - 0.1
    if t < TL.ZOOM_START:
        chat_ui(ctx, t, typed, caret_on)
        return
    # zoom into the caret
    k = clamp((t - TL.ZOOM_START) / (TL.ZOOM_END - TL.ZOOM_START))
    z = math.exp(math.log(260) * k ** 2.6)
    P = (165 + text_w(ctx, typed, SANS, 46) + 6.5, 1431)
    c = ss(0.0, 0.5, k)
    ctx.save()
    ctx.translate(lerp(P[0], 540, c), lerp(P[1], 960, c))
    ctx.scale(z, z)
    ctx.translate(-P[0], -P[1])
    chat_ui(ctx, t, typed, True)
    ctx.restore()
    # motion streaks
    if k > 0.2:
        rng = random.Random(9)
        for i in range(40):
            a = rng.uniform(0, 2 * math.pi); r0 = rng.uniform(200, 700) * (1 + k)
            ctx.move_to(540 + r0 * math.cos(a), 960 + r0 * math.sin(a))
            ctx.line_to(540 + (r0 + 220 * k) * math.cos(a), 960 + (r0 + 220 * k) * math.sin(a))
        col(ctx, CREAM, 0.25 * k); ctx.set_line_width(3); ctx.stroke()


# ------------------------------------------------------------ BEAT 1B: 1950
def sepia_bg(ctx, t):
    vgrad(ctx, 0, 0, H, [(0, SEPIA_HI), (1, SEPIA)])


def film_fx(ctx, t, amt=1.0):
    k = int(t * 24)
    rng = random.Random(k)
    for i in range(rng.randint(0, 3)):
        x = rng.uniform(40, W - 40)
        ctx.move_to(x, 0); ctx.line_to(x + rng.uniform(-20, 20), H)
        col(ctx, SEPIA_INK, rng.uniform(0.08, 0.2) * amt); ctx.set_line_width(rng.uniform(1, 3)); ctx.stroke()
    for i in range(rng.randint(2, 6)):
        circle(ctx, rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 5))
        col(ctx, SEPIA_INK, 0.25 * amt); ctx.fill()
    flick = 0.04 * math.sin(t * 47) + 0.03 * math.sin(t * 13)
    col(ctx, (1, 0.95, 0.8) if flick > 0 else (0.2, 0.1, 0.05), abs(flick) * amt); ctx.paint()


def computer_box(ctx, x, y, s, t, disguise=0.0, screen_txt=None, lw=9):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    rrect(ctx, -70, -60, 140, 110, 14); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(lw); ctx.stroke()
    rrect(ctx, -52, -44, 104, 66, 8); col(ctx, hx('#2F5F5A')); ctx.fill()
    if screen_txt:
        text(ctx, screen_txt, 0, -2, MONO, 26, hx('#BFF2D8'), align='c', bold=True)
    elif (t % 1.0) < 0.55:
        ctx.rectangle(-30, -20, 8, 26); col(ctx, hx('#BFF2D8')); ctx.fill()
    ctx.rectangle(-20, 50, 40, 22); col(ctx, INK); ctx.fill()
    ctx.rectangle(-50, 70, 100, 10); ctx.fill()
    if disguise > 0:
        dy = -120 * (1 - disguise)
        ctx.save(); ctx.translate(0, dy)
        ctx.set_line_width(6); col(ctx, INK)
        for gx in (-24, 24):
            circle(ctx, gx, -18, 17); ctx.stroke()
        ctx.move_to(-7, -20); ctx.line_to(7, -20); ctx.stroke()
        ctx.move_to(-41, -20); ctx.line_to(-66, -30); ctx.move_to(41, -20); ctx.line_to(66, -30); ctx.stroke()
        # mustache
        ctx.move_to(0, 10)
        ctx.curve_to(-14, 0, -34, 4, -42, 18); ctx.curve_to(-26, 14, -12, 18, 0, 14)
        ctx.curve_to(12, 18, 26, 14, 42, 18); ctx.curve_to(34, 4, 14, 0, 0, 10)
        ctx.close_path(); col(ctx, INK); ctx.fill()
        ctx.restore()
    ctx.restore()


def cloud(ctx, cx, cy, w, h):
    pts = 11
    ctx.new_path()
    for i in range(pts):
        a = 2 * math.pi * i / pts
        r = 0.32 * min(w, h) * (1 + 0.15 * math.sin(i * 2.7))
        circle(ctx, cx + 0.42 * w * math.cos(a), cy + 0.38 * h * math.sin(a), r)
    ellipse(ctx, cx, cy, 0.45 * w, 0.4 * h)


def beat1_1950(ctx, t):
    sepia_bg(ctx, t)
    push = 1 + 0.06 * ss(TL.IRIS_START, 7.0, t)
    ctx.save(); ctx.translate(540, 1150); ctx.scale(push, push); ctx.translate(-540, -1150)
    # window light
    ctx.save()
    poly(ctx, [(640, 620), (980, 620), (1080, 1380), (560, 1380)]); col(ctx, (1, 0.96, 0.82), 0.25); ctx.fill()
    ctx.restore()
    # floor + desk
    ctx.rectangle(0, 1560, W, 400); col(ctx, hx('#C9A877')); ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.rectangle(170, 1330, 760, 40); col(ctx, hx('#8A5A34')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(8); ctx.stroke()
    for lx in (210, 890):
        ctx.rectangle(lx - 14, 1370, 28, 200); col(ctx, hx('#7A4C2A')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.stroke()
    # typewriter
    ctx.save(); ctx.translate(690, 1330)
    poly(ctx, [(-130, 0), (130, 0), (105, -95), (-105, -95)]); col(ctx, hx('#3F3A34')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(7); ctx.stroke()
    ctx.rectangle(-80, -175, 160, 85); col(ctx, hx('#FBF4E6')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.stroke()
    for i in range(3):
        ctx.move_to(-60, -150 + i * 20); ctx.line_to(30 + 15 * (i % 2), -150 + i * 20)
    ctx.set_line_width(3); ctx.stroke()
    ctx.rectangle(-150, -110, 300, 20); col(ctx, hx('#2B2723')); ctx.fill()
    for i in range(9):
        circle(ctx, -96 + i * 24, -40, 8); col(ctx, hx('#EDE3CC')); ctx.fill()
    ctx.restore()
    # chair
    ctx.set_line_width(9); col(ctx, hx('#7A4C2A'))
    ctx.move_to(300, 1310); ctx.line_to(300, 1560); ctx.move_to(300, 1400); ctx.line_to(440, 1400); ctx.line_to(440, 1560); ctx.stroke()
    # mathematician (thinking: hand on chin)
    blink = 1.0 if (t % 3.1) < 0.12 else 0.0
    look = (6, -6) if t > TL.THOUGHT_POP - 0.3 else (4, 0)
    stick(ctx, 360, 1390, 1.05, pose=dict(lean=0.05, la1=-2.4, la2=2.6, ra1=-1.1, ra2=-1.3, ll1=1.6, ll2=0.05, rl1=1.5, rl2=-0.05,
                                           tilt=0.12 + 0.03 * math.sin(t * 1.5)),
          t=t, accent=hx('#8A5A34'), hair='curl', look=look, mouth='hmm', blink=blink, ink=SEPIA_INK, head_fill=hx('#F4E7CB'))
    # thought bubble
    pb = pop(t, TL.THOUGHT_POP, 0.45)
    if t > TL.THOUGHT_POP - 0.4:
        for i, (bx, by, br) in enumerate(((470, 1040, 16), (520, 975, 24), (585, 905, 32))):
            s_ = pop(t, TL.THOUGHT_POP - 0.35 + i * 0.1, 0.25)
            circle(ctx, bx, by, br * s_); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(6); ctx.stroke()
    if pb > 0:
        ctx.save(); ctx.translate(690, 720); ctx.scale(pb, pb); ctx.translate(-690, -720)
        cloud(ctx, 690, 720, 560, 380); col(ctx, SEPIA_INK); ctx.set_line_width(14); ctx.stroke_preserve()
        col(ctx, PAPER); ctx.fill()
        # human head vs computer
        stick_head = lambda: None
        ctx.save(); ctx.translate(560, 730)
        circle(ctx, 0, 0, 62); col(ctx, hx('#F4E7CB')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(9); ctx.stroke()
        ctx.set_line_width(4)
        for gx in (-22, 22):
            circle(ctx, gx, -6, 17); ctx.stroke()
        for gx in (-22, 22):
            circle(ctx, gx, -6, 6); ctx.fill()
        ctx.move_to(-8, -8); ctx.line_to(8, -8); ctx.stroke()
        ctx.set_line_width(5)
        ctx.move_to(0, 18); ctx.curve_to(-14, 10, -32, 14, -38, 26); ctx.curve_to(-22, 22, -10, 24, 0, 22)
        ctx.curve_to(10, 24, 22, 22, 38, 26); ctx.curve_to(32, 14, 14, 10, 0, 18); ctx.fill()
        ctx.restore()
        dg = ss(TL.DISGUISE, TL.DISGUISE + 0.35, t)
        bounce = 1 + 0.12 * math.sin(clamp((t - TL.DISGUISE - 0.35) / 0.4) * math.pi) * (1 if t > TL.DISGUISE + 0.35 else 0)
        computer_box(ctx, 820, 738, 0.95 * bounce, t, disguise=dg, lw=9)
        qa = pop(t, TL.THOUGHT_POP + 0.4, 0.3)
        if qa > 0:
            ctx.save(); ctx.translate(690, 735); ctx.scale(qa, qa); ctx.rotate(0.12 * math.sin(t * 4))
            text(ctx, "?", 0, 40, TITLE, 120, TERRA, align='c'); ctx.restore()
        ctx.restore()
    ctx.restore()
    # 1950 stamp
    sp = clamp((t - TL.STAMP_1950) / 0.22)
    if sp > 0:
        sc = lerp(1.7, 1.0, 1 - (1 - sp) ** 3)
        ctx.save(); ctx.translate(540, 340); ctx.scale(sc, sc); ctx.rotate(-0.04)
        rrect(ctx, -250, -120, 500, 170, 18); col(ctx, SEPIA_INK, 0.85 * sp); ctx.set_line_width(10); ctx.stroke()
        text(ctx, "1950", 0, 20, TITLE, 150, SEPIA_INK, 0.92 * sp, align='c')
        ctx.restore()
    grain(ctx, t, 0.12)
    film_fx(ctx, t)
    vignette(ctx, (0.25, 0.12, 0.04), 0.55, 500, 1200)


def iris(ctx, t, draw_fn):
    """old-film iris opening into a scene"""
    k = ss(TL.IRIS_START, TL.IRIS_END, t)
    col(ctx, hx('#12241E')); ctx.paint()
    if k <= 0:
        return
    ctx.save(); circle(ctx, 540, 960, 1150 * k ** 1.3 + 1); ctx.clip()
    draw_fn(ctx, t)
    ctx.restore()
    if k < 1:
        circle(ctx, 540, 960, 1150 * k ** 1.3 + 1); col(ctx, GOLD_HI, 0.6 * (1 - k)); ctx.set_line_width(14); ctx.stroke()


# ------------------------------------------------------------ BEAT 2A: Turing chalkboard
def chalkboard(ctx, t, y0=0):
    ctx.save(); ctx.translate(0, y0)
    sepia_bg(ctx, t)
    ctx.rectangle(60, 420, 960, 900); col(ctx, hx('#6B4424')); ctx.fill()
    ctx.rectangle(90, 450, 900, 840); col(ctx, hx('#23392F')); ctx.fill()
    rng = random.Random(2)
    for i in range(160):
        circle(ctx, rng.uniform(100, 980), rng.uniform(460, 1280), rng.uniform(1, 4)); col(ctx, (1, 1, 1), rng.uniform(0.02, 0.06)); ctx.fill()
    for i in range(6):
        ctx.move_to(rng.uniform(100, 600), rng.uniform(470, 1270)); ctx.rel_line_to(rng.uniform(150, 380), rng.uniform(-30, 30))
        col(ctx, (1, 1, 1), 0.04); ctx.set_line_width(rng.uniform(20, 50)); ctx.stroke()
    ctx.rectangle(60, 1300, 960, 34); col(ctx, hx('#5A381C')); ctx.fill()
    for i, cc in enumerate((hx('#F3EFE2'), hx('#F3D27E'))):
        rrect(ctx, 760 + i * 70, 1288, 50, 14, 6); col(ctx, cc); ctx.fill()
    chalk = hx('#F1EEE3')
    a, b = TL.CHALK_NAME
    k = clamp((t - a) / (b - a))
    font(ctx, HAND, 150)
    e = ctx.text_extents("Alan Turing")
    x = 540 - e.width / 2 - e.x_bearing
    ctx.save(); ctx.rectangle(0, 0, x + e.x_bearing + (e.width + 20) * k, H); ctx.clip()
    for dx, dy, al in ((0, 0, 0.95), (2, 1, 0.35)):
        ctx.move_to(x + dx, 760 + dy); col(ctx, chalk, al); ctx.show_text("Alan Turing")
    ctx.restore()
    a, b = TL.CHALK_LINE
    k2 = clamp((t - a) / (b - a))
    if k2 > 0:
        ctx.move_to(220, 805); ctx.curve_to(400, 790, 700, 800, 220 + 640 * k2, 795 + 6 * k2)
        col(ctx, hx('#F3D27E'), 0.9); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    sa = ss(TL.CARD_SUB, TL.CARD_SUB + 0.35, t)
    text(ctx, "mathematician  ·  1950", 540, 900, HAND, 70, chalk, 0.85 * sa, align='c')
    qa = ss(TL.CARD_SUB + 0.3, TL.CARD_SUB + 0.65, t)
    text(ctx, "“Can machines think?”", 540, 1110, HAND, 84, hx('#F3D27E'), 0.95 * qa, align='c')
    text(ctx, "Turing", 540, 300, TITLE, 0, INK)
    grain(ctx, t, 0.1)
    vignette(ctx, (0.25, 0.12, 0.04), 0.45, 520, 1200)
    ctx.restore()


# ------------------------------------------------------------ BEAT 2B: imitation game
BOOTH = {'A': (70, 335, 430, 560), 'B': (580, 335, 430, 560)}


def curtain(ctx, x, y, w, h, openk, color=TERRA):
    half = w / 2
    for side in (-1, 1):
        cw = half * (1 - 0.8 * openk)
        x0 = x if side < 0 else x + w - cw
        ctx.save()
        ctx.rectangle(x0, y, cw, h); col(ctx, color); ctx.fill()
        nf = 5
        for i in range(nf):
            fx = x0 + cw * (i + 0.5) / nf
            g = cairo.LinearGradient(fx - cw / nf / 2, 0, fx + cw / nf / 2, 0)
            g.add_color_stop_rgba(0, 0, 0, 0, 0.0); g.add_color_stop_rgba(0.5, 0, 0, 0, 0.22); g.add_color_stop_rgba(1, 0, 0, 0, 0.0)
            ctx.set_source(g); ctx.rectangle(fx - cw / nf / 2, y, cw / nf, h); ctx.fill()
        ctx.rectangle(x0, y, cw, h); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
        # tie-back when open
        if openk > 0.6:
            ty = y + h * 0.55
            rrect(ctx, x0 - 4, ty, cw + 8, 18, 8); col(ctx, GOLD); ctx.fill()
        ctx.restore()


def booth(ctx, key, t, openk, inside_fn):
    x, y, w, h = BOOTH[key]
    rrect(ctx, x - 14, y - 70, w + 28, h + 90, 24); col(ctx, hx('#8A5A34')); ctx.fill_preserve()
    col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
    ctx.rectangle(x, y, w, h); col(ctx, hx('#F3E2BE')); ctx.fill()
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip(); inside_fn(ctx, x + w / 2, y + h, t); ctx.restore()
    curtain(ctx, x, y, w, h, openk)
    # valance + letter
    ctx.rectangle(x - 6, y - 8, w + 12, 40); col(ctx, hx('#9E2C2C')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
    circle(ctx, x + w / 2, y - 36, 50); col(ctx, GOLD); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
    text(ctx, key, x + w / 2, y - 8, TITLE, 76, INK, align='c')


def inside_computer(ctx, cx, by, t):
    # 1950s computer cabinet with tape reels and lights
    x0 = cx - 160
    rrect(ctx, x0, by - 470, 320, 470, 16); col(ctx, hx('#B9C4BE')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
    for i, rx in enumerate((cx - 75, cx + 75)):
        circle(ctx, rx, by - 380, 52); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.stroke()
        ctx.save(); ctx.translate(rx, by - 380); ctx.rotate(t * (4 + i))
        for k in range(3):
            ctx.rotate(2 * math.pi / 3); circle(ctx, 0, -26, 10); col(ctx, INK); ctx.fill()
        ctx.restore()
    rng = random.Random(int(t * 8))
    for r in range(3):
        for c in range(6):
            on = rng.random() < 0.5
            circle(ctx, x0 + 50 + c * 44, by - 270 + r * 40, 11)
            col(ctx, [TERRA, GOLD, TEAL][(r + c) % 3] if on else hx('#6E7A74')); ctx.fill_preserve()
            col(ctx, INK); ctx.set_line_width(3); ctx.stroke()
    rrect(ctx, cx - 110, by - 140, 220, 90, 10); col(ctx, hx('#2F5F5A')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    text(ctx, "PIZZA :)", cx, by - 82, MONO, 38, hx('#BFF2D8'), align='c', bold=True)


def inside_human(ctx, cx, by, t, rev):
    wave = math.sin((t - TL.REVEAL_B) * 9) if rev else 0
    stick(ctx, cx - 10, by - 140, 1.15,
          pose=dict(lean=0.0, la1=0.5, la2=0.6, ra1=-2.6 if rev else -0.4, ra2=math.pi - 0.3 + 0.4 * wave if rev else -0.3,
                    ll1=1.4, ll2=0.1, rl1=1.5, rl2=0.0, tilt=-0.08),
          t=t, accent=GOLD, hair='bun', look=(-3, 0), mouth='grin' if rev else 'smile', head_fill=PAPER)
    # small table + typewriter
    ctx.rectangle(cx + 40, by - 150, 150, 18); col(ctx, hx('#8A5A34')); ctx.fill()
    poly(ctx, [(cx + 60, by - 150), (cx + 170, by - 150), (cx + 160, by - 200), (cx + 70, by - 200)]); col(ctx, hx('#3F3A34')); ctx.fill()


def bubble(ctx, x, y, w, h, fill, txt, txt_c, align='l', tail='l', scale=1.0, label=None, label_c=GOLD):
    ctx.save()
    ax = x if align == 'l' else x + w
    scale = max(scale, 0.02); ctx.translate(ax, y + h / 2); ctx.scale(scale, scale); ctx.translate(-ax, -(y + h / 2))
    rrect(ctx, x, y, w, h, 34); col(ctx, fill); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(4); ctx.stroke()
    text(ctx, txt, x + 34 if align == 'l' else x + w - 34, y + h / 2 + 15, SANS, 42, txt_c, align='l' if align == 'l' else 'r')
    if label:
        circle(ctx, x - 44, y + h / 2, 32); col(ctx, label_c); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
        text(ctx, label, x - 44, y + h / 2 + 15, TITLE, 42, INK, align='c')
    ctx.restore()


def beat2_game(ctx, t):
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#EBD7B2'))])
    p0, p1 = TL.PONDER
    push = 1 + 0.035 * ss(p0, TL.GUESS[1], t) - 0.035 * ss(TL.REVEAL_A, TL.REVEAL_A + 0.6, t)
    ctx.save(); ctx.translate(540, 760); ctx.scale(push, push); ctx.translate(-540, -760)
    oa = ss(TL.REVEAL_A, TL.REVEAL_A + 0.5, t)
    ob = ss(TL.REVEAL_B, TL.REVEAL_B + 0.5, t)
    # wires
    for key, bx in (('A', 285), ('B', 795)):
        ctx.move_to(bx, 915); ctx.curve_to(bx, 945, 540, 930, 540, 965)
        col(ctx, INK, 0.7); ctx.set_line_width(6); ctx.set_dash([14, 10], -t * 40); ctx.stroke(); ctx.set_dash([])
    def pulse(t0, frm, to):
        k = clamp((t - t0) / 0.45)
        if 0 < k < 1:
            x0_, y0_ = frm; x1_, y1_ = to
            circle(ctx, lerp(x0_, x1_, k), lerp(y0_, y1_, k), 14); col(ctx, GOLD_HI); ctx.fill()
    pulse(TL.Q_SEND, (540, 965), (285, 915)); pulse(TL.Q_SEND, (540, 965), (795, 915))
    pulse(TL.REPLY_A[1] - 0.45, (285, 915), (540, 965)); pulse(TL.REPLY_B[1] - 0.45, (795, 915), (540, 965))
    booth(ctx, 'A', t, oa, inside_computer)
    booth(ctx, 'B', t, ob, lambda c, x, y, tt: inside_human(c, x, y, tt, t > TL.REVEAL_B))
    # question marks over curtains
    for key, bx, ph in (('A', 285, 0.0), ('B', 795, 1.6)):
        qa = ss(p0, p0 + 0.3, t) * (1 - ss(TL.REVEAL_A - 0.15 if key == 'A' else TL.REVEAL_B - 0.15, (TL.REVEAL_A if key == 'A' else TL.REVEAL_B), t))
        if qa > 0.01:
            bob = 14 * math.sin(t * 5 + ph)
            ctx.save(); ctx.translate(bx, 615 + bob); ctx.scale(qa, qa); ctx.rotate(0.1 * math.sin(t * 3 + ph))
            circle(ctx, 0, 0, 78); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
            text(ctx, "?", 0, 44, TITLE, 130, TERRA, align='c')
            ctx.restore()
    # reveal labels
    for key, t0, lab, c in (('A', TL.REVEAL_A + 0.45, "COMPUTER", TEAL), ('B', TL.REVEAL_B + 0.45, "HUMAN", TERRA)):
        s_ = pop(t, t0, 0.35)
        if s_ > 0:
            x, y, w, h = BOOTH[key]
            ctx.save(); ctx.translate(x + w / 2, y + 72); ctx.scale(s_, s_)
            rrect(ctx, -150, -42, 300, 84, 42); col(ctx, c); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
            text(ctx, lab, 0, 16, SANS, 44, (1, 1, 1), align='c', bold=True)
            ctx.restore()
    # guess banner
    g0, g1 = TL.GUESS
    ga = pop(t, g0, 0.35) * (1 - ss(TL.REVEAL_A - 0.2, TL.REVEAL_A + 0.1, t))
    if ga > 0.01:
        ctx.save(); ctx.translate(540, 165); ctx.scale(ga, ga)
        rrect(ctx, -290, -56, 580, 112, 56); col(ctx, GOLD); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
        text(ctx, "Human or computer?", 0, 18, SANS, 50, INK, align='c', bold=True)
        # countdown ring
        k = clamp((t - g0) / (g1 - g0))
        ctx.new_sub_path(); ctx.arc(240, 0, 30, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - k))
        col(ctx, TERRA); ctx.set_line_width(10); ctx.stroke()
        ctx.restore()
    # screen / transcript panel
    rrect(ctx, 90, 965, 900, 470, 34); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
    rrect(ctx, 380, 945, 320, 46, 23); col(ctx, INK); ctx.fill()
    text(ctx, "YOUR SCREEN", 540, 978, SANS, 26, CREAM, align='c', bold=True)
    q0, q1 = TL.Q_TYPE
    n = int(clamp((t - q0) / (q1 - q0)) * len(TL.QUESTION) + 0.999) if t > q0 else 0
    qtxt = TL.QUESTION[:n]
    if t > q0:
        tw = text_w(ctx, TL.QUESTION, SANS, 42) + 68
        sent = t >= TL.Q_SEND
        bubble(ctx, 950 - tw, 1020, tw, 92, TEAL if sent else hx('#DCEBE8'), qtxt, (1, 1, 1) if sent else INK,
               align='r', scale=1 + 0.08 * math.sin(clamp((t - TL.Q_SEND) / 0.25) * math.pi))
        if not sent and (t % 0.8) < 0.45:
            cx = 950 - 34 + 2
            ctx.rectangle(cx, 1040, 4, 52); col(ctx, INK); ctx.fill()
    for i, (txt, t0) in enumerate((TL.REPLY_A, TL.REPLY_B)):
        y = 1150 + i * 125
        if t0 - 0.45 < t < t0:
            rrect(ctx, 170, y, 150, 92, 46); col(ctx, hx('#E8DFCC')); ctx.fill()
            for d in range(3):
                b = max(0.0, math.sin(t * 9 - d))
                circle(ctx, 210 + d * 35, y + 46 - 8 * b, 9); col(ctx, INK, 0.5); ctx.fill()
        elif t >= t0:
            w = text_w(ctx, txt, SANS, 42) + 68
            bubble(ctx, 170, y, w, 92, hx('#F1E3C2'), txt, INK, scale=max(0.02, pop(t, t0, 0.3)), label='AB'[i])
    ctx.restore()
    # you (stick figure) behind the desk, then desk front + keyboard
    typing = (q0 - 0.1 < t < q1 + 0.1)
    tp = math.sin(t * 28)
    pose = dict(lean=0.12, la1=1.05, la2=1.45 + (0.18 * tp if typing else 0), ra1=1.25, ra2=1.65 - (0.18 * tp if typing else 0),
                ll1=0.3, ll2=0.0, rl1=0.5, rl2=0.0, tilt=0.0)
    mouth = 'smile'; look = (8, -12)
    if p0 < t < TL.REVEAL_A:      # scratching head, puzzled
        sc = math.sin(t * 16)
        pose.update(ra1=2.45, ra2=2.95 + 0.25 * sc, tilt=-0.12)
        mouth = 'hmm'
        look = (-12, -12) if (t % 1.6) < 0.8 else (14, -12)
    if TL.GUESS[0] < t < TL.REVEAL_A:
        pose.update(lean=0.24)
    if TL.REVEAL_A <= t < TL.REVEAL_B + 0.5:
        mouth = 'o'; look = (-10, -14)
        pose.update(la1=1.0, la2=1.4, ra1=1.2, ra2=1.6)
    elif t >= TL.REVEAL_B + 0.5:
        mouth = 'grin'; look = (10, -14)
        w_ = math.sin(t * 10) * 0.2
        pose.update(la1=-2.0, la2=-2.5 - w_, ra1=2.0, ra2=2.5 + w_, lean=0.0)
    blink = 1.0 if (t % 2.7) < 0.1 else 0.0
    stick(ctx, 320, 1760, 1.05, pose=pose, t=t, accent=TEAL, look=look, mouth=mouth, blink=blink)
    ctx.rectangle(0, 1700, W, 260); col(ctx, hx('#B98A5A')); ctx.fill()
    ctx.rectangle(0, 1700, W, 26); col(ctx, hx('#CFA06C')); ctx.fill()
    ctx.move_to(0, 1700); ctx.line_to(W, 1700); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
    rrect(ctx, 450, 1652, 360, 46, 12); col(ctx, hx('#F3E2BE')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    for r in range(2):
        for c in range(8):
            rrect(ctx, 472 + c * 41, 1660 + r * 19, 32, 13, 4); col(ctx, INK, 0.55); ctx.fill()
    # caption
    text(ctx, "A simplified version of Turing’s idea", 540, 1860, SANS, 32, INK, 0.65, align='c')
    grain(ctx, t, 0.06)
    vignette(ctx, (0.2, 0.1, 0.04), 0.3, 650, 1250)


# ------------------------------------------------------------ master
def frame(f):
    t = f / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    if t < TL.ZOOM_END + 0.15:
        beat1_chat(ctx, t)
        if t > TL.ZOOM_END - 0.15:
            col(ctx, hx('#12241E'), ss(TL.ZOOM_END - 0.15, TL.ZOOM_END, t)); ctx.paint()
    elif t < TL.CARD_IN:
        iris(ctx, t, beat1_1950)
    elif t < TL.CARD_OUT[0]:
        k = ss(TL.CARD_IN, TL.CARD_IN + 0.3, t)
        beat1_1950(ctx, t)
        ctx.save(); ctx.translate(W * (1 - k), 0); chalkboard(ctx, t); ctx.restore()
        if k < 1:
            ctx.rectangle(W * (1 - k) - 18, 0, 18, H); col(ctx, (0, 0, 0), 0.25); ctx.fill()
    else:
        a, b = TL.CARD_OUT
        k = ss(a, b, t)
        if k < 1:
            chalkboard(ctx, t, -H * k)
        ctx.save(); ctx.translate(0, H * (1 - k)); beat2_game(ctx, t); ctx.restore()
    # global fade-in
    if t < 0.2:
        col(ctx, (0, 0, 0), 1 - t / 0.2); ctx.paint()
    if t > TL.PREVIEW_END - 0.35 and TL.PREVIEW_END < TL.FULL_END:
        col(ctx, (0, 0, 0), ss(TL.PREVIEW_END - 0.35, TL.PREVIEW_END, t)); ctx.paint()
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
            frame(int(round(float(a) * FPS))).write_to_png(f'still_{a}.png')
    else:
        render(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])


def text_outline(ctx, s, x, y, fam, size, c=(1, 1, 1), a=1.0, align='c', bold=True, stroke=(0.05, 0.03, 0.02), sw=None):
    """Caption-style text: white fill, thick dark outline and a soft drop shadow, no box."""
    if a <= 0: return
    font(ctx, fam, size, bold)
    e = ctx.text_extents(s)
    if align == 'c': x = x - e.width / 2 - e.x_bearing
    elif align == 'r': x = x - e.width - e.x_bearing
    sw = sw or size * 0.2
    import cairo as _c
    ctx.save(); ctx.set_line_join(_c.LINE_JOIN_ROUND)
    for dx, dy, w, al in ((3, 5, sw * 1.6, 0.25), (0, 0, sw, 0.95)):     # shadow, then outline
        ctx.new_path(); ctx.move_to(x + dx, y + dy); ctx.text_path(s)
        col(ctx, stroke, al * a); ctx.set_line_width(w); ctx.stroke()
    ctx.new_path(); ctx.move_to(x, y); ctx.text_path(s); col(ctx, c, a); ctx.fill()
    ctx.restore()
    return e
