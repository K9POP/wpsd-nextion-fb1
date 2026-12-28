"""This folder's screen: NX8048K050 (5.0"), 800x480.  The only per-size file."""
MODEL, ROTATION = "NX8048K050", 0   # screen and rotation in app.toml
DW, DH = 800, 480               # device canvas
FLAG = (108, 75)                # flag pictures (72x50 in the base)
FONT_SCALE, FONT_ROUND = 1.5, 0     # biggest panel font = design height * scale + round
MIN_CAP = 0                     # smallest capital height of baked lettering, device px
FONTS = "LCARS-Ultra-5.0"       # folder whose source/fonts/ holds this screen's panel fonts
RENDER = "fb1-5.0"              # ~/downloads/nextion/render/<RENDER>
