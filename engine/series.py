"""Reusable Curious Ama episode runner (vertical 1080x1920, 30 fps).

An episode module in engine/eps/<name>.py defines:
  SLUG, TITLE_LINES [(text, 'ink'|'terra') x3], QUESTION (sign-off comment question),
  LINES [(key, caption, gap_before, scene_or_None)], SEGMAP {key: [seg0, seg1]} (for split_vo.py),
  SCENES {scene: fn(ctx, t, lt, R)}, sfx(R, S) -> None (adds effects with S.add), DIPS(R) -> [(t0, t1)]
The narration lives in <workdir>/vo/<key>.wav + durations.json (made by split_vo.py).

Usage (run from the episode work dir, with the engine on PYTHONPATH):
  python3 -m series <ep> still 1.0 12.5 ...     PNG stills
  python3 -m series <ep> video                  render main video (parallel) -> main.mp4
  python3 -m series <ep> signoff                composite the Higgsfield sign-off -> signoff.mp4
  python3 -m series <ep> sound                  mix narration, music, effects -> mix.wav (-14 LUFS, TP -1)
  python3 -m series <ep> master                 concat + mux -> <SLUG>_vertical.mp4, captions .srt
  python3 -m series <ep> wide                   16:9 version with branded side panels
"""
import math, os, sys, json, subprocess, importlib, random
import cairo
from gfx import *
import pilot as P
import episode as E
from pilot import text, text_w, font, pop, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI, TERRA, TEAL, SANS, TITLE, HAND, MONO

W, H, FPS = 1080, 1920, 30
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.path.join(KIT, 'engine')
SIGNOFF_CLIP = os.path.join(KIT, 'signoff', 'ama_signoff_greenscreen.mp4')
STAY_WAV = os.path.join(KIT, 'voice', 'Ama_v2_Stay_Curious_5s.wav')
STAY_ONSET = 1.18          # speech starts 1.18 s into Ama_v2_Stay_Curious_5s.wav
MUSIC = os.path.join(KIT, 'music', 'A_Journey_of_Discovery.wav')
SO_LEAD, SO_TAIL = 1.0, 5.2   # tail 3.6 -> 5.2 (Dec 2026) so the comment question can be read   # sign-off clip starts this long before "Stay curious" and holds this long after


# ---------------------------------------------------------------- shared drawing helpers
def S(ctx, s):
    s = max(s, 0.02); ctx.scale(s, s)


def wrap(ctx, s, fam, size, maxw, bold=False):
    words = s.split(); lines = []; cur = ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if text_w(ctx, trial, fam, size, bold) <= maxw: cur = trial
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines


def chip(ctx, x, y, s, size, fill, txt_c, scale=1.0, bold=True, pad=34, outline=INK, fam=SANS):
    if scale <= 0.01: return
    w = text_w(ctx, s, fam, size, bold) + 2 * pad; h = size * 1.75
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale)
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2); col(ctx, fill); ctx.fill_preserve()
    if outline: col(ctx, outline); ctx.set_line_width(5); ctx.stroke()
    else: ctx.new_path()
    text(ctx, s, 0, size * 0.36, fam, size, txt_c, align='c', bold=bold)
    ctx.restore()


def stamp(ctx, t, t0, x, y, line1, line2=None, fill=GOLD, ink=INK, size=82, w=860, rot=-0.05):
    st = clamp((t - t0) / 0.22)
    if st <= 0: return
    sc = lerp(1.8, 1.0, 1 - (1 - st) ** 3)
    h = 150 if not line2 else 220
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); ctx.rotate(rot)
    rrect(ctx, -w / 2, -h / 2, w, h, 24); col(ctx, fill, st); ctx.fill_preserve(); col(ctx, ink, st); ctx.set_line_width(10); ctx.stroke()
    text(ctx, line1, 0, (size * 0.35) if not line2 else -10, TITLE, size, ink, st, align='c')
    if line2: text(ctx, line2, 0, 70, SANS, 40, ink, 0.85 * st, align='c', bold=True)
    ctx.restore()


def label(ctx, s, x, y, a=1.0, size=34, fill=(0.06, 0.04, 0.03), c=CREAM):
    """Small dark tag for 'Dramatization', photo credits and dates."""
    if a <= 0: return
    w = text_w(ctx, s, SANS, size, True) + 40; h = size * 1.6
    rrect(ctx, x - w / 2, y - h / 2, w, h, 12); col(ctx, fill, 0.78 * a); ctx.fill()
    text(ctx, s, x, y + size * 0.36, SANS, size, c, a, align='c', bold=True)


