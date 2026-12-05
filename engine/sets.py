"""Reusable code-drawn sets for Curious Ama. office(ctx, t, typed, envelope_k, blinks): a 1992 office at night with
bookshelf, snowy window, Christmas lights, calendar, desk lamp, steaming mug and Neil typing at a beige PC."""
import math, random
import cairo
from gfx import *
from pilot import text, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI, TERRA, TEAL, SANS, TITLE
from series import warm_bg
from eps.sms import crt_pc, envelope
import people
W, H = 1080, 1920

# ---------------------------------------------------------------- the 1992 office set (all code)
BROWN, BROWN_D = hx('#8A5A36'), hx('#6E4528')
def christmas_lights(ctx, t, x0, x1, y, sag):
    ctx.move_to(x0, y)
    ctx.curve_to(x0 + (x1 - x0) * 0.33, y + sag, x0 + (x1 - x0) * 0.66, y + sag, x1, y)
    col(ctx, hx('#1B2A22')); ctx.set_line_width(4); ctx.stroke()
    cols = [TERRA, GOLD_HI, hx('#5FBF7A'), hx('#5AA8E0')]
    for i in range(14):
        u = (i + 0.5) / 14; bx = lerp(x0, x1, u); by = y + sag * 4 * u * (1 - u) * 0.75 + 10
        on = (int(t * 1.6) + i) % 3 != 0
        c = cols[i % 4]
        if on: radial_glow(ctx, bx, by + 8, 34, c, 0.35)
        ctx.save(); ctx.translate(bx, by); ctx.rotate(0.25 * math.sin(i))
        rrect(ctx, -8, 0, 16, 24, 8); col(ctx, c, 1.0 if on else 0.45); ctx.fill(); ctx.restore()

def window(ctx, t):
    x, y, w, h = 590, 300, 410, 560
    rrect(ctx, x - 22, y - 22, w + 44, h + 44, 10); col(ctx, BROWN); ctx.fill()
    ctx.save(); rrect(ctx, x, y, w, h, 4); ctx.clip()
    vgrad(ctx, y, y, y + h, [(0, hx('#0E1C33')), (1, hx('#25406A'))])
    circle(ctx, x + 320, y + 90, 34); col(ctx, hx('#F6EFD8')); ctx.fill()                      # moon
    circle(ctx, x + 334, y + 80, 30); col(ctx, hx('#16294A')); ctx.fill()
    for bx, bw, bh in ((x - 10, 140, 230), (x + 120, 110, 300), (x + 220, 150, 200), (x + 360, 90, 260)):   # rooftops
        ctx.rectangle(bx, y + h - bh, bw, bh); col(ctx, hx('#1A2236')); ctx.fill()
        for r in range(int(bh / 50)):
            for c in range(int(bw / 40)):
                if (r * 7 + c * 3 + bx) % 5 == 0:
                    ctx.rectangle(bx + 12 + c * 40, y + h - bh + 20 + r * 50, 16, 20); col(ctx, hx('#F2C46B'), 0.85); ctx.fill()
    for lx in (x + 90, x + 300):                                                               # streetlights
        ctx.rectangle(lx - 3, y + h - 180, 6, 180); col(ctx, hx('#0D1220')); ctx.fill()
        radial_glow(ctx, lx, y + h - 186, 70, hx('#FFD58A'), 0.6); circle(ctx, lx, y + h - 186, 10); col(ctx, hx('#FFE6B0')); ctx.fill()
    ctx.rectangle(x, y + h - 30, w, 30); col(ctx, hx('#E8EEF5')); ctx.fill()                  # snow on the ground
    rng = random.Random(4)
    for i in range(70):                                                                        # falling snow
        sx = x + (rng.uniform(0, w) + 18 * math.sin(t * 0.8 + i)) % w
        sy = y + (rng.uniform(0, h) + t * rng.uniform(40, 80)) % h
        circle(ctx, sx, sy, rng.uniform(2, 4.5)); col(ctx, (1, 1, 1), 0.85); ctx.fill()
    ctx.restore()
    ctx.rectangle(x + w / 2 - 7, y, 14, h); ctx.rectangle(x, y + h / 2 - 7, w, 14); col(ctx, BROWN); ctx.fill()   # mullions
    for cx_, cy_ in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)):                       # frost in the corners
        radial_glow(ctx, cx_, cy_, 70, (1, 1, 1), 0.35)
    rrect(ctx, x - 40, y + h + 14, w + 80, 26, 6); col(ctx, BROWN_D); ctx.fill()             # sill

