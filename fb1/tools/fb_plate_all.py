#!/usr/bin/env python3
"""fb1 theme: the ten pages of the dark-blue dashboard, for every screen size.

Usage:  python3 build.py          in tools/ of the folder to build: this script, then the patcher
        python3 fb_plate_all.py   plates, previews and layout of the 3.5" build only
Writes, in tools/ of that folder (F.TOOLS):
  out/                      plates and component pictures (scratch, git-ignored)
  fb_all_layout.json        layout read by apply_fb2.py
  fields.md                 every live field with its box, font and room on this screen
and ../previews/:
  preview-<Page>.png        the page with sample text; preview-all.png is the contact sheet
  preview-anim-<Page>.png   six moments of the lights of the top box; preview-anim.gif in motion
  plate-<Page>.png          background plate without live text

All coordinates are design units, the pixels of the 3.5" build; fb_plate.py maps them to the
screen.  Sample texts exist only in the previews.
"""
import sys
from functools import partial

import fb_plate as F
from fb_plate import C, HIDDEN, P, PIC, Pen, Plate

LAYOUT = "fb_all_layout.json"
MODE_ORDER = ["DMR", "DStar", "YSF", "P25", "NXDN", "POCSAG", "M17"]
LABEL = {"DMR": "DMR", "DStar": "D-STAR", "YSF": "YSF", "P25": "P25", "NXDN": "NXDN",
         "POCSAG": "POCSAG", "M17": "M17"}
# The logo picture of a mode page becomes the badge in the footer.  It is p0, but p2 on M17.
LOGO_PIC = {"DMR": "picture-0007", "DStar": "picture-0006", "YSF": "picture-0008",
            "P25": "picture-0009", "NXDN": "picture-0010", "POCSAG": "picture-0011",
            "M17": "picture-0012"}
LOGO_COMP = {key: "p2" if key == "M17" else "p0" for key in LOGO_PIC}
BADGE = (24, 290, 96, 25)
TILE = {    # fill, border, lettering
    "DMR": ("#0838A0", "#4890F8", P["white"]), "DStar": (P["tile"], "#384868", P["white"]),
    "YSF": (P["tile"], "#384868", P["amber"]), "P25": (P["tile"], "#384868", P["white"]),
    "NXDN": ("#301060", "#7048C0", P["white"]), "POCSAG": ("#402000", "#C88020", P["amber"]),
    "M17": ("#E8ECE8", "#F8FCF8", "#C80010")}

# ------------------------------------------------- texts of the host (also fb2) ----
# SAMPLE: a typical text, for the previews.  WORST: the longest ones that must be shown in full.
# LONG: free text that may be cut at the right; fields.md says where.
HOME_MAXL = {"t0": 30, "t1": 35, "t2": 24, "t3": 35, "t4": 12, "t5": 12, "t20": 20, "t21": 12,
             "t22": 20, "t23": 12, "t30": 15, "t31": 35, "t32": 15}
HOME_SAMPLE = {"t0": "N0CALL/1234567", "t1": "Listening...", "t2": "12/17/26 13:45:22",
               "t3": "192.168.1.50", "t4": "N0CALL", "t5": "1234567", "t20": "42.5 °C",
               "t21": "1200 MHz", "t22": "0.42 0.37 0.21", "t23": "32%", "t30": "445.0000",
               "t31": "Hometown, USA", "t32": "440.0000"}
HOME_WORST = {"t0": "VA3ABCD/302123401", "t1": "MMDVM STOPPED",
              "t2": ("12/17/2026 13:45:22", "12/17/2026 01:45:22 PM"),
              "t3": "wlan0:192.168.100.200", "t4": "VA3ABCDEFG", "t5": "302123401",
              "t20": "107.6 °F", "t21": "2400 MHz", "t22": "10.42 10.37 10.21",
              "t23": "117.6 GB", "t30": "439.987500", "t31": "Grand Rapids, Michigan",
              "t32": "439.987500"}
HOME_LONG = {"t30": "1296.000000", "t31": "Rancho Santa Margarita, California",
             "t32": "1296.000000"}

