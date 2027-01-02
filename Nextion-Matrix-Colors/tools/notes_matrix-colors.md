# MATRIX theme - build notes

`gen_matrix.py` rebuilds `source/` from `base-src35/` and writes `previews/`.
Passes 1 to 4 plus two operator tweaks (button reads `> COLOR`; Info credit line) are built and flashed
(16,231,352 bytes). The parent has also built pass 5 (check 0/0, 29,147,972 bytes). **The pass 5 addendum is
written but not run**: the generator, `nxwright check`/`compile` and the panel still have to confirm it.
Until it is run, `source/` and `previews/` are from pass 5 without it.

The sections are newest first. Where an older one disagrees with a newer one, the newer one is right.

## Pass 5 addendum: bigger rain (REPAIR5-ADD.md, 2026-12-25)

The operator found the rain too small at medium. The old medium rain is now small, and each step up is
about 1.4 times bigger. Text sizes are unchanged.

| | Rain glyph | Rain cell (column x row) | Live call font | Live call row |
|---|---|---|---|---|
| Small | 10 px | 8x12 | 14 | 12 |
| Medium | 14 px | 11x17 | 16 | 17 |
| Large | 20 px | 16x24 | 20 | 24 |

- **Trails** are 60 to 312 px long in every size, so bigger glyphs mean fewer characters per trail.
  `CALL_SHARE` stays at one half. Bigger columns also mean fewer trails, so fewer callsigns are visible at once:
  roughly 70 per cycle in small, 50 in medium and 35 in large.
- **Glyph wrap** at the bottom edge of the picture now follows the glyph size. In medium the last rain column is
  cut by the right screen edge, because 480 is not a multiple of 11.
- **Live lanes** are 10 px wide in all sizes, enough for the 20 px font. Their positions do not change with the
  size; only font and row height do. The generator prints the positions, and now stops if a page has fewer than 2.
- **Margins are 10 px instead of 8**, because the lanes at the screen edges need that room. This moved some
  things by up to 3 px on all pages: buttons are at x = 10, 165 and 320, flags at x = 398, and on the
  single-mode pages the flag is 3 px higher.
- **Side effect:** a rain column can be wider than a lane, so a strip of a rain glyph may show beside a
  live call, most likely in large.
- **Text cut at maximum length:** MMDVM `t0` in large shows 21 characters instead of 22. By my calculation
  nothing else changes; the table in pass 5 has the new value.
- **Flash size:** the picture count and dimensions are the same, so the file should stay at about 29.1 MB.

**Check on glass:** at medium, are rain and callsigns big enough, and is the text still easy to read
over the bigger glyphs? If not, set `RAIN_LEVEL` to 0.6.

## Repair pass 5 (REPAIR5.md, 2026-12-25)

### R1. SIZE button
The bottom row of MMDVM is now three equal boxes: `> COLOR` (`b0`/`t203`), `> SIZE` (`b1`/`t204`) and
`> INFO` (`b2`/`t205`), each 150 px wide, at x = 10, 165 and 320. SIZE goes small, medium, large, small.

### R2. What changes with the size
- **Text.** Medium is the size that is on the panel now. Small and large are one step down and up:

  | Medium | 18 | 20 | 24 | 28 | 32 | 36 | 40 |
  |---|---|---|---|---|---|---|---|
  | Small | 16 | 18 | 20 | 24 | 28 | 32 | 36 |
  | Large | 20 | 24 | 28 | 32 | 36 | 40 | 44 |

- **Fonts 48, 52, 56 and 60 are in the font table but not used.** The biggest medium text is 40 px, so one
  step up needs only 44. They take flash space; removing them is the first way to save some. To do that, take them
  out of `base-src35` and of `LADDER`.
- **Rain and callsigns.** Each size has its own rain pictures, and the live calls follow. The sizes are in the
  addendum above.
