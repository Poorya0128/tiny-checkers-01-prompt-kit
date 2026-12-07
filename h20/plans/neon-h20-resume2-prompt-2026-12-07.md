PLAN MODE ONLY — write implementation_plan.md, modify nothing in work/ or anywhere else. You are Neon (gemini-4-neon-xhigh). This is a SECOND RESUME run: the previous resume run stopped silently between 19:32 and 19:43 Tehran (no error step logged; process gone; Batch 2 task-127 was mid-run). Nothing is lost — all measurements are saved in brain dir /home/hatch/.gemini/antigravity-cli/brain/b4b6e70f-828f-4e14-a4d8-0da12cffb7ef/ (read it first). Do NOT start over — finish the remaining work only.

## What is already measured [MEASURED] (verify by reading the brain dir; do not re-run what is already solid)
- Step 1: all 43 ablation byte counts re-verified, 0 mismatches. Lossless stack (minify_v4 + OFF=52 + mk_merge + kl_slice + think_inline_gen + pack_v3): H12 3,895 B (−177 B vs sp51, bit-identical, MOVES_HASH=933d19e504a2), H16 4,052 B (zero removals, +44 B spare), H20 4,222 B (+126 B over cap nominal; 4,301 B under +20% jitter stress). H20 needs ≥126 B of removals + spare; target ≤ 4,060 B.
- Step 2: solo-CPU NPS audit done. Top speedups: no_STATIC_ALL +17.2%, no_PVS +14.2%, no_ORD_promo +8.7%, no_FUT +8.1%, no_H_full +7.0%, no_KL_full +6.9%, no_ASP +5.3%. Lossless golfs: zero NPS regression.
- Step 3A micro-train (Gen-2, 120 parts of g1): H12_PST Lq_MSE 0.008382 packed 3,862 B; H14_PST 0.008333 / 3,895 B; H16_PST 0.008232 / 3,957 B; H20_PST 0.008233 / 4,086 B (20/20 alive); H20_noPST 0.008738 / 3,989 B. **no_PST RULED OUT** (MSE worse than H12_PST). H20_PST real entropy confirms the 4,222 B nominal budget is conservative.
- Step 3B Batch 1 H2H (48 pairs = 96 games @ 3,000 nodes vs v3_sp51.py) COMPLETE — **eight zero-or-positive-Elo removal candidates freeing ~190 B combined (before non-additivity check)**:
  - no_KL_full −69 B, +40.0 Elo (+2.1σ), +6.9% NPS — removing killers GAINED Elo (hypothesis: killers override history ordering and exempt bad quiet moves from futility/LMR in checkers' low-branching tree; MUST confirm on full L8 96-pair).
  - no_ORD_promo −18 B, +14.5 Elo, +8.7% NPS
  - no_RFP −10 B, +14.5 Elo
  - no_LMR_double −12 B, +3.6 Elo
  - no_TT_repl −29 B, +0.0 Elo
  - no_IIR −23 B, +0.0 Elo
  - no_S3_MK_fast −16 B, 0.0 Elo (identical tree)
  - no_TT_cap −13 B, 0.0 Elo
  - Moderate cost: no_QC_promo −7.2 Elo, no_RAZOR −10.9 Elo, no_H_malus −18.1 Elo (−44 B). Expensive: no_ASP −19.0 Elo fixed-node / ~−15.6 time-equalized (−80 B).
- Step 3C Batch 2 STARTED: no_STATIC_ALL −36.3 Elo (10/66/20, 48 pairs) — expensive, ruled out. Batch 2 was interrupted mid-run; re-run its remaining candidates only if needed for the verdict.

## Context (unchanged)
- Champion sp51 = work/v3_sp51.py, packed 4,072 B. Manus 5-run mean ~1594, L8 0.4453 (re-confirmed in this run: W19/D133/L40, se 0.0207, 22.0 min). Net H12_Q24 CReLU PST. sp46 (4,027 B, ~1606) untouched fallback; sp51 files untouched; new version work/v3_sp53.py.
- H14 plan (fallback) at /home/hatch/.gemini/antigravity-cli/brain/817d150e-9385-4ed5-ab3f-6aa1bde66e84/implementation_plan.md.
- Training data Gen-2 only (16,912,390 labels, 12,465,299 kept). Trainer work/train_twotower_v2.cpp (patched, CPU-only, H ≤ 32). Tarball /tmp/gen2-data.tar.gz = 229 MB ready. Deadline submit 2026-12-08 07:30 Tehran.

## THE USER'S ORDER (unchanged)
Remove the feature(s) that give LESS benefit than H20 — little or negative Elo — so the network upgrades to H20. Most optimal state WITH H20. Wherever code can be properly compressed, do it. H20 must be built correctly with the highest efficiency.

## REMAINING TASK — finish the plan
1. Combined-removal verification (the decisive check): build the combined set of the eight free candidates on the sp51 host and measure (a) packed bytes — do the ~190 B add up, or is there overlap? — (b) full L8 96-pair vs sp51 (gate: ≥ sp51 + 0.030 or DO NOT SHIP), (c) NPS and bot_think_s. If the combined set does NOT hold its Elo, drop the weakest member(s) and re-test — do not ship a combination you have not measured together.
2. Full L8 96-pair confirmation on the finalists that matter (no_KL_full alone is the single most important confirmation: +40 Elo at 2.1σ on 96 games needs a 192-game confirmation before the plan may claim it).
3. Price H20 honestly (−6.1% NPS [MEASURED], think-time impact, POOL recalibration: POOL_final = floor(23,500,000 × 202 / bot_think_s_max) rounded down to 500k, think ≤ 205 s).
4. Exact integration diff (sp51 -> v3_sp53.py), character-for-character, plus verification commands (perft/exact/sym/det, TOP_MAIN_OK, RSS, MOVES_HASH).
5. Training plan for H20 (Gen-2 only, exact trainer command line H=20, exact Kaggle execution, post-train audits: alive 20/20, Gen-2-normalized gate Lq_MSE / L_mat < 0.460 target val_MSE_all ≤ 0.0076, SWAR −115..+115, L8 gate ≥ sp51 + 0.030 or DO NOT SHIP, Manus ×2 then ×3).
6. Fallbacks in order, each as "If X fails do Y; if unsure stop and report, never guess." If the combined free set fails, name the next-best set (e.g. adding no_RAZOR or no_QC_promo at measured cost) and the honest alternative (H16 with minimal removals, or H14 as-is).
7. End with a one-page execution checklist and a one-paragraph verdict: optimal removal set, bytes freed, Elo cost, H20's expected gain, net expected result.

Write the plan to implementation_plan.md in your brain directory. The user ordered this plan before any training or removal work begins. No code is to be changed by this plan task.
