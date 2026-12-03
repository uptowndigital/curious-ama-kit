# Curious Ama: production kit
Attach this zip (or connect the folder it lives in) at the start of a new chat, then say
"new Curious Ama episode" and paste the script.

- engine/: the animation code (pycairo + ffmpeg). Episode template: ep3.py / script3.py / timeline3.py / sound3.py.
  Fonts and old Ama cutouts are in engine/assets (ama_waist.png / ama_bust.png are the cleaned final images).
- ama_images/: the approved transparent Ama images. ama_bust_full_hair.png = close-up; ama_full_watch.png = waist-up source.
- music/: "A Journey of Discovery" (Suno). Final hit at ~99.2 s goes on "Stay curious".
- signoff/: Higgsfield green-screen "Stay curious" clip (temple tap). Her mouth starts at 2.0 s (MOUTH=2.0 for signoff_comp.py).
- voice/: Ama v2's "Stay curious" line, 5 s.
- brand/: profile photo, banners, watermark and the scripts that make covers.
Voice: ElevenLabs "Ama v2 - The Curious Past", voice_id mOnRbBstOYXPCBrppN5x, model eleven_v4, then sped up 12%.
- Brand name lives in one place: BRAND_NAME in engine/episode.py and brand/make_brand.py ("Curious Ama").
- brand/covers.py "Line 1" "Line 2" "Line 3" makes the grid-safe vertical cover and the YouTube thumbnail.
- signoff: run with MOUTH=2.0 (her line starts 2.0 s into the clip).
- signoff/ama_opening_greenscreen.mp4: animated opening (pocket watch glance). Approved clip (full puffs, no edge contact). Use engine/opening_comp.py with clip offset 0.6 (AMA_H=1540 default; HAIR_FRAC=0.43 removes green spill from the hair).
- signoff/Ama_greenscreen_start_frame_9x16.png: start AND end image for every Higgsfield clip (full afro puffs, ~20% headroom, on green).

## Episode runner (Dec 2026, used for ELIZA, Black Box and Deep Blue)
New episodes no longer copy ep3.py. Write one module in engine/eps/<name>.py (LINES, SEGMAP, TITLE_LINES, QUESTION, SCENES,
sfx, DIPS; see eps/eliza.py) and run everything from an episode work folder:
1. One ElevenLabs take (no "Stay curious"; the kit line is used) -> raw.mp3; `ffmpeg -i raw.mp3 -af atempo=1.12 -ar 48000 -ac 1 vo_fast.wav`
2. `python3 engine/segs.py vo_fast.wav` lists pause-split segments with a rough transcript; map them to line keys in SEGMAP.
3. `python3 engine/split_vo.py vo_fast.wav map.json vo` writes vo/<key>.wav + durations.json.
4. With PYTHONPATH=engine: `python3 -m series <ep> still 3.0 ...`, then `video`, `signoff`, `sound`, `master`, `wide`.
5. `python3 brand/covers.py "Line 1" "Line 2" "Line 3" <prefix>` for the vertical cover + YouTube thumbnail.
Fonts needed: Inter, Caprasimo, Caveat Brush, Lora, Courier 10 Pitch, DejaVu Sans (chess glyphs).
engine/assets/history/ holds the licensed archival photos (credits in each episode's posting kit).
Sign-off: comment question now appears 1.0 s after "Stay curious" and the end card holds 3.6 s.
Opening: `python3 -m series <ep> opening` keys the approved pocket-watch clip into op_ama/ once per episode; the title scene then uses it (falls back to the still image if op_ama/ is missing).
Script writing: docs/Curious_Ama_Script_Guide.md (the "why should I care" rule, structure, hooks, accuracy rules and the research hand-off template).