- **Mechanism.** `program.nx` declares the size number `siz` (0, 1, 2) and the values that depend on it: a
  font id for each medium size (`fn18` ... `fn40`), `lf`/`lp` (live calls) and `cpl` (POCSAG characters per
  line). All `xstr` commands use these. A press sets them, stores `siz`, and reloads MMDVM. Every page picks
  its rain with `p0.pic=siz*8+thm+288`.
- **EEPROM address 1004**, 4 bytes (1297200000 + `siz`). It is restored on the WPSD start page together with
  the colour (address 1000). An empty or foreign value gives medium.

  | EEPROM address | Content |
  |---|---|
  | 860-987 | local calls |
  | 992 | "calls stored" mark |
  | 1000 | colour |
  | 1004 | size |

**Boxes and text areas are the same in all sizes.** To make room for large, some things moved for all sizes:
- **Info** has shorter lines, and the credit is now on two lines: "Matrix color nextion design" and
  "by K9POP". On one line it would not fit in large.
- "DMR ID" on MMDVM reads "DMRID" in large only.
- The DMR line and the HOME box end 1 px earlier, to keep the right edge free for live calls.
- Captions sit up to 1 px further left.

**Fields cut at their maximum length** (visible characters; calculated by hand from the font widths, the
generator prints the real list; "fits" = all characters visible):

| Page | Field | Max | Small | Medium | Large |
|---|---|---|---|---|---|
| MMDVM | t0 | 30 | 27 | 24 | 21 |
| MMDVM | t1 status | 35 | fits | 30 | 27 |
| MMDVM | t2 clock | 20 | fits | fits | 17 |
| MMDVM | t30 / t32 frequency | 15 | 12 / 11 | 10 / 10 | 9 / 9 |
| MMDVM | t31 QTH, t3 IP | 35 | 16 | 15 | 12 |
| MMDVM | t20-t23 | 20 | 16 | 15 | 12 |
| D-Star, YSF, P25, NXDN, M17 | t0 | 35 | 22 | 20 | 18 |
| DMR | t0, t2 source | 35 | 25 | 22 | 19 |
| DMR | t9, t8 alias | 40 | fits | 38 | 35 |
| DMR | t1, t3 TG | 16 | 13 | 11 | 9 |
| DMR | t10, t11 TG name | 30 | 25 | 23 | 21 |
| POCSAG | t1 message | 200 | fits | fits | 180 |

What the operator will notice in large:
- **An IP address longer than 12 characters loses its end** (`192.168.100.146` shows as `192.168.100.`).
- Three load values such as `0.42 0.37 0.21` lose the last two characters.
- A clock text longer than 17 characters (for example with AM/PM) loses its end. `12/25/26 14:32:07` just fits.

### R3. Flash size
24 pictures (8 colours x 3 sizes), so I shortened the rain loop and kept all 8 colours: `FIELD_H` is 768
instead of 1280, and each picture is 480x1088.

| | Bytes |
|---|---|
| 24 x 480 x 1088 x 2 | 25,067,520 |
| Everything else, from the pass 4 build | about 3,943,000 |
| **Expected total** | **about 29.0 MB** |
| **Compiled by the parent** | **29,147,972** |

- The second line is the pass 4 file minus its 8 pictures.
- If it is too big, lower `FIELD_H`: every 32 rows less save 0.74 MB.
- The rain now repeats after 768 px instead of 1280, so the same pattern returns sooner. The density of the
  trails is the same.
- Flashing at 115200 baud takes roughly 42 minutes.

### Gates and previews
- Every size is checked: captions must fit in all three, sample host values in small and medium. In large,
  host values may be cut at the right, as asked.
- In large the glyph cell can be 2 px taller than its area. Only empty rows are lost; the generator stops if a
  row with ink would be cut.
- New: it stops if a fixed font is drawn, a font is missing, or EEPROM places overlap.
- Previews: `<page>.png` is medium, `<page>-small.png` and `<page>-large.png` are the others, plus
  `all-pages.png`, `all-pages-small.png` and `all-pages-large.png`.

