#!/usr/bin/env python3
"""fb theme, design pass 2: plates + component layout for ALL ten src35 pages.

Usage:  python3 fb_plate_all.py
Writes (under this folder):
  out/plate-<Page>.png      480x320 background plate for every page
  out/preview-<Page>.png    plate + sample host text (sample values live ONLY here)
  out/preview-all.png       contact sheet of all previews
  out/pic-<Page>-p0.png     replacement for each mode page's logo picture (a crop
                            of the plate, so p0 blends into the footer badge)
  out/pic-flag-blank.png    replacement for picture-0019 (blank flag = flag well)
  out/btn-home.png          replacement for picture-0005 (Info page Home button)
  fb_all_layout.json        component geometry/colours for every page

Imports palette + drawing kit from fb_plate.py (pass 1). The MMDVM plate is the
pass-1 plate with a 7-tile mode strip (POCSAG added).
"""
import json, os
from PIL import Image, ImageDraw

import fb_plate as F
from fb_plate import P, Plate, rgb, s, font, W, H

HERE = F.HERE
OUT = F.OUT
SRC_PICS = os.path.expanduser("~/downloads/nextion/m17-official/src35/pictures")

# extra palette entries (all exact RGB565)
P.update({
    "black":   "#000000",   # flag well (matches pic-flag-blank.png)
    "rx_dim":  "#106020",
    "ts2":     "#2080F8",   # DMR TS2 frame
    "ts2_dim": "#103070",
    "rule":    "#0C2048",
})

FOOT_MODE = 285            # footer top on mode pages (DMR needs 2 x 116 px cards)
PAGES = ["MMDVM", "DMR", "DStar", "YSF", "P25", "NXDN", "POCSAG", "M17", "Info", "WPSD"]

# mode tile styles: label, fill, border, text colour
MODES = {
    "DMR":    ("DMR", "#0838A0", "#4890F8", P["white"]),
    "DStar":  ("D-STAR", P["tile"], "#384868", P["white"]),
    "YSF":    ("YSF", P["tile"], "#384868", P["amber"]),
    "P25":    ("P25", P["tile"], "#384868", P["white"]),
    "NXDN":   ("NXDN", "#301060", "#7048C0", P["white"]),
    "POCSAG": ("POCSAG", "#402000", "#C88020", P["amber"]),
    "M17":    ("M17", "#E8ECE8", "#F8FCF8", "#C80010"),
}
MODE_ORDER = ["DMR", "DStar", "YSF", "P25", "NXDN", "POCSAG", "M17"]

DESC = {   # <= ~20 chars: must end before the tagline (~x 325)
    "DMR": "Digital Mobile Radio",
    "DStar": "D-STAR Digital Voice",
    "YSF": "System Fusion C4FM",
    "P25": "APCO Project 25",
    "NXDN": "NXDN Narrowband",
    "POCSAG": "POCSAG Paging",
    "M17": "M17 Open Radio",
}
ORIG_LOGO = {"DMR": "picture-0007", "DStar": "picture-0006", "YSF": "picture-0008",
             "P25": "picture-0009", "NXDN": "picture-0010", "POCSAG": "picture-0011",
             "M17": "picture-0012"}
# the logo picture is p0 on every mode page except M17, where src35 named it p2
LOGO_COMP = {k: ("p2" if k == "M17" else "p0") for k in ORIG_LOGO}


def C(x, y, w, h, fnt, pco, bco, xcen=0, **extra):
    d = dict(type="text", x=x, y=y, w=w, h=h, font=fnt, pco=P[pco], bco=P[bco], xcen=xcen)
    d.update(extra)
    return d


def PIC(x, y, w, h, **extra):
    d = dict(type="picture", x=x, y=y, w=w, h=h)
    d.update(extra)
    return d


