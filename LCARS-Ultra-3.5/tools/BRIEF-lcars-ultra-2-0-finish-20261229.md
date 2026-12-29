# LCARS Ultra 2.0 — finishing pass (model targets, 3.5 g-tail, name) — 2026-12-29

Repo: /home/zacquel/builds/github/wpsd-nextion-fb1, branch main (local, DO NOT push). Work from the current
working tree (the all-sizes layout port is committed as 10df417).

## 1. Bug: two size folders target the wrong panel model

Check each LCARS-Ultra-*/source/app.toml `screen =`:
  - LCARS-Ultra-2.8: says NX3224K024 — must be **NX3224K028** (README size table is right: 2.8" = NX3224K028)
  - LCARS-Ultra-7.0: says NX8048K050 — must be **NX8048K070**
  (2.4 = NX3224K024, 3.2 = NX4024K032, 3.5 = NX4832K035, 4.3 = NX4827K043, 5.0 = NX8048K050, confirm all.)
The fb1/fb2 families solve this with `MODEL, ROTATION = "NX3224K028", 90` etc. in their size_cfg.py and write it
into app.toml at build. Do the same for the LCARS Ultra family: add MODEL (and ROTATION if app.toml has one) to
each LCARS-Ultra-*/tools/size_cfg.py (the 3.5 folder has no size_cfg — leave its path as is or add one if
cleaner), make apply_v2bar.py write the model into the generated app.toml, then **rebuild 2.8 and 7.0** (and any
other size whose app.toml changed) → source, hmi, tft, previews. Verify the compiled tft header / app.toml names
the right model. The bases stay the same geometry (2.8 uses the 320x240 base, 7.0 the 800x480 one); only the
model identity changes. Record it in the notes of the two sizes.

## 2. 3.5: the g tail of "Listening" is cut off

In 10df417 you fixed this on the six other sizes but left LCARS-Ultra-3.5 alone. Port the same fix to
LCARS-Ultra-3.5 and rebuild its previews, hmi (unlocked) and tft.

## 3. Brand name: "LCARS Ultra 2.0"

The user wants the new revision published as **LCARS Ultra 2.0**. Update README.md text wherever the theme is
named — the "Pick your screen size (LCARS Ultra family)" heading/intro, the theme table row `**LCARS Ultra**`,
the 3.5-themes paragraph, any other prose mention — so the theme reads as **LCARS Ultra 2.0** (say once that
this is the December 2026 revision: LCARS 3 arrangement + LCARS Ultra animations). Do NOT rename folders
(LCARS-Ultra-*/) or files (lcars-ultra-*.tft/.hmi) — only the display name. Add a line in
LCARS-Ultra-3.5/tools/notes_lcars-ultra.md that the revision is named LCARS Ultra 2.0.

## Gates + commit

Re-run checks on anything rebuilt: generator "checks: OK", nxwright check 0/0, hmi unlocked (10/10 pages
header_004f2100), tft compiles. Commit locally on main — do NOT push. Report per size: model in app.toml/tft,
tft bytes, checks, commit hash.
