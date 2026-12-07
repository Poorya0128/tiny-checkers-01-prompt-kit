# candidate/ — H20 candidate build (NOT final)

These are the real H20 files Neon produced in the resume3 run. They are
**candidates, not the final build**:

- `H20_CAND6_real.py` — H20 net + CAND6 removals, with the MICRO-trained
  H20 net (`nets/H20_Q24-micro.json`, trained on a small Gen-2 sample only).
  Packed: 3,915 B (+181 B spare). Verify: perft/exact/sym/match/det PASS,
  MOVES_HASH=0f8ca182788b.
- `H20_CAND6_nom.py` — same, with the nominal (placeholder) net: 4,067 B.
- `H20_CAND6_ident.py` — ident-tree variant for NPS comparison.
- `H12_CAND6.py` — the H12 host with the same 6 removals (the engine that
  was H2H-tested): 192 games vs sp51, 27W/133D/32L, **−9.0 Elo** (gate ~−10,
  passed first try). MOVES_HASH=f940f47648ba.
- `.mv4.py` files are the minified intermediates; the packed `.pv2`/`.pv3`
  files are excluded (latin-1 binary payload, not UTF-8 — rebuild with
  `../../pipeline/pack_v2.py`).

## What is STILL missing (honest status)

- **The final trained H20 net does not exist yet.** The micro net above was
  trained on a small sample only. The full Gen-2 training (16.9M raw /
  12.47M kept labels) has not run — Kaggle auth is currently unavailable.
- **The H20 plan file is not written yet.** Neon is still running the L8
  confirmations; the plan lands in `../plans/` when it is done.
- **Correction 2026-12-07 22:19:** L8 96-pair for `H12_noKL` alone scored
  **−21.7 Elo** (22W/136D/34L, mean 0.4688). The earlier +12.7 Elo claim
  for killer removal came from H2H screening only and is NOT confirmed by
  L8. The L8 test for the full CAND6 set is still running — that is the
  decisive number.