def photo(ctx, path, cx, cy, w, h, a=1.0, rot=0.0, sepia=False, cache={}):
    """Archival photo in a white print frame, cropped to fill w x h."""
    if a <= 0: return
    if path not in cache:
        from PIL import Image, ImageOps
        im = Image.open(path).convert('RGB')
        if sepia: im = ImageOps.colorize(ImageOps.grayscale(im), '#2a1a10', '#f4e6c8')
        im = im.convert('RGBA'); import numpy as np
        arr = np.array(im)[:, :, [2, 1, 0, 3]].copy()
        cache[path] = cairo.ImageSurface.create_for_data(bytearray(arr.tobytes()), cairo.FORMAT_ARGB32, im.width, im.height)
    s = cache[path]; sw, sh = s.get_width(), s.get_height()
    sc = max(w / sw, h / sh)
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot)
    rrect(ctx, -w / 2 - 22, -h / 2 - 22, w + 44, h + 44, 10); col(ctx, (0, 0, 0), 0.3 * a); ctx.fill()
    ctx.rectangle(-w / 2 - 18, -h / 2 - 18, w + 36, h + 36); col(ctx, hx('#FBF8F0'), a); ctx.fill()
    ctx.rectangle(-w / 2, -h / 2, w, h); ctx.clip()
    ctx.translate(-sw * sc / 2, -sh * sc / 2); ctx.scale(sc, sc); ctx.set_source_surface(s, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_BEST); ctx.paint_with_alpha(a)
    ctx.restore()


def ama(ctx, t, t_in, x, bottom, h):
    return E.ama_waist(ctx, t, t_in, x, bottom, h)


def title_card(ctx, lt, lines, y=470):
    s_ = pop(lt, 0.35, 0.45)
    if s_ <= 0: return
    ctx.save(); ctx.translate(540, y); S(ctx, s_); ctx.rotate(-0.02)
    rrect(ctx, -460, -150, 920, 300, 30); col(ctx, (0, 0, 0), 0.3); ctx.fill()
    rrect(ctx, -460, -160, 920, 300, 30); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(8); ctx.stroke()
    for i, (l, cc) in enumerate(lines):
        text(ctx, l, 0, -60 + 88 * i, TITLE, 82, INK if cc == 'ink' else TERRA, align='c')
    ctx.restore()


OPENING_CLIP = os.path.join(KIT, 'signoff', 'ama_opening_greenscreen.mp4')
OPENING_OFF, OPENING_H = 0.6, 1540


def key_opening(n, out_dir='op_ama'):
    """Key the approved Higgsfield opening (pocket-watch glance) into RGBA frames: op_ama/0000.png ...
    Same key and hair-spill cleanup as opening_comp.py."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    os.makedirs(out_dir, exist_ok=True)
    AH = OPENING_H; AW = int(AH * 720 / 1280)
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{OPENING_OFF:.3f}', '-i', OPENING_CLIP, '-r', '30', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-s', f'{AW}x{AH}', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, AH, AW, 3)
    KEY = fr[0, 8:40, 8:40].reshape(-1, 3).mean(0).astype(float)
    for f in range(min(n, len(fr))):
        im = fr[f].astype(float)
        d = np.sqrt(((im - KEY) ** 2).sum(-1)); g = im[..., 1] - np.maximum(im[..., 0], im[..., 2])
        a = np.clip(np.clip((d - 70) / 60, 0, 1) * np.clip((140 - g) / 60, 0, 1) + (g < 60), 0, 1)
        a = np.minimum(a, ndimage.minimum_filter(a, 3))
        edge = ndimage.binary_dilation(a < 0.98, iterations=3) & (a > 0)
        im[..., 1] = np.where(edge, np.minimum(im[..., 1], np.maximum(im[..., 0], im[..., 2]) * 0.9), im[..., 1])
        gd = im[..., 1] - np.maximum(im[..., 0], im[..., 2])
        head = np.zeros_like(a, bool); head[:int(AH * 0.43)] = True
        spk = ndimage.binary_dilation(((gd > 45) | (head & (gd > 8))) & (a > 0), iterations=1) & (a > 0)
        if spk.any():
            dark = ndimage.median_filter(im, size=(7, 7, 1))
            rep = dark[spk].copy(); rep[:, 1] = np.minimum(rep[:, 1], np.maximum(rep[:, 0], rep[:, 2]) * 0.85); im[spk] = rep
        Image.fromarray(np.dstack([im, a * 255]).astype(np.uint8), 'RGBA').save(os.path.join(out_dir, f'{f:04d}.png'))


_OP = {}


def opening_frame(f):
    """Cairo surface for keyed opening frame f (holds the last frame), or None if op_ama/ isn't built."""
    if not os.path.isdir('op_ama'): return None
    if not _OP:
        _OP['files'] = sorted(os.listdir('op_ama'))
    files = _OP['files']
    if not files: return None
    name = files[min(f, len(files) - 1)]
    if name not in _OP:
        _OP.clear(); _OP['files'] = files
        from PIL import Image
        import numpy as np
        im = np.array(Image.open(os.path.join('op_ama', name)).convert('RGBA')).astype(float)
        a = im[..., 3:4] / 255.0; pm = np.concatenate([im[..., [2, 1, 0]] * a, im[..., 3:4]], -1).astype(np.uint8)
        _OP[name] = cairo.ImageSurface.create_for_data(bytearray(pm.tobytes()), cairo.FORMAT_ARGB32, im.shape[1], im.shape[0])
    return _OP[name]


