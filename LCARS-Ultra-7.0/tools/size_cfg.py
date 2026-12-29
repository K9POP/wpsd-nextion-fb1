"""This folder's screen: NX8048K070 (7.0"), 800x480.  The only per-size file."""
MODEL, ROTATION = "NX8048K070", 0  # screen and rotation in app.toml
DW, DH = 800, 480               # device canvas
FLAG = (108, 75)                # flag pictures (72x50 in the base)
TIER_STEPS = (0, 2, 3)          # font ladder steps (4 px) of small / medium / large
FONT_SCALE, FONT_ROUND = 1.5, 0  # font height = design height * scale; 0 = round down to 4 px
MIN_CAP = 0                     # smallest capital height of baked lettering, device px
BIG_FONTS = True                # ladder goes on with font-24..33 (64 px and up)
SMALL_FONTS = False             # ladder starts with font-34..37 (12 and 14 px)
RENDER = "lcars-ultra-70"       # ~/downloads/nextion/render/<RENDER>
# Antonio ExtraBold in extra-fonts/ for design heights 24, 26, 28 (36 / 36 / 40 px)
ANTONIO = ("font-34", "font-34", "font-35")