# ------------------------------------------------------------- art pieces --
def chrome(pl, cx, cy, txt, px, italic=0.2):
    """Chrome-blue wordmark (same treatment as the MMDVM logo), centred."""
    f = font(px, bold=True)
    face = F.vgrad(10, 64, [(0, "#FFFFFF"), (0.45, "#C8E0F8"), (0.55, "#5898F0"), (1, "#1848B0")])
    lay, cw, ch = pl._text_layer(txt, f, "#FFFFFF", italic, 0, None, 0, fill_img=face)
    org = (s(cx) - cw // 2 - pl.PAD, s(cy) - ch // 2 - pl.PAD)
    for col, st in (("#000818", 3), (P["logo"], 1.4)):
        o, _, _ = pl._text_layer(txt, f, col, italic, st, None, 0)
        pl.im.paste(o, org, o)
    pl.im.paste(lay, org, lay)


def tile(pl, x, y, w, h, key, px=None):
    lab, fill, bd, tc = MODES[key]
    pl.rect(x, y, w, h, fill=fill, outline=bd, width=1, r=6)
    if key == "P25":
        pl.d.ellipse((s(x + w * 0.16), s(y + 4), s(x + w * 0.84), s(y + h - 4)),
                     outline=rgb("#4890F8"), width=s(1.5))
    if key == "DStar":
        pl.poly([(x + w * .1, y + h * .76), (x + w * .9, y + h * .26),
                 (x + w * .89, y + h * .33), (x + w * .11, y + h * .8)], "#5070A0")
    if px is None:
        px = 15 if len(lab) < 5 else 13 if len(lab) < 6 else 12
    pl.text(x + w / 2, y + h / 2 + 0.5, lab, px, tc, bold=True, anchor="mm", italic=0.18)


def mode_tiles7(pl):
    """MMDVM strip: 7 tiles, 64 wide, 4 gap, x 4..476 (replaces pass-1 6-tile strip)."""
    for i, k in enumerate(MODE_ORDER):
        tile(pl, 4 + i * 68, 139, 64, 28, k)


def status_dots(pl, y=22):
    """wifi + WPSD indicators for the right end of a mode-page bar (x 345..478)."""
    F.wifi(pl, 356, y + 6, P["blue"])
    pl.text(368, y, "WiFi", 10, P["white"], bold=True, anchor="lm")
    pl.circle(398, y, 3, fill=P["green"])
    pl.rect(410, y - 6, 1, 12, fill=P["line"])
    F.berry(pl, 424, y)
    pl.text(434, y, "WPSD", 10, P["white"], bold=True, anchor="lm")
    pl.circle(471, y, 3, fill=P["green"])


def title_bar(pl, title, sub, accent):
    pl.rect(0, 0, W, 44, fill=P["bar"])
    pl.rect(0, 43, W, 1.5, fill=P["line"])
    F.logo(pl)
    pl.rect(142, 5, 1, 34, fill=P["line"])
    pl.rect(340, 5, 1, 34, fill=P["line"])
    chrome(pl, 241, 18, title, 27)
    pl.text(241, 37, sub, 8.5, accent, bold=True, anchor="mm", track=1.4)
    status_dots(pl)


def tagline(pl, top):
    pl.text(448, top + 11, "Ham Radio", 12, P["white"], bold=True, anchor="rm", italic=0.15)
    pl.text(448, top + 25, "Connects the World", 12, P["logo"], bold=True, anchor="rm", italic=0.15)
    F.globe(pl, 465, top + 18, 12)


def footer_base(pl, top):
    pl.rect(0, top - 1, W, 1.5, fill=P["line"])
    pl.rect(0, top + 0.5, W, H - top, fill=P["panel"])
    tagline(pl, top)


BADGE = (24, FOOT_MODE + 5, 96, 25)    # p0 footer badge rect on mode pages


def mode_footer(pl, key):
    footer_base(pl, FOOT_MODE)
    tile(pl, *BADGE, key)
    pl.rect(128, FOOT_MODE + 6, 1, 23, fill=P["rule"])
    pl.text(137, FOOT_MODE + 17.5, DESC[key], 11, P["label"], bold=True, anchor="lm")


def flag_well(pl, x, y):
    pl.rect(x - 1, y - 1, 74, 52, outline=P["line"], width=1)
    pl.rect(x, y, 72, 50, fill=P["black"])


def frame(pl, box, col, fill, title, sub, dim, bars=True, rule_y=24):
    x, y, w, h = box
    pl.rect(x, y, w, h, fill=fill, outline=col, width=2, r=8)
    if title:
        pl.text(x + 9, y + 13, title, 21, col, bold=True, anchor="lm")
    if sub:
        pl.text(x + 40, y + 14, sub, 9, P["label"], bold=True, anchor="lm", track=1.2)
    if bars:
        F.bars(pl, x + w - 36, y + 6, col, dim)
    pl.rect(x + 7, y + rule_y, w - 14, 1, fill=dim)


# ================================================================== pages ==
# Each builder returns (plate_image, components, extra_json, sample, worst)

def page_mmdvm():
    F.mode_tiles = mode_tiles7          # pass-1 render_plate() picks this up
    plate = F.render_plate().save(os.path.join(OUT, "plate-MMDVM.png"))
    comps = {}
    for n, c in F.LAYOUT.items():
        c = dict(c)
        c.setdefault("type", "button" if n.startswith("b") else "text")
        comps[n] = c
    comps["p0"] = PIC(0, 0, 480, 320, pic_png="out/plate-MMDVM.png", replaces="picture-0000",
                      note="p0 already IS the full-page plate - no extra bg needed")
    extra = {"bg": False, "plate": "out/plate-MMDVM.png", "remove": ["t0"],
             "replace_pictures": {"picture-0000": "out/plate-MMDVM.png",
                                  "picture-0002": "out/btn-b0.png",
                                  "picture-0003": "out/btn-b1.png",
                                  "picture-0004": "out/btn-b2.png"}}
    return plate, comps, extra, dict(F.SAMPLE), dict(F.WORST)


# ---- single-caller voice pages (DStar, YSF, P25, NXDN, M17) ----------------
CF = (2, 47, 476, 90)          # caller frame  y 47..136
LP = (2, 141, 280, 140)        # left panel    y 141..280
RP = (286, 141, 192, 140)      # signal panel
VOICE = {
    #        caller sub, left title, row1 (cap, txt, field), row2 (cap|None, txt, field|None), rssi, ber
    "DStar": ("MY CALL", "Route", ("t300", "UR", "t1"), ("t301", "VIA", "t2"),
              ("t302", "t3"), ("t303", "t4")),
    "YSF":   ("SOURCE", "Route", ("t201", "DG-ID", "t1"), (None, "ORIGIN", "t2"),
              ("t202", "t3"), ("t203", "t4")),
    "P25":   ("SOURCE", "Destination", ("t201", "DEST", "t1"), (None, "MODE", None),
              ("t202", "t2"), ("t203", "t3")),
    "NXDN":  ("SOURCE", "Destination", ("t201", "DEST", "t1"), (None, "MODE", None),
              ("t202", "t2"), ("t203", "t3")),
    "M17":   ("SOURCE", "Destination", ("t201", "DEST", "t1"), (None, "MODE", None),
              ("t202", "t2"), ("t203", "t3")),
}
VOICE_SAMPLE = {
    "DStar": {"t0": "N N0CALL/ID51", "t1": "CQCQCQ", "t2": "via REF030 C", "t3": "-78dBm",
              "t4": "0.4%", "t200": "USA"},
    "YSF": {"t0": "N N0CALL", "t1": "DG-ID 0", "t2": "at AMERICALINK", "t3": "-78dBm",
            "t4": "0.4%", "t200": "USA"},
    "P25": {"t0": "N N0CALL", "t1": "TG 10200", "t2": "-78dBm", "t3": "0.4%", "t200": "USA"},
    "NXDN": {"t0": "N N0CALL", "t1": "TG 65000", "t2": "-78dBm", "t3": "0.4%", "t200": "USA"},
    "M17": {"t0": "N N0CALL", "t1": "M17-USA A", "t2": "-78dBm", "t3": "0.4%", "t200": "USA"},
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
MODE_FULL = {"P25": "APCO Project 25", "NXDN": "NXDN  6.25 kHz", "M17": "M17  4FSK"}
TITLE = {"DMR": "DMR", "DStar": "D-STAR", "YSF": "YSF", "P25": "P25", "NXDN": "NXDN",
         "POCSAG": "POCSAG", "M17": "M17"}


def page_voice(key):
    sub, ltitle, row1, row2, rssi, ber = VOICE[key]
    pl = Plate()
    title_bar(pl, TITLE[key], "MODE ACTIVE", P["green"])
    frame(pl, CF, P["rx"], P["rx_fill"], "RX", sub, P["rx_dim"])
    flag_well(pl, 10, 79)
    F.panel(pl, LP, ltitle)
    F.panel(pl, RP, "Signal")
    # small antenna glyph in the Signal title strip
    for r in (4, 7):
        pl.arc(466, 151, r, -50, 50, P["cyan"], 1.2)
        pl.arc(466, 151, r, 130, 230, P["cyan"], 1.2)
    pl.circle(466, 151, 1.6, fill=P["cyan"])
    for yy in (221,):
        pl.rect(10, yy, 264, 1, fill=P["rule"])
        pl.rect(294, yy, 176, 1, fill=P["rule"])
    if row2[0] is None:   # caption is plate art
        pl.text(11, 233, row2[1], 15, P["label"], anchor="lm")
    if row2[2] is None:   # no host field: static mode description (not a fake value)
        pl.text(11, 260, MODE_FULL[key], 17, P["grey"], bold=True, anchor="lm")
    mode_footer(pl, key)
    plate = pl.save(os.path.join(OUT, f"plate-{key}.png"))

    comps = {
        "t0":   C(90, 82, 382, 44, "font-07", "white", "rx_fill"),
        "t200": C(150, 49, 280, 20, "font-00", "cyan", "rx_fill"),
        "p1":   PIC(10, 79, 72, 50, flag=True,
                    note="flag box (FLAGCODE timer); blank = picture-0019"),
        "tolets0": C(0, 310, 10, 10, "font-00", "panel", "panel", note="substr scratch - hidden"),
        LOGO_COMP[key]: PIC(*BADGE, pic_png=f"out/pic-{key}-{LOGO_COMP[key]}.png",
                            replaces=ORIG_LOGO[key],
                            note="mode logo -> footer badge (crop of plate)"),
    }
    cap, txt, fld = row1
    comps[cap] = C(10, 162, 140, 20, "font-00", "label", "panel", txt=txt, txt_maxl=6)
    comps[fld] = C(10, 182, 266, 36, "font-06", "white", "panel", txt_maxl=20)
    cap2, txt2, fld2 = row2
    if cap2:
        comps[cap2] = C(10, 223, 140, 20, "font-00", "label", "panel", txt=txt2, txt_maxl=6)
    if fld2:
        # YSF "at <10-char call>" is 13 chars: RM32 overflows 266px, RM24 fits
        f2 = "font-05" if key == "YSF" else "font-06"
        comps[fld2] = C(10, 243, 266, 36, f2, "white", "panel", txt_maxl=20)
    comps[rssi[0]] = C(294, 162, 176, 20, "font-00", "label", "panel", txt="RSSI", txt_maxl=5)
    comps[rssi[1]] = C(294, 182, 176, 36, "font-06", "white", "panel", txt_maxl=10)
    comps[ber[0]] = C(294, 223, 176, 20, "font-00", "label", "panel", txt="BER", txt_maxl=4)
    comps[ber[1]] = C(294, 243, 176, 36, "font-06", "green", "panel", txt_maxl=10)
    # t0 text box: src35 txt_maxl 35 kept where present
    comps["t0"]["txt_maxl"] = 35
    comps["t200"]["txt_maxl"] = 30

    sample = dict(VOICE_SAMPLE[key])
    for n, c in comps.items():
        if "txt" in c:
            sample[n] = c["txt"]
    extra = {"bg": True, "plate": f"out/plate-{key}.png", "keep": ["FLAGCODE"],
             "replace_pictures": {ORIG_LOGO[key]: f"out/pic-{key}-{LOGO_COMP[key]}.png",
                                  "picture-0019": "out/pic-flag-blank.png"}}
    return plate, comps, extra, sample, VOICE_WORST[key]


# ---- DMR: two timeslot cards ----------------------------------------------
DMR_SLOTS = [
    # Y, colour, fill, dim, caption, src, alias, country, flag, tgcap, tg, tgname, rcap, rssi, bcap, ber
    (47, "rx", "rx_fill", "rx_dim", ("t300", "TS1"), "t0", "t9", "t200", "p1",
     ("t301", "TG"), "t1", "t10", ("t302", "RSSI"), "t4", ("t303", "BER"), "t6"),
    (166, "ts2", "panel", "ts2_dim", ("t304", "TS2"), "t2", "t8", "t202", "p2",
     ("t305", "TG"), "t3", "t11", ("t306", "RSSI"), "t5", ("t307", "BER"), "t7"),
]


def page_dmr():
    pl = Plate()
    title_bar(pl, "DMR", "MODE ACTIVE", P["green"])
    comps = {}
    for (Y, col, fill, dim, cap, src, alias, ctry, flag, tgcap, tg, tgname,
         rcap, rssi, bcap, ber) in DMR_SLOTS:
        slot = cap[1][-1]
        frame(pl, (2, Y, 476, 116), P[col], P[fill], None, None, P[dim], rule_y=28)
        pl.text(64, Y + 15, "TIMESLOT " + slot, 9, P["label"], bold=True, anchor="lm", track=1.2)
        flag_well(pl, 10, Y + 33)
        pl.rect(399, Y + 33, 1, 76, fill=P[dim])
        comps[cap[0]] = C(12, Y + 3, 50, 24, "font-01", col, fill, txt=cap[1], txt_maxl=4)
        comps[ctry] = C(150, Y + 5, 280, 20, "font-00", "cyan", fill, txt_maxl=30)
        comps[flag] = PIC(10, Y + 33, 72, 50, flag=True, note=f"TS{slot} flag box (TS{slot}_FLAGCODE timer)")
        comps[src] = C(88, Y + 31, 310, 36, "font-06", "white", fill, txt_maxl=35)
        comps[alias] = C(88, Y + 67, 310, 19, "font-04", "amber", fill, txt_maxl=40, new=True,
                         note=f"TS{slot} type + talker alias (layout>2); NOT in src35 - add it")
        comps[rcap[0]] = C(402, Y + 31, 70, 18, "font-00", "label", fill, txt=rcap[1], txt_maxl=5)
        comps[rssi] = C(402, Y + 49, 70, 20, "font-04", "white", fill, txt_maxl=8)
        comps[bcap[0]] = C(402, Y + 70, 70, 18, "font-00", "label", fill, txt=bcap[1], txt_maxl=4)
        comps[ber] = C(402, Y + 88, 70, 20, "font-04", "green", fill, txt_maxl=6)
        comps[tgcap[0]] = C(10, Y + 88, 28, 24, "font-00", "label", fill, txt=tgcap[1], txt_maxl=7)
        comps[tg] = C(40, Y + 87, 150, 26, "font-05", "white", fill, txt_maxl=16)
        comps[tgname] = C(196, Y + 90, 198, 20, "font-00", "cyan", fill, txt_maxl=30, new=True,
                          note=f"TS{slot} talkgroup name (NextionDriver); NOT in src35 - add it")
    comps["tolets0"] = C(0, 310, 10, 10, "font-00", "panel", "panel", note="TS1 substr scratch - hidden")
    comps["tolets2"] = C(10, 310, 10, 10, "font-00", "panel", "panel", note="TS2 substr scratch - hidden")
    comps["p0"] = PIC(*BADGE, pic_png="out/pic-DMR-p0.png", replaces="picture-0007",
                      note="mode logo -> footer badge (crop of plate)")
    mode_footer(pl, "DMR")
    plate = pl.save(os.path.join(OUT, "plate-DMR.png"))
    sample = {"t0": "1 N N0CALL", "t9": "N N0CALL John", "t200": "USA", "t1": "TG 3100",
              "t10": "USA Nationwide", "t4": "-78dBm", "t6": "0.4%",
              "t2": "2 R VA3XYZ", "t8": "R VA3XYZ Marie", "t202": "Canada", "t3": "TG 302",
              "t11": "Canada Wide", "t5": "-101dBm", "t7": "1.2%"}
    for n, c in comps.items():
        if "txt" in c:
            sample[n] = c["txt"]
    worst = {"t0": "1 N VA3ABCDEFGHJ", "t2": "2 N VA3ABCDEFGHJ", "t1": "TG 3112345",
             "t3": "TG 3112345", "t9": "N VA3ABCD Jonathan Smithson", "t8": "N VA3ABCD Jonathan Smithson",
             "t10": "North America Regional", "t11": "North America Regional",
             "t200": "Unknown-Fusion Gateway", "t202": "Unknown-Fusion Gateway",
             "t4": "-101dBm", "t5": "-101dBm", "t6": "12.5%", "t7": "12.5%"}
    extra = {"bg": True, "plate": "out/plate-DMR.png", "keep": ["TS1_FLAGCODE", "TS2_FLAGCODE"],
             "replace_pictures": {"picture-0007": "out/pic-DMR-p0.png",
                                  "picture-0019": "out/pic-flag-blank.png"}}
    return plate, comps, extra, sample, worst


# ---- POCSAG ----------------------------------------------------------------
def page_pocsag():
    pl = Plate()
    title_bar(pl, "POCSAG", "PAGER  ·  DAPNET", P["amber"])
    pl.rect(2, 47, 476, 52, fill=P["rx_fill"], outline=P["rx"], width=2, r=8)
    mp = (2, 103, 476, 178)              # y 103..280
    F.panel(pl, mp, "")
    # pager glyph in the strip
    pl.rect(446, 107, 22, 11, outline=P["cyan"], width=1, r=2)
    pl.rect(449, 109, 10, 4, fill=P["cyan"])
    pl.circle(463, 112.5, 1.4, fill=P["cyan"])
    mode_footer(pl, "POCSAG")
    plate = pl.save(os.path.join(OUT, "plate-POCSAG.png"))
    comps = {
        # host sends "RIC: <n>" in t0, so a static "RIC" caption would double it
        "t200": C(12, 58, 40, 30, "font-01", "rx", "rx_fill", txt="", txt_maxl=4),
        "t0":   C(56, 55, 416, 36, "font-06", "white", "rx_fill", txt_maxl=24),
        "t201": C(14, 104, 120, 18, "font-00", "cyan", "panel_hd", txt="MESSAGE", txt_maxl=7),
        "t1":   C(10, 125, 460, 152, "font-01", "white", "panel", txt_maxl=200, isbr=1,
                  note="message up to 200 chars; word-wrap on; 6 lines of Jost 24"),
        "p0":   PIC(*BADGE, pic_png="out/pic-POCSAG-p0.png", replaces="picture-0011",
                    note="mode logo -> footer badge (crop of plate)"),
    }
    sample = {"t200": "", "t201": "MESSAGE", "t0": "RIC: 0224",
              "t1": "DAPNET: Net tonight 19:00 local on TG 3100, all welcome. "
                    "Check in via RF or hotspot."}
    worst = {"t0": "RIC: 2504009"}
    extra = {"bg": True, "plate": "out/plate-POCSAG.png",
             "replace_pictures": {"picture-0011": "out/pic-POCSAG-p0.png"}}
    return plate, comps, extra, sample, worst


# ---- Info ------------------------------------------------------------------
def page_info():
    pl = Plate()
    title_bar(pl, "INFO", "ABOUT THIS HOTSPOT", P["cyan"])
    F.panel(pl, (2, 47, 476, 108), "WPSD Digital Voice Hotspot")
    lines = [
        ("MMDVM Multi-Mode Digital Voice Modem  ·  WPSD dashboard", P["white"]),
        ("Web dashboard: browse to the IP shown on the Home page.", P["label"]),
        ("Mode pages open automatically when a call is received", P["label"]),
        ("and return to Home when the modem goes idle.", P["label"]),
    ]
    for i, (t, c) in enumerate(lines):
        pl.text(12, 80 + i * 19, t, 13.5, c, anchor="lm")
    for i, k in enumerate(MODE_ORDER):
        tile(pl, 4 + i * 68, 159, 64, 26, k)
    F.panel(pl, (2, 190, 236, 89), "Home page buttons")
    for i, (col, lab, txt) in enumerate((("#F84040", "Power Off", "safe shutdown"),
                                         ("#F8A020", "Restart", "reboot the hotspot"),
                                         ("#40A0F8", "Info", "this page"))):
        yy = 222 + i * 19
        pl.circle(17, yy, 5, outline=col, width=1.6)
        pl.text(28, yy, lab, 13.5, P["white"], anchor="lm")
        pl.text(98, yy, txt, 13.5, P["label"], anchor="lm")
    F.panel(pl, (242, 190, 236, 89), "Credits")
    for i, t in enumerate(("MMDVMHost by G4KLX", "WPSD by W0CHP", "Flags: PD0DIB FLAG_CODE",
                           "fb1 skin  ·  Jost / Roboto Mono")):
        pl.text(252, 220 + i * 16, t, 12.5, P["label"], anchor="lm")
    footer_base(pl, F.FOOT_Y)
    pl.rect(114, F.FOOT_Y + 6, 1, 26, fill=P["rule"])
    plate = pl.save(os.path.join(OUT, "plate-Info.png"))
    comps = {
        "b0":   dict(type="button", x=6, y=284, w=35, h=35, pic_png="out/btn-home.png",
                     replaces="picture-0005", note="on b0.up: page MMDVM"),
        "t200": C(44, 291, 60, 20, "font-00", "label", "panel", txt="Home"),
    }
    sample = {"t200": "Home"}
    extra = {"bg": True, "plate": "out/plate-Info.png",
             "replace_pictures": {"picture-0005": "out/btn-home.png"}}
    return plate, comps, extra, sample, {}


def home_icon():
    n = 35 * F.S
    im = Image.new("RGB", (n, n), rgb(P["panel"]))
    d = ImageDraw.Draw(im)
    col = rgb("#40B8F8")
    d.ellipse((s(1.5), s(1.5), s(33.5), s(33.5)), fill=rgb("#081838"), outline=col, width=s(2))
    c = s(17.5)
    d.polygon([(c, s(8)), (s(26.5), s(16.5)), (s(8.5), s(16.5))], fill=col)
    d.rectangle((s(11), s(16), s(24), s(26)), fill=col)
    d.rectangle((s(15.5), s(19.5), s(19.5), s(26)), fill=rgb("#081838"))
    return im.resize((35, 35), Image.BOX)


# ---- WPSD boot splash ------------------------------------------------------
def page_wpsd():
    pl = Plate()
    pl.rect(0, 0, W, 3, fill=P["line"])
    tmp = Plate()
    F.logo(tmp)
    lg = tmp.im.crop((0, 0, s(142), s(44)))
    pl.im.paste(lg, (s(240 - 71), s(16)))
    chrome(pl, 240, 112, "WPSD", 76, italic=0.12)
    pl.rect(120, 156, 240, 1, fill=P["line"])
    pl.text(240, 174, "MMDVM Multi-Mode Digital Voice Modem", 17, P["white"], bold=True, anchor="mm")
    pl.text(240, 195, "Pi-Star Digital Voice Dashboard", 12, P["label"], anchor="mm", track=0.6)
    pl.text(240, 228, "Starting…", 18, P["cyan"], bold=True, anchor="mm")
    pl.rect(140, 244, 200, 8, fill=P["panel"], outline=P["line"], width=1, r=4)
    pl.rect(141.5, 245.5, 74, 5, fill="#2080F8", r=2.5)
    for i, k in enumerate(MODE_ORDER):
        tile(pl, 66 + i * 50, 268, 46, 18, k, px=8.5)
    pl.text(240, 305, "Ham Radio Connects the World", 11, P["logo"], bold=True, anchor="mm",
            italic=0.15)
    F.globe(pl, 352, 305, 8)
    pl.rect(0, H - 3, W, 3, fill=P["line"])
    plate = pl.save(os.path.join(OUT, "plate-WPSD.png"))
    comps = {"p0": PIC(0, 0, 480, 320, pic_png="out/plate-WPSD.png", replaces="picture-0001",
                       note="full-page splash; WPSD.nx ramps dim 0->100")}
    extra = {"bg": False, "plate": "out/plate-WPSD.png",
             "replace_pictures": {"picture-0001": "out/plate-WPSD.png"}}
    return plate, comps, extra, {}, {}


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


def preview(page, plate, comps, sample):
    im = plate.copy()
    for name, c in comps.items():
        t = c.get("type")
        if t == "button":
            p = os.path.join(HERE, c["pic_png"])
            if os.path.exists(p):
                im.paste(Image.open(p).convert("RGB"), (c["x"], c["y"]))
            continue
        if t == "picture":
            if c.get("flag"):
                im.paste(sample_flag(), (c["x"], c["y"]))
            continue
        txt = sample.get(name, "")
        tilebox = Image.new("RGB", (c["w"], c["h"]), rgb(c["bco"]))
        td = ImageDraw.Draw(tilebox)
        f = F.pfont(c["font"])
        if c.get("isbr"):
            words, lines, cur = txt.split(), [], ""
            for wd in words:
                nxt = (cur + " " + wd).strip()
                if f.getlength(nxt) <= c["w"] - 2:
                    cur = nxt
                else:
                    lines.append(cur)
                    cur = wd
            lines.append(cur)
            lh = F.FONTMAP[c["font"]][1]
            for i, ln in enumerate(lines):
                td.text((1, i * lh), ln, font=f, fill=rgb(c["pco"]))
        else:
            tw = f.getlength(txt)
            tx = (c["w"] - tw) / 2 if c.get("xcen") == 1 else 1
            td.text((tx, c["h"] / 2), txt, font=f, fill=rgb(c["pco"]), anchor="lm")
        im.paste(tilebox, (c["x"], c["y"]))
    return im


# ================================================================== checks ==
def check(page, plate, comps, sample, worst):
    probs = []
    px = plate.load()
    for name, c in comps.items():
        x, y, w, h = c["x"], c["y"], c["w"], c["h"]
        if x < 0 or y < 0 or x + w > W or y + h > H:
            probs.append(f"{page}.{name}: off-canvas")
            continue
        for k in ("pco", "bco"):
            if k in c and not F.is565(c[k]):
                probs.append(f"{page}.{name}: {k} {c[k]} not RGB565")
        want = None
        if c.get("type") == "text":
            want = rgb(c["bco"])
        elif c.get("flag"):
            want = rgb(P["black"])
        if want:
            bad = next(((xx, yy) for yy in range(y, y + h) for xx in range(x, x + w)
                        if px[xx, yy] != want), None)
            if bad:
                probs.append(f"{page}.{name}: plate {px[bad]} != {want} at {bad}")
    names = [n for n in comps if not (page in ("MMDVM", "WPSD") and n == "p0")]
    for i, a in enumerate(names):
        A = comps[a]
        for b in names[i + 1:]:
            B = comps[b]
            if (A["x"] < B["x"] + B["w"] and B["x"] < A["x"] + A["w"]
                    and A["y"] < B["y"] + B["h"] and B["y"] < A["y"] + A["h"]):
                probs.append(f"{page}: overlap {a} / {b}")
    for name, txt in list(sample.items()) + list(worst.items()):
        c = comps.get(name)
        if not c or c.get("type") != "text" or c.get("isbr"):
            continue
        if F.pfont(c["font"]).getlength(txt) > c["w"] - 2:
            probs.append(f"{page}.{name}: '{txt}' wider than {c['w']}px")
    return probs


def main():
    os.makedirs(OUT, exist_ok=True)
    for b in ("b0", "b1", "b2"):
        F.button_icon(b).save(os.path.join(OUT, f"btn-{b}.png"))
    home_icon().save(os.path.join(OUT, "btn-home.png"))
    Image.new("RGB", (72, 50), rgb(P["black"])).save(os.path.join(OUT, "pic-flag-blank.png"))

    builders = {"MMDVM": page_mmdvm, "DMR": page_dmr, "POCSAG": page_pocsag,
                "Info": page_info, "WPSD": page_wpsd}
    for k in VOICE:
        builders[k] = (lambda k=k: page_voice(k))

    inv = json.load(open(os.path.join(HERE, "inventory_all.json")))
    pages_json, problems, previews = {}, [], []
    for page in PAGES:
        plate, comps, extra, sample, worst = builders[page]()
        for c in comps.values():   # logo pictures become crops of the plate
            if not (c.get("type") == "picture" and c.get("pic_png", "").startswith("out/pic-")):
                continue
            plate.crop((c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"])).save(
                os.path.join(HERE, c["pic_png"]))
        problems += check(page, plate, comps, sample, worst)
        # every inventory component must be laid out (timers have no geometry)
        inv_names = {r["name"] for r in inv[page]}
        removed = set(pages_json.get(page, {}).get("remove", [])) if False else set(extra.get("remove", []))
        missing = sorted(inv_names - set(comps) - removed)
        if missing:
            problems.append(f"{page}: inventory components not laid out: {missing}")
        pv = preview(page, plate, comps, sample)
        pv.save(os.path.join(OUT, f"preview-{page}.png"))
        previews.append((page, pv))
        pages_json[page] = dict(extra, components=comps)

    # contact sheet 2 columns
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
        "notes": [
            "bg=true: build inserts the page plate as a full-page picture, FIRST (bottom) component.",
            "MMDVM and WPSD: bg=false - their p0 already is the full page; replace the picture instead.",
            "replace_pictures: overwrite those picture files in place (same index) - DMR.nx uses raw "
            "picture index 287, so never insert pictures in the middle of the list; append new ones.",
            "new=true components do not exist in src35: add them as text, sta=1, txt=''.",
            "Captions with 'txt' get that text (src35 labels on DStar/M17 contradicted the field map).",
            "Timers (FLAGCODE, TS1_FLAGCODE, TS2_FLAGCODE) and tolets* must stay.",
        ],
        "pages": pages_json,
    }
    with open(os.path.join(HERE, "fb_all_layout.json"), "w") as fh:
        json.dump(doc, fh, indent=2, ensure_ascii=False)
    print("wrote out/plate-*.png, out/preview-*.png, fb_all_layout.json")
    for p in problems:
        print("WARN", p)
    print("checks:", "OK" if not problems else f"{len(problems)} warning(s)")


if __name__ == "__main__":
    main()