COUNTRIES = ("Unknown-Fusion Gateway", "AMSTERDAM&St.PAUL isl", "AGALEGA & St.BRANDON",
             "St VINCENT/GRENADINES")

# Single-caller pages.  RSSI and BER have other numbers on DStar and YSF than on the rest.
VOICE = {   # what t0 is; rows: caption component or None, caption, field or None; RSSI; BER
    "DStar": ("MY CALL", (("t300", "UR", "t1"), ("t301", "VIA", "t2")),
              ("t302", "t3"), ("t303", "t4")),
    "YSF": ("SOURCE", (("t201", "DEST", "t1"), (None, "ORIGIN", "t2")),
            ("t202", "t3"), ("t203", "t4")),
    "P25": ("SOURCE", (("t201", "DEST", "t1"), (None, "MODE", None)),
            ("t202", "t2"), ("t203", "t3")),
    "NXDN": ("SOURCE", (("t201", "DEST", "t1"), (None, "MODE", None)),
             ("t202", "t2"), ("t203", "t3")),
    "M17": ("SOURCE", (("t201", "DEST", "t1"), (None, "MODE", None)),
            ("t202", "t2"), ("t203", "t3"))}
MODE_FULL = {"P25": "APCO Project 25", "NXDN": "NXDN  6.25 kHz", "M17": "M17  4FSK"}
VOICE_SAMPLE = {
    "DStar": {"t0": "N N0CALL  /ID51", "t1": "CQCQCQ", "t2": "via REF030 C"},
    "YSF": {"t0": "N N0CALL", "t1": "DG-ID 0", "t2": "at AMERICALINK"},
    "P25": {"t0": "N N0CALL", "t1": "TG10200"},
    "NXDN": {"t0": "N N0CALL", "t1": "TG65000"},
    "M17": {"t0": "N N0CALL", "t1": "M17-USA A"}}
VOICE_WORST = {
    "DStar": {"t0": "N VA3ABCDE/ID51", "t1": "VA3ABCDE", "t2": "via XLX307 D"},
    "YSF": {"t0": "N VA3ABCDEFG", "t1": "DG-ID 127", "t2": "at VA3ABCDEFG"},
    "P25": {"t0": "N VA3ABCDEFG", "t1": "TG1234567"},
    "NXDN": {"t0": "N VA3ABCDEFG", "t1": "TG65519"},
    "M17": {"t0": "N VA3ABCDEF", "t1": "M17-USA A"}}

# DMR: t9 belongs to slot 1 and t8 to slot 2.  t8-t11 do not exist in src35.
SLOTS = (
    dict(look="rx", fill="rx_fill", ts="t300", call="t0", alias="t9", country="t200", flag="p1",
         dest="t1", name="t10", rssi="t4", ber="t6", caps=("t301", "t302", "t303")),
    dict(look="ts2", fill="panel", ts="t304", call="t2", alias="t8", country="t202", flag="p2",
         dest="t3", name="t11", rssi="t5", ber="t7", caps=("t305", "t306", "t307")))
DMR_SAMPLE = {"t0": "1 N N0CALL", "t9": "N Alex Phoenix", "t200": "USA", "t1": "TG3100",
              "t10": "USA Nationwide", "t4": "-78dBm", "t6": "0.4%",
              "t2": "2 R N0CALL", "t8": "R Marie Toronto", "t202": "CANADA", "t3": "TG302",
              "t11": "Canada Wide", "t5": "-101dBm", "t7": "1.2%"}
# A talker alias has up to 27 characters, or 31 in the 7-bit format.  "N " comes in front.
DMR_WORST = {"t0": "1 N VA3ABCDEFGHJ", "t2": "2 N VA3ABCDEFGHJ", "t1": "TG3112345",
             "t3": "TG3112345", "t9": "N VA3ABCD Jonathan Smith Ohio",
             "t8": "N VA3ABCD Jonathan Smith Ohio", "t10": "North America Regional",
             "t11": "North America Regional", "t200": COUNTRIES, "t202": COUNTRIES,
             "t4": "-101dBm", "t5": "-101dBm", "t6": "12.5%", "t7": "12.5%"}
