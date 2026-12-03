"""Editable timeline — "Why Does AI Sound So Sure When It's Wrong?"
Change a start time here and both picture and sound follow. Seconds.
"""
FPS, W, H = 30, 1080, 1920

# narration start times (line text lives in script.py; durations come from vo_durations.json)
VO = {
    "c1": 2.60, "c2": 7.00,
    "h1": 12.40, "h2": 15.00, "h3": 22.60, "h4": 28.20, "h5": 31.60, "h6": 35.60,
    "m1": 41.20, "m2": 45.80, "m3": 48.90, "m4": 53.20,
    "m5": 55.20, "m6": 60.80, "m7": 67.00,
    "a1": 70.50, "a2": 75.10, "a3": 80.90, "a4": 84.40,
    "s1": 88.10,
}

# scene boundaries
SCENES = [
    ("cold_open",   0.00),   # AI recommends a coffee shop, drive, empty storefront, title + promise
    ("rewind",     12.20),   # rewind to the 1950s
    ("dartmouth",  14.80),   # Dartmouth 1956, Hanover NH
    ("samuel",     22.40),   # Arthur Samuel at IBM
    ("checkers",   27.60),   # one piece moves, pull back: one computer plays both sides
    ("nextword",   41.00),   # language models predict the next piece of text
    ("jelly",      48.60),   # "peanut butter and ___" -> pause -> JELLY
    ("patterns",   55.00),   # thank-you note vs. invented coffee shop; sounds right vs. is true
    ("apply",      70.30),   # how it sounds vs. check the source
    ("replay",     80.70),   # replay the decision: check the shop's own listing
    ("signoff",    87.40),   # Ama portrait push-in, "Stay curious."
]
END = 90.6

# cold-open beats
Q_TYPE = (0.35, 1.25); Q_SEND = 1.40; AI_DOTS = 1.60; AI_REPLY = 2.20
DRIVE = (5.00, 6.00); STOREFRONT = 5.95; TITLE_POP = 7.20; PROMISE_1 = 8.90; PROMISE_2 = 10.40
# jelly guess pause
BLANK_TYPED = 50.40; JELLY = 53.20
# replay beats
REPLAY_SEARCH = 81.90; REPLAY_NO = 83.30; REPLAY_GOOD = 85.30