def bookshelf(ctx):
    x, y, w, h = 40, 250, 300, 760
    rrect(ctx, x, y, w, h, 8); col(ctx, BROWN_D); ctx.fill()
    ctx.rectangle(x + 14, y + 14, w - 28, h - 28); col(ctx, hx('#3E2716')); ctx.fill()
    pal = [FOREST, TERRA, GOLD, TEAL, hx('#5A6E8C'), hx('#7A4E7E'), CREAM]
    rng = random.Random(11)
    for s in range(4):
        sy = y + 14 + s * 184
        ctx.rectangle(x + 8, sy + 168, w - 16, 16); col(ctx, BROWN); ctx.fill()
        bx = x + 22
        while bx < x + w - 40:
            bw = rng.choice((24, 30, 38)); bh = rng.uniform(110, 150); c = rng.choice(pal)
            if s == 2 and bx > x + 170:                                                         # a leaning binder
                ctx.save(); ctx.translate(bx, sy + 168); ctx.rotate(-0.28); ctx.rectangle(0, -bh, bw + 8, bh); col(ctx, c); ctx.fill(); ctx.restore(); break
            ctx.rectangle(bx, sy + 168 - bh, bw, bh); col(ctx, c); ctx.fill()
            ctx.rectangle(bx + 5, sy + 168 - bh + 18, bw - 10, 10); col(ctx, CREAM, 0.7); ctx.fill()
            bx += bw + 4
    ctx.save(); ctx.translate(x + 230, y - 2)                                                   # plant on top
    rrect(ctx, -34, -60, 68, 60, 10); col(ctx, TERRA); ctx.fill()
    for an in (-0.9, -0.4, 0.1, 0.6, 1.0):
        ctx.save(); ctx.rotate(an); ctx.scale(1, 2.4); circle(ctx, 0, -48, 18); ctx.restore(); col(ctx, hx('#3E8E5A')); ctx.fill()
    ctx.restore()

def calendar(ctx):
    x, y = 385, 330
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.03)
    rrect(ctx, 0, 0, 160, 190, 8); col(ctx, PAPER); ctx.fill()
    rrect(ctx, 0, 0, 160, 50, 8); col(ctx, TERRA); ctx.fill()
    text(ctx, "DEC 1992", 80, 36, SANS, 26, PAPER, align='c', bold=True)
    for r in range(4):
        for c in range(5):
            ctx.rectangle(14 + c * 28, 64 + r * 28, 20, 18); col(ctx, INK, 0.18); ctx.fill()
    ctx.arc(14 + 2 * 28 + 10, 64 + 9, 17, 0, 2 * math.pi); col(ctx, TERRA); ctx.set_line_width(4); ctx.stroke()   # the 3rd, circled
    circle(ctx, 80, -6, 6); col(ctx, INK); ctx.fill()
    ctx.restore()

