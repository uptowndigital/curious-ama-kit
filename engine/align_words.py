"""Word-level timestamps by forced alignment (PocketSphinx), per narration line.
python3 align_words.py <workdir> <episode_module>  -> <workdir>/words.json  [{text, startMs, endMs}] on the episode timeline."""
import sys, os, json, re, importlib, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from pocketsphinx import Decoder
wd, epn = sys.argv[1], sys.argv[2]
sys.path.insert(0, '/home/claude/curious-ama-kit/engine'); os.chdir(wd)
import series
R = series.Run(importlib.import_module('eps.' + epn))
NUM = {'15': 'fifteen', '1992': 'nineteen ninety two', '22-year-old': 'twenty two year old', '160': 'one hundred sixty', '34': 'thirty four',
       'sms': 's m s', 'papworth': 'pap worth', 'backstory': 'back story', 'smartphones': 'smart phones', 'ttyl.': 't t y l', 'mms': 'm m s', 'lol': 'l o l', 'brb': 'b r b', 'ttyl': 't t y l', '3,': 'third', '2': 'two'}
NUM.update(getattr(R.ep, 'SPOKEN_ALIGN', {}))          # per-episode spoken forms, e.g. {'25': 'twenty fifth'}
out = []
for key, t0 in sorted(R.V.items(), key=lambda kv: kv[1]):
    shown = R.TEXT[key].split()
    spoken = []
    for i, w in enumerate(shown):
        c = re.sub(r"[^\w'-]", "", w.lower())
        if c == '3' and i > 0 and shown[i-1].lower().startswith('december'): c = '3,'
        spoken.append(NUM.get(c, NUM.get(w.lower().strip('.,'), c)).replace('-', ' '))
    x, sr = sf.read(f'vo/{key}.wav'); y = (resample_poly(x, 16000, sr) * 32767).astype(np.int16)
    times = None
    try:
        d = Decoder(samprate=16000, bestpath=False)
        d.set_align_text(" ".join(s for s in spoken if s))
        d.start_utt(); d.process_raw(y.tobytes(), full_utt=True); d.end_utt()
        segs = [(s.word, s.start_frame / 100, (s.end_frame + 1) / 100) for s in d.seg() if s.word not in ('<s>', '</s>', '<sil>', '[NOISE]', '[noise]')]
        # map aligned sub-words back to displayed words in order
        times = []; k = 0
        for sp in spoken:
            n = len(sp.split()) if sp else 0
            if n == 0 or k + n > len(segs): times.append(None); continue
            times.append((segs[k][1], segs[k + n - 1][2])); k += n
    except Exception as e:
        print('align failed', key, e)
    dur = R.DUR[key]
    if not times or any(tt is None for tt in times):
        w = [len(s) + 2 for s in shown]; acc = 0; times = []
        for ww in w: times.append((acc / sum(w) * dur, (acc + ww) / sum(w) * dur)); acc += ww
        print('fallback timing', key)
    for w, (a, b) in zip(shown, times):
        out.append({'text': w, 'startMs': int((t0 + a) * 1000), 'endMs': int((t0 + b) * 1000), 'timestampMs': None, 'confidence': None})
json.dump(out, open('words.json', 'w'), indent=0)
print(len(out), 'words'); print(out[:12])
