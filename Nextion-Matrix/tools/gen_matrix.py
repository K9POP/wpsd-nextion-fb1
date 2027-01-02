#!/usr/bin/env python3
"""MATRIX theme generator: base-src35/ -> source/ (nxwright project) + previews/*.png

    python3 gen_matrix.py

Deterministic and re-runnable: source/ is rebuilt from base-src35/ on every run.
Needs Python 3.8+ and Pillow. See NOTES.md for the design decisions and risks.
"""
import json
import random
import re
import shutil
import struct
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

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
THEMES = {"green": PALETTE}
THEME = "green"
P = THEMES[THEME]

# ----------------------------------------------------------------------------
# TODO (future - deliberately NOT implemented): theme switching
#   1. add more palettes to THEMES (same keys);
#   2. emit one rain picture per palette and append them to app.toml;
#   3. add a touch button that cycles a global theme number, then sets p0.pic
#      (the scroll code already reads its picture from p0.pic), every text .pco,
#      and re-issues the `draw` border commands with the new colour.
# ----------------------------------------------------------------------------

# ============================================================================
# CALLSIGNS IN THE RAIN
# ============================================================================
CALLSIGNS = ["K9POP", "K9POP", "W1AW", "K5ABC", "N0CALL"]  # K9POP must ALWAYS be in the pool
OWNER_CALL = "K9POP"  # the hotspot's own call (from config); always in the pool too

# ============================================================================
# SCROLL
# ============================================================================
RAIN_TIM = 60     # ms per tick (Nextion timers do not go below 50)
RAIN_STEP = 4     # px per tick: 4 px / 60 ms = 67 px/s, the approved mock speed
RAIN_SEED = 7     # seed of the approved idle page
FIELD_H = 1280    # one seamless cycle
SCREEN_W, SCREEN_H = 480, 320

# ============================================================================
# PATHS / IDS
# ============================================================================
HERE = Path(__file__).resolve().parent
BASE = HERE / "base-src35"
OUT = HERE / "source"
PREVIEWS = HERE / "previews"
TTF_TEXT = "/home/zacquel/builds/themes/fonts/ShareTechMono.ttf"
TTF_KANA = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

PAGE_ORDER = ["MMDVM", "DStar", "DMR", "YSF", "P25", "NXDN", "POCSAG", "M17", "Info", "WPSD"]
BLANK_FLAG = "picture-0019"
# The flag code contains a literal `p1.pic=287`, an id the base project does not
# have. Id 287 is therefore a blank flag-sized picture, and the rain comes after it.
PIC_287 = "picture-0287"
PIC_RAIN = "picture-0288"
FLAG_SIZE = (72, 50)

# Baseline components intentionally not carried over: a decorative logo, no host data.
DROPPED = {"M17": {"p2"}}


def hexcol(key):
    return "#%02X%02X%02X" % P[key]


def rgb565(key):
    r, g, b = P[key]
    return (r >> 3) << 11 | (g >> 2) << 5 | b >> 3


# ============================================================================
# PANEL FONTS: the real .zi bitmaps (format: nxwright project/zi_font.py)
# ============================================================================
PAD = 1   # clear px kept around the glyph cell on every side of a text component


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


def text_w(chars, size):
    """Component width for `chars` characters (monospaced), PAD on both sides."""
    return chars * zi(size).advance + 2 * PAD


