# lcars1 v2 — self-review of v1 against addendum.md, and what v2 changes

v1 is frozen in `./v1/` and untouched. v2 = `lcars_plate_v2.py` → `out-lcars-v2/`,
`lcars_layout_v2.json` (same schema; the functional contract is unchanged).

> **Status:** v1 was rendered (its plates were reviewed by eye). **v2 has not been
> executed** — Python is approval-gated in the authoring session. Run
> `python3 lcars_plate_v2.py`, then fix every `WARN` and look at `out-lcars-v2/blank-all.png`.

## Review of v1

### 1. AJ's rubric

Blank-text test: the v1 plates have no live text, only small static labels. Mentally
erasing those labels:

| criterion | v1 verdict | evidence |
|---|---|---|
| segmented elbows | **partial** | Header and bottom bars are segmented, but each elbow is a single plain L. There is no compound bend and no step in bar thickness. |
| exposed rounded terminals | **partial** | The header, bottom bar and dividers end in caps. The rail's top end is not a terminal: the elbow arm just starts there. The 6 px dividers start with a flat, unattached left end at x 52 ("flat ends"). |
| squared continuations | **holds** | Bar segments after the lead are square-cut with 4 px gaps. |
| inset cutouts | **fails** | Nothing is cut into the frame, and the frame never interlocks with the field. Every page is the same C-bracket. |
| metrics tucked into the frame | **mostly fails** | RSSI/BER/TG/caption blocks float in the field as free rectangles. DMR's right-column RSSI/BER blocks are exactly the "detached right-side decorations" losing pattern. Only the DMR TS1/TS2 rail captions and the MMDVM clock segment were integrated. |
| genuinely open working field | **holds** | The field is black and open, but sprinkled with floating blocks. |
| blank-text result | **mixed** | With text gone, P25/NXDN/M17 show a bracket, a thin bar and three floating rectangles. DMR shows six detached rectangles, two parked on the right edge, and reads like a dashboard with colours. WPSD, MMDVM and Info read as LCARS mainly because of their segmented mode strips. |

### 2. Official colours: **fails**

| v1 token | official? | v2 replacement |
|---|---|---|
| #FF9933 orange | yes, neon-carrot | reserved for WARNING (RESTART) |
| #FFCC99 peach | yes, tanoi | frame |
| #FFCC66 gold | yes, golden-tanoi | frame |
| #CC99CC lavender | yes, lilac | frame / TS2 |
| #9999CC ltblue | yes, blue-bell | signal |
| #CC6699 magenta | yes, hopbush | POCSAG / TX |
| #CC6666 red | yes, chestnut-rose | reserved for CRITICAL (POWER) |
| #CC9966 tan | **no** | golden-tanoi / tanoi |
| #6677FF blue | **no** | danub #6688CC |
| #9966FF violet | **no** | melrose #9999FF |
| #66CCCC cyan | **no** | anakiwa #99CCFF |

The addendum also fixes orange and critical as warning/critical colours. v1 broke this: it
used neon-carrot as the main frame colour, for callsign text and for the RESTART button, and
used red for the TX caption.

### 3. Elbow fillet construction: **holds**

- `elbow_tl` / `elbow_bl` paint the arm and the bar in the same colour, flush, with the same
  outer circle, so the union is one shape.
- `fillet()` fills a 10 px square and erases only the circle's interior, which adds material
  outside the arc. No black is ever painted, and nothing is butted.
- The v1 renders show the concave inner corner correctly at (46,28) and (46,298).
- v2 keeps the construction unchanged and adds a check: on the blank render, the pixel
  hugging each inner corner must equal the elbow colour, and a pixel inside the fillet
  circle must be black.

## v2 changes (all pages)

1. **Two-panel Okuda composition.**
   - The upper panel closes with a bottom-left elbow.
   - The lower panel opens with a top-left elbow, 6 px below.
   - The two bars face each other.
   - The bend is compound: the upper bar is 30 px with cutouts, the lower one is a 12 px
     thin bar, and each has its own fillet.
2. **Rounded terminals.**
   - The rail starts with a semicircular top terminal.
   - Every bar ends in a rounded right terminal.
   - The floating flat-ended dividers are gone.
3. **Inset cutouts with the metrics in them.** `cap_window()` draws a full-height caption
   segment whose colour continues as a 6 px strip along the far side of a black window cut
   into the bar, joined by a 4 px concave fillet. The live value box sits in the window.
   - Voice pages: RSSI / BER in the caller panel's closing bar.
   - DMR: TS1 RSSI/BER in the mid bar, TS2 RSSI/BER in the bottom bar.
   - MMDVM: RX / TX frequencies.
   - POCSAG: ADDRESS / RIC in the header bar.
   - Readouts get bigger: RM24 instead of v1's RM16 on DMR.
4. **Rail tabs instead of floating blocks.** Route captions (UR/VIA, DG-ID/ORIGIN, DEST),
   MMDVM's CALL/DMR ID/QTH/IP, POCSAG's MESSAGE and the Info legend are rail blocks that step
   out into the field to x 112. The field from x 118 holds only values, flags and prose.
   DMR's TG captions sit inside the elbow arms, level with their values.
