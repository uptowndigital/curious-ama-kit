"""15 s Ep 05 test, v3: everything drawn in code (no generated images), calm Shorts pacing.
Detailed 1992 office set, slow camera drift, zoom into the monitor for the message, soft crossfades,
speech bubble on the punchline. Reuses the Ama opening clip and the Ama v2 voice already recorded.
python3 engine/demos/ep05_15s_code_only.py <assets_dir> <kit_dir> <out.mp4>
assets_dir holds the episode voice (vo.mp3) and its word timings (words.json, from ElevenLabs or engine/align_words.py)."""
import sys, os, json, math, random, subprocess, numpy as np
A, KIT, OUTFILE = sys.argv[1:4]
sys.path.insert(0, os.path.join(KIT, 'engine'))
import cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
from gfx import *
import pilot as P
from pilot import text, pop, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI, TERRA, TEAL, SANS, TITLE, MONO, SEPIA_INK
from series import chip, warm_bg
from eps.eliza import bubble
from eps.sms import crt_pc, orbitel, envelope, MSG
import people

W, H, FPS = 1080, 1920, 30
SP = 1.12
WORK = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'ep05_15s_code_only'); os.makedirs(WORK + '/f', exist_ok=True)

# ---------------------------------------------------------------- timing (voice already recorded, sped up 12%)
words = json.load(open(os.path.join(A, 'words.json')))
words = [(w['text'], w['start'] / SP, w['end'] / SP) for w in words if not w['text'].startswith('[')]
def wt(txt):
    for t, s, e in words:
        if t.strip('".,!…').lower().startswith(txt.lower()): return s, e
    raise KeyError(txt)
VO_END = words[-1][2]; END = VO_END + 1.3
T_OFFICE = 2.55
T_NEIL = wt('Neil')[0]
T_MOBILE = wt('mobile')[0]
MERRY0, XMAS1 = wt('Merry')[0], wt('Christmas')[1]
T_PUNCH = wt('here')[0] - 0.15
T_FUNNY = wt('funny')[0]; T_COULDNT = wt("couldn't")[0]; T_BACK = wt('back')[0]
XF = 0.35                                                       # soft crossfade length

# ---------------------------------------------------------------- the 1992 office set (all code)
BROWN, BROWN_D = hx('#8A5A36'), hx('#6E4528')
def christmas_lights(ctx, t, x0, x1, y, sag):
    ctx.move_to(x0, y)
    ctx.curve_to(x0 + (x1 - x0) * 0.33, y + sag, x0 + (x1 - x0) * 0.66, y + sag, x1, y)
    col(ctx, hx('#1B2A22')); ctx.set_line_width(4); ctx.stroke()
    cols = [TERRA, GOLD_HI, hx('#5FBF7A'), hx('#5AA8E0')]
    for i in range(14):
        u = (i + 0.5) / 14; bx = lerp(x0, x1, u); by = y + sag * 4 * u * (1 - u) * 0.75 + 10
        on = (int(t * 1.6) + i) % 3 != 0
        c = cols[i % 4]
        if on: radial_glow(ctx, bx, by + 8, 34, c, 0.35)
        ctx.save(); ctx.translate(bx, by); ctx.rotate(0.25 * math.sin(i))
        rrect(ctx, -8, 0, 16, 24, 8); col(ctx, c, 1.0 if on else 0.45); ctx.fill(); ctx.restore()

