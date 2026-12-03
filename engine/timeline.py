"""The Curious Past — "How Did AI Start?" (pilot)
Single source of truth for timing. Edit times here; scenes and audio read from it.
All times in seconds.
"""
FPS = 30
W, H = 1080, 1920
PREVIEW_END = 22.0          # current build renders 0:00–0:22
FULL_END = 60.0

# ---- narration (scratch voice files in this folder: vo_<key>.wav)
VO = [
    ("1a", 0.70),   # "Long before ChatGPT,"
    ("1b", 2.65),   # "a mathematician wondered if a computer could fool you into thinking it was human."
    ("2a", 7.15),   # "His name was Alan Turing."
    ("2b", 9.00),   # "Imagine typing questions to someone you can't see."
    ("2c", 12.25),  # "You only get their written answers."
    ("2d", 14.20),  # "Could you tell if there was a person, or a computer, on the other side?"
]

# ---- beat 1: chat window -> cursor zoom -> 1950
HELLO = "Hello."
HELLO_START, HELLO_STEP = 0.35, 0.13
ZOOM_START, ZOOM_END = 1.95, 2.80
IRIS_START, IRIS_END = 2.95, 3.45
STAMP_1950 = 3.20
THOUGHT_POP = 4.00
DISGUISE = 5.30            # computer puts on glasses + mustache ("fool you")

# ---- beat 2: Turing card -> imitation game
CARD_IN = 6.85
CHALK_NAME = (7.20, 7.90)
CHALK_LINE = (7.90, 8.20)
CARD_SUB = 8.05
CARD_OUT = (8.85, 9.25)    # board slides up, game scene rises

QUESTION = "What's your favorite food?"
Q_TYPE = (9.55, 11.15)
Q_SEND = 11.30
REPLY_A = ("Pizza. Hard to beat!", 12.20)
REPLY_B = ("Hmm... my grandma's soup.", 12.90)
PONDER = (14.20, 17.60)    # big question marks, head scratch
GUESS = (17.60, 19.40)     # silent-ish guess beat, clock ticks
REVEAL_A = 19.40           # A = computer
REVEAL_B = 20.30           # B = human
