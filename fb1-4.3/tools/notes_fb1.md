# fb1 for the 4.3" panel (NX4827K043, 480x272)

> **UNTESTED — this is the 4.3" build.** We only own a 3.5" panel (NX4832K035) to test with, so
> we cannot confirm what fb1 looks like on this screen size: it has never been seen on a real
> display. Only the 3.5" folder (`fb1/`) has been on real glass, and that was the version before
> the rework of December 2026.

**State, 2026-12-28:** `build.py` ends with `checks: OK`, `nxwright check` on the render folder
gives 0 errors and 0 warnings. The hmi and tft builds were not part of this pass.

The design, the host's fields and the build commands are in `fb1/tools/fb_notes.md`. The code is
there too: this folder has only `size_cfg.py` (the screen) and `build.py`. `fields.md` lists every
live field with its box and font.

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
| Footer buttons | 36x36 | 36x30 |

Baked lettering gets no capitals below 5.5 px; what would be smaller is enlarged.

## What is left out

The line `MULTI MODE DIGITAL VOICE MODEM` under the logo, on all ten pages. No live field and no
caption is left out.

## Look at these first

- Everything is lower but not narrower: rows of 15 to 21 px hold 16 and 20 px fonts. The letters
  fit, because a font leaves the bottom of its cell empty, but they may sit low in the box.
- CPU temperature uses the 20 px font: the 16 px font has no degree sign.
- Little room to spare: `t0` in the TX panel (182 of 185 px), clock `t2` (143 of 148).
- The WPSD berry in the top box of MMDVM loses about 1.5 px to the frame below it.
