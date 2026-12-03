"""The Curious Past — "Why Does AI Sound So Sure When It's Wrong?"
Code-animated vertical episode. Timing lives in timeline2.py, narration text in script.py.
Usage:
  python3 ep2.py still 3.0 40.0 ...       # PNG stills
  python3 ep2.py render F0 F1 out.mp4     # video only (sound: sound2.py)
  python3 ep2.py srt                      # captions.srt
"""
import math, random, sys, os, json, subprocess
import cairo
from gfx import *
import timeline2 as T2
from script import LINES
import pilot as P
import episode as E
from pilot import (text, text_w, font, pop, grain, vignette, stick, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI,
                   TERRA, TEAL, BROWN, SANS, TITLE, HAND, MONO, SEPIA_INK)

W, H, FPS = T2.W, T2.H, T2.FPS
HERE = os.path.dirname(os.path.abspath(__file__))
DUR = json.load(open(os.path.join(HERE, 'vo_durations.json')))
TEXT = {k: cap for k, cap, _ in LINES}
GREEN = hx('#3FAE6A')


def scene_at(t):
    name, t0 = T2.SCENES[0]
    for n, s in T2.SCENES:
        if t >= s:
            name, t0 = n, s
    return name, t0


def wrap(ctx, s, fam, size, maxw, bold=False):
    words = s.split(); lines = []; cur = ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if text_w(ctx, trial, fam, size, bold) <= maxw:
            cur = trial
        else:
            lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines


def chip(ctx, x, y, s, size, fill, txt_c, scale=1.0, bold=True, pad=34, outline=INK, fam=SANS):
    if scale <= 0.01: return
    w = text_w(ctx, s, fam, size, bold) + 2 * pad; h = size * 1.75
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale)
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2); col(ctx, fill); ctx.fill_preserve()
    if outline: col(ctx, outline); ctx.set_line_width(5); ctx.stroke()
    else: ctx.new_path()
    text(ctx, s, 0, size * 0.36, fam, size, txt_c, align='c', bold=bold)
    ctx.restore()


# ================================================================ captions
def caption_cues():
    cues = []
    tmp = cairo.ImageSurface(cairo.FORMAT_RGB24, 10, 10); c = cairo.Context(tmp)
    for key, t0 in sorted(T2.VO.items(), key=lambda kv: kv[1]):
        if key == 's1':
            continue
        lines = wrap(c, TEXT[key], SANS, 54, 880, True)
        chunks = [lines[i:i + 2] for i in range(0, len(lines), 2)]
        total = sum(len(" ".join(ch)) for ch in chunks); d = DUR[key]; t = t0
        for ch in chunks:
            dd = d * len(" ".join(ch)) / total
            cues.append((t, t + dd + (0.25 if ch is chunks[-1] else 0.0), ch)); t += dd
    return cues


CUES = caption_cues()


def captions(ctx, t):
    for (a, b, lines) in CUES:
        if a <= t < b:
            al = ss(a, a + 0.12, t) * (1 - ss(b - 0.1, b, t))
            h = 76 * len(lines) + 34
            wmax = max(text_w(ctx, l, SANS, 54, True) for l in lines) + 70
            y0 = 1650 - h / 2
            rrect(ctx, 540 - wmax / 2, y0, wmax, h, 28); col(ctx, (0.06, 0.04, 0.03), 0.72 * al); ctx.fill()
            for i, l in enumerate(lines):
                text(ctx, l, 540, y0 + 17 + 58 + i * 76, SANS, 54, (1, 1, 1), al, align='c', bold=True)
            return


def srt():
    def ts(x):
        h_ = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
        return f"{h_:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"
    out = []
    for i, (a, b, lines) in enumerate(CUES, 1):
        out.append(f"{i}\n{ts(a)} --> {ts(b)}\n" + "\n".join(lines) + "\n")
    out.append(f"{len(CUES) + 1}\n{ts(T2.VO['s1'])} --> {ts(T2.VO['s1'] + 1.4)}\nStay curious.\n")
    open('captions.srt', 'w').write("\n".join(out))


# ================================================================ shared bits
def chat_frame(ctx, title="AI Assistant"):
    vgrad(ctx, 0, 0, H, [(0, hx('#0E2B32')), (1, hx('#1C4A50'))])
    ctx.save(); ctx.translate(0, 14); rrect(ctx, 70, 250, 940, 1250, 48); col(ctx, (0, 0, 0), 0.25); ctx.fill(); ctx.restore()
    rrect(ctx, 70, 250, 940, 1250, 48); col(ctx, PAPER); ctx.fill()
    ctx.save(); rrect(ctx, 70, 250, 940, 1250, 48); ctx.clip()
    ctx.rectangle(70, 250, 940, 130); col(ctx, hx('#EFE5D1')); ctx.fill(); ctx.restore()
    circle(ctx, 150, 315, 34); col(ctx, TEAL); ctx.fill()
    ctx.save(); ctx.translate(150, 315)
    for k in range(4):
        ctx.rotate(math.pi / 2); poly(ctx, [(0, -20), (5, 0), (0, 5), (-5, 0)]); col(ctx, CREAM); ctx.fill()
    ctx.restore()
    text(ctx, title, 205, 308, SANS, 44, INK, bold=True)
    circle(ctx, 212, 336, 7); col(ctx, GREEN); ctx.fill()
    text(ctx, "online", 226, 345, SANS, 28, INK, 0.55)


REPLY = ["Try Maple & Bean on 5th Street!", "Cozy booths, a famous honey", "latte, and it's open until 6 PM."]


