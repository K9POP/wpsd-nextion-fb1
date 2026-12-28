# FB-REWORK-REPORT: fb1 and fb2, 3.5" design

**State.** The 3.5" design of both themes is finished in the code: all ten pages, every field of the
host, the lights round the top box, a live RSSI bar, the previews, the credit. I wrote files only.
I ran no generator, no `nxwright` and no compile, so nothing below is confirmed by a run of mine.

- **Regenerate before you look.** The pictures in `fb1/previews/` and `fb2/previews/`, both
  `fields.md` and both layout files come from a generator run made *before* my last changes. I used
  those pictures to find what was still wrong. The code written since then has never run.
- **`source/`, `hmi/` and `tft/` of `fb1/` and `fb2/` are still v1.1.**
- **The twelve size folders are drafts** (ADD1). Section 2 is written for the pass that does them.
- **Two questions for the operator** are in section 7.

Changed since that generator run: `fb_plate.py`, `fb_plate_all.py`, `apply_fb2.py`, `flag_table.py`
(new), all in `fb1/tools/`, and `fb2/tools/fb2_plate.py`.

## 1. Info audit: was → now

"Was" is v1.1, as it is in `fb1/source` and `fb2/source`. The field names are those of the host and did
not change.

### MMDVM

| Field | Shows | Was | Now |
|---|---|---|---|
| `t0` | owner's call / DMR ID | missing | fb1: TX panel, yellow. fb2: footer, after "73 de" |
| `t1` | status | shown | shown |
| `t2` | date and time | shown, but cut after 20 characters | up to 24 characters; `12/17/2026 01:45:22 PM` fits |
| `t3` | IP address | shown | also tested with `wlan0:192.168.100.200` |
| `t4` | owner's call | shown, up to 10 characters | large in the top box, up to 12 characters |
| `t5` | owner's DMR ID | missing | fb1: head of the TX panel. fb2: strip above the footer |
| `t20` | CPU temperature | shown in a font without a degree sign | a font that has one |
| `t21` | CPU clock | missing | shown |
| `t22` | load average | missing | shown |
| `t23` | disk free | missing | shown |
| `t30`, `t32` | RX, TX frequency | shown | `439.987500` fits. fb1 cuts the last 0 of `1296.000000`, fb2 shows it |
| `t31` | location | shown; in fb1 over the whole width | 22 characters tested, longer ones are cut at the right. fb1 gave up half the width for the new fields |
| all of them | | empty after a visit to Info | global (`vscope = 1`), so they stay |

`t200` to `t202` are captions of src35 (TX, RX, CPU Temp). The plate draws them now; the components
still exist, hidden.

### Voice pages

| Page | Field | Was | Now |
|---|---|---|---|
| All but DMR | `t0` | caller; in fb2 under a heading that said ON AIR even when nobody was talking | MY CALL on DStar, SOURCE elsewhere |
| DStar | `t1`, `t2` | UR, VIA (src35 had MY, UR) | kept |
| | `t3`, `t4` | RSSI, BER | kept, RSSI also as a bar |
| DMR | `t0`, `t2` | caller of slot 1, 2 | kept |
| | `t1`, `t3` | fb1: caption TG beside a text that says `TG3100` itself | DEST, which is also right for a private call |
| | `t9`, `t8` | alias of slot 1, slot 2 | kept, in larger type: 29 characters fit |
| | `t10`, `t11` | name of the talkgroup | kept, in fb1 in larger type: 22 characters tested, longer names may be cut |
| | `t4`, `t5`; `t6`, `t7` | RSSI; BER | kept, RSSI also as a bar for each slot |
| YSF | `t1` | caption DG-ID beside a text that says `DG-ID 0` itself | DEST |
| | `t2` | ORIGIN | kept |
| | `t3`, `t4` | RSSI, BER | kept, RSSI also as a bar |
| P25, NXDN, M17 | `t1` | DEST (src35 had SRC on M17) | kept |
| | `t2`, `t3` | RSSI, BER | kept, RSSI also as a bar |