def window(ctx, t):
    x, y, w, h = 590, 300, 410, 560
    rrect(ctx, x - 22, y - 22, w + 44, h + 44, 10); col(ctx, BROWN); ctx.fill()
    ctx.save(); rrect(ctx, x, y, w, h, 4); ctx.clip()
    vgrad(ctx, y, y, y + h, [(0, hx('#0E1C33')), (1, hx('#25406A'))])
    circle(ctx, x + 320, y + 90, 34); col(ctx, hx('#F6EFD8')); ctx.fill()                      # moon
    circle(ctx, x + 334, y + 80, 30); col(ctx, hx('#16294A')); ctx.fill()
    for bx, bw, bh in ((x - 10, 140, 230), (x + 120, 110, 300), (x + 220, 150, 200), (x + 360, 90, 260)):   # rooftops
        ctx.rectangle(bx, y + h - bh, bw, bh); col(ctx, hx('#1A2236')); ctx.fill()
        for r in range(int(bh / 50)):
            for c in range(int(bw / 40)):
                if (r * 7 + c * 3 + bx) % 5 == 0:
                    ctx.rectangle(bx + 12 + c * 40, y + h - bh + 20 + r * 50, 16, 20); col(ctx, hx('#F2C46B'), 0.85); ctx.fill()
    for lx in (x + 90, x + 300):                                                               # streetlights
        ctx.rectangle(lx - 3, y + h - 180, 6, 180); col(ctx, hx('#0D1220')); ctx.fill()
        radial_glow(ctx, lx, y + h - 186, 70, hx('#FFD58A'), 0.6); circle(ctx, lx, y + h - 186, 10); col(ctx, hx('#FFE6B0')); ctx.fill()
    ctx.rectangle(x, y + h - 30, w, 30); col(ctx, hx('#E8EEF5')); ctx.fill()                  # snow on the ground
    rng = random.Random(4)
    for i in range(70):                                                                        # falling snow
        sx = x + (rng.uniform(0, w) + 18 * math.sin(t * 0.8 + i)) % w
        sy = y + (rng.uniform(0, h) + t * rng.uniform(40, 80)) % h
        circle(ctx, sx, sy, rng.uniform(2, 4.5)); col(ctx, (1, 1, 1), 0.85); ctx.fill()
    ctx.restore()
    ctx.rectangle(x + w / 2 - 7, y, 14, h); ctx.rectangle(x, y + h / 2 - 7, w, 14); col(ctx, BROWN); ctx.fill()   # mullions
    for cx_, cy_ in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)):                       # frost in the corners
        radial_glow(ctx, cx_, cy_, 70, (1, 1, 1), 0.35)
    rrect(ctx, x - 40, y + h + 14, w + 80, 26, 6); col(ctx, BROWN_D); ctx.fill()             # sill

def bookshelf(ctx):
    x, y, w, h = 40, 250, 300, 760
    rrect(ctx, x, y, w, h, 8); col(ctx, BROWN_D); ctx.fill()
    ctx.rectangle(x + 14, y + 14, w - 28, h - 28); col(ctx, hx('#3E2716')); ctx.fill()
    pal = [FOREST, TERRA, GOLD, TEAL, hx('#5A6E8C'), hx('#7A4E7E'), CREAM]
    rng = random.Random(11)
    for s in range(4):
        sy = y + 14 + s * 184
        ctx.rectangle(x + 8, sy + 168, w - 16, 16); col(ctx, BROWN); ctx.fill()
        bx = x + 22
        while bx < x + w - 40:
            bw = rng.choice((24, 30, 38)); bh = rng.uniform(110, 150); c = rng.choice(pal)
            if s == 2 and bx > x + 170:                                                         # a leaning binder
                ctx.save(); ctx.translate(bx, sy + 168); ctx.rotate(-0.28); ctx.rectangle(0, -bh, bw + 8, bh); col(ctx, c); ctx.fill(); ctx.restore(); break
            ctx.rectangle(bx, sy + 168 - bh, bw, bh); col(ctx, c); ctx.fill()
            ctx.rectangle(bx + 5, sy + 168 - bh + 18, bw - 10, 10); col(ctx, CREAM, 0.7); ctx.fill()
            bx += bw + 4
    ctx.save(); ctx.translate(x + 230, y - 2)                                                   # plant on top
    rrect(ctx, -34, -60, 68, 60, 10); col(ctx, TERRA); ctx.fill()
    for an in (-0.9, -0.4, 0.1, 0.6, 1.0):
        ctx.save(); ctx.rotate(an); ctx.scale(1, 2.4); circle(ctx, 0, -48, 18); ctx.restore(); col(ctx, hx('#3E8E5A')); ctx.fill()
    ctx.restore()

