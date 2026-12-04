"""Curious Ama · "Hanukkah Is NOT the Jewish Christmas". Approved brief 2026-12-04_Hanukkah_Not_Jewish_Christmas.md (revised edition).
Factual correction permitted by the brief: "more than 160 years" -> "about 160 years" (164 BCE vs. c. 6-4 BCE).
All visuals are drawn: no portraits of Antiochus IV or Judah Maccabee (none survive from life), restrictions shown without violence,
a modest pre-Herodian Temple, a seven-branched Temple menorah and a modern nine-branched hanukkiah (8 lights + raised shamash)."""
import math, random
import cairo
from gfx import *
import pilot as P
import episode as E
import series
from pilot import text, text_w, pop, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI, TERRA, TEAL, SANS, TITLE, HAND, SEPIA_INK
from series import chip, stamp, label, S, W, H, warm_bg
import people

SLUG = 'CuriousAma_Ep_HanukkahNotJewishChristmas'
TITLE_LINES = [("Hanukkah Is NOT", 'ink'), ("the Jewish", 'ink'), ("Christmas", 'terra')]
CAPTION_STYLE = 'wordpop'
KEYWORDS = {"hanukkah", "christmas", "160", "jesus", "jerusalem", "167", "bce", "antiochus", "temple", "maccabees", "judah", "164",
            "dedication", "oil", "one", "eight", "nights", "latkes", "doughnuts", "gift-giving", "different", "rededication", "faith",
            "identity", "histories", "backstory", "year"}
QUESTION = "What's your family's favorite winter holiday tradition?"
SO_GAP = 0.8

LINES = [
    ("h0", "Many Americans think of Hanukkah as the Jewish version of Christmas.", 0.1, "hook"),
    ("h1", "But did you know the event behind Hanukkah happened about 160 years before Jesus was born?", 0.35, "gap"),
    ("h2", "Let's travel back to ancient Jerusalem.", 0.9, "travel"),
    ("h3", "In 167 BCE, a king named Antiochus IV restricted Jewish religious practices and desecrated their sacred Temple.", 0.5, "antiochus"),
    ("h4", "Rather than abandon their faith, a group of Jewish rebels known as the Maccabees fought back.", 0.4, "maccabees"),
    ("h5", "Led by Judah Maccabee, they reclaimed and rededicated the Temple in 164 BCE.", 0.35, "rededicate"),
    ("h6", "That's where the word Hanukkah comes from. It means dedication in Hebrew.", 0.4, "word"),
    ("h7", "According to Jewish tradition, they discovered only enough sacred oil to keep the Temple's lamp burning for one day.", 0.35, "oil"),
    ("h8", "But miraculously, it lasted eight days!", 0.3, "eight"),
    ("h9", "That's why Jewish families celebrate Hanukkah for eight nights, lighting an additional light each evening.", 0.5, "hanukkiah"),
    ("h10", "Even traditional foods like latkes and jelly doughnuts are fried in oil to commemorate the story.", 0.35, "food"),
    ("h11", "So why do Americans associate Hanukkah with Christmas?", 0.45, "why"),
    ("h12", "Because the holidays occur around the same time of year. And as Christmas became increasingly popular in America, gift-giving became a more prominent Hanukkah tradition among American Jewish families.", 0.6, "december"),
    ("h13", "But their religious origins are completely different.", 0.4, "split"),
    ("h14", "Christmas celebrates the birth of Jesus.", 0.25, None),
    ("h15", "Hanukkah commemorates the rededication of the Temple and the perseverance of the Jewish people in preserving their faith and identity.", 0.3, None),
    ("h16", "Two different holidays. Two different histories.", 0.4, "timeline"),
    ("h17", "Everything has a backstory.", 0.4, "end"),
]
SEGMAP = {"h0": [0, 0], "h1": [1, 1], "h2": [2, 2], "h3": [3, 4], "h4": [5, 6], "h5": [7, 8], "h6": [9, 10], "h7": [11, 12], "h8": [13, 13],
          "h9": [14, 15], "h10": [16, 16], "h11": [17, 17], "h12": [18, 20], "h13": [21, 21], "h14": [22, 22], "h15": [23, 24], "h16": [25, 26], "h17": [27, 27]}

SPOKEN = {"160": "one hundred sixty", "167": "one hundred sixty seven", "164": "one hundred sixty four", "bce": "b c e", "iv": "the fourth"}


def wt(R, key, word, occ=0):
    words = R.TEXT[key].split()
    sp = [SPOKEN.get(w.lower().strip('.,!?'), w) for w in words]
    tot = sum(len(s) + 1 for s in sp); acc = 0; n = 0
    for w, s in zip(words, sp):
        if w.lower().strip('.,!?:;') == word.lower():
            if n == occ: return R.V[key] + R.DUR[key] * acc / tot
            n += 1
        acc += len(s) + 1
    raise KeyError(word)


STONE, STONE_D, STONE_L = hx('#D9C39A'), hx('#B39A6E'), hx('#EBDDBE')
SKY0, SKY1 = hx('#F2C27A'), hx('#E9946A')
BLUE = hx('#2F5DA8'); SILVER = hx('#C8CCD4')
TREE, TREE_D = hx('#2E7D4F'), hx('#1F5B39')


