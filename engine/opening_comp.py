"""Animated title-card opening: Higgsfield green-screen Ama (holding her pocket watch, glancing at it, then
looking up excited) keyed over the brand background, with the logo, the episode title card and captions on top.
python3 opening_comp.py <clip.mp4> <scene_start> <scene_end> <clip_offset> <out.mp4>"""
import os, sys, subprocess, cairo, numpy as np
from PIL import Image
from scipy import ndimage
import episode as E, ep3 as Y
from gfx import *
from pilot import pop, text, TITLE, INK, TERRA, PAPER
clip, S0, S1, OFF, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
FPS, W, H = 30, 1080, 1920
HAIR_FRAC = float(os.environ.get('HAIR_FRAC', 0.43))   # top share of the clip that is hair/head
n = int(round(S1 * FPS)) - int(round(S0 * FPS))
AH = int(os.environ.get("AMA_H", 1540)); AW = int(AH * 720 / 1280)
for d in ('op_bg', 'op_ama', 'op_fg'): os.makedirs(d, exist_ok=True)
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{OFF:.3f}', '-i', clip, '-r', '30', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                      '-s', f'{AW}x{AH}', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, AH, AW, 3)
KEY = fr[0, 8:40, 8:40].reshape(-1, 3).mean(0).astype(float)
for f in range(n):
    t = (int(round(S0 * FPS)) + f) / FPS; lt = t - S0
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); E.brand_bg(c, t); s.write_to_png(f'op_bg/{f:04d}.png')
    im = fr[min(f, len(fr) - 1)].astype(float)
    d = np.sqrt(((im - KEY) ** 2).sum(-1)); g = im[..., 1] - np.maximum(im[..., 0], im[..., 2])
    a = np.clip(np.clip((d - 70) / 60, 0, 1) * np.clip((140 - g) / 60, 0, 1) + (g < 60), 0, 1)
    a = np.minimum(a, ndimage.minimum_filter(a, 3))
    edge = ndimage.binary_dilation(a < 0.98, iterations=3) & (a > 0)
    im[..., 1] = np.where(edge, np.minimum(im[..., 1], np.maximum(im[..., 0], im[..., 2]) * 0.9), im[..., 1])
    gd = im[..., 1] - np.maximum(im[..., 0], im[..., 2])                       # green specks trapped inside the hair
    head = np.zeros_like(a, bool); head[:int(AH * HAIR_FRAC)] = True             # hair zone: any green tint there is spill
    spk = ndimage.binary_dilation(((gd > 45) | (head & (gd > 8))) & (a > 0), iterations=1) & (a > 0)
    if spk.any():
        dark = ndimage.median_filter(im, size=(7, 7, 1))
        rep = dark[spk].copy(); rep[:, 1] = np.minimum(rep[:, 1], np.maximum(rep[:, 0], rep[:, 2]) * 0.85); im[spk] = rep
    k = pop(lt, 0.0, 0.5); dy = int(300 * (1 - min(1, k)))                       # slide up into frame
    canvas = np.zeros((H, W, 4), np.uint8); y0 = H - AH + dy; x0 = (W - AW) // 2
    ys, ye = max(0, y0), min(H, y0 + AH)
    canvas[ys:ye, x0:x0 + AW, :3] = im[ys - y0:ye - y0].astype(np.uint8); canvas[ys:ye, x0:x0 + AW, 3] = (a[ys - y0:ye - y0] * 255).astype(np.uint8)
    Image.fromarray(canvas, 'RGBA').save(f'op_ama/{f:04d}.png')
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    E.logo_small(c, 540, 190, ss(0.1, 0.5, lt))
    sc = pop(lt, 0.35, 0.45)
    if sc > 0:
        c.save(); c.translate(540, 450); c.scale(max(sc, .02), max(sc, .02)); c.rotate(-0.02)
        rrect(c, -460, -150, 920, 300, 30); col(c, (0, 0, 0), 0.3); c.fill()
        rrect(c, -460, -160, 920, 300, 30); col(c, PAPER); c.fill_preserve(); col(c, INK); c.set_line_width(8); c.stroke()
        for i, (l, cc) in enumerate(Y.TITLE_LINES): text(c, l, 0, -60 + 88 * i, TITLE, 82, INK if cc == 'ink' else TERRA, align='c')
        c.restore()
    Y.captions(c, t)
    if lt < 0.2: col(c, (1, 0.96, 0.85), 1 - lt / 0.2); c.paint()
    s.write_to_png(f'op_fg/{f:04d}.png')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', 'op_bg/%04d.png', '-framerate', '30', '-i', 'op_ama/%04d.png',
                '-framerate', '30', '-i', 'op_fg/%04d.png', '-filter_complex', '[0:v][1:v]overlay[b];[b][2:v]overlay,format=yuv420p[o]',
                '-map', '[o]', '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-r', '30', out], check=True)
