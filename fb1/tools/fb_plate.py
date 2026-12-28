#!/usr/bin/env python3
"""Shared kit of the fb1 and fb2 themes, for every screen size (a module, not a script).

The pages are in fb_plate_all.py (fb1) and fb2_plate.py (fb2).  This file holds what they have
in common: geometry, palette, lettering, icons, live fields, the lights of the top box, the RSSI
bar, the checks and the previews.  run() builds a theme.

Builders write design units, the pixels of the 3.5" build (480x320).  size_cfg.py in tools/ of
the folder being built gives the real canvas: X() and Y() map positions, K scales lettering,
lines and icons, so a circle stays a circle.

Rules that keep the panel right:
  - a text component always paints its whole box in `bco`, so the plate under it must be flat
    in exactly that colour; colours of components are exact RGB565 values;
  - captions and values are measured with the panel's own .zi fonts (panel_font.py);
  - nothing but the lights may lie on the frame of the top box.
"""
import json
import os
from itertools import groupby

from PIL import Image, ImageDraw, ImageFont

import panel_font
import size_cfg
from size_cfg import DH, DW, FLAG, FONT_ROUND, FONT_SCALE, MIN_CAP

TOOLS = os.path.dirname(os.path.abspath(size_cfg.__file__))     # tools/ of the folder being built
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(TOOLS, "out")                                # scratch output, git-ignored
PREVIEWS = os.path.join(os.path.dirname(TOOLS), "previews")
PANEL_FONTS = os.path.join(REPO, size_cfg.FONTS, "source", "fonts")
SAMPLE_FLAGS = os.path.join(REPO, "fb1", "source", "pictures")  # flags of the base, for previews
JOST_TTF = os.path.expanduser("~/builds/themes/fonts/Jost.ttf")

PAGES = ["MMDVM", "DMR", "DStar", "YSF", "P25", "NXDN", "POCSAG", "M17", "Info", "WPSD"]

# The home page shows the owner's call with the DMR ID (t0) and the ID alone (t5), because the
# host sends both.  False takes the ID off the screen again.
SHOW_OWNER_ID = True

# ----------------------------------------------------------------- palette ----
P = {   # exact RGB565 values: R and B multiples of 8, G of 4
    "bg":       "#000818",      # page
    "bar":      "#001030",      # top box
    "well":     "#000818",      # clock
    "line":     "#1850A8",      # frames and rules; the lights run on this colour
    "blue":     "#2080F8",
    "logo":     "#3890F8",
    "cyan":     "#40B8F8",      # panel titles; the blue light
    "rx":       "#20E040",
    "rx_fill":  "#001808",
    "rx_dim":   "#106020",
    "tx":       "#F83030",      # also the red light
    "tx_fill":  "#200000",
    "tx_dim":   "#701010",
    "ts2":      "#2080F8",      # DMR time slot 2
    "ts2_dim":  "#103070",
    "panel":    "#000C28",
    "panel_hd": "#002058",
    "rule":     "#082048",
    "label":    "#88A8D0",
    "white":    "#F8FCF8",
    "yellow":   "#F8F800",
    "amber":    "#F8C000",
    "green":    "#40F840",
    "grey":     "#506078",
    "tile":     "#101828",
    "black":    "#000000",      # flag boxes
    "seg":      "#303848",      # dark segments of the RSSI bar
    "dim_fill": "#080C18",      # fb2: tiles that are off
    "dim_bd":   "#182030",
}


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def is565(c):
    r, g, b = rgb(c)
    return r % 8 == 0 and g % 4 == 0 and b % 8 == 0


def mix(a, b, t):
    """a blended toward b: 0 = a, 1 = b."""
    return "#%02X%02X%02X" % tuple(round(p + (q - p) * t) for p, q in zip(rgb(a), rgb(b)))


# ---------------------------------------------------------------- geometry ----
W, H, S = 480, 320, 3           # design canvas, supersampling factor of the drawing
SX, SY = DW / W, DH / H
K = min(SX, SY)


def X(v):
    return int(v * SX + 0.5)


def Y(v):
    return int(v * SY + 0.5)


def rect(x, y, w, h):
    """Design box -> device box.  The edges are mapped, so boxes that touch keep touching."""
    left, top = X(x), Y(y)
    return left, top, X(x + w) - left, Y(y + h) - top


def lw(v):
    """Line width in device pixels."""
    return max(1, int(v * K + 0.5))


