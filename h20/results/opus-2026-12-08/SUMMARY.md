# Opus measurement runs, 2026-12-08 (my sandbox: AMD EPYC 7R13, Python 3.13.13, Node 22)

Engines: sp51R = sp51 rebuilt by reverse-applying plan §4.1 to candidate/H20_CAND6_real.py with the H12_Q24 weights taken from candidate/H20_CAND6_ident.py (L8 reproduces the plan's sp51 19/133/40 exactly). H12_CAND6R = sp53 template + H12 net (== H20_CAND6_ident tree). noKL = sp51R minus killers (== CORE4 tree; L8 reproduces the plan's H12_noKL 22/136/34). C6 = H12_CAND6R.

L8 = house nodes-32k + a1 handicap; L9 = --house-nodes 125000; l9s1 = L9 with --house-seed 1 (perturbed house, fresh sample). All 96 pairs / 192 games, bank 756,400 unless noted.

```
l8_C6_dr0.log                L8_RESULT engine=H12_CAND6R.py pairs=96 games=192 W/D/L=20/133/39 mean=0.4505 se=0.0195 ci90=[0.4185,0.4825] elo_vs_opp=-34.5 avg_nodes_game=699165 wall=552.8s
l8_C6_dr40.log               L8_RESULT engine=H12_CAND6R.py pairs=96 games=192 W/D/L=19/142/31 mean=0.4688 se=0.0186 ci90=[0.4381,0.4994] elo_vs_opp=-21.7 avg_nodes_game=692842 wall=550.8s
l8_C6_ds14.log               L8_RESULT engine=H12_CAND6R_ds14.py pairs=96 games=192 W/D/L=18/138/36 mean=0.4531 se=0.0179 ci90=[0.4237,0.4825] elo_vs_opp=-32.7 avg_nodes_game=693539 wall=477.7s
l8_C6_ds30.log               L8_RESULT engine=H12_CAND6R_ds30.py pairs=96 games=192 W/D/L=16/125/51 mean=0.4089 se=0.0186 ci90=[0.3783,0.4394] elo_vs_opp=-64.1 avg_nodes_game=698992 wall=473.4s
l8_C6_eg_ahead_bs913.log     L8_RESULT engine=H12_CAND6R.py pairs=96 games=192 W/D/L=19/135/38 mean=0.4505 se=0.0205 ci90=[0.4168,0.4842] elo_vs_opp=-34.5 avg_nodes_game=701363 wall=577.1s
l8_C6_eg_ahead.log           L8_RESULT engine=H12_CAND6R.py pairs=96 games=192 W/D/L=21/141/30 mean=0.4766 se=0.0178 ci90=[0.4473,0.5058] elo_vs_opp=-16.3 avg_nodes_game=766212 wall=617.0s
l8_C6_eg_all.log             L8_RESULT engine=H12_CAND6R.py pairs=96 games=192 W/D/L=21/141/30 mean=0.4766 se=0.0178 ci90=[0.4473,0.5058] elo_vs_opp=-16.3 avg_nodes_game=1337133 wall=873.9s
l8_H12_CAND6R.log            L8_RESULT engine=H12_CAND6R.py pairs=96 games=192 W/D/L=18/144/30 mean=0.4688 se=0.0175 ci90=[0.4400,0.4975] elo_vs_opp=-21.7 avg_nodes_game=699661 wall=558.9s
l8_noKL.log                  L8_RESULT engine=sp51R_noKL.py pairs=96 games=192 W/D/L=22/136/34 mean=0.4688 se=0.0197 ci90=[0.4364,0.5011] elo_vs_opp=-21.7 avg_nodes_game=690316 wall=989.0s
l8_sp51R.log                 L8_RESULT engine=sp51R.py pairs=96 games=192 W/D/L=19/133/40 mean=0.4453 se=0.0207 ci90=[0.4113,0.4793] elo_vs_opp=-38.2 avg_nodes_game=697168 wall=562.2s
l9_C6_eg_ahead.log           L8_RESULT engine=H12_CAND6R.py pairs=96 games=192 W/D/L=6/104/82 mean=0.3021 se=0.0209 ci90=[0.2677,0.3365] elo_vs_opp=-145.5 avg_nodes_game=716936 wall=669.8s
l9_H12_CAND6R.log            L8_RESULT engine=H12_CAND6R.py pairs=96 games=192 W/D/L=4/106/82 mean=0.2969 se=0.0204 ci90=[0.2633,0.3304] elo_vs_opp=-149.8 avg_nodes_game=686390 wall=695.0s
l9_noKL.log                  L8_RESULT engine=sp51R_noKL.py pairs=96 games=192 W/D/L=5/112/75 mean=0.3177 se=0.0198 ci90=[0.2852,0.3502] elo_vs_opp=-132.8 avg_nodes_game=695547 wall=908.7s
l9_noLMRd_noTTrepl.log       L8_RESULT engine=sp51R_noLMRd_noTTrepl.py pairs=96 games=192 W/D/L=4/114/74 mean=0.3177 se=0.0191 ci90=[0.2864,0.3490] elo_vs_opp=-132.8 avg_nodes_game=696453 wall=950.4s
l9s1_H12_CAND6R.log          L8_RESULT engine=H12_CAND6R.py pairs=96 games=192 W/D/L=5/112/75 mean=0.3177 se=0.0159 ci90=[0.2915,0.3439] elo_vs_opp=-132.8 avg_nodes_game=690366 wall=693.6s
l9s1_sp51R.log               L8_RESULT engine=sp51R.py pairs=96 games=192 W/D/L=6/112/74 mean=0.3229 se=0.0185 ci90=[0.2925,0.3533] elo_vs_opp=-128.6 avg_nodes_game=685889 wall=691.5s
l9_sp51R.log                 L8_RESULT engine=sp51R.py pairs=96 games=192 W/D/L=7/117/68 mean=0.3411 se=0.0193 ci90=[0.3094,0.3729] elo_vs_opp=-114.3 avg_nodes_game=684168 wall=673.6s
```

