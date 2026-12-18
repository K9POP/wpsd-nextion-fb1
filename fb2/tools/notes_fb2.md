# fb2 — "Digital Hotspot Dashboard" (variant of fb1) — per-page notes

**Pass 6 (polish, Opus, from `ref-fb2.jpg`).** This pass was written WITHOUT running
Python. The sandbox blocks execution and reading fb1's helper sources. The
reference image and the previous pass's previews were readable. Only fb1 helper
calls already used (and proven) by pass 5 are used. Fits were computed from
pixel widths measured in the pass-5 previews. Run `python3 fb2_plate.py` and look
at `out-fb2/preview-all.png` before applying. Pass-5 files are in `v1/`.

Shared rules (same as fb1): the plate holds art and captions only. Every live box
sits on a flat fill equal to its bco (`check()` tests this pixel by pixel). Fonts
are font-00..07 only. Pictures are replaced in place (`replace_pictures`). Bg
plates are appended at the end of the picture list. Hidden scratch comps sit on
10×10 footer-colour spots. No sample or fake values go into any plate.

## What's shared across the set (new in pass 6)
- **Mode tiles** (`mtile`), in the reference's style: a dark body tinted with the
  mode colour, a mode-colour frame with a top sheen, a coloured label and a small
  static sub-caption (TIER II, ICOM DV, C4FM, PHASE 1, 6.25 kHz, DAPNET, OPEN).
  Page 0 puts a status dot under each tile. The same tiles appear on page 0, the
  mode-page strips, the Info row, the WPSD splash and the footer mode badge.
- **Mode colours** follow the reference: DMR sky blue, D-STAR violet, YSF orange,
  P25 red, NXDN teal, POCSAG yellow, M17 silver.
- **"MODE: <name>" band** on every mode page (reference-style inline label).
- **Caller callsigns are yellow** (the reference's K1ABC); names and countries are
  white; RSSI and BER values are green.
- **Fit fallback:** `fit_fallback()` runs fb1's `check()`. If it reports a width
  overflow on a listed comp, that comp switches to a Roboto Mono font and is
  checked again. The run prints `note: <Page>.<comp> switched to …` when this
  happens.

## Page 0 — MMDVM (dashboard)
- **Top bar:** logo | t4 callsign (Jost 24, yellow, box 146..302) over a
  "DIGITAL HOTSPOT" sub | t2 in the well at 311..476 (166 px, as before) + WiFi /
  WPSD glyphs.
  **t4 fit fix:** Jost 32 'VA3ABCDEFG' was about 200 px. Jost 24 measures about
  150 px in the 157-px box. If check() still disagrees, it falls back to font-05
  (RM24 = exactly 144 px).
- **t1 status moved off the top.** It is now a slim STATUS line just above the
  footer (y 257..278): green dot, "STATUS" caption, then t1 in Jost 16, white,
  396 px wide. The big top band is gone.
- **Hero:** RX t30 / TX t32 blocks moved up to y 48..119 (same RM40 boxes, 224 px).
- **SYSTEM STATUS:** each row is icon | small caption (LOCATION / IP ADDRESS /
  CPU TEMP) over the live value (t31, t3, t20 in Jost 24, box 194 px). The icons
  are a pin, a network glyph and a CPU chip. There are still only three rows.
- **DIGITAL MODES:** an aligned 4×2 grid. All tiles are 49×36 with 8-px gutters,
  and the columns line up in both rows. Each tile has a green dot under it. The
  8th cell keeps the grid square: it is the same frame, dimmed, holding the
  reference's broadcast-tower emblem.
- **Footer:** unchanged (b0/b1/b2 + t203–t205, "73 · Ham Radio / Connects the
  World", globe). t200/t201/t202 stay hidden at 304/316/328,288.
- **Decoration, not data:** the tile dots on page 0 are static. src35 has no
  per-mode enabled flag on page 0, so they don't show which modes are enabled.
- **Left out on purpose:** MODE/TG/SLOT, RSSI/BER/LOSS, uptime/network,
  BrandMeister, LAST HEARD and the SIGNAL bar. No page-0 field exists for any of
  them.

## Mode pages (DStar, YSF, P25, NXDN, M17)
- **Band:** "MODE: <name>" in the mode colour | caption comp + t1 destination
  (geometry unchanged: 202..469, RM32).
- **Hero** (green frame): mic + "ON AIR" header, flag well p1, t0 caller in RM40
  **yellow**, rule, t200 country in Jost 24 **white**.
- **Metric bar:** one full-width bar with dividers at x 149 / 260, like the
  reference's RSSI | BER | LOSS row (there is no LOSS field). RSSI value 6..145
  (green), BER 152..255 (green), third cell value 264..475 (212 px).
  **YSF.t2 fit fix:** 'at AMERICALINK' in RM24 is 201.6 px, so it now fits.
  font-04 is the automatic fallback. An art caption ("ORIGIN") now uses the same
  size and weight as the comp captions (RSSI/BER/VIA).
- **Strip:** 7 tiles, 62×30 at a 68-px pitch. The active mode is lit with a green
  dot; the others are dimmed with grey dots. This matches the reference's
  green/grey dots.
- **Footer:** fb1 `mode_footer`. The badge area (cropped into the mode-logo
  picture) is redrawn as an fb2 tile.
- Field numbers are unchanged (DStar RSSI t3 / BER t4; YSF t3 / t4; P25, NXDN and
  M17 t2 / t3). M17's logo picture is p2.

## DMR
- **Band:** "MODE: DMR" | divider at 92 | t300 "TS1" (96) + t1 (128..277, RM24,
  worst 'TG 3112345' = 144 px) | t304 "TS2" + t3 (unchanged).
- **Cards:** the header now reads "● SLOT n" in the slot colour. The callers
  t0/t2 are **yellow**, the alias t9/t8 is white, and RSSI/BER values are green.
  All other geometry is unchanged from pass 5 (fits were known good).
- No tile strip (no room). The footer badge is the fb2 tile.

## POCSAG
"MODE: POCSAG" band + t0 RIC (now yellow). Message panel t1 is unchanged (460×162,
Jost 24, isbr, 200 chars). The pager glyph is in POCSAG yellow. The badge is the
fb2 tile.

## Info
Same content. The mode row uses the fb2 tiles (all lit, 62×27, same 68-px pitch as
the mode-page strips). b0 Home + t200 are unchanged.

## WPSD
fb1's splash with its dim ramp is untouched. The badge row (band 36..443 ×
262..292) is replaced with fb2 tiles, but only when the background in that band
is one flat colour. The script samples 8 points; if they differ, it keeps fb1's
badges and prints a note.

## Risks / to verify on first run
- t4 in Jost 24 is an estimate (about 150 of 157 px). The fallback covers it.
- SYSTEM STATUS: the last value box ends at y 250 and the panel edge is at 253.
- The footer badge redraw assumes the fb1 footer fill is `panel` around
  `A.BADGE` (the same fill the hidden tolets0 sits on).
- The WPSD band coordinates were read off the pass-5 plate by eye.
- A long QTH in t31 still clips (194 px of Jost 24, about 14 characters).
