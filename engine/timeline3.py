"""Timeline for "The Game That Taught Computers to Learn" — computed from script3.py
(gap before each line) and vo3_durations.json. Edit gaps in script3.py, not here."""
import json, os
from script3 import LINES, TAIL

FPS, W, H = 30, 1080, 1920
_HERE = os.path.dirname(os.path.abspath(__file__))
DUR = json.load(open(os.path.join(_HERE, 'vo3_durations.json')))
TEXT = {k: c for k, c, *_ in LINES}

VO, SCENES = {}, []
_t = 0.0
for key, cap, tts, gap, scene in LINES:
    _t += gap
    VO[key] = round(_t, 3)
    if scene:
        SCENES.append((scene, 0.0 if not SCENES else round(_t - 0.35, 3)))
    _t += DUR[key]
END = round(_t + TAIL, 2)


def end(key):
    return VO[key] + DUR[key]


# ---- music edit: (episode_start, source_start, source_end) segments from the Suno track
BAR = 4 * 0.5973      # 100.4 BPM
JELLY_HIT_SRC = 103.0  # loud hit after the near-silent dip in the track
_cut_dip = end('k17') - 0.6                       # leave the music right as "peanut butter and..." ends
_dip_src = JELLY_HIT_SRC - (VO['k18'] - _cut_dip)  # so the hit lands on "Jelly."
_jump1_ep = 46.0
_jump1_src = 46.0 + 4 * BAR                       # skip ahead 4 bars into the old->new break
_seg2_end_src = _jump1_src + (_cut_dip - _jump1_ep)
_seg3_end_ep = _cut_dip + (108.9 - _dip_src)
_seg4_src = 108.9 - 13 * BAR                      # reuse a modern section, phase-aligned
_ending_src = 108.3                                # break + final hit + fade (track end 115.0)
_ending_ep = VO['k24'] - (112.5 - _ending_src)     # final hit on "Stay curious"
_seg4_end_src = _seg4_src + (_ending_ep - _seg3_end_ep)
MUSIC = [
    (0.0, 0.0, _jump1_ep),
    (_jump1_ep, _jump1_src, _seg2_end_src),
    (_cut_dip, _dip_src, 108.9),
    (_seg3_end_ep, _seg4_src, _seg4_end_src),
    (_ending_ep, _ending_src, 115.0),
]

# ---- "A Journey of Discovery" (new brand track): play straight through, then jump to its ending so
# the final hit (src 99.2 s) lands on "Stay curious".
MUSIC_FILE = 'music/journey.wav'
_J_HIT, _J_END_SRC = 99.2, 90.0
_j_ending_ep = VO['k24'] + 0.15 - (_J_HIT - _J_END_SRC)
MUSIC = [(0.0, 0.0, _j_ending_ep), (_j_ending_ep, _J_END_SRC, 102.2)]
JELLY_DIP = (end('k17') - 0.2, VO['k18'] + 0.1)   # music drops during the guessing pause
