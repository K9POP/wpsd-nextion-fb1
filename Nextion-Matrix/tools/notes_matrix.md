# Nextion-Matrix — Matrix digital-rain theme (WPSD / NX4832K035)

Black + terminal green, Share Tech Mono, the rain falling behind border-only boxes, callsigns
seeded into the rain pool, real-colour country flags. Same 10-page WPSD contract (same page order,
field names and event code) as the other themes. Built, checked, compiled and flashed on
NX4832K035_011R on 2026-12-25 (`tft/matrix.tft` 5,276,024 B, sha256 391e1e8c8ebef4ac…).

## Files

```
Nextion-Matrix/tft/matrix.tft        compiled .tft — flash this
Nextion-Matrix/hmi/matrix.hmi        Nextion Editor project (built with nxwright build --no-lock, pages unlocked)
Nextion-Matrix/source/               nxwright source folder
Nextion-Matrix/tools/gen_matrix.py   generator: base-src35/ -> source/ + previews/ (Python 3 + Pillow)
Nextion-Matrix/tools/notes_matrix.md  this file
Nextion-Matrix/tools/font-metrics.txt .zi metrics used for the text box heights
Nextion-Matrix/previews/             480x320 previews (preview-*.png, preview-all.png)
```

## Flash it

Same as the other themes (root README): USB-TTL + nxwright, SD card, or Nextion Editor.
Needs the usual WPSD settings (`[Nextion] ScreenLayout=3`, `[NextionDriver] Enable=1`).

```bash
nxwright upload --find --port /dev/ttyUSB0 Nextion-Matrix/tft/matrix.tft   # handshake, prints the model
nxwright upload --yes  --port /dev/ttyUSB0 Nextion-Matrix/tft/matrix.tft   # ~20 min at 115200
```

The theme's `program.nx` sets 9600 baud (the WPSD rate), so a serial terminal talks to the running
screen at 9600, not 115200.

## Regenerate

`gen_matrix.py` rebuilds `source/` from `base-src35/` and writes `previews/`.
`base-src35/` is a copy of the WPSD src35 project (`~/downloads/nextion/m17-official/src35`) with the
Share Tech Mono fonts added:

```bash
nxwright font base-src35 ShareTechMono.ttf 14     # and 16 18 20 24 28 32 36
python3 gen_matrix.py                            # prints components, rain windows, repainted % per page
nxwright check source                            # 0 errors, 0 warnings
nxwright compile source out/matrix.tft --overwrite
```

Colours live in one place: `PALETTE` (with the rain ramp) and `THEMES = {"green": PALETTE}` at the
top of `gen_matrix.py`; only green exists. A marked TODO block lists the steps for more palettes and
a colour-cycle button. `CALLSIGNS` / `OWNER_CALL` (K9POP always in the pool) and `RAIN_TIM` /
`RAIN_STEP` are at the top too.

The repair-pass notes below are kept as written (the pass was then run: generator OK, check 0/0,
compiled, flashed).

## Repair pass 1 (REPAIR1.md, 2026-12-25)

### R1. Clipped text
- **Rule used** (nxwright `project/zi_font.py`, `drawing/text_pictures.py`): every glyph in a `.zi`
  font is a cell as tall as the font (header byte 7), ascent and descent included. The cell is
  centred with `ycen=1`; a cell taller than its component starts at the top and is cut at the bottom.
- **Text height** is now `cell height + 2` (1 px clear above and below) for every single-line text,
  centred on the designed line. Captions also have 1 px clear left and right. POCSAG `t1` is
  multi-line and keeps its 170 px.
