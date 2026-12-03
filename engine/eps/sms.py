"""Curious Ama · "How 15 Characters Changed the World" (first SMS, 3 December 1992). Approved brief 2026-12-03_First_Text_Message.md."""
import math, random, os
import cairo
from gfx import *
import pilot as P
import episode as E
from pilot import text, text_w, font, pop, grain, vignette, stick, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI, TERRA, TEAL, SANS, TITLE, HAND, MONO, SEPIA_INK
from series import chip, wrap, stamp, label, S, ama, W, H, warm_bg
import geo
from eps.eliza import bubble, phone, say
import people

SLUG = 'CuriousAma_Ep_FirstText'
TITLE_LINES = [("What Was the First", 'ink'), ("Text Message?", 'ink'), ("(Just 2 Words)", 'terra')]
CAPTION_STYLE = 'wordpop'   # script guide section 12
KEYWORDS = {"text", "texting", "words", "15", "characters", "christmas", "1992", "papworth", "sms", "160", "button", "lol", "brb", "ttyl", "mms",
            "pictures", "smartphones", "seconds", "doctors", "families", "communicate", "work", "relationships", "greeting", "34", "backstory", "reply", "back"}
QUESTION = "What was your first cellphone?"
SO_GAP = 0.8
MSG = "Merry Christmas"          # 15 characters incl. the space; shown without punctuation (brief)

LINES = [
    ("l0", "The first text message ever was just two words: “Merry Christmas.”", 0.1, "hook"),
    ("l1", "Imagine going an entire day without sending a text message.", 0.45, None),
    ("l2", "No group chats. No pictures. Not even a quick message saying you're running late.", 0.2, None),
    ("l3", "Well, it all started with just 15 characters.", 0.5, "title"),
    ("l4", "On December 3, 1992, a 22-year-old software engineer named Neil Papworth sat at a computer in England and sent a message to a mobile phone.", 1.2, "pc"),
    ("l5", "It simply said, “Merry Christmas.”", 0.35, "orbitel"),
    ("l6", "And here's the funny part. The phone couldn't even text him back!", 0.4, "noreply"),
    ("l7", "Early text messages, known as SMS, were typically limited to 160 characters.", 0.5, "limit"),
    ("l8", "And typing a single word could mean pressing the same button several times.", 0.25, "keypad"),
    ("l9", "People got creative, using abbreviations like LOL, BRB and TTYL.", 0.35, "abbrev"),
    ("l10", "Eventually, multimedia messaging, or MMS, allowed us to send pictures, audio and videos.", 0.4, "mms"),
    ("l11", "Smartphones and internet messaging apps took things even further.", 0.25, "smart"),
    ("l12", "Today, we can share life's biggest moments with someone on the other side of the planet in seconds.", 0.4, "globe"),
    ("l13", "Businesses communicate with customers. Doctors send appointment reminders. Families stay connected across continents.", 0.3, "uses"),
    ("l14", "Texting didn't just change how we use our phones. It changed how we communicate, how we work and how we maintain relationships.", 0.4, "changed"),
    ("l15", "And it all began with a simple holiday greeting… sent on December third, nineteen ninety-two.", 0.5, "anniv"),
    ("l16", "Everything has a backstory.", 0.35, "end"),
]
SEGMAP = {"l1": [0, 0], "l2": [1, 3], "l3": [4, 4], "l4": [5, 6], "l5": [7, 8], "l6": [9, 10], "l7": [11, 12], "l8": [13, 13],
          "l9": [14, 15], "l10": [16, 16], "l11": [17, 17], "l12": [18, 19], "l13": [20, 22], "l14": [23, 26], "l15": [27, 28], "l16": [29, 29]}

BEIGE, BEIGE_D = hx('#E3D8BF'), hx('#B9AC8C')
NAVY0, NAVY1 = hx('#0C1A2E'), hx('#16304F')
LCD, LCD_INK = hx('#A9C08A'), hx('#1E2A14')