`t8` to `t11` do not exist in src35, and its `DMR.load` empties only `t0` to `t7`. The patcher adds both,
as v1.1 did. The M17 logo is `p2`, elsewhere it is `p0`.

**Flag and country** (`p1` with `t200`, on DMR also `p2` with `t202`; `tolets0` and `tolets2` are their
scratch fields) are on all six voice pages. Three faults of the flag code are corrected:

- It searched its table of some 2,400 lines every 400 ms. Now it does so only when the caller changes.
- For a prefix it did not know, flag and country of the last caller stayed. Now they are cleared first.
- For one callsign it draws picture 287, which src35 does not have. In v1.1 that was the plate of the DMR
  page. Now it is a blank flag.

**The flag table itself was wrong in many places.** I looked at all of its pictures, read the whole table of
DStar and parts of the others; the patcher then compares every entry on every page. By my count about 100
of some 600 entries per table are corrected and 57 prefixes added; the patcher prints the real numbers. The
list is `fb1/tools/flag_table.py`. Examples:

- Ukraine (`UT`) and Guernsey (`GU`) pointed at pictures that do not exist.
- Guinea and Guinea-Bissau were swapped, and so were the British and the US Virgin Islands.
- San Marino (`T7`) showed San Andrés, the Dominican Republic (`HI`) showed Dominica.
- Curaçao, Bonaire, St Vincent, Western Sahara and others said "Not Available" though their flags are
  in the set.
- `BM` to `BX` said China and are Taiwan. `L` alone said Luxembourg, also for Norwegian and Argentine
  calls. US calls with `AG` had no entry.
- The USA were called "USA" on two pages and "UNITED STATES" on four. Old and misspelled names are
  corrected too.

### POCSAG, Info, WPSD

| Page | Was | Now |
|---|---|---|
| POCSAG | `t0` RIC, `t1` message of up to 200 characters, wrapped | kept. `t0` says "RIC:" itself, so it has no caption |
| Info | no fields | no fields; text kept, credit added (section 6) |
| WPSD | no fields; said "Pi-Star" | says WPSD; the fade-in of the base stays |

### Drawn, not received

The WiFi and WPSD marks, the small signal glyph, MODE ACTIVE, the mode tiles, the grey line about P25,
NXDN and M17, and the progress bar of the boot page. In fb2 the dots under the tiles of the home page
were green, as if the modes were switched on. The host does not send that, so they now have the colour
of their mode.

## 2. Screen sizes: notes for the size pass

There is **one generator**. Each folder has its own `size_cfg.py`; `build.py` and the notes are the only
other files in it, and there is nothing to fork. The twelve folders `fb1-*` and `fb2-*` hold drafts from my
first run. They have never been generated, and the numbers in their notes are older than the last changes
of the 3.5" design. Verify or redo them.

### What `size_cfg.py` must contain

| Folder | `MODEL` | `ROTATION` | `DW, DH` | `FLAG` | `FONT_SCALE, FONT_ROUND` | `MIN_CAP` | `FONTS` |
|---|---|---|---|---|---|---|---|
| `-2.4` | NX3224K024 | 90 | 320, 240 | 48, 33 | 0.75, 2 | 6 | LCARS-Ultra-2.4 |
| `-2.8` | NX3224K028 | 90 | 320, 240 | 48, 33 | 0.75, 2 | 6 | LCARS-Ultra-2.8 |
| `-3.2` | NX4024K032 | 90 | 400, 240 | 54, 38 | 0.75, 2 | 6 | LCARS-Ultra-3.2 |
| 3.5" | NX4832K035 | 90 | 480, 320 | 72, 50 | 1, 0 | 0 | LCARS-Ultra |
| `-4.3` | NX4827K043 | 0 | 480, 272 | 61, 43 | 0.85, 2 | 5.5 | LCARS-Ultra-4.3 |
| `-5.0` | NX8048K050 | 0 | 800, 480 | 108, 75 | 1.5, 0 | 0 | LCARS-Ultra-5.0 |
| `-7.0` | NX8048K070 | 0 | 800, 480 | 108, 75 | 1.5, 0 | 0 | LCARS-Ultra-7.0 |

