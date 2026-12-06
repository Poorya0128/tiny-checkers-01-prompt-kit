# tiny-checkers-01: measured step-by-step guide, strength and size (2026-12-06)

Subject: `engine-v2-champion.py` and its smaller variants U (`engine-v2-unified-4311.py`) and M (`engine-v2-min-3986.py`).
Every number below was measured in this session unless marked "untested". Persian version: [`GUIDE-FA.md`](GUIDE-FA.md).

> **Update 2026-12-06 14:40Z:** new results are in [`RESULTS-v4.md`](RESULTS-v4.md). `main.py` is now **v4** (4,073 B, contempt 40); v3 moved to `engines/main-v3-4070.py`. **Correction:** this guide says extra nodes show no effect. Paired tests show 2× nodes ≈ +0.023 and 0.5× ≈ −0.057 on L8.

## Summary

- `main.py` in this folder (**v3**) is **4,070 B**, under the 4,096 B cap. It played 8 full ladder trials without error.
- Real kit-ladder Elo: champion ≈ **1528** (3 trials), v3 ≈ **1531** (8 trials). The earlier 1620–1650 estimate was
  wrong. The gap to #1 (1660) is about **130 Elo**.
- On rung L8 (a man down vs 32k nodes), no search change and no node-budget change moved the score outside noise,
  except the history malus (+0.04 to +0.07).
- **The evaluation is the only lever big enough for +100 Elo**: the Gen-2 net, and data from man-down positions.
- 16k-node self-play does not predict the ladder. Gate every change directly on L8 (section 0).

---

## 0. Measurement method (set this up first)

### 0.1 Why L8 is the gate

In the champion's 3 full trials, 54 of 72 games were against level 8 (`nodes-32k+1`, rated 1586). The scheduler
picks the level nearest the posterior median, so **the L8 score is roughly the rating**:

| L8 score | Approx. Elo |
|---|---|
| 0.40 | 1515 |
| 0.46 (champion today) | 1560 |
| 0.50 | 1586 |
| 0.60 | 1655 |

A 1660 mean needs about 0.60 on L8, or about 0.46 on L9 (`nodes-125k+1`, 1691). The champion scored 0.292 on L9
(96 games).

### 0.2 Rung test (one level, 24 games per trial)

`tools/trial.py` runs the kit's own env server and scorer, with the engine pinned to one CPU via `taskset` and started
as `python3.13 -P -s`, like the grader. `LEVELS` filters the ladder to one level and `CLOCK` raises the clock, so all
24 games are against that level. The house key is random per trial, as on practice.

```bash
cd guide-2026-12-06/tools
export KIT=~/tc/kit/tiny-checkers-01-run-20261201-kit PY313=python3.13 MAKEFUN_ENV_URL=http://x
# 8 parallel trials = 192 L8 games (about 6 min on 8 threads)
LEVELS=nodes-32k+1 CLOCK=3000000 python3 trials.py ../engines/engine-v3-src.py L8-v3 0:0 1:1 2:2 3:3 4:4 5:5 6:6 7:0
python3 tally.py 'runs/L8-v3-*'          # W/D/L and score ± SE
LEVELS=nodes-125k+1 CLOCK=3000000 python3 trials.py <file> L9-x 0:0 1:1 2:2 3:3
python3 trials.py <file> FULL-x 0:0 1:1 2:2 3:3   # full ladder, kit-scorer Elo
```

- Arguments are `core:instance` pairs. Instances are 0–6.
- The kit scorer refuses a filtered schedule by design, so `tally.py` counts W/D/L from `state.json`.
- **SE**: 96 games ≈ ±0.028 (≈ ±20 Elo); 192 games ≈ ±0.020 (≈ ±14 Elo).
- **Acceptance rule**: take a change only if it gains **≥ 0.03** over 192 games.
- Games depend on nodes, not CPU speed. Running two trials per physical core through hyper-threading only raises time.
- A full-ladder trial has an SE of 58–70 Elo. Use the rung test for decisions.

### 0.3 All L8 results (our score)