DMR_LONG = {"t9": "N VA3ABCD Jonathan Smithson, Ohio", "t8": "N VA3ABCD Jonathan Smithson, Ohio",
            "t10": "Pacific Northwest Digital Net", "t11": "Pacific Northwest Digital Net"}

POCSAG_SAMPLE = {"t0": "RIC: 0224", "t1": "DAPNET: Net tonight 19:00 local on TG 3100, all welcome. "
                                          "Check in via RF or hotspot."}
POCSAG_WORST = {"t0": "RIC: 2504009",
                "t1": ("DAPNET: Severe weather watch for the county until 21:00 local. Repeater net "
                       "moved to TG 3100. Check in via RF or hotspot. Emergency traffic has "
                       "priority on all linked systems tonight. Stay safe, 73 to all.")[:200]}


def voice_texts(pl, key):
    """Sample and longest texts of a single-caller page."""
    rssi, ber = VOICE[key][2][1], VOICE[key][3][1]
    pl.sample = {**VOICE_SAMPLE[key], rssi: "-78dBm", ber: "0.4%", "t200": "USA"}
    pl.worst = {**VOICE_WORST[key], rssi: "-101dBm", ber: "12.5%", "t200": COUNTRIES}


# -------------------------------------------------------- pieces (also fb2) ----
def home_page():
    """An empty MMDVM page, and the function that puts a live field on it."""
    pl = Plate("MMDVM")
    pl.sample, pl.worst, pl.long = HOME_SAMPLE, HOME_WORST, HOME_LONG

    def live(name, *box, **extra):
        pl.comps[name] = C(*box, txt_maxl=HOME_MAXL[name], **extra)
    return pl, live


def home_bar(pl, live, ink, sub, px):
    """Top box of MMDVM: the owner's call over `sub` in the middle, the clock on the right."""
    F.bar(pl)
    pl.vline(316, 6, 32, P["line"])
    live("t4", 144, 3, 170, 28, "Jost", 32, ink, "bar", 1)
    # Half a unit lower at 800x480, or the round letters of "HOTSPOT" reach the box of t4.  A
    # smaller radius below 320x240 scale, or the corner of the well reaches the box of the clock.
    pl.text(229, 36 if F.K > 1 else 35.5, sub, px, P["cyan"], "m", track=1.6, max_w=164)
    pl.box(320, 4, 156, 24, P["well"], P["line"], 1, 3 if F.K < 0.7 else 5)
    live("t2", 324, 6, 148, 20, "Jost", 20, "white", "well", 1)
    F.glyphs(pl, (338, 349, 379, 392, 406, 416, 458), 35, 11)


def title_bar(pl, title, sub, accent, px=27):
    """Top box of all pages but MMDVM and WPSD: the host sends nothing for it there."""
    F.bar(pl)
    pl.vline(340, 6, 32, P["line"])
    pl.chrome(241, 18, title, px, max_w=186)
    pl.text(241, 35.5, sub, 8.5, accent, "m", track=1.4, max_w=190)
    F.glyphs(pl, (356, 368, 398, 410, 424, 434, 471), 22, 10)


def home_buttons(pl):
    """Left part of the footer on MMDVM: three buttons with their captions.  The captions of
    src35 for TX, RX and CPU Temp are art now; their components wait below, invisible."""
    for name, cap, x, w, word, kind, pic in (
            ("b0", "t203", 6, 70, "Power Off", "power", "picture-0002"),
            ("b1", "t204", 118, 60, "Restart", "restart", "picture-0003"),
            ("b2", "t205", 220, 40, "Info", "info", "picture-0004")):
        F.button(pl, name, x, kind, pic)
        pl.comps[cap] = C(x + 38, 291, w, 20, "Jost", 20, "label", "panel", txt=word, txt_maxl=9,
                          grp="foot")
    for x in (114, 216, 300):
        pl.vline(x, 288, 26, P["rule"])
    for i, name in enumerate(("t200", "t201", "t202")):
        pl.comps[name] = HIDDEN(44 + 12 * i, 311, "panel", 9)


