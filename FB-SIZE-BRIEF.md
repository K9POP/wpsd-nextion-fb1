# FB-SIZE-BRIEF — per-size pass for fb1 and fb2 (12 folders)

You are the **size pass** for the fb1 and fb2 Nextion themes. Another model (Opus) finished the
3.5" design and its gates pass. Your job is the twelve per-size folders.

## FIRST: read these

1. `FB-REWORK-REPORT.md` — above all **§2 "Screen sizes: notes for the size pass"** (the `size_cfg`
   table, what scales and what is fixed, tight spots, what is left out, "To do in the size pass"),
   **§4 "Gates for the parent"** and **§7**.
2. `README.md` (theme table, what is tested), `fb1/tools/fb_notes.md`, `fb2/tools/notes_fb2.md`.
3. In each of the twelve folders: `tools/size_cfg.py` and `tools/notes_fb*.md` (the drafts).

## State, 2026-12-28 (verified by the parent)

- 3.5" design: `python3 fb1/tools/fb_plate_all.py` / `python3 fb2/tools/fb2_plate.py` are clean,
  `nxwright check` on the render folder is 0 errors / 0 warnings, hmi unlocked on all 10 pages,
  tft 6.07 MB, deterministic.
- The twelve folders `fb1-2.4 fb1-2.8 fb1-3.2 fb1-4.3 fb1-5.0 fb1-7.0` and
  `fb2-2.4 fb2-2.8 fb2-3.2 fb2-4.3 fb2-5.0 fb2-7.0` hold **drafts** from Opus's first run:
  only `tools/build.py` (shared, do not edit per folder), `tools/size_cfg.py`, `tools/notes_fb*.md`.
- The parent ran `python3 <folder>/tools/build.py` in all twelve: all twelve generate a project.
  **Eight end with a WARN (exit 1)** — the list, verbatim:

```
fb1-2.4   exit=1  WARN MMDVM.t2: plate (5, 24, 56) is not #000818 at (314, 19)
fb1-2.8   exit=1  WARN MMDVM.t2: plate (5, 24, 56) is not #000818 at (314, 19)
fb1-3.2   exit=0
fb1-4.3   exit=0
fb1-5.0   exit=1  WARN MMDVM.t4: plate (0, 17, 49) is not #001030 at (354, 46)
fb1-7.0   exit=1  WARN MMDVM.t4: plate (0, 17, 49) is not #001030 at (354, 46)
fb2-2.4   exit=1  WARN MMDVM.t2: plate (5, 24, 56) is not #000818 at (314, 19)
fb2-2.8   exit=1  WARN MMDVM.t2: plate (5, 24, 56) is not #000818 at (314, 19)
fb2-3.2   exit=1  WARN DMR.t6: plate (4, 46, 14) is not #001808 at (394, 133)
fb2-4.3   exit=0
fb2-5.0   exit=1  WARN DStar.t301: plate (3, 20, 54) is not #000C28 at (791, 255)
                  WARN DStar.t2:   plate (3, 20, 54) is not #000C28 at (791, 335)
                  WARN YSF.t2:     plate (3, 20, 54) is not #000C28 at (791, 335)
fb2-7.0   exit=1  (same three as fb2-5.0)
```

- **Model names:** the parent tested `nxwright new --screen <name>` with all seven names — both
  `NX3224K024` and `NX3224K028`, both `NX8048K050` and `NX8048K070`, plus `NX4024K032`,
  `NX4827K043`, `NX4832K035` are accepted. Use the table in report §2 as written
  (`NX3224K028` for 2.8", `NX8048K070` for 7.0").

## What to do

1. **Fix every WARN** named above (they are component plate colour mismatches at a device
   coordinate — the component sits where the plate is not the colour its `fill` names). Fix in the
   **shared code** (`fb1/tools/fb_plate.py`, `fb1/tools/fb_plate_all.py`, `fb2/tools/fb2_plate.py`,
   `fb1/tools/panel_font.py` …) — never in a per-folder copy. The 3.5" build must stay clean after.
2. **Verify each folder's `size_cfg.py`** against report §2's table (MODEL, ROTATION, DW/DH, FLAG,
   FONT_SCALE/FONT_ROUND, MIN_CAP, FONTS, RENDER) and the numbers in its notes (tight spots, what is
   left out). Correct what is wrong.
3. **Update each folder's `tools/notes_fb1.md` / `notes_fb2.md`**: replace the draft numbers with
   the real ones, drop the DRAFT banner, keep the UNTESTED banner (only the 3.5" has been tested on
   glass).
4. You may run only these commands (pre-approved through `--allowedTools`):
   `python3 fb1-*/tools/build.py`, `python3 fb2-*/tools/build.py`,
   `python3 fb1/tools/fb_plate_all.py`, `python3 fb2/tools/fb2_plate.py`,
   `/home/zacquel/builds/nxvenv/bin/nxwright check <dir>`.
   Do **not** run `nxwright build` / `compile` for the sizes and do **not** git commit or push — the
   parent does the hmi/tft builds and the commit.
5. Re-run the two 3.5" generators at the end to confirm nothing regressed (`0` WARN, exit 0).
6. Write your report to **`FB-SIZE-REPORT.md`** in the repo root: per folder — model used, build
   result, what you changed in its `size_cfg.py`/notes, which WARN you fixed and how; plus a short
   list of anything you could not confirm without the parent running the gates.
