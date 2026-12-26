# lcars3 — LCARS 2 body + LCARS 1 top bar

A hybrid of `lcars2` and `lcars1`: the v2 body (all 10 pages, 116 components
plus the SIZE button, names unchanged) with LCARS 1's full-width top bar in place of the per-page
rail cap. Everything is static art: no timers or animation were added.

## The bar

- 26 px tall, full width (y 4..30), drawn on every page.
- Orange elbow at the far left, sharing the page's left rail.
- Black page title in the orange lead.
- Next segment: on MMDVM it is gold and carries `t2`, the live clock WPSD's
  NextionDriver writes; on the other pages it has the mode colour and a caption.
- Peach segment, then a tan capsule terminal on the right.
- Colours are the v1 names ported into the v2 palette: orange `#F89830`,
  gold `#F8CC60`, peach `#F8CC98`, tan `#C89860`, `ltblue` = blue-bell `#9898C8`
  (RGB565-truncated values).

## Buttons

MMDVM `b0` POWER, `b1` RESTART, `b2` INFO, `b3` SIZE; Info `b0` HOME. They are
capsules standing free of the frame, with the left cap split off by a thin slit
and the caption centred in the body; no frame part has that shape. To make room,
the old CONTROL block is now just the short end of the rail. SIZE sits beside
INFO, not beside POWER / RESTART, which act as soon as they are touched.

Each is a picture button (`sta = 2`): `pic` is a crop of the plate, `pic2` the
same button lit up in pale-canary with the same black caption
(`lcarsbtn-<Page>-<comp>-pressed.png`). The panel shows `pic2` while the button is
touched and goes back to `pic` on release, so that needs no event code.

## Text size (SIZE button)

SIZE steps small -> medium -> large -> small. Small is the original look; the first
start is small.

- `siz` (0, 1, 2) is a global int in `program.nx`. `b3.up` steps it, stores it in
  EEPROM (address 1008, value 1297300000 + siz) and reloads MMDVM. `WPSD.load`, the
  first page after power-up, reads it back. The Matrix theme uses other addresses.
- Every other page applies it in its load event: `font` of each text component,
  `pic` of the full-page plate, `pic` / `pic2` of the buttons. So captions baked into
  the plates grow too, and each page has three plates. The splash has only one.
- MMDVM's host fields have global scope (`vscope = 1`), otherwise the reload would
  blank them until the host sends them again.
- Positions cannot change at runtime. Each text box is therefore as big as its place
  in the frame allows, placed so that small text stays where it was.
- `fit_tiers()` in the generator picks the fonts: up to +4 px (medium) and +8 px
  (large), less where the longest expected string would not fit. Components in one
  column or bar stay in step (`grp`). If the longest string allows no growth, the
  typical one decides and the panel cuts the long one at the right.
- The generator warns `text stays N px` if a component does not grow at all.

Expected limits: fields in the window bars, the DMR lines and MMDVM's right column
have room for one step only, so medium and large look the same there. In both,
RSSI below -99 dBm loses part of the final "m", a frequency of 1000 MHz or more
loses part of its last digit, and a clock with a four-digit year is cut. POCSAG's
ADDRESS caption becomes ADDR. The mode strip labels keep one size.

## Fonts

`extra-fonts/` holds font-08..font-23 (Jost and Roboto Mono, 20 to 60 px). The
patcher copies them into the project and lists them after font-07. Font NN must have
id NN, because the size code sets fonts by id; the patcher stops if it does not.
Ladder, 16 to 60 px in steps of 4:

- Jost: 00 08 01 09 02 10 03 11 12 13 14 15
- Roboto Mono: 04 16 05 17 06 18 07 19 20 21 22 23

## Rules to keep

- Append pictures at the end only: the flag code uses raw picture indexes. Order:
  small plates (0287..0294), small button faces (0295..0300), then the medium and
  large plates and faces.
- Hidden components have `pco == bco` and must sit on a flat area of that colour.
  Keep `tolets*` clear of the flags: the FLAGCODE timers rewrite them, and each
  write paints the box.
- Flag boxes are 72x50, the size of the flag pictures (the generator checks this).
- Rail segments are separated by a 4 px black gap.

## Chrome share

The generator warns when chrome covers more than 30 % of a page. That is a soft
target. Most pages are over it because of the top bar, the elbows and the rail
tabs, i.e. the approved look; it cannot be met without redrawing that geometry.
The share is measured on the small plates; the frame is the same in every tier.

## Regenerate

Needs `~/builds/themes/fonts` (TTF, for the art), `extra-fonts/` (panel fonts), the
base project `~/downloads/nextion/m17-official/src35` (read only) and Python 3.11+
with Pillow. Previews are written per size: `preview-<Page>.png` is small, then
`-medium` and `-large`.

```bash
cd lcars3/tools                             # from the repo root
NX=~/builds/nxvenv/bin/nxwright
RENDER=~/downloads/nextion/render/lcars1v2

python3 lcars_plate_v2_bar.py               # out-lcars-v2/ + lcars_layout_v2.json
python3 apply_v2bar.py                      # src35 copy + layout + fonts -> $RENDER (recreated)
$NX check $RENDER                           # must say 0 errors, 0 warnings
rsync -a --delete $RENDER/ ../source/
cp out-lcars-v2/{plate,preview,blank}-*.png ../previews/

$NX build ../source ../hmi/lcars1-v3.hmi --overwrite --no-lock --no-backup
$NX compile ../source ../tft/lcars1-v3.tft --overwrite
find .. -name '*.bak' -delete
```

`build` locks every page unless `--no-lock` is given. To verify, dump the hmi into
an empty directory; all 10 pages must have `header_16 = 00000000004f2100`:

```bash
D=$(mktemp -d) && $NX dump ../hmi/lcars1-v3.hmi $D/dump
grep -rl 'header_16 = 00000000004f2100' $D/dump/pages | wc -l     # 10
```

The tft must stay under the 32 MB flash of the 3.5" K-series panel (NX4832K035).
`out-lcars-v2/` is git-ignored scratch output and can be deleted at any time; run
the generator again before `apply_v2bar.py`.