def mode_footer(pl, key, draw, word="RSSI"):
    """Footer of a mode page: badge, RSSI bar with the caption `word`, or one bar per slot, slogan.
    draw: the tile of the theme."""
    F.footer(pl, 285)
    draw(pl, *BADGE, key)
    pl.vline(128, 291, 23, P["rule"])
    if key == "DMR":
        for i, s in enumerate(SLOTS):
            F.meter(pl, 133, 290 + i * 14, 9, f"TS{i + 1}", s["rssi"], s["look"])
    elif key in VOICE:
        F.meter(pl, 133, 295, 14, word, VOICE[key][2][1])
    else:                       # the host has no RSSI for a page
        pl.text(137, 302.5, "POCSAG Paging", 11, P["label"], max_w=185)
    F.tagline(pl, 285)
    pl.comps[LOGO_COMP[key]] = PIC(*BADGE, replaces=LOGO_PIC[key])


def message(pl, y, h, col):
    """Message panel of POCSAG.  The panel wraps the text after any character."""
    F.panel(pl, 2, y, 476, h, "Message")
    pen = Pen(pl, 457, y + 9.5)
    pen.box(-11, -5.5, 22, 11, None, col, 1, 2)
    pen.box(-8, -3.5, 10, 4, col)
    pen.dot(6, 0, 1.4, col)
    pl.comps["t1"] = C(10, y + 22, 460, h - 26, "Jost", 28, "white", "panel", txt_maxl=200,
                       isbr=1, ycen=0)


def about(pl, draw, skin):
    """Everything below the top box on Info."""
    F.panel(pl, 2, 47, 476, 108, "WPSD Digital Voice Hotspot")
    for i, (line, ink) in enumerate((
            ("MMDVM Multi-Mode Digital Voice Modem  ·  WPSD dashboard", "white"),
            ("Web dashboard: browse to the IP shown on the Home page.", "label"),
            ("Mode pages open automatically when a call is received", "label"),
            ("and return to Home when the modem goes idle.", "label"))):
        pl.text(12, 80 + i * 19, line, 13.5, P[ink], bold=False, max_w=456)
    for i, key in enumerate(MODE_ORDER):
        draw(pl, 4 + i * 68, 159, 64, 26, key)
    F.panel(pl, 2, 190, 236, 89, "Home page buttons")
    for i, (kind, word, what) in enumerate((("power", "Power Off", "safe shutdown"),
                                            ("restart", "Restart", "reboot the hotspot"),
                                            ("info", "Info", "this page"))):
        y = 222 + i * 19
        Pen(pl, 17, y).oval(0, 0, 5, 5, None, F.BUTTONS[kind], 1.6)
        pl.text(28, y, word, 13.5, P["white"], bold=False, max_w=66)
        pl.text(98, y, what, 13.5, P["label"], bold=False, max_w=132)
    F.panel(pl, 242, 190, 236, 89, "Credits")
    pl.text(252, 220, f"{skin} design by K9POP", 14.5, P["white"], max_w=218)
    for i, line in enumerate(("MMDVMHost by G4KLX  ·  WPSD by W0CHP", "Flags: PD0DIB FLAG_CODE",
                              "Fonts: Jost, Roboto Mono")):
        pl.text(252, 236 + i * 16, line, 12.5, P["label"], bold=False, max_w=218)
    F.footer(pl, 282)
    F.button(pl, "b0", 6, "home", "picture-0005")
    pl.comps["t200"] = C(44, 291, 60, 20, "Jost", 20, "label", "panel", txt="Home")
    pl.vline(114, 288, 26, P["rule"])
    F.tagline(pl, 282)