def ai_reply(ctx, x, y, s=1.0, sparkle_t=None):
    w, h = 860, 250
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, 0, 0, w, h, 40); col(ctx, hx('#E8DFCC')); ctx.fill_preserve(); col(ctx, INK, 0.25); ctx.set_line_width(3); ctx.stroke()
    text(ctx, REPLY[0], 40, 72, SANS, 46, INK, bold=True)
    text(ctx, REPLY[1], 40, 140, SANS, 44, INK)
    text(ctx, REPLY[2], 40, 200, SANS, 44, INK)
    # little cup
    ctx.save(); ctx.translate(805, 205)
    rrect(ctx, -26, -18, 44, 40, 8); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(4); ctx.stroke()
    ctx.new_sub_path(); ctx.arc(22, 2, 10, -1.3, 1.3); ctx.stroke()
    ctx.restore()
    if sparkle_t is not None:
        for i, (sx, sy) in enumerate(((-20, -20), (w + 10, 30), (w - 40, h + 10))):
            ph = (sparkle_t * 1.5 + i * 0.33) % 1; r = 16 * math.sin(ph * math.pi)
            ctx.save(); ctx.translate(sx, sy)
            poly(ctx, [(0, -r), (r * .25, 0), (0, r), (-r * .25, 0)]); col(ctx, GOLD); ctx.fill()
            poly(ctx, [(-r, 0), (0, r * .25), (r, 0), (0, -r * .25)]); ctx.fill(); ctx.restore()
    ctx.restore()