5. **Official palette with fixed roles.**
   - Frame: golden-tanoi and tanoi, plus lilac, eggplant, bahama-blue and blue-bell segments.
   - Receive / secondary values: anakiwa.
   - Signal: blue-bell (RSSI) and melrose (BER).
   - TX: hopbush.
   - Primary values on black (callsigns, RIC): pale-canary.
   - Warning (RESTART): neon-carrot only. Critical (POWER): chestnut-rose only.
   - Mode identity colours: DMR danub, D-STAR blue-bell, YSF pale-canary, P25 anakiwa,
     NXDN melrose, POCSAG hopbush, M17 lilac.
6. **Mode strip as frame.** The 7 modes are the segments of an elbow bar: MMDVM's lower
   opening bar, Info's upper closing bar and WPSD's bottom bar.
7. **No motion, simplified views.** WPSD is the simplified view and Info the static view.
   No page depends on animation. The v1 "progress-looking" floating bar is gone; static
   segments sit in the elbow bars instead.
8. **The script outputs the blank-text test:** `out-lcars-v2/blank-<Page>.png` and
   `blank-all.png`, rendered with every plate caption and label suppressed. Fillet probes run
   on these.

## Per page (v2)

- **MMDVM**
  - Upper panel: `t0` call+ID (pale-canary, Jost 32), `t1` status (tanoi), `t2` clock (right,
    on black). The closing bar holds `t201` RX caption + `t30` window and `t200` TX caption +
    `t32` window, then a terminal.
  - Lower panel: the opening bar is the mode strip. Four rail tabs (CALL, DMR ID, QTH, IP) sit
    against `t4` (new), `t5` (new), `t31` and `t3`. On the right, `t202` "TEMP", then
    CPU / LOAD / DISK as lilac text against `t20`, `t21`, `t22`, `t23` (all new except `t20`).
  - Bottom control bar: POWER (critical), RESTART (warning), INFO (terminal) as labelled
    blocks, pictures 0002/0003/0004.
  - `t203`–`t205` are hidden in the bottom elbow arm.
- **DMR**
  - TS1 = upper panel. The rail top terminal carries `t300`, and the elbow arm carries `t301`
    "TG". Fields: `t0` / `t9` (new) / `t200` / `t1` + `t10` (new) on one line. The closing bar
    holds `t302`+`t4` and `t303`+`t6`.
  - TS2 = lower panel. The TL arm carries `t304`, and the bottom arm carries `t305` "TG".
    Fields: `t2` / `t8` / `t202` / `t3` + `t11`. The bottom bar holds `t306`+`t5`, `t307`+`t7`
    and the `p0` identity terminal.
  - `tolets0`/`tolets2` are hidden under the TS1 flag.
- **DStar / YSF / P25 / NXDN / M17**
  - Upper panel: rail terminal with "MY"/"SRC", `p1` flag, `t0`, `t200`. The closing bar's
    lead carries the title, then the RSSI and BER windows, then a terminal.
  - Lower panel: tabs UR/VIA, DG-ID/ORIGIN or DEST, with values in RM32.
  - Bottom bar: mode description, eggplant segment, and the identity terminal = logo picture
    (`p0`; on M17, `p2`).
- **POCSAG**
  - Header elbow: title, `t200` ADDRESS caption + `t0` RIC window (RM24), then a terminal.
  - Rail tab `t201` MESSAGE. `t1` is 360×248 (10 lines of Jost 24, `isbr`, 200 chars).
  - `p0` = identity terminal.
- **Info**
  - Upper panel: heading + 4 prose lines, closed by the mode-strip bar.
  - Lower panel: legend tabs POWER / RESTART / INFO in the real button colours, and credits.
  - Bottom bar: "INFO" lead, `b0` HOME terminal (picture-0005). `t200` is hidden.
- **WPSD**
  - Upper panel: "WPSD" + subtitle.
  - Lower panel: "STARTING…".
  - The bottom bar is the mode strip.

## Risks (v2)

- **Unexecuted.** The geometry was desk-checked, including radii larger than the bar height,
  window and fillet clearances, tab gaps, overlaps and hidden-box placement. Widths are
  TTF-checked only when the script runs.
- **Chrome share.** I estimate MMDVM at about 31 % (its 30 px button bar is real controls),
  and the other pages at about 27–30 %. The script prints the real figures.
- **Smaller window values.** RSSI/BER on voice pages drop from RM32 to RM24 (box 24 px tall,
  "-101dBm" = 101/104 px). TS1/TS2 RSSI rises from RM16 to RM24.
- **POCSAG RIC** drops from RM32 to RM24 so it fits the header window.
- **pale-canary text** on black is bright. If it glares on the panel, use tanoi.
- **Picture numbering and hidden captions:** the same traps as v1 (see `v1/notes.md`).
