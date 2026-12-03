BRAND_NAME = "Curious Ama"
import sys, math, random, cairo
import os
_KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_KIT, 'engine'))
from gfx import *
from pilot import text, font, CREAM, GOLD_HI, TITLE, HAND
A = os.path.join(_KIT, 'ama_images') + '/'
def bg(c, W, H, cx, cy, R):
    g = cairo.LinearGradient(0, 0, 0, H)
    for p, h in ((0, '#163F44'), (0.55, '#2F7D7A'), (1, '#1B4E4C')): g.add_color_stop_rgb(p, *hx(h)[:3])
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    c.set_line_width(2)
    for i in range(-2, int(W / 100) + 3):
        c.move_to(i * 100, 0); c.curve_to(i * 100 + 60, H / 3, i * 100 - 60, 2 * H / 3, i * 100, H)
    for j in range(0, int(H / 100) + 2):
        c.move_to(0, j * 100); c.curve_to(W / 3, j * 100 - 30, 2 * W / 3, j * 100 + 30, W, j * 100)
    col(c, CREAM, 0.06); c.stroke()
    c.save(); c.translate(cx, cy); c.scale(R / 760, R / 760); c.rotate(0.2)
    for k in range(16):
        L = 760 if k % 4 == 0 else (520 if k % 2 == 0 else 340)
        c.save(); c.rotate(k * math.pi / 8); poly(c, [(0, -L), (L * .05, 0), (0, L * .04), (-L * .05, 0)]); col(c, GOLD_HI, .09); c.fill(); c.restore()
    for r in (300, 470, 640):
        circle(c, 0, 0, r); col(c, GOLD_HI, .1); c.set_line_width(4); c.stroke()
    c.restore()
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, R * 1.1); g.add_color_stop_rgba(0, 1, .89, .63, .2); g.add_color_stop_rgba(1, 1, .89, .63, 0)
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    rng = random.Random(11)
    for i in range(int(W * H / 50000)):
        circle(c, rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 4)); col(c, GOLD_HI, rng.uniform(.2, .55)); c.fill()
def logo(c, x, y, s, align='c'):
    c.save(); c.translate(x, y); c.scale(s, s); font(c, TITLE, 74)
    e = c.text_extents(BRAND_NAME); x0 = -e.width / 2 - e.x_bearing if align == 'c' else -e.x_bearing
    for dx, dy, sh in ((4, 5, 1), (0, 0, 0)):
        c.move_to(x0 + dx, dy); c.text_path(BRAND_NAME)
        if sh: col(c, (0, 0, 0), .35); c.fill()
        else:
            col(c, hx('#4A2412')); c.set_line_width(10); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); col(c, CREAM); c.fill()
    tx = 0 if align == 'c' else e.width / 2
    text(c, "Everything has a backstory.", tx, 62, "Lora", 36, GOLD_HI, 1, align='c', italic=True, bold=True)
    c.restore()
def img(c, f, x, y, h, fade=False):
    s = cairo.ImageSurface.create_from_png(A + f); k = h / s.get_height()
    c.save(); c.translate(x, y); c.scale(k, k); c.set_source_surface(s, 0, 0); c.get_source().set_filter(cairo.FILTER_BEST)
    if fade:
        m = cairo.LinearGradient(0, s.get_height() * .7, 0, s.get_height()); m.add_color_stop_rgba(0, 0, 0, 0, 1); m.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.mask(m)
    else: c.paint()
    c.restore()
    return s.get_width() * k
def out(W, H, name, draw):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); draw(c, W, H); s.write_to_png(f'{name}.png')

# Profile photo 1080x1080 (shown as a circle): Ama's face centered
def prof(c, W, H):
    bg(c, W, H, 540, 600, 620)
    h = 1010; w = 1312 * h / 1199          # whole hair inside the circle
    img(c, 'ama_bust_full_hair.png', 540 - w / 2 + 10, 95, h)
if __name__ == '__main__': out(1080, 1080, 'profile_1080', prof)

# YouTube banner 2560x1440, safe area 1546x423 centered (y 508..931)
def yt(c, W, H):
    bg(c, W, H, 1280, 720, 900)
    img(c, 'ama_bust_full_hair.png', 1650, 505, 440, fade=True)
    logo(c, 1100, 690, 1.45)
    text(c, "History • Science • Art", 1100, 850, "Inter", 40, CREAM, .9, align='c', bold=True)
if __name__ == '__main__': out(2560, 1440, 'youtube_banner_2560x1440', yt)

# Facebook cover 1640x856, key content in the centre (mobile-safe ~1280x624)
def fb(c, W, H):
    bg(c, W, H, 820, 430, 640)
    img(c, 'ama_bust_full_hair.png', 840, 140, 720)
    logo(c, 590, 400, 1.12)
    text(c, "History • Science • Art", 590, 560, "Inter", 40, CREAM, .9, align='c', bold=True)
    text(c, "Stay curious.", 590, 650, HAND, 64, GOLD_HI, 1, align='c')
if __name__ == '__main__': out(1640, 856, 'facebook_cover_1640x856', fb)

# X / Twitter header 1500x500
def x(c, W, H):
    bg(c, W, H, 750, 250, 420)
    img(c, 'ama_bust_full_hair.png', 980, 25, 480)
    logo(c, 700, 230, 1.2)
    text(c, "History • Science • Art", 700, 360, "Inter", 34, CREAM, .9, align='c', bold=True)
if __name__ == '__main__': out(1500, 500, 'x_header_1500x500', x)
