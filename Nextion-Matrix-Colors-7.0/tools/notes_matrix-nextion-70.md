# MATRIX theme for the 5.0" and 7.0" Nextion (NX8048K050 / NX8048K070, 800x480) - build notes

`gen_matrix.py` rebuilds `source/` from `base-src50/` and writes `previews/`.

**Status: written, not run.** The generator, `nxwright check`/`compile` and a real panel still have to
confirm it. "Calculated" means worked out by hand from the font widths the 3.5" and 4.3" generators
measured (`previews/font-metrics.txt` there). This generator prints the real numbers.

It is the 3.5" theme (`NOTES-35-reference.md`) with a new layout. The mechanism is unchanged: invisible string
variables for the host fields, rain copied with `xpic`, glyphs drawn on top with `xstr`, border-only boxes. Also
unchanged: page order, field names, `screenLayout=3`, EEPROM addresses (colour 1000, size 1004, local calls
860-992), flag code, live-call lists.

## Sizes (SIZE button)

| Text, medium | 32 | 36 | 40 | 44 | 48 | 52 | 56 |
|---|---|---|---|---|---|---|---|
| Small | 28 | 32 | 36 | 40 | 44 | 48 | 52 |
| Large | 36 | 40 | 44 | 48 | 52 | 56 | 60 |

| Rain | Small | Medium | Large |
|---|---|---|---|
| Glyph | 16 px | 22 px | 28 px |
| Cell (column x row) | 13x19 | 17x27 | 22x34 |
| Live call font | 18 | 24 | 32 |

- Text areas and boxes are the same in all sizes. A large glyph cell may be 2 px taller than its area. Only
  empty rows are lost; the generator stops if ink would be cut.
- Rain trails are 90 to 468 px long, one per screen height on average: the 3.5" look in proportion.
- **Rain change:** trails in one column no longer overlap. With the short loop, long trails could land on each
  other and make unreadable glyphs. A trail is now shortened to fit, or left out if there is no room.
- `RAIN_STEP` is 15 px (3.5": 10), in proportion to the screen height.

## Colours

Four: green, amber, white, red, in that order. Rain pictures are ids 288-299: the four colours in small, then
medium, then large. Each page picks its own with `p0.pic=siz*4+thm+288`.

## Layout (medium sizes)

- **Margins** are 16 px, one live-call column wide.
- **MMDVM:** title and clock 32, call 56, status 44, RX/TX 48, mode tiles 32, data rows 36. Buttons `> SIZE` (`b0`),
  `> COLOR` (`b1`), `> INFO` (`b2`): three equal boxes, 252x43 px, at x = 16, 274, 532 and y = 436, text 36.
- **Mode pages:** call 56, values 56, captions 44, country 36. All values start at the same x. Four rows 82 px
  apart (D-Star, YSF) or three rows 110 px apart (P25, NXDN, M17).
- **DMR:** source 52; TG, RSSI, BER 40; alias, TG name, country 32. Each slot is 214 px tall.
- **POCSAG:** RIC 52, message 44 in 7 lines. All 200 characters fit in every size (calculated).
- **Info:** headline and credit 48, other lines 40. It names both panels, so one source serves both.
- **WPSD:** splash text 56.
- **Flags stay 72x50**, so they look small here. Larger ones would mean replacing about 267 base pictures; at 108x75
  that adds about 2.4 MB, close to the 30 MB target.

## Fields cut at their maximum length (calculated)

Visible characters; "fits" = all of them. The sample strings must fit in all three sizes, or the generator stops.

| Page | Field | Max | Small | Medium | Large |
|---|---|---|---|---|---|
| MMDVM | t0 call and ID | 30 | fits | 28 | 26 |
| MMDVM | t1 status | 35 | fits | fits | 33 |
| MMDVM | t30, t32 frequency | 15 | 14 | 13 | 12 |
| MMDVM | t31 QTH, t3 IP | 35 | 19 | 16 | 15 |
| MMDVM | t20-t23 | 20 | 18 | 15 | 14 |
| D-Star, YSF, P25, NXDN, M17 | t0 | 35 | 27 | 25 | 23 |
| DMR | t0, t2 source | 35 | 27 | 24 | 23 |
| DMR | t1, t3 TG | 16 | 15 | 13 | 12 |
| DMR | t10, t11 TG name | 30 | fits | 26 | 23 |

All other fields fit in every size, including a full IPv4 address (15 characters) in large.

## Panel limits

**Flash.** 12 pictures of 800x1200 are 23,040,000 bytes. The rest of the 3.5" build was 4,080,452 bytes (its
29,147,972 minus its rain). So I expect **about 27.1 MB**, if `base-src50` has the same flags and fonts. The
generator prints the raw size of pictures and fonts and stops if that alone is over 30 MB. Only the compiler gives
the real size.

