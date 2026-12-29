# fb2 for the 4.3" panel (NX4827K043, 480x272)

> **UNTESTED — this is the 4.3" build.** We only own a 3.5" panel (NX4832K035) to test with, so
> we cannot confirm what fb2 looks like on this screen size: it has never been seen on a real
> display. Only the 3.5" folder (`fb2-3.5/`) has been on real glass, and that was the version before
> the rework of December 2026.

**State, 2026-12-28:** `build.py` ends with `checks: OK`, `nxwright check` on the render folder
gives 0 errors and 0 warnings. The hmi and tft builds were not part of this pass.

The design is described in `fb2-3.5/tools/notes_fb2.md`, the host's fields and the build commands in
`fb1/tools/fb_notes.md`. The code is in those two folders: this one has only `size_cfg.py` (the
screen) and `build.py`. `fields.md` lists every live field with its box and font.

## What scales

The screen is as wide as the 3.5" one and 48 px lower.

| | 3.5" | here |
|---|---|---|
| Canvas, rotation | 480x320, 90 | 480x272, 0 |
| Positions x / y | 1 / 1 | 1 / 0.85 |
| Baked lettering, lines, icons | 1 | 0.85 |
| Live text, biggest font | design size | design size x 0.85 + 2 px |
| Panel fonts | 16 px and up | 16 px and up (from `LCARS-Ultra-4.3`) |
| Flags | 72x50 | 61x43 |
| Top box, its frame | 480x44, 2 px | 480x36, 2 px |
| Cell of the lights, along x / y | 12 / 10 px | 12 / 8 px |
| RSSI bar | 154x14 | 154x12 |
| Picture of the lights and the bar | 154x98 | 154x80 |
| Mode tiles on MMDVM | 49x36 | 49x30 |
| Footer buttons | 36x36 | 36x30 |

Baked lettering gets no capitals below 5.5 px; what would be smaller is enlarged.

## What is left out

Lettering only, no live field:

- the line `MULTI MODE DIGITAL VOICE MODEM` under the logo, on all ten pages;
- the second line of the mode tiles (`TIER II`, `C4FM`, …) on MMDVM and the voice pages; the
  name of the mode moves to the middle of the tile.

## Look at these first

- SYSTEM STATUS: rows of 17 px in the 16 px font. CPU temperature uses 20 px, because the 16 px
  font has no degree sign.
- `t0` in the footer: 15 px high, 16 px font; only the empty bottom of the font cell is cut.
- The WPSD berry in the top box of MMDVM loses about 1.5 px to the frame below it.
- Cut at the right: a long location (25 of 34 characters shown in the test).