### Check on glass
1. SIZE three times: do text and rain change together, and does it return to where it started?
2. Choose large and a colour other than green, remove power, start again: are both kept?
3. In large, look at every page, also with a call running: is any text cut that matters?
4. Do the clock and call fields still update in all sizes?

## Repair pass 4 (REPAIR4.md, 2026-12-25)

### R1. RESTART removed
Button `b1`, its caption `t204` and the reboot command are gone. COLOR and INFO share the row. No other
base page has a restart control in the code I read, and the generator now stops if any page contains
a reboot or power-off command. Both actions are only on the WPSD web page now.

### R2. Text one size bigger
Every size went up one step (16 to 18, 18 to 20, 20 to 24, 24 to 28, 28 to 32, 32 to 36, 36 to 40), and all
pages were laid out again. The `.zi` decoder needed no change for the new 40 and 44 px fonts; they are
in the font table. 44 px is not used yet.

Bigger text means fewer characters. Fields that are cut at their maximum length:

| Page | Field | Visible / max | Before |
|---|---|---|---|
| MMDVM | t0 | about 24 / 30 | 27 |
| MMDVM | t1 status | 30 / 35 | 35 |
| MMDVM | t30, t32 frequency | 10 / 15 | 12, 11 |
| MMDVM | t31 QTH, t3 IP | 15 / 35 | 16 |
| MMDVM | t20-t23 | 15 / 20 | 16 |
| D-Star, YSF, P25, NXDN, M17 | t0 | about 20 / 35 | 22 |
| DMR | t0, t2 source | 22 / 35 | 25 |
| DMR | t9, t8 alias | 38 / 40 | 40 |
| DMR | t1, t3 TG | 11 / 16 | 15 |
| DMR | t10, t11 TG name | 23 / 30 | 24 |

A full IPv4 address (15 characters) just fits. The POCSAG message still shows all 200 characters, now in 6
lines of 35. "About" depends on the width of the 40 px font, which I could not read; the generator
prints the exact numbers.

### R3. Callsigns in the rain
**Fixed calls (in the picture).** About half of all rain trails now carry a callsign, roughly 120 in one
full cycle; before, it was 5 single words. They are part of the trail, read downwards, and use the same
font and colours. The names come from `CALLSIGNS`; K9POP is listed twice, so it is about 40% of them.
Add calls to that list for more variety. `CALL_SHARE` sets the share.

**Live calls (heard by the panel).** The panel cannot write into the rain picture. The closest
possible thing is drawn on top of it: up to 3 calls at a time fall at the speed of the rain, one letter
per rain row, bright at the bottom and darker upwards, in the current theme.
- **What adds a call:** a new caller in `t0` (DMR also `t2`) on the D-Star, DMR, YSF, P25, NXDN or M17
  page. "Listening" is ignored. The MMDVM and POCSAG pages show no callers.
- **Local or network:** the host puts `R` (radio) or `N` (network) before the call.
  - `R`: keyed up on the hotspot itself. **Kept for good**, up to 8 calls. A ninth replaces the oldest.
    They are stored in EEPROM and survive a power cycle.
  - Anything else: **kept 24 hours from the last call**, up to 12 calls. Each new call restarts the 24
    hours. A thirteenth caller replaces the one closest to expiry.
- **K9POP** is always in the picture, so it does not use a place in these lists.
- **24 hours** are counted by a 1-second timer in the panel. Time is lost at page changes and while the
  panel is busy, so a call may stay somewhat longer than 24 hours, not shorter.
- **Power cycle:** the 24-hour list is lost. The panel cannot tell how long it was off, and storing every
  call would wear out the EEPROM.

**Limits**
- Live calls appear only in columns without text, borders or flags: the left and right edges, and one
  more column where a page has room. The generator prints the positions. They pass one after another, so
  with a full list it takes a while until each has been shown.
- A call that starts and ends within 0.4 s can be missed.
- Calls are cut at 8 characters. If the host sends a DMR ID instead of a call, the number is shown.
- If the host's D-Star text does not begin with `R` for local calls, those count as 24-hour calls.
  `FIELD-MAP.md` only says "type".