Paired (A - B, same ballots), from tools/opus/paired.py:
```
l8_H12_CAND6R.json - l8_sp51R.json: dmean=+0.0234 se=0.0216 z=+1.08 pairs +/=/-=27/53/16 n=96
l8_noKL.json - l8_sp51R.json: dmean=+0.0234 se=0.0225 z=+1.04 pairs +/=/-=25/52/19 n=96
l8_H12_CAND6R.json - l8_noKL.json: dmean=+0.0000 se=0.0196 z=+0.00 pairs +/=/-=20/58/18 n=96
l9_H12_CAND6R.json - l9_sp51R.json: dmean=-0.0443 se=0.0222 z=-1.99 pairs +/=/-=19/45/32 n=96
l9_noKL.json - l9_sp51R.json: dmean=-0.0234 se=0.0200 z=-1.17 pairs +/=/-=19/49/28 n=96
l9_noLMRd_noTTrepl.json - l9_sp51R.json: dmean=-0.0234 se=0.0210 z=-1.12 pairs +/=/-=18/52/26 n=96
l9s1_H12_CAND6R.json - l9s1_sp51R.json: dmean=-0.0052 se=0.0213 z=-0.24 pairs +/=/-=25/45/26 n=96
l8_C6_dr0.json - l8_H12_CAND6R.json: dmean=-0.0182 se=0.0130 z=-1.41 pairs +/=/-=7/74/15 n=96
l8_C6_dr40.json - l8_H12_CAND6R.json: dmean=+0.0000 se=0.0105 z=+0.00 pairs +/=/-=6/83/7 n=96
l8_C6_ds30.json - l8_H12_CAND6R.json: dmean=-0.0599 se=0.0202 z=-2.97 pairs +/=/-=11/52/33 n=96
l8_C6_ds14.json - l8_H12_CAND6R.json: dmean=-0.0156 se=0.0122 z=-1.28 pairs +/=/-=8/74/14 n=96
l8_C6_eg_all.json - l8_H12_CAND6R.json: dmean=+0.0078 se=0.0058 z=+1.35 pairs +/=/-=4/91/1 n=96
l8_C6_eg_ahead.json - l8_H12_CAND6R.json: dmean=+0.0078 se=0.0058 z=+1.35 pairs +/=/-=4/91/1 n=96
l8_C6_eg_ahead_bs913.json - l8_H12_CAND6R.json: dmean=-0.0182 se=0.0182 z=-1.00 pairs +/=/-=16/56/24 n=96
l9_C6_eg_ahead.json - l9_H12_CAND6R.json: dmean=+0.0052 se=0.0037 z=+1.42 pairs +/=/-=2/94/0 n=96
CAND6 vs sp51 L8 +0.0234+-0.0216  L9 -0.0443+-0.0222  COMBINED -0.0104+-0.0155 z=-0.67
CORE4(noKL) vs sp51 L8 +0.0234+-0.0225  L9 -0.0234+-0.0200  COMBINED +0.0000+-0.0151 z=+0.00
```

