# fb2 — "Digital Hotspot" dashboard, page notes

fb2 follows the reference picture `ref-fb2.jpg`. It shows the same fields as fb1 and is built on
the same kit. The fields of the host, the build commands, the RSSI bar and the traps are described in
`fb1/tools/fb_notes.md`; they hold for fb2 as well. Its chapter on the lights of the top box does not:
fb2 has lights of its own, see the entries of 2026-12-28 below. This file is about what is different.

**Tested on glass:** only the 3.5" panel (NX4832K035), and only the version before the rework of
December 2026. The rework was written without running it; see `FB-REWORK-REPORT.md`. The size folders
are drafts until somebody has built them.

## Files

| File | What it does |
|---|---|
| `fb2_plate.py` | the pages of fb2, on the kit in `fb1/tools` |
| `fb2_fx.py` | the lights on the borders, their atlas and checks, the previews and GIFs, `run()` |
| `fb2_clock.py` | time zone and UTC row: `TIME_ZONE`, the panel code and its mirror `utc_from_local()` |
| `fb2_scroll.py` | texts too long for their box: which fields, the panel code and its mirror `Marquee` |
| `apply_fb2.py` | the kit's patcher with the lights, the clock and the running texts of fb2; found before the one in fb1 |
| `test_utc.py`, `test_lights.py`, `test_scroll.py` | tests; with the Python of nxwright they run the panel code on its simulator |
| `size_cfg.py`, `build.py` | as in fb1 |
| `apply_fb2theme.py` | only the patch step of the 3.5" build |
| `ref-fb2.jpg` | the reference picture |
| `fb2_layout.json`, `fields.md`, `out/`, `../previews/` | written by the build |

Build with `D=fb2-3.5` in the commands of `fb1/tools/fb_notes.md`. Files of earlier passes (`out-fb2/`,
`v1/`), if they are still there, are not used.

## Look

- **Mode tiles** in the colour of the mode: DMR sky blue, D-STAR violet, YSF orange, P25 red, NXDN
  teal, POCSAG yellow, M17 silver. A second line names a fact about the mode (TIER II, C4FM, …).
  The same tiles stand on MMDVM, the voice pages, Info, the boot page and in the footer.
- **MODE band** under the top box of the mode pages: name of the mode in its colour, then the
  destination.
- Callsigns are yellow, the owner's call in the top box of MMDVM has the orange of YSF, names and countries white, RSSI and BER green.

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
- **Speed.** (RX and TX are faster since the second revision, see below.) Every lap takes 88 ticks of 200 ms, 17.6 s, as round the top box. So a light on a small
  box moves fewer pixels a second: about 7 px a step on the RX box, 2 px on a tile.
- **Colour.** From the border's colour, 62 % of the way to white at the head (`HEAD_LIGHT`). M17 is
  nearly white itself: the border of its lit tile is a darker silver (`EDGE`), or nothing would be seen.
- **Atlas.** `pic-anim.png`, picture 296: strips for the straight sides, one small piece per position in
  a round corner, plain strips, and the RSSI bars where the kit expects them.

**UTC row.** The host sends only local time. `fxtimer` compares `t2` with its last text and works out
UTC when it has changed, so the row is at most 200 ms behind. Date and hour are written only when they
change. `DATE_ORDER = "MDY"` in `fb2_clock.py` is for other places; the time zone is `TIME_ZONE` since the
third revision, see below. A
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

**Event code**, bytes of source text, at that time. The rest of the voice pages is the flag table.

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

**Tests.** `python3 fb2-3.5/tools/test_utc.py` checks the calculation. With `~/builds/nxvenv/bin/python` it
also runs the panel's code, and `test_lights.py` plays calls that come and go, looks for anything left on
a border, and compares the simulated screen with the previews.

**Size folders.** They share this code, but have not been built again: their files still show the old
lights. The generator passes its checks for all six; the next build there brings the change.

## 2026-12-28, second revision: RX and TX, colours, running texts

Not on glass yet. Checked on nxwright's simulator.

**Lights.** On MMDVM the lights of RX and TX take 44 ticks for a lap, 8.8 s; all others keep 88. Both
start side by side in the middle of the screen, RX in the middle of its right edge, TX in the middle of
its left edge. RX runs clockwise, TX counter-clockwise, so they mirror each other. `Lane()` takes `lap`,
`start` and `ccw` for that. `fxs0` still counts 88 ticks on all pages; a shorter lap must divide 88 and
takes the remainder, `fxt0=fxs0%44`.

**The M17 tile in `home-anim.gif` is a demonstration** (`STAGES` in `fb2_plate.py`), also in its copy
`preview-anim.gif`. The host does not tell the home page which mode is on, so on the panel its tiles
stand still. The tile of a mode page has the light, as in `m17-idle.gif`.

**Colours.** The call `t4`: that of YSF, #F8A838. (Clock and UTC row have others since the third revision.) The RX and TX boxes have a tint, `rx_glow` and `tx_glow`, brightest at the top and faint along
the other sides (`lit_frame()`). It ends at the box of the frequency, which needs the plain fill under
it; that box is 4 px less high for it, the digits did not move.

**Running texts.** A text that is wider than its box runs through it: it stands for 2.4 s, then moves a
character every 0.4 s, and comes round again after four blanks. `fields.md` lists the fields that can
run. The likely cause of the LOCATION that ended in "DM7": the host sends town and grid square as one
text, "<town> DM78ot", and that was wider than the 146 px of the field.

- **The field of the host is not touched.** The moving text is in a second component with the same box
  (`mq31` over `t31`), below it in the list. So gates, flags, RSSI bars, the UTC row and the global fields
  of MMDVM go on working with the whole text. It relies on the panel drawing a component alone, over what
  is there, when its text changes; that is how nxwright describes the Enhanced screens.