def scene_title(ctx, t, lt, R):
    """~3 s opening title card: logo, episode title, and the animated Ama opening when op_ama/ exists (else the still)."""
    E.brand_bg(ctx, t)
    surf = opening_frame(int(round(lt * FPS)))
    if surf is not None:
        k = pop(lt, 0.0, 0.5); dy = 300 * (1 - min(1, k))                # slide up into frame
        ctx.set_source_surface(surf, (W - surf.get_width()) / 2, H - surf.get_height() + dy); ctx.paint()
    else:
        ama(ctx, t, R.SC['title'] + 0.05, 540, H + 40, 1250)
    E.logo_small(ctx, 540, 280, ss(0.1, 0.5, lt))
    title_card(ctx, lt, R.ep.TITLE_LINES, 540)
    if lt < 0.2: col(ctx, (1, 0.96, 0.85), 1 - lt / 0.2); ctx.paint()


def _scene_title_still(ctx, t, lt, R):
    """~3 s opening title card: logo, episode title, Ama with her pocket watch (still image)."""
    E.brand_bg(ctx, t)
    E.logo_small(ctx, 540, 280, ss(0.1, 0.5, lt))
    ama(ctx, t, R.SC['title'] + 0.05, 540, H + 40, 1250)
    title_card(ctx, lt, R.ep.TITLE_LINES, 560)
    if lt < 0.2: col(ctx, (1, 0.96, 0.85), 1 - lt / 0.2); ctx.paint()



# ---------------------------------------------------------------- section 12 style helpers (script guide, Dec 2026)
STOP = set("the a an and or but of to in on at for with from by as is was were be it its it's that this these those you your we our us i he she they them his her their my me just very so can could would will".split())


