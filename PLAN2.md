# PLAN2.md: phase 2, from v1 (Elo 1097) to a trained evaluation

This plan extends `PLAN.md` (v2); everything there still holds unless this file overrides it. The executor is Muse,
in the same session that built v1. Section numbers like "PLAN §4.4" refer to `PLAN.md`.

Starting point, as reported:
- v1 is committed. Perft is exact and Appendix B passes.
- N = 83,033 nodes/s; refbench T = 0.968 s; G = 490,000, HI = 83,000, LO = 415.
- Packed `main.py` = 3,792 bytes, from 11,289 bytes of readable source.
- One ladder trial: Elo 1097 (4W/14D/6L), replay matched.

---

## 0. Verdict (read first)

**Can a small trained net beat our handcrafted eval in the time left on 1.5 CPUs?** Yes, it is feasible to *build and
test* one, and it is the only lever large enough to matter. Three facts make it feasible:
1. **The teacher is the kit's own house engine, run in Node.** It searches about 2M nodes/s, roughly 25× our Python
   engine. The planner measured house-vs-house games at 32k nodes per move, with quiet positions labelled by a
   250k-node house search (depth about 12–14): **29,000 labels per hour per core** on a Xeon 8488C. Run in the
   background at low priority on the VM, that should give about 180–300k labels overnight. Our own engine as a teacher
   would be about 25× slower and weaker.
2. **Training is cheap in pure Python.** A sparse SGD step for a 128→12 net takes 17.5 µs per sample, so one epoch over
   200k samples takes about 4–6 s. numpy is not needed.
3. **Inference is cheap with big-int SWAR.** One eval of a 12-unit net costs about 3 µs (planner-measured), similar to
   the current handcrafted eval. A plain-list implementation costs 14 µs, so do not use lists.

