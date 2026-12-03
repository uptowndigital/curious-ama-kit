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
    text(ctx, "ORBITEL 901 (drawn)", 0, 200, SANS, 26, CREAM, 0.6, align='c', bold=True)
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


def sc_hook(ctx, t, lt, R):
    """Modern phone floods with messages, then everything disappears (storyboard 0-6 s)."""
    V = R.V
    E.brand_bg(ctx, t)
    phone(ctx, 540, 820, 600, 980, "Messages")
    gone = ss(V['l2'] + 0.2, R.end('l2') - 0.2, t)            # messages vanish during line 2
    for i, (m, side) in enumerate(HOOK_MSGS):
        appear = 0.0 if i < 2 else 0.25 + i * 0.32               # first two on screen from frame 0
        vanish_at = i / len(HOOK_MSGS)
        a = (1.0 if appear == 0 else pop(t, appear, 0.25)) * (1 - ss(vanish_at - 0.02, vanish_at + 0.1, gone))
        if a <= 0.02: continue
        y = 440 + i * 108
        if side == 'r': say(ctx, 800, y, min(a, 1.0), m, TEAL, (1, 1, 1), 'r', size=36)
        else: say(ctx, 280, y, min(a, 1.0), m, hx('#E8DFCC'), INK, 'l', size=36)
    if gone > 0.95:
        text(ctx, "No messages", 540, 840, SANS, 44, INK, 0.5 * ss(0.95, 1.0, gone), align='c', bold=True)
    out = 1.0 - ss(V['l1'], V['l1'] + 0.3, t)
    k = pop(t, V['l0'] + HOOK_MERRY_AT, 0.4) * out                  # the reveal lands on "Merry Christmas"
    if k > 0.02:
        col(ctx, (0, 0, 0), 0.35 * k); ctx.rectangle(0, 0, W, H); ctx.fill()      # dim the busy phone
        ctx.save(); ctx.translate(540, 820); S(ctx, 0.6 + 0.4 * min(k, 1.15)); ctx.rotate(-0.03)
        bw = text_w(ctx, "Merry Christmas", SANS, 84, True) + 68
        say(ctx, -bw / 2, -74, min(k, 1.0), "Merry Christmas", TEAL, (1, 1, 1), 'l', size=84)
        ctx.restore()
    chip(ctx, 540, 270, "The first text ever:", 46, GOLD, INK, out)


def sc_pc(ctx, t, lt, R):
    V = R.V
    warm_bg(ctx, t, 'wall')
    chip(ctx, 540, 270, "England · December 3, 1992", 46, PAPER, SEPIA_INK, pop(lt, 0.15, 0.35), outline=SEPIA_INK)
    typed = MSG[:int(len(MSG) * ss(V['l4'] + 4.0, R.end('l4') - 0.6, t))]
    z = 1 + 0.35 * ease_io(ss(V['l4'] + 3.4, V['l4'] + 4.2, t))          # push in on the screen when typing starts
    ctx.save(); ctx.translate(560, 560); ctx.scale(z, z); ctx.translate(-560, -560)
    crt_pc(ctx, 560, 640, 0.7, t, typed)
    ctx.restore()
    tag = pop(t, V['l4'] + 1.0, 0.3) * (1 - ss(V['l4'] + 3.2, V['l4'] + 3.5, t))
    if tag > 0: chip(ctx, 560, 1130, "1992 office computer", 40, GOLD, INK, tag)
    a = ss(V['l4'] + 2.0, V['l4'] + 2.4, t) * (1 - ss(V['l4'] + 3.2, V['l4'] + 3.5, t))
    if a > 0:
        stick(ctx, 860, 1150, 0.8, pose=dict(ll1=0.12, rl1=-0.12, ll2=0, rl2=0, la1=-0.9, la2=-0.6, ra1=0.3, ra2=0.2, tilt=-0.05), t=t,
              accent=hx('#5A6E8C'), hair='short', look=(-10, 4), mouth='smile', ink=SEPIA_INK, head_fill=hx('#F4E7CB'))
        label(ctx, "Neil Papworth, 22 (drawn)", 800, 1255, a, size=28)
    label(ctx, "Dramatization", 540, 1290, 0.85, size=26)


def sc_orbitel(ctx, t, lt, R):
    V = R.V
    navy(ctx, t, 'spot')
    n = int(len(MSG) * ss(V['l5'] + 0.9, V['l5'] + 1.9, t))
    orbitel(ctx, 540, 720, 1.25, t, MSG[:n], glow=ss(V['l5'] + 0.6, V['l5'] + 1.0, t))
    s_ = pop(t, V['l5'] + 2.0, 0.35)
    if s_ > 0:
        chip(ctx, 620, 1110, "15 characters", 56, GOLD, INK, s_)
    chip(ctx, 540, 290, "Message received", 46, CREAM, INK, pop(t, V['l5'] + 0.6, 0.35))


