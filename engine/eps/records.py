"""Curious Ama · "How We Went From Records to Spotify". Approved brief 2026-12-04_How_We_Went_From_Records_to_Spotify.md.
Voice at natural speed (no atempo), per Ricardo's Dec 2026 rule."""
import math, random, os
import cairo
from gfx import *
import pilot as P
import episode as E
import series
from pilot import text, text_w, font, pop, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI, TERRA, TEAL, SANS, TITLE, HAND, MONO, SEPIA_INK
from series import chip, wrap, stamp, label, S, W, H, warm_bg, FPS
from eps.eliza import phone, say
import people

SLUG = 'CuriousAma_Ep_RecordsToSpotify'
TITLE_LINES = [("How We Went", 'ink'), ("From Records", 'ink'), ("to Spotify", 'terra')]
CAPTION_STYLE = 'wordpop'
KEYWORDS = {"spotify", "most-played", "replay", "1877", "music", "edison", "phonograph", "record", "reproduce", "records", "homes", "1921",
            "pace", "swan", "black-owned", "cassette", "mixtapes", "1979", "walkman", "cds", "mp3", "thousands", "2008", "own",
            "stream", "wrapped", "stories", "150", "cylinder", "millions", "first", "streaming", "backstory"}
QUESTION = "What was the first way you listened to music: records, cassettes, CDs or streaming?"
SO_GAP = 0.8
HIST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'history')
WALKMAN = os.path.join(HIST, 'walkman-tps-l2-joho345-pd.jpg')
IPOD = os.path.join(HIST, 'ipod-1g-lightmatter-ccby25.png')

LINES = [
    ("l0", "Spotify just revealed your most-played songs of the year.", 0.1, "hook"),
    ("l1", "But imagine living in a world where you couldn't even replay your favorite song!", 0.35, "noreplay"),
    ("l2", "Before 1877, if you wanted to hear music, you generally needed someone to perform it.", 0.9, "tlive"),
    ("l3", "Then Thomas Edison introduced the phonograph, a machine that could record and reproduce sound.", 0.35, "phono"),
    ("l4", "Records eventually brought music into millions of homes.", 0.3, "homes"),
    ("l5", "And in 1921, Harry Pace founded Black Swan Records, a pioneering Black-owned record label that helped bring Black artists to wider audiences.", 0.35, "swan"),
    ("l6", "Then came cassette tapes, which allowed people to create personalized mixtapes for their friends.", 0.35, "cassette"),
    ("l7", "In 1979, the Sony Walkman made listening to music on the go more popular than ever.", 0.3, "walkman"),
    ("l8", "CDs brought digital sound to our homes, and MP3 players eventually allowed us to carry thousands of songs in our pockets.", 0.3, "cd"),
    ("l9", "But in 2008, Spotify launched with a different idea.", 0.45, "launch"),
    ("l10", "What if you didn't need to own your music at all?", 0.25, "own"),
    ("l11", "Instead of buying individual albums, listeners could stream music from an enormous online library.", 0.7, "stream"),
    ("l12", "Today, Spotify Wrapped even turns our listening habits into personalized stories about our year.", 0.35, "wrapped"),
    ("l13", "In less than 150 years, we went from recording sound on a cylinder to having millions of songs at our fingertips.", 0.4, "formats"),
    ("l14", "So, what was the first way you listened to your favorite music?", 0.45, "question"),
    ("l15", "Records, cassettes, CDs or streaming?", 0.2, None),
    ("l16", "Everything has a backstory.", 0.9, "end"),
]
SEGMAP = {f"l{i}": [i, i] for i in range(17)}

SPOKEN = {"1877": "eighteen seventy seven", "1921": "nineteen twenty one", "1979": "nineteen seventy nine", "2008": "two thousand eight",
          "150": "one hundred fifty", "mp3": "m p three"}


def wt(R, key, word, occ=0):
    """Approximate start time of `word` inside line `key` (spoken-character share)."""
    words = R.TEXT[key].split()
    sp = [SPOKEN.get(w.lower().strip('.,!?'), w) for w in words]
    tot = sum(len(s) + 1 for s in sp); acc = 0; n = 0
    for w, s in zip(words, sp):
        if w.lower().strip('.,!?:;') == word.lower():
            if n == occ: return R.V[key] + R.DUR[key] * acc / tot
            n += 1
        acc += len(s) + 1
    raise KeyError(word)


# ---------------------------------------------------------------- palette
VINYL, VINYL_HI = hx('#17151A'), hx('#3A3640')
SPOT_GREEN = hx('#3BD16F')
PLUM = hx('#2A1E3C')
BRASS, BRASS_D = hx('#C9A04A'), hx('#8C6A2A')
IRON = hx('#2B2B2E')


def _img(path, cache={}):
    if path not in cache:
        from PIL import Image
        import numpy as np
        im = Image.open(path).convert('RGBA')
        a = np.array(im).astype(float); al = a[..., 3:4] / 255.0
        pm = np.concatenate([a[..., [2, 1, 0]] * al, a[..., 3:4]], -1).astype(np.uint8)
        cache[path] = cairo.ImageSurface.create_for_data(bytearray(pm.tobytes()), cairo.FORMAT_ARGB32, im.width, im.height)
    return cache[path]


def cutout(ctx, path, cx, cy, h, a=1.0, rot=0.0):
    s = _img(path); sc = h / s.get_height()
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(sc, sc)
    ctx.set_source_surface(s, -s.get_width() / 2, -s.get_height() / 2); ctx.get_source().set_filter(cairo.FILTER_BEST); ctx.paint_with_alpha(a)
    ctx.restore()


def notes(ctx, t, x, y, n=5, spread=260, a=1.0, c=GOLD_HI, seed=1):
    rng = random.Random(seed)
    for i in range(n):
        ph = (t * 0.45 + i / n + rng.random() * 0.2) % 1
        nx = x + (rng.random() - 0.5) * spread + 30 * math.sin(t * 2 + i); ny = y - ph * 360
        al = a * math.sin(math.pi * ph)
        if al <= 0.02: continue
        ctx.save(); ctx.translate(nx, ny); ctx.rotate(0.2 * math.sin(t + i))
        ellipse(ctx, 0, 0, 17, 13, -0.4); col(ctx, c, al); ctx.fill()
        ctx.rectangle(13, -70, 6, 70); col(ctx, c, al); ctx.fill()
        if i % 2: poly(ctx, [(13, -70), (40, -52), (40, -40), (19, -55)]); col(ctx, c, al); ctx.fill()
        ctx.restore()