- `RENDER` is the name of the folder, for example `fb1-2.4`. It names the project in
  `~/downloads/nextion/render/`, and its first three letters go into the credit on Info.
- `FONTS` is the folder whose `source/fonts/` holds the `.zi` files of that screen.
- `FONT_SCALE` and `FONT_ROUND` give the biggest font: height in the design × scale + round.
- `MIN_CAP` is the smallest capital height of drawn lettering in pixels. Smaller text is enlarged to
  it, or left out if it is marked `opt=True`.

**Check two model names first.** The brief and the README say K028 for 2.8" and K070 for 7.0". The
LCARS-Ultra and Matrix-Colors folders of those sizes declare NX3224K024 and NX8048K050. If `nxwright` does
not know K028 or K070, change `MODEL`.

### What scales, what is fixed

Pages are written in design units, the pixels of the 3.5" screen.

| | 320x240 | 400x240 | 480x272 | 480x320 | 800x480 |
|---|---|---|---|---|---|
| Positions, x and y | × 0.667, × 0.75 | × 0.833, × 0.75 | × 1, × 0.85 | × 1, × 1 | × 1.667, × 1.5 |
| Lettering, icons, lines (`K`) | × 0.667 | × 0.75 | × 0.85 | × 1 | × 1.5 |
| Top box | 320x32 | 400x32 | 480x36 | 480x44 | 800x66 |
| Its frame; cell of a light | 2; 8 or 7 | 2; 10 or 7 | 2; 12 or 8 | 2; 12 or 10 | 3; 20 or 15 |
| RSSI bar, width x height | 88x11 | 110x11 | 154x12 | 154x14 | 242x21 |
| Picture for lights and bar | 88x72 | 110x72 | 154x80 | 154x98 | 242x146 |
| Buttons | 24x27 | 30x27 | 36x30 | 36x36 | 60x54 |

Fixed on every screen: names, types and `txt_maxl` of the components, the texts, the colours, 88 steps for
a lap of the lights (48 on the boot page), 200 ms for a step, the 22 segments of the RSSI bar, picture
numbers 287 to 296.

The panel fonts come in steps. A text gets the biggest font that fits; a font of the base project
(16, 24, 32, 40 px, bold) is preferred to a thinner one that is up to a third bigger.

### Tight spots

Worked out by hand with the widths in `fields.md`; the generator measures them. "Limit" is the text that
decides.

| Page | Field | 320x240 | 400x240 | 480x272 |
|---|---|---|---|---|
| Home, both | clock `t2`, limit `12/17/2026 01:45:22 PM` | 99 px wide, 12 px font | 123 px, 14 px font | as 3.5" |
| Home, both | call `t4`, limit 10 characters | 113 px, 16 px font | 142 px, 24 px font | 24 px font |
| Home, fb1 | `t0`, limit `VA3ABCD/302123401` | 124 px, needs 123 in 16 px | 154 px, 16 px font | as 3.5" |
| Home, fb1 | DMR ID `t5` | 48 px, 12 or 14 px font | 60 px, 14 px font | as 3.5" |
| Home, fb1 | CPU clock and disk | 58 px, needs 57 in 16 px | 71 px, 16 px font | rows are 21 px high |
| Home, fb2 | location and IP | 98 px, 12 px font | 121 px, 14 px font | rows are 17 px high |
| Home, fb2 | CPU temperature | 43 px, 14 px font | 53 px, 14 px font | rows are 17 px high |
| Home, fb2 | footer `t0` | 92 px, 12 px font | 115 px, 14 px font | as 3.5" |
| DMR, fb1 | RSSI column, limit `-101dBm` | 52 px, 16 px font | 64 px, 16 px font | captions 15 px high |
| DMR, fb2 | BER beside the alias, limit `12.5%` | 37 px, needs 35 in 16 px | 46 px, 16 px font | rows are 20 px high |
| DMR, fb2 | caller, 16 characters | 169 px, 16 px font | 212 px, 24 px font | as 3.5" |
| Voice, fb2 | ORIGIN, limit `at AMERICALINK` | 141 px, 16 px font | 176 px, 24 px font | as 3.5" |
| Info | credit and three lines under it | 12 px from line to line | 12 px | 13 px |