def warm_bg(ctx, t, kind='paper'):
    """Warm, textured full-colour backgrounds (guide section 12): paper, spot (spotlit wall), wall (window light), night."""
    if kind == 'paper':
        vgrad(ctx, 0, 0, H, [(0, hx('#F7E9CC')), (0.6, hx('#EDD5A8')), (1, hx('#E2C08A'))])
        rng = random.Random(7)
        for i in range(120):                                             # paper fibres
            x, y = rng.uniform(0, W), rng.uniform(0, H); L = rng.uniform(20, 70); an = rng.uniform(0, 3.14)
            ctx.move_to(x, y); ctx.line_to(x + L * math.cos(an), y + L * math.sin(an))
        col(ctx, hx('#B98E55'), 0.10); ctx.set_line_width(2); ctx.stroke()
        P.grain(ctx, t, 0.07); P.vignette(ctx, (0.45, 0.25, 0.08), 0.35, 600, 1250)
    elif kind == 'spot':
        vgrad(ctx, 0, 0, H, [(0, hx('#3B2530')), (1, hx('#22161D'))])
        g = cairo.RadialGradient(540, 700, 40, 540, 760, 760)
        g.add_color_stop_rgba(0, 1.0, 0.84, 0.58, 0.55); g.add_color_stop_rgba(1, 1.0, 0.84, 0.58, 0.0)
        ctx.set_source(g); ctx.paint()
        P.grain(ctx, t, 0.08); P.vignette(ctx, (0.05, 0.02, 0.03), 0.55, 520, 1150)
    elif kind == 'wall':
        vgrad(ctx, 0, 0, H, [(0, hx('#2F6F6C')), (1, hx('#1F4E4E'))])
        for i in range(8):                                               # wallpaper stripes
            ctx.rectangle(i * 140, 0, 60, H); col(ctx, (1, 1, 1), 0.035); ctx.fill()
        ctx.save(); ctx.translate(820, 360); ctx.rotate(-0.12)          # soft window light
        poly(ctx, [(-160, -260), (160, -260), (300, 700), (-60, 700)]); col(ctx, hx('#FFE7B8'), 0.10); ctx.fill(); ctx.restore()
        P.grain(ctx, t, 0.07); P.vignette(ctx, (0.02, 0.08, 0.08), 0.45, 560, 1200)
    else:   # night: deep warm plum-blue with a desk-lamp glow
        vgrad(ctx, 0, 0, H, [(0, hx('#1E2140')), (1, hx('#3A2440'))])
        g = cairo.RadialGradient(300, 1100, 30, 300, 1100, 900)
        g.add_color_stop_rgba(0, 1.0, 0.72, 0.40, 0.30); g.add_color_stop_rgba(1, 1.0, 0.72, 0.40, 0.0)
        ctx.set_source(g); ctx.paint()
        P.grain(ctx, t, 0.08); P.vignette(ctx, (0.03, 0.02, 0.06), 0.5, 560, 1200)


def _word_cues(R):
    """Word-pop caption chunks: 1-3 words, timed by character share of each line, key word flagged."""
    keys = {k.lower() for k in getattr(R.ep, 'KEYWORDS', ())}
    out = []
    # real word timings from align_words.py (words.json in the work dir) when they match the script; else character share
    WJ = None
    wp = os.path.join(R.wd, 'words.json')
    if os.path.exists(wp):
        WJ = json.load(open(wp))
        if [w['text'] for w in WJ] != [w for k, _ in sorted(R.V.items(), key=lambda kv: kv[1]) for w in R.TEXT[k].split()]: WJ = None
    wi = 0
    for key, t0 in sorted(R.V.items(), key=lambda kv: kv[1]):
        words = R.TEXT[key].split()
        weights = [len(w) + 2 for w in words]; tot = sum(weights); d = R.DUR[key] * 0.96
        chunks, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) == 3 or len(" ".join(cur)) >= 13 or w[-1] in ',.?!:;…”':
                chunks.append(cur); cur = []
        if cur: chunks.append(cur)
        tt = t0; i = 0
        for ch in chunks:
            dd = d * sum(weights[i:i + len(ch)]) / tot
            if WJ:                                                      # chunk runs from its first word's start to its last word's end
                tt = max(t0, WJ[wi + i]['startMs'] / 1000 - 0.04); dd = max(0.18, WJ[wi + i + len(ch) - 1]['endMs'] / 1000 - tt)
            i += len(ch)
            clean = [w.strip('“”"\'.,!?:;…()').lower() for w in ch]
            k = next((j for j, c in enumerate(clean) if c in keys), None)
            if k is None:
                cand = [(len(c), j) for j, c in enumerate(clean) if c not in STOP and len(c) >= 5]
                k = max(cand)[1] if cand else None
            out.append((tt, tt + dd, ch, k)); tt += dd
        wi += len(words)
    return [(a, (out[n + 1][0] if n + 1 < len(out) and out[n + 1][0] - b < 0.35 else b + 0.2), ch, k) for n, (a, b, ch, k) in enumerate(out)]


