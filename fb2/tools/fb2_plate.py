#!/usr/bin/env python3
"""fb2 theme: "Digital Hotspot Dashboard" variant of fb1 (all 10 src35 pages).

Pass 6 (polish, from ref-fb2.jpg): ref-style mode tiles with status dots on an
aligned grid, t1 moved off the top of page 0 into a status line, full-width
metric bars with dividers, "MODE: <name>" bands, yellow caller callsigns, ON AIR
hero headers, and the same tiles on every page.

Usage:  python3 fb2_plate.py
Writes (under this folder):
  out-fb2/plate-<Page>.png, out-fb2/preview-<Page>.png, out-fb2/preview-all.png
  out-fb2/pic-<Page>-<p0|p2>.png   mode-logo replacement (footer badge crop)
  out-fb2/pic-flag-blank.png, btn-b0..b2.png, btn-home.png
  fb2_layout.json                   same schema as fb1's fb_all_layout.json

Imports the palette / drawing kit from fb1 (fb_plate.py, fb_plate_all.py).
Sample host strings exist ONLY in the preview PNGs - never in plates.
"""
import json, os, re, sys

FB1 = os.path.expanduser("~/builds/themes/fb1")
sys.path.insert(0, FB1)
from PIL import Image, ImageDraw          # noqa: E402

import fb_plate as F                      # noqa: E402
import fb_plate_all as A                  # noqa: E402
from fb_plate import P, Plate, rgb, s, W, H   # noqa: E402,F401

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out-fb2")
REL = "out-fb2/"
F.HERE = A.HERE = HERE
F.OUT = A.OUT = OUT

P.update({"dim_fill": "#080C18", "dim_bd": "#1A2234"})
C, PIC = A.C, A.PIC
FOOT0 = 282                      # page-0 footer top
INK = "#04070E"                  # tile base the mode colour is mixed into

# mode colours / labels / tile sub-captions (static protocol facts, not data)
ACC = {"DMR": "#38B4F8", "DStar": "#B878F8", "YSF": "#F8A838", "P25": "#F85050",
       "NXDN": "#38D8C8", "POCSAG": "#F8D838", "M17": "#DCE4EE"}
LAB = {"DMR": "DMR", "DStar": "D-STAR", "YSF": "YSF", "P25": "P25", "NXDN": "NXDN",
       "POCSAG": "POCSAG", "M17": "M17"}
SUB = {"DMR": "TIER II", "DStar": "ICOM DV", "YSF": "C4FM", "P25": "PHASE 1",
       "NXDN": "6.25 kHz", "POCSAG": "DAPNET", "M17": "OPEN"}


