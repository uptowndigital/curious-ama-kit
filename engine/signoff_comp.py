"""Reusable sign-off: Higgsfield green-screen Ama keyed over the animated brand background (spinning compass),
with logo, 'Follow for more stories' and the episode's comment question. Usage:
python3 signoff_comp.py <hf_clip.mp4> <ep_start> <line_time> <end> "<comment question>" <out.mp4>
ep_start/line_time/end are episode times; MOUTH = when her line starts inside the Higgsfield clip."""
import os, sys, subprocess, cairo
import episode as E
from gfx import *
from pilot import text, text_outline, pop, SANS, GOLD, INK
from series import chip, wrap
clip, S, LT, END, Q, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5], sys.argv[6]
FPS, W, H = 30, 1080, 1920
MOUTH = float(os.environ.get('MOUTH', 1.74))   # when her line starts inside the Higgsfield clip
dur = END - S; n = int(round(dur * FPS)); off = MOUTH - (LT - S)   # where to start reading the clip
os.makedirs('so_bg', exist_ok=True); os.makedirs('so_fg', exist_ok=True)
for f in range(n):
    t = S + f / FPS
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); E.brand_bg(c, t, warm=0.35)
    s.write_to_png(f'so_bg/{f:04d}.png')
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    E.logo_small(c, 520, 260, ss(S, S + 0.4, t), 0.85)
    chip(c, 510, 1430, "Follow for more stories", 48, GOLD, INK, pop(t, LT + 0.7, 0.35))
    a = ss(LT + 1.0, LT + 1.3, t)
    if a > 0:
        lines = wrap(c, Q, SANS, 50, 760, True); h = 70 * len(lines) + 100
        text_outline(c, "COMMENT BELOW", 510, 1210 - h / 2 + 58, SANS, 38, GOLD, a)
        for i, l in enumerate(lines): text_outline(c, l, 510, 1210 - h / 2 + 125 + i * 72, SANS, 54, (1, 1, 1), a)
    if f < 6: col(c, (1, 0.96, 0.85), 1 - f / 6); c.paint()
    s.write_to_png(f'so_fg/{f:04d}.png')
AW = 900; AH = int(AW * 1280 / 720)
# key Ama ourselves: distance from the flat green, so the forest-green jacket is untouched
import numpy as np
from PIL import Image
os.makedirs('so_ama', exist_ok=True)
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{off:.3f}', '-i', clip, '-r', '30', '-f', 'rawvideo',
                      '-pix_fmt', 'rgb24', '-s', f'{AW}x{AH}', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, AH, AW, 3)
KEY = fr[0, 8:40, 8:40].reshape(-1, 3).mean(0).astype(float)   # sample the green from the corner
for f in range(n):
    im = fr[min(f, len(fr) - 1)].astype(float)
    d = np.sqrt(((im - KEY) ** 2).sum(-1))
    g_dom = im[..., 1] - np.maximum(im[..., 0], im[..., 2])
    a = np.clip((d - 70) / 60, 0, 1) * np.clip((140 - g_dom) / 60, 0, 1) + (g_dom < 60)
    a = np.clip(a, 0, 1)
    from scipy import ndimage
    a = np.minimum(a, ndimage.minimum_filter(a, 3))          # pull the edge in 1 px
    edge = ndimage.binary_dilation(a < 0.98, iterations=3) & (a > 0)
    im[..., 1] = np.where(edge, np.minimum(im[..., 1], np.maximum(im[..., 0], im[..., 2]) * 0.9), im[..., 1])
    gd = im[..., 1] - np.maximum(im[..., 0], im[..., 2])                       # green specks trapped inside the hair
    spk = ndimage.binary_dilation((gd > 45) & (a > 0), iterations=1) & (a > 0)
    if spk.any():
        dark = ndimage.median_filter(im, size=(7, 7, 1))
        im[spk] = np.where((dark[spk][:, 1:2] - np.maximum(dark[spk][:, 0:1], dark[spk][:, 2:3])) > 30, [42, 26, 16], dark[spk])
    Image.fromarray(np.dstack([im, a * 255]).astype(np.uint8), 'RGBA').save(f'so_ama/{f:04d}.png')
fc = "[0:v][1:v]overlay=(W-w)/2:H-h[b];[b][2:v]overlay=0:0,format=yuv420p[o]"
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', 'so_bg/%04d.png', '-framerate', '30', '-i', 'so_ama/%04d.png',
                '-framerate', '30', '-i', 'so_fg/%04d.png', '-filter_complex', fc, '-map', '[o]', '-frames:v', str(n),
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-r', '30', out], check=True)
