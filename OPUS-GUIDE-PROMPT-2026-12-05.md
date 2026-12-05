# Opus task: step-by-step guide to make this checkers engine stronger, faster, more efficient, and smaller

## Files (read these first)

- **Champion engine (highest-rated version, the subject of this guide):** https://github.com/Poorya0128/tiny-checkers-01-prompt-kit/blob/main/engine-v2-champion.py
- Variant U (4,311 B packed, root unified into S, EGTB/malus/aspiration dropped): https://github.com/Poorya0128/tiny-checkers-01-prompt-kit/blob/main/engine-v2-unified-4311.py
- Variant M (3,986 B packed, under cap, killers/history/static-pruning also dropped): https://github.com/Poorya0128/tiny-checkers-01-prompt-kit/blob/main/engine-v2-min-3986.py
- Repo: https://github.com/Poorya0128/tiny-checkers-01-prompt-kit

## What I need from you

Write a **detailed, step-by-step implementation guide** (ordered, concrete, code-level) for the Python checkers engine in `engine-v2-champion.py` in this repo, covering all four goals:

1. **Increase playing strength** (Elo) — target: beat the current #1 at Elo 1660.
2. **Increase speed** (nodes/second) without changing move choices where possible.
3. **Improve efficiency** (better search per node: pruning, ordering, time management).
4. **Reduce packed size below 4,096 bytes** (currently 5,223 B packed for this exact code) **without losing strength or speed**.

For every step: what to change (exact code location), why it helps, expected delta (Elo / NPS / bytes), risk, and how to verify it (A/B protocol below). Order steps by value. Flag anything in the current code that is a bug or a landmine.

## Competition context (make.fun "tiny-checkers-01")

- Deliverable: public GitHub repo, OSI licence, `main.py` ≤ **4,096 bytes**, whole repo ≤ 8,192 bytes. An LZMA self-extracting stub (`#coding:l1` + `lzma.decompress` + `exec`) is allowed and is what we use; the 4,096 cap applies to the packed file.
- Grader: Python 3.13, stdlib only, **no internet**, deterministic (two runs byte-identical), 1 CPU / 512 MB, up to 24 games per trial, **360 s total thinking time per trial**, ≤ 10 s per move, wall 1,410 s. Draw at 40 quiet plies or 400 plies.
- Scoring: mean Elo over a house-engine ladder (7 rungs). Final: top 46 on practice board play 7 fresh final instances. Prize $250 over 10 places; reward requires mean Elo above house baseline.
- **Deadline: 2026-12-08T04:00Z. Freeze: 2026-12-07T12:00Z.** Max 1 submission/day, 5 total; last submission before deadline is the final entry.
- Current #1 on the live board: **Elo 1660** ("Pair-NNUE v29b"). Top 20 all ≥ 1600. Aim ≥ 1700 mean to be safe.
- House ladder rungs (fixed-node house engine): 32k nodes = 1285, 125k = 1385, 32k with 1-man handicap = 1586, 125k+1 = 1691, 32k+2 = 1886. The decisive games are the 1-man-down ones.

## The engine (engine-v2-champion.py — highest-rated version)

