"""Episode covers: python3 covers.py "Line 1" "Line 2" "Line 3 (red)" [out_prefix] ; grid-safe vertical + YouTube thumbnail"""
import cairo, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'engine'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_brand import bg, img, logo
from gfx import *
from pilot import text, TITLE, TERRA, PAPER
PRE = sys.argv[4] if len(sys.argv) >= 5 else ''
L = sys.argv[1:4] if len(sys.argv) >= 4 else ["The Game That", "Taught Computers", "to Learn"]
def card(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-0.015)
    rrect(c, -440, -165, 880, 330, 32); col(c, (0, 0, 0), .3); c.fill()
    rrect(c, -446, -175, 880, 330, 32); col(c, PAPER); c.fill_preserve(); col(c, hx('#2B1A10')); c.set_line_width(9); c.stroke()
    for i, (l, cc) in enumerate(((L[0], hx('#2B1A10')), (L[1], hx('#2B1A10')), (L[2], TERRA))): text(c, l, -6, -68 + 92 * i, TITLE, 86, cc, align='c')
    c.restore()
s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1080, 1920); c = cairo.Context(s); bg(c, 1080, 1920, 540, 1000, 760)
img(c, 'ama_full_watch.png', 250, 900, 1500); logo(c, 540, 330, 1.0); card(c, 540, 600, 1.0)
s.write_to_png(PRE + 'Cover_vertical_1080x1920.png')
s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720); c = cairo.Context(s); bg(c, 1280, 720, 640, 360, 520)
img(c, 'ama_full_watch.png', 800, 40, 1150); logo(c, 420, 120, 0.8); card(c, 420, 400, 0.88)
s.write_to_png(PRE + 'YouTube_thumbnail_1280x720.png')
