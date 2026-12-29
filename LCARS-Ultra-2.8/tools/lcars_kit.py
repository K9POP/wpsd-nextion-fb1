"""LCARS drawing kit: palette, geometry, lettering and shapes of the LCARS Ultra plates.

The rules behind the numbers are in notes_lcars-ultra.md ("Design rules").  In short: flat colour
on black, black gaps instead of lines, an elbow is one shape with a big outer and a smaller
inner radius, lettering is tall and narrow, black, and sits low and right in its block.
"""
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFont

from size_cfg import DH, DW, FLAG, MIN_CAP, TIER_STEPS

FONTS = os.path.expanduser("~/builds/themes/fonts")
TITLE_TTF = "/usr/share/fonts/truetype/roboto/unhinted/RobotoCondensed-Bold.ttf"
HAVE_TITLE = os.path.exists(TITLE_TTF)        # otherwise Jost Bold, squeezed

# Two coordinate systems.  The layout is written in DESIGN units, the 480x320 of the 3.5"
# build; everything that reaches the panel is in DEVICE pixels.  X(), Y() and rect() are the
# only way from one to the other, so plates and components round the same edges the same way.
W, H, S = 480, 320, 4          # design canvas, supersample factor
SX, SY = DW / W, DH / H        # DW, DH: the device canvas, from size_cfg.py
K = min(SX, SY)                # for what must keep its shape: radii, lettering, art


def X(v):
    return int(v * SX + 0.5)


def Y(v):
    return int(v * SY + 0.5)


def rect(x, y, w, h):
    """Device (x, y, w, h) of a design rectangle.  Edges are mapped, not sizes, so things that
    touch in the design still touch."""
    return X(x), Y(y), X(x + w) - X(x), Y(y + h) - Y(y)


# ----------------------------------------------------------------- palette --
def rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def q565(c):
    """Truncate to what the panel shows (RGB565), so flat areas stay flat."""
    r, g, b = rgb(c)
    return "#%02X%02X%02X" % (r & 0xF8, g & 0xFC, b & 0xF8)


def is565(c):
    r, g, b = rgb(c)
    return r % 8 == 0 and g % 4 == 0 and b % 8 == 0


def mix(a, b, t):
    """Colour between palette colours a (t = 0) and b (t = 1)."""
    return q565("#%02X%02X%02X" % tuple(round(u + (v - u) * t) for u, v in zip(rgb(a), rgb(b))))


# Names and values of the classic theme of thelcars.com (wiki: thelcars-design-system, section
# 3), plus frost, galaxy-gray and harvestgold from its other themes and gold and canary from the Okuda
# palette, which the classic table lacks.  One job per colour:
LCARS = {
    "black": "#000000",
    # frame
    "bluey": "#8899FF", "african-violet": "#BAA4E5", "almond-creme": "#FCC19F",
    "gold": "#FFCC66",          # also titles and callsigns
    "lilac": "#8A72A7",         # the COMM frame while the channel is idle
    "frost": "#99CCFF",         # the open channel: COMM while a station transmits, NETWORK
    "orange": "#EB943A",        # live data; text only, never a block
    "red": "#CF4F4F",           # POWER, and the tail of the lights on air
    "butterscotch": "#EA9C72",  # RESTART
    "canary": "#FFFF99",        # lit: a button held down, the head of a running light
    "harvestgold": "#FFAA44",   # the lead of the top bar, on every page
    "brown": "#895129",         # resting rows of the data cascade
    "galaxy-gray": "#52526A",   # any other lamp that is off: dark grey, not a faded colour
}
P = {k: q565(v) for k, v in LCARS.items()}
BLACK = P["black"]
RESTING = {P["brown"], P["galaxy-gray"]}

