#!/usr/bin/env python3
"""MATRIX theme generator for the 3.2" panel (NX4024K032, 400x240):
base-src32/ -> source/ (nxwright project) + previews/*.png

    python3 gen_matrix.py

Deterministic and re-runnable: source/ is rebuilt from base-src32/ on every run.
Needs Python 3.8+ and Pillow. See NOTES-32.md for the design decisions and risks.
"""
import json
import random
import re
import shutil
import struct
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ============================================================================
# PALETTE - the only place colours are defined (rain ramp included)
# ============================================================================
PALETTE = {
    "bg":     (0, 0, 0),         # #000000
    "bright": (0, 255, 65),      # #00FF41  values, button borders
    "mid":    (0, 143, 17),      # #008F11  box borders, splash
    "dim":    (0, 59, 0),        # #003B00  hairlines
    "label":  (0, 200, 50),      # #00C832  captions, titles (mock: #00A828, too dark on glass)
    "focal":  (90, 255, 130),    # #5AFF82  callsigns
    "soft":   (0, 220, 55),      # #00DC37  secondary values (BER)
    "ramp": [                    # rain: cursor head -> tail
        (209, 255, 214), (0, 255, 65), (0, 220, 55), (0, 170, 40), (0, 128, 28),
        (0, 143, 17), (0, 100, 20), (0, 70, 14), (0, 59, 0),
    ],
}


def tinted(bright):
    """A palette with green's brightness ladder, built from its one main colour."""
    def dark(f):
        return tuple(round(v * f) for v in bright)

    def pale(f):
        return tuple(round(v + (255 - v) * f) for v in bright)

    return {"bg": (0, 0, 0), "bright": bright, "mid": dark(.56), "dim": dark(.23),
            "label": dark(.78), "focal": pale(.40), "soft": dark(.86),
            "ramp": [pale(.82), bright, dark(.86), dark(.67), dark(.50),
                     dark(.56), dark(.40), dark(.28), dark(.23)]}


# Cycle order of the colour button. A position is the theme number the panel stores.
# Each palette costs 3 rain pictures, 2.3 MB of the panel's 16 MB flash.
THEMES = {
    "green":  PALETTE,
    "amber":  tinted((255, 160, 0)),
    "white":  tinted((225, 225, 225)),
    "red":    tinted((255, 60, 50)),
}
P = THEMES["green"]     # power-up default

# On the panel the current colours are int variables (declared in program.nx), so all
# drawing code follows the theme. `thm` is the theme number.
COLOR_VARS = {"bright": "thBright", "mid": "thMid", "dim": "thDim",
              "label": "thLabel", "focal": "thFocal", "soft": "thSoft",
              "bg": "thBg"}      # caption of a pressed button
EEPROM_ADDR = 1000          # 4 bytes hold EEPROM_MARK + theme number
EEPROM_MARK = 1297000000    # tells our value from an empty or foreign one

# ============================================================================
# CALLSIGNS IN THE RAIN
# ============================================================================
CALLSIGNS = ["K9POP", "K9POP", "W1AW", "K5ABC", "N0CALL"]  # K9POP must ALWAYS be in the pool
OWNER_CALL = "K9POP"  # the hotspot's own call (from config); always in the pool too
CALL_SHARE = 0.5      # share of the rain's trails that carry a callsign

# Live calls: heard by the panel at runtime and drawn into free rain columns
LOCAL_SLOTS = 8       # stations heard by the hotspot's own radio: kept for good (EEPROM)
RECENT_SLOTS = 12     # all other callers: dropped RECENT_MIN minutes after their last call
RECENT_MIN = 24 * 60
LIVE_LANES = 2        # calls falling at the same time, at most (3.5": 3; this CPU is slower)
CALL_MAX = 8          # characters kept of a call
LIVE_W = 10           # width of a live call's column: fits the largest of LIVE_FONTS, and is
#                       exactly one medium rain column
LIVE_IDLE = 9999      # position of a lane without a call
LIVE_COLORS = ["focal", "bright", "soft", "label", "mid", "mid", "dim", "dim"]  # head -> tail
LOCAL_ADDR, LOCAL_BYTES = 860, 16   # EEPROM: LOCAL_SLOTS x 16 bytes, 860-987
LOCAL_MARK_ADDR = 992               # 4 bytes: LOCAL_MARK once calls have been stored
LOCAL_MARK = 1297100000
POOL = ["rc%d" % i for i in range(LOCAL_SLOTS)] + ["dc%d" % i for i in range(RECENT_SLOTS)]

# ============================================================================
# TEXT SIZE (SIZE button). `siz` on the panel: 0 small, 1 medium, 2 large
# ============================================================================
# The layout is written in medium sizes. Small and large are one rung down and up; the
# text areas and boxes stay the same and are made for large.
SIZES = ["small", "medium", "large"]
MEDIUM = 1
# The 2 px steps between 20 and 36 (22, 26, 30, 34) are left out: hardly visible as a step.
LADDER = [12, 14, 16, 18, 20, 24, 28, 32, 36, 40, 44]
TEXT_SIZES = [14, 16, 18, 20, 24, 28, 36]   # medium sizes in use; int variables fn14, fn16...
# This panel's pixels are about 1/7 larger than those of the 2.4" and 3.5": 12 px rain here is
# about as tall as the 3.5" theme's 14 px, and 18 px as its 20 px.
RAIN_CELLS = [(10, 8, 12), (12, 10, 15), (18, 14, 21)]  # rain per size: font px, column, row
LIVE_FONTS = [12, 14, 18]                   # font of the live calls per size
LIVE_ROOM = max(row for _, _, row in RAIN_CELLS)
SIZE_ADDR = 1004                            # EEPROM, 4 bytes: SIZE_MARK + size number
SIZE_MARK = 1297200000


def rung(size, tier):
    """The font size that medium size `size` becomes in `tier`."""
    return LADDER[LADDER.index(size) + tier - MEDIUM]


# ============================================================================
# SCROLL
# ============================================================================
RAIN_TIM = 100    # ms of pause AFTER each tick: the time kept free for serial data.
#                   If text flickers or host values lag, set 150 to 200
RAIN_STEP = 10    # px per tick. Speed = step / (pause + drawing time); mock: 67 px/s
RAIN_SEED = 7     # seed of the approved idle page
RAIN_LEVEL = 1.0  # brightness of the whole rain. If text is hard to read on it, try 0.6
SCREEN_W, SCREEN_H = 400, 240
FIELD_H = 720     # one seamless cycle, 3 screens. 12 pictures of 400x960 are 9.2 MB

# ============================================================================
# PANEL LIMITS
# ============================================================================
RAM_SIZE = 3584            # bytes, all pages share it with the global variables
RAM_MOST = 2500            # the generator stops if a page needs more
TFT_MOST = 15500000        # bytes; the flash holds 16 MB

# ============================================================================
# PATHS / IDS
# ============================================================================
HERE = Path(__file__).resolve().parent
BASE = HERE / "base-src32"
OUT = HERE / "source"
PREVIEWS = HERE / "previews"
TTF_TEXT = "/home/zacquel/builds/themes/fonts/ShareTechMono.ttf"
TTF_KANA = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

PAGE_ORDER = ["MMDVM", "DStar", "DMR", "YSF", "P25", "NXDN", "POCSAG", "M17", "Info", "WPSD"]
BLANK_FLAG = "picture-0019"
BLANK_ID, LAST_FLAG_ID = 19, 286     # ids are positions in app.toml (update_app_toml checks them)
# The flag code contains a literal `p1.pic=287`, an id the base project does not
# have. Id 287 is therefore a blank flag-sized picture, and the rain comes after it.
PIC_287 = "picture-0287"
RAIN_ID = 288                        # rain pictures: all themes in small, then medium, large
PIC_RAINS = ["picture-%04d" % (RAIN_ID + i) for i in range(len(SIZES) * len(THEMES))]
PIC_RAIN = PIC_RAINS[MEDIUM * len(THEMES)]
FLAG_SIZE = (72, 50)

# Baseline components intentionally not carried over: a decorative logo, no host data.
DROPPED = {"M17": {"p2"}}


def hexcol(key):
    return "#%02X%02X%02X" % P[key]


def rgb565(color):
    r, g, b = color
    return (r >> 3) << 11 | (g >> 2) << 5 | b >> 3


# ============================================================================
# PANEL FONTS: the real .zi bitmaps (format: nxwright project/zi_font.py)
# ============================================================================
PAD = 1   # clear px kept around the glyph cell on every side of a text area