def storefront(ctx, t, x=0, y=0, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    vgrad(ctx, 0, 0, H, [(0, hx('#9FC3BE')), (0.6, hx('#E9D7B4')), (1, hx('#D8C29A'))], w=W)
    # neighbouring walls
    ctx.rectangle(0, 300, 120, 1250); col(ctx, hx('#B86E4B')); ctx.fill()
    ctx.rectangle(960, 260, 120, 1290); col(ctx, hx('#7F9A86')); ctx.fill()
    # facade
    ctx.rectangle(120, 260, 840, 1290); col(ctx, hx('#A9553B')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    col(ctx, hx('#8E4430'), 0.7); ctx.set_line_width(2)
    for yy in range(280, 1540, 34):
        ctx.move_to(120, yy); ctx.line_to(960, yy)
    ctx.stroke()
    # blank, faded awning (no name)
    poly(ctx, [(150, 560), (930, 560), (980, 690), (100, 690)]); col(ctx, hx('#9D9180')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    for i in range(8):
        poly(ctx, [(150 + i * 97.5, 560), (150 + (i + .5) * 97.5, 560), (100 + (i + .5) * 110, 690), (100 + i * 110, 690)])
        col(ctx, hx('#B8AE9E')); ctx.fill()
    # empty sign board
    rrect(ctx, 300, 400, 480, 120, 14); col(ctx, hx('#5E4A44')); ctx.fill_preserve(); col(ctx, INK); ctx.stroke()
    col(ctx, hx('#7A6A60')); ctx.rectangle(330, 455, 420, 10); ctx.fill()
    # dark empty windows + door
    for wx in (170, 640):
        rrect(ctx, wx, 760, 270, 560, 10); col(ctx, hx('#243238')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        poly(ctx, [(wx + 20, 800), (wx + 80, 780), (wx + 30, 1000)]); col(ctx, (1, 1, 1), 0.08); ctx.fill()
    rrect(ctx, 460, 820, 160, 500, 10); col(ctx, hx('#3A2E2A')); ctx.fill_preserve(); col(ctx, INK); ctx.stroke()
    circle(ctx, 595, 1080, 9); col(ctx, GOLD); ctx.fill()
    # FOR LEASE sign + cobweb
    ctx.save(); ctx.translate(305, 960); ctx.rotate(-0.06)
    rrect(ctx, -110, -70, 220, 140, 6); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(4); ctx.stroke()
    text(ctx, "FOR", 0, -12, SANS, 44, TERRA, align='c', bold=True); text(ctx, "LEASE", 0, 42, SANS, 44, TERRA, align='c', bold=True)
    ctx.restore()
    col(ctx, (1, 1, 1), 0.45); ctx.set_line_width(2)
    for k in range(5):
        ctx.move_to(910, 770); ctx.line_to(910 - 70 * math.cos(k * 0.35), 770 + 70 * math.sin(k * 0.35))
    for r in (25, 45, 65):
        ctx.new_sub_path(); ctx.arc(910, 770, r, math.pi / 2, math.pi);
    ctx.stroke()
    # sidewalk
    ctx.rectangle(0, 1550, W, 400); col(ctx, hx('#BDB3A1')); ctx.fill()
    ctx.move_to(0, 1550); ctx.line_to(W, 1550); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    # tumbleweed of leaves
    lx = (t * 160) % 1400 - 200
    for k in range(3):
        ellipse(ctx, lx + k * 40, 1590 + 10 * math.sin(t * 6 + k), 16, 8, t * 3 + k); col(ctx, hx('#B8873E'), 0.8); ctx.fill()
    ctx.restore()


def ama_reaction(ctx, t, t_in, x=640, bottom=H + 30, width=640):
    k = pop(t, t_in, 0.5)
    if k <= 0: return
    sc = width / E.AMA_BUST.get_width()
    hh = E.AMA_BUST.get_height() * sc
    shake = 4 * math.sin(t * 30) * math.exp(-max(0, t - t_in - 0.4) * 3)
    ctx.save(); ctx.translate(x + shake, bottom + 260 * (1 - k)); ctx.rotate(-0.04)
    E.draw_img(ctx, E.AMA_BUST, 0, -hh, sc)
    ctx.restore()
    for i, (qx, qy) in enumerate(((x + 60, bottom - hh - 10), (x + 200, bottom - hh - 70))):
        q = pop(t, t_in + 0.35 + i * 0.15, 0.3)
        if q > 0:
            ctx.save(); ctx.translate(qx, qy + 8 * math.sin(t * 5 + i)); ctx.scale(q, q); ctx.rotate(-0.15 + 0.3 * i)
            text(ctx, "?", 0, 0, TITLE, 120, TERRA, align='c'); ctx.restore()


# ================================================================ scenes
def s_cold_open(ctx, t):
    if t < T2.DRIVE[0]:
        chat_frame(ctx)
        q = "Cozy coffee shop near me?"
        a, b = T2.Q_TYPE
        n = int(clamp((t - a) / (b - a)) * len(q) + 0.999) if t > a else 0
        sent = t >= T2.Q_SEND
        rrect(ctx, 110, 1380, 860, 96, 48); col(ctx, (1, 1, 1)); ctx.fill_preserve(); col(ctx, hx('#D8D0BE')); ctx.set_line_width(3); ctx.stroke()
        if not sent:
            text(ctx, q[:n] if n else "Message", 155, 1444, SANS, 46, INK, 1 if n else 0.3)
            if (t % 0.8) < 0.5:
                ctx.rectangle(155 + (text_w(ctx, q[:n], SANS, 46) if n else 0) + 4, 1398, 5, 58); col(ctx, FOREST); ctx.fill()
        else:
            s_ = pop(t, T2.Q_SEND, 0.3); bw = text_w(ctx, q, SANS, 46) + 70
            ctx.save(); ctx.translate(960, 470); ctx.scale(max(s_, .02), max(s_, .02)); ctx.translate(-960, -470)
            rrect(ctx, 960 - bw, 425, bw, 92, 46); col(ctx, TEAL); ctx.fill()
            text(ctx, q, 960 - 35, 488, SANS, 46, (1, 1, 1), align='r'); ctx.restore()
        if T2.AI_DOTS < t < T2.AI_REPLY:
            rrect(ctx, 110, 560, 190, 90, 45); col(ctx, hx('#E8DFCC')); ctx.fill()
            for i in range(3):
                bb = max(0.0, math.sin(t * 8 - i * .9)); circle(ctx, 160 + i * 45, 605 - 10 * bb, 11); col(ctx, INK, .35 + .4 * bb); ctx.fill()
        if t >= T2.AI_REPLY:
            ai_reply(ctx, 110, 560, max(0.02, pop(t, T2.AI_REPLY, 0.35)), sparkle_t=t)
            # "Directions" button
            s_ = pop(t, T2.AI_REPLY + 1.4, 0.3)
            chip(ctx, 300, 900, "Get directions", 40, TEAL, (1, 1, 1), s_)
            if t > T2.AI_REPLY + 2.5:
                k = ss(T2.AI_REPLY + 2.5, T2.AI_REPLY + 2.7, t)
                circle(ctx, 330, 910, 30 + 40 * k); col(ctx, (1, 1, 1), 0.5 * (1 - k)); ctx.fill()
        return
    if t < T2.STOREFRONT:
        lt = t - T2.DRIVE[0]
        vgrad(ctx, 0, 0, H, [(0, hx('#EDE3CC')), (1, hx('#E2D4B5'))])
        col(ctx, hx('#FBF6EA')); ctx.set_line_width(36)
        for i in range(-2, 12):
            ctx.move_to(i * 140, 0); ctx.line_to(i * 140 - 300, H)
        for j in range(0, 16):
            ctx.move_to(0, j * 150); ctx.line_to(W, j * 150 + 200)
        ctx.stroke()
        ctx.move_to(0, 1100); ctx.curve_to(300, 1000, 700, 1250, 1080, 1150); col(ctx, hx('#9FC3D6')); ctx.set_line_width(80); ctx.stroke()
        pts = [(200, 1500), (300, 1200), (520, 1060), (700, 820), (860, 520)]
        k = ease_io(lt / (T2.DRIVE[1] - T2.DRIVE[0]))
        ctx.set_dash([18, 14]); smooth_poly(ctx, pts, close=False); col(ctx, TEAL); ctx.set_line_width(14); ctx.stroke(); ctx.set_dash([])
        # car along path (approximate via polyline interpolation)
        segs = len(pts) - 1; u = k * segs; i = min(segs - 1, int(u)); f = u - i
        cx, cy = lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f)
        rrect(ctx, cx - 40, cy - 24, 80, 48, 14); col(ctx, TERRA); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
        for (px, py, lab) in ((200, 1500, "You"), (860, 520, "Maple & Bean")):
            ctx.save(); ctx.translate(px, py)
            ctx.move_to(0, 0); ctx.curve_to(-40, -50, -40, -100, 0, -100); ctx.curve_to(40, -100, 40, -50, 0, 0)
            col(ctx, TERRA if lab != "You" else TEAL); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
            circle(ctx, 0, -70, 13); col(ctx, PAPER); ctx.fill()
            ctx.restore()
            chip(ctx, px + (0 if lab == "You" else -40), py - 150, lab, 38, PAPER, INK)
        chip(ctx, 540, 220, "8 min drive", 44, TEAL, (1, 1, 1))
        return
    storefront(ctx, t)
    ama_reaction(ctx, t, T2.STOREFRONT + 0.25)
    dk = ss(T2.TITLE_POP - 0.3, T2.TITLE_POP, t)
    if dk > 0:
        col(ctx, (0.05, 0.08, 0.08), 0.55 * dk); ctx.paint()
        s_ = pop(t, T2.TITLE_POP, 0.45)
        ctx.save(); ctx.translate(540, 560); ctx.scale(max(s_, .02), max(s_, .02)); ctx.rotate(-0.02)
        rrect(ctx, -470, -170, 940, 340, 30); col(ctx, (0, 0, 0), 0.3); ctx.fill()
        rrect(ctx, -470, -180, 940, 340, 30); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "Why Does AI Sound", 0, -60, TITLE, 84, INK, align='c')
        text(ctx, "So Sure", 0, 40, TITLE, 84, INK, align='c')
        text(ctx, "When It's Wrong?", 0, 130, TITLE, 84, TERRA, align='c')
        ctx.restore()
        chip(ctx, 540, 870, "1. Why it happens", 50, GOLD, INK, pop(t, T2.PROMISE_1, 0.35))
        chip(ctx, 540, 990, "2. When to double-check", 50, GOLD, INK, pop(t, T2.PROMISE_2, 0.35))


def s_rewind(ctx, t, lt):
    if lt < 0.9:
        storefront(ctx, t)
        ama_reaction(ctx, t, -10)
        col(ctx, (0.05, 0.08, 0.08), 0.55 * (1 - ss(0, 0.3, lt))); ctx.paint()
        rng = random.Random(int(t * 30))
        for i in range(10):
            y = rng.uniform(0, H); hgt = rng.uniform(6, 40)
            ctx.rectangle(0, y, W, hgt); col(ctx, (1, 1, 1), rng.uniform(0.05, 0.25) * ss(0, 0.4, lt)); ctx.fill()
        chip(ctx, 540, 960, "◀◀  REWIND", 70, (0.1, 0.1, 0.1), (1, 1, 1), pop(t, T2.SCENES[1][1] + 0.05, 0.3), outline=None)
        return
    P.sepia_bg(ctx, t)
    k = ss(0.9, 2.0, lt)
    year = int(round(lerp(2026, 1950, k ** 0.7)))
    lab = f"{year}" if k < 1 else "1950s"
    sp = clamp((lt - 0.9) / 0.2)
    ctx.save(); ctx.translate(540, 900); sc = lerp(1.3, 1.0, sp); ctx.scale(sc, sc)
    rrect(ctx, -330, -150, 660, 260, 22); col(ctx, SEPIA_INK, 0.9); ctx.set_line_width(12); ctx.stroke()
    text(ctx, lab, 0, 40, TITLE, 190, SEPIA_INK, align='c')
    ctx.restore()
    # spinning clock
    ctx.save(); ctx.translate(540, 520)
    circle(ctx, 0, 0, 120); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(10); ctx.stroke()
    a = -t * 14 * (1 - k) - 2
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(10)
    ctx.move_to(0, 0); ctx.line_to(60 * math.sin(a / 12), -60 * math.cos(a / 12)); ctx.stroke()
    ctx.set_line_width(6); ctx.move_to(0, 0); ctx.line_to(95 * math.sin(a), -95 * math.cos(a)); ctx.stroke()
    ctx.restore()
    P.grain(ctx, t, 0.12); P.film_fx(ctx, t); vignette(ctx, (0.25, 0.12, 0.04), 0.55, 500, 1200)


def s_dartmouth(ctx, t, lt):
    E.researchers(ctx, t, lt)
    a = ss(5.6, 6.1, lt)
    if a > 0:
        text(ctx, "“artificial intelligence”", 540, 735, HAND, 62, hx('#F3D27E'), a, align='c')
    # date + place card (over the old pill)
    s_ = pop(lt, 0.3, 0.45)
    ctx.rectangle(0, 1700, W, 220); col(ctx, hx('#C9A877')); ctx.fill()
    if s_ > 0:
        ctx.save(); ctx.translate(540, 1830); ctx.scale(max(s_, .02), max(s_, .02))
        rrect(ctx, -470, -85, 940, 170, 40); col(ctx, FOREST); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
        text(ctx, "Summer 1956", 0, -14, TITLE, 58, GOLD_HI, align='c')
        text(ctx, "Dartmouth College · Hanover, New Hampshire", 0, 50, SANS, 38, CREAM, align='c', bold=True)
        ctx.restore()
    if lt < 0.3:
        col(ctx, (1, 0.96, 0.85), 1 - lt / 0.3); ctx.paint()


def s_samuel(ctx, t, lt):
    P.sepia_bg(ctx, t)
    # IBM-era console: cabinets with reels + lights
    for i, cx in enumerate((230, 540, 850)):
        rrect(ctx, cx - 140, 600, 280, 760, 14); col(ctx, hx('#BFC3BA')); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(7); ctx.stroke()
        if i != 1:
            for ry in (720, 900):
                circle(ctx, cx, ry, 70); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.stroke()
                ctx.save(); ctx.translate(cx, ry); ctx.rotate(t * (2 + i))
                for k in range(3):
                    ctx.rotate(2 * math.pi / 3); circle(ctx, 0, -36, 12); col(ctx, SEPIA_INK); ctx.fill()
                ctx.restore()
        else:
            rng = random.Random(int(t * 6))
            for r in range(6):
                for c in range(5):
                    circle(ctx, cx - 96 + c * 48, 680 + r * 52, 12)
                    col(ctx, [TERRA, GOLD, TEAL][(r + c) % 3] if rng.random() < .5 else hx('#7A7A70')); ctx.fill()
    ctx.rectangle(0, 1360, W, 600); col(ctx, hx('#C9A877')); ctx.fill()
    ctx.move_to(0, 1360); ctx.line_to(W, 1360); col(ctx, SEPIA_INK); ctx.set_line_width(6); ctx.stroke()
    # Arthur Samuel (stick figure, glasses + tie)
    def tie(c):
        pass
    stick(ctx, 360, 1380 - 0, 1.15, pose=dict(lean=0.0, la1=0.6, la2=0.9, ra1=-0.9, ra2=-2.3 + 0.1 * math.sin(t * 3), ll1=0.15, rl1=-0.15, tilt=0.08),
          t=t, accent=hx('#2F5F66'), hair='glasses', look=(10, -8), mouth='hmm' if lt < 2.5 else 'smile',
          blink=1.0 if (t % 2.9) < .1 else 0.0, ink=SEPIA_INK, head_fill=hx('#F4E7CB'))
    # thought bubble: a checker piece + "?"
    pb = pop(lt, 2.4, 0.45)
    if pb > 0:
        ctx.save(); ctx.translate(700, 1130); ctx.scale(max(pb, .02), max(pb, .02))
        P.cloud(ctx, 0, 0, 360, 260); col(ctx, SEPIA_INK); ctx.set_line_width(10); ctx.stroke_preserve(); col(ctx, PAPER); ctx.fill()
        for r in range(2):
            for c in range(3):
                ctx.rectangle(-90 + c * 50, -50 + r * 50, 50, 50); col(ctx, FOREST if (r + c) % 2 else CREAM); ctx.fill()
        E.piece(ctx, -15, -25, 'r', 0.5)
        text(ctx, "?", 120, 30, TITLE, 110, TERRA, align='c')
        ctx.restore()
        for i, (bx, by, br) in enumerate(((470, 1240, 14), (520, 1200, 20))):
            circle(ctx, bx, by, br * pb); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(5); ctx.stroke()
    s_ = pop(lt, 0.25, 0.45)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 300); ctx.scale(max(s_, .02), max(s_, .02))
        rrect(ctx, -400, -110, 800, 220, 30); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, SEPIA_INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "Arthur Samuel", 0, -10, TITLE, 78, SEPIA_INK, align='c')
        text(ctx, "IBM researcher · 1950s", 0, 62, SANS, 40, SEPIA_INK, 0.85, align='c', bold=True)
        ctx.restore()
    P.grain(ctx, t, 0.12); P.film_fx(ctx, t, 0.7); vignette(ctx, (0.25, 0.12, 0.04), 0.5, 520, 1200)


