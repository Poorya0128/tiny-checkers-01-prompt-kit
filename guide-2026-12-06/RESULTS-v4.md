# Attempt at a 1660+ build: results (2026-12-06, 14:40 UTC)

Persian version with the same content: [`RESULTS-v4-FA.md`](RESULTS-v4-FA.md).

## Bottom line

- **No build reached 1660.** The best build under the cap is **v4**: `main.py` in this folder, 4,073 B.
- **v4 measured:** 1533.8 ± 11.3 mean Elo over 16 paired full-ladder trials (kit scorer). v3 on the same 16 seeds: 1528.2 ± 11.9. Paired difference **+5.6 ± 7.3**.
- **On L8:** +0.023 ± 0.014 over v3 (384 paired games). The only change from v3 is handicap contempt `DR` 20 → 40.
- **Why 1660 is out of reach now:** in the kit's `calibration.json`, the house at **8M nodes** is rated **1583** and scores 0.461 vs L8 and 0.335 vs L9. We already score about 0.43 / 0.30. 1660 needs far more than an 8M-node material search. Roughly, the L8 win/loss ratio would have to go from about 0.4 to about 2.3. Nothing tested today came close.
- **The #1 board score is probably partly luck.** The board shows one practice trial per entry, and a trial's SE is 58–70 Elo.

## Method

- **Fixed house seeds.** `tools/pool.py` turns the practice instance into a scored one (futility off) with `house_seed = sha256("pair-<seed>")`. Two engines on the same seed meet the same house variations, ballots and colours. Usage: rung mode with `ptally.py`; full ladder (`ALL`) with `rescore.py` + `etally.py`. 16 jobs take about 13 min on 8 threads.
- **Node net screen** (`nettools/`): the house search with your net as eval, at 64k nodes, vs `nodes-32k+1`. 960 paired games in 7 min, paired SE ≈ ±0.011, about 5× the Python rung-test throughput. The current net scores 0.439 there, close to the Python engine's 0.41–0.46.

## Results (paired, fixed seeds)

### L8 vs v3

| Variant | Games | Score | Paired vs v3 | Packed B |
|---|---|---|---|---|
| v3 | 384 | 0.409 | | 4,070 |
| **v4 (contempt 40)** | 384 | 0.432 | **+0.023 ± 0.014** | 4,073 |
| contempt 70 / 110 | 192 / 192 | 0.406 / 0.445 | −0.008 / +0.031 | |
| c2 = champion search, no EGTB | 384 | 0.438 | +0.029 ± 0.016 | 4,503 |
| v5 = champion root + contempt 40 | 384 | 0.435 | +0.026 ± 0.017 (vs c2 −0.003) | ≈ 4,300 |
| v5q = v5 + Q16 net | 384 | 0.421 | +0.012 ± 0.017 | 4,088 |
| root aspiration | 192 | 0.424 | +0.010 ± 0.023 | |
| no static pruning | 192 | 0.398 | −0.016 ± 0.024 | |
| piece-count eval scaling | 192 | 0.404 | −0.010 ± 0.023 | |
| **2× nodes / 0.5× nodes** | 192 / 192 | 0.438 / 0.357 | **+0.023 / −0.057** | |
| flatter budget schedules | 192 each | 0.398 / 0.409 | −0.016 / −0.005 | |

**Correction to the earlier guide:** nodes do matter. The earlier "no visible effect" was an unpaired, noisy comparison.

### Even levels and full ladder

- L7 (125k): v4 0.716. Even contempt −60: −0.029 ± 0.022.
- L6 (32k): v4 0.646. A full budget for weak levels (`UL=122`): **0.820 (+0.174 ± 0.026)**. On the full ladder it gave −1.4 ± 12.6 vs v3 over 16 trials. Winning the early games moves the schedule to L7 sooner, where about half the games are draws.
- Full ladder, 16 paired trials: v3 1528.2, **v4 1533.8**, weak-level budget 1526.8. Max think under hyper-threading: 314 / 316 / 305 s.

### Nets (Node screen, 960 paired games)

| Net | Score | Paired | Note |
|---|---|---|---|
| net0 (current) | 0.439 | | |
| n1, λ=0.7 fine-tune | 0.442 | +0.004 ± 0.011 | outcome MSE −5% |
| n2, search labels only | 0.439 | +0.001 ± 0.010 | |
| n3, λ=0.3 | 0.444 | +0.006 ± 0.011 | **outcome MSE −8%, play unchanged** |
| Q16, naive rounding | 0.429 | −0.009 ± 0.011 | −197 B |
| Q16, coordinate descent (`qcd.c`) | 0.431 | −0.008 ± 0.010 | eval MAE 9.1 → 5.8 cp; ≈ −0.014 in the Python engine |

Fine-tune data: 1,807 new games (teacher at 64k nodes vs the house; 70% L8, 10% L9, 20% L7 starts), 160k positions with results (40k with 120k-node search labels), plus 900k anchor positions. **Lesson:** better outcome prediction does not mean better play. Gate every net by games.

## What to submit

1. Today: `main.py` (v4, 4,073 B). It played 24 full trials with no error (8 packed, 16 from source).
2. Run `grade-local --driver docker` first and read Σ `think_ms`. Here, with two trials per physical core, v4 used up to **318 s** of 360 s; on a full core it uses about 180 s.
   - If docker shows more than 290 s, change `6200` to `5600` (≈ −0.005).
   - If it shows less than 200 s, raise `6200` toward `9000` and `140000` toward `200000` (2× nodes ≈ +0.023 on L8).
3. Run `bundle --dry-run` and check that this session's transcript is found.

## With a Gen-2 net

1. Splice it into `engines/engine-v4-src.py` (`nettools/nwenc.py`, `splice`).
2. Screen it with `nettools/screen.sh` and continue only on ≥ +0.02.
3. Confirm with `tools/pool.py` on L8, seeds 1–16.
4. If a bigger net (H16–H18) wins but does not fit, Q16 via `qcd.c` frees about 200 B for about −0.01.

`main.py` (v4): 4,073 B, sha256 `7ecce098a92c211af97c9c3216a284adfd1e9598a71d4a05b10dca65872e84c0`
