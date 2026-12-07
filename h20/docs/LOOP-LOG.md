# Loop log — tiny checkers improvement loop (2026-12-05)

Rule (user order 2026-12-05 13:49): after every loop iteration, note what was done,
the result, and where our weakness was that made us fall short.

Authorization (2026-12-05 13:50): user granted FULL permission for everything during
his rest (few hours) — no permission asks. Agent's own guardrail kept: no make.fun
submit while he is away (build not final anyway; freeze is 2026-12-07), no 9router
service changes, no datagen interruption.

## Loop 0 — Manus calibration (done 13:41)
- Did: uploaded experiment pack (house.mjs, vs_house.mjs, net_move.py, net_now_engine.py)
  to Muse storage; Manus downloaded it, sha256 matched exactly, ran 1 pair.
- Result: Manus 0.7500 (1W/1D) = local 0.7500 (1W/1D). Identical.
- Weakness found: none in the pipeline. Manus runs our code verbatim.
- Next: full 78-pair experiment on Manus (running), H=8 training locally (running),
  PVS/LMR variants built and smoke-tested OK.

## Loop 1 — decisive experiment DONE on Manus (13:55)
- Did: full 78-pair net1-vs-house experiment on Manus (6 shards x 13 pairs, 32k nodes,
  task XUkrLdYkMBgFnqvSh7owNH, 2 credits). Local restart running as cross-check.
- Result: shards 0.7885/0.7885/0.7692/0.8077/0.6923/0.7115; combined W/D/L=84/69/3,
  mean=0.7596, lower90≈0.727. Only 3 losses in 156 games.
- Decision (Neon rule): mean>=0.62 and lower90>0.57 → BUILD Node Gen-1 teacher + EGTB.
  PASSED decisively.
- Elo read: ~+200 over house-32k (~1280) → net1 ≈1480 at equal nodes. Still ~180
  below #1 (1660). 
- Weakness: net1 trained on only 557k labels (full ~1.9M arrives 17:30); no search
  stack yet (PVS/LMR untested on net); no EGTB; clock budget still conservative.
- H=8 training done: val=0.006538 vs H=12 0.006492 (H=12 slightly better). H=8 engine
  built for A/B.
- Next: H=14 training; Manus A/B (PVS, LMR, H8 vs H12); consult Neon with result;
  Node Gen-1 teacher design.

## Loop 2 — H sweep + size + cross-check (14:06)
- H sweep on 557k labels: H=8 val 0.006538, H=12 0.006492, H=14 0.006345.
  H=14 wins on val (Neon right). Engines built for H8/H14.
- Size probe: packed H=12 5,278 B, H=8 4,933 B — both over 4,096 cap.
  Weakness: base engine source 11,121 chars vs rank-4's 7,556 total. Code golf
  required before freeze (Dec 7). Weights H12 ≈1,664 chars ≈1,080 packed bytes.
- Cross-check: local shard 2 finished 24/25/3 = Manus shards 4+5 combined 24/25/3.
  Exact match. Manus pipeline fully trusted now.
- PVS A/B on Manus: running (task TJB4MrPG4JjY6arhUj4ePH).
- Neon consultation sent (decisive result + 5 questions: Gen-1 teacher, EGTB, size,
  updated P(beat 1660), blunt critique). Prompt/output in ~/workspace/makefun-checkers/.
- Speed bench for net engine: running.

## Loop 3 — C++ trainer + teacher + A/B results (14:22)
- C++ trainer built (train_cpp.cpp, Mode A = train.py replica): 14 s vs ~10 min,
  val 0.006437 (H12) vs Python 0.006492; exactness 1000/1000. Full-data training
  will take <1 min. Weakness: single-tower arch only; two-tower SCReLU+buckets
  (Neon) not yet built — needs new engine eval + quantization path.
- Speed: net engine 97,124 nps clean (gate 58,100 PASS; even above v1 83,033).
- Size golf pass 1: log removal 5,278 -> 5,118 B. Pass 2 delegated (dead eval
  constants, inlines). Weakness: code-only LZMA 3,894 B — golf is on critical path.
- PVS A/B (Manus, 78 pairs @16k): mean 0.522, W/D/L 26/111/19 -> lower90 ~0.494
  REJECT standalone. LMR A/B: mean 0.516, 22/117/17 -> REJECT standalone.
  Confirms Neon: isolated tests on old engine underreport; build coupled stack.
- Node teacher (teacher.mjs): netEval exact 1000/1000 vs Python. Gate Match 1
  (teacher 100k vs house 250k, 78 pairs) running. datagen2.mjs written +
  smoke-tested (2 games, 96 labels) by subagent.
- Data at 14:16 Tehran: 1,238,528 labels total; ~197k/hr; final ~1.88M at 17:30.