def s_checkers(ctx, t, lt):
    E.beat4(ctx, E.B4 + lt)
    # "early machine learning" banner for the last line
    t6 = T2.VO['h6'] + 0.2
    s_ = pop(t, t6, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 175); ctx.scale(max(s_, .02), max(s_, .02))
        rrect(ctx, -460, -115, 920, 230, 34); col(ctx, GOLD); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
        text(ctx, "Early machine learning", 0, -18, TITLE, 64, INK, align='c')
        text(ctx, "better at ONE task, through practice", 0, 56, SANS, 38, INK, 0.85, align='c', bold=True)
        ctx.restore()
        # skill meter
        k = ss(t6 + 0.5, t6 + 3.5, t)
        rrect(ctx, 240, 1440, 600, 50, 25); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
        rrect(ctx, 246, 1446, max(10, 588 * k), 38, 19); col(ctx, GREEN); ctx.fill()
        text(ctx, "Skill at checkers", 540, 1420, SANS, 36, CREAM, align='c', bold=True)


def s_nextword(ctx, t, lt):
    vgrad(ctx, 0, 0, H, [(0, hx('#0E2B32')), (1, hx('#1C4A50'))])
    chip(ctx, 540, 260, "Language model", 50, TEAL, (1, 1, 1), pop(lt, 0.2, 0.35), outline=CREAM)
    words = ["The", "cat", "sat", "on", "the"]
    x = 110; y = 640
    for i, wd in enumerate(words):
        s_ = pop(lt, 0.6 + i * 0.35, 0.3)
        wdt = text_w(ctx, wd, SANS, 64, True) + 56
        if s_ > 0:
            ctx.save(); ctx.translate(x + wdt / 2, y); ctx.scale(max(s_, .02), max(s_, .02))
            rrect(ctx, -wdt / 2, -50, wdt, 100, 24); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
            text(ctx, wd, 0, 22, SANS, 64, INK, align='c', bold=True); ctx.restore()
        x += wdt + 18
    # blank slot
    bx = x + 80; m2 = T2.VO['m2'] - T2.SCENES[5][1]
    sa = ss(m2 - 0.3, m2, lt)
    chosen = lt > m2 + 2.3
    ctx.save(); ctx.translate(540, 830)
    if sa > 0 and not chosen:
        rrect(ctx, -110, -50, 220, 100, 24); col(ctx, GOLD_HI, sa * (0.6 + 0.4 * math.sin(t * 6))); ctx.set_dash([14, 10]); ctx.set_line_width(6); ctx.stroke(); ctx.set_dash([])
        text(ctx, "?", 0, 26, TITLE, 76, GOLD_HI, sa, align='c')
    if chosen:
        s_ = pop(lt, m2 + 2.3, 0.35)
        ctx.scale(max(s_, .02), max(s_, .02))
        rrect(ctx, -110, -50, 220, 100, 24); col(ctx, GOLD); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
        text(ctx, "mat", 0, 22, SANS, 64, INK, align='c', bold=True)
    ctx.restore()
    text(ctx, "What comes next?", 540, 990, TITLE, 64, CREAM, sa, align='c')
    # candidate bars
    cands = [("mat", 0.62), ("sofa", 0.21), ("roof", 0.12), ("moon", 0.02)]
    for i, (wd, p) in enumerate(cands):
        k = ss(m2 + 0.3 + i * 0.12, m2 + 1.2 + i * 0.12, lt)
        if k <= 0: continue
        y = 1090 + i * 100
        text(ctx, wd, 300, y + 18, SANS, 48, CREAM, k, align='r', bold=True)
        rrect(ctx, 330, y - 20, 520, 50, 25); col(ctx, (1, 1, 1), 0.12 * k); ctx.fill()
        rrect(ctx, 330, y - 20, max(20, 520 * p * k), 50, 25); col(ctx, GOLD if i == 0 else hx('#7FB6B0'), k); ctx.fill()
        text(ctx, f"{int(p * 100)}%", 870, y + 18, SANS, 40, CREAM, k * 0.8, bold=True)
    text(ctx, "Illustration: likelier words score higher", 540, 1500, SANS, 30, CREAM, 0.6 * ss(m2 + 1, m2 + 1.5, lt), align='c')
    if lt < 0.25:
        col(ctx, (1, 1, 1), 1 - lt / 0.25); ctx.paint()