# ---------------------------------------------------------------- props
def record(ctx, x, y, r, ang, lab=TERRA, a=1.0, swan=False):
    if r < 2: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    circle(ctx, 0, 0, r); col(ctx, VINYL, a); ctx.fill()
    for k in range(10):
        circle(ctx, 0, 0, r * (0.42 + 0.055 * k)); col(ctx, VINYL_HI, 0.55 * a); ctx.set_line_width(2); ctx.stroke()
    ctx.save(); ctx.rotate(-ang)                                                  # fixed sheen
    for s0 in (-0.6, 2.55):
        ctx.move_to(0, 0); ctx.arc(0, 0, r * 0.97, s0, s0 + 0.35); ctx.close_path(); col(ctx, (1, 1, 1), 0.08 * a); ctx.fill()
    ctx.restore()
    circle(ctx, 0, 0, r * 0.36); col(ctx, lab, a); ctx.fill()
    ctx.rotate(-ang)                                                              # label lettering stays readable
    if swan:
        circle(ctx, 0, 0, r * 0.345); col(ctx, GOLD, a); ctx.set_line_width(max(2, r * 0.012)); ctx.stroke()
        ctx.save(); ctx.scale(r / 300, r / 300)
        text(ctx, "BLACK SWAN", 0, -34, TITLE, 34, GOLD_HI, a, align='c')
        swan_mark(ctx, 0, 10, 0.6, a)
        text(ctx, "RECORDS", 0, 80, SANS, 20, GOLD_HI, a, align='c', bold=True)
        ctx.restore()
    circle(ctx, 0, 0, max(3, r * 0.025)); col(ctx, CREAM, a); ctx.fill()
    ctx.restore()


def swan_mark(ctx, x, y, s, a=1.0):
    """Simple swan silhouette (drawn emblem, not a copy of the label art)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-40, 20); ctx.curve_to(-30, -8, 18, -10, 34, 8); ctx.curve_to(40, 22, 10, 30, -30, 30); ctx.close_path()
    col(ctx, INK, a); ctx.fill()
    ctx.move_to(22, 6); ctx.curve_to(30, -20, 8, -36, 14, -50); ctx.set_line_width(7); col(ctx, INK, a); ctx.stroke()
    poly(ctx, [(14, -54), (26, -50), (14, -46)]); col(ctx, TERRA, a); ctx.fill()
    ctx.restore()


def tinfoil_phonograph(ctx, x, y, s, t, crank=0.0, foil=1.0, a=1.0):
    """Edison's 1877 tinfoil phonograph: iron base, grooved cylinder on a threaded shaft, side crank, diaphragm + stylus."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -330, 150, 660, 70, 14); col(ctx, IRON, a); ctx.fill()                           # base
    for sx in (-1, 1):                                                                           # standards
        poly(ctx, [(sx * 250 - 40, 150), (sx * 250 - 18, -30), (sx * 250 + 18, -30), (sx * 250 + 40, 150)]); col(ctx, IRON, a); ctx.fill()
    ctx.rectangle(-380, -20, 760, 22); col(ctx, hx('#55555A'), a); ctx.fill()                   # shaft
    for k in range(30): ctx.move_to(-380 + k * 26, -20); ctx.line_to(-370 + k * 26, 2)
    col(ctx, IRON, 0.6 * a); ctx.set_line_width(3); ctx.stroke()
    rrect(ctx, -200, -120, 400, 200, 30); col(ctx, hx('#B9BEC4'), a); ctx.fill()                 # foil-wrapped cylinder
    vgrad_k = cairo.LinearGradient(0, -120, 0, 80)
    vgrad_k.add_color_stop_rgba(0, 1, 1, 1, 0.45 * a); vgrad_k.add_color_stop_rgba(0.45, 1, 1, 1, 0.0); vgrad_k.add_color_stop_rgba(1, 0, 0, 0, 0.3 * a)
    rrect(ctx, -200, -120, 400, 200, 30); ctx.set_source(vgrad_k); ctx.fill()
    nsp = 22
    for k in range(nsp):                                                                        # spiral groove
        gx = -190 + k * 380 / nsp + (crank * 6 % (380 / nsp))
        ctx.move_to(gx, -118); ctx.line_to(gx + 8, 78)
    col(ctx, hx('#7E848A'), 0.7 * a); ctx.set_line_width(2.5); ctx.stroke()
    if foil < 1:                                                                                  # indentations appear as it records
        pass
    ctx.save(); ctx.translate(400, -10); ctx.rotate(crank)                                       # crank
    ctx.move_to(0, 0); ctx.line_to(0, 110); col(ctx, IRON, a); ctx.set_line_width(18); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    circle(ctx, 0, 110, 20); col(ctx, hx('#6B3E22'), a); ctx.fill()
    ctx.restore()
    circle(ctx, 400, -10, 18); col(ctx, IRON, a); ctx.fill()
    ctx.save(); ctx.translate(0, -120)                                                           # diaphragm arm + mouthpiece on top
    rrect(ctx, -40, -150, 80, 150, 12); col(ctx, IRON, a); ctx.fill()
    ellipse(ctx, 0, -175, 90, 34); col(ctx, BRASS, a); ctx.fill(); ellipse(ctx, 0, -180, 60, 20); col(ctx, BRASS_D, a); ctx.fill()
    poly(ctx, [(-6, 0), (6, 0), (0, 18)]); col(ctx, CREAM, a); ctx.fill()                       # stylus
    ctx.restore()
    ctx.restore()


def gramophone(ctx, x, y, s, t, ang, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -200, 20, 400, 150, 16); col(ctx, hx('#7A4A2A'), a); ctx.fill()
    rrect(ctx, -200, 20, 400, 26, 10); col(ctx, hx('#9A6338'), a); ctx.fill()
    ctx.save(); ctx.scale(1.0, 0.32); record(ctx, 0, 40 / 0.32 - 40, 170, ang, TERRA, a); ctx.restore()
    ctx.move_to(150, 10); ctx.curve_to(170, -60, 140, -120, 90, -160); col(ctx, BRASS_D, a); ctx.set_line_width(14); ctx.stroke()
    ctx.save(); ctx.translate(90, -160); ctx.rotate(-0.7)                                         # horn
    poly(ctx, [(0, -14), (0, 14), (-210, 130), (-260, -110)]); col(ctx, BRASS, a); ctx.fill()
    ellipse(ctx, -236, 10, 40, 122); col(ctx, BRASS_D, a); ctx.fill(); ellipse(ctx, -236, 10, 24, 96); col(ctx, hx('#3B2A12'), a); ctx.fill()
    ctx.restore()
    ctx.restore()


