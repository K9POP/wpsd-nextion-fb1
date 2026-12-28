# ADD2 — show the operator the result: previews of every page + the animation

The operator wants to SEE, once the work is done:
- the **screen layout for each page** — a `preview-<Page>.png` per page and one `preview-all.png`
  contact sheet per theme (as fb1/previews and fb2/previews already do today), regenerated for the
  new design at 3.5", and the same for every size folder once the size pass is done.
- the **animated screens** — proof of the top-bar swirl animation visible in a static medium:
  add to `previews/` an animation strip (e.g. `preview-anim-<Page>.png`: 4–6 frames of the SAME
  page captured at different timer phases, tiled side by side and labelled with the tick/time) and,
  if your generator can emit one, an animated GIF `preview-anim.gif` (the same frames, looped).
  This is for the operator to review the motion; it is NOT the HMI itself.
- Make the generator able to render a page at a chosen animation phase (a phase parameter used only
  by the preview renderer) so the strip is deterministic and regenerable, not hand-stitched.
- Note the same in FB-REWORK-REPORT.md: how to regenerate the previews (`python3 tools/...`), and
  that the parent will show them to the operator.
