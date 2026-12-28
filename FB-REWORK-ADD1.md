# ADD1 — scope split: Opus does the design; a smaller model does the sizes later

Change of plan from the operator (applies to the pass that read FB-REWORK-BRIEF.md):

1. **YOU (Opus, --effort max) own the design work only:**
   - STEP A: the fb1 + fb2 rework — same dark-blue aesthetic, all correct info on all 10 pages
     (field audit + caption fixes + consistency), the light blue/red top-bar swirl animation,
     the 3.5" (480x320) build for `fb1/` and `fb2/`.
   - Make the generator **size-aware**: read a per-size `size_cfg.py` (the LCARS-Ultra-* pattern:
     DW, DH, FLAG size, font scale/round, MIN_CAP, fonts needed, RENDER name) so another pass can
     generate the other sizes from the same code with a different size_cfg.py — but do **not**
     create the `fb1-2.4 … fb1-7.0` / `fb2-2.4 … fb2-7.0` folders yourself.
2. **A follow-up smaller-model (Sonnet) pass will do the per-size port (STEP B)** using your
   generator + size_cfg.py. Leave it a clear NOTES section in `FB-REWORK-REPORT.md`:
   what the size_cfg.py must contain, which numbers scale and which are fixed, and the tight
   spots per page to watch at 320x240 / 400x240 / 480x272 / 800x480.
3. If you already started or finished per-size folders before reading this, keep them as drafts
   and say so in the report (the next pass will verify/redo them).
