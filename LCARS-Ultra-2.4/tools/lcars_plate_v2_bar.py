#!/usr/bin/env python3
"""LCARS Ultra (folder LCARS-Ultra) - plates + layout for all ten WPSD pages.

Usage:  python3 lcars_plate_v2_bar.py      (then apply_v2bar.py; see notes_lcars-ultra.md)
Needs panel_font.py and lcars_kit.py beside it, the fonts named there, the panel fonts (.zi)
of src35 and extra-fonts/, the base project src35 (read only) and the gif in assets/incoming.
Writes, under this folder:
  out-lcars-v2/plate-<Page>.png            480x320 background plate per page
  out-lcars-v2/preview-<Page>.png          plate + sample host text (samples live ONLY here);
                                           on caller pages: a station is transmitting
  out-lcars-v2/preview-<Page>-idle.png     caller pages while nobody transmits
  out-lcars-v2/preview-<Page>-pressed.png  the same with one button held down
  out-lcars-v2/anim-<Page>.gif             the page in motion, in real time
  out-lcars-v2/lit-<Page>.png              every animation cell lit at once
  out-lcars-v2/blank-<Page>.png            frame only, no text at all
  out-lcars-v2/preview-all*.png, blank-all.png   contact sheets
  out-lcars-v2/lcarspic-*.png, lcarsbtn-*.png    logo / idle panel / button pictures (crops)
  out-lcars-v2/lcarspic-anim.png           the lit look of all animation cells, packed
  out-lcars-v2/lcarstx-<n>.png             frames of the INCOMING TRANSMISSION panel
  ...-medium.png, ...-large.png            the same files for the bigger text size tiers
  lcars_layout_v2.json                     layout read by apply_v2bar.py
out-lcars-v2/ is scratch output (git-ignored).

Page scheme (the arrangement of lcars3): full-width top bar with the page name, caller or owner
in gold, the readings cut into the closing bar, rail tabs with their values beside them.  On
caller pages the bottom 66 px belong to the transmission panel.  Its left part is ONE picture component (idle
furniture or an animation frame), its right part is baked furniture around two text fields
(mode, source).  All text in blocks is art; components show live values only.
"""
import json
import math
import os
import tomllib

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

import panel_font
from size_cfg import ANTONIO, BIG_FONTS, FONT_ROUND, FONT_SCALE, SMALL_FONTS
from lcars_kit import (BLACK, CR, CX, DH, DW, FLAG, GAP, H, HAVE_TITLE, K, LEAD, P, RAIL_R, RAIL_X,
                       RW, S, STRIP, SX, SY, TIER_STEPS, TITLE_TTF, TOP, TOP_END, TOP_H, VX, W, X,
                       Y, Plate, blinker, cascade, elbow_bl, elbow_tl, end_cap, is565, mix, pill,
                       rail, rect, rgb, round_r, segs, tab, window)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_REL = "out-lcars-v2"
OUT = os.path.join(HERE, OUT_REL)
LAYOUT_JSON = os.path.join(HERE, "lcars_layout_v2.json")
SRC = os.path.join(os.path.dirname(HERE), "base-src")   # base project of this size, read only
GIF = os.path.join(HERE, "assets", "incoming", "incoming-transmission-star-trek.gif")

MODE_ORDER = ["DMR", "DStar", "YSF", "P25", "NXDN", "POCSAG", "M17"]
# Four frame colours.  A mode has the same colour in the list on MMDVM and as the frame of its
# own page; the second colour is the frame's other half there.
MODE_COL = {"DMR": "bluey", "DStar": "african-violet", "YSF": "gold", "P25": "almond-creme",
            "NXDN": "bluey", "POCSAG": "almond-creme", "M17": "african-violet"}
MODE_ALT = {"DMR": "african-violet", "DStar": "gold", "YSF": "bluey", "P25": "bluey",
            "NXDN": "gold", "POCSAG": "african-violet", "M17": "almond-creme"}
FRAME = ("bluey", "african-violet", "almond-creme", "gold")
TITLE = {"DMR": "DMR", "DStar": "D-STAR", "YSF": "YSF", "P25": "P25", "NXDN": "NXDN",
         "POCSAG": "POCSAG", "M17": "M17"}
DESC = {"DMR": "DIGITAL MOBILE RADIO", "DStar": "DIGITAL VOICE", "YSF": "SYSTEM FUSION",
        "P25": "APCO PROJECT 25", "NXDN": "DIGITAL NARROWBAND", "POCSAG": "PAGING",
        "M17": "OPEN RADIO"}
ORIG_LOGO = {"DMR": "picture-0007", "DStar": "picture-0006", "YSF": "picture-0008",
             "P25": "picture-0009", "NXDN": "picture-0010", "POCSAG": "picture-0011",
             "M17": "picture-0012"}
LOGO_COMP = {k: ("p2" if k == "M17" else "p0") for k in ORIG_LOGO}
PAGES = ["MMDVM", "DMR", "DStar", "YSF", "P25", "NXDN", "POCSAG", "M17", "Info", "WPSD", "Comms"]
# The design credit on Info: the only place where the designer's call may be written.  The
# call of the hotspot's owner always comes from the host.
DESIGNER = "K9POP"
CREDIT = "LCARS Ultra design by K9POP"
# Calls of real people: never in a sample, for whatever stands beside them is made up.
REAL_CALLS = (DESIGNER, "SP2EOE", "KF0BBG", "9V1PL", "VA3XYZ", "KR4FOF")

# ----------------------------------------------------------------- fonts ----
# Panel fonts by height, smallest first: 00-07 are in base-src, 08 and up in extra-fonts/
# (24-27 = Jost 64..76, 28-33 = Roboto Mono 64..84; 34-35 = Jost 12 and 14, 36-37 = Roboto
# Mono 12 and 14).  00-07 hold ASCII only: a degree sign shows as a space in them.
def _ids(*numbers):
    return ["font-%02d" % i for i in numbers]


LOW = 12 if SMALL_FONTS else 16             # height of the first font of a ladder
STEP = {h: i for i, h in enumerate(([12, 14] if SMALL_FONTS else []) + list(range(16, 85, 4)))}
LADDER = {"Jost": _ids(*((34, 35) if SMALL_FONTS else ()), 0, 8, 1, 9, 2, 10, 3, 11, 12, 13,
                       14, 15, *((24, 25, 26, 27) if BIG_FONTS else ())),
          "RM": _ids(*((36, 37) if SMALL_FONTS else ()), 4, 16, 5, 17, 6, 18, 7, 19, 20, 21,
                     22, 23, *((28, 29, 30, 31, 32, 33) if BIG_FONTS else ()))}