def sc_noreply(ctx, t, lt, R):
    V = R.V
    navy(ctx, t, 'spot')
    orbitel(ctx, 540, 700, 1.1, t, MSG, glow=0.3)
    a = ss(V['l6'] + 1.6, V['l6'] + 1.9, t)
    if a > 0:
        rrect(ctx, 400, 980, 480, 120, 30); col(ctx, CREAM, a); ctx.fill()
        text(ctx, "Reply", 570, 1058, SANS, 52, INK, a, align='c', bold=True)
        k = ss(V['l6'] + 2.3, V['l6'] + 2.6, t)
        if k > 0:
            ctx.move_to(740, 1000); ctx.line_to(840, 1080); ctx.move_to(840, 1000); ctx.line_to(740, 1080)
            col(ctx, TERRA, k); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    label(ctx, "Richard Jarvis, Vodafone: phones could only receive texts", 540, 290, ss(lt, lt + 0.3, 1.0), size=28)


def sc_limit(ctx, t, lt, R):
    V = R.V
    cream(ctx, t)
    chip(ctx, 540, 290, "SMS = Short Message Service", 44, TEAL, (1, 1, 1), pop(lt, 0.15, 0.35), outline=None)
    k = ss(V['l7'] + 1.5, R.end('l7') - 0.2, t)
    n = int(160 * ease_io(k))
    rrect(ctx, 140, 640, 800, 90, 45); col(ctx, hx('#D8CCB2')); ctx.fill()
    if k > 0:
        rrect(ctx, 140, 640, max(90, 800 * k), 90, 45); col(ctx, TERRA if n >= 160 else TEAL); ctx.fill()
    text(ctx, f"{n} / 160", 540, 880, TITLE, 120, INK, align='c')
    text(ctx, "characters", 540, 960, SANS, 44, INK, 0.7, align='c', bold=True)
    label(ctx, "Standard GSM text limit", 600, 1100, ss(V['l7'] + 2.0, V['l7'] + 2.3, t), size=28)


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
    label(ctx, "Generic phone (drawn)", 540, 1240, 0.8, size=26)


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
    E.brand_bg(ctx, t)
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
    V = R.V
    E.brand_bg(ctx, t)
    words = [("how we communicate", 3.0), ("how we work", 4.3), ("our relationships", 5.4)]
    s_ = pop(t, V['l14'] + 0.3, 0.35)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 330); S(ctx, s_)
        text(ctx, "Texting changed…", 0, 20, TITLE, 76, CREAM, align='c'); ctx.restore()
    for i, (w, tt) in enumerate(words):
        chip(ctx, 540, 540 + i * 200, w, 54, [GOLD, CREAM, TERRA][i], INK if i < 2 else CREAM, pop(t, V['l14'] + tt, 0.35))


def sc_anniv(ctx, t, lt, R):
    V = R.V
    navy(ctx, t, 'spot')
    orbitel(ctx, 540, 640, 1.0, t, MSG, glow=0.5 + 0.2 * math.sin(t * 3))
    stamp(ctx, t, V['l15'] + 1.6, 540, 1010, "DEC 3, 1992", fill=GOLD, ink=INK, size=86, w=620, rot=-0.04)
    chip(ctx, 540, 1190, "3 weeks before Christmas", 54, TERRA, CREAM, pop(t, V['l15'] + 2.8, 0.35))


def sc_end(ctx, t, lt, R):
    V = R.V
    E.brand_bg(ctx, t)
    ama(ctx, t, R.SC['end'] + 0.05, 600, H + 40, 1100)
    s_ = pop(t, V['l16'] + 0.1, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 470); S(ctx, s_); ctx.rotate(-0.03)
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
    X.add(X.whoosh(.8), V['l2'] + 0.4, .2)
    X.add(X.whoosh(.6), R.SC['title'] - 0.2, .25)
    X.typing(V['l4'] + 4.0, R.end('l4') - 0.6, 10, .09)
    for k, m in enumerate((79, 84)): X.add(X.bell(X.midi(m), .8), V['l5'] + 0.6 + k * .1, .06)        # message received
    X.add(X.thump(240, .12), V['l5'] + 2.0, .2)
    X.add(X.thump(70, .3), V['l6'] + 2.3, .3)
    for i in range(5): X.add(X.click(.03, 1200, 6000, 200), V['l8'] + 0.8 + i * 0.42, .15)          # key presses
    for i in range(3): X.add(X.thump(220, .1), V['l9'] + 2.4 + i * 0.5, .2)
    X.add(X.click(.05, 2000, 8000, 80), V['l10'] + 1.2, .15)                                         # camera click
    for i in range(5): X.add(X.blip(1000 + 120 * (i % 2), .06), V['l11'] + 0.4 + i * 0.6, .05)
    X.add(X.whoosh(1.2), V['l12'] + 2.0, .2)
    for i in range(3): X.add(X.blip(900, .06), V['l13'] + [0.2, 2.5, 4.4][i], .06)
    for i in range(3): X.add(X.thump(220, .1), V['l14'] + [3.0, 4.3, 5.4][i], .2)
    X.add(X.thump(90, .35), V['l15'] + 2.7, .4)
    for k, m in enumerate((74, 78, 81, 86)): X.add(X.bell(X.midi(m), 1.2), R.LT + .05 + k * .1, .035)