# ---------------------------------------------------------------- props
def crt_pc(ctx, x, y, s, t, typed="", caret=True):
    """Early-90s beige PC: CRT monitor on a desktop case, keyboard. (x, y) = screen centre."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -330, 330, 660, 110, 12); col(ctx, BEIGE); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()   # case
    ctx.rectangle(150, 365, 140, 16); col(ctx, BEIGE_D); ctx.fill()
    rrect(ctx, -300, -270, 600, 560, 40); col(ctx, BEIGE); ctx.fill_preserve(); col(ctx, INK); ctx.stroke()                          # monitor
    rrect(ctx, -250, -220, 500, 400, 30); col(ctx, hx('#14241C')); ctx.fill()
    radial_glow(ctx, 0, -20, 280, hx('#3CFF8A'), 0.08)
    text(ctx, "SMSC TEST", -220, -160, MONO, 32, hx('#5CFF9A'), bold=True)
    text(ctx, "TO: +44 ****", -220, -110, MONO, 32, hx('#5CFF9A'), 0.8, bold=True)
    text(ctx, "> " + typed, -220, -30, MONO, 40, hx('#9CFFC0'), bold=True)
    if caret and (t % 0.8) < 0.45:
        xx = -220 + text_w(ctx, "> " + typed, MONO, 40, True) + 4
        ctx.rectangle(xx, -62, 20, 38); col(ctx, hx('#9CFFC0')); ctx.fill()
    rrect(ctx, -380, 470, 760, 120, 16); col(ctx, BEIGE); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()   # keyboard
    for r in range(3):
        for c in range(14):
            rrect(ctx, -350 + c * 50, 488 + r * 34, 40, 26, 5); col(ctx, BEIGE_D); ctx.fill()
    ctx.restore()


def orbitel(ctx, x, y, s, t, screen="", glow=0.0, buttons=True):
    """Drawn stand-in for the Orbitel 901 (1992): a heavy box unit with a corded handset and a small LCD."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -300, -60, 600, 300, 30); col(ctx, hx('#2E3134')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()  # base unit
    rrect(ctx, -330, -170, 660, 120, 50); col(ctx, hx('#3C4044')); ctx.fill_preserve(); col(ctx, INK); ctx.stroke()                     # handset
    ctx.move_to(-300, 80); ctx.curve_to(-420, 60, -420, -60, -330, -110)
    for k in range(10):
        pass
    col(ctx, hx('#1D1F21')); ctx.set_line_width(10); ctx.stroke()
    if glow > 0: radial_glow(ctx, -60, 20, 260, hx('#D8F0A8'), 0.5 * glow)
    rrect(ctx, -250, -20, 380, 110, 10); col(ctx, LCD); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
    if screen: text(ctx, screen, -60, 52, MONO, 38, LCD_INK, align='c', bold=True)
    if buttons:
        for r in range(3):
            for c in range(3):
                rrect(ctx, 170 + c * 38, -10 + r * 40, 30, 30, 6); col(ctx, hx('#8C9196')); ctx.fill()
    ctx.restore()


