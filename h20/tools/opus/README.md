# tools/opus — measurement tools used for the 2026-12-08 H20 review guide

All tools are stdlib Python 3.13 / Node 22. Nothing here ships in `main.py`.

| File | What it does |
|---|---|
| `make_house.sh <kit> <out>` | Builds `house.mjs` (importable house engine) and `server_seeded.mjs` (env that accepts `HOUSE_TRIAL_SEED`) from the kit's sealed `program/env/server.mjs`. Byte-identical to the module used for every run in `results/opus-2026-12-08/`. |
| `eval_l8_v2.mjs` | `eval/eval_l8.mjs` plus: per-game ending details in `--save-json`, `--house-nodes 125000` (L9), `--bank-scale x` (equal-time tests), `--house-seed n` (fresh perturbed house sample), `--eg-floor/--eg-mode` (endgame node-floor experiment). Defaults reproduce the old harness bit for bit (sp51 19/133/40, H12_CAND6 18/144/30, H12_noKL 22/136/34). Put it next to `l8_worker.py`, `engine_loader.py` and `house.mjs`. |
| `paired.py` | Paired A−B on the same ballots; `--combined A8 B8 A9 B9` gives the equal-weight L8+L9 gate number. |
| `build_engine.py` | Writes an sp53-template engine for any H from a trainer JSON (plan §4.3 encoder, offset sweep, H-dependent constants, antisymmetric or full W2). Rebuilds `candidate/H20_CAND6_real.py` byte for byte from `nets/H20_Q24-micro.json`. |
| `net_audit.py` | Gates A1/A3/A2.4: alive neurons, 8-bit SWAR pre-activation range on data and on synthetic extremes, tempo set, Lq_MSE/L_mat. |
| `nps_audit.py` | Interleaved solo-CPU NPS audit, paired median ratio vs the first engine (`PIPELINE_DIR`, `BENCH` env vars). |
| `trial.py` | Live-only practice trial on the kit's env + sealed scorer (no replay pass), with think-time audit from `calls.ndjson`. |
| `anatomy.py` | Draw/loss anatomy (final material, reason) from an `eval_l8_v2.mjs` JSON. |
| `probe.mjs` | Plays the engine from a given position against the house (endgame/tactic probes). |