**RAM.** The generator prints bytes per page and stops above 5,000 (`RAM_MOST`). Compare with what `nxwright` prints.

**CPU (108 MHz).** Each tick repaints everything except the borders: 384,000 pixels, 2.5 times the 3.5" panel. See risk 1.

## Knobs (top of `gen_matrix.py`)

| Name | Now | Use |
|---|---|---|
| `RAIN_TIM` | 100 ms | Pause after each tick, kept free for serial data |
| `RAIN_STEP` | 15 px | Rain speed |
| `RAIN_LEVEL` | 1.0 | 0.6 dims the rain if text is hard to read |
| `FIELD_H` | 720 | 48 rows less save 0.92 MB. Keep it a multiple of 3, or the scanlines show a seam |
| `LIVE_LANES` | 3 | Live calls falling at once, at most |
| `CALLSIGNS`, `OWNER_CALL` | K9POP and samples | Calls baked into the rain pictures |

## Risks

1. **Redraw time is the main unknown.** With 2.5 times the pixels, a tick takes longer: the rain may move in visible
   steps, text may flicker, and host data waits while a tick draws. If values lag or go missing, raise `RAIN_TIM` to
   150, then 200. If the rain is then too slow, raise `RAIN_STEP`. Do not disable `tmRain`: it also draws the text.
2. **See-through text** depends on `xstr` mode 3 (no background), as on the other sizes.
3. **Live calls:** rain columns are not exactly as wide as a lane (16 px), so a strip of a rain glyph may show
   beside a live call. MMDVM and DMR have lanes only at the two screen edges.
4. **MMDVM in large:** a 15-character IP address ends about 10 px before the caption to its right.
5. **Files not checked:** I could not list `base-src50/fonts` and `pictures`. The generator stops if one it needs is missing.

## Run (parent)

1. `python3 gen_matrix.py` - stops with a message if a check fails.
2. `nxwright check source`, then `mkdir -p out && nxwright compile source out/matrix-50.tft`.
3. For the 7.0": set `screen = "NX8048K070"` in `source/app.toml` and compile again to another file. Running the
   generator again resets it to the K050.
4. Look at `previews/all-pages.png`, `all-pages-small.png`, `all-pages-large.png` and `MMDVM-colors.png`.

On the panel:
1. Does the MMDVM clock count without skipped seconds? Does text flicker?
2. SIZE three times and COLOR four times: does everything change and return to the start?
3. Choose large and amber, remove power, start again: are both kept?
4. Is all text readable from a distance with a call running on DMR?
5. INFO, then HOME: are all MMDVM fields still filled?

## Press feedback (2026-12-26)

- Touch-down on every button (MMDVM b0/b1/b2, Info b0 HOME) now fills its caption area with the
  border colour and draws the caption on top in the page background colour (`thBg`, added to
  `COLOR_VARS` = 0). The release runs the button's own action, which ends with a page load that
  redraws everything; no separate release code is needed.
- New `check_buttons` gate in the generator: every touch area must have a `.down` event with a
  `fill`, and its `.up` must end with `page ...`.
- Tried and reverted: freezing the static captions (not repainting them each tick) cut the
  per-tick copy on MMDVM from 98% to 72% of the screen, but it looked wrong on the glass —
  the rain stands still in rectangles behind every label and the shorter tick runs faster, so
  the screen read as flickering. Do not repeat without redesigning the rain.