- Letters use the 14 px text font, the closest one on the panel to the rain's 10 px font. Each has a small
  black cell that hides the rain character below it. The cell is as black as the rain, so no box shows.

**Cost per tick:** 2 or 3 columns with up to 8 letters each, so usually 10 to 20 more small draws and
about 100 to 200 short code lines. If the clock or the call fields lag, set `LIVE_LANES` to 1 first.
Saving a new local call writes the EEPROM once and may cause one short pause.

**Previews** show the denser rain and sample live calls (`LIVE_SAMPLE`).

### Check on glass
1. Does all of the bigger text fit, especially frequencies and the DMR page?
2. Key up locally with a call other than K9POP, wait for the idle page: does the call fall at an edge?
   (K9POP itself is never added, because it is already in the picture.)
3. Remove power and start again: is that local call still there?
4. After a network call: does that call appear too? Do the clock and the call fields still update?

## Repair pass 3 (REPAIR3.md, 2026-12-25)

### R1. Fields stay empty

**After INFO and back (cause found in the code).** All MMDVM fields were local to the page, so opening
Info threw their values away. The panel changes the page by itself; the host is not told. As I
remember it, the host sends call, ID, frequencies, QTH and IP only when it goes idle, so they stayed
empty until the next call had ended. The base skin and lcars3 also use local fields and the same
`page Info` / `page MMDVM` code, so they should have the same fault. It is not a page-load clear (MMDVM
has none) and not `sys0`/`sys1`.
- The 13 MMDVM host fields are now global (`vscope = 1`) and keep their values.
- Info now has hidden fields with the same names. They catch what the host sends while Info is open,
  and HOME copies them to MMDVM. Before, those updates were lost.

**DEST, RSSI and BER on the mode pages (probable cause, not proven).** The field ids match
`FIELD-MAP.md` on every mode page, every field is drawn, and the page-load clears are the base ones.
What differs from the base skin is the load on the panel:
- The flag code runs through about 2,400 lines every 400 ms, on DMR once per slot. The rain redraws
  the whole screen on top of that. If this takes longer than the time available, the panel never gets
  to the serial data, its buffer fills up, and values are lost.
- **Flag code** now runs its long part only when the source field (`t0`, DMR also `t2`) has changed.
- **Rain timer** now stops itself while it draws and restarts at the end. That should leave 100 ms
  free for serial data after every redraw, however slow the redraw is. I assume that re-enabling a
  timer restarts its count.
- `RAIN_STEP` is 10 px (was 7), because the time between steps is now 100 ms plus the drawing time. If
  the rain is too fast or too slow, change only this number.

**RSSI and BER may still be empty for other callers.** As I remember MMDVMHost, it sends RSSI and BER
only for signals its own radio receives, not for calls from the network. If so, they stay empty for
network callers with any skin. DEST should be filled for both. To check: key up locally, and compare
a network call on the base skin. I could not look at the MMDVMHost source in this session.

### R2. Credit
Info shows "CODED BY K9POP" below the other lines, 24 px, in the callsign colour.

### R3. Colour button
- `b0` is now `> COLOR <NAME>` instead of POWER OFF, and the generator stops if the power-off command
  is still in the code. (RESTART was removed later, in pass 4.) **The panel can no longer shut the hotspot
  down**; use the WPSD web page for that.
- Each press goes to the next colour: green, amber, white, red, yellow, purple, pink, teal.
- **Mechanism.** `program.nx` declares the theme number `thm` and six colour variables (`thBright`,
  `thMid`, ...). All `xstr`, `draw` and `line` commands use them, so there is no `.pco` to set. A press
  sets the variables, stores the number, and reloads the MMDVM page. The reload picks the rain
  picture (`p0.pic=thm+288`) and redraws text and borders. Every other page does the same when it opens.
- **The colour survives a reboot.** It is stored in the panel's EEPROM (address 1000, 4 bytes) and read
  on the WPSD start page. nxwright lists `wepo`/`repo` as available on the K series. An empty or
  foreign value gives green. It is written only on a press.