**Is > 1640 plausible?** No. The leaders spent more wall time (29 h for #1), more compute and several training
generations ("Gen-3", "v29a"). Honest expectations:

| Outcome | Estimate |
|---|---|
| Tier-0 search upgrades (PVS, LMR, threat extension) | +40 to +100 Elo, likely |
| Distilled net (H = 8–12), if it trains well | +100 to +300 over the handcrafted eval at equal time; about 60% chance it passes its gates |
| Realistic phase-2 result | **1,300–1,450** |
| Reaching the ~1,550 top-46 line | about 10–15% |
| Beating #1 (> 1,640) | under 3% |

**Best use of the time:**
1. Tier-0 search upgrades (cheap, low risk).
2. The distilled net, with hard gates and a hard decision time.
3. If the net fails: PLAN §5.4 eval tuning, plus the rating-relative contempt in §9.

An endgame tablebase is not worth its bytes this phase (§10).

---

## 1. Ground rules (in addition to PLAN §0)
- Movegen and protocol code are **not touched**. Search gets only the three Tier-0 changes (§3). EVAL is replaced
  (§6–7).
- All tools live in `~/tc/tiny-checkers-entry/.dev/`, never committed. The data generator reads the kit's
  `server.mjs` at run time; never paste kit code into the engine.
- The trained weights go into `src/engine.py` by **your own file-edit tool**, copied from the trainer's printed output.
  Then run `makefun compress` as its own command, as PLAN §1.10 requires.
- **CPU policy:**
  - Data generation always runs as `nice -n 15` in the background.
  - Before any run whose clock you measure (PLAN §8.5), pause it with `kill -STOP <pid>`; afterwards resume it with
    `kill -CONT <pid>`.
  - Elo results are node-based, so other runs need no pausing.
- Every A/B uses the **paired rule**:
  - Each of the 156 ACF ballots is played twice with colours swapped. Pair score = B's points over the 2 games ÷ 2.
  - Accept B iff `mean − 1.645·SD/√pairs > 0.5`, using the sample SD over the pairs.
  - The net must also have `mean ≥ 0.55`.
- Never raise G above `6·N_ref` without the user's explicit approval.

---

## 2. Schedule (UTC; T0 = when you start this plan, expected about 2026-12-04T22:00Z)

| Block | Work | Must be done by |
|---|---|---|
| A | P0 (freeze v1, compaction, harness check) and P2 data-generator smoke test; **start data round r1** | T0 + 2.5 h |
| B | P1 Tier-0 A/Bs (S1, S2, S3); 7-instance ladder of the handcrafted Tier-0 build (`hc`) | 2026-12-05T09:00Z |
| C | P3–P5 dry run on partial r1 data: train H = 12, integrate, 156-game dry A/B | 2026-12-05T12:00Z |
| D | **r1 stops at 2026-12-05T14:00Z**. Start round r2 (§8) if the dry A/B scored ≥ 0.48 | 2026-12-05T14:00Z |
| E | Final training on r1 (H = 12 and H = 8), quantize, size probe, integrate, P5 gates | 2026-12-05T17:00Z |
| F | P6 strength gates: self-play, house matches, ladder | 2026-12-06T02:00Z |
| **Decision** | Net accepted (continue) or rejected (fallback track §9) | **2026-12-06T06:00Z** |
| G | Round 2 retrain (r1 ∪ r2) and gates against net1, only if the net was accepted | 2026-12-06T22:00Z |
| H | Final verification (PLAN §8), re-pack, report | 2026-12-07T10:00Z |
| Freeze | — | 2026-12-07T12:00Z |

Submission advice for the user:
- Submit once, between 2026-12-07T12:00Z and 23:59Z.
- 2026-12-08 00:00–04:00Z is a different UTC day, so it stays free as a one-time re-submit window if intake rejects
  something.
- Bundle and run `check --transcripts` on 2026-12-07 before submitting, in a later Muse turn than the last build turn
  (PLAN §1.10).

---

## 3. P0: freeze v1, compact the source, check the harness

1. `git tag v1`. Copy `src/engine.py` to `.dev/v1_engine.py`. Save the bench output as `.dev/bench.v1.out`, using the
   same bench positions and budget as calibration.
2. **Compaction** (behaviour-identical):
   - Delete every comment, docstring and blank line in `src/engine.py`. Keep all identifiers.
   - Then check:
     - perft 1–8 and Appendix B pass;
     - bench output is **byte-identical** to `bench.v1.out` (`cmp`);
     - C3 and C4 from PLAN §8 are still clean.
   - Re-pack and record the packed size as `P_c`.
3. Make sure `.dev/selfplay.py` and `.dev/house_match.py` exist per PLAN §7.1. Write them now if not, and add two
   options:
   - `selfplay.py --a <file> --b <file> --nodes-a <n> --nodes-b <n> --pairs 156 --out <json>`. It loads two engine
     source files as separate modules, plays each ballot twice with colours swapped, and writes per-pair scores, the
     mean, the SD, `lower = mean − 1.645·SD/√pairs`, and W/D/L.
   - `house_match.py --engine <main.py> --level <id> --runs 4 --seeds <s1,s2,s3,s4>`. Use the same 4 seeds every time;
     the planner suggests `1101,1102,1103,1104` turned into 64-hex `house_seed`s with `sha256(str(s))`.
4. Check: `selfplay.py` with A = B = `v1_engine.py` on 10 pairs gives mean 0.500 exactly (same engine, both colours,
   deterministic).

---

## 4. P1: Tier-0 search upgrades (each A/B at 4,000 nodes per move, equal nodes, 156 pairs)

Apply them in order. Each change is a separate edit and a separate A/B. B is the new build and A is the current best.

| ID | Exact change | Where |
|---|---|---|
| S1 PVS | First move: window `(−beta, −alpha)`. Later moves: `v = −S(child, nd, −alpha−1, −alpha)`; if `alpha < v < beta`, re-search with `(−beta, −alpha)`. At the root (beta = +INF): later moves use `(−alpha−1, −alpha)` and re-search with `(−INF, −alpha)` if `v > alpha` | S move loop; THINK root loop |
| S2 LMR | In S only (not at the root), when `d ≥ 3`, for the move at index `i ≥ 3` after ordering, if `cap == 0` and it does not crown: first `v = −S(child, nd − 1, −alpha−1, −alpha)`; if `v > alpha`, search it normally (with PVS if S1 was accepted) | S move loop |
| S3 Threat extension | On the quiet-leaf path (`d ≤ 0`, no capture for the side to move, at least one step), if `CAPSRC(op, me, k, 1 − side, E) != 0` and `ply ≤ 2·ROOTD` (`ROOTD` = THINK's current iteration D, a global), set `d = 1` and continue into the normal GEN path instead of evaluating | S leaf fast path |

- Accept per the paired rule (§1), without the 0.55 bar.
- After each acceptance:
  - search tests G, H, H2 and the sign test still pass (movegen is untouched);
  - bench determinism holds across PYTHONHASHSEED values (PLAN C7);
  - re-pack, record the size, commit.
- **N is unchanged by these** (same work per node), so G/HI/LO stay as they are.
- At the end, copy `src/engine.py` to `.dev/hc_engine.py`. This is the handcrafted reference for every later gate.
- Then run the 7-instance ladder of `hc`: `grade-local --instances 7 --json`. Record the mean `M_hc`, the SD `S_hc` and
  W/D/L by level.

---

## 5. P2: training data from the house engine (Node)

### 5.1 Tool `.dev/datagen.mjs`
1. **Slice the kit:** read `~/tc/kit/program/env/server.mjs` and take the text from the line `// src/checkers/rules.ts`
   up to, not including, the line `// src/shared/trial.ts`. Write it to `.dev/house.mjs` followed by:
   `export { Position, Game, moveText, alphabetaMove, perturbationOf, BOOK, startPositionOf, ballotFits };`
   *(planner-verified: it imports, BOOK has 156 ballots, all 156 fit the a1+g1 handicap as Black, and
   `startPositionOf(["a1"],"white")` is `bbbbbbbbbbbb........wwwwwwwwwww. b 0`).*
2. **PRNG** (mulberry32): `rng(seed)` returns `n => int in [0, n)`:
   `a = (a + 0x6D2B79F5)>>>0; t = Math.imul(a ^ a>>>15, a|1); t ^= t + Math.imul(t ^ t>>>7, t|61); return ((t ^ t>>>14)>>>0) % n`.
3. **Game `gi`** = 0, 1, 2, … with `R = rng(1000003·(gi+1) + SEED)`:
   - Variant by `gi % 8`:

     | gi % 8 | Start | startPositionOf arguments |
     |---|---|---|
     | 0–3 | full material | `([], "black")` |
     | 4 | Black without a1 | `(["a1"], "black")` |
     | 5 | White without h8 | `(["a1"], "white")` |
     | 6 | Black without a1, g1 | `(["a1","g1"], "black")` |
     | 7 | White without h8, b8 | `(["a1","g1"], "white")` |

   - Ballot: scan `BOOK` cyclically from index `(gi·61) % 156`; take the first one with
     `ballotFits(ballot, handicap, colour)` true.
   - Styles: `styleB = perturbationOf(rng(R(2**31)), 4)` and `styleW = perturbationOf(rng(R(2**31)), 4)`.
   - `g = new Game(start, 400)`, then play the ballot's 3 moves.
   - Loop while `g.end() === null`. Let `p = g.position`, `L = p.legalMoves()`:
     - **Label:** if `!p.hasCapture() && L.length >= 2 && p.quiet < 24 && R(2) === 0`, run
       `st = {}; alphabetaMove(g, {depth: 64, nodes: LABEL_NODES}, undefined, st)` (unperturbed eval). Record
       `p.text()`, `g.moves.length`, `st.score` and `st.depth`.
     - **Move:** if `g.moves.length < 13 && R(10) === 0`, play `L[R(L.length)]` (diversity). Otherwise play
       `alphabetaMove(g, {depth: 64, nodes: 32000}, p.side === 0 ? styleB : styleW)`.
   - At the end: `result = e.winner === null ? "d" : (e.winner === 0 ? "b" : "w")`. Write one line per label:
     `gi|position|plies|score|depth|result`.
4. **Output:** `.dev/data/<round>/part-<NNNN>.txt`, a new part every 100 games. `progress.json` holds
   `{games, labels, last_gi, utc}` and is rewritten after every game. Stop at the first game boundary at or after
   `--stop <UTC>`, or when `--games` is reached. A game in progress at stop is discarded.
5. Arguments: `--seed`, `--out`, `--stop`, `--games` and `--label-nodes`. Defaults: `LABEL_NODES = 250000`, seed 1.

### 5.2 Gates
- **G2a, smoke:** `node datagen.mjs --seed 99 --out data/smoke --games 2`. Every line has 6 fields; result ∈ {b,w,d};
  ≥ 95% of |score| < 3000; every position is quiet (verify with the engine's GEN in a 5-line Python check).
- **Start r1:**
  `cd .dev && nohup nice -n 15 node datagen.mjs --seed 1 --out data/r1 --stop 2026-12-05T14:00:00Z > data/r1.log 2>&1 & echo $! > data/r1.pid`
- **G2b, rate:** after 1 h, `labels ≥ 8,000`. If not, restart with `--label-nodes 125000` and a new `--out`.
- **G2c, sanity** (at ≥ 20,000 labels):
  - Pearson correlation between `σ(score/200)` and the side-to-move outcome (1 / 0.5 / 0) must be ≥ 0.35.
  - Mean label depth ≥ 9.

Expected yield by 2026-12-05T14:00Z: **180–300k labels** (planner: 29k per hour per idle Xeon core, label search
95 ms average; the VM is about 20% slower and shared).

---

## 6. P3: net architecture, quantization, packing

**Inputs (128 binary features, side-to-move frame):**
- If `side == 0`: own = `b`, opp = `w`, square index `i` as is.
- If `side == 1`: own = `w`, opp = `b`, `i → 31 − i` (180° rotation; padded bit `p → 35 − p`).
- Feature `f = set·32 + i`, where set 0 = own men, 1 = own kings, 2 = opp men, 3 = opp kings.
- Own men can never stand on index 28–31, and opp men never on 0–3; their weights train to 0 and cost almost nothing
  packed.

**Float model:**
- Hidden layer: `a_j = B1_j + Σ_f W1[f][j]·x_f`, then `h_j = clamp(a_j, 0, 1)` for `j < H`.
- PSQT: `L = Σ_f P[f]·x_f`, in centipawns.
- Output: `z = Σ_j W2_j·h_j + L + B2`, in centipawns from the side to move's view.
- Training prediction: `p = σ(z/K)`.

**Quantized model (what the engine computes, bit-exact with the trainer):**

| Parameter | Quantization | Range |
|---|---|---|
| `W1q[f][j]` | `round(W1·Q)` | [−43, 42] |
| `B1q[j]` | `round(B1·Q)` | any int |
| `Pq[f]` | `round(P/4)` | [−43, 42] (4 cp steps) |
| `W2q[j]` | `round(W2)` | any int |
| `B2q` | `round(B2)` | any int |

`Q ∈ {32, 24, 16}`.

Engine arithmetic:
- `acc_j = B1q_j + Σ W1q`; `h_j = min(max(acc_j, 0), Q)`.
- `z = (Σ_j W2q_j·h_j) // Q + 4·Σ Pq + B2q`.

**SWAR layout:** `H + 1` lanes of 16 bits each; lane `j < H` holds `acc_j` and lane `H` holds `Σ Pq`.
- `COL[f] = Σ_j W1q[f][j] << 16j + Pq[f] << 16H`
- `BASE = Σ_j B1q_j << 16j + OFS`, where `OFS = Σ_{j≤H} 32768 << 16j`
- Lane value: `((u >> 16j) & 65535) − 32768`, which is exact while |lane| < 32768. The true maximum is
  ≤ 24·43 + |B1q|.

**Chunk tables:** `TAB[s][t][c][v]` for perspective `s ∈ {0,1}`, set `t ∈ 0..3`, chunk `c ∈ 0..3` (bits 9c..9c+8)
and `v ∈ 0..511`. Each entry is the sum of `COL[f]` over the valid square bits of `v`, with `f` mapped per
perspective as above; ghost bits are skipped.
- Build incrementally: `TAB[v] = TAB[v & (v−1)] + COL[f(lowest bit of v)]`. That is 16,384 entries, about 5 ms at
  startup and about 1 MB of memory.

**Weight storage in the source:**
- One string `NW`, feature-major: for `f` in 0..127, the H values of `W1q[f][·]` followed by `Pq[f]`.
  That is `128·(H+1)` characters.
- Encoding: `chr(83 + v + (83 + v >= 92))` for `v ∈ [−43, 42]`, giving code points 40–91 and 93–126. There is no
  quote, no backslash and no `#`, so one line with one character per weight is safe.
- Decoding: `d = ord(ch) − 83; d −= d > 8`.
- One list `NB = [B1q_0 … B1q_{H−1}, W2q_0 … W2q_{H−1}, B2q]`.

**Byte budget** (planner-measured LZMA cost: 0.56–0.68 packed bytes per weight character for sparse or mildly sparse
int weights, 0.97 for dense wide ones):

| Item | Packed bytes (estimate) | How it is measured |
|---|---|---|
| v1 | 3,792 | given |
| after compaction (P0) | 3,050–3,350 | `P_c` |
| + Tier-0 | +60 to +120 | after P1 |
| − handcrafted EVAL (tables, masks, terms) | −350 to −500 | after integration |
| + net code (decode, tables, NNEVAL) | +250 to +350 | after integration |
| **= base without weights** | **≈ 2,900–3,300** | size probe |
| weights, H = 12 (1,664 chars) | ≈ 930–1,130 | size probe |
| weights, H = 8 (1,152 chars) | ≈ 640–780 | size probe |

H = 12 is borderline and H = 8 most likely fits. **The choice rule is in §7.4.**

---

## 7. P4: trainer `.dev/train.py` (stdlib only)

### 7.1 Data
- Load `data/<rounds>/part-*.txt` and parse `gi|pos|plies|score|depth|result`.
- Keep a line only if `depth ≥ 4`, `|score| ≤ 3000`, and its position text has not been seen before.
- Split: validation = games with `gi % 10 == 9`; everything else trains.
- Features: parse with the engine's `PARSE` (load the engine source as in PLAN §7.1) and map exactly as in §6.
- Outcome from the side to move's view: `R = 1` if `result` is its colour, `0.5` if `d`, `0` otherwise.

### 7.2 Target and K
- Pick `K` from {100, 150, 200, 250, 300, 400} that minimises `mean (σ(score/K) − R)²` on the training set.
- Target: `t = 0.7·σ(score/K) + 0.3·R`. Loss: `mean (σ(z/K) − t)²`.
- **Baseline:** `z_mat = 100·(own men − opp men) + 130·(own kings − opp kings)` gives the validation loss `L_mat`.

### 7.3 Optimisation (deterministic: `random.Random(12345)` for initialisation and shuffling)
- **Initialisation:** `W1 ~ U(−0.05, 0.05)`, `B1 = 0.5`, `W2 ~ U(−30, 30)`, `B2 = 0`.
  `P` = +100 for own men, +140 own kings, −100 opp men, −140 opp kings (all squares).
- **Adam** on mini-batches of 256 (shuffled each epoch), `β1 = 0.9`, `β2 = 0.999`, `ε = 1e−8`.
  - Learning rates: `2e−3` for W1 and B1; `0.5` for P, W2 and B2.
  - Halve all learning rates at epochs 30 and 45.
- **Gradients:**
  - `dL/dz = 2(p − t)·p(1 − p)/K`
  - `∂z/∂W2_j = h_j`, `∂z/∂B2 = 1`, `∂z/∂P_f = x_f`
  - `∂z/∂W1[f][j] = W2_j·x_f` and `∂z/∂B1_j = W2_j`, both only where `0 < a_j < 1`
- After each step, **clip** W1 to [−43/32, 42/32] and P to [−172, 168]. This keeps every Q quantizable.
- Up to 60 epochs. Keep the best validation epoch; stop after 6 epochs without improvement.
- Hard cap: 45 minutes per run (keep the best so far).

### 7.4 Gates and outputs
- **G4a:** best float validation loss ≤ **0.90 × L_mat**.
- For `Q` in (32, 24, 16): compute the **integer** validation loss `Lq(Q)` with the exact engine arithmetic.
- **G4b:** `Lq ≤ 1.03 × float loss`. Only qualifying Q values go on.
- **Size probe:**
  - Write a temporary copy of the integrated source with these weights into a scratch git repo `.dev/sizeprobe/`.
  - Run `MAKEFUN_COMPRESS_STATE=.dev/sizeprobe/state.json node ~/tc/kit/cli/makefun.mjs compress` on it and record
    the packed bytes.
- **Choice rule:** train H = 12, and H = 8 as backup (and H = 6 only if both fail).
  1. Take the largest H that has a qualifying Q packing to ≤ **4,000 bytes**.
  2. Within that H, take the largest such Q.
  3. If H = 12 misses by ≤ 300 bytes at Q = 16, you may first shorten identifiers that are longer than 3 characters.
     The bench output must stay byte-identical; re-probe afterwards.
- Outputs: `nets/H<H>_Q<Q>.json` (all integer arrays and K) and `nets/H<H>_Q<Q>.lines.txt` (the exact `H=…`, `Q=…`,
  `NW="…"` and `NB=[…]` lines to paste).

**Dry run (Block C):** run the same pipeline on whatever r1 data exists at 2026-12-05T09:00Z, with H = 12 and Q = 32,
then play a 78-pair self-play at 4,000 nodes against `hc`. Below 0.45, look for bugs (sign, perspective) before r1
ends.

---

## 8. P5: integration, then optional round 2

### 8.1 Edits to `src/engine.py`
1. Paste the four lines from `nets/…lines.txt` with your edit tool.
2. Add `buildnet()`, called from `build()`. It decodes `NW` and `NB`, builds `COL`, `BASE` and `TAB` as in §6, and
   stores the 16 tables of each perspective as separate locals or tuples.
3. Add `NNEVAL(b, w, k, side)`:
   - Choose own/opp by side, then split into own men, own kings, opp men, opp kings.
   - `u = BASE` plus 16 table lookups, unrolled: `T0[om & 511] + T1[om >> 9 & 511] + T2[om >> 18 & 511] + T3[om >> 27]`,
     and the same for the other three sets.
   - Loop `j < H`: `a = (u >> 16j & 65535) − 32768`; if `a > 0`, add `W2q[j]·min(a, Q)`.
   - Return `that // Q + 4·((u >> 16H & 65535) − 32768) + B2q`.
4. EVAL becomes `NNEVAL(b, w, k, side) * (C40 − c) // C40`. Keep `C40 = 60`, `DRAWV` and `DR` unchanged.
   During development a constant `USE_NET` may keep the old body. Delete the losing path before the final pack.

### 8.2 Gates (P5)
- **Exactness:** `.dev/t_net.py` checks 1,000 validation positions: engine `NNEVAL` == trainer integer `z`, for every
  position.
- **Perspective symmetry:** for 1,000 positions `p`, build `q` by swapping colours, mapping bit `p → 35−p` and flipping
  the side. `NNEVAL(p, side) == NNEVAL(q, 1−side)` exactly.
- **Sanity:**
  - |`NNEVAL(start, 0)`| < 60;
  - start without White's h8: > +60 with Black to move and < −60 with White to move.
- **Unchanged:** perft 1–8, Appendix B, and search tests G/H/H2.
- **Speed:**
  - `N_net` = median of 3 bench runs, which must be ≥ **0.70 × N_v1** (≥ 58,100).
  - If it fails, rebuild with H = 8. If that fails too, the net track fails.
- **Recalibrate** with the PLAN §4.4 formulas and refbench: `N_ref = N_net × min(1, T/0.80)`, then G, HI and LO.
  Write the literals, re-pack (≤ 4,000), commit, and `git tag net1`.
- **Determinism:** PLAN C7 passes.
- **One ladder trial:** finished; replay matched; 0 MISMATCH; no time loss.
- **Clock:** run with datagen paused, then apply PLAN C5. Normalised thinking ≤ 170,000 ms and max move ≤ 1,500 ms.

### 8.3 Round 2 (only if the dry A/B in Block C scored ≥ 0.48)
- Start at 2026-12-05T14:00Z:
  `nohup nice -n 15 node datagen.mjs --seed 2 --out data/r2 --label-nodes 500000 --stop 2026-12-06T10:00:00Z …`
- At 2026-12-06T10:00Z, retrain on r1 ∪ r2 with the same H and Q, duplicating r2 lines once so they weigh double.
  Integrate as `net2`.
- Gates: P5 gates, plus self-play net2 vs net1 (equal time, paired rule, mean ≥ 0.52), plus a 7-instance ladder.
- Ship whichever of net1 and net2 has the higher ladder mean. If net2 is not decided by 2026-12-06T22:00Z, keep net1.

---

## 9. P6: strength gates, the decision, and the fallback

- **G6a, self-play** `net` vs `hc`, 156 pairs, equal *time*:
  - `--nodes-a = 8000·N_hc/N_v1` and `--nodes-b = 8000·N_net/N_v1`.
  - Pass iff `lower > 0.5` **and** `mean ≥ 0.55`.
- **G6b, house matches** vs `nodes-125k` and `nodes-32k+1`, 4 runs × 24 games each, the same 4 seeds for `net` and
  `hc`:
  - net's score ≥ hc's − 0.03 on both levels, and ≥ hc's + 0.03 on at least one.
- **G7, ladder** (7 instances):
  - `M_net − M_hc ≥ 1.645·√(S_net²/7 + S_hc²/7)` → accept.
  - If G6a and G6b passed and `M_net > M_hc` but the bound is not met → accept, since two independent gates passed.
  - If `M_net ≤ M_hc` → reject.
- **Decision at 2026-12-06T06:00Z.** If the net is not accepted by then, take the **fallback track**:
  1. Remove the net code and ship `hc`.
  2. Run PLAN §5.4 E1–E8 in order with the paired rule, at 4,000 nodes and 156 pairs.
  3. Then try rating-relative contempt: `DR = clamp((opponent_rating − R_SELF)//8, −40, 40)`, with `R_SELF` = the
     latest ladder mean rounded to 50. Under the model in PLAN Appendix C a draw against a stronger level is worth
     more than our expected score. Accept it if house matches vs `nodes-125k` and `nodes-32k+1` both score ≥ the
     current DR rule − 0.02, and the ladder mean is not lower by more than 30.
  4. Expected gain: +20 to +60 Elo.
- If the net is accepted, run the same contempt test on the net build in Block G.

---

## 10. Deliberately skipped (with reasons)
- **Endgame tablebase (528×528, DTC-40):**
  - A retrograde builder plus probe costs about 700–1,000 packed bytes, which is the same as 8–12 hidden units.
  - High implementation risk for a 2-day window.
  - About +10 to +40 Elo at our level, where most games are decided before ≤ 4 pieces remain.
  - It could be built at startup, since startup is free on the clock, in a future run.
- **Opening book:** bytes for little gain. The net already trains on all 156 ballots.
- **Pondering:** the house answers in 35–75 ms, so there is nothing to win.
- **Raising G above 6·N_ref:** about +10 to +20 Elo, at a real risk of time losses on an unknown grader. User decision
  only.

---

## 11. Report additions (added to PLAN §10.4)
```json
{
  "phase2": {
    "tier0": [{"id": "S1", "pairs": 156, "mean": 0.0, "sd": 0.0, "lower": 0.0, "accepted": false}],
    "hc_ladder": {"mean": 0, "sd": 0, "trials": []},
    "data": {"r1_labels": 0, "r2_labels": 0, "label_nodes": [250000, 500000], "corr": 0.0, "mean_depth": 0.0},
    "train": {"H": 0, "Q": 0, "K": 0, "L_mat": 0.0, "L_float": 0.0, "L_int": 0.0, "epochs": 0},
    "bytes": {"P_c": 0, "base_no_weights": 0, "weights": 0, "packed_total": 0},
    "speed": {"N_v1": 83033, "N_net": 0, "G": 0, "HI": 0, "LO": 0},
    "gates": {"G6a": {"mean": 0.0, "lower": 0.0}, "G6b": {"n125k": [0.0, 0.0], "n32k+1": [0.0, 0.0]},
              "G7": {"M_net": 0, "S_net": 0, "M_hc": 0, "S_hc": 0}},
    "shipped": "net1|net2|hc", "contempt_rule": "handicap|rating-relative"
  }
}
```

## Appendix: planner measurements behind this plan (Xeon 8488C, Python 3.13.13, Node 22)
| Measurement | Result |
|---|---|
| NNUE eval, 24 active features | SWAR big-int: H = 8 / 12 / 16 → 2.3 / 2.9 / 3.5 µs. Plain lists: 10.3 / 14.3 / 18.3 µs |
| LZMA cost per weight character (makefun-compress settings) | dense wide 0.96–0.98; mild sparse 0.67–0.73; sparse clustered 0.54–0.59; very sparse 0.40–0.43 |
| House data generation (3 probe games) | 197 plies; 77% quiet with ≥ 2 moves; 250k-node label search 95 ms average; **29.2k labels per hour per core** |
| Pure-Python SGD (128→12, 20 active features) | 17.5 µs per sample, i.e. about 4 s per 200k-sample epoch |
| Kit slice `rules.ts … start.ts` | exports BOOK (156), ballotFits, startPositionOf, perturbationOf, alphabetaMove; all verified |
