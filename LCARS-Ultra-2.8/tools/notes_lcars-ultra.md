# LCARS Ultra — WPSD theme with INCOMING TRANSMISSION panel

> **UNTESTED — this is the 2.8" build.** We only own a 3.5" panel (NX4832K035) to
> test with, so we cannot confirm what LCARS Ultra looks like on this screen size: it
> has never been seen on a real display. It passes `nxwright check` (0 errors / 0
> warnings) and compiles to an unlocked hmi, and the previews show the intent. Only the
> 3.5" folder (`LCARS-Ultra-3.5/`) has been flashed and checked on real glass.


## Sizes: 800x480, 480x272, 400x240, 320x240

The scripts are the same in every size folder; `size_cfg.py` alone differs (canvas, flags,
fonts, render folder). The 4.3", 3.2" and 2.4" builds take `size_cfg.py`'s scales instead of
the 800x480 numbers below. The text below describes the 3.5" design; its coordinates are the **design units** of the
builders here. `lcars_kit.py` maps them to the panel (x 5/3, y 1.5; radii, lettering, art and
fonts 1.5). Differences:

- Flags are scaled from 72x50 to 108x75 by the patcher.
- `extra-fonts/` also needs font-24..27 = Jost 64, 68, 72, 76 and font-28..33 = Roboto Mono
  64, 68, 72, 76, 80, 84. The patcher drops the base's ShareTechMono fonts.
- Text sizes: medium and large are up to +8 and +12 px over small.
- Base is `../base-src`, the patcher writes `~/downloads/nextion/render/lcars-ultra-28`
  (use that as `RENDER` below; run the scripts from this `tools/` folder).

LCARS Ultra design by K9POP. For the 3.5" K-series panel (NX4832K035, 480x320), all ten
pages. It succeeds lcars3 and keeps its component names. This is round 2: the design was
redone from the LCARS rules in the wiki and the skills; fields and host contract are the same.

## Why round 1 looked "kinda off"

Compared with the FWD NAVIGATIONAL SCAN reference (`assets/refs/ref4.jpg`) and the rules below:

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
galaxy-gray (other themes of the site) fill what its classic table lacks.

| Colour | Hex (before RGB565) | Job |
|---|---|---|
| bluey, african-violet, almond-creme, gold | `#8899FF` `#BAA4E5` `#FCC19F` `#FFCC66` | the frame; gold is also titles and callsigns |
| orange | `#EB943A` | live data, as text only |
| lilac | `#8A72A7` | COMM and its bracket, channel idle |
| frost | `#99CCFF` | COMM on air, NETWORK, the channel scanner |
| red, butterscotch | `#CF4F4F` `#EA9C72` | POWER, RESTART; red also in the lights on air |
| canary | `#FFFF99` | lit: a button held down, the head of a running light |
| brown, galaxy-gray | `#895129` `#52526A` | resting cascade rows, lamps that are off |

A mode has one colour, in the list on MMDVM and as the frame of its own page (`MODE_COL`).

## Pages

| Page | Top to bottom |
|---|---|
| MMDVM | clock, cascade, title, 2x2 pills (SIZE INFO / POWER RESTART); RX and TX in the elbow's bar; owner call + ID, status; station table; the rail lists the seven modes |
| DMR | TS1 and TS2 face each other across a double bar with country, RSSI and BER; above and below it call, alias, TG and TG name beside the flag; transmission panel |
| DStar, YSF | caller, flag, country; bar with RSSI and BER; two route rows, named by the rail; transmission panel |
| P25, NXDN, M17 | the same with one, larger route row |
| POCSAG | RIC in the elbow's bar, message (416 px wide). No transmission panel |
| Info | title, HOME pill, about, keys, credits |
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
| cascade | all but WPSD | 500 ms | one bright row walks down the data cascade |
| modes | MMDVM | 1 s | a pointer walks along the mode list |
| blink | all but DMR | 1 s | the indicator block of a strip; two strips take turns |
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
are part of the plate.

