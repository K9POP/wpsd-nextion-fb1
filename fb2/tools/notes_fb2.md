# fb2 — "Digital Hotspot" dashboard, page notes

fb2 follows the reference picture `ref-fb2.jpg`. It shows the same fields as fb1 and is built with
the same code. The fields of the host, the build commands, the lights of the top box and the traps
are described in `fb1/tools/fb_notes.md`; they hold for fb2 as well. This file is about what is
different.

**Tested on glass:** only the 3.5" panel (NX4832K035), and only the version before the rework of
December 2026. The rework was written without running it; see `FB-REWORK-REPORT.md`. The size folders
are drafts until somebody has built them.

## Files

| File | What it does |
|---|---|
| `fb2_plate.py` | the pages of fb2, on the kit in `fb1/tools` |
| `size_cfg.py`, `build.py` | as in fb1 |
| `apply_fb2theme.py` | only the patch step of the 3.5" build |
| `ref-fb2.jpg` | the reference picture |
| `fb2_layout.json`, `fields.md`, `out/`, `../previews/` | written by the build |

Build with `D=fb2` in the commands of `fb1/tools/fb_notes.md`. Files of earlier passes (`out-fb2/`,
`v1/`), if they are still there, are not used.

## Look

- **Mode tiles** in the colour of the mode: DMR sky blue, D-STAR violet, YSF orange, P25 red, NXDN
  teal, POCSAG yellow, M17 silver. A second line names a fact about the mode (TIER II, C4FM, …).
  The same tiles stand on MMDVM, the voice pages, Info, the boot page and in the footer.
- **MODE band** under the top box of the mode pages: name of the mode in its colour, then the
  destination.
- Callsigns are yellow, names and countries white, RSSI and BER green.

## Pages

`fields.md` has the box, the font and the room of every field.

- **MMDVM.** Top box: call `t4`, clock `t2`. RX `t30` and TX `t32` in large type. SYSTEM STATUS in five
  rows: LOCATION `t31`, IP `t3`, CPU `t20` and `t21`, LOAD AVG `t22`, DISK FREE `t23`. DIGITAL MODES:
  seven tiles and the mast. Strip below: STATUS `t1`, DMR ID `t5`. Footer: buttons, and
  "73 de" with `t0`.
- **DStar, YSF, P25, NXDN, M17.** Band: destination `t1` with its caption (UR on DStar, else DEST).
  Green frame: MY CALL or SOURCE `t0`, flag, country. Below: RSSI, BER, and VIA `t2` (DStar), ORIGIN `t2`
  (YSF) or a grey line about the mode. Strip of tiles, this mode lit.
- **DMR.** Band: destinations of both slots, `t1` and `t3`. One card per slot: talkgroup name, country,
  flag, caller with RSSI beside it, alias with BER beside it.
- **Footer of the voice pages.** The SIGNAL bar: RSSI once more, as in fb1. On DMR one bar per slot.
- **POCSAG.** Band: `t0`. Message panel: `t1`, wrapped.
- **Info, WPSD.** As in fb1, with the tiles of fb2 and the credit "fb2 design by K9POP".

`SHOW_OWNER_ID = False` in `fb1/tools/fb_plate.py` takes the DMR ID (`t0`, `t5`) off the page here too.

## Changed on purpose

- The frame of the caller said **ON AIR** all the time, also while nobody was talking. It now says
  what `t0` is: SOURCE, or MY CALL on DStar.
- The **dots under the tiles of MMDVM** were green, like a lamp for "mode enabled". The host does not
  send that, so they have the colour of the mode now. On the voice pages the green dot stays: that
  page is open because its mode is active.
- The dot beside STATUS is cyan, not green, since the status may also be MMDVM STOPPED.

## Drawn, not received

As in fb1: WiFi and WPSD marks, the small signal glyph, `MODE ACTIVE`, progress bar. Also the second
line of the tiles, the grey line on P25, NXDN and M17, and the mast. The reference picture shows more
that has no field: uptime, network state, BrandMeister, LAST HEARD and LOSS. They are left out.