# ------------------------------------------------------------------ colour --
def _hx(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(c[:3])


def mix(a, b, t):
    """a blended toward b by t (0 = a, 1 = b) -> '#RRGGBB'."""
    a, b = _hx(a), _hx(b)
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


# ------------------------------------------------------------------ glyphs --
def mic(pl, cx, cy, col):
    pl.rect(cx - 3, cy - 7, 6, 9, fill=col, r=3)
    pl.arc(cx, cy - 2, 6, 15, 165, col, 1.3)
    pl.line([(cx, cy + 4), (cx, cy + 7)], col, 1.3)
    pl.line([(cx - 3.5, cy + 7), (cx + 3.5, cy + 7)], col, 1.3)


def pin(pl, cx, cy, col):
    pl.circle(cx, cy - 2, 4.5, fill=col)
    pl.poly([(cx - 3.6, cy), (cx + 3.6, cy), (cx, cy + 7.5)], col)
    pl.circle(cx, cy - 2, 1.6, fill=P["panel"])


def net(pl, cx, cy, col):
    for (ax, ay), (bx, by) in (((cx, cy - 5), (cx - 7, cy + 5)), ((cx, cy - 5), (cx + 7, cy + 5)),
                               ((cx - 7, cy + 5), (cx + 7, cy + 5))):
        pl.line([(ax, ay), (bx, by)], col, 1.2)
    for x_, y_ in ((cx, cy - 5), (cx - 7, cy + 5), (cx + 7, cy + 5)):
        pl.circle(x_, y_, 2.6, fill=col)


def chip(pl, cx, cy, col):
    """CPU chip (as in the reference's SYSTEM STATUS)."""
    pl.rect(cx - 6, cy - 6, 12, 12, outline=col, width=1.4, r=1.5)
    pl.rect(cx - 2.5, cy - 2.5, 5, 5, fill=col)
    for d in (-3, 0, 3):
        pl.rect(cx + d - 0.6, cy - 9, 1.2, 2.6, fill=col)
        pl.rect(cx + d - 0.6, cy + 6.4, 1.2, 2.6, fill=col)
        pl.rect(cx - 9, cy + d - 0.6, 2.6, 1.2, fill=col)
        pl.rect(cx + 6.4, cy + d - 0.6, 2.6, 1.2, fill=col)


def tower(pl, cx, cy, col):
    """broadcast mast with radiating arcs (the reference's HAM RADIO emblem)."""
    pl.line([(cx, cy - 3), (cx - 5, cy + 11)], col, 1.3)
    pl.line([(cx, cy - 3), (cx + 5, cy + 11)], col, 1.3)
    pl.line([(cx - 2.8, cy + 4), (cx + 2.8, cy + 4)], col, 1.1)
    pl.circle(cx, cy - 5, 2.3, fill=col)
    for r in (6, 10):
        pl.arc(cx, cy - 5, r, 215, 325, col, 1.3)


def right_glyphs(pl, y):
    """wifi + Pi/WPSD indicators (decoration), right end of the bar, y = centre line."""
    F.wifi(pl, 318, y + 6, P["blue"])
    pl.text(330, y, "WiFi", 11, P["white"], bold=True, anchor="lm")
    pl.circle(361, y, 3, fill=P["green"])
    pl.rect(376, y - 5, 1, 11, fill=P["line"])
    F.berry(pl, 396, y)
    pl.text(406, y, "WPSD", 11, P["white"], bold=True, anchor="lm")
    pl.circle(444, y, 3, fill=P["green"])


# --------------------------------------------------------------------- tiles --
def dot(pl, cx, cy, on=True):
    if on:
        pl.circle(cx, cy, 4.4, fill=mix(P["green"], INK, 0.62))
        pl.circle(cx, cy, 3.0, fill=P["green"])
    else:
        pl.circle(cx, cy, 3.0, fill="#353D4D")


def mtile(pl, x, y, w, h, key, lit=True, sub=True, px=None):
    """reference-style mode tile: dark tinted body, mode-colour frame + label."""
    col, lab = ACC[key], LAB[key]
    cx = x + w / 2
    if lit:
        pl.rect(x, y, w, h, fill=mix(col, INK, 0.84), outline=col, width=1.4, r=6)
        pl.rect(x + 5, y + 2.6, w - 10, 1, fill=mix(col, INK, 0.5))       # top sheen
        lc, sc = col, mix(col, "#8890A0", 0.45)
    else:
        pl.rect(x, y, w, h, fill=P["dim_fill"], outline=P["dim_bd"], width=1, r=6)
        lc, sc = "#4A5468", "#2E3646"
    if px is None:
        px = (13 if len(lab) <= 4 else 10.5) if w >= 56 else (12.5 if len(lab) <= 4 else 9.5)
    if sub and h >= 26:
        pl.text(cx, y + h * 0.40, lab, px, lc, bold=True, anchor="mm")
        pl.text(cx, y + h * 0.77, SUB[key], 6.5, sc, bold=True, anchor="mm", track=0.6)
    else:
        pl.text(cx, y + h / 2 + 0.5, lab, px, lc, bold=True, anchor="mm")


def strip(pl, y, active=None, h=30):
    """7 tiles across the page (x 5..475) with status dots; active=None -> all lit."""
    for i, k in enumerate(A.MODE_ORDER):
        x = 5 + i * 68
        on = active is None or k == active
        mtile(pl, x, y, 62, h, k, lit=on)
        dot(pl, x + 31, y + h + 7, on)


def badge(pl, key):
    """restyle the footer mode badge (cropped into the mode-logo picture)."""
    bx, by, bw, bh = A.BADGE
    pl.rect(bx - 1, by - 1, bw + 2, bh + 2, fill=P["panel"])
    mtile(pl, bx, by, bw, bh, key, sub=False, px=13 if len(LAB[key]) <= 4 else 11)


# --------------------------------------------------------------------- bars --
def bar_base(pl):
    pl.rect(0, 0, W, 44, fill=P["bar"])
    pl.rect(0, 43, W, 1.5, fill=P["line"])
    F.logo(pl)
    pl.rect(142, 5, 1, 34, fill=P["line"])


T4_X, T4_W = 146, 157            # callsign box (centre 224.5)
WELL_X = 308                     # date/time well


def bar0(pl):
    """page 0: t4 callsign centre (live), 'DIGITAL HOTSPOT' sub, t2 well right."""
    bar_base(pl)
    pl.rect(WELL_X - 3, 5, 1, 34, fill=P["line"])
    pl.text(T4_X + T4_W / 2, 38, "DIGITAL HOTSPOT", 8.5, P["cyan"], bold=True, anchor="mm", track=1.6)
    pl.rect(WELL_X, 2, 170, 25, fill=P["well"], outline=P["line"], width=1, r=5)
    right_glyphs(pl, 35)


def bar_mode(pl, sub, accent):
    """mode / info pages: no host data in the bar -> static title + status glyphs."""
    bar_base(pl)
    pl.rect(340, 5, 1, 34, fill=P["line"])
    A.chrome(pl, 241, 17, "DIGITAL HOTSPOT", 19)
    pl.text(241, 37, sub, 8.5, accent, bold=True, anchor="mm", track=1.4)
    A.status_dots(pl)


def band(pl, key, divider):
    """reference 'MODE: DMR' band; the live destination sits right of the divider."""
    pl.rect(2, 48, 476, 36, fill=P["panel"], outline=P["line"], width=1, r=6)
    pl.text(10, 66, "MODE:", 9.5, P["label"], bold=True, anchor="lm", track=1)
    pl.text(48, 66, LAB[key], 17, ACC[key], bold=True, anchor="lm", italic=0.1)
    pl.rect(divider, 54, 1, 24, fill=P["rule"])


def footer0(pl):
    pl.rect(0, FOOT0 - 1, W, 1.5, fill=P["line"])
    pl.rect(0, FOOT0 + 0.5, W, H - FOOT0, fill=P["panel"])
    for xx in (114, 216, 300):
        pl.rect(xx, FOOT0 + 6, 1, 26, fill=P["rule"])
    pl.text(448, 293, "73  ·  Ham Radio", 12, P["white"], bold=True, anchor="rm", italic=0.15)
    pl.text(448, 307, "Connects the World", 11.5, P["logo"], bold=True, anchor="rm", italic=0.15)
    F.globe(pl, 465, 300, 12)


# ------------------------------------------------------------- fit fallback --
def fit_fallback(page, plate, comps, sample, worst, alts):
    """If check() reports a width overflow for a comp in `alts`, switch it to
    the next fallback font (Roboto Mono = exact 0.6 em/char) and re-check."""
    alts = {k: list(v) for k, v in alts.items()}
    for _ in range(4):
        probs = A.check(page, plate, comps, sample, worst)
        hit = [n for n in alts if alts[n] and any(
            re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", p)
            and any(w in p for w in ("wid", "fit", "overflow")) for p in probs)]
        if not hit:
            return
        for n in hit:
            comps[n]["font"] = alts[n].pop(0)
            comps[n]["note"] = (comps[n].get("note", "") + " [font fallback: Jost overflowed]").strip()


# ============================================================ page 0: MMDVM ==
HERO_Y, HERO_H = 48, 72          # RX / TX frequency blocks
PAN_Y, PAN_H = 124, 130          # SYSTEM STATUS + DIGITAL MODES
ROWS = [PAN_Y + 24 + i * 34 for i in range(3)]          # 148, 182, 216 (boxes end 250)
TILE_X = [250 + i * 57 for i in range(4)]               # 4 cols x 49, gutter 8
TILE_Y = [PAN_Y + 26, PAN_Y + 76]                       # 2 rows x 36
STRIP_Y = 257                    # t1 status line


def plate0():
    pl = Plate()
    bar0(pl)
    # hero: RX / TX frequencies
    for x, col, fill, dim, ttl, sub in ((2, P["rx"], P["rx_fill"], P["rx_dim"], "RX", "RECEIVE  ·  MHz"),
                                        (242, P["tx"], P["tx_fill"], "#701010", "TX", "TRANSMIT  ·  MHz")):
        pl.rect(x, HERO_Y, 236, HERO_H, fill=fill, outline=col, width=2, r=8)
        pl.text(x + 10, HERO_Y + 13, ttl, 19, col, bold=True, anchor="lm")
        pl.text(x + 40, HERO_Y + 14, sub, 8.5, P["label"], bold=True, anchor="lm", track=1.2)
        F.bars(pl, x + 236 - 36, HERO_Y + 6, col, dim)
        pl.rect(x + 8, HERO_Y + 22, 220, 1, fill=dim)
    # SYSTEM STATUS: icon | caption over live value
    F.panel(pl, (2, PAN_Y, 236, PAN_H), "SYSTEM STATUS")
    for r, cap, glyph, col in zip(ROWS, ("LOCATION", "IP ADDRESS", "CPU TEMP"),
                                  (pin, net, chip), (P["amber"], P["cyan"], P["green"])):
        glyph(pl, 18, r + 21, col)
        pl.text(34, r + 4.5, cap, 7.5, P["label"], bold=True, anchor="lm", track=1.3)
    # DIGITAL MODES: aligned 4 x 2 grid, identical tiles, equal gutters, dots below
    F.panel(pl, (242, PAN_Y, 236, PAN_H), "DIGITAL MODES")
    for i, k in enumerate(A.MODE_ORDER):
        x, y = TILE_X[i % 4], TILE_Y[i // 4]
        mtile(pl, x, y, 49, 36, k)
        dot(pl, x + 24.5, y + 42)
    x, y = TILE_X[3], TILE_Y[1]                         # 8th cell: emblem, same frame
    pl.rect(x, y, 49, 36, fill=P["dim_fill"], outline=P["dim_bd"], width=1, r=6)
    tower(pl, x + 24.5, y + 16, P["blue"])
    # status line (t1) - moved off the top of the page
    pl.rect(2, STRIP_Y, 476, 22, fill=P["panel"], outline=P["line"], width=1, r=6)
    pl.circle(13, STRIP_Y + 11, 3.2, fill=P["green"])
    pl.text(22, STRIP_Y + 11, "STATUS", 9, P["cyan"], bold=True, anchor="lm", track=1.2)
    pl.rect(70, STRIP_Y + 4, 1, 14, fill=P["rule"])
    footer0(pl)
    return pl


def page_mmdvm():
    pl = plate0()
    plate = pl.save(os.path.join(OUT, "plate-MMDVM.png"))
    comps = {
        "t4":  C(T4_X, 3, T4_W, 30, "font-01", "yellow", "bar", xcen=1, new=True, txt_maxl=10,
                 note="owner callsign (new on src35 p0); centre of the top bar"),
        "t2":  C(WELL_X + 3, 5, 160, 18, "font-00", "white", "well", xcen=1, txt_maxl=20,
                 note="date+time '%x %X'; src35 txt_maxl=14, host sends up to 20"),
        "t1":  C(76, STRIP_Y + 2, 396, 18, "font-00", "white", "panel", txt_maxl=35,
                 note="status line above the footer (was a big band at the top)"),
        "t30": C(8, HERO_Y + 26, 224, 42, "font-07", "white", "rx_fill", txt_maxl=15),
        "t32": C(248, HERO_Y + 26, 224, 42, "font-07", "white", "tx_fill", txt_maxl=15),
        "t31": C(34, ROWS[0] + 9, 194, 26, "font-01", "white", "panel", txt_maxl=35),
        "t3":  C(34, ROWS[1] + 9, 194, 26, "font-01", "white", "panel", txt_maxl=35),
        "t20": C(34, ROWS[2] + 9, 194, 26, "font-01", "green", "panel", txt_maxl=20),
        "t200": C(304, 288, 10, 10, "font-00", "panel", "panel", txt="", note="TX caption dropped; hidden"),
        "t201": C(316, 288, 10, 10, "font-00", "panel", "panel", txt="", note="RX caption dropped; hidden"),
        "t202": C(328, 288, 10, 10, "font-00", "panel", "panel", txt="", note="CPU Temp caption dropped; hidden"),
        "b0":  dict(type="button", x=6, y=283, w=36, h=36, pco=P["white"], bco=P["panel"],
                    pic_png=REL + "btn-b0.png", note="replaces picture-0002 (MMDVM-only)"),
        "t203": C(44, 291, 70, 20, "font-00", "label", "panel"),
        "b1":  dict(type="button", x=118, y=283, w=36, h=36, pco=P["white"], bco=P["panel"],
                    pic_png=REL + "btn-b1.png", note="replaces picture-0003 (MMDVM-only)"),
        "t204": C(156, 291, 60, 20, "font-00", "label", "panel"),
        "b2":  dict(type="button", x=220, y=283, w=36, h=36, pco=P["white"], bco=P["panel"],
                    pic_png=REL + "btn-b2.png", note="replaces picture-0004 (MMDVM-only)"),
        "t205": C(258, 291, 40, 20, "font-00", "label", "panel"),
        "p0":  PIC(0, 0, 480, 320, pic_png=REL + "plate-MMDVM.png", replaces="picture-0000",
                   note="p0 already IS the full-page plate - no extra bg needed"),
    }
    extra = {"bg": False, "plate": REL + "plate-MMDVM.png", "remove": ["t0"],
             "replace_pictures": {"picture-0000": REL + "plate-MMDVM.png",
                                  "picture-0002": REL + "btn-b0.png",
                                  "picture-0003": REL + "btn-b1.png",
                                  "picture-0004": REL + "btn-b2.png"}}
    sample = dict(F.SAMPLE)
    sample.update({"t1": "Listening...", "t4": "N0CALL", "t3": "192.168.1.50"})
    worst = {"t2": "12/17/2026 13:45:22", "t1": "Listening ...", "t3": "192.168.1.51",
             "t30": "1296.0000", "t32": "1296.0000", "t4": "VA3ABCDEFG", "t20": "104.3°F"}
    # Jost 24 'VA3ABCDEFG' ~150 px in 157; RM24 (exactly 144 px) if check disagrees
    fit_fallback("MMDVM", plate, comps, sample, worst, {"t4": ["font-05"]})
    return plate, comps, extra, sample, worst


# ======================================================== mode-page pieces ==
MET_Y, MET_H = 168, 58           # RSSI | BER | third metric bar
DIV1, DIV2 = 149, 260            # metric dividers
STRIP_MODE_Y = 232


def hero_header(pl, y):
    mic(pl, 17, y + 11, P["green"])
    pl.text(27, y + 10, "ON AIR", 9, P["green"], bold=True, anchor="lm", track=1.2)


def metrics(pl):
    pl.rect(2, MET_Y, 476, MET_H, fill=P["panel"], outline=P["line"], width=1, r=6)
    for xx in (DIV1, DIV2):
        pl.rect(xx, MET_Y + 6, 1, MET_H - 12, fill=P["rule"])


# ---- single-caller pages: DStar, YSF, P25, NXDN, M17 -----------------------
def page_voice(key):
    sub, _lt, row1, row2, rssi, ber = A.VOICE[key]
    pl = Plate()
    bar_mode(pl, "MODE ACTIVE", P["green"])
    band(pl, key, 128)
    # hero: caller
    pl.rect(2, 88, 476, 76, fill=P["rx_fill"], outline=P["rx"], width=2, r=8)
    hero_header(pl, 88)
    A.flag_well(pl, 10, 108)
    pl.rect(90, 136, 380, 1, fill=P["rx_dim"])
    # RSSI | BER | third
    metrics(pl)
    tx = DIV2 + 6
    if row2[0] is None:                     # caption is plate art, styled like the comp captions
        pl.text(tx + 1, MET_Y + 11, row2[1], 16, P["label"], anchor="lm")
    if row2[2] is None:                     # static mode description (not a fake value)
        pl.text(tx + 1, MET_Y + 38, A.MODE_FULL[key], 17, P["grey"], bold=True, anchor="lm")
    strip(pl, STRIP_MODE_Y, active=key)
    A.mode_footer(pl, key)
    badge(pl, key)
    plate = pl.save(os.path.join(OUT, f"plate-{key}.png"))

    logo = A.LOGO_COMP[key]
    comps = {
        "t0":   C(90, 91, 382, 44, "font-07", "yellow", "rx_fill", txt_maxl=35),
        "t200": C(90, 137, 382, 24, "font-01", "white", "rx_fill", txt_maxl=30),
        "p1":   PIC(10, 108, 72, 50, flag=True, note="flag box (FLAGCODE timer); blank = picture-0019"),
        "tolets0": C(0, 310, 10, 10, "font-00", "panel", "panel", note="substr scratch - hidden"),
        logo:   PIC(*A.BADGE, pic_png=f"{REL}pic-{key}-{logo}.png", replaces=A.ORIG_LOGO[key],
                    note="mode logo -> footer badge (crop of plate)"),
    }
    cap, txt, fld = row1
    comps[cap] = C(134, 56, 64, 20, "font-00", "label", "panel", txt=txt, txt_maxl=6)
    comps[fld] = C(202, 50, 268, 32, "font-06", "white", "panel", txt_maxl=20)
    cap2, txt2, fld2 = row2
    if cap2:
        comps[cap2] = C(tx, MET_Y + 3, 200, 16, "font-00", "label", "panel", txt=txt2, txt_maxl=6)
    if fld2:
        comps[fld2] = C(tx - 2, MET_Y + 21, 212, 34, "font-05", "white", "panel", txt_maxl=20)
    comps[rssi[0]] = C(8, MET_Y + 3, 136, 16, "font-00", "label", "panel", txt="RSSI", txt_maxl=5)
    comps[rssi[1]] = C(6, MET_Y + 21, 140, 34, "font-06", "green", "panel", txt_maxl=10)
    comps[ber[0]] = C(DIV1 + 5, MET_Y + 3, 100, 16, "font-00", "label", "panel", txt="BER", txt_maxl=4)
    comps[ber[1]] = C(DIV1 + 3, MET_Y + 21, 104, 34, "font-06", "green", "panel", txt_maxl=10)

    sample = dict(A.VOICE_SAMPLE[key])
    for n, c in comps.items():
        if "txt" in c:
            sample[n] = c["txt"]
    worst = A.VOICE_WORST[key]
    if fld2:   # RM24 in 212 px = 14 chars ('at AMERICALINK' = 201.6 px); RM16 if still over
        fit_fallback(key, plate, comps, sample, worst, {fld2: ["font-04"]})
    extra = {"bg": True, "plate": f"{REL}plate-{key}.png", "keep": ["FLAGCODE"],
             "replace_pictures": {A.ORIG_LOGO[key]: f"{REL}pic-{key}-{logo}.png",
                                  "picture-0019": REL + "pic-flag-blank.png"}}
    return plate, comps, extra, sample, worst


# ---- DMR: two timeslot cards ------------------------------------------------
def page_dmr():
    pl = Plate()
    bar_mode(pl, "MODE ACTIVE", P["green"])
    band(pl, "DMR", 92)
    pl.rect(282, 54, 1, 24, fill=P["rule"])
    comps = {
        # band: slot captions + destination per slot (t1 = TS1 dest, t3 = TS2 dest)
        "t300": C(96, 56, 30, 20, "font-00", "rx", "panel", txt="TS1", txt_maxl=4),
        "t1":   C(128, 50, 150, 32, "font-05", "white", "panel"),
        "t304": C(288, 56, 34, 20, "font-00", "ts2", "panel", txt="TS2", txt_maxl=4),
        "t3":   C(324, 50, 148, 32, "font-05", "white", "panel"),
    }
    slots = [  # Y, colour, fill, dim, tgcap, tgname, src, alias, country, flag, rcap, rssi, bcap, ber
        (88, "rx", "rx_fill", "rx_dim", "t301", "t10", "t0", "t9", "t200", "p1", "t302", "t4", "t303", "t6"),
        (186, "ts2", "panel", "ts2_dim", "t305", "t11", "t2", "t8", "t202", "p2", "t306", "t5", "t307", "t7"),
    ]
    for n, (Y, col, fill, dim, tgcap, tgname, src, alias, ctry, flag, rcap, rssi, bcap, ber) in enumerate(slots, 1):
        pl.rect(2, Y, 476, 95, fill=P[fill], outline=P[col], width=2, r=8)
        pl.circle(13, Y + 12, 3, fill=P[col])
        pl.text(20, Y + 12, f"SLOT {n}", 9, P[col], bold=True, anchor="lm", track=1.2)
        pl.rect(9, Y + 21, 458, 1, fill=P[dim])
        A.flag_well(pl, 10, Y + 30)
        pl.rect(399, Y + 26, 1, 62, fill=P[dim])
        comps[tgcap] = C(78, Y + 4, 22, 16, "font-00", "label", fill, txt="TG", txt_maxl=7)
        comps[tgname] = C(102, Y + 4, 174, 16, "font-00", "cyan", fill, txt_maxl=30, new=True,
                          note=f"TS{n} talkgroup name (NextionDriver); NOT in src35 - add it")
        comps[ctry] = C(282, Y + 4, 188, 16, "font-00", "white", fill, txt_maxl=30)
        comps[flag] = PIC(10, Y + 30, 72, 50, flag=True, note=f"TS{n} flag box (TS{n}_FLAGCODE timer)")
        comps[src] = C(88, Y + 25, 310, 36, "font-06", "yellow", fill, txt_maxl=35)
        comps[alias] = C(88, Y + 63, 310, 20, "font-04", "white", fill, txt_maxl=40, new=True,
                         note=f"TS{n} type + talker alias (layout>2); NOT in src35 - add it")
        comps[rcap] = C(402, Y + 23, 70, 16, "font-00", "label", fill, txt="RSSI", txt_maxl=5)
        comps[rssi] = C(402, Y + 39, 70, 18, "font-04", "green", fill, txt_maxl=8)
        comps[bcap] = C(402, Y + 58, 70, 16, "font-00", "label", fill, txt="BER", txt_maxl=4)
        comps[ber] = C(402, Y + 74, 70, 16, "font-04", "green", fill, txt_maxl=6)
    comps["tolets0"] = C(0, 310, 10, 10, "font-00", "panel", "panel", note="TS1 substr scratch - hidden")
    comps["tolets2"] = C(10, 310, 10, 10, "font-00", "panel", "panel", note="TS2 substr scratch - hidden")
    comps["p0"] = PIC(*A.BADGE, pic_png=REL + "pic-DMR-p0.png", replaces="picture-0007",
                      note="mode logo -> footer badge (crop of plate)")
    A.mode_footer(pl, "DMR")
    badge(pl, "DMR")
    plate = pl.save(os.path.join(OUT, "plate-DMR.png"))
    sample = {"t1": "TG 3100", "t3": "TG 302", "t0": "1 N N0CALL", "t9": "N N0CALL John",
              "t200": "United States", "t10": "USA Nationwide", "t4": "-78dBm", "t6": "0.4%",
              "t2": "2 R VA3XYZ", "t8": "R VA3XYZ Marie", "t202": "Canada", "t11": "Canada Wide",
              "t5": "-101dBm", "t7": "1.2%"}
    for n, c in comps.items():
        if "txt" in c:
            sample[n] = c["txt"]
    worst = {"t0": "1 N VA3ABCDEFGHJ", "t2": "2 N VA3ABCDEFGHJ", "t1": "TG 3112345",
             "t3": "TG 3112345", "t9": "N VA3ABCD Jonathan Smithson",
             "t8": "N VA3ABCD Jonathan Smithson", "t10": "North America Regional",
             "t11": "North America Regional", "t200": "Unknown-Fusion Gateway",
             "t202": "Unknown-Fusion Gateway", "t4": "-101dBm", "t5": "-101dBm",
             "t6": "12.5%", "t7": "12.5%"}
    extra = {"bg": True, "plate": REL + "plate-DMR.png", "keep": ["TS1_FLAGCODE", "TS2_FLAGCODE"],
             "replace_pictures": {"picture-0007": REL + "pic-DMR-p0.png",
                                  "picture-0019": REL + "pic-flag-blank.png"}}
    return plate, comps, extra, sample, worst


# ---- POCSAG ----------------------------------------------------------------
def page_pocsag():
    pl = Plate()
    bar_mode(pl, "PAGER  ·  DAPNET", P["amber"])
    band(pl, "POCSAG", 128)
    F.panel(pl, (2, 90, 476, 190), "")
    pl.rect(446, 94, 22, 11, outline=ACC["POCSAG"], width=1, r=2)
    pl.rect(449, 96, 10, 4, fill=ACC["POCSAG"])
    pl.circle(463, 99.5, 1.4, fill=ACC["POCSAG"])
    A.mode_footer(pl, "POCSAG")
    badge(pl, "POCSAG")
    plate = pl.save(os.path.join(OUT, "plate-POCSAG.png"))
    comps = {
        # host sends "RIC: <n>" in t0 -> the stock "RIC:" caption (t200) would double it; hidden
        "t200": C(10, 310, 10, 10, "font-00", "panel", "panel", txt="", txt_maxl=4,
                  note="'RIC:' caption dropped (host text carries it); hidden"),
        "t0":   C(136, 50, 334, 32, "font-06", "yellow", "panel", txt_maxl=24),
        "t201": C(14, 92, 120, 16, "font-00", "cyan", "panel_hd", txt="MESSAGE", txt_maxl=7),
        "t1":   C(10, 114, 460, 162, "font-01", "white", "panel", txt_maxl=200, isbr=1,
                  note="message up to 200 chars; word-wrap on; 6 lines of Jost 24"),
        "p0":   PIC(*A.BADGE, pic_png=REL + "pic-POCSAG-p0.png", replaces="picture-0011",
                    note="mode logo -> footer badge (crop of plate)"),
    }
    sample = {"t200": "", "t201": "MESSAGE", "t0": "RIC: 0224",
              "t1": "DAPNET: Net tonight 19:00 local on TG 3100, all welcome. "
                    "Check in via RF or hotspot."}
    extra = {"bg": True, "plate": REL + "plate-POCSAG.png",
             "replace_pictures": {"picture-0011": REL + "pic-POCSAG-p0.png"}}
    return plate, comps, extra, sample, {"t0": "RIC: 2504009"}


# ---- Info ------------------------------------------------------------------
def page_info():
    pl = Plate()
    bar_mode(pl, "ABOUT THIS HOTSPOT", P["cyan"])
    F.panel(pl, (2, 47, 476, 108), "WPSD Digital Voice Hotspot")
    lines = [("MMDVM Multi-Mode Digital Voice Modem  ·  WPSD dashboard", P["white"]),
             ("Web dashboard: browse to the IP shown on the Home page.", P["label"]),
             ("Mode pages open automatically when a call is received", P["label"]),
             ("and return to Home when the modem goes idle.", P["label"])]
    for i, (t, c) in enumerate(lines):
        pl.text(12, 80 + i * 19, t, 13.5, c, anchor="lm")
    for i, k in enumerate(A.MODE_ORDER):
        mtile(pl, 5 + i * 68, 159, 62, 27, k, sub=False)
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
                           "fb2 skin  ·  Jost / Roboto Mono")):
        pl.text(252, 220 + i * 16, t, 12.5, P["label"], anchor="lm")
    A.footer_base(pl, F.FOOT_Y)
    pl.rect(114, F.FOOT_Y + 6, 1, 26, fill=P["rule"])
    plate = pl.save(os.path.join(OUT, "plate-Info.png"))
    comps = {
        "b0":   dict(type="button", x=6, y=284, w=35, h=35, pic_png=REL + "btn-home.png",
                     replaces="picture-0005", note="on b0.up: page MMDVM"),
        "t200": C(44, 291, 60, 20, "font-00", "label", "panel", txt="Home"),
    }
    extra = {"bg": True, "plate": REL + "plate-Info.png",
             "replace_pictures": {"picture-0005": REL + "btn-home.png"}}
    return plate, comps, extra, {"t200": "Home"}, {}