def calendar(ctx):
    x, y = 385, 330
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.03)
    rrect(ctx, 0, 0, 160, 190, 8); col(ctx, PAPER); ctx.fill()
    rrect(ctx, 0, 0, 160, 50, 8); col(ctx, TERRA); ctx.fill()
    text(ctx, "DEC 1992", 80, 36, SANS, 26, PAPER, align='c', bold=True)
    for r in range(4):
        for c in range(5):
            ctx.rectangle(14 + c * 28, 64 + r * 28, 20, 18); col(ctx, INK, 0.18); ctx.fill()
    ctx.arc(14 + 2 * 28 + 10, 64 + 9, 17, 0, 2 * math.pi); col(ctx, TERRA); ctx.set_line_width(4); ctx.stroke()   # the 3rd, circled
    circle(ctx, 80, -6, 6); col(ctx, INK); ctx.fill()
    ctx.restore()

def lamp(ctx, t):
    ctx.save(); ctx.translate(120, 1040)
    rrect(ctx, -60, -22, 120, 22, 8); col(ctx, FOREST); ctx.fill()
    ctx.move_to(0, -20); ctx.line_to(40, -200); ctx.line_to(150, -260); col(ctx, FOREST); ctx.set_line_width(14); ctx.stroke()
    ctx.save(); ctx.translate(150, -260); ctx.rotate(0.6)
    poly(ctx, [(-50, -20), (50, -20), (80, 50), (-80, 50)]); col(ctx, FOREST); ctx.fill(); ctx.restore()
    ctx.restore()
    ctx.save(); poly(ctx, [(240, 820), (330, 760), (560, 1040), (200, 1040)]); col(ctx, hx('#FFE2A0'), 0.16 + 0.02 * math.sin(t * 9)); ctx.fill(); ctx.restore()
    radial_glow(ctx, 290, 830, 90, hx('#FFE2A0'), 0.55)

def mug(ctx, t, x, y):
    rrect(ctx, x - 30, y - 70, 60, 70, 10); col(ctx, TERRA); ctx.fill()
    ctx.arc(x + 34, y - 36, 18, -1.4, 1.4); col(ctx, TERRA); ctx.set_line_width(8); ctx.stroke()
    for k in range(2):                                                                         # steam
        ph = t * 1.4 + k * 1.7
        ctx.move_to(x - 10 + k * 18, y - 80)
        for j in range(1, 6):
            ctx.line_to(x - 10 + k * 18 + 10 * math.sin(ph + j), y - 80 - j * 16)
        col(ctx, (1, 1, 1), 0.35 * (0.6 + 0.4 * math.sin(ph))); ctx.set_line_width(5); ctx.stroke()

