# MATRIX theme for the 2.8" Nextion (NX3224K028, 320x240) - build notes

`gen_matrix.py` rebuilds `source/` from `base-src24/` and writes `previews/`.

**Status: written, not run.** The generator, `nxwright check`/`compile` and a real panel still have to
confirm it. Numbers marked "calculated" were worked out by hand from the font table and nxwright's memory
table. The generator prints the real ones.

The design is the 3.5" one (`../matrix-nextion/NOTES.md`): invisible string variables for the host fields,
rain copied with `xpic`, glyphs drawn on top with `xstr`, border-only boxes. `NOTES.md` in this folder is an
old copy of the 3.5" notes.

## What changed against the 3.5" theme

| | 3.5" | 2.4" |
|---|---|---|
| Screen | 480x320 | 320x240 |
| Palettes | 8 | 4: green, amber, white, red |
| Rain pictures | 24 of 480x1088 | 12 of 320x1200 (ids 288-299) |
| Rain loop (`FIELD_H`) | 768 px | 960 px, 4 screens |
| Live calls falling at once | up to 3 | up to 2, to save CPU time |
| Lane width and side margins | 10 px | 8 px |
| Text areas | made for medium, large may lose empty rows | made for large |
| Buttons | SIZE, COLOR, INFO | COLOR, SIZE, INFO (`b0`, `b1`, `b2`) |
| RAM | 8,192 bytes | 3,584 bytes |

Unchanged: page order, field names, EEPROM addresses, flag code, live-call lists (8 local calls kept, 12
others for 24 hours), true-colour flags at 72x50, no reboot or power-off command.

### Layout
- **MMDVM:** the mode tiles have different widths, because seven equal ones are too narrow for "POCSAG".
- **MMDVM, lower rows:** the pairs are now CALL + LOAD, ID + CPU, QTH + TEMP and IP + DISK. A short value sits
  beside each long one, so a full IP address and three load values fit in large. The right column therefore
  starts at x = 142 in the upper two rows and at x = 200 in the lower two.
- **MMDVM:** the caption "DMR ID" is now "ID" in all sizes.
- **DMR:** source, alias and country are beside the flag; destination, TG name, SIG and BER are below it.
- **POCSAG:** the message has 7 lines and shows all 200 characters in every size.
- **Info** names the NX3224K028.

## Text size (SIZE button)

Font height in px. Every text uses one of these rows:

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
| Glyph | 10 px | 12 px | 16 px |
| Cell (column x row) | 8x12 | 10x15 | 13x19 |
| Live call font | 12 | 14 | 16 |

- Fonts 22, 26, 30, 34 and 44 are in the base but not used.
- Trails are 45 to 234 px long, the same share of the screen height as on the 3.5".
- The size is stored at EEPROM address 1004, the colour at 1000. Both are restored on the WPSD start page.
  Without a stored value the panel starts in green, medium.

## Fields cut at their maximum length (calculated)

Visible characters; "fits" = all of them. The sample strings must fit in all three sizes, or the generator stops.

| Page | Field | Max | Small | Medium | Large |
|---|---|---|---|---|---|
| MMDVM | t0 call and ID | 30 | 27 | 23 | 20 |
| MMDVM | t1 status | 35 | fits | 33 | 30 |
| MMDVM | t30, t32 frequency | 15 | 12 | 11 | 9 |
| MMDVM | t31 QTH, t3 IP | 35 | 21 | 19 | 16 |
| MMDVM | t21 CPU, t22 load | 20 | 18 | 16 | 14 |
| MMDVM | t20 temperature, t23 disk | 20 | 10 | 9 | 8 |
| D-Star, YSF, P25, NXDN, M17 | t0 | 35 | 20 | 17 | 15 |
| D-Star | t2 link | 20 | fits | fits | 18 |
| YSF | t1, t2 | 20 | fits | fits | 18 |
| P25, NXDN, M17 | t1 destination | 20 | fits | fits | 18 |
| DMR | t0, t2 source | 35 | 22 | 19 | 18 |
| DMR | t9, t8 alias | 40 | 38 | 32 | 28 |
| DMR | t1, t3 TG | 16 | 14 | 12 | 11 |
| DMR | t10, t11 TG name | 30 | 24 | 20 | 18 |
| POCSAG | t0 RIC | 24 | fits | fits | 23 |

Country names may be 30 characters long; the DMR page shows 28 of them in large.

## Panel limits

**Flash.** The 12 rain pictures are 9,216,000 bytes. Everything else in the 3.5" build was about 4.1 MB, so
I expect **about 13.3 MB**; the limit is 15.5 MB. The generator prints the raw size of pictures and fonts, and
stops if that alone is over the limit. Only the compiler gives the real size.

**RAM.** The generator prints bytes per page, counted by the rules in nxwright's `memory_costs.toml`, and stops
above 2,500 (`RAM_MOST`). Calculated: about 1,650 for MMDVM and about 2,000 for DMR, POCSAG and Info. Compare
with what `nxwright build` prints.

**CPU (48 MHz, the 3.5" has 108).** A tick repaints everything except the borders, so I expect well over 90% on
every page. The generator prints the exact percentage per page. The screen has half as many pixels as the
3.5", but the number of draw commands is nearly the same, so a tick may take longer than there.

## Knobs (top of `gen_matrix.py`)

| Name | Now | Use |
|---|---|---|
| `RAIN_TIM` | 100 ms | **Try this first** if text flickers or the clock and call fields lag: 150, then 200 |
| `LIVE_LANES` | 2 | Number of live calls at once. The generator requires 2; for 1, also relax the check in `check_page` |
| `RAIN_STEP` | 10 px | Rain speed |
| `RAIN_LEVEL` | 1.0 | 0.6 dims the rain if text is hard to read |
| `RAIN_CELLS`, `LIVE_FONTS` | see above | Glyph sizes of rain and live calls |
| `CALLSIGNS`, `OWNER_CALL` | K9POP and samples | Calls baked into the rain pictures |
| `THEMES` | 4 | One more palette costs 2.3 MB, which would end slightly above the 15.5 MB target |
| `FIELD_H` | 960 | 80 rows less save 0.6 MB |

## Checks in the generator

All 3.5" checks remain. Changed or new:
- The glyph cell plus 1 px above and below must fit its area in every size, large included.
- Captions and sample host values must fit in every size, large included.
- RAM per page, and raw picture and font size, are checked against the limits.
- The previews show pages at full size. `<page>.png` is medium; `-small` and `-large` are the other sizes.

## Risks and what is unverified

We have no 2.4" panel, so none of this has been seen on glass.
1. **Speed is the main unknown.** If a tick takes too long, the rain stutters, text flickers, and serial data
   from the host can be lost. Start with `RAIN_TIM`. The timer also draws the text, so do not disable it.
2. **See-through text** depends on `xstr` mode 3 (no background), as on the 3.5".
3. **Readability.** The pixels are about as large as on the 3.5", but the fonts are smaller to fit. Small uses
   12 px text, which is near the limit of what can be read.
4. **Font 12** has not been measured yet; I assumed 6 px per character. The generator reads the real value and
   stops if something does not fit.
5. **Touch.** The buttons are 98x27 px.

## Run (parent)

1. `python3 gen_matrix.py` - stops with a message if a check fails.
2. `nxwright check source`, then `mkdir -p out && nxwright compile source out/matrix-24.tft`.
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