def cassette(ctx, x, y, s, t, lab="", lab_k=1.0, spin=0.0, a=1.0, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    rrect(ctx, -300, -190, 600, 380, 26); col(ctx, hx('#2A2C33'), a); ctx.fill()
    for sx, sy in ((-270, -160), (270, -160), (-270, 160), (270, 160)): circle(ctx, sx, sy, 9); col(ctx, hx('#5A5E68'), a); ctx.fill()
    rrect(ctx, -250, -160, 500, 200, 14); col(ctx, hx('#F4EBD6'), a); ctx.fill()                # label
    rrect(ctx, -250, -160, 500, 46, 14); col(ctx, TERRA, a); ctx.fill()
    ctx.rectangle(-250, -126, 500, 12); col(ctx, TERRA, a); ctx.fill()
    for k in range(3): ctx.move_to(-230, -40 + k * 40); ctx.line_to(230, -40 + k * 40)
    col(ctx, hx('#BBAE92'), a); ctx.set_line_width(2); ctx.stroke()
    if lab:
        n = int(len(lab) * lab_k)
        text(ctx, lab[:n], -220, -50, HAND, 64, hx('#1B3A8A'), a)
    rrect(ctx, -170, 40, 340, 90, 20); col(ctx, hx('#141518'), a); ctx.fill()                   # window
    for sx in (-110, 110):
        circle(ctx, sx, 85, 34); col(ctx, hx('#E8E2D2'), a); ctx.fill()
        ctx.save(); ctx.translate(sx, 85); ctx.rotate(spin)
        for k in range(6): ctx.save(); ctx.rotate(k * math.pi / 3); ctx.rectangle(-4, -30, 8, 12); col(ctx, hx('#141518'), a); ctx.fill(); ctx.restore()
        ctx.restore()
    poly(ctx, [(-220, 190), (-180, 140), (180, 140), (220, 190)]); col(ctx, hx('#3A3D46'), a); ctx.fill()
    ctx.restore()


def headphones(ctx, x, g, s, c=TERRA):
    """Over-ear headphones on a people.person drawn at (x, g, s)."""
    ctx.save(); ctx.translate(x, g); ctx.scale(s, s)
    ctx.new_sub_path(); ctx.arc(0, -424, 74, math.pi * 1.05, math.pi * 1.95)
    col(ctx, INK); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    for sx in (-1, 1): rrect(ctx, sx * 64 - 16, -446, 32, 56, 12); col(ctx, c); ctx.fill()
    ctx.restore()


def cd_disc(ctx, x, y, r, ang, a=1.0):
    ctx.save(); ctx.translate(x, y)
    circle(ctx, 0, 0, r); col(ctx, hx('#D9DDE3'), a); ctx.fill()
    for i, c in enumerate(('#FF5C7A', '#FFB648', '#F6F26B', '#5BE38A', '#4CC3FF', '#8F7BFF')):   # rainbow sheen sweeps as it turns
        s0 = ang + i * 0.16
        ctx.move_to(0, 0); ctx.arc(0, 0, r * 0.98, s0, s0 + 0.18); ctx.close_path(); col(ctx, hx(c), 0.55 * a); ctx.fill()
        ctx.move_to(0, 0); ctx.arc(0, 0, r * 0.98, s0 + math.pi, s0 + math.pi + 0.18); ctx.close_path(); col(ctx, hx(c), 0.35 * a); ctx.fill()
    circle(ctx, 0, 0, r * 0.3); col(ctx, hx('#EEF0F3'), a); ctx.fill()
    circle(ctx, 0, 0, r * 0.1); col(ctx, PLUM, a); ctx.fill()
    circle(ctx, 0, 0, r); col(ctx, hx('#9BA3AE'), a); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()


def cd_deck(ctx, x, y, s, tray=0.0, a=1.0):
    """Generic early-80s CD deck (front-loading tray)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -380, -90, 760, 180, 14); col(ctx, hx('#C8C9CC'), a); ctx.fill()
    ctx.rectangle(-380, 60, 760, 30); col(ctx, hx('#A3A5AA'), a); ctx.fill()
    rrect(ctx, -330, -60, 360, 40, 6); col(ctx, hx('#2B2C30'), a); ctx.fill()
    rrect(ctx, 80, -55, 200, 50, 8); col(ctx, hx('#1A2A22'), a); ctx.fill()
    text(ctx, "01  00:00", 180, -20, MONO, 26, hx('#7CF0A6'), a, align='c', bold=True)
    for k in range(5): rrect(ctx, 80 + k * 52, 10, 40, 26, 6); col(ctx, hx('#5E6067'), a); ctx.fill()
    if tray > 0:
        rrect(ctx, -320, -40, 340, 60 + 200 * tray, 8); col(ctx, hx('#2B2C30'), a); ctx.fill()
    ctx.restore()


def wrapped_card(ctx, x, y, w, h, kind, a=1.0, rot=0.0, t=0.0):
    """Original year-in-review style cards with fictional listening data (no app logos)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    pal = {'top': (hx('#FF6B4A'), hx('#2A1E3C')), 'mins': (hx('#3BD16F'), hx('#13241B')), 'genre': (hx('#8F7BFF'), hx('#1B1533')),
           'year': (hx('#F3D27E'), hx('#2A160C'))}[kind]
    rrect(ctx, -w / 2, -h / 2, w, h, 40); col(ctx, pal[0], a); ctx.fill()
    for k in range(4):
        circle(ctx, -w * 0.3 + k * 90, -h * 0.28 + 40 * math.sin(t * 1.3 + k), 70 + 25 * k); col(ctx, (1, 1, 1), 0.10 * a); ctx.fill()
    ink = pal[1]
    if kind == 'top':
        text(ctx, "Your top song", 0, -h / 2 + 110, SANS, 46, ink, a, align='c', bold=True)
        record(ctx, 0, -20, 150, t * 2, CREAM, a)
        text(ctx, "“Sunny Side”", 0, 230, TITLE, 64, ink, a, align='c')
        text(ctx, "played 212 times", 0, 300, SANS, 40, ink, a, align='c', bold=True)
    elif kind == 'mins':
        text(ctx, "You listened for", 0, -h / 2 + 130, SANS, 46, ink, a, align='c', bold=True)
        text(ctx, "41,302", 0, 40, TITLE, 150, ink, a, align='c')
        text(ctx, "minutes", 0, 120, SANS, 54, ink, a, align='c', bold=True)
    elif kind == 'genre':
        text(ctx, "Your top genre", 0, -h / 2 + 130, SANS, 46, CREAM, a, align='c', bold=True)
        text(ctx, "Afrobeats", 0, 40, TITLE, 88, CREAM, a, align='c')
    else:
        text(ctx, "Your", 0, -60, TITLE, 96, ink, a, align='c')
        text(ctx, "year in", 0, 40, TITLE, 96, ink, a, align='c')
        text(ctx, "music", 0, 140, TITLE, 96, TERRA, a, align='c')
    ctx.restore()


def mp3_player_counter(ctx, x, y, n, a=1.0):
    chip(ctx, x, y, f"{n:,} songs", 54, GOLD, INK, a)


def album(ctx, x, y, w, c, a=1.0, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.rectangle(-w / 2, -w / 2, w, w); col(ctx, c, a); ctx.fill()
    circle(ctx, 0, 0, w * 0.28); col(ctx, (1, 1, 1), 0.25 * a); ctx.fill()
    ctx.rectangle(-w / 2, -w / 2, w, w); col(ctx, INK, a); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


ALBUM_C = [hx(c) for c in ('#C2353B', '#2F7D7A', '#D4A44A', '#8F7BFF', '#FF6B4A', '#3BD16F', '#1B4E8A', '#E58AB0', '#6B3E2E', '#F3D27E',
                           '#5A6E8C', '#9CC7C3')]


# ---------------------------------------------------------------- people
SINGER = dict(skin=hx('#8D5A3B'), hair=hx('#1E1410'), hs='puffs', shirt=hx('#C2353B'), pants=hx('#3B2A40'))
PIANIST = dict(skin=hx('#E9C2A0'), hair=hx('#6B4A2A'), hs='short', shirt=hx('#2F4A6B'), pants=hx('#2A2C33'))
LISTENER = dict(skin=hx('#C68E62'), hair=hx('#2A1C14'), hs='long', shirt=hx('#2F7D7A'), pants=hx('#3B3F4A'))
KID = dict(skin=hx('#A26B48'), hair=hx('#1E1410'), hs='short', shirt=hx('#D4A44A'), pants=hx('#2F4A6B'))
ETHEL = dict(skin=hx('#7A4A30'), hair=hx('#141010'), hs='long', shirt=hx('#E9D6B0'), pants=hx('#E9D6B0'))
FRIEND = dict(skin=hx('#F1C9A5'), hair=hx('#A0522D'), hs='long', shirt=hx('#8F7BFF'), pants=hx('#2A2C33'))
WALKER = dict(skin=hx('#8D5A3B'), hair=hx('#1E1410'), hs='short', shirt=hx('#FF6B4A'), pants=hx('#1B4E8A'))


def piano(ctx, x, g, s, a=1.0):
    ctx.save(); ctx.translate(x, g); ctx.scale(s, s)
    rrect(ctx, -170, -330, 340, 230, 14); col(ctx, hx('#3A2418'), a); ctx.fill()
    ctx.rectangle(-190, -110, 380, 40); col(ctx, hx('#4A2E1E'), a); ctx.fill()
    ctx.rectangle(-180, -130, 360, 22); col(ctx, CREAM, a); ctx.fill()
    for k in range(18): ctx.rectangle(-178 + k * 20, -130, 10, 12)
    col(ctx, INK, a); ctx.fill()
    for sx in (-160, 150): ctx.rectangle(sx, -70, 18, 70); col(ctx, hx('#3A2418'), a); ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t, lt, R):
    """Wrapped cards swipe by on a phone; title super visible from frame 0."""
    V = R.V
    warm_bg(ctx, t, 'night')
    radial_glow(ctx, 540, 820, 600, SPOT_GREEN, 0.10)
    phone(ctx, 540, 840, 620, 1000, "Your year in music")
    ctx.save(); rrect(ctx, 230, 400, 620, 900, 40); ctx.clip()
    kinds = ['year', 'top', 'mins', 'genre']
    pos = lt / 0.9                                                                # a swipe every ~0.9 s
    i = int(pos); f = ss(0.75, 1.0, pos - i)
    for j in (i, i + 1):
        k = kinds[j % 4]; dx = (j - i - f) * 640
        wrapped_card(ctx, 540 + dx, 850, 540, 760, k, 1.0, 0.0, t)
    ctx.restore()
    chip(ctx, 540, 270, "SPOTIFY WRAPPED 2026", 50, SPOT_GREEN, hx('#0F1A13'), 1.0)
    chip(ctx, 540, 1250, "your most-played songs", 44, CREAM, INK, pop(t, wt(R, 'l0', 'most-played'), 0.3))


def sc_noreplay(ctx, t, lt, R):
    """A world with no replay: the replay button gets crossed out."""
    V = R.V; v = V['l1']
    warm_bg(ctx, t, 'paper')
    k = pop(lt, 0.1, 0.35)
    if k > 0:
        ctx.save(); ctx.translate(540, 720); S(ctx, min(k, 1.1))
        circle(ctx, 0, 0, 230); col(ctx, SPOT_GREEN); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(10); ctx.stroke()
        ctx.new_sub_path(); ctx.arc(0, 0, 120, -math.pi * 0.35, math.pi * 1.45); col(ctx, INK); ctx.set_line_width(30); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        a0 = -math.pi * 0.35; ax, ay = 120 * math.cos(a0), 120 * math.sin(a0)
        poly(ctx, [(ax - 50, ay - 40), (ax + 55, ay - 10), (ax - 10, ay + 70)]); col(ctx, INK); ctx.fill()
        ctx.restore()
    chip(ctx, 540, 1060, "REPLAY", 64, PAPER, INK, pop(lt, 0.4, 0.3))
    x = ss(wt(R, 'l1', 'replay') - 0.05, wt(R, 'l1', 'replay') + 0.3, t)
    if x > 0:
        L = 330
        ctx.move_to(540 - L * x * 0.7, 720 - L * x * 0.7); ctx.line_to(540 + L * x * 0.7, 720 + L * x * 0.7)
        col(ctx, TERRA); ctx.set_line_width(40); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    chip(ctx, 540, 280, "Imagine…", 52, CREAM, INK, pop(t, v + 0.05, 0.3))
    if t > v + 0.8:
        stamp(ctx, t, wt(R, 'l1', 'favorite') + 0.1, 540, 1200, "NOT EVEN ONCE", fill=TERRA, ink=CREAM, size=60, w=640, rot=-0.05)


def sc_tlive(ctx, t, lt, R):
    """3 s title card, then a parlour where the only way to hear music is live."""
    T_TITLE = 3.0
    if lt < T_TITLE:
        series.scene_title(ctx, t, lt, R); return
    ll = lt - T_TITLE
    warm_bg(ctx, t, 'wall')
    rrect(ctx, 0, 1180, W, 740, 0); col(ctx, hx('#6B4430')); ctx.fill()                         # floor
    for k in range(9): ctx.move_to(0, 1200 + k * 60); ctx.line_to(W, 1200 + k * 60)
    col(ctx, hx('#5A3826'), 0.6); ctx.set_line_width(3); ctx.stroke()
    piano(ctx, 250, 1180, 1.0)
    people.person(ctx, 420, 1180, 0.95, PIANIST, t, pose='type', look=(-1, 0.2), mouth='smile', face_dir=-1, seed=0.3)
    sing = (t * 2.2) % 1 < 0.6
    people.person(ctx, 700, 1180, 1.0, SINGER, t, pose='wave', look=(0.3, -0.4), mouth='o' if sing else 'smile', brow=0.5, seed=1.1)
    people.person(ctx, 930, 1230, 0.85, LISTENER, t, pose='stand', look=(-1, -0.2), mouth='smile', face_dir=-1, seed=2.2)
    notes(ctx, t, 560, 720, 6, 420, ss(0, 0.4, ll))
    chip(ctx, 540, 280, "Before 1877", 60, GOLD, INK, pop(ll, 0.05, 0.3))
    chip(ctx, 540, 400, "music = live only", 44, CREAM, INK, pop(t, wt(R, 'l2', 'perform') - 0.2, 0.3))
    if ll < 0.15: col(ctx, (1, 0.97, 0.88), 0.8 * (1 - ll / 0.15)); ctx.paint()


def sc_phono(ctx, t, lt, R):
    V = R.V; v = V['l3']
    warm_bg(ctx, t, 'spot')
    tp = wt(R, 'l3', 'phonograph')
    crank = 2.4 * max(0, t - tp)
    z = 1.0 + 0.5 * ease_io(ss(wt(R, 'l3', 'record') - 0.2, wt(R, 'l3', 'record') + 0.6, t))     # push in on stylus
    ctx.save(); ctx.translate(540, 760); ctx.scale(z, z); ctx.translate(-540, -760 + 60 * (z - 1))
    tinfoil_phonograph(ctx, 520, 820, 1.0, t, crank)
    if t > tp:                                                                                   # sound rings off the mouthpiece
        for k in range(3):
            ph = ((t - tp) * 0.9 + k / 3) % 1
            ctx.new_sub_path(); ctx.arc(520, 525, 60 + 220 * ph, math.pi * 1.15, math.pi * 1.85)
            col(ctx, GOLD_HI, 0.7 * (1 - ph)); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()
    n = pop(lt, 0.2, 0.3) * (1 - ss(tp - 0.15, tp, t))
    if n > 0.02:
        ctx.save(); ctx.translate(540, 1140); S(ctx, min(n, 1.1)); ctx.rotate(-0.02)
        rrect(ctx, -300, -70, 600, 140, 22); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "Thomas Edison", 0, 20, TITLE, 62, INK, align='c'); ctx.restore()
    stamp(ctx, t, tp, 540, 345, "1877", "THE PHONOGRAPH", fill=GOLD, ink=INK, size=82, w=640, rot=-0.04)
    chip(ctx, 540, 1170, "record → play back", 50, CREAM, INK, pop(t, wt(R, 'l3', 'reproduce'), 0.3))


