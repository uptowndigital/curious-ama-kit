"""Cut one full ElevenLabs take into per-line WAVs.
python3 split_vo.py vo_fast.wav map.json outdir [noise_db] [min_sil]
map.json: {"key": [first_segment, last_segment], ...}  (segment numbers from tools/segs.py, same noise/min_sil)
Writes outdir/<key>.wav (trimmed to speech, 40 ms margin) and outdir/durations.json."""
import sys, re, json, os, subprocess, numpy as np, soundfile as sf

wav, mp, od = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
n = sys.argv[4] if len(sys.argv) > 4 else '-38'; d = sys.argv[5] if len(sys.argv) > 5 else '0.18'
os.makedirs(od, exist_ok=True)
out = subprocess.run(['ffmpeg', '-i', wav, '-af', f'silencedetect=n={n}dB:d={d}', '-f', 'null', '-'], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]
en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
x, sr = sf.read(wav)
if x.ndim > 1: x = x.mean(1)
dur = len(x) / sr
bounds = [0.0] + [(a + b) / 2 for a, b in zip(st, en)] + [dur]
thr = 10 ** (float(n) / 20)
durs = {}
for key, (s0, s1) in mp.items():
    a, b = int(bounds[s0] * sr), int(bounds[s1 + 1] * sr)
    seg = x[a:b]
    env = np.convolve(np.abs(seg), np.ones(240) / 240, 'same')
    idx = np.where(env > thr)[0]
    i0 = max(0, idx[0] - int(0.04 * sr)); i1 = min(len(seg), idx[-1] + int(0.06 * sr))
    seg = seg[i0:i1].copy()
    f = int(0.01 * sr); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    sf.write(os.path.join(od, f'{key}.wav'), seg, sr)
    durs[key] = round(len(seg) / sr, 3)
json.dump(durs, open(os.path.join(od, 'durations.json'), 'w'), indent=1)
print(json.dumps(durs))