def office(ctx, t, typed="", envelope_k=0.0):
    warm_bg(ctx, t, 'wall')
    bookshelf(ctx); window(ctx, t); calendar(ctx)
    christmas_lights(ctx, t, 30, 1050, 230, 60)
    ctx.rectangle(0, 1200, W, H - 1200); col(ctx, hx('#3A2A22')); ctx.fill()                  # floor + rug
    for k in range(1, 6): ctx.move_to(0, 1200 + k * 140); ctx.line_to(W, 1200 + k * 140)
    col(ctx, (0, 0, 0), 0.18); ctx.set_line_width(4); ctx.stroke()                            # floorboards
    rrect(ctx, 60, 1040, 700, 36, 10); col(ctx, BROWN); ctx.fill()                            # desk
    for dx in (90, 700): ctx.rectangle(dx, 1076, 26, 124); col(ctx, BROWN_D); ctx.fill()
    ctx.rectangle(470, 1076, 230, 110); col(ctx, BROWN_D); ctx.fill()                         # drawers
    for k in range(2): rrect(ctx, 560, 1100 + k * 46, 50, 12, 6); col(ctx, GOLD); ctx.fill()
    lamp(ctx, t)
    crt_pc(ctx, 380, 600, 0.75, t, typed, caret=True)
    mug(ctx, t, 690, 1036)
    for i in range(3):                                                                         # floppy disks on the desk
        ctx.save(); ctx.translate(110 + i * 14, 1028 - i * 6); ctx.rotate(-0.1 + 0.08 * i)
        ctx.rectangle(0, -10, 60, 12); col(ctx, [TEAL, INK, TERRA][i]); ctx.fill(); ctx.restore()
    typing = True
    people.person(ctx, 862, 1200, 1.12, people.NEIL, t, pose='type', look=(-1.0, 0.3), mouth='flat',
                  blinks=(T_NEIL + 0.4,), seed=0.4, face_dir=-1)
    if envelope_k > 0:                                                                         # the message leaves through the window
        k = envelope_k; x0, y0, x1, y1 = 380, 470, 900, 420
        ex = lerp(x0, x1, ease_io(k)); ey = lerp(y0, y1, ease_io(k)) - 160 * math.sin(math.pi * k)
        ctx.move_to(x0, y0); ctx.curve_to(x0 + 150, y0 - 220, ex - 120, ey - 40, ex, ey)
        col(ctx, GOLD_HI, 0.9); ctx.set_line_width(7); ctx.set_dash([16, 12]); ctx.stroke(); ctx.set_dash([])
        envelope(ctx, ex, ey, 1.0)

# ---------------------------------------------------------------- frame drawing with a camera
def camera(ctx, z, cx, cy):
    """Zoom z toward point (cx, cy); keeps the frame filled."""
    w, h = W / z, H / z
    x = min(max(cx - w / 2, 0), W - w); y = min(max(cy - h / 2, 0), H - h)
    ctx.scale(z, z); ctx.translate(-x, -y)

def draw_office(ctx, t):
    lt = t - T_OFFICE
    n = int(len(MSG) * ss(MERRY0 - 0.15, XMAS1 - 0.3, t))
    z_drift = 1.0 + 0.06 * ss(T_OFFICE, T_MOBILE, t)                                          # slow drift in
    k_in = ease_io(ss(T_MOBILE - 0.2, T_MOBILE + 1.0, t))                                     # then into the monitor
    z = lerp(z_drift, 2.35, k_in); cx = lerp(560, 380, k_in); cy = lerp(820, 560, k_in)
    ctx.save(); camera(ctx, z, cx, cy)
    env = ss(XMAS1 + 0.05, T_PUNCH + XF, t)
    office(ctx, t, MSG[:n], 0.0)
    ctx.restore()
    if n == 0: chip(ctx, 540, 300, "England · December 3, 1992", 46, PAPER, SEPIA_INK, pop(lt, 0.2, 0.35), outline=SEPIA_INK)
    nm = pop(t, T_NEIL - 0.1, 0.3) * (1 - ss(T_MOBILE - 0.4, T_MOBILE - 0.1, t))
    if nm > 0.02:
        ctx.save(); ctx.translate(800, 520); ctx.scale(min(nm, 1.1), min(nm, 1.1)); ctx.rotate(-0.03)
        rrect(ctx, -250, -70, 500, 140, 22); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "Neil Papworth", 0, -4, TITLE, 52, INK, align='c'); text(ctx, "22 · software engineer", 0, 46, SANS, 30, TERRA, align='c', bold=True)
        ctx.restore()
    s = pop(t, XMAS1 - 0.2, 0.3)
    if s > 0: chip(ctx, 540, 300, "SENT", 56, GOLD, INK, s)

