#!/usr/bin/env python3
"""fb2 theme: the ten pages of the "Digital Hotspot" dashboard, for every screen size.

Usage:  python3 build.py       in tools/ of the folder to build: this script, then the patcher
        python3 fb2_plate.py   plates, previews and layout of the 3.5" build only
Writes the same files as fb1 (see fb_plate_all.py there); the layout is called fb2_layout.json.

What fb2 has in common with fb1 comes from fb1/tools: the kit (fb_plate.py), and the texts of the
host, the footers, the Info page and the splash (fb_plate_all.py).  Its own are the mode tiles with
a dot below them, the MODE band under the top box, the yellow callsigns and the home page.

All coordinates are design units, the pixels of the 3.5" build.
"""
import os
import sys
from functools import partial

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fb1", "tools"))

import fb2_clock                                                # noqa: E402
import fb2_fx                                                   # noqa: E402
import fb2_scroll                                               # noqa: E402
import fb_plate as F                                            # noqa: E402
import fb_plate_all as A                                        # noqa: E402
from fb2_fx import Lane                                         # noqa: E402
from fb_plate import C, HIDDEN, P, PIC, Pen, Plate, mix, rgb    # noqa: E402
from PIL import Image, ImageDraw                                # noqa: E402

LAYOUT = "fb2_layout.json"
INK = "#04070E"                 # the colour of a mode is mixed into this
ACC = {"DMR": "#38B4F8", "DStar": "#B878F8", "YSF": "#F8A838", "P25": "#F85050",
       "NXDN": "#38D8C8", "POCSAG": "#F8D838", "M17": "#DCE4EE"}
# Colours of fb2 in the palette of the kit: the call on the home page, and the brightest tint of its
# RX and TX boxes.
P.update(ysf=ACC["YSF"], rx_glow="#107030", tx_glow="#981818")
# Border of the tile a light runs on.  Its head is nearly white, so silver has to be darker.
EDGE = {**ACC, "M17": "#7888A0"}
SUB = {"DMR": "TIER II", "DStar": "ICOM DV", "YSF": "C4FM", "P25": "PHASE 1", "NXDN": "6.25 kHz",
       "POCSAG": "DAPNET", "M17": "OPEN"}       # facts about the mode, not readings
BORDER = 3                      # of the tiles on the home page and of every tile with a light
RX_H = 80                       # height of the RX and TX boxes


# ------------------------------------------------------------------- icons ----
def mic(pen, col):
    pen.box(-3, -7, 6, 9, col, r=3)
    pen.arc(0, -2, 6, 15, 165, col, 1.3)
    pen.line([(0, 4), (0, 7)], col, 1.3)
    pen.line([(-3.5, 7), (3.5, 7)], col, 1.3)


def pin(pen, col):
    pen.dot(0, -2, 4.5, col)
    pen.poly([(-3.6, 0), (3.6, 0), (0, 7.5)], col)
    pen.dot(0, -2, 1.6, P["panel"])


def net(pen, col):
    nodes = [(0, -5), (-7, 5), (7, 5)]
    pen.line(nodes + nodes[:1], col, 1.2)
    for x, y in nodes:
        pen.dot(x, y, 2.6, col)


def chip(pen, col):
    pen.box(-6, -6, 12, 12, None, col, 1.4, 1.5)
    pen.box(-2.5, -2.5, 5, 5, col)
    for d in (-3.6, -0.6, 2.4):
        for x, y, w, h in ((d, -9, 1.2, 2.6), (d, 6.4, 1.2, 2.6),
                           (-9, d, 2.6, 1.2), (6.4, d, 2.6, 1.2)):
            pen.box(x, y, w, h, col)


def gauge(pen, col):
    pen.arc(0, 2, 8, 160, 380, col, 1.8)
    pen.line([(0, 2), (4.5, -3.5)], col, 1.6)
    pen.dot(0, 2, 2, col)


