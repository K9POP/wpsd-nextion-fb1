# Nextion themes for WPSD / MMDVM hotspots — 3.5" themes + Nextion-Matrix-Colors, LCARS Ultra 2.0, fb1 and fb2 for 2.4"–7.0"

Eight complete themes for the Nextion display of a **WPSD (MMDVM) hotspot**, all
built on WPSD's 10-page Nextion contract
(`MMDVM, DStar, DMR, YSF, P25, NXDN, POCSAG, M17, Info, WPSD`) for a
**480×320 Nextion NX4832K035** (3.5" K-series, 90° rotation).
Every theme supports every mode WPSD offers (DMR, D-STAR, YSF, P25, NXDN,
POCSAG, M17 + Info + boot splash).

> A newer theme with its own repo: **[Nextion-Neon-Ultra](https://github.com/K9POP/Nextion-Neon-Ultra)**
> (2.4"–7.0", host helper for touch link/unlink, last callers, map).

## Pick your screen size (Nextion-Matrix-Colors family)

The Matrix Colours theme (3 buttons: `> SIZE` | `> COLOR` | `> INFO`) is built for every
Nextion **K-series (Enhanced)** size used on MMDVM hotspots — one folder per panel:

| Screen | Model | Landscape px | Folder | TFT | HMI |
|---|---|---|---|---|---|
| 2.4" | NX3224K024 | 320×240 | `Nextion-Matrix-Colors-2.4/` | `tft/matrix-colors-2.4.tft` | `hmi/matrix-colors-2.4.hmi` |
| 2.8" | NX3224K028 | 320×240 | `Nextion-Matrix-Colors-2.8/` | `tft/matrix-colors-2.8.tft` | `hmi/matrix-colors-2.8.hmi` |
| 3.2" | NX4024K032 | 400×240 | `Nextion-Matrix-Colors-3.2/` | `tft/matrix-colors-3.2.tft` | `hmi/matrix-colors-3.2.hmi` |
| 3.5" | NX4832K035 | 480×320 | `Nextion-Matrix-Colors/` | `tft/matrix-colors.tft` | `hmi/matrix-colors.hmi` |
| 4.3" | NX4827K043 | 480×272 | `Nextion-Matrix-Colors-4.3/` | `tft/matrix-colors-4.3.tft` | `hmi/matrix-colors-4.3.hmi` |
| 5.0" | NX8048K050 | 800×480 | `Nextion-Matrix-Colors-5.0/` | `tft/matrix-colors-5.0.tft` | `hmi/matrix-colors-5.0.hmi` |
| 7.0" | NX8048K070 | 800×480 | `Nextion-Matrix-Colors-7.0/` | `tft/matrix-colors-7.0.tft` | `hmi/matrix-colors-7.0.hmi` |

Palettes: 8 on 3.5"/4.3" (green, amber, white, red, yellow, purple, pink, teal), 4 on the
smaller-flash panels (green, amber, white, red — 16 MB / 800×480 picture budgets).

**Only the 3.5" build has been flashed and tested on a real panel so far.** The other sizes
pass `nxwright check` (0 errors / 0 warnings) and compile, but have not been run on glass —
please report how they look. Basic T-series (4 MB flash) and Edge / Intelligent panels are not
supported (no room for the rain pictures / different rendering).

## Pick your screen size (LCARS Ultra 2.0 family)

**LCARS Ultra 2.0** is the December 2026 revision of the theme: the arrangement of LCARS 3 with
the LCARS Ultra animations. It is built for every Nextion **K-series (Enhanced)** size used on
MMDVM hotspots — one folder per panel (folder and file names carry no version number):

| Screen | Model | Landscape px | Folder | TFT | HMI | Tested on real glass? |
|---|---|---|---|---|---|---|
| 2.4" | NX3224K024 | 320×240 | `LCARS-Ultra-2.4/` | `tft/lcars-ultra-2.4.tft` | `hmi/lcars-ultra-2.4.hmi` | **no — untested** |
| 2.8" | NX3224K028 | 320×240 | `LCARS-Ultra-2.8/` | `tft/lcars-ultra-2.8.tft` | `hmi/lcars-ultra-2.8.hmi` | **no — untested** |
| 3.2" | NX4024K032 | 400×240 | `LCARS-Ultra-3.2/` | `tft/lcars-ultra-3.2.tft` | `hmi/lcars-ultra-3.2.hmi` | **no — untested** |
| 3.5" | NX4832K035 | 480×320 | `LCARS-Ultra-3.5/` | `tft/lcars-ultra-3.5.tft` | `hmi/lcars-ultra-3.5.hmi` | **yes** — flashed and checked on a NX4832K035_011R |
| 4.3" | NX4827K043 | 480×272 | `LCARS-Ultra-4.3/` | `tft/lcars-ultra-4.3.tft` | `hmi/lcars-ultra-4.3.hmi` | **no — untested** |
| 5.0" | NX8048K050 | 800×480 | `LCARS-Ultra-5.0/` | `tft/lcars-ultra-5.0.tft` | `hmi/lcars-ultra-5.0.hmi` | **no — untested** |
| 7.0" | NX8048K070 | 800×480 | `LCARS-Ultra-7.0/` | `tft/lcars-ultra-7.0.tft` | `hmi/lcars-ultra-7.0.hmi` | **no — untested** |

> **We only own a 3.5" panel (NX4832K035) to test with, so we cannot confirm what LCARS
> Ultra 2.0 looks like on any other screen size.** Only the 3.5" build has been flashed and
> checked on a real display. The 2.4", 2.8", 3.2", 4.3", 5.0" and 7.0" folders are the same
> design scaled per canvas (same tools, one `tools/size_cfg.py` each: model, canvas,
> flag size, tier steps): they pass `nxwright check` (0 errors / 0 warnings) and compile to an unlocked
> hmi, and the images in `previews/` show what they are meant to look like — but nobody has
> seen them on a real screen yet. Treat them as untested and please report how they look. On
> 2.4", 2.8", 3.2" and 4.3" some fields start one font smaller in the small SIZE tier, so that
> medium and large still have room to grow; if the text is too small, press `SIZE`.

## Pick your screen size (fb1 and fb2)

The dark-blue dashboards fb1 and fb2 have one folder per Nextion **K-series (Enhanced)** size and
theme. The files in them are named like the folder, for example `fb1-2.4/tft/fb1-2.4.tft` and
`fb1-2.4/hmi/fb1-2.4.hmi`:

| Screen | Model | Landscape px | fb1 | fb2 | Tested on real glass? |
|---|---|---|---|---|---|
| 2.4" | NX3224K024 | 320×240 | `fb1-2.4/` | `fb2-2.4/` | **no — untested** |
| 2.8" | NX3224K028 | 320×240 | `fb1-2.8/` | `fb2-2.8/` | **no — untested** |
| 3.2" | NX4024K032 | 400×240 | `fb1-3.2/` | `fb2-3.2/` | **no — untested** |
| 3.5" | NX4832K035 | 480×320 | `fb1/` | `fb2-3.5/` | fb2-3.5: **yes** — reworked fb2 flashed 2026-12-28 on a NX4832K035_011R; fb1: only the version before the December 2026 rework |
| 4.3" | NX4827K043 | 480×272 | `fb1-4.3/` | `fb2-4.3/` | **no — untested** |
| 5.0" | NX8048K050 | 800×480 | `fb1-5.0/` | `fb2-5.0/` | **no — untested** |
| 7.0" | NX8048K070 | 800×480 | `fb1-7.0/` | `fb2-7.0/` | **no — untested** |

> **We only own a 3.5" panel (NX4832K035) to test with, so we cannot confirm what fb1 and fb2
> look like on any other screen size.** Only the 3.5" build has ever been on a real display. The
> other folders are the same design scaled per canvas (same code, one `tools/size_cfg.py` each:
> model, canvas, flag size, font scale). Nobody has seen them on a real screen yet. Treat them as
> untested and please report how they look. On the small screens a few captions are left out; no
> field of the host is. Each folder's `tools/notes_fb1.md` or `notes_fb2.md` has the details.

**State of the December 2026 rework:** built for the 3.5" themes and for all six other sizes.
`fb1/` and `fb2-3.5/` hold the reworked `source/`, `hmi/` (10 pages, unlocked) and `tft/` plus fresh
`previews/` (per page, contact sheet, animation strips and `preview-anim.gif`); each size folder
holds `tools/`, `source/`, `hmi/`, `tft/` and `previews/`. Every build passes `python3
<folder>/tools/build.py` (`checks: OK`) and `nxwright check` (0 errors, 0 warnings).

## Supported display — read this first

The **3.5" themes** (fb1, fb2, lcars1–3, LCARS Ultra 2.0, Nextion-Matrix) are built, flashed and tested on
**exactly one panel** (on fb1: the version before the December 2026 rework; on fb2: the reworked
fb2-3.5 build, flashed 2026-12-28):

- **Nextion NX4832K035** — 3.5 inch, 480×320, Enhanced / "K" series (tested
  unit: NX4832K035_011R), rotation 90°. Firmware base: NX4832K035 1.68.2
  `.tft` format (nxwright).

The **Nextion-Matrix-Colors** family is built per K-series model — see the size table above
(2.4"–7.0"); the **LCARS Ultra 2.0**, **fb1** and **fb2** families have the same per-size folders
(`LCARS-Ultra-<size>/`, `fb1-<size>/`, `fb2-<size>/`).
Each folder is for its own model only; a `.tft` compiled for one model is refused
by another.

**The 3.5" themes (and any theme at a different size) are not compatible with other Nextion
models:**

- **different size/resolution** (2.8" NX3224K028, 4.3" NX4827K043, 5"
  NX8048K050, …) — the layout is 480×320 and will not fit.
- **same size, different series** — e.g. **NX4832T035** ("T" series) or
  NX4832F035: Nextion firmware is model-specific. The compiled `.tft` is made
  for `NX4832K035`; the uploader/panel refuses another model. `nxwright upload
  --find` prints the panel's real model and refuses a TFT built for a different
  one.
- The `.hmi` / `source/` projects are plain nxwright text and can be retargeted
  with `nxwright device --screen <model>`, but only NX4832K035 has been built
  and tested here (font metrics, colours and pixel conversion will likely need
  re-tuning on another panel).

| Theme | Folder | Look | Screenshot |
|---|---|---|---|
| **fb1** | `fb1/` (3.5") + `-2.4/ -2.8/ -3.2/ -4.3/ -5.0/ -7.0/` | Dark-blue "modern" dashboard: RX/TX panels, 7-mode tile strip, STATUS panel (location, IP, CPU temperature and clock, load average, free disk space), POWER/RESTART/INFO buttons. Shows every field the host sends; the voice pages also show RSSI as a segmented bar. A small blue and a small red light run round the top box. Info credit: "fb1 design by K9POP". | `fb1/previews/preview-all.png` |
| **LCARS 1** | `lcars1/` | First LCARS pass: 44 px rail + elbow header, 7-mode tiles, per-mode pages. | `lcars1/previews/preview-all.png` |
| **LCARS 2** | `lcars2/` | LCARS v2 (rewritten after a blind-evaluation rubric review): two facing panels, rounded rail terminals, RSSI/BER readouts cut into the bars, official LCARS palette (neon-carrot / golden-tanoi / lilac / anakiwa …). Ships `blank-all.png` — the textless plates used for the structural check. | `lcars2/previews/preview-all.png` |
| **fb2** | `fb2-3.5/` (3.5") + `-2.4/ -2.8/ -3.2/ -4.3/ -5.0/ -7.0/` | "Digital Hotspot" variant of fb1: large RX/TX frequencies, aligned 7-mode tile grid, SYSTEM STATUS with icons, status strip below the panels, MODE band and yellow callsigns on the mode pages. The same fields, RSSI bar and lights as fb1. Info credit: "fb2 design by K9POP". | `fb2-3.5/previews/preview-all.png` |
| **LCARS 3** | `lcars3/` | LCARS 2 body + LCARS 1 top bar: full-width header on every page (orange elbow → black mode title → gold live-clock segment → peach bar → tan capsule); v1 colours in the v2 palette. Bottom row is touch-responsive LCARS capsule buttons (pale-canary press face via `pic2`): `POWER` / `RESTART` / `INFO` / `SIZE`. `SIZE` cycles three text sizes — small (default) / medium / large — stored in the panel (EEPROM). Previews for all three tiers (`preview-all.png`, `-medium.png`, `-large.png`) plus `preview-MMDVM-pressed.png`. | `lcars3/previews/preview-all.png` |
| **LCARS Ultra 2.0** | `LCARS-Ultra-3.5/` (3.5") + `-2.4/ -2.8/ -3.2/ -4.3/ -5.0/ -7.0/` | The arrangement of LCARS 3 with stricter LCARS shapes: flat colour on black, 4 px gaps, tall condensed lettering, the classic palette. Every page has a full-width top bar with the page name in its orange elbow (on MMDVM the live clock is in the gold block). MMDVM: owner call and ID big in gold, status and data cascade below; RX and TX in windows cut into the closing bar; the seven modes as a horizontal row; `QTH` and `IP` as rail tabs with their values beside them; temperature, CPU, load and disk on the right; `POWER` / `COMMS` / `INFO` / `SIZE` pills along the bottom (canary press face). The mode pages have RSSI and BER windows and rail tabs for the route; DMR shows TS1 above TS2. Animated: data cascade, mode pointer, blinking indicators, idle channel scanner, boot bar. On the six voice pages the bottom **INCOMING TRANSMISSION** panel (LCARS-framed, purple COMM idle → light blue on air) plays the gif art while a station transmits and shows the mode (DMR TS1/TS2, D-STAR, …) and RF / NETWORK (host `R`/`N` prefix). `SIZE` cycles three text tiers — small (default) / medium / large (EEPROM 1012). `COMMS` opens the Comms page: four recent-caller rows — call, age, mode + target (reflector / room / talkgroup + name), country flag and state — shown only when your host feeds the page (the Neon Ultra helper pushes it from the WPSD last-heard list; without a host feed the page stays empty), the hotspot owner's own call left out. Info credit: "LCARS Ultra design by K9POP". The 3.5" folder is now called `LCARS-Ultra-3.5` (it was `LCARS-Ultra`). **Only the 3.5" build has been tested on real glass — the 2.4"–7.0" size folders are untested (see the LCARS Ultra 2.0 size table above).** | `LCARS-Ultra-3.5/previews/preview-all.png` |
| **Nextion-Matrix** | `Nextion-Matrix/` | Matrix digital rain: black + terminal green, Share Tech Mono, border-only boxes with the rain (480×1600 cycling picture, `tmRain` timer) falling through them, callsigns seeded into the rain pool, real-colour country flags. Single green palette; palette table left ready for a future colour switch. | `Nextion-Matrix/previews/preview-all.png` |
| **Nextion-Matrix-Colors** | `Nextion-Matrix-Colors/` (3.5") + `-2.4/ -2.8/ -3.2/ -4.3/ -5.0/ -7.0/` | Nextion-Matrix with live colour switching and text-size tiers: the MMDVM `> SIZE` button cycles small / medium / large text (the rain glyphs scale with it), `> COLOR` cycles the palettes (8 on 3.5"/4.3", 4 on 2.4/2.8/3.2/5.0/7.0) across every page and is stored in the panel; no RESTART button, denser call-sign rain plus live caller lanes (24 h from last TX / keyed up), Info credit, no black boxes. | `Nextion-Matrix-Colors/previews/preview-all.png` |

Each theme folder contains:

```
<theme>/tft/      compiled .tft — flash this
<theme>/hmi/      .hmi project (Nextion Editor can open it)
<theme>/source/   nxwright source folder (open text project — rebuild with no Windows)
<theme>/tools/    generator scripts + layout JSON that produced the artwork/layout
<theme>/previews/ 480x320 previews (sample values) and blank plates
```

## What the pages show (common to the themes)

| Page | Content |
|---|---|
| **MMDVM** (idle dashboard) | RX/TX status + frequencies, callsign, mode tiles, LOCATION, IP, CPU TEMP — see the theme's notes for the exact fields. |
| **DMR** | TS1 / TS2 cards: source call + talker alias, talkgroup + TG name, RSSI, BER, country flag + name (PD0DIB flag-code tables). |
| **D-STAR** | MY call, UR, VIA reflector, RSSI, BER, flag/name. |
| **YSF** | Source, DG-ID, origin ("at …"), RSSI, BER, flag/name. |
| **P25 / NXDN / M17** | Source, destination, RSSI, BER, flag/name. |
| **POCSAG** | RIC + word-wrapped message box (200 chars). |
| **Info** | Static about / how-to / mode list / credits + HOME button. |
| **WPSD** | Boot splash (startup dim ramp preserved). |

In `fb1` and `fb2` the idle page shows every field the host sends for it: also CPU
clock, load average, free disk space and **your DMR ID**. To keep the ID off the
screen, set `SHOW_OWNER_ID = False` in `fb1/tools/fb_plate.py` and rebuild.

## Requirements

- WPSD with the **M17-capable 10-page Nextion contract** (page order 0 MMDVM,
  1 DStar, 2 DMR, 3 YSF, 4 P25, 5 NXDN, 6 POCSAG, 7 M17, Info, WPSD) — the
  same contract as WPSD's official src35 skin.
- Nextion **NX4832K035** (480×320, K-series, 90°).
- `/etc/mmdvmhost`:
  - `[Nextion] ScreenLayout=3` (sends the extra fields: t4 owner call, t5 DMR
    ID, t30/t32 frequencies, t20 temperature, t31 location, t3 IP)
  - `[Nextion] DisplayTempInFahrenheit=1` → temperature in °F (optional;
    MMDVMHost and NextionDriver both honour it)
  - `[NextionDriver] Enable=1` (WPSD default) — provides the t3 / t20 extras
- No SD card in the display while flashing over serial.

## Flash a theme

**A. USB-TTL + nxwright** (tested: NX4832K035_011R, FT232R `/dev/ttyUSB0`, 115200)

```bash
# Wiring (crossed): display TX -> adapter RXD, display RX -> adapter TXD,
# 5V -> VCC (5 V only, never 3V3), GND -> GND, RTS/CTS unconnected.
# Unplug the display from the MMDVM hat first; remove any SD card.
nxwright upload --find --port /dev/ttyUSB0 fb1/tft/fb1.tft   # handshake, prints the model
nxwright upload --yes  --port /dev/ttyUSB0 fb1/tft/fb1.tft   # ~20 min at 115200
```

Theme TFTs: `fb1/tft/fb1.tft`, `fb2-3.5/tft/fb2-3.5.tft` and per size `fb1-{2.4,2.8,3.2,4.3,5.0,7.0}/tft/fb1-<size>.tft`, `fb2-{2.4,2.8,3.2,4.3,5.0,7.0}/tft/fb2-<size>.tft`, `lcars1/tft/lcars1-v1.tft`, `lcars2/tft/lcars1-v2.tft`, `lcars3/tft/lcars1-v3.tft`, `LCARS-Ultra-3.5/tft/lcars-ultra-3.5.tft`, the per-size LCARS Ultra 2.0 family `LCARS-Ultra-{2.4,2.8,3.2,4.3,5.0,7.0}/tft/lcars-ultra-<size>.tft`, `Nextion-Matrix/tft/matrix.tft`, `Nextion-Matrix-Colors/tft/matrix-colors.tft`, and per size `Nextion-Matrix-Colors-{2.4,2.8,3.2,4.3,5.0,7.0}/tft/matrix-colors-<size>.tft`.

**B. SD card** — copy the `.tft` to a FAT32 microSD as `nx4832k035.tft`
(exactly one .tft on the card), insert, power-cycle. (The serial route is the tested one here; the SD route failed on the author's panel — try the SD
card first anyway: it is simpler, and the Neon Ultra notes call it the easiest way for the same
panel.)

**C. Nextion Editor (Windows)** — open `<theme>/hmi/*.hmi`, compile, upload.
The shipped `.hmi` files have **no locked pages**, so every page/component can be
selected and edited. Need to change the font binaries or copy the Editor's
`ebm`/`zi` files? Everything in `source/` is plain text; `nxwright build
<theme>/source out.hmi --overwrite --no-lock` rebuilds it.

If you have an older copy of a `.hmi` from this repo and see a padlock over the
canvas: that page is locked. Click the page in the **Page** pane (right side),
then click **Unlock** on the toolbar (or right-click the page → Unlock). No
password is set. (It was `nxwright build`'s default to lock pages; the repo
HMIs are now built with `--no-lock`.)

## Rebuild from source

`<theme>/source/` is an [nxwright](https://github.com/nixiewright/nxwright) source folder:

```bash
nxwright compile <theme>/source out.tft --overwrite
```

`<theme>/tools/` reproduces the plates + layout from code:

- **fb1**: `build.py` runs `fb_plate_all.py` (all 10 plates + layout JSON + previews, on the
  kit in `fb_plate.py`) → `apply_fb2.py` (applies the layout to a fresh copy of the WPSD src35
  project). For another size run `fb1-<size>/tools/build.py`: the same code with the
  `size_cfg.py` of that folder.
- **lcars1**: `lcars_plate.py` → `lcars_layout.json` → `apply_lcars.py`.
- **lcars2**: `lcars_plate_v2.py` → `lcars_layout_v2.json` → `apply_lcars_v2.py`.
- **fb2**: `build.py` runs `fb2_plate.py` → `fb2_layout.json` → the patcher of fb1; per size
  `fb2-<size>/tools/build.py`. It needs the kit in `fb1/tools/`.
- **lcars3**: `lcars_plate_v2_bar.py` → `lcars_layout_v2.json` → `apply_v2bar.py`; the 16 extra fonts for the SIZE tiers are in `lcars3/tools/extra-fonts/` (copied into the project and added to `app.toml` by `apply_v2bar.py`).
- **LCARS Ultra 2.0**: `lcars_plate_v2_bar.py` → `lcars_layout_v2.json` → `apply_v2bar.py`; its helpers are `lcars_kit.py` + `panel_font.py`, fonts in `extra-fonts/`, the incoming-transmission gif in `assets/incoming/` — notes in `LCARS-Ultra-3.5/tools/notes_lcars-ultra.md`.
- **Nextion-Matrix**: `gen_matrix.py` (one generator: `base-src35/` → `source/` + `previews/`; palette table, `CALLSIGNS`, `RAIN_TIM`/`RAIN_STEP` at the top) — notes in `tools/notes_matrix.md`, font metrics in `tools/font-metrics.txt`.
- **Nextion-Matrix-Colors**: the same generator with the 8 colour THEMES + live caller lanes + the bigger type — notes in `tools/notes_matrix-colors.md`.
- **Nextion-Matrix-Colors-<size>**: one generator per layout family (`tools/gen_matrix.py`: `base-src*` → `source/` + `previews/`), notes in `tools/notes_*.md`.

Paths at the top of the apply scripts point at the author's local WPSD src35
copy (`~/downloads/nextion/m17-official/src35`) — point them at your own.
Per-theme notes (field map, traps, live vs decoration): `fb1/tools/fb_notes.md`,
`fb2-3.5/tools/notes_fb2.md` and per size `fb1-<size>/tools/notes_fb1.md`, `fb2-<size>/tools/notes_fb2.md`, `lcars1/tools/notes.md`, `lcars2/tools/notes_v2.md`,
`lcars3/tools/notes_v3.md`, `LCARS-Ultra-3.5/tools/notes_lcars-ultra.md`, `Nextion-Matrix/tools/notes_matrix.md`, `Nextion-Matrix-Colors/tools/notes_matrix-colors.md`, and per size `Nextion-Matrix-Colors-<size>/tools/notes_*.md`.
`fb1/tools/inventory_all.json` = every component of the base WPSD src35 skin.

## Technical notes

- Page numbers are the MMDVMHost contract — never reorder pages or rename fields.
- Field numbers differ per mode (RSSI/BER sit on different numbers per mode);
  see each theme's notes file and WPSD's `Nextion_Field_Use.md`.
- Pictures: the flag code sets some pictures by raw number, among them 287, the first
  one after those of src35. The themes replace pictures **in place** and append
  their own at the END of the picture list. In fb1 and fb2 these are a blank flag
  (picture-0287), the background plates (0288..0295), and the lights of the top box
  with the RSSI bar (0296).
- Fonts: Jost + RobotoMono `.zi` fonts are shipped in `source/fonts`
  (Nextion-Matrix / -Colors: Share Tech Mono, 12–60 px depending on the panel size).
- Samples/previews use N0CALL, K0DEMO, SP0DEMO and 192.168.1.50 placeholders.
- Folder names are historical: the 3.5" v1 theme is `fb1/` and the 3.5" v2 theme is `fb2-3.5/`
  (the other `fb1-<size>/` and `fb2-<size>/` folders are the per-size copies of each);
  `lcars2/` ships its firmware as `lcars1-v2.tft`, and `lcars3/` as `lcars1-v3.tft`.

## Credits and license

- Base 10-page Nextion skin & field contract: **WPSD** (W0CHP) —
  https://github.com/W0CHP/WPSD — **GPL-3.0** (see `licenses/`).
- Flag/country lookup code (DMR.nx + flag pictures): © 2018–2020 **PD0DIB,
  Rob van Rheenen** — "not for commercial purposes".
- Field contract: **MMDVMHost** by Jonathan Naylor, G4KLX (GPL).
- LCARS themes are a fan-made interpretation of the LCARS style designed by
  Michael Okuda for *Star Trek: The Next Generation*; palette values follow
  published LCARS colour references. Not affiliated with or endorsed by CBS
  Studios / Paramount Pictures.
- Theme artwork (plates, buttons, layouts) in this repo: original, released
  under **GPL-3.0**.
- Amateur radio / hobby use. No warranty; flash at your own risk.