On 800x480 nothing is tight. There the question is whether the type is big enough: the bold fonts end at
40 px, so large fields change to thin ones of up to 72 px.

**The degree sign.** The temperature `t20` needs a font that has it. The 16, 24, 32 and 40 px fonts do
not. The generator warns if none fits. I could not check whether the 12 and 14 px fonts have it.

### What is left out on the small screens

No field. Only lettering, listed at the end of each `fields.md`: the line under the logo on 2.4" to 4.3",
in fb2 also the second line of the mode tiles on 2.4" to 4.3" and the word "MODE:" on 2.4" to 3.2".
Nothing on 5.0" and 7.0".

### To do in the size pass

1. Run `build.py` in each folder. Deal with every `WARN`: it names page and component.
2. Look at `preview-all.png` and read `fields.md`; replace the numbers in `tools/notes_fb1.md` and
   `notes_fb2.md` and remove the DRAFT banner there, but keep the UNTESTED one.
3. Run the gates of section 4 for each folder. 2.4", 2.8" and 3.2" have 16 MB flash and 3,584 bytes of
   RAM; the RAM is the one to watch.
4. Fix problems in the shared code, not in a copy, and regenerate the 3.5" build afterwards.

## 3. Animation

**Lights.** The top box has a thin frame. A blue and a red light run round it clockwise, half a lap apart;
each is five cells long and fades out behind. Nothing in the design moves.

- **Timer:** `fxtimer`, one per page, 200 ms, so 5 ticks a second. A lap takes 88 ticks, 17.6 s; on the
  boot page the lights run round the logo in 48 ticks, 9.6 s.
- **Pictures:** one, `pic-anim.png`, 154x98 px, the last in the list (296). It also holds the RSSI bar.
- **Work per tick:** 2 to 6 `xpic` copies, together at most 288 pixels (720 on 800x480). A resting cell
  behind each tail puts the frame back. Nothing else is redrawn.
- **Text is safe:** no component lies on the frame. The generator checks that, and it plays the loop
  twice to see that no trace is left.
- `fxs0` in `program.nx` counts the ticks. It is global, so the lights go on when the page changes.

**RSSI bar.** Both reference pictures have a segmented bar at the bottom. It is live now: `fxtimer`
looks at the RSSI text, and only when it has changed two pieces of the same picture are copied into the
footer. 22 segments, one step for ten dB: -40 dBm or more lights all, -78 dBm 14, -101 dBm 5, no text none.
fb1 calls it RSSI, fb2 SIGNAL as in its picture. DMR has two thin bars, TS1 and TS2. The number itself is
shown as before.

To switch the lights off, set `en = 0` for `fxtimer` in `apply_fb2.py`. That stops the bar as well.

## 4. Gates for the parent

```bash
cd /home/zacquel/builds/github/wpsd-nextion-fb1
NX=~/builds/nxvenv/bin/nxwright
for d in fb1 fb2; do
  python3 $d/tools/build.py || break           # exit code 0, "checks: OK", then the patch log
  R=~/downloads/nextion/render/$d
  $NX check $R || break                         # 0 errors, 0 warnings
  mkdir -p $d/source $d/hmi $d/tft
  rsync -a --delete $R/ $d/source/
  $NX build $d/source $d/hmi/$d.hmi --overwrite --no-lock --no-backup || break
  $NX compile $d/source $d/tft/$d.tft --overwrite || break
done
ls -l fb1/tft/fb1.tft fb2/tft/fb2.tft           # each below 32 MB
for d in fb1 fb2; do                            # unlocked: 10 pages each
  D=$(mktemp -d); $NX dump $d/hmi/$d.hmi $D/dump
  grep -rl 'header_16 = 00000000004f2100' $D/dump/pages | wc -l
done
```

