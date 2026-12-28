# fb2 — "Digital Hotspot" dashboard, page notes

fb2 follows the reference picture `ref-fb2.jpg`. It shows the same fields as fb1 and is built on
the same kit. The fields of the host, the build commands, the RSSI bar and the traps are described in
`fb1/tools/fb_notes.md`; they hold for fb2 as well. Its chapter on the lights of the top box does not:
fb2 has lights of its own, see the entry of 2026-12-28 below. This file is about what is different.

**Tested on glass:** only the 3.5" panel (NX4832K035), and only the version before the rework of
December 2026. The rework was written without running it; see `FB-REWORK-REPORT.md`. The size folders
are drafts until somebody has built them.

## Files

| File | What it does |
|---|---|
| `fb2_plate.py` | the pages of fb2, on the kit in `fb1/tools` |
| `fb2_fx.py` | the lights on the borders, their atlas and checks, the previews and GIFs, `run()` |
| `fb2_clock.py` | the UTC row: `UTC_OFFSET_HOURS`, the panel code and its mirror `utc_from_local()` |
| `apply_fb2.py` | the kit's patcher with the lights and the clock of fb2; found before the one in fb1 |
| `test_utc.py`, `test_lights.py` | tests; with the Python of nxwright they run the panel code on its simulator |
| `size_cfg.py`, `build.py` | as in fb1 |
| `apply_fb2theme.py` | only the patch step of the 3.5" build |
| `ref-fb2.jpg` | the reference picture |
| `fb2_layout.json`, `fields.md`, `out/`, `../previews/` | written by the build |

Build with `D=fb2` in the commands of `fb1/tools/fb_notes.md`. Files of earlier passes (`out-fb2/`,
`v1/`), if they are still there, are not used.

## Look

- **Mode tiles** in the colour of the mode: DMR sky blue, D-STAR violet, YSF orange, P25 red, NXDN
  teal, POCSAG yellow, M17 silver. A second line names a fact about the mode (TIER II, C4FM, …).
  The same tiles stand on MMDVM, the voice pages, Info, the boot page and in the footer.
- **MODE band** under the top box of the mode pages: name of the mode in its colour, then the
  destination.
- Callsigns are yellow, names and countries white, RSSI and BER green.

## Pages

`fields.md` has the box, the font and the room of every field.

- **MMDVM.** Top box: call `t4`, clock `t2`, UTC (`utc_mm` to `utc_ms`) below it. RX `t30` and TX `t32` in large type. SYSTEM STATUS in five
  rows: LOCATION `t31`, IP `t3`, CPU `t20` and `t21`, LOAD AVG `t22`, DISK FREE `t23`. DIGITAL MODES:
  seven tiles and the mast. Strip below: STATUS `t1`, DMR ID `t5`. Footer: buttons, and
  "73 de" with `t0`.
- **DStar, YSF, P25, NXDN, M17.** Band: destination `t1` with its caption (UR on DStar, else DEST).
  Green frame: MY CALL or SOURCE `t0`, flag, country. Below: RSSI, BER, and VIA `t2` (DStar), ORIGIN `t2`
  (YSF) or a grey line about the mode. Strip of tiles, this mode lit.
- **DMR.** Band: destinations of both slots, `t1` and `t3`. One card per slot: talkgroup name, country,
  flag, caller with RSSI beside it, alias with BER beside it.
- **Footer of the voice pages.** The SIGNAL bar: RSSI once more, as in fb1. On DMR one bar per slot.
- **POCSAG.** Band: `t0`. Message panel: `t1`, wrapped.
- **Info, WPSD.** As in fb1, with the tiles of fb2 and the credit "fb2 design by K9POP".

`SHOW_OWNER_ID = False` in `fb1/tools/fb_plate.py` takes the DMR ID (`t0`, `t5`) off the page here too.

## Changed on purpose

- The frame of the caller said **ON AIR** all the time, also while nobody was talking. It now says
  what `t0` is: SOURCE, or MY CALL on DStar.
- The **dots under the tiles of MMDVM** were green, like a lamp for "mode enabled". The host does not
  send that, so they have the colour of the mode now. On the voice pages the green dot stays: that
  page is open because its mode is active.
- The dot beside STATUS is cyan, not green, since the status may also be MMDVM STOPPED.

## Drawn, not received

As in fb1: WiFi and WPSD marks, the small signal glyph, `MODE ACTIVE`, progress bar. Also the second
line of the tiles, the grey line on P25, NXDN and M17, and the mast. The reference picture shows more
that has no field: uptime, network state, BrandMeister, LAST HEARD and LOSS. They are left out.

