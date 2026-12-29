# fb1 — notes, and the kit it shares with fb2

fb1 is the dark-blue dashboard of the reference picture `ref-fb.jpg`. This file describes the
fields of the host, the pages of fb1, the lights of the top box and the build. fb2 uses the same
code and has its own page notes in `fb2-3.5/tools/notes_fb2.md`. Each size folder has a short note
with its numbers and tight spots.

**Tested on glass:** only the 3.5" panel (NX4832K035), and only the version before the rework of
December 2026. The rework was written without running it; see `FB-REWORK-REPORT.md`. The size folders
are drafts until somebody has built them.

## Files

| File | What it does |
|---|---|
| `size_cfg.py` | the screen of the folder: model, canvas, flags, font scale, name of the output |
| `fb_plate.py` | kit: geometry, palette, lettering, icons, lights, RSSI bar, font fitting, checks, previews |
| `fb_plate_all.py` | the ten pages of fb1; texts of the host, footers, Info and splash, also for fb2 |
| `panel_font.py` | reads the panel's `.zi` fonts, so that text is measured and drawn as on the glass |
| `apply_fb2.py` | patcher for both themes: base project src35 + layout = our project |
| `flag_table.py` | corrections for the flag table of the base, used by the patcher |
| `build.py` | runs generator and patcher for its folder; the same file in every fb1 folder |
| `inventory_all.json` | every component of src35 with its place; the generator checks against it |
| `ref-fb.jpg` | the reference picture |
| `fb_all_layout.json`, `fields.md`, `out/`, `../previews/` | written by the build |

`fb1-<size>/tools/` holds only `size_cfg.py`, `build.py` and notes. There is one generator.

## Build

Needed: Python 3.11 or later with Pillow, the base project `~/downloads/nextion/m17-official/src35`
(read only), `~/builds/themes/fonts/Jost.ttf`, and in this repository `fb1/source/pictures` and
`LCARS-Ultra*/source/fonts`. For another folder, change `D`:

```bash
NX=~/builds/nxvenv/bin/nxwright
D=fb1; R=~/downloads/nextion/render/$D
python3 $D/tools/build.py           # exit code 0 and "checks: OK"; writes $R and $D/previews
$NX check $R                        # 0 errors, 0 warnings
mkdir -p $D/source $D/hmi $D/tft
rsync -a --delete $R/ $D/source/
$NX build $D/source $D/hmi/$D.hmi --overwrite --no-lock --no-backup
$NX compile $D/source $D/tft/$D.tft --overwrite
```

`python3 fb1/tools/fb_plate_all.py` alone makes plates and previews of the 3.5" build and leaves
the project alone. The output depends only on the files listed above. `previews/` also has six moments
of the animation for each page (`preview-anim-<Page>.png`) and one lap as a GIF. They come from
`at_tick()`, which draws a page at any tick.

A `WARN` line names the page and the component. Usual cures: a text does not fit → make its box
wider or shorten the text in `HOME_WORST` and its neighbours if the host cannot send it; the plate
is not flat under a component → move one of them; lettering is squeezed → give it a larger `max_w`.

## What the host sends

MMDVMHost and WPSD's NextionDriver write to these components, with `ScreenLayout=3`. The names
belong to the host: do not rename them, and do not reorder the pages.