- **Palettes.** Green is unchanged. The other seven are each built from one main colour by `tinted()`,
  with green's brightness steps. White is pure grey. All colours are in the `THEMES` section. To adjust
  one, change its main colour there. Flags keep their real colours.
- **Size.** There are now 8 rain pictures (ids 288-295) instead of one. Uncompressed that is about
  1.5 MB each, 11 MB more in total. The panel should have 32 MB; check the size the compiler reports.
  At 115200 baud the extra data adds roughly 16 minutes to flashing.
- **Preview:** `previews/MMDVM-colors.png` shows the MMDVM page in all 8 colours.
- **New gates:** incomplete palette, colour name too long for the button, or a fixed colour in the code.

### Check on glass
1. INFO, wait for the clock to change, HOME: are all fields filled, and is the clock current?
2. A call on DMR: DEST filled? Then a local call: RSSI and BER filled?
3. COLOR 8 times: does everything change, and does it return to green?
4. Choose a colour, remove power, start again: is the colour kept?

## Repair pass 2 (REPAIR2.md, 2026-12-25)

### R1. No black boxes
**Why not `isbr = 0`:** `isbr` is line wrapping, not transparency. According to nxwright
(`tft/component_types/text.py`), a text component without a background exists only on the P and E
series. On this K-series panel a text component always paints its whole rectangle, whatever `bco` is.

**What it does instead:**
- There are no text components any more. Each host field and caption is now an invisible *string
  variable* with the same name and the same `txt`. The host still sends `t0.txt="..."`, the base code
  still reads and clears it, and nothing is painted when it changes.
- On every tick, `tmRain` handles each text area in two steps: `xpic` copies the moving rain into it,
  then `xstr ...,3,t0.txt` draws the current string on top. `3` means "no background", so only the
  glyphs are painted. No copy of the host string is needed.
- The areas between texts are repainted as before. Borders are never painted over.
- The same drawing runs once in `loadend`, so text does not wait for the first tick.

**Cost:**
- The whole screen except the borders is repainted on each tick; before, the text areas were skipped.
  The generator prints the number of rain copies and texts per page.
- The panel has no double buffer. Each string is missing for the short time between its rain copy and
  its redraw, so **some flicker is possible**. Doing one text at a time keeps that gap short.
- To leave time for serial data, the tick was slowed from 60 to 100 ms (timing changed again in pass 3).
- A new host value appears at the next tick.

**Legibility:** there is no backing behind the text. The bright rain is the same green as the values,
so small text (16-20 px) may be hard to read where a bright column passes. If the preview or a photo
confirms that, I recommend dimming the whole rain rather than bringing boxes back: set
`RAIN_LEVEL = 0.6` at the top of the generator. It is 1.0 now, the approved brightness.

### R2. Audit of "something happened to what was on the screen"
The report has no details, so I cannot say which of these the operator saw. A photo would help.

**1. Long host strings.** A string longer than its area is cut at the right; it does not run into its
neighbour. Characters visible, of the maximum length (pass 2 sizes; the current numbers are in pass 4):

| Page | Field | Visible / max | Change |
|---|---|---|---|
| MMDVM | t0 | 27 / 30 | was 16 |
| MMDVM | t1 status | 35 / 35 | was 21 |
| MMDVM | t2 clock | 20 / 20 | |
| MMDVM | t30, t32 frequency | 12, 11 / 15 | |
| MMDVM | t31 QTH, t3 IP | 16 / 35 | no room at 20 px |
| MMDVM | t20-t23 | 16 / 20 | |
| D-Star, YSF, P25, NXDN, M17 | t0 | 22 / 35 | flag is beside it |
| DMR | t0, t2 source | 25 / 35 | flag is beside it |
| DMR | t1, t3 TG | 15 / 16 | was 12 |
| DMR | t6, t7 BER | 10 / 10 | was 7 |
| DMR | t9, t8 alias | 40 / 40 | |
| DMR | t10, t11 TG name | 24 / 30 | |
| POCSAG | t0 | 24 / 24 | was 18 |
| POCSAG | t1 message | 200 / 200 | 5 lines of 42 |