class ZiFont:
    """A version 6, one-byte .zi font. Every glyph cell is `height` px tall,
    ascent and descent included."""
    ENTRY = struct.Struct("<HBBBHBH")   # code, advance, overhangs, place (low, high), length
    ROTATIONS = {0x0A: 0, 0x0B: 90, 0x0C: 180, 0x0D: 270}

    def __init__(self, path):
        self.data = data = path.read_bytes()
        if (len(data) < 44 or data[0] != 4 or data[16] != 6 or data[4] != 3 or data[33] != 0
                or data[3] not in self.ROTATIONS):
            raise SystemExit("%s: not a version 6 iso-8859-1 .zi font" % path)
        self.height = data[7]
        self.rotation = self.ROTATIONS[data[3]]
        self.table = 44 + data[17]
        count, = struct.unpack_from("<I", data, 36)
        self.entries = {}
        for i in range(count):
            entry = self.ENTRY.unpack_from(data, self.table + i * self.ENTRY.size)
            self.entries[entry[0]] = entry[1:]
        self.advance = max(self.entries[code][0] for code in range(0x20, 0x7F))
        self.glyphs = {}

    def glyph(self, code):
        """(advance, left overhang, [(x, y, coverage 1..7)]), x counted from the pen.
        The panel draws a character the font lacks as a space."""
        if code not in self.entries:
            code = 0x20
        if code not in self.glyphs:
            advance, left, right, low, high, length = self.entries[code]
            start = self.table + (low | high << 16)
            pixels = self._pixels(self.data[start:start + length])
            w, h = advance + left + right, self.height
            if len(pixels) != w * h:
                raise SystemExit(".zi glyph %d decodes to %d px, not %dx%d"
                                 % (code, len(pixels), w, h))
            ink = []
            for i, level in enumerate(pixels):
                if not level:
                    continue
                if self.rotation == 0:
                    y, x = divmod(i, w)
                elif self.rotation == 90:       # columns from the left, each bottom up
                    x, y = i // h, h - 1 - i % h
                elif self.rotation == 180:
                    y, x = divmod(w * h - 1 - i, w)
                else:                           # columns from the right, each top down
                    x, y = w - 1 - i // h, i % h
                ink.append((x - left, y, level))
            self.glyphs[code] = (advance, left, ink)
        return self.glyphs[code]

    @staticmethod
    def _pixels(stream):
        eight_levels, out = stream[0] == 3, []
        for byte in stream[1:]:
            kind, v = byte >> 6, byte & 0x3F
            if kind == 0:
                out += [7 if v & 0x20 else 0] * (v & 0x1F)
            elif kind == 1:
                out += [0] * (v & 0x1F) + [7] * (2 if v & 0x20 else 1)
            elif eight_levels:
                out += [0] * (v >> 3) + [v & 7] if kind == 2 else [v >> 3, v & 7]
            elif kind == 2:
                out += [0] * (v & 0x1F) + [7] * (4 if v & 0x20 else 3)
            else:
                out += [0] * (v >> 3) + [7] * (v & 7)
        return out

    def ink_rows(self, chars):
        """First and last cell row with ink over `chars`."""
        rows = [y for ch in chars for _, y, _ in self.glyph(ord(ch))[2]]
        return min(rows), max(rows)


_ZI = {}


def zi(size):
    if size not in _ZI:
        _ZI[size] = ZiFont(BASE / "fonts" / ("ShareTechMono%d.zi" % size))
    return _ZI[size]


def font_size(c):
    return int(c["font"].replace("ShareTechMono", ""))


def at_tier(c, tier):
    """Text area `c` (written in medium) with its font of `tier`."""
    return dict(c, font="ShareTechMono%d" % rung(font_size(c), tier))


def font_ids():
    """Font size -> id (position in app.toml), for the whole LADDER."""
    app = (BASE / "app.toml").read_text(encoding="utf-8")
    names = re.findall(r'"([^"]+)"', re.search(r"^fonts = \[(.*?)^\]", app, re.M | re.S).group(1))
    missing = [size for size in LADDER if "ShareTechMono%d" % size not in names]
    if missing:
        raise SystemExit("app.toml lacks ShareTechMono sizes %s" % missing)
    return {size: names.index("ShareTechMono%d" % size) for size in LADDER}


def text_w(chars, size):
    """Text area width for `chars` characters (monospaced), PAD on both sides."""
    return chars * zi(size).advance + 2 * PAD


def area_h(size):
    """Text area height for medium size `size`: the glyph cell of its large size, PAD
    above and below."""
    return zi(rung(size, 2)).height + 2 * PAD