def splash(draw, x, w, step):
    """Boot page: the logo in the box the lights run round, the name, seven tiles from x."""
    pl = Plate("WPSD", "splash")
    pl.dbox(0, 0, F.DW, F.lw(3), P["line"])
    pl.dbox(0, F.DH - F.lw(3), F.DW, F.lw(3), P["line"])
    pl.dbox(*F.LANES["splash"], P["bar"])
    F.logo(pl, 240, 37.5)
    pl.chrome(240, 112, "WPSD", 76, italic=0.12, max_w=300)
    pl.hline(120, 156, 240, P["line"])
    pl.text(240, 174, "MMDVM Multi-Mode Digital Voice Modem", 17, P["white"], "m", max_w=440)
    pl.text(240, 195, "WPSD Digital Voice Dashboard", 12, P["label"], "m", bold=False, track=0.6,
            max_w=300)
    pl.text(240, 228, "Starting…", 18, P["cyan"], "m")
    pl.box(140, 244, 200, 8, P["panel"], P["line"], 1, 4)
    pl.box(141.5, 245.5, 74, 5, P["blue"], r=2.5)
    for i, key in enumerate(MODE_ORDER):
        draw(pl, x + i * step, 268, w, 18, key, 8.5)
    pl.text(240, 305, "Ham Radio Connects the World", 11, P["logo"], "m", italic=0.15, max_w=196)
    F.globe(pl, 352, 305, 8 / 12)
    pl.comps["p0"] = PIC(0, 0, 480, 320, replaces="picture-0001")
    return pl


# --------------------------------------------------------------- fb1 pages ----
def tile(pl, x, y, w, h, key, px=None):
    label, (fill, edge, ink) = LABEL[key], TILE[key]
    pl.box(x, y, w, h, fill, edge, 1, 6)
    if key == "P25":
        pl.oval(x + w * 0.16, y + 4, w * 0.68, h - 8, "#4890F8", 1.5)
    if key == "DStar":
        pl.poly([(x + w * 0.1, y + h * 0.76), (x + w * 0.9, y + h * 0.26),
                 (x + w * 0.89, y + h * 0.33), (x + w * 0.11, y + h * 0.8)], "#5070A0")
    pl.text(x + w / 2, y + h / 2 + 0.5, label, px or (15 if len(label) < 5 else 12), ink, "m",
            italic=0.18, max_w=w - 6)


def centre(pl):
    """Between the RX and TX panels on MMDVM: two arrows and the mast."""
    pl.text(240, 50, "RX • TX", 9, P["label"], "m", track=1, max_w=84)
    pen = Pen(pl, 240, 63)
    for side, col in ((-1, P["rx"]), (1, P["tx"])):         # green into RX, red out of TX
        pen.poly([(side * x, y) for x, y in ((42, 0), (31, -7), (31, -3), (1, -3), (1, 3),
                                             (31, 3), (31, 7))], col)
    pen = Pen(pl, 240, 102)
    for side in (-1, 1):
        pen.line([(0, -18), (side * 12, 18)], P["white"], 2)
        pen.line([(side * 7.8, 5), (side * -4.2, -5.4)], P["white"], 1)
    for t in (0.35, 0.65, 0.92):
        pen.line([(-12 * t, -18 + 36 * t), (12 * t, -18 + 36 * t)], P["white"], 1.4)
    for r, width in ((8, 2), (14, 2), (20, 1.6)):
        pen.arc(0, -18, r, 140, 220, P["logo"], width)
        pen.arc(0, -18, r, -40, 40, P["logo"], width)
    pen.dot(0, -18, 3.2, P["logo"])
    pl.text(240, 129, "MODEM", 12, P["rx"], "m", track=1, max_w=84)


