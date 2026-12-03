"""Split a voice wav at silences and transcribe each piece with PocketSphinx. usage: segs.py in.wav [noise_db] [min_sil]"""
import sys, re, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from pocketsphinx import Decoder
wav = sys.argv[1]; n = sys.argv[2] if len(sys.argv) > 2 else '-38'; d = sys.argv[3] if len(sys.argv) > 3 else '0.18'
out = subprocess.run(['ffmpeg', '-i', wav, '-af', f'silencedetect=n={n}dB:d={d}', '-f', 'null', '-'], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
x, sr = sf.read(wav); dur = len(x) / sr
bounds = [0.0] + [(a + b) / 2 for a, b in zip(st, en)] + [dur]
y = (resample_poly(x, 16000, sr) * 32767).astype(np.int16)
dec = Decoder(samprate=16000)
for i in range(len(bounds) - 1):
    a, b = bounds[i], bounds[i + 1]
    dec.start_utt(); dec.process_raw(y[int(a * 16000):int(b * 16000)].tobytes(), full_utt=True); dec.end_utt()
    h = dec.hyp(); print(f"{i:2d} {a:6.2f}-{b:6.2f}  {h.hypstr if h else ''}")