def wordpop_captions(R, ctx, t):
    if not hasattr(R, '_wc'): R._wc = _word_cues(R)
    for (a, b, ch, k) in R._wc:
        if a <= t < b:
            size = 84
            while size > 54 and text_w(ctx, " ".join(ch), SANS, size, True) > 820: size -= 4
            sp = text_w(ctx, " ", SANS, size, True)
            ws = [text_w(ctx, w, SANS, size, True) for w in ch]
            total = sum(ws) + sp * (len(ch) - 1)
            sc = 1 + 0.15 * (1 - ss(a, a + 0.12, t))
            ctx.save(); ctx.translate(510, 1400); ctx.scale(sc, sc)
            x = -total / 2
            for j, w in enumerate(ch):
                P.text_outline(ctx, w, x + ws[j] / 2, 0, SANS, size, GOLD_HI if j == k else (1, 1, 1), 1.0)
                x += ws[j] + sp
            ctx.restore()
            return


# ---------------------------------------------------------------- timeline
class Run:
    def __init__(self, ep, workdir='.'):
        self.ep = ep; self.wd = workdir
        self.DUR = json.load(open(os.path.join(workdir, 'vo', 'durations.json')))
        self.TEXT = {k: c for k, c, *_ in ep.LINES}
        self.V, self.SCENES = {}, []
        t = 0.0
        for key, cap, gap, scene in ep.LINES:
            t += gap; self.V[key] = round(t, 3)
            if scene: self.SCENES.append((scene, 0.0 if not self.SCENES else round(t - 0.35, 3)))
            t += self.DUR[key]
        self.LT = round(t + getattr(ep, 'SO_GAP', 0.7), 3)           # "Stay curious" line time
        self.SO = round(self.LT - SO_LEAD, 3)                           # sign-off clip starts
        self.END = round(self.LT + SO_TAIL, 2)
        self.SC = dict(self.SCENES)
        self.cues = self._cues()

    def end(self, k): return self.V[k] + self.DUR[k]

    def scene_at(self, t):
        name, t0 = self.SCENES[0]
        for n, s in self.SCENES:
            if t >= s: name, t0 = n, s
        return name, t0

    def _cues(self):
        cues = []; c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 10, 10))
        WJ = None                                   # word timings from align_words.py, when they match the script
        wp = os.path.join(self.wd, 'words.json')
        if os.path.exists(wp):
            WJ = json.load(open(wp))
            if [w['text'] for w in WJ] != [w for k, _ in sorted(self.V.items(), key=lambda kv: kv[1]) for w in self.TEXT[k].split()]: WJ = None
        wi = 0
        for key, t0 in sorted(self.V.items(), key=lambda kv: kv[1]):
            lines = wrap(c, self.TEXT[key], SANS, 58, 780, True)
            chunks = [lines[i:i + 2] for i in range(0, len(lines), 2)]
            total = sum(len(" ".join(ch)) for ch in chunks); d = self.DUR[key]; tt = t0
            for i, ch in enumerate(chunks):
                dd = d * len(" ".join(ch)) / total
                if WJ:
                    nw = len(" ".join(ch).split())
                    tt = WJ[wi]['startMs'] / 1000 if i else t0; dd = WJ[wi + nw - 1]['endMs'] / 1000 - tt; wi += nw
                cues.append((tt, tt + dd + (0.25 if i == len(chunks) - 1 else 0.0), ch)); tt += dd
        return cues

    def captions(self, ctx, t):
        for (a, b, lines) in self.cues:
            if a <= t < b:
                al = ss(a, a + 0.12, t) * (1 - ss(b - 0.1, b, t))
                h = 76 * len(lines) + 34; y0 = 1390 - h / 2
                for i, l in enumerate(lines):
                    P.text_outline(ctx, l, 510, y0 + 75 + i * 76, SANS, 58, (1, 1, 1), al)
                return

    def _scene(self, name, t0, t):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
        fn = scene_title if name == 'title' else self.ep.SCENES[name]
        fn(ctx, t, t - t0, self)
        return surf, ctx

    def frame(self, f):
        t = f / FPS
        name, t0 = self.scene_at(t)
        surf, ctx = self._scene(name, t0, t)
        if getattr(self.ep, 'TRANSITION', 'flash') == 'crossfade':     # soft crossfade (Shorts rule, guide section 14)
            XF = getattr(self.ep, 'XFADE', 0.35)
            for i, (n, s) in enumerate(self.SCENES[1:], 1):
                if s <= t < s + XF:
                    pn, p0 = self.SCENES[i - 1]
                    prev, _ = self._scene(pn, p0, t)
                    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c2 = cairo.Context(out)
                    c2.set_source_surface(prev, 0, 0); c2.paint()
                    c2.set_source_surface(surf, 0, 0); c2.paint_with_alpha(ease_io(ss(s, s + XF, t)))
                    surf, ctx = out, c2
        else:
            for n, s in self.SCENES[1:]:
                if s - 0.12 < t < s: col(ctx, (1, 0.97, 0.88), ss(s - 0.12, s, t) * 0.8); ctx.paint()
        if getattr(self.ep, 'CAPTION_STYLE', 'lines') == 'wordpop': wordpop_captions(self, ctx, t)
        else: self.captions(ctx, t)
        return surf

    def srt(self, path):
        def ts(x):
            return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round((x % 1) * 1000)) % 1000:03d}"
        cues = [(a, min(b, self.cues[i + 1][0] - 0.02) if i + 1 < len(self.cues) else b, l) for i, (a, b, l) in enumerate(self.cues)]
        out = [f"{i}\n{ts(a)} --> {ts(b)}\n" + "\n".join(l) + "\n" for i, (a, b, l) in enumerate(cues, 1)]
        out.append(f"{len(self.cues) + 1}\n{ts(self.LT)} --> {ts(self.LT + 1.4)}\nStay curious.\n")
        open(path, 'w').write("\n".join(out))