def lamp(ctx, t):
    ctx.save(); ctx.translate(120, 1040)
    rrect(ctx, -60, -22, 120, 22, 8); col(ctx, FOREST); ctx.fill()
    ctx.move_to(0, -20); ctx.line_to(40, -200); ctx.line_to(150, -260); col(ctx, FOREST); ctx.set_line_width(14); ctx.stroke()
    ctx.save(); ctx.translate(150, -260); ctx.rotate(0.6)
    poly(ctx, [(-50, -20), (50, -20), (80, 50), (-80, 50)]); col(ctx, FOREST); ctx.fill(); ctx.restore()
    ctx.restore()
    ctx.save(); poly(ctx, [(240, 820), (330, 760), (560, 1040), (200, 1040)]); col(ctx, hx('#FFE2A0'), 0.16 + 0.02 * math.sin(t * 9)); ctx.fill(); ctx.restore()
    radial_glow(ctx, 290, 830, 90, hx('#FFE2A0'), 0.55)

def mug(ctx, t, x, y):
    rrect(ctx, x - 30, y - 70, 60, 70, 10); col(ctx, TERRA); ctx.fill()
    ctx.arc(x + 34, y - 36, 18, -1.4, 1.4); col(ctx, TERRA); ctx.set_line_width(8); ctx.stroke()
    for k in range(2):                                                                         # steam
        ph = t * 1.4 + k * 1.7
        ctx.move_to(x - 10 + k * 18, y - 80)
        for j in range(1, 6):
            ctx.line_to(x - 10 + k * 18 + 10 * math.sin(ph + j), y - 80 - j * 16)
        col(ctx, (1, 1, 1), 0.35 * (0.6 + 0.4 * math.sin(ph))); ctx.set_line_width(5); ctx.stroke()

def office(ctx, t, typed="", envelope_k=0.0, blinks=()):
    warm_bg(ctx, t, 'wall')
    bookshelf(ctx); window(ctx, t); calendar(ctx)
    christmas_lights(ctx, t, 30, 1050, 230, 60)
    ctx.rectangle(0, 1200, W, H - 1200); col(ctx, hx('#3A2A22')); ctx.fill()                  # floor + rug
    for k in range(1, 6): ctx.move_to(0, 1200 + k * 140); ctx.line_to(W, 1200 + k * 140)
    col(ctx, (0, 0, 0), 0.18); ctx.set_line_width(4); ctx.stroke()                            # floorboards
    rrect(ctx, 60, 1040, 700, 36, 10); col(ctx, BROWN); ctx.fill()                            # desk
    for dx in (90, 700): ctx.rectangle(dx, 1076, 26, 124); col(ctx, BROWN_D); ctx.fill()
    ctx.rectangle(470, 1076, 230, 110); col(ctx, BROWN_D); ctx.fill()                         # drawers
    for k in range(2): rrect(ctx, 560, 1100 + k * 46, 50, 12, 6); col(ctx, GOLD); ctx.fill()
    lamp(ctx, t)
    crt_pc(ctx, 380, 600, 0.75, t, typed, caret=True)
    mug(ctx, t, 690, 1036)
    for i in range(3):                                                                         # floppy disks on the desk
        ctx.save(); ctx.translate(110 + i * 14, 1028 - i * 6); ctx.rotate(-0.1 + 0.08 * i)
        ctx.rectangle(0, -10, 60, 12); col(ctx, [TEAL, INK, TERRA][i]); ctx.fill(); ctx.restore()
    typing = True
    people.person(ctx, 862, 1200, 1.12, people.NEIL, t, pose='type', look=(-1.0, 0.3), mouth='flat',
                  blinks=blinks, seed=0.4, face_dir=-1)
    if envelope_k > 0:                                                                         # the message leaves through the window
        k = envelope_k; x0, y0, x1, y1 = 380, 470, 900, 420
        ex = lerp(x0, x1, ease_io(k)); ey = lerp(y0, y1, ease_io(k)) - 160 * math.sin(math.pi * k)
        ctx.move_to(x0, y0); ctx.curve_to(x0 + 150, y0 - 220, ex - 120, ey - 40, ex, ey)
        col(ctx, GOLD_HI, 0.9); ctx.set_line_width(7); ctx.set_dash([16, 12]); ctx.stroke(); ctx.set_dash([])
        envelope(ctx, ex, ey, 1.0)