- `build.py` runs the generator and then the patcher. It ends with exit code 1 if there was a `WARN`.
- The patch log must show for the six voice pages "RSSI bars: 1" (DMR 2) and the numbers of corrected and
  added flag entries, neither of them 0.
- Deterministic: a second run of `build.py` must leave `git status` as it was.
- Then flash the 3.5" build and watch: the lights, the RSSI bar in a real RF call, flag and country after
  several different callers, and the home page after a visit to Info.
- The size folders come after the size pass, with the same commands.

## 5. Limitations, untested

- Nothing I wrote after the generator run mentioned at the top has been executed. As far as the files
  show, the patcher has never run at all. Where my estimate of a text width was off, the generator
  takes the next smaller font by itself, or prints a `WARN`.
- Never on glass: the reworked 3.5" builds, the lights, the RSSI bar, the guarded flag code. The parts
  they are made of (`xpic`, `substr`, `if`) are used by LCARS Ultra and by the base project.
- The base project `src35` could not be read by me. The patcher relies on `inventory_all.json` and on the
  code in `fb1/source`; it stops with a message if src35 is different.
- The RSSI bar reads the digits of a text like `-78dBm`. Network calls have no RSSI, so it stays dark.
- Flags: special-event prefixes such as `LO`, `L2`, `HF`, `7S` or `AX` have no entry and now show an empty
  box. The set has no flag for Gibraltar, Guam, Anguilla, Kosovo or the DR Congo. Two pictures were told
  by a tiny coat of arms: 263 as Ascension, 264 as Tristan da Cunha; that is probable, not certain. The
  flag for Cambodia is the one of the 1980s, the set has no newer one.
- Fonts 00 to 07 have ASCII only. A name with an accent shows a gap for that letter.
- The size folders: see section 2.

## 6. Previews, reference pictures, credit

**Previews (ADD2).** To make them again without touching the project:

```bash
python3 fb1/tools/fb_plate_all.py
python3 fb2/tools/fb2_plate.py
```

`build.py` does it too. In `previews/` of each theme: `preview-<Page>.png`, `preview-all.png`,
`preview-anim-<Page>.png` (six moments of a lap, labelled with tick and time), `preview-anim.gif` (the home
page, one lap at real speed) and `plate-<Page>.png` (without live text). The parent shows
`preview-all.png`, the strips and the GIF to the operator. A page at any moment of the animation comes from
`at_tick(view, steps, atlas, tick)` in `fb_plate.py`; it is used for pictures only.

**Reference pictures (ADD3).** I compared the generated pages with `ref-fb.jpg` and `ref-fb2.jpg`.

- fb1 follows its picture in the top box with logo, call and clock, the RX and TX panels with the mast
  between them, the row of seven tiles, STATUS, and the footer with RSSI bar, slogan and globe.
- fb2 follows its picture in the call over DIGITAL HOTSPOT, the MODE band, the yellow call with white
  name and flag, green RSSI and BER, SYSTEM STATUS with icons, the tile grid, the SIGNAL bar and "73 de".
- What the comparison led to: bold type everywhere it fits, yellow calls in fb1 too, the owner's call
  large in the top box, the RSSI bar, more room between captions and values on the home page of fb2.
- Left out, because the host sends nothing for it: uptime, network state, BrandMeister, LAST HEARD, LOSS,
  and a mode or talkgroup on the home page.

**Credit (ADD4).** The Credits panel on Info begins with "fb1 design by K9POP" or "fb2 design by K9POP",
in white, larger than the lines below it. It is part of the plate and scales with it. The generator warns
if it is missing, and if the callsign turns up anywhere else.

## 7. Questions for the operator

1. **DMR ID on the home page.** The brief asks for every field, so `t0` and `t5` show the ID. An older note
   says never to show it there. `SHOW_OWNER_ID = False` in `fb1/tools/fb_plate.py` takes it off both themes.
2. **Model names for 2.8" and 7.0"**, see section 2.
