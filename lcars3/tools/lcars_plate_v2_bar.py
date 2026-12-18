#!/usr/bin/env python3
"""LCARS retheme v2 - plates + layout for all ten WPSD Nextion pages.

Usage:  python3 lcars_plate_v2.py
Writes (under this folder; v1 in ./v1 is never touched):
  out-lcars-v2/plate-<Page>.png       480x320 background plate per page
  out-lcars-v2/preview-<Page>.png     plate + sample host text (samples live ONLY here)
  out-lcars-v2/blank-<Page>.png       blank-text test: frame only, no text at all
  out-lcars-v2/preview-all.png, blank-all.png   contact sheets
  out-lcars-v2/lcarspic-*.png / lcarsbtn-*.png  logo / button pictures (plate crops)
  lcars_layout_v2.json                same schema as fb1/fb_all_layout.json

What changed from v1 (see notes_v2.md), driven by addendum.md:
  * Two-panel Okuda composition: an upper panel closed by a bottom-left elbow
    and a lower panel opened by a top-left elbow, facing across a 6 px split.
    The rail starts with an exposed rounded terminal and every bar ends in one.
  * Readouts (RSSI/BER, RX/TX, RIC) sit in INSET CUTOUTS cut into the elbow
    bars: a caption segment whose colour continues as a thin strip under the
    window, joined by a small concave fillet. Metrics are now part of the frame.
  * Row captions are RAIL TABS - rail blocks that step out into the field
    (squared continuations), not floating labelled rectangles. No free-floating
    block is left in the working field.
  * Palette = official LCARS names (leonawicz/trekcolors, lcars_2357 first).
    neon-carrot (orange) and chestnut-rose (red) are reserved for
    warning/critical: RESTART and POWER only.
  * Elbow construction unchanged (it was right): one shape, rounded outer
    corner, concave fillet ADDED outside the arc; probes verify it per elbow.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_REL = "out-lcars-v2"
OUT = os.path.join(HERE, OUT_REL)
LAYOUT_JSON = os.path.join(HERE, "lcars_layout_v2.json")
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


LCARS = {   # official names + hex (leonawicz/trekcolors); 'text' = spec body text
    "black": "#000000", "text": "#CCCCCC",
    # lcars_2357 series
    "pale-canary": "#FFFF99", "tanoi": "#FFCC99", "golden-tanoi": "#FFCC66",
    "neon-carrot": "#FF9933", "eggplant": "#664466", "lilac": "#CC99CC",
    "anakiwa": "#99CCFF", "mariner": "#3366CC", "bahama-blue": "#006699",
    # other official names used
    "blue-bell": "#9999CC", "melrose": "#9999FF", "hopbush": "#CC6699",
    "chestnut-rose": "#CC6666", "danub": "#6688CC",
    # ported from v1 for the top bar
    "orange": "#FF9933", "peach": "#FFCC99", "gold": "#FFCC66", "tan": "#CC9966",
    "ltblue": "#9999CC",  # v1 name == official blue-bell
}
P = {k: q565(v) for k, v in LCARS.items()}
BLACK = P["black"]

# Roles (one meaning per colour):
#   golden-tanoi / tanoi  frame chrome (elbows, rail, tabs)
#   lilac, eggplant, blue-bell, bahama-blue  secondary frame segments / rail
#   anakiwa  receive (RX caption, secondary values: country, TG name)
#   blue-bell / melrose  signal captions (RSSI / BER)
#   hopbush  TX caption
#   neon-carrot  WARNING only (RESTART)     chestnut-rose  CRITICAL only (POWER)
#   pale-canary  primary values on black (callsigns, RIC)
MODE_ORDER = ["DMR", "DStar", "YSF", "P25", "NXDN", "POCSAG", "M17"]
MODE_COL = {"DMR": "danub", "DStar": "blue-bell", "YSF": "pale-canary", "P25": "anakiwa",
            "NXDN": "melrose", "POCSAG": "hopbush", "M17": "lilac"}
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
RAIL_X, RW = 2, 44            # rail x 2..46 (~14 % of the short edge)
RAIL_R = RAIL_X + RW          # 46
CX, CR = 52, 478              # working field x 52..478
TOP, BOT = 4, 318
R_EL, FR = 20, 10             # elbow outer radius, main inner fillet radius
GAP = 4
TAB_R = 112                   # rail tabs step out to x 112; values start at 118
VX = 118
TOP_BAR = 26                  # v1 header bar height
LEAD_END = 200                # v1 header lead end


def s(v):
    return int(round(v * S))


# ----------------------------------------------------------------- fonts ----
FONTMAP = {"font-00": ("Jost", 16), "font-01": ("Jost", 24), "font-02": ("Jost", 32),
           "font-03": ("Jost", 40), "font-04": ("RM", 16), "font-05": ("RM", 24),
           "font-06": ("RM", 32), "font-07": ("RM", 40)}
_fc, _pf = {}, {}


def art_font(px, weight="SemiBold", mono=False):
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
    face, px = FONTMAP[fid]
    if (face, px) not in _pf:
        _pf[(face, px)] = ImageFont.truetype(
            os.path.join(FONTS, "Jost.ttf" if face == "Jost" else "RobotoMono.ttf"), px)
    return _pf[(face, px)]


# ----------------------------------------------------------------- plate ----
class Plate:
    NO_TEXT = False             # blank-text test switch

    def __init__(self, page):
        self.page = page
        self.im = Image.new("RGB", (W * S, H * S), rgb(BLACK))
        self.chrome = Image.new("L", self.im.size, 0)
        self.probs = []
        self.probes = []        # elbow fillet probes

    def _paint(self, m, org, col):
        self.im.paste(Image.new("RGB", m.size, rgb(col)), org, m)
        self.chrome.paste(255, (org[0], org[1], org[0] + m.width, org[1] + m.height), m)

    def chrome_ratio(self):
        return 1 - self.chrome.histogram()[0] / (W * H * S * S)

    def block(self, x, y, w, h, col, tl=0, tr=0, bl=0, br=0):
        """Flat block; only the listed (outer) corners are rounded.  A radius larger
        than the block's height is allowed: it is clipped to the same circle the
        adjoining elbow arm uses, so the union stays one shape."""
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
        """ADD material outside the arc in an inner corner (concave fillet); the
        circle's interior stays empty.  Never a punched black notch.
        tl: corner (cx,cy) = vertical edge / underside of a bar, square below-right.
        bl: corner (cx,cy) = vertical edge / top of a bar, square above-right."""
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

    def text(self, x, y, txt, px, col, ax="l", ay="mid", weight="SemiBold", cond=0.86,
             track=0.0, within=None):
        if Plate.NO_TEXT:
            return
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
                self.probs.append(f"{self.page}: text '{txt}' overflows {within} "
                                  f"(ink {tuple(round(v, 1) for v in ink)})")

    def label(self, rect, txt, px=12, pad=4, col=BLACK, ay="base", rcap=0, cond=0.86):
        """LCARS block label: black, right-aligned, bottom edge of the block."""
        x, y, w, h = rect
        right = x + w - pad - rcap
        yy = y + h - pad if ay == "base" else y + h / 2
        self.text(right, yy, txt, px, col, ax="r", ay=ay, within=rect, cond=cond)

    def dev_caption(self, box, txt, col=BLACK):
        """Static caption drawn like a device caption (Jost 16 regular, right-aligned)."""
        x, y, w, h = box
        if pfont("font-00").getlength(txt) > w - 2:
            self.probs.append(f"{self.page}: static caption '{txt}' too wide for {w}px")
        self.text(x + w, y + h / 2, txt, 16, col, ax="r", weight=None, cond=1,
                  within=(x - 2, y, w + 2, h))

    def save(self, path):
        im = self.im.resize((W, H), Image.BOX)    # BOX keeps flat areas exactly flat
        im.save(path)
        return im


# ------------------------------------------------------------- LCARS kit ----
def elbow_tl(pl, top, arm_bottom, bar_h, lead_end, col, R=R_EL, fr=FR):
    """Top-left elbow (opens a panel): arm x 2..46 top..arm_bottom + bar top..top+bar_h
    to lead_end.  One shape: same colour, flush, shared outer circle, added fillet."""
    pl.block(RAIL_X, top, RW, arm_bottom - top, col, tl=R)
    pl.block(RAIL_X, top, lead_end - RAIL_X, bar_h, col, tl=R)
    pl.fillet(RAIL_R, top + bar_h, fr, col, "tl")
    pl.probes.append(("tl", RAIL_R, top + bar_h, fr, col))


def elbow_bl(pl, arm_top, bar_top, bar_bottom, lead_end, col, R=R_EL, fr=FR):
    """Bottom-left elbow (closes a panel): arm arm_top..bar_bottom + bar
    bar_top..bar_bottom to lead_end."""
    pl.block(RAIL_X, arm_top, RW, bar_bottom - arm_top, col, bl=R)
    pl.block(RAIL_X, bar_top, lead_end - RAIL_X, bar_bottom - bar_top, col, bl=R)
    pl.fillet(RAIL_R, bar_top, fr, col, "bl")
    pl.probes.append(("bl", RAIL_R, bar_top, fr, col))


def rail_top(pl, col, label=None, y1=44):
    """Rail start: exposed rounded terminal (semicircular top)."""
    pl.block(RAIL_X, TOP, RW, y1 - TOP, P[col], tl=RW / 2, tr=RW / 2)
    if label:
        pl.label((RAIL_X, TOP, RW, y1 - TOP), label, px=13)


def rail(pl, y0, y1, col, txt=None):
    pl.block(RAIL_X, y0, RW, y1 - y0, col)
    if txt:
        pl.label((RAIL_X, y0, RW, y1 - y0), txt, px=12, cond=0.8)


def tab(pl, y, h, col):
    """Rail tab: a rail block stepping out into the field to x 112 (squared)."""
    pl.block(RAIL_X, y, TAB_R - RAIL_X, h, P[col])


def terminal(pl, x, y, h, col):
    """Exposed rounded terminal at the free (right) end of a bar."""
    pl.block(x, y, CR - x, h, col, tr=h / 2, br=h / 2)
    return (x, y, CR - x, h)


def lead_title(pl, rect, title, px=20):
    x, y, w, h = rect
    pl.text(x + w - 6, y + h / 2, title, px, BLACK, ax="r", within=rect)


def segbar(pl, x0, x1, y, h, segs, px=13):
    """Squared segments with 4 px gaps; the last one is a rounded terminal."""
    fixed = sum(w for w, _, _ in segs if w) + GAP * (len(segs) - 1)
    grow = max(0, (x1 - x0) - fixed)
    rects, x = [], x0
    for i, (w, col, lab) in enumerate(segs):
        w = w or grow
        r = h / 2 if i == len(segs) - 1 else 0
        pl.block(x, y, w, h, col, tr=r, br=r)
        if lab:
            pl.label((x, y, w, h), lab, px=px, rcap=r * 0.6)
        rects.append((x, y, w, h))
        x += w + GAP
    return rects


def header(pl, title, desc, seg_col, arm_bottom, seg1_w=172, lead_col="orange"):
    """v1-style top bar: elbow + black title segment + gold segment + capsule cap."""
    elbow_tl(pl, TOP, arm_bottom, TOP_BAR, LEAD_END, P[lead_col], R=22, fr=FR)
    pl.text(LEAD_END - 9, TOP + TOP_BAR / 2, title, 22, BLACK, ax="r",
            within=(RAIL_R, TOP, LEAD_END - RAIL_R, TOP_BAR))
    return segbar(pl, LEAD_END + GAP, CR, TOP, TOP_BAR,
                  [(seg1_w, P[seg_col], desc), (60, P["peach"], None), (None, P["tan"], None)])


def mode_strip(pl, x0, y, h, px=13):
    """The 7 modes as the segments of an elbow bar (lead ends at x0-4)."""
    n = len(MODE_ORDER)
    w = (CR - x0 - GAP * (n - 1)) // n
    segs = [(w, P[MODE_COL[k]], TITLE[k]) for k in MODE_ORDER]
    segs[-1] = (None, segs[-1][1], segs[-1][2])
    segbar(pl, x0, CR, y, h, segs, px=px)


def cap_window(pl, x, y, h, seg_w, win_w, col, open_side="top", strip=6, cap_font="font-00"):
    """Inset cutout: caption segment (full bar height) whose colour continues as a
    thin strip along the far side of a black window cut into the bar; a small
    concave fillet joins segment and strip.  The readout box sits in the window,
    so the metric is part of the frame.  Returns (caption_box, value_box, next_x)."""
    pl.block(x, y, seg_w, h, col)
    wx = x + seg_w
    if open_side == "top":           # field above: strip at the bottom
        sy = y + h - strip
        pl.block(wx, sy, win_w, strip, col)
        pl.fillet(wx, sy, 4, col, "bl")
        vy = y
    else:                            # field below: strip on top
        pl.block(wx, y, win_w, strip, col)
        pl.fillet(wx, y + strip, 4, col, "tl")
        vy = y + strip
    ch = 22 if cap_font == "font-00" else 24
    cap_box = (x + 2, y + (h - ch) // 2, seg_w - 6, ch)
    val_box = (wx + 4, vy, win_w - 6, h - strip)
    return cap_box, val_box, wx + win_w + GAP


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
# Each builder returns (Plate, components, extra_json, sample, worst)

# ---- MMDVM (page 0, idle) --------------------------------------------------
MMDVM_SAMPLE = {"t0": "K9POP 3182126", "t1": "Listening...", "t2": "12/17/26 13:45:22",
                "t3": "192.168.100.146", "t4": "K9POP", "t5": "3182126", "t20": "42°C",
                "t30": "445.0000", "t32": "440.0000", "t31": "Mesa, AZ", "t21": "1200 MHz",
                "t22": "0.42 0.37 0.21", "t23": "32%"}
MMDVM_WORST = {"t2": "12/17/2026 13:45:22", "t0": "VA3ABCD 3021234", "t1": "Listening ...",
               "t3": "192.168.100.200", "t30": "1296.0000", "t32": "1296.0000",
               "t4": "VA3ABCD", "t5": "3021234"}


def page_mmdvm():
    pl = Plate("MMDVM")
    comps = {}
    # v1-style top bar with date+time in the gold segment
    segs = header(pl, "MMDVM", None, "gold", 100, seg1_w=176)
    sx, sy, sw, sh = segs[0]
    comps["t2"] = C(sx + 4, sy + 3, sw - 10, sh - 6, "font-00", "black", "gold", xcen=2,
                    txt_maxl=20, note="date+time '%x %X' live in the header segment")
    # upper panel: identity + status; RF readouts in the closing elbow bar
    comps["t0"] = C(CX, 32, CR - CX, 38, "font-02", "pale-canary", "black", txt_maxl=30,
                    note="owner call + ID")
    comps["t1"] = C(CX, 72, 230, 28, "font-01", "tanoi", "black", txt_maxl=35, note="status")
    elbow_bl(pl, 76, 106, 136, 60, P["tanoi"])
    cb, vb, x = cap_window(pl, 64, 106, 30, 40, 142, P["anakiwa"], cap_font="font-01")
    comps["t201"] = CAP(cb, "RX", "anakiwa", fnt="font-01", txt_maxl=3)
    comps["t30"] = C(*vb, "font-05", "text", "black", txt_maxl=15, note="RX frequency")
    cb, vb, x = cap_window(pl, x, 106, 30, 40, 142, P["hopbush"], cap_font="font-01")
    comps["t200"] = CAP(cb, "TX", "hopbush", fnt="font-01", txt_maxl=3)
    comps["t32"] = C(*vb, "font-05", "text", "black", txt_maxl=15, note="TX frequency")
    terminal(pl, x, 106, 30, P["blue-bell"])
    # lower panel: the opening elbow bar IS the mode strip; station rows on rail tabs
    elbow_tl(pl, 142, 170, 20, 56, P["lilac"], fr=8)
    mode_strip(pl, 60, 142, 20)
    rows = [174, 200, 226, 252]
    left = [("CALL", "t4", "pale-canary", dict(new=True, txt_maxl=10,
                                                note="owner call (layout>2); NOT in src35 - add")),
            ("DMR ID", "t5", "text", dict(new=True, txt_maxl=10,
                                          note="owner DMR ID (layout>2); NOT in src35 - add")),
            ("QTH", "t31", "text", dict(txt_maxl=35)),
            ("IP", "t3", "text", dict(txt_maxl=35))]
    for i, (y, (cap, fld, col, ex)) in enumerate(zip(rows, left)):
        tab(pl, y, 22, "tanoi" if i % 2 == 0 else "golden-tanoi")
        pl.dev_caption((6, y + 2, 100, 18), cap)
        comps[fld] = C(VX, y, 172, 22, "font-00", col, "black", **ex)
    right = [(None, "t20", dict(txt_maxl=20)),
             ("CPU", "t21", dict(new=True, txt_maxl=20, note="CPU clock (NextionDriver); NOT in src35")),
             ("LOAD", "t22", dict(new=True, txt_maxl=20, note="load average (NextionDriver); NOT in src35")),
             ("DISK", "t23", dict(new=True, txt_maxl=20, note="disk free (NextionDriver); NOT in src35"))]
    for y, (cap, fld, ex) in zip(rows, right):
        if cap:
            pl.dev_caption((296, y + 2, 50, 18), cap, col=P["lilac"])
        else:
            comps["t202"] = C(296, y + 2, 50, 18, "font-00", "lilac", "black", xcen=2,
                              txt="TEMP", txt_maxl=9, note="CPU temperature caption")
        comps[fld] = C(350, y, CR - 350, 22, "font-00", "text", "black", **ex)
    # bottom elbow = control bar; buttons are labelled blocks (crops of the plate)
    elbow_bl(pl, 278, 288, 318, 144, P["lilac"])
    pl.label((RAIL_X, 288, 142, 30), "CONTROL", px=14, ay="mid", pad=8)
    btns = [("b0", (148, 288, 100, 30), "chestnut-rose", "POWER", "picture-0002",
             "on b0: poweroff frame (critical colour)"),
            ("b1", (252, 288, 100, 30), "neon-carrot", "RESTART", "picture-0003",
             "on b1: reboot frame (warning colour)"),
            ("b2", (356, 288, CR - 356, 30), "blue-bell", "INFO", "picture-0004",
             "on b2: page Info")]
    rp = {"picture-0000": f"{OUT_REL}/plate-MMDVM.png"}
    for b, (x, y, w, h), col, word, pid, note in btns:
        r = h / 2 if b == "b2" else 0
        pl.block(x, y, w, h, P[col], tr=r, br=r)
        pl.label((x, y, w, h), word, px=17, pad=8, ay="mid", rcap=r * 0.5)
        png = f"{OUT_REL}/lcarsbtn-MMDVM-{b}.png"
        comps[b] = dict(type="button", x=x, y=y, w=w, h=h, pic_png=png, replaces=pid,
                        note=note + "; pic & pic2 = this block (crop of plate)")
        rp[pid] = png
    for i, n in enumerate(("t203", "t204", "t205")):
        comps[n] = HIDDEN(6 + i * 12, 282, "lilac", txt="",
                          note="caption superseded by the labelled button - hidden in the elbow arm")
    comps["p0"] = PIC(0, 0, W, H, pic_png=f"{OUT_REL}/plate-MMDVM.png", replaces="picture-0000",
                      note="p0 IS the full-page plate")
    extra = {"bg": False, "plate": f"{OUT_REL}/plate-MMDVM.png", "replace_pictures": rp}
    return pl, comps, extra, dict(MMDVM_SAMPLE), dict(MMDVM_WORST)


# ---- single-caller voice pages ----------------------------------------------
VOICE = {
    # src caption, route rows (caption comp|None, caption text, field), rssi, ber
    "DStar": ("MY", [("t300", "UR", "t1"), ("t301", "VIA", "t2")], ("t302", "t3"), ("t303", "t4")),
    "YSF":   ("SRC", [("t201", "DG-ID", "t1"), (None, "ORIGIN", "t2")], ("t202", "t3"), ("t203", "t4")),
    "P25":   ("SRC", [("t201", "DEST", "t1")], ("t202", "t2"), ("t203", "t3")),
    "NXDN":  ("SRC", [("t201", "DEST", "t1")], ("t202", "t2"), ("t203", "t3")),
    "M17":   ("SRC", [("t201", "DEST", "t1")], ("t202", "t2"), ("t203", "t3")),
}
VOICE_SAMPLE = {
    "DStar": {"t0": "N K9POP   /ID51", "t1": "CQCQCQ", "t2": "via REF030 C", "t3": "-78dBm",
              "t4": "0.4%", "t200": "USA"},
    "YSF": {"t0": "N K9POP", "t1": "DG-ID 0", "t2": "at AMERICALINK", "t3": "-78dBm",
            "t4": "0.4%", "t200": "USA"},
    "P25": {"t0": "N K9POP", "t1": "TG 10200", "t2": "-78dBm", "t3": "0.4%", "t200": "USA"},
    "NXDN": {"t0": "N K9POP", "t1": "TG 65000", "t2": "-78dBm", "t3": "0.4%", "t200": "USA"},
    "M17": {"t0": "N K9POP", "t1": "M17-USA A", "t2": "-78dBm", "t3": "0.4%", "t200": "USA"},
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
ROW0, PITCH = 158, 40


def signal_bar(pl, comps, y, rssi, ber, rssi_col, term_col):
    """Closing-bar readouts: RSSI + BER windows cut into the bar, then a terminal."""
    cb, vb, x = cap_window(pl, 128, y, 30, 52, 112, P[rssi_col])
    comps[rssi[0]] = CAP(cb, "RSSI", rssi_col, txt_maxl=5)
    comps[rssi[1]] = C(*vb, "font-05", "text", "black", txt_maxl=10)
    cb, vb, x = cap_window(pl, x, y, 30, 44, 92, P["melrose"])
    comps[ber[0]] = CAP(cb, "BER", "melrose", txt_maxl=4)
    comps[ber[1]] = C(*vb, "font-05", "text", "black", txt_maxl=10)
    return terminal(pl, x, y, 30, P[term_col])


def lower_thin_bar(pl, top, arm_bottom, key, col="golden-tanoi"):
    elbow_tl(pl, top, arm_bottom, 12, 200, P[col], fr=8)
    segbar(pl, 204, CR, top, 12, [(60, P["eggplant"], None), (150, P[MODE_COL[key]], None),
                                  (None, P["tanoi"], None)])


def mode_bottom(pl, key, arm_top, lead_txt):
    """Closing bottom elbow: lead with a caption, eggplant segment, identity terminal
    (= the replacement for the old mode logo picture)."""
    elbow_bl(pl, arm_top, 292, BOT, 200, P["golden-tanoi"])
    pl.label((RAIL_X, 292, 198, 26), lead_txt, px=14, ay="mid", pad=8)
    pl.block(204, 292, 150, 26, P["eggplant"])
    return terminal(pl, 358, 292, 26, P[MODE_COL[key]])


def page_voice(key):
    src_cap, rows, rssi, ber = VOICE[key]
    pl = Plate(key)
    comps = {}
    # v1-style top bar
    header(pl, TITLE[key], DESC[key], MODE_COL[key], 92)
    pl.label((RAIL_X, TOP + TOP_BAR, RW, 92 - TOP - TOP_BAR), src_cap, px=14)
    # upper panel: caller; signal readouts tucked into its closing elbow bar
    comps["p1"] = PIC(CX, 36, 72, 50, flag=True,
                      note="flag (FLAGCODE timer); blank = picture-0019 (black)")
    comps["t0"] = C(130, 32, CR - 130, 36, "font-06", "pale-canary", "black", txt_maxl=35)
    comps["t200"] = C(130, 70, CR - 130, 20, "font-00", "anakiwa", "black", txt_maxl=30)
    elbow_bl(pl, 76, 94, 124, 124, P["tanoi"])
    lead_title(pl, (RAIL_R, 94, 124 - RAIL_R, 30), TITLE[key])
    signal_bar(pl, comps, 94, rssi, ber, "blue-bell", "golden-tanoi")
    # lower panel: route rows on rail tabs
    lower_thin_bar(pl, 130, 154, key)
    tab_cols = ["tanoi", "lilac"]
    for i, (cname, ctxt, fld) in enumerate(rows):
        y = ROW0 + i * PITCH
        tab(pl, y, 36, tab_cols[i])
        box = (6, y + 7, 100, 22)
        if cname:
            comps[cname] = CAP(box, ctxt, tab_cols[i], txt_maxl=6)
        else:
            pl.dev_caption(box, ctxt)
        comps[fld] = C(VX, y, CR - VX, 36, "font-06", "text", "black", txt_maxl=20)
    last = ROW0 + len(rows) * PITCH - (PITCH - 36)
    if 246 - (last + GAP) >= 8:
        rail(pl, last + GAP, 246, P["blue-bell"])
    cap = mode_bottom(pl, key, 250, DESC[key])
    comps["tolets0"] = HIDDEN(300, 260, note="FLAGCODE substr scratch - hidden on black")
    lc = LOGO_COMP[key]
    comps[lc] = PIC(*cap, pic_png=pic_name(key, lc), replaces=ORIG_LOGO[key],
                    note="mode logo -> identity terminal of the bottom bar (crop of plate)")
    extra = {"bg": True, "plate": f"{OUT_REL}/plate-{key}.png", "keep": ["FLAGCODE"],
             "replace_pictures": {ORIG_LOGO[key]: pic_name(key, lc),
                                  "picture-0019": f"{OUT_REL}/lcarspic-flag-blank.png"}}
    return pl, comps, extra, dict(VOICE_SAMPLE[key]), VOICE_WORST[key]


# ---- DMR: TS1 = upper panel, TS2 = lower panel -----------------------------
def page_dmr():
    pl = Plate("DMR")
    comps = {}
    ts_font = "font-01" if pfont("font-01").getlength("TS2") <= 34 else "font-00"
    # v1-style top bar
    header(pl, "DMR", DESC["DMR"], MODE_COL["DMR"], 60)
    rail(pl, 60, 90, P["danub"])
    # --- TS1 (upper panel) ---
    comps["t300"] = CAP((RAIL_X + 2, 64, RW - 6, 26), "TS1", "danub", fnt=ts_font, txt_maxl=4,
                        note="TS1 caption = the rail block")
    elbow_bl(pl, 92, 118, 148, 124, P["golden-tanoi"])
    comps["t301"] = CAP((RAIL_X + 2, 94, RW - 6, 22), "TG", "golden-tanoi", txt_maxl=7,
                        note="TS1 TG caption in the elbow arm, level with t1")
    lead_title(pl, (RAIL_R, 118, 124 - RAIL_R, 30), "DMR")
    comps["p1"] = PIC(CX, 34, 72, 28, flag=True, note="TS1 flag (TS1_FLAGCODE timer)")
    comps["t0"] = C(130, 30, CR - 130, 34, "font-06", "pale-canary", "black", txt_maxl=35)
    comps["t9"] = C(130, 66, CR - 130, 16, "font-04", "tanoi", "black", txt_maxl=40, new=True,
                    note="TS1 type + talker alias (layout>2); NOT in src35 - add")
    comps["t200"] = C(130, 84, CR - 130, 18, "font-00", "anakiwa", "black", txt_maxl=30)
    comps["t1"] = C(130, 104, 150, 24, "font-05", "text", "black", txt_maxl=16)
    comps["t10"] = C(284, 106, CR - 284, 18, "font-00", "anakiwa", "black", txt_maxl=30, new=True,
                     note="TS1 talkgroup name (NextionDriver); NOT in src35 - add")
    signal_bar(pl, comps, 136, ("t302", "t4"), ("t303", "t6"), "danub", "tanoi")
    comps["tolets0"] = HIDDEN(94, 66, note="TS1 substr scratch - hidden on black")
    comps["tolets2"] = HIDDEN(110, 66, note="TS2 substr scratch - hidden on black")
    # --- TS2 (lower panel) ---
    elbow_tl(pl, 168, 246, 12, 200, P["lilac"], fr=8)
    segbar(pl, 204, CR, 168, 12, [(60, P["eggplant"], None), (150, P["danub"], None),
                                  (None, P["tanoi"], None)])
    comps["t304"] = CAP((RAIL_X + 2, 216, RW - 6, 26), "TS2", "lilac", fnt=ts_font, txt_maxl=4,
                        note="TS2 caption = the elbow arm")
    comps["p2"] = PIC(CX, 186, 72, 50, flag=True, note="TS2 flag (TS2_FLAGCODE timer)")
    comps["t2"] = C(130, 182, CR - 130, 32, "font-06", "pale-canary", "black", txt_maxl=35)
    comps["t8"] = C(130, 216, CR - 130, 16, "font-04", "tanoi", "black", txt_maxl=40, new=True,
                    note="TS2 type + talker alias (layout>2); NOT in src35 - add")
    comps["t202"] = C(130, 234, CR - 130, 18, "font-00", "anakiwa", "black", txt_maxl=30)
    comps["t3"] = C(130, 252, 150, 24, "font-05", "text", "black", txt_maxl=16)
    comps["t11"] = C(284, 256, CR - 284, 18, "font-00", "anakiwa", "black", txt_maxl=30, new=True,
                     note="TS2 talkgroup name (NextionDriver); NOT in src35 - add")
    elbow_bl(pl, 250, 288, BOT, 124, P["golden-tanoi"])
    comps["t305"] = CAP((RAIL_X + 2, 258, RW - 6, 22), "TG", "golden-tanoi", txt_maxl=7,
                        note="TS2 TG caption in the elbow arm, level with t3")
    cap = signal_bar(pl, comps, 288, ("t306", "t5"), ("t307", "t7"), "lilac", "danub")
    comps["p0"] = PIC(*cap, pic_png=pic_name("DMR", "p0"), replaces="picture-0007",
                      note="mode logo -> identity terminal of the bottom bar (crop of plate)")
    sample = {"t0": "1 N K9POP", "t9": "N K9POP Zach", "t200": "USA", "t1": "TG 3100",
              "t10": "USA Nationwide", "t4": "-78dBm", "t6": "0.4%",
              "t2": "2 R VA3XYZ", "t8": "R VA3XYZ Marie", "t202": "Canada", "t3": "TG 302",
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
    # v1-style top bar
    header(pl, "POCSAG", DESC["POCSAG"], MODE_COL["POCSAG"], 84)
    # RIC readout sits in a window cut into the header bar
    cb, vb, x = cap_window(pl, 128, 34, 30, 84, 224, P["hopbush"], open_side="bottom")
    # host sends "RIC: <n>" in t0, so the caption must not say RIC
    comps["t200"] = CAP(cb, "ADDRESS", "hopbush", txt_maxl=7)
    comps["t0"] = C(*vb, "font-05", "pale-canary", "black", txt_maxl=24)
    terminal(pl, x, 34, 30, P["tanoi"])
    tab(pl, 88, 30, "tanoi")
    comps["t201"] = CAP((6, 92, 100, 22), "MESSAGE", "tanoi", txt_maxl=7)
    rail(pl, 122, 246, P["blue-bell"])
    comps["t1"] = C(VX, 66, CR - VX, 222, "font-01", "text", "black", txt_maxl=200, isbr=1,
                    note="message up to 200 chars; word-wrap on; 9 lines of Jost 24")
    cap = mode_bottom(pl, "POCSAG", 250, DESC["POCSAG"])
    comps["p0"] = PIC(*cap, pic_png=pic_name("POCSAG", "p0"), replaces="picture-0011",
                      note="mode logo -> identity terminal of the bottom bar (crop of plate)")
    sample = {"t0": "RIC: 0224",
              "t1": "DAPNET: Net tonight 19:00 local on TG 3100, all welcome. "
                    "Check in via RF or hotspot."}
    worst = {"t0": "RIC: 2504009",
             "t1": ("DAPNET: Severe weather watch for the county until 21:00 local. "
                    "Repeater net moved to TG 3100. Check in via RF or hotspot. "
                    "Emergency traffic has priority on all linked systems tonight. 73")[:200]}
    extra = {"bg": True, "plate": f"{OUT_REL}/plate-POCSAG.png",
             "replace_pictures": {"picture-0011": pic_name("POCSAG", "p0")}}
    return pl, comps, extra, sample, worst


# ---- Info (static view) ----------------------------------------------------
def page_info():
    pl = Plate("Info")
    comps = {}
    # v1-style top bar
    header(pl, "INFO", "ABOUT THIS HOTSPOT", "ltblue", 120)
    pl.label((RAIL_X, TOP + TOP_BAR, RW, 120 - TOP - TOP_BAR), "ABOUT", px=12)
    pl.text(CX, 46, "WPSD DIGITAL VOICE HOTSPOT", 20, P["golden-tanoi"],
            within=(CX, 32, CR - CX, 22))
    lines = ["MMDVM multi-mode digital voice modem, WPSD dashboard.",
             "Web dashboard: browse to the IP shown on the Home page.",
             "Mode pages open automatically when a call is received",
             "and return to Home when the modem goes idle."]
    for i, t in enumerate(lines):
        pl.text(CX, 66 + i * 16, t, 14, P["text"], weight=None, cond=1,
                within=(CX, 56, CR - CX, 70))
    elbow_bl(pl, 76, 126, 146, 56, P["tanoi"])
    mode_strip(pl, 60, 126, 20)
    elbow_tl(pl, 152, 178, 12, 200, P["lilac"], fr=8)
    segbar(pl, 204, CR, 152, 12, [(60, P["eggplant"], None), (150, P["blue-bell"], None),
                                  (None, P["tanoi"], None)])
    rail(pl, 182, 204, P["blue-bell"])
    pl.text(CX, 194, "HOME PAGE CONTROLS", 15, P["tanoi"], within=(CX, 184, 206, 20))
    for i, (col, word, what) in enumerate((("chestnut-rose", "POWER", "safe shutdown"),
                                           ("neon-carrot", "RESTART", "reboot the hotspot"),
                                           ("blue-bell", "INFO", "this page"))):
        y = 208 + i * 24
        tab(pl, y, 20, col)
        pl.label((RAIL_X, y, TAB_R - RAIL_X, 20), word, px=13, ay="mid")
        pl.text(VX, y + 10, what, 14, P["text"], weight=None, cond=1, within=(VX, y, 144, 20))
    pl.text(266, 194, "CREDITS", 15, P["lilac"], within=(266, 184, CR - 266, 20))
    for i, t in enumerate(("MMDVMHost  ·  G4KLX", "WPSD  ·  W0CHP",
                           "Flags  ·  PD0DIB FLAG_CODE", "Fonts  ·  Jost, Roboto Mono")):
        pl.text(266, 220 + i * 18, t, 13, P["text"], weight=None, cond=1,
                within=(266, 208, CR - 266, 80))
    elbow_bl(pl, 252, 288, BOT, 248, P["golden-tanoi"])
    pl.label((RAIL_X, 288, 246, 30), "INFO", px=20, ay="mid", pad=8)
    pl.block(252, 288, 100, 30, P["tanoi"])
    b = terminal(pl, 356, 288, 30, P["anakiwa"])
    pl.label(b, "HOME", px=17, pad=8, ay="mid", rcap=7)
    png = f"{OUT_REL}/lcarsbtn-Info-b0.png"
    comps["b0"] = dict(type="button", x=b[0], y=b[1], w=b[2], h=b[3], pic_png=png,
                       replaces="picture-0005", note="on b0.up: page MMDVM; pic = this block")
    comps["t200"] = HIDDEN(6, 256, "golden-tanoi", txt="",
                           note="'Home' caption superseded by the HOME block - hidden in the arm")
    extra = {"bg": True, "plate": f"{OUT_REL}/plate-Info.png",
             "replace_pictures": {"picture-0005": png}}
    return pl, comps, extra, {}, {}


# ---- WPSD boot splash (simplified view; no motion) --------------------------
def page_wpsd():
    pl = Plate("WPSD")
    # v1-style top bar
    header(pl, "WPSD", "DIGITAL VOICE DASHBOARD", "ltblue", 120)
    pl.text(60, 102, "WPSD", 80, P["golden-tanoi"], ay="base", weight="Bold", cond=0.8,
            within=(CX, 36, CR - CX, 110))
    pl.text(60, 122, "MMDVM MULTI-MODE DIGITAL VOICE MODEM", 18, P["tanoi"],
            within=(CX, 110, CR - CX, 128))
    elbow_bl(pl, 76, 130, 150, 200, P["tanoi"])
    segbar(pl, 204, CR, 130, 20, [(110, P["golden-tanoi"], None), (60, P["eggplant"], None),
                                  (None, P["blue-bell"], None)])
    elbow_tl(pl, 156, 190, 12, 200, P["lilac"], fr=8)
    segbar(pl, 204, CR, 156, 12, [(150, P["anakiwa"], None), (60, P["bahama-blue"], None),
                                  (None, P["tanoi"], None)])
    pl.text(60, 212, "STARTING…", 24, P["anakiwa"], within=(CX, 196, CR - CX, 32))
    rail(pl, 194, 246, P["blue-bell"])
    elbow_bl(pl, 250, 292, BOT, 56, P["golden-tanoi"])
    mode_strip(pl, 60, 292, 26)
    comps = {"p0": PIC(0, 0, W, H, pic_png=f"{OUT_REL}/plate-WPSD.png", replaces="picture-0001",
                       note="full-page splash; WPSD.nx dim ramp untouched")}
    extra = {"bg": False, "plate": f"{OUT_REL}/plate-WPSD.png",
             "replace_pictures": {"picture-0001": f"{OUT_REL}/plate-WPSD.png"}}
    return pl, comps, extra, {}, {}


BUILDERS = {"MMDVM": page_mmdvm, "DMR": page_dmr, "POCSAG": page_pocsag,
            "Info": page_info, "WPSD": page_wpsd}
for _k in VOICE:
    BUILDERS[_k] = (lambda k=_k: page_voice(k))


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


def sheet(images, path):
    cols, gap = 2, 6
    rows = (len(images) + 1) // 2
    sh = Image.new("RGB", (cols * W + (cols + 1) * gap, rows * (H + 18) + gap), (40, 40, 40))
    d = ImageDraw.Draw(sh)
    for i, (page, im) in enumerate(images):
        x = gap + (i % cols) * (W + gap)
        y = gap + (i // cols) * (H + 18)
        d.text((x, y), page, fill=(255, 255, 255))
        sh.paste(im, (x, y + 14))
    sh.save(path)


# ================================================================== checks ==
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


def check_fillets(page, blank, probes):
    """Elbow construction: the pixel hugging the inner corner must carry the elbow
    colour (material ADDED outside the arc) and a pixel inside the fillet circle
    must be black (no filled-in or punched corner)."""
    probs = []
    px = blank.load()
    for kind, cx, cy, fr, col in probes:
        if kind == "tl":
            corner, inner = (cx, cy), (cx + fr - 3, cy + fr - 3)
        else:
            corner, inner = (cx, cy - 1), (cx + fr - 3, cy - fr + 2)
        if px[corner] != rgb(col):
            probs.append(f"{page}: {kind} elbow at {cx},{cy}: corner {px[corner]} != {col}")
        if px[inner] != rgb(BLACK):
            probs.append(f"{page}: {kind} elbow at {cx},{cy}: fillet interior not black")
    return probs


def main():
    os.makedirs(OUT, exist_ok=True)
    Image.new("RGB", (72, 50), rgb(BLACK)).save(os.path.join(OUT, "lcarspic-flag-blank.png"))
    inv = json.load(open(INVENTORY))
    pages_json, problems, previews, blanks, ratios = {}, [], [], [], {}
    for page in PAGES:
        Plate.NO_TEXT = False
        pl, comps, extra, sample, worst = BUILDERS[page]()
        problems += pl.probs
        plate = pl.save(os.path.join(OUT, f"plate-{page}.png"))
        for c in comps.values():       # logo pics + buttons are crops of the plate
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
        # blank-text test: same frame, every plate caption/label suppressed
        Plate.NO_TEXT = True
        bpl = BUILDERS[page]()[0]
        Plate.NO_TEXT = False
        blank = bpl.save(os.path.join(OUT, f"blank-{page}.png"))
        problems += check_fillets(page, blank, bpl.probes)
        blanks.append((page, blank))
        comps_out = {n: {k: v for k, v in c.items() if k != "hidden"} for n, c in comps.items()}
        pages_json[page] = dict(extra, components=comps_out)
    sheet(previews, os.path.join(OUT, "preview-all.png"))
    sheet(blanks, os.path.join(OUT, "blank-all.png"))

    doc = {
        "size": [W, H],
        "palette": P,
        "palette_official": LCARS,
        "notes": [
            "v2 - same schema as fb1/fb_all_layout.json; paths relative to this folder.",
            "bg=true: insert the page plate as a full-page picture, FIRST (bottom) component.",
            "MMDVM and WPSD: bg=false - p0 already is the full page; replace picture-0000/0001.",
            "replace_pictures: overwrite in place (same index) - DMR.nx uses raw picture index "
            "287, so never insert pictures mid-list; append new bg plates at the end.",
            "Button / logo pictures are crops of the plate at the comp rect (w/h = png size).",
            "new=true components do not exist in src35: add as text, txt=''.",
            "Captions carry 'txt'; xcen=2 = right-aligned black text inside a colour block.",
            "Hidden comps (t203-t205 MMDVM, t200 Info, tolets*) have pco == bco.",
            "Timers (FLAGCODE, TS1_FLAGCODE, TS2_FLAGCODE) and tolets* must stay.",
        ],
        "pages": pages_json,
    }
    with open(LAYOUT_JSON, "w") as fh:
        json.dump(doc, fh, indent=2, ensure_ascii=False)
    print(f"wrote {OUT_REL}/plate-*, preview-*, blank-* and {os.path.basename(LAYOUT_JSON)}")
    print("chrome share: " + ", ".join(f"{p} {r:.0%}" for p, r in ratios.items()))
    for p in problems:
        print("WARN", p)
    print("checks:", "OK" if not problems else f"{len(problems)} warning(s)")


if __name__ == "__main__":
    main()