def aligned(mode, room, size):
    """Start of a block in its area for xcen/ycen 0, 1, 2. A block larger than
    the area starts at 0, so the panel cuts its far end."""
    return max(0, {0: 0, 1: (room - size) // 2, 2: room - size}[mode])


def text_block(c, txt):
    """(width, height) of the glyph cells of `txt`, one line, in the font of area `c`."""
    font = zi(font_size(c))
    return sum(font.glyph(code)[0] for code in txt.encode("latin-1")), font.height


def text_ink(c, txt):
    """Inked pixels (x, y, coverage) relative to the text area, NOT clipped."""
    font = zi(font_size(c))
    bw, bh = text_block(c, txt)
    pen, top = aligned(c["xcen"], c["w"], bw), aligned(1, c["h"], bh)
    for code in txt.encode("latin-1"):
        advance, _, ink = font.glyph(code)
        for x, y, level in ink:
            yield pen + x, top + y, level
        pen += advance


# ============================================================================
# RAIN FIELD (mockup2.Rain, driven by PALETTE / CALLSIGNS)
# ============================================================================
def rain_words():
    words = list(CALLSIGNS)
    for must in ("K9POP", OWNER_CALL):
        if must and must not in words:
            words.append(must)
    return words


def make_rain_field(pal, tier):
    """Cyclic field, SCREEN_W x FIELD_H, in palette `pal` with the glyph size of `tier`; the
    glyphs are the same in every palette."""
    px, colw, rowh = RAIN_CELLS[tier]
    img = Image.new("RGB", (SCREEN_W, FIELD_H), pal["bg"])
    d = ImageDraw.Draw(img)
    rnd = random.Random(RAIN_SEED)
    font = ImageFont.truetype(TTF_KANA, px)
    kana = [chr(c) for c in range(0xFF66, 0xFF9D) if c != 0xFF70]
    latin = "0123456789ABCDEFGHJKMNPQRSTUVWXYZ"
    ramp = pal["ramp"]
    cols = (SCREEN_W + colw - 1) // colw      # the last column may be cut by the screen edge

    def glyph(x, y, ch, fill):
        fill = tuple(int(v * RAIN_LEVEL) for v in fill)
        d.text((x, y), ch, font=font, fill=fill)
        if y + 2 * px > FIELD_H:     # glyph cut by the bottom edge: finish it at the top
            d.text((x, y - FIELD_H), ch, font=font, fill=fill)

    words, placed = rain_words(), []
    for c in range(cols):
        used = bytearray(FIELD_H)
        # on average one trail per screen height, as in the mock
        whole, rest = divmod(FIELD_H, SCREEN_H)
        for _ in range(whole + (rnd.random() < rest / SCREEN_H)):
            length = rnd.randint(max(3, 45 // rowh), 234 // rowh)     # 45 to 234 px
            dimc = rnd.choice([1.0, 1.0, 0.8, 0.65])
            letters = {}                  # position in the trail -> character of the call
            if rnd.random() < CALL_SHARE:
                word, low = rnd.choice(words), rnd.randint(0, 3)
                placed.append(word)
                letters = {low + len(word) - 1 - i: ch for i, ch in enumerate(word)}
                length = max(length, low + len(word) + 2)
            for _ in range(20):           # prefer a place where no other trail is
                head = rnd.randrange(FIELD_H)
                rows = [(head - k * rowh) % FIELD_H for k in range(length)]
                if not any(used[y] or used[(y + rowh - 1) % FIELD_H] for y in rows):
                    break
            for k, y in enumerate(rows):
                for yy in range(y, y + rowh):
                    used[yy % FIELD_H] = 1
                ch = letters.get(k) or rnd.choice(kana if rnd.random() < 0.55 else latin)
                col = ramp[min(k, len(ramp) - 1)]
                glyph(c * colw, y, ch, tuple(int(v * dimc) for v in col))
    if set(words) - set(placed):
        raise SystemExit("callsigns missing from the rain: %s" % sorted(set(words) - set(placed)))

    # faint CRT scanlines, every 3rd row
    lines = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lines)
    for y in range(0, FIELD_H, 3):
        ld.line([(0, y), (SCREEN_W, y)], fill=(0, 0, 0, 46))
    return Image.alpha_composite(img.convert("RGBA"), lines).convert("RGB")


def make_rain_picture(pal, tier):
    """The field, then its first screen again, so any window is seamless."""
    field = make_rain_field(pal, tier)
    tall = Image.new("RGB", (SCREEN_W, FIELD_H + SCREEN_H), pal["bg"])
    tall.paste(field, (0, 0))
    tall.paste(field.crop((0, 0, SCREEN_W, SCREEN_H)), (0, FIELD_H))
    return tall


# ============================================================================
# PAGE MODEL
# ============================================================================
class Page:
    """No text component is used: on the K series one always paints its whole
    rectangle. Every string (host field or caption) is an invisible string variable
    with the original name, and `texts` says where and how `xstr` draws it."""
    def __init__(self, name):
        self.name = name
        self.comps = []      # components (hotspots are emitted last)
        self.texts = []      # text areas: name, x, y, w, h, font (medium), color, xcen
        self.split = {}      # text area name -> (host field, line number)
        self.hotspots = []
        self.buttons = []    # (hotspot, its caption)
        self.borders = []    # (x1, y1, x2, y2, colour key), 1 px hollow rectangles
        self.lines = []      # (x1, y, x2, colour key), 1 px horizontal lines
        self.flags = []      # (picture id variable, country variable, x, y)
        self.captions = []   # (caption component, host field beside it)
        self.load = []       # extra code for the page load event
        self.flagcode = {}   # flag timer -> (host field it parses, copy of its last value)
        self.replaced = {}   # base event -> (event, code) in its place
        self.first = {}      # event -> code to put before the base code
        self.comps.append(dict(name="p0", type="picture", x=0, y=0,
                               w=SCREEN_W, h=SCREEN_H, pic=PIC_RAIN))

    # --- components ---------------------------------------------------------
    def text(self, name, x, y, w, size, color, txt="", maxl=None, xcen=0, h=None):
        """`y` is the top of the text area. Unless `h` is given, the area is as tall as
        the large size's full glyph cell plus PAD above and below; the panel centres
        the smaller sizes in it."""
        if h is None:
            h = area_h(size)
        self.string(name, maxl or max(1, len(txt)), txt)
        self.texts.append(dict(name=name, x=x, y=y, w=w, h=h, color=color, xcen=xcen,
                               font="ShareTechMono%d" % size))

    def label(self, name, x, y, txt, size, color="label", room=None):
        """Static caption, with an area wide enough for the large size, or `room` px."""
        self.text(name, x, y, room or text_w(len(txt), rung(size, 2)), size, color, txt)

    def box(self, name, x, top, caption, size, field=None, line="mid"):
        """'>CAPTION' in a border-only box, beside host field `field`; returns the
        right edge. The text area is the whole inside of the border and fits large."""
        txt = ">" + caption
        w, h = text_w(len(txt), rung(size, 2)), area_h(size)
        self.text(name, x + 1, top + 1, w, size, "bright", txt, xcen=1)
        self.borders.append((x, top, x + w + 1, top + h + 1, line))
        if field:
            self.captions.append((name, field))
        return x + w + 1

    def centred(self, name, x1, y1, x2, y2, txt, size, line, color="bright"):
        """Border-only rectangle with a centred caption."""
        self.text(name, x1 + 1, y1 + 1, x2 - x1 - 1, size, color, txt, xcen=1, h=y2 - y1 - 1)
        self.borders.append((x1, y1, x2, y2, line))

    def button(self, name, caption_name, x, y, w, h, caption):
        """See-through button: border + caption + invisible touch area."""
        self.centred(caption_name, x, y, x + w, y + h, "> " + caption, 18, "bright")
        self.hotspots.append(dict(name=name, type="hotspot", x=x, y=y, w=w + 1, h=h + 1))
        self.buttons.append((name, caption_name))

    def flag(self, pname, tname, x, y):
        """The flag code stores a picture id in variable `pname`; the tick draws it."""
        self.comps.append(dict(name=pname, type="variable", val=BLANK_ID))
        self.flags.append((pname, tname, x, y))

    def timer(self, name, **attrs):
        self.comps.append(dict(name=name, type="timer", **attrs))

    def string(self, name, maxl, txt="", **attrs):
        self.comps.append(dict(name=name, type="variable", **attrs,
                               sta=1, txt=txt, txt_maxl=maxl))

    def flag_timer(self, name, field, last):
        self.timer(name)
        self.string(last, self.get(field)["txt_maxl"])
        self.flagcode[name] = (field, last)

    # --- geometry -----------------------------------------------------------
    def get(self, name):
        return next(c for c in self.comps + self.hotspots if c["name"] == name)

    def reserved(self):
        """Everything the plain rain windows leave out, as (what, x, y, w, h): borders
        (never painted over), text areas and flags (repainted with their content)."""
        out = [(c["name"], c["x"], c["y"], c["w"], c["h"]) for c in self.texts]
        out += [(pname, x, y) + FLAG_SIZE for pname, _, x, y in self.flags]
        for i, (x1, y1, x2, y2, _) in enumerate(self.borders):
            w, h = x2 - x1 + 1, y2 - y1 + 1
            out += [("border%d-top" % i, x1, y1, w, 1), ("border%d-bottom" % i, x1, y2, w, 1),
                    ("border%d-left" % i, x1, y1 + 1, 1, h - 2),
                    ("border%d-right" % i, x2, y1 + 1, 1, h - 2)]
        for i, (x1, y, x2, _) in enumerate(self.lines):
            out.append(("line%d" % i, x1, y, x2 - x1 + 1, 1))
        return out

    def lanes(self):
        """Up to LIVE_LANES free column pieces (x, top, bottom) for the live calls: the
        longest ones without text, border or flag, at least 40 px apart."""
        w, found = LIVE_W, []
        busy = [(x, y, x + bw, y + bh) for _, x, y, bw, bh in self.reserved()]
        for x in sorted(set(range(0, SCREEN_W - w, w)) | {SCREEN_W - w}):
            blocks = sorted((y1, y2) for x1, y1, x2, y2 in busy if x1 < x + w and x2 > x)
            top = 0
            for y1, y2 in blocks + [(SCREEN_H, SCREEN_H)]:
                if y1 - top >= 80:
                    found.append((x, top, y1))
                top = max(top, y2)
        lanes = []
        for lane in sorted(found, key=lambda f: (f[1] - f[2], f[0])):
            if len(lanes) < LIVE_LANES and all(abs(lane[0] - o[0]) >= 40 for o in lanes):
                lanes.append(lane)
        return lanes

    def windows(self):
        """Free screen area as disjoint rectangles, plus an exact-cover check."""
        grid = [bytearray(SCREEN_W) for _ in range(SCREEN_H)]
        for what, x, y, w, h in self.reserved():
            if x < 0 or y < 0 or w < 1 or h < 1 or x + w > SCREEN_W or y + h > SCREEN_H:
                raise SystemExit("%s: %s is off screen (%d,%d %dx%d)"
                                 % (self.name, what, x, y, w, h))
            for yy in range(y, y + h):
                if any(grid[yy][x:x + w]):
                    raise SystemExit("%s: %s overlaps something at row %d"
                                     % (self.name, what, yy))
                grid[yy][x:x + w] = b"\x01" * w
        by_rows = _free_rects(grid)
        turned = [bytearray(col) for col in zip(*grid)]
        by_cols = [(x, y, w, h) for y, x, h, w in _free_rects(turned)]
        best = min(by_rows, by_cols, key=len)
        for x, y, w, h in best:
            for yy in range(y, y + h):
                assert not any(grid[yy][x:x + w])
                grid[yy][x:x + w] = b"\x01" * w
        assert all(all(row) for row in grid), self.name
        return sorted(best, key=lambda r: (r[1], r[0]))


def _free_rects(grid):
    """Decompose the zero cells into rectangles: row runs merged downwards."""
    out, active = [], {}
    for y, row in enumerate(list(grid) + [None]):
        runs = set()
        if row is not None:
            x, n = 0, len(row)
            while x < n:
                if row[x]:
                    x += 1
                    continue
                start = x
                while x < n and not row[x]:
                    x += 1
                runs.add((start, x))
        for run in [r for r in active if r not in runs]:
            y0 = active.pop(run)
            out.append((run[0], y0, run[1] - run[0], y - y0))
        for run in runs:
            active.setdefault(run, y)
    return out


# ============================================================================
# LAYOUT (the 2.4" pages widened to 400x240; every area fits the large size)
# ============================================================================
# The margins are exactly one live lane wide, so every page has room for one at both edges
LEFT, RIGHT = LIVE_W, SCREEN_W - LIVE_W
FLAG_X = RIGHT - FLAG_SIZE[0]
HALF = 202                              # MMDVM: start of the right half
BUTTON_Y, BUTTON_W, BUTTON_H = 211, 123, 26
BUTTON_X = [LEFT, 138, 266]             # three equal buttons, 4 px apart
MESSAGE_SIZE, MESSAGE_LINES = 18, 6     # POCSAG message: all 200 characters fit in every size


def value(pg, name, x, y, chars, size, color="bright", maxl=None):
    """Host value sized for `chars` characters in the large size, clamped to the right margin."""
    pg.text(name, x, y, min(text_w(chars, rung(size, 2)), RIGHT - x), size, color,
            maxl=maxl or chars)


def per_line(tier):
    """Characters in one line of the POCSAG message."""
    return (RIGHT - LEFT - 2 * PAD) // zi(rung(MESSAGE_SIZE, tier)).advance


def size_vars(tier):
    """The int variables that depend on the text size, with their values: the font id for
    each medium size, the live calls' font and row height, and per_line."""
    ids = font_ids()
    out = [("fn%d" % size, ids[rung(size, tier)]) for size in TEXT_SIZES]
    return out + [("lf", ids[LIVE_FONTS[tier]]), ("lp", RAIN_CELLS[tier][2]),
                  ("cpl", per_line(tier))]


def size_code():
    """Set the size variables for size number `siz`."""
    code = []
    for tier in range(len(SIZES)):
        code += block("siz==%d" % tier, ["%s=%d" % item for item in size_vars(tier)])
    return code


def cycle_code(var, count, apply, mark, addr):
    """A button's code: next number, apply it, store it, and reload the page, which redraws
    everything. The host fields keep their values because they are global."""
    return ["%s++" % var] + block("%s>%d" % (var, count - 1), ["%s=0" % var]) + apply + [
        "sys2=%s" % var, "sys2+=%d" % mark, "wepo sys2,%d" % addr, "page MMDVM"]


def restore_code(var, count, default, apply, mark, addr):
    """Read back what cycle_code stored; `default` if nothing valid is there."""
    return (["repo sys2,%d" % addr, "sys2-=%d" % mark]
            + block("sys2<0", ["sys2=%d" % default])
            + block("sys2>%d" % (count - 1), ["sys2=%d" % default])
            + ["%s=sys2" % var] + apply)


def theme_code():
    """Set the colour variables for theme number `thm`."""
    code = []
    for i, pal in enumerate(THEMES.values()):
        code += ["if(thm==%d)" % i, "{"]
        code += ["  %s=%d" % (var, rgb565(pal[key])) for key, var in COLOR_VARS.items()]
        code.append("}")
    return code


def page_mmdvm():
    pg = Page("MMDVM")
    pg.label("h0", LEFT, 0, "MMDVM", 16)
    w = text_w(20, rung(16, 2))                            # "%x %X": up to 20 characters
    pg.text("t2", RIGHT - w, 0, w, 16, "bright", maxl=20, xcen=2)
    value(pg, "t0", LEFT, 20, 30, 28, "focal")             # clamped to the right margin
    value(pg, "t1", LEFT, 54, 35, 18)

    x2 = pg.box("t201", LEFT, 81, "RX", 14, "t30")
    pg.text("t30", x2 + 4, 76, HALF - 2 - (x2 + 4), 24, "bright", maxl=15)
    x2 = pg.box("t200", HALF, 81, "TX", 14, "t32")
    pg.text("t32", x2 + 4, 76, RIGHT - (x2 + 4), 24, "bright", maxl=15)

    # the mode tiles are as wide as their words need; the spare room is shared out
    modes = ["DMR", "D-STAR", "YSF", "P25", "NXDN", "POCSAG", "M17"]
    inner = [text_w(len(mode), rung(14, 2)) for mode in modes]
    gap = 4
    spare = RIGHT - LEFT - sum(inner) - 2 * len(modes) - gap * (len(modes) - 1)
    if spare < 0:
        raise SystemExit("MMDVM: the mode tiles are %d px too wide" % -spare)
    x = LEFT
    for i, mode in enumerate(modes):
        w = inner[i] + spare // len(modes) + (i < spare % len(modes))
        pg.centred("m%d" % i, x, 107, x + w + 1, 108 + area_h(14), mode, 14, "mid")
        x += w + 2 + gap

    # Two equal halves in the 3.5" order: a full IP address and three load values fit in large
    rows = [  # left: caption, text, field, characters; the same at the right
        (("l0", "CALL", "t4", 10), ("t202", "TEMP", "t20", 20)),
        (("l1", "ID", "t5", 10), ("l4", "CPU", "t21", 20)),
        (("l2", "QTH", "t31", 35), ("l5", "LOAD", "t22", 20)),
        (("l3", "IP", "t3", 35), ("l6", "DISK", "t23", 20))]
    room = text_w(4, rung(16, 2)) + 4
    for i, (left, right) in enumerate(rows):
        y = 129 + area_h(16) * i
        for x, end, (cap, txt, field, maxl) in ((LEFT, HALF - 2, left), (HALF, RIGHT, right)):
            pg.label(cap, x, y, txt, 16, room=room)
            pg.text(field, x + room, y, end - x - room, 16, "bright", maxl=maxl)
            pg.captions.append((cap, field))

    # SIZE and COLOR replace the base "power off" and "restart", and their actions
    pg.button("b0", "t203", BUTTON_X[0], BUTTON_Y, BUTTON_W, BUTTON_H, "SIZE")
    pg.replaced["b0.down"] = ("b0.up", cycle_code(
        "siz", len(SIZES), size_code(), SIZE_MARK, SIZE_ADDR))
    pg.button("b1", "t204", BUTTON_X[1], BUTTON_Y, BUTTON_W, BUTTON_H, "COLOR")
    pg.replaced["b1.down"] = ("b1.up", cycle_code(
        "thm", len(THEMES), theme_code(), EEPROM_MARK, EEPROM_ADDR))
    pg.button("b2", "t205", BUTTON_X[2], BUTTON_Y, BUTTON_W, BUTTON_H, "INFO")
    for name in POOL:                                      # live calls, shared by all pages
        pg.string(name, CALL_MAX, vscope=1)

    # global variables of the baseline page
    pg.comps.append(dict(name="screenLayout", type="variable", vscope=1, val=3))
    pg.comps.append(dict(name="status", type="variable", vscope=1))
    for i in range(9):
        pg.string("va%d" % i, 30, vscope=1)
    # Global scope: the values survive a page change. The host sends most of them only
    # when it goes idle, and does not know that a button left or reloaded this page.
    for name in HOST_FIELDS["MMDVM"].split():
        pg.get(name)["vscope"] = 1
    return pg


def page_mode(name, title, rows):
    """rows: (caption component, caption, host field, characters)"""
    pg = Page(name)
    pg.label("h0", LEFT, 0, title, 16)
    pg.text("t0", LEFT, 20, FLAG_X - 2 - LEFT, 28, "focal", maxl=35)
    pg.flag("p1", "t200", FLAG_X, 4)
    value(pg, "t200", LEFT, 56, 30, 16, "label")
    for i, (cap, caption, field, chars) in enumerate(rows):
        y = 81 + 40 * i
        x2 = pg.box(cap, LEFT, y + 3, caption, 18, field)
        value(pg, field, x2 + 5, y, chars, 24)
    pg.string("tolets0", 10)
    pg.flag_timer("FLAGCODE", "t0", "last0")
    return pg


def page_dmr():
    pg = Page("DMR")
    pg.label("h0", LEFT, 0, "DMR", 16)
    slots = [
        # top, slot caption, source, alias, TG cap, TG, TG name, SIG cap, RSSI, BER cap, BER, flag, country
        # alias: the host writes that of slot 1 to t8, of slot 2 to t9 (Nextion.cpp, writeDMRTAInt)
        (20, "TS1", "t300", "t0", "t8", "t301", "t1", "t10", "t302", "t4", "t303", "t6", "p1", "t200"),
        (131, "TS2", "t304", "t2", "t9", "t305", "t3", "t11", "t306", "t5", "t307", "t7", "p2", "t202"),
    ]
    for (b, slot, c_ts, src, alias, c_tg, tg, tgname, c_sig, rssi, c_ber, ber, flag, country) in slots:
        # source, alias and country are beside the flag, the rest below it
        pg.label(c_ts, LEFT, b + 3, slot, 16)
        pg.text(src, 42, b, FLAG_X - 2 - 42, 20, "focal", maxl=35)
        pg.flag(flag, country, FLAG_X, b + 4)
        pg.text(alias, LEFT, b + 26, FLAG_X - 2 - LEFT, 14, "soft", maxl=40)
        pg.text(country, LEFT, b + 44, FLAG_X - 2 - LEFT, 14, "label", maxl=30)
        pg.box(c_tg, LEFT, b + 63, "DEST", 14, tg)            # host sends "TG<n>"
        pg.text(tg, 57, b + 62, text_w(13, rung(18, 2)), 18, "bright", maxl=16)
        pg.text(tgname, 192, b + 64, RIGHT - 192, 14, "label", maxl=30)
        pg.box(c_sig, LEFT, b + 85, "SIG", 14, rssi)
        value(pg, rssi, 57, b + 84, 10, 18)
        pg.label(c_ber, 192, b + 84, "BER", 18, "soft")
        value(pg, ber, 228, b + 84, 10, 18, "soft")
        pg.captions.append((c_ber, ber))
    pg.lines.append((LEFT, 128, RIGHT - 1, "dim"))
    pg.string("tolets0", 10)
    pg.string("tolets2", 10)
    pg.flag_timer("TS1_FLAGCODE", "t0", "last0")
    pg.flag_timer("TS2_FLAGCODE", "t2", "last2")
    # the baseline load event only clears t0..t7
    pg.load += ['t%d.txt=""' % i for i in (8, 9, 10, 11)]
    return pg


def page_pocsag():
    pg = Page("POCSAG")
    pg.label("t200", LEFT, 0, "POCSAG", 16)
    value(pg, "t0", LEFT, 22, 24, 24, "focal")             # host sends "RIC: <n>"
    pg.label("t201", LEFT, 54, "MESSAGE", 16)
    # xstr draws one line, so the tick cuts the 200-character message into lines of `cpl`
    # characters each
    pg.string("t1", 200)
    for i in range(MESSAGE_LINES):
        pg.text("ln%d" % i, LEFT, 78 + area_h(MESSAGE_SIZE) * i, RIGHT - LEFT, MESSAGE_SIZE,
                "bright", maxl=per_line(0))
        pg.split["ln%d" % i] = ("t1", i)
    return pg


def page_info(mmdvm):
    pg = Page("Info")
    # The host believes MMDVM is still showing and keeps sending its fields. Catch them
    # here under the same names, and hand them over on the way back.
    pg.first["b0.up"] = []
    for name in HOST_FIELDS["MMDVM"].split():
        pg.string(name, mmdvm.get(name)["txt_maxl"])
        pg.first["b0.up"] += ['if(%s.txt!="")' % name, "{",
                              "  MMDVM.%s.txt=%s.txt" % (name, name), "}"]
    pg.label("h0", LEFT, 0, "INFO", 16)
    lines = [                               # broken so that every line fits in large
        (22, "WPSD NEXTION THEME - MATRIX", 20, "bright"),
        (50, "10 PAGES - NX4024K032", 16, "label"),
        (70, "SCREENLAYOUT=3", 16, "label"),
        (90, "PAGES: MMDVM D-STAR DMR YSF P25", 16, "label"),
        (110, "NXDN POCSAG M17 INFO WPSD", 16, "label"),
        (130, "LIVE DATA FROM WPSD", 16, "label"),
        (154, "Matrix color nextion design", 20, "focal"),
        (180, "by K9POP", 20, "focal"),
    ]
    for i, (y, txt, size, color) in enumerate(lines):
        pg.label("i%d" % i, LEFT, y, txt, size, color)
    pg.button("b0", "t200", BUTTON_X[2], BUTTON_Y, BUTTON_W, BUTTON_H, "HOME")
    return pg


def page_wpsd():
    pg = Page("WPSD")
    w = text_w(4, rung(36, 2))
    pg.text("h0", (SCREEN_W - w) // 2, (SCREEN_H - area_h(36)) // 2, w, 36, "mid", "WPSD", xcen=1)
    # First page after power-up: fetch the stored theme and text size, else green, medium
    pg.load += restore_code("thm", len(THEMES), 0, theme_code(), EEPROM_MARK, EEPROM_ADDR)
    pg.load += restore_code("siz", len(SIZES), MEDIUM, size_code(), SIZE_MARK, SIZE_ADDR)
    # and the stored local calls, if any were ever stored
    pg.load += ["repo sys2,%d" % LOCAL_MARK_ADDR, "if(sys2==%d)" % LOCAL_MARK, "{"]
    pg.load += ["  repo MMDVM.rc%d.txt,%d" % (i, LOCAL_ADDR + LOCAL_BYTES * i)
                for i in range(LOCAL_SLOTS)] + ["}"]
    return pg


def build_pages():
    # Captions must not repeat the host's own prefix: "via <ref>", "DG-ID <n>",
    # "at <node>", "TG<n>" (check_captions).
    short = [("t201", "DEST", "t1", 20), ("t202", "RSSI", "t2", 10), ("t203", "BER", "t3", 10)]
    mmdvm = page_mmdvm()
    pages = [
        mmdvm,
        page_mode("DStar", "D-STAR", [
            ("t300", "UR", "t1", 20), ("t301", "LINK", "t2", 20),
            ("t302", "RSSI", "t3", 10), ("t303", "BER", "t4", 10)]),
        page_dmr(),
        page_mode("YSF", "YSF", [
            ("t201", "DEST", "t1", 20), ("t204", "NODE", "t2", 20),
            ("t202", "RSSI", "t3", 10), ("t203", "BER", "t4", 10)]),
        page_mode("P25", "P25", short),
        page_mode("NXDN", "NXDN", short),
        page_pocsag(),
        page_mode("M17", "M17", short),
        page_info(mmdvm),
        page_wpsd(),
    ]
    assert [p.name for p in pages] == PAGE_ORDER
    for pg in pages:
        pg.timer("tmRain", tim=RAIN_TIM, en=1)
        pg.timer("tmAge", tim=1000, en=1)
        # live calls: `cx` is a work string; each lane has a position (of its lowest
        # character) and one string per character, lowest first
        pg.string("cx", CALL_MAX)
        if pg.flagcode:
            pg.string("cq", CALL_MAX + 1)
        for n in range(len(pg.lanes())):
            pg.comps.append(dict(name="ly%d" % n, type="variable", val=LIVE_IDLE))
            for j in range(CALL_MAX):
                pg.string("w%d%d" % (n, j), 1)
    return pages


# ============================================================================
# EMIT: page toml
# ============================================================================
def toml_block(header, attrs):
    out = [header]
    for k, v in attrs.items():
        out.append("%s = %s" % (k, json.dumps(v, ensure_ascii=False)))
    return "\n".join(out) + "\n"


def page_toml(pg):
    head = dict(name=pg.name, type="page", x=0, y=0, w=SCREEN_W, h=SCREEN_H, bco=hexcol("bg"))
    blocks = [toml_block("[page]", head)]
    blocks += [toml_block("[[component]]", c) for c in pg.comps + pg.hotspots]
    return "\n".join(blocks)


# ============================================================================
# EMIT: event code
# ============================================================================
def xstr(c):
    """Draw a text area's string. The last-but-one argument, sta=3, means "no
    background": only the glyphs are painted. The font is a variable (size_vars)."""
    if font_size(c) not in TEXT_SIZES:
        raise SystemExit("%s: size %d is not in TEXT_SIZES" % (c["name"], font_size(c)))
    return "xstr %d,%d,%d,%d,fn%d,%s,0,%d,1,3,%s.txt" % (
        c["x"], c["y"], c["w"], c["h"], font_size(c), COLOR_VARS[c["color"]],
        c["xcen"], c["name"])


def rain_code(pg, windows):
    """One tick: the window moves upwards through the tall picture = rain falling.
    p0.pic is the picture id. Each text area is repainted and its string redrawn
    straight after, so its glyphs are missing for as short a time as possible.
    The timer is stopped while the tick draws, so RAIN_TIM ms stay free after it even
    if drawing is slow: otherwise ticks could follow each other without a gap and the
    host's data would be lost."""
    code = ["tmRain.en=0", "sys0-=%d" % RAIN_STEP,
            "if(sys0<0)", "{", "  sys0+=%d" % FIELD_H, "}"]
    for host in sorted({host for host, _ in pg.split.values()}):
        code.append("strlen %s.txt,sys2" % host)
        for name, (field, line) in pg.split.items():
            if field == host:
                code += ['%s.txt=""' % name, "sys1=cpl*%d" % line]
                code += block("sys2>sys1", ["substr %s.txt,%s.txt,sys1,cpl" % (host, name)])
    jobs = [(y, x, w, h, None) for x, y, w, h in windows]
    jobs += [(c["y"], c["x"], c["w"], c["h"], c) for c in pg.texts]
    last_y = None
    for y, x, w, h, c in sorted(jobs, key=lambda job: job[:2]):
        if y != last_y:
            code.append("sys1=sys0+%d" % y)
            last_y = y
        code.append("xpic %d,%d,%d,%d,%d,sys1,p0.pic" % (x, y, w, h, x))
        if c:
            code.append(xstr(c))
    for pname, tname, x, y in pg.flags:
        # no country, blank flag, or an id that is not a flag: rain instead
        code += ["sys2=%s.val" % pname,
                 'if(%s.txt=="")' % tname, "{", "  sys2=%d" % BLANK_ID, "}",
                 "if(sys2>%d)" % LAST_FLAG_ID, "{", "  sys2=%d" % BLANK_ID, "}",
                 "if(sys2==%d)" % BLANK_ID, "{",
                 "  sys1=sys0+%d" % y,
                 "  xpic %d,%d,%d,%d,%d,sys1,p0.pic" % ((x, y) + FLAG_SIZE + (x,)),
                 "}", "if(sys2!=%d)" % BLANK_ID, "{", "  pic %d,%d,sys2" % (x, y), "}"]
    return code + live_code(pg) + ["tmRain.en=1"]


def block(condition, body):
    return ["if(%s)" % condition, "{"] + ["  " + line for line in body] + ["}"]


def live_code(pg):
    """The falling live calls, drawn after the rain of the same tick. Each character has
    a cell in the rain's black, which hides the rain under it (only medium rain columns are
    LIVE_W wide; in small and large a sliver of a rain glyph may stay beside it). A lane is
    free of text, borders and flags, and stays in place when the size changes. Idle lanes
    take the next call of the pool, one per tick."""
    lanes, code = pg.lanes(), []
    for n, (x, top, bottom) in enumerate(lanes):
        body = ["ly%d.val+=%d" % (n, RAIN_STEP), "sys1=ly%d.val" % n]
        for j in range(CALL_MAX):
            draw = "xstr %d,sys1,%d,lp,lf,%s,0,0,0,1,w%d%d.txt" % (
                x, LIVE_W, COLOR_VARS[LIVE_COLORS[j]], n, j)
            body += block('w%d%d.txt!=""' % (n, j), block(
                "sys1>=%d" % top, block("sys1<=%d" % (bottom - LIVE_ROOM), [draw])))
            body += ["sys1-=lp"]
        # sys1 is now above the top end of the longest call
        body += block("sys1>%d" % bottom, ["ly%d.val=%d" % (n, LIVE_IDLE)])
        code += block("ly%d.val<%d" % (n, LIVE_IDLE), body)

    pick = []
    for i, name in enumerate(POOL):
        pick += ["%sif(lq==%d)" % ("}else " if i else "", i), "{",
                 "  cx.txt=MMDVM.%s.txt" % name]
    pick.append("}")
    code += ['cx.txt=""', "sys2=-1"]
    for n in range(len(lanes)):
        code += block("ly%d.val==%d" % (n, LIVE_IDLE), ["sys2=%d" % n])
    code += block("sys2>=0", ["lq++"] + block("lq>%d" % (len(POOL) - 1), ["lq=0"]) + pick)
    start = ["strlen cx.txt,sys1"]
    for n, (x, top, bottom) in enumerate(lanes):
        fill = ["ly%d.val=%d" % (n, top - LIVE_ROOM)]
        for j in range(CALL_MAX):
            fill += ["sys1--", 'w%d%d.txt=""' % (n, j)]
            fill += block("sys1>=0", ["substr cx.txt,w%d%d.txt,sys1,1" % (n, j)])
        start += block("sys2==%d" % n, fill)
    return code + block('cx.txt!=""', start)


def age_code():
    """Once a second: every minute, take one minute off each recent call."""
    body = ["agSec=0"]
    for i in range(RECENT_SLOTS):
        body += block("ag%d>0" % i, ["ag%d--" % i] + block(
            "ag%d==0" % i, ['MMDVM.dc%d.txt=""' % i]))
    return ["agSec++"] + block("agSec>59", body)


def capture_code(field, at):
    """Put the caller in host string `field` into the pool. The string is
    '<R or N> <call> ...' and the call starts at character `at`; idle strings such as
    'Listening' have no space before that place. Runs when the string changed."""
    known = sorted({"K9POP", OWNER_CALL})
    local = ["sys2=1"]                         # R: heard by the hotspot's own radio
    for i in range(LOCAL_SLOTS):
        local += block("MMDVM.rc%d.txt==cx.txt" % i, ["sys2=0"])
    store = ["MMDVM.rc%d.txt=MMDVM.rc%d.txt" % (i, i + 1) for i in range(LOCAL_SLOTS - 1)]
    store += ["MMDVM.rc%d.txt=cx.txt" % (LOCAL_SLOTS - 1)]
    store += ["wepo MMDVM.rc%d.txt,%d" % (i, LOCAL_ADDR + LOCAL_BYTES * i)
              for i in range(LOCAL_SLOTS)]
    store += ["sys2=%d" % LOCAL_MARK, "wepo sys2,%d" % LOCAL_MARK_ADDR]
    local += block("sys2==1", store)

    recent = ["sys2=-1"]                       # its own slot, else the one nearest to expiry
    for i in range(RECENT_SLOTS):
        recent += block("MMDVM.dc%d.txt==cx.txt" % i, ["sys2=%d" % i])
    oldest = ["sys1=%d" % (RECENT_MIN + 1)]
    for i in range(RECENT_SLOTS):
        oldest += block("ag%d<sys1" % i, ["sys1=ag%d" % i, "sys2=%d" % i])
    recent += block("sys2<0", oldest)
    for i in range(RECENT_SLOTS):
        recent += block("sys2==%d" % i, ["MMDVM.dc%d.txt=cx.txt" % i, "ag%d=%d" % (i, RECENT_MIN)])

    body = ["substr %s.txt,cq.txt,%d,%d" % (field, at, CALL_MAX), 'cq.txt+=" "',
            'spstr cq.txt,cx.txt," ",0', "strlen cx.txt,sys2"]
    for call in known:                         # always in the rain picture already
        body += block('cx.txt=="%s"' % call, ["sys2=0"])
    body += block("sys2>2", ["substr %s.txt,cq.txt,%d,1" % (field, at - 2)]
                  + block('cq.txt=="R"', local) + block('cq.txt!="R"', recent))
    return ["substr %s.txt,cx.txt,%d,1" % (field, at - 1)] + block('cx.txt==" "', body)


def border_code(pg):
    code = ["draw %d,%d,%d,%d,%s" % (x1, y1, x2, y2, COLOR_VARS[c])
            for x1, y1, x2, y2, c in pg.borders]
    code += ["line %d,%d,%d,%d,%s" % (x1, y, x2, y, COLOR_VARS[c]) for x1, y, x2, c in pg.lines]
    return code


def press_code(pg, caption):
    """A button's touch-down code: its inside filled with the border colour, its caption on
    top in the background colour. The caption is static, so the tick does not paint over
    this; the button's up event ends with a page load, which redraws everything."""
    c = next(c for c in pg.texts if c["name"] == caption)
    return ["fill %d,%d,%d,%d,%s" % (c["x"], c["y"], c["w"], c["h"], COLOR_VARS["bright"]),
            xstr(dict(c, color="bg"))]


def split_event(src, event):
    """(code before the event, its body, code after it)."""
    m = re.search(r"^on %s:[ \t]*\n(.*?)(?=^on |\Z)" % re.escape(event), src, re.M | re.S)
    if not m:
        raise SystemExit("base code has no event %s" % event)
    return src[:m.start()], m.group(1), src[m.end():]


def only_on_change(src, timer, field, last):
    """Run a flag timer's long `if` chains only when the host field they parse changed,
    then note the caller for the live calls."""
    before, body, after = split_event(src, timer + ".timer")
    # the flag code's first substr tells where the call starts in this page's string
    at = re.search(r"^ *substr %s\.txt,\w+\.txt,(\d+),1$" % field, body, re.M)
    if not at:
        raise SystemExit("%s: cannot tell where the call starts in %s" % (timer, field))
    capture = "\n".join("  " + line for line in capture_code(field, int(at.group(1))))
    return "%son %s.timer:\n  if(%s.txt!=%s.txt)\n  {\n  %s.txt=%s.txt\n%s\n%s\n  }\n\n%s" % (
        before, timer, field, last, last, field, body.rstrip("\n"), capture, after)


def add_event(src, event, code):
    """Put `code` first in an existing event, or append the event."""
    if not code:
        return src
    body = "".join("  %s\n" % line for line in code)
    m = re.search(r"^on %s:[ \t]*\n" % re.escape(event), src, re.M)
    if m:
        return src[:m.end()] + body + src[m.end():]
    if src.strip():
        src = src.rstrip("\n") + "\n\n"
    else:
        src = ""
    return src + "on %s:\n%s" % (event, body)


def page_nx(pg, base_src, windows):
    src = base_src.replace("\r\n", "\n")
    if re.search(r"\bsys[012]\b", src):
        raise SystemExit("%s: base code already uses sys0-sys2, the tick needs them" % pg.name)
    # The flag code stores the picture id in a variable; the tick draws it.
    for pname, _, _, _ in pg.flags:
        src = re.sub(r"\b%s\.pic\b" % pname, pname + ".val", src)
    for timer, (field, last) in pg.flagcode.items():
        src = only_on_change(src, timer, field, last)
    for old, new in pg.replaced.items():
        before, _, after = split_event(src, old)
        src = add_event(before + after, *new)
    for event, code in pg.first.items():
        split_event(src, event)            # stops if the base event is missing
        src = add_event(src, event, code)
    # After `replaced`, which moved the base's own down code away
    for hotspot, caption in pg.buttons:
        if re.search(r"^on %s\.down:" % hotspot, src, re.M):
            raise SystemExit("%s: %s.down already has code" % (pg.name, hotspot))
        src = add_event(src, hotspot + ".down", press_code(pg, caption))
    # p0 paints the picture's first screen on page load; sys0=0 is that same window. Borders and
    # text are drawn once here, so they do not wait for the first tick (on WPSD the base
    # dim loop holds the timers back for 3 s).
    src = add_event(src, pg.name + ".load",
                    ["sys0=0"] + pg.load + ["p0.pic=siz*%d+thm+%d" % (len(THEMES), RAIN_ID)])
    src = add_event(src, pg.name + ".loadend",
                    border_code(pg) + [xstr(c) for c in pg.texts])
    src = add_event(src, "tmAge.timer", age_code())
    return add_event(src, "tmRain.timer", rain_code(pg, windows))


# ============================================================================
# CONTRACT CHECK
# ============================================================================
def component_names(toml_text):
    parts = toml_text.split("[[component]]")[1:]
    return [re.search(r'^name = "([^"]+)"', part, re.M).group(1) for part in parts]


HOST_FIELDS = {
    "MMDVM": "t0 t1 t2 t3 t4 t5 t20 t21 t22 t23 t30 t31 t32",
    "DStar": "t0 t1 t2 t3 t4",
    "DMR": "t0 t1 t2 t3 t4 t5 t6 t7 t8 t9 t10 t11",
    "YSF": "t0 t1 t2 t3 t4",
    "P25": "t0 t1 t2 t3", "NXDN": "t0 t1 t2 t3", "M17": "t0 t1 t2 t3",
    "POCSAG": "t0 t1", "Info": "", "WPSD": "",
}


def check_page(pg, base_toml, nx):
    names = [c["name"] for c in pg.comps + pg.hotspots]
    dup = {n for n in names if names.count(n) > 1}
    if dup:
        raise SystemExit("%s: duplicate component names %s" % (pg.name, sorted(dup)))
    need = set(component_names(base_toml)) - DROPPED.get(pg.name, set())
    need |= set(HOST_FIELDS[pg.name].split())
    if need - set(names):
        raise SystemExit("%s: missing components %s" % (pg.name, sorted(need - set(names))))
    painting = [c["name"] for c in pg.comps + pg.hotspots
                if c["type"] not in ("variable", "timer", "hotspot") and c["name"] != "p0"]
    if painting:
        raise SystemExit("%s: %s would paint an opaque box over the rain" % (pg.name, painting))
    tick = nx.split("on tmRain.timer:\n", 1)[1]
    for name in HOST_FIELDS[pg.name].split():
        if not re.search(r"^ *(?:xstr|substr) .*\b%s\.txt\b" % name, tick, re.M):
            raise SystemExit("%s.%s: host field is never drawn" % (pg.name, name))
    if re.search(r"^ *xstr (?:[^,]+,){4}\d+,", nx, re.M):
        raise SystemExit("%s: a fixed font is drawn, it would not follow the size" % pg.name)
    if "poweroff" in nx or "reboot" in nx:
        raise SystemExit("%s: a power-off or restart action is still there" % pg.name)
    if re.search(r"^ *(?:(?:draw|line|fill) .*,\d+$|xstr (?:[^,]+,){5}\d+,)", nx, re.M):
        raise SystemExit("%s: a fixed colour is drawn, it would not follow the theme" % pg.name)
    if len(pg.lanes()) < 2:
        raise SystemExit("%s: fewer than 2 lanes for live calls" % pg.name)
    check_buttons(pg, nx)
    check_glyphs(pg)
    check_captions(pg)
    check_calls(pg)
    events = re.findall(r"^on ([^:\n]+):", nx, re.M)
    if len(events) != len(set(events)):
        raise SystemExit("%s: an event is defined twice" % pg.name)
    for ev in events:
        if ev.split(".")[0] not in names + [pg.name]:
            raise SystemExit("%s: event %s has no component" % (pg.name, ev))


def check_buttons(pg, nx):
    """Every touch area shows that it is pressed, and its release loads a page, the only
    thing that clears the pressed look."""
    if sorted(name for name, _ in pg.buttons) != sorted(c["name"] for c in pg.hotspots):
        raise SystemExit("%s: a touch area has no pressed look" % pg.name)
    for name, _ in pg.buttons:
        if "fill " not in split_event(nx, name + ".down")[1]:
            raise SystemExit("%s.%s: nothing shows that it is pressed" % (pg.name, name))
        if not re.search(r"^  page \w+\s*\Z", split_event(nx, name + ".up")[1], re.M):
            raise SystemExit("%s.%s: its release does not end with a page load" % (pg.name, name))


def check_glyphs(pg):
    """What the panel would cut. In every text area and size, the whole glyph cell plus PAD
    must fit in height, and captions and sample host values in width. Host values longer
    than the samples may be cut at the right (clipped_fields lists them)."""
    for tier, size_name in enumerate(SIZES):
        for medium in pg.texts:
            c, name = at_tier(medium, tier), medium["name"]
            where = "%s.%s (%s)" % (pg.name, name, size_name)
            own = pg.get(name)["txt"]
            if text_block(c, "")[1] + 2 * PAD > c["h"]:
                raise SystemExit("%s: text is taller than its area, %d px" % (where, c["h"]))
            for txt in (own, sample_text(pg, name, tier)):
                if text_block(c, txt)[0] > c["w"]:
                    raise SystemExit("%s: %r is wider than its area, %d px" % (where, txt, c["w"]))
            # an overhanging glyph edge may lose 1 px, not more
            if any(not (-1 <= x <= c["w"] and 0 <= y < c["h"]) for x, y, _ in text_ink(c, own)):
                raise SystemExit("%s: a glyph pixel falls outside the text area" % where)


def clipped_fields(pg, tier):
    """Host fields whose longest string (txt_maxl) is wider than their text area."""
    out = []
    for c in pg.texts:
        longest = pg.get(c["name"])["txt_maxl"]
        fits = c["w"] // zi(rung(font_size(c), tier)).advance
        if c["name"] in HOST_FIELDS[pg.name].split() and longest > fits:
            out.append("%s %d of %d" % (c["name"], fits, longest))
    for host in sorted({host for host, _ in pg.split.values()}):
        longest, fits = pg.get(host)["txt_maxl"], per_line(tier) * len(pg.split)
        if longest > fits:
            out.append("%s %d of %d" % (host, fits, longest))
    return out


def check_captions(pg):
    """A caption must not repeat the prefix the host sends (">TG TG3100")."""
    for cap, field in pg.captions:
        word = pg.get(cap)["txt"].lstrip("> ").upper()
        if SAMPLES[pg.name].get(field, "").upper().startswith(word):
            raise SystemExit("%s.%s: caption %r repeats the host text of %s"
                             % (pg.name, cap, word, field))


# ============================================================================
# PREVIEWS (text drawn from the .zi bitmaps, clipped to the text area)
# ============================================================================
SAMPLES = {
    "MMDVM": {"t0": "K0DEMO 1234567", "t1": "Listening", "t2": "12/25/26 14:32:07",
              "t30": "445.0000", "t32": "440.0000", "t4": "K0DEMO", "t5": "1234567",
              "t31": "Mesa, AZ", "t3": "192.168.100.146", "t20": "42\u00b0C", "t21": "1200 MHz",
              "t22": "0.42 0.37 0.21", "t23": "32%"},
    "DStar": {"t0": "D K0DEMO  /DEMO", "t1": "CQCQCQ", "t2": "via REF030 C", "t3": "-84dBm",
              "t4": "0.1%", "t200": "USA", "p1": "picture-0246"},
    "DMR": {"t0": "1 R K0DEMO", "t8": "R ALEX", "t1": "TG3100", "t10": "USA NATIONWIDE",
            "t4": "-87dBm", "t6": "0.4%", "t200": "USA", "p1": "picture-0246",
            "t2": "2 Listening"},                          # TS2 idle: rain fills the flag area
    "YSF": {"t0": "N K0DEMO", "t1": "DG-ID 0", "t2": "at K0DEMO", "t3": "-80dBm", "t4": "0.2%",
            "t200": "UNITED STATES", "p1": "picture-0246"},
    "P25": {"t0": "N K0DEMO", "t1": "TG10100", "t2": "-88dBm", "t3": "0.8%",
            "t200": "UNITED STATES", "p1": "picture-0246"},
    "NXDN": {"t0": "N K0DEMO", "t1": "TG65000", "t2": "-91dBm", "t3": "1.0%",
             "t200": "UNITED STATES", "p1": "picture-0246"},
    "M17": {"t0": "N K0DEMO", "t1": "ALL", "t2": "-82dBm", "t3": "0.0%",
            "t200": "UNITED STATES", "p1": "picture-0246"},
    "POCSAG": {"t0": "RIC: 0244123", "t1": "TEST PAGE 1234 FROM N0CALL ALL STATIONS 73"},
    "Info": {}, "WPSD": {},
}


LIVE_SAMPLE = ["K0DEMO", "SP0DEMO", "N0CALL"]  # live calls shown in the previews
# Calls of real people: never in a sample, for whatever stands beside them is made up.
REAL_CALLS = "K9POP", "SP2EOE", "KF0BBG", "9V1PL", "VA3XYZ", "KR4FOF"


def check_calls(pg):
    """No call of a real person in a caption or a sample, but for the credit on Info. The rain has
    its own pool, CALLSIGNS."""
    captions = [c["txt"] for c in pg.comps if c.get("txt")]
    for txt in [*SAMPLES[pg.name].values(), *LIVE_SAMPLE, *captions]:
        if any(call in txt.upper() for call in REAL_CALLS) and (pg.name, txt) != ("Info", "by K9POP"):
            raise SystemExit("%s: %r has the call of a real person" % (pg.name, txt))


def sample_text(pg, name, tier):
    """The sample shown in text area `name`: a host value, a caption, or a split line."""
    if name in pg.split:
        host, line = pg.split[name]
        count = per_line(tier)
        return SAMPLES[pg.name].get(host, "")[count * line:count * (line + 1)]
    return SAMPLES[pg.name].get(name, pg.get(name)["txt"])


def draw_text(img, c, txt, pal):
    """Glyph ink only, blended with the rain already in `img`."""
    ink = pal[c["color"]]
    for x, y, level in text_ink(c, txt):
        if 0 <= x < c["w"] and 0 <= y < c["h"]:             # the panel clips here too
            at = (c["x"] + x, c["y"] + y)
            back = img.getpixel(at)
            img.putpixel(at, tuple((b * (7 - level) + f * level) // 7
                                   for b, f in zip(back, ink)))


def font_report():
    """The .zi measurements the layout uses, one line per font size."""
    lines = ["font  cell  advance  caps rows  ink rows (ASCII)  cell + 2 PAD"]
    ascii_ink = [chr(code) for code in range(0x21, 0x7F)]
    for size in LADDER:
        font = zi(size)
        lines.append("%4d  %4d  %7d  %4d-%-4d  %7d-%-8d  %11d"
                     % ((size, font.height, font.advance) + font.ink_rows("H")
                        + font.ink_rows(ascii_ink) + (font.height + 2 * PAD,)))
    return "\n".join(lines) + "\n"


def render(pg, windows, tall, pictures, theme="green", tier=MEDIUM, sys0=FIELD_H // 2):
    """One frame as the panel composes it: rain and borders at page load, then a timer
    tick at another scroll offset, in the tick's order. A border the tick painted over
    would be missing, and an area it does not cover would show frozen rain."""
    img = tall.crop((0, 0, SCREEN_W, SCREEN_H))
    d = ImageDraw.Draw(img)
    sample, pal = SAMPLES[pg.name], THEMES[theme]
    for x1, y1, x2, y2, col in pg.borders:
        d.rectangle([x1, y1, x2, y2], outline=pal[col])
    for x1, y, x2, col in pg.lines:
        d.line([x1, y, x2, y], fill=pal[col])

    def rain(x, y, w, h):
        img.paste(tall.crop((x, sys0 + y, x + w, sys0 + y + h)), (x, y))

    for window in windows:
        rain(*window)
    for c in pg.texts:
        rain(c["x"], c["y"], c["w"], c["h"])
        draw_text(img, at_tier(c, tier), sample_text(pg, c["name"], tier), pal)
    for pname, tname, x, y in pg.flags:
        if sample.get(tname):
            img.paste(Image.open(pictures / (sample[pname] + ".png")).convert("RGB"), (x, y))
        else:
            rain(x, y, *FLAG_SIZE)
    pitch = RAIN_CELLS[tier][2]
    for n, (x, top, bottom) in enumerate(pg.lanes()):
        head = (top + bottom) // 2 + 24 * n
        for j, ch in enumerate(reversed(LIVE_SAMPLE[n % len(LIVE_SAMPLE)])):
            y = head - pitch * j
            if top <= y <= bottom - LIVE_ROOM:
                img.paste(pal["bg"], (x, y, x + LIVE_W, y + pitch))
                draw_text(img, dict(x=x, y=y, w=LIVE_W, h=pitch, xcen=0, color=LIVE_COLORS[j],
                                    font="ShareTechMono%d" % LIVE_FONTS[tier]), ch, pal)
    return img


def contact_sheet(images, columns):
    """The images at full size, each below its name, in two rows."""
    cw, ch, lab = SCREEN_W, SCREEN_H, 18
    sheet = Image.new("RGB", (cw * columns, (ch + lab) * 2), P["bg"])
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(TTF_TEXT, 14)
    for i, (name, im) in enumerate(images):
        x, y = (i % columns) * cw, (i // columns) * (ch + lab)
        sheet.paste(im, (x, y + lab))
        d.text((x + 6, y + 2), name, font=font, fill=P["bright"])
    return sheet


# ============================================================================
# PROJECT
# ============================================================================
def write_text(path, text):
    path.write_bytes(text.encode("utf-8"))


def prepare_source():
    if OUT.exists():
        if not (OUT / "app.toml").exists():
            raise SystemExit("%s exists but is not a generated project; not deleting it" % OUT)
        shutil.rmtree(OUT)
    shutil.copytree(BASE, OUT)


def update_app_toml():
    path = OUT / "app.toml"
    app = path.read_text(encoding="utf-8")
    m = re.search(r"^pictures = \[\n(.*?)^\]", app, re.M | re.S)
    ids = re.findall(r'"([^"]+)"', m.group(1))
    if len(ids) != 287:
        raise SystemExit("base has %d pictures, expected 287: ids are positional" % len(ids))
    if ids[BLANK_ID] != BLANK_FLAG:
        raise SystemExit("picture id %d is %s, not the blank flag" % (BLANK_ID, ids[BLANK_ID]))
    ids += [PIC_287] + PIC_RAINS
    assert ids[RAIN_ID] == PIC_RAINS[0]
    block = "pictures = [\n" + "".join('    "%s",\n' % i for i in ids) + "]"
    write_text(path, app[:m.start()] + block + app[m.end():])
    pages = re.findall(r'"([^"]+)"', re.search(r"^pages = \[(.*?)^\]", app, re.M | re.S).group(1))
    if pages != PAGE_ORDER:
        raise SystemExit("unexpected page order in base app.toml: %s" % pages)


def update_program():
    """Declare our variables, starting with green and medium, after the base `int` line."""
    path = OUT / "program.nx"
    src = path.read_bytes().decode("utf-8").replace("\r\n", "\n")
    ints = ["thm=0"] + ["%s=%d" % (var, rgb565(P[key])) for key, var in COLOR_VARS.items()]
    # live calls: pool position, seconds, and the minutes left for each recent call
    live = ["lq=0", "agSec=0"] + ["ag%d=0" % i for i in range(RECENT_SLOTS)]
    sizes = ["siz=%d" % MEDIUM] + ["%s=%d" % item for item in size_vars(MEDIUM)]
    added = "".join("int %s\n" % ",".join(line) for line in (ints, sizes, live))
    src, count = re.subn(r"^int .*\n", lambda m: m.group(0) + added, src, count=1, flags=re.M)
    if count != 1:
        raise SystemExit("program.nx has no int line")
    write_text(path, src)


def check_themes():
    """Every theme has every colour and the same background (the pages' own is fixed)."""
    for name, pal in THEMES.items():
        if set(pal) != set(PALETTE) or len(pal["ramp"]) != len(PALETTE["ramp"]):
            raise SystemExit("theme %s: incomplete palette" % name)
        if pal["bg"] != PALETTE["bg"]:
            raise SystemExit("theme %s: the background must be the same in all themes" % name)


def check_live():
    """The live calls fit the rain's rows, their tables and their EEPROM places."""
    for size, (_, _, row) in zip(LIVE_FONTS, RAIN_CELLS):
        font = zi(size)
        if font.advance > LIVE_W or font.ink_rows("ABCDEFGHIJKLMNOPRSTUVWXYZ0123456789")[1] >= row:
            raise SystemExit("font %d does not fit the rain's cells" % size)
    places = sorted([(LOCAL_ADDR, LOCAL_SLOTS * LOCAL_BYTES), (LOCAL_MARK_ADDR, 4),
                     (EEPROM_ADDR, 4), (SIZE_ADDR, 4), (1024, 0)])
    if any(a + size > b for (a, size), (b, _) in zip(places, places[1:])):
        raise SystemExit("EEPROM places overlap")
    if len(LIVE_COLORS) != CALL_MAX or CALL_MAX + 1 > LOCAL_BYTES:
        raise SystemExit("live calls: the settings do not match each other")


def repainted(pg, windows):
    """Percent of the screen's pixels that one tick paints with rain or a flag. Glyphs and
    live calls come on top of that."""
    pixels = sum(w * h for _, _, w, h in windows) + sum(c["w"] * c["h"] for c in pg.texts)
    pixels += len(pg.flags) * FLAG_SIZE[0] * FLAG_SIZE[1]
    return 100 * pixels / (SCREEN_W * SCREEN_H)


def ram_use(pages):
    """Bytes per page as the Nextion Editor's compile counts them on the K series, with the
    costs in nxwright's memory_costs.toml. {page name: bytes}, global memory included."""
    def up4(n):
        return (n + 3) // 4 * 4

    def cost(c):
        if c["type"] == "hotspot":
            return 0
        return 4 + (up4(c["txt_maxl"] + 1) if c.get("sta") == 1 else 0)

    program = (OUT / "program.nx").read_text(encoding="utf-8")
    ints = sum(line.count(",") + 1 for line in re.findall(r"^int (.*)$", program, re.M))
    shared, own = 4 + 4 * ints, {}
    for pg in pages:
        comps = pg.comps + pg.hotspots
        shared += sum(cost(c) for c in comps if c.get("vscope") == 1)
        own[pg.name] = 16 + up4(len(comps) + 1) + sum(
            cost(c) for c in comps if c.get("vscope") != 1)
    return {name: shared + size for name, size in own.items()}


def check_ram(pages):
    ram = ram_use(pages)
    print("RAM, bytes of %d: %s\n" % (RAM_SIZE, ", ".join("%s %d" % item for item in ram.items())))
    for name, size in ram.items():
        if size > RAM_MOST:
            raise SystemExit("%s: needs %d bytes of RAM, more than %d" % (name, size, RAM_MOST))


def check_flash():
    """The raw size of all pictures (16 bits per pixel) and fonts. The compiled file is
    larger: it also has the pages' code and nxwright's own parts."""
    app = (OUT / "app.toml").read_text(encoding="utf-8")
    size = {}
    for kind in ("pictures", "fonts"):
        found = re.search(r"^%s = \[(.*?)^\]" % kind, app, re.M | re.S).group(1)
        size[kind] = re.findall(r'"([^"]+)"', found)
    total = sum((OUT / "fonts" / (name + ".zi")).stat().st_size for name in size["fonts"])
    for name in size["pictures"]:
        with Image.open(OUT / "pictures" / (name + ".png")) as image:
            total += image.width * image.height * 2
    print("flash: %.2f MB of pictures and fonts, before code; the limit for the .tft is %.1f MB\n"
          % (total / 1e6, TFT_MOST / 1e6))
    if total > TFT_MOST:
        raise SystemExit("pictures and fonts alone do not fit the flash")


def main():
    check_themes()
    check_live()
    pages = build_pages()
    prepare_source()
    update_app_toml()
    update_program()
    pictures = OUT / "pictures"

    talls = {(tier, name): make_rain_picture(pal, tier)          # in the order of the ids
             for tier in range(len(SIZES)) for name, pal in THEMES.items()}
    for pic, image in zip(PIC_RAINS, talls.values()):
        image.save(pictures / (pic + ".png"))
    print("rain: %d pictures of %dx%d, %.1f MB uncompressed\n"
          % (len(talls), SCREEN_W, FIELD_H + SCREEN_H,
             len(talls) * SCREEN_W * (FIELD_H + SCREEN_H) * 2 / 1e6))
    Image.new("RGB", FLAG_SIZE, P["bg"]).save(pictures / (PIC_287 + ".png"))
    check_flash()
    check_ram(pages)

    PREVIEWS.mkdir(exist_ok=True)
    report = font_report()
    write_text(PREVIEWS / "font-metrics.txt", report)
    print(report)
    images = [[] for _ in SIZES]
    for pg in pages:
        toml_path = OUT / "pages" / (pg.name + ".page.toml")
        nx_path = OUT / "pages" / (pg.name + ".nx")
        base_toml = toml_path.read_text(encoding="utf-8")
        windows = pg.windows()
        nx = page_nx(pg, nx_path.read_bytes().decode("utf-8"), windows)
        check_page(pg, base_toml, nx)
        write_text(toml_path, page_toml(pg))
        write_text(nx_path, nx)

        print("%-7s %3d components, per tick: %3d rain copies + %2d texts, %.1f%% of the screen "
              "repainted, live lanes at x=%s"
              % (pg.name, len(pg.comps) + len(pg.hotspots),
                 len(windows) + len(pg.texts) + len(pg.flags), len(pg.texts),
                 repainted(pg, windows), [lane[0] for lane in pg.lanes()]))
        for tier, size_name in enumerate(SIZES):
            img = render(pg, windows, talls[tier, "green"], pictures, tier=tier)
            suffix = "" if tier == MEDIUM else "-" + size_name
            img.save(PREVIEWS / (pg.name + suffix + ".png"))
            images[tier].append((pg.name, img))
            if clipped_fields(pg, tier):
                print("        %s, cut at maximum length: %s"
                      % (size_name, ", ".join(clipped_fields(pg, tier))))
    for tier, size_name in enumerate(SIZES):
        suffix = "" if tier == MEDIUM else "-" + size_name
        contact_sheet(images[tier], 5).save(PREVIEWS / ("all-pages%s.png" % suffix))
    windows = pages[0].windows()
    contact_sheet([(name.upper(), render(pages[0], windows, talls[MEDIUM, name], pictures, name))
                   for name in THEMES], (len(THEMES) + 1) // 2).save(PREVIEWS / "MMDVM-colors.png")
    print("wrote %s and %s" % (OUT, PREVIEWS))


if __name__ == "__main__":
    main()
