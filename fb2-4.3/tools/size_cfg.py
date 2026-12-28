"""This folder's screen: NX4827K043 (4.3"), 480x272.  The only per-size file."""
MODEL, ROTATION = "NX4827K043", 0   # screen and rotation in app.toml
DW, DH = 480, 272               # device canvas
FLAG = (61, 43)                 # flag pictures (72x50 in the base)
FONT_SCALE, FONT_ROUND = 0.85, 2    # biggest panel font = design height * scale + round
MIN_CAP = 5.5                   # smallest capital height of baked lettering, device px
FONTS = "LCARS-Ultra-4.3"       # folder whose source/fonts/ holds this screen's panel fonts
RENDER = "fb2-4.3"              # ~/downloads/nextion/render/<RENDER>
