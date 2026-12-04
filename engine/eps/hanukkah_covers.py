"""Covers for Ep 07: NOT THE JEWISH CHRISTMAS?! with Ama between a nine-branched hanukkiah and a Christmas tree."""
import sys, os, cairo
K = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
sys.path.insert(0, K + '/engine'); sys.path.insert(0, K + '/brand')
from make_brand import bg, img, logo
from gfx import *
from pilot import text, text_w, TITLE, TERRA, PAPER, INK
import pilot as P
from eps.hanukkah import hanukkiah, xmas_tree
PRE = sys.argv[1]
AW, AH = 606, 1529   # ama_full_watch.png

def headline(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-0.02)
    for i, (l, cc) in enumerate((("NOT THE", (1, 1, 1)), ("JEWISH", (1, 1, 1)), ("CHRISTMAS?!", hx('#F3D27E')))):
        P.text_outline(c, l, 0, i * 128, TITLE, 124, cc, 1.0, align='c', sw=14)
    c.restore()

s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1080, 1920); c = cairo.Context(s); bg(c, 1080, 1920, 540, 1000, 760)
logo(c, 540, 330, 1.0)
headline(c, 540, 520, 1.0)
hanukkiah(c, 190, 1450, 0.34, 0, n_lit=8)
xmas_tree(c, 870, 1520, 0.52, 0)
h = 1100; img(c, 'ama_full_watch.png', 540 - AW * h / AH / 2, 820, h)
s.write_to_png(PRE + 'Cover_vertical_1080x1920.png')

s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720); c = cairo.Context(s); bg(c, 1280, 720, 640, 360, 520)
logo(c, 360, 110, 0.75)
headline(c, 360, 250, 0.64)
h = 800; img(c, 'ama_full_watch.png', 900 - AW * h / AH / 2, 40, h)
hanukkiah(c, 360, 640, 0.3, 0, n_lit=8)
xmas_tree(c, 1170, 660, 0.3, 0)
s.write_to_png(PRE + 'YouTube_thumbnail_1280x720.png')