# ---------------------------------------------------------------- props
def flame(ctx, x, y, s, t, a=1.0, seed=0.0):
    if a <= 0.02: return
    f = 1 + 0.12 * math.sin(t * 13 + seed * 7) + 0.06 * math.sin(t * 29 + seed)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s * f)
    radial_glow(ctx, 0, -10, 60, GOLD_HI, 0.35 * a)
    ctx.move_to(0, -46); ctx.curve_to(18, -22, 16, 0, 0, 4); ctx.curve_to(-16, 0, -18, -22, 0, -46)
    col(ctx, hx('#FFB23E'), a); ctx.fill()
    ctx.move_to(0, -26); ctx.curve_to(8, -14, 7, 0, 0, 2); ctx.curve_to(-7, 0, -8, -14, 0, -26)
    col(ctx, hx('#FFF2B0'), a); ctx.fill()
    ctx.restore()


def hanukkiah(ctx, x, y, s, t, n_lit=0, shamash=True, a=1.0, metal=GOLD):
    """Modern nine-branched hanukkiah: eight lights in a row at one height + a raised shamash in the centre.
    Candles are added from the right; the newest candle is the leftmost lit one."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -120, 150, 240, 34, 10); col(ctx, metal, a); ctx.fill()                       # foot
    ctx.rectangle(-14, -40, 28, 190); col(ctx, metal, a); ctx.fill()                           # stem
    rrect(ctx, -400, -60, 800, 30, 12); col(ctx, metal, a); ctx.fill()                         # bar
    xs = [-360, -275, -190, -105, 105, 190, 275, 360]
    for i, cx in enumerate(xs):
        rrect(ctx, cx - 26, -82, 52, 26, 6); col(ctx, metal, a); ctx.fill()                      # cups
        lit = (7 - i) < n_lit                                                                    # right to left
        if lit:
            rrect(ctx, cx - 11, -170, 22, 92, 5); col(ctx, [BLUE, CREAM, hx('#8FB8E8')][i % 3], a); ctx.fill()
            flame(ctx, cx, -172, 1.0, t, a, i)
    ctx.rectangle(-14, -150, 28, 110); col(ctx, metal, a); ctx.fill()                         # shamash post (higher)
    rrect(ctx, -26, -172, 52, 26, 6); col(ctx, metal, a); ctx.fill()
    if shamash:
        rrect(ctx, -11, -262, 22, 92, 5); col(ctx, CREAM, a); ctx.fill()
        flame(ctx, 0, -264, 1.0, t, a, 9)
    ctx.restore()


def menorah7(ctx, x, y, s, t, lit=0.0, a=1.0):
    """Seven-branched Temple menorah (oil lamps on top)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    poly(ctx, [(-110, 260), (110, 260), (60, 200), (-60, 200)]); col(ctx, GOLD, a); ctx.fill()
    ctx.rectangle(-14, -150, 28, 360); col(ctx, GOLD, a); ctx.fill()
    for r in (90, 180, 270):
        ctx.new_sub_path(); ctx.arc(0, -150, r, 0, math.pi); col(ctx, GOLD, a); ctx.set_line_width(26); ctx.stroke()
    for i, lx in enumerate((-270, -180, -90, 0, 90, 180, 270)):
        ellipse(ctx, lx, -160, 34, 14); col(ctx, GOLD_HI, a); ctx.fill()
        if lit > 0: flame(ctx, lx, -166, 0.9, t, a * min(1, lit * 7 - i * 0.8 if lit < 1 else 1), i)
    ctx.restore()


def xmas_tree(ctx, x, y, s, t, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-30, 0, 60, 70); col(ctx, hx('#6B4430'), a); ctx.fill()
    for i, (w_, y0) in enumerate(((300, 20), (240, -110), (170, -230))):
        poly(ctx, [(-w_, y0), (w_, y0), (0, y0 - 220)]); col(ctx, TREE if i % 2 == 0 else TREE_D, a); ctx.fill()
    for k, (bx, by, c) in enumerate(((-120, -30, TERRA), (90, -60, GOLD_HI), (-40, -160, BLUE), (60, -250, TERRA), (150, 0, BLUE), (-180, 10, GOLD_HI))):
        circle(ctx, bx, by, 18); col(ctx, c, a * (0.75 + 0.25 * math.sin(t * 4 + k))); ctx.fill()
    ctx.save(); ctx.translate(0, -470); ctx.rotate(t * 0.3)
    pts = []
    for k in range(10):
        r = 52 if k % 2 == 0 else 22; an = -math.pi / 2 + k * math.pi / 5; pts.append((r * math.cos(an), r * math.sin(an)))
    poly(ctx, pts); col(ctx, GOLD_HI, a); ctx.fill(); ctx.restore()
    ctx.restore()