| Page | Fields |
|---|---|
| MMDVM | `t0` call/ID · `t1` status · `t2` date and time · `t3` IP address, sometimes as `wlan0:192.168.x.x` · `t4` owner's call · `t5` owner's DMR ID · `t20` CPU temperature with unit · `t21` CPU clock · `t22` load average · `t23` disk free · `t30` RX, `t32` TX frequency · `t31` location |
| DStar | `t0` caller, `N MY1/MY2` · `t1` UR · `t2` `via <reflector>` · `t3` RSSI · `t4` BER |
| DMR | `t0`, `t2` caller of slot 1, 2 · `t1`, `t3` destination, `TG<n>`, or only the number for a private call · `t4`, `t5` RSSI · `t6`, `t7` BER · **`t9` alias of slot 1, `t8` of slot 2** · `t10`, `t11` talkgroup names |
| YSF | `t0` caller · `t1` `DG-ID <n>` · `t2` origin, `at <call>` · `t3` RSSI · `t4` BER |
| P25, NXDN, M17 | `t0` caller · `t1` destination · `t2` RSSI · `t3` BER; there is no `t4` |
| POCSAG | `t0` `RIC: <n>` · `t1` message, up to 200 characters |
| Info, WPSD | nothing |

A caller begins with `N ` (network) or `R ` (RF); on DMR the slot number stands before that.
The six voice pages also have a flag (`p1`, on DMR `p2` for slot 2) and a country (`t200`, `t202`).
They are filled by the flag code of the base project on the panel itself, from the call.

`HOST` in `fb_plate.py` is this table as code: the generator warns when a field has no visible
component, or when a page shows a field that the host does not send.

## Pages of fb1

`fields.md` has the box, the font and the room of every field.

- **MMDVM.** Top box: call `t4`, clock `t2`. RX panel: status `t1`, frequency `t30`. TX panel: DMR ID
  `t5`, call and ID `t0`, frequency `t32`. STATUS in two columns: LOCATION `t31`, IP `t3`, LOAD AVG
  `t22`; CPU TEMP `t20`, CPU CLOCK `t21`, DISK FREE `t23`. Buttons `b0` Power Off, `b1` Restart, `b2`
  Info.
- **DStar.** MY CALL `t0` with country and flag; Route: UR `t1`, VIA `t2`; Signal: RSSI `t3`, BER `t4`.
- **YSF.** SOURCE `t0`; Route: DEST `t1`, ORIGIN `t2`; RSSI `t3`, BER `t4`.
- **P25, NXDN, M17.** SOURCE `t0`; Destination: DEST `t1` and a grey line about the mode; RSSI
  `t2`, BER `t3`.
- **DMR.** One card per time slot: country, flag, caller, alias, DEST, talkgroup name, RSSI, BER.
- **Footer of the voice pages.** RSSI as a segmented bar, on DMR one for each slot.
- **POCSAG.** `t0` in the green frame, `t1` in the Message panel, wrapped.
- **Info.** About, buttons, credits; the first of them is "fb1 design by K9POP". `b0` goes home.
- **WPSD.** Boot page. The base's fade-in of about 3 s stays; the lights start after it.

**The owner's DMR ID.** `t0` and `t5` show it on MMDVM, because every field of the host should be
on the screen. If it should not be: `SHOW_OWNER_ID = False` in `fb_plate.py` takes it off both
themes. `t4` still shows the call.

### Drawn, not received

The WiFi and WPSD marks with their green dots, the small signal glyph in the frames, `MODE ACTIVE`,
the modes in the tiles, the progress bar of the boot page and the grey line about P25, NXDN and M17.
(The segmented RSSI bar in the footer is real, see below.) The host sends
no WiFi state, no uptime, no list of last heard stations and no list of enabled modes, so the
parts of the reference picture that show those are left out.

## The lights of the top box

The top box has a thin frame. A blue and a red light run round it clockwise, half a lap apart; each
is five cells long and fades out behind. The design under it is not moved.

- One timer per page, `fxtimer`, every 200 ms: 5 steps a second (`FX_MS`). A lap has 88 steps, 17.6 s;
  on the boot page the box round the logo has 48, 9.6 s.
- One picture, `pic-anim.png`, the last in the list (296): the two lights as they lie on each edge,
  and below them the RSSI bar, lit and dark.
- A step copies 2 to 6 pieces of it to the screen with `xpic`, together 288 px on the 3.5" build.
  Every light has a resting cell behind its tail, which puts the frame back. Nothing else is redrawn.
