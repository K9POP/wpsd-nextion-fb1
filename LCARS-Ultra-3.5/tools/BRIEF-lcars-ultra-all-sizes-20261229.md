# LCARS Ultra — port the lcars3-style layout to the other six sizes — 2026-12-29

Repo: /home/zacquel/builds/github/wpsd-nextion-fb1 (branch main). The 3.5" build was just relaid out in the
lcars3 arrangement (commit 0a27e87, folder renamed LCARS-Ultra → LCARS-Ultra-3.5, files
tft/lcars-ultra-3.5.tft and hmi/lcars-ultra-3.5.hmi — the rename is in the working tree, uncommitted; leave it
as is). The other six sizes still have the old Ultra round-2 layout:

  LCARS-Ultra-2.4  LCARS-Ultra-2.8  LCARS-Ultra-3.2  LCARS-Ultra-4.3  LCARS-Ultra-5.0  LCARS-Ultra-7.0

## Task

Port the new lcars3-style layout from LCARS-Ultra-3.5/tools to each of those six size folders, rebuild each
one, and update the docs. **Reference = LCARS-Ultra-3.5/tools/** (lcars_plate_v2_bar.py, lcars_kit.py,
panel_font.py, apply_v2bar.py, lcars_layout_v2.json, notes_lcars-ultra.md — read the dated entry that
describes the layout change).

The per-size copies differ from 3.5 on purpose — keep those adaptations when porting:
  - size_cfg.py (design canvas DW×DH, FLAG size, FONT_SCALE / FONT_ROUND, MIN_CAP, BIG_FONTS / SMALL_FONTS,
    RENDER name — e.g. lcars-ultra-24 for 2.4)
  - their base-src (SRC = ../base-src), their extra-fonts, their font ladders (LOW/STEP/_by_design_height etc.)
  - small-screen geometry: 2.4/2.8 are 320×240, 3.2 = 400×240, 4.3 = 480×272, 5.0/7.0 = 800×480.
  Do NOT copy 3.5 files over them blindly; adapt the new layout code to each size's own kit/size_cfg.

For each size: build (generator → apply → check → hmi → tft, same commands as that folder's notes_lcars-ultra.md),
re-generate its previews (plate/preview/blank/lit PNGs, anim-*.gif, preview-all*.png), confirm gates:
  generator ends with "checks: OK" · nxwright check: 0 errors, 0 warnings · hmi unlocked (all 10 pages
  header_004f2100) · tft compiles.
Check the previews of the small sizes (2.4/2.8 at 320×240) for clipping/overflow in the new layout and fix it.
Keep the host field contract identical per page (same component names/fields as before the change on each size).

Docs:
  - README.md: the **LCARS Ultra** theme row (line ~125) still describes the old round-2 layout ("left rail of
    mode tabs, elbow bars ..., 2×2 pills top-right"). Rewrite it for the new lcars3-style layout (see the 3.5
    notes dated entry), note the 3.5 folder is now LCARS-Ultra-3.5, keep the "only 3.5 tested on real glass"
    statement + the size table (already renamed).
  - each size's tools/notes_lcars-ultra.md: append a short dated entry (what changed, same rules applied).
  - do NOT touch LCARS-Ultra-3.5's built artifacts except the rename already done (you may rebuild it only if a
    shared file change requires it).

When everything is green: commit locally on main (do NOT push — I will push after verifying).
Report: per size — tft/hmi bytes, checks, any layout compromises for tiny screens, the commit hash.