The other fields fit. The generator prints the fields that can be cut.

**2. Painted areas.**
- Borders: `xpic` did not overwrite them in pass 1 and does not now. The generator stops if areas
  overlap or if the rain windows do not cover the free area exactly.
- Flags, **fixed**: the flag was a picture component. With no country known it was a black 72x50 box,
  which the rain painted over and the 400 ms flag code could paint again. The flag code also sets the
  picture several times per run (1-letter prefix, then 2-letter, and so on), so a wrong flag could
  flash up. It is now a number variable, and the tick draws only the final flag, or rain if none.
- The base code's invalid flag ids (549, 424, 287) now show rain.

**3. After the host starts writing.**
- **Possible cause, not confirmed:** as I remember it, MMDVMHost can also send `tN.font=` and
  `tN.pco=` for some screen layouts. That would have changed this theme's fonts and colours, or cut
  its text. Variables have no font or colour, so such commands now do nothing. The panel may answer
  them with an error code, which I expect the host to ignore.
- `sys0`-`sys2` are used only by the generated code; the generator stops if base code uses them. `sys0`
  is reset on each page load. As far as I know, timers start again, enabled, with each page.
- Serial data waits while an event runs (see pass 3, R1).
- Hotspots paint nothing, so pressing a button gives no visual feedback.

**4. Other glitches.**
- POCSAG: nxwright draws `xstr` as a single line, so the tick cuts the message into 5 lines
  (`ln0`-`ln4`). Lines break at 42 characters, not between words, as before.
- WPSD: the base code fades the backlight in for 3 s, and timers wait for it. The rain therefore
  stands still during the fade, with the text already drawn. Left as it is.
- Info: I found no problem in pass 2. That was wrong: leaving for Info emptied the MMDVM fields (pass 3).

**New gates:** the generator stops if any component other than the rain would paint a box, or if a host
field is never drawn. All earlier gates remain. **Previews** now draw glyph pixels straight onto the
rain, in the same order as the tick.

## Repair pass 1 (REPAIR1.md, 2026-12-25)

- **Clipping.** Text height is the font's cell height + 2, read from the `.zi` files on each run. The
  measurements (`previews/font-metrics.txt`) show that the cell height equals the font size, so by
  nxwright's rules the old heights did not cut text; the old preview code did, by drawing on half
  pixels. Gate: `check_glyphs`.
- **Small labels.** MMDVM captions, titles, box captions, buttons and countries are 20 px, mode tiles
  16, DMR alias and TG name 18, Info headline 24. Label colour is #00C832.
- **Flags** show their real colours; the tinting code is gone.
- **Doubled captions** (gate: `check_captions`):

| Page | Field | Host text | Was | Now |
|---|---|---|---|---|
| DMR | t1, t3 | `TG3100` | `>TG` | `>DEST` |
| DStar | t2 | `via REF030 C` | `>VIA` | `>LINK` |
| YSF | t1 | `DG-ID 0` | `>DG-ID` | `>DEST` |
| YSF | t2 | `at W1AW` | `>AT` | `>NODE` |

## Run / verify (parent)

1. `python3 gen_matrix.py` - stops with a message if a gate fails.
2. `nxwright check source`, then `mkdir -p out && nxwright compile source out/matrix.tft`.
3. Look at `previews/*.png`, especially how well the text reads on the rain.
4. On glass: the pass 5, 4 and 3 lists above, then:
   - Is the area around the glyphs see-through? This depends on `xstr` mode 3 (Risks, 1).
   - Does text flicker? Does the rain move evenly?
   - Does the MMDVM clock keep counting without skipped seconds?
   - Flag and country on a voice page, a POCSAG message, COLOR, SIZE, INFO and Info HOME.

## Two deviations from the brief