def disk(pen, col):
    pen.oval(0, 5, 7, 2.6, col)
    pen.box(-7, -5, 14, 10, col)
    for y in (-0.5, 3.5):
        pen.line([(-7, y), (7, y)], P["panel"], 1)
    pen.oval(0, -5, 7, 2.6, col, P["panel"], 0.8)


def tower(pen, col):
    pen.line([(-5, 11), (0, -3), (5, 11)], col, 1.3)
    pen.line([(-2.8, 4), (2.8, 4)], col, 1.1)
    pen.dot(0, -5, 2.3, col)
    for r in (6, 10):
        pen.arc(0, -5, r, 215, 325, col, 1.3)


# ------------------------------------------------------------------ pieces ----
def tile(pl, x, y, w, h, key, px=None, on=True, sub=False, light=False, edge=1.4):
    """Mode tile, tinted with the colour of the mode, or grey.  sub: a second, small line, if
    this screen has room for it.  light: the mode in use, a light circles on the border.  edge:
    width of the border; with a light it is BORDER."""
    label, col, mid = A.LABEL[key], ACC[key], x + w / 2
    edge = BORDER if light else edge
    room = w - 2 * edge - 3.2
    if on:
        ink, faint = col, mix(col, "#8890A0", 0.45)
        pl.box(x, y, w, h, mix(col, INK, 0.62 if light else 0.84), EDGE[key] if light else col, edge, 6)
        pl.hline(x + 5, y + edge + 1.2, w - 10, mix(col, INK, 0.5))
        if light:
            pl.lanes.append(Lane(key + " tile", x, y, w, h, EDGE[key], edge, 6, lap=fb2_fx.LAP // 2))
    else:
        ink, faint = "#4A5468", "#2E3646"
        pl.box(x, y, w, h, P["dim_fill"], P["dim_bd"], 1, 6)
    if sub:
        sub = pl.text(mid, y + h * 0.77, SUB[key], 6.5, faint, "m", track=0.6, max_w=room, opt=True)
    if not px:
        px = (13 if len(label) < 5 else 10.5) - (0 if w >= 56 else 0.7)
    pl.text(mid, y + (h * 0.4 if sub else h / 2 + 0.5), label, px, ink, "m", max_w=room)


def home_bar(pl, live):
    """Top box of MMDVM: the owner's call in the middle, local time and UTC on the right.  The
    second row took the place of the WiFi and WPSD marks, which were only drawn."""
    F.bar(pl)
    pl.vline(315, 6, 32, P["line"])
    live("t4", 144, 3, 170, 28, "Jost", 32, "tx", "bar", 1)
    pl.text(229, 36 if F.K > 1 else 35.5, "DIGITAL HOTSPOT", 8.5, P["cyan"], "m", track=1.6,
            max_w=164)
    fb2_clock.add_clock(pl, live)


def lit_frame(pl, x, y, w, h, look, rule, title, sub, sub_w, field):
    """F.frame() with a tint that is brightest at the top and fades into the fill of the box.  It
    ends at `field`, the box of the text on it, which needs the plain fill under it."""
    fill, glow, edge = P[look + "_fill"], P[look + "_glow"], F.lw(2)
    left, top, wide, high = F.rect(x, y, w, h)
    pl.box(x, y, w, h, fill, P[look], 2, 8)
    left, top, wide, high = left + edge, top + edge, wide - 2 * edge, high - 2 * edge
    x0, y0, x1, y1 = F.rect(*field)
    x0, y0, x1, y1 = x0 - left, y0 - top, x0 + x1 - left, y0 + y1 - top
    tint = Image.new("RGB", (wide, high))
    px = tint.load()
    for j in range(high):
        for i in range(wide):
            around = max(1 - i / x0, 1 - (wide - 1 - i) / (wide - x1), 1 - (high - 1 - j) / (high - y1))
            at = max(1 - j / y0, 0.55 * around, 0)
            r, g, b = rgb(mix(fill, glow, at))
            px[i, j] = r & ~7, g & ~3, b & ~7           # the panel's own colours
    mask = Image.new("L", (wide * F.S, high * F.S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, wide * F.S - 1, high * F.S - 1), fill=255,
                                           radius=int(8 * F.K * F.S + 0.5) - edge * F.S)
    pl.im.paste(tint.resize(mask.size, Image.NEAREST), (left * F.S, top * F.S), mask)
    mid = y + rule / 2 + 1
    pl.text(x + 9, mid, title, 21, P[look])
    pl.text(x + 40, mid + 1, sub, 9, P["label"], track=1.2, max_w=sub_w)
    F.bars(pl, x + w - 36, mid - 7, P[look], P[look + "_dim"])
    pl.hline(x + 7, y + rule, w - 14, P[look + "_dim"])


def lamp(pl, x, y, col, on=True):
    """Dot under a mode tile."""
    pen = Pen(pl, x, y)
    if on:
        pen.dot(0, 0, 4.4, mix(col, INK, 0.62))
    pen.dot(0, 0, 3, col if on else "#353D4D")


def mode_bar(pl, sub, accent):
    A.title_bar(pl, "DIGITAL HOTSPOT", sub, accent, 19)


def band(pl, key, divider):
    """Row under the top box: MODE: <name>, and right of the divider the destination."""
    pl.box(2, 48, 476, 36, P["panel"], P["line"], 1, 6)
    x = 48 if pl.text(10, 66, "MODE:", 9.5, P["label"], track=1, max_w=36, opt=True) else 10
    pl.text(x, 66, A.LABEL[key], 17, ACC[key], italic=0.1, max_w=divider - 5 - x)
    pl.vline(divider, 54, 24, P["rule"])


# ------------------------------------------------------------------- pages ----
def page_mmdvm(demo=None):
    """demo: a mode whose tile gets the light it has on its own page.  Only for the GIF: the host
    does not tell this page which mode is on."""
    pl, live = A.home_page()
    c, pl.lanes = pl.comps, []
    # LC_TIME=C: the host's clock has 17 characters.  Longer ones are cut, and get no UTC.
    pl.sample = dict(pl.sample)
    pl.worst = {**pl.worst, "t2": "12/28/26 16:59:59"}
    pl.long = {**pl.long, "t2": "12/28/2026 04:59:59 PM"}

    home_bar(pl, live)

    # The two lights start side by side in the middle of the screen and part from there.
    for name, x, look, title, sub, start in (
            ("t30", 2, "rx", "RX", "RECEIVE  ·  MHz", "right"),
            ("t32", 242, "tx", "TX", "TRANSMIT  ·  MHz", "left")):
        field = x + 8, 78, 220, 41
        lit_frame(pl, x, 48, 236, RX_H, look, 22, title, sub, 150, field)
        pl.lanes.append(Lane(title, x, 48, 236, RX_H, P[look], 2, 8, lap=fb2_fx.LAP // 2, start=start,
                             ccw=start == "left"))
        live(name, *field, "RM", 44, look, look + "_fill", grp="freq")

    # Three groups of fonts: a long IP address needs small type on the 320x240 screens, the
    # readings below it do not, and the temperature needs a font with a degree sign, see
    # fb_plate.FONT_FILES.
    F.panel(pl, 2, 130, 236, 123, "SYSTEM STATUS")
    for i, (icon, ink, word, fields) in enumerate((
            (pin, "amber", "LOCATION", (("t31", 86, 146, "white", "place"),)),
            (net, "cyan", "IP", (("t3", 86, 146, "white", "place"),)),
            (chip, "green", "CPU", (("t20", 86, 64, "green", "temp"),
                                    ("t21", 152, 80, "white", "load"))),
            (gauge, "blue", "LOAD AVG", (("t22", 86, 146, "white", "load"),)),
            (disk, "label", "DISK FREE", (("t23", 86, 146, "white", "load"),)))):
        y = 152 + i * 20
        icon(Pen(pl, 14, y + 10, 0.75), P[ink])
        pl.text(26, y + 10.5, word, 10.5, P["label"], max_w=54)
        for name, x, w, col, grp in fields:
            live(name, x, y, w, 20, "Jost", 22 if grp == "temp" else 20, col, "panel", grp=grp,
                 tails=grp == "place")

    # The dots have the colour of their mode: green would say that the mode is switched on, and
    # the host does not tell.
    F.panel(pl, 242, 130, 236, 123, "DIGITAL MODES")
    cells = [(250 + col * 57, y) for y in (153, 201) for col in range(4)]
    for key, (x, y) in zip(A.MODE_ORDER, cells):
        tile(pl, x, y, 49, 36, key, sub=True, light=key == demo, edge=BORDER)
        lamp(pl, x + 24.5, y + 42, ACC[key])
    x, y = cells[-1]
    pl.box(x, y, 49, 36, P["dim_fill"], P["dim_bd"], 1, 6)
    tower(Pen(pl, x + 24.5, y + 16), P["blue"])

    # 256.5: on every screen the fields then lie just inside the frame of the strip
    pl.box(2, 255, 476, 25, P["panel"], P["line"], 1, 6)
    Pen(pl, 13, 267.5).dot(0, 0, 3.2, P["cyan"])
    pl.text(22, 267.5, "STATUS", 9, P["cyan"], track=1.2, max_w=46)
    pl.vline(70, 260, 15, P["rule"])
    live("t1", 76, 256.5, 248 if F.SHOW_OWNER_ID else 394, 22, "Jost", 24, "white", "panel",
         grp="strip", tails=True)

    F.footer(pl, 282)
    A.home_buttons(pl)
    if F.SHOW_OWNER_ID:
        pl.vline(328, 260, 15, P["rule"])
        pl.text(334, 267.5, "DMR ID", 9, P["cyan"], track=1, max_w=38)
        live("t5", 376, 256.5, 96, 22, "Jost", 24, "white", "panel", grp="strip")
        pl.text(305, 295, "73 de", 12, P["logo"], italic=0.15, max_w=30)
        live("t0", 338, 286, 138, 18, "Jost", 16, "white", "panel")
        pl.text(306, 311, "Ham Radio Connects the World", 10, P["logo"], italic=0.15, max_w=150)
        F.globe(pl, 466, 311, 7 / 12)
    else:
        c["t0"] = HIDDEN(80, 311, "panel", 9)
        F.tagline(pl, 282)
    c["p0"] = PIC(0, 0, 480, 320, replaces="picture-0000")
    fb2_scroll.widen(pl)
    return pl


def page_voice(key):
    source, (row1, row2), rssi, ber = A.VOICE[key]
    pl = Plate(key)
    pl.lanes = []
    A.voice_texts(pl, key)
    c = pl.comps
    mode_bar(pl, "MODE ACTIVE", P["green"])
    band(pl, key, 128)
    cap, word, field = row1
    c[cap] = C(134, 56, 62, 20, "Jost", 20, "label", "panel", txt=word, txt_maxl=6, grp="cap")
    c[field] = C(200, 50, 270, 32, "RM", 32, "white", "panel", txt_maxl=20)

    # the caller
    pl.box(2, 88, 476, 76, P["rx_fill"], P["rx"], 2, 8)
    pl.lanes.append(Lane("caller", 2, 88, 476, 76, P["rx"], 2, 8, gate="t0"))
    mic(Pen(pl, 17, 98), P["green"])
    pl.text(27, 98, source, 9, P["green"], track=1.2, max_w=57)
    F.flag(pl, "p1", 10, 108, "t200")
    c["t0"] = C(90, 90, 380, 46, "RM", 44, "yellow", "rx_fill", txt_maxl=35)
    pl.hline(90, 137, 380, P["rx_dim"])
    c["t200"] = C(90, 139, 380, 22, "Jost", 24, "white", "rx_fill", txt_maxl=30, tails=True)

    # RSSI, BER, and via / origin, or the kind of mode where the host has no third value
    # smaller radius at 800x480: the corners would reach the boxes of the right column
    pl.box(2, 168, 476, 58, P["panel"], P["line"], 1, 5 if F.K > 1 else 6)
    for x in (149, 260):
        pl.vline(x, 174, 46, P["rule"])
    for x, w, (cap, field), word in ((8, 136, rssi, "RSSI"), (154, 100, ber, "BER")):
        c[cap] = C(x, 170, w, 20, "Jost", 20, "label", "panel", txt=word, txt_maxl=5, grp="cap")
        c[field] = C(x, 190, w, 34, "RM", 32, "green", "panel", txt_maxl=10, grp="signal")
    cap, word, field = row2
    c[cap or "caption"] = C(264, 170, 211, 20, "Jost", 20, "label", "panel", txt=word, txt_maxl=6,
                            grp="cap", art=not cap)
    if field:                   # 14 characters, "at AMERICALINK", need 210 px
        c[field] = C(264, 190, 211, 34, "RM", 32, "white", "panel", txt_maxl=20)
    else:
        pl.text(265, 207, A.MODE_FULL[key], 17, P["grey"], max_w=200)

    for i, mode in enumerate(A.MODE_ORDER):
        tile(pl, 5 + i * 68, 232, 62, 30, mode, on=mode == key, sub=True,
             light=mode == key)
        lamp(pl, 36 + i * 68, 269, P["green"], mode == key)
    A.mode_footer(pl, key, tile, "SIGNAL")
    c["tolets0"] = HIDDEN(0, 310, "panel")
    return pl


def page_dmr():
    pl = Plate("DMR")
    pl.lanes = []
    pl.sample, pl.worst, pl.long = A.DMR_SAMPLE, A.DMR_WORST, A.DMR_LONG
    c = pl.comps
    mode_bar(pl, "MODE ACTIVE", P["green"])
    band(pl, "DMR", 92)
    pl.vline(282, 54, 24, P["rule"])
    for n, (x, y, s) in enumerate(zip((96, 288), (88, 186), A.SLOTS), 1):
        look, fill, (dest, rssi, ber) = s["look"], s["fill"], s["caps"]
        # the band: destination of both slots
        c[s["ts"]] = C(x, 56, 30, 20, "Jost", 20, look, "panel", txt=f"TS{n}", txt_maxl=4, grp="cap")
        c[s["dest"]] = C(x + 33, 50, 146, 32, "RM", 32, "white", "panel", txt_maxl=16, grp="dest")
        # the card: talkgroup name and country above the rule, the caller below it
        # smaller radius on the small screens: the corner would reach the box of BER
        r = 7 if F.K < 0.8 else 8
        pl.box(2, y, 476, 95, P[fill], P[look], 2, r)
        pl.lanes.append(Lane(f"slot {n}", 2, y, 476, 95, P[look], 2, r, gate=s["call"]))
        Pen(pl, 13, y + 13).dot(0, 0, 3, P[look])
        pl.text(20, y + 13, f"SLOT {n}", 9, P[look], track=1.2, max_w=54)
        c[dest] = C(78, y + 3, 24, 20, "Jost", 20, "label", fill, txt="TG", txt_maxl=7, grp="cap")
        c[s["name"]] = C(104, y + 3, 172, 20, "Jost", 20, "cyan", fill, txt_maxl=30, grp="name",
                         tails=True)
        c[s["country"]] = C(282, y + 3, 188, 20, "Jost", 20, "white", fill, txt_maxl=30,
                            grp="country", tails=True)
        pl.hline(9, y + 24, 462, P[look + "_dim"])
        # the caller with RSSI beside it, the alias with BER: that value is short, the alias long
        F.flag(pl, s["flag"], 10, y + 32, s["country"])
        c[s["call"]] = C(88, y + 27, 254, 38, "RM", 32, "yellow", fill, txt_maxl=35, grp="call")
        c[s["alias"]] = C(88, y + 66, 300, 24, "Jost", 24, "white", fill, txt_maxl=40, grp="alias",
                          tails=True)
        for top, cap, word, x1, field, x2 in ((y + 34, rssi, "RSSI", 348, s["rssi"], 382),
                                              (y + 66, ber, "BER", 391, s["ber"], 419)):
            c[cap] = C(x1, top + 2, x2 - x1, 20, "Jost", 20, "label", fill, txt=word, txt_maxl=5,
                       grp="cap")
            c[field] = C(x2, top, 474 - x2, 24, "RM", 24, "green", fill, 2, txt_maxl=8, grp="signal")
    A.mode_footer(pl, "DMR", partial(tile, light=True))     # the only tile of this page
    c["tolets0"], c["tolets2"] = HIDDEN(0, 310, "panel"), HIDDEN(10, 310, "panel")
    fb2_scroll.widen(pl)
    return pl


def page_pocsag():
    pl = Plate("POCSAG")
    pl.lanes = []
    pl.sample, pl.worst = A.POCSAG_SAMPLE, A.POCSAG_WORST
    c = pl.comps
    mode_bar(pl, "PAGER  ·  DAPNET", P["amber"])
    band(pl, "POCSAG", 128)
    c["t0"] = C(136, 50, 334, 32, "RM", 32, "yellow", "panel", txt_maxl=24)
    A.message(pl, 90, 190, ACC["POCSAG"])
    pl.box(2, 90, 476, 190, None, P["line"], 2, 7)          # as wide as the other light borders
    pl.lanes.append(Lane("message", 2, 90, 476, 190, P["line"], 2, 7, gate="t1"))
    A.mode_footer(pl, "POCSAG", partial(tile, light=True))
    # t0 says "RIC: <n>" itself and the panel has its title, so the captions stay empty
    c["t200"], c["t201"] = HIDDEN(0, 310, "panel"), HIDDEN(10, 310, "panel")
    return pl


def page_info():
    pl = Plate("Info")
    mode_bar(pl, "ABOUT THIS HOTSPOT", P["cyan"])
    A.about(pl, tile, "fb2")
    return pl


BUILDERS = {"MMDVM": page_mmdvm, "DMR": page_dmr, "POCSAG": page_pocsag, "Info": page_info,
            "WPSD": partial(A.splash, tile, 54, 48, 54), **{k: partial(page_voice, k) for k in A.VOICE}}


# The GIFs: pages one after the other, what their fields show instead of the samples, and ticks.
# Between two calls the host writes "Listening" into the caller field.
QUIET = {"t0": "Listening", "t1": "", "t2": "", "t3": "", "t200": ""}
LAP = fb2_fx.LAP
# 34 characters: one round of the running text takes as long as a lap, so the GIF closes
PLACE = "Hometown, Some County, USA, DM78ot"
SCENES = {
    "home-anim.gif": [("home demo", {}, LAP)],
    "m17-idle.gif": [("M17", QUIET, LAP)], "m17-call.gif": [("M17", {}, LAP)],
    "dmr-call.gif": [("DMR", {"t2": "2 Listening",
                              **dict.fromkeys(("t3", "t5", "t7", "t8", "t11", "t202"), "")}, LAP)],
    "pocsag-msg.gif": [("POCSAG", {}, LAP)],
    "scroll-demo.gif": [("MMDVM", {"t31": PLACE}, LAP), ("MMDVM", {"t31": "DM78ot"}, 20),
                        ("M17", {"t0": "N N0CALL Alexander Portable"}, 76)]}
STAGES = {"home demo": partial(page_mmdvm, "M17")}


def main():
    return fb2_fx.run(BUILDERS, LAYOUT, SCENES, STAGES)


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
