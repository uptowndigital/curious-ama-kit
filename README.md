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
- signoff/ama_opening_greenscreen.mp4: animated opening (pocket watch glance). Use engine/opening_comp.py with clip offset 0.6.
- signoff/Ama_greenscreen_start_frame_9x16.png: start AND end image for every Higgsfield clip (full afro puffs, ~20% headroom, on green).
- The current opening clip has the afro puffs cropped at the top. Ricardo rejected it; it is replaced when he sends a new clip. Don't use it.
