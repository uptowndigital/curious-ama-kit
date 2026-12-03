"""Sound for "The Game That Taught Computers to Learn": edits the Suno track (music/track.wav) to the
timeline in timeline3.MUSIC, ducks it under narration, adds a few light effects."""
import math, numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt, fftconvolve
import timeline3 as T

SR = 48000; N = int(T.END * SR); V = T.VO
rng = np.random.default_rng(3)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def tt(d): return np.arange(int(d * SR)) / SR
def add(buf, sig, t0, g=1.0, pan=0.0):
    i = int(t0 * SR); n = min(len(sig), N - i)
    if n <= 0: return
    l = math.cos((pan + 1) * math.pi / 4) * 1.414; r = math.sin((pan + 1) * math.pi / 4) * 1.414
    buf[i:i + n, 0] += sig[:n] * g * l; buf[i:i + n, 1] += sig[:n] * g * r

# ---------------- music edit
src, sr = sf.read(getattr(T, 'MUSIC_FILE', 'music/track.wav')); assert sr == SR
music = np.zeros((N, 2)); XF = 0.35
for i, (ep0, s0, s1) in enumerate(T.MUSIC):
    a = int(s0 * SR); b = min(int(s1 * SR) + int(XF * SR), len(src))   # extra tail for the crossfade
    seg = src[a:b].copy(); n = len(seg)
    fi = int(XF * SR)
    if i > 0:  # equal-power fade in
        seg[:fi] *= np.sin(np.linspace(0, np.pi / 2, fi))[:, None]
    if i < len(T.MUSIC) - 1:
        ep_next = T.MUSIC[i + 1][0]
        keep = int((ep_next - ep0) * SR) + fi
        seg = seg[:keep]; n = len(seg)
        seg[-fi:] *= np.cos(np.linspace(0, np.pi / 2, fi))[:, None]
    j = int(ep0 * SR); m = min(n, N - j)
    music[j:j + m] += seg[:m]
# special: hold near-silence from the cut into the dip (the guessing pause)
if hasattr(T, 'JELLY_DIP'):
    a, b = T.JELLY_DIP; xx = np.arange(N) / SR
    dip = 1 - 0.75 * np.clip(np.minimum((xx - a) / 0.25, (b - xx) / 0.15), 0, 1)
    music *= dip[:, None]
# fade out at the very end
x = np.arange(N) / SR
music *= np.clip((T.END - x) / 0.8, 0, 1)[:, None] * np.clip(x / 0.3, 0, 1)[:, None]

# ---------------- light effects
sfx = np.zeros((N, 2))
def thump(f0=80, d=.4):
    x = tt(d); f = f0 * (1 + 1.5 * np.exp(-x * 25)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 7)
def click(d=.03, a=1500, b=7000, dec=200): return bp(rng.standard_normal(int(d * SR)), a, b) * np.exp(-tt(d) * dec)
def blip(f, d=.12): x = tt(d); return np.sin(2 * np.pi * f * x) * np.exp(-x * 30)
def bell(f, d=1.2):
    x = tt(d); return sum(a * np.sin(2 * np.pi * f * p * x) * np.exp(-x * (2.5 + p)) for p, a in ((1, 1), (2, .5), (3.01, .25)))
def midi(m): return 440 * 2 ** ((m - 69) / 12)
SC = dict(T.SCENES)
add(sfx, thump(70, .5), V['k1'] + 3.6, .35)                                         # stock pops up
for k in range(5): add(sfx, blip(880 + 140 * k, .06), V['k1'] + 3.9 + k * .09, .08)
for i in range(10): add(sfx, click(.03, 800, 5000, 160), SC['rules'] + .3 + i * .45, .12, -.3)   # printer
add(sfx, thump(90, .3), V['k5'] + 2.4, .3)                                         # SCORE board
for k, t0 in enumerate((V['k6'] + 2.2, V['k6'] + 3.2, V['k6'] + 4.2)): add(sfx, bell(midi(79 + 2 * k), .6), t0, .06)
for te, win in ((V['k8'] + .9, 1), (V['k9'] + 1.6, 0), (V['k9'] + 3.0, 1)):
    if win:
        for k, m in enumerate((76, 81)): add(sfx, bell(midi(m), .7), te + k * .08, .07)
    else:
        add(sfx, blip(311, .25) + 0, te, .12); add(sfx, blip(262, .3), te + .12, .12)
add(sfx, thump(80, .4), V['k12'] + 2.2, .4)                                         # 1959 stamp
add(sfx, thump(90, .3), V['k14'] + 1.9, .25)
for i in range(3): add(sfx, thump(240, .1), V['k17'] + i * .3, .2)                  # word chips
add(sfx, thump(80, .4), V['k21'] + 2.0, .4)                                         # WRONG stamp
for k in range(3): add(sfx, blip(1500 + 120 * k, .05), V['k21b'] + .2 + k * .25, .05)   # searching
for k, m in enumerate((76, 79, 83)): add(sfx, bell(midi(m), .7), V['k21b'] + 1.6 + k * .1, .06)
d = .5; x = tt(d); slip = np.sin(2 * np.pi * np.cumsum(900 - 600 * x / d) / SR) * np.exp(-x * 4)
add(sfx, slip, V['k21b'] + 3.6, .1)
for k, m in enumerate((74, 78, 81, 86)): add(sfx, bell(midi(m), 1.2), V['k24'] + .05 + k * .1, .04)

# ---------------- narration
vo = np.zeros(N)
for key, t0 in V.items():
    s, sr2 = sf.read(f'vo3_{key}.wav'); s = resample_poly(s, SR // 1000, sr2 // 1000)
    i = int(t0 * SR); n = min(len(s), N - i); vo[i:i + n] += s[:n]
vo = hp(vo, 90); vo = vo + .25 * bp(vo, 2500, 6000); vo = vo / np.abs(vo).max() * .7
vost = np.stack([vo, vo], 1)

# ducking: music ~ -11 dB under the voice, recovers in gaps
venv = np.sqrt(np.clip(lp(vo ** 2, 8), 0, None)); venv = np.clip(venv / (venv.max() * .3), 0, 1)
duck = 1 - .72 * np.clip(lp(venv, 2.5) * 1.3, 0, 1)
mix = music * .32 * duck[:, None] + sfx * .5 + vost
mix = mix / np.abs(mix).max() * .89
sf.write('mix3.wav', mix.astype(np.float32), SR, subtype='PCM_24')
seg = slice(int(20 * SR), int(30 * SR))
r = lambda a: 20 * np.log10(np.sqrt(np.mean(a[seg] ** 2)) + 1e-9)
print('vo', round(r(vost), 1), 'music', round(r(music * .32 * duck[:, None]), 1))