Draw anatomy (tools/opus/anatomy.py):
```
== l8_sp51R.json: 192 games
 result=1.0: n=19 reasons={'no_moves': 19} mean_plies=102
 result=0.5: n=133 reasons={'no_capture': 133} mean_plies=131
 result=0.0: n=40 reasons={'no_moves': 40} mean_plies=104
 draws by final material (us vs them): {'DOWN_kingsonly': 5, 'DOWN_men': 16, 'EVEN_kingsonly': 60, 'EVEN_men': 42, 'UP_kingsonly': 8, 'UP_men': 2}
 draw piece counts us v them (top 12): [('3v3', 41), ('2v2', 34), ('4v4', 18), ('3v4', 8), ('3v2', 6), ('1v1', 5), ('5v6', 4), ('2v1', 4), ('4v5', 3), ('2v5', 3), ('5v5', 3), ('2v3', 2)]
 draws where we are UP material at the end: 10  e.g. [((0, 3), (0, 2)), ((1, 2), (1, 1)), ((0, 3), (0, 2)), ((0, 3), (0, 2)), ((0, 3), (0, 2)), ((0, 2), (0, 1)), ((0, 2), (0, 1)), ((0, 2), (0, 1))]
== l8_H12_CAND6R.json: 192 games
 result=1.0: n=18 reasons={'no_moves': 18} mean_plies=106
 result=0.5: n=144 reasons={'no_capture': 144} mean_plies=128
 result=0.0: n=30 reasons={'no_moves': 30} mean_plies=93
 draws by final material (us vs them): {'DOWN_kingsonly': 4, 'DOWN_men': 22, 'EVEN_kingsonly': 71, 'EVEN_men': 41, 'UP_kingsonly': 2, 'UP_men': 4}
 draw piece counts us v them (top 12): [('3v3', 46), ('2v2', 35), ('4v4', 15), ('1v1', 14), ('3v4', 10), ('3v5', 6), ('3v2', 4), ('5v6', 3), ('4v5', 3), ('2v3', 2), ('2v4', 2), ('5v5', 2)]
 draws where we are UP material at the end: 6  e.g. [((0, 3), (0, 2)), ((1, 2), (0, 2)), ((1, 3), (1, 2)), ((1, 2), (1, 1)), ((0, 2), (0, 1)), ((1, 2), (0, 2))]
```

Other measurements (same sandbox):

```
NPS audit (tools/opus/nps_audit.py 5 16000, 50-position bench from house games, Python 3.13.13; my bench, so MOVES_HASH values are not comparable to the plan's):
  sp51R              median 117,675 nps   ratio 1.0000
  H12_CAND6R         median 117,670 nps   ratio 0.9967 (-0.33 %)
  H20_CAND6_ident    median 112,728 nps   ratio 0.9551 (-4.49 %)
  H20_CAND6_real     median 109,499 nps   ratio 0.9277 (-7.23 %)   (micro net tree)

verify.py (perft 1-6, exact vs trainer formula, sym, det):
  candidate/H20_CAND6_real.py      perft PASS exact 1000/1000 sym 1000/1000 det PASS rss 24.5 MB
  packed micro CAND6 (pack_v2)     3,917 B, verify PASS vs names.json
  packed micro CORE4 (hand-minified, pack_v2)  3,949 B, perft PASS exact 1000/1000 sym 1000/1000 match 50/50 det PASS
  H12_CAND6R vs H20_CAND6_ident    match 50/50, same nodes (561,118) -> ident claim confirmed
  H12_CORE4R vs sp51R_noKL         match 50/50, same MOVES_HASH -> CORE4 tree == sp51 + no_KL_full
  build_engine.py rebuild of candidate/H20_CAND6_real.py from nets/H20_Q24-micro.json: byte-identical

net_audit.py on nets/H20_Q24-micro.json (36,000 house-game positions): alive 20/20, SWAR data [-105, +64], extremes [-96, +64], tempo {0}, Lq_MSE/L_mat 0.4246

Trainer (exact plan §5.2 flags, --H 20, OMP_NUM_THREADS=4) on 11,760,911 unique synthetic positions:
  load 11.6 s, epoch 1 at 16 s, epoch 20 at 57 s (QAT from 16, SWA n=5), peak RSS 3.74 GB

Live practice trial (tools/opus/trial.py, trial-0, packed micro CAND6 build, POOL 23.5M, CPU contended by other jobs):
  rc 0, 24/24 games played, Elo 1552 (W5/D15/L4) with the MICRO net, max_move 0.946 s, think 258 s (contended, not a calibration number)

Probes (tools/opus/probe.mjs, house nodes-125k, unperturbed, DR 20):
  2K v 1K  ".............B....B.........W... b 0", ".............BB.........W....... b 0"
  3K v 2K  ".......W.BB..B..............W... b 0", "...W.............BB..B......W... b 0"
     at 30,000 nodes/move: sp51R and H12_CAND6R draw all 8 (40-ply rule)
     at 125,000 and 400,000 nodes/move: H12_CAND6R wins 8/8 (2 positions x 2 budgets x DR 20/-25), 19-25 plies
  1K v 2K (engine is the lone king) ".............BB.............W... w 0", ".......W.........BB............. w 0":
     house wins in 22 plies vs both engines
```
