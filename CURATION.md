# CURATION.md: measured answers to Muse's phase-2 data questions

The planner regenerated ~63k labels with the exact PLAN2 §5.1 recipe (8 workers, 250k-node house labels), reran the
PLAN2 §6/§7 net (stdlib Adam, CReLU hidden + PSQT, Q16/P4 quantization, LZMA packing), and measured each curation lever
as held-out MSE on a game-disjoint validation split. All losses are MSE in win-probability space; the material-only
baseline is `L_mat = 0.0110`. Losses are noisy at about ±0.0002, so read the ordering, not the third digit. These
results are directional (one 45-minute data slice), but the sign of every effect was stable across runs.

## Headline findings (each changes what PLAN2 §7 told you to do)

1. **The `|score| ≤ 1500` filter silently deletes every mate label.** Non-mate scores top out at 1,241 (p99 = 771);
   there is nothing between 1,500 and the house mate band (|s| ≥ 99,872). So that filter drops exactly the 11.2% of
   labels that are mates. Keeping mates roughly halves validation loss on mate positions (0.0078 vs 0.0131). **Remove
   the score filter. Keep mates. Clip the raw score to ±1000 only inside the target sigmoid** (a mate → target ≈ 1/0,
   which is correct).

2. **Ranking by (depth desc, |score| asc) is worse than random.** At an equal 50% budget: uniform random 0.00632,
   per-game stratified 0.00639, **Muse's rank 0.00652** (worst). The rank oversamples late-game, low-score, drawish
   positions (phase D 51% vs 35% natural). **Do not rank-select. If you must subsample, sample uniformly.**

3. **Phase quotas hurt.** Reweighting toward 15/30/30/25 by piece count gave 0.00638 vs 0.00613 for plain all-data.
   **No quotas.**

4. **More data helps monotonically; there is no plateau yet.** 7k → 0.00736, 13k → 0.00705, 27k → 0.00673,
   54k → 0.00613. Full data beats every subset. The per-game cap of 10 is only a compute trade; it is not needed here
   (training is not the bottleneck — see §Q1). **Train on all deduped data.**

5. **A bigger hidden layer does not help at this scale and overfits small data.** At 54k samples: H=0 (PSQT only) 0.00684,
   H=4 0.00600, H=8 0.00621, H=12 0.00611. H=4–12 are tied within noise and all beat PSQT-only; H>12 is pointless.
   **Use H=8 (robust, small, fast); H=24 like the leaders is not worth it on our data or our byte budget.**

6. **500k-node labels are no better than 250k-node labels for this net.** Trained against 1M-node reference targets,
   250k-labelled data scored 0.007209 and 500k-labelled 0.007206 — identical. Label sign agreement 250k-vs-1M is 92.3%.
   **Round 2 should not relabel at 500k nodes; spend that compute on more/different positions at 250k (or fewer).**

7. **Quantize to Q16, not Q8.** H=12: float 0.00611 → Q32 0.00613 → Q16 0.00615 → Q8 0.00685. PSQT at 4cp steps (P4)
   beats 8cp (P8) by 0.00017 for 17 bytes. **Q16 for W1/B1, P4 for PSQT. Never Q8.**

## Byte accounting (LZMA bytes of the weight string `NW`, measured)

| Config | val loss (Q16/P4) | NW chars | NW LZMA bytes |
|---|---|---|---|
| full H=8, Q16/P4 | 0.00632 | 1,152 | **722** |
| full H=12, Q16/P4 | 0.00615 | 1,664 | 955 |
| full H=16, Q16/P4 | 0.00627 | 1,728 | 1,229 |
| tied-king H=8 | 0.00626 | 656 | 493 |

Layout levers on the H=12 string (912 B as trained): zero the 8 dead features → 877; **neuron-major order** (all 128
feature weights of neuron 0, then neuron 1, …) → 819; plus prune |w|·16 < 1.5 → 729. Magnitude-pruning 66% of W1 and
fine-tuning with the mask frozen costs +0.00013 loss and saves ~190 B (H=12 912→724). Dead features are always
`[28,29,30,31,64,65,66,67]` (own men on the far rank, opponent men on theirs).

**Recommended shipped net: full features, H=8, Q16/P4, neuron-major `NW` with dead features zeroed ≈ 650–700 LZMA
bytes.** That leaves headroom under the ~1,000–1,400 B weight budget; H=12 (~860 B packed) is a drop-in alternative if
its A/B wins, but §5 above says it probably won't.

## Selection, if a cap is ever forced (equal-size comparisons)
- easiest 50% by a pilot model's loss: 0.00621 (best)
- WLD keep (keep with prob = empirical P(result | score bucket), keeps ~75%): 0.00629
- uniform 50%: 0.00632
- hardest 50% by loss: 0.00643 (worst)

Distillation labels are noisy, so hard-example mining backfires; the hardest 10% are 41% draws, median |score| 137.
But dropping any data from the full set still loses (drop-hardest-5% retrained = 0.00621 > full 0.00611), so **only
subsample if compute-bound, and then prefer WLD-keep or uniform.**

## Recommended `load()` rules (replace the four current ones)
1. Dedup by position text, keep the highest-depth label. (4.3% dupes.)
2. Drop only depth < 4 (0.8% of labels; shallow mate stubs). Keep everything else, mates included.
3. No per-game cap and no phase quotas. (A cap of 20 is harmless if you want to trim redundancy; 10 is too aggressive.)
4. No rank-based top-N. Train on all. If a hard size cap is needed, WLD-keep then uniform-trim to the cap.
5. Target `t = 0.7·σ(clip(score, ±1000)/K) + 0.3·R`, `K` chosen on the grid (here K=150 won). Mates clip to the win
   asymptote automatically.

## Validity note
These are 63k-label measurements on an 8-core box, not the full 1.5M-label VM run. Treat the orderings as decisions and
re-confirm the final net choice with the PLAN2 §9 A/B and ladder gates before shipping.
