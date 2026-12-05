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
Voice: ElevenLabs "Ama v2 - The Curious Past", voice_id mOnRbBstOYXPCBrppN5x, model eleven_v4, at natural speed (no speed-up: Ricardo, Dec 2026; viewers found the sped-up voice too fast).
- Brand name lives in one place: BRAND_NAME in engine/episode.py and brand/make_brand.py ("Curious Ama").
- brand/covers.py "Line 1" "Line 2" "Line 3" makes the grid-safe vertical cover and the YouTube thumbnail.
- signoff: run with MOUTH=2.0 (her line starts 2.0 s into the clip).
- signoff/ama_opening_greenscreen.mp4: animated opening (pocket watch glance). Approved clip (full puffs, no edge contact). Use engine/opening_comp.py with clip offset 0.6 (AMA_H=1540 default; HAIR_FRAC=0.43 removes green spill from the hair).
- signoff/Ama_greenscreen_start_frame_9x16.png: start AND end image for every Higgsfield clip (full afro puffs, ~20% headroom, on green).

## Episode runner (Dec 2026, used for ELIZA, Black Box and Deep Blue)
New episodes no longer copy ep3.py. Write one module in engine/eps/<name>.py (LINES, SEGMAP, TITLE_LINES, QUESTION, SCENES,
sfx, DIPS; see eps/eliza.py) and run everything from an episode work folder:
1. One ElevenLabs take (no "Stay curious"; the kit line is used) -> raw.mp3; `ffmpeg -i raw.mp3 -ar 48000 -ac 1 vo.wav` (natural speed, no atempo)
2. `python3 engine/segs.py vo.wav` lists pause-split segments with a rough transcript; map them to line keys in SEGMAP.
3. `python3 engine/split_vo.py vo.wav map.json vo` writes vo/<key>.wav + durations.json.
4. With PYTHONPATH=engine: `python3 -m series <ep> still 3.0 ...`, then `video`, `signoff`, `sound`, `master`, `wide`.
5. `python3 brand/covers.py "Line 1" "Line 2" "Line 3" <prefix>` for the vertical cover + YouTube thumbnail.
Fonts needed: Inter, Caprasimo, Caveat Brush, Lora, Courier 10 Pitch, DejaVu Sans (chess glyphs).
engine/assets/history/ holds the licensed archival photos (credits in each episode's posting kit).
Sign-off: comment question now appears 1.0 s after "Stay curious" and the end card holds 3.6 s.
Opening: `python3 -m series <ep> opening` keys the approved pocket-watch clip into op_ama/ once per episode; the title scene then uses it (falls back to the still image if op_ama/ is missing).
Script writing: docs/Curious_Ama_Script_Guide.md (the "why should I care" rule, structure, hooks, accuracy rules and the research hand-off template).

## People (Dec 2026): style E, flat modern with blinking eyes
Ricardo picked this style to replace stick figures. Use engine/people.py for every human in a scene, not pilot.stick:
`people.person(ctx, x, ground_y, scale, people.NEIL, t, pose='stand'|'wave'|'type'|'point', look=(dx, dy), mouth='smile'|'flat'|'o'|'grin', brow=-1..1, blinks=(t1, t2), face_dir=-1|0|1)`.
Everyone blinks automatically; pass `blinks=` to land a blink on a beat (a slow double blink after a punchline works well).
Blinks only read in a medium shot (scale ~1.5, clipped above the caption zone); plan one or two per episode. See eps/sms.py (sc_pc, sc_noreply).
New people are dicts: skin, hair, hs ('short' bowl cut, 'puffs', 'long', 'bald'), shirt, pants.
No explanatory notes on screen ("Drawn, not a photo", "Dramatization", "Fictional messages"): only license-required credits, name cards and story labels. Every script gets one or two chuckle moments with a visual gag. Both rules: script guide section 13.

## Sets, maps and Shorts motion (Dec 5, 2026)
Shorts stay calm: slow camera drift, a smooth zoom into the key detail, speech bubbles, soft crossfades, no whooshes or synthetic sound effects, no paid image generation. Full rules: script guide section 14.
- engine/sets.py: reusable code-drawn sets, starting with `office()` (1992 office at night, full of props). Add new places here.
- engine/mapkit.py: flat map from Natural Earth coastlines with eased camera keyframes, pins, labels, dotted routes and travelling icons (envelope, plane, ship, truck).
- engine/demos/: `ep05_15s_code_only.py` (reference Shorts look) and `map_template_demo.py` (map template). Both need pycairo (`pip install pycairo`).

## Drive status log (Dec 2026)
device_commit_files with a stagedPath reads the session's stored copy, which can lag a few seconds behind a fresh write and send the
previous version. After writing status.md, wait ~15 s before committing, then confirm the size with device_list_dir.
Re-staged files can also show old content for a moment: wait and re-read before editing.

## Ep 08 additions (Dec 5, 2026)
- Episode module `TRANSITION = 'crossfade'` (optional `XFADE`, default 0.35 s) gives soft crossfades between scenes instead of the cream flash.
- `series ... opening` works when the title card plays inside another scene (falls back to the first 3 s).
- Captions SRT now uses words.json (align_words.py) chunk timings when present.
- Episode `SPOKEN_ALIGN = {"25": "twenty fifth", "saturnalia": "saturn ally a"}` gives align_words.py spoken forms for numbers and words PocketSphinx doesn't know.
- eps/xmas_origins.py: Roman temple, feast, evergreen cottage, braided strands, stable-and-star and calendar scenes, all code-drawn and reusable for Curiosities of Christmas.
