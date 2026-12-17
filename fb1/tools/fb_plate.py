#!/usr/bin/env python3
"""fb theme, design pass 1: MMDVM (page 0) plate + component layout.

Renders the 480x320 background plate for the MMDVM idle page in the style of
ref-fb.jpg (navy/black, blue MMDVM logo, green RX / red TX frames, mode tiles,
Station + System Status panels, footer), and writes the matching component
layout JSON (x/y/w/h/pco/bco/font per live field).

Every live text box sits on a flat colour exactly equal to its bco, so the
Nextion's own box fill is invisible. All palette colours are exact RGB565
values (R,B multiple of 8, G multiple of 4) so nothing shifts after conversion.

Usage:  python3 fb_plate.py            -> writes out/ + fb_mmdvm_layout.json
Outputs (all under this folder):
  out/MMDVM-plate.png    480x320 background (for p0 / picture-0000)
  out/MMDVM-preview.png  plate + sample host text drawn in the boxes
  out/btn-b0.png .. btn-b2.png  36x36 button icons on the footer colour
  fb_mmdvm_layout.json   component layout
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FONTS = os.path.expanduser("~/builds/themes/fonts")
W, H, S = 480, 320, 3          # canvas, supersample factor

# ----------------------------------------------------------------- palette --
P = {
    "bg":        "#000818",   # page background (near-black navy)
    "bar":       "#001030",   # top bar / clock well surround
    "well":      "#000818",   # clock well
    "line":      "#1850A8",   # panel/bar rule lines
    "blue":      "#2080F8",   # accent blue (DMR tile, header text)
    "logo":      "#3890F8",
    "cyan":      "#40B8F8",   # panel titles
    "rx":        "#20E040",   # RX frame green
    "rx_fill":   "#001808",
    "tx":        "#F83030",   # TX frame red
    "tx_fill":   "#200000",
    "panel":     "#000C28",   # Station / System panels + footer
    "panel_hd":  "#002058",   # panel title strip
    "label":     "#88A8D0",   # row captions
    "white":     "#F8FCF8",
    "yellow":    "#F8F800",
    "amber":     "#F8C000",
    "green":     "#40F840",
    "grey":      "#506078",
    "tile":      "#101828",
}


def rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def is565(c):
    r, g, b = rgb(c)
    return r % 8 == 0 and g % 4 == 0 and b % 8 == 0


# ------------------------------------------------------------------ layout --
# font ids -> px height (app.toml fonts; same mapping wpsd4_build.py uses)
FONTMAP = {"font-00": ("Jost", 16), "font-01": ("Jost", 24), "font-02": ("Jost", 32),
           "font-03": ("Jost", 40), "font-04": ("RM", 16), "font-05": ("RM", 24),
           "font-06": ("RM", 32), "font-07": ("RM", 40)}


def C(x, y, w, h, font, pco, bco, xcen=0, **extra):
    d = dict(x=x, y=y, w=w, h=h, font=font, pco=P[pco], bco=P[bco], xcen=xcen)
    d.update(extra)
    return d


# geometry shared by plate and layout
RXP = (2, 47, 192, 89)          # x, y, w, h  RX panel
TXP = (286, 47, 192, 89)        # TX panel
STP = (2, 171, 236, 109)        # (pass-1 Station panel, unused)
STP2 = (2, 171, 476, 109)       # STATUS panel (full width)
SYP = (242, 171, 236, 109)      # (pass-1 System panel, unused)
FOOT_Y = 282
ST_ROWS = [192, 222, 252]       # STATUS panel rows (h 26): LOCATION / IP / CPU TEMP
ST_ROWS_OLD = []

LAYOUT = {
    # top bar (centre is static HOTSPOT art; t4 moved to the TX panel)
    "t2":  C(307, 5, 166, 18, "font-00", "white", "well", xcen=1, txt_maxl=20,
             note="date+time '%x %X'; src35 has txt_maxl=14, host sends up to 20"),
    # RX panel (green): live status + RX frequency (bigger: font-02 / RM32)
    "t1":  C(8, 70, 180, 30, "font-02", "white", "rx_fill", xcen=0),
    "t201": C(304, 288, 10, 10, "font-00", "panel", "panel", xcen=0, txt="",
              note="RX: caption dropped from art; hidden 10x10 on footer colour"),
    "t30": C(8, 102, 178, 30, "font-06", "white", "rx_fill", xcen=0),
    # TX panel (red): owner CALLSIGN only (no DMR ID) + TX frequency
    "t4":  C(294, 70, 176, 30, "font-02", "yellow", "tx_fill", xcen=0, new=True, type="text",
             txt_maxl=10, note="owner callsign (t4: call only - no DMR ID on the home page)"),
    "t200": C(316, 288, 10, 10, "font-00", "panel", "panel", xcen=0, txt="",
              note="TX: caption dropped from art; hidden"),
    "t32": C(294, 102, 176, 30, "font-06", "white", "tx_fill", xcen=0),
    # STATUS panel (full width; plate-drawn labels LOCATION / IP / CPU TEMP)
    "t31": C(104, ST_ROWS[0], 370, 26, "font-01", "white", "panel"),
    "t3":  C(104, ST_ROWS[1], 370, 26, "font-01", "white", "panel"),
    "t20": C(104, ST_ROWS[2], 370, 26, "font-01", "green", "panel"),
    "t202": C(328, 288, 10, 10, "font-00", "panel", "panel", xcen=0, txt="",
              note="CPU Temp: caption is plate art now; hidden"),
    # footer buttons (icons 36x36) + captions
    "b0":  dict(x=6, y=283, w=36, h=36, pco=P["white"], bco=P["panel"],
                pic_png="out/btn-b0.png", note="replaces picture-0002 (MMDVM-only)"),
    "t203": C(44, 291, 70, 20, "font-00", "label", "panel"),
    "b1":  dict(x=118, y=283, w=36, h=36, pco=P["white"], bco=P["panel"],
                pic_png="out/btn-b1.png", note="replaces picture-0003 (MMDVM-only)"),
    "t204": C(156, 291, 60, 20, "font-00", "label", "panel"),
    "b2":  dict(x=220, y=283, w=36, h=36, pco=P["white"], bco=P["panel"],
                pic_png="out/btn-b2.png", note="replaces picture-0004 (MMDVM-only)"),
    "t205": C(258, 291, 40, 20, "font-00", "label", "panel"),
}

SAMPLE = {"t1": "Listening...", "t2": "12/17/26 13:45:22", "t3": "192.168.1.50",
          "t4": "N0CALL", "t20": "42°F", "t30": "445.0000", "t32": "440.0000",
          "t31": "Mesa, AZ", "t203": "Power Off", "t204": "Restart", "t205": "Info",
          "t200": "", "t201": "", "t202": ""}
# worst-case strings the host may send, for fit warnings
WORST = {"t2": "12/17/2026 13:45:22", "t1": "Listening ...", "t3": "192.168.1.51",
         "t30": "1296.0000", "t32": "1296.0000"}

# -------------------------------------------------------------- drawing kit --
_fc = {}


def font(px, bold=False, mono=False):
    key = (px, bold, mono)
    if key not in _fc:
        path = os.path.join(FONTS, "RobotoMono.ttf" if mono else "Jost.ttf")
        try:
            f = ImageFont.truetype(path, int(round(px * S)))
            if bold:
                try:
                    f.set_variation_by_name("Bold")
                except Exception:
                    pass
        except Exception:
            f = ImageFont.load_default()
        _fc[key] = f
    return _fc[key]


def s(v):
    return int(round(v * S))


class Plate:
    def __init__(self):
        self.im = Image.new("RGB", (W * S, H * S), rgb(P["bg"]))
        self.d = ImageDraw.Draw(self.im)

    def rect(self, x, y, w, h, fill=None, outline=None, width=1, r=0, corners=None):
        box = (s(x), s(y), s(x + w) - 1, s(y + h) - 1)
        kw = dict(fill=rgb(fill) if fill else None,
                  outline=rgb(outline) if outline else None, width=s(width) if outline else 0)
        if r:
            self.d.rounded_rectangle(box, radius=s(r), corners=corners, **kw)
        else:
            self.d.rectangle(box, **kw)

    def line(self, pts, color, width=1):
        self.d.line([(s(x), s(y)) for x, y in pts], fill=rgb(color), width=s(width))

    def poly(self, pts, fill):
        self.d.polygon([(s(x), s(y)) for x, y in pts], fill=rgb(fill))

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        self.d.ellipse((s(cx - r), s(cy - r), s(cx + r), s(cy + r)),
                       fill=rgb(fill) if fill else None,
                       outline=rgb(outline) if outline else None, width=s(width))

    def arc(self, cx, cy, r, a0, a1, color, width=1):
        self.d.arc((s(cx - r), s(cy - r), s(cx + r), s(cy + r)), a0, a1,
                   fill=rgb(color), width=s(width))

    def text(self, x, y, txt, px, color, bold=False, anchor="la", italic=0.0,
             stroke=0, stroke_color=None, track=0.0):
        f = font(px, bold)
        if not italic and not track:
            self.d.text((s(x), s(y)), txt, font=f, fill=rgb(color), anchor=anchor,
                        stroke_width=s(stroke), stroke_fill=rgb(stroke_color) if stroke_color else None)
            return
        # render on a layer: letter tracking and/or italic shear
        layer, cw, ch = self._text_layer(txt, f, color, italic, stroke, stroke_color, track)
        pad = self.PAD
        ax = pad + {"l": 0, "m": cw // 2, "r": cw}[anchor[0]]
        ay = pad + {"a": 0, "t": 0, "m": ch // 2, "b": ch, "s": ch}[anchor[1]]
        self.im.paste(layer, (s(x) - ax, s(y) - ay), layer)

    PAD = 4 * S

    def _text_layer(self, txt, f, color, italic, stroke, stroke_color, track, fill_img=None):
        """Text mask on a transparent layer with PAD margin; returns
        (layer, content_w, content_h) - content starts at (PAD, PAD)."""
        pad = self.PAD
        widths = [f.getlength(ch) for ch in txt]
        tw = int(sum(widths) + s(track) * max(0, len(txt) - 1)) + 2 * pad
        asc, desc = f.getmetrics()
        th = asc + desc + 2 * pad
        shear = int(th * italic) + 1
        mask = Image.new("L", (tw + shear, th), 0)
        md = ImageDraw.Draw(mask)
        x = pad
        for ch, cw in zip(txt, widths):
            md.text((x, pad), ch, font=f, fill=255, stroke_width=s(stroke))
            x += cw + s(track)
        if italic:
            mask = mask.transform(mask.size, Image.AFFINE,
                                  (1, italic, -italic * th, 0, 1, 0), Image.BICUBIC)
        src = fill_img.resize(mask.size) if fill_img else Image.new("RGB", mask.size, rgb(color))
        layer = Image.new("RGBA", mask.size, (0, 0, 0, 0))
        layer.paste(src, (0, 0), mask)
        return layer, tw - 2 * pad, asc + desc

    def save(self, path):
        im = self.im.resize((W, H), Image.BOX)   # BOX keeps flat areas exactly flat
        im.save(path)
        return im


def vgrad(w, h, stops):
    """Vertical gradient image (w x h) through [(pos 0..1, hex), ...]."""
    g = Image.new("RGB", (1, h))
    for yy in range(h):
        t = yy / max(1, h - 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= t <= p1:
                k = (t - p0) / max(1e-6, p1 - p0)
                a, b = rgb(c0), rgb(c1)
                g.putpixel((0, yy), tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)))
                break
    return g.resize((w, h))


# ------------------------------------------------------------- art pieces --
def logo(pl):
    """Chrome-blue italic MMDVM wordmark + subtitle, x 4..140, y 0..42."""
    f = font(31, bold=True)
    # outline layer (dark navy, thick) then blue rim then gradient face
    org = (s(6) - pl.PAD, s(-1) - pl.PAD)        # content origin at (6, -1)
    for col, st in (("#000818", 3), (P["logo"], 1.6)):
        lay, _, _ = pl._text_layer("MMDVM", f, col, 0.22, st, None, -0.5)
        pl.im.paste(lay, org, lay)
    face = vgrad(10, 64, [(0, "#FFFFFF"), (0.45, "#C8E0F8"), (0.55, "#5898F0"), (1, "#1848B0")])
    lay, _, _ = pl._text_layer("MMDVM", f, "#FFFFFF", 0.22, 0, None, -0.5, fill_img=face)
    pl.im.paste(lay, org, lay)
    pl.rect(6, 33, 132, 1, fill=P["logo"])
    pl.text(72, 38, "MULTI MODE DIGITAL VOICE MODEM", 6.6, P["white"], bold=True,
            anchor="mm", track=0.2)


def wifi(pl, cx, cy, col):
    for r in (9, 6, 3):
        pl.arc(cx, cy, r, 225, 315, col, 1.6)
    pl.circle(cx, cy - 0.5, 1.2, fill=col)


def berry(pl, cx, cy):
    pl.poly([(cx - 4, cy - 7), (cx, cy - 4), (cx + 4, cy - 7), (cx, cy - 5.5)], P["green"])
    for dx, dy in ((-2.6, -1.5), (2.6, -1.5), (0, 0.5), (-2.6, 2.6), (2.6, 2.6), (0, 4.8)):
        pl.circle(cx + dx, cy + dy, 2.1, fill="#D02050")


def bars(pl, x, y, col, dim):
    """5-step ascending signal glyph, 26x14 at x,y."""
    for i in range(5):
        hh = 3 + i * 2.75
        pl.rect(x + i * 5.4, y + 14 - hh, 3.6, hh, fill=col if i < 4 else dim)


def top_bar(pl):
    pl.rect(0, 0, W, 44, fill=P["bar"])
    pl.rect(0, 43, W, 1.5, fill=P["line"])
    logo(pl)
    pl.rect(142, 5, 1, 34, fill=P["line"])
    pl.rect(299, 5, 1, 34, fill=P["line"])
    # centre: no call in the bar any more (t4 lives in the TX panel) - HOTSPOT wordmark
    pl.text(221, 22, "HOTSPOT", 22, P["logo"], bold=True, anchor="mm", track=1.6)
    # clock well (t2 inside at 307,5 166x18)
    pl.rect(303, 2, 174, 25, fill=P["well"], outline=P["line"], width=1, r=5)
    # wifi + WPSD indicators
    wifi(pl, 318, 41, P["blue"])
    pl.text(330, 35, "WiFi", 11, P["white"], bold=True, anchor="lm")
    pl.circle(361, 35, 3, fill=P["green"])
    pl.rect(376, 30, 1, 11, fill=P["line"])
    berry(pl, 396, 35)
    pl.text(406, 35, "WPSD", 11, P["white"], bold=True, anchor="lm")
    pl.circle(444, 35, 3, fill=P["green"])


def frame(pl, box, col, fill, title, sub, bars_dim):
    x, y, w, h = box
    pl.rect(x, y, w, h, fill=fill, outline=col, width=2, r=8)
    pl.text(x + 9, y + 11, title, 21, col, bold=True, anchor="lm")
    pl.text(x + 40, y + 12, sub, 9, P["label"], bold=True, anchor="lm", track=1.2)
    bars(pl, x + w - 36, y + 4, col, bars_dim)
    pl.rect(x + 7, y + 21, w - 14, 1, fill=bars_dim)


def centre(pl):
    cx = 240
    pl.text(cx, 50, "RX • TX", 9, P["label"], bold=True, anchor="mm", track=1)
    # green arrow pointing left (into RX), red pointing right (into TX)
    y = 63
    pl.poly([(198, y), (209, y - 7), (209, y - 3), (cx - 1, y - 3), (cx - 1, y + 3),
             (209, y + 3), (209, y + 7)], P["rx"])
    pl.poly([(282, y), (271, y - 7), (271, y - 3), (cx + 1, y - 3), (cx + 1, y + 3),
             (271, y + 3), (271, y + 7)], P["tx"])
    # antenna mast
    top = 84
    pl.line([(cx, top), (cx - 12, 120)], P["white"], 2)
    pl.line([(cx, top), (cx + 12, 120)], P["white"], 2)
    for t in (0.35, 0.65, 0.92):
        yy = top + (120 - top) * t
        hw = 12 * t
        pl.line([(cx - hw, yy), (cx + hw, yy)], P["white"], 1.4)
    pl.line([(cx - 7.8, 107), (cx + 4.2, 96.6)], P["white"], 1)
    pl.line([(cx + 7.8, 107), (cx - 4.2, 96.6)], P["white"], 1)
    for r, w_ in ((8, 2), (14, 2), (20, 1.6)):
        pl.arc(cx, top, r, 140, 220, P["logo"], w_)
        pl.arc(cx, top, r, -40, 40, P["logo"], w_)
    pl.circle(cx, top, 3.2, fill=P["logo"])
    pl.text(cx, 129, "MODEM", 12, P["rx"], bold=True, anchor="mm", track=1)


TILES = [  # label, fill, border, text colour
    ("DMR", "#0838A0", "#4890F8", P["white"]),
    ("D-STAR", P["tile"], "#384868", P["white"]),
    ("YSF", P["tile"], "#384868", P["amber"]),
    ("P25", P["tile"], "#384868", P["white"]),
    ("NXDN", "#301060", "#7048C0", P["white"]),
    ("M17", "#E8ECE8", "#F8FCF8", "#C80010"),
]


def mode_tiles(pl):
    y, h, w = 139, 28, 76
    for i, (lab, fill, bd, tc) in enumerate(TILES):
        x = 2 + i * 80
        pl.rect(x, y, w, h, fill=fill, outline=bd, width=1, r=6)
        if lab == "P25":
            pl.d.ellipse((s(x + 14), s(y + 5), s(x + 56), s(y + h - 5)),
                         outline=rgb("#4890F8"), width=s(1.6))
        if lab == "D-STAR":
            pl.poly([(x + 9, y + 21), (x + 63, y + 7), (x + 62, y + 9), (x + 10, y + 22)], "#5070A0")
        pl.text(x + 35, y + h / 2 + 0.5, lab, 15 if len(lab) < 5 else 13, tc, bold=True,
                anchor="mm", italic=0.18)
        pl.circle(x + w - 8, y + h / 2, 2.6, fill="#283850" if fill != "#E8ECE8" else "#A0A8B0")


def panel(pl, box, title):
    x, y, w, h = box
    pl.rect(x, y, w, h, fill=P["panel"], outline=P["line"], width=1, r=7)
    pl.rect(x + 1, y + 1, w - 2, 18, fill=P["panel_hd"], r=6, corners=(True, True, False, False))
    pl.rect(x + 1, y + 19, w - 2, 1, fill=P["line"])
    pl.text(x + 9, y + 10, title, 13, P["cyan"], bold=True, anchor="lm")


def status_panel(pl):
    """Full-width STATUS panel: LOCATION, IP, CPU TEMP (one row each)."""
    panel(pl, STP2, "STATUS")
    for (lab, yy) in zip(("LOCATION", "IP", "CPU TEMP"), ST_ROWS):
        pl.text(10, yy + 13, lab, 16, P["label"], anchor="lm")
    for yy in ST_ROWS[1:]:
        pl.rect(10, yy - 3, 464, 1, fill="#0C2048")
    # small pin glyph on the right end of the title strip
    pl.circle(462, 180.5, 3.2, fill=P["amber"])
    pl.poly([(459, 182), (465, 182), (462, 189)], P["amber"])
    pl.circle(462, 180.5, 1.1, fill=P["panel_hd"])


def globe(pl, cx, cy, r):
    pl.circle(cx, cy, r, fill="#1060C8", outline="#80C0F8", width=1)
    pl.d.ellipse((s(cx - r * 0.45), s(cy - r), s(cx + r * 0.45), s(cy + r)),
                 outline=rgb("#5098E8"), width=s(0.8))
    pl.line([(cx - r, cy), (cx + r, cy)], "#5098E8", 0.8)
    pl.poly([(cx - 8, cy - 6), (cx - 2, cy - 9), (cx + 1, cy - 4), (cx - 3, cy + 1),
             (cx - 7, cy - 1)], "#30B048")
    pl.poly([(cx + 2, cy + 2), (cx + 8, cy - 2), (cx + 9, cy + 5), (cx + 4, cy + 9)], "#30B048")
    pl.circle(cx - 3.5, cy - 4.5, 3, fill=None, outline="#A8D8F8", width=0.6)


def footer(pl):
    pl.rect(0, FOOT_Y - 1, W, 1.5, fill=P["line"])
    pl.rect(0, FOOT_Y + 0.5, W, H - FOOT_Y, fill=P["panel"])
    for xx in (114, 216, 300):
        pl.rect(xx, FOOT_Y + 6, 1, 26, fill="#0C2048")
    pl.text(448, 293, "Ham Radio", 12, P["white"], bold=True, anchor="rm", italic=0.15)
    pl.text(448, 307, "Connects the World", 12, P["logo"], bold=True, anchor="rm", italic=0.15)
    globe(pl, 465, 300, 12)


def render_plate():
    pl = Plate()
    top_bar(pl)
    frame(pl, RXP, P["rx"], P["rx_fill"], "RX", "RECEIVE", "#106020")
    frame(pl, TXP, P["tx"], P["tx_fill"], "TX", "TRANSMIT", "#701010")
    centre(pl)
    mode_tiles(pl)
    status_panel(pl)
    footer(pl)
    return pl


# ------------------------------------------------------------ button icons --
def button_icon(kind):
    n = 36 * S
    im = Image.new("RGB", (n, n), rgb(P["panel"]))
    d = ImageDraw.Draw(im)
    col = {"b0": "#F84040", "b1": "#F8A020", "b2": "#40A0F8"}[kind]
    d.ellipse((s(2), s(2), s(34), s(34)), fill=rgb("#081838"), outline=rgb(col), width=s(2))
    c, r, w_ = s(18), s(8), s(2.6)
    if kind == "b0":      # power
        d.arc((c - r, c - r + s(1), c + r, c + r + s(1)), 300, 240, fill=rgb(col), width=w_)
        d.line((c, c - r - s(1), c, c), fill=rgb(col), width=w_)
    elif kind == "b1":    # restart
        d.arc((c - r, c - r, c + r, c + r), 40, 330, fill=rgb(col), width=w_)
        d.polygon([(c + s(9.5), c - s(9)), (c + s(10), c - s(1.5)), (c + s(3), c - s(4))], fill=rgb(col))
    else:                 # info
        d.ellipse((c - s(1.8), c - s(9), c + s(1.8), c - s(5.4)), fill=rgb(col))
        d.line((c, c - s(2.5), c, c + s(9)), fill=rgb(col), width=w_)
    return im.resize((36, 36), Image.BOX)


# ----------------------------------------------------------------- preview --
_pf = {}


def pfont(fid):
    face, px = FONTMAP[fid]
    if (face, px) not in _pf:
        _pf[(face, px)] = ImageFont.truetype(
            os.path.join(FONTS, "Jost.ttf" if face == "Jost" else "RobotoMono.ttf"), px)
    return _pf[(face, px)]


def fits(name, txt):
    c = LAYOUT[name]
    return pfont(c["font"]).getlength(txt) <= c["w"] - 2


def preview(plate, icons):
    im = plate.copy()
    for name, c in LAYOUT.items():
        x, y, w, h = c["x"], c["y"], c["w"], c["h"]
        if name.startswith("b"):
            im.paste(icons[name], (x, y))
            continue
        tile = Image.new("RGB", (w, h), rgb(c["bco"]))
        txt = SAMPLE.get(name, "")
        f = pfont(c["font"])
        td = ImageDraw.Draw(tile)
        tw = f.getlength(txt)
        tx = (w - tw) / 2 if c["xcen"] == 1 else 1
        td.text((tx, h / 2), txt, font=f, fill=rgb(c["pco"]), anchor="lm")
        im.paste(tile, (x, y))
    return im


# ------------------------------------------------------------------ checks --
def check(plate):
    bad = [k for k, v in P.items() if not is565(v)]
    assert not bad, f"non-565 palette colours: {bad}"
    px = plate.load()
    problems = []
    for name, c in LAYOUT.items():
        if name.startswith("b"):
            continue
        want = rgb(c["bco"])
        for yy in range(c["y"], c["y"] + c["h"]):
            for xx in range(c["x"], c["x"] + c["w"]):
                if px[xx, yy] != want:
                    problems.append(f"{name}: plate {px[xx, yy]} != bco {c['bco']} at {xx},{yy}")
                    break
            else:
                continue
            break
        if c["x"] < 0 or c["y"] < 0 or c["x"] + c["w"] > W or c["y"] + c["h"] > H:
            problems.append(f"{name}: off-canvas")
    names = list(LAYOUT)
    for i, a in enumerate(names):
        A = LAYOUT[a]
        for b in names[i + 1:]:
            B = LAYOUT[b]
            if (A["x"] < B["x"] + B["w"] and B["x"] < A["x"] + A["w"]
                    and A["y"] < B["y"] + B["h"] and B["y"] < A["y"] + A["h"]):
                problems.append(f"overlap {a} / {b}")
    for name, txt in list(SAMPLE.items()) + [(k, v) for k, v in WORST.items()]:
        if name in LAYOUT and not name.startswith("b") and not fits(name, txt):
            problems.append(f"fit: {name} '{txt}' wider than {LAYOUT[name]['w']}px (Jost approx)")
    return problems


def main():
    os.makedirs(OUT, exist_ok=True)
    plate = render_plate().save(os.path.join(OUT, "MMDVM-plate.png"))
    icons = {}
    for b in ("b0", "b1", "b2"):
        icons[b] = button_icon(b)
        icons[b].save(os.path.join(OUT, f"btn-{b}.png"))
    preview(plate, icons).save(os.path.join(OUT, "MMDVM-preview.png"))
    problems = check(plate)
    layout = {
        "page": "MMDVM",
        "size": [W, H],
        "plate": "out/MMDVM-plate.png",
        "plate_target": "p0 (full-page picture, picture-0000) - also usable as page pic",
        "palette": P,
        "components": LAYOUT,
        "notes": [
            "Components marked new=true (t4, t5, t21, t22, t23) do not exist on src35 page 0; "
            "add them as text components (sta=1, isbr=0) or the host writes are dropped.",
            "t2 txt_maxl must be raised 14 -> 20 for the '%x %X' string.",
            "Fonts changed only to sizes present in app.toml (font-00 16px, font-01 24px).",
            "Static row labels (Location/IP/DMR ID/CPU/Load/Disk) are plate art; "
            "t200/t201/t202/t203-205 keep their stock txt.",
            "Buttons keep sta=2; their pic/pic2 should be the out/btn-b*.png icons "
            "(pictures 0002-0004 are used only by MMDVM).",
        ],
    }
    with open(os.path.join(HERE, "fb_mmdvm_layout.json"), "w") as fh:
        json.dump(layout, fh, indent=2, ensure_ascii=False)
    print("wrote", OUT, "and fb_mmdvm_layout.json")
    for p in problems:
        print("WARN", p)
    print("checks:", "OK" if not problems else f"{len(problems)} warning(s)")


if __name__ == "__main__":
    main()
