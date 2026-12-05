"""Map-driven Short template demo (~15 s, music only, on-screen captions; no voice, no generations).
python3 engine/demos/map_template_demo.py <kit_dir> <out.mp4>"""
import sys, os, math, subprocess, numpy as np
KIT, OUTFILE = sys.argv[1:3]
sys.path.insert(0, os.path.join(KIT, 'engine'))
import cairo
from PIL import Image, ImageDraw, ImageFont
from gfx import *
from pilot import text, INK, PAPER, GOLD, GOLD_HI, TERRA, TEAL, SANS, TITLE
from series import chip
import mapkit as M
import sets

W, H, FPS = 1080, 1920, 30
END = 15.0
WORK = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'map_template_demo'); os.makedirs(WORK + '/f', exist_ok=True)

ENGLAND = (52.4, -1.3)
CITIES = [((40.7, -74.0), "New York"), ((6.5, 3.4), "Lagos"), ((19.1, 72.9), "Mumbai"), ((55.8, 37.6), "Moscow"), ((-23.5, -46.6), "São Paulo")]
cam = M.MapCam.path([(0.0, 30, 10, 150), (1.2, 30, 10, 150), (3.6, 52.4, -1.3, 16), (4.6, 52.4, -1.3, 14),     # world -> England
                     (6.8, 22, -5, 190), (10.6, 20, -5, 200),                                                     # pull back for the spread
                     (11.2, 46, -40, 84), (15.0, 46, -40, 78)])                                                   # the North Atlantic
CUT_IN, CUT_OUT, XF = 4.6, 6.8, 0.4                                       # office cutaway window
SPREAD0 = 7.2; HOP = 0.62

def map_scene(c, t):
    v = cam.at(t)
    M.draw_map(c, v, t)
    ex, ey = v.xy(*ENGLAND)
    if t < 11.0:
        M.pulse(c, ex, ey, t); M.pin(c, ex, ey, ss(3.1, 3.4, t) * 1.0)
        M.city_label(c, ex, ey - 40, "England, 1992", ss(3.3, 3.6, t) * (1 - ss(10.6, 10.9, t)))
    for i, (pos, name) in enumerate(CITIES):                              # one message after another, spreading out
        t0 = SPREAD0 + i * HOP; k = ss(t0, t0 + 0.9, t)
        if k <= 0 or t > 11.0: continue
        pts = M.arc_points(v, ENGLAND, pos, lift=0.22)
        M.route(c, pts, k, width=5)
        if k < 1:
            x, y, an = M.along(pts, k); M.envelope(c, x, y, 0.8, an)
        else:
            x, y = pts[-1]; M.pin(c, x, y, min(1.0, ss(t0 + 0.9, t0 + 1.1, t) * 1.05), TEAL)
            M.city_label(c, x, y - 30, name, ss(t0 + 0.95, t0 + 1.2, t), size=28)
    if t >= 10.6:                                                         # the slow ship vs the fast message
        a = ss(10.8, 11.3, t)
        uk, ny = v.xy(51.5, -8.0), v.xy(41.0, -68.0)
        lane = [(lerp(uk[0], ny[0], i / 59), lerp(uk[1], ny[1], i / 59) - 120 * math.sin(math.pi * i / 59)) for i in range(60)]
        ks = 0.10 + 0.06 * ss(11.3, 15.0, t)                                # the ship barely moves
        sx, sy, _ = M.along(lane, ks)
        if a > 0.02: M.ship(c, sx, sy, 1.5 * a, t, facing=-1)
        if a > 0: chip(c, 540, 1060, "Letter by ship: weeks", 44, PAPER, INK, a)
        ke = ss(12.6, 13.4, t)                                            # the text zips across
        if ke > 0:
            M.route(c, lane, ke, c=GOLD_HI)
            if ke < 1:
                x, y, an = M.along(lane, ke); M.envelope(c, x, y, 0.9, an)
            else:
                chip(c, 540, 1180, "A text: seconds", 50, GOLD, INK, pop_(t, 13.4))
    q = 1 - ss(3.0, 3.4, t)                                               # question banner pinned at the top for the hook
    if q > 0:
        chip(c, 540, 260, "How did texting go global?", 50, PAPER, INK, q)

def pop_(t, t0, d=0.35):
    x = (t - t0) / d
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2

def office_scene(c, t):
    lt = t - CUT_IN
    z = 1.0 + 0.05 * lt
    c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
    msg = "Merry Christmas"; n = int(len(msg) * ss(CUT_IN + 0.5, CUT_IN + 1.6, t))
    sets.office(c, t, msg[:n], envelope_k=ss(CUT_IN + 1.7, CUT_OUT, t), blinks=(CUT_IN + 0.8,))
    c.restore()

def surf(fn, t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); fn(c, t)
    return Image.fromarray(np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0]].copy())

FB = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', 76)
CAPS = [(0.2, 3.0, "Every day, billions of texts…"), (3.2, 4.6, "It started here."), (4.9, 6.6, "One message: Merry Christmas"),
        (7.0, 10.4, "Then it went everywhere."), (11.3, 15.0, "")]
def caption(d, t):
    for s, e, txt in CAPS:
        if s <= t < e and txt:
            w = d.textlength(txt, font=FB)
            if w > 1000:
                a, b = txt.rsplit(' ', 1) if txt.count(' ') > 2 else (txt, '')
                for j, line in enumerate((a, b)):
                    lw = d.textlength(line, font=FB); d.text(((W - lw) / 2, 1380 + j * 96), line, font=FB, fill=(255, 255, 255), stroke_width=7, stroke_fill=(30, 18, 10))
            else:
                d.text(((W - w) / 2, 1380), txt, font=FB, fill=(255, 255, 255), stroke_width=7, stroke_fill=(30, 18, 10))

for i in range(int(END * FPS)):
    t = i / FPS
    if CUT_IN - XF / 2 <= t < CUT_IN + XF / 2: fr = Image.blend(surf(map_scene, t), surf(office_scene, t), ease_io((t - CUT_IN + XF / 2) / XF))
    elif CUT_OUT - XF / 2 <= t < CUT_OUT + XF / 2: fr = Image.blend(surf(office_scene, t), surf(map_scene, t), ease_io((t - CUT_OUT + XF / 2) / XF))
    elif CUT_IN <= t < CUT_OUT: fr = surf(office_scene, t)
    else: fr = surf(map_scene, t)
    caption(ImageDraw.Draw(fr), t)
    fr.save(f'{WORK}/f/{i:04d}.png')

subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{WORK}/f/%04d.png', '-i', f'{KIT}/music/A_Journey_of_Discovery.wav',
                '-filter_complex', f'[1:a]atrim=0:{END},volume=0.5,afade=t=in:d=0.5,afade=t=out:st={END-1.5}:d=1.5,loudnorm=I=-16:TP=-1.5[a]',
                '-map', '0:v', '-map', '[a]', '-t', str(END), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '192k', OUTFILE], check=True)
print('done')
