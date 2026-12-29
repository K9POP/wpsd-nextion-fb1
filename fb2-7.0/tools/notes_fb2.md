# fb2 for the 7.0" panel (NX8048K070, 800x480)

> **UNTESTED — this is the 7.0" build.** We only own a 3.5" panel (NX4832K035) to test with, so
> we cannot confirm what fb2 looks like on this screen size: it has never been seen on a real
> display. Only the 3.5" folder (`fb2-3.5/`) has been on real glass, and that was the version before
> the rework of December 2026.

**State, 2026-12-28:** `build.py` ends with `checks: OK`, `nxwright check` on the render folder
gives 0 errors and 0 warnings. The hmi and tft builds were not part of this pass.

The design is described in `fb2-3.5/tools/notes_fb2.md`, the host's fields and the build commands in
`fb1/tools/fb_notes.md`. The code is in those two folders: this one has only `size_cfg.py` (the
screen) and `build.py`. `fields.md` lists every live field with its box and font.

**Model.** `size_cfg.py` names NX8048K070, the model of the 7.0" panel in the README, and
`nxwright` accepts it. The 7.0" folders of LCARS Ultra and Matrix Colors were built as
NX8048K050. A panel refuses a tft made for another model: if yours refuses this one, look at
`MODEL` first.

## What scales

Pixel for pixel the same as the 5.0" build.

| | 3.5" | here |
|---|---|---|
| Canvas, rotation | 480x320, 90 | 800x480, 0 |
| Positions x / y | 1 / 1 | 1.667 / 1.5 |
| Baked lettering, lines, icons | 1 | 1.5 |
| Live text, biggest font | design size | design size x 1.5 |
| Panel fonts | 16 px and up | 16 px and up (from `LCARS-Ultra-7.0`); the largest used is 64 px |
| Flags | 72x50 | 108x75 |
| Top box, its frame | 480x44, 2 px | 800x66, 3 px |
| Cell of the lights, along x / y | 12 / 10 px | 20 / 15 px |
| RSSI bar | 154x14 | 242x21 |
| Picture of the lights and the bar | 154x98 | 242x146 |
| Mode tiles on MMDVM | 49x36 | 81x54 |
| Footer buttons | 36x36 | 60x54 |

## What is left out

Nothing.

## Look at these first

- Whether the type is big enough: the bold fonts end at 40 px, larger fields use thinner ones.
- The canvas is wider than 1.5 times the 3.5" one, so text leaves more room at the right.
- Voice pages: the corner radius of the RSSI/BER card is 5 design units here instead of 6, so
  that it stays clear of the fields in the right column.
- The lights cover up to 720 px per tick (288 on the 3.5" build). If the pages feel slow, raise
  `FX_MS` in `fb1/tools/fb_plate.py`.
- Cut at the right: a very long location (30 of 34 characters shown in the test).
- Size of the tft, not yet compiled: ten full-page pictures of 768 KB and some 4.4 MB of flags,
  plus fonts. The limit is 32 MB.
