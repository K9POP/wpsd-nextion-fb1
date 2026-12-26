# MATRIX theme for the 3.2" Nextion (NX4024K032, 400x240) - build notes

`gen_matrix.py` rebuilds `source/` from `base-src32/` and writes `previews/`.

**Status: written, not run.** The generator, `nxwright check`/`compile` and a real panel still have to
confirm it. Numbers marked "calculated" were worked out by hand, from the font widths the 2.4" generator
measured. The generator prints the real ones.

This is the 2.4" theme (`NOTES-24-reference.md`) made wider. The mechanism is unchanged: invisible string
variables for the host fields, rain copied with `xpic`, glyphs drawn on top with `xstr`, border-only boxes.
Also unchanged: page order, field names, EEPROM addresses (colour 1000, size 1004), flag code, the live-call
lists, true-colour flags at 72x50, and all text sizes.

## What changed against the 2.4" theme

| | 2.4" | 3.2" |
|---|---|---|
| Screen | 320x240 | 400x240 |
| Rain pictures | 12 of 320x1200 | 12 of 400x960 (ids 288-299) |
| Rain loop (`FIELD_H`) | 960 px, 4 screens | 720 px, 3 screens |
| Large rain | 16 px glyph, 13x19 cell | 18 px glyph, 14x21 cell |
| Live call font in large | 16 | 18 |
| Lane width and side margins | 8 px | 10 px |
| Buttons | 98x27 px | 124x27 px, at x = 10, 138, 266 |

### Layout
- **MMDVM buttons:** `> SIZE` (`b0`), `> COLOR` (`b1`), `> INFO` (`b2`), three equal boxes.
- **MMDVM lower rows:** back to two equal halves in the 3.5" order: CALL, ID, QTH, IP on the left and TEMP, CPU,
  LOAD, DISK on the right. The right half starts at x = 202, in line with the TX box. A full IP address and
  three load values fit in large.
- **MMDVM mode tiles:** wider, and 4 px apart instead of 2.
- **Mode pages:** the callsign has 306 px beside the flag.
- **DMR:** same arrangement as on the 2.4", with more room for source, alias, TG and TG name.
- **POCSAG:** 6 longer lines instead of 7; all 200 characters still fit in every size.
- **Info** names the NX4024K032.

## Sizes (SIZE button)

Font height in px. Medium is the medium of the 2.4" build.

| Used for | Small | Medium | Large |
|---|---|---|---|
| Mode tiles, RX/TX captions; DMR: alias, country, TG name, box captions | 12 | 14 | 16 |
| Titles, clock, MMDVM rows, country, Info text, TS1/TS2 | 14 | 16 | 18 |
| Status, buttons, box captions; DMR TG, RSSI and BER; POCSAG message | 16 | 18 | 20 |
| DMR source, Info headline and credit | 18 | 20 | 24 |
| Frequencies, values on the mode pages, POCSAG RIC | 20 | 24 | 28 |
| Callsign on MMDVM and the mode pages | 24 | 28 | 32 |
| WPSD start page | 32 | 36 | 40 |

| Rain | Small | Medium | Large |
|---|---|---|---|
| Glyph | 10 px | 12 px | 18 px |
| Cell (column x row) | 8x12 | 10x15 | 14x21 |
| Columns on the screen | 50 | 40 | 29, the last one cut |
| Live call font | 12 | 14 | 18 |

**Why small and medium rain did not grow:** the pixels of this panel are about 1/7 larger than on the 2.4" and
3.5". 12 px here is about as tall as the 14 px medium rain of the 3.5". Only large was raised, to come
close to the 20 px of the 3.5". The extra width gives more columns instead.

## Fields cut at their maximum length (calculated)

Visible characters; "fits" = all of them. Sample strings must fit in all three sizes, or the generator stops.

| Page | Field | Max | Small | Medium | Large |
|---|---|---|---|---|---|
| MMDVM | t0 call and ID | 30 | fits | 29 | 25 |
| MMDVM | t30, t32 frequency | 15 | fits | 14 | 12 |
| MMDVM | t31 QTH, t3 IP | 35 | 21 | 18 | 16 |
| MMDVM | t20-t23 | 20 | fits | 18 | 16 |
| D-Star, YSF, P25, NXDN, M17 | t0 | 35 | 27 | 23 | 20 |
| DMR | t0, t2 source | 35 | 30 | 27 | 24 |
| DMR | t9, t8 alias | 40 | fits | fits | 38 |
| DMR | t1, t3 TG | 16 | fits | 14 | 13 |
| DMR | t10, t11 TG name | 30 | fits | 28 | 24 |