def sc_homes(ctx, t, lt, R):
    V = R.V; v = V['l4']
    warm_bg(ctx, t, 'wall')
    rrect(ctx, 0, 1150, W, 770, 0); col(ctx, hx('#6B4430')); ctx.fill()
    rrect(ctx, 80, 850, 420, 300, 10); col(ctx, hx('#5A3826')); ctx.fill()                        # cabinet
    gramophone(ctx, 300, 800, 0.95, t, t * 8)
    notes(ctx, t, 200, 520, 4, 200, 1.0, seed=4)
    people.person(ctx, 720, 1250, 0.95, LISTENER, t, pose='stand', look=(-1, -0.3), mouth='smile', face_dir=-1, seed=0.7)
    people.person(ctx, 900, 1260, 0.7, KID, t, pose='wave', look=(-1, -0.3), mouth='grin', face_dir=-1, seed=1.7)
    chip(ctx, 540, 290, "music at home", 52, GOLD, INK, pop(lt, 0.25, 0.3))
    s_ = pop(t, wt(R, 'l4', 'millions'), 0.3)
    if s_ > 0:                                                                                   # windows light up across a street
        for i in range(12):
            a_ = pop(t, wt(R, 'l4', 'millions') + i * 0.06, 0.2)
            x = 130 + (i % 6) * 165; y = 420 + (i // 6) * 150
            rrect(ctx, x - 55, y - 50, 110, 100, 10); col(ctx, PLUM, 0.85 * min(a_, 1)); ctx.fill()
            rrect(ctx, x - 42, y - 38, 84, 76, 6); col(ctx, GOLD_HI, 0.9 * min(a_, 1)); ctx.fill()
            ellipse(ctx, x, y + 6, 14, 10); col(ctx, INK, 0.7 * min(a_, 1)); ctx.fill()
        chip(ctx, 540, 1180 - 40, "millions of homes", 54, TERRA, CREAM, s_)


def sc_swan(ctx, t, lt, R):
    """Black Swan: a drawn shellac 78 (lettering from the 1921 label), Harry Pace's name card, then Ethel Waters at the mic."""
    V = R.V; v = V['l5']
    t_art = wt(R, 'l5', 'helped')
    if t < t_art - 0.1:
        warm_bg(ctx, t, 'spot')
        s_ = pop(lt, 0.1, 0.4)
        if s_ > 0.02: record(ctx, 540, 700, 360 * min(s_, 1.0), t * 2.0 * 78 / 60 / 3, TERRA, 1.0, swan=True)
        chip(ctx, 540, 1130, "shellac 78", 40, CREAM, INK, pop(t, wt(R, 'l5', 'swan'), 0.3))
        n = pop(t, wt(R, 'l5', 'harry'), 0.35)
        if n > 0.02:
            ctx.save(); ctx.translate(540, 340); S(ctx, min(n, 1.08)); ctx.rotate(-0.02)
            rrect(ctx, -420, -110, 840, 220, 24); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
            text(ctx, "Harry Pace", 0, -20, TITLE, 74, INK, align='c')
            text(ctx, "BLACK SWAN RECORDS · 1921", 0, 58, SANS, 40, TERRA, align='c', bold=True)
            ctx.restore()
        chip(ctx, 540, 1230, "Black-owned record label", 48, GOLD, INK, pop(t, wt(R, 'l5', 'black-owned'), 0.3))
    else:
        ll = t - t_art
        warm_bg(ctx, t, 'spot')
        radial_glow(ctx, 540, 640, 420, GOLD_HI, 0.25)
        ctx.save(); ctx.rectangle(0, 0, W, 1300); ctx.clip()                                    # medium shot
        people.person(ctx, 470, 1620, 1.45, ETHEL, t, pose='stand', look=(0.8, -0.2), mouth='o' if (t * 2.4) % 1 < 0.55 else 'smile',
                      brow=0.4, seed=0.9, face_dir=1)
        ctx.restore()
        ctx.move_to(720, 1300); ctx.line_to(720, 760); col(ctx, IRON); ctx.set_line_width(14); ctx.stroke()      # 1920s mic stand
        rrect(ctx, 670, 640, 100, 130, 30); col(ctx, hx('#8C8E94')); ctx.fill_preserve(); col(ctx, IRON); ctx.set_line_width(6); ctx.stroke()
        for k in range(5): ctx.move_to(680, 660 + k * 22); ctx.line_to(760, 660 + k * 22)
        col(ctx, IRON, 0.6); ctx.set_line_width(3); ctx.stroke()
        notes(ctx, t, 760, 560, 4, 220, ss(0, 0.4, ll), seed=7)
        label(ctx, "Ethel Waters · a Black Swan star", 540, 300, pop(ll, 0.1, 0.3) > 0 and min(1, pop(ll, 0.1, 0.3)), size=38)
        chip(ctx, 540, 1180, "wider audiences", 54, GOLD, INK, pop(t, wt(R, 'l5', 'wider'), 0.3))
        if ll < 0.14: col(ctx, (1, 0.97, 0.88), 0.8 * (1 - ll / 0.14)); ctx.paint()


def sc_cassette(ctx, t, lt, R):
    V = R.V; v = V['l6']
    tm = wt(R, 'l6', 'personalized')
    t_give = wt(R, 'l6', 'friends') - 0.3
    warm_bg(ctx, t, 'paper')
    chip(ctx, 540, 280, "Cassette tape", 54, TERRA, CREAM, pop(lt, 0.15, 0.3))
    if t < t_give:
        cassette(ctx, 540, 760, 1.25, t, "Mix for Sam :)", ss(tm, tm + 1.4, t), spin=0.0, rot=-0.03)
        pen = ss(tm, tm + 1.4, t)
        if 0 < pen < 1:                                                                         # pen tip writing
            px = 540 + (-220 + 420 * pen) * 1.25; py = 760 - 70 * 1.25
            ctx.save(); ctx.translate(px, py); ctx.rotate(-0.6)
            rrect(ctx, -8, -170, 22, 170, 8); col(ctx, hx('#1B3A8A')); ctx.fill(); poly(ctx, [(-8, 0), (14, 0), (3, 22)]); col(ctx, INK); ctx.fill()
            ctx.restore()
        if t > tm + 0.2: label(ctx, "Recordable tape = mixtapes", 540, 1180, pop(t, tm + 0.2, 0.3) and 1.0, size=36)
    else:
        k = ease_io(ss(t_give, t_give + 0.9, t))
        people.person(ctx, 220, 1300, 1.0, KID, t, pose='point', look=(1, 0), mouth='grin', face_dir=1, seed=0.2)
        people.person(ctx, 870, 1300, 1.0, FRIEND, t, pose='stand', look=(-1, 0), mouth='o' if k > 0.9 else 'smile', brow=0.6 * k,
                      face_dir=-1, seed=2.4, blinks=(t_give + 1.2,))
        cassette(ctx, lerp(430, 700, k), 920 - 120 * math.sin(math.pi * k), 0.42, t, "Mix for Sam :)", 1.0, rot=0.3 * math.sin(math.pi * k))
        chip(ctx, 540, 520, "for their friends", 50, GOLD, INK, pop(t, t_give + 0.2, 0.3))


def sc_walkman(ctx, t, lt, R):
    V = R.V; v = V['l7']
    t_go = wt(R, 'l7', 'listening')
    if t < t_go:
        warm_bg(ctx, t, 'spot')
        k = pop(lt, 0.1, 0.35)
        if k > 0:
            ctx.save(); ctx.translate(540, 760); S(ctx, min(k, 1.05)); ctx.rotate(-0.03)
            series.photo(ctx, WALKMAN, 0, 0, 470, 646)
            ctx.restore()
        stamp(ctx, t, wt(R, 'l7', 'sony'), 540, 345, "1979", "SONY WALKMAN", fill=GOLD, ink=INK, size=82, w=640, rot=-0.04)
        label(ctx, "Sony TPS-L2 · Photo: Joho345, public domain", 540, 1150, 0.85, size=24)
    else:
        ll = t - t_go
        warm_bg(ctx, t, 'wall')
        off = (ll * 420) % 360                                                                   # city scrolls past: on the go
        for k in range(6):
            x = k * 360 - off
            rrect(ctx, x, 620, 280, 560, 8); col(ctx, hx('#1F4E4E'), 0.9); ctx.fill()
            for r_ in range(4):
                for c_ in range(2): rrect(ctx, x + 40 + c_ * 120, 680 + r_ * 120, 80, 70, 6); col(ctx, GOLD_HI, 0.35); ctx.fill()
        ctx.rectangle(0, 1180, W, 740); col(ctx, hx('#6E6A63')); ctx.fill()
        for k in range(8): ctx.rectangle(k * 180 - (ll * 420) % 180, 1200, 90, 10); col(ctx, CREAM, 0.6); ctx.fill()
        bob = 8 * abs(math.sin(ll * 6))
        ctx.save(); ctx.rectangle(0, 0, W, 1300); ctx.clip()
        people.person(ctx, 540, 1560 - bob, 1.3, WALKER, t, pose='stand', look=(0.6, -0.3), mouth='grin', brow=0.3, seed=0.5, face_dir=1)
        headphones(ctx, 540, 1560 - bob, 1.3)
        rrect(ctx, 600, 1200 - bob, 70, 96, 10); col(ctx, hx('#4A7DB8')); ctx.fill()                # Walkman on the belt
        ctx.restore()
        notes(ctx, t, 540, 820, 5, 520, ss(0, 0.4, ll), seed=3)
        chip(ctx, 540, 290, "music on the go", 54, GOLD, INK, pop(ll, 0.1, 0.3))
        if ll < 0.14: col(ctx, (1, 0.97, 0.88), 0.8 * (1 - ll / 0.14)); ctx.paint()


def sc_cd(ctx, t, lt, R):
    V = R.V; v = V['l8']
    t_mp3 = wt(R, 'l8', 'mp3') - 0.15
    if t < t_mp3:
        warm_bg(ctx, t, 'night')
        k = ss(v - 0.3, v + 0.9, t)
        cd_disc(ctx, 540, lerp(1500, 680, ease_io(k)), 300, t * 3.0)
        cd_deck(ctx, 540, 1120, 1.05, 0.0)
        stamp(ctx, t, v + 0.4, 540, 345, "1982", "COMPACT DISC", fill=GOLD, ink=INK, size=82, w=640, rot=-0.04)
        chip(ctx, 540, 1260, "digital sound", 48, CREAM, INK, pop(t, wt(R, 'l8', 'digital'), 0.3))
    else:
        ll = t - t_mp3
        warm_bg(ctx, t, 'spot')
        k = pop(ll, 0.0, 0.35)
        cd_disc(ctx, 540, 700, 280 * max(0, 1 - ll / 0.25), t * 3.0, max(0, 1 - ll / 0.25))         # match-cut: disc shrinks into the wheel
        if k > 0:
            cutout(ctx, IPOD, 540, 720, 760 * min(k, 1.05))
        n = int(1000 * ease_io(ss(wt(R, 'l8', 'thousands') - 0.3, wt(R, 'l8', 'thousands') + 0.9, t)))
        if n > 0: mp3_player_counter(ctx, 540, 1200, n)
        stamp(ctx, t, t_mp3 + 0.1, 540, 345, "2000s", "MP3 PLAYERS", fill=TEAL, ink=CREAM, size=82, w=640, rot=0.03)
        label(ctx, "iPod (2001) · Photo: Lightmatter, edit: Rjcflyer · CC BY 2.5", 540, 1120, 0.85, size=22)


def sc_launch(ctx, t, lt, R):
    V = R.V; v = V['l9']
    warm_bg(ctx, t, 'night')
    ctx.save(); ctx.translate(540, 760)                                                          # laptop
    rrect(ctx, -380, -260, 760, 470, 30); col(ctx, hx('#2B2C30')); ctx.fill()
    rrect(ctx, -350, -230, 700, 410, 14); col(ctx, hx('#12161A')); ctx.fill()
    k = pop(lt, 0.4, 0.4)
    if k > 0:
        ctx.save(); S(ctx, min(k, 1.05))
        circle(ctx, 0, -30, 120); col(ctx, SPOT_GREEN); ctx.fill()
        poly(ctx, [(-34, -90), (-34, 30), (66, -30)]); col(ctx, hx('#12161A')); ctx.fill()
        ctx.restore()
    poly(ctx, [(-460, 210), (460, 210), (520, 270), (-520, 270)]); col(ctx, hx('#4A4C52')); ctx.fill()
    ctx.restore()
    stamp(ctx, t, wt(R, 'l9', 'spotify'), 540, 345, "2008", "SPOTIFY LAUNCHES", fill=SPOT_GREEN, ink=hx('#0F1A13'), size=82, w=640, rot=-0.04)
    chip(ctx, 540, 1180, "a different idea…", 52, GOLD, INK, pop(t, wt(R, 'l9', 'different'), 0.3))


def shelf(ctx, t, k_fly, a=1.0):
    for r in range(2):
        ctx.rectangle(110, 760 + r * 260, 860, 22); col(ctx, hx('#7A4A2A'), a); ctx.fill()
    for i in range(12):
        r, c = divmod(i, 6)
        x0, y0 = 190 + c * 140, 660 + r * 260
        fk = ss(i * 0.05, i * 0.05 + 0.5, k_fly)
        x = lerp(x0, 540, ease_io(fk)); y = lerp(y0, 330, ease_io(fk)) - 120 * math.sin(math.pi * fk)
        album(ctx, x, y, 120 * (1 - 0.7 * fk), ALBUM_C[i], a * (1 - fk), (i % 3 - 1) * 0.05 + fk * 2)


def sc_own(ctx, t, lt, R):
    V = R.V; v = V['l10']
    warm_bg(ctx, t, 'wall')
    shelf(ctx, t, 0.0)
    s_ = pop(t, wt(R, 'l10', 'own'), 0.3)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 1270); S(ctx, s_); ctx.rotate(-0.05)
        rrect(ctx, -260, -90, 520, 180, 24); col(ctx, TERRA); ctx.fill_preserve(); col(ctx, CREAM); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "OWN IT?", 0, 30, TITLE, 96, CREAM, align='c'); ctx.restore()
    chip(ctx, 540, 300, "What if…", 56, CREAM, INK, pop(lt, 0.1, 0.3))


