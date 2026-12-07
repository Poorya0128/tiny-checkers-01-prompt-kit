PLAN MODE ONLY — write implementation_plan.md, modify nothing in work/ or anywhere else. You are Neon (gemini-4-neon-xhigh). This is a RESUME run: a previous plan run for the same task stopped at 17:33 Tehran on a transient API stream error ("stream reading error: unexpected EOF"), NOT on a quota limit and NOT because the task failed. All of its measurements are saved. Do NOT start over — continue from the saved work below.

## What the previous run already measured (brain dir /home/hatch/.gemini/antigravity-cli/brain/bddad454-ec8f-484a-9e0f-e3d38b071863/, read it first)
- Scratch labs: ablations.py, common.py, h2h_par.mjs, lab1_compress_and_bytes.py, lab1b_more_lossless.py, lab2_ablation_bytes.py. Task logs under .system_generated/tasks/ (task-83, task-84, task-118 hold the latest numbers).
- Ablation byte table [MEASURED] on the sp51 host (H12 packed / H20 packed / raw): no_ASP 3870 (−71) / 4215 (−80); no_KL_full 3871 (−70) / 4226 (−69); no_LMR_full 3904 (−37) / 4255 (−40); no_LMR_double 3930 (−11) / 4283 (−12); no_RFP 3933 (−8) / 4285 (−10); no_RAZOR 3932 (−9) / 4279 (−16).
- Golfed H20 build: raw=8949, packed=4259 with base winners; fine NW offset sweep (lab 1B): OFF=54 packed=4238, OFF=57 packed=4240, OFF=58 packed=4237 — OFF=54 aligns residuals to printable ASCII (no escaped backslashes). H20 is still ~141 B over the cap before removals.
- The previous run had NOT yet measured the Elo cost of each removal and had NOT written implementation_plan.md. That is your remaining work.

## Context (verified facts, unchanged)
- Champion: sp51 = work/v3_sp51.py, packed 4,072 B (24 B spare). Manus 5-run mean ~1594 (1637/1643/1599/1569/1521), replay matched, bot_think_s 202.41–207.82 (3 of 5 over 205 s cap). L8 (96 pairs) = 0.4453. Net H12_Q24 CReLU PST, 12/12 alive, K=150. Advantages: JM (+8.33% NPS), TM_sp51, D5b, POOL 23,500,000. sp46 (4,027 B, ~1606) untouched fallback. sp51 files untouched; new version work/v3_sp53.py.
- H20_Q24 with full A6 lossless stack = 4,295 B (199 B over); H16_Q24 = 4,122 B (26 B over); H14_Q24 = 4,029 B (+67 B spare). H14 plan at /home/hatch/.gemini/antigravity-cli/brain/817d150e-9385-4ed5-ab3f-6aa1bde66e84/implementation_plan.md stays as the fallback track.
- Training data Gen-2 only (16,912,390 labels, 12,465,299 kept). Trainer work/train_twotower_v2.cpp (patched, CPU-only). Venue Kaggle CPU kernel (4 vCPU). Tarball /tmp/gen2-data.tar.gz = 229 MB ready. Deadline submit 2026-12-08 07:30 Tehran; new net usable ONLY if fully verified before then.

## THE USER'S ORDER (unchanged)
The remove-nothing constraint is LIFTED for this track. Remove the feature(s) that give LESS benefit than H20 — little or negative Elo — so the network upgrades to H20. Most optimal state WITH H20: maximize (Elo from H20) minus (Elo lost from removals), under 4,096 B with comfortable spare. Wherever code can be properly compressed, do it. H20 must be built correctly with the highest efficiency.

## REMAINING TASK — finish what the previous run started
1. Verify the saved byte numbers by re-running the ablation byte table once (do not trust them blindly; one re-run each is enough).
2. Measure every removal candidate's Elo cost: L8 96-pair vs the sp51 host (+ H2H where it matters), NPS delta, bot_think_s delta. Rank by Elo-per-byte; remove from the worst trade until H20 fits at ≤ 4,060 B (≥ 36 B spare, still fitting under +20% Gen-2 entropy stress).
3. Price H20 honestly (−6.1% NPS [MEASURED], think-time impact, POOL recalibration: POOL_final = floor(23,500,000 × 202 / bot_think_s_max) rounded down to 500k, think ≤ 205 s).
4. Exact integration diff (sp51 -> v3_sp53.py), character-for-character, plus verification commands (perft/exact/sym/det, TOP_MAIN_OK, RSS, MOVES_HASH).
5. Training plan for H20 (Gen-2 only, exact trainer command line H=20, exact Kaggle execution, post-train audits: alive 20/20, Gen-2-normalized gate Lq_MSE / L_mat < 0.460 target val_MSE_all ≤ 0.0076, SWAR −115..+115, L8 gate ≥ sp51 + 0.030 or DO NOT SHIP, Manus ×2 then ×3).
6. Fallbacks in order, each as "If X fails do Y; if unsure stop and report, never guess." If NO removal set fits H20 with acceptable cost, report plainly and name the best alternative (H16 with minimal removals, or H14 as-is).
7. End with a one-page execution checklist and a one-paragraph verdict: optimal removal set, bytes freed, Elo cost, H20's expected gain, net expected result.

Write the plan to implementation_plan.md in your brain directory. The user ordered this plan before any training or removal work begins. No code is to be changed by this plan task.