def _by_design_height(fids):
    """The builders name fonts by their height on the 3.5" build; this is the font here.  Never
    under 16 px to begin with: fit_tiers() goes lower only where the text does not fit."""
    return {h: fids[STEP[max(16, (int(h * FONT_SCALE) + FONT_ROUND) // 4 * 4)]]
            for h in range(16, 49, 4)}


JOST = _by_design_height(LADDER["Jost"])
RM = _by_design_height(LADDER["RM"])
# Antonio ExtraBold (degree sign included) at the heights of JOST[24], [26] and [28]
XB24, XB26, XB28 = ANTONIO
# Room on the glass, not in the design, decides how much text a box takes: a few boxes are cut
# differently on the screens smaller than the 3.5" one, and the bars of the 320 px wide ones.
SMALLER, NARROW = K < 1, DW < 400
FACE_OF = {fid: name for name, fids in LADDER.items() for fid in fids}

# Text size tiers of the SIZE button.  The layout is written in the small tier; medium and
# large are up to one and two ladder steps (4 px each) bigger, see fit_tiers().
TIERS = ["small", "medium", "large"]
SUFFIX = ["", "-medium", "-large"]      # of the per-tier plate / button / preview files
_pf = {}


def pfont(fid):
    if fid not in _pf:
        path = os.path.join(SRC, "fonts", fid + ".zi")
        if not os.path.exists(path):
            path = os.path.join(HERE, "extra-fonts", fid + ".zi")
        _pf[fid] = panel_font.ZiFont(path)
    return _pf[fid]


def check_ladder():
    for name, fids in LADDER.items():
        found = [pfont(fid).height for fid in fids]
        expected = [h for h in STEP if h >= LOW][:len(fids)]
        if found != expected:
            raise SystemExit(f"{name} fonts have heights {found}, expected {expected}")


# ------------------------------------------------------------ components ----
def C(x, y, w, h, fnt, pco, bco="black", xcen=0, **extra):
    x, y, w, h = rect(x, y, w, h)       # builders write design units
    d = dict(type="text", x=x, y=y, w=w, h=h, font=fnt, pco=P[pco], bco=P[bco], xcen=xcen)
    d.update(extra)
    return d


def HIDDEN(x, y, bco="black", **extra):
    return C(x, y, 10, 10, "font-00", bco, bco, hidden=True, **extra)


def park(comps, names, x, y, bco, cols=3, **extra):
    """Hidden components in rows on a flat area of colour `bco`.  The captions of the base
    project end here: a component can only draw plain Jost, so captions are art."""
    for i, name in enumerate(names):
        comps[name] = HIDDEN(x + i % cols * 13, y + i // cols * 13, bco, **extra)


def PIC(x, y, w, h, **extra):
    x, y, w, h = rect(x, y, w, h)
    d = dict(type="picture", x=x, y=y, w=w, h=h)
    d.update(extra)
    return d


def FLAGPIC(x, y, **extra):
    """Flag box: the size of the flag pictures, centred where the design has its 72x50."""
    d = dict(type="picture", x=X(x) + (X(x + 72) - X(x) - FLAG[0]) // 2, y=Y(y),
             w=FLAG[0], h=FLAG[1])
    d.update(extra)
    return d


def pic_name(page, comp):
    return f"{OUT_REL}/lcarspic-{page}-{comp}.png"


def BTN(page, comp, at, note, **extra):
    """Button component.  faces: per tier, pic = crop of the plate and pic2 = the same
    button lit up."""
    x, y, w, h = rect(*at)
    png = f"{OUT_REL}/lcarsbtn-{page}-{comp}"
    return dict(type="button", x=x, y=y, w=w, h=h,
                faces=[[f"{png}{sfx}.png", f"{png}{sfx}-pressed.png"] for sfx in SUFFIX],
                note=note, **extra)


def plates(page):
    """Plate files of a page, one per tier.  The boot splash has only one."""
    return [f"{OUT_REL}/plate-{page}{sfx}.png" for sfx in (SUFFIX if page != "WPSD" else [""])]


# ------------------------------------------------------------- animation ----
# Every cell of a track has a resting look (the plate) and a lit look.  Each step of `fxtimer`
# puts the last cell back to rest and lights the next one: two small picture crops.  A track
# with a single cell blinks.
FX_PERIOD = 250                         # ms per tick
EVERY = {"cascade": 2,                  # ticks per step: rows of the data cascade
         "modes": 4,                    # pointer along the mode row
         "blink": 4,                    # indicator block of a strip
         "scan": 1,                     # listening for a station, only while idle
         "boot": 1}                     # start-up bar of the splash
IDLE_ONLY = {"scan"}                    # over txpic, which shows the frames while transmitting
ATLAS_PNG = f"{OUT_REL}/lcarspic-anim.png"

# ---------------------------------------------------- transmission panel ----
PANEL_Y, PANEL_H, BAR = 252, 66, 7      # bars along the top and the bottom edge
PANEL_END = PANEL_Y + PANEL_H
CELL_X, CELL_W, CELLS = 114, 13, 14     # lamps of the bars, 17 px apart: 114 .. 348
TX_BOX = (0, PANEL_Y, 348, PANEL_H)     # one picture; mode and source are right of it
TX_FRAMES, TX_PERIOD = 6, 250           # animation frames, timer period in ms
TX_IDLE_PNG = f"{OUT_REL}/lcarspic-tx-idle.png"
TX_PNGS = [f"{OUT_REL}/lcarstx-{i}.png" for i in range(TX_FRAMES)]
TX_SOURCE = {"idle": ("STANDBY", "african-violet"), "R": ("RF", "gold"), "N": ("NETWORK", "frost")}

# The gif (374x211): frame 0 has clean black and no glow around the letters.
GIF_EMBLEM = (138, 62, 236, 134)
GIF_LINES = [((70, 36, 302, 62), 134, 267, 202),       # crop -> x, y, width: INCOMING TRANSMISSION
             ((103, 138, 270, 158), 134, 290, 134)]    # STARFLEET COMMAND
EMBLEM_AT, EMBLEM_SIZE = (60, 261), (65, 48)
_art = {}


def gif_art():
    """(emblem, [(letter mask, x, y)]) from the gif.  The letters become a clean mask, so they
    can be drawn sharp and in palette colours."""
    if not _art:
        with Image.open(GIF) as gif:
            src = gif.convert("RGB")
        emblem = src.crop(GIF_EMBLEM).resize(tuple(round(v * K) for v in EMBLEM_SIZE),
                                             Image.LANCZOS)
        emblem = emblem.filter(ImageFilter.UnsharpMask(1, 80, 0))
        _art["emblem"] = emblem.point(lambda v: 0 if v < 32 else v)     # drop the noise
        lines = []
        for crop, x, y, width in GIF_LINES:
            part = src.crop(crop).convert("L")
            part = part.resize((part.width * S, part.height * S), Image.LANCZOS)
            part = part.point(lambda v: max(0, min(255, (v - 70) * 255 // 70)))
            part = part.crop(part.getbbox())
            wide = round(width * K * S)
            size = (wide, round(part.height * wide / part.width))
            lines.append((part.resize(size, Image.LANCZOS), x, y))
        _art["lines"] = lines
    return _art["emblem"], _art["lines"]


def comm(pl, col):
    """The left end of the panel: rail block with the leads of both bars, one shape."""
    mid = PANEL_Y + PANEL_H // 2
    elbow_tl(pl, PANEL_Y, mid, BAR, CELL_X - GAP, col, fr=8)
    elbow_bl(pl, mid, PANEL_END - BAR, PANEL_END, CELL_X - GAP, col, fr=8)
    pl.label((RAIL_X, PANEL_Y, RW, PANEL_H), "COMM", cap=11, at="mid")


def cell_x(n):
    return CELL_X + n * (CELL_W + GAP)


def panel_idle(pl):
    """Idle furniture in TX_BOX.  It must be the same on every page: they share the picture."""
    comm(pl, "lilac")
    segs(pl, CELL_X, TX_BOX[2], PANEL_Y, BAR, [(None, "african-violet"), (30, "almond-creme")])
    for n in range(CELLS):
        at = (cell_x(n), PANEL_END - BAR, CELL_W, BAR)
        pl.block(*at, P["frost" if pl.cell("scan", *at) else "galaxy-gray"])
    pl.stamp(ImageEnhance.Brightness(gif_art()[0]).enhance(0.5), *EMBLEM_AT)
    pl.caps(134, 292, "CHANNEL CLEAR", 15, P["almond-creme"], within=(CX, PANEL_Y + BAR, 280, 52))


def panel_side(pl, comps, key, calls):
    """Mode and source, framed by the closing bracket of the panel; both states share it.
    calls: (host field, index of the R / N letter, what the panel calls this caller)."""
    x, col = TX_BOX[2] + GAP, P["lilac"]
    pl.block(x, PANEL_Y, CR - x, BAR, col, tr=16)
    pl.block(x, PANEL_END - BAR, CR - x, BAR, col, br=16)
    # "NETWORK" in 20 px needs the bracket's whole inside on the narrow screens
    side, fr, tx, tw = (6, 4, x, 116) if NARROW else (8, 8, x + 2, 106)
    pl.block(CR - side, PANEL_Y, side, PANEL_H, col, tr=16, br=16)
    pl.fillet(CR - side, PANEL_Y + BAR, fr, col, "tr")
    pl.fillet(CR - side, PANEL_END - BAR, fr, col, "br")
    comps["txpic"] = PIC(*TX_BOX, pic_png=TX_IDLE_PNG, new=True,
                         note="idle furniture or an INCOMING TRANSMISSION frame (txtimer)")
    comps["txmode"] = C(tx, PANEL_Y + BAR, tw, 26, RM[24], "almond-creme", txt=TITLE[key],
                        txt_maxl=10, new=True, states=[TITLE[key]] + [c[2] for c in calls],
                        note="mode (DMR: and slot) of the transmission")
    comps["txsrc"] = C(tx, PANEL_Y + BAR + 26, tw, 26, RM[24], TX_SOURCE["idle"][1],
                       txt=TX_SOURCE["idle"][0], txt_maxl=10, new=True,
                       states=[t for t, _ in TX_SOURCE.values()], note="RF, NETWORK or STANDBY")
    return {"calls": [list(c) for c in calls], "mode": TITLE[key], "idle_png": TX_IDLE_PNG,
            "frames": TX_PNGS, "period": TX_PERIOD,
            "source": {k: [t, P[c]] for k, (t, c) in TX_SOURCE.items()}}


def tx_frames():
    """Draw the animation: the gif's emblem and lettering in the open COMM frame.  They swell
    and fade once per loop while lights run along both bars towards COMM.  Six steps bring
    every light to the place of the next one, so the loop has no seam.  Returns the problems."""
    emblem, lines = gif_art()
    chase = ["canary", "gold", "red"] + ["galaxy-gray"] * (TX_FRAMES - 3)   # head, tail, off
    probs, seen = [], set()
    for i, png in enumerate(TX_PNGS):
        glow = 0.5 - 0.5 * math.cos(2 * math.pi * i / TX_FRAMES)
        pl = Plate("tx")
        comm(pl, "frost")
        for n in range(CELLS):
            for y in (PANEL_Y, PANEL_END - BAR):
                pl.block(cell_x(n), y, CELL_W, BAR, P[chase[(n + i) % TX_FRAMES]])
        pl.stamp(ImageEnhance.Brightness(emblem).enhance(1 + 0.35 * glow), *EMBLEM_AT)
        for (mask, x, y), shade in zip(lines, (0.12, 0.25)):      # yellow, never orange
            ink = mix(mix(P["gold"], BLACK, shade), P["canary"], 0.8 * glow)
            pl.im.paste(Image.new("RGB", mask.size, rgb(ink)), (X(x) * S, Y(y) * S), mask)
        x, y, w, h = rect(*TX_BOX)
        im = pl.image().crop((x, y, x + w, y + h))
        im.save(os.path.join(HERE, png))
        seen.add(im.tobytes())
        probs += pl.probs
    if len(seen) < TX_FRAMES:
        probs.append(f"tx: only {len(seen)} different frames")
    return probs


def tx_view(comps, sample, tx, frame):
    """What txtimer makes of the sample text: (components, sample, pictures)."""
    comps, sample = {n: dict(c) for n, c in comps.items()}, dict(sample)
    mode, state = tx["mode"], "idle"
    for fld, at, name in tx["calls"]:
        key = sample.get(fld, "")[at:at + 2]
        if key in ("R ", "N "):
            mode, state = name, key[0]
    sample["txmode"] = mode
    sample["txsrc"], comps["txsrc"]["pco"] = tx["source"][state]
    return comps, sample, {} if state == "idle" else {"txpic": tx["frames"][frame]}


# ------------------------------------------------------------ size tiers ----
# Keys of a text component that only matter here (not written to the layout):
#   grp    components that must stay in step (rows of a column, readings of a bar)
#   states all strings the theme's own code writes into it
#   tails  small letters may arrive, so the tails of g j p q y need room as well
TIER_KEYS = {"hidden", "grp", "states", "tails"}


def _fits(c, fid, txt):
    """Whether the panel shows all of `txt`.  The font cell may be taller than the box as long
    as no row with ink is cut: capitals and digits leave the bottom of the cell empty."""
    f = pfont(fid)
    if c.get("isbr"):
        return len(f.wrap(txt, c["w"])) * f.height <= c["h"]
    return f.width(txt) <= c["w"] and (
        f.height <= c["h"] or f.ink_bottom(txt + ("gjpqy" if c.get("tails") else "")) < c["h"])


def _steps(c, fonts, texts):
    """The most ladder steps, out of `fonts`, at which every string fits."""
    return next((i for i in range(len(fonts) - 1, 0, -1)
                 if all(_fits(c, fonts[i], t) for t in texts)), 0)


def fit_tiers(comps, sample, worst):
    """Give every visible text component `fonts`, one entry per tier.  Positions cannot
    change at runtime, so the box is the limit: a tier takes its full step if the longest
    expected string fits, else a smaller one.  If the longest string allows no growth at
    all, the typical one decides and the panel cuts the long one at the right."""
    steps, groups, texts, base = {}, {}, {}, {}
    for name, c in comps.items():
        if c["type"] != "text" or c.get("hidden"):
            continue
        if c.get("states"):
            usual = longest = c["states"]
        else:
            usual = [sample.get(name, "")]
            longest = usual + ([worst[name]] if name in worst else [])
        texts[name] = usual, longest
        ladder = LADDER[FACE_OF[c["font"]]]
        top = ladder.index(c["font"])
        # small tier: step down until the longest string fits, or else the typical one
        base[name] = next((i for want in (longest, usual) for i in range(top, -1, -1)
                           if all(_fits(c, ladder[i], t) for t in want)), 0)
        groups.setdefault(c.get("grp", name), []).append(name)
    for names in groups.values():
        at = min(base[n] for n in names)
        for n in names:
            comps[n]["font"] = LADDER[FACE_OF[comps[n]["font"]]][at]

    def measure(name):
        c = comps[name]
        usual, longest = texts[name]
        ladder = LADDER[FACE_OF[c["font"]]]
        at = ladder.index(c["font"])
        c["fonts"] = ladder[at:at + max(TIER_STEPS) + 1]        # candidates, 4 px apart
        steps[name] = [_steps(c, c["fonts"][:up + 1], longest)
                       or _steps(c, c["fonts"][:up + 1], usual) for up in TIER_STEPS]

    for names in groups.values():
        for n in names:
            measure(n)
        # a box that is full in the small tier: start one font lower, or SIZE would do nothing
        ladder = LADDER[FACE_OF[comps[names[0]]["font"]]]
        at = ladder.index(comps[names[0]]["font"])
        if at and not min(steps[n][-1] for n in names):
            for n in names:
                comps[n]["font"] = ladder[at - 1]
                measure(n)
    for names in groups.values():
        low = [min(steps[n][t] for n in names) for t in range(len(TIERS))]
        for n in names:
            comps[n]["fonts"] = [comps[n]["fonts"][i] for i in low]


def at_tier(comps, tier):
    """The components as they are on the panel in `tier`."""
    out = {}
    for name, c in comps.items():
        c = dict(c)
        if "fonts" in c:
            c["font"] = c["fonts"][tier]
        out[name] = c
    return out


# ================================================================== pages ==
# Each builder returns (Plate, components, extra_json, sample, worst)

def strip(pl, y, light, first, long, end, opens=False):
    """The rest of a thin strip whose elbow's lead ends at 170: indicator block, then three
    segments.  Where it opens a panel, the first one is half as high and hangs from the top
    edge.  Neighbours never share a colour, along the strip or across it (Plate.twins)."""
    blinker(pl, 174, y, 12, STRIP, light)
    segs(pl, 190, CR, y, STRIP,
         [(54, first, STRIP // 2 if opens else STRIP), (None, long), (20, end)])


def top_bar(pl, title, arm_bottom, main, alt, desc=None):
    """The bar across the top of every page: elbow with the page name in its lead, a block in
    `main` (what the page is; the clock on MMDVM), an indicator, a block in `alt`, a round end.
    Returns the rectangles of the `main` block and of the end.  arm_bottom None: no rail arm,
    the lead has a round left end."""
    if arm_bottom is None:
        r = round_r(RAIL_X, TOP, LEAD - RAIL_X, TOP_H)
        pl.block(RAIL_X, TOP, LEAD - RAIL_X, TOP_H, P["harvestgold"], tl=r, bl=r)
    else:
        elbow_tl(pl, TOP, arm_bottom, TOP_H, LEAD, "harvestgold")
    pl.label((RAIL_R, TOP, LEAD - RAIL_R, TOP_H), title, cap=17, right=8, off=4.5)
    second, last = (c for c in FRAME if c not in (main, alt))
    seg = (LEAD + GAP, TOP, 180, TOP_H)
    pl.block(*seg, P[main])
    if desc:
        pl.label(seg, desc, cap=11, right=8, off=5)
    blinker(pl, 394, TOP, 10, TOP_H, second)
    pl.block(408, TOP, 38, TOP_H, P[alt])
    end = (450, TOP, CR - 450, TOP_H)
    end_cap(pl, *end, last)
    return seg, end


def header(pl, key, arm_bottom):
    """Top bar of a mode page.  Returns its round end, which replaces the old mode logo."""
    return top_bar(pl, TITLE[key], arm_bottom, MODE_COL[key], MODE_ALT[key], DESC[key])[1]


def mode_row(pl, x0, y, h, track=None):
    """The seven modes as the segments of an elbow's bar.  With `track` they light up."""
    w = (CR - x0 - GAP * 6) // 7
    for i, key in enumerate(MODE_ORDER):
        x = x0 + i * (w + GAP)
        last = i == len(MODE_ORDER) - 1
        bw = CR - x if last else w
        r = round_r(x, y, bw, h) if last else 0
        lit = track and pl.cell(track, x, y, bw, h)
        pl.block(x, y, bw, h, P["canary" if lit else MODE_COL[key]], tr=r, br=r)
        pl.label((x, y, bw, h), TITLE[key], cap=10.5, right=11 if last else 6, off=(h - 10.5) / 2)


def lift(box, up=3):
    """A window is open to the field above it: its value may start `up` px higher, so that
    the bigger text sizes do not stand on the foot of the window."""
    x, y, w, h = box
    return x, y - up, w, h + up


# ---- MMDVM (page 0, idle) --------------------------------------------------
MMDVM_SAMPLE = {"t0": "N0CALL 1234567", "t1": "Listening...", "t2": "12/17/26 13:45:22",
                "t3": "192.168.100.146", "t20": "42.5 °C",
                "t30": "445.0000", "t32": "440.0000", "t31": "Mesa, AZ", "t21": "1200 MHz",
                "t22": "0.42 0.37 0.21", "t23": "32%"}
# t2: the host runs with LC_TIME=C, so %x is MM/DD/YY: a 4-digit year never reaches the panel.
MMDVM_WORST = {"t2": "12/17/26 13:45:22", "t0": "VA3ABCD 3021234", "t1": "Listening ...",
               "t3": "192.168.100.200", "t20": "107.6 °F", "t30": "1296.0000", "t32": "1296.0000"}
PILL_CAP = (13, 14, 15)         # height of the button captions per tier


def page_mmdvm():
    pl, comps, tier = Plate("MMDVM"), {}, Plate.TIER
    # upper panel: clock in the top bar, owner, status; its closing bar carries the frequencies
    (sx, sy, sw, sh), _ = top_bar(pl, "MMDVM", 72, "gold", "almond-creme")
    comps["t2"] = C(sx, sy, sw, sh, JOST[20], "black", "gold", xcen=1, txt_maxl=20,
                    note="live date+time '%x %X'")
    # The host also writes the call to t4 and the ID to t5 in screen layouts above 2.  Both are
    # in t0 already, so t4 / t5 are not added (src35 does not have them either).
    y = 72 if SMALLER else 76
    comps["t0"] = C(CX, 31, CR - CX, y - 31, JOST[40], "gold", txt_maxl=30, note="owner call + ID")
    comps["t1"] = C(CX, y, 226, 103 - y if SMALLER else 27, JOST[24], "almond-creme", txt_maxl=35, tails=True, note="status")
    cascade(pl, 300, 80, 178, 3, seed="MMDVM")
    elbow_bl(pl, 76, 106, 136, 60, "almond-creme")
    box, x = window(pl, 64, 106, 30, 40, 142, "bluey", "RX", cap=15)
    comps["t30"] = C(*lift(box), RM[28], "orange", txt_maxl=15, ycen=2, grp="freq", note="RX frequency")
    box, x = window(pl, x, 106, 30, 40, 142, "african-violet", "TX", cap=15)
    comps["t32"] = C(*lift(box), RM[28], "orange", txt_maxl=15, ycen=2, grp="freq", note="TX frequency")
    end_cap(pl, x, 106, CR - x, 30, "gold")
    # lower panel: the seven modes are its opening bar, with a pointer under them
    elbow_tl(pl, 142, 170, 20, 56, "african-violet", fr=8)
    mode_row(pl, 60, 142, 20)
    for i in range(len(MODE_ORDER)):
        at = (60 + i * 60, 165, 58 if i == 6 else 56, 3)
        if pl.cell("modes", *at):                   # black at rest
            pl.block(*at, P["gold"])
    # rail: tabs with their values, resting blocks between them; the readings on the right
    for y, col, word, fld, ex in ((174, "almond-creme", "QTH", "t31", dict(tails=True)),
                                  (226, "gold", "IP", "t3", {})):
        tab(pl, y, 22, col, word, cap=(12, 13, 14)[tier], right=7, off=5)
        box = (VX, y - 4, 180, 32) if SMALLER else (VX, y - 1, 180, 26)
        comps[fld] = C(*box, JOST[24], "orange", txt_maxl=35, grp="left", **ex)
    rail(pl, 200, 222, "bluey")
    rail(pl, 252, 278, "almond-creme")
    for i, (word, fld, ex) in enumerate((
            ("TEMP", "t20", {}),
            ("CPU", "t21", dict(new=True, note="CPU clock (NextionDriver); NOT in src35")),
            ("LOAD", "t22", dict(new=True, note="load average (NextionDriver); NOT in src35")),
            ("DISK", "t23", dict(new=True, note="disk free (NextionDriver); NOT in src35")))):
        y = 173 + 26 * i
        pl.caps(340, y + 19, word, (11, 12, 13)[tier], P["african-violet"], ax="r", max_w=44)
        comps[fld] = C(346, y, W - 346, 26, JOST[20], "orange", txt_maxl=20, grp="right", **ex)
    # bottom row: a short elbow, then the buttons.  SIZE is beside INFO because POWER
    # acts as soon as it is touched
    elbow_bl(pl, 282, 288, 318, 60, "african-violet", fr=6)
    btns = [("b0", "red", "POWER", "picture-0002", "on b0: poweroff frame"),
            ("b1", "butterscotch", "COMMS", "picture-0003", "on b1.up: page Comms"),
            ("b2", "gold", "INFO", "picture-0004", "on b2: page Info"),
            ("b3", "bluey", "SIZE", None, "on b3.up: next text size; NOT in src35 - add")]
    rp = {"picture-0000": plates("MMDVM")[0]}
    for i, (b, col, word, pid, note) in enumerate(btns):
        x = 66 + i * 104
        rect = (x, 288, 98 if i < 3 else CR - x, 30)
        pill(pl, rect, col, word, PILL_CAP[tier])
        comps[b] = BTN("MMDVM", b, rect, note, **(dict(replaces=pid) if pid else dict(new=True)))
        if pid:
            rp[pid] = comps[b]["faces"][0][0]
    # t200-t202: captions, now art; t203-t205: superseded by the labelled buttons
    park(comps, ("t200", "t201", "t202", "t203", "t204", "t205"), 8, 80, "almond-creme", txt="")
    comps["p0"] = PIC(0, 0, W, H, pic_png=f"{OUT_REL}/plate-MMDVM.png", replaces="picture-0000",
                      note="p0 IS the full-page plate")
    fit_tiers(comps, MMDVM_SAMPLE, MMDVM_WORST)
    # Bolder condensed readouts in Antonio ExtraBold, one font for all three tiers (no growth):
    # the clock (centred in the top bar), the readings and the RX / TX frequencies
    for fld, fid in (("t2", XB26), ("t20", XB24), ("t21", XB24), ("t22", XB24), ("t23", XB24),
                     ("t30", XB28), ("t32", XB28)):
        comps[fld]["fonts"] = [fid] * len(TIERS)
    extra = {"bg": False, "plates": plates("MMDVM"), "replace_pictures": rp}
    return pl, comps, extra, dict(MMDVM_SAMPLE), dict(MMDVM_WORST)


# ---- single-caller voice pages ----------------------------------------------
VOICE = {
    # route rows (rail label, field), RSSI field, BER field, caption components of src35.  The
    # host's own text says "via ..." and "DG-ID ...", so the labels must not.
    "DStar": ((("UR", "t1"), ("LINK", "t2")), "t3", "t4", ("t300", "t301", "t302", "t303")),
    "YSF": ((("GROUP", "t1"), ("ORIGIN", "t2")), "t3", "t4", ("t201", "t202", "t203")),
    "P25": ((("DEST", "t1"),), "t2", "t3", ("t201", "t202", "t203")),
    "NXDN": ((("DEST", "t1"),), "t2", "t3", ("t201", "t202", "t203")),
    "M17": ((("DEST", "t1"),), "t2", "t3", ("t201", "t202", "t203")),
}
VOICE_SAMPLE = {
    "DStar": {"t0": "N N0CALL  /ID51", "t1": "CQCQCQ", "t2": "via REF030 C", "t3": "-78dBm",
              "t4": "0.4%", "t200": "USA"},
    "YSF": {"t0": "N N0CALL", "t1": "DG-ID 0", "t2": "at AMERICALINK", "t3": "-78dBm",
            "t4": "0.4%", "t200": "UNITED STATES"},
    "P25": {"t0": "R N0CALL", "t1": "TG 10200", "t2": "-78dBm", "t3": "0.4%",
            "t200": "UNITED STATES"},
    "NXDN": {"t0": "N N0CALL", "t1": "TG 65000", "t2": "-78dBm", "t3": "0.4%",
             "t200": "UNITED STATES"},
    "M17": {"t0": "R N0CALL", "t1": "M17-USA A", "t2": "-78dBm", "t3": "0.4%",
            "t200": "UNITED STATES"},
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


def signal_bar(pl, comps, arm_top, y, h, lead, col, cols, rssi, ber, rw=(48, 110), bw=(40, 78),
               foot=5, up=3):
    """The bar that closes a caller panel, one shape with its elbow: RSSI and BER in windows,
    a block and a round end.  cols: colours of RSSI, of BER and of the end."""
    elbow_bl(pl, arm_top, y, y + h, lead, col)
    box, x = window(pl, lead + GAP, y, h, *rw, cols[0], "RSSI", foot=foot)
    comps[rssi] = C(*lift(box, up), RM[24], "orange", txt_maxl=10, ycen=2, grp="sig")
    box, x = window(pl, x, y, h, *bw, cols[1], "BER", foot=foot)
    comps[ber] = C(*lift(box, up), RM[24], "orange", txt_maxl=10, ycen=2, grp="sig")
    if x < 440:
        pl.block(x, y, 438 - x, h, P[col])
        x = 442
    end_cap(pl, x, y, CR - x, h, cols[2])


def page_voice(key):
    rows, rssi, ber, captions = VOICE[key]
    main, alt = MODE_COL[key], MODE_ALT[key]
    pl, comps = Plate(key), {}
    two = len(rows) == 2
    third, fourth = (c for c in FRAME if c not in (main, alt))
    cap = header(pl, key, 62)
    pl.label((RAIL_X, TOP_END, RW, 62 - TOP_END), "SOURCE", off=4)
    # caller.  The panel closes with a bar that has the signal readings cut into it
    comps["p1"] = FLAGPIC(CX, 38, flag="t200",
                          note="flag (FLAGCODE timer); blank = picture-0019 (black)")
    y = 72
    comps["t0"] = C(142, 31, CR - 142, y - 31, RM[40], "gold", txt_maxl=35,
                    tails=True)                 # the host writes "Listening" here
    comps["t200"] = C(142, y, CR - 142, 93 - y if SMALLER else 21, JOST[20], "almond-creme", txt_maxl=30, tails=True)
    signal_bar(pl, comps, 66, 96, 30, 122, main, (fourth, third, third), rssi, ber)
    # route: the tabs of the rail are the captions of the values beside them
    elbow_tl(pl, 130, 150, STRIP, 170, alt)
    strip(pl, 130, third, main, alt, fourth, opens=True)
    h, size = (34, 36) if two else (56, 48)
    for i, (word, fld) in enumerate(rows):
        y = 154 + 38 * i
        tab(pl, y, h, (main, third)[i], word, cap=13, right=7, off=6)
        comps[fld] = C(VX, y - 2, CR - VX, h + 4, RM[size], "orange", txt_maxl=20, grp="route")
    y = 154 + (76 if two else 60)
    rail(pl, y, 248, fourth)
    cascade(pl, VX, y + (4 if two else 6), 360, 2 if two else 4, seed=key)
    # bottom: the transmission panel
    panel_idle(pl)
    tx = panel_side(pl, comps, key, [("t0", 0, TITLE[key])])
    park(comps, captions, 8, 70, main, txt="")
    park(comps, ("tolets0",), 21, 83, main, note="FLAGCODE substr scratch")
    park(comps, ("txkey",), 34, 83, main, new=True, txt="", txt_maxl=10,
         note="txtimer substr scratch")
    lc = LOGO_COMP[key]
    comps[lc] = PIC(*cap, pic_png=pic_name(key, lc), replaces=ORIG_LOGO[key],
                    note="mode logo -> round end of the top bar (crop of plate)")
    fit_tiers(comps, VOICE_SAMPLE[key], VOICE_WORST[key])
    extra = {"bg": True, "plates": plates(key), "keep": {"FLAGCODE": "t0"}, "tx": tx,
             "replace_pictures": {ORIG_LOGO[key]: pic_name(key, lc),
                                  "picture-0019": f"{OUT_REL}/lcarspic-flag-blank.png"}}
    return pl, comps, extra, dict(VOICE_SAMPLE[key]), dict(VOICE_WORST[key])


# ---- DMR: TS1 is the upper panel, TS2 the lower one ---------------------------
# Rows of the two slots, in design units: tops of both, height of the call row, top of the TG row
# in its slot, how far the RSSI and BER windows reach above their bar.  The rows are packed so
# that each gets the device pixels its fonts need.
DMR_ROWS = {240: (30, 145, 30, 51, 3), 272: (30, 146, 32, 53, 2)}.get(DH, (31, 146, 31, 51, 3))


def dmr_slot(pl, comps, y, bar, flag, call, alias, country, tg, name):
    """One time slot, 76 px from `y`: flag, and beside it call | alias | TG, TG name.  The
    country stands in the lead of the closing bar at y + 76."""
    _, _, a, b, up = DMR_ROWS
    tg_h = bar - up - y - b
    comps[flag] = FLAGPIC(CX, y + 4, flag=country, note="flag (FLAGCODE timer of the slot)")
    comps[call] = C(142, y, CR - 142, a, RM[32], "gold", txt_maxl=35, grp="call",
                    tails=True)
    comps[alias] = C(142, y + a, CR - 142, b - a, RM[20], "almond-creme", txt_maxl=40, new=True,
                     grp="alias", tails=True,
                     note="type + talker alias (layout>2); NOT in src35 - add")
    comps[tg] = C(142, y + b, 134, tg_h, RM[24], "orange", txt_maxl=16, grp="tg")
    comps[name] = C(280, y + b, CR - 280, tg_h, JOST[20], "african-violet", txt_maxl=30, new=True,
                    grp="name", tails=True,
                    note="talkgroup name (NextionDriver); NOT in src35 - add")


def page_dmr():
    pl, comps = Plate("DMR"), {}
    main, alt = MODE_COL["DMR"], MODE_ALT["DMR"]
    cap = header(pl, "DMR", 60)
    top1, top2, _, _, up = DMR_ROWS
    # RSSI in 20 px needs 77 px on the narrow screens
    signal = ((38, 120), (32, 72)) if NARROW else ((42, 104), (36, 72))
    # talker alias: the host writes slot 1 to t8, slot 2 to t9 (Nextion.cpp, writeDMRTAInt)
    dmr_slot(pl, comps, top1, 107, "p1", "t0", "t8", "t200", "t1", "t10")
    signal_bar(pl, comps, 64, 107, 26, 186, main, ("almond-creme", "gold", main), "t4", "t6",
               *signal, foot=4, up=up)
    pl.label((RAIL_X, 64, RW, 28), "TS1", cap=14, at="top")
    elbow_tl(pl, 137, 158, STRIP, 170, alt)
    strip(pl, 137, "gold", main, alt, "almond-creme", opens=True)
    dmr_slot(pl, comps, top2, 222, "p2", "t2", "t9", "t202", "t3", "t11")
    signal_bar(pl, comps, 162, 222, 26, 186, "gold", (main, "gold", "almond-creme"), "t5", "t7",
               *signal, foot=4, up=up)
    pl.label((RAIL_X, 162, RW, 28), "TS2", cap=14, at="top")
    for fld, y, col in (("t200", 107, main), ("t202", 222, "gold")):
        comps[fld] = C(50, y + 1, 132, 24, JOST[16], "black", col, xcen=2, txt_maxl=30,
                       grp="country", tails=True)
    panel_idle(pl)
    tx = panel_side(pl, comps, "DMR", [("t0", 2, "DMR TS1"), ("t2", 2, "DMR TS2")])
    park(comps, [f"t{i}" for i in range(300, 306)], 8, 87, main, txt="")
    park(comps, ("t306", "t307", "tolets0", "tolets2"), 8, 190, "gold", note="caption / FLAGCODE scratch")
    park(comps, ("txkey",), 34, 203, "gold", new=True, txt="", txt_maxl=10, note="txtimer substr scratch")
    comps["p0"] = PIC(*cap, pic_png=pic_name("DMR", "p0"), replaces="picture-0007",
                      note="mode logo -> round end of the top bar (crop of plate)")
    sample = {"t0": "1 N N0CALL", "t8": "N Alex Phoenix", "t200": "USA", "t1": "TG 3100",
              "t10": "USA Nationwide", "t4": "-78dBm", "t6": "0.4%",
              "t2": "2 R N0CALL", "t9": "R Marie Toronto", "t202": "CANADA", "t3": "TG 302",
              "t11": "Canada Wide", "t5": "-101dBm", "t7": "1.2%"}
    # MMDVMHost sends the talkgroup as "TG<id>", without a space
    worst = {"t0": "1 N VA3ABCDEFGHJ", "t2": "2 N VA3ABCDEFGHJ", "t1": "TG3112345",
             "t3": "TG3112345", "t9": "N VA3ABCD Jonathan Smithson",
             "t8": "N VA3ABCD Jonathan Smithson",
             "t10": "North America Regional", "t11": "North America Regional",
             "t200": "Unknown-Fusion Gateway", "t202": "Unknown-Fusion Gateway",
             "t4": "-101dBm", "t5": "-101dBm", "t6": "12.5%", "t7": "12.5%"}
    fit_tiers(comps, sample, worst)
    extra = {"bg": True, "plates": plates("DMR"), "tx": tx,
             "keep": {"TS1_FLAGCODE": "t0", "TS2_FLAGCODE": "t2"},
             "replace_pictures": {"picture-0007": pic_name("DMR", "p0"),
                                  "picture-0019": f"{OUT_REL}/lcarspic-flag-blank.png"}}
    return pl, comps, extra, sample, worst


# ---- POCSAG (pages carry no caller and no R / N: no transmission panel) ------
def page_pocsag():
    pl, comps = Plate("POCSAG"), {}
    main, alt = MODE_COL["POCSAG"], MODE_ALT["POCSAG"]
    cap = header(pl, "POCSAG", 84)
    # host sends "RIC: <n>" in t0, so the label must not say RIC
    box, x = window(pl, VX, 34, 30, 76, 236, "gold", "ADDRESS", cap=12, opens="bottom")
    comps["t0"] = C(*box, RM[24], "gold", txt_maxl=24)
    end_cap(pl, x, 34, CR - x, 30, "bluey")
    tab(pl, 88, 36, "gold", "MESSAGE", cap=13, right=7, off=6)
    comps["t1"] = C(VX, 72, CR - VX, 208, JOST[24], "orange", txt_maxl=200, isbr=1, ycen=0,
                    note="message up to 200 chars; the panel wraps it per character")
    cascade(pl, VX, 285, 360, 3, seed="POCSAG")
    rail(pl, 128, 206, "bluey")
    rail(pl, 210, 250, main)
    elbow_bl(pl, 254, 310, 318, 170, alt)
    strip(pl, 310, "gold", "bluey", main, "bluey")
    park(comps, ("t200", "t201"), 8, 134, "bluey", txt="")
    comps["p0"] = PIC(*cap, pic_png=pic_name("POCSAG", "p0"), replaces="picture-0011",
                      note="mode logo -> round end of the top bar (crop of plate)")
    sample = {"t0": "RIC: 0224",
              "t1": "DAPNET: Net tonight 19:00 local on TG 3100, all welcome. "
                    "Check in via RF or hotspot."}
    worst = {"t0": "RIC: 2504009",
             "t1": ("DAPNET: Severe weather watch for the county until 21:00 local. "
                    "Repeater net moved to TG 3100. Check in via RF or hotspot. "
                    "Emergency traffic has priority on all linked systems tonight. 73")[:200]}
    fit_tiers(comps, sample, worst)
    extra = {"bg": True, "plates": plates("POCSAG"),
             "replace_pictures": {"picture-0011": pic_name("POCSAG", "p0")}}
    return pl, comps, extra, sample, worst


# ---- Info (static view) ----------------------------------------------------
def page_info():
    pl, comps, tier = Plate("Info"), {}, Plate.TIER
    top_bar(pl, "INFO", 72, "african-violet", "almond-creme", "ABOUT THIS HOTSPOT")
    text, body = (8.4, 9, 9.4)[tier], P["almond-creme"]
    pl.caps(CX, 54, "LCARS ULTRA", 18, P["gold"], within=(CX, 32, 200, 26))
    cascade(pl, 240, 37, 238, 3, seed="Info")
    for i, line in enumerate(("MMDVM multi-mode digital voice modem, WPSD dashboard.",
                              "Web dashboard: browse to the IP shown on the Home page.",
                              "Mode pages open automatically when a call is received",
                              "and return to Home when the modem goes idle.")):
        pl.prose(CX, 71 + i * 15, line, text, body, within=(CX, 58, CR - CX, 64))
    elbow_bl(pl, 76, 126, 146, 56, "almond-creme", fr=8)
    pl.label((RAIL_X, 76, RW, 40), "ABOUT", at="top")
    mode_row(pl, 60, 126, 20)
    # the tabs show the buttons of the Home page in their colours
    elbow_tl(pl, 152, 182, STRIP, 170, "african-violet")
    strip(pl, 152, "gold", "bluey", "almond-creme", "bluey", opens=True)
    pl.label((RAIL_X, 160, RW, 22), "KEYS")
    for i, (col, word, what) in enumerate((("red", "POWER", "shuts down, at once"),
                                           ("butterscotch", "COMMS", "recent callers list"),
                                           ("bluey", "SIZE", "text size: 3 steps"))):
        y = 186 + i * 30
        tab(pl, y, 26, col, word, cap=12, right=7, off=7)
        pl.prose(VX + 2, y + 17, what, text, body, within=(VX, y, 142, 26))
    pl.caps(268, 183, "CREDITS", 12, P["african-violet"], within=(266, 166, CR - 266, 22))
    for i, line in enumerate((CREDIT, "MMDVMHost  ·  G4KLX", "WPSD  ·  W0CHP",
                              "Flags  ·  PD0DIB FLAG_CODE", "Fonts  ·  Jost, Roboto Mono")):
        pl.prose(268, 201 + i * 18, line, text, body if i else P["gold"],
                 within=(266, 187, CR - 266, 92))
    elbow_bl(pl, 276, 288, 318, 170, "gold", fr=8)
    pl.block(174, 288, 176, 30, P["african-violet"])
    rect = (358, 288, CR - 358, 30)
    pill(pl, rect, "bluey", "HOME", PILL_CAP[tier])
    comps["b0"] = BTN("Info", "b0", rect, "on b0.up: page MMDVM", replaces="picture-0005")
    park(comps, ("t200",), 24, 292, "gold", txt="", note="'Home' caption, now on the button")
    extra = {"bg": True, "plates": plates("Info"),
             "replace_pictures": {"picture-0005": comps["b0"]["faces"][0][0]}}
    return pl, comps, extra, {}, {}


# ---- Comms (recent callers; a host-side feeder writes all fields) -------------
COMMS_ROWS, COMMS_TOP, COMMS_PITCH = 4, 32, 60
# field letter -> x, y in the row, w, h, font, colour, txt_maxl, HOST_DATA name
COMMS_FIELDS = {"c": (84, 0, 230, 22, XB24, "gold", 14, "call"),
                "a": (330, 0, 140, 22, JOST[20], "orange", 12, "age"),
                "m": (84, 22, 386, 17, JOST[16], "orange", 44, "mode"),
                "k": (84, 40, 110, 17, JOST[16], "almond-creme", 16, "country"),
                "s": (198, 40, 270, 17, JOST[16], "almond-creme", 26, "state")}
if NARROW:      # 320 px wide: "UNITED STATES" needs more than 110; the state has room to give
    COMMS_FIELDS["k"] = (84, 40, 134, 17, JOST[16], "almond-creme", 16, "country")
    COMMS_FIELDS["s"] = (222, 40, 246, 18, JOST[16], "almond-creme", 26, "state")
# made-up calls, see REAL_CALLS
COMMS_SAMPLE = [{"c": "K0DEMO", "a": "3m ago", "m": "M17 M17-C", "k": "USA", "s": "NEBRASKA"},
                {"c": "SP0DEMO", "a": "5m ago", "m": "D-STAR REF030C", "k": "POLAND",
                 "s": "ZACHODNIOPOMORSKIE"},
                {"c": "9V0DEMO", "a": "12m ago", "m": "DMR TG 505 SINGAPORE", "k": "SINGAPORE",
                 "s": ""},
                {"c": "VA0DEMO", "a": "47m ago", "m": "YSF US-KANSAS", "k": "CANADA",
                 "s": "ONTARIO"}]
# longest expected strings, the same in every row
COMMS_WORST = {"c": "VA3ABCDEFG", "a": "23h 59m ago", "m": "DMR TG 3100 USA NATIONWIDE",
               "k": "UNITED STATES", "s": "NORTHWEST TERRITORIES"}


def page_comms():
    pl, comps, tier = Plate("Comms"), {}, Plate.TIER
    sample, worst = {}, {}
    # no rail arm on the top bar: the flags of the rows stand in its place
    top_bar(pl, "COMMS", None, "african-violet", "almond-creme", "RECENT CALLERS")
    for i in range(1, COMMS_ROWS + 1):
        y0 = COMMS_TOP + (i - 1) * COMMS_PITCH
        comps[f"f{i}"] = FLAGPIC(6, y0 + 2, flag=f"k{i}", pic="picture-0019", new=True,
                                 note="country flag (host feeder); blank = picture-0019")
        for key, (x, dy, w, h, fnt, col, maxl, _) in COMMS_FIELDS.items():
            name = f"{key}{i}"
            comps[name] = C(x, y0 + dy, w, h, fnt, col, xcen=2 if key == "a" else 0,
                            txt_maxl=maxl, new=True)
            sample[name], worst[name] = COMMS_SAMPLE[i - 1][key], COMMS_WORST[key]
        pl.block(84, y0 + 58, CR - 84, 2, P["galaxy-gray"])
    elbow_bl(pl, 276, 288, 318, 170, "gold", fr=8)
    pl.block(174, 288, 176, 30, P["african-violet"])
    rect = (358, 288, CR - 358, 30)
    pill(pl, rect, "bluey", "HOME", PILL_CAP[tier])
    comps["b0"] = BTN("Comms", "b0", rect, "on b0.up: page MMDVM", new=True)
    extra = {"bg": True, "plates": plates("Comms"), "replace_pictures": {}}
    return pl, comps, extra, sample, worst


# ---- WPSD boot splash --------------------------------------------------------
def page_wpsd():
    pl = Plate("WPSD")
    top_bar(pl, "WPSD", 72, "african-violet", "almond-creme", "DIGITAL VOICE DASHBOARD")
    pl.caps(CX, 97, "WPSD", 54, P["gold"], within=(CX, 36, 260, 66))
    pl.caps(CX, 119, "MMDVM MULTI-MODE DIGITAL VOICE", 13, P["african-violet"], max_w=290,
            within=(CX, 102, 300, 24))
    with Image.open(GIF) as gif:                    # the emblem at its own size
        emblem = gif.convert("RGB").crop(GIF_EMBLEM)
        emblem = emblem.resize((round(emblem.width * K), round(emblem.height * K)), Image.LANCZOS)
        pl.stamp(emblem.point(lambda v: 0 if v < 32 else v), 376, 42)
    elbow_bl(pl, 76, 130, 150, LEAD, "almond-creme")
    segs(pl, LEAD + GAP, 438, 130, 20, [(110, "gold"), (None, "african-violet")])
    end_cap(pl, 442, 130, 36, 20, "bluey")
    elbow_tl(pl, 156, 190, STRIP, 170, "african-violet")
    strip(pl, 156, "gold", "bluey", "almond-creme", "gold", opens=True)
    pl.caps(CX, 236, "STARTING", 30, P["almond-creme"], within=(CX, 200, 300, 42))
    rail(pl, 194, 246, "bluey")
    # the closing bar is the seven modes; they light up one after the other
    elbow_bl(pl, 250, 292, 318, 56, "gold", fr=8)
    mode_row(pl, 60, 292, 26, track="boot")
    comps = {"p0": PIC(0, 0, W, H, pic_png=f"{OUT_REL}/plate-WPSD.png", replaces="picture-0001",
                       note="full-page splash; WPSD.nx dim ramp untouched")}
    extra = {"bg": False, "plates": plates("WPSD"),
             "replace_pictures": {"picture-0001": f"{OUT_REL}/plate-WPSD.png"}}
    return pl, comps, extra, {}, {}


BUILDERS = {"MMDVM": page_mmdvm, "DMR": page_dmr, "POCSAG": page_pocsag,
            "Info": page_info, "WPSD": page_wpsd,
            "Comms": page_comms}
for _k in VOICE:
    BUILDERS[_k] = (lambda k=_k: page_voice(k))


# =============================================================== previews ==
FLAG_SIZE = FLAG                                # the patcher scales the base flags to this
SAMPLE_FLAGS = {"USA": "picture-0246", "UNITED STATES": "picture-0246", "CANADA": "picture-0059",
                "POLAND": "picture-0187", "SINGAPORE": "picture-0208"}
PRESSED_DEMO = {"MMDVM": "b3", "Info": "b0"}    # button held in preview-<Page>-pressed.png
CALLER_PAGES = ("DMR", *VOICE)
FULL_PAGE = ("MMDVM", "WPSD")                   # pages whose p0 is the plate itself


def picture(png):
    return Image.open(os.path.join(HERE, png)).convert("RGB")


def area(c):
    """Left, top, right, bottom of a component or of an animation cell (x, y, w, h)."""
    x, y, w, h = (c[k] for k in "xywh") if isinstance(c, dict) else c
    return x, y, x + w, y + h


def overlap(a, b):
    (al, at, ar, ab), (bl, bt, br, bb) = area(a), area(b)
    return al < br and bl < ar and at < bb and bt < ab


def preview(plate, comps, sample, tier=0, pressed=None, pics=None, flags=True):
    """The page as the panel draws it: every component paints its own box over the plate."""
    im = plate.copy()
    for name, c in comps.items():
        at = c["x"], c["y"]
        if c["type"] == "text":
            panel_font.draw(im, pfont(c["font"]), c, sample.get(name, c.get("txt", "")))
        elif c["type"] == "button":
            im.paste(picture(c["faces"][tier][name == pressed]), at)
        elif c.get("flag") and flags:
            flag = SAMPLE_FLAGS[sample[c["flag"]]]
            art = picture(os.path.join(SRC, "pictures", flag + ".png"))
            im.paste(art.resize(FLAG_SIZE, Image.LANCZOS), at)
        elif pics and name in pics:
            im.paste(picture(pics[name]), at)
    return im


def idle_text(tx):
    """What the host leaves in the caller fields when nobody transmits."""
    return {fld: f"{i} Listening" if len(tx["calls"]) > 1 else "Listening"
            for i, (fld, _, _) in enumerate(tx["calls"], 1)}


def sheet(images, path):
    """Contact sheet of (name, picture) pairs."""
    cols, gap = 2, 6
    rows = (len(images) + 1) // 2
    sh = Image.new("RGB", (cols * DW + (cols + 1) * gap, rows * (DH + 18) + gap), (40, 40, 40))
    d = ImageDraw.Draw(sh)
    for i, (name, im) in enumerate(images):
        x = gap + (i % cols) * (DW + gap)
        y = gap + (i // cols) * (DH + 18)
        d.text((x, y), name, fill=(255, 255, 255))
        sh.paste(im, (x, y + 14))
    sh.save(path)


# ============================================================== animation ==
class Atlas:
    """The lit looks of all animation cells in one picture, equal ones only once."""

    def __init__(self):
        self.place, self.parts = {}, []
        self.x = self.y = self.row = 0

    def add(self, im):
        key = im.size, im.tobytes()
        if key not in self.place:
            if self.x + im.width > DW:
                self.x, self.y, self.row = 0, self.y + self.row, 0
            self.place[key] = self.x, self.y
            self.parts.append((im, (self.x, self.y)))
            self.x += im.width
            self.row = max(self.row, im.height)
        return self.place[key]

    def save(self, path):
        out = Image.new("RGB", (DW, self.y + self.row), rgb(BLACK))
        for im, at in self.parts:
            out.paste(im, at)
        out.save(path)


def track_list(tracks, lit, atlas):
    """The tracks as the patcher wants them.  A step is [x, y, w, h, x and y of its lit look in
    the atlas]; the empty step (None) after a single cell makes it blink."""
    out = []
    for name, cells in tracks.items():
        steps = [[*cell, *atlas.add(lit.crop(area(cell)))] for cell in cells]
        out.append({"name": name, "every": EVERY[name], "idle": name in IDLE_ONLY,
                    "steps": steps + [None] * (len(steps) == 1)})
    return out


def motion(page, still, on_air, tracks, lit):
    """anim-<Page>.gif: the page tick by tick, as fxtimer and txtimer paint it.  Caller pages
    (on_air: the page while a station transmits) show 4 s of idle, then two loops on air; the
    others run until all their tracks are back at the start."""
    ticks = 16 if on_air is not None else math.lcm(*(t["every"] * len(t["steps"]) for t in tracks))
    frames, now = [], {}
    for tick in range(ticks + (2 * TX_FRAMES if on_air is not None else 0)):
        airing = tick >= ticks
        im = (on_air if airing else still).copy()
        if airing:
            im.paste(picture(TX_PNGS[(tick - ticks) % TX_FRAMES]), rect(*TX_BOX)[:2])
        for t in tracks:
            if airing and t["idle"]:
                now[t["name"]] = None
            elif (tick + 1) % t["every"] == 0:
                now[t["name"]] = t["steps"][((tick + 1) // t["every"] - 1) % len(t["steps"])]
            cell = now.get(t["name"])
            if cell:
                im.paste(lit.crop(area(cell[:4])), tuple(cell[:2]))
        frames.append(im)
    # one palette for all frames: with one each, the parts at rest would flicker
    colours = Image.new("RGB", (DW, 3 * DH))
    for i, im in enumerate((frames[0], frames[-1], lit)):
        colours.paste(im, (0, i * DH))
    colours = colours.quantize(255)
    frames = [im.quantize(palette=colours, dither=0) for im in frames]
    frames[0].save(os.path.join(OUT, f"anim-{page}.gif"), save_all=True, append_images=frames[1:],
                   duration=FX_PERIOD, loop=0)


# ================================================================= checks ==
TX_COMPS = {"txpic", "txmode", "txsrc", "txkey"}
REQUIRED_NEW = {"MMDVM": {"t21", "t22", "t23", "b3"},
                "DMR": {"t8", "t9", "t10", "t11"} | TX_COMPS, **{k: TX_COMPS for k in VOICE}}
REQUIRED_PICS = {"MMDVM": {"picture-0000", "picture-0002", "picture-0003", "picture-0004"},
                 "Info": {"picture-0005"}, "WPSD": {"picture-0001"}}
for _k, _p in ORIG_LOGO.items():
    REQUIRED_PICS[_k] = {_p} | ({"picture-0019"} if _k != "POCSAG" else set())


def base_components(page):
    """Names of the visible components the base project has on a page; none on a new page."""
    path = os.path.join(SRC, "pages", page + ".page.toml")
    if not os.path.exists(path):
        return set()
    with open(path, "rb") as fh:
        comps = tomllib.load(fh)["component"]
    return {c["name"] for c in comps if c["type"] in ("text", "picture", "button")}


def check_component(page, name, c, plate, tier):
    """One component against the plate under it."""
    probs, want, px = [], None, plate.load()
    w, h = c["w"], c["h"]
    left, top, right, bottom = area(c)
    if left < 0 or top < 0 or right > DW or bottom > DH:
        return [f"{page}.{name}: off-canvas"]
    if c["type"] == "text":
        want = rgb(c["bco"])
        probs += [f"{page}.{name}: {k} {c[k]} not RGB565" for k in ("pco", "bco") if not is565(c[k])]
        if not c.get("hidden") and (c["pco"] == BLACK) == (c["bco"] == BLACK):
            probs.append(f"{page}.{name}: text must be black on a colour, or a colour on black")
    elif c.get("flag"):
        want = rgb(BLACK)
        if (w, h) != FLAG_SIZE:          # a smaller box would hide overlaps from this check
            probs.append(f"{page}.{name}: flag box {w}x{h} != {FLAG_SIZE}")
    elif c["type"] == "button":
        up, down = (picture(png) for png in c["faces"][tier])
        if up.size != (w, h) or down.size != (w, h):
            probs.append(f"{page}.{name}: button png {up.size}/{down.size} != comp {w}x{h}")
        elif up.tobytes() == down.tobytes():
            probs.append(f"{page}.{name}: pressed picture equals the normal one")
    elif c.get("pic_png", "").startswith(f"{OUT_REL}/lcarspic"):
        im = picture(c["pic_png"])
        if im.size != (w, h):
            probs.append(f"{page}.{name}: png {im.size} != comp {w}x{h}")
        elif im.tobytes() != plate.crop(area(c)).tobytes():
            probs.append(f"{page}.{name}: picture differs from the plate under it")
    if want:
        bad = next(((x, y) for y in range(top, bottom) for x in range(left, right)
                    if px[x, y] != want), None)
        if bad:
            probs.append(f"{page}.{name}: plate {px[bad]} != {want} at {bad}")
    return probs


def check(page, plate, comps, sample, worst, extra, tier):
    probs = []
    for name, c in comps.items():
        probs += check_component(page, name, c, plate, tier)
    if tier:
        probs += [f"{page}.{n}: '{t}' does not fit in {TIERS[tier]}" for n, t in sample.items()
                  if not _fits(comps[n], comps[n]["font"], t)]
        return probs + [f"{page}.{n}: text stays {pfont(c['font']).height} px, no room to grow"
                        for n, c in comps.items() if "fonts" in c and c["font"] == c["fonts"][0]]
    names = [n for n in comps if not (page in FULL_PAGE and n == "p0")]
    probs += [f"{page}: overlap {a} / {b}" for i, a in enumerate(names) for b in names[i + 1:]
              if overlap(comps[a], comps[b])]
    fit = list(sample.items()) + list(worst.items())
    fit += [(n, t) for n, c in comps.items() for t in c.get("states") or [c.get("txt")] if t]
    for name, txt in fit:
        c = comps.get(name)
        if not c or c["type"] != "text":
            probs.append(f"{page}: no text component for '{name}'")
        elif len(txt) > c.get("txt_maxl", 10):
            probs.append(f"{page}.{name}: '{txt}' is longer than txt_maxl")
        elif not _fits(c, c["font"], txt):
            f = pfont(c["font"])
            probs.append(f"{page}.{name}: '{txt}' needs {f.width(txt)}x{f.height}, "
                         f"box {c['w']}x{c['h']}")
    for n in REQUIRED_NEW.get(page, ()):
        if not comps.get(n, {}).get("new"):
            probs.append(f"{page}: required new component {n} missing / not new=true")
    missing = REQUIRED_PICS.get(page, set()) - set(extra.get("replace_pictures", {}))
    if missing:
        probs.append(f"{page}: replace_pictures lacks {sorted(missing)}")
    if (page in CALLER_PAGES) != ("tx" in extra):
        probs.append(f"{page}: transmission panel missing or not expected")
    lost = sorted(base_components(page) - set(comps))
    if lost:
        probs.append(f"{page}: base components not laid out: {lost}")
    return probs


# What the host (or the flag timer) writes into each field.  Every item must be shown by
# exactly one component of the page.  MMDVM t4 / t5 are listed although they are not laid out:
# they repeat parts of t0, so adding them fails the check.
_SIGNAL = ("RSSI", "BER")
HOST_DATA = {
    "MMDVM": {"t0": ("owner call", "owner ID"), "t4": ("owner call",), "t5": ("owner ID",),
              "t1": ("status",), "t2": ("clock",), "t3": ("IP",), "t20": ("temperature",),
              "t21": ("CPU clock",), "t22": ("load",), "t23": ("disk",), "t30": ("RX",),
              "t31": ("QTH",), "t32": ("TX",)},
    "DMR": {f: (f"{slot} {what}",) for slot, fields in
            (("TS1", ("t0", "t8", "t200", "t1", "t10", "t4", "t6")),
             ("TS2", ("t2", "t9", "t202", "t3", "t11", "t5", "t7")))
            for f, what in zip(fields, ("call", "alias", "country", "TG", "TG name") + _SIGNAL)},
    "POCSAG": {"t0": ("RIC",), "t1": ("message",)},
    "Info": {}, "WPSD": {},
    "Comms": {f"{key}{i}": (f"{v[-1]} {i}",) for i in range(1, COMMS_ROWS + 1)
              for key, v in COMMS_FIELDS.items()},
}
for _k, (_rows, _rssi, _ber, _) in VOICE.items():
    HOST_DATA[_k] = {"t0": ("call",), "t200": ("country",), _rssi: ("RSSI",), _ber: ("BER",),
                     **{fld: (f"route {i}",) for i, (_, fld) in enumerate(_rows)}}


def check_content(page, pl, comps, sample, worst, extra):
    """The two rules the operator set; a violation stops the generator.
    1. Host data is shown once: one live component per item, no copy in the plate art.
    2. No call of a real person (REAL_CALLS) in samples, captions or plates; the designer's is in
       the credit line on Info and nowhere else."""
    errors, data = [], HOST_DATA[page]
    shown = {}
    for name, c in comps.items():
        if c["type"] != "text" or c.get("hidden") or c.get("txt") or c.get("states"):
            continue                       # hidden, caption, or written by the theme itself
        if name not in data:
            errors.append(f"{page}.{name}: live field not listed in HOST_DATA")
        for item in data.get(name, ()):
            shown.setdefault(item, []).append(name)
    for item in sorted({i for items in data.values() for i in items}):
        if len(shown.get(item, [])) != 1:
            errors.append(f"{page}: '{item}' must have exactly one field, has {shown.get(item, [])}")
    for name, value in sample.items():
        for t in pl.texts:
            if len(value) >= 3 and value.lower() in t.lower():
                errors.append(f"{page}: plate text '{t}' repeats the value of {name}")
    static = [*sample.values(), *worst.values()]
    for c in comps.values():
        static += [c.get("txt", "")] + list(c.get("states", ()))
    if "tx" in extra:
        static += [extra["tx"]["mode"]] + [t for t, _ in extra["tx"]["source"].values()]
        static += [name for _, _, name in extra["tx"]["calls"]]
    credit = pl.texts.count(CREDIT)
    if credit != (page == "Info"):
        errors.append(f"{page}: credit line drawn {credit} times")
    for t in static + [t for t in pl.texts if t != CREDIT]:
        errors += [f"{page}: '{t}' has the call of a real person, {call}" for call in REAL_CALLS
                   if call in "".join(t.upper().split())]
    return errors


def check_fillets(page, blank, probes):
    """Elbow construction: the pixel hugging the inner corner must carry the elbow colour and
    a pixel inside the fillet circle must be black."""
    probs = []
    px = blank.load()
    for kind, cx, cy, fr, col in probes:        # design units
        cx, cy, fr = X(cx), Y(cy), int(fr * K)
        d = min(3, fr // 2)                     # a 4 px fillet has its centre 4 px in
        if kind == "tl":
            corner, inner = (cx, cy), (cx + fr - d, cy + fr - d)
        else:
            corner, inner = (cx, cy - 1), (cx + fr - d, cy - fr + d - 1)
        if px[corner] != rgb(col):
            probs.append(f"{page}: {kind} elbow at {cx},{cy}: corner {px[corner]} != {col}")
        if px[inner] != rgb(BLACK):
            probs.append(f"{page}: {kind} elbow at {cx},{cy}: fillet interior not black")
    return probs


FX_MAX_PX = round(4000 * SX * SY)   # what one step may repaint: 4,000 px on the 3.5" build


def check_tracks(page, plates_by_tier, lit, tracks, comps):
    """The animation may change nothing but its cells, and only small ones.  No component may
    share a cell's place: each would paint over the other."""
    probs, rest = [], lit.copy()
    for name, cells in tracks.items():
        for cell in cells:
            looks = [im.crop(area(cell)).tobytes() for im in plates_by_tier]
            if lit.crop(area(cell)).tobytes() == looks[0]:
                probs.append(f"{page}: {name} cell {cell} looks the same when lit")
            if len(set(looks)) > 1:
                probs.append(f"{page}: {name} cell {cell} changes with the text size")
            if 2 * cell[2] * cell[3] > FX_MAX_PX:
                probs.append(f"{page}: {name} cell {cell} is too big for a timer")
            rest.paste(plates_by_tier[0].crop(area(cell)), cell[:2])
            for n, c in comps.items():
                below = n == "p0" and page in FULL_PAGE or n == "txpic" and name in IDLE_ONLY
                if not below and overlap(cell, c):
                    probs.append(f"{page}: {name} cell {cell} is under {n}")
    if rest.tobytes() != plates_by_tier[0].tobytes():
        probs.append(f"{page}: the lit plate differs outside the animation cells")
    return probs


# =================================================================== main ==
def cut_pictures(page, tier, plate, comps):
    """Save the pictures that are parts of a plate: button faces, name block, idle panel."""
    buttons = [c for c in comps.values() if c["type"] == "button"]
    parts = [(plate, c, c["faces"][tier][0]) for c in buttons]
    if tier == 0:                   # name blocks and the idle panel: one for all tiers
        parts += [(plate, c, c["pic_png"]) for c in comps.values()
                  if c.get("pic_png", "").startswith(f"{OUT_REL}/lcarspic")
                  and (c["pic_png"] != TX_IDLE_PNG or page == CALLER_PAGES[0])]
    if buttons:                     # pressed faces: the same page with its buttons held down
        Plate.PRESSED = True
        held = BUILDERS[page]()[0].image()
        Plate.PRESSED = False
        parts += [(held, c, c["faces"][tier][1]) for c in buttons]
    for im, c, png in parts:
        im.crop(area(c)).save(os.path.join(HERE, png))


def draw_page(page, atlas, sheets):
    """All files of one page.  Returns (layout entry, frame share, problems, errors)."""
    problems, errors, plate_ims = [], [], []
    for tier, (rel, sfx) in enumerate(zip(plates(page), SUFFIX)):
        Plate.TIER = tier
        pl, comps, extra, sample, worst = BUILDERS[page]()
        plate = pl.save(os.path.join(HERE, rel))
        plate_ims.append(plate)
        problems += pl.probs + pl.twins()
        errors += check_content(page, pl, comps, sample, worst, extra)
        cut_pictures(page, tier, plate, comps)
        now = at_tier(comps, tier)
        problems += check(page, plate, now, sample, worst, extra, tier)
        if "tx" in extra:
            view, text, _ = tx_view(now, idle_text(extra["tx"]), extra["tx"], 0)
            still = preview(plate, view, text, tier, flags=False)
            still.save(os.path.join(OUT, f"preview-{page}-idle{sfx}.png"))
            view, text, pics = tx_view(now, sample, extra["tx"], PAGES.index(page) % TX_FRAMES)
            shown = on_air = preview(plate, view, text, tier, pics=pics)
        else:
            shown = still = preview(plate, now, sample, tier)
            on_air = None
        shown.save(os.path.join(OUT, f"preview-{page}{sfx}.png"))
        sheets[tier].append((page, shown))
        if tier == 0:
            ratio, first = pl.chrome_ratio(), (still, on_air)
            if on_air is not None:
                sheets["idle"].append((page, still))
            if page in PRESSED_DEMO:
                preview(plate, now, sample, tier, PRESSED_DEMO[page]).save(
                    os.path.join(OUT, f"preview-{page}-pressed.png"))
    Plate.TIER = 0

    # the same page with every animation cell lit
    Plate.LIT = True
    pl = BUILDERS[page]()[0]
    Plate.LIT = False
    lit = pl.save(os.path.join(OUT, f"lit-{page}.png"))
    problems += check_tracks(page, plate_ims, lit, pl.tracks, comps)
    tracks = track_list(pl.tracks, lit, atlas)
    motion(page, *first, tracks, lit)

    # blank-text test: the same frame, every caption and label suppressed
    Plate.NO_TEXT = True
    pl = BUILDERS[page]()[0]
    Plate.NO_TEXT = False
    blank = pl.save(os.path.join(OUT, f"blank-{page}.png"))
    problems += check_fillets(page, blank, pl.probes)
    sheets["blank"].append((page, blank))

    comps = {n: {k: v for k, v in c.items() if k not in TIER_KEYS} for n, c in comps.items()}
    return dict(extra, anim=tracks, components=comps), ratio, problems, errors


def main():
    os.makedirs(OUT, exist_ok=True)
    check_ladder()
    if not HAVE_TITLE:
        print(f"note: {TITLE_TTF} not found, titles use squeezed Jost")
    Image.new("RGB", FLAG_SIZE, rgb(BLACK)).save(os.path.join(OUT, "lcarspic-flag-blank.png"))
    problems, errors, pages, ratios = tx_frames(), [], {}, {}
    atlas, sheets = Atlas(), {key: [] for key in (0, 1, 2, "idle", "blank")}
    for page in PAGES:
        pages[page], ratios[page], probs, errs = draw_page(page, atlas, sheets)
        problems += probs
        errors += errs
    atlas.save(os.path.join(HERE, ATLAS_PNG))

    for tier, sfx in enumerate(SUFFIX):
        sheet(sheets[tier], os.path.join(OUT, f"preview-all{sfx}.png"))
    sheet(sheets["idle"], os.path.join(OUT, "preview-all-idle.png"))
    sheet(sheets["blank"], os.path.join(OUT, "blank-all.png"))
    sheet([(os.path.basename(p), picture(p)) for p in TX_PNGS], os.path.join(OUT, "tx-frames.png"))
    if errors:                     # leave no layout behind that the patcher could build
        if os.path.exists(LAYOUT_JSON):
            os.remove(LAYOUT_JSON)
        raise SystemExit("\n".join(["ERROR " + e for e in dict.fromkeys(errors)]
                                   + ["stopped: no layout written"]))
    doc = {
        "name": "LCARS Ultra", "size": [DW, DH], "flag": list(FLAG), "palette": P,
        "notes": [
            "Generated by lcars_plate_v2_bar.py; paths relative to this folder.",
            "bg=true: insert the page plate as a full-page picture, FIRST (bottom) component.",
            "MMDVM and WPSD: bg=false - p0 already is the full page; replace picture-0000/0001.",
            "replace_pictures: overwrite in place (same index); append new ones at the end.",
            "Lists of three are per text size tier: small, medium, large.",
            "plates = page plate per tier (WPSD: one). fonts = font per tier.",
            "faces = [pic, pic2] of a button per tier; pic2 is the pressed look.",
            "new=true components do not exist in src35: add.",
            "tx = transmission panel: calls = [field, index of R/N, name], frames, source texts.",
            "anim = tracks of fxtimer: every = ticks per step, idle = only while nobody transmits,",
            "steps = [x, y, w, h, x and y of the lit look in the atlas] or null (nothing lit).",
            "keep = flag timers of the base project and the caller field each of them reads.",
            "Hidden comps (captions of src35, tolets*, txkey) have pco == bco.",
            "Timers (FLAGCODE, TS1_FLAGCODE, TS2_FLAGCODE) and tolets* must stay."],
        "anim": {"atlas": ATLAS_PNG, "period": FX_PERIOD},
        "pages": pages,
    }
    with open(LAYOUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=2, ensure_ascii=False)
    print(f"wrote {OUT_REL}/ and {os.path.basename(LAYOUT_JSON)}")
    print("frame share of the page: " + ", ".join(f"{p} {r:.0%}" for p, r in ratios.items()))
    for p in problems:
        print("WARN", p)
    print("checks:", "OK" if not problems else f"{len(problems)} warning(s)")


if __name__ == "__main__":
    main()
