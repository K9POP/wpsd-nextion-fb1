# fb1 for the 2.8" panel (NX3224K028, 320x240)

> **UNTESTED — this is the 2.8" build.** We only own a 3.5" panel (NX4832K035) to test with, so
> we cannot confirm what fb1 looks like on this screen size: it has never been seen on a real
> display. Only the 3.5" folder (`fb1/`) has been on real glass, and that was the version before
> the rework of December 2026.

**State, 2026-12-28:** `build.py` ends with `checks: OK`, `nxwright check` on the render folder
gives 0 errors and 0 warnings. The hmi and tft builds were not part of this pass.

The design, the host's fields and the build commands are in `fb1/tools/fb_notes.md`. The code is
there too: this folder has only `size_cfg.py` (the screen) and `build.py`. `fields.md` lists every
live field with its box and font.

**Model.** `size_cfg.py` names NX3224K028, the model of the 2.8" panel in the README, and
`nxwright` accepts it. The 2.8" folders of LCARS Ultra and Matrix Colors were built as
NX3224K024. A panel refuses a tft made for another model: if yours refuses this one, look at
`MODEL` first.

## What scales

Pixel for pixel the same as the 2.4" build.

| | 3.5" | here |
|---|---|---|
| Canvas | 480x320 | 320x240 |
| Positions x / y | 1 / 1 | 0.667 / 0.75 |
| Baked lettering, lines, icons | 1 | 0.667 |
| Live text, biggest font | design size | design size x 0.75 + 2 px |
| Panel fonts | 16 px and up | 12 px and up (from `LCARS-Ultra-2.8`) |
| Flags | 72x50 | 48x33 |
| Top box, its frame | 480x44, 2 px | 320x32, 2 px |
| Cell of the lights, along x / y | 12 / 10 px | 8 / 7 px |
| RSSI bar | 154x14 | 88x11 |
| Picture of the lights and the bar | 154x98 | 88x72 |
| Footer buttons | 36x36 | 24x27 |

Baked lettering gets no capitals below 6 px. What would be smaller is enlarged and, if it then
is too wide, squeezed; the generator warns below 65 %.

## What is left out

The line `MULTI MODE DIGITAL VOICE MODEM` under the logo, on all ten pages. No live field and no
caption is left out.

## Look at these first

- Footer buttons of 24x27 px are small for a finger.
- No room to spare: call `t4` (`VA3ABCDEFG`, 113 of 113 px, 24 px font), DMR ID `t5` (48 of 48,
  14 px), CPU clock `t21` (58 of 58, 16 px), `t0` in the TX panel (123 of 124, 16 px).
- Clock `t2`: 99x15 px, `12/17/2026 01:45:22 PM` in the 12 px font.
- RX and TX frequency use the 16 px font.
- Cut at the right: a long location (24 of 34 characters shown in the test) and a long talkgroup
  name on DMR (26 of 29).
