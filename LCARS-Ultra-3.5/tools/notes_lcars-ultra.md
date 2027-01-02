# LCARS Ultra — WPSD theme with INCOMING TRANSMISSION panel

LCARS Ultra design by K9POP. For the 3.5" K-series panel (NX4832K035, 480x320), all ten
pages. It succeeds lcars3 and keeps its component names. This is round 3: the design rules of
round 2 in the arrangement of lcars3. Fields and host contract never changed. The other sizes
(`LCARS-Ultra-2.4` to `-7.0`) have the same layout.

This revision (December 2026: LCARS 3 arrangement + LCARS Ultra animations) is named **LCARS Ultra
2.0**. Only the display name changed; folders and files keep their names.

## Round 3, 2026-12-28: the lcars3 arrangement

Why: K9POP found the round 2 layout "a bit off" and wants it more like lcars3. Its big title and
2x2 pills at the top right, the mode list down the rail and the bulleted table had no
counterpart there.

| lcars3 | Here, on MMDVM |
|---|---|
| full-width top bar, page name in the elbow's lead, clock in the yellow block | the same (`top_bar()`), with a blinking indicator block |
| call and ID big in gold, status below | `t0`, `t1`; the data cascade is at the right of the status |
| RX and TX in coloured blocks with a foot under the value | `window()`: bluey and african-violet |
| the seven modes as the opening bar of the lower panel | `mode_row()`; the pointer now walks under it |
| rail tabs with values beside them, readings as text on the right | QTH and IP; TEMP, CPU, LOAD, DISK |
| four pills along the bottom, left cap split off | POWER, RESTART, INFO, SIZE |

The other pages have the same top bar, windows for RSSI and BER, and rail tabs. DMR has TS1 above
TS2 instead of the two facing bars. The transmission panel is unchanged. Info lists its keys as
tabs above a bottom bar with HOME. Modes have new colours, close to those of lcars3.

Rules applied, and where they come from:

- `ui-lcars-foundations`: readings cut into the frame, with a foot and a small fillet; a closing
  elbow above an opening one; warning colours only on POWER and RESTART (and their keys on Info);
  the frame is judged with its text blanked (`blank-all.png`).
- `ui-lcars-components`: elbow and bar are one shape with an added fillet; pills only for buttons.
- `thelcars-design-system`: 4 px black gaps, lettering low and right, palette values. harvestgold
  for the top bar is from its Lower Decks table: orange stays reserved for live data.
- `lcars-patterns`: stacked rail blocks that differ from their neighbours, square continuations,
  round ends, no invented numbers (the cascade is still blocks).
- `lcars-dashboard` is about web pages; only its black gaps instead of borders apply here.

Different from lcars3, on purpose:

- **No CALL and DMR ID tabs.** `t0` already shows both, and each host value is shown once (see
  "Shown once"). Plain rail blocks stand in their rows. To have them, add `t4` / `t5` in the
  generator and relax `HOST_DATA`.
- No open top edge: the skills and the wiki prefer one, lcars3 has a full bar.
- DMR has no data cascade; with the top bar there is no room for it.
- The frame covers 23 to 34 % of a page (round 2: 16 to 21 %, lcars3 MMDVM: 35 %). The skill's
  soft limit is 25 to 30 %; MMDVM (33 %) and Info (34 %) are over it.

The tail of the g in "Listening" is no longer cut: the caller fields keep room for it in every text
size (`tails`). On the voice pages large is therefore 44 px, like medium (was 48). On DMR the rows
of a slot are cut anew, and the call is 28 px in small and 32 px in medium and large (was 32 and
36, which were cut off). The generator now also checks the sample texts in medium and large.

Also fixed: the degree sign now shows in all three sizes on MMDVM, and the generator no longer
ends with two warnings about the size of the clock.

## Comms page (2026-12-29)

