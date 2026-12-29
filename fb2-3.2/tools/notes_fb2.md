# fb2 for the 3.2" panel (NX4024K032, 400x240)

> **UNTESTED — this is the 3.2" build.** We only own a 3.5" panel (NX4832K035) to test with, so
> we cannot confirm what fb2 looks like on this screen size: it has never been seen on a real
> display. Only the 3.5" folder (`fb2-3.5/`) has been on real glass, and that was the version before
> the rework of December 2026.

**State, 2026-12-28:** `build.py` ends with `checks: OK`, `nxwright check` on the render folder
gives 0 errors and 0 warnings. The hmi and tft builds were not part of this pass.

The design is described in `fb2-3.5/tools/notes_fb2.md`, the host's fields and the build commands in
`fb1/tools/fb_notes.md`. The code is in those two folders: this one has only `size_cfg.py` (the
screen) and `build.py`. `fields.md` lists every live field with its box and font.

## What scales

| | 3.5" | here |
|---|---|---|
| Canvas | 480x320 | 400x240 |
| Positions x / y | 1 / 1 | 0.833 / 0.75 |
| Baked lettering, lines, icons | 1 | 0.75 |
| Live text, biggest font | design size | design size x 0.75 + 2 px |
| Panel fonts | 16 px and up | 12 px and up (from `LCARS-Ultra-3.2`) |
| Flags | 72x50 | 54x38 |
| Top box, its frame | 480x44, 2 px | 400x32, 2 px |
| Cell of the lights, along x / y | 12 / 10 px | 10 / 7 px |
| RSSI bar | 154x14 | 110x11 |
| Picture of the lights and the bar | 154x98 | 110x72 |
| Mode tiles on MMDVM | 49x36 | 41x27 |
| Footer buttons | 36x36 | 30x27 |

Baked lettering gets no capitals below 6 px. What would be smaller is enlarged and, if it then
is too wide, squeezed; the generator warns below 65 %.

## What is left out

Lettering only, no live field:

- the line `MULTI MODE DIGITAL VOICE MODEM` under the logo, on all ten pages;
- the second line of the mode tiles (`TIER II`, `C4FM`, …) on MMDVM and the voice pages; the
  name of the mode moves to the middle of the tile;
- the word `MODE:` in the band of the mode pages; the name of the mode takes its place.

## Look at these first

- Footer buttons of 30x27 px.
- SYSTEM STATUS: location, IP and CPU temperature use the 14 px font, the other readings 16 px.
- Clock `t2`: 123x15 px, `12/17/2026 01:45:22 PM` in the 14 px font.
- `t0` in the footer: 115x13 px, 14 px font.
- DMR: the card's corner radius is 7 design units here instead of 8, so that it stays clear of
  the BER field.
- Cut at the right: a long location (28 of 34 characters shown in the test) and a long talkgroup
  name on DMR (26 of 29).