## Loop 4 — stack engine + EGTB + gate (14:42)
- net_stack.py built from net_golf.py: TT quiet-key gate (c>23), mate-in-TT
  (ply-adjusted), killers + history malus, PVS (root+node), LMR (zero-window,
  crowning guard), IIR, draw-scaling fix (r*(40-c)//20 if c>19).
  Verified: t_net 1000/1000, perft 0 mismatches.
- Sanity A/B (13 pairs @16k, local): stack vs net_now mean 0.5769, 6/18/2,
  lower90 0.5050 — promising, small sample. Full A/B on Manus later.
- EGTB (kings-only <=2v2 DTC) written from scratch in Node (egtb.mjs, 1.4 s
  build) and Python (egtb_py.py, 9.7 s build via GEN/MAKE). Both agree on all
  samples; independent brute force (house movegen, depth 15) confirms K vs K
  double-corner is a forced win. Wired into teacher.mjs leaf probe.
  Weakness: Python build 9.7 s too slow for entry startup — rewrite with
  direct bit ops (Node style) before integrating into entry.
- Teacher gate Match 1 moved to Manus (local too slow: 30 s/pair).
  First 13 pairs local (pre-EGTB teacher): 9/14/3 (0.615) — below 0.68 pace.
- AlwaysData: user built 8-core server (account poory, ssh-poory.alwaysdata.net).
  API token = Profile menu (2FA required); secure entry link sent. SSH: my
  public key sent to user to add; connection tested, permission denied until
  key added. Password generation in chat refused per rules; secure form sent.

## Loop 5 — AlwaysData + Manus datagen (14:59)
- AlwaysData SSH live (poory@ssh-poory.alwaysdata.net, Xeon E5-1650 v4 8 cores,
  ~210k nps/core under load). Tests running there: stack vs net_now 78 pairs
  @16k (6 shards) + gate Match 2 teacher-down-a1 vs house-125k (2 shards).
- After tests: 8 datagen workers auto-launch (seeds 11-18, gi 900000+),
  stop 14:00Z; server watchdog relaunches dead workers; my SSH monitor every
  5 min; data fetch every 30 min into .dev/data/ad*.
- Manus datagen task RBwZf3c4tjZCoCzqHqwMpF: 6 workers seeds 21-26 gi 2000000+,
  target 1M labels, checksum verified by Manus agent, running.
- net_stack.py now includes fast EGTB (buildtb, 4.2 s build, probe in EVAL+S).
  Packed size 5,741 B — OVER cap; needs two-tower/minify golf before freeze.

## Loop 6 — aspiration+RFP, Neon consult #2 (15:55)
- net_stack.py: aspiration windows (D>=4, +-30, widen on fail) + RFP (d<=2,
  quiet only, margin 90*d) added. t_net 1000/1000, perft 1-6 exact.
  5-pair sanity 0.40 (noise). Full A/B tonight with net1_full decides.
- A/B stack vs net_now FINAL (78 pairs @16k, AlwaysData): 44/78/34 mean 0.532,
  lower90 ~0.49 — positive, unproven. Weakness: search stack alone gives little;
  net quality + clock are the big levers.
- Gate Match 2 FINAL: teacher down a1 = 0.288 FAIL (expected with net1).
- Manus datagen: 17,372 labels retrieved+verified (sha matches, format clean).
- Totals 15:35 Tehran: 1,514,387 labels (S1 259k, S2 378k, S3 376k, S4 378k,
  local 85k, AlwaysData 20k, Manus 17k). AlwaysData workers ~70k/hr.
- Neon consult #2 sent (engine review + new ideas with math proofs). Running.

## Loop 7 — Neon consult #2 bugfixes implemented + A/B (2026-12-05 16:30 Tehran)
- Implemented all Neon-verified fixes in net_stack.py: PVS re-search condition, TT depth-preferred replace, TT c-gate 23→19, killers as okey bonus (below crowning), history side-key + gravity clamp, IIR forced-move guard, KIL 512 + cleared in THINK, EVAL tbprobe removed, root TB early-exit (abs>=7500), TT cap 1M, CAPSRC/STEPDST/JUMPS/GEN inline shifts, NNEVAL unrolled + skip zero kings, soft-stop (0.48 budget), clock NEW-6 (G=1.4M, HI=250k, divisor 28-m, rating tiers, adaptive DR +20/0/-25), http keep-alive.
- EGTB replaced: exact-DTC 2K-vs-1K + 1K-vs-1K only (was buggy 2v2 DTM), win-type tracked (capture c+v<=40 vs stalemate c+v<40). Startup 4.39s→0.60s. Same fix in egtb.mjs. teacher.mjs: style netJit ±4cp added. datagen2: label 48k, R(3)==0 sampling.
- Verified: py_compile OK, t_net 1000/1000 x2, perft 1-6 exact, TB samples match old table.
- Speed: 66,904 → 82,316 nps (+23%). Still below net_now 96,551 — remaining gap is NNEVAL/GEN Python overhead; two-tower to_bytes eval is the fix (Dec 6).
- A/B vs net_now (Manus, 78 pairs @16k, task 9tHVpgMetCgqf3MPX75GKo): 37W/110D/9L, mean 0.590, lower90 ~0.566 — PROVEN improvement (was 0.532/0.49 unproven). ≈ +63 Elo at equal nodes.
- Packed size grew 5,741 → 6,464 B (unrolled code). Size work Dec 6-7: minify + two-tower + delta encoding + dead code (SH/bits).
- Weakness: nps still 15% behind net_now; size over cap by 2,368 B; clock changes untested in time-control sims yet.
- Data at 16:20 Tehran: 1,688,680 labels total; workers stop 17:30.

## Loop 8 — Neon consult #3 fixes + rating (2026-12-05 17:25 Tehran)
- Rating measured (Manus QhzojAGemftqbmjNvbMrRN): 32k even 100W/55D/1L mean 0.817 → ~1545 Elo; 125k even 50W/26D/2L mean 0.808 → ~1634; a1-down 32k 41W/26D/9L mean 0.711 (handicap costs ~104 Elo). Trial estimate ~1570-1600. #1 = 1660.
- Consult #3 (29,030 B) found 2 CRITICAL bugs in my aspiration/RFP code (both verified in source): root inverted-window S() calls after fail-high; RFP guarded alpha instead of beta (fired 3,288x on mate/TB bounds). Also: TT c-gate breaks EGTB exactness, TT replace flag==0 flaw, IIR usett guard, http keep-alive https/path/double-POST bugs, clock G=1.4M blows 360s.
- All fixed: root break+promotion+v<hi, RFP beta==alpha+1 & |beta|<7500 moved before GEN, TT probe before GEN, TT c-key popcnt<=5, TT replace depth rule, IIR usett, TB ply-subtract + DR draws + 7000 TT threshold, killer crowning guard + slot scores, history bonus cap 400, post() reverted to urllib, G=900k provisional, GEN direct shifts, NNEVAL u>>=16 loop.
- Verified: t_net 1000/1000, movegen vs house 600/600 exact, house perft [7,49,302,1469,7361,36768] matches engine (my recreated perft script had wrong standard-English expected values — house variant differs).
- Speed: 82,316 → 87,657 nps. Packed 6,426 B.
- Weakness: size still +2,330 over cap (code alone 5,156 B per Neon — needs all 6 cuts Dec 6); clock G needs Docker NPS measure; EGTB cap_reset edge (1,136 pos) unfixed; nps still 9% behind net_now.

## Loop 9 — 2026-12-05 evening (trainer bug + Gen-2 launch)
- Trainer bug FIXED (L2 unit mismatch in train_cpp.cpp:286 crushed W2q to ±1/±3). Retrained H12/H14 on all 2,005,689 Gen-1 labels: val 0.006020/0.005947. Manus A/B: fixed H12 0.538, H14 0.561 vs old; H14 vs H12 head-to-head 0.534 → H14 champion. Rating: 1561 @32k fixed-power, ~1650 @125k, trial est. 1590–1620. Gap to #1 (1660): ~40–70.
- Gen-2 datagen launched with patched teacher (PVS + single-reply ext + 64k labels + 55/35/10 mix) on S1–S4 + AlwaysData. Stop 2026-12-06T06:00Z.
- Weakness: broken nets wasted ~1 day of A/Bs; root cause was my own BCE trainer edit (L2 add-on) — lesson: A/B every trainer change on small data first.

## Loop 10 — 2026-12-05 night (NPS + NEW-5 + Path B trainer)
- NPS optimizations (behavior-identical, 50/50): 84,367 → 89,865 nps (+6.6%).
- NEW-5 (razoring + futility + 2-ply LMR + fail-high fix): Manus A/B 0.556 (+39 Elo fixed-node, ~+27 at fixed clock after NPS cost 71,786 vs 82,145). KEPT.
- Path B trainer (train_cpp2: SCReLU + 4 buckets + STE-QAT + λ): rehearsal on Gen-1 → v3 A/B 0.492 (−6 Elo vs H14). H18 val worse (0.003852 vs 0.003804); λ0.75 worse ratio. Q32 variant A/B running.
- Weakness: Path B gains not proven on Gen-1; decision rides on Gen-2 data (tomorrow).

## Loop 11 — 2026-12-05 night (golfing)
- Packed size: 6,965 → 5,588 B (cap 4,096). Minifier (AST rename + tokenize + semicolon join), neuron-major mod-86 delta NW (1,492→1,204 LZMA), buildtb GEN reuse (TB identical), dead code removal, expression golf. All steps verified 50/50 identical moves.
- Ablation A/Bs launched: no-EGTB and no-malus variants (Manus K3Jo4wqSmJC8oZgBKY6AnV) to price feature drops if golf falls short.
- Weakness: source-level golf yields little under LZMA; may need feature drops (~1,500 B short).

## Loop 12 — 2026-12-05 late night (Neon consult #7 + size war)
- Neon consult #7 caught 2 bugs: (1) pack.py produced SyntaxError file (null bytes in b"""...""") — the "5,342 B" figure was invalid; true valid baseline 5,423 (kit). (2) G undefined in main() after constant inlining — fixed (6200 * tier).
- pack.py rewritten: triple-quoted latin-1 str + .encode('l1'), no format=2, lc/dict/nice_len sweep minimizing final packed size, compile()+round-trip assert.
- NW re-encoded: 1,800 weights (dropped 120 dead man-promotion squares), 2D predictor (f-4/f-1)>>1 mod-86, zigzag@40. NW LZMA 1,146→1,043. t_net 1000/1000.
- Clean main (urllib post kept; dropped 30-retry, sorted-NAME check, GEN call). Engine golf: BC alias, dr local, StopIteration for Abort, ttm folded into scorer (25<<40 — first try 3<<37 changed behavior 42/50, fixed), MAKE/front inlined, P golf, GEN E param, tkey→tuple (NPS equal), buildnet inlined at module level, THINK return trimmed.
- Feature drops applied: EGTB (ablated −4), malus (+3), aspiration windows, unify root into S(ply=0) with RB global (no LMR/IIR at root). Size: 5,422 → 4,311. NPS 74k (backup 80k — aspiration removal costs nodes/iteration).
- Candidates built: net_v2_nostatic.py (4,213; +IIR/RFP/razoring/futility drops), net_v2_min.py (3,986 UNDER CAP; +killers/history drops; NPS 103k +39%).
- A/Bs running on Manus: unified vs backup (fHbkaXdxCZrQ5LzSwN3Mxj), min vs backup (3jPNS7MN7BEqin3c5jk9Xs). 312 games @16k each.
- Weakness: lossless golf floor ≈4,300 — under-cap requires feature drops; cumulative Elo cost being measured. Gen-2 data training tomorrow (stop 06:00Z) is the main strength lever left.

## Loop 13 — 2026-12-06 12:00-12:20 Tehran (Neon plan-only + Muse implements)
- User order: Neon plans ONLY (no tests), Muse implements under cap, Manus tests. Rank-4 (lihua2223) ideas to be STRENGTHENED, not copied.
- Neon plan delivered (58,560 B, neon-planonly-output-2026-12-06.txt): 6 ideas, priority 4>5>1>6>2>3, Tiers A-D budgets, 5-step sequence. Key findings: baseline already had quiet-scaling; SWAR lanes already packed but recomputed; root unification -40.6 Elo (keep separate root); malus -33.1 (keep).
- Step 0 DONE: v3_s0_golf 4,013 B (razoring dropped, /move flattened), match=50/50 vs baseline.
- Step 1 DONE: v3_s1_swar (incremental SWAR acc + DX + CL-4096 + struct/eval DOT + EVAL quiet/cap scaling) 4,188 B (over cap, H12 net), match=50/50 pre-scaling, acc invariant 0/200 games, NPS ~74k.
- Step 2 DONE: v3_s2_bank (node bank POOL=26M/MAXM=300k placeholders) 4,313 B; budget sim found floor bug (1721<2000 in marathon) — fixed max(2000,...) order; 4 profiles OK.
- Step 3 IN PROGRESS: trainer phase-buckets flags added (ph=2n-kings, bt1/bt2 in JSON), verify.py updated, build_v3_engine.py written (v3 template + net swap, 1/3 buckets, CReLU/SCReLU). Bucket test matrix running (4 runs H10_Q24).
- Datagen Gen-2 restarted 11:45 (8 workers, no stop) — still running.

## Loop 14 — 2026-12-06 12:20-13:37 Tehran (Steps 3-5 built, Tier D L8)
- Bucket test (H10_Q24): ph(14,26)+antisym best Lq_MSE 0.006024 vs raw 0.006105, ph(16,28) 0.006065, unconstrained 0.006092.
- N-sweep: N1b H10Q24 4,088B Lq 0.006231; N2 H10Q20 4,065B 0.006283; N3 H8Q20 4,015B 0.006377; N4 H8Q16 3,970B 0.006575; SC H10Q32 4,137B 0.006187. All v3 nets worse Lq_MSE than baseline H12 0.005819.
- Tiers built (verify PASS all): A=4,088B under cap; B=4,279B (mopup actual +214B vs est 115); C=4,552B (EGTB actual +537B vs est 305); D=4,689B. EGTB Bellman 246,512/246,512 exact; startup 7.39s. Mopup sym 0/200 bad.
- Tier D L8 48-pair: 0.4323 (10W/63D/23L, se 0.0286) ~1539 vs baseline 0.4479 ~1550, champion 0.4583 ~1557. Net downgrade outweighs EGTB+mopup at fixed nodes; L8 bypasses main() node bank.
- VM restarted 4th time today during first Tier D L8 run; relaunched, completed 808s.
- Neon bug-review prompt written (neon-review-prompt-2026-12-06.md), awaiting user approval to send.

## Loop 15 — 2026-12-06 (sp speed line + Manus grades)
- sp9 (fast engine, H10 3-bucket): 4,658 B, NPS 104k, Manus grade 1554/1569 (22M bank), replay matched. Rank-5 on Manus: 1600/1574.
- sp21 (4,095 B) Manus Elo 0 — FATAL: main() indented inside def main() (from sp10 edit). Neon 1650 consult found it + root TT key mismatch (b|w vs me|op) + 9/14 dead neurons in sp_h14b1 (smooth 1.5e-4 kills neurons; p2 nets smooth 5e-5 all alive).
- sp22-25: bugs fixed, p2 H12 net in fast engine, L8 stuck 0.4010 vs baseline 0.4479. Aspiration restore (sp26) no help (0.3802).
- Root cause found by S-diff vs p2 baseline: RFP block (incl. d==1 fail-low) + killers had been dropped for size. sp27 (+RFP) L8 0.4219; sp28 (+killers) L8 0.4531 — back to baseline, 4,508 B over cap. Manus sp28: 1572/1604 (best yet).
- sp36 (pruned H12b1, 4,091 B) Manus Elo 0 — my golf `45 * g["handicap"]` crashed (handicap is a LIST). Fixed sp37 (4,089 B): Manus 1570/1534.
- Opus v4 on Manus: 1489/1519 (weaker than ours). User: no training until host version ready; grader tests on Manus only; Elo is the only criterion.
- Gen-2 datagen counts 2026-12-06 ~19:00: S1 1,883,722; S2 2,556,094; S3 2,565,063; S4 2,632,163 → 9,637,042 labels, still running (do not stop).

## Loop 16 — 2026-12-06/07 (Neon lossless fit stack)
- Neon fit consult (neon-fit-output2-2026-12-06.txt): full sp28 fits ≤4,096 B losslessly. Stack: S→MK dedup, shift-JUMPS (no VALID checks needed), clean NW decoder (offset 83, literal B1q/W2q/B2q), micro/token golfs, ORD factor, gc.disable, TT 1<<20, drop NNEVAL, POOL 26M/MAXM 280k.
- Implemented sp38 (S→MK + shift JUMPS): 4,275 B, match=50/50 vs sp28. sp39 (+clean NW decoder): 4,211 B, exact 1000/1000. sp40 (+golfs, gc, 26M): 4,150 B. sp42 (+ORD, −NNEVAL): 4,114 B. sp43 (+inline NH/Q, KEY factor): 4,117 B. All match=50/50 vs sp28, det PASS. verify.py patched: NNEVAL fallback to EVAL+mkacc.
- Remaining: −21 B to cap (pack sweep running; d==1 razor drop = −15..19 B reserve, ~0 Elo per Neon).
- Neon tweaks queued after fit: T4 LMR+iskil fix (sp28 missing `and not iskil`), T3 RFP/futility margins, T5 aspiration ±22, T1 contempt DR split, T6 budget divisor. POOL calibration from Manus bot_think_s (target ≤225 s, max_move_s ≤4.0 s).

## Loop 17 — 2026-12-07 (sp44→sp47, Neon xhigh consult, Manus grades, lihua calibration)
- Neon sp45-improve consult (xhigh, ~85 min, neon-sp45-improve-output-2026-12-07.txt + brain/8f18c88a/.../implementation_plan.md): G_FAST golfs −96 B; R1 +10.9, T3a +5.4, T4c +2.7 (H2H 128 games); T3b −16.3, K1 −19.0 rejected. POOL WARNING: 26M → bot_think_s 230–260 s on Manus, ~408 s on 40%-slower grader > 360 s → must ship ≤205 s; POOL 23M/MAXM 250k recommended.
- sp46 (G_FAST only): 4,027 B, match=50/50 vs sp45, MOVES_HASH identical 42da4bcecb82, NPS 85,060. Bugs fixed during build: G8 THINK indent (match 13/50), G7 missing bool() in ORD crowning term (match 47/50).
- sp47 (sp46 + R1/T3a/T4c/T5): 4,055 B, NPS 86,654. L8 0.4401 (se 0.0188) vs sp28 0.4531 — within noise. Manus: 1591/1545 (~1568), replay matched, bot_think_s 237.35/237.70 s (>205 s cap — POOL must drop).
- sp46 Manus: 1593/1638 (~1616, best mean yet; run2 1638 > top-10 bar 1630), replay matched. Audit command quoting failed (no bot_think_s captured; same POOL 26M → expect ~237 s).
- Conclusion: search upgrades did NOT help on Manus; sp46 is the best under-cap version. sp48 = sp46 + Stack-A (S3/T1a/T6, POOL 23M/MAXM 250k) is next.
- lihua2223 V24 calibration (public repo, submitted 2026-12-04, server Elo 1630, W7/D16/L1): Manus grade-local 1606/1546 (mean 1576), replay matched, bot_think_s 196.75/190.90 s (under cap). Offset: Manus reads ~54 low vs server (1576 vs 1630), uncertainty ~±75 (one calibration point, both sides noisy) — consistent with zero, point estimate −54. Implied server Elo: sp46 ~1670, sp45 ~1647, sp47 ~1622, sp43 ~1661. Rank 5 = qingxiuaa 1640 (source withheld, untestable); rank 6 = lihua2223 1630.
- Neon xhigh net-upgrade consult started 2026-12-07 09:35 (neon-net-upgrade-prompt-2026-12-07.md) — live-supervised by user order; first launch failed (agy not on PATH for nohup), relaunched with full path ~/.local/bin/agy.
- Gen-2 datagen still running (14,287,110 labels 2026-12-07 07:16). TRAINING still on hold (user order) until host version ready.
- Leaderboard 2026-12-07 ~09:45: #1 sprooc 1690, #2 bright-wren 1680, #3 zhibi-liu 1680, #4 zesty-puffin 1650, #5 qingxiuaa 1640, #6 lihua2223 1630 (ranks 6–15 all 1630).

## Loop 18 — 2026-12-07 (sp48 Manus + Neon diagnosis, sp49 mine, sp50 Neon stack, Manus sp49)
- sp48 Manus (task XGfJaLNvYFtdzFwN3KXfSk): 1526/1558 (~1542), replay matched, run2 bot_think_s 208.67 s, max_move_s 0.58 s. H2H vs sp46 (fixed 6k, 64 pairs): W24/D85/L19, +13.6 Elo — search fine, Manus drop is main() (POOL/T6 starvation + static DR). L8 0.4401 (96 pairs), same as sp47, below sp28 0.4531.
- Neon sp48-report consult (xhigh; first run killed by restart ~35 min; resume pid 1760, ~66 min, plan written brain/011e27ed-.../implementation_plan.md): single-trial SD ~69 Elo (2-run mean SD ~49); draws 59/59 were 40-ply no-capture, 47/59 reps, 61% kings-only; budget sim 32M + max(12,32-m) + 8k floor cuts floor hits 23.8%→0.7%; D3 2-Fold Rep −19.0 Elo [MEASURED], D4 EvMopup −8.1 [MEASURED], D5 Root Instability +13.6 [MEASURED]; HOST 3,991 B; locked primary = HOST + D5 + D1b + D2_2tier + D3_root = 4,089 B, POOL 28M provisional (tiers 215s safe / 255s balanced-max default / 275s aggressive-max). DQ warning: live/replay timeout mismatch = whole submission unranked (grade_tierA.txt 384.4 s case).
- sp49 (mine, from sp48: POOL 32M, max(12,32-m), 8k floor, continuous dynamic DR -(100*dm+200*dk)//4): 3,998 B, verify PASS, MOVES_HASH 42da4bcecb82 (search = sp46/sp48). H2H vs sp46: W24/D85/L19, +13.6 (identical to sp48 — H2H bypasses main()). Manus (task Kac2scLteSnpTnc9rAhCdo): 1609 (W3/D18/L3, spare 907) / 1576 (W3/D16/L5, spare 858), mean ~1593, replay matched both; audit file NOT FOUND both runs (no bot_think_s/max_move_s captured); wall 668.6/700.3 s. Mean 23 below sp46 (~1616) — within 2-run noise (SD ~49), NOT a proven regression; 51 above sp48.
- sp50 (Neon locked stack, built from sp48 + 8 changes): 4,089 B, verify PASS, MOVES_HASH 2560c8f1993c (matches plan exactly), match 47/50 vs sp46 (D5/D3_root change 3/50 — expected). Neon audit consult: CORRECT — diff matches all 10 hunks / 95 lines character-for-character. Manus task 5WBEmmTHADXUkPU6dyXKTj running (run 1 in progress at last check). L8 sp49 running (started 12:44, ~13:15 ETA).
- User orders this loop: do BOTH tracks (Neon plan + own build), no specific time pressure; send sp49 + sp50 to Manus; Neon audits sp50 build. Training still on HOLD. Freeze today 15:30 Tehran, deadline 2026-12-08 07:30 Tehran. sp46 remains ship fallback.
- sp50 Manus (task 5WBEmmTHADXUkPU6dyXKTj): 1581 (W6/D13/L5, spare 1822) / 1584 (W3/D17/L4, spare 891), mean ~1583, replay matched; audit: run1 moves=1473 bot_think_s=249.87 max_move_s=0.74; run2 moves=1393 bot_think_s=253.07 max_move_s=0.66. Think ~250 s > 205 s live-safe cap (0.60x grader → ~417 s > 360 s DQ risk). Run 1 had 6 wins (best yet) but Elo 1581 — wins vs lower ladder levels. sp49 L8 0.4401 (same as sp47/sp48). NEITHER sp49 (~1593) nor sp50 (~1583) beat sp46 (~1616) on Manus; gaps inside 2-run noise (SD ~49). Neon round-2 consult launched (neon-round2-prompt-2026-12-07.md) — diagnose why local gains didn't translate + lock ONE sp51 stack, fast (freeze 15:30).
- sp46 RETEST Manus (task FoF94MTAAZLWUykwMRAF8Q): 1626 (W6/D10/L8, spare 1839) / 1565 (W2/D21/L1, spare 684), mean ~1596, replay matched; audit: run1 moves=1348 bot_think_s=240.56 max_move_s=0.68, run2 moves=1302 bot_think_s=243.52 max_move_s=0.63. sp46 4-run mean now (1593+1638+1626+1565)/4 = ~1606, range 1565-1638 (73-pt spread = single-trial noise). Gaps vs sp46 4-run mean: sp49 -13, sp50 -23 — ALL inside noise; sp46/sp49/sp50 statistically equal (~1580-1610). sp46 think ~242 s ALSO above the 205 s live-safe cap (was only estimated ~236 s before; now MEASURED) — timeout risk applies to sp46 too, not just sp50.
- VM RESTART ~13:24 (uptime 12 min) killed Neon round-2 first launch (0-byte output, empty brain dir 7908a2a4). Relaunched 13:36 pid 4010, brain d482dd2e; alive at 13:39, reading harness files (gauntlet/score/server.mjs). NOTE: round-2 prompt premise (sp46=1616, gap 33) is now stale — retest makes gap 23 and sp46 4-run mean 1606; do NOT message Neon mid-task; apply correction when it reports, before building sp51.

## Loop 19 — 2026-12-07 ~15:55 Tehran (sp51 Manus + Neon net plan)
- sp51 (Neon round-2 lock: HOST+JM+D5b+TM_sp51, POOL 23.5M, 4,072 B) Manus grade-local x2, task CNFtivDFCxZwr9N9k2hWzX:
  - Run 1: Elo 1637 (W5/D13/L6, spare 1567), replay matched, bot_think_s 202.41, max_move_s 0.66, wall 562.8 s
  - Run 2: Elo 1643 (W7/D13/L4, spare 1965), replay matched, bot_think_s 204.38, max_move_s 0.73
  - Mean 1640 vs sp46 pooled ~1604 => +36 Elo. Think time BOTH runs <=205 s (live-safe), vs sp46 ~241 s (DQ risk).
  - Eligible: ranked yes. sp51 is now the best verified candidate.
- Neon net plan (remove-nothing H-max + precise training plan, plan mode, pid 2929, started 15:33) still running at 15:52: measuring lossless stack + real-net matrix H12/H14/H16/H20 x Q24/Q32 on sp46 source. No plan yet.
- User order 15:53: net must be COMPACT but strong — "a masterpiece of software engineering" (small size, big strength). Apply as the bar when Neon's plan lands; do not message Neon mid-task.
- Kaggle: data tarball /tmp/gen2-data.tar.gz 229 MB OK (15:31). Trainer patched + smoke-tested. Training kernel NOT pushed yet — waits for Neon's plan (user order: plan first).
- Freeze 15:30 passed with sp51 verified on Manus (1640) and sp46 fallback (~1604). Submit deadline 2026-12-08 07:30 Tehran. NO submit without explicit order naming the version.

## Loop 20 — 2026-12-07 ~15:59 Tehran (host change sp46 -> sp51)
- User order: ALL net work planned for sp46 now moves to sp51. sp51 (Manus 1640, live-safe) is the new host; sp46 stays untouched as fallback.
- Consequence: Neon net-plan consult (pid 2929, started 15:33, prompted for sp46 host) is mid-task — DO NOT message it. When its plan lands, adapt/redo it for the sp51 host (same remove-nothing rule, same compact-but-strong bar) before any training run.
- Manus sp51 extra runs in flight: single XLGS9hsBT8wVKD6YSh5zNP + double 4UE7bQoPmSqvaPTogzmCtA (3 runs total).
- MEMORY.md updated (sp51 1640, host move, due 12-08 07:30, no-submit rule kept); file ~20,001 B.

## Loop 21 — 2026-12-07 ~16:08 Tehran (sp51 Manus run 3)
- Manus single task XLGS9hsBT8wVKD6YSh5zNP DONE: sp51 run 3 = Elo 1599 (W3/D19/L2, spare 872), replay matched, wall 488.4s, bot_think_s=207.32 (ABOVE 205s cap; runs 1-2 were 202.41/204.38), max_move_s=0.64.
- sp51 3-run mean now (1637+1643+1599)/3 = 1626.3 — still above sp46 ~1604 but gap narrowed to ~22 (inside noise). Run 3 very draw-heavy (19/24 draws).
- Double task 4UE7bQoPmSqvaPTogzmCtA still running (2 more runs coming).
- L8 sp51 local run in flight (pid 5898, started ~16:05, 96 pairs). Neon sp51 net-plan consult running (pid 5450).

## Loop 22 — 2026-12-07 ~16:17 Tehran (sp51 Manus runs 4-5, double task DONE)
- Manus double task 4UE7bQoPmSqvaPTogzmCtA DONE (credits 16): run 4 = Elo 1569 (W6/D14/L4, spare 1815), replay matched, wall 505.0s, bot_think_s=207.82, max_move 0.70. Run 5 = Elo 1521 (W6/D13/L5, spare 1860), replay matched, wall 496s, bot_think_s=205.49, max_move 0.74.
- sp51 5-run set: 1637, 1643, 1599, 1569, 1521 → mean 1593.8 ≈ 1594. The early 1640 (2-run) was luck; true level ≈1594 ± ~25 (SE). sp46 4-run mean ~1606 — sp51 NOT proven better than sp46; effectively tied/slightly below.
- Think time: 3 of 5 runs over the 205s cap (207.32, 207.82, 205.49). POOL recalibration per round-2 formula (23.5M × 202/207.82 ≈ 22.8M → 22.5M) is now warranted before any submit; costs a few Elo, buys live safety.
- Conclusion: H12 net is the ceiling (~1590-1640 band for all versions). H14 training is now the ONLY untested lever. L8 sp51 + local grade-local transcript run + Neon sp51 net plan still in flight.

## Loop 23 — 2026-12-07 ~17:06 Tehran (H20 removal track launched)
- User order: remove-nothing LIFTED for H20. Neon to measure every feature's Elo/byte contribution with max precision, remove lowest/negative-value features, compress code properly everywhere safe, build H20 with max efficiency. Model confirmed Gemini 4 Neon XHigh.
- Prompt neon-h20-removal-prompt-2026-12-07.md (updated with compression order) sent to Neon pid 11732/11735, output neon-h20-removal-output-2026-12-07.txt. LIVE supervision ordered by user: watch start-to-finish, report step by step. H14 plan (brain 817d150e) stays as fallback track, GO still pending.
- L8 sp51 = 0.4453 (19W/133D/40L, 96 pairs). sp51 Manus 5-run mean ~1594. Local grade-local transcript run CANCELLED by user order 16:33.

## Loop 24 — 2026-12-07 21:09 Tehran (H20 track, live supervision)
- Neon H20 plan run 1 (brain bddad454) stopped 17:33 on API stream EOF (27 min in). Resume run (brain b4b6e70f, 17:38) stopped silently ~19:32-19:43. Resume2 run (brain c21ded96, 19:52) STILL RUNNING.
- Resume2 results: comb8 bytes 4,068 B nominal / 3,922 B micro-trained H20 (+28/+174 spare); H20 NPS cost -6.37% width, but H20+comb8 NET +6.0-8.8% FASTER than sp51 (89,516 -> 96,912-97,525); TT_cap RSS 85.5 MB safe.
- Combined H2H FIRST failed: H12_comb8 -41.8 Elo (192g, -3.26σ). Root cause: latent `and` short-circuit bug (qc bitboard mask returned as LMR reduction, nd-131072, king moves to depth 0). 0-byte fix (reorder operands). After fix still -40.0 Elo @3k (192g, -3.20σ), -14.5 @6k.
- Bisect (task-117): no_KL_full alone 192g = +12.7 Elo (+0.96σ; out-of-sample pairs 48..95 = -14.5, so +40 was winner's curse, +12.7 real-ish) +11.0% NPS. Half-B (RFP+LMR_double+IIR+TT_repl) = 0.0 Elo. Half-A (KL+ORD_promo) = -14.5 Elo (-54.5 vs KL alone): removing both killers AND promotion ordering strips promotions of static ordering priority -> crowning moves into LMR/late indices.
- Pivot: DROP no_ORD_promo; replace bytes with no_JM (claimed bit-identical tree, 0.000 Elo by construction, -19 to -35 B) and optionally no_ROOT_MATE_EXIT (-22 B). Testing comb8_swap_noJM. OPEN TENSION: JM was +8.33% NPS in sp51 vs sp46; no_JM claiming +0.59% NPS needs reconciliation in the plan.
- Quota 20:48: weekly 29.34%, 5h 68.96%.
- /tmp/gen2-data.tar.gz lost in container restart ~19:37 (data g1..g8 intact in workspace; plan must regenerate tarball).
- User's 8 tactics pasted 20:18 (king early, trade when ahead, 2K v 1K, double-corner defense, opposition, First Position, forced-jump trap, back-row). Answered: 7+2 already via search; 1+8 cheap eval tweaks; 3/4/6 tablebase territory (2Kv1K ~147M states, won't fit); 5 emergent. Offered tactic-position oversampling in training (zero bytes) — user has NOT answered yet.
- User corrections (conceded): current H12 net trained on ~2M Gen-1 (NOT 12M); Gen-2 = 16.9M raw / 12.47M kept (dedup happens in trainer load, no separate cleaning run by me).
- H28/H21 asked and answered: H28 ~+350 B over H20, doesn't fit; H21 ~4,076 B nominal, too tight under stress, +1 neuron ~no gain.
- H14 plan stands as fallback (4,029 B, +25-55 Elo est, stale baseline 1640 -> real target ~1620-1650). Deadline submit 2026-12-08 07:30 Tehran. NO SUBMIT without explicit order naming version.

## Loop 25 — 2026-12-07 22:18 Tehran (H20 track, resume3)
- Resume2 run stopped a 3rd time ~21:32-21:35 (silent). Resume3 launched 21:36 (brain 5f693bdf), STILL RUNNING.
- Step 1 audit (CAND6 = no_KL_full + no_LMR_double + no_TT_repl + {no_JM, no_S3_MK_fast, no_TT_cap}): bit-identical to T2 (MOVES_HASH=f940f47648ba), verify PASS; H20_CAND6 4,067 B nominal (+29), 3,915 B micro-real (+181), 4,139 B +20% stress (-43 OVER); NPS -5.45% ident-tree to -6.47% micro-real vs sp51.
- Step 2 H2H confirmation PASSED: H12_CAND6 vs sp51, 192g @3k, 27W/133D/32L, mean 0.4870 +-0.0179, -9.0 Elo (-0.73σ) — clears the ~-10 gate first try. CAND6 = FINAL removal set.
- L8 96-pair confirmations running: H12_noKL alone started 21:55 (~22 min), H12_CAND6 L8 follows. Then plan write.
- Quota 20:48: weekly 29.34%, 5h 68.96%.
- User's tactic-oversampling question (add tactic positions to training, zero bytes) STILL UNANSWERED — plan lists it as open option only.
- Deadline submit 2026-12-08 07:30 Tehran. NO SUBMIT without explicit order naming version.
