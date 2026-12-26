# lcars3 — LCARS 2 body + LCARS 1 top bar

A hybrid of `lcars2` and `lcars1`: the entire v2 body (all 10 pages, 116 real
components, names/numbers unchanged) with LCARS 1's full-width top bar added
in place of the per-page rail cap.

## The bar

- ~26 px tall, full width (y 2..28), drawn on every page.
- Orange elbow at the far left, sharing the page's left rail.
- Black mode-title segment (page name).
- Gold segment carrying `t2` — the live clock WPSD's NextionDriver writes.
  On the MMDVM page `t2` already sat in this spot, so nothing moved.
- Peach bar then a tan capsule terminal on the right.
- Colours are the v1 names ported into the v2 palette: orange `#F89830`,
  gold `#F8CC60`, peach `#F8CC98`, tan `#C89860`, `ltblue` = `#9999CC`.
- Bar pixel runs measured against `lcars1` v1 MMDVM row 13 match
  (orange 111/109, gold 40/38, peach 60/60, tan 30/29).

## What moved for the bar

- Voice pages: `ROW0, PITCH = 158, 40` (was `130, 42`) and the thin bar above
  the tabs returns to `y 130..154`; the last route row ends at y ≤ 238.
- WPSD splash: title 96→80 px re-anchored between bar and subtitle.
- DMR: TS1/TS2 reflow (19 comps); other edits are small (≤4 per page).
- `nxwright check`/px-lint: **0 hard warnings**; 8 soft chrome-share notices
  (31–36 %) because the bar adds chrome — expected, LCARS 1 was far higher.

## Regenerate

```bash
cd <this dir>
python3 lcars_plate_v2_bar.py       # plates -> out-lcars-v2/, lcars_layout_v2.json
python3 apply_v2bar.py              # patches src35 copy -> ~/downloads/nextion/render/lcars1v2
nxwright check <render dir>         # 0 errors, 0 warnings
nxwright build <render dir> <out.hmi> --overwrite --no-lock   # --no-lock: pages stay editable in Nextion Editor
nxwright compile <out.hmi> <out.tft> --overwrite
```

Script history: the bar port was written by DeepSeek (`deepseek-v4-pro`,
`lcars_plate_v2_ds*.py` superseded versions not kept); two local patches
fixed residual collisions (voice-page row overlap, WPSD title overflow).
Pristine v2 backup: `/tmp/v2base/` (not in repo; v2 source lives in `lcars2/`).
