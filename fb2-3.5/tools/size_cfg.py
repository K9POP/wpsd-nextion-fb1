"""This folder's screen: NX4832K035 (3.5"), 480x320.  The only per-size file."""
MODEL, ROTATION = "NX4832K035", 90  # screen and rotation in app.toml
DW, DH = 480, 320               # device canvas
FLAG = (72, 50)                 # flag pictures (72x50 in the base)
FONT_SCALE, FONT_ROUND = 1, 0   # biggest panel font = design height * scale + round
MIN_CAP = 0                     # smallest capital height of baked lettering, device px
FONTS = "LCARS-Ultra"           # folder whose source/fonts/ holds this screen's panel fonts
RENDER = "fb2-3.5"                  # ~/downloads/nextion/render/<RENDER>
