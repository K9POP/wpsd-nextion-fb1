"""This folder's screen: NX4827K043 (4.3"), 480x272.  The only per-size file."""
MODEL, ROTATION = "NX4827K043", 0  # screen and rotation in app.toml
DW, DH = 480, 272               # device canvas
FLAG = (61, 43)                 # flag pictures (72x50 in the base)
TIER_STEPS = (0, 1, 2)          # font ladder steps (4 px) of small / medium / large
FONT_SCALE, FONT_ROUND = 0.85, 2  # font height = design height * scale, to the nearest 4 px
MIN_CAP = 7                     # smallest capital height of baked lettering, device px
BIG_FONTS = False
SMALL_FONTS = False
RENDER = "lcars-ultra-43"       # ~/downloads/nextion/render/<RENDER>
# Antonio ExtraBold in extra-fonts/ for design heights 24, 26, 28 (20 / 24 / 24 px)
ANTONIO = ("font-24", "font-25", "font-25")