def draw_punch(ctx, t):
    lt = t - T_PUNCH
    z = 1.0 + 0.10 * ss(T_PUNCH, END, t)                                                      # slow push toward Neil
    ctx.save(); camera(ctx, z, 400, 900)
    warm_bg(ctx, t, 'spot')
    christmas_lights(ctx, t, -20, 1100, 160, 50)
    rrect(ctx, 380, 850, 660, 40, 12); col(ctx, BROWN); ctx.fill()                            # party table
    orbitel(ctx, 700, 700, 0.85, t, MSG.upper(), glow=0.35)
    a = ss(T_COULDNT - 0.5, T_COULDNT - 0.2, t)
    if a > 0:                                                                                  # the Reply button that doesn't exist
        rrect(ctx, 520, 930, 360, 110, 30); col(ctx, CREAM, a); ctx.fill()
        text(ctx, "Reply", 650, 1004, SANS, 50, INK, a, align='c', bold=True)
        k = ss(T_COULDNT, T_COULDNT + 0.3, t)
        if k > 0:
            ctx.move_to(770, 950); ctx.line_to(850, 1022); ctx.move_to(850, 950); ctx.line_to(770, 1022)
            col(ctx, TERRA, k); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    waiting = t < T_BACK - 0.1
    people.person(ctx, 250, 1640, 1.5, people.NEIL, t, pose='stand', look=(1.0, -0.6) if waiting else (0.0, 0.0),
                  mouth='smile' if t < T_COULDNT else 'flat', brow=0.4 if waiting else -0.2,
                  blinks=(T_BACK + 0.15, T_BACK + 0.45), seed=1.9, face_dir=1 if waiting else 0)
    ctx.restore()
    b = ss(T_FUNNY - 0.2, T_FUNNY + 0.05, t) * (1 - ss(T_COULDNT + 0.4, T_COULDNT + 0.6, t))
    bubble(ctx, 330, 800, 340, 120, PAPER, ["Hello…?"], INK, b, tail='l', size=50)
    b2 = ss(T_BACK + 0.6, T_BACK + 0.8, t)
    bubble(ctx, 330, 800, 260, 120, PAPER, ["…oh."], INK, b2, tail='l', size=50)

def render_scene(fn, t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); fn(c, t)
    buf = np.ndarray((H, W, 4), np.uint8, s.get_data()); return Image.fromarray(buf[..., [2, 1, 0]].copy())

# ---------------------------------------------------------------- Ama opening over the (blurred) code-drawn office
AH = 1500; AW = int(AH * 720 / 1280)
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', '0.6', '-i', f'{KIT}/signoff/ama_opening_greenscreen.mp4', '-r', '30',
                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{AW}x{AH}', '-'], capture_output=True).stdout
afr = np.frombuffer(raw, np.uint8).reshape(-1, AH, AW, 3)
KEY = afr[0, 8:40, 8:40].reshape(-1, 3).mean(0).astype(float)
def ama_rgba(i):
    im = afr[min(i, len(afr) - 1)].astype(float)
    d = np.sqrt(((im - KEY) ** 2).sum(-1)); g = im[..., 1] - np.maximum(im[..., 0], im[..., 2])
    a = np.clip(np.clip((d - 70) / 60, 0, 1) * np.clip((140 - g) / 60, 0, 1) + (g < 60), 0, 1)
    a = np.minimum(a, ndimage.minimum_filter(a, 3))
    spill = (g > 8) & (a > 0); im[..., 1] = np.where(spill, np.maximum(im[..., 0], im[..., 2]) * 0.92, im[..., 1])
    return Image.fromarray(np.dstack([im.clip(0, 255), a * 255]).astype(np.uint8), 'RGBA')