- `fxs0` in `program.nx` counts the steps. It is global, so the lights go on where they were when the
  page changes.
- No component lies on the frame; the generator checks that, and it plays the loop twice to see that
  no trace is left.

To switch the lights off: `en = 0` for `fxtimer` in `apply_fb2.py`, or a longer `FX_MS`. Without the
timer the RSSI bar stands still as well.

## The RSSI bar

22 segments in the footer of the voice pages, green to orange, dark grey where they are off. The plate
shows the bar dark. `fxtimer` compares the RSSI text with the last one (`rssi3` and the like, string
variables of the page). When it has changed, the first digit is taken out of `-78dBm`, or the first two if it
begins with 1, and two `xpic` paint the lit part and the dark rest. `METER` in `fb_plate.py` says how many
segments are lit: 22 down to -4x dBm, then 20, 17, 14, 11, 8 for -5x to -9x, 5, 3 and 1 below. Without a text,
as on network calls, the bar is dark.

The text field with the number stays where it was; the bar is only a second view of it.

## Rules and traps

- **Plate under text.** A text component paints its whole box in `bco`. The plate under it must be
  flat in exactly that colour, so component colours are exact RGB565 values. Checked pixel by pixel.
- **Fonts.** A `.zi` font of 24 px has room for ascenders and descenders in the 24 px; its letters are 25
  to 30 % smaller than the TTF at 24. Fits are measured with the `.zi` files. `font-00` to `07` are the
  bold ones of the base, 16, 24, 32 and 40 px; the others are thinner. `fit()` takes a bold one unless a
  thinner font that is more than a third bigger fits as well. `font-00` to `07` have no degree sign, so
  `t20` never uses them.
- **Picture list.** The flag code uses raw numbers. Replace pictures in place or add at the end.
  Now: 0287 blank flag, 0288 to 0295 plates, 0296 lights and RSSI bar.
- **Picture 287.** For one callsign the flag code shows picture 287, which src35 does not have. The
  first picture we add gets that number. It must be a blank flag: it used to be the plate of the DMR
  page, which was then drawn over the screen from the flag's place.
- **Flag code.** It searched some 2,400 lines every 400 ms, and left flag and country of the last
  caller standing when it did not know a prefix. The patcher makes it run only when the caller
  changes, and clears both first.
- **The flag table** of the base has about 600 prefixes, and about a sixth of them were wrong: flags of other
  countries, pictures that do not exist, "Not Available" although the flag is in the set, old and
  misspelled names. Some 57 prefixes were missing. `flag_table.py` has the right ones, and `fix_flags()`
  in the patcher compares every entry with it. Special-event prefixes are still missing, and for some
  countries the set has no flag; the box then stays empty or says "Not Available".
- **DMR.** `t8` to `t11` do not exist in src35, and `DMR.load` empties only `t0` to `t7`. The patcher adds
  both. `t9` belongs to slot 1, `t8` to slot 2.
- **M17.** The logo is `p2`, not `p0`. The flag is `p1` as elsewhere.
- **Captions of src35** that were wrong: MY for `t1` and UR for `t2` on DStar (they are UR and VIA), SRC
  for `t1` on M17 (it is the destination).
- **MMDVM fields are global** (`vscope = 1`). The host sends most of them once; as local fields they
  were empty after a visit to Info.
- **Hidden components.** `tolets0` and `tolets2` are scratch fields of the flag code; `t200` to `t202` on
  MMDVM and `t200`, `t201` on POCSAG are captions that the plate or the host's text replaces. They
  must exist, so they lie in the footer, 10 px wide, in its colour.
- **Samples.** Previews use N0CALL and 192.168.1.50. A check warns about the designer's callsign anywhere
  but in the credit on Info, and about a missing credit. On the panel
  the flag code answers N0CALL with "Unknown-Fusion Gateway" and no flag; the previews show a flag to
  show its place.
