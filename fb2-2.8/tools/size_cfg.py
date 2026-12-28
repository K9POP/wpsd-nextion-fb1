"""This folder's screen: NX3224K028 (2.8"), 320x240.  The only per-size file."""
MODEL, ROTATION = "NX3224K028", 90  # screen and rotation in app.toml
DW, DH = 320, 240               # device canvas
FLAG = (48, 33)                 # flag pictures (72x50 in the base)
FONT_SCALE, FONT_ROUND = 0.75, 2    # biggest panel font = design height * scale + round
MIN_CAP = 6                     # smallest capital height of baked lettering, device px
FONTS = "LCARS-Ultra-2.8"       # folder whose source/fonts/ holds this screen's panel fonts
RENDER = "fb2-2.8"              # ~/downloads/nextion/render/<RENDER>
