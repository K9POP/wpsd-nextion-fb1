"""This folder's screen: NX4024K032 (3.2"), 400x240.  The only per-size file."""
MODEL, ROTATION = "NX4024K032", 90  # screen and rotation in app.toml
DW, DH = 400, 240               # device canvas
FLAG = (54, 38)                 # flag pictures (72x50 in the base)
TIER_STEPS = (0, 1, 2)          # font ladder steps (4 px) of small / medium / large
FONT_SCALE, FONT_ROUND = 0.75, 2  # font height = design height * scale, to the nearest 4 px
MIN_CAP = 7                     # smallest capital height of baked lettering, device px
BIG_FONTS = False
SMALL_FONTS = True              # needs font-34..37 in extra-fonts/ (Jost and RM, 12 and 14 px)
RENDER = "lcars-ultra-32"       # ~/downloads/nextion/render/<RENDER>
# Antonio ExtraBold in extra-fonts/ for design heights 24, 26, 28 (20 px)
ANTONIO = ("font-38", "font-38", "font-38")
