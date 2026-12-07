# tiny-checkers-h20 — make.fun tiny-checkers bounty

Checkers engine for the make.fun tiny-checkers bounty. Champion `sp51`
(H12 net) is verified; the H20 upgrade is in progress (plan being written by
a second agent — the H20 plan file lands here when it is done).

## Rules that bind everything
- `main.py` ≤ **4,096 bytes**; repo ≤ 8,192 bytes; OSI licence.
- Trial: ≤ 24 games, adaptive ladder, 360 s thinking, ≤ 10 s/move, 1 CPU / 512 MB.
- Final: top 46, 7 fresh scored instances, replayed for determinism, rank = mean Elo.
- Prize $250 USDC, 10 places. Deadline to submit: **2026-12-08 07:30 Tehran**.

## Current state (measured, 2026-12-07)
- **Champion `sp51`** (`engine/v3_sp51.py`, packed 4,072 B, 24 B spare):
  Manus grade-local 5-run mean **~1594 Elo** (1637/1643/1599/1569/1521),
  replay matched; think 202–208 s (3 of 5 runs over the 205 s live-safe cap).
  L8 (96 pairs, fixed nodes) **0.4453**. Net H12_Q24 CReLU PST, 12/12 alive.
- **Fallback `sp46`** (`engine/v3_sp46.py`, 4,027 B): Manus 4-run mean ~1606,
  think ~241 s (above cap). Untouched — do not modify.
- **H14 plan** (`plans/H14-plan-2026-12-07.md`): sp51 host + H14_Q24 net,
  4,029 B (+67 B spare), remove-nothing, Gen-2 training. Fallback track.
- **H20 track** (`plans/neon-h20-*.md`): H20_Q24 needs 199 B over cap;
  lossless stack gets it to 4,222 B; 6 free removals (CAND6) get it to
  4,067 B nominal / 3,915 B micro-trained real. CAND6 passed its 192-game
  H2H at −9.0 Elo (gate was ~−10). L8 confirmations in progress.
- **Training data**: Gen-2 only — 16,912,390 raw / 12,465,299 kept labels
  (NOT in this repo — 916 MB; regenerate the upload tarball from the shards).
  Trainer is CPU-only C++ (`trainer/train_twotower_v2.cpp`).
- **Kaggle auth is currently unavailable** — re-authentication is needed
  before any training upload.

## Layout
- `engine/` — champion + fallback sources, packed build, net JSON
- `pipeline/` — minify / pack / verify / engine loader
- `trainer/` — Gen-2 two-tower trainer (C++, CPU-only)
- `eval/` — L8 fixed-node harness (Node + Python)
- `kit/` — bounty rules, competition config, starter, SDK (harness tarball
  excluded — binary; see `kit/RULES.txt` and `kit/competition.yaml`)
- `plans/` — H14 plan + H20 work prompts (H20 plan file to follow)
- `results/` — L8 baseline for sp51
- `docs/` — loop log (iteration history)

## What is NOT here
Training data (916 MB), run transcripts, Manus grade packages, credentials.
No secrets of any kind are in this repo — verify with the redaction rule:
zero personal identifiers (including wallets) before any submit.
