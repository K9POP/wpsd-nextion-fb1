# FB1 + FB2 rework — all screen sizes, corrected info, light top-bar animation

You are reworking TWO WPSD/MMDVM Nextion themes in this repo (K9POP/wpsd-nextion-fb1, cwd = repo root):
**fb1** (dark-blue "modern" dashboard, v1.1) and **fb2** (polished fb dashboard, aligned tile grid).
Same aesthetic stays: dark-blue modern dashboard, existing palette, fonts and structure. Read the repo
first — the notes files are the rule source.

## STEP 1 — read these before designing (mandatory)

- `README.md` — repo layout, the per-theme table, the size tables, the UNTESTED-on-glass disclaimer wording, build + flash commands.
- `fb1/tools/fb_notes.md`, `fb1/tools/fb_plate.py`, `fb1/tools/fb_plate_all.py`, `fb1/tools/apply_fb2.py`, `fb1/tools/fb_all_layout.json`, `fb1/source/` (app.toml, defaults.toml, pages/*.nx + *.page.toml)
- `fb2/tools/notes_fb2.md`, `fb2/tools/fb2_plate.py`, `fb2/tools/apply_fb2theme.py`, `fb2/tools/fb2_layout.json`, `fb2/source/`
- The multi-size port pattern already used in this repo: `LCARS-Ultra/tools/notes_lcars-ultra.md` and every `LCARS-Ultra-*/tools/size_cfg.py` + their folders (`source/`, `hmi/`, `tft/`, `previews/`, `tools/` incl. `size_cfg.py`, `extra-fonts/`).
- Preview images: `fb1/previews/preview-all.png`, `fb2/previews/preview-all.png` (and the per-page plates) — the look you are preserving.
- The WPSD host contract for the live fields is documented in the fb1/fb2 notes (component names t0..t31/t200..., flags p1/p2 + country, tolets, timers). Keep those names and meanings.

## What to deliver

### A. Rework fb1 and fb2 — all correct information on all screens
Redo both themes in the SAME aesthetic, but audit and fix every page so that EVERY live field the
WPSD host sends is present, correctly labelled and complete on ALL 10 pages:
MMDVM, DStar, DMR, YSF, P25, NXDN, POCSAG, M17, Info, WPSD.
Known wrong captions from the src35 base (fix them): DStar `UR` / `VIA` (src35 had MY on t1, UR on t2);
M17 t1 is DEST not SRC; P25/NXDN/M17 dest + RSSI + BER; YSF t2 ORIGIN; POCSAG RIC + message; the flags
(p1/p2 + t200 country + tolets) on every voice page; the DMR TS1/TS2 field map from `fb_notes.md`.
Make the field set consistent across pages and keep all existing traps in mind (DMR t8–t11 new components,
DMR.load only clears t0–t7; M17 logo is p2 not p0; picture indices must never be inserted in the middle
of app.toml's pictures list — append at the end; text widths checked with TTF metrics).

### B. All screen sizes (per-size folders, like LCARS-Ultra-*)
Keep `fb1/` and `fb2/` as the 3.5" (NX4832K035, 480x320) build and ADD per-size folders:
`fb1-2.4/`, `fb1-2.8/`, `fb1-3.2/`, `fb1-4.3/`, `fb1-5.0/`, `fb1-7.0/` and the same for `fb2-*`.
Screen facts (same as the LCARS-Ultra-* folders — copy their sizes/size_cfg.py structure):
- 2.4" NX3224K024 / 2.8" NX3224K028 — 320x240
- 3.2" NX4024K032 — 400x240
- 4.3" NX4827K043 — 480x272
- 5.0" NX8048K050 / 7.0" NX8048K070 — 800x480
Each size folder gets: `tools/` (generator + `size_cfg.py` with that folder's canvas, flags,
font scale, RENDER name), `source/` (Nextion project generated for that canvas), `previews/`,
`notes_fb*.md` (starting with the UNTESTED banner wording the LCARS Ultra size folders use).
Make the generator size-aware the LCARS Ultra way (one generator reading `size_cfg.py`), not 6 forks of
the code.

### C. Light animation — blue and red sections at the top swirling around the box
Add a subtle, clean animation to every page: the blue and red sections at the top of the screen
(from the existing top bar) should drift/swirl around the top box in a loop (e.g. two short colour
blocks travelling around the top frame via a Nextion timer + small picture swap or component moves).
Rules:
- Keep it clean and simple, do NOT change the design layout (same geometry, fonts, captions).
- Cheap: one timer at a low tick (≈3–6 ticks/s max), few small pictures appended at the END of the
  picture list; no flicker on data text; the animation must not touch the live text components
  (host writes them) and must not fight the page redraw.
- Everything must run on the 3.5" and on every size folder (scaled with size_cfg.py).

## How the build works (you write files; the parent builds)
- **Write files only. Do not run Bash, python or nxwright — they need approval and will be refused.**
  The parent runs the generators (`python3 fb*_plate*.py` / your gen scripts), `nxwright check`,
  `nxwright compile` (hmi), and the tft compile (gcc/tft compile path used in the repo notes).
- Gates the parent will run: generator exits clean (no WARN left unaddressed in yours), `nxwright check <folder>`
  → 0 errors / 0 warnings, hmi unlocked (header `...004f2100`, `--no-lock`), tft < 32 MB, previews regenerated.
- Deterministic output: the generator must regenerate source+previews from the layout JSON/py alone.
- Update `README.md`: add fb1/fb2 per-size rows to the size table and state (like LCARS Ultra) that only
  the 3.5" build has been tested on real glass, the other sizes are untested.
- Keep names: `fb1/tft/fb1.tft`, `fb2/tft/fb2.tft`; per size `fb1-2.4/tft/fb1-2.4.tft` etc.

## Final report (write it to `FB-REWORK-REPORT.md` in the repo root)
Number the sections: 1) info audit — field-by-field list per page (was → now), 2) per-size port notes —
what scaled and what was cut at each size (with the numbers), 3) animation — how it works (timer, pictures,
ticks/s), 4) gates the parent must run, 5) limitations/untested.