### 1. The rain scrolls with `xpic`, not by moving `p0.y` (R3)
Code cannot change a component's `x`/`y` on the K series (nxwright `project/editor_limits.py`).
- `picture-0288` to `picture-0311` are the rain pictures, 480x1088 (rows 0-767 field, 768-1087 = rows
  0-319): 8 colours in small, then 8 in medium, then 8 in large. The brief had one of 480x1600.
- `p0` (480x320) shows the first screen of the current one when the page loads.
- `tmRain` lowers `sys0`, wraps at 768, and copies the matching part of the picture into each area
  with `xpic x,y,w,h,x,sys1,p0.pic`.

### 2. Borders are `draw` commands, not components (R4)
Nextion has no rectangle or line component. They are drawn once in each page's `loadend`, are
see-through, and take their colour from the theme variables. COLOR, SIZE, INFO and HOME are
`hotspot` components (base names `b0`, `b1`, `b2` and Info `b0`), so the whole box is touchable.

## Differences from the mock

- **No clock on the mode pages.** The host sends the time only to MMDVM `t2`; on other pages `t2` is
  a different field, so a clock there would be fake or frozen.
- **DMR is respaced** to fit the alias (`t8`/`t9`), TG name (`t10`/`t11`), flag and country. Source
  is 32 px (mock 30).
- **Flag and country** (`p1`/`t200`, DMR also `p2`/`t202`) are on all voice pages.
- WPSD splash text is 40 px in medium and 44 in large (mock 44). Dashes on Info are ASCII, and its
  "SAMPLE VALUES" line now reads "LIVE DATA FROM WPSD".
- Host strings keep the host's case ("Listening", not "LISTENING").

## Contract details

- All baseline component names are kept, except M17 `p2` (a logo). The logo on `p0` of the other mode pages
  is replaced by the rain.
- **Types changed in pass 2:** host fields, captions and countries are string variables (as
  `tolets0`/`tolets2` already were); `p1`/`p2` are number variables. Setting `.txt` works as before.
  Commands for `.pco`, `.font` or `.pic`, or `vis`/`ref` on these names, no longer have any effect.
- Added as in lcars3: MMDVM `t4 t5 t21 t22 t23`, DMR `t8`-`t11` with their page-load clears.
- In the flag code `p1.pic`/`p2.pic` is rewritten to `.val`, and the whole code is wrapped in a check
  that its source field changed. It contains `p1.pic=287` (PD0DIB), an id the base project lacks, so
  `picture-0287` is a blank filler and the rain starts at 0288.
- `program.nx` gets three more `int` lines (theme number and colours; size number and size values;
  live-call counters). It still boots to page 9.
- MMDVM `b0` no longer sends the power-off command (pass 3), and `b1` no longer restarts (passes 4 and 5).

## Callsigns in the rain

`CALLSIGNS` and `OWNER_CALL` are at the top of the generator. `OWNER_CALL` is the hotspot's configured
callsign (what the host sends to MMDVM `t4`). K9POP and `OWNER_CALL` are added if missing from the list.
These calls are baked into the picture, so changing them means regenerating and reflashing. Live callers
are drawn on top of it (pass 4, R3).

## Risks

1. **`xstr` mode 3 on the real panel.** nxwright models it as "no background" and does not list `xstr`
   as missing on the K series. I have not seen it on glass. If boxes still appear, send a photo. Glyph
   edges may also show a thin dark fringe, if the panel blends them with black instead of the rain.
2. **Redraw speed and flicker are the main unknowns.** Each tick does more work than in pass 1. If text
   flickers or updates lag, raise `RAIN_TIM` to 150-200. Do not just disable `tmRain`: **the timer now
   also draws the text and flags**, so host values would stop updating.
3. **RAM.** MMDVM has the most variables. Its 13 host fields and the 20 stored calls use memory on every
   page. Check any memory figure the compiler reports.
4. **Previews** follow nxwright's text rules, not a photo of the panel. They cannot show flicker.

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