ama_bg = render_scene(lambda c, t: office(c, 0.0), 0.0).filter(ImageFilter.GaussianBlur(12))
ama_bg = Image.blend(ama_bg, Image.new('RGB', ama_bg.size, (40, 26, 18)), 0.35)
def frame_ama(t):
    fr = ama_bg.copy(); dy = int(320 * (1 - ease_io(min(t / 0.5, 1)))); am = ama_rgba(int(t * FPS))
    fr.paste(am, ((W - AW) // 2, H - AH + dy), am); return fr

# ---------------------------------------------------------------- captions (unchanged from v1)
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
fnt = lambda s: ImageFont.truetype(FB, s)
GROUPS = [["On", "December", "third,"], ["nineteen", "ninety-two,"], ["a", "twenty-two-year-old"], ["engineer", "named"],
          ["Neil", "Papworth"], ["sat", "at", "a"], ["computer", "in", "England"], ["and", "sent", "a"], ["message", "to", "a"],
          ["mobile", "phone."], ["It", "simply", "said…"], ['"Merry', 'Christmas."'], ["And", "here's"], ["the", "funny", "part."],
          ["The", "phone"], ["couldn't", "even"], ["text", "him", "back!"]]
KEYW = {"nineteen", "ninety-two,", "Neil", "Papworth", '"Merry', 'Christmas."', "couldn't", "back!"}
caps = []; k = 0
for g in GROUPS:
    ws = words[k:k + len(g)]; k += len(g); caps.append((ws[0][1], ws[-1][2], [w[0] for w in ws]))
def caption(d, t):
    for i, (s, e, ws) in enumerate(caps):
        nxt = caps[i + 1][0] if i + 1 < len(caps) else e + 0.6
        if s <= t < max(nxt, e + 0.05):
            x_ = (t - s) / 0.18; sc = 0.85 + 0.15 * (1 if x_ >= 1 else max(x_, 0)); f = fnt(int(84 * sc))
            parts = [(w.replace('ninety-two,', '1992').replace('nineteen', ''), w in KEYW) for w in ws]
            parts = [(p, kk) for p, kk in parts if p]
            widths = [d.textlength(p + ' ', font=f) for p, _ in parts]; x = (W - sum(widths)) / 2
            for (p, kk), wd in zip(parts, widths):
                d.text((x, 1380), p, font=f, fill=(243, 210, 126) if kk else (255, 255, 255), stroke_width=7, stroke_fill=(30, 18, 10)); x += wd
            return

# ---------------------------------------------------------------- render
def raw_frame(t):
    if t < T_OFFICE: return frame_ama(t)
    if t < T_PUNCH: return render_scene(draw_office, t)
    return render_scene(draw_punch, t)
n = int(END * FPS)
for i in range(n):
    t = i / FPS
    fr = None
    for cut, (fa, fb) in ((T_OFFICE, (frame_ama, lambda tt: render_scene(draw_office, tt))),
                          (T_PUNCH, (lambda tt: render_scene(draw_office, tt), lambda tt: render_scene(draw_punch, tt)))):
        if cut - XF / 2 <= t < cut + XF / 2:
            fr = Image.blend(fa(t), fb(t), ease_io((t - (cut - XF / 2)) / XF)); break
    if fr is None: fr = raw_frame(t)
    caption(ImageDraw.Draw(fr), t)
    if t < 0.15: fr = Image.blend(fr, Image.new('RGB', fr.size, (251, 244, 230)), 1 - t / 0.15)
    fr.save(f'{WORK}/f/{i:04d}.png')

subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{WORK}/f/%04d.png',
                '-i', os.path.join(A, 'vo.mp3'), '-i', f'{KIT}/music/A_Journey_of_Discovery.wav',
                '-filter_complex', f'[1:a]atempo={SP}[v];[2:a]atrim=0:{END},volume=0.12,afade=t=out:st={END-1.2}:d=1.2[m];'
                '[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5[a]',
                '-map', '0:v', '-map', '[a]', '-t', f'{END:.2f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '192k', OUTFILE], check=True)
print('done', round(END, 2))