# ---- WPSD splash -------------------------------------------------------------
WPSD_BAND = (36, 262, 444, 293)   # fb1 mode-badge row on the splash (x0, y0, x1, y1)


def page_wpsd():
    plate, comps, extra, sample, worst = A.page_wpsd()   # fb1 splash; saved to OUT
    comps["p0"]["pic_png"] = REL + "plate-WPSD.png"
    # swap the fb1 badge row for the fb2 tiles, only if the band background is flat
    x0, y0, x1, y1 = WPSD_BAND
    probe = []
    if hasattr(plate, "convert"):
        img = plate.convert("RGB")
        probe = [img.getpixel((x, y)) for x in (x0, (x0 + x1) // 2, x1 - 1) for y in (y0, y1 - 1)]
        probe += [img.getpixel((x0, (y0 + y1) // 2)), img.getpixel((x1 - 1, (y0 + y1) // 2))]
    if probe and len(set(probe)) == 1:
        bg = "#%02X%02X%02X" % probe[0]
        pl = Plate()
        pl.rect(0, 0, W, H, fill=bg)
        tw, gap = 48, 6
        sx = (W - (7 * tw + 6 * gap)) / 2
        for i, k in enumerate(A.MODE_ORDER):
            mtile(pl, sx + i * (tw + gap), y0 + 5, tw, 20, k, sub=False, px=10 if len(LAB[k]) <= 4 else 8)
        tmp = os.path.join(OUT, "_wpsd-band.png")
        band_img = pl.save(tmp).convert("RGB").crop(WPSD_BAND)
        os.remove(tmp)
        img.paste(band_img, (x0, y0))
        plate = img
        plate.save(os.path.join(OUT, "plate-WPSD.png"))
    else:
        print("note: WPSD badge row not flat - kept fb1 badges")
    extra = {"bg": False, "plate": REL + "plate-WPSD.png",
             "replace_pictures": {"picture-0001": REL + "plate-WPSD.png"}}
    return plate, comps, extra, sample, worst


# ==================================================================== main ==
def main():
    os.makedirs(OUT, exist_ok=True)
    for b in ("b0", "b1", "b2"):
        F.button_icon(b).save(os.path.join(OUT, f"btn-{b}.png"))
    A.home_icon().save(os.path.join(OUT, "btn-home.png"))
    Image.new("RGB", (72, 50), rgb(P["black"])).save(os.path.join(OUT, "pic-flag-blank.png"))

    builders = {"MMDVM": page_mmdvm, "DMR": page_dmr, "POCSAG": page_pocsag,
                "Info": page_info, "WPSD": page_wpsd}
    for k in A.VOICE:
        builders[k] = (lambda k=k: page_voice(k))

    inv = json.load(open(os.path.join(FB1, "inventory_all.json")))
    pages_json, problems, previews = {}, [], []
    for page in A.PAGES:
        plate, comps, extra, sample, worst = builders[page]()
        for c in comps.values():
            if c.get("type") == "picture" and c.get("pic_png", "").startswith(REL + "pic-"):
                plate.crop((c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"])).save(
                    os.path.join(HERE, c["pic_png"]))
        problems += A.check(page, plate, comps, sample, worst)
        removed = set(extra.get("remove", []))
        missing = sorted({r["name"] for r in inv[page]} - set(comps) - removed)
        if missing:
            problems.append(f"{page}: inventory components not laid out: {missing}")
        for n, c in comps.items():
            if "font fallback" in c.get("note", ""):
                print(f"note: {page}.{n} switched to {c['font']} (fit fallback)")
        pv = A.preview(page, plate, comps, sample)
        pv.save(os.path.join(OUT, f"preview-{page}.png"))
        previews.append((page, pv))
        pages_json[page] = dict(extra, components=comps)

    cols, gap = 2, 6
    rows = (len(previews) + 1) // 2
    sheet = Image.new("RGB", (cols * W + (cols + 1) * gap, rows * (H + 18) + gap), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    for i, (page, pv) in enumerate(previews):
        x, y = gap + (i % cols) * (W + gap), gap + (i // cols) * (H + 18)
        d.text((x, y), page, fill=(255, 255, 255))
        sheet.paste(pv, (x, y + 14))
    sheet.save(os.path.join(OUT, "preview-all.png"))

    doc = {"size": [W, H], "palette": P,
           "notes": ["Same schema/mechanics as fb1 fb_all_layout.json; image paths are relative to the fb2 folder (out-fb2/).",
                     "bg=true: build inserts the page plate as a full-page picture, FIRST component, appended at END of picture list.",
                     "MMDVM and WPSD: bg=false - p0 already is the full page; replace the picture in place.",
                     "new=true components do not exist in src35: add as text, sta=1.",
                     "Timers (FLAGCODE, TS1_FLAGCODE, TS2_FLAGCODE) and tolets* must stay."],
           "pages": pages_json}
    with open(os.path.join(HERE, "fb2_layout.json"), "w") as fh:
        json.dump(doc, fh, indent=2, ensure_ascii=False)
    print("wrote out-fb2/*, fb2_layout.json")
    for p in problems:
        print("WARN", p)
    print("checks:", "OK" if not problems else f"{len(problems)} warning(s)")


if __name__ == "__main__":
    main()