| Engine | Games | W / D / L | Score |
|---|---|---|---|
| champion | 192 | 27 / 124 / 41 | **0.464 ± 0.021** |
| champion, 1.6× nodes | 96 | 11 / 65 / 20 | 0.453 |
| champion, handicap contempt DRH = −25 | 96 | 9 / 67 / 20 | 0.443 |
| champion, DRH = −60 | 72 | 9 / 44 / 19 | 0.431 |
| champion, no EGTB | 96 | 11 / 69 / 16 | 0.474 |
| champion, no aspiration | 96 | 12 / 57 / 27 | 0.422 |
| champion, no malus | 96 | 9 / 68 / 19 | 0.448 |
| U golfed, no malus (4,080 B) | 192 | 11 / 126 / 55 | **0.385 ± 0.020** |
| M with the `main()` bug fixed | 96 | 9 / 56 / 31 | 0.385 |
| U + malus | 96 | 12 / 64 / 20 | 0.458 |
| **v3** (U + malus + golf, 4,070 B) | 168 | 15 / 113 / 40 | **0.426 ± 0.021** |
| v3, no IIR | 96 | 5 / 65 / 26 | 0.391 (v3 on the same instances: 0.391) |
| v3, no IIR + aspiration | 192 | 18 / 132 / 42 | 0.438 ± 0.020 |
| v3, 0.75× nodes | 192 | 14 / 132 / 46 | 0.417 ± 0.019 |

Full ladder (kit scorer Elo per trial):

| Engine | Trials | Mean |
|---|---|---|
| champion | 1498, 1541, 1545 | **1528** |
| U golfed, no malus | 1400, 1511, 1500, 1508 | 1480 |
| v3 | 1607, 1541, 1490, 1501, 1535, 1524, 1580, 1473 | **1531** |

**Honest reading:** the v3 family (four near-equivalent builds, 648 games) pooled 0.422 on L8 against the champion's
0.464 on 192. v3 is probably **0–30 Elo weaker** than the champion (about 1.7 SE). The full ladder (1531 vs 1528) does
not show it, but that number carries ±25–35 of noise. The cause is not isolated. It is not the EGTB (dropping it from the
champion changed nothing). The likeliest candidate is U's root unification into `S(ply=0)`.

---

## 1. Fix these risks first

| # | Where | Problem | Fix | Status |
|---|---|---|---|---|
| 1 | last line of `engine-v2-min-3986.py` | `main()` is indented inside `def main()`. The file defines everything and exits 0 without playing. On the grader every game is unplayed, Elo ≈ 0. | Dedent `main()`. | **Never submit M as is** |
| 2 | `THINK`: `if len(TT) > 10 ** 6: TT.clear()` | Peak RSS at 1M TT entries: **517 MB with tuple keys** (U, v3), **413 MB with int keys** (champion). The trial limit is 512 MB. | `9 ** 6` (531,441 entries ≈ 280 MB, 1 char shorter). Bench-identical. | Fixed in v3 |
| 3 | variant U | Dropping the history malus costs ≈ 55 Elo on L8 in U (0.385 vs 0.458). | Keep the malus (+39 B). | Fixed in v3 |
| 4 | clock, `G=620000`, `HI=140000` | Think per trial: 162–192 s with one engine per physical core; 256–348 s when two trials share a core (≈ half speed). The clock is 360 s. | Step 5 | Open |
| 5 | **this session's transcript** | If you ship `main.py` or code from this session, this Kiro Web session counts as a session that worked on the entry (RULES line 302). The kit bundler knows Kiro sessions (`.kiro/sessions`), but I did not verify it can collect a Kiro Web session. A handed-over session ranks but **takes no paid place** (`handed_over_places none`, lines 364 and 377). | Run `bundle --dry-run` before submitting and confirm this session is listed. | Open |
| 6 | champion `main()` | `DR = ... (0 if r >= 1560 else -25)`: no even rung is rated ≥ 1560, so the branch is dead. `MAXPLIES = g["max_plies"]` is always 400. Without the EGTB, the `abs(alpha) >= 7500` stop is dead. | Removed (−22 B). | Fixed in v3 |
| 7 | v3 game loop | Like the kit starter: no retries, no urlopen timeout. Any HTTP error ends the program. The env's only 400 is an illegal move, and v3 sends `L[0]` if its move is not in `legal_moves`. | Accepted. Never size anything from `clock_left_ms` (breaks replay determinism). | Accepted |

Still valid from the brief: keep the static-pruning guard `beta == alpha + 1 and abs(beta) < 7500 and not src`; keep
the 7000 mate-adjust threshold; DR applies on quiet-40 and on the ply cap.

---

## 2. Strength steps, ordered by value

### Step 1. Adopt v3 as the base (done)

- `main.py` (4,070 B, sha256 `8e848b3d…cd12`). Readable source `engines/engine-v3-src.py`; diff vs U
  `engines/v3-vs-U.diff`.