# ---------------------------------------------------------------- geometry --
# Measured on the FWD NAVIGATIONAL SCAN reference and scaled to the 46 px rail: outer elbow
# radius 0.62 x rail width, inner 0.27, strips 8 px.
RAIL_X, RW = 2, 46             # rail x 2..48
RAIL_R = RAIL_X + RW
CX, CR = 62, 478               # working field, clear of the inner elbow radius
R_EL, FR = 28, 12              # elbow outer radius, inner fillet radius
GAP = 4
STRIP = 8                      # height of the thin strips
# Frame taken over from lcars3: full-width top bar, and rail tabs with their value beside them.
TOP, TOP_H, LEAD = 4, 26, 206  # top bar y 4..30, its elbow's lead ends at x 206
TOP_END = TOP + TOP_H
TAB_R, VX = 112, 118           # a tab steps out of the rail to x 112; values start at 118


def s(v):
    return int(round(v * S))


# --------------------------------------------------------------- lettering --
_faces = {}


def face(kind, size):
    """kind: "title" = condensed bold, "prose" = Jost regular."""
    if (kind, size) not in _faces:
        if kind == "title" and HAVE_TITLE:
            f = ImageFont.truetype(TITLE_TTF, size)
        else:
            f = ImageFont.truetype(os.path.join(FONTS, "Jost.ttf"), size)
            if kind == "title":
                try:
                    f.set_variation_by_name("Bold")
                except Exception:
                    pass
        _faces[kind, size] = f
    return _faces[kind, size]


def cap_face(kind, cap):
    """The face at the size that gives capitals of `cap` canvas px."""
    box = face(kind, 1000).getbbox("H")
    return face(kind, max(1, round(cap * S * 1000 / (box[3] - box[1]))))


def letters(txt, cap, max_w=None):
    """LCARS lettering as a supersampled mask: (mask, row of the baseline).  Roboto Condensed
    is still wider than the show's Swiss 911 Ultra Compressed, so it is squeezed; its stems
    are thickened first, or they would come out thinner than the horizontal strokes."""
    squeeze = (0.68 if cap >= 13 else 0.78) * (1 if HAVE_TITLE else 0.75)
    cap = max(cap * K, MIN_CAP)     # cap and max_w come in design units
    if max_w:
        max_w *= SX
    f = cap_face("title", cap)
    grow = max(1, round(0.045 * cap * S))
    pad = grow + 4
    ascent, descent = f.getmetrics()
    advances = [f.getlength(ch) + grow for ch in txt]
    m = Image.new("L", (int(sum(advances)) + 2 * pad, ascent + descent + 2 * pad), 0)
    d = ImageDraw.Draw(m)
    x = pad
    for ch, advance in zip(txt, advances):
        d.text((x, pad), ch, font=f, fill=255)
        x += advance
    thin = m
    for i in range(1, grow + 1):
        m = ImageChops.lighter(m, ImageChops.offset(thin, i, 0))
    box = m.getbbox()
    if not box:
        return None, 0
    m = m.crop((box[0], 0, box[2], m.height))
    w = round(m.width * squeeze)
    if max_w:
        w = min(w, s(max_w))
    return m.resize((max(1, w), m.height), Image.LANCZOS), pad + ascent