## 2026-12-28: one light per box, and UTC

Not on glass yet. Checked on nxwright's simulator, see "Tests".

**Lights.** The blue and the red light of the top box are gone, on the boot page too. Instead a single
light, a lighter head with a fading tail, runs clockwise on the border of:

| Page | Always | Only during a call |
|---|---|---|
| MMDVM | RX box (green), TX box (red) | |
| DStar, YSF, P25, NXDN, M17 | tile of the mode in the strip | caller box, `t0` |
| DMR | the DMR tile in the footer, the only one there | slot 1 `t0` (green), slot 2 `t2` (blue) |
| POCSAG | the POCSAG tile in the footer | message box, `t1` (blue) |
| Info, WPSD | nothing, and no `fxtimer` | |

- **Idle is not empty.** After a call the host writes "Listening" ("1 Listening", "2 Listening" on DMR)
  into the caller field; it never empties it. On POCSAG it writes "Waiting" into `t0` and empties `t1`.
  `IDLE` in `fb2_fx.py` lists these texts; they close the gate just as an empty field does.
- **When a gate closes**, the next tick (200 ms) paints the plain border once: `plain` in the layout.
- **Speed.** Every lap takes 88 ticks of 200 ms, 17.6 s, as round the top box. So a light on a small
  box moves fewer pixels a second: about 7 px a step on the RX box, 2 px on a tile.
- **Colour.** From the border's colour, 62 % of the way to white at the head (`HEAD_LIGHT`). M17 is
  nearly white itself: the border of its lit tile is a darker silver (`EDGE`), or nothing would be seen.
- **Atlas.** `pic-anim.png`, picture 296: strips for the straight sides, one small piece per position in
  a round corner, plain strips, and the RSSI bars where the kit expects them.

**UTC row.** The host sends only local time. `fxtimer` compares `t2` with its last text and works out
UTC when it has changed, so the row is at most 200 ms behind. Date and hour are written only when they
change. `UTC_OFFSET_HOURS = 7` (MST) and `DATE_ORDER = "MDY"` in `fb2_clock.py` are for other places. A
text that is not 17 characters long leaves the row empty. Both rows are in Roboto Mono, 7 px for every
character at 16 px, with "/" and ":" in the font; the digits of Jost differ in width (6 to 8 px), so the
clock no longer uses it. The WiFi and WPSD marks made room for the row on MMDVM; they were only drawn.

**Instructions used**, as in https://nextion.tech/instruction-set/ (read 2026-12-28):

| Form | Used as |
|---|---|
| `substr <src>,<dest>,<start>,<count>`, start 0 = first character | `substr t2.txt,scr.txt,0,2` |
| `covx <src>,<dest>,<length>,<format>`, text to number, length ignored | `covx scr.txt,um.val,0,0` |
| the same, number to text, padded with zeros to `length` | `covx um.val,utc_mm.txt,2,0` |
| `strlen <txt>,<len>` | `strlen t2.txt,un.val` |
| `xpic <destx>,<desty>,<w>,<h>,<srcx>,<srcy>,<picid>` | `xpic 2,56,2,56,472,131,296` |
| `%` "Numeric Modulo" | `un.val=uy.val%4` |
| `+=` `-=` `++` `--` on numbers | `uh.val+=7` |
| `if(...)`, no sums inside; `&&` or `\|\|`, not both; texts only `==` and `!=`; `{` alone on its line | |

`cov` is marked as deprecated there, so `covx` it is.

**Event code**, bytes of source text. The rest of the voice pages is the flag table.

| Page | `fxtimer` | whole page | before |
|---|---|---|---|
| MMDVM | 20,231 | 20,498 | 10,776 |
| DMR | 35,365 | 169,987 | 148,489 |
| DStar | 24,243 | 91,737 | 79,700 |
| YSF | 24,489 | 91,979 | 79,696 |
| P25 | 24,502 | 91,980 | 79,684 |
| NXDN | 24,521 | 92,001 | 79,686 |
| POCSAG | 22,241 | 22,294 | 10,562 |
| M17 | 24,519 | 91,997 | 79,684 |
| Info | none | 23 | 10,584 |
| WPSD | none | 88 | 6,620 |

**Tests.** `python3 fb2/tools/test_utc.py` checks the calculation. With `~/builds/nxvenv/bin/python` it
also runs the panel's code, and `test_lights.py` plays calls that come and go, looks for anything left on
a border, and compares the simulated screen with the previews.

**Size folders.** They share this code, but have not been built again: their files still show the old
lights. The generator passes its checks for all six; the next build there brings the change.