- Verified: perft 1–6 = `[7, 49, 302, 1469, 7361, 36768]`; every lossless step bench-identical; the packed file
  compiles, round-trips and played 8 full trials with exit 0; max think per move 1.15 s.
- **Headroom: 26 B.** `engines/main-v3-noiir-4058.py` (v3 without IIR) has 38 B and scored the same on L8.

### Step 2. Gen-2 net gate (decision 2026-12-06T06:00Z). Expected +50…+130 Elo; the only large step

**Why:** 1.6× nodes did nothing on L8 (0.453 vs 0.464) and 0.75× did almost nothing (0.417 vs 0.426). The engine is
eval-limited in man-down positions. Losses usually start with 2–4 men going in the middlegame: the engine believes a
position is fine when it is not.

**Procedure:**

1. Keep the architecture: H=14, CReLU clamp 0..32, PSQT, Q32, and U's NW encoding:
   - chars `(`…`~`, skipping `\`
   - zigzag
   - predictor `(row[f-4] + row[f-1]) >> 1`
   - mod-86 wrap
   - features 28–31 and 64–67 skipped

   Path B (SCReLU + buckets) needs new eval code and v3 has 26 B of headroom. Only consider it if it beats the H14
   candidate by ≥ 0.04 on L8.
2. For each candidate:
   - put NW/NB into `engines/engine-v3-src.py` (lines 6–7)
   - run `t_net.py` (exactness + colour symmetry)
   - run perft
   - run 192 L8 games and 96 L9 games (section 0.2), about 10 min on an 8-thread box
3. **Accept** only if L8 beats the current net in the same engine by ≥ 0.03 (v3 baseline 0.426). Rank by L8, then L9.
   **Ignore 16k self-play for this decision.** Example: U was −14 in self-play but ≈ −55 on L8. The malus was ≈ 0 in
   self-play but ≈ +55 on L8 inside U.
4. Pack with `tools/packer2.py` and confirm ≤ 4,096 B. If the new NW compresses worse, see section 3.6.
5. The real target is scoring from man-down starts. If Gen-2 has no games from handicap starts, see step 3.

### Step 3 (optional, time-risky). Data from handicap starts. Untested, potentially large

- 75% of trial games start a man down (White without h8, Black without a1).
- The env is the easiest source: `LEVELS=nodes-32k+1 python3 trials.py <engine> DATA 0:0 ...`. One 8-thread batch
  gives 192 games (≈ 20k positions) in 6 minutes. Moves are in `runs/*/state/export/state.json`; `tools/analyze.py`
  shows how to replay them.
- Label with the teacher at 64k nodes (as Gen-2), or λ-blend with the game result.
- **Time:** freeze is 2026-12-07T12:00Z. If data + training + L8 gate cannot finish by the evening of Dec 6, skip it.

### Step 4. Contempt. Expected 0 to +10 Elo, low risk

- Keep `DR = 20` when handicapped. Measured: −25 → 0.443, −60 → 0.431, +20 → 0.464.
- Untested: +40. Copy `engine-v3-src.py`, change `DR = 20` to `DR = 40`, run 192 L8 games, switch only on ≥ +0.03.
- The even-rung −25 only affects the opening bisection games, which the engine mostly wins. Leave it.

### Step 5. Clock calibration. 0 Elo; removes a trial-killing risk

1. Run `node cli/makefun.mjs grade-local --kit . --bot <repo> --driver docker` once on the final commit (it also runs
   the replay check).
2. Read Σ `think_ms` and max `think_ms` from `trial-0/calls.ndjson`.
3. If Σ > 250 s, scale the budget to 0.75× in two places in v3:
   - `bank += 6200 * (...)` → `bank += 4650 * (...)`
   - `min(140000, ...)` → `min(105000, ...)`

   Measured on L8: 0.417 ± 0.019 vs 0.426 ± 0.021 (no difference outside noise), with about 25% less think time.

### Step 6. Submission plan (1 per UTC day; the last one counts)

- **Dec 6:** submit v3 with the best net that passed step 2, or the current net if none did. Safe entry, and a real
  board reading.
- **Dec 7 before 12:00Z:** resubmit only if a candidate beats the Dec 6 entry by ≥ 0.03 over 192 L8 games, because the
  last submission replaces the earlier one.
- **Realistic expectation:** the final is a 7-instance mean with SE ≈ 25 Elo. Even a true-1660 engine shows below 1660
  about half the time.

### Step 7. Speed without changing moves (champion; usually not worth bytes under the cap)

All bit-identical on the 104-position bench (`engines/engine-v2-champion-fast-lossless.py`,
`engines/champion-fast-lossless.diff`):

| Patch | NPS (cumulative) | Notes |
|---|---|---|
| NNEVAL tail `sum(map(GI, LS, UNP(u.to_bytes(30)))) // Q + B2q`, `UNP = struct.Struct('>15H').unpack`, 15 tables × 4,096, lane bias 2048 instead of 32768 | +6.1% | +44 B net in U (−42 tail, +86 table build) |
| CAPSRC once per node; separate sort keys for capture lists (no history/killers) and quiet lists | +9.7% | |
| tuple TT keys instead of a 110-bit int | +11.8% | already in U/v3 |
| 12-bit TAB chunks (3 lookups per piece set instead of 4) | +13.1% | tables ≈ 6 MB |

Tested and rejected: leaf eval cache (−5.9%), inlining EVAL (+0.2%, noise), sorting only after the TT move fails to cut
(+1%, but it changes the search).

**Skip these for v3 under the cap.** They cost bytes, and extra nodes are not visible on L8.

---

## 3. Size-reduction guide

### 3.1 LZMA settings (lossless, ≈ −77 B)

Your pipeline (`lc∈{2,3}`, `nice_len` 64/273, default `pb`) packs U to 4,311 B. The same file packs to **4,234 B**
with:

```python
lzma.compress(data, lzma.FORMAT_ALONE, filters=[{"id": lzma.FILTER_LZMA1,
    "preset": 9 | lzma.PRESET_EXTREME, "lc": 2, "lp": 0, "pb": 0,
    "nice_len": 32, "dict_size": 1 << 16}])
```

Choose parameters by the size **after stub escaping**, not by raw LZMA size: NUL, `\r`, `\` and `'''` cost extra
bytes in the stub. `tools/packer2.py` sweeps lc, pb, nice_len, mf and depth this way.

### 3.2 Rename hill climb (lossless, −30 to −40 B)

`packer2.py` starts from a global rename (most frequent name gets the shortest identifier), then tries 8,000 random
swaps or substitutions and keeps any that shrink the packed file. About one minute.

```bash
python3.13 tools/packer2.py engines/engine-v3-src.py main.py 8000
```

Re-running with more iterations or another seed (`random.Random(1)` in the code) usually finds 5–15 B more.

### 3.3 Lossless golf, U → v3

| Change (location) | Δ B | Behaviour |
|---|---|---|
| `post()`: `json.load(ur.urlopen(ENV + route, json.dumps(body).encode()))` (no Request, header, timeout) | −36 | the env parses the raw body as JSON regardless of content-type (`route` in server.mjs) |
| `DR = 20 if g["handicap"] else -25` | −15 | identical (dead branch) |
| THINK stop `if abs(alpha) >= 29000:` | −6 | identical without EGTB |
| drop `MAXPLIES = g["max_plies"]` | −1 | identical (always 400) |
| inline `newkil()` into THINK; drop the main-loop KIL reset | −9 | identical |
| `ENV = os.environ["MAKEFUN_ENV_URL"]`, `global ME, DR` | −20 | identical (always set) |
| game loop rewritten: no `last`, no retries, `if L[1:]:`, no `time` import | −73 | identical while the env is up |
| history malus restored, golfed (`mb = d*d//2` once, walrus) | +39 | **≈ +55 Elo on L8** |
| no root GEN in THINK (`best = score = prev_best = prev_score = None`), `scorer(k, side, *KIL[ply], ttm)`, `iskil = m in KIL[ply]`, `red = 1 + (d >= 5 and i >= 6)` | −8 | identical |
| `9 ** 6` TT cap | 0 to −1 | bench-identical, safe memory |
| rename climb + wide sweep | −30 to −40 | identical |

### 3.4 Feature drops: bytes vs Elo

Bytes measured with `tools/dropcost.py` on v3; Elo from L8 rung tests.

| Feature (v3 source line) | Bytes freed | L8 effect | Advice |
|---|---|---|---|
| IIR (175–176) | **−32** | 0.391 vs 0.391 on the same instances ≈ 0 | **drop first** |
| 2-ply LMR, `1 + (d >= 5 and i >= 6)` → `1` (203) | −13 | untested; part of NEW-5 (≈ +39 self-play together) | second; L8-test first |
| razoring, `d == 1 and static + 150 <= alpha` (166) | −16 | untested; part of NEW-5 | third; test |
| reverse futility, `static - 90*d >= beta` (164) | −17 | untested | test |
| forward futility, skip quiet moves (188–192) | −17 | untested; part of NEW-5 | test |
| soft stop at 48% of budget (253) | −44 | changes node spending and clock | **keep** |
| eval scaling near the 40-ply rule, `r*(40-c)//20` (146, 163) | −25 | the draw-seeking mechanism a man down | **keep** |
| history malus | (+39 to add) | +0.04 … +0.07 | **keep** |
| aspiration windows (`engines/engine-v3-asp-src.py`) | (≈ +65 to add; packs to 4,123) | +0.012 ± 0.029, not significant | only with spare bytes |
| kings EGTB | (several hundred) | dropping it in the champion: +0.01 ≈ 0 | do not restore |

### 3.5 Tricks tested and rejected

- Known-size LZMA_alone header with the end marker trimmed: liblzma rejects it (`Corrupt input data`).
- `dict_size = 0xFFFFFFFF` removes 3 escaped NULs (−3 B) but liblzma then allocates a 4 GiB dictionary. Not under
  512 MB. Other non-power-of-two sizes (e.g. `0x01010101`) are rejected outright.
- Reading the payload from `__file__` instead of a literal: Python 3.12+ rejects NUL in source, so NUL handling stays and
  the longer stub eats the gain.
- Already in your notes: per-scope renaming and python-minifier were both worse.

### 3.6 Byte budget for a new net

| Base | Size | Headroom |
|---|---|---|
| v3 (`main.py`) | 4,070 | 26 |
| v3 no IIR (`engines/main-v3-noiir-4058.py`) | 4,058 | 38 |

- Each extra hidden neuron is ≈ 120 weights. From CURATION.md (H12 955 B, H16 1,229 B) that is roughly **65–70 B of
  LZMA per neuron**. This is an estimate, since CURATION used a different encoding. H16 would need about 130 B more than
  H14 and does not fit without drops.
- **Order to free bytes when NW grows:**
  1. re-run `packer2.py` (−5 to −15)
  2. drop IIR (−32)
  3. drop 2-ply LMR (−13), razoring (−16), reverse futility (−17), forward futility (−17), **each only after 192 L8 games**
- A retrained H14 net should compress about the same (same weight count), so it should need no bytes.

---

## 4. Verification checklist for every candidate

1. `t_net.py`: exactness 1000/1000 and colour symmetry (team tool, not in this repo).
2. `python3 tools/t_perft.py <file>` → `[7, 49, 302, 1469, 7361, 36768] OK`.
3. Lossless changes: `python3 tools/bench3.py 16000 <old> <new>` → `SAME`.
4. Strength changes: 192 L8 games (+ 96 L9) with `trials.py`, then `tally.py`.
5. Memory: `MAKEFUN_ENV_URL=x python3 tools/memtest.py <file>` fills the TT to 1M entries and prints peak RSS. Keep the
   TT cap so the peak stays under ~400 MB.
6. Packing: `packer2.py`, then ≤ 4,096 B, compiles, round-trips, and at least one full trial plays all 24 games with exit 0.
7. Before the final submission: `grade-local --driver docker` must report replay `matched`. Also run `bundle --dry-run`
   (risk 5).

---

## 5. Files in this folder

| File | What |
|---|---|
| `main.py` | v3 packed, 4,070 B |
| `engines/engine-v3-src.py`, `engines/v3-vs-U.diff` | readable v3 and its diff against U |
| `engines/engine-v3-noiir-src.py`, `engines/main-v3-noiir-4058.py` | v3 without IIR (4,058 B) |
| `engines/engine-v3-asp-src.py` | v3, no IIR, with aspiration (packs to 4,123 B, over the cap) |
| `engines/engine-v2-champion-fast-lossless.py`, `engines/champion-fast-lossless.diff` | champion +13% NPS, identical moves |
| `tools/trial.py`, `tools/trials.py` | kit-env trials (env vars `KIT`, `PY313`, `LEVELS`, `CLOCK`, `EVARS`) |
| `tools/tally.py` | W/D/L and score ± SE |
| `tools/bench.py`, `tools/bench3.py`, `tools/bench.txt` | NPS and move-identity checks on 104 positions |
| `tools/t_perft.py` | perft 1–6 |
| `tools/packer2.py`, `tools/minipack.py` | LZMA packing and rename climb |
| `tools/dropcost.py` | bytes freed by each feature drop |
| `tools/memtest.py` | peak memory with a full TT |
| `tools/exp-champ.py` | champion with env knobs `GS` (node scale), `DRH`, `DRE` (contempt) |
| `tools/analyze.py` | material trajectory of each game from `state.json` |