def temple(ctx, x, y, s, t, bright=1.0, a=1.0):
    """Modest stone sanctuary behind a courtyard wall (pre-Herodian; no Herodian colonnades)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-330, -380, 660, 380); col(ctx, mix(STONE_D, STONE, bright), a); ctx.fill()           # sanctuary
    ctx.rectangle(-170, -520, 340, 140); col(ctx, mix(STONE_D, STONE_L, bright), a); ctx.fill()         # porch tower
    for r_ in range(8):
        for c_ in range(10):
            ctx.rectangle(-330 + c_ * 66 + (33 if r_ % 2 else 0), -380 + r_ * 48, 64, 46)
    col(ctx, INK, 0.12 * a); ctx.set_line_width(2); ctx.stroke()
    rrect(ctx, -70, -300, 140, 300, 12); col(ctx, mix(hx('#3A2418'), hx('#FFCF73'), bright), a); ctx.fill()  # doorway glow
    if bright > 0.3: radial_glow(ctx, 0, -150, 240, GOLD_HI, 0.35 * bright * a)
    ctx.rectangle(-520, -110, 1040, 110); col(ctx, mix(STONE_D, STONE, bright * 0.8), a); ctx.fill()  # courtyard wall
    for k in range(13): ctx.rectangle(-520 + k * 80, -140, 50, 34); col(ctx, mix(STONE_D, STONE, bright * 0.8), a); ctx.fill()
    ctx.restore()


def jerusalem_bg(ctx, t, dusk=0.0):
    vgrad(ctx, 0, 0, H, [(0, mix(SKY0, hx('#4A3A5C'), dusk)), (0.6, mix(SKY1, hx('#2A2238'), dusk)), (1, hx('#8A5A3C'))])
    circle(ctx, 820, 420, 90); col(ctx, hx('#FFE7A8'), 0.8 * (1 - dusk)); ctx.fill()
    ctx.move_to(0, 1050)
    for k in range(12): ctx.line_to(k * 100, 980 - 60 * math.sin(k * 0.9) - 30 * math.cos(k * 1.7))
    ctx.line_to(W, 1300); ctx.line_to(0, 1300); ctx.close_path(); col(ctx, mix(hx('#C99B62'), hx('#4A3A40'), dusk)); ctx.fill()
    ctx.rectangle(0, 1180, W, 740); col(ctx, mix(hx('#B98A56'), hx('#3A2C30'), dusk)); ctx.fill()
    P.grain(ctx, t, 0.07)


def city_walls(ctx, y, dusk=0.0):
    ctx.rectangle(0, y - 120, W, 180); col(ctx, mix(STONE, STONE_D, 0.3 + 0.5 * dusk)); ctx.fill()
    for k in range(14): ctx.rectangle(k * 80, y - 150, 48, 34); col(ctx, mix(STONE, STONE_D, 0.3 + 0.5 * dusk)); ctx.fill()
    for tx in (120, 960):
        ctx.rectangle(tx - 70, y - 300, 140, 360); col(ctx, mix(STONE_L, STONE_D, 0.2 + 0.5 * dusk)); ctx.fill()
        for k in range(3): ctx.rectangle(tx - 70 + k * 52, y - 330, 36, 32); col(ctx, mix(STONE_L, STONE_D, 0.2 + 0.5 * dusk)); ctx.fill()


def crown(ctx, x, y, s, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    poly(ctx, [(-120, 60), (120, 60), (140, -60), (70, 0), (0, -80), (-70, 0), (-140, -60)]); col(ctx, GOLD, a); ctx.fill_preserve()
    col(ctx, INK, a); ctx.set_line_width(6); ctx.stroke()
    for gx in (-70, 0, 70): circle(ctx, gx, 30, 14); col(ctx, TERRA, a); ctx.fill()
    ctx.restore()


def scroll(ctx, x, y, s, locked=0.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -150, -100, 300, 200, 10); col(ctx, hx('#F1E2BF'), a); ctx.fill()
    for sx in (-1, 1): rrect(ctx, sx * 150 - 22, -130, 44, 260, 22); col(ctx, hx('#8A5A36'), a); ctx.fill()
    for k in range(5): ctx.move_to(-110, -60 + k * 30); ctx.line_to(110, -60 + k * 30)
    col(ctx, SEPIA_INK, 0.4 * a); ctx.set_line_width(4); ctx.stroke()
    if locked > 0:
        k = ease_io(locked)
        ctx.move_to(-190, -40); ctx.line_to(-190 + 380 * k, 40); col(ctx, hx('#5A5E66'), a); ctx.set_line_width(16); ctx.stroke()
        if k > 0.95:
            rrect(ctx, -40, -10, 80, 70, 10); col(ctx, hx('#5A5E66'), a); ctx.fill()
            ctx.new_sub_path(); ctx.arc(0, -10, 26, math.pi, 2 * math.pi); col(ctx, hx('#5A5E66'), a); ctx.set_line_width(10); ctx.stroke()
    ctx.restore()


def oil_jug(ctx, x, y, s, a=1.0, level=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-40, -170); ctx.line_to(40, -170); ctx.curve_to(40, -120, 120, -100, 120, 20)
    ctx.curve_to(120, 120, -120, 120, -120, 20); ctx.curve_to(-120, -100, -40, -120, -40, -170); ctx.close_path()
    col(ctx, hx('#B86A3C'), a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(6); ctx.stroke()
    ctx.new_sub_path(); ctx.arc(120, -40, 50, -1.2, 1.2); col(ctx, INK, a); ctx.set_line_width(10); ctx.stroke()
    ctx.move_to(-110, 0); ctx.line_to(110, 0); col(ctx, GOLD_HI, 0.8 * a); ctx.set_line_width(8); ctx.stroke()
    ctx.restore()


def latke(ctx, x, y, r, a=1.0, seed=0):
    rng = random.Random(seed)
    pts = [(x + r * (1 + 0.08 * rng.uniform(-1, 1)) * math.cos(k * math.pi / 8), y + 0.55 * r * (1 + 0.08 * rng.uniform(-1, 1)) * math.sin(k * math.pi / 8)) for k in range(16)]
    smooth_poly(ctx, pts); col(ctx, hx('#D9963E'), a); ctx.fill()
    for k in range(10):
        ctx.move_to(x + rng.uniform(-r, r) * 0.7, y + rng.uniform(-r, r) * 0.3); ctx.rel_line_to(rng.uniform(10, 30), rng.uniform(-6, 6))
    col(ctx, hx('#9C5A1E'), a); ctx.set_line_width(4); ctx.stroke()


def doughnut(ctx, x, y, r, a=1.0):
    ellipse(ctx, x, y, r, r * 0.75); col(ctx, hx('#D79A4E'), a); ctx.fill()
    ellipse(ctx, x, y - r * 0.15, r * 0.95, r * 0.6); col(ctx, hx('#F7F1E6'), a); ctx.fill()           # powdered sugar
    ellipse(ctx, x + r * 0.3, y - r * 0.05, r * 0.22, r * 0.14); col(ctx, hx('#B3203A'), a); ctx.fill()  # jelly


def gift(ctx, x, y, w, c, a=1.0, rib=GOLD_HI):
    ctx.rectangle(x - w / 2, y - w / 2, w, w); col(ctx, c, a); ctx.fill()
    ctx.rectangle(x - w * 0.08, y - w / 2, w * 0.16, w); ctx.rectangle(x - w / 2, y - w * 0.08, w, w * 0.16); col(ctx, rib, a); ctx.fill()
    ellipse(ctx, x - w * 0.15, y - w / 2 - 12, w * 0.16, w * 0.09); ellipse(ctx, x + w * 0.15, y - w / 2 - 12, w * 0.16, w * 0.09); col(ctx, rib, a); ctx.fill()


def calendar(ctx, x, y, s, t, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -400, -300, 800, 600, 30); col(ctx, PAPER, a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(6); ctx.stroke()
    rrect(ctx, -400, -300, 800, 120, 30); col(ctx, TERRA, a); ctx.fill(); ctx.rectangle(-400, -220, 800, 40); col(ctx, TERRA, a); ctx.fill()
    text(ctx, "DECEMBER", 0, -215, TITLE, 64, CREAM, a, align='c')
    for d in range(31):
        r, c = divmod(d + 2, 7)
        cx = -330 + c * 110; cy = -120 + r * 82
        text(ctx, str(d + 1), cx, cy + 12, SANS, 32, INK, 0.75 * a, align='c', bold=True)
    ctx.restore()


TUNICS = [hx(c) for c in ('#8A5A36', '#5A6E8C', '#B86A3C', '#6B7A3A', '#7A4A5A')]


def maccabee(i, skin=None):
    sk = [hx('#C68E62'), hx('#A26B48'), hx('#D8A47E'), hx('#8D5A3B'), hx('#B9805A')][i % 5]
    return dict(skin=sk, hair=hx('#2A1C14'), hs='short', shirt=TUNICS[i % 5], pants=mix(TUNICS[i % 5], INK, 0.3))


def shield(ctx, x, y, r, c, a=1.0):
    circle(ctx, x, y, r); col(ctx, c, a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(5); ctx.stroke()
    circle(ctx, x, y, r * 0.3); col(ctx, GOLD, a); ctx.fill()


def _flash(ctx, lt, d=0.14):
    if lt < d: col(ctx, (1, 0.97, 0.88), 0.8 * (1 - lt / d)); ctx.paint()


# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t, lt, R):
    """Two separate displays with a big question between them."""
    warm_bg(ctx, t, 'night')
    hanukkiah(ctx, 290, 800, 0.62, t, n_lit=1)
    xmas_tree(ctx, 800, 900, 0.82, t)
    rrect(ctx, 0, 1000, W, 30, 0); col(ctx, hx('#5A3826')); ctx.fill()
    s_ = pop(t, wt(R, 'h0', 'jewish') - 0.1, 0.35)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 560); S(ctx, s_)
        circle(ctx, 0, 0, 80); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "=", 0, 34, TITLE, 110, INK, align='c'); ctx.restore()
    chip(ctx, 540, 300, "“The Jewish Christmas”?", 54, GOLD, INK, 1.0)
    chip(ctx, 290, 1110, "Hanukkah", 48, BLUE, CREAM, pop(lt, 0.3, 0.3))
    chip(ctx, 800, 1110, "Christmas", 48, TREE, CREAM, pop(lt, 0.6, 0.3))


def bce_timeline(ctx, t, x0, x1, y, k, labels, a=1.0):
    ctx.move_to(x0, y); ctx.line_to(lerp(x0, x1, ease_io(k)), y); col(ctx, CREAM, a); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    for (fx, top, bot, c, ta) in labels:
        aa = a * ta
        if aa <= 0.02: continue
        xx = lerp(x0, x1, fx)
        circle(ctx, xx, y, 20); col(ctx, c, aa); ctx.fill_preserve(); col(ctx, INK, aa); ctx.set_line_width(5); ctx.stroke()
        text(ctx, top, xx, y - 50, TITLE, 58, c, aa, align='c')
        text(ctx, bot, xx, y + 70, SANS, 34, CREAM, aa, align='c', bold=True)


def sc_gap(ctx, t, lt, R):
    """164 BCE vs. c. 6-4 BCE: about 160 years apart."""
    v = R.V['h1']
    warm_bg(ctx, t, 'night')
    k = ss(v + 0.3, wt(R, 'h1', 'jesus'), t)
    tb = wt(R, 'h1', 'jesus')
    labels = [(0.0, "164 BCE", "Temple rededicated", GOLD_HI, pop(t, v + 0.6, 0.3)),
              (1.0, "c. 6–4 BCE", "Jesus is born", hx('#9FD9A8'), pop(t, tb, 0.3))]
    hanukkiah(ctx, 270, 610, 0.36, t, n_lit=8)
    if t > tb: xmas_tree(ctx, 800, 680, 0.4, t, min(1, pop(t, tb, 0.3)))
    bce_timeline(ctx, t, 270, 800, 840, k, labels)
    s_ = pop(t, wt(R, 'h1', '160') - 0.1, 0.35)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 1080); S(ctx, s_); ctx.rotate(-0.03)
        rrect(ctx, -330, -80, 660, 160, 26); col(ctx, GOLD); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "about 160 years", 0, 22, TITLE, 64, INK, align='c'); ctx.restore()
    chip(ctx, 540, 290, "Hanukkah came first", 52, CREAM, INK, pop(lt, 0.2, 0.3))


def sc_travel(ctx, t, lt, R):
    if lt < 3.0:
        series.scene_title(ctx, t, lt, R); return
    ll = lt - 3.0
    jerusalem_bg(ctx, t)
    city_walls(ctx, 1180)
    chip(ctx, 540, 300, "Ancient Jerusalem", 56, GOLD, INK, pop(ll, 0.05, 0.3))
    _flash(ctx, ll)


def sc_antiochus(ctx, t, lt, R):
    V = R.V; v = V['h3']
    t_r = wt(R, 'h3', 'restricted'); t_d = wt(R, 'h3', 'desecrated')
    dusk = ss(t_d - 0.2, t_d + 0.8, t)
    jerusalem_bg(ctx, t, 0.3 + 0.6 * dusk)
    temple(ctx, 540, 1180, 0.85, t, bright=1 - 0.8 * dusk)
    stamp(ctx, t, v + 0.1, 540, 330, "167 BCE", fill=GOLD, ink=INK, size=82, w=460, rot=-0.04)
    k = pop(t, wt(R, 'h3', 'king'), 0.35) * (1 - ss(t_r - 0.2, t_r, t))
    if k > 0.02:
        crown(ctx, 540, 560, 1.1 * min(k, 1.05))
        ctx.save(); ctx.translate(540, 760); S(ctx, min(k, 1.08)); ctx.rotate(-0.02)
        rrect(ctx, -360, -80, 720, 160, 22); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "Antiochus IV", 0, -6, TITLE, 60, INK, align='c')
        text(ctx, "Seleucid king", 0, 50, SANS, 34, TERRA, align='c', bold=True)
        ctx.restore()
    if t >= t_r + 0.02:
        a = pop(t, t_r + 0.02, 0.3)
        scroll(ctx, 540, 640, 1.0 * min(a, 1.05), locked=ss(t_r + 0.3, t_r + 1.0, t))
        chip(ctx, 540, 860, "Jewish practice restricted", 44, TERRA, CREAM, pop(t, t_r + 0.6, 0.3) * (1 - ss(t_d - 0.2, t_d, t)))
    if t > t_d: chip(ctx, 540, 860, "the Temple desecrated", 44, hx('#4A3A40'), CREAM, pop(t, t_d, 0.3))


def sc_maccabees(ctx, t, lt, R):
    V = R.V; v = V['h4']
    tm = wt(R, 'h4', 'maccabees')
    jerusalem_bg(ctx, t, 0.5)
    city_walls(ctx, 1000, 0.5)
    for i in range(5):
        x = 150 + i * 195; g = 1260 + (i % 2) * 30; sc = 0.92 + 0.06 * (i % 2)
        a = pop(t, v + 0.2 + i * 0.25, 0.3)
        if a <= 0: continue
        people.person(ctx, x, g, sc * min(a, 1.0), maccabee(i), t, pose='stand' if i != 2 else 'wave', look=(0, -0.2), mouth='flat',
                      brow=-0.3, seed=i * 0.7)
        if i != 2: shield(ctx, x + 50 * sc, g - 250 * sc, 62 * sc * min(a, 1.0), [TERRA, BLUE, GOLD, TEAL, TERRA][i])
    chip(ctx, 540, 300, "Keep the faith", 54, CREAM, INK, pop(lt, 0.3, 0.3) * (1 - ss(tm - 0.2, tm, t)))
    stamp(ctx, t, tm, 540, 330, "THE MACCABEES", fill=GOLD, ink=INK, size=70, w=680, rot=-0.03)


def sc_rededicate(ctx, t, lt, R):
    V = R.V; v = V['h5']
    tr = wt(R, 'h5', 'rededicated')
    br = ss(tr - 0.3, tr + 1.2, t)
    jerusalem_bg(ctx, t, 0.5 * (1 - br))
    temple(ctx, 540, 1180, 0.85, t, bright=0.25 + 0.75 * br)
    for i in range(3):
        a = pop(t, v + 0.5 + i * 0.2, 0.3)
        if a > 0: people.person(ctx, 170 + i * 120 if i < 2 else 900, 1300, 0.7 * min(a, 1.0), maccabee(i + 1), t, pose='wave' if br > 0.5 else 'stand',
                                look=(1 if i < 2 else -1, -0.3), mouth='grin' if br > 0.5 else 'smile', face_dir=1 if i < 2 else -1, seed=i)
    n = pop(t, wt(R, 'h5', 'judah'), 0.35) * (1 - ss(tr - 0.2, tr, t))
    if n > 0.02:
        ctx.save(); ctx.translate(540, 560); S(ctx, min(n, 1.08)); ctx.rotate(-0.02)
        rrect(ctx, -330, -70, 660, 140, 22); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "Judah Maccabee", 0, 22, TITLE, 62, INK, align='c'); ctx.restore()
    stamp(ctx, t, tr, 540, 345, "164 BCE", "TEMPLE REDEDICATED", fill=GOLD, ink=INK, size=82, w=640, rot=-0.04)


def sc_word(ctx, t, lt, R):
    V = R.V; v = V['h6']
    warm_bg(ctx, t, 'paper')
    s_ = pop(lt, 0.2, 0.35)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 620); S(ctx, s_)
        text(ctx, "Hanukkah", 0, 0, TITLE, 150, BLUE, align='c'); ctx.restore()
    s2 = pop(t, wt(R, 'h6', 'dedication') - 0.1, 0.35)
    if s2 > 0:
        ctx.save(); ctx.translate(540, 830); S(ctx, s2); ctx.rotate(-0.03)
        rrect(ctx, -360, -80, 720, 160, 26); col(ctx, GOLD); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "= “dedication”", 0, 26, TITLE, 74, INK, align='c'); ctx.restore()
    chip(ctx, 540, 1060, "in Hebrew", 46, CREAM, INK, pop(t, wt(R, 'h6', 'hebrew'), 0.3))


def sc_oil(ctx, t, lt, R):
    V = R.V; v = V['h7']
    warm_bg(ctx, t, 'spot')
    to = wt(R, 'h7', 'oil')
    menorah7(ctx, 540, 640, 0.95, t, lit=ss(wt(R, 'h7', 'lamp'), wt(R, 'h7', 'lamp') + 0.8, t))
    a = pop(t, to - 0.3, 0.35)
    if a > 0: oil_jug(ctx, 540, 1060, 0.7 * min(a, 1.05))
    chip(ctx, 540, 300, "According to Jewish tradition", 44, CREAM, INK, pop(lt, 0.2, 0.3))
    if t > wt(R, 'h7', 'one'): stamp(ctx, t, wt(R, 'h7', 'one'), 800, 1150, "1 DAY", fill=TERRA, ink=CREAM, size=60, w=300, rot=0.06)


def sc_eight(ctx, t, lt, R):
    V = R.V; v = V['h8']
    warm_bg(ctx, t, 'spot')
    menorah7(ctx, 540, 640, 0.95, t, lit=1.0)
    te = wt(R, 'h8', 'eight')
    n = 1 + int(7 * ease_io(ss(v + 0.2, te + 0.2, t)))
    ctx.save(); ctx.translate(540, 1080)
    rrect(ctx, -280, -90, 560, 180, 30); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(7); ctx.stroke()
    text(ctx, f"day {n}", 0, 34, TITLE, 96, TERRA if n == 8 else INK, align='c'); ctx.restore()
    stamp(ctx, t, te + 0.25, 540, 330, "8 DAYS", fill=GOLD, ink=INK, size=86, w=440, rot=-0.04)


def sc_hanukkiah(ctx, t, lt, R):
    V = R.V; v = V['h9']
    warm_bg(ctx, t, 'night')
    ta = wt(R, 'h9', 'additional') - 0.2
    n = 1 + int(7.99 * ss(ta, R.end('h9') + 0.2, t))                                             # night 1 -> 8
    hanukkiah(ctx, 520, 840, 0.92, t, n_lit=n)
    ctx.save(); ctx.translate(540, 1110)
    rrect(ctx, -240, -60, 480, 120, 30); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    text(ctx, f"night {n}", 0, 24, TITLE, 64, INK, align='c'); ctx.restore()
    chip(ctx, 540, 290, "8 nights", 58, GOLD, INK, pop(t, wt(R, 'h9', 'eight'), 0.3))
    a = ss(v + 1.0, v + 1.3, t)
    if a > 0:
        ctx.move_to(520, 545); ctx.line_to(520, 490); col(ctx, CREAM, a); ctx.set_line_width(4); ctx.stroke()
        label(ctx, "shamash (helper light)", 520, 455, a, size=30)
    label(ctx, "Hanukkah 2026 · Dec 4–12", 540, 1230, ss(v + 0.5, v + 0.8, t), size=32)


def sc_food(ctx, t, lt, R):
    V = R.V; v = V['h10']
    warm_bg(ctx, t, 'paper')
    tl = wt(R, 'h10', 'latkes'); td = wt(R, 'h10', 'jelly')
    a = pop(t, tl - 0.1, 0.35)
    if a > 0:
        ctx.save(); ctx.translate(310, 700); S(ctx, min(a, 1.05))
        ellipse(ctx, 0, 30, 230, 110); col(ctx, hx('#2B2C30')); ctx.fill()                     # pan
        ctx.move_to(220, 40); ctx.line_to(420, 70); col(ctx, hx('#2B2C30')); ctx.set_line_width(26); ctx.stroke()
        for k, (lx, ly) in enumerate(((-90, 10), (60, 0), (-10, 60))): latke(ctx, lx, ly, 75, 1.0, k)
        for k in range(6):
            ph = (t * 1.5 + k / 6) % 1
            circle(ctx, -150 + k * 55, 20 - 90 * ph, 6); col(ctx, GOLD_HI, 0.8 * (1 - ph)); ctx.fill()
        ctx.restore()
        chip(ctx, 310, 920, "latkes", 48, GOLD, INK, pop(t, tl, 0.3))
    b = pop(t, td - 0.1, 0.35)
    if b > 0:
        ctx.save(); ctx.translate(780, 760); S(ctx, min(b, 1.05))
        ellipse(ctx, 0, 60, 200, 60); col(ctx, CREAM); ctx.fill()
        for k, (dx, dy) in enumerate(((-80, 20), (80, 20), (0, -40))): doughnut(ctx, dx, dy, 80)
        ctx.restore()
        chip(ctx, 780, 920, "jelly doughnuts", 44, TERRA, CREAM, pop(t, td + 0.2, 0.3))
    stamp(ctx, t, wt(R, 'h10', 'oil') - 0.1, 540, 1170, "FRIED IN OIL", fill=GOLD, ink=INK, size=64, w=560, rot=-0.03)
    chip(ctx, 540, 300, "Hanukkah foods", 52, BLUE, CREAM, pop(lt, 0.2, 0.3))


def sc_why(ctx, t, lt, R):
    warm_bg(ctx, t, 'wall')
    hanukkiah(ctx, 300, 800, 0.5, t, n_lit=3)
    xmas_tree(ctx, 800, 880, 0.7, t)
    s_ = pop(lt, 0.3, 0.35)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 600); S(ctx, s_ * (1 + 0.04 * math.sin(t * 5)))
        text(ctx, "?", 0, 60, TITLE, 220, GOLD_HI, align='c'); ctx.restore()
    chip(ctx, 540, 300, "Why the mix-up?", 56, GOLD, INK, pop(lt, 0.15, 0.3))


def sc_december(ctx, t, lt, R):
    V = R.V; v = V['h12']
    tg = wt(R, 'h12', 'gift-giving'); tc = wt(R, 'h12', 'christmas')
    warm_bg(ctx, t, 'paper')
    if t < tc - 0.2:
        calendar(ctx, 540, 760, 1.0, t)
        a = pop(t, v + 1.2, 0.35)
        if a > 0:                                                                                 # 2026: Hanukkah Dec 4-12, Christmas Dec 25
            for d in range(4, 13):
                r, c = divmod(d - 1 + 2, 7)
                circle(ctx, 540 - 330 + c * 110, 760 - 120 + r * 82, 34 * min(a, 1)); col(ctx, BLUE, 0.35); ctx.fill()
            r, c = divmod(25 - 1 + 2, 7)
            circle(ctx, 540 - 330 + c * 110, 760 - 120 + r * 82, 34 * min(a, 1)); col(ctx, TREE, 0.45); ctx.fill()
        chip(ctx, 300, 1160, "Hanukkah 2026", 38, BLUE, CREAM, a)
        chip(ctx, 790, 1160, "Christmas", 38, TREE, CREAM, a)
        chip(ctx, 540, 300, "same time of year", 52, GOLD, INK, pop(t, wt(R, 'h12', 'same'), 0.3))
    else:
        ll = t - (tc - 0.2)
        xmas_tree(ctx, 740, 760, 0.55, t, min(1, pop(ll, 0.0, 0.3)))
        chip(ctx, 740, 900, "Christmas grows in America", 34, TREE, CREAM, pop(ll, 0.2, 0.3))
        hanukkiah(ctx, 300, 780, 0.42, t, n_lit=4)
        for i, (gx, gy, c) in enumerate(((210, 1030, TERRA), (330, 1045, BLUE), (450, 1025, TEAL))):
            a = pop(t, tg + i * 0.25, 0.3)
            if a > 0: gift(ctx, gx, gy, 100 * min(a, 1.05), c)
        chip(ctx, 540, 300, "more Hanukkah gifts", 52, GOLD, INK, pop(t, tg + 0.2, 0.3))
        label(ctx, "By the 1920s, U.S. Yiddish papers advertised Hanukkah gifts", 540, 1140, ss(tg + 1.0, tg + 1.3, t), size=26)
        _flash(ctx, ll)


def sc_split(ctx, t, lt, R):
    """Two panels: Christmas (birth of Jesus) | Hanukkah (Temple rededication, faith and identity)."""
    V = R.V
    th = V['h14']; tk = V['h15']
    vgrad(ctx, 0, 0, H, [(0, hx('#1F3A2E')), (1, hx('#132A20'))], w=540)
    ctx.save(); ctx.rectangle(540, 0, 540, H); ctx.clip()
    vgrad(ctx, 0, 0, H, [(0, hx('#1D2A4A')), (1, hx('#121B33'))]); ctx.restore()
    P.grain(ctx, t, 0.07)
    ctx.rectangle(534, 180, 12, 1100); col(ctx, GOLD); ctx.fill()
    chip(ctx, 540, 300, "Different origins", 52, GOLD, INK, pop(lt, 0.2, 0.3))
    a1 = pop(t, th - 0.2, 0.35)
    if a1 > 0:
        xmas_tree(ctx, 270, 900, 0.55 * min(a1, 1.05), t)
        chip(ctx, 270, 1050, "Christmas", 42, TREE, CREAM, a1)
        chip(ctx, 270, 1150, "birth of Jesus", 34, CREAM, INK, pop(t, wt(R, 'h14', 'birth'), 0.3))
    a2 = pop(t, tk - 0.2, 0.35)
    if a2 > 0:
        temple(ctx, 760, 700, 0.3 * min(a2, 1.05), t, bright=1.0)
        hanukkiah(ctx, 760, 920, 0.34 * min(a2, 1.05), t, n_lit=8)
        chip(ctx, 760, 1050, "Hanukkah", 42, BLUE, CREAM, a2)
        chip(ctx, 760, 1150, "Temple rededicated", 30, CREAM, INK, pop(t, wt(R, 'h15', 'rededication'), 0.3))
        chip(ctx, 760, 1230, "faith & identity", 30, GOLD, INK, pop(t, wt(R, 'h15', 'faith'), 0.3))


def sc_timeline(ctx, t, lt, R):
    V = R.V; v = V['h16']
    warm_bg(ctx, t, 'night')
    labels = [(0.0, "164 BCE", "Hanukkah", hx('#8FB8E8'), 1.0), (1.0, "c. 6–4 BCE", "Christmas", hx('#9FD9A8'), 1.0)]
    bce_timeline(ctx, t, 270, 800, 760, 1.0, labels)
    stamp(ctx, t, v + 0.1, 540, 480, "2 HOLIDAYS", fill=BLUE, ink=CREAM, size=70, w=560, rot=-0.04)
    stamp(ctx, t, wt(R, 'h16', 'histories') - 0.5, 540, 1060, "2 HISTORIES", fill=GOLD, ink=INK, size=70, w=560, rot=0.03)


def sc_end(ctx, t, lt, R):
    V = R.V
    warm_bg(ctx, t, 'night')
    hanukkiah(ctx, 290, 1050, 0.45, t, n_lit=1)
    xmas_tree(ctx, 800, 1110, 0.5, t)
    s_ = pop(t, V['h17'] + 0.05, 0.4)
    if s_ > 0:
        ctx.save(); ctx.translate(540, 520); S(ctx, s_ * 1.12); ctx.rotate(-0.03)
        rrect(ctx, -430, -90, 860, 200, 30); col(ctx, (0, 0, 0), 0.25); ctx.fill()
        rrect(ctx, -430, -100, 860, 200, 30); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
        text(ctx, "Everything has", 0, -10, TITLE, 64, INK, align='c')
        text(ctx, "a backstory.", 0, 64, TITLE, 64, TERRA, align='c')
        ctx.restore()


SCENES = {"hook": sc_hook, "gap": sc_gap, "travel": sc_travel, "antiochus": sc_antiochus, "maccabees": sc_maccabees,
          "rededicate": sc_rededicate, "word": sc_word, "oil": sc_oil, "eight": sc_eight, "hanukkiah": sc_hanukkiah, "food": sc_food,
          "why": sc_why, "december": sc_december, "split": sc_split, "timeline": sc_timeline, "end": sc_end}


def DIPS(R):
    return [(R.end('h11') + 0.05, R.V['h12'] - 0.05)]


def sfx(R, X):
    V = R.V
    X.add(X.thump(110, .25), wt(R, 'h0', 'jewish') - 0.1, .25)
    X.add(X.whoosh(.5), V['h1'] - 0.3, .2)
    X.add(X.thump(90, .3), wt(R, 'h1', '160') - 0.1, .28)
    X.add(X.whoosh(.7), R.SC['travel'] - 0.2, .25)
    X.add(X.whoosh(.6), R.SC['travel'] + 3.0 - 0.2, .22)
    X.add(X.thump(90, .3), V['h3'] + 0.1, .28)
    X.add(X.click(.05, 400, 2000, 60), wt(R, 'h3', 'restricted') + 1.0, .25)                           # lock clicks shut
    X.add(X.whoosh(.5), V['h4'] - 0.3, .18)
    X.add(X.thump(80, .35), wt(R, 'h4', 'maccabees'), .3)
    X.add(X.thump(90, .3), wt(R, 'h5', 'rededicated'), .28)
    for k, m in enumerate((72, 76, 79)): X.add(X.bell(X.midi(m), 1.0), wt(R, 'h5', 'rededicated') + 0.2 + k * .12, .04)
    X.add(X.thump(220, .12), wt(R, 'h6', 'dedication') - 0.1, .22)
    X.add(X.whoosh(.5), V['h7'] - 0.3, .18)
    X.add(X.thump(110, .25), wt(R, 'h7', 'one'), .22)
    for i in range(7): X.add(X.blip(700 + 70 * i, .07), V['h8'] + 0.2 + i * (wt(R, 'h8', 'eight') - V['h8']) / 7, .05)
    X.add(X.thump(90, .35), wt(R, 'h8', 'eight') + 0.25, .3)
    ta = wt(R, 'h9', 'additional') - 0.2
    for i in range(8): X.add(X.bell(X.midi(84 + (i % 4)), .5), ta + i * (R.end('h9') + 0.2 - ta) / 8, .025)
    X.add(X.whoosh(.5), V['h10'] - 0.3, .18)
    X.add(X.thump(100, .3), wt(R, 'h10', 'oil') - 0.1, .25)
    X.add(X.whoosh(.5), V['h12'] - 0.4, .18)
    for i in range(3): X.add(X.thump(220, .1), wt(R, 'h12', 'gift-giving') + i * 0.25, .18)
    X.add(X.whoosh(.6), V['h13'] - 0.3, .2)
    X.add(X.thump(90, .3), V['h16'] + 0.1, .28)
    X.add(X.thump(90, .3), wt(R, 'h16', 'histories') - 0.5, .28)
    for k, m in enumerate((74, 78, 81, 86)): X.add(X.bell(X.midi(m), 1.2), R.LT + .05 + k * .1, .035)