36-bit padded bitboard, negamax alpha-beta with TT (dict, tuple keys in later variants; this file uses int keys), killers (2 slots × 512 plies), history with gravity, capture quiescence via depth-0 capture extension, single-reply extension (depth −1 only when >1 move), PVS, LMR (2-ply: red = 1 + (d≥5 and i≥6)), IIR, reverse-futility + razoring + forward futility (static eval at d≤2), aspiration windows (±30 from depth 4), soft-stop at 48% of node budget when best move stable, kings-only EGTB (2K-vs-1K + 1K-vs-1K exact DTC, built at startup ~0.6 s), NNUE-style eval: 128 binary inputs (side-to-move frame, 4 sets × 32 squares), H=14 hidden, clamp 0..Q, PSQT term, quantized Q=32, SWAR big-int eval with 16 subset-sum tables per side (TAB), weights packed in string NW (1 char/weight, mod-86 delta) + list NB (B1q/W2q/B2q). Clock: node banking, G=620,000 total budget units, HI=140,000 per-move cap, budget = min(HI, max(415, bank // max(10, 28−moves))), bank grows 6200 × (8/28/122) per move by opponent rating tier. Contempt DR by handicap/rating. HTTP game loop via urllib.

## All measurements on this version (Manus sandbox, 6 ARM cores, unless noted)

### Ratings (fixed-node, equal nodes vs house engine)
- Base net engine (fixed H14 net, before NEW-5): even @32k, 156 games: 104W/51D/1L, mean 0.830 → **~1561 Elo** (house-32k rung 1285). Even @125k, 78 games: 50W/28D/0L → **~1650** (house-125k rung 1385). One-man-down @32k, 76 games: 45W/24D/7L, mean 0.750.
- NEW-5 (razoring + forward futility + 2-ply LMR + fail-high abort fix) A/B vs base, 312 games @16k: **0.556 ≈ +39 Elo fixed-node**. NPS cost ~13% (82k → 72k on this VM) → net timed gain ≈ +27.
- **Champion estimate: ~1588 fixed-power; timed competition estimate ~1620–1650.** Gap to #1 (1660): ~10–40 Elo.

### Ablations (312 games @16k each, B = ablated)
- No EGTB: 0.494 ≈ **−4 Elo** (noise ±15). EGTB worth little at 16k in these openings.
- No history-malus: 0.505 ≈ **+3 Elo** (noise). Malus worth ~0. (Malus already removed in later variants.)

### Speed (50 bench positions, this VM, fresh TT per position)
- Champion: ~80k NPS @16k. Profile: S() 33%, NNEVAL 15%, move-sort key 14%, GEN 8%, CAPSRC 6%, MAKE 4%.
- An exec-unrolled NNEVAL prototype (struct.Struct('<15H').unpack + 4096-entry clamp LUT) measured **+14.2% NPS** (69.1k → 78.9k) with bit-identical eval, at **+92 packed bytes**. Not yet integrated.

### Net training facts
- Trainer bug found & fixed 2026-12-05: an L2 penalty added to W2 gradient in BCE mode crushed W2q to ±1/±3 (hidden layer dead). All nets trained before the fix are degraded linear PSQTs — do not use.
- Fixed nets retrained on 2,005,689 Gen-1 labels (MSE, 60 epochs): **H12 val 0.006020, H14 val 0.005947** (broken was 0.0078; old Python-trained net 0.006492). Head-to-head H14 vs H12 (312 games @16k): H14 **0.534 ≈ +24 Elo**. H14 confirmed.
- Path B trainer (SCReLU h=c², 4 phase buckets, STE-QAT, λ-blend target) on Gen-1 data: H16 Q16 val 0.003804 but A/B vs champion **0.492 ≈ −6 Elo**; Q32 variant 0.484 ≈ −11. **Path B rejected on Gen-1 data** — real test is Gen-2 data (below). H18 and λ=0.75 variants worse on val.
- Gen-2 datagen RUNNING (teacher = fixed H14 net in Node, 64k nodes/label, 55/35/10 mix, labels only plies ≥7, stop 2026-12-06T06:00Z): teacher gates even @100k vs house-250k: 0.753 (pass, bar 0.68); one-man-down: 0.322. Projected ~4–5M labels from 4 AWS servers (an 8-worker AlwaysData box was lost mid-run). **Net decision point: 2026-12-06T06:00Z** — candidates: Path B H16 Q16 λ0.85 on Gen-2, H14 old recipe on Gen-2, maybe +25% Gen-1 mix.

### Size (packed, LZMA FORMAT_ALONE lc∈{2,3}, dict 1–4 MB, nice_len 64/273 sweep, latin-1 triple-quoted stub)
- Champion as-is: **5,223 B** (after lossless golf: AST rename, tokenize rejoin, suite inlining, expression golf — all verified 50/50 identical moves + exactness 1000/1000 + perft 1–6 clean). Cap is 4,096 → **1,127 B over**.
- NW weights re-encoded (drop 120 dead weights — own-men promotion squares 28–31, opp-men 0–3; predictor (row[f−4]+row[f−1])>>1 mod-86, zigzag@40): NW LZMA 1,146 → **1,043**. At its floor (predictor variants and greedy neuron ordering tested, ≤3 B gain).
- Lossless golf floor measured ≈ **4,300 B** (4,311 with buildnet inlined + tuple TT keys). Under-cap requires feature drops:
  - Variant U (4,311 B): EGTB dropped, malus dropped, aspiration dropped, root unified into S(ply=0). A/B vs champion (312 @16k): **0.481 ≈ −14 Elo fixed-node**, NPS −8%.
  - Variant M (3,986 B, under cap): U + IIR/RFP/razoring/futility dropped + killers dropped + history dropped. NPS 103k (+39% vs champion). A/B vs champion still running at time of writing.
- A scoped 1-char renamer (per-scope names) measured WORSE than global rename under LZMA (5,456 vs 5,388) — LZMA prefers repetitive names. python-minifier also worse (4,333 vs 4,301 pipeline).
- exec-unrolled NNEVAL: +92 B, +14.2% NPS (bit-identical). Variant M + exec-eval ≈ 4,078 B.

### Verification protocol (every change must pass)
1. `t_net.py`: integer eval == float net on 1000 positions + colour symmetry 1000/1000.
2. Perft depths 1–6 vs house ground truth [7, 49, 302, 1469, 7361, 36768].
3. 50-position bench: move+score identical to previous version (for lossless changes).
4. A/B: 312 games @16k nodes (156 ballot pairs, both colours) vs current champion; report mean + W/D/L. Noise ≈ ±15 Elo at this size.
5. NPS: 50 bench positions @16k, fresh TT per position.
6. Packed size via the packer above; final packed file must compile and round-trip.

## Known landmines (do not reintroduce)
- `minify` rename must keep: PARSE/THINK/NNEVAL/GEN/MAKE/S/EVAL/TT/H/KIL/P/VALID/PROMO/SQ/DR/ME/MAXPLIES/NODES/LIMIT/WIN/INF/G/HI/LO/NH/Q/NW/NB/TAB/BASE/W2q/B2q + builtins.
- TT mate-score ply adjustment threshold is 7000 (EGTB scores are 8000−d·8−ply); draw score DR applies on quiet-40 and 400-ply.
- The `static` futility block must check `beta == alpha+1 and abs(beta) < 7500` and no captures available, or it discards wins.
- Root fail-high handling: promote `cur` before widening window, or the best move is lost on abort.
- Clock: HI=140k and G=620k were calibrated so a 24-game trial fits 360 s on the grader CPU (grade-local calibration still pending — dial to ~85% of budget).

## What to deliver
The step-by-step guide, prioritized, with per-step: change, location, expected Elo/NPS/byte delta, risk, verification. Pay special attention to: (a) closing the 10–40 Elo gap to 1660 (Gen-2 net, contempt DR tuning, clock calibration, search tweaks), (b) getting under 4,096 B with the least Elo loss (which drops are cheapest per byte, any lossless tricks we missed), (c) NPS wins that don't change move choice (eval unrolling, sort-key, movegen).
