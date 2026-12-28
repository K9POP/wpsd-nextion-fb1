"""This folder's screen: NX4024K032 (3.2"), 400x240.  The only per-size file."""
MODEL, ROTATION = "NX4024K032", 90  # screen and rotation in app.toml
DW, DH = 400, 240               # device canvas
FLAG = (54, 38)                 # flag pictures (72x50 in the base)
FONT_SCALE, FONT_ROUND = 0.75, 2    # biggest panel font = design height * scale + round
MIN_CAP = 6                     # smallest capital height of baked lettering, device px
FONTS = "LCARS-Ultra-3.2"       # folder whose source/fonts/ holds this screen's panel fonts
RENDER = "fb1-3.2"              # ~/downloads/nextion/render/<RENDER>