Page 10 "Comms" (appended after WPSD in app.toml's page list; the page order is the page number,
WPSD must stay 9): the recent-callers list, 4 rows.  Per row i=1..4: `c<i>` callsign (font-26,
gold), `a<i>` age (font-08, orange, xcen=2), `m<i>` mode + target (font-00, orange, 386 px wide:
"M17 M17-C", "D-STAR REF030C", "DMR TG 3100 USA NATIONWIDE"), `k<i>` country and
`s<i>` state (font-00, almond-creme, line 3), `f<i>` the 72x50 country flag picture (flag="k<i>", initial
picture-0019).  A host-side feeder (to be written) writes all of them and the flag's picture id.
Bottom: HOME pill b0 (`on b0.up: page MMDVM`, added by `add_event("Comms", ...)` in the patcher).
MMDVM b1 is COMMS -> `page Comms` (was RESTART / `sudo reboot`; apply_v2bar.py swaps the
MMDVM.nx event; Info's KEYS line says COMMS / recent callers list).  The page has fixed fonts:
no fit_tiers, no "fonts" lists, so nothing grows with SIZE.  `top_bar(..., arm_bottom=None)`
draws the lead with a round left end and no rail arm (the flags stand there).

## Why round 1 looked "kinda off"

History: the right column describes round 2. Compared with the FWD NAVIGATIONAL SCAN reference (`assets/refs/ref4.jpg`) and the rules below:

| Round 1 | LCARS | Round 2 |
|---|---|---|
| Elbows 16 px outside, 6 px inside, on a 46 px rail: they read as rounded rectangles | outer radius about 0.62 of the rail width, inner about 0.27 | 28 and 12 px |
| 6 px strips, a strip glued to the top edge, bars along the bottom: every page was boxed in | strips of 8 to 9 px; the top edge stays partly void; a panel is open on one side | 8 px strips; clock, cascade and title stand in the void; no closing bar on MMDVM |
| Wide geometric lettering (Jost, 12 px), centred in the pills | tall condensed capitals, black, low and right in the block | Roboto Condensed Bold, squeezed; all labels low, right-aligned |
| Orange and red as ordinary chrome: ticks, brackets, NXDN, COMM | orange and red mean something | orange is live data, red and butterscotch are POWER and RESTART |
| Nine hues, some neighbours in the same colour | 3 to 5 colours a page, neighbours always differ | four frame colours; a check enforces the rule |
| RSSI, BER, RX, TX on loose half-pills; brackets, star grid and spare capsules around them | readings are cut into the frame; nothing without a job | the readings sit in the elbow's own bar; the rest is gone |
| COMM: an orange block beside dark red bars, blurred bars cropped out of the gif, uneven frame steps | the elbow and its bars are one shape | see "Transmission panel" |
| Previews drew text 1.3 (Roboto Mono) to 1.45 times (Jost) too big | | previews use the panel's own fonts |

The last row matters most on glass. A `.zi` font of height 24 fits ascender **and** descender
into 24 px, so its letters are 25 to 30 % smaller than the same typeface at 24 px elsewhere. Round 1
was laid out with the bigger letters, so its boxes looked half empty on the panel.

## Design rules

From the wiki (`thelcars-design-system-20261213`, `lcars-patterns-20261217`), the skills
`ui-lcars-foundations` and `ui-lcars-components`, and measurements on the reference.

1. Flat colour on black. Black gaps of 4 px are the only lines.
2. An elbow and the lead of its bar are one shape in one colour, with a concave fillet inside.
   Only outer corners are round. A bar ends in a round cap.
3. Rail blocks are square and stacked. Neighbours never share a colour, also across a gap.
4. Lettering is tall, narrow and black, low and right in its block. The rail block beside a
   value is its caption.
5. A lit element is a solid bright colour, one that is off is dark grey, not a faded colour.
6. Tokens of the data cascade are blocks, not digits: a number on the screen is a real one.
7. The frame alone must still read as LCARS: `blank-<Page>.png`.

### Colours

Names and values from section 3 of the wiki page; gold and canary (Okuda palette), frost and
galaxy-gray and harvestgold (other themes of the site) fill what its classic table lacks.

| Colour | Hex (before RGB565) | Job |
|---|---|---|
| bluey, african-violet, almond-creme, gold | `#8899FF` `#BAA4E5` `#FCC19F` `#FFCC66` | the frame; gold is also titles and callsigns |
| harvestgold | `#FFAA44` | the lead of the top bar, on every page |
| orange | `#EB943A` | live data, as text only |
| lilac | `#8A72A7` | COMM and its bracket, channel idle |
| frost | `#99CCFF` | COMM on air, NETWORK, the channel scanner |
| red, butterscotch | `#CF4F4F` `#EA9C72` | POWER, RESTART; red also in the lights on air |
| canary | `#FFFF99` | lit: a button held down, the head of a running light |
| brown, galaxy-gray | `#895129` `#52526A` | resting cascade rows, lamps that are off |

A mode has one colour, in the mode row on MMDVM and as the frame of its own page (`MODE_COL`).

## Pages

| Page | Top to bottom |
|---|---|
| MMDVM | top bar with clock; owner call + ID, status, cascade; RX and TX windows; mode row; tabs QTH and IP, readings on the right; POWER RESTART INFO SIZE |
| DMR | top bar; TS1: flag, call, alias, TG and TG name, closing bar with country, RSSI and BER; TS2 the same; transmission panel |
| DStar, YSF | top bar; flag, caller, country; bar with RSSI and BER; two tabs with the route; cascade; transmission panel |
| P25, NXDN, M17 | the same with one, larger route tab |
| POCSAG | top bar; RIC window, message (360 px wide), cascade. No transmission panel |
| Info | top bar; about, mode row, keys, credits, HOME pill |
| WPSD | boot splash; its bottom bar is the seven modes |

## Transmission panel

On DMR, DStar, YSF, P25, NXDN and M17, y 252..318. MMDVM has none, because WPSD switches to
the mode page when a call starts. POCSAG has none, because pages carry no caller and no R / N.

- **Left (348x66): `txpic`**, one picture component. Idle: COMM in lilac, the emblem dimmed,
  CHANNEL CLEAR, and 14 lamps along the bottom, one of which is lit. On air: COMM in
  frost, the emblem and the gif's lettering swell once per loop, and yellow and red lights
  run along both bars towards COMM.
- **Right: `txmode` and `txsrc`** inside a baked bracket. Mode is DMR TS1, DMR TS2, D-STAR,
  YSF, P25, NXDN or M17; source is RF, NETWORK or STANDBY.

The art comes from gif frame 0, the only one without glow around the letters. The letters
become a mask and are drawn in palette yellow, so they are sharp. The six frames are drawn,
not sampled: every light moves one lamp per frame and the pattern repeats after six, so the
loop has no seam. To change speed or length, set `TX_PERIOD` / `TX_FRAMES`.

`txtimer` (250 ms) drives it from the host fields:

| Page | Field | Letter at |
|---|---|---|
| voice pages | `t0` = `N CALL` | index 0 |
| DMR | `t0` = `1 N CALL`, `t2` = `2 R CALL` | index 2 |

- `R ` = RF, `N ` = network. Anything else, such as "Listening" or an empty field, is idle.
  The test includes the space, so a call starting with N or R does not match.
- If both DMR slots are active, the one that started last is shown; when it ends, the panel
  goes back to the other one.
- Texts are written when the state changes. On air, each tick draws one frame.

## Animation

`fxtimer` (250 ms) on every page. A **track** is a list of cells. Each step puts the last cell
back to rest and lights the next one: two `xpic` crops, one from the page plate and one from
the atlas `lcarspic-anim.png`, the last picture of the list. Nothing big is ever repainted.

| Track | Pages | Step | What moves |
|---|---|---|---|
| cascade | all but WPSD and DMR | 500 ms | one bright row walks down the data cascade |
| modes | MMDVM | 1 s | a pointer walks along the mode row |
| blink | all | 1 s | the indicator block of the top bar; it takes turns with the one of the strip (MMDVM has no strip) |
| scan | caller pages | 250 ms | the lit lamp of the idle channel; stops on air |
| boot | WPSD | 250 ms | the seven modes light up in turn |

The boot track starts after the 3 s fade-in, which blocks the panel. A new effect needs
`pl.cell(track, x, y, w, h)` where the plate draws it, and its speed in `EVERY`.

## Flag code

The base project searches its flag table (about 2,400 lines) every 400 ms and repaints the
flag each time. `guard_flags()` in the patcher wraps that code: it runs only when the caller
field differs from the hidden string `last0` / `last2`. The Matrix theme does the same.

## Fields

`*` = not in src35, added by the patcher. Every base component keeps its name. The base
captions are parked hidden on a rail block: a component can only draw plain Jost, so captions
are part of the plate. "Name block" is the picture that was the
mode logo; it is now the round end of the top bar.

- **MMDVM**: `t0` owner call + ID, `t1` status, `t2` clock, `t30` RX, `t32` TX, `t31` QTH,
  `t3` IP, `t22`* load, `t20` temperature, `t21`* CPU, `t23`* disk; buttons `b0` POWER, `b1`
  RESTART, `b2` INFO, `b3`* SIZE; hidden `t200`..`t205`;
  `p0` = the plate.
- **DMR** (TS1 / TS2): call `t0` / `t2`, alias `t8`* / `t9`*, country `t200` / `t202`, TG
  `t1` / `t3`, TG name `t10`* / `t11`*, RSSI `t4` / `t5`, BER `t6` / `t7`, flag `p1` / `p2`;
  hidden `t300`..`t307` `tolets0` `tolets2`; `p0` name block.
- **DStar**: `t0`, `t1` UR, `t2` link, `t3` RSSI, `t4` BER, `t200` country, `p1` flag, `p0`
  name block, hidden `t300`..`t303` `tolets0`.
- **YSF**: `t0`, `t1` DG-ID, `t2` origin, `t3` RSSI, `t4` BER, `t200`, `p1`, `p0`, hidden
  `t201`..`t203` `tolets0`.
- **P25, NXDN, M17**: `t0`, `t1` destination, `t2` RSSI, `t3` BER, `t200`, `p1`, name block
  `p0` (M17: `p2`), hidden `t201`..`t203` `tolets0`.
- **POCSAG**: `t0` RIC, `t1` message, `p0` name block, hidden `t200` `t201`.
- **Info**: `b0` HOME, hidden `t200`. **WPSD**: `p0` = the plate.
- The six caller pages also have `txpic`* `txmode`* `txsrc`* `txkey`* (hidden) `txtimer`* and
  `last0`* (DMR also `last2`*). Every page has `fxtimer`*.

### Shown once, and no hard-coded callsign

The generator stops, and removes the layout file, if one of these rules is broken:

- **Each host value has one place on its page.** `HOST_DATA` lists what every live field
  carries. Each item must be shown by exactly one component, a new live field must be listed
  there, and the plate art must not contain a sample value. MMDVM `t4` (call) and `t5` (ID)
  are therefore not laid out: `t0` carries both, and src35 has no `t4` / `t5` either.
- **No call of a real person in plates, captions or samples** (`REAL_CALLS`), except the Info
  line "LCARS Ultra design by K9POP", which must be there. The owner's call always comes from
  the host (`t0`). Previews use N0CALL and made-up calls such as SP0DEMO.

Captions do not repeat what the host's text already says ("TG...", "DG-ID ...", "via ...").
The check cannot see what a station sends: a DMR talker alias may contain the call again.

## Text size

`siz` 0 / 1 / 2 (small is the default). SIZE steps it and stores it in EEPROM (address 1012);
each load event applies fonts, plate and button faces. `fit_tiers()` picks the biggest font
whose letters fit the box, measured in the `.zi` files. If the longest string allows no
growth, the typical one decides and a long one is cut at the right: a clock with a four-digit
year, and long country names on DMR, in medium and large.

Fonts 00 to 07 have no degree sign and show a blank for it, in the base theme too. The readings
on MMDVM therefore use Jost 20 and 28 only; medium and large look the same there.

## Checks

"checks: OK" means: no component off the canvas, on another, or over the wrong plate colour;
every text fits in small and grows in medium and large; colours are exact RGB565; labels stay
in their blocks; elbows have their fillets; no neighbours in one colour; buttons, name blocks,
idle panel and frames are right; animation cells are small, clear of components, and the only
thing that differs in `lit-<Page>.png`; no base component is missing.

## Rules to keep

- Append pictures at the end only: the flag code uses raw picture indexes. Order: blank flag
  (0287), idle panel, frames, small plates, small button faces, medium and large ones, atlas.
  The frames need consecutive numbers.
- `panel_idle()` must draw the same on every page: the pages share its picture.
- Hidden components have `pco == bco` and sit on a flat area of that colour. Keep `tolets*`
  and `txkey` clear of flags and `txpic`: each write paints the box.
- Flag boxes are 72x50. `extra-fonts/` font-NN must get id NN (the patcher checks).
- Setting `.pic` repaints the whole component, so nothing may overlap `txpic` or a cell.

## Files

| File | |
|---|---|
| `lcars_plate_v2_bar.py` | pages, transmission panel, checks, previews |
| `lcars_kit.py` | palette, geometry, lettering, elbows and other shapes |
| `panel_font.py` | measures and draws text with the panel's `.zi` fonts |
| `apply_v2bar.py` | copies src35 and adds layout, pictures, fonts and event code |

## Regenerate

Needs `~/builds/themes/fonts`, Roboto Condensed Bold (`TITLE_TTF` in the kit; squeezed Jost is
used if it is missing), `extra-fonts/`, the gif in `assets/incoming/`, src35 (read only) and
Python 3.11+ with Pillow.

```bash
cd LCARS-Ultra-3.5/tools                             # from the repo root
NX=~/builds/nxvenv/bin/nxwright
RENDER=~/downloads/nextion/render/lcars-ultra-35

python3 lcars_plate_v2_bar.py               # must end with "checks: OK"
python3 apply_v2bar.py                      # src35 copy + layout + fonts -> $RENDER (recreated)
$NX check $RENDER                           # must say 0 errors, 0 warnings
mkdir -p ../source ../previews ../hmi ../tft
rsync -a --delete $RENDER/ ../source/
cp out-lcars-v2/{plate,preview,blank,lit}-*.png out-lcars-v2/tx-frames.png ../previews/
cp out-lcars-v2/anim-*.gif ../previews/

# published as LCARS-Ultra-3.5/hmi/lcars-ultra-3.5.hmi and LCARS-Ultra-3.5/tft/lcars-ultra-3.5.tft
$NX build ../source ../hmi/lcars-ultra-3.5.hmi --overwrite --no-lock --no-backup
$NX compile ../source ../tft/lcars-ultra-3.5.tft --overwrite
find .. -name '*.bak' -delete
```

Previews: `preview-<Page>.png` (caller pages: on air), `-idle` (nobody transmits), `-pressed`;
`-medium` / `-large` per size; `preview-all*.png` are contact sheets. `anim-<Page>.gif` shows
the page in motion at the real speed, `tx-frames.png` the six frames, `lit-<Page>.png` every
animation cell lit at once.

To verify that all pages are unlocked:

```bash
D=$(mktemp -d) && $NX dump ../hmi/lcars-ultra-3.5.hmi $D/dump
grep -rl 'header_16 = 00000000004f2100' $D/dump/pages | wc -l     # 10
```

## Font mechanics (learned 2026-12-29, MMDVM readability fix)

- Base faces `font-00/01/02` (16/24/32 px, from the Nextion Editor) LACK U+00B0 — the degree sign
  renders blank. The nxwright-minted Jost faces have it: 08 = 20 px, 09 = 28 px, and `font-24`
  = 24 px (`extra-fonts/font-24.zi`, minted 2026-12-29; the only 24 px face carrying a degree).
- `apply_v2bar.py` copies `extra-fonts/*.zi` so `font-NN` keeps id NN, and asserts the full list
  equals `font-00..font-{N-1}`. ADDING a .zi means bumping that assert (24 -> 25 fonts).
- `fit_tiers()` slices the ladder positionally and needs `c["font"]` present in LADDER, so keep the
  base font argument as-is; to change what a field actually renders, override
  `comps[fld]["fonts"]` AFTER fit_tiers — apply_v2bar emits ids from that list, not from fit_tiers.
- The host clock is `strftime "%x %X"` under `LC_TIME=C`, so the year is always 2-digit. WORST
  samples must use `"MM/DD/YY hh:mm:ss"` or fit_tiers caps the field one size too small.
- `font-25` = Antonio ExtraBold 30 px (Google Fonts variable font, instanced at wght=800 with
  fontTools `instantiateVariableFont`, then `nxwright font`) — the MMDVM clock + t20..t23 first
  shipped at 30 px on all tiers, but the captain wanted the clock centred and smaller, the values
  balanced against the 11 px label caps, and RX/TX (t30/t32) given the same face.  Current:
  `font-26` = 24 px for t20..t23, `font-27` = 26 px centred for t2 (xcen=1, box = full seg),
  `font-28` = 28 px for t30/t32.  Soft "no room to grow" WARNs for those 7 fields are expected
  (tiers fixed).  Ink: 30 px = rows 6..25 fills the 26 px box; 32 px runs to row 27 and clips.
  Jost Bold 24 was the earlier step (kept as font-24).