- **Measurements** are read from the `.zi` files on each run, not typed in: the generator has a small
  decoder (checked against nothing but nxwright's format description so far). It prints a table and
  saves it as `previews/font-metrics.txt`: cell height, advance, rows with ink, component height.
  I could not read these numbers myself, because the fonts are binary and I had no shell.
- **Previews** are drawn from the same `.zi` pixels with the same placement and clipping.
- **Probable cause of what was seen in the previews:** the old preview code placed text on half pixels
  at some sizes, and the 16 and 18 px captions lost their top row while 14 and 20 px did not. If the
  cell height equals the font size, the old `h = size` would not have cut anything on the panel under
  the rule above. So if text was also cut **on the panel itself**, check it again after this pass.
- **New gate** `check_glyphs`: stops if a glyph box exceeds its component (own caption and sample host
  value), or if any caption pixel falls outside.

### R2. Small labels
- MMDVM grid captions, page titles, box captions, buttons, `TS1`/`TS2`, countries, `MESSAGE` and the
  Info lines are now 20 px (were 16-18). Mode tiles are 16 (were 14), DMR alias and TG name 18 (were
  16), Info headline 24 (was 20).
- Label colour is #00C832 (was #00A828). Page titles use it too, instead of the darker #008F11.
- To make room: MMDVM grid pitch 26 px (was 23), with values starting at x=80 and x=304; mode-page rows
  start lower with a 46 px pitch; DMR slots start at y=24 and y=170, with the alias at the left margin.
- Values keep their sizes. `.zi` glyphs may look smaller in the new previews than in the old ones,
  which were drawn from the TTF.

### R3. Flags
The tinting code and the `GREEN_FLAGS` switch are removed, so the base flag pictures are copied
unchanged. Flag timers and parsing are untouched.

### R4. Doubled captions
| Page | Field | Host text | Was | Now |
|---|---|---|---|---|
| DMR | t1, t3 | `TG3100` | `>TG` | `>DEST` |
| DStar | t2 | `via REF030 C` | `>VIA` | `>LINK` |
| YSF | t1 | `DG-ID 0` | `>DG-ID` | `>DEST` |
| YSF | t2 | `at W1AW` | `>AT` | `>NODE` |

New gate `check_captions`: stops if a caption repeats the start of its sample host value.

## Run / verify (parent)

1. `python3 gen_matrix.py` - prints components, rain windows and repainted area per page. It stops
   with a message on: overlap, off-screen item, missing host or baseline component, duplicate name,
   caption that does not fit, glyph box larger than its component, caption repeating the host prefix,
   font missing from `app.toml`, or a rain window set that does not exactly cover the free area.
2. `nxwright check source`, then `mkdir -p out && nxwright compile source out/matrix.tft`.
3. Look at `previews/*.png` against `ref-idle-2x.png` / `ref-all-pages.png`.
4. On glass: scroll speed, clock updates, page switching, b0/b1/b2, Info HOME.

## Two deviations from the brief - please confirm

### 1. The rain scrolls with `xpic`, not by moving `p0.y` (R3)
Code cannot change a component's `x`/`y` on the K series, and the NX4832K035 is K-series. nxwright's
source confirms it (`project/editor_limits.py`, `ATTRIBUTES_CODE_CANNOT_CHANGE_ON_SERIES`: the Editor's
compile refuses the assignment). Moving `p0` would also repaint over all the text on each tick.

What it does instead:
- `picture-0288` is the 480x1600 picture from the brief (rows 0-1279 field, 1280-1599 = rows 0-319).
- `p0` (480x320) shows its first screen when the page loads.
- Timer `tmRain` runs every **60 ms, 4 px per tick = 67 px/s** (mock speed, 19.2 s loop). It lowers
  `sys0`, wraps at 1280, and copies the matching part of the picture into each *free* rectangle:
  `xpic x,y,w,h,x,sys1,p0.pic`.
- The generator computes those rectangles as the screen minus text, borders and flags. The rain
  never touches the text, so the text needs no redraw and should not flicker.
- 40-50 ms was not used: 50 ms is the lowest value a Nextion timer accepts, as far as I know.
- `sys0`/`sys1` are reserved for this. They are declared in `program.nx`; the generator stops if the
  base page code uses them.

### 2. Borders are `draw` commands, not components (R4)
Nextion has no rectangle or line component. Faking them with 1 px text components needs four per box
(28 for the mode tiles alone) on a panel with 8 KB RAM. They are drawn in each page's `loadend` event,
are truly see-through, and recolour by changing one number per box.
The three buttons and HOME are `hotspot` components (same names `b0`/`b1`/`b2`, same events), so the
whole box is touchable while the rain shows inside. They give no visual press feedback.

## Differences from the mock

- **No clock on the mode pages.** The host sends the time only to MMDVM `t2`; on other pages `t2` is
  a different field, so a clock there would be fake or frozen.
- **DMR is respaced** to fit the alias (`t9`/`t8`), TG name (`t10`/`t11`), flag and country. Source
  is 28 px (mock 30), because there is no 30 px font. The aliases are plain text, 388 px wide at 18 px:
  40 characters fit if the font's advance is 9 px (see `font-metrics.txt`), so they need not scroll.
- **Flag and country** (`p1`/`t200`, DMR also `p2`/`t202`) are on all voice pages for the flag timers.
  While no country is shown, rain fills the flag area.
- **Flags show their real colours**, the one exception to the all-green look.
- WPSD splash text is 36 px (mock 44): largest font available. Dashes on Info are ASCII, and its
  "SAMPLE VALUES" line now reads "LIVE DATA FROM WPSD".
- Host strings keep the host's case ("Listening", not "LISTENING").
- **Captions reworded** where the host sends its own prefix (repair pass 1, R4). To change one, edit
  `build_pages()` / `page_dmr()`.

## Contract details

- All baseline component names are kept, except M17 `p2` (a logo). The logo on `p0` of the other
  mode pages is replaced by the rain.
- Added as in lcars3: MMDVM `t4 t5 t21 t22 t23`, DMR `t8`-`t11` with their page-load clears.
  Clock `t2` allows 20 characters, POCSAG `t1` 200.
- `tolets0`/`tolets2` (flag-code scratch strings) are now string variables instead of 10x10 text
  boxes, so they leave no black dots on the rain. The code uses them unchanged.
- The flag code is otherwise untouched. It contains `p1.pic=287` (PD0DIB), an id the base project
  lacks, so `picture-0287` is a blank flag and the rain is 0288. Its other invalid ids (549 Guernsey,
  424 for `UT` calls) are existing upstream bugs, left alone.
- `program.nx` is unchanged (boots to page 9).

## Callsigns in the rain

`CALLSIGNS` and `OWNER_CALL` are at the top of the generator. `OWNER_CALL` is the hotspot's configured
callsign (what the host sends to MMDVM `t4`). K9POP and `OWNER_CALL` are added if missing from the list.
The calls are baked into the picture, so changing them means regenerating and reflashing. Recent callers
can be added to `CALLSIGNS` later; live callers cannot appear in the rain with this method.

## Risks

1. **Redraw speed is the main unknown.** Each tick repaints the percentage of the screen the generator
   prints. If the panel cannot do that in 60 ms, the rain runs slower than 67 px/s and serial updates
   may lag. The 400 ms flag timers run long `if` chains and may cause small stutters on voice pages.
   Fallbacks, in order: raise `RAIN_TIM` to 100-150 (and `RAIN_STEP` to keep the speed); repaint half
   the windows per tick; set `en=0` for `tmRain` on voice pages (static rain).
2. **Tall picture.** 480x1600 is larger than the screen. If nxwright or the panel rejects it, split it
   into five 480x320 pictures and choose the picture in the timer code.
3. **nxwright acceptance.** I assumed it accepts the `hotspot` type, `xpic` with `sys1`/`p0.pic` as
   parameters, and a `p0` smaller than its picture. If `p0.pic` is refused, use `@pic(picture-0288)`.
4. **RAM.** MMDVM has the most components. Check any memory figure the compiler reports.
5. **Previews follow nxwright's text rules**, not a photo of the panel. They use the real `.zi` pixels
   and a mid-scroll frame through the same windows as the timer code.
6. Long values clip on the right: QTH shows about 15 characters, frequencies about 10, DMR TG 12.