def keypad(ctx, x, y, s, lit=None, a=1.0):
    keys = [("1", ""), ("2", "ABC"), ("3", "DEF"), ("4", "GHI"), ("5", "JKL"), ("6", "MNO"), ("7", "PQRS"), ("8", "TUV"), ("9", "WXYZ"), ("*", ""), ("0", "␣"), ("#", "")]
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for i, (n, l) in enumerate(keys):
        cx = (i % 3 - 1) * 170; cy = (i // 3) * 120
        on = lit == n
        rrect(ctx, cx - 70, cy - 48, 140, 96, 30); col(ctx, GOLD_HI if on else hx('#2B2E33'), a); ctx.fill_preserve(); col(ctx, CREAM, a * 0.6); ctx.set_line_width(4); ctx.stroke()
        text(ctx, n, cx - 26, cy + 18, SANS, 50, INK if on else CREAM, a, align='c', bold=True)
        text(ctx, l, cx + 34, cy + 14, SANS, 24, INK if on else CREAM, a * 0.8, align='c', bold=True)
    ctx.restore()


def candybar(ctx, x, y, s, screen_lines=(), a=1.0):
    """Generic early-2000s candybar phone (not a specific brand)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -170, -360, 340, 720, 110); col(ctx, hx('#2F4A6B'), a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(7); ctx.stroke()
    rrect(ctx, -120, -270, 240, 200, 16); col(ctx, LCD, a); ctx.fill()
    for i, l in enumerate(screen_lines):
        text(ctx, l, -100, -220 + i * 46, MONO, 34, LCD_INK, a, bold=True)
    for r in range(4):
        for c in range(3):
            rrect(ctx, -110 + c * 78, 20 + r * 70, 64, 48, 18); col(ctx, hx('#C9D3DE'), a); ctx.fill()
    ctx.restore()


def flip(ctx, x, y, s, t, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -150, -330, 300, 320, 40); col(ctx, hx('#8E9AA6'), a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(6); ctx.stroke()
    rrect(ctx, -115, -295, 230, 240, 14); col(ctx, hx('#9CC7C3'), a); ctx.fill()
    poly(ctx, [(-100, -80), (-30, -170), (20, -120), (60, -150), (100, -80)]); col(ctx, TEAL, a); ctx.fill()
    circle(ctx, 70, -240, 18); col(ctx, GOLD, a); ctx.fill()
    rrect(ctx, -150, 10, 300, 320, 40); col(ctx, hx('#A6B1BC'), a); ctx.fill_preserve(); col(ctx, INK, a); ctx.stroke()
    for r in range(4):
        for c in range(3):
            rrect(ctx, -100 + c * 70, 60 + r * 62, 56, 42, 14); col(ctx, hx('#E2E7EC'), a); ctx.fill()
    circle(ctx, 0, -340, 14); col(ctx, INK, a); ctx.fill()                      # camera
    ctx.restore()


def smiley(ctx, x, y, r, c=GOLD_HI, a=1.0):
    circle(ctx, x, y, r); col(ctx, c, a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()
    circle(ctx, x - r * .35, y - r * .2, r * .12); circle(ctx, x + r * .35, y - r * .2, r * .12); col(ctx, INK, a); ctx.fill()
    ctx.new_sub_path(); ctx.arc(x, y + r * .05, r * .5, 0.2, math.pi - 0.2); col(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()


def navy(ctx, t=0.0, kind='night'): warm_bg(ctx, t, kind)
def cream(ctx, t=0.0): warm_bg(ctx, t, 'paper')


# ---------------------------------------------------------------- scenes
HOOK_MERRY_AT = 3.0              # seconds into l0 where "Merry Christmas" starts (forced alignment)
HOOK_MSGS = [("Group chat: 12 new", 'l'), ("photo.jpg", 'r'), ("running 5 min late!", 'r'), ("lol", 'l'), ("Movie tonight?", 'l'),
             ("omw", 'r'), ("Happy birthday!!", 'l'), ("see you soon", 'r')]


def _flash(ctx, t, t0, d=0.14):
    if t0 - 0.02 <= t < t0 + d: col(ctx, (1, 0.97, 0.88), 0.75 * (1 - (t - t0) / d)); ctx.paint()


NO_LINES = [("No group chats", 0.0, 500, -0.05), ("No pictures", 1.16, 790, 0.04), ("No “running late”", 2.4, 1080, -0.03)]


def sc_hook(ctx, t, lt, R):
    """Three beats (guide section 12: a change every 3-5 s): message flood + the reveal, 'imagine a whole day', then it all disappears."""
    V = R.V
    beat = 0 if t < V['l1'] - 0.1 else (1 if t < V['l2'] - 0.1 else 2)
    warm_bg(ctx, t, ('wall', 'night', 'paper')[beat])
    z = 1.0 + 0.04 * ease_io(ss(V['l1'] - 0.1, V['l1'] + 0.5, t)) - 0.16 * ease_io(ss(V['l2'] - 0.1, V['l2'] + 0.5, t))
    ctx.save(); ctx.translate(540, 820); ctx.scale(z, z); ctx.translate(-540, -820)
    phone(ctx, 540, 820, 600, 980, "Messages")
    gone = ss(V['l2'] + 0.1, R.end('l2') - 0.6, t)            # messages vanish during line 2
    for i, (m, side) in enumerate(HOOK_MSGS):
        appear = 0.0 if i < 2 else 0.25 + i * 0.32               # first two on screen from frame 0
        vanish_at = i / len(HOOK_MSGS)
        a = (1.0 if appear == 0 else pop(t, appear, 0.25)) * (1 - ss(vanish_at - 0.02, vanish_at + 0.1, gone))
        if a <= 0.02: continue
        y = 440 + i * 108
        if side == 'r': say(ctx, 800, y, min(a, 1.0), m, TEAL, (1, 1, 1), 'r', size=36)
        else: say(ctx, 280, y, min(a, 1.0), m, hx('#E8DFCC'), INK, 'l', size=36)
    ctx.restore()
    if beat == 0:
        k = pop(t, V['l0'] + HOOK_MERRY_AT, 0.4)                    # the reveal lands on "Merry Christmas"
        if k > 0.02:
            col(ctx, (0, 0, 0), 0.35 * min(k, 1)); ctx.rectangle(0, 0, W, H); ctx.fill()      # dim the busy phone
            ctx.save(); ctx.translate(540, 820); S(ctx, 0.6 + 0.4 * min(k, 1.15)); ctx.rotate(-0.03)
            bw = text_w(ctx, "Merry Christmas", SANS, 84, True) + 68
            say(ctx, -bw / 2, -74, min(k, 1.0), "Merry Christmas", TEAL, (1, 1, 1), 'l', size=84)
            ctx.restore()
            chip(ctx, 540, 1010, "2 words · 15 characters", 44, GOLD, INK, pop(t, V['l0'] + HOOK_MERRY_AT + 0.5, 0.3))
        chip(ctx, 540, 270, "The first text ever:", 46, GOLD, INK, 1.0)
    elif beat == 1:
        chip(ctx, 540, 245, "Imagine…", 50, CREAM, INK, pop(t, V['l1'] + 0.05, 0.3))
        stamp(ctx, t, V['l1'] + 0.95, 540, 760, "ONE WHOLE DAY", "without sending a single text", fill=GOLD, ink=INK, size=78, w=800, rot=-0.04)
    else:
        for (s, dt, y, rot) in NO_LINES:
            stamp(ctx, t, V['l2'] + dt + 0.05, 540, y, s, fill=TERRA, ink=CREAM, size=64, w=760, rot=rot)
    _flash(ctx, t, V['l1'] - 0.1); _flash(ctx, t, V['l2'] - 0.1)


def envelope(ctx, x, y, s=1.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -70, -46, 140, 92, 14); col(ctx, CREAM, a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(6); ctx.stroke()
    ctx.move_to(-62, -36); ctx.line_to(0, 14); ctx.line_to(62, -36); col(ctx, INK, a); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()


def sc_pc(ctx, t, lt, R):
    """Four beats: the office PC, Neil Papworth walks up, types the message, sends it to a mobile phone (then blinks at it)."""
    V = R.V; v = V['l4']
    warm_bg(ctx, t, 'wall')
    chip(ctx, 540, 270, "England · December 3, 1992", 46, PAPER, SEPIA_INK, pop(lt, 0.15, 0.35), outline=SEPIA_INK)
    rrect(ctx, 60, 1040, 660, 36, 10); col(ctx, hx('#8A5A36')); ctx.fill()                      # desk
    for dx in (90, 660): ctx.rectangle(dx, 1076, 26, 124); col(ctx, hx('#6E4528')); ctx.fill()
    typed = MSG[:int(len(MSG) * ss(v + 5.5, v + 6.9, t))]
    crt_pc(ctx, 380, 600, 0.75, t, typed, caret=t < v + 7.0)
    tag = pop(t, v + 0.9, 0.3) * (1 - ss(v + 2.1, v + 2.3, t))
    if tag > 0: chip(ctx, 390, 1140, "1992 office computer", 44, GOLD, INK, tag)
    k = ss(v + 7.05, v + 8.3, t)                                         # sent: the message leaves for the phone
    a = pop(t, v + 2.3, 0.3)
    if a > 0:
        typing = v + 5.3 <= t < v + 6.95
        if k > 0: lk, mo, br = (0.6 - 1.6 * 0, -1.0), 'o' if k < 0.6 else 'smile', 1.0
        elif typing: lk, mo, br = (-1.0, 0.3), 'flat', 0.0
        elif t > v + 5.0: lk, mo, br = (-1.0, 0.2), 'smile', 0.0
        else: lk, mo, br = (-0.3, 0.0), 'smile', 0.3
        people.person(ctx, 862, 1200, 1.12 * min(a, 1.0), people.NEIL, t, pose='wave' if t < v + 4.6 else ('type' if t >= v + 5.0 else 'stand'),
                      look=lk, mouth=mo, brow=br, blinks=(v + 3.4, v + 8.0, v + 8.35), seed=0.4, face_dir=-1 if t >= v + 5.0 else 0)
        n = pop(t, v + 2.9, 0.3) * (1 - ss(v + 5.0, v + 5.25, t))
        if n > 0.02:
            ctx.save(); ctx.translate(390, 1160); S(ctx, min(n, 1.1)); ctx.rotate(-0.03)
            rrect(ctx, -300, -80, 600, 160, 22); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
            text(ctx, "Neil Papworth", 0, -8, TITLE, 58, INK, align='c')
            text(ctx, "22 · software engineer", 0, 48, SANS, 34, TERRA, align='c', bold=True)
            ctx.restore()
        label(ctx, "Drawn, not a photo", 850, 1240, min(a, 1.0), size=24)
    if k > 0:
        x0, y0, x1, y1 = 380, 470, 1180, 300
        ex = lerp(x0, x1, ease_io(k)); ey = lerp(y0, y1, ease_io(k)) - 130 * math.sin(math.pi * k)
        ctx.move_to(x0, y0); ctx.curve_to(x0 + 150, y0 - 220, ex - 120, ey - 40, ex, ey)
        col(ctx, GOLD_HI, 0.9); ctx.set_line_width(7); ctx.set_dash([16, 12]); ctx.stroke(); ctx.set_dash([])
        envelope(ctx, ex, ey, 1.1)
        chip(ctx, 390, 1150, "SENT → to a mobile phone", 42, GOLD, INK, pop(t, v + 7.3, 0.3))
    label(ctx, "Dramatization", 540, 1292, 0.85, size=24)


def sc_orbitel(ctx, t, lt, R):
    V = R.V
    navy(ctx, t, 'spot')
    n = int(len(MSG) * ss(V['l5'] + 0.9, V['l5'] + 1.9, t))
    orbitel(ctx, 540, 700, 1.25, t, MSG[:n], glow=ss(V['l5'] + 0.6, V['l5'] + 1.0, t))
    chip(ctx, 540, 1070, "The phone: an Orbitel 901", 40, PAPER, INK, pop(lt, 0.2, 0.3))
    s_ = pop(t, V['l5'] + 2.0, 0.35)
    if s_ > 0:
        chip(ctx, 540, 1200, "15 characters", 60, GOLD, INK, s_)
    chip(ctx, 540, 290, "Message received", 46, CREAM, INK, pop(t, V['l5'] + 0.6, 0.35))


def sc_noreply(ctx, t, lt, R):
    """No reply: the phone can only receive. Neil waits, then a slow double blink."""
    V = R.V; v = V['l6']
    navy(ctx, t, 'spot')
    orbitel(ctx, 600, 560, 0.95, t, MSG, glow=0.3)
    a = ss(v + 1.6, v + 1.9, t)
    if a > 0:
        rrect(ctx, 470, 880, 440, 120, 30); col(ctx, CREAM, a); ctx.fill()
        text(ctx, "Reply", 610, 958, SANS, 52, INK, a, align='c', bold=True)
        k = ss(v + 2.3, v + 2.6, t)
        if k > 0:
            ctx.move_to(770, 900); ctx.line_to(870, 980); ctx.move_to(870, 900); ctx.line_to(770, 980)
            col(ctx, TERRA, k); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    crossed = t > v + 2.4
    ctx.save(); ctx.rectangle(0, 0, W, 1300); ctx.clip()                       # medium shot so the blink reads on a phone
    people.person(ctx, 250, 1640, 1.5 * min(pop(lt, 0.15, 0.3), 1.0), people.NEIL, t, pose='stand', look=(1.0, -0.6) if not crossed else (0.0, 0.0),
                  mouth='smile' if not crossed else 'flat', brow=0.4 if not crossed else -0.2, blinks=(v + 2.75, v + 3.05), seed=1.9, face_dir=1 if not crossed else 0)
    ctx.restore()
    label(ctx, "Neil (drawn)", 250, 872, 0.85 * min(pop(lt, 0.3, 0.3), 1.0), size=24)
    label(ctx, "Richard Jarvis, Vodafone: phones could only receive texts", 540, 290, ss(lt, lt + 0.3, 1.0), size=28)


def sc_limit(ctx, t, lt, R):
    V = R.V; v = V['l7']
    cream(ctx, t)
    s_ = pop(t, v + 1.2, 0.35)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 360); S(ctx, s_)
        text(ctx, "SMS", 0, 30, TITLE, 150, TEAL, align='c'); ctx.restore()
    chip(ctx, 540, 490, "Short Message Service", 44, TEAL, (1, 1, 1), pop(t, v + 1.7, 0.35), outline=None)
    k = ss(v + 2.6, v + 4.5, t)
    n = int(160 * ease_io(k))
    a = ss(v + 2.3, v + 2.6, t)
    if a > 0:
        rrect(ctx, 110, 640, 860, 130, 65); col(ctx, hx('#D8CCB2'), a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(6); ctx.stroke()
        if k > 0:
            rrect(ctx, 122, 652, max(106, 836 * ease_io(k)), 106, 53); col(ctx, TERRA if n >= 160 else TEAL); ctx.fill()
        text(ctx, f"{n} / 160", 540, 960, TITLE, 170, INK, a, align='c')
        text(ctx, "characters", 540, 1050, SANS, 54, INK, 0.75 * a, align='c', bold=True)
    stamp(ctx, t, v + 4.6, 760, 1170, "THAT'S ALL!", fill=TERRA, ink=CREAM, size=54, w=420, rot=-0.08)
    label(ctx, "Standard GSM text limit", 330, 1180, ss(v + 3.2, v + 3.5, t), size=28)


def sc_keypad(ctx, t, lt, R):
    """Multi-tap: 4-4 = H, 4-4-4 = I."""
    V = R.V
    navy(ctx, t, 'night')
    taps = [("4", "G"), ("4", "H"), ("4", "G"), ("4", "H"), ("4", "I")]
    t0 = V['l8'] + 0.8; step = 0.42
    i = int((t - t0) / step) if t >= t0 else -1
    lit = taps[i][0] if 0 <= i < len(taps) and ((t - t0) % step) < 0.25 else None
    word = ""
    if i >= 1: word = "H"
    if i >= 2: word = "H" + (taps[min(i, 4)][1] if i < 4 else "")
    if i >= 4: word = "HI"
    if 2 <= i < 4: word = "H" + ("G" if i == 2 else "H")
    rrect(ctx, 240, 300, 600, 170, 20); col(ctx, LCD); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    text(ctx, word + ("_" if (t % 0.8) < 0.45 else ""), 290, 420, MONO, 90, LCD_INK, bold=True)
    keypad(ctx, 540, 640, 1.1, lit)
    cnt = min(5, i + 1) if i >= 0 else 0
    if cnt > 0: chip(ctx, 540, 1180, f"{cnt} presses" if cnt < 5 else "5 presses for “HI”", 48, GOLD, INK, 1.0)


def sc_abbrev(ctx, t, lt, R):
    V = R.V
    cream(ctx, t)
    candybar(ctx, 540, 760, 1.05, ("gotta go", "TTYL :)"))
    for i, (w, x, y, rot) in enumerate((("LOL", 230, 430, -0.12), ("BRB", 850, 560, 0.1), ("TTYL", 240, 1060, 0.08))):
        tt = {0: V['l9'] + 2.4, 1: V['l9'] + 2.9, 2: V['l9'] + 3.5}[i]
        s_ = pop(t, tt, 0.35)
        if s_ <= 0: continue
        ctx.save(); ctx.translate(x, y); S(ctx, s_); ctx.rotate(rot)
        chip(ctx, 0, 0, w, 64, [GOLD, TEAL, TERRA][i], INK if i == 0 else (1, 1, 1), 1.0)
        ctx.restore()
    chip(ctx, 540, 1215, "early-2000s phone (drawn)", 34, PAPER, INK, pop(lt, 0.3, 0.3))


def sc_mms(ctx, t, lt, R):
    V = R.V
    navy(ctx, t, 'wall')
    flip(ctx, 360, 760, 1.0, t)
    chip(ctx, 540, 290, "MMS", 64, GOLD, INK, pop(t, V['l10'] + 1.6, 0.35))
    for i, (lab, tt) in enumerate((("pictures", 3.2), ("audio", 4.0), ("videos", 4.6))):
        s_ = pop(t, V['l10'] + tt, 0.3)
        if s_ <= 0: continue
        y = 520 + i * 200
        ctx.save(); ctx.translate(760, y); S(ctx, s_)
        rrect(ctx, -170, -70, 340, 140, 24); col(ctx, CREAM); ctx.fill()
        if i == 0:
            rrect(ctx, -150, -45, 90, 70, 8); col(ctx, TEAL); ctx.fill(); circle(ctx, -85, -25, 10); col(ctx, GOLD); ctx.fill()
        elif i == 1:
            for k in range(5):
                hh = 20 + 30 * abs(math.sin(t * 6 + k)); ctx.move_to(-140 + k * 18, -hh / 2); ctx.line_to(-140 + k * 18, hh / 2)
            col(ctx, TEAL); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        else:
            rrect(ctx, -150, -40, 90, 70, 8); col(ctx, TERRA); ctx.fill(); poly(ctx, [(-120, -20), (-120, 15), (-85, -2)]); col(ctx, CREAM); ctx.fill()
        text(ctx, lab, 60, 14, SANS, 40, INK, align='c', bold=True)
        ctx.restore()


def sc_smart(ctx, t, lt, R):
    V = R.V
    warm_bg(ctx, t, 'spot')
    phone(ctx, 540, 800, 600, 980, "Family group")
    items = [("Look who's walking!", 'l', 0.4), ("photo", 'l', 1.0), ("OMG so cute", 'r', 1.6), ("smiles", 'r', 2.2), ("Video call later?", 'l', 2.8)]
    for i, (m, side, tt) in enumerate(items):
        s_ = pop(t, V['l11'] + tt, 0.3)
        if s_ <= 0: continue
        y = 420 + i * 150
        if m == "photo":
            ctx.save(); ctx.translate(290, y); S(ctx, s_)
            rrect(ctx, 0, 0, 300, 130, 18); col(ctx, hx('#9CC7C3')); ctx.fill()
            poly(ctx, [(20, 120), (100, 40), (170, 100), (220, 60), (290, 120)]); col(ctx, TEAL); ctx.fill(); ctx.restore()
        elif m == "smiles":
            for k in range(3): smiley(ctx, 650 + k * 70, y + 50, 28 * s_)
        else:
            say(ctx, 800 if side == 'r' else 280, y, s_, m, TEAL if side == 'r' else hx('#E8DFCC'), (1, 1, 1) if side == 'r' else INK, side, size=36)
    label(ctx, "Fictional messages", 540, 1250, 0.8, size=26)


def sc_globe(ctx, t, lt, R):
    """Real coastlines (Natural Earth) on a slowly turning globe; a message flies New York -> Lagos along the great circle."""
    V = R.V
    navy(ctx, t, 'night')
    cx, cy, r = 540, 760, 340
    lon0 = lerp(-55, -20, ss(R.SC['globe'], R.SC['uses'], t)); lat0 = 18
    geo.globe(ctx, cx, cy, r, lon0, lat0)
    A, B = (40.7, -74.0, "New York"), (6.5, 3.4, "Lagos")
    path = geo.great_circle(A[0], A[1], B[0], B[1], 60)
    k = ss(V['l12'] + 1.8, V['l12'] + 3.4, t)
    pts = []
    for i, (la, lo) in enumerate(path):
        x, y, vis = geo.project(la, lo, cx, cy, r, lon0, lat0)
        f = i / (len(path) - 1); lift = 1 + 0.22 * math.sin(math.pi * f)
        pts.append((cx + (x - cx) * lift, cy + (y - cy) * lift))
    if k > 0:
        m = max(2, int(len(pts) * k))
        ctx.move_to(*pts[0])
        for q in pts[1:m]: ctx.line_to(*q)
        col(ctx, GOLD_HI, 0.9); ctx.set_line_width(6); ctx.set_dash([14, 10]); ctx.stroke(); ctx.set_dash([])
        px, py = pts[m - 1]
        if k < 0.9:
            rrect(ctx, px - 46, py - 32, 92, 64, 18); col(ctx, CREAM); ctx.fill()
            poly(ctx, [(px - 28, py + 6), (px, py - 14), (px + 28, py + 6)]); col(ctx, INK); ctx.fill()
    for j, (la, lo, name) in enumerate((A, B)):
        x, y, vis = geo.project(la, lo, cx, cy, r, lon0, lat0)
        if not vis: continue
        pulse = (t * 1.2 + j * 0.5) % 1
        circle(ctx, x, y, 10 + 30 * pulse); col(ctx, GOLD_HI, 0.6 * (1 - pulse)); ctx.set_line_width(4); ctx.stroke()
        circle(ctx, x, y, 11); col(ctx, GOLD_HI); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(3); ctx.stroke()
        label(ctx, name, x, y - 42, 1.0, size=28)
    chip(ctx, 540, 290, "In seconds", 54, GOLD, INK, pop(t, V['l12'] + 3.4, 0.35))
    label(ctx, "Coastlines: Natural Earth", 540, 1170, 0.7, size=22)


def sc_uses(ctx, t, lt, R):
    V = R.V
    cream(ctx, t)
    cards = [("Your order has shipped!", "Business", 0.2), ("Reminder: appointment Tue 10am", "Doctor's office", 2.5), ("Miss you! Call Sunday?", "Family abroad", 4.4)]
    for i, (m, who, tt) in enumerate(cards):
        s_ = pop(t, V['l13'] + tt, 0.35)
        if s_ <= 0: continue
        y = 420 + i * 260
        ctx.save(); ctx.translate(540, y); S(ctx, s_)
        rrect(ctx, -410, -95, 820, 190, 30); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        text(ctx, who, -370, -30, SANS, 32, TERRA, bold=True)
        text(ctx, m, -370, 40, SANS, 40, INK, bold=True)
        ctx.restore()
    label(ctx, "Fictional messages", 600, 1250, 0.8, size=26)


def sc_changed(ctx, t, lt, R):
    V = R.V; v = V['l14']
    warm_bg(ctx, t, 'wall')
    words = [("how we communicate", 3.0), ("how we work", 4.15), ("our relationships", 5.4)]
    s_ = pop(t, v + 0.2, 0.35)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 330); S(ctx, s_)
        text(ctx, "Texting changed…", 0, 20, TITLE, 84, CREAM, align='c'); ctx.restore()
    pa = pop(t, v + 0.5, 0.3) * (1 - ss(v + 2.75, v + 3.0, t))            # beat 1: "not just our phones"
    if pa > 0.02:
        ctx.save(); ctx.translate(540, 800); S(ctx, min(pa, 1.0) * 0.85); ctx.rotate(0.05)
        candybar(ctx, 0, 0, 1.0, ("1 new", "message"))
        ctx.restore()
        chip(ctx, 540, 1180, "not just our phones…", 50, GOLD, INK, pop(t, v + 1.4, 0.3) * (1 - ss(v + 2.75, v + 3.0, t)))
    for i, (w, tt) in enumerate(words):
        ctx.save(); ctx.translate(540, 560 + i * 220); ctx.rotate((-0.03, 0.025, -0.02)[i])
        chip(ctx, 0, 0, w, 64, [GOLD, CREAM, TERRA][i], INK if i < 2 else CREAM, pop(t, v + tt, 0.35))
        ctx.restore()


def sc_anniv(ctx, t, lt, R):
    V = R.V
    navy(ctx, t, 'spot')
    orbitel(ctx, 540, 640, 1.0, t, MSG, glow=0.5 + 0.2 * math.sin(t * 3))
    stamp(ctx, t, V['l15'] + 1.6, 540, 1010, "DEC 3, 1992", fill=GOLD, ink=INK, size=86, w=620, rot=-0.04)
    chip(ctx, 540, 1190, "3 weeks before Christmas", 54, TERRA, CREAM, pop(t, V['l15'] + 2.8, 0.35))


def sc_end(ctx, t, lt, R):
    """Tagline card only. No Ama here: she appears only in the opening clip and the sign-off (Ricardo's rule, guide section 12)."""
    V = R.V
    cream(ctx, t)
    b = pop(lt, 0.1, 0.3)
    if b > 0:
        bw = text_w(ctx, MSG, SANS, 60, True) + 68
        ctx.save(); ctx.translate(540, 470); S(ctx, min(b, 1.1)); ctx.rotate(0.03)
        say(ctx, -bw / 2, -62, 1.0, MSG, TEAL, (1, 1, 1), 'l', size=60)
        ctx.restore()
    s_ = pop(t, V['l16'] + 0.1, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 840); S(ctx, s_ * 1.12); ctx.rotate(-0.03)
        rrect(ctx, -430, -90, 860, 200, 30); col(ctx, (0, 0, 0), 0.25); ctx.fill()
        rrect(ctx, -430, -100, 860, 200, 30); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "Everything has", 0, -10, TITLE, 64, INK, align='c')
        text(ctx, "a backstory.", 0, 64, TITLE, 64, TERRA, align='c')
        ctx.restore()


SCENES = {"hook": sc_hook, "pc": sc_pc, "orbitel": sc_orbitel, "noreply": sc_noreply, "limit": sc_limit, "keypad": sc_keypad,
          "abbrev": sc_abbrev, "mms": sc_mms, "smart": sc_smart, "globe": sc_globe, "uses": sc_uses, "changed": sc_changed,
          "anniv": sc_anniv, "end": sc_end}


def DIPS(R):
    return [(R.end('l6') + 0.05, R.V['l7'] - 0.05)]


def sfx(R, X):
    V = R.V
    for i in range(8): X.add(X.blip(1100 + 80 * (i % 3), .06), 0.25 + i * 0.32, .05)            # message pings
    X.add(X.thump(240, .12), V['l0'] + HOOK_MERRY_AT, .25)
    X.add(X.whoosh(.5), V['l1'] - 0.2, .2)
    X.add(X.thump(90, .3), V['l1'] + 0.95, .3)
    X.add(X.whoosh(.5), V['l2'] - 0.2, .2)
    for s_, dt, y_, r_ in NO_LINES: X.add(X.thump(110, .25), V['l2'] + dt + 0.05, .28)
    X.add(X.whoosh(.6), R.SC['title'] - 0.2, .25)
    X.typing(V['l4'] + 5.5, V['l4'] + 6.9, 11, .09)
    X.add(X.whoosh(1.0), V['l4'] + 7.05, .25)
    for k, m in enumerate((79, 84)): X.add(X.bell(X.midi(m), .8), V['l5'] + 0.6 + k * .1, .06)        # message received
    X.add(X.thump(240, .12), V['l5'] + 2.0, .2)
    X.add(X.thump(70, .3), V['l6'] + 2.3, .3)
    X.add(X.thump(90, .3), V['l7'] + 4.6, .3)
    for i in range(5): X.add(X.click(.03, 1200, 6000, 200), V['l8'] + 0.8 + i * 0.42, .15)          # key presses
    for i in range(3): X.add(X.thump(220, .1), V['l9'] + 2.4 + i * 0.5, .2)
    X.add(X.click(.05, 2000, 8000, 80), V['l10'] + 1.2, .15)                                         # camera click
    for i in range(5): X.add(X.blip(1000 + 120 * (i % 2), .06), V['l11'] + 0.4 + i * 0.6, .05)
    X.add(X.whoosh(1.2), V['l12'] + 2.0, .2)
    for i in range(3): X.add(X.blip(900, .06), V['l13'] + [0.2, 2.5, 4.4][i], .06)
    for i in range(3): X.add(X.thump(220, .1), V['l14'] + [3.0, 4.15, 5.4][i], .2)
    X.add(X.thump(90, .35), V['l15'] + 2.7, .4)
    for k, m in enumerate((74, 78, 81, 86)): X.add(X.bell(X.midi(m), 1.2), R.LT + .05 + k * .1, .035)
