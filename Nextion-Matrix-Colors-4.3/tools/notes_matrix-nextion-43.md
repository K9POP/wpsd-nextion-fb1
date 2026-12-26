# MATRIX theme for the 4.3" Nextion (NX4827K043, 480x272) - build notes

`gen_matrix.py` rebuilds `source/` from `base-src43/` and writes `previews/`.

**Status: written, not run.** The generator, `nxwright check`/`compile` and a real panel still have to
confirm it. Numbers marked "calculated" were worked out by hand from the font widths the 3.5" generator
measured. The generator prints the real ones.

This is the 3.5" theme (`NOTES-35-reference.md`) laid out again in 48 rows less. The mechanism is unchanged:
invisible string variables for the host fields, rain copied with `xpic`, glyphs drawn on top with `xstr`,
border-only boxes. Also unchanged: page order, field names, `screenLayout=3`, EEPROM addresses (colour 1000,
size 1004, local calls 860-992), flag code, live-call lists (3 lanes at most), true-colour 72x50 flags, 8 palettes.

## One deviation from the brief: some medium sizes are smaller

The brief asks for the 3.5" medium text sizes. **They do not all fit in 272 rows.** The 3.5" MMDVM page needs
about 294 rows even without gaps, and its DMR page about 310. I kept every size that fits and went down
where the height forced it:

| Page | Text | 3.5" medium | 4.3" medium |
|---|---|---|---|
| MMDVM | title, clock, the four data rows | 24 | 20 |
| MMDVM | status (`t1`) | 32 | 28 |
| MMDVM | frequencies | 36 | 32 |
| DMR | title, country, box captions | 24 | 20 |
| DMR | source | 32 | 28 |
| DMR | TG, RSSI, BER | 28 | 24 |
| DMR | alias, TG name | 20 | 18 |

The callsign on MMDVM (40), the mode tiles, the buttons, and all text on the mode pages, POCSAG, Info and WPSD have
the 3.5" sizes. The pixels of this panel are nearly 30% larger than on the 3.5" (calculated from the screen
diagonals), so even the reduced text should be physically larger than there.

## Layout

- **MMDVM:** same arrangement. Buttons `> SIZE` (`b0`), `> COLOR` (`b1`), `> INFO` (`b2`): three equal boxes,
  150x29 px, at x = 10, 165 and 320, y = 242.
- **Better than the 3.5" in large:** a full IP address, three load values and a 20-character clock now fit.
  "DMR ID" fits too, so the shorter large-only caption is gone.
- **Mode pages:** four rows 43 px apart (D-Star, YSF), or three rows 54 px apart (P25, NXDN, M17).
- **DMR:** same order of rows, 124 px per slot and no spare rows between them. Source and alias are beside the flag. TG,
  RSSI and country start at the same x.
- **POCSAG:** 6 lines at the same size as on the 3.5".
- **Info:** the HOME button is beside the last line ("by K9POP"). The page names the NX4827K043.

## Sizes (SIZE button)

| Text, medium | 18 | 20 | 24 | 28 | 32 | 36 | 40 |
|---|---|---|---|---|---|---|---|
| Small | 16 | 18 | 20 | 24 | 28 | 32 | 36 |
| Large | 20 | 24 | 28 | 32 | 36 | 40 | 44 |

| Rain | Small | Medium | Large |
|---|---|---|---|
| Glyph | 10 px | 14 px | 18 px |
| Cell (column x row) | 8x12 | 11x17 | 14x22 |
| Live call font | 14 | 16 | 18 |

- Rain trails are 51 to 265 px long, one per screen height on average, so the rain covers about the same share
  of the screen as on the 3.5".
- As on the 3.5", a large glyph cell may be 2 px taller than its area. Only empty rows are lost; the generator
  stops if ink would be cut.

## Fields cut at their maximum length (calculated)

Visible characters; "fits" = all of them. The sample strings must fit in all three sizes, or the generator stops.

| Page | Field | Max | Small | Medium | Large |
|---|---|---|---|---|---|
| MMDVM | t0 call and ID | 30 | 27 | 24 | 21 |
| MMDVM | t1 status | 35 | fits | fits | 30 |
| MMDVM | t30 / t32 frequency | 15 | 13 / 13 | 12 / 11 | 10 / 10 |
| MMDVM | t31 QTH, t3 IP | 35 | 18 | 16 | 15 |
| MMDVM | t20-t23 | 20 | 18 | 16 | 15 |
| D-Star, YSF, P25, NXDN, M17 | t0 | 35 | 22 | 20 | 18 |
| DMR | t0, t2 source | 35 | 30 | 26 | 22 |
| DMR | t9, t8 alias | 40 | fits | fits | 38 |
| DMR | t1, t3 TG | 16 | 14 | 13 | 11 |
| DMR | t10, t11 TG name | 30 | 29 | 25 | 23 |
| POCSAG | t1 message | 200 | fits | fits | 180 |

All other fields fit in every size.

## Panel limits

**Flash.** 24 rain pictures (ids 288-311) of 480x1040 are 23,961,600 bytes. The 3.5" build compiled to 29,147,972
bytes; its pictures are 48 rows taller, which is 1,105,920 bytes. So I expect **about 28.0 MB**, under the 30 MB
target with `FIELD_H` = 768. The generator prints the raw size of pictures and fonts, and stops if that alone
is over 30 MB. Only the compiler gives the real size.

**RAM.** The generator prints bytes per page and stops above 4,000 (`RAM_MOST`). The formula is the one from the
3.2" build; compare it with what `nxwright` prints.

**CPU (108 MHz).** Each tick still repaints everything except the borders. The screen has 15% fewer pixels than the
3.5", so a tick should not take longer than there. The generator prints the percentage per page.

## Knobs (top of `gen_matrix.py`)

| Name | Now | Use |
|---|---|---|
| `RAIN_TIM` | 100 ms | Pause after each tick. Try 150, then 200, if text flickers or host values lag |
| `RAIN_STEP` | 10 px | Rain speed |
| `RAIN_LEVEL` | 1.0 | 0.6 dims the rain if text is hard to read |
| `FIELD_H` | 768 | 96 rows less save 2.2 MB. Keep it a multiple of 3, or the scanlines show a seam |
| `LIVE_LANES` | 3 | Live calls falling at once |
| `CALLSIGNS`, `OWNER_CALL` | K9POP and samples | Calls baked into the rain pictures |

## Risks and what is unverified

1. **MMDVM and DMR are tight.** Rows touch without gaps. By calculation nothing overlaps, and the generator
   stops if something does. Look at these two previews first.
2. **See-through text** depends on `xstr` mode 3 (no background), as on the other sizes.
3. **Live calls:** rain columns are not exactly as wide as a lane (10 px), so a strip of a rain glyph may show
   beside a live call.
4. **Font files:** I could not list `base-src43/fonts`. `app.toml` names all the needed fonts; the generator stops
   if a file is missing.

## Run (parent)

1. `python3 gen_matrix.py` - stops with a message if a check fails.
2. `nxwright check source`, then `mkdir -p out && nxwright compile source out/matrix-43.tft`.
3. Look at `previews/all-pages.png` and `previews/all-pages-large.png`.

On the panel:
1. Does the MMDVM clock count without skipped seconds, and does text flicker?
2. SIZE three times and COLOR eight times: does everything change and return to the start?
3. Choose large and amber, remove power, start again: are both kept?
4. Is all text readable with a call running on DMR?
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
