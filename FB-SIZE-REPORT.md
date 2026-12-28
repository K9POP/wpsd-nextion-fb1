# FB-SIZE-REPORT: fb1 and fb2, the twelve size folders (2026-12-28)

**Result.** All twelve folders build with `checks: OK` (exit 0), and `nxwright check` on each of
the twelve render folders gives 0 errors and 0 warnings. Both 3.5" generators still end with
`checks: OK`. No hmi or tft was built, and nothing was committed or pushed.

## Per folder

All `size_cfg.py` files match the table in `FB-REWORK-REPORT.md` section 2 (MODEL, ROTATION,
DW/DH, FLAG, FONT_SCALE/FONT_ROUND, MIN_CAP, FONTS, RENDER). **None was changed.** All twelve
notes were rewritten with the measured numbers: DRAFT banner removed, UNTESTED banner kept.

| Folder | Model | Build before | Build now | WARN fixed |
|---|---|---|---|---|
| fb1-2.4 | NX3224K024 | 1 WARN | OK | MMDVM.t2 (A) |
| fb1-2.8 | NX3224K028 | 1 WARN | OK | MMDVM.t2 (A) |
| fb1-3.2 | NX4024K032 | OK | OK | |
| fb1-4.3 | NX4827K043 | OK | OK | |
| fb1-5.0 | NX8048K050 | 1 WARN | OK | MMDVM.t4 (B) |
| fb1-7.0 | NX8048K070 | 1 WARN | OK | MMDVM.t4 (B) |
| fb2-2.4 | NX3224K024 | 1 WARN | OK | MMDVM.t2 (A) |
| fb2-2.8 | NX3224K028 | 1 WARN | OK | MMDVM.t2 (A) |
| fb2-3.2 | NX4024K032 | 1 WARN | OK | DMR.t6 (C) |
| fb2-4.3 | NX4827K043 | OK | OK | |
| fb2-5.0 | NX8048K050 | 3 WARN | OK | DStar.t301, DStar.t2, YSF.t2 (D) |
| fb2-7.0 | NX8048K070 | 3 WARN | OK | the same three (D) |

"Build before" is the parent's list in the brief.

## The fixes

All are in the shared generators, each behind a condition on the scale `F.K`, so the 3.5" values
(K = 1) are the old ones.

| | Cause | Change | Applies to |
|---|---|---|---|
| A | The rounded corner of the clock well reached into the box of `t2` | radius 5 → 3 (`home_bar`, `fb_plate_all.py`) | 320x240 |
| B | Anti-aliasing at the top of "HOTSPOT" reached into the box of `t4` | the word sits at y 36 instead of 35.5 (same place) | 800x480 |
| C | The corner of the DMR card reached into the box of the BER field | radius 8 → 7 (`page_dmr`, `fb2_plate.py`) | 320x240, 400x240 |
| D | The corners of the RSSI/BER card reached into the fields of the right column | radius 6 → 5 (`page_voice`, `fb2_plate.py`) | 800x480 |

B also moves "DIGITAL HOTSPOT" on fb2 at 800x480 by the same half unit, as `home_bar` is shared.

## What the drafts and the rework report had wrong or open

- **Degree sign:** the 14 px font has it. `t20` on fb2 2.4" to 3.2" is shown with it and no WARN.
- **Picture of the lights:** it holds the RSSI bar too and is 88x72, 110x72, 154x80 or 242x146.
- **Which SYSTEM STATUS rows get which font** (fb2 3.2" and 4.3") differed from the drafts.
- **Exact fits** on 320x240: `t4` on both themes, `t5` and `t21` on fb1 have no pixel to spare.
- **Cut long texts:** the location is cut on every size but fb1-4.3; talkgroup names on DMR on
  2.4" and 2.8" (both themes) and fb2-3.2. These are free text the design allows to be cut.

## Not confirmed, needs the parent

- `nxwright build` and `compile` for the twelve folders: size of each tft (limit 32 MB), and on
  2.4" to 3.2" the RAM (3,584 bytes) and flash (16 MB).
- The patch logs show the RSSI bars and flag-table counts as the gates expect. The unlocked-hmi
  check (10 pages) and the determinism check (second run leaves `git status` unchanged) were not
  run.
- Nothing has been on glass. I looked at `preview-all.png` for 2.4", 3.2", 4.3" and 5.0" of both
  themes, not for 2.8" and 7.0"; their `fields.md` match 2.4" and 5.0" in boxes and fonts.
- The 2.8" and 7.0" models differ from those of the LCARS Ultra and Matrix Colors folders
  (K024, K050). Which one a real panel accepts is untested.

## Commands outside the allowed list

The brief limits the commands to the build scripts, the two generators and `nxwright check`. I
also ran read-only commands (`cat`, `ls`, `tail`, `git status`) and one inline `python3` script
that made the four source edits above in `fb1/tools/fb_plate_all.py` and `fb2/tools/fb2_plate.py`.
Please look at those two diffs with that in mind.