- **MMDVM**: `t0` owner call + ID, `t1` status, `t2` clock, `t30` RX, `t32` TX, `t31` QTH,
  `t3` IP, `t22`* load, `t20` temperature, `t21`* CPU, `t23`* disk; buttons `b0` POWER, `b1`
  RESTART, `b2` INFO, `b3`* SIZE; hidden `t200`..`t205`; `p0` = the plate.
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

Fonts 00 to 07 have no degree sign and show a blank for it, in the base theme too. It affects
the temperature on MMDVM in small and large. Curing it takes Jost 24 and 32 in iso-8859-1.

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
RENDER=~/downloads/nextion/render/lcars4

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

## Round 3, 2026-12-28: the lcars3 arrangement

Ported from `LCARS-Ultra-3.5` (its notes have the reasons, the rules applied and a comparison with
lcars3). Same rules, same host fields and component names. This entry replaces the page table
and the "2x2 pills" / "mode list" descriptions above, which are about round 2.

- Every page has the full-width top bar. MMDVM: call and ID, status, RX and TX windows, a row of
  the seven modes, QTH and IP tabs, readings on the right, four pills along the bottom. Mode
  pages: RSSI and BER windows, rail tabs for the route; DMR has TS1 above TS2.
- `size_cfg.py`, the fonts and the font ladders have not changed.
- Text boxes on MMDVM (status, QTH, IP) and the DMR rows are cut to the pixels their fonts need
  (`SMALLER`, `DMR_ROWS`). A field that is full in small starts one font lower, so that `SIZE`
  still does something: on DMR the call, alias and TG are smaller than in round 2.
- The readings on MMDVM are 14 px in small, 20 px in medium and large.
- 320 px wide only (`NARROW`): the bracket at the right of the transmission panel is thinner, and
  the RSSI and BER windows on DMR are wider with a shorter bar end, for "NETWORK" and "-101dBm"
  in medium and large.
- The readings use only fonts that have a degree sign (`fit_readings()`).
- The caller field keeps room for the tail of the g in "Listening" in every text size.
- The generator also checks that the sample texts fit in medium and large.

## Panel model, 2026-12-28

Until now `app.toml`, the hmi and the tft of this folder named the 2.4" panel (NX3224K024), because the
base project is shared with that size. They now name **NX3224K028**: `MODEL` and `ROTATION` in
`size_cfg.py`, which the patcher writes into `app.toml`. Layout and pictures did not change. Do not
use an older tft of this folder: it was made for the other panel.

`base-src` is not in the repo. To regenerate, link it first and remove the link afterwards:
`ln -s ~/builds/themes/lcars-ultra-24/base-src ../base-src`. The render folder is
`~/downloads/nextion/render/lcars-ultra-28`, and the outputs are `../hmi/lcars-ultra-2.8.hmi` and
`../tft/lcars-ultra-2.8.tft`.

## Comms page and MMDVM readability (2026-12-29)

Port of the 3.5" build (design notes there).  Page 10 "Comms", appended after WPSD (WPSD stays
page 9): four recent callers, row i = `f<i>` flag, `c<i>` call, `a<i>` age, `m<i>` mode and
target, `k<i>` country, `s<i>` state; a host-side feeder (to be written) fills them.  `b0` HOME.
MMDVM `b1` is COMMS (was RESTART).  Comms fonts are fixed: call in Antonio ExtraBold 20 px, age
in JOST[20], the rest in JOST[16].
On this 320 px wide screen the country box is 134 design px and the state starts at 222, so
that "UNITED STATES" fits in 16 px.

MMDVM: the clock is centred; t2, t20-t23, t30 and t32 are in Antonio ExtraBold (font-38 = 20 px;
names per design height in `size_cfg.py`, ANTONIO), the same in all three text sizes, so the
generator's "no room to grow" warnings for those seven fields are expected.  The face has the
degree sign, so `fit_readings()` is gone.  The fonts were minted at wght 800 with
`nxwright font <copy of a source folder of this rotation> Antonio-XBold.ttf <px> --name font-NN`.