def aligned(mode, room, size):
    """Start of a block in its component for xcen/ycen 0, 1, 2. A block larger than
    the component starts at 0, so the panel cuts its far end."""
    return max(0, {0: 0, 1: (room - size) // 2, 2: room - size}[mode])


def text_rows(c, txt):
    """Text as rows of glyphs, wrapped per character with isbr, like the panel."""
    font = zi(font_size(c))
    rows = [[]]
    used = 0
    for code in txt.encode("latin-1"):
        g = font.glyph(code)
        if c.get("isbr") and rows[-1] and used + g[0] > c["w"]:
            rows.append([])
            used = 0
        rows[-1].append(g)
        used += g[0]
    return rows


def text_block(c, txt):
    """(width, height) of the glyph cells of `txt` in component `c`."""
    rows = text_rows(c, txt)
    return max(sum(g[0] for g in row) for row in rows), len(rows) * zi(font_size(c)).height


def text_ink(c, txt):
    """Inked pixels (x, y, coverage) relative to the component, NOT clipped."""
    font = zi(font_size(c))
    bw, bh = text_block(c, txt)
    left, top = aligned(c["xcen"], c["w"], bw), aligned(c.get("ycen", 1), c["h"], bh)
    for i, row in enumerate(text_rows(c, txt)):
        pen = left
        for advance, _, ink in row:
            for x, y, level in ink:
                yield pen + x, top + i * font.height + y, level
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


def make_rain_field(colw=8, rowh=12):
    """Cyclic 480x1280 field."""
    img = Image.new("RGB", (SCREEN_W, FIELD_H), P["bg"])
    d = ImageDraw.Draw(img)
    rnd = random.Random(RAIN_SEED)
    font = ImageFont.truetype(TTF_KANA, 10)
    kana = [chr(c) for c in range(0xFF66, 0xFF9D) if c != 0xFF70]
    latin = "0123456789ABCDEFGHJKMNPQRSTUVWXYZ"
    ramp = P["ramp"]
    cols = SCREEN_W // colw

    def glyph(x, y, ch, fill):
        d.text((x, y), ch, font=font, fill=fill)
        if y + 20 > FIELD_H:      # glyph cut by the bottom edge: finish it at the top
            d.text((x, y - FIELD_H), ch, font=font, fill=fill)

    for c in range(cols):
        for _ in range(FIELD_H // SCREEN_H):
            head = rnd.randint(0, FIELD_H)
            length = rnd.randint(5, 26)
            dimc = rnd.choice([1.0, 1.0, 0.8, 0.65])
            for k in range(length):
                y = (head - k * rowh) % FIELD_H
                ch = rnd.choice(kana if rnd.random() < 0.55 else latin)
                col = ramp[min(k, len(ramp) - 1)]
                glyph(c * colw, y, ch, tuple(int(v * dimc) for v in col))
    for word in rain_words():
        col = rnd.randrange(cols)
        y0 = rnd.randrange(FIELD_H)
        for i, ch in enumerate(word):
            glyph(col * colw, (y0 + i * rowh) % FIELD_H, ch, ramp[min(i, 4)])

    # faint CRT scanlines, every 3rd row
    lines = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lines)
    for y in range(0, FIELD_H, 3):
        ld.line([(0, y), (SCREEN_W, y)], fill=(0, 0, 0, 46))
    return Image.alpha_composite(img.convert("RGBA"), lines).convert("RGB")


def make_rain_picture():
    """480x1600: the field, then its first screen again, so any window is seamless."""
    field = make_rain_field()
    tall = Image.new("RGB", (SCREEN_W, FIELD_H + SCREEN_H), P["bg"])
    tall.paste(field, (0, 0))
    tall.paste(field.crop((0, 0, SCREEN_W, SCREEN_H)), (0, FIELD_H))
    return tall


# ============================================================================
# PAGE MODEL
# ============================================================================
class Page:
    def __init__(self, name):
        self.name = name
        self.comps = []      # components in z-order (hotspots are emitted last)
        self.hotspots = []
        self.borders = []    # (x1, y1, x2, y2, colour key), 1 px hollow rectangles
        self.lines = []      # (x1, y, x2, colour key), 1 px horizontal lines
        self.flags = []      # (picture component, country text component)
        self.captions = []   # (caption component, host field beside it)
        self.load = []       # extra code for the page load event
        self.comps.append(dict(name="p0", type="picture", x=0, y=0,
                               w=SCREEN_W, h=SCREEN_H, pic=PIC_RAIN))

    # --- components ---------------------------------------------------------
    def text(self, name, x, y, w, size, color, txt="", maxl=None, xcen=0, h=None, **extra):
        """`y` is the top of the designed line, `size` px tall. The component is the
        font's full glyph cell plus PAD above and below, centred on that line. An
        explicit `h` (multi-line text) is used as given, from `y`."""
        if h is None:
            h = zi(size).height + 2 * PAD
            y -= (h - size) // 2
        self.comps.append(dict(
            name=name, type="text", x=x, y=y, w=w, h=h,
            font="ShareTechMono%d" % size, bco=hexcol("bg"), pco=hexcol(color),
            xcen=xcen, txt=txt, txt_maxl=maxl or max(1, len(txt)), **extra))

    def label(self, name, x, y, txt, size, color="label"):
        """Static caption on a tight black patch."""
        self.text(name, x, y, text_w(len(txt), size), size, color, txt, xcen=1)

    def box(self, name, x, top, caption, size, field=None, line="mid"):
        """'>CAPTION' in a border-only box, beside host field `field`; returns the
        right edge. The box is the text component plus the 1 px border."""
        txt = ">" + caption
        w, h = text_w(len(txt), size), zi(size).height + 2 * PAD
        self.text(name, x + 6, top + 1, w, size, "bright", txt, xcen=1, h=h)
        self.borders.append((x, top, x + w + 12, top + h + 1, line))
        if field:
            self.captions.append((name, field))
        return x + w + 12

    def centred(self, name, x1, y1, x2, y2, txt, size, line, color="bright"):
        """Border-only rectangle with a centred caption."""
        w, h = text_w(len(txt), size), zi(size).height + 2 * PAD
        self.text(name, x1 + (x2 - x1 + 1 - w) // 2, y1 + (y2 - y1 + 1 - h) // 2,
                  w, size, color, txt, xcen=1, h=h)
        self.borders.append((x1, y1, x2, y2, line))

    def button(self, name, caption_name, x, y, w, h, caption):
        """See-through button: border + caption + invisible touch area."""
        self.centred(caption_name, x, y, x + w, y + h, "> " + caption, 20, "bright")
        self.hotspots.append(dict(name=name, type="hotspot", x=x, y=y, w=w + 1, h=h + 1))

    def flag(self, pname, tname, x, y):
        self.comps.append(dict(name=pname, type="picture", x=x, y=y,
                               w=FLAG_SIZE[0], h=FLAG_SIZE[1], pic=BLANK_FLAG))
        self.flags.append((pname, tname))

    def timer(self, name, **attrs):
        self.comps.append(dict(name=name, type="timer", **attrs))

    def string(self, name, maxl, **attrs):
        self.comps.append(dict(name=name, type="variable", **attrs,
                               sta=1, txt="", txt_maxl=maxl))

    # --- geometry -----------------------------------------------------------
    def get(self, name):
        return next(c for c in self.comps + self.hotspots if c["name"] == name)

    def opaque(self):
        """Everything the rain must not paint over, as (what, x, y, w, h)."""
        out = [(c["name"], c["x"], c["y"], c["w"], c["h"]) for c in self.comps
               if c["type"] == "text" or (c["type"] == "picture" and c["name"] != "p0")]
        for i, (x1, y1, x2, y2, _) in enumerate(self.borders):
            w, h = x2 - x1 + 1, y2 - y1 + 1
            out += [("border%d-top" % i, x1, y1, w, 1), ("border%d-bottom" % i, x1, y2, w, 1),
                    ("border%d-left" % i, x1, y1 + 1, 1, h - 2),
                    ("border%d-right" % i, x2, y1 + 1, 1, h - 2)]
        for i, (x1, y, x2, _) in enumerate(self.lines):
            out.append(("line%d" % i, x1, y, x2 - x1 + 1, 1))
        return out

    def windows(self):
        """Free screen area as disjoint rectangles, plus an exact-cover check."""
        grid = [bytearray(SCREEN_W) for _ in range(SCREEN_H)]
        for what, x, y, w, h in self.opaque():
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
# LAYOUT (geometry from mockup2.page_mmdvm / pages2.py)
# ============================================================================
RIGHT = 472   # right margin


def value(pg, name, x, y, chars, size, color="bright", maxl=None):
    """Host value sized for `chars` characters, clamped to the right margin."""
    pg.text(name, x, y, min(text_w(chars, size), RIGHT - x), size, color, maxl=maxl or chars)


def page_mmdvm():
    pg = Page("MMDVM")
    pg.label("h0", 8, 2, "MMDVM", 20)
    w = text_w(20, 20)                                     # "%x %X": up to 20 characters
    pg.text("t2", RIGHT - w, 2, w, 20, "bright", maxl=20, xcen=2)
    value(pg, "t0", 8, 25, 16, 36, "focal", maxl=30)
    value(pg, "t1", 8, 64, 21, 28, maxl=35)

    x2 = pg.box("t201", 8, 99, "RX", 20, "t30")
    pg.text("t30", x2 + 8, 95, 244 - (x2 + 8), 32, "bright", maxl=15)
    x2 = pg.box("t200", 246, 99, "TX", 20, "t32")
    pg.text("t32", x2 + 8, 95, RIGHT - (x2 + 8), 32, "bright", maxl=15)

    for i, mode in enumerate(["DMR", "D-STAR", "YSF", "P25", "NXDN", "POCSAG", "M17"]):
        tx = 8 + i * 66
        pg.centred("m%d" % i, tx, 138, tx + 63, 164, mode, 16, "mid")

    left = [("l0", "CALL", "t4", 10), ("l1", "DMR ID", "t5", 10),
            ("l2", "QTH", "t31", 35), ("l3", "IP", "t3", 35)]
    right = [("t202", "TEMP", "t20", 20), ("l4", "CPU", "t21", 20),
             ("l5", "LOAD", "t22", 20), ("l6", "DISK", "t23", 20)]
    for i in range(4):
        y = 170 + 26 * i
        cap, txt, field, maxl = left[i]
        pg.label(cap, 8, y, txt, 20)
        pg.text(field, 80, y, 246 - 80, 20, "bright", maxl=maxl)
        pg.captions.append((cap, field))
        cap, txt, field, maxl = right[i]
        pg.label(cap, 252, y, txt, 20)
        pg.text(field, 304, y, RIGHT - 304, 20, "bright", maxl=maxl)
        pg.captions.append((cap, field))

    pg.button("b0", "t203", 8, 276, 165, 30, "POWER OFF")
    pg.button("b1", "t204", 180, 276, 135, 30, "RESTART")
    pg.button("b2", "t205", 322, 276, 150, 30, "INFO")

    # global variables of the baseline page
    pg.comps.append(dict(name="screenLayout", type="variable", vscope=1, val=3))
    pg.comps.append(dict(name="status", type="variable", vscope=1))
    for i in range(9):
        pg.string("va%d" % i, 30, vscope=1)
    return pg


def page_mode(name, title, rows):
    """rows: (caption component, caption, host field, characters)"""
    pg = Page(name)
    pg.label("h0", 8, 2, title, 20)
    pg.text("t0", 8, 25, 388, 36, "focal", maxl=35)
    pg.flag("p1", "t200", 400, 22)
    value(pg, "t200", 8, 64, 30, 20, "label")
    for i, (cap, caption, field, chars) in enumerate(rows):
        y = 95 + 46 * i
        x2 = pg.box(cap, 8, y + 2, caption, 20, field)
        value(pg, field, x2 + 10, y, chars, 28)
    pg.string("tolets0", 10)
    pg.timer("FLAGCODE")
    return pg


def page_dmr():
    pg = Page("DMR")
    pg.label("h0", 8, 2, "DMR", 20)
    slots = [
        # top, slot caption, source, alias, TG cap, TG, TG name, SIG cap, RSSI, BER cap, BER, flag, country
        # alias: the host writes that of slot 1 to t8, of slot 2 to t9 (Nextion.cpp, writeDMRTAInt)
        (24, "TS1", "t300", "t0", "t8", "t301", "t1", "t10", "t302", "t4", "t303", "t6", "p1", "t200"),
        (170, "TS2", "t304", "t2", "t9", "t305", "t3", "t11", "t306", "t5", "t307", "t7", "p2", "t202"),
    ]
    for (b, slot, c_ts, src, alias, c_tg, tg, tgname, c_sig, rssi, c_ber, ber, flag, country) in slots:
        pg.label(c_ts, 8, b + 6, slot, 20)
        pg.text(src, 56, b + 1, 336, 28, "focal", maxl=35)
        pg.flag(flag, country, 400, b)
        pg.text(alias, 8, b + 32, 388, 18, "soft", maxl=40)
        x2 = pg.box(c_tg, 8, b + 57, "DEST", 20, tg)       # host sends "TG<n>"
        value(pg, tg, x2 + 10, b + 57, 12, 24, maxl=16)
        pg.text(tgname, 250, b + 60, RIGHT - 250, 18, "label", maxl=30)
        x2 = pg.box(c_sig, 8, b + 86, "SIG", 20, rssi)
        value(pg, rssi, x2 + 10, b + 86, 10, 24)
        pg.label(c_ber, 254, b + 86, "BER", 24, "soft")
        value(pg, ber, 300, b + 86, 7, 24, "soft", maxl=10)
        pg.captions.append((c_ber, ber))
        value(pg, country, 56, b + 115, 30, 20, "label")
    pg.lines.append((8, 164, 472, "dim"))
    pg.string("tolets0", 10)
    pg.string("tolets2", 10)
    pg.timer("TS1_FLAGCODE")
    pg.timer("TS2_FLAGCODE")
    # the baseline load event only clears t0..t7
    pg.load += ['t%d.txt=""' % i for i in (8, 9, 10, 11)]
    return pg


def page_pocsag():
    pg = Page("POCSAG")
    pg.label("t200", 8, 2, "POCSAG", 20)
    value(pg, "t0", 8, 25, 18, 32, "focal", maxl=24)       # host sends "RIC: <n>"
    pg.label("t201", 8, 70, "MESSAGE", 20)
    pg.text("t1", 8, 98, 464, 24, "bright", maxl=200, h=170, ycen=0, isbr=1)
    return pg


def page_info():
    pg = Page("Info")
    pg.label("h0", 8, 2, "INFO", 20)
    lines = [
        (30, "WPSD NEXTION THEME - MATRIX", 24, "bright"),
        (62, "10 PAGES - NX4832K035 - SCREENLAYOUT=3", 20, "label"),
        (102, "PAGES: MMDVM  D-STAR  DMR  YSF  P25  NXDN", 20, "label"),
        (128, "POCSAG  M17  INFO  WPSD", 20, "label"),
        (168, "LIVE DATA FROM WPSD", 20, "label"),
    ]
    for i, (y, txt, size, color) in enumerate(lines):
        pg.label("i%d" % i, 8, y, txt, size, color)
    pg.button("b0", "t200", 322, 276, 150, 30, "HOME")
    return pg


def page_wpsd():
    pg = Page("WPSD")
    w = text_w(4, 36)                                      # mock: 44 px, largest font is 36
    pg.text("h0", (SCREEN_W - w) // 2, 142, w, 36, "mid", "WPSD", xcen=1)
    return pg


def build_pages():
    # Captions must not repeat the host's own prefix: "via <ref>", "DG-ID <n>",
    # "at <node>", "TG<n>" (check_captions).
    short = [("t201", "DEST", "t1", 20), ("t202", "RSSI", "t2", 10), ("t203", "BER", "t3", 10)]
    pages = [
        page_mmdvm(),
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
        page_info(),
        page_wpsd(),
    ]
    assert [p.name for p in pages] == PAGE_ORDER
    for pg in pages:
        pg.timer("tmRain", tim=RAIN_TIM, en=1)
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
def rain_code(pg, windows):
    """Repaint only the free areas from the tall picture, window moving upwards
    through the picture = rain falling. p0.pic is the picture id."""
    code = ["sys0-=%d" % RAIN_STEP,
            "if(sys0<0)", "{", "  sys0+=%d" % FIELD_H, "}"]
    last_y = None
    for x, y, w, h in windows:
        if y != last_y:
            code.append("sys1=sys0+%d" % y)
            last_y = y
        code.append("xpic %d,%d,%d,%d,%d,sys1,p0.pic" % (x, y, w, h, x))
    for pname, tname in pg.flags:       # no country shown: let the rain fill the flag area
        c = pg.get(pname)
        code += ['if(%s.txt=="")' % tname, "{",
                 "  sys1=sys0+%d" % c["y"],
                 "  xpic %d,%d,%d,%d,%d,sys1,p0.pic" % (c["x"], c["y"], c["w"], c["h"], c["x"]),
                 "}"]
    return code


def border_code(pg):
    code = ["draw %d,%d,%d,%d,%d" % (x1, y1, x2, y2, rgb565(c))
            for x1, y1, x2, y2, c in pg.borders]
    code += ["line %d,%d,%d,%d,%d" % (x1, y, x2, y, rgb565(c)) for x1, y, x2, c in pg.lines]
    return code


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
    if re.search(r"\bsys[01]\b", src):
        raise SystemExit("%s: base code already uses sys0/sys1, the scroll needs them" % pg.name)
    # p0 paints picture rows 0..319 on page load; sys0=0 is that same window
    src = add_event(src, pg.name + ".load", ["sys0=0"] + pg.load)
    src = add_event(src, pg.name + ".loadend", border_code(pg))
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


def check_page(pg, base_toml, nx, fonts):
    names = [c["name"] for c in pg.comps + pg.hotspots]
    dup = {n for n in names if names.count(n) > 1}
    if dup:
        raise SystemExit("%s: duplicate component names %s" % (pg.name, sorted(dup)))
    need = set(component_names(base_toml)) - DROPPED.get(pg.name, set())
    need |= set(HOST_FIELDS[pg.name].split())
    if need - set(names):
        raise SystemExit("%s: missing components %s" % (pg.name, sorted(need - set(names))))
    for c in pg.comps:
        if c["type"] != "text":
            continue
        if c["font"] not in fonts:
            raise SystemExit("%s.%s: font %s is not in app.toml" % (pg.name, c["name"], c["font"]))
        if c["txt"] and text_w(len(c["txt"]), font_size(c)) > c["w"]:
            raise SystemExit("%s.%s: caption does not fit" % (pg.name, c["name"]))
    check_glyphs(pg)
    check_captions(pg)
    check_calls(pg)
    events = re.findall(r"^on ([^:\n]+):", nx, re.M)
    if len(events) != len(set(events)):
        raise SystemExit("%s: an event is defined twice" % pg.name)
    for ev in events:
        if ev.split(".")[0] not in names + [pg.name]:
            raise SystemExit("%s: event %s has no component" % (pg.name, ev))


def check_glyphs(pg):
    """No glyph box may exceed its component box: the panel cuts what does.
    Checked for every text component, its own caption, and its sample host value."""
    for c in pg.comps:
        if c["type"] != "text":
            continue
        for txt in (c["txt"], SAMPLES[pg.name].get(c["name"], "")):
            bw, bh = text_block(c, txt)        # one full cell even when the text is empty
            if bw > c["w"] or bh > c["h"]:
                raise SystemExit("%s.%s: glyph box %dx%d exceeds component %dx%d (%r)"
                                 % (pg.name, c["name"], bw, bh, c["w"], c["h"], txt))
        # captions are ours: not even an overhanging glyph pixel may be cut
        if any(not (0 <= x < c["w"] and 0 <= y < c["h"]) for x, y, _ in text_ink(c, c["txt"])):
            raise SystemExit("%s.%s: a glyph pixel falls outside the component"
                             % (pg.name, c["name"]))


def check_captions(pg):
    """A caption must not repeat the prefix the host sends (">TG TG3100")."""
    for cap, field in pg.captions:
        word = pg.get(cap)["txt"].lstrip("> ").upper()
        if SAMPLES[pg.name].get(field, "").upper().startswith(word):
            raise SystemExit("%s.%s: caption %r repeats the host text of %s"
                             % (pg.name, cap, word, field))


# ============================================================================
# PREVIEWS (text drawn from the .zi bitmaps, clipped to the component)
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
# Calls of real people: never in a sample, for whatever stands beside them is made up.
REAL_CALLS = "K9POP", "SP2EOE", "KF0BBG", "9V1PL", "VA3XYZ", "KR4FOF"


def check_calls(pg):
    """No call of a real person in a caption or a sample. The rain has its own pool, CALLSIGNS."""
    for txt in [*SAMPLES[pg.name].values(), *(c["txt"] for c in pg.comps if c.get("txt"))]:
        if any(call in txt.upper() for call in REAL_CALLS):
            raise SystemExit("%s: %r has the call of a real person" % (pg.name, txt))


def draw_text(img, c, txt):
    back, ink = ImageColor.getrgb(c["bco"]), ImageColor.getrgb(c["pco"])
    shades = [tuple((b * (7 - v) + f * v) // 7 for b, f in zip(back, ink)) for v in range(8)]
    cell = Image.new("RGB", (c["w"], c["h"]), back)
    for x, y, level in text_ink(c, txt):
        if 0 <= x < c["w"] and 0 <= y < c["h"]:             # the panel clips here too
            cell.putpixel((x, y), shades[level])
    img.paste(cell, (c["x"], c["y"]))


def font_report():
    """The .zi measurements the layout uses, one line per font size."""
    lines = ["font  cell  advance  caps rows  ink rows (ASCII)  component h"]
    ascii_ink = [chr(code) for code in range(0x21, 0x7F)]
    for size in (16, 18, 20, 24, 28, 32, 36):
        font = zi(size)
        lines.append("%4d  %4d  %7d  %4d-%-4d  %7d-%-8d  %11d"
                     % ((size, font.height, font.advance) + font.ink_rows("H")
                        + font.ink_rows(ascii_ink) + (font.height + 2 * PAD,)))
    return "\n".join(lines) + "\n"


def render(pg, windows, tall, pictures, sys0=FIELD_H // 2):
    """One frame as the panel composes it: page load first, then a timer tick at
    another scroll offset. An area no window covers would show as frozen rain."""
    img = tall.crop((0, 0, SCREEN_W, SCREEN_H))
    d = ImageDraw.Draw(img)
    sample = SAMPLES[pg.name]
    for c in pg.comps:
        if c["type"] == "picture" and c["name"] != "p0":
            pic = Image.open(pictures / (sample.get(c["name"], c["pic"]) + ".png")).convert("RGB")
            img.paste(pic.crop((0, 0, c["w"], c["h"])), (c["x"], c["y"]))
        elif c["type"] == "text":
            draw_text(img, c, sample.get(c["name"], c["txt"]))
    for x1, y1, x2, y2, col in pg.borders:
        d.rectangle([x1, y1, x2, y2], outline=P[col])
    for x1, y, x2, col in pg.lines:
        d.line([x1, y, x2, y], fill=P[col])
    paint = list(windows)
    for pname, tname in pg.flags:
        if not sample.get(tname):
            c = pg.get(pname)
            paint.append((c["x"], c["y"], c["w"], c["h"]))
    for x, y, w, h in paint:
        img.paste(tall.crop((x, sys0 + y, x + w, sys0 + y + h)), (x, y))
    return img


def contact_sheet(images):
    cw, ch, lab = SCREEN_W // 2, SCREEN_H // 2, 18
    sheet = Image.new("RGB", (cw * 5, (ch + lab) * 2), P["bg"])
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(TTF_TEXT, 14)
    for i, (name, im) in enumerate(images):
        x, y = (i % 5) * cw, (i // 5) * (ch + lab)
        sheet.paste(im.resize((cw, ch), Image.LANCZOS), (x, y + lab))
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
    ids += [PIC_287, PIC_RAIN]
    block = "pictures = [\n" + "".join('    "%s",\n' % i for i in ids) + "]"
    write_text(path, app[:m.start()] + block + app[m.end():])
    pages = re.findall(r'"([^"]+)"', re.search(r"^pages = \[(.*?)^\]", app, re.M | re.S).group(1))
    if pages != PAGE_ORDER:
        raise SystemExit("unexpected page order in base app.toml: %s" % pages)
    return re.findall(r'"([^"]+)"', re.search(r"^fonts = \[(.*?)^\]", app, re.M | re.S).group(1))


def main():
    pages = build_pages()
    prepare_source()
    fonts = update_app_toml()
    pictures = OUT / "pictures"

    tall = make_rain_picture()
    tall.save(pictures / (PIC_RAIN + ".png"))
    Image.new("RGB", FLAG_SIZE, P["bg"]).save(pictures / (PIC_287 + ".png"))

    PREVIEWS.mkdir(exist_ok=True)
    report = font_report()
    write_text(PREVIEWS / "font-metrics.txt", report)
    print(report)
    images = []
    for pg in pages:
        toml_path = OUT / "pages" / (pg.name + ".page.toml")
        nx_path = OUT / "pages" / (pg.name + ".nx")
        base_toml = toml_path.read_text(encoding="utf-8")
        windows = pg.windows()
        nx = page_nx(pg, nx_path.read_bytes().decode("utf-8"), windows)
        check_page(pg, base_toml, nx, fonts)
        write_text(toml_path, page_toml(pg))
        write_text(nx_path, nx)

        img = render(pg, windows, tall, pictures)
        img.save(PREVIEWS / (pg.name + ".png"))
        images.append((pg.name, img))
        area = sum(w * h for _, _, w, h in windows)
        print("%-7s %3d components, %3d rain windows, %2d%% of the screen repainted per tick"
              % (pg.name, len(pg.comps) + len(pg.hotspots), len(windows),
                 100 * area // (SCREEN_W * SCREEN_H)))
    contact_sheet(images).save(PREVIEWS / "all-pages.png")
    print("wrote %s and %s" % (OUT, PREVIEWS))


if __name__ == "__main__":
    main()