def s_jelly(ctx, t, lt):
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#EBD7B2'))])
    words = ["peanut", "butter", "and"]
    t3 = T2.VO['m3']
    x = 105; y = 760
    for i, wd in enumerate(words):
        s_ = pop(t, t3 + 0.1 + i * 0.42, 0.3)
        wdt = text_w(ctx, wd, SANS, 72, True) + 60
        if s_ > 0:
            ctx.save(); ctx.translate(x + wdt / 2, y); ctx.scale(max(s_, .02), max(s_, .02))
            rrect(ctx, -wdt / 2, -56, wdt, 112, 28); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
            text(ctx, wd, 0, 25, SANS, 72, INK, align='c', bold=True); ctx.restore()
        x += wdt + 20
    jelly = t >= T2.JELLY
    ctx.save(); ctx.translate(540, 960)
    if t > T2.BLANK_TYPED and not jelly:
        rrect(ctx, -150, -62, 300, 124, 30); col(ctx, TERRA, 0.6 + 0.4 * math.sin(t * 5)); ctx.set_dash([16, 12]); ctx.set_line_width(8); ctx.stroke(); ctx.set_dash([])
        text(ctx, "?", 0, 30, TITLE, 96, TERRA, align='c')
    if jelly:
        s_ = pop(t, T2.JELLY, 0.4); ctx.scale(max(s_, .02), max(s_, .02))
        rrect(ctx, -170, -66, 340, 132, 32); col(ctx, hx('#8E2D5A')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "jelly", 0, 30, SANS, 84, (1, 1, 1), align='c', bold=True)
    ctx.restore()
    # thinking timer during the guess pause
    if T2.BLANK_TYPED < t < T2.JELLY:
        k = (t - T2.BLANK_TYPED) / (T2.JELLY - T2.BLANK_TYPED)
        text(ctx, "Your guess?", 540, 1230, TITLE, 76, INK, ss(T2.BLANK_TYPED, T2.BLANK_TYPED + 0.3, t), align='c')
        ctx.new_sub_path(); ctx.arc(540, 1370, 50, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - k))
        col(ctx, GOLD); ctx.set_line_width(14); ctx.stroke()
    if jelly:
        # jar + confetti
        s_ = pop(t, T2.JELLY + 0.15, 0.4)
        ctx.save(); ctx.translate(540, 1300); ctx.scale(max(s_, .02), max(s_, .02))
        rrect(ctx, -90, -120, 180, 220, 30); col(ctx, hx('#A23A6A')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
        rrect(ctx, -100, -150, 200, 50, 12); col(ctx, GOLD); ctx.fill_preserve(); col(ctx, INK); ctx.stroke()
        rrect(ctx, -60, -60, 120, 80, 10); col(ctx, PAPER); ctx.fill()
        text(ctx, "JELLY", 0, -8, SANS, 30, INK, align='c', bold=True)
        ctx.restore()
        rng = random.Random(4)
        age = t - T2.JELLY
        for i in range(40):
            a = rng.uniform(0, 2 * math.pi); v = rng.uniform(300, 700)
            px = 540 + math.cos(a) * v * age; py = 960 + math.sin(a) * v * age + 500 * age * age
            if age < 1.6:
                ctx.save(); ctx.translate(px, py); ctx.rotate(age * 8 + i)
                ctx.rectangle(-8, -4, 16, 8); col(ctx, [TERRA, GOLD, TEAL, FOREST][i % 4], 1 - age / 1.6); ctx.fill(); ctx.restore()
    grain(ctx, t, 0.05)


def s_patterns(ctx, t, lt):
    vgrad(ctx, 0, 0, H, [(0, hx('#F6EAD2')), (1, hx('#EBD7B2'))])
    t5, t6, t7 = T2.VO['m5'], T2.VO['m6'], T2.VO['m7']
    if t < t6 - 0.3:
        # thank-you note writing itself
        s_ = pop(t, t5 - 0.05, 0.4)
        ctx.save(); ctx.translate(540, 820); ctx.scale(max(s_, .02), max(s_, .02)); ctx.rotate(-0.03)
        rrect(ctx, -400, -330, 800, 660, 12); col(ctx, (0, 0, 0), 0.2); ctx.fill()
        ctx.translate(-8, -10)
        rrect(ctx, -400, -330, 800, 660, 12); col(ctx, hx('#FFFBF2')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        lines = ["Dear Grandma,", "Thank you so much", "for the cozy scarf!", "It's my new favorite.", "Love, Ama"]
        k = clamp((t - t5 - 0.3) / 3.6) * len(lines)
        for i, l in enumerate(lines):
            f = clamp(k - i)
            if f <= 0: continue
            font(ctx, HAND, 70); e = ctx.text_extents(l)
            ctx.save(); ctx.rectangle(-340, -260 + i * 110 - 70, (e.width + 30) * f, 110); ctx.clip()
            text(ctx, l, -330 if i < 4 else 0, -230 + i * 110, HAND, 70, hx('#2F3E6E'))
            ctx.restore()
        ctx.restore()
        chip(ctx, 540, 320, "Patterns help it write", 50, TEAL, (1, 1, 1), pop(t, t5 + 0.6, 0.35))
        return
    if t < t7 - 0.2:
        # the invented coffee shop, assembled from pattern pieces
        frags = [("cozy", 160, 300), ("famous", 820, 260), ("honey latte", 320, 430), ("5th Street", 760, 410), ("open until 6 PM", 540, 540)]
        chip(ctx, 540, 170, "Common patterns", 46, TEAL, (1, 1, 1), 1, outline=CREAM)
        for i, (fw, fx, fy) in enumerate(frags):
            ta = t6 + 0.3 + i * 0.35
            k = ease_io((t - ta) / 0.6)
            tx, ty = 540, 900
            px, py = lerp(fx, tx, k), lerp(fy, ty, k)
            if k < 1:
                chip(ctx, px, py, fw, 42, GOLD_HI, INK, 1 - 0.6 * k)
        bk = pop(t, t6 + 0.7, 0.5)
        if bk > 0:
            ai_reply(ctx, 110 + 430 * (1 - bk), 780, max(0.02, bk), sparkle_t=t)
        sk = clamp((t - (t6 + 4.6)) / 0.25)
        if sk > 0:
            ctx.save(); ctx.translate(540, 1260); ctx.scale(lerp(1.6, 1, sk), lerp(1.6, 1, sk)); ctx.rotate(-0.08)
            rrect(ctx, -330, -70, 660, 140, 16); col(ctx, TERRA, sk); ctx.set_line_width(10); ctx.stroke()
            text(ctx, "DOESN'T EXIST", 0, 26, TITLE, 76, TERRA, sk, align='c')
            ctx.restore()
        return
    # sounds right vs. checked true
    lt7 = t - t7
    for i, (lab, val, c, y) in enumerate((("Sounds right", 1.0, GREEN, 620), ("Checked as true", 0.0, TERRA, 1010))):
        a = ss(0.0 + i * 1.3, 0.3 + i * 1.3, lt7)
        text(ctx, lab, 540, y - 80, TITLE, 70, INK, a, align='c')
        rrect(ctx, 150, y - 40, 780, 90, 45); col(ctx, PAPER, a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(6); ctx.stroke()
        k = ss(0.3 + i * 1.3, 1.3 + i * 1.3, lt7) * val
        if k > 0:
            rrect(ctx, 158, y - 32, 764 * k, 74, 37); col(ctx, c); ctx.fill()
        if i == 0 and k > 0.95:
            text(ctx, "✓", 870, y + 26, SANS, 70, (1, 1, 1), align='c', bold=True)
        if i == 1 and a > 0.5:
            text(ctx, "?", 540, y + 30, TITLE, 80, TERRA, ss(1.6, 2.0, lt7), align='c')


def s_apply(ctx, t, lt):
    vgrad(ctx, 0, 0, H, [(0, hx('#163F44')), (1, hx('#1E5A5A'))])
    E.brand_bg(ctx, t)
    t1, t2 = T2.VO['a1'], T2.VO['a2']
    for i, (ta, y, head, sub, fill, icon) in enumerate(((t1, 520, "Writing help?", "Judge it by how it sounds.", hx('#F6EAD2'), 'cake'),
                                                       (t2, 1110, "Facts like hours?", "Check the source.", hx('#FCE6D8'), 'glass'))):
        s_ = pop(t, ta - 0.05, 0.45)
        if s_ <= 0: continue
        ctx.save(); ctx.translate(540, y); ctx.scale(max(s_, .02), max(s_, .02))
        rrect(ctx, -460, -230, 920, 460, 36); col(ctx, (0, 0, 0), 0.25); ctx.fill()
        ctx.translate(-6, -8)
        rrect(ctx, -460, -230, 920, 460, 36); col(ctx, fill); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, head, -40, -110, TITLE, 66, INK, align='c')
        text(ctx, sub, -40, 150, SANS, 50, TERRA if i else FOREST, align='c', bold=True)
        if icon == 'cake':
            rrect(ctx, -140, -40, 200, 110, 16); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
            for k in range(3):
                ctx.move_to(-100 + k * 60, -40); ctx.line_to(-100 + k * 60, -80); col(ctx, INK); ctx.stroke()
                ellipse(ctx, -100 + k * 60, -92, 7, 12); col(ctx, GOLD); ctx.fill()
            text(ctx, "Happy birthday!", 240, 20, HAND, 54, hx('#2F3E6E'), align='c')
            ok = pop(t, ta + 2.6, 0.3)
            if ok > 0:
                ctx.save(); ctx.translate(380, -150); ctx.scale(max(ok, .02), max(ok, .02))
                circle(ctx, 0, 0, 52); col(ctx, GREEN); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
                text(ctx, "✓", 0, 24, SANS, 64, (1, 1, 1), align='c', bold=True); ctx.restore()
        else:
            rrect(ctx, -300, -40, 380, 110, 16); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
            text(ctx, "Closes at 6 PM?", -110, 32, SANS, 44, INK, align='c', bold=True)
            gx, gy = 220 + 30 * math.sin(t * 2.5), 10
            circle(ctx, gx, gy, 70); col(ctx, (1, 1, 1), 0.35); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(12); ctx.stroke()
            ctx.move_to(gx + 50, gy + 50); ctx.line_to(gx + 120, gy + 120); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.restore()


def phone(ctx, x, y, w, h):
    rrect(ctx, x - 14, y - 14, w + 28, h + 28, 60); col(ctx, hx('#1C1C1C')); ctx.fill()
    rrect(ctx, x, y, w, h, 46); col(ctx, PAPER); ctx.fill()
    rrect(ctx, x + w / 2 - 70, y + 14, 140, 26, 13); col(ctx, hx('#1C1C1C')); ctx.fill()


def s_replay(ctx, t, lt):
    E.brand_bg(ctx, t, warm=0.15)
    chip(ctx, 540, 150, "◀◀  REPLAY", 54, (0.1, 0.1, 0.1), (1, 1, 1), pop(lt, 0.0, 0.3), outline=None)
    # Ama waist-up on the left
    E.ama_waist(ctx, t, T2.SCENES[9][1] - 1, 330, H + 60, 1150)
    # phone on the right
    px, py, pw, ph = 470, 330, 560, 1040
    phone(ctx, px, py, pw, ph)
    ctx.save(); rrect(ctx, px, py, pw, ph, 46); ctx.clip()
    if t < T2.REPLAY_SEARCH:
        ctx.save(); ctx.translate(px + 20, py + 120); ctx.scale(0.6, 0.6); ai_reply(ctx, 0, 0, 1.0); ctx.restore()
        chip(ctx, px + pw / 2, py + 420, "Check the listing first", 34, TEAL, (1, 1, 1), pop(t, T2.SCENES[9][1] + 0.4, 0.3))
    elif t < T2.REPLAY_GOOD:
        q = "Maple & Bean official site"
        n = int(clamp((t - T2.REPLAY_SEARCH) / 0.9) * len(q) + 0.999)
        rrect(ctx, px + 30, py + 90, pw - 60, 80, 40); col(ctx, (1, 1, 1)); ctx.fill_preserve(); col(ctx, hx('#D8D0BE')); ctx.set_line_width(3); ctx.stroke()
        text(ctx, q[:n], px + 60, py + 142, SANS, 32, INK)
        if t > T2.REPLAY_NO:
            s_ = pop(t, T2.REPLAY_NO, 0.35)
            ctx.save(); ctx.translate(px + pw / 2, py + 420); ctx.scale(max(s_, .02), max(s_, .02))
            circle(ctx, 0, -60, 70); col(ctx, TERRA); ctx.fill()
            ctx.set_line_width(14); col(ctx, (1, 1, 1)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(-28, -88); ctx.line_to(28, -32); ctx.move_to(28, -88); ctx.line_to(-28, -32); ctx.stroke()
            text(ctx, "No official listing", 0, 70, SANS, 40, INK, align='c', bold=True)
            text(ctx, "for Maple & Bean", 0, 120, SANS, 36, INK, 0.7, align='c')
            ctx.restore()
    else:
        s_ = pop(t, T2.REPLAY_GOOD, 0.35)
        ctx.save(); ctx.translate(px + pw / 2, py + 330); ctx.scale(max(s_, .02), max(s_, .02))
        rrect(ctx, -240, -170, 480, 380, 30); col(ctx, (1, 1, 1)); ctx.fill_preserve(); col(ctx, hx('#D8D0BE')); ctx.set_line_width(3); ctx.stroke()
        text(ctx, "Corner Cup Café", 0, -100, SANS, 42, INK, align='c', bold=True)
        text(ctx, "Official listing", 0, -50, SANS, 30, TEAL, align='c', bold=True)
        text(ctx, "Open today", 0, 20, SANS, 36, INK, 0.8, align='c')
        text(ctx, "7 AM – 9 PM", 0, 75, SANS, 48, FOREST, align='c', bold=True)
        circle(ctx, 0, 150, 36); col(ctx, GREEN); ctx.fill()
        text(ctx, "✓", 0, 167, SANS, 48, (1, 1, 1), align='c', bold=True)
        ctx.restore()
        chip(ctx, px + pw / 2, py + 720, "Let's go!", 44, GREEN, (1, 1, 1), pop(t, T2.REPLAY_GOOD + 0.7, 0.3))
    ctx.restore()
    if lt < 0.25:
        col(ctx, (1, 1, 1), 1 - lt / 0.25); ctx.paint()


def s_signoff(ctx, t, lt):
    E.brand_bg(ctx, t, warm=0.35)
    span = T2.END - T2.SCENES[10][1]
    push = 1 + 0.07 * ss(0, span, lt)
    sc = 1180 / E.AMA_BUST.get_width()
    ctx.save(); ctx.translate(540, H); ctx.scale(push, push)
    ctx.scale(1, 1 + 0.006 * math.sin(2 * math.pi * t / 3.2))
    E.draw_img(ctx, E.AMA_BUST, -E.AMA_BUST.get_width() * sc / 2, -E.AMA_BUST.get_height() * sc, sc)
    ctx.restore()
    s_ = pop(t, T2.VO['s1'] + 0.05, 0.45)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 470); ctx.scale(max(s_, .02), max(s_, .02)); ctx.rotate(-0.03)
        text(ctx, "Stay curious.", 4, 6, HAND, 150, (0, 0, 0), 0.35, align='c')
        text(ctx, "Stay curious.", 0, 0, HAND, 150, CREAM, align='c')
        ctx.move_to(-300, 40); ctx.curve_to(-100, 24, 120, 30, 300, 44); col(ctx, TERRA); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.restore()
    E.logo_small(ctx, 540, 190, ss(T2.VO['s1'] + 0.5, T2.VO['s1'] + 1.0, t), 0.9)
    if lt < 0.2:
        col(ctx, (1, 0.96, 0.85), 1 - lt / 0.2); ctx.paint()


SCENE_FN = {"cold_open": lambda c, t, lt: s_cold_open(c, t), "rewind": s_rewind, "dartmouth": s_dartmouth,
            "samuel": s_samuel, "checkers": s_checkers, "nextword": s_nextword, "jelly": s_jelly,
            "patterns": s_patterns, "apply": s_apply, "replay": s_replay, "signoff": s_signoff}


def frame(f):
    t = f / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    name, t0 = scene_at(t)
    SCENE_FN[name](ctx, t, t - t0)
    # short flash between scenes
    for n, s in T2.SCENES[1:]:
        if s - 0.12 < t < s:
            col(ctx, (1, 0.97, 0.88), ss(s - 0.12, s, t) * 0.8); ctx.paint()
    captions(ctx, t)
    if t < 0.25:
        col(ctx, (0, 0, 0), 1 - t / 0.25); ctx.paint()
    if t > T2.END - 0.5:
        col(ctx, (0, 0, 0), ss(T2.END - 0.5, T2.END, t)); ctx.paint()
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
            frame(int(round(float(a) * FPS))).write_to_png(f's_{a}.png')
    elif sys.argv[1] == 'srt':
        srt()
    else:
        render(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