def render_range(ep_name, f0, f1, out):
    R = Run(importlib.import_module('eps.' + ep_name))
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        s = R.frame(f); s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close(); p.wait()


# ---------------------------------------------------------------- sound
def sound(R):
    import numpy as np, soundfile as sf
    from scipy.signal import resample_poly, butter, sosfilt
    SR = 48000; N = int(R.END * SR)
    def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
    def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
    def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
    def load(path):
        s, sr = sf.read(path)
        if s.ndim > 1: s = s.mean(1)
        return resample_poly(s, SR // 1000, sr // 1000) if sr != SR else s

    class Sfx:
        rng = np.random.default_rng(3)
        buf = np.zeros((N, 2))
        def tt(self, d): return np.arange(int(d * SR)) / SR
        def add(self, sig, t0, g=1.0, pan=0.0):
            i = int(t0 * SR); n = min(len(sig), N - i)
            if n <= 0 or i < 0: return
            l = math.cos((pan + 1) * math.pi / 4) * 1.414; r = math.sin((pan + 1) * math.pi / 4) * 1.414
            self.buf[i:i + n, 0] += sig[:n] * g * l; self.buf[i:i + n, 1] += sig[:n] * g * r
        def thump(self, f0=80, d=.4):
            x = self.tt(d); f = f0 * (1 + 1.5 * np.exp(-x * 25)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 7)
        def click(self, d=.03, a=1500, b=7000, dec=200): return bp(self.rng.standard_normal(int(d * SR)), a, b) * np.exp(-self.tt(d) * dec)
        def blip(self, f, d=.12): x = self.tt(d); return np.sin(2 * np.pi * f * x) * np.exp(-x * 30)
        def bell(self, f, d=1.2):
            x = self.tt(d); return sum(a * np.sin(2 * np.pi * f * p * x) * np.exp(-x * (2.5 + p)) for p, a in ((1, 1), (2, .5), (3.01, .25)))
        def whoosh(self, d=.6, up=True):
            x = self.tt(d); n = self.rng.standard_normal(len(x)); env = np.sin(np.pi * x / d) ** 2
            return bp(n, 400, 3500) * env * 0.6
        def midi(self, m): return 440 * 2 ** ((m - 69) / 12)
        def typing(self, t0, t1, rate=11, g=.10, pan=-.2):
            k = t0
            while k < t1:
                self.add(self.click(.025, 1200, 6000, 220), k, g * self.rng.uniform(.7, 1.1), pan); k += 1 / rate * self.rng.uniform(.7, 1.3)
        def teletype(self, t0, t1, g=.09, pan=.1):
            k = t0
            while k < t1:
                self.add(self.click(.02, 600, 4000, 180), k, g * self.rng.uniform(.7, 1.0), pan); k += 1 / 10
    Sx = Sfx()
    # music: play through, jump to the ending so the final hit (src 99.2 s) lands on "Stay curious"
    src, sr = sf.read(MUSIC); assert sr == SR
    J_HIT, J_END_SRC = 99.2, 90.0
    jend = R.LT + 0.15 - (J_HIT - J_END_SRC)
    segs = [(0.0, 0.0, jend), (jend, J_END_SRC, 102.2)]
    music = np.zeros((N, 2)); XF = 0.35; fi = int(XF * SR)
    for i, (ep0, s0, s1) in enumerate(segs):
        a = int(s0 * SR); b = min(int(s1 * SR) + fi, len(src)); seg = src[a:b].copy()
        if i > 0: seg[:fi] *= np.sin(np.linspace(0, np.pi / 2, fi))[:, None]
        if i < len(segs) - 1:
            keep = int((segs[i + 1][0] - ep0) * SR) + fi; seg = seg[:keep]; seg[-fi:] *= np.cos(np.linspace(0, np.pi / 2, fi))[:, None]
        j = int(ep0 * SR); m = min(len(seg), N - j); music[j:j + m] += seg[:m]
    xx = np.arange(N) / SR
    for (a, b) in R.ep.DIPS(R):                     # music dips during "think about it" pauses
        music *= (1 - 0.7 * np.clip(np.minimum((xx - a) / 0.25, (b - xx) / 0.2), 0, 1))[:, None]
    music *= np.clip((R.END - xx) / 0.8, 0, 1)[:, None] * np.clip(xx / 0.3, 0, 1)[:, None]
    R.ep.sfx(R, Sx)
    # narration + kit "Stay curious"
    vo = np.zeros(N)
    for key, t0 in R.V.items():
        s = load(os.path.join(R.wd, 'vo', f'{key}.wav')); i = int(t0 * SR); n = min(len(s), N - i); vo[i:i + n] += s[:n]
    vo_peak = np.abs(vo).max()
    s = load(STAY_WAV); s = s / np.abs(s).max() * vo_peak * 0.92
    i = int((R.LT - STAY_ONSET) * SR); n = min(len(s), N - i); vo[i:i + n] += s[:n]
    vo = hp(vo, 90); vo = vo + .2 * bp(vo, 2500, 6000); vo = vo / np.abs(vo).max() * .7
    vost = np.stack([vo, vo], 1)
    venv = np.sqrt(np.clip(lp(vo ** 2, 8), 0, None)); venv = np.clip(venv / (venv.max() * .3), 0, 1)
    duck = 1 - .68 * np.clip(lp(venv, 2.5) * 1.3, 0, 1)            # about -10 dB under the voice
    mix = music * .34 * duck[:, None] + Sx.buf * .5 + vost
    mix = mix / np.abs(mix).max() * .89
    sf.write('mix_raw.wav', mix.astype(np.float32), SR, subtype='FLOAT')
    # loudness: two-pass loudnorm to -14 LUFS, TP -1
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    js = json.loads(m[m.rfind('{'):m.rfind('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'mix_raw.wav', '-af', af, '-ar', '48000', '-c:a', 'pcm_s24le', 'mix.wav'], check=True)
    seg = slice(int(15 * SR), int(25 * SR)); r = lambda a: 20 * np.log10(np.sqrt(np.mean(a[seg] ** 2)) + 1e-9)
    print('vo', round(r(vost), 1), 'music', round(r(music * .34 * duck[:, None]), 1))


# ---------------------------------------------------------------- 16:9
def wide(R, src, out):
    """Vertical video centred on a 1920x1080 canvas with branded side panels (title left, Ama right)."""
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1920, 1080); c = cairo.Context(s)
    # background: brand gradient + compass, drawn at 1920x1080
    vgrad(c, 0, 0, 1080, [(0, hx('#163F44')), (0.55, hx('#2F7D7A')), (1, hx('#1B4E4C'))], w=1920)
    c.save(); c.translate(960, 560)
    for k in range(16):
        L = 900 if k % 4 == 0 else (620 if k % 2 == 0 else 420)
        c.save(); c.rotate(k * math.pi / 8); poly(c, [(0, -L), (L * 0.05, 0), (0, L * 0.04), (-L * 0.05, 0)]); col(c, GOLD_HI, 0.07); c.fill(); c.restore()
    for r in (300, 520, 760): circle(c, 0, 0, r); col(c, GOLD_HI, 0.08); c.set_line_width(4); c.stroke()
    c.restore()
    E.logo_small(c, 330, 250, 1.0, 0.95)
    c.save(); c.translate(330, 560); c.scale(0.62, 0.62); c.rotate(-0.02)
    rrect(c, -460, -150, 920, 300, 30); col(c, (0, 0, 0), 0.3); c.fill()
    rrect(c, -460, -160, 920, 300, 30); col(c, PAPER); c.fill_preserve(); col(c, INK); c.set_line_width(8); c.stroke()
    for i, (l, cc) in enumerate(R.ep.TITLE_LINES): text(c, l, 0, -60 + 88 * i, TITLE, 82, INK if cc == 'ink' else TERRA, align='c')
    c.restore()
    chip(c, 330, 860, "Follow @CuriousAma", 40, GOLD, INK)
    sc = 900 / E.AMA_WAIST.get_height()
    E.draw_img(c, E.AMA_WAIST, 1570 - E.AMA_WAIST.get_width() * sc / 2, 1080 - 900, sc)
    s.write_to_png('wide_panel.png')
    vw = int(round(1080 * 1080 / 1920 / 2) * 2)
    fc = (f"[1:v]scale={vw}:1080:flags=lanczos[v];[0:v][v]overlay=(W-w)/2:0,"
          f"drawbox=x={(1920 - vw) // 2 - 4}:y=0:w=4:h=1080:color=0xD4A44A@0.9:t=fill,"
          f"drawbox=x={(1920 + vw) // 2}:y=0:w=4:h=1080:color=0xD4A44A@0.9:t=fill,format=yuv420p[o]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', '30', '-i', 'wide_panel.png', '-i', src,
                    '-filter_complex', fc, '-map', '[o]', '-map', '1:a', '-shortest', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '18', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)


if __name__ == '__main__':
    sys.path.insert(0, ENGINE)
    ep_name, cmd = sys.argv[1], sys.argv[2]
    ep = importlib.import_module('eps.' + ep_name); R = Run(ep)
    if cmd == 'still':
        for a in sys.argv[3:]: R.frame(int(round(float(a) * FPS))).write_to_png(f'still_{a}.png')
    elif cmd == 'info':
        print('LT', R.LT, 'SO', R.SO, 'END', R.END); print(R.SCENES); print(R.V)
    elif cmd == 'part':
        render_range(ep_name, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    elif cmd == 'video':
        nf = int(round(R.SO * FPS)); k = int(sys.argv[3]) if len(sys.argv) > 3 else 2
        cuts = [nf * i // k for i in range(k + 1)]
        ps = [subprocess.Popen([sys.executable, '-m', 'series', ep_name, 'part', str(cuts[i]), str(cuts[i + 1]), f'part{i}.mp4'],
                               env=dict(os.environ, PYTHONPATH=ENGINE)) for i in range(k)]
        assert all(p.wait() == 0 for p in ps)
        open('parts.txt', 'w').write("".join(f"file 'part{i}.mp4'\n" for i in range(k)))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'parts.txt', '-c', 'copy', 'main.mp4'], check=True)
    elif cmd == 'signoff':
        subprocess.run([sys.executable, os.path.join(ENGINE, 'signoff_comp.py'), SIGNOFF_CLIP, str(R.SO), str(R.LT), str(R.END),
                        ep.QUESTION, 'signoff.mp4'], check=True, env=dict(os.environ, MOUTH='2.0', PYTHONPATH=ENGINE))
    elif cmd == 'opening':
        names = [n for n, _ in R.SCENES]
        if 'title' in names:
            i = names.index('title'); t0 = R.SCENES[i][1]; t1 = R.SCENES[i + 1][1]
        else:                                   # title card played inside another scene (e.g. 'travel', first 3 s)
            t0, t1 = 0.0, 3.0
        key_opening(int((t1 - t0) * FPS) + 2); print('opening frames', len(os.listdir('op_ama')))
    elif cmd == 'sound':
        sound(R)
    elif cmd == 'master':
        open('cat.txt', 'w').write("file 'main.mp4'\nfile 'signoff.mp4'\n")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'cat.txt', '-i', 'mix.wav',
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '256k', '-t', str(R.END), '-movflags', '+faststart', f'{ep.SLUG}_vertical.mp4'], check=True)
        R.srt(f'{ep.SLUG}_captions.srt')
    elif cmd == 'wide':
        wide(R, f'{ep.SLUG}_vertical.mp4', f'{ep.SLUG}_16x9.mp4')