All other fields fit in every size.

## Panel limits

**Flash.** The 12 rain pictures are 9,216,000 bytes, as the brief planned. Everything else in the 3.5" build was
about 4.1 MB, so I expect **about 13.3 MB**; the limit is 15.5 MB. I kept `FIELD_H` = 720: a fourth screen would add
2.3 MB and end at about 15.6 MB. The generator prints the raw size of pictures and fonts and stops if that
alone is over the limit. Only the compiler gives the real size.

**RAM.** The variables are nearly the same as on the 2.4", where I had calculated about 1,650 bytes for MMDVM and
about 2,000 for DMR, POCSAG and Info. The generator prints bytes per page and stops above 2,500 (`RAM_MOST`).
Compare with what `nxwright build` prints.

**CPU (48 MHz).** A tick repaints everything except the borders, because the rain is behind the whole page:

| Page | Repainted per tick (calculated) |
|---|---|
| MMDVM | 97.9% |
| DMR | 99.1% |
| D-Star, YSF, P25, NXDN, M17 | 99.4% or more |
| Info | 99.7% |
| POCSAG, WPSD | 100% |

The brief asks for a low repaint. **This design does not achieve that**: lowering it would mean leaving parts of
the rain still. The screen has 25% more pixels than the 2.4" on the same CPU, so a tick should take longer.
`tmRain` stops while it draws, so the `RAIN_TIM` pause for serial data stays the same, but the rain falls
slightly slower.

## Knobs (top of `gen_matrix.py`)

| Name | Now | Use |
|---|---|---|
| `RAIN_TIM` | 100 ms | Pause after each tick. **Try this first** if text flickers or the clock and call fields lag: 150, then 200 |
| `RAIN_STEP` | 10 px | Rain speed; raise it to 12 or 15 if a longer `RAIN_TIM` makes the rain too slow |
| `RAIN_LEVEL` | 1.0 | 0.6 dims the rain if text is hard to read |
| `LIVE_LANES` | 2 | Live calls falling at once. For 1, also relax the check in `check_page` |
| `RAIN_CELLS`, `LIVE_FONTS` | see above | Glyph sizes of rain and live calls |
| `CALLSIGNS`, `OWNER_CALL` | K9POP and samples | Calls baked into the rain pictures |
| `THEMES` | 4 | One more palette costs 2.3 MB, which would go over the 15.5 MB target |
| `FIELD_H` | 720 | 90 rows less save 0.9 MB. Keep it a multiple of 3, or the scanlines show a seam |

## Risks and what is unverified

None of this has been seen on a 3.2" panel.
1. **Speed is the main unknown.** If a tick takes too long, the rain stutters, text flickers, and serial data
   from the host can be lost. Start with `RAIN_TIM`. The timer also draws the text, so do not disable it.
2. **See-through text** depends on `xstr` mode 3 (no background), as on the other sizes.
3. **Live calls in small and large:** the rain columns there are not 10 px wide, so a strip of a rain glyph may
   show beside a live call. In medium they line up at both screen edges.
4. **The rain repeats sooner**, after 3 screens instead of 4.
5. **`base-src32/fonts`:** I could not list the folder. `app.toml` names all the needed fonts; the generator
   stops if a file is missing.

## Run (parent)

1. `python3 gen_matrix.py` - stops with a message if a check fails.
2. `nxwright check source`, then `mkdir -p out && nxwright compile source out/matrix-32.tft`.
3. Look at `previews/all-pages.png` and `previews/all-pages-large.png`, especially DMR and MMDVM.

For a tester with the panel:
1. Does the MMDVM clock count without skipped seconds, and does text flicker?
2. SIZE three times and COLOR four times: does everything change and return to the start?
3. Choose large and amber, remove power, start again: are both kept?
4. Is all text readable in medium, with a call running on DMR?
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
