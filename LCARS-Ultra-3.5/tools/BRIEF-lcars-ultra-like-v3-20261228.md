# LCARS Ultra (3.5") — relayout to match the LCARS v3 (lcars3) look — 2026-12-28

Repo: /home/zacquel/builds/github/wpsd-nextion-fb1, current branch main (just pushed). Work in LCARS-Ultra/ ONLY
(the 3.5" build, NX4832K035, 480x320). Do not change the other sizes (LCARS-Ultra-2.4/2.8/3.2/4.3/5.0/7.0) or other
themes. Commit locally at the end; do NOT push.

## The ask

The user (K9POP) says the LCARS Ultra round-2 layout "was a bit off" and wants the **LCARS Ultra layout made more
like the LCARS 3 layout** (the lcars3/ folder in the same repo — the one he liked). Compare:

  lcars3/previews/preview-MMDVM.png          <- the target look
  LCARS-Ultra-3.5/previews/preview-MMDVM.png     <- current Ultra

Visible differences (for orientation — use your own eyes on the previews and the code):
  - lcars3: an orange/gold top bar with the "MMDVM" pill at the left, the yellow clock block right of it, then the
    big gold "K9POP 3182126" title and the "Listening..." status line below it, a clean RX/TX frequency row
    (coloured value blocks), a horizontal row of the mode pills (DMR D-STAR YSF P25 NXDN POCSAG M17), then the
    left rail of labelled blocks (CALL / DMR ID / QTH / IP) with their values beside them and the readings
    (TEMP, CPU, LOAD, DISK) as text on the right, then the bottom row of pill buttons POWER · RESTART · INFO · SIZE.
  - Ultra round 2 instead puts a big "MMDVM HOTSPOT" title top-right, the four button pills top-right in two rows,
    a vertical rail listing the modes down the left, the callsign mid-page and a "• QTH ..." station table.
  - The user wants Ultra to take on the lcars3 arrangement.

## Required LCARS correctness (this is why the last one looked off)

Before designing, READ the LCARS design material and follow it (and cite in the notes what you applied):
  - /home/zacquel/.hermes/skills/ui-lcars-foundations/SKILL.md
  - /home/zacquel/.hermes/skills/ui-lcars-components/SKILL.md
  - /home/zacquel/.hermes/skills/creative/lcars-dashboard/SKILL.md
  - ~/collective-wiki/research/thelcars-design-system-*.md and lcars-patterns-*.md (the wiki design notes cited
    in LCARS-Ultra-3.5/tools/notes_lcars-ultra.md)
  - LCARS-Ultra-3.5/tools/notes_lcars-ultra.md ("Design rules", the "Why round 1 looked off" table)
  - lcars3/tools/notes_v3.md
Key rules from the notes stay: flat colour on black, 4 px black gaps, elbow+bar in one colour, rail blocks square
and stacked (neighbours differ), tall narrow black condensed lettering low/right in blocks, lit = solid bright,
off = dark grey, data-cascade tokens are blocks, and blank-<Page>.png must read as LCARS on its own.

## Scope / constraints

- All 10 pages (MMDVM, DMR, DStar, YSF, P25, NXDN, POCSAG, M17, Info, WPSD) relaid out in the lcars3 manner.
- Host contract unchanged: every base component name and the fields the host writes stay exactly as they are
  (the "Fields" section of LCARS-Ultra-3.5/tools/notes_lcars-ultra.md: t0..t32, t200.., p0.., b0..b3, hidden tolets*, etc.).
- Keep Ultra's own features where they fit the lcars3 frame: the INCOMING TRANSMISSION panel (txpic/txmode/txsrc,
  txtimer, six-frame loop, idle/on-air states), the SIZE three text tiers, the animations (cascade, modes pointer,
  blink, scan, boot), the flag code guard. If a feature can't fit in the lcars3 arrangement, keep it on the pages
  where it fits and say so in the notes.
- Only the 3.5 build (LCARS-Ultra/) — the other sizes are untouched for now.

## Build (same as LCARS-Ultra-3.5/tools/notes_lcars-ultra.md "Regenerate")

```bash
cd LCARS-Ultra-3.5/tools
NX=~/builds/nxvenv/bin/nxwright
RENDER=~/downloads/nextion/render/lcars4
python3 lcars_plate_v2_bar.py               # must end with "checks: OK"
python3 apply_v2bar.py                      # src35 copy + layout + fonts -> $RENDER
$NX check $RENDER                           # 0 errors, 0 warnings
mkdir -p ../source ../previews ../hmi ../tft
rsync -a --delete $RENDER/ ../source/
cp out-lcars-v2/{plate,preview,blank,lit}-*.png out-lcars-v2/tx-frames.png ../previews/
cp out-lcars-v2/anim-*.gif ../previews/
$NX build ../source ../hmi/lcars-ultra-3.5.hmi --overwrite --no-lock --no-backup
$NX compile ../source ../tft/lcars-ultra-3.5.tft --overwrite
```
The `anim-<Page>.gif` per page (real speed) and preview-*.png must be regenerated for the new layout. Previews
should still include preview-<Page>.png / -idle / -pressed / -medium / -large / preview-all*.png.

## Done = 

1. generator "checks: OK", nxwright check 0/0, hmi built unlocked (10 pages header 004f2100), tft compiled.
2. The MMDVM preview now clearly reads as the lcars3 arrangement (top bar + clock, big gold call/ID + status, RX/TX
   row, horizontal mode row, labelled rail blocks with values, readings right, bottom button pills) — compare the
   two previews side by side in your report.
3. All ten pages updated the same way; notes_lcars-ultra.md gets a dated entry saying what changed and why
   (skills/rules applied), and the regenerated previews + GIFs are in LCARS-Ultra-3.5/previews/.
4. Local commit on main (do not push). Report: what changed, the preview/GIF paths, anything left out.