def sc_stream(ctx, t, lt, R):
    V = R.V; v = V['l11']
    warm_bg(ctx, t, 'night')
    kf = ss(wt(R, 'l11', 'stream') - 0.6, wt(R, 'l11', 'stream') + 0.9, t)
    shelf(ctx, t, kf, 1.0)
    for i in range(3):                                                                           # a $ tag on albums: buying
        a_ = pop(t, v + 0.2 + i * 0.25, 0.25) * (1 - kf)
        if a_ > 0.02: chip(ctx, 260 + i * 280, 560, "$", 44, GOLD, INK, a_)
    k2 = ss(wt(R, 'l11', 'enormous') - 0.3, wt(R, 'l11', 'enormous') + 0.6, t)
    if kf > 0.5:
        phone(ctx, 540, 860, 520, 820, "Library", min(1, (kf - 0.5) * 3))
        ctx.save(); rrect(ctx, 280, 520, 520, 700, 20); ctx.clip()
        scroll = 200 * max(0, t - wt(R, 'l11', 'stream'))
        for i in range(40):
            r, c = divmod(i, 4); y = 560 + r * 125 - scroll % 125 - (scroll // 125 % 1) * 0
            album(ctx, 345 + c * 130, y + 60, 110, ALBUM_C[(i + int(scroll // 125) * 4) % 12], min(1, (kf - 0.5) * 3))
        ctx.restore()
        chip(ctx, 540, 1180 - 20, "100 million+ tracks", 52, SPOT_GREEN, hx('#0F1A13'), pop(t, wt(R, 'l11', 'enormous'), 0.3))
    chip(ctx, 540, 280, "stream, don't buy", 54, GOLD, INK, pop(t, wt(R, 'l11', 'stream'), 0.3))


def sc_wrapped(ctx, t, lt, R):
    V = R.V; v = V['l12']
    warm_bg(ctx, t, 'night')
    radial_glow(ctx, 540, 820, 600, hx('#8F7BFF'), 0.12)
    cards = [('top', -0.08, 300, 0.1, 700), ('mins', 0.06, 780, 1.6, 700), ('genre', -0.03, 540, 3.0, 900)]
    for k, rot, x, dt, y in cards:
        s_ = pop(t, v + dt, 0.35)
        if s_ <= 0: continue
        ctx.save(); ctx.translate(x, y); S(ctx, min(s_, 1.05) * (0.62 if k != 'genre' else 0.66)); ctx.translate(-x, -y)
        wrapped_card(ctx, x, y, 540, 760, k, 1.0, rot, t)
        ctx.restore()
    chip(ctx, 540, 280, "SPOTIFY WRAPPED", 54, SPOT_GREEN, hx('#0F1A13'), pop(lt, 0.2, 0.3))
    chip(ctx, 540, 1250, "your year, as a story", 48, GOLD, INK, pop(t, wt(R, 'l12', 'personalized'), 0.3))


FORMATS = [("1877", "cylinder"), ("1890s", "record"), ("1960s", "cassette"), ("1982", "CD"), ("2001", "MP3 player"), ("2008", "streaming")]


def mini_format(ctx, i, x, y, s, t, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if i == 0:
        rrect(ctx, -90, -55, 180, 110, 22); col(ctx, hx('#B9BEC4'), a); ctx.fill()
        for k in range(8): ctx.move_to(-80 + k * 22, -55); ctx.line_to(-76 + k * 22, 55)
        col(ctx, hx('#7E848A'), a); ctx.set_line_width(2); ctx.stroke()
    elif i == 1: record(ctx, 0, 0, 90, t * 3, TERRA, a)
    elif i == 2: cassette(ctx, 0, 0, 0.3, t, "", 0, a=a)
    elif i == 3: cd_disc(ctx, 0, 0, 90, t * 3, a)
    elif i == 4: cutout(ctx, IPOD, 0, 0, 170, a)
    else:
        rrect(ctx, -55, -95, 110, 190, 22); col(ctx, hx('#111317'), a); ctx.fill()
        rrect(ctx, -46, -82, 92, 164, 14); col(ctx, SPOT_GREEN, a); ctx.fill()
        poly(ctx, [(-14, -24), (-14, 24), (24, 0)]); col(ctx, hx('#111317'), a); ctx.fill()
    ctx.restore()


def sc_formats(ctx, t, lt, R):
    V = R.V; v = V['l13']
    warm_bg(ctx, t, 'paper')
    tc = wt(R, 'l13', 'cylinder'); tm = wt(R, 'l13', 'millions')
    for i, (yr, nm) in enumerate(FORMATS):
        r, c = divmod(i, 2)
        x = 300 + c * 480; y = 500 + r * 250
        t0f = v + 0.4; a_ = pop(t, t0f + i * (tm - t0f) / 6, 0.3)
        if a_ <= 0: continue
        ctx.save(); ctx.translate(x, y); S(ctx, min(a_, 1.05))
        rrect(ctx, -210, -105, 420, 210, 26); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(5); ctx.stroke()
        mini_format(ctx, i, -105, -5, 0.8, t)
        text(ctx, yr, 85, -6, TITLE, 48, TERRA, align='c')
        text(ctx, nm, 85, 50, SANS, 32, INK, align='c', bold=True)
        ctx.restore()
    stamp(ctx, t, wt(R, 'l13', '150') - 0.1, 540, 270, "< 150 YEARS", fill=GOLD, ink=INK, size=72, w=620, rot=-0.04)
    chip(ctx, 540, 1250, "millions of songs", 52, TERRA, CREAM, pop(t, tm, 0.3))


def sc_question(ctx, t, lt, R):
    V = R.V
    warm_bg(ctx, t, 'wall')
    s_ = pop(lt, 0.2, 0.35)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 330); S(ctx, s_)
        text(ctx, "What was", 0, 0, TITLE, 84, CREAM, align='c')
        text(ctx, "your first?", 0, 96, TITLE, 84, GOLD_HI, align='c'); ctx.restore()
    opts = [("Records", 1), ("Cassettes", 2), ("CDs", 3), ("Streaming", 5)]
    keys = ['records', 'cassettes', 'cds', 'streaming']
    for j, ((nm, fi), kw) in enumerate(zip(opts, keys)):
        a_ = pop(t, wt(R, 'l15', kw.capitalize() if j == 0 else kw) if True else 0, 0.3)
        if a_ <= 0: continue
        r, c = divmod(j, 2)
        x = 300 + c * 480; y = 700 + r * 280
        ctx.save(); ctx.translate(x, y); S(ctx, min(a_, 1.05)); ctx.rotate((-0.03, 0.03, 0.02, -0.02)[j])
        rrect(ctx, -200, -120, 400, 240, 26); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        mini_format(ctx, fi, 0, -25, 0.75, t)
        text(ctx, nm, 0, 92, SANS, 40, INK, align='c', bold=True)
        ctx.restore()


def sc_end(ctx, t, lt, R):
    """Tagline card; no Ama during the story (guide section 12)."""
    V = R.V
    warm_bg(ctx, t, 'paper')
    record(ctx, 540, 1000, 330, t * 1.5, TERRA, 0.9)
    s_ = pop(t, V['l16'] + 0.05, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 520); S(ctx, s_ * 1.12); ctx.rotate(-0.03)
        rrect(ctx, -430, -90, 860, 200, 30); col(ctx, (0, 0, 0), 0.25); ctx.fill()
        rrect(ctx, -430, -100, 860, 200, 30); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "Everything has", 0, -10, TITLE, 64, INK, align='c')
        text(ctx, "a backstory.", 0, 64, TITLE, 64, TERRA, align='c')
        ctx.restore()


# wt() needs case-insensitive keys; fix the question-scene lookup
def _wtq(R, kw): return wt(R, 'l15', kw)


SCENES = {"hook": sc_hook, "noreplay": sc_noreplay, "tlive": sc_tlive, "phono": sc_phono, "homes": sc_homes, "swan": sc_swan,
          "cassette": sc_cassette, "walkman": sc_walkman, "cd": sc_cd, "launch": sc_launch, "own": sc_own, "stream": sc_stream,
          "wrapped": sc_wrapped, "formats": sc_formats, "question": sc_question, "end": sc_end}


def DIPS(R):
    return [(R.end('l10') + 0.05, R.V['l11'] - 0.05), (R.end('l15') + 0.05, R.V['l16'] - 0.05)]


def sfx(R, X):
    V = R.V
    for i in range(6): X.add(X.click(.03, 1500, 7000, 200), 0.9 * (i + 1) - 0.15, .08)               # card swipes
    X.add(X.whoosh(.5), V['l1'] - 0.3, .2)
    X.add(X.thump(80, .35), wt(R, 'l1', 'replay') + 0.1, .32)
    X.add(X.thump(110, .25), wt(R, 'l1', 'favorite') + 0.1, .25)
    X.add(X.whoosh(.6), R.SC['tlive'] - 0.2, .25)
    X.add(X.whoosh(.5), R.SC['tlive'] + 3.0 - 0.2, .2)
    X.add(X.thump(90, .3), wt(R, 'l3', 'phonograph'), .3)
    t = wt(R, 'l3', 'phonograph')
    while t < R.end('l3'):
        X.add(X.click(.02, 300, 1500, 120), t, .06); t += 0.32                                       # crank ratchet
    X.add(X.whoosh(.5), V['l4'] - 0.35, .18)
    for i in range(12): X.add(X.blip(880 + 60 * (i % 4), .05), wt(R, 'l4', 'millions') + i * 0.06, .03)
    nz = X.rng.standard_normal(int(R.end('l5') - V['l5']) * 48000 + 48000) * 0.02                     # shellac crackle under the 78
    X.add(nz * (X.rng.random(len(nz)) > 0.997) * 8, V['l5'], .25)
    X.add(X.thump(100, .3), wt(R, 'l5', 'harry'), .25)
    X.add(X.whoosh(.5), wt(R, 'l5', 'helped') - 0.3, .2)
    X.add(X.click(.05, 600, 3000, 90), wt(R, 'l6', 'cassette') + 0.2, .2)
    X.add(X.whoosh(.7), wt(R, 'l6', 'friends') - 0.3, .2)
    X.add(X.click(.06, 500, 2500, 70), wt(R, 'l7', 'sony') + 0.1, .25)                                # Walkman button clunk
    X.add(X.thump(90, .3), wt(R, 'l7', 'sony'), .28)
    X.add(X.whoosh(.5), wt(R, 'l7', 'listening') - 0.2, .2)
    X.add(X.whoosh(.8), V['l8'] - 0.3, .2)
    X.add(X.thump(90, .3), V['l8'] + 0.4, .25)
    X.add(X.whoosh(.4), wt(R, 'l8', 'mp3') - 0.2, .22)
    for i in range(8): X.add(X.click(.015, 2500, 8000, 300), wt(R, 'l8', 'thousands') - 0.3 + i * 0.15, .07)   # scroll wheel ticks
    X.add(X.thump(90, .3), wt(R, 'l9', 'spotify'), .28)
    X.add(X.thump(110, .3), wt(R, 'l10', 'own'), .3)
    X.add(X.whoosh(1.0), wt(R, 'l11', 'stream') - 0.5, .22)
    for i in range(3): X.add(X.blip(1000 + 150 * i, .07), V['l12'] + [0.1, 1.6, 3.0][i], .06)
    X.add(X.thump(90, .35), wt(R, 'l13', '150') - 0.1, .32)
    for i in range(6): X.add(X.blip(700 + 90 * i, .06), wt(R, 'l13', 'cylinder') - 0.2 + i * 0.3, .05)
    for i, kw in enumerate(('Records,', 'cassettes,', 'CDs', 'streaming?')):
        pass
    for k, m in enumerate((74, 78, 81, 86)): X.add(X.bell(X.midi(m), 1.2), R.LT + .05 + k * .1, .035)