# ----------------------------------------------------------------- plate ----
class Plate:
    NO_TEXT = False             # blank-text test switch
    PRESSED = False             # draw the button blocks as they look when held down
    LIT = False                 # draw every animation cell in its lit look
    TIER = 0                    # text size tier being drawn

    def __init__(self, page):
        self.page = page
        self.im = Image.new("RGB", (DW * S, DH * S), rgb(BLACK))
        self.chrome = Image.new("L", self.im.size, 0)
        self.probs = []
        self.texts = []         # every string baked into the plate
        self.probes = []        # elbow fillet probes
        self.blocks = []        # every block (x, y, w, h, colour)
        self.tracks = {}        # animation: track -> list of cells (x, y, w, h)

    def _paint(self, m, org, col):
        self.im.paste(Image.new("RGB", m.size, rgb(col)), org, m)
        self.chrome.paste(255, (org[0], org[1], org[0] + m.width, org[1] + m.height), m)

    def chrome_ratio(self):
        return 1 - self.chrome.histogram()[0] / (DW * DH * S * S)

    def twins(self):
        """Problems: frame blocks of one colour with only a separator gap between them.  They
        would read as one block with a line through it."""
        probs = []
        for i, (ax, ay, aw, ah, col) in enumerate(self.blocks):
            if col in RESTING:
                continue
            for bx, by, bw, bh, other in self.blocks[:i]:
                dx = max(ax, bx) - min(ax + aw, bx + bw)        # negative: they overlap in x
                dy = max(ay, by) - min(ay + ah, by + bh)
                if other == col and 0 < max(dx, dy) <= GAP and min(dx, dy) < 0:
                    probs.append(f"{self.page}: neighbours {(ax, ay, aw, ah)} and "
                                 f"{(bx, by, bw, bh)} share the colour {col}")
        return probs

    def cell(self, track, x, y, w, h):
        """Register the next step of an animation track.  The caller draws the cell; the
        answer says in which look: True = lit (only while the lit plate is drawn)."""
        self.tracks.setdefault(track, []).append(rect(x, y, w, h))     # device pixels
        return Plate.LIT

    def block(self, x, y, w, h, col, tl=0, tr=0, bl=0, br=0):
        """Flat block; only the listed (outer) corners are rounded.  A radius larger than the
        block's height is allowed: it is clipped to the same circle the adjoining elbow arm
        uses, so the union stays one shape."""
        if x < 0 or y < 0 or x + w > W or y + h > H:
            self.probs.append(f"{self.page}: block {x},{y},{w},{h} off-canvas")
        self.blocks.append((x, y, w, h, col))
        dx, dy, dw, dh = rect(x, y, w, h)
        mw, mh = dw * S, dh * S
        m = Image.new("L", (mw, mh), 255)
        md = ImageDraw.Draw(m)
        for r, corner in ((tl, "tl"), (tr, "tr"), (bl, "bl"), (br, "br")):
            if not r:
                continue
            rr = s(r * K)
            d = 2 * rr
            x0 = 0 if corner[1] == "l" else mw - d
            y0 = 0 if corner[0] == "t" else mh - d
            sx = 0 if corner[1] == "l" else mw - rr
            sy = 0 if corner[0] == "t" else mh - rr
            angle = {"tl": 180, "tr": 270, "br": 0, "bl": 90}[corner]
            md.rectangle((sx, sy, sx + rr - 1, sy + rr - 1), fill=0)
            md.pieslice((x0, y0, x0 + d - 1, y0 + d - 1), angle, angle + 90, fill=255)
        self._paint(m, (dx * S, dy * S), col)

    def fillet(self, cx, cy, fr, col, kind):
        """ADD material outside the arc in the inner corner (cx, cy) of an elbow; the circle's
        interior stays empty.  kind names the elbow's own corner: tl = vertical bar on the
        left, horizontal bar on top; bl, tr, br likewise."""
        rr = s(fr * K)
        m = Image.new("L", (rr, rr), 255)
        x0 = 0 if kind[1] == "l" else -rr
        y0 = 0 if kind[0] == "t" else -rr
        ImageDraw.Draw(m).ellipse((x0, y0, x0 + 2 * rr - 1, y0 + 2 * rr - 1), fill=0)
        self._paint(m, (X(cx) * S + x0, Y(cy) * S + y0), col)

    def stamp(self, im, x, y):
        """Paste finished device-size art at design (x, y); its pixels come out of image()
        unchanged."""
        self.im.paste(im.resize((im.width * S, im.height * S), Image.NEAREST),
                      (X(x) * S, Y(y) * S))

    # ---- text: all of it is baked art; live values are components of the panel
    def _put(self, m, ox, oy, txt, col, within):
        self.im.paste(Image.new("RGB", m.size, rgb(col)), (ox, oy), m)
        box = m.getbbox()
        ink = ((ox + box[0]) / S, (oy + box[1]) / S, (ox + box[2]) / S, (oy + box[3]) / S)
        x, y, w, h = within or (0, 0, W, H)
        dx, dy, dw, dh = rect(x, y, w, h)       # ink is in device pixels
        if ink[0] < dx - 1 or ink[1] < dy - 1 or ink[2] > dx + dw + 1 or ink[3] > dy + dh + 1:
            self.probs.append(f"{self.page}: text '{txt}' leaves {(x, y, w, h)}: "
                              f"{tuple(round(v, 1) for v in ink)}")
        return ink

    def caps(self, x, base, txt, cap, col, ax="l", max_w=None, within=None):
        """LCARS lettering with capitals of `cap` px standing on row `base`; `ax` l / m / r is
        what `x` means.  Returns the ink box, or None in the blank-text test."""
        if Plate.NO_TEXT:
            return None
        self.texts.append(txt)
        m, row = letters(txt, cap, max_w)
        if m is None:
            return None
        left = X(x) * S - {"l": 0, "m": m.width // 2, "r": m.width}[ax]
        return self._put(m, left, Y(base) * S - row, txt, col, within)

    def label(self, rect, txt, cap=9.5, at="low", right=5, off=5):
        """Block label: black, right-aligned, low in the block (or at="top" / "mid")."""
        x, y, w, h = rect
        base = {"low": y + h - off, "top": y + off + cap, "mid": y + (h + cap) / 2}[at]
        self.caps(x + w - right, base, txt, cap, BLACK, ax="r", max_w=w - right - 3, within=rect)

    def prose(self, x, base, txt, cap, col, within=None):
        """A sentence, in Jost: condensed capitals are for labels."""
        if Plate.NO_TEXT:
            return None
        self.texts.append(txt)
        f = cap_face("prose", max(cap * K, MIN_CAP))
        ascent, descent = f.getmetrics()
        m = Image.new("L", (int(f.getlength(txt)) + 8, ascent + descent + 8), 0)
        ImageDraw.Draw(m).text((4, 4), txt, font=f, fill=255)
        if within:                  # condense a line that the small screens have no room for
            room = (X(within[0] + within[2]) - X(x)) * S
            if m.width - 8 > room:
                m = m.resize((room + 8, m.height), Image.LANCZOS)
        return self._put(m, X(x) * S - 4, Y(base) * S - ascent - 4, txt, col, within)

    def image(self):
        return self.im.resize((DW, DH), Image.BOX)  # BOX keeps flat areas exactly flat

    def save(self, path):
        im = self.image()
        im.save(path)
        return im


# ------------------------------------------------------------------ shapes --
def elbow_tl(pl, top, arm_bottom, bar_h, lead_end, col, fr=FR):
    """Top-left elbow (opens a panel): rail arm + bar to lead_end, one shape."""
    pl.block(RAIL_X, top, RW, arm_bottom - top, P[col], tl=R_EL)
    pl.block(RAIL_X, top, lead_end - RAIL_X, bar_h, P[col], tl=R_EL)
    pl.fillet(RAIL_R, top + bar_h, fr, P[col], "tl")
    pl.probes.append(("tl", RAIL_R, top + bar_h, fr, P[col]))


def elbow_bl(pl, arm_top, bar_top, bar_bottom, lead_end, col, fr=FR):
    """Bottom-left elbow (closes a panel)."""
    pl.block(RAIL_X, arm_top, RW, bar_bottom - arm_top, P[col], bl=R_EL)
    pl.block(RAIL_X, bar_top, lead_end - RAIL_X, bar_bottom - bar_top, P[col], bl=R_EL)
    pl.fillet(RAIL_R, bar_top, fr, P[col], "bl")
    pl.probes.append(("bl", RAIL_R, bar_top, fr, P[col]))


def rail(pl, y0, y1, col, txt=None, **how):
    """Square-cut rail block."""
    pl.block(RAIL_X, y0, RW, y1 - y0, P[col])
    if txt:
        pl.label((RAIL_X, y0, RW, y1 - y0), txt, **how)


def end_cap(pl, x, y, w, h, col):
    """The free right end of a bar: always a round terminal."""
    r = round_r(x, y, w, h)
    pl.block(x, y, w, h, P[col], tr=r, br=r)


def round_r(x, y, w, h):
    """Design radius that makes a half circle of a block's end on the device."""
    return rect(x, y, w, h)[3] / 2 / K if K < SY else h / 2


def segs(pl, x0, x1, y, h, parts):
    """Squared strip segments with black gaps.  parts: (width or None = the rest, colour
    [, height]); a lower segment hangs from the top edge of the strip."""
    rest = (x1 - x0) - sum(p[0] for p in parts if p[0]) - GAP * (len(parts) - 1)
    x = x0
    for p in parts:
        w = p[0] or rest
        pl.block(x, y, w, p[2] if len(p) > 2 else h, P[p[1]])
        x += w + GAP


def blinker(pl, x, y, w, h, col, track="blink"):
    """Indicator block of a strip: goes out and comes back."""
    pl.block(x, y, w, h, P["galaxy-gray" if pl.cell(track, x, y, w, h) else col])


SLIT_AT, SLIT = 12, 2          # the slit that splits the left cap off a button


def pill(pl, rect, col, word, cap, button=True):
    """Pill with its word low and right, as on the show; canary while held down.  The slit in
    its left end is the mark of a button: no part of the frame has it."""
    x, y, w, h = at = rect
    r = round_r(*at)
    pl.block(x, y, w, h, P["canary" if button and Plate.PRESSED else col], tl=r, tr=r, bl=r, br=r)
    pl.block(x + SLIT_AT, y, SLIT, h, BLACK)
    pl.label((x + SLIT_AT, y, w - SLIT_AT, h), word, cap, right=13, off=round((h - cap) / 2 - 0.5))


def tab(pl, y, h, col, txt, **how):
    """Rail block that steps out into the field; it is the caption of the value beside it."""
    pl.block(RAIL_X, y, TAB_R - RAIL_X, h, P[col])
    pl.label((RAIL_X, y, TAB_R - RAIL_X, h), txt, **how)


def window(pl, x, y, h, cap_w, win_w, col, txt, cap=12, foot=5, opens="top"):
    """Reading cut into a bar: a caption block whose colour runs on as a thin foot along the
    far side of a black window, joined by a small fillet.  Returns (box of the value, x of the
    next block).  opens = the side where the field is."""
    pl.block(x, y, cap_w, h, P[col])
    pl.label((x, y, cap_w, h), txt, cap=cap, at="mid", right=6)
    left = x + cap_w
    if opens == "top":
        pl.block(left, y + h - foot, win_w, foot, P[col])
        pl.fillet(left, y + h - foot, 4, P[col], "bl")
        top = y
    else:
        pl.block(left, y, win_w, foot, P[col])
        pl.fillet(left, y + foot, 4, P[col], "tl")
        top = y + foot
    return (left + 4, top, win_w - 4, h - foot), left + win_w + GAP


# Digits per column of the cascade in the reference
CASCADE = (4, 2, 7, 1, 3, 4, 4, 4, 2, 4, 4, 2, 4, 3, 2)


def cascade(pl, x, y, w, rows, seed, pitch=7, h=4):
    """Data cascade: right-aligned columns of numbers, one row lit at a time.  Every digit is
    a token, a 3 px block: a number on the screen must be a real one."""
    rnd = random.Random(seed)
    tp = 5 if SX < 1 else 4         # token pitch: a gap of at least 1 device px
    for row in range(rows):
        top = y + row * pitch
        col = P["gold" if pl.cell("cascade", x, top, w, h) else "brown"]
        right = x
        for digits in CASCADE:
            right += digits * tp - 1
            if right > x + w:
                break
            shown = rnd.choice((digits, digits, max(1, digits - 1), max(1, digits // 2), 0))
            for n in range(shown):
                pl.block(right - tp * n - 3, top, 3, h, col)
            right += 7
