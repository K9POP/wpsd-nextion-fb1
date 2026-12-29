"""The panel's own fonts (.zi): text measured and drawn exactly as on the glass.

A .zi font of height 24 is not a 24 px typeface: ascender and descender share the 24 px, so
the letters are about 25 % (Roboto Mono) to 30 % (Jost) smaller than Pillow draws the same
TTF at size 24.  Previews and fit checks therefore use the .zi bitmaps, never the TTF.

Rules of the panel used here (nxwright, drawing/text_pictures.py):
  - a line wider than its box starts at the left edge, a block taller than it at the top;
    the box cuts the rest;
  - centring rounds down;
  - `isbr` wraps before the first character that does not fit, inside a word or not;
  - a character the font lacks is drawn as its first one, the space.
Format of the files: nxwright, project/zi_font.py.
"""
import struct

UTF8 = 24           # encoding number in the header; the other fonts have one byte a character
ENTRY = struct.Struct("<HBBBHBH")       # code, advance, overhangs, place (low, high), length
ROTATIONS = {0x0A: 0, 0x0B: 90, 0x0C: 180, 0x0D: 270}


class ZiFont:
    def __init__(self, path):
        with open(path, "rb") as fh:
            self.data = data = fh.read()
        if len(data) < 44 or data[0] != 4 or data[16] != 6 or data[33] or data[3] not in ROTATIONS:
            raise SystemExit(f"{path}: not a version 6 .zi font this script can read")
        self.height = data[7]
        self.utf8 = data[4] == UTF8
        self.rotation = ROTATIONS[data[3]]
        self.table = 44 + data[17]
        self.entries = {}
        for i in range(struct.unpack_from("<I", data, 36)[0]):
            entry = ENTRY.unpack_from(data, self.table + i * ENTRY.size)
            self.entries[entry[0]] = entry[1:]
        self.glyphs = {}

    def codes(self, txt):
        return [ord(ch) for ch in txt] if self.utf8 else list(txt.encode("latin-1", "replace"))

    def glyph(self, code):
        """(advance, [(x, y, coverage 1..7)]), x counted from the pen."""
        if code not in self.entries:
            code = 0x20
        if code not in self.glyphs:
            advance, left, right, low, high, length = self.entries[code]
            start = self.table + (low | high << 16)
            pixels = self._pixels(self.data[start:start + length])
            w, h = advance + left + right, self.height
            if len(pixels) != w * h:
                raise SystemExit(f"glyph {code}: {len(pixels)} px, expected {w}x{h}")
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
            self.glyphs[code] = (advance, ink)
        return self.glyphs[code]

    @staticmethod
    def _pixels(stream):
        eight_levels, out = stream[:1] == b"\x03", []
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

    def width(self, txt):
        return sum(self.glyph(code)[0] for code in self.codes(txt))

    def ink_bottom(self, txt):
        """Last row of the font cell with ink, -1 if there is none."""
        return max((y for code in self.codes(txt) for _, y, _ in self.glyph(code)[1]), default=-1)

    def wrap(self, txt, width):
        lines, line, used = [], "", 0
        for ch in txt:
            advance = self.width(ch)
            if line and used + advance > width:
                lines.append(line)
                line, used = "", 0
            line += ch
            used += advance
        return lines + [line]


def start(align, room, size):
    """Where a block begins in its box for xcen / ycen 0, 1, 2."""
    return max(0, (0, (room - size) // 2, room - size)[align])


def draw(im, font, c, txt):
    """Paint text component `c` with `txt`: its opaque box, then the text cut to the box."""
    box, ink = (tuple(int(c[k][i:i + 2], 16) for i in (1, 3, 5)) for k in ("bco", "pco"))
    im.paste(box, (c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"]))
    lines = font.wrap(txt, c["w"]) if c.get("isbr") else [txt]
    left = start(c.get("xcen", 0), c["w"], max(font.width(line) for line in lines))
    top = start(c.get("ycen", 1), c["h"], len(lines) * font.height)
    px = im.load()
    for n, line in enumerate(lines):
        pen = left
        for code in font.codes(line):
            advance, dots = font.glyph(code)
            for x, y, level in dots:
                x, y = pen + x, top + n * font.height + y
                if 0 <= x < c["w"] and 0 <= y < c["h"]:
                    at = (c["x"] + x, c["y"] + y)
                    px[at] = tuple((b * (7 - level) + f * level) // 7 for b, f in zip(px[at], ink))
            pen += advance