- **What fits stands still.** Roboto Mono: characters are counted. Jost: up to the number of W that fit it
  is certain; of a longer text the panel adds up the widths of the letters, once, when it is new. It finds
  a letter with `spstr` in a list sorted by width. A letter that is not in the list counts as the widest.
- **Room.** LOCATION takes 64 characters now (35 before), the talkgroup names on DMR 48 (30). Longer ones
  are cut by the panel before anything can run.
- **Without it** (`FIXED`): readings with a unit, the names of the flag table (all of them are measured in
  `test_scroll.py`), the clock, which the host writes anew every second and which always has 17
  characters, and the message of POCSAG. That one is wrapped: 200 characters take 4 to 5 of its 6 lines.
  Only a message of 200 very wide letters would lose its end. Info and WPSD have no live fields.

**Instructions used**, besides those above, from the same list:

| Form | Used as |
|---|---|
| `spstr <src>,<dest>,<key>,<index>`: the part before the first `key` | `spstr "W%M...",mqw.txt,mqs.txt,0` |
| `for(init;condition;step)` | `for(mqn.val=0;mqn.val<mqe31.val;mqn.val++)` |
| `+=` on texts, append | `mqw.txt+=t31.txt` |
| `strlen`, `substr` with numbers from variables | `substr t31.txt,mqw.txt,mqn.val,mql.val` |

The list shows `spstr` with its key in quotes only; nxwright builds and runs it with a variable. Should the
panel not find the letter, it counts as the widest: a text may then run although it fits, but none is cut.

**Event code**, bytes of source text:

| Page | `fxtimer` | whole page | before |
|---|---|---|---|
| MMDVM | 24,578 | 24,845 | 20,498 |
| DMR | 46,299 | 180,921 | 169,987 |
| DStar | 26,607 | 94,101 | 91,737 |
| YSF | 26,853 | 94,343 | 91,979 |
| P25 | 26,087 | 93,565 | 91,980 |
| NXDN | 26,106 | 93,586 | 92,001 |
| POCSAG | 23,112 | 23,165 | 22,294 |
| M17 | 26,184 | 93,662 | 91,997 |
| Info, WPSD | none | 23, 88 | 23, 88 |

**Memory** of the pages: 928 (WPSD) to 2,700 bytes (DMR) of the panel's 8,192; MMDVM 2,072.

## 2026-12-28, third revision: time zone, thicker tiles, larger RX and TX

Not on glass yet. Checked on nxwright's simulator.

**Tiles.** The border is 3 px (`BORDER`) on the home page and on every tile with a light: the tile of
the mode in the strip of a voice page, and the badge in the footer of DMR and POCSAG. It was 1.4 there, 2
under a light. That is one pixel more than RX and TX have, because a tile is so much smaller. The light
is as wide as the border. Tiles without a light on other pages keep 1.4.

**RX and TX** are 80 px high (`RX_H`), 8 more than before. The panels below begin at 130 and are 123 high; the
rows of SYSTEM STATUS are 20 px apart, not 21, in the same fonts. The status strip did not move.

**Colours.** Local time with its zone: `green`, #40F840. UTC row with its caption: `yellow`, #F8F800.

**Time zone.** `TIME_ZONE = "America/Denver"` in `fb2_clock.py`. The host does not send the zone to the
display, so **this has to be the same as `time_zone` in the settings of the WPSD dashboard, and a change
there needs a new build**. A name that is not in the table `ZONES` stops the build with a message.

- The new component `loc_tz`, left of `t2`, shows MST or MDT; the caption UTC is below it in the same font.
- The panel finds the season in the text of `t2`: it makes one number of month, day and hour, MMDDHH, and
  compares it with the first and last moment of daylight saving time of the year. Then UTC is local time
  plus 7 hours, or 6 in summer. The moments come from a table for 2024 to 2045 (`YEARS`), written by the
  generator; there are only seven different pairs. Outside these years it shows standard time.
- A zone without daylight saving time (`America/Phoenix`, `Pacific/Honolulu`, `UTC`) gets code without
  the table, and always the same abbreviation.
- **To add a zone** add a line to `ZONES`: abbreviation in winter and in summer, UTC minus standard time in
  whole hours, and the rule, `"US"`, `"UK"` or `None`. Other dates need a line in `RULES`. Zones off by
  half an hour, and summers that go over New Year (south of the equator), are not possible yet.
- **One hour a year is ambiguous.** On the night daylight saving time ends, 01:00 to 01:59 comes twice, and
  the text of the host is the same both times. The panel takes it for summer time, so in the second pass it
  shows MDT, and UTC one hour behind. From 02:00 it is right again.
- `t2` is now exactly 17 characters wide, to make room for the zone.

**Instructions used**, besides those above: `*=` "Numeric Multiplication to Self", `un.val*=100`. Sums are
worked out strictly from left to right, so every step has a line of its own.

**Event code**, bytes of source text:

| Page | `fxtimer` | whole page | before |
|---|---|---|---|
| MMDVM | 25,578 | 25,845 | 24,845 |
| DMR | 46,412 | 181,034 | 180,921 |
| DStar | 26,702 | 94,196 | 94,101 |
| YSF | 26,934 | 94,424 | 94,343 |
| P25 | 26,202 | 93,680 | 93,565 |
| NXDN | 26,205 | 93,685 | 93,586 |
| POCSAG | 23,397 | 23,450 | 23,165 |
| M17 | 26,210 | 93,688 | 93,662 |
| Info, WPSD | none | 23, 88 | 23, 88 |

**Tests.** `test_utc.py` compares every hour of 2024 to 2045 in every zone of the table with Python's time zone
database, and runs the panel's code around all changes, and for Phoenix, London, New York and UTC.