def page_mmdvm():
    pl, live = home_page()
    c = pl.comps
    home_bar(pl, live, "white", "HOTSPOT", 11)

    # RX: status and frequency.  TX: owner with DMR ID and frequency
    F.frame(pl, 2, 47, 192, 89, "rx", 21, "RX", "RECEIVE", 100)
    live("t1", 8, 70, 180, 30, "Jost", 28, "white", "rx_fill", grp="head", tails=True)
    if F.SHOW_OWNER_ID:
        F.frame(pl, 286, 47, 192, 89, "tx", 21, "TX", "DMR ID", 40)
        live("t5", 368, 49, 72, 18, "Jost", 16, "white", "tx_fill")
        live("t0", 290, 70, 185, 30, "Jost", 28, "yellow", "tx_fill", grp="head", tails=True)
    else:
        F.frame(pl, 286, 47, 192, 89, "tx", 21, "TX", "TRANSMIT", 100)
        pl.text(292, 85, "HOTSPOT", 19, P["yellow"])
        c["t0"] = HIDDEN(80, 311, "panel", 9)
    for name, x, fill in (("t30", 8, "rx_fill"), ("t32", 290, "tx_fill")):
        live(name, x, 101, 154, 31, "RM", 32, "white", fill, grp="freq")
        pl.text(x + 178, 123, "MHz", 10, P["label"], "r", max_w=22)
    centre(pl)
    for i, key in enumerate(MODE_ORDER):
        tile(pl, 4 + i * 68, 139, 64, 28, key)

    # STATUS: three rows of two values
    F.panel(pl, 2, 171, 476, 109, "STATUS")
    pen = Pen(pl, 462, 181)
    pen.dot(0, -0.5, 3.2, P["amber"])
    pen.poly([(-3, 1), (3, 1), (0, 8)], P["amber"])
    pen.dot(0, -0.5, 1.1, P["panel_hd"])
    # The temperature has a font of its own, one with a degree sign: see fb_plate.FONT_FILES.
    pl.vline(296, 195, 82, P["rule"])
    for y, left, name1, right, name2, size, ink in (
            (193, "LOCATION", "t31", "CPU TEMP", "t20", 28, "green"),
            (223, "IP", "t3", "CPU CLOCK", "t21", 24, "white"),
            (253, "LOAD AVG", "t22", "DISK FREE", "t23", 24, "white")):
        if y > 193:
            pl.hline(10, y - 3, 460, P["rule"])
        pl.text(10, y + 12.5, left, 15, P["label"], bold=False, max_w=77)
        live(name1, 90, y, 204, 25, "Jost", 24, "white", "panel", grp="left", tails=True)
        pl.text(301, y + 12.5, right, 15, P["label"], bold=False, max_w=82)
        live(name2, 386, y, 86, 25, "Jost", size, ink, "panel", grp=f"right{size}")

    F.footer(pl, 282)
    home_buttons(pl)
    F.tagline(pl, 282)
    c["p0"] = PIC(0, 0, 480, 320, replaces="picture-0000")
    return pl


def page_voice(key):
    source, rows, rssi, ber = VOICE[key]
    pl = Plate(key)
    voice_texts(pl, key)
    c = pl.comps
    title_bar(pl, LABEL[key], "MODE ACTIVE", P["green"])
    F.frame(pl, 2, 47, 476, 90, "rx", 24, "RX", source, 104)
    c["t200"] = C(150, 49, 280, 22, "Jost", 24, "cyan", "rx_fill", txt_maxl=30, tails=True)
    F.flag(pl, "p1", 10, 79, "t200")
    c["t0"] = C(90, 79, 382, 50, "RM", 48, "yellow", "rx_fill", txt_maxl=35)

    F.panel(pl, 2, 141, 280, 140, "Route" if rows[1][2] else "Destination")
    F.panel(pl, 286, 141, 192, 140, "Signal")
    pen = Pen(pl, 466, 151)
    for r in (4, 7):
        pen.arc(0, 0, r, -50, 50, P["cyan"], 1.2)
        pen.arc(0, 0, r, 130, 230, P["cyan"], 1.2)
    pen.dot(0, 0, 1.6, P["cyan"])
    pl.hline(10, 219, 264, P["rule"])
    pl.hline(294, 219, 176, P["rule"])
    for y, (cap, word, field) in zip((161, 221), rows):
        c[cap or "caption"] = C(10, y, 140, 20, "Jost", 20, "label", "panel", txt=word, txt_maxl=6,
                                grp="cap", art=not cap)
        if field:
            c[field] = C(10, y + 20, 266, 37, "RM", 36, "white", "panel", txt_maxl=20, grp="route")
        else:               # a fact about the mode, not a reading
            pl.text(11, y + 39, MODE_FULL[key], 17, P["grey"], max_w=258)
    for y, (cap, field), word, ink in ((161, rssi, "RSSI", "white"), (221, ber, "BER", "green")):
        c[cap] = C(294, y, 176, 20, "Jost", 20, "label", "panel", txt=word, txt_maxl=5, grp="cap")
        c[field] = C(294, y + 20, 176, 37, "RM", 36, ink, "panel", txt_maxl=10, grp="signal")
    mode_footer(pl, key, tile)
    c["tolets0"] = HIDDEN(0, 310, "panel")
    return pl


