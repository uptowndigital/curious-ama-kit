"""Test cover (script guide section 12): the claim in 2-4 huge outlined words + a small "Curious Ama #NN" badge + Ama.
python3 cover_claim.py <episode_number> "WORD WORD WORD" <out_prefix> [keyword]
Makes <out_prefix>Cover_claim_1080x1920.png (all text inside the centre 1080x1440, 3:4 grid-safe). The title-card cover
from covers.py stays the default; Ricardo picks."""
import os, sys, cairo
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KIT, 'engine'))
from gfx import *
import pilot as P
import episode as E
from pilot import text_w, TITLE, SANS, INK, GOLD, GOLD_HI, CREAM

num, claim, pre = sys.argv[1], sys.argv[2].upper(), sys.argv[3]
key = sys.argv[4].upper() if len(sys.argv) > 4 else None
W, H = 1080, 1920
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
E.brand_bg(c, 0.0)
sc = 1080 / E.AMA_WAIST.get_height()                                   # Ama, lower half
E.draw_img(c, E.AMA_WAIST, 560 - E.AMA_WAIST.get_width() * sc / 2, H - 1080 + 40, sc)
# claim: one word per line, as big as fits 940 px
words = claim.split(); y = 330
for w in words:
    size = 200
    while size > 90 and text_w(c, w, TITLE, size) > 940: size -= 6
    P.text_outline(c, w, 540, y + size * 0.8, TITLE, size, GOLD_HI if (key and w.strip('?!.,') == key) else (1, 1, 1), 1.0, bold=False, sw=size * 0.16)
    y += size * 0.98
# series badge
b = f"Curious Ama #{int(num):02d}"; bw = text_w(c, b, SANS, 40, True) + 60
rrect(c, 540 - bw / 2, 250, bw, 64, 32); col(c, GOLD); c.fill_preserve(); col(c, INK); c.set_line_width(4); c.stroke()
P.text(c, b, 540, 295, SANS, 40, INK, align='c', bold=True)
s.write_to_png(pre + 'Cover_claim_1080x1920.png')
print('wrote', pre + 'Cover_claim_1080x1920.png')
