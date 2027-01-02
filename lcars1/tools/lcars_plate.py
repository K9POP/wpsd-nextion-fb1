#!/usr/bin/env python3
"""LCARS retheme of the fb1 WPSD Nextion skin - plates + layout for all ten pages.

Usage:  python3 lcars_plate.py
Writes (under this folder):
  out-lcars/plate-<Page>.png         480x320 background plate per page
  out-lcars/preview-<Page>.png       plate + sample host text (samples live ONLY here)
  out-lcars/preview-all.png          contact sheet
  out-lcars/lcarspic-<Page>-<comp>.png  replacement for each mode logo picture
                                     (a crop of the plate: the bottom-bar end cap)
  out-lcars/lcarspic-flag-blank.png  replacement for picture-0019 (blank flag = black)
  out-lcars/lcarsbtn-<Page>-<b>.png  labelled LCARS button blocks (crops of the plate)
  lcars_layout.json                  same schema as fb1/fb_all_layout.json

Self-contained (does not import fb1).  Geometry rules, from the LCARS skills:
  * black canvas, chrome kept to roughly a quarter of the frame, 4 px black gaps
    are the only separators - no strokes, borders, shadows or gradients;
  * rail 44 px (x 2..46) built from stacked square-cut blocks; the top and bottom
    rail blocks are elbows: ONE shape with the bar, rounded outer corner, concave
    fillet ADDED in the inner corner (never a punched notch);
  * bars are segmented and end in a rounded right cap;
  * every host text box sits on a flat plate colour equal to its bco; captions are
    square-cut colour blocks carrying black text; values sit on black.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_REL = "out-lcars"
OUT = os.path.join(HERE, OUT_REL)
FONTS = os.path.expanduser("~/builds/themes/fonts")
SRC_PICS = os.path.expanduser("~/downloads/nextion/m17-official/src35/pictures")
INVENTORY = os.path.expanduser("~/builds/themes/fb1/inventory_all.json")
W, H, S = 480, 320, 3          # canvas, supersample factor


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


OKUDA = {            # canonical Okuda token (okuda-canonical-spec.md)
    "black": "#000000", "text": "#CCCCCC",
    "orange": "#FF9933", "peach": "#FFCC99", "gold": "#FFCC66", "tan": "#CC9966",
    "salmon": "#FF9966", "ltblue": "#9999CC", "blue": "#6677FF", "melrose": "#9999FF",
    "violet": "#9966FF", "lavender": "#CC99CC", "magenta": "#CC6699", "cyan": "#66CCCC",
    "red": "#CC6666",
}
P = {k: q565(v) for k, v in OKUDA.items()}
BLACK = P["black"]

# mode identity colour: MMDVM mode strip, header segment and bottom end cap
MODE_ORDER = ["DMR", "DStar", "YSF", "P25", "NXDN", "POCSAG", "M17"]
MODE_COL = {"DMR": "blue", "DStar": "ltblue", "YSF": "gold", "P25": "cyan",
            "NXDN": "violet", "POCSAG": "magenta", "M17": "lavender"}
TITLE = {"DMR": "DMR", "DStar": "D-STAR", "YSF": "YSF", "P25": "P25", "NXDN": "NXDN",
         "POCSAG": "POCSAG", "M17": "M17"}
DESC = {"DMR": "DIGITAL MOBILE RADIO", "DStar": "DIGITAL VOICE", "YSF": "SYSTEM FUSION",
        "P25": "APCO PROJECT 25", "NXDN": "NXDN DIGITAL", "POCSAG": "PAGING",
        "M17": "M17 OPEN RADIO"}
ORIG_LOGO = {"DMR": "picture-0007", "DStar": "picture-0006", "YSF": "picture-0008",
             "P25": "picture-0009", "NXDN": "picture-0010", "POCSAG": "picture-0011",
             "M17": "picture-0012"}
LOGO_COMP = {k: ("p2" if k == "M17" else "p0") for k in ORIG_LOGO}
PAGES = ["MMDVM", "DMR", "DStar", "YSF", "P25", "NXDN", "POCSAG", "M17", "Info", "WPSD"]

# ---------------------------------------------------------------- geometry --
RAIL_X, RW = 2, 44            # rail x 2..46  (~14 % of the 320 px short edge)
RAIL_R = RAIL_X + RW          # 46
CX, CR = 52, 478              # content column x 52..478
TOP, BOT = 2, 318             # chrome stays 2 px off the glass edge
TOP_BAR = 26                  # header bar y 2..28
BOT_BAR = 20                  # mode pages: bottom bar y 298..318
BTN_BAR = 30                  # pages with buttons: bottom bar y 288..318
R_TOP, R_BOT, FR = 22, 18, 10  # outer elbow radii, inner fillet radius
GAP = 4
LEAD_END = 200                # top elbow lead bar x 2..200 (fixed constant)


def s(v):
    return int(round(v * S))


# ----------------------------------------------------------------- fonts ----
FONTMAP = {"font-00": ("Jost", 16), "font-01": ("Jost", 24), "font-02": ("Jost", 32),
           "font-03": ("Jost", 40), "font-04": ("RM", 16), "font-05": ("RM", 24),
           "font-06": ("RM", 32), "font-07": ("RM", 40)}
_fc, _pf = {}, {}


def art_font(px, weight="SemiBold", mono=False):
    """Supersampled font for plate art."""
    key = (px, weight, mono)
    if key not in _fc:
        f = ImageFont.truetype(os.path.join(FONTS, "RobotoMono.ttf" if mono else "Jost.ttf"),
                               int(round(px * S)))
        if weight:
            for w_ in (weight, "Bold"):
                try:
                    f.set_variation_by_name(w_)
                    break
                except Exception:
                    pass
        _fc[key] = f
    return _fc[key]


def pfont(fid):
    """Device-size font for previews / fit checks (same as fb1)."""
    face, px = FONTMAP[fid]
    if (face, px) not in _pf:
        _pf[(face, px)] = ImageFont.truetype(
            os.path.join(FONTS, "Jost.ttf" if face == "Jost" else "RobotoMono.ttf"), px)
    return _pf[(face, px)]


# ----------------------------------------------------------------- plate ----
class Plate:
    def __init__(self, page):
        self.page = page
        self.im = Image.new("RGB", (W * S, H * S), rgb(BLACK))
        self.d = ImageDraw.Draw(self.im)
        self.chrome = Image.new("L", self.im.size, 0)   # shapes only (no text)
        self.probs = []

    def _paint(self, m, org, col):
        self.im.paste(Image.new("RGB", m.size, rgb(col)), org, m)
        self.chrome.paste(255, (org[0], org[1], org[0] + m.width, org[1] + m.height), m)

    def chrome_ratio(self):
        return 1 - self.chrome.histogram()[0] / (W * H * S * S)

    # -- shapes --
    def block(self, x, y, w, h, col, tl=0, tr=0, bl=0, br=0):
        """Flat block; only the listed (outer) corners are rounded."""
        if x < 0 or y < 0 or x + w > W or y + h > H:
            self.probs.append(f"{self.page}: block {x},{y},{w},{h} off-canvas")
        mw, mh = s(x + w) - s(x), s(y + h) - s(y)
        m = Image.new("L", (mw, mh), 255)
        md = ImageDraw.Draw(m)
        for r, corner in ((tl, "tl"), (tr, "tr"), (bl, "bl"), (br, "br")):
            if not r:
                continue
            rr = s(r)
            d = 2 * rr
            if corner == "tl":
                sq, el, a = (0, 0, rr - 1, rr - 1), (0, 0, d - 1, d - 1), (180, 270)
            elif corner == "tr":
                sq, el, a = (mw - rr, 0, mw - 1, rr - 1), (mw - d, 0, mw - 1, d - 1), (270, 360)
            elif corner == "bl":
                sq, el, a = (0, mh - rr, rr - 1, mh - 1), (0, mh - d, d - 1, mh - 1), (90, 180)
            else:
                sq, el, a = (mw - rr, mh - rr, mw - 1, mh - 1), (mw - d, mh - d, mw - 1, mh - 1), (0, 90)
            md.rectangle(sq, fill=0)
            md.pieslice(el, a[0], a[1], fill=255)
        self._paint(m, (s(x), s(y)), col)

    def fillet(self, cx, cy, fr, col, kind):
        """ADD material outside the arc in the inner corner (concave fillet).
        tl: corner (cx,cy) = rail right edge / bar underside, square below-right.
        bl: corner (cx,cy) = rail right edge / bar top, square above-right."""
        rr = s(fr)
        m = Image.new("L", (rr, rr), 255)
        md = ImageDraw.Draw(m)
        if kind == "tl":
            md.ellipse((0, 0, 2 * rr - 1, 2 * rr - 1), fill=0)
            org = (s(cx), s(cy))
        else:
            md.ellipse((0, -rr, 2 * rr - 1, rr - 1), fill=0)
            org = (s(cx), s(cy) - rr)
        self._paint(m, org, col)

    # -- text --
    def text(self, x, y, txt, px, col, ax="l", ay="mid", weight="SemiBold", cond=0.86,
             track=0.0, within=None):
        """Plate text.  ax: l/r/m on the ink box; ay: 'mid' = centre of cap height
        at y, 'base' = baseline at y.  `within` = rect the ink must stay inside."""
        f = art_font(px, weight)
        asc, desc = f.getmetrics()
        pad = s(2)
        widths = [f.getlength(ch) for ch in txt]
        tw = int(sum(widths) + s(track) * max(0, len(txt) - 1)) + 2 * pad
        m = Image.new("L", (tw, asc + desc + 2 * pad), 0)
        md = ImageDraw.Draw(m)
        xx = pad
        for ch, cw in zip(txt, widths):
            md.text((xx, pad), ch, font=f, fill=255)
            xx += cw + s(track)
        bb = m.getbbox()
        if not bb:
            return
        m = m.crop((bb[0], 0, bb[2], m.height))
        if cond != 1:
            m = m.resize((max(1, int(round(m.width * cond))), m.height), Image.LANCZOS)
        hb = f.getbbox("H")
        cap = hb[3] - hb[1]
        base = pad + asc
        oy = s(y) - (base - cap // 2 if ay == "mid" else base)
        ox = {"l": s(x), "r": s(x) - m.width, "m": s(x) - m.width // 2}[ax]
        self.im.paste(Image.new("RGB", m.size, rgb(col)), (ox, oy), m)
        ink = (ox / S, (oy + bb[1]) / S, (ox + m.width) / S, (oy + bb[3]) / S)
        if ink[0] < 0 or ink[1] < 0 or ink[2] > W or ink[3] > H:
            self.probs.append(f"{self.page}: text '{txt}' off-canvas {ink}")
        if within:
            wx, wy, ww, wh = within
            if ink[0] < wx or ink[1] < wy or ink[2] > wx + ww or ink[3] > wy + wh:
                self.probs.append(f"{self.page}: text '{txt}' overflows its block "
                                  f"{within} (ink {tuple(round(v, 1) for v in ink)})")

    def label(self, rect, txt, px=12, pad=4, col=BLACK, ay="base", rcap=0, cond=0.86):
        """LCARS block label: black, right-aligned, on the bottom edge of the block."""
        x, y, w, h = rect
        right = x + w - pad - rcap
        yy = y + h - pad if ay == "base" else y + h / 2
        self.text(right, yy, txt, px, col, ax="r", ay=ay, within=rect, cond=cond)

    def dev_caption(self, rect_box, txt, col=BLACK):
        """Static caption drawn like a device caption box (Jost 16, regular,
        right-aligned) so plate-only captions match the live caption components."""
        x, y, w, h = rect_box
        f = pfont("font-00")
        tw = f.getlength(txt)
        self.text(x + w, y + h / 2, txt, 16, col, ax="r", ay="mid", weight=None, cond=1,
                  within=(x - 2, y, w + 2, h))
        if tw > w - 2:
            self.probs.append(f"{self.page}: static caption '{txt}' too wide for {w}px")

    def save(self, path):
        im = self.im.resize((W, H), Image.BOX)    # BOX keeps flat areas exactly flat
        im.save(path)
        return im


# ------------------------------------------------------------- LCARS kit ----
def elbow_tl(pl, arm_bottom, lead_end, col, bar=TOP_BAR, R=R_TOP):
    """Top-left elbow: rail arm (x 2..46, y 2..arm_bottom) + lead bar, one shape."""
    pl.block(RAIL_X, TOP, RW, arm_bottom - TOP, col, tl=R)
    pl.block(RAIL_X, TOP, lead_end - RAIL_X, bar, col, tl=R)
    pl.fillet(RAIL_R, TOP + bar, FR, col, "tl")


def elbow_bl(pl, arm_top, lead_end, col, bar, R=R_BOT):
    """Bottom-left elbow: rail arm (arm_top..318) + bottom lead bar, one shape."""
    pl.block(RAIL_X, arm_top, RW, BOT - arm_top, col, bl=R)
    pl.block(RAIL_X, BOT - bar, lead_end - RAIL_X, bar, col, bl=R)
    pl.fillet(RAIL_R, BOT - bar, FR, col, "bl")


def rail(pl, y0, y1, col, txt=None):
    pl.block(RAIL_X, y0, RW, y1 - y0, col)
    if txt:
        pl.label((RAIL_X, y0, RW, y1 - y0), txt, px=12, cond=0.8)


def segbar(pl, x0, x1, y, h, segs, px=13):
    """Segmented bar: segs = [(width|None, colour, label|None)], last = rounded cap.
    A None width grows to fill.  Returns the segment rects."""
    fixed = sum(w for w, _, _ in segs if w) + GAP * (len(segs) - 1)
    grow = max(0, (x1 - x0) - fixed)
    rects, x = [], x0
    for i, (w, col, lab) in enumerate(segs):
        w = w or grow
        last = i == len(segs) - 1
        r = h / 2 if last else 0
        pl.block(x, y, w, h, col, tr=r, br=r)
        if lab:
            pl.label((x, y, w, h), lab, px=px, rcap=r * 0.6)
        rects.append((x, y, w, h))
        x += w + GAP
    return rects


def header(pl, title, desc, seg_col, arm_bottom, seg1_w=172, lead_col="orange"):
    """Top elbow with the page title in black, then a segmented bar to a cap."""
    elbow_tl(pl, arm_bottom, LEAD_END, P[lead_col])
    pl.text(LEAD_END - 9, TOP + TOP_BAR / 2, title, 22, BLACK, ax="r",
            within=(RAIL_R, TOP, LEAD_END - RAIL_R, TOP_BAR))
    return segbar(pl, LEAD_END + GAP, CR, TOP, TOP_BAR,
                  [(seg1_w, P[seg_col], desc), (60, P["peach"], None), (None, P["tan"], None)])


def mode_strip(pl, x0, x1, y, h, px=13):
    n = len(MODE_ORDER)
    w = (x1 - x0 - GAP * (n - 1)) // n
    segs = [(w, P[MODE_COL[k]], TITLE[k]) for k in MODE_ORDER]
    segs[-1] = (None, segs[-1][1], segs[-1][2])
    segbar(pl, x0, x1, y, h, segs, px=px)


def mode_footer(pl, key, arm_top, arm_col="tan"):
    """Bottom elbow + segment + mode end cap.  Returns the end-cap rect (logo pic)."""
    y = BOT - BOT_BAR
    elbow_bl(pl, arm_top, 170, P[arm_col], BOT_BAR)
    pl.block(174, y, 202, BOT_BAR, P["peach"])
    pl.label((174, y, 202, BOT_BAR), "WPSD DIGITAL VOICE", px=12, ay="mid")
    cap = (380, y, CR - 380, BOT_BAR)
    pl.block(*cap, P[MODE_COL[key]], tr=BOT_BAR / 2, br=BOT_BAR / 2)
    pl.label(cap, TITLE[key], px=14, ay="mid", rcap=BOT_BAR / 2 * 0.6)
    return cap


def C(x, y, w, h, fnt, pco, bco, xcen=0, **extra):
    d = dict(type="text", x=x, y=y, w=w, h=h, font=fnt, pco=P[pco], bco=P[bco], xcen=xcen)
    d.update(extra)
    return d


def CAP(box, txt, bco, fnt="font-00", **extra):
    """Caption component: black text, right-aligned, inside a colour block."""
    x, y, w, h = box
    return C(x, y, w, h, fnt, "black", bco, xcen=2, txt=txt,
             txt_maxl=max(len(txt), extra.pop("txt_maxl", 0)), **extra)


def HIDDEN(x, y, bco="black", **extra):
    return C(x, y, 10, 10, "font-00", bco, bco, hidden=True, **extra)


def PIC(x, y, w, h, **extra):
    d = dict(type="picture", x=x, y=y, w=w, h=h)
    d.update(extra)
    return d


def pic_name(page, comp):
    return f"{OUT_REL}/lcarspic-{page}-{comp}.png"


# ================================================================== pages ==
# Each builder returns (plate Plate, components, extra_json, sample, worst)

# ---- MMDVM (page 0, idle) --------------------------------------------------
# The calls in all samples are made up, see REAL_CALLS.
MMDVM_SAMPLE = {"t0": "K0DEMO 1234567", "t1": "Listening...", "t2": "12/17/26 13:45:22",
                "t3": "192.168.100.146", "t4": "K0DEMO", "t5": "1234567", "t20": "42°C",
                "t30": "445.0000", "t32": "440.0000", "t31": "Mesa, AZ", "t21": "1200 MHz",
                "t22": "0.42 0.37 0.21", "t23": "32%"}
MMDVM_WORST = {"t2": "12/17/2026 13:45:22", "t0": "VA3ABCD 3021234", "t1": "Listening ...",
               "t3": "192.168.100.200", "t30": "1296.0000", "t32": "1296.0000",
               "t4": "VA3ABCD", "t5": "3021234"}


def page_mmdvm():
    pl = Plate("MMDVM")
    comps = {}
    segs = header(pl, "MMDVM", None, "gold", 100, seg1_w=176)
    sx, sy, sw, sh = segs[0]
    comps["t2"] = C(sx + 4, sy + 3, sw - 10, sh - 6, "font-00", "black", "gold", xcen=2,
                    txt_maxl=20, note="date+time '%x %X' live in the header segment")
    # rail: elbow arm, RF, MODES, SYSTEM, bottom elbow
    rail(pl, 104, 138, P["blue"], "RF")
    rail(pl, 142, 170, P["peach"], "MODES")
    rail(pl, 174, 276, P["lavender"], "SYSTEM")
    # identity + status
    comps["t0"] = C(CX, 32, CR - CX, 38, "font-02", "orange", "black", txt_maxl=30,
                    note="owner call + DMR ID")
    comps["t1"] = C(CX, 72, CR - CX, 28, "font-01", "peach", "black", txt_maxl=35,
                    note="modem status")
    # RF row: RX blue, TX red
    pl.block(CX, 106, 60, 30, P["blue"])
    comps["t201"] = CAP((CX + 2, 108, 50, 26), "RX", "blue", fnt="font-01", txt_maxl=3)
    comps["t30"] = C(118, 106, 142, 30, "font-05", "text", "black", txt_maxl=15)
    pl.block(266, 106, 60, 30, P["red"])
    comps["t200"] = CAP((268, 108, 50, 26), "TX", "red", fnt="font-01", txt_maxl=3)
    comps["t32"] = C(332, 106, CR - 332, 30, "font-05", "text", "black", txt_maxl=15)
    # static mode strip (no live mode field on this page)
    mode_strip(pl, CX, CR, 144, 20, px=13)
    # station / system rows (short LCARS captions: QTH = ham shorthand for location)
    rows = [174, 200, 226, 252]
    left = [("CALL", "t4", "orange", dict(new=True, txt_maxl=10,
                                           note="owner call (layout>2); NOT in src35 - add")),
            ("DMR ID", "t5", "text", dict(new=True, txt_maxl=10,
                                          note="owner DMR ID (layout>2); NOT in src35 - add")),
            ("QTH", "t31", "text", dict(txt_maxl=35)),
            ("IP", "t3", "text", dict(txt_maxl=35))]
    # captions here are coloured text on black (not blocks) to keep chrome ~30 %
    for y, (cap, fld, col, ex) in zip(rows, left):
        pl.dev_caption((CX, y + 2, 62, 18), cap, col=P["tan"])
        comps[fld] = C(120, y, 150, 22, "font-00", col, "black", **ex)
    right = [(None, "t20", dict(txt_maxl=20)),
             ("CPU", "t21", dict(new=True, txt_maxl=20, note="CPU clock (NextionDriver); NOT in src35")),
             ("LOAD", "t22", dict(new=True, txt_maxl=20, note="load average (NextionDriver); NOT in src35")),
             ("DISK", "t23", dict(new=True, txt_maxl=20, note="disk free (NextionDriver); NOT in src35"))]
    for y, (cap, fld, ex) in zip(rows, right):
        if cap:
            pl.dev_caption((276, y + 2, 62, 18), cap, col=P["lavender"])
        else:
            comps["t202"] = C(276, y + 2, 62, 18, "font-00", "lavender", "black", xcen=2,
                              txt="TEMP", txt_maxl=9,
                              note="CPU temperature caption (stock 'CPU Temp:')")
        comps[fld] = C(344, y, CR - 344, 22, "font-00", "text", "black", **ex)
    # bottom elbow = control bar; buttons are labelled blocks (crops of this plate)
    elbow_bl(pl, 280, 144, P["tan"], BTN_BAR, R=20)
    pl.label((RAIL_X, BOT - BTN_BAR, 142, BTN_BAR), "CONTROL", px=14, ay="mid", pad=8)
    btns = [("b0", (148, 288, 100, 30), "red", "POWER", "picture-0002", "on b0: poweroff frame (MMDVM.nx)"),
            ("b1", (252, 288, 100, 30), "orange", "RESTART", "picture-0003", "on b1: reboot frame (MMDVM.nx)"),
            ("b2", (356, 288, CR - 356, 30), "ltblue", "INFO", "picture-0004", "on b2: page Info")]
    rp = {"picture-0000": f"{OUT_REL}/plate-MMDVM.png"}
    for b, (x, y, w, h), col, word, pid, note in btns:
        r = h / 2 if b == "b2" else 0
        pl.block(x, y, w, h, P[col], tr=r, br=r)
        pl.label((x, y, w, h), word, px=17, pad=8, ay="mid", rcap=r * 0.5)
        png = f"{OUT_REL}/lcarsbtn-MMDVM-{b}.png"
        comps[b] = dict(type="button", x=x, y=y, w=w, h=h, pic_png=png, replaces=pid,
                        note=note + "; pic & pic2 = this block (crop of plate)")
        rp[pid] = png
    # stock word captions: the word now lives inside the button block -> hidden
    for i, n in enumerate(("t203", "t204", "t205")):
        comps[n] = HIDDEN(6 + i * 12, 178, "lavender", txt="",
                          note="caption superseded by the labelled button block - hidden "
                               "inside the SYSTEM rail block")
    comps["p0"] = PIC(0, 0, W, H, pic_png=f"{OUT_REL}/plate-MMDVM.png", replaces="picture-0000",
                      note="p0 IS the full-page plate - no extra bg")
    extra = {"bg": False, "plate": f"{OUT_REL}/plate-MMDVM.png", "replace_pictures": rp}
    return pl, comps, extra, dict(MMDVM_SAMPLE), dict(MMDVM_WORST)


# ---- single-caller voice pages ----------------------------------------------
VOICE = {
    # src caption (rail arm), route rows (caption comp|None, caption text, field), rssi, ber
    "DStar": ("MY", [("t300", "UR", "t1"), ("t301", "VIA", "t2")], ("t302", "t3"), ("t303", "t4")),
    "YSF":   ("SRC", [("t201", "DG-ID", "t1"), (None, "ORIGIN", "t2")], ("t202", "t3"), ("t203", "t4")),
    "P25":   ("SRC", [("t201", "DEST", "t1")], ("t202", "t2"), ("t203", "t3")),
    "NXDN":  ("SRC", [("t201", "DEST", "t1")], ("t202", "t2"), ("t203", "t3")),
    "M17":   ("SRC", [("t201", "DEST", "t1")], ("t202", "t2"), ("t203", "t3")),
}
VOICE_SAMPLE = {
    "DStar": {"t0": "N K0DEMO  /ID51", "t1": "CQCQCQ", "t2": "via REF030 C", "t3": "-78dBm",
              "t4": "0.4%", "t200": "USA"},
    "YSF": {"t0": "N K0DEMO", "t1": "DG-ID 0", "t2": "at AMERICALINK", "t3": "-78dBm",
            "t4": "0.4%", "t200": "USA"},
    "P25": {"t0": "N K0DEMO", "t1": "TG 10200", "t2": "-78dBm", "t3": "0.4%", "t200": "USA"},
    "NXDN": {"t0": "N K0DEMO", "t1": "TG 65000", "t2": "-78dBm", "t3": "0.4%", "t200": "USA"},
    "M17": {"t0": "N K0DEMO","t1": "M17-USA A", "t2": "-78dBm", "t3": "0.4%", "t200": "USA"},
}
VOICE_WORST = {
    "DStar": {"t0": "N VA3ABCDE/ID51", "t1": "VA3ABCDE", "t2": "via XLX307 D", "t3": "-101dBm",
              "t4": "12.5%", "t200": "Unknown-Fusion Gateway"},
    "YSF": {"t0": "N VA3ABCDEFG", "t1": "DG-ID 127", "t2": "at VA3ABCDEFG", "t3": "-101dBm",
            "t4": "12.5%", "t200": "United States of America"},
    "P25": {"t0": "N VA3ABCDEFG", "t1": "TG 1234567", "t2": "-101dBm", "t3": "12.5%"},
    "NXDN": {"t0": "N VA3ABCDEFG", "t1": "TG 65519", "t2": "-101dBm", "t3": "12.5%"},
    "M17": {"t0": "N VA3ABCDEF", "t1": "M17-USA A", "t2": "-101dBm", "t3": "12.5%"},
}
ROW0, PITCH = 108, 48


def caption_block(pl, comps, y, name, txt, col, x=CX, w=76):
    """Caption row block: plate block (x, y+5, w, 26) + caption box inside it."""
    pl.block(x, y + 5, w, 26, P[col])
    box = (x + 2, y + 7, w - 6, 22)
    if name:
        comps[name] = CAP(box, txt, col, txt_maxl=6)
    else:
        pl.dev_caption(box, txt)


def page_voice(key):
    src_cap, rows, rssi, ber = VOICE[key]
    pl = Plate(key)
    comps = {}
    arm_bottom = 92
    header(pl, TITLE[key], DESC[key], MODE_COL[key], arm_bottom)
    pl.label((RAIL_X, TOP + TOP_BAR, RW, arm_bottom - TOP - TOP_BAR), src_cap, px=14)
    sig_y = ROW0 + len(rows) * PITCH
    rail(pl, 96, sig_y - 2, P["peach"], "ROUTE")
    rail(pl, sig_y + 2, sig_y + 40, P["ltblue"], "SIGNAL")
    cap = mode_footer(pl, key, sig_y + 44)
    # caller: flag + source + country
    comps["p1"] = PIC(CX, 36, 72, 50, flag=True,
                      note="flag (FLAGCODE timer); blank = picture-0019 (black)")
    comps["t0"] = C(130, 32, CR - 130, 38, "font-06", "orange", "black", txt_maxl=35)
    comps["t200"] = C(130, 72, CR - 130, 20, "font-00", "ltblue", "black", txt_maxl=30)
    # divider: segmented bar between caller and data panels
    segbar(pl, CX, CR, 96, 6, [(208, P["tan"], None), (110, P[MODE_COL[key]], None),
                               (None, P["lavender"], None)])
    for i, (cname, ctxt, fld) in enumerate(rows):
        y = ROW0 + i * PITCH
        caption_block(pl, comps, y, cname, ctxt, "tan")
        comps[fld] = C(134, y, CR - 134, 36, "font-06", "text", "black", txt_maxl=20)
    caption_block(pl, comps, sig_y, rssi[0], "RSSI", "ltblue")
    comps[rssi[1]] = C(134, sig_y, 140, 36, "font-06", "text", "black", txt_maxl=10)
    caption_block(pl, comps, sig_y, ber[0], "BER", "lavender", x=282, w=60)
    comps[ber[1]] = C(348, sig_y, CR - 348, 36, "font-06", "text", "black", txt_maxl=10)
    comps["tolets0"] = HIDDEN(300, 280, note="FLAGCODE substr scratch - hidden on black")
    lc = LOGO_COMP[key]
    comps[lc] = PIC(*cap, pic_png=pic_name(key, lc), replaces=ORIG_LOGO[key],
                    note="mode logo -> LCARS end cap (crop of plate)")
    sample = dict(VOICE_SAMPLE[key])
    extra = {"bg": True, "plate": f"{OUT_REL}/plate-{key}.png", "keep": ["FLAGCODE"],
             "replace_pictures": {ORIG_LOGO[key]: pic_name(key, lc),
                                  "picture-0019": f"{OUT_REL}/lcarspic-flag-blank.png"}}
    return pl, comps, extra, sample, VOICE_WORST[key]


# ---- DMR: two timeslots ----------------------------------------------------
DMR_SLOTS = [
    # Y0, colour, ts cap, src, alias, country, flag, tg cap, tg, tg name, rssi cap, rssi, ber cap, ber
    # talker alias: the host writes slot 1 to t8, slot 2 to t9 (Nextion.cpp, writeDMRTAInt)
    (32, "blue", "t300", "t0", "t8", "t200", "p1", "t301", "t1", "t10", "t302", "t4", "t303", "t6"),
    (164, "lavender", "t304", "t2", "t9","t202", "p2", "t305", "t3", "t11", "t306", "t5", "t307", "t7"),
]


def page_dmr():
    pl = Plate("DMR")
    comps = {}
    header(pl, "DMR", DESC["DMR"], MODE_COL["DMR"], 60)
    cap = mode_footer(pl, "DMR", 254)
    rail_spans = [(64, 158), (164, 250)]
    ts_font = "font-01" if pfont("font-01").getlength("TS2") <= 34 else "font-00"
    for (Y0, col, tsc, src, alias, ctry, flag, tgc, tg, tgn, rc, rs, bc, be), (r0, r1) in zip(
            DMR_SLOTS, rail_spans):
        slot = tsc and ("1" if src == "t0" else "2")
        rail(pl, r0, r1, P[col])
        comps[tsc] = CAP((RAIL_X + 2, r1 - 30, RW - 6, 26), "TS" + slot, col, fnt=ts_font,
                         txt_maxl=4, note=f"TS{slot} caption = the rail block itself")
        comps[flag] = PIC(CX, Y0 + 2, 72, 50, flag=True,
                          note=f"TS{slot} flag (TS{slot}_FLAGCODE timer)")
        comps[src] = C(130, Y0, CR - 130, 34, "font-06", "orange", "black", txt_maxl=35)
        comps[alias] = C(130, Y0 + 36, 268, 18, "font-04", "peach", "black", txt_maxl=40, new=True,
                         note=f"TS{slot} type + talker alias (layout>2); NOT in src35 - add")
        comps[ctry] = C(130, Y0 + 56, 268, 20, "font-00", "ltblue", "black", txt_maxl=30)
        pl.block(CX, Y0 + 80, 72, 26, P["tan"])
        comps[tgc] = CAP((CX + 2, Y0 + 82, 64, 22), "TG", "tan", txt_maxl=7)
        comps[tg] = C(130, Y0 + 78, 150, 30, "font-05", "text", "black", txt_maxl=16)
        comps[tgn] = C(130, Y0 + 108, 268, 18, "font-00", "ltblue", "black", txt_maxl=30, new=True,
                       note=f"TS{slot} talkgroup name (NextionDriver); NOT in src35 - add")
        for yy, cname, ctxt, fld in ((Y0 + 36, rc, "RSSI", rs), (Y0 + 82, bc, "BER", be)):
            pl.block(404, yy, CR - 404, 20, P[col])
            comps[cname] = CAP((406, yy + 1, CR - 404 - 6, 18), ctxt, col, txt_maxl=5)
            comps[fld] = C(404, yy + 22, CR - 404, 20, "font-04", "text", "black", txt_maxl=8)
    comps["tolets0"] = HIDDEN(300, 250, note="TS1 substr scratch - hidden on black")
    comps["tolets2"] = HIDDEN(316, 250, note="TS2 substr scratch - hidden on black")
    comps["p0"] = PIC(*cap, pic_png=pic_name("DMR", "p0"), replaces="picture-0007",
                      note="mode logo -> LCARS end cap (crop of plate)")
    sample = {"t0": "1 N K0DEMO", "t8": "N K0DEMO Alex", "t200": "USA", "t1": "TG 3100",
              "t10": "USA Nationwide", "t4": "-78dBm", "t6": "0.4%",
              "t2": "2 R VA0DEMO", "t9": "R VA0DEMO Marie", "t202": "Canada", "t3": "TG 302",
              "t11": "Canada Wide", "t5": "-101dBm", "t7": "1.2%"}
    worst = {"t0": "1 N VA3ABCDEFGHJ", "t2": "2 N VA3ABCDEFGHJ", "t1": "TG 3112345",
             "t3": "TG 3112345", "t9": "N VA3ABCD Jonathan Smithson",
             "t8": "N VA3ABCD Jonathan Smithson",
             "t10": "North America Regional", "t11": "North America Regional",
             "t200": "Unknown-Fusion Gateway", "t202": "Unknown-Fusion Gateway",
             "t4": "-101dBm", "t5": "-101dBm", "t6": "12.5%", "t7": "12.5%"}
    extra = {"bg": True, "plate": f"{OUT_REL}/plate-DMR.png",
             "keep": ["TS1_FLAGCODE", "TS2_FLAGCODE"],
             "replace_pictures": {"picture-0007": pic_name("DMR", "p0"),
                                  "picture-0019": f"{OUT_REL}/lcarspic-flag-blank.png"}}
    return pl, comps, extra, sample, worst


# ---- POCSAG ----------------------------------------------------------------
def page_pocsag():
    pl = Plate("POCSAG")
    comps = {}
    header(pl, "POCSAG", DESC["POCSAG"], MODE_COL["POCSAG"], 84)
    rail(pl, 88, 200, P["peach"], "TEXT")
    cap = mode_footer(pl, "POCSAG", 204)
    pl.block(CX, 35, 96, 30, P["tan"])
    # host sends "RIC: <n>" in t0, so this caption must not say RIC
    comps["t200"] = CAP((CX + 2, 37, 88, 26), "ADDRESS", "tan", txt_maxl=7)
    comps["t0"] = C(156, 32, CR - 156, 38, "font-06", "orange", "black", txt_maxl=24)
    segbar(pl, CX, CR, 76, 6, [(208, P["tan"], None), (110, P[MODE_COL["POCSAG"]], None),
                               (None, P["lavender"], None)])
    pl.block(CX, 90, 96, 30, P["magenta"])
    comps["t201"] = CAP((CX + 2, 92, 88, 26), "MESSAGE", "magenta", txt_maxl=7)
    comps["t1"] = C(CX, 124, CR - CX, 170, "font-01", "text", "black", txt_maxl=200, isbr=1,
                    note="message up to 200 chars; word-wrap on; 7 lines of Jost 24")
    comps["p0"] = PIC(*cap, pic_png=pic_name("POCSAG", "p0"), replaces="picture-0011",
                      note="mode logo -> LCARS end cap (crop of plate)")
    sample = {"t0": "RIC: 0224",
              "t1": "DAPNET: Net tonight 19:00 local on TG 3100, all welcome. "
                    "Check in via RF or hotspot."}
    worst = {"t0": "RIC: 2504009",
             "t1": ("DAPNET: " + "Severe weather watch for the county until 21:00 local. "
                    "Repeater net moved to TG 3100. Check in via RF or hotspot. "
                    "Emergency traffic has priority on all linked systems tonight. 73")[:200]}
    extra = {"bg": True, "plate": f"{OUT_REL}/plate-POCSAG.png",
             "replace_pictures": {"picture-0011": pic_name("POCSAG", "p0")}}
    return pl, comps, extra, sample, worst


# ---- Info ------------------------------------------------------------------
def page_info():
    pl = Plate("Info")
    comps = {}
    header(pl, "INFO", "ABOUT THIS HOTSPOT", "ltblue", 120)
    pl.label((RAIL_X, TOP + TOP_BAR, RW, 120 - TOP - TOP_BAR), "ABOUT", px=12)
    rail(pl, 124, 150, P["peach"], "MODES")
    rail(pl, 154, 250, P["lavender"], "HELP")
    pl.text(CX, 46, "WPSD DIGITAL VOICE HOTSPOT", 20, P["orange"], ay="mid",
            within=(CX, 32, CR - CX, 26))
    lines = ["MMDVM multi-mode digital voice modem, WPSD dashboard.",
             "Web dashboard: browse to the IP shown on the Home page.",
             "Mode pages open automatically when a call is received",
             "and return to Home when the modem goes idle."]
    for i, t in enumerate(lines):
        pl.text(CX, 68 + i * 16, t, 14, P["text"], weight=None, cond=1,
                within=(CX, 58, CR - CX, 67))
    mode_strip(pl, CX, CR, 128, 20, px=13)
    # controls legend
    pl.text(CX, 168, "HOME PAGE CONTROLS", 15, P["tan"], within=(CX, 158, 206, 20))
    for i, (col, word, what) in enumerate((("red", "POWER", "safe shutdown"),
                                           ("orange", "RESTART", "reboot the hotspot"),
                                           ("ltblue", "INFO", "this page"))):
        y = 184 + i * 24
        pl.block(CX, y, 66, 20, P[col])
        pl.label((CX, y, 66, 20), word, px=13, ay="mid")
        pl.text(126, y + 10, what, 14, P["text"], weight=None, cond=1,
                within=(126, y, 136, 20))
    # credits
    pl.text(266, 168, "CREDITS", 15, P["lavender"], within=(266, 158, CR - 266, 20))
    for i, t in enumerate(("MMDVMHost  ·  G4KLX", "WPSD  ·  W0CHP",
                           "Flags  ·  PD0DIB FLAG_CODE", "Fonts  ·  Jost, Roboto Mono")):
        pl.text(266, 192 + i * 18, t, 13, P["text"], weight=None, cond=1,
                within=(266, 180, CR - 266, 80))
    # bottom elbow; HOME is the end block of the bar
    elbow_bl(pl, 254, 248, P["tan"], BTN_BAR, R=20)
    pl.block(252, 288, 100, 30, P["peach"])
    b = (356, 288, CR - 356, 30)
    pl.block(*b, P["ltblue"], tr=15, br=15)
    pl.label(b, "HOME", px=17, pad=8, ay="mid", rcap=7)
    png = f"{OUT_REL}/lcarsbtn-Info-b0.png"
    comps["b0"] = dict(type="button", x=b[0], y=b[1], w=b[2], h=b[3], pic_png=png,
                       replaces="picture-0005", note="on b0.up: page MMDVM; pic = this block")
    comps["t200"] = HIDDEN(6, 158, "lavender", txt="",
                           note="'Home' caption superseded by the HOME block - hidden in rail")
    extra = {"bg": True, "plate": f"{OUT_REL}/plate-Info.png",
             "replace_pictures": {"picture-0005": png}}
    return pl, comps, extra, {}, {}


# ---- WPSD boot splash ------------------------------------------------------
def page_wpsd():
    pl = Plate("WPSD")
    header(pl, "WPSD", "DIGITAL VOICE DASHBOARD", "ltblue", 120)
    rail(pl, 124, 190, P["peach"])
    rail(pl, 194, 250, P["lavender"])
    elbow_bl(pl, 254, 170, P["tan"], BOT_BAR)
    pl.block(174, BOT - BOT_BAR, 202, BOT_BAR, P["peach"])
    pl.block(380, BOT - BOT_BAR, CR - 380, BOT_BAR, P["orange"], tr=10, br=10)
    pl.text(60, 120, "WPSD", 104, P["orange"], ax="l", ay="base", weight="Bold", cond=0.8,
            within=(CX, 32, CR - CX, 100))
    pl.text(60, 158, "MMDVM MULTI-MODE DIGITAL VOICE MODEM", 19, P["peach"], ax="l", ay="mid",
            within=(CX, 144, CR - CX, 28))
    pl.text(60, 194, "STARTING…", 24, P["ltblue"], ax="l", ay="mid",
            within=(CX, 178, CR - CX, 32))
    segbar(pl, CX, CR, 222, 8, [(150, P["orange"], None), (70, P["tan"], None),
                                (110, P["ltblue"], None), (None, P["lavender"], None)])
    mode_strip(pl, CX, CR, 246, 20, px=13)
    comps = {"p0": PIC(0, 0, W, H, pic_png=f"{OUT_REL}/plate-WPSD.png", replaces="picture-0001",
                       note="full-page splash; WPSD.nx dim ramp untouched")}
    extra = {"bg": False, "plate": f"{OUT_REL}/plate-WPSD.png",
             "replace_pictures": {"picture-0001": f"{OUT_REL}/plate-WPSD.png"}}
    return pl, comps, extra, {}, {}


# ================================================================ preview ===
def sample_flag(w=72, h=50):
    try:
        return Image.open(os.path.join(SRC_PICS, "picture-0246.png")).convert("RGB").resize((w, h))
    except Exception:
        im = Image.new("RGB", (w, h), (178, 34, 52))
        d = ImageDraw.Draw(im)
        for i in range(0, h, 8):
            d.rectangle((0, i + 4, w, i + 7), fill=(240, 240, 240))
        d.rectangle((0, 0, 30, 26), fill=(60, 59, 110))
        return im


def wrap(f, txt, width):
    words, lines, cur = txt.split(), [], ""
    for wd in words:
        nxt = (cur + " " + wd).strip()
        if f.getlength(nxt) <= width - 2:
            cur = nxt
        else:
            lines.append(cur)
            cur = wd
    lines.append(cur)
    return lines


def preview(plate, comps, sample):
    im = plate.copy()
    for name, c in comps.items():
        t = c.get("type")
        if t == "button":
            im.paste(Image.open(os.path.join(HERE, c["pic_png"])).convert("RGB"), (c["x"], c["y"]))
            continue
        if t == "picture":
            if c.get("flag"):
                im.paste(sample_flag(), (c["x"], c["y"]))
            continue
        txt = sample.get(name, c.get("txt", ""))
        box = Image.new("RGB", (c["w"], c["h"]), rgb(c["bco"]))
        td = ImageDraw.Draw(box)
        f = pfont(c["font"])
        if c.get("isbr"):
            lh = FONTMAP[c["font"]][1]
            for i, ln in enumerate(wrap(f, txt, c["w"])):
                td.text((1, i * lh), ln, font=f, fill=rgb(c["pco"]))
        else:
            tw = f.getlength(txt)
            tx = {0: 1, 1: (c["w"] - tw) / 2, 2: c["w"] - tw - 1}[c.get("xcen", 0)]
            td.text((tx, c["h"] / 2), txt, font=f, fill=rgb(c["pco"]), anchor="lm")
        im.paste(box, (c["x"], c["y"]))
    return im


# ================================================================== checks ==
# Calls of real people: never in a sample, for whatever stands beside them is made up.
REAL_CALLS = "K9POP", "SP2EOE", "KF0BBG", "9V1PL", "VA3XYZ", "KR4FOF"
REQUIRED_NEW = {"MMDVM": {"t4", "t5", "t21", "t22", "t23"}, "DMR": {"t8", "t9", "t10", "t11"}}
REQUIRED_PICS = {"MMDVM": {"picture-0000", "picture-0002", "picture-0003", "picture-0004"},
                 "Info": {"picture-0005"}, "WPSD": {"picture-0001"}}
for _k, _p in ORIG_LOGO.items():
    REQUIRED_PICS[_k] = {_p} | ({"picture-0019"} if _k != "POCSAG" else set())


def check(page, plate, comps, sample, worst, extra):
    probs = []
    px = plate.load()
    for name, c in comps.items():
        x, y, w, h = c["x"], c["y"], c["w"], c["h"]
        if x < 0 or y < 0 or x + w > W or y + h > H:
            probs.append(f"{page}.{name}: off-canvas")
            continue
        for k in ("pco", "bco"):
            if k in c and not is565(c[k]):
                probs.append(f"{page}.{name}: {k} {c[k]} not RGB565")
        want = None
        if c.get("type") == "text":
            want = rgb(c["bco"])
            on_black = c["bco"] == BLACK
            if not c.get("hidden"):
                if on_black and c["pco"] == BLACK:
                    probs.append(f"{page}.{name}: black text on black")
                if not on_black and c["pco"] != BLACK:
                    probs.append(f"{page}.{name}: text on a colour block must be black")
        elif c.get("flag"):
            want = rgb(BLACK)
        if want:
            bad = next(((xx, yy) for yy in range(y, y + h) for xx in range(x, x + w)
                        if px[xx, yy] != want), None)
            if bad:
                probs.append(f"{page}.{name}: plate {px[bad]} != bco {want} at {bad}")
        if c.get("type") == "picture" and c.get("pic_png", "").startswith(f"{OUT_REL}/lcarspic"):
            pim = Image.open(os.path.join(HERE, c["pic_png"]))
            if pim.size != (w, h):
                probs.append(f"{page}.{name}: png {pim.size} != comp {w}x{h}")
    names = [n for n in comps if not (page in ("MMDVM", "WPSD") and n == "p0")]
    for i, a in enumerate(names):
        A = comps[a]
        for b in names[i + 1:]:
            B = comps[b]
            if (A["x"] < B["x"] + B["w"] and B["x"] < A["x"] + A["w"]
                    and A["y"] < B["y"] + B["h"] and B["y"] < A["y"] + A["h"]):
                probs.append(f"{page}: overlap {a} / {b}")
    fit = list(sample.items()) + list(worst.items())
    fit += [(n, c["txt"]) for n, c in comps.items() if c.get("txt")]
    probs += [f"{page}.{n}: '{t}' has the call of a real person" for n, t in fit
              if any(call in t.upper() for call in REAL_CALLS)]
    for name, txt in fit:
        c = comps.get(name)
        if not c or c.get("type") != "text":
            continue
        f = pfont(c["font"])
        if c.get("isbr"):
            n = len(wrap(f, txt, c["w"]))
            if n * FONTMAP[c["font"]][1] > c["h"]:
                probs.append(f"{page}.{name}: {n} wrapped lines exceed {c['h']}px")
            if len(txt) > c.get("txt_maxl", 0):
                probs.append(f"{page}.{name}: sample longer than txt_maxl")
            continue
        if f.getlength(txt) > c["w"] - 2:
            probs.append(f"{page}.{name}: '{txt}' ({f.getlength(txt):.0f}px) wider than {c['w']}px")
        if FONTMAP[c["font"]][1] > c["h"] and not c.get("hidden"):
            probs.append(f"{page}.{name}: font taller than box")
    for n in REQUIRED_NEW.get(page, ()):
        if not comps.get(n, {}).get("new"):
            probs.append(f"{page}: required new component {n} missing / not new=true")
    missing_pics = REQUIRED_PICS.get(page, set()) - set(extra.get("replace_pictures", {}))
    if missing_pics:
        probs.append(f"{page}: replace_pictures lacks {sorted(missing_pics)}")
    return probs


def main():
    os.makedirs(OUT, exist_ok=True)
    Image.new("RGB", (72, 50), rgb(BLACK)).save(os.path.join(OUT, "lcarspic-flag-blank.png"))
    builders = {"MMDVM": page_mmdvm, "DMR": page_dmr, "POCSAG": page_pocsag,
                "Info": page_info, "WPSD": page_wpsd}
    for k in VOICE:
        builders[k] = (lambda k=k: page_voice(k))

    inv = json.load(open(INVENTORY))
    pages_json, problems, previews, ratios = {}, [], [], {}
    for page in PAGES:
        pl, comps, extra, sample, worst = builders[page]()
        problems += pl.probs
        plate = pl.save(os.path.join(OUT, f"plate-{page}.png"))
        for c in comps.values():   # logo pics + buttons are crops of the plate
            png = c.get("pic_png", "")
            if os.path.basename(png).startswith(("lcarspic-", "lcarsbtn-")):
                plate.crop((c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"])).save(
                    os.path.join(HERE, png))
        problems += check(page, plate, comps, sample, worst, extra)
        missing = sorted({r["name"] for r in inv[page]} - set(comps))
        if missing:
            problems.append(f"{page}: inventory components not laid out: {missing}")
        ratios[page] = pl.chrome_ratio()
        if ratios[page] > 0.30:
            problems.append(f"{page}: chrome {ratios[page]:.0%} of frame (> 30 %)")
        pv = preview(plate, comps, sample)
        pv.save(os.path.join(OUT, f"preview-{page}.png"))
        previews.append((page, pv))
        comps_out = {n: {k: v for k, v in c.items() if k != "hidden"} for n, c in comps.items()}
        pages_json[page] = dict(extra, components=comps_out)

    cols, gap = 2, 6
    rows = (len(previews) + 1) // 2
    sheet = Image.new("RGB", (cols * W + (cols + 1) * gap, rows * (H + 18) + gap), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    for i, (page, pv) in enumerate(previews):
        x = gap + (i % cols) * (W + gap)
        y = gap + (i // cols) * (H + 18)
        d.text((x, y), page, fill=(255, 255, 255))
        sheet.paste(pv, (x, y + 14))
    sheet.save(os.path.join(OUT, "preview-all.png"))

    doc = {
        "size": [W, H],
        "palette": P,
        "palette_canonical": OKUDA,
        "notes": [
            "Same schema as fb1/fb_all_layout.json; paths are relative to this folder.",
            "bg=true: insert the page plate as a full-page picture, FIRST (bottom) component.",
            "MMDVM and WPSD: bg=false - p0 already is the full page; replace picture-0000/0001.",
            "replace_pictures: overwrite those picture files in place (same index) - DMR.nx uses "
            "raw picture index 287, so never insert pictures mid-list; append new bg plates.",
            "Button / logo pictures are crops of the plate at the comp rect (w/h = png size).",
            "new=true components do not exist in src35: add as text, txt=''.",
            "Captions carry 'txt'; xcen=2 = right-aligned black text inside a colour block.",
            "Hidden comps (t203-t205 MMDVM, t200 Info, tolets*) have pco == bco.",
            "Timers (FLAGCODE, TS1_FLAGCODE, TS2_FLAGCODE) and tolets* must stay.",
        ],
        "pages": pages_json,
    }
    with open(os.path.join(HERE, "lcars_layout.json"), "w") as fh:
        json.dump(doc, fh, indent=2, ensure_ascii=False)
    print(f"wrote {OUT_REL}/plate-*.png, {OUT_REL}/preview-*.png, lcars_layout.json")
    print("chrome share: " + ", ".join(f"{p} {r:.0%}" for p, r in ratios.items()))
    for p in problems:
        print("WARN", p)
    print("checks:", "OK" if not problems else f"{len(problems)} warning(s)")


if __name__ == "__main__":
    main()