def page_dmr():
    pl = Plate("DMR")
    pl.sample, pl.worst, pl.long = DMR_SAMPLE, DMR_WORST, DMR_LONG
    c = pl.comps
    title_bar(pl, "DMR", "MODE ACTIVE", P["green"])
    for n, (y, s) in enumerate(zip((47, 166), SLOTS), 1):
        look, fill, (dest, rssi, ber) = s["look"], s["fill"], s["caps"]
        F.frame(pl, 2, y, 476, 116, look, 28)
        c[s["ts"]] = C(12, y + 3, 50, 24, "Jost", 24, look, fill, txt=f"TS{n}", txt_maxl=4)
        pl.text(64, y + 15, f"TIMESLOT {n}", 9, P["label"], track=1.2, max_w=82)
        c[s["country"]] = C(150, y + 4, 280, 22, "Jost", 24, "cyan", fill, txt_maxl=30,
                            grp="country", tails=True)
        F.flag(pl, s["flag"], 10, y + 33, s["country"])
        c[s["call"]] = C(88, y + 30, 301, 34, "RM", 32, "yellow", fill, txt_maxl=35, grp="call")
        c[s["alias"]] = C(88, y + 65, 301, 24, "Jost", 24, "white", fill, txt_maxl=40, grp="alias",
                          tails=True)
        # the host writes "TG<n>" for a talkgroup and only the number for a private call
        c[dest] = C(10, y + 90, 46, 22, "Jost", 20, "label", fill, txt="DEST", txt_maxl=7, grp="cap")
        c[s["dest"]] = C(58, y + 89, 112, 24, "RM", 24, "white", fill, txt_maxl=16, grp="dest")
        c[s["name"]] = C(174, y + 89, 215, 24, "Jost", 24, "cyan", fill, txt_maxl=30, grp="name",
                         tails=True)
        pl.vline(391, y + 33, 76, P[look + "_dim"])
        for top, cap, word, field, ink in ((y + 31, rssi, "RSSI", s["rssi"], "white"),
                                           (y + 73, ber, "BER", s["ber"], "green")):
            c[cap] = C(395, top, 77, 17, "Jost", 20, "label", fill, txt=word, txt_maxl=5, grp="cap")
            c[field] = C(395, top + 17, 77, 23, "RM", 24, ink, fill, txt_maxl=8, grp="signal")
    mode_footer(pl, "DMR", tile)
    c["tolets0"], c["tolets2"] = HIDDEN(0, 310, "panel"), HIDDEN(10, 310, "panel")
    return pl


def page_pocsag():
    pl = Plate("POCSAG")
    pl.sample, pl.worst = POCSAG_SAMPLE, POCSAG_WORST
    c = pl.comps
    title_bar(pl, "POCSAG", "PAGER  ·  DAPNET", P["amber"])
    pl.box(2, 47, 476, 52, P["rx_fill"], P["rx"], 2, 8)
    pl.text(11, 73, "RX", 21, P["rx"])
    pl.text(42, 74, "PAGER", 9, P["label"], track=1.2, max_w=48)
    F.bars(pl, 442, 66, P["rx"], P["rx_dim"])
    c["t0"] = C(96, 53, 340, 40, "RM", 40, "yellow", "rx_fill", txt_maxl=24)
    message(pl, 103, 178, P["cyan"])
    mode_footer(pl, "POCSAG", tile)
    # t0 says "RIC: <n>" itself and the panel has its title, so the captions stay empty
    c["t200"], c["t201"] = HIDDEN(0, 310, "panel"), HIDDEN(10, 310, "panel")
    return pl


def page_info():
    pl = Plate("Info")
    title_bar(pl, "INFO", "ABOUT THIS HOTSPOT", P["cyan"])
    about(pl, tile, "fb1")
    return pl


BUILDERS = {"MMDVM": page_mmdvm, "DMR": page_dmr, "POCSAG": page_pocsag, "Info": page_info,
            "WPSD": partial(splash, tile, 67, 46, 50), **{k: partial(page_voice, k) for k in VOICE}}


def main():
    return F.run(BUILDERS, LAYOUT)


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