# ----------------------------------------------------- lights of the top box ----
# The top box has a frame.  A blue and a red light run round it clockwise, half a lap apart.
# The frame is divided into cells; each tick of `fxtimer` moves both lights by one cell.
FX_MS = 200                                 # timer period: 5 steps a second
FX_TAIL, FX_SIDE = 5, 4                     # lit cells of a light; cells on a short side
FX_T = max(2, int(2 * K + 0.5))             # thickness of the frame
FX_W = DW // 40                             # length of a cell along the top and the bottom
FX_H = int((44 * SY - 2 * FX_T) / FX_SIDE)  # length of a cell along the sides
BAR_H = 2 * FX_T + FX_SIDE * FX_H           # height of the top box: 44 on the 3.5" build
LIGHTS = ("cyan", "tx")
ATLAS_V = 2 * len(LIGHTS) * FX_T            # where the vertical strips of the atlas begin
LANES = {"bar": (0, 0, DW, BAR_H),          # the frames: nine pages, boot splash
         "splash": (DW // 4, Y(16), DW // 2, BAR_H)}

# ---------------------------------------------------------------- RSSI bar ----
# The segmented bar of the reference pictures, in the footer of the voice pages.  It follows the
# RSSI field.  That is a text like "-78dBm", so the panel looks at its digits: one step for ten
# dB.  The plate shows the bar dark.  A lit and a dark bar are in the atlas, below the lights, and
# xpic puts pieces of them over the plate.
SEGMENTS = 22
SEG_W = int(7 * SX)                         # a segment with the gap behind it
SEG_GAP = max(1, SEG_W * 2 // 7)
METER_W, METER_H = SEGMENTS * SEG_W, int(14 * SY) + 1       # a bar in the atlas
METER_Y = ATLAS_V + (FX_TAIL + 1) * FX_H    # where the lit one begins, the dark one is below it
METER = {"2": 22, "3": 22, "4": 22, "5": 20, "6": 17, "7": 14, "8": 11, "9": 8,     # -2x to -9x dBm
         "10": 5, "11": 3, "12": 1, "13": 1}        # -10x and weaker: segments that are lit


def meter_lit(txt):
    """Lit segments for an RSSI text, found as the panel does it (meter_code in apply_fb2.py)."""
    return METER.get(txt[1:3] if txt[1:2] == "1" else txt[1:2], 0)


def meter_crops(x, y, h, lit):
    """What paints a bar at x, y: the lit part and the dark rest, as crops like in fx_steps()."""
    on = lit * SEG_W
    parts = (x, on, METER_Y), (x + on, METER_W - on, METER_Y + METER_H)
    return [f"{at},{y},{w},{h},{at - x},{strip}" for at, w, strip in parts if w]


# ------------------------------------------------- paths and picture of the lights ----
def lane(x, y, w, h):
    """The cells of a frame, clockwise from its top left corner: (edge, x, y)."""
    right, low = x + w - FX_T, y + h - FX_T
    along = range(w // FX_W)
    return ([("top", x + i * FX_W, y) for i in along]
            + [("right", right, y + FX_T + i * FX_H) for i in range(FX_SIDE)]
            + [("bottom", x + w - (i + 1) * FX_W, low) for i in along]
            + [("left", x, low - (i + 1) * FX_H) for i in range(FX_SIDE)])


def fx_steps(cells):
    """What each tick paints: for every light one crop of the atlas per edge it lies on, as
    "x,y,w,h,source x,source y".  The first cell of a light is a resting one: it puts the frame
    back behind the tail, so nothing else is needed to erase."""
    out = []
    for tick in range(len(cells)):
        crops = []
        for light in range(len(LIGHTS)):
            tail = tick + light * len(cells) // len(LIGHTS)
            run = [cells[(tail + n) % len(cells)] for n in range(FX_TAIL + 1)]
            for edge, part in groupby(enumerate(run), key=lambda item: item[1][0]):
                part = list(part)
                first, last = part[0][0], part[-1][0]
                x, y = min(c[1] for _, c in part), min(c[2] for _, c in part)
                back = edge in ("bottom", "left")           # the light runs against x or y
                skip = FX_TAIL - last if back else first
                slot, count = (light * 2 + back) * FX_T, last - first + 1
                if edge in ("top", "bottom"):
                    crop = x, y, count * FX_W, FX_T, skip * FX_W, slot
                else:
                    crop = x, y, FX_T, count * FX_H, slot, ATLAS_V + skip * FX_H
                crops.append(",".join(map(str, crop)))
        out.append(crops)
    return out


def fx_atlas():
    """The one picture everything that moves is cut from.  The lights as they lie on each edge:
    per light a strip in reading direction and one mirrored, first the horizontal ones, below them
    the vertical ones.  Then the RSSI bar, lit and dark."""
    cells = FX_TAIL + 1
    im = Image.new("RGB", (max(cells * FX_W, METER_W), METER_Y + 2 * METER_H), rgb(P["line"]))
    im.paste(rgb(P["panel"]), (0, METER_Y, im.width, im.height))
    d = ImageDraw.Draw(im)
    for i in range(SEGMENTS):               # green, then yellow, orange at the end
        at = i / (SEGMENTS - 1)
        lit = (mix(P["rx"], P["yellow"], min(1, max(0, (at - 0.4) / 0.35))) if at < 0.75
               else mix(P["yellow"], "#F88000", (at - 0.75) * 4))
        for top, color in ((METER_Y, lit), (METER_Y + METER_H, P["seg"])):
            d.rectangle((i * SEG_W, top, (i + 1) * SEG_W - SEG_GAP - 1, top + METER_H - 1),
                        fill=rgb(color))
    px = im.load()
    for light, name in enumerate(LIGHTS):
        for back in (0, 1):
            slot = (light * 2 + back) * FX_T
            for cell, vertical in ((FX_W, False), (FX_H, True)):
                size = cells * cell
                for i in range(cell, size):         # the tail fades in, the last cell is full
                    glow = min(1, (i - cell + 1) / (size - 2 * cell))
                    shade = rgb(mix(P["line"], P[name], glow))
                    at = size - 1 - i if back else i
                    for t in range(slot, slot + FX_T):
                        px[(t, ATLAS_V + at) if vertical else (at, t)] = shade
    return im


def fx_paint(im, crops, atlas):
    """Paint crops of the atlas into a picture of the page, as the panel does with xpic."""
    for crop in crops:
        x, y, w, h, sx, sy = map(int, crop.split(","))
        im.paste(atlas.crop((sx, sy, sx + w, sy + h)), (x, y))
    return im


# --------------------------------------------------------------- lettering ----
CAP = 0.7                       # capital height of Jost, in ems
CHROME = [(-0.09, "#FFFFFF"), (0.44, "#C8E0F8"), (0.56, "#5898F0"), (1.09, "#1848B0")]
_ttf = {}


def ttf(size, bold):
    key = max(1, round(size * S)), bold
    if key not in _ttf:
        _ttf[key] = ImageFont.truetype(JOST_TTF, key[0])
        if bold:
            _ttf[key].set_variation_by_name("Bold")
    return _ttf[key]


def chrome_face(size, top, height):
    """Chrome gradient for lettering whose line begins at `top` and is `height` high."""
    column = Image.new("RGB", (1, size[1]))
    for y in range(size[1]):
        at = (y - top) / height
        for (p0, c0), (p1, c1) in zip(CHROME, CHROME[1:]):
            if at <= p1:
                break
        column.putpixel((0, y), rgb(mix(c0, c1, min(1, max(0, (at - p0) / (p1 - p0))))))
    return column.resize(size)


# ------------------------------------------------------------------- plate ----
class Plate:
    """One page: its drawing, S times the device size, and the components on it."""

    def __init__(self, name, frame="bar"):
        self.name, self.frame = name, frame
        self.im = Image.new("RGB", (DW * S, DH * S), rgb(P["bg"]))
        self.d = ImageDraw.Draw(self.im)
        self.comps = {}         # component name -> attributes, in device pixels
        self.meters = {}        # RSSI field -> its bar: x, y, height in device pixels
        self.baked = []         # captions drawn with a panel font, see bake()
        self.sample = {}        # field -> typical text of the host, for the previews
        self.worst = {}         # field -> longest texts it must show in full
        self.long = {}          # field -> free text that may be cut at the right; reported
        self.cut = []           # lettering left out on this screen
        self.words = []         # all lettering of the plate
        self.probs = []

    # -- boxes on whole device pixels: everything a component may lie on
    def dbox(self, x, y, w, h, fill=None, outline=None, width=1, r=0, corners=None):
        """Rectangle in device pixels, width and radius too."""
        at = (x * S, y * S, (x + w) * S - 1, (y + h) * S - 1)
        look = dict(fill=fill and rgb(fill), outline=outline and rgb(outline), width=width * S)
        r = min(int(r * S + 0.5), min(w, h) * S // 2 - 1)
        if r > 0:
            self.d.rounded_rectangle(at, radius=r, corners=corners, **look)
        else:
            self.d.rectangle(at, **look)

    def box(self, x, y, w, h, fill=None, outline=None, width=1, r=0):
        """Rectangle in design units."""
        self.dbox(*rect(x, y, w, h), fill, outline, lw(width), r * K)

    def hline(self, x, y, w, color):
        self.dbox(X(x), Y(y), X(x + w) - X(x), lw(1), color)

    def vline(self, x, y, h, color):
        self.dbox(X(x), Y(y), lw(1), Y(y + h) - Y(y), color)

    # -- free shapes in design units
    def poly(self, pts, fill):
        self.d.polygon([(x * SX * S, y * SY * S) for x, y in pts], fill=rgb(fill))

    def oval(self, x, y, w, h, outline, width=1):
        self.d.ellipse((x * SX * S, y * SY * S, (x + w) * SX * S, (y + h) * SY * S),
                       outline=rgb(outline), width=max(1, round(width * K * S)))

    # -- lettering
    def letter(self, x, y, txt, size, color, ax, bold, italic, track, limit, stroke=0):
        """A line of Jost with the middle of its capitals on y.  x, y in design units, the rest
        in device pixels; color None = chrome.  Returns the squeeze that `limit` asked for."""
        f, pad = ttf(size, bold), int((4 + stroke + size * italic) * S)
        runs = list(txt) if track else [txt]            # whole lines keep their kerning
        widths, gap = [f.getlength(run) for run in runs], track * S
        width, height = sum(widths) + gap * (len(runs) - 1), sum(f.getmetrics())
        mask = Image.new("L", (int(width) + 2 * pad, height + 2 * pad), 0)
        d, pen = ImageDraw.Draw(mask), pad
        for run, advance in zip(runs, widths):
            d.text((pen, pad), run, font=f, fill=255, stroke_width=round(stroke * S))
            pen += advance + gap
        if italic:              # sheared about the middle of the line, so it stays in place
            mask = mask.transform(mask.size, Image.AFFINE,
                                  (1, italic, -italic * mask.height / 2, 0, 1, 0), Image.BICUBIC)
        squeeze = min(1, limit * S / width) if limit else 1
        if squeeze < 1:
            mask = mask.resize((max(1, round(mask.width * squeeze)), mask.height), Image.LANCZOS)
        ink = (Image.new("RGB", mask.size, rgb(color)) if color
               else chrome_face(mask.size, pad, height))
        left = x * SX * S - ({"l": 0, "m": width / 2, "r": width}[ax] + pad) * squeeze
        top = y * SY * S - height / 2 - pad
        self.im.paste(ink, (round(left), round(top)), mask)
        return squeeze

    def text(self, x, y, txt, px, color, ax="l", bold=True, italic=0.0, track=0.0, max_w=None,
             opt=False):
        """Baked lettering; px is its size on the 3.5" build.  Where that would get too small to
        read it is enlarged to MIN_CAP, or left out if `opt`; wider than max_w it is squeezed.
        Returns whether it was drawn."""
        size = px * K
        if size * CAP < MIN_CAP:
            if opt:
                self.cut.append(txt)
                return False
            size = MIN_CAP / CAP
        squeeze = self.letter(x, y, txt, size, color, ax, bold, italic, track * K,
                              max_w and max_w * SX)
        if squeeze < 0.65:
            self.probs.append(f"{self.name}: '{txt}' is squeezed to {squeeze:.0%}")
        self.words.append(txt)
        return True

    def chrome(self, x, y, txt, px, italic=0.2, track=0.0, rim=1.4, max_w=None):
        """Chrome-blue wordmark with a dark outline, centred on x, y."""
        for stroke, color in ((3, "#000818"), (rim, P["logo"]), (0, None)):
            self.letter(x, y, txt, px * K, color, "m", True, italic, track * K,
                        max_w and max_w * SX, stroke * K)
        self.words.append(txt)

    # -- the result
    def bake(self):
        """Take the captions marked `art` off the component list: src35 has no component for
        them, so they are drawn into the plate, in the same font as the others."""
        self.baked = [c for c in self.comps.values() if c.get("art")]
        self.comps = {n: c for n, c in self.comps.items() if not c.get("art")}

    def image(self):
        """The finished plate in device pixels, the frame of the top box on top."""
        self.dbox(*LANES[self.frame], outline=P["line"], width=FX_T)
        im = self.im.resize((DW, DH), Image.BOX)        # BOX keeps flat areas exactly flat
        for c in self.baked:
            panel_font.draw(im, pfont(c["font"]), c, c["txt"])
        return im


class Pen:
    """Icon shapes around a point (design units), scaled by K in both directions."""

    def __init__(self, pl, x, y, k=1.0):
        self.d, self.x, self.y, self.k = pl.d, x * SX * S, y * SY * S, K * S * k

    def at(self, x, y):
        return self.x + x * self.k, self.y + y * self.k

    def width(self, v):
        return max(1, round(v * self.k))

    def poly(self, pts, fill):
        self.d.polygon([self.at(*p) for p in pts], fill=rgb(fill))

    def line(self, pts, color, width=1.0):
        self.d.line([self.at(*p) for p in pts], fill=rgb(color), width=self.width(width))

    def oval(self, x, y, rx, ry, fill=None, outline=None, width=1.0):
        self.d.ellipse((*self.at(x - rx, y - ry), *self.at(x + rx, y + ry)),
                       fill=fill and rgb(fill), outline=outline and rgb(outline),
                       width=self.width(width))

    def dot(self, x, y, r, fill):
        self.oval(x, y, r, r, fill)

    def arc(self, x, y, r, a0, a1, color, width=1.0):
        self.d.arc((*self.at(x - r, y - r), *self.at(x + r, y + r)), a0, a1,
                   fill=rgb(color), width=self.width(width))

    def box(self, x, y, w, h, fill=None, outline=None, width=1.0, r=0.0):
        at = [round(v) for v in (*self.at(x, y), *self.at(x + w, y + h))]
        self.d.rounded_rectangle(at, radius=int(r * self.k), fill=fill and rgb(fill),
                                 outline=outline and rgb(outline), width=self.width(width))


# ------------------------------------------------------------------- icons ----
def bars(pl, x, y, col, dim):
    """Signal glyph, 26x14 from x, y.  Decoration: the live reading is RSSI."""
    pen = Pen(pl, x, y)
    for i in range(5):
        high = 3 + i * 2.75
        pen.box(i * 5.4, 14 - high, 3.6, high, col if i < 4 else dim)


def globe(pl, x, y, k=1.0):
    """Earth, 24 px wide."""
    pen = Pen(pl, x, y, k)
    pen.oval(0, 0, 12, 12, "#1060C8", "#80C0F8", 1)
    pen.oval(0, 0, 5.4, 12, None, "#5098E8", 0.8)
    pen.line([(-12, 0), (12, 0)], "#5098E8", 0.8)
    pen.poly([(-8, -6), (-2, -9), (1, -4), (-3, 1), (-7, -1)], "#30B048")
    pen.poly([(2, 2), (8, -2), (9, 5), (4, 9)], "#30B048")
    pen.oval(-3.5, -4.5, 3, 3, None, "#A8D8F8", 0.6)


def glyphs(pl, at, y, px):
    """WiFi and WPSD marks of the reference pictures (decoration, the host sends no such state).
    at: x of the wave, the word, its dot, the rule, the berry, the word and its dot."""
    wave, wifi, dot1, rule, berry, wpsd, dot2 = at
    pen = Pen(pl, wave, y)
    for r in (9, 6, 3):
        pen.arc(0, 4.5, r, 225, 315, P["blue"], 1.6)
    pen.dot(0, 4, 1.2, P["blue"])
    pl.text(wifi, y, "WiFi", px, P["white"], max_w=dot1 - 5 - wifi)
    Pen(pl, dot1, y).dot(0, 0, 3, P["green"])
    pl.vline(rule, y - 6, 12, P["line"])
    pen = Pen(pl, berry, y)
    pen.poly([(-4, -7), (0, -4), (4, -7), (0, -5.5)], P["green"])
    for dx, dy in ((-2.6, -1.5), (2.6, -1.5), (0, 0.5), (-2.6, 2.6), (2.6, 2.6), (0, 4.8)):
        pen.dot(dx, dy, 2.1, "#D02050")
    pl.text(wpsd, y, "WPSD", px, P["white"], max_w=dot2 - 5 - wpsd)
    Pen(pl, dot2, y).dot(0, 0, 3, P["green"])


# --------------------------------------------------------- shared page parts ----
def logo(pl, x=72, y=21.5):
    """MMDVM wordmark, 132 px wide, centred on x, y."""
    pl.chrome(x, y, "MMDVM", 31, italic=0.22, track=-0.5, rim=1.6, max_w=132)
    pl.hline(x - 66, y + 11.5, 132, P["logo"])
    pl.text(x, y + 16.5, "MULTI MODE DIGITAL VOICE MODEM", 6.6, P["white"], "m", track=0.2,
            max_w=134, opt=True)


def bar(pl):
    """The top box with the logo.  Plate.image() draws its frame, the way of the lights."""
    pl.dbox(*LANES["bar"], P["bar"])
    logo(pl)
    pl.vline(142, 6, 32, P["line"])


def panel(pl, x, y, w, h, title=""):
    """Panel with an 18 px title strip."""
    left, top, wide, high = rect(x, y, w, h)
    line, strip = lw(1), Y(y + 19) - top
    pl.dbox(left, top, wide, high, P["panel"], P["line"], line, 7 * K)
    pl.dbox(left + line, top + line, wide - 2 * line, strip - line, P["panel_hd"], r=6 * K,
            corners=(True, True, False, False))
    pl.dbox(left + line, top + strip, wide - 2 * line, line, P["line"])
    if title:
        pl.text(x + 9, y + 10, title, 13, P["cyan"])


def frame(pl, x, y, w, h, look, rule, title="", sub="", sub_w=None):
    """Coloured frame with a header row that ends at a thin rule.  look: rx, tx or ts2."""
    col, dim, mid = P[look], P[look + "_dim"], y + rule / 2 + 1
    pl.box(x, y, w, h, P["panel" if look == "ts2" else look + "_fill"], col, 2, 8)
    if title:
        pl.text(x + 9, mid, title, 21, col)
    if sub:
        pl.text(x + 40, mid + 1, sub, 9, P["label"], track=1.2, max_w=sub_w)
    bars(pl, x + w - 36, mid - 7, col, dim)
    pl.hline(x + 7, y + rule, w - 14, dim)


def footer(pl, top):
    """Strip along the bottom edge; `top` is where its content may begin."""
    y = Y(top - 1)
    pl.dbox(0, y, DW, DH - y, P["panel"])
    pl.dbox(0, y, DW, lw(1.5), P["line"])


def meter(pl, x, y, h, word, field, ink="label"):
    """RSSI bar of `field` with its caption at x; 194 px wide."""
    pl.text(x, y + h / 2, word, 11 if h > 10 else 9, P[ink], max_w=37)
    left, top, _, high = rect(x + 40, y, 1, h)
    for i in range(SEGMENTS):
        pl.dbox(left + i * SEG_W, top, SEG_W - SEG_GAP, high, P["seg"])
    pl.meters[field] = left, top, high


def tagline(pl, top):
    """Right end of the footer: slogan and globe, x 332..477."""
    pl.text(448, top + 11, "Ham Radio", 12, P["white"], "r", italic=0.15, max_w=116)
    pl.text(448, top + 25, "Connects the World", 12, P["logo"], "r", italic=0.15, max_w=116)
    globe(pl, 465, top + 18)


BUTTONS = {"power": "#F84040", "restart": "#F8A020", "info": "#40A0F8", "home": "#40B8F8"}


def button(pl, name, x, kind, picture):
    """Round footer button in a 36x36 box from x, 283.  `picture` of the base is replaced by the
    piece of the plate under the box."""
    pen, col = Pen(pl, x + 18, 301), BUTTONS[kind]
    pen.oval(0, 0, 16, 16, "#081838", col, 2)
    if kind == "power":
        pen.arc(0, 1, 8, 300, 240, col, 2.6)
        pen.line([(0, -9), (0, 0)], col, 2.6)
    elif kind == "restart":
        pen.arc(0, 0, 8, 40, 330, col, 2.6)
        pen.poly([(9.5, -9), (10, -1.5), (3, -4)], col)
    elif kind == "info":
        pen.dot(0, -7.2, 1.8, col)
        pen.line([(0, -2.5), (0, 9)], col, 2.6)
    else:
        pen.poly([(0, -9.5), (9, -1), (-9, -1)], col)
        pen.box(-6.5, -1.5, 13, 10, col)
        pen.box(-2, 2, 4, 6.5, "#081838")
    pl.comps[name] = PIC(x, 283, 36, 36, "button", replaces=picture)


# -------------------------------------------------------------- components ----
# Keys that only matter here and are not written to the layout:
#   face, size  typeface and font height on the 3.5" build; fit() turns them into `font`
#   grp         components that must get the same font (rows of a column)
#   tails       small letters may arrive, so the tails of g j p q y need room as well
#   art         a caption without a component in src35: goes into the plate
META = {"face", "size", "grp", "tails", "art"}


def C(x, y, w, h, face, size, pco, bco, xcen=0, **extra):
    """Text component; the box in design units."""
    x, y, w, h = rect(x, y, w, h)
    return dict(type="text", x=x, y=y, w=w, h=h, face=face, size=size, pco=P[pco], bco=P[bco],
                xcen=xcen, **extra)


def HIDDEN(x, y, bco, h=10, **extra):
    """A component that must exist but has nothing to show: empty, in the colour under it."""
    return C(x, y, 10, h, "Jost", 16, bco, bco, hidden=True, txt="", **extra)


def PIC(x, y, w, h, kind="picture", **extra):
    x, y, w, h = rect(x, y, w, h)
    return dict(type=kind, x=x, y=y, w=w, h=h, **extra)


def flag(pl, name, x, y, country):
    """Flag component in its well.  Flag pictures scale with K, so on some screens they are
    smaller than the 72x50 place they have in the design; they stay in its middle."""
    left, top, w, h = rect(x, y, 72, 50)
    left, top, edge = left + (w - FLAG[0]) // 2, top + (h - FLAG[1]) // 2, lw(1)
    pl.dbox(left - edge, top - edge, FLAG[0] + 2 * edge, FLAG[1] + 2 * edge,
            P["black"], P["line"], edge)
    pl.comps[name] = dict(type="picture", x=left, y=top, w=FLAG[0], h=FLAG[1], flag=country)


# ------------------------------------------------------------- panel fonts ----
# Font height -> number of the file font-NN.zi.  Which ones a screen has is up to its folder
# (size_cfg.FONTS): 12 and 14 px on the small ones, 64 px and up on 800x480.
# 00-07 are the fonts of the base project: 16, 24, 32 and 40 px, the strong type of the reference
# pictures; the others are thinner.  See fit() for the choice.
# 00-07 hold ASCII only: a degree sign is a blank in them, so the CPU temperature gets one of the
# others.  On the 4.3" screen the smallest of those is 20 px: it needs a design size of 22 or more.
STRONG = "font-08"              # names before this one are the fonts of the base
FONT_FILES = {
    "Jost": {12: 34, 14: 35, 16: 0, 20: 8, 24: 1, 28: 9, 32: 2, 36: 10, 40: 3, 44: 11, 48: 12,
             52: 13, 56: 14, 60: 15, 64: 24, 68: 25, 72: 26, 76: 27},
    "RM": {12: 36, 14: 37, 16: 4, 20: 16, 24: 5, 28: 17, 32: 6, 36: 18, 40: 7, 44: 19, 48: 20,
           52: 21, 56: 22, 60: 23, 64: 28, 68: 29, 72: 30, 76: 31, 80: 32, 84: 33}}
LADDER = {}                     # typeface -> [(height, font name)], biggest first
_zi = {}


def pfont(name):
    if name not in _zi:
        _zi[name] = panel_font.ZiFont(os.path.join(PANEL_FONTS, name + ".zi"))
    return _zi[name]


def load_fonts():
    for face, files in FONT_FILES.items():
        LADDER[face] = []
        for height in sorted(files, reverse=True):
            name = f"font-{files[height]:02d}"
            if not os.path.exists(os.path.join(PANEL_FONTS, name + ".zi")):
                continue
            if pfont(name).height != height:
                raise SystemExit(f"{name}.zi in {PANEL_FONTS} is {pfont(name).height} px high, "
                                 f"expected {height}")
            LADDER[face].append((height, name))
        if not LADDER[face] or LADDER[face][-1][0] > 16:
            raise SystemExit(f"{PANEL_FONTS} lacks the {face} fonts of 16 px and below")


def many(v):
    return [v] if isinstance(v, str) else list(v)


def must_show(pl, name):
    """The strings a text component has to show in full."""
    texts = [pl.comps[name].get("txt", ""), pl.sample.get(name, ""), *many(pl.worst.get(name, ()))]
    return [t for t in texts if t]


def fits(c, name, txt):
    """Whether the panel shows all of txt in this font.  The font cell may be taller than the box
    as long as no row with ink is cut: capitals and digits leave its bottom empty."""
    f = pfont(name)
    if any(code not in f.entries for code in f.codes(txt)):
        return False                        # drawn as a blank
    if c.get("isbr"):
        return len(f.wrap(txt, c["w"])) * f.height <= c["h"]
    return f.width(txt) <= c["w"] and (
        f.height <= c["h"] or f.ink_bottom(txt + ("gjpqy" if c.get("tails") else "")) < c["h"])


def fit(pl):
    """Give every text component the biggest panel font, up to its design size, that shows all
    it has to show.  A font of the base goes before a thinner one that is up to a third bigger."""
    groups = {}
    for name, c in pl.comps.items():
        if c.get("hidden"):
            c["font"] = "font-00"
        elif c["type"] == "text":
            groups.setdefault(c.get("grp", name), []).append(name)
    for names in groups.values():
        lead = pl.comps[names[0]]
        limit = max(16, int(lead["size"] * FONT_SCALE) + FONT_ROUND)
        fonts = LADDER[lead["face"]]
        need = [(pl.comps[n], n, t) for n in names for t in must_show(pl, n)]
        good = [(height, font) for height, font in fonts
                if height <= limit and all(fits(c, font, t) for c, _, t in need)]
        strong = [(height, font) for height, font in good
                  if font < STRONG and height >= 0.75 * good[0][0]]
        font = (strong or good or fonts[-1:])[0][1]
        for c, n, t in need:
            if not fits(c, font, t):
                f = pfont(font)
                pl.probs.append(f"{pl.name}.{n}: '{t}' needs {f.width(t)}x{f.height}, "
                                f"box {c['w']}x{c['h']}")
        for n in names:
            pl.comps[n]["font"] = font


# --------------------------------------------------------------- host data ----
# What the host sends to each page (see fb_notes.md).  Every field must have a visible component.
SIGNAL = ("t0 caller", "t1 destination", "t2 RSSI", "t3 BER", "t200 country")
HOST = {
    "MMDVM": ("t0 owner call/ID", "t1 status", "t2 date and time", "t3 IP address",
              "t4 owner call", "t5 owner DMR ID", "t20 CPU temperature", "t21 CPU clock",
              "t22 load average", "t23 disk free", "t30 RX frequency", "t31 location",
              "t32 TX frequency"),
    "DStar": ("t0 caller MY1/MY2", "t1 UR call", "t2 via reflector", "t3 RSSI", "t4 BER",
              "t200 country"),
    "DMR": ("t0 TS1 caller", "t1 TS1 destination", "t2 TS2 caller", "t3 TS2 destination",
            "t4 TS1 RSSI", "t5 TS2 RSSI", "t6 TS1 BER", "t7 TS2 BER", "t8 TS2 talker alias",
            "t9 TS1 talker alias", "t10 TS1 talkgroup name", "t11 TS2 talkgroup name",
            "t200 TS1 country", "t202 TS2 country"),
    "YSF": ("t0 caller", "t1 destination DG-ID", "t2 origin", "t3 RSSI", "t4 BER", "t200 country"),
    "P25": SIGNAL, "NXDN": SIGNAL, "M17": SIGNAL,
    "POCSAG": ("t0 RIC", "t1 message"),
    "Info": (), "WPSD": (),
}
HOST = {page: dict(line.split(" ", 1) for line in lines) for page, lines in HOST.items()}
if not SHOW_OWNER_ID:
    del HOST["MMDVM"]["t0"], HOST["MMDVM"]["t5"]


# ------------------------------------------------------------------ checks ----
def area(c):
    """Left, top, right, bottom."""
    return c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"]


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def stain(plate, c, want):
    """First pixel under a component that does not have the colour it should have."""
    part = plate.crop(area(c))
    if part.getcolors(1) == [(part.width * part.height, want)]:
        return None
    px = part.load()
    return next((c["x"] + x, c["y"] + y) for y in range(part.height) for x in range(part.width)
                if px[x, y] != want)


def check_places(pl, plate):
    """Components against the canvas, the plate, the frame of the top box and each other."""
    page, probs = pl.name, []
    boxes = {n: c for n, c in pl.comps.items() if (c["w"], c["h"]) != (DW, DH)}  # not the full page
    x, y, w, h = LANES[pl.frame]
    edges = ((x, y, x + w, y + FX_T), (x, y + h - FX_T, x + w, y + h),
             (x, y, x + FX_T, y + h), (x + w - FX_T, y, x + w, y + h))
    for name, c in boxes.items():
        left, top, right, bottom = area(c)
        if left < 0 or top < 0 or right > DW or bottom > DH or right <= left or bottom <= top:
            probs.append(f"{page}.{name}: off the canvas")
            continue
        want = P["black"] if "flag" in c else c.get("bco")
        at = want and stain(plate, c, rgb(want))
        if at:
            probs.append(f"{page}.{name}: plate {plate.getpixel(at)} is not {want} at {at}")
        probs += [f"{page}.{name}: {k} {c[k]} is not exact RGB565" for k in ("pco", "bco")
                  if k in c and not is565(c[k])]
        if any(overlap(area(c), edge) for edge in edges):
            probs.append(f"{page}.{name}: lies on the frame of the top box")
    names = list(boxes)
    probs += [f"{page}: {a} and {b} overlap" for i, a in enumerate(names) for b in names[i + 1:]
              if overlap(area(boxes[a]), area(boxes[b]))]
    return probs


def check_content(pl, base):
    """Every field of the host is shown, every component of src35 is still there, and nothing on
    the page belongs to a certain operator, but for the design credit that Info must have.
    base: components src35 has on this page."""
    page, comps, probs = pl.name, pl.comps, []
    live = {n for n, c in comps.items()
            if c["type"] == "text" and not c.get("hidden") and not c.get("txt")}
    probs += [f"{page}.{n}: {HOST[page][n]} is not shown" for n in HOST[page] if n not in live]
    probs += [f"{page}.{n}: shown, but the host sends no such field"
              for n in sorted(live - set(HOST[page]))]
    probs += [f"{page}.{n}: component of src35 is not laid out" for n in sorted(base - set(comps))]
    for n in live:
        texts = must_show(pl, n)
        if not texts:
            probs.append(f"{page}.{n}: no sample text")
        probs += [f"{page}.{n}: '{t}' is longer than txt_maxl" for t in
                  texts + many(pl.long.get(n, ())) if len(t) > comps[n].get("txt_maxl", 10)]
    probs += [f"{page}.{n}: '{c['txt']}' is longer than txt_maxl" for n, c in comps.items()
              if len(c.get("txt", "")) > c.get("txt_maxl", 10)]
    credit = f"{size_cfg.RENDER[:3]} design by K9POP"          # RENDER is fb1, fb1-2.4, fb2, ...
    if page == "Info" and credit not in pl.words:
        probs.append(f"Info: '{credit}' is missing")
    for t in [*pl.words, *pl.sample.values(), *(c.get("txt", "") for c in comps.values())]:
        if "K9POP" in t.upper() and (page, t) != ("Info", credit):
            probs.append(f"{page}: hard-coded callsign in '{t}'")
    return probs


def check_loop(pl, plate, steps, atlas):
    """Play the loop twice, as the panel does: after each tick the page may differ from the plate
    in the two lights only, so no tail is left behind."""
    box = area(dict(zip("xywh", LANES[pl.frame])))
    now = plate.copy()
    for tick, crops in enumerate(steps * 2):
        fx_paint(now, crops, atlas)
        if now.crop(box).tobytes() != fx_paint(plate.copy(), crops, atlas).crop(box).tobytes():
            return [f"{pl.name}: the lights leave a trace at tick {tick}"]
    return []


def check_meters(pl, plate, atlas):
    """RSSI bars: no component lies on one, and a dark one looks like the plate again."""
    probs = []
    for field, (x, y, h) in pl.meters.items():
        box = x, y, x + METER_W, y + h
        probs += [f"{pl.name}.{n}: lies on the RSSI bar of {field}" for n, c in pl.comps.items()
                  if overlap(area(c), box)]
        if fx_paint(plate.copy(), meter_crops(x, y, h, 0), atlas).tobytes() != plate.tobytes():
            probs.append(f"{pl.name}: the dark RSSI bar of {field} differs from the plate")
    return probs


# ---------------------------------------------------------------- previews ----
COUNTRY = {"USA": "picture-0246", "CANADA": "picture-0059"}     # flags used in the previews


def preview(pl, plate, atlas):
    """The page as the panel draws it, but for the lights: xpic paints the RSSI bars, every
    component its own box over the plate."""
    im = plate.copy()
    for field, at in pl.meters.items():
        fx_paint(im, meter_crops(*at, meter_lit(pl.sample[field])), atlas)
    for name, c in pl.comps.items():
        if c["type"] == "text":
            panel_font.draw(im, pfont(c["font"]), c, pl.sample.get(name, c.get("txt", "")))
        elif "flag" in c:
            path = os.path.join(SAMPLE_FLAGS, COUNTRY[pl.sample[c["flag"]]] + ".png")
            with Image.open(path) as art:
                im.paste(art.convert("RGB").resize(FLAG, Image.LANCZOS), (c["x"], c["y"]))
    return im


def at_tick(view, steps, atlas, tick):
    """A preview with the lights where they are at this tick of fxtimer: the phase of the
    animation, for pictures only.  The panel counts its ticks in fxs0."""
    return fx_paint(view.copy(), steps[tick % len(steps)], atlas)


def sheet(images, path, cols=2):
    """Contact sheet of (caption, picture) pairs."""
    gap, rows = 6, -(-len(images) // cols)
    sh = Image.new("RGB", (cols * DW + (cols + 1) * gap, rows * (DH + 18) + gap), (40, 40, 40))
    d = ImageDraw.Draw(sh)
    for i, (name, im) in enumerate(images):
        x, y = gap + i % cols * (DW + gap), gap + i // cols * (DH + 18)
        d.text((x, y), name, fill=(255, 255, 255))
        sh.paste(im, (x, y + 14))
    sh.save(path)


def motion(view, steps, atlas, path):
    """GIF of one lap at the real speed.  One palette for all frames: with one each, the parts
    at rest would flicker."""
    frames = [at_tick(view, steps, atlas, tick) for tick in range(len(steps))]
    colours = Image.new("RGB", (DW, 2 * DH))
    colours.paste(frames[0], (0, 0))
    colours.paste(frames[len(frames) // 2], (0, DH))
    colours.paste(atlas, (0, 0))
    colours = colours.quantize(255)
    frames = [im.quantize(palette=colours, dither=0) for im in frames]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=FX_MS, loop=0)


def field_rows(pl):
    """Rows of fields.md: where each live field is, in which font, and how much it can show."""
    rows = []
    for name, shows in HOST[pl.name].items():
        c = pl.comps.get(name)
        if not c or c.get("hidden"):
            continue
        f, face = pfont(c["font"]), "Roboto Mono" if c["face"] == "RM" else "Jost"
        longest = max(must_show(pl, name) or [""], key=f.width)
        lines = len(f.wrap(longest, c["w"])) if c.get("isbr") else 0
        note = f"{len(longest)} characters in {lines} lines" if lines else \
            f"`{longest}` = {f.width(longest)} px"
        for t in many(pl.long.get(name, ())):
            shown = next(n for n in range(len(t), -1, -1) if f.width(t[:n]) <= c["w"])
            note += f"; `{t}`: " + ("fits" if shown == len(t) else f"cut after {shown} of {len(t)}")
        rows.append(f"| {pl.name} | {name} | {shows} | {c['x']},{c['y']} {c['w']}x{c['h']} | "
                    f"{face} {f.height} | {note} |")
    return rows


# -------------------------------------------------------------------- main ----
def run(builders, layout_name):
    """Build a theme for this folder's screen: plates, component pictures, previews, fields.md
    and the layout for apply_fb2.py.  Returns the problems; everything is written in any case, so
    that they can be looked at."""
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PREVIEWS, exist_ok=True)
    load_fonts()
    problems = [f"palette: {n} {c} is not exact RGB565" for n, c in P.items() if not is565(c)]
    with open(os.path.join(REPO, "fb1", "tools", "inventory_all.json"), encoding="utf-8") as fh:
        base = {page: {c["name"] for c in comps} for page, comps in json.load(fh).items()}
    atlas = fx_atlas()
    atlas.save(os.path.join(OUT, "pic-anim.png"))
    Image.new("RGB", FLAG, rgb(P["black"])).save(os.path.join(OUT, "pic-flag-blank.png"))
    laps = {name: fx_steps(lane(*at)) for name, at in LANES.items()}

    pages, stills, rows, cuts = {}, [], [], []
    for page in PAGES:
        pl = builders[page]()
        steps = laps[pl.frame]
        fit(pl)
        pl.bake()
        for name, c in pl.comps.items():
            if name not in base[page]:
                c["new"] = True             # src35 lacks it, the patcher adds it
        plate = pl.image()
        problems += pl.probs + check_places(pl, plate) + check_content(pl, base[page])
        problems += check_loop(pl, plate, steps, atlas) + check_meters(pl, plate, atlas)
        for folder in (OUT, PREVIEWS):
            plate.save(os.path.join(folder, f"plate-{page}.png"))
        replace = {}
        for name, c in pl.comps.items():
            if "replaces" in c:             # the component's new picture is the plate under it
                png = f"pic-{page}-{name}.png"
                plate.crop(area(c)).save(os.path.join(OUT, png))
                replace[c["replaces"]] = "out/" + png
        view = preview(pl, plate, atlas)
        stills.append((page, at_tick(view, steps, atlas, len(steps) // 11)))
        stills[-1][1].save(os.path.join(PREVIEWS, f"preview-{page}.png"))
        ticks = [i * len(steps) // 6 for i in range(6)]
        sheet([(f"{page}   tick {t} of {len(steps)}   {t * FX_MS / 1000:.1f} s",
                at_tick(view, steps, atlas, t)) for t in ticks],
              os.path.join(PREVIEWS, f"preview-anim-{page}.png"), cols=3)
        if page == "MMDVM":
            motion(view, steps, atlas, os.path.join(PREVIEWS, "preview-anim.gif"))
        rows += field_rows(pl)
        cuts += [f"- {page}: {txt}" for txt in pl.cut]
        pages[page] = {
            "bg": all((c["w"], c["h"]) != (DW, DH) for c in pl.comps.values()),
            "plate": f"out/plate-{page}.png", "replace": replace, "lap": pl.frame,
            "meters": {field: {lit: meter_crops(*at, lit) for lit in sorted({0, *METER.values()})}
                       for field, at in pl.meters.items()},
            "components": {n: {k: v for k, v in c.items() if k not in META}
                           for n, c in pl.comps.items()}}
    sheet(stills, os.path.join(PREVIEWS, "preview-all.png"))

    with open(os.path.join(TOOLS, "fields.md"), "w", encoding="utf-8") as fh:
        fh.write(f"# {size_cfg.RENDER}: live fields on the {DW}x{DH} screen\n\n"
                 "Written by the generator, measured with the panel's own fonts.  Boxes are\n"
                 "x,y wxh in pixels; the last column is the longest text that was tested.\n\n"
                 "| Page | Field | Shows | Box | Font | Longest text tested |\n"
                 "|---|---|---|---|---|---|\n" + "\n".join(rows)
                 + "\n\n## Lettering left out because it would be too small to read\n\n"
                 + ("\n".join(cuts) or "None.") + "\n")
    doc = {
        "name": size_cfg.RENDER, "model": size_cfg.MODEL, "rotation": size_cfg.ROTATION,
        "size": [DW, DH], "flag": list(FLAG), "palette": P,
        "notes": [
            "Generated; read by apply_fb2.py.  Paths are relative to this folder.",
            "bg=true: insert the plate as a full-page picture, first (bottom) component.  MMDVM",
            "and WPSD have p0 for that.  replace: overwrite these pictures in place.  New ones go",
            "to the end of the list, the flag code uses raw picture indexes.",
            "new=true components do not exist in src35.  hidden ones have pco == bco.",
            "laps: per tick of fxtimer the crops xpic paints, x,y,w,h,source x,source y in `atlas`.",
            "meters: per RSSI field and number of lit segments the crops of its bar.  meter: first",
            "digits of the RSSI text -> lit segments."],
        "blank_flag": "out/pic-flag-blank.png",
        "anim": {"atlas": "out/pic-anim.png", "ms": FX_MS, "laps": laps, "meter": METER},
        "pages": pages,
    }
    with open(os.path.join(TOOLS, layout_name), "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1, ensure_ascii=False)
    print(f"{size_cfg.RENDER}: wrote {layout_name}, fields.md, out/ and ../previews/")
    for line in cuts:
        print("note: left out", line[2:])
    for p in problems:
        print("WARN", p)
    print("checks:", "OK" if not problems else f"{len(problems)} warning(s)")
    return problems
