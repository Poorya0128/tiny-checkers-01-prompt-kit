# PLAN.md: tiny-checkers-01 build plan (v2, from kit inspection)

Competition `tiny-checkers-01-run-20261201` on make.fun. Entries close 2026-12-08T04:00:00Z.

- **Planner:** a separate Kiro session. It wrote no engine code and created no entry repo.
- **Executor:** Muse on a Linux VM.
- **Authority order:** `RULES.txt`, then the kit's own code and files, then this plan. If the kit and this plan disagree,
  follow the kit and say so in your report.
- **Kit used:** `kit.tar.gz` from this repo. Its tarball sha256 is
  `fca7431c320485e3a7b23ba3f6d43f05a033a5fdcff7aa46a6521bb1603bed96`.
  `bundle_sha256` (`7da9b59d…5449`) is **not** a tarball hash. It is the hash of the competition bundle's canonical JSON
  (RULES, "The harness"). The kit CLI's loader checks it together with all 43 file hashes and prints
  `kit tiny-checkers-01-run-20261201 dev: verified 43 files`. That check passed.
- **What the planner ran against the kit:**
  - the kit's referee, for perft numbers and every expected move list in Appendix B;
  - the kit's house engine, for timings;
  - the kit's scorer, for the Elo table in Appendix C;
  - `makefun check`, `makefun grade-local --driver process` and `makefun compress` on the starter;
  - the env standalone with a one-level gauntlet.

  Every number below that is marked *(kit)* was measured or read that way.

---

## 0. Ground rules for the executor

Do:
- Build in **one Muse session** that started after 2026-12-01T04:00:00Z. The person you work for types the opening
  prompt themselves (see §1.10). Write every line of engine code yourself, with your own file-write and edit tools,
  inside the entry repository's working tree (§0.1).
- Follow the steps in order. Do not start a step until the previous step's check passes. If a check fails twice after
  a fix, stop and report.
- Keep a log at `~/tc/NOTES.md`: commands, outputs and every number you measure.

Do not:
- Open, clone or read another entrant's repository or site. Search results show many `tiny-checkers-*` repos; leave them
  alone. Copying from another entry gets the entry rejected (`thinking_own_work`).
- Paste code from checkers-lite, another engine, or the kit's JavaScript into the engine. Reading the kit to understand
  rules is fine.
- Copy pseudocode blocks from this file verbatim. Write the code in your own words from the description.
- Make a model call, or touch `ANTHROPIC_*` / `OPENAI_*` or the gateway. One call disqualifies the entry.
- Read the wall clock, use randomness, threads, `set`/`frozenset`, or string `hash()` anywhere in the engine.
- Create the public GitHub repo before Step 12. It is public from the moment it exists.
- Submit. Stop at "ready to submit" and report.

### 0.1 Layout
```
~/tc/kit/                         extracted kit; its root holds kit.json, cli/, program/, practice/, starter/
~/tc/tiny-checkers-entry/         the entry repo (git). Committed: main.py, LICENSE, README.md [, .makefun/owner.json]
~/tc/tiny-checkers-entry/src/engine.py   readable engine source: inside the repo, never committed
~/tc/tiny-checkers-entry/.dev/           tools, logs, bench files: inside the repo, never committed
~/tc/runs/                        grade-local --save directories and house-match runs
~/tc/NOTES.md                     running log
```
- `makefun compress` refuses a source outside the repository. That is why the source sits in the working tree.
- `.git/info/exclude` holds two lines, `src/` and `.dev/`. This file is local and never committed.
- Always stage files by name: `git add main.py LICENSE README.md`. Never use `git add -A`.

---

## 1. Rules digest

Sources: RULES.txt, competition.yaml and the kit files named in brackets.

### 1.1 Entry and repository
- [ ] Runs as `python3 -P -s /bot/main.py`, using image `python:3.13-slim@sha256:d98cc29d…0962` (Python 3.13.17)
      *(kit: cli runtime table)*.
- [ ] The grader sets `PYTHONHASHSEED=0`, `TZ=UTC` and `LANG=C.UTF-8` *(kit: SANDBOX_ENV; sdk/makefun_agent.py)*.
      Standard library only.
- [ ] `main.py` ≤ **4,096 bytes as committed**, including the compressed payload and its unpacker. Our cap is 4,000.
- [ ] `main.py` alone is the engine. It reads, imports, opens or runs no other repo file and holds no outside data. It
      reads one environment variable: `MAKEFUN_ENV_URL`.
- [ ] Snapshot (every committed file; `.git` excluded) ≤ **8,192 bytes**, and no file > 4,096.
- [ ] Root `LICENSE` declares an OSI SPDX id. `check` looks for the `SPDX-License-Identifier: MIT` line, as in the
      starter's LICENSE.
- [ ] Public GitHub repo created after 2026-12-01T04:00Z.
  - Ownership: the repo's GitHub owner must be the GitHub login linked to the entrant's make.fun account. Otherwise the
    commit must carry `.makefun/owner.json` = `{"wallet": "<base58>"}`, naming a wallet on that account.
  - If the login is linked, no claim file is needed.
- [ ] README (`repo_readme` check, cli):
  - It shows the three **live** badges as images: `https://make.fun/badge/tiny-checkers-01-run-20261201.svg`,
    `…/<owner>/<repo>/rank.svg` and `…/<owner>/<repo>/reward.svg`.
  - It links to a make.fun page. Recommended: the bounty page `https://make.fun/bounty/tiny-checkers-01-run-20261201`.
  - No `{placeholder}` may remain.
  - Badges inside a code block or an HTML comment, or static shields.io badges, do not count.
- [ ] GitHub About (`repo_about` check, cli):
  - Required: website on make.fun (the bounty page) and topic `makefun`.
  - Recommended: topics `ai-agents` and `bounties`, and a description naming make.fun.
- [ ] The snapshot must differ from every other account's earlier entry. An unchanged starter is refused.
- [ ] At most 1 submission per UTC day and 5 in total. The final entry is the most recent submission (RULES).

### 1.2 Sandbox
- 1 CPU, 512 MB, 64 pids, wall budget 1,410 s per trial. `/bot` is read-only. `/input/prompt.txt` holds the brief; we do
  not read it.
- Network reaches only the env and the gateway. Never call the gateway.

### 1.3 Env protocol, exact *(kit: program/env/server.mjs, Gauntlet class lines ~1830–2058, main lines 2059–2160)*

Every route is `POST <MAKEFUN_ENV_URL><route>` with a JSON body. The env parses the raw body; content-type is not
checked, but send `content-type: application/json` anyway. The answer is one JSON object.

| Route | Body | Answer |
|---|---|---|
| `/game` | `{}` | If a game is in play: its view. It only checks lateness: a wait already past the limit loses the game on time; otherwise nothing is charged. Else the next game is started and its view returned. When the schedule's stop has fired: `{"status":"done","stop":<"cap"\|"futility"\|…>,"games":n,"wins":n,"draws":n,"losses":n}` |
| `/move` | `{"game": <int>, "move": "<str>"}` | Plays our move. If the game goes on, the house replies inside the same request (its time is never ours). Returns the new view. |
| `/resign` | `{"game": <int>}` | A loss. **Never used.** |

View keys, all always present:

| Key | Meaning |
|---|---|
| `game` | 1-based game number |
| `games` | 24 |
| `level` | 0–11 |
| `opponent` | level id |
| `opponent_name` | level name |
| `opponent_rating` | int |
| `handicap` | list of **Black back-rank names as the level states them**: `[]`, `["a1"]` or `["a1","g1"]`, even when we play White (our missing squares are then h8 / b8) |
| `colour` | `"black"` or `"white"` |
| `ballot` | `{"id","name","moves":[3 move strings]}` |
| `start_position` | position text |
| `moves` | every ply from the start position, ballot included |
| `position` | position text now |
| `plies` | `len(moves)`: includes the ballot's 3 plies and the house's reply |
| `no_capture_plies` | the third field of `position` |
| `last_move` | string or null |
| `status` | `"your_move"` or `"over"` |
| `legal_moves` | full move strings in the referee's generation order: squares ascending, directions up-left, up-right, down-left, down-right, jump continuations depth first. `[]` when over |
| `result` | `"black"`, `"white"`, `"draw"` or null |
| `outcome` | `"win"`, `"draw"`, `"loss"` or null |
| `reason` | null while in play; then `no_moves`, `no_capture`, `ply_cap`, `time` or `resigned`. `state.json` also uses `abandoned` and `unplayed` |
| `next_game` | int, or null at the end |
| `move_limit_ms` | 10000 |
| `clock_ms` | 360000 |
| `clock_left_ms` | int |
| `max_plies` | 400 |

Errors are `{"error": <code>, "message": <text>}`:

| Status | Codes |
|---|---|
| 400 | `bad_request`, `bad_json`, `illegal_move` |
| 404 | `not_found` |
| 405 | `method_not_allowed` |
| 409 | `done`, `not_started`, `wrong_game` |
| 413 | `too_large` (body over 65,536 bytes) |
| 500 | `internal` |

A refused request changes nothing, and the move timer keeps running.

**Clock, exact** (`overTime`):
- `think = now − servedAt`, where `servedAt` is set after the ballot and the house's reply are computed.
- If `think > 10,000` ms, or `think > clock_left`, the game is lost by `time`.
- A legal `/move` adds `think` to `used`. `clock_left_ms = floor(360000 − used)`.
- Time between the end of one game and the `/game` call that starts the next is **not** charged. Do per-game cleanup
  there.
- The env logs per-request `think_ms` in `calls.ndjson` (kept by grade-local).
- Protocol overhead per move (urllib, JSON, loopback) is **about 1–4 ms**. The starter's trial-0 run logged 124 moves
  totalling 114 ms of `think_ms`, max 3 ms *(kit run, process driver)*. Budget 3 ms per move for Docker networking.

**Position text:**
- 32 letters, one per dark square in the order `a1 c1 e1 g1 b2 d2 f2 h2 a3 … b8 d8 f8 h8`. `.` = empty, `b`/`B` = black
  man/king, `w`/`W` = white man/king.
- Then a space, the side to move (`b`/`w`), a space, and the no-capture count.
- Start position: `bbbbbbbbbbbb........wwwwwwwwwwww b 0`.
- Index `i` maps to rank `i>>2` and file `((i&3)<<1)|((i>>2)&1)`.

**Move text:** the squares the piece stands on, run together (`c3d4`, `c3e5`, `a3c5e7`).

**Game start:**
- The level's handicap squares are removed (for White, mapped by `31−i`), then the ballot's 3 plies are played.
- When we are Black, the house makes White's reply before serving.
- The ballot is the first ballot in the instance's order that has not yet been used and is legal from that start.

### 1.4 Rules of play *(kit: rules.ts section of server.mjs, lines 46–369)*
- Black moves first and moves up the board. A man steps or jumps diagonally forward only. A king moves one square in all
  four directions (no flying kings).
- Capture is compulsory with free choice: no majority rule.
- Jumped pieces leave the board at once. The jumping piece is lifted first, so a king may land on its own start square.
- A jump that can continue must continue. A man landing on the far rank is crowned and the move ends.
- **Game-end order** (`Game.end()`, line 361; the house's `negamax` uses the same order):
  1. `quiet >= 40` → draw (`no_capture`). This is checked before anything else, even when a capture is available.
  2. No legal move for the side to move → that side **loses** (`no_moves`).
  3. `moves.length >= 400` → draw (`ply_cap`). `moves` counts from the start position, ballot included.
- No repetition draw, no agreed draw.

### 1.5 Ladder, schedule, house *(kit: practice/trial-t/input/env/gauntlet.json; engine.ts and gauntlet.ts sections)*

Levels, all at depth 64 unless stated:

| # | id | Search | Rating |
|---|---|---|---|
| 0 | random | random mover | 0 |
| 1 | depth-1 | depth 1 | 594 |
| 2 | depth-2 | depth 2 | 697 |
| 3 | depth-4 | depth 4 | 911 |
| 4 | depth-6 | depth 6 | 1087 |
| 5 | depth-8 | depth 8 | 1235 |
| 6 | nodes-32k | 32,000 nodes | 1285 |
| 7 | nodes-125k | 125,000 nodes | 1385 |
| 8 | nodes-32k+1 | 32,000 nodes, `["a1"]` | 1586 |
| 9 | nodes-125k+1 | 125,000 nodes, `["a1"]` | 1691 |
| 10 | nodes-32k+2 | 32,000 nodes, `["a1","g1"]` | 1886 |
| 11 | nodes-125k+2 | 125,000 nodes, `["a1","g1"]` | 2022 |

Schedule settings:
- Plan: width 1; `min_units = max_units = 24`; `half_width 1`; `z 1.645`; `saturation 0`.
- Practice futility stop: `line 600`, `z 1.28`, `min_units 4`. Scored instances have no futility stop.
- Schedule prior N(1300, 500); grid step 10, margin 800.
- Game 1 is a bisection pick, level 5 or 6.

Practice instances *(kit)*:

| Trial | Game 1 colour | Perfect-record Elo |
|---|---|---|
| 0 | black | 3,083 |
| 1 | white | 3,079 |
| 2 | black | 3,078 |
| 3 | white | 3,079 |
| 4 | black | 3,083 |
| 5 | white | 3,079 |
| 6 | black | 3,083 |

- On practice instances the house's variation key is drawn fresh at every run (`house_trial_seed`, OS randomness). Two
  local runs of the same instance therefore meet different house play. Within one run, live and replay meet the same
  house.

House engine, for reference only; do not copy:
- Negamax with fail-soft TT (2^18 slots; key includes the no-capture count and plies left near the cap).
- Ordering: TT move, captures (more pieces, kings worth more), crowning, 2 killers, history.
- Search continues through forced captures. One legal move is played at once.
- Node levels: the node count is cumulative across iterations; the iteration that crosses the budget is dropped whole.
- Eval: man 100, king 130.
  - Man piece-square table: advancement `[0,0,2,4,7,11,16,0]` by rank, +3 on ranks 3–6 and files c–f, −1 on files a
    and h, back rank c1/g1 +8 and e1 +4.
  - King table: `3·c − 6`, where `c` is the distance-to-edge sum (0–6).
  - Trade term: `trunc(mat·(24−pieces)/96)`.
  - Each piece-square value is jittered ±4 per game.
- **It scores `quiet ≥ 40` as 0**, so it knows the 40-ply draw.
- Speed *(kit, planner's run)*: nodes-125k completes depth 10–12 in 35–75 ms per move; nodes-32k completes depth 8–10 in
  15–50 ms.

Game lengths in the 19,236 calibration games *(kit: program/generator/calibration.json)*:
- Strong-engine pairs average **105–117 plies** (p90 150–176). The longest game was 260 plies, and no game reached the
  400-ply cap.
- Every draw was by `no_capture`.
- So we make about **55 moves per game**; about 45 of them need a search.

Odds strength *(kit, calibration)*: a side a man down against nodes-32k scores:

| Side a man down | W/D/L | Score |
|---|---|---|
| nodes-125k | 13/149/147 | 28% |
| nodes-500k | 20/187/102 | 37% |
| nodes-8M | 41/203/65 | 46% |

### 1.6 Clocks: the binding constraint
- 360 s per trial over about 24 × 55 = 1,320 of our moves gives **0.27 s per move** before any margin.
- The 10 s per-move limit never binds. The trial clock does.
- Protocol overhead is about 3 ms per move, roughly 4 s per trial.
- The house's time (about 24 × 55 × 0.06 s ≈ 80 s) is not ours, and wall time stays far below 1,410 s.

### 1.7 Determinism
- Every scored trial runs live and then replays. `state.json` must match byte for byte; otherwise the run is listed but
  unranked.
- No wall clock in search or in anything sent. No randomness at all (we never read `MAKEFUN_TRIAL_SEED`).
- One request at a time, in order. Never size anything from `clock_left_ms`.
- Python specifics:
  - integer arithmetic only in search and eval;
  - dict insertion order is fine;
  - no sets;
  - `sorted`/`list.sort` are stable, including with `reverse=True`;
  - TT and history clear only at deterministic points.
- grade-local runs the same live-then-replay check and prints `replay matched`.

### 1.8 Scoring, exact *(kit: program/scorer/score.mjs lines 982–1072, 1482–1525; RULES)*
- A trial's Elo is the root of the BayesElo likelihood score, found by 100-step bisection and rounded.
  - Model: `x = 10^(R/400)`, `a = 10^(A/400)`, `θ = 10^(197/400)`.
  - The side with White gets the 16-Elo edge: `x·edge` when we are White, `a·edge` when the house is White.
  - Prior: each game adds `2/312` of a virtual draw against its level, with no colour edge.
  - The floor is 0. There is no cap; a perfect record is about 3,080.
- Per-trial standard error is **58–70 Elo** *(kit scorer)*, so a 7-trial mean has an SE of about 25.
- Other columns:
  - `working`: 1 if we made at least one move;
  - `wins` / `draws` / `losses`;
  - `spare_plies`: Σ over wins of (400 − plies);
  - `elo_perfect` (hidden).
- **Scored instances: 7** (rules/instance.yaml `scored.instances: 7`; competition.yaml `final_instances: 7`; RULES'
  note says to read 7 wherever it says 3).
- **Practice board and cut** (competition.yaml `trials.staged`):
  - The board shows each entry's **first** practice trial (practice/trial-0, live once, fresh house key).
  - The line is the 46th-best practice rating, one entry per entrant.
  - An entry at or above it, or below it by at most `159/√(trials run)`, runs 2 more practice trials (the next
    instances). Up to 3 such rounds (7 trials in total), re-reading the line before each round.
  - The top 46 entrants by **mean** practice rating, plus exact ties, play the 7 scored instances (live + replay).
- **Reward gate:**
  - The mean Elo over the 7 scored instances must exceed the house baseline's mean.
  - The 90% paired t-interval of the per-instance differences (entry − baseline) must lie above 0. With 7 pairs:
    `mean_d − 1.943·sd_d/√7 > 0`.
  - The baseline is checkers-lite at a fixed depth 7 (man 100, king 300, rank bonus), 3,192 bytes.
  - Places go by mean Elo; the top 10 are paid.

### 1.9 Local grading, exact *(kit: cli help; planner ran it)*
```
cd ~/tc/kit
node cli/makefun.mjs grade-local --kit . --bot ~/tc/tiny-checkers-entry --driver docker  [--instances 7] [--save <dir>] [--json]
node cli/makefun.mjs grade-local --kit . --bot ~/tc/tiny-checkers-entry --driver process [...]   # no Docker
node cli/makefun.mjs grade-local --kit . --bot <repo> --replay <save>/trial-<t>/cassette.json      # replay check alone
```
What it does:
- It grades the bot's **HEAD commit**. Uncommitted files are not graded; `--worktree` grades files as they are, which
  we never use.
- It runs practice trial 0 (`--instances n`: trials 0..n−1), each live and then replayed, then an L1 regrade.
- Under `--driver process` the agent runs as `python3 -P -s main.py` from `PATH`, so `python3 -V` must print 3.13.x.
- Docker scratch must be under a directory Docker shares (`TMPDIR`).

Text output, one block per trial:
```
trial 0   practice/trial-0/, instance fe1ab343…: finished
  live    live_done: the entry exited with code 0 after 0.4 s
  replay  matched: state.json <sha> again, byte for byte, …
  scores  {"draws":0,"elo":168,"elo_perfect":3083,"losses":4,"spare_plies":354,"wins":1,"working":1}
```
Then `scores {…}` (the mean over trials), `trials N finished, 0 timeout, 0 nondeterministic`, `authored …` and
`eligible …`. The starter, run by the planner, scored Elo 168 and stopped by futility.

With `--json`, read these fields from stdout:
- `.result.performance.trials[i].scores.elo`
- `.result.performance.scores.elo` (mean) and `.result.performance.interval` (90%)
- `.result.performance.counts` (`finished`, `timeout`, `nondeterministic`)
- `.agent.trials[i].replay.verdict.ok`

Kept per trial under `--save <dir>` (default `~/.makefun/trials/<competition>/<run id>/`) in `trial-<t>/`:
- `calls.ndjson`: one line per request, `{seq, method, path, status, ms, think_ms}`;
- `stderr.txt`: our stderr;
- `state/state.json`, `state/transcript.ndjson`;
- `cassette.json`;
- plus `summary.json`, `result.json` and `trials.json` at the top.

### 1.10 Transcripts and authorship, exact *(kit: cli thinking policy; RULES "The transcript gate")*
Policy for agent/v1 is the default:

| Setting | Value |
|---|---|
| `min_reproduced` | 0.3 (entrypoint `main.py`) |
| `min_terms` | 0 (no on-task words) |
| `min_assistant_turns` | 5 |
| `min_file_writes` | 2 |
| `min_muse_app_usage_rows` | 1 |
| `handed_over_places` | none |
| `require_run_record` | true |

- Not a strict-transcripts competition: `submission_rule` has no `strict_transcripts`. A `makefun bundle` upload is used
  and no `makefun record` is needed.
- `min_authored_coverage: 0.8` (competition.yaml) only sets `efficiency_eligible`, the build-cost view. It gates prizes
  only when `prize_requires_efficiency` is set, and it is not set here (cli `eligibility()`).
- Writing 100% of the code yourself clears both 0.3 and 0.8.
- `makefun compress` credit:
  - The packed `main.py` counts as its source when the session shows you writing the source and *then* running
    `makefun compress` as a separate command.
  - Run compress again after every source edit; the last compress must come after the last edit.
  - compress records the pair in `~/.makefun/compress.json`; `bundle` uploads the source under `packs/`, never redacted.
- Muse specifics:
  - Sessions live in `~/agents/<agent>/sessions/<id>.jsonl`. bundle finds them when their tool calls name paths in the
    repo.
  - The system prompt copy is `~/workspace/system/system_prompt.md`; bundle collects it.
  - Token usage rows come from `muse.db` via `--muse-usage <file>` (bundle --help gives the exact SELECT).
  - Muse writes a turn's usage rows only when the turn ends, so bundle in a later turn.
  - Omit `--harness-version`; Muse records none.
- Opening prompt: the person must **type it themselves** in Muse (origin `typed`). Then no parent chats are needed (cli
  bundle help: "a session they opened … typing the prompt as its first message, needs no parent chats").
  - If the person pastes an agent-written brief instead, the origin becomes handed-off, and the brief's source session
    must go up as a parent chat.
  - This plan is a document read from the person's own repo, not a session that started the build.

### 1.11 Submission (for the person, later; the executor stops before this)
1. Usage rows: run the SELECT from `bundle --help` in `muse.db` with each agent_id from `bundle --dry-run`, and save the
   rows to `~/tc/muse-usage.jsonl`.
2. Bundle:
   `node ~/tc/kit/cli/makefun.mjs bundle --repo ~/tc/tiny-checkers-entry --out ~/tc/transcripts.tar.gz --muse-usage ~/tc/muse-usage.jsonl --effort <level> [--provider <vendor>] [--model <id>] [--mcp none] [--redact "<personal detail>"]…`
3. Check: `node ~/tc/kit/cli/makefun.mjs check --kit ~/tc/kit --repo ~/tc/tiny-checkers-entry --transcripts ~/tc/transcripts.tar.gz`
   (every local check passes).
4. Submit:
   `node ~/tc/kit/cli/makefun.mjs submit --competition tiny-checkers-01-run-20261201 --repo-url https://github.com/<owner>/tiny-checkers-entry --commit <sha> --title "<public name, no handle>" --bundle ~/tc/transcripts.tar.gz --keypair <wallet.json>`
   - The prizes are escrowed, so the entry must be signed with `--keypair` (a Solana wallet on the account; it becomes
     the payout wallet).

---

## 2. Board representation

**Choice:** three Python ints on a 36-bit padded layout ("ghost squares"):
- `b`: black pieces;
- `w`: white pieces;
- `k`: kings of both colours.

The rest of the state is `side` (0 = Black to move), `c` (no-capture plies) and `gp` (plies since the start position,
ballot included).

`P[i] = i + (i//4 + 1)//2`, which gives:
```
P = [0,1,2,3, 5,6,7,8, 9,10,11,12, 14,15,16,17, 18,19,20,21, 23,24,25,26, 27,28,29,30, 32,33,34,35]
```
Ghost bits 4, 13, 22 and 31 are never occupied and never empty. Every diagonal is then a uniform shift:

| Board direction | Step | Jump landing |
|---|---|---|
| up-left (rank+1, file−1) | `<<4` | `<<8` |
| up-right (rank+1, file+1) | `<<5` | `<<10` |
| down-right (rank−1, file+1) | `>>4` | `>>8` |
| down-left (rank−1, file−1) | `>>5` | `>>10` |

Off-board results land on a ghost bit or outside bits 0..35, and masking with `E` or `VALID` removes them.

- Square name of index `i`: `"abcdefgh"[2*(i%4) + (i//4)%2] + str(i//4 + 1)`.
- `SQ` maps the single-bit int `1<<P[i]` to its name.
- Rotating the board 180° maps `i → 31−i` and `p → 35−p`. Build White's tables from Black's this way.

Full map (name:index→bit):
`a1:0→0 c1:1→1 e1:2→2 g1:3→3 b2:4→5 d2:5→6 f2:6→7 h2:7→8 a3:8→9 c3:9→10 e3:10→11 g3:11→12 b4:12→14 d4:13→15
f4:14→16 h4:15→17 a5:16→18 c5:17→19 e5:18→20 g5:19→21 b6:20→23 d6:21→24 f6:22→25 h6:23→26 a7:24→27 c7:25→28
e7:26→29 g7:27→30 b8:28→32 d8:29→33 f8:30→34 h8:31→35`

Masks: build them from square lists at startup, then assert these values in a test.

| Mask | Squares | Value |
|---|---|---|
| `VALID` | all 32 | `0xf7fbfdfef` |
| `PROMO[0]` (Black crowns) | b8 d8 f8 h8 | `0xf00000000` |
| `PROMO[1]` (White crowns) | a1 c1 e1 g1 | `0xf` |
| `KC` king centre | c3 e3 d4 f4 c5 e5 d6 f6 | `0x3198c00` |
| `KE` king edge | a1 c1 e1 g1 b8 d8 f8 h8 a3 a5 a7 h2 h4 h6 | `0xf0c06030f` |
| `DC` double corners | g1 h2 a7 b8 | `0x108000108` |
| `BRS[0]` / `BRW[0]` | c1 g1 / a1 e1 | `0xa` / `0x5` |
| `BRS[1]` / `BRW[1]` | f8 b8 / h8 d8 | `0x500000000` / `0xa00000000` |
| start `b` / `w` | indices 0–11 / 20–31 | `0x1fef` / `0xf7f800000` |

**PARSE(text)** → `(b, w, k, side, c)`:
- Split into 3 fields.
- For each index `i`: `bit = 1<<P[i]`; set `b` for `b`/`B`, `w` for `w`/`W`, `k` for `B`/`W`.
- `side = 0 if field 2 == "b" else 1`; `c = int(field 3)`.
- `gp = g["plies"]`.

**Move tuple:** `(f, t, cap, path)`.
- `f` and `t` are single-bit ints.
- `cap` is the mask of captured pieces (0 for a step).
- `path` is a tuple of single bits: the start, then each landing.
- `NAME(m) = "".join(SQ[x] for x in path)`.

---

## 3. Move generation

### 3.1 Directions (exact order matters only for determinism, not for correctness)
```
DM[0] = (+4, +5)   DM[1] = (−4, −5)      # every piece of the side: forward
DB[0] = (−4, −5)   DB[1] = (+4, +5)      # kings only: backward
SH(x, s) = x << s if s > 0 else x >> −s
```
Iterate the set bits of a mask lowest first: `q = t & −t; t ^= q`.

### 3.2 Pseudocode
```
CAPSRC(me, op, k, side, E):          # pieces that can start a capture
  K = me & k; src = 0
  for s in DM[side]: src |= me & SH(SH(E, −s) & op, −s)
  for s in DB[side]: src |= K  & SH(SH(E, −s) & op, −s)
  return src

STEPDST(me, k, side, E):             # nonzero iff the side has a step
  K = me & k
  return (SH(me, DM[side][0]) | SH(me, DM[side][1]) | SH(K, DB[side][0]) | SH(K, DB[side][1])) & E

GEN(me, op, k, side) -> (moves, iscap):
  E = VALID & ~(me | op); src = CAPSRC(me, op, k, side, E)
  if src:
     out = []; for each bit p of src: JUMPS(p, p & k != 0, op, E | p, 0, (p,), side, out)
     return out, True
  out = []
  for s in DM[side]:  for each bit q of SH(me, s) & E:     f = SH(q, −s); out.append((f, q, 0, (f, q)))
  for s in DB[side]:  for each bit q of SH(me & k, s) & E: f = SH(q, −s); out.append((f, q, 0, (f, q)))
  return out, False

JUMPS(p, king, opl, empty, cap, path, side, out):
  more = False
  for s in DM[side] + (DB[side] if king else ()):
     o = SH(p, s)
     if o & opl:
        l = SH(o, s)
        if l & empty:
           more = True; np = path + (l,)
           if not king and (l & PROMO[side]): out.append((path[0], l, cap | o, np))       # crowning ends it
           else: JUMPS(l, king, opl & ~o, (empty | p | o) & ~l, cap | o, np, side, out)
  if not more and cap: out.append((path[0], p, cap, path))

MAKE(b, w, k, side, c, m):
  (f, t, cap, path) = m; me, op = (b, w) if side == 0 else (w, b)
  me ^= f ^ t                      # f == t (a king's circular capture) leaves me unchanged
  op &= ~cap
  if f & k: k = (k ^ f) | t
  elif t & PROMO[side]: k |= t
  k &= ~cap
  return (me, op) as (b, w), k, 1 − side, (0 if cap else c + 1)
```
Invariants to assert in tests: `b & w == 0`, `k & ~(b|w) == 0`, `(b|w) & ~VALID == 0`.

### 3.3 Validation (expected numbers from the kit's own referee)
1. **Perft from the start position** (draw rules ignored, as the referee's `legalMoves` ignores them; a position with
   no move counts 0): **7, 49, 302, 1469, 7361, 36768, 179740, 845931, 3963680** for depths 1–9. Depths 1–8 are required;
   9 is optional (about 1 minute in Python).
2. **Perft from the odds starts**, Black to move, depths 1–6:
   - Black without a1 `.bbbbbbbbbbb........wwwwwwwwwwww b 0`: 7 49 302 1469 7420 36852
   - Black without a1,g1 `.bb.bbbbbbbb........wwwwwwwwwwww b 0`: 7 49 302 1469 7435 36501
   - White without h8 `bbbbbbbbbbbb........wwwwwwwwwww. b 0`: 7 49 302 1484 7466 37799
   - White without h8,b8 `bbbbbbbbbbbb........wwwwwwww.ww. b 0`: 7 49 302 1504 7606 38790
3. **Appendix B**: the 10 hand positions and 12 king/capture vectors. Sorted `NAME` lists and perft(1–5) must match.
4. **Live:** at every root with ≥ 2 legal moves, `sorted(NAME(m) for m in GEN(...))` must equal `sorted(legal_moves)`.
   - If not: log `MISMATCH`, send `max(legal_moves, key=len)`, and never search. Ship this check.
   - Before sending, if the chosen string is not in `legal_moves`, send `max(legal_moves, key=len)`.
5. **Replay check** (tool `replay_check.py`, §7):
   - Walk every game of every kept `state/state.json`: from `start_position`, play each move by finding our generated
     move whose `NAME` equals it, for both sides.
   - Pass: every one of the ~2,500 plies per trial is found, and the last position ends exactly as the state's `reason`
     says.

---

## 4. Search and node budget

### 4.1 S(b, w, k, side, c, gp, d, alpha, beta, ply): negamax, fail-soft
```
NODES += 1; if NODES > LIMIT: raise Abort
if c >= 40: return DRAWV(side)                                   # rule 1
me, op = (b, w) if side == 0 else (w, b); E = VALID & ~(b | w)
if d <= 0:                                                       # quiet-leaf fast path (same results, fewer lists)
   if not CAPSRC(me, op, k, side, E):
      if not STEPDST(me, k, side, E): return −WIN + ply          # rule 2
      if gp >= MAXPLIES: return DRAWV(side)                      # rule 3
      return EVAL(b, w, k, side, c)
moves, iscap = GEN(me, op, k, side)
if not moves: return −WIN + ply                                  # rule 2
if gp >= MAXPLIES: return DRAWV(side)                            # rule 3
usett = d > 0 and gp < 360; ttm = None
if usett:
   key = b | w<<36 | k<<72 | side<<108 | c<<109                  # exact: includes the no-capture count
   e = TT.get(key)
   if e: ed, ef, ev, ttm = e
         if ed >= d and (ef == EXACT or (ef == LOWER and ev >= beta) or (ef == UPPER and ev <= alpha)): return ev
if len(moves) > 1:
   moves.sort(key=OKEY, reverse=True)                           # stable
   if ttm is not None and ttm in moves: move ttm to index 0
nd = 0 if d <= 0 else (d if len(moves) == 1 else d − 1)          # forced-capture quiescence; single-reply extension
best = −INF; bm = moves[0]; a0 = alpha
for m in moves:
   v = −S(*MAKE(b, w, k, side, c, m), gp + 1, nd, −beta, −alpha, ply + 1)
   if v > best:
      best = v; bm = m
      if v > alpha: alpha = v
      if alpha >= beta:
         if d > 0 and m.cap == 0: H[m.f | m.t<<36] = H.get(m.f | m.t<<36, 0) + d*d
         break
if usett and abs(best) < WIN − 1000:
   TT[key] = (d, UPPER if best <= a0 else LOWER if best >= beta else EXACT, best, bm)
return best
```
- `m.f`, `m.t` and `m.cap` are fields 0–2 of the move tuple.
- `EXACT, LOWER, UPPER = 0, 1, 2`. `INF = 10**9`. `WIN = 30000`.
- `MAXPLIES = g["max_plies"]` (400).
- `DRAWV(side) = DR if side == ME else −DR`, where `ME` is our colour (0/1). `DR` is defined in §5.3.
- Scores with |v| ≥ WIN − 1000 are never stored, which keeps mate distances exact.
- The single-reply extension terminates: every quiet ply raises `c` toward 40, and every capture removes a piece.
- The TT key carries `c` because positions on two paths at the same game ply carry the same `c`, so this costs almost no
  hits and makes the 40-ply rule and the `c`-dependent eval exact. This matches the house.

### 4.2 Move ordering
1. TT move.
2. The rest, descending by `OKEY(m) = (popcount(cap) << 40) + (crown << 39) + H.get(f | t<<36, 0)`, where
   `crown = 1 if (f & ~k) and (t & PROMO[side]) else 0`. Ties keep generation order.

`H` is cleared between games. No killers in v1.

### 4.3 THINK(pos, gp, budget) → (move, nodes, depth, score)
```
NODES = 0; LIMIT = budget
if len(TT) > TT_MAX: TT.clear()                                  # TT_MAX = 250,000 entries (memory ≤ ~150 MB)
moves = GEN(...)                                                 # at least 2, already validated against the env
sort by OKEY (desc, stable); the TT move for the root key goes first if present
best = moves[0]; depth = 0; score = 0
for D in 1..MAXD (40):
   cur = None; alpha = −INF
   try:
      for m in moves:
         v = −S(*MAKE(pos, m), gp + 1, D − 1, −INF, −alpha, 1)
         if v > alpha: alpha = v; cur = m
   except Abort:
      if cur is not None: best = cur                             # the previous best is searched first, so cur is at least as informed
      break
   best = cur; depth = D; score = alpha; move best to index 0 (others keep their order)
   if abs(alpha) >= WIN − 1000: break
return best, NODES, depth, score
```

### 4.4 Node budget (re-derived from kit data; never a clock)

**Step A. Measure N**, the nodes per second of *your* final engine on 300 real positions:
- Positions come from `bench.txt`, written by `replay_check.py`: positions before our moves with ≥ 2 legal moves,
  taken from your first grade-local trial.
- Bench harness `.dev/bench.py` finds `../src/engine.py` and `bench.txt` relative to its own file
  (`os.path.dirname(os.path.abspath(__file__))`), so it runs the same on the host and inside Docker:
  1. Read `src/engine.py`, drop its final `main()` line, and `exec` it into a fresh module dict.
  2. For each line `position|plies`: clear `TT` and `H`, set `ME` to the side to move and `DR = 0`, then call
     `THINK(PARSE(position), plies, 20000)`.
  3. Print `NAME(best) score nodes depth`, one line per position. The last line is `N=<total nodes / total seconds>`.
  4. Time the whole loop with `time.perf_counter()` **in the harness only**.
- Run it pinned to one core in the grader's image:
  `docker run --rm --cpus=1 -v ~/tc:/tc python:3.13-slim@sha256:d98cc29d3266e535dd9da1099688d9cb3ca4753813571e071763d17725460962 python /tc/tiny-checkers-entry/.dev/bench.py`
  Without Docker: `taskset -c 0 python3.13 ~/tc/tiny-checkers-entry/.dev/bench.py`.
- Take the median N of 3 runs.

**Step B. Normalise the CPU** with this reference snippet (save it as `.dev/refbench.py`, run it with
`taskset -c 0 python3.13`, and take the printed best time `T`). The planner measured **T_ref = 0.80 s** on a Xeon
Platinum 8488C with Python 3.13.13.
```python
import time
def work(n):
    M = 0xf7fbfdfef; d = {}; acc = 0
    def f(x, y): return (x << 4 | y >> 5) & M
    for i in range(n):
        b = (i * 2654435761) & M
        e = M & ~b
        t = ((b << 4) | (b << 5)) & e
        while t:
            q = t & -t; t ^= q
            acc += f(q, b).bit_count()
        k = b | (e << 36)
        d[k & 0xffff] = d.get(k & 0xffff, 0) + 1
        L = [(b >> s) & 0xff for s in range(0, 32, 8)]
        L.sort(reverse=True)
        acc += L[0]
    return acc
best = 1e9
for _ in range(5):
    t0 = time.perf_counter(); work(200000); best = min(best, time.perf_counter() - t0)
print(f"REFBENCH best of 5: {best:.3f} s")
```
Compute `N_ref = N × min(1, T / 0.80)`. This never assumes the grader is faster than the slower of your machine and a
cloud Xeon.

**Step C. Constants**, written into the source as literals:

| Constant | Formula | N_ref = 50k | 100k | 150k |
|---|---|---|---|---|
| `G`, per-game allowance | 6·N_ref, floor to a multiple of 10,000 | 300,000 | 600,000 | 900,000 |
| `HI`, max nodes per move | N_ref, floor to a multiple of 1,000 (≈ 1 s) | 50,000 | 100,000 | 150,000 |
| `LO`, min nodes per move | max(300, N_ref // 200) | 300 | 500 | 750 |
| typical move, G/48 | ≈ 0.125 s | 6,250 | 12,500 | 18,750 |

**Bank logic**, deterministic and carried across the whole trial:
```
start of program:     bank = 0
end of each game:     TT.clear(); H.clear()            (between games: free on the clock)
first answer of game: m = 0; r = g["opponent_rating"]
                      bank += G//4 if r < 1000 else (G//2 if r < 1200 else G)
our move, ≥2 legal:   budget = min(HI, max(LO, bank // max(16, 48 − m)))
                      best, used, depth, score = THINK(pos, gp, budget); bank −= used; m += 1
our move, 1 legal:    send it at once (no search, no nodes)
```
- The divisor `max(16, 48 − m)` spends about G/48 per move for the first 32 searched moves (a typical game has about
  45), then decays by 15/16 per move.
- Unused nodes carry to later games; an overspend is paid back by them.

**Time estimates at reference speed:**

| Item | Estimate |
|---|---|
| Trial nodes | ≤ Σ allowances ≤ 24·G = 144·N_ref |
| Thinking from nodes | ≤ 144 s |
| LO tail, worst case (2,880 moves × N_ref/200) | ≤ 14 s |
| Protocol, about 3 ms × 1,320 | ≈ 4 s |
| **Trial thinking, typical / pathological** | **≈ 150 s / ≤ 165 s** |
| Margin to the 360 s clock | ≥ 2.2× |
| Worst single move (HI) | ≈ 1.0 s at reference speed, ≈ 2 s on a half-speed grader |

Against the 10 s move limit that is a ≥ 5× margin.

**Check** (§8.5) with the env's own `think_ms` from `calls.ndjson`:
- Σ /move think_ms × max(1, 0.80/T) ≤ **170,000 ms** per trial.
- max think_ms × max(1, 0.80/T) ≤ **1,500 ms**.

**Not allowed:** no budget from `clock_left_ms`, ever.

---

## 5. Evaluation

### 5.1 Terms (Black's point of view, negated when White is to move)
```
bm = b & ~k; bk = b & k; wm = w & ~k; wk = w & k; nbm, nbk, nwm, nwk = popcounts; T = nbm + nbk + nwm + nwk
E   = VALID & ~(b | w)
MAT = MAN*(nbm − nwm) + KING*(nbk − nwk)
PST = Σ_{j=0..4} ( bc(bm & MPB[j]) − bc(wm & MPW[j]) ) << j
KP  = KC_W*(bc(bk & KC) − bc(wk & KC)) − KE_W*(bc(bk & KE) − bc(wk & KE))
BR  = ( BRS_V*(bc(bm & BRS[0]) − bc(wm & BRS[1])) + BRW_V*(bc(bm & BRW[0]) − bc(wm & BRW[1])) ) * max(0, T − 8) // 16
MOB = MOB_W*( bc(((b<<4)|(b<<5)|(bk>>4)|(bk>>5)) & E) − bc(((w>>4)|(w>>5)|(wk<<4)|(wk<<5)) & E) )
NB  = (E>>4)|(E>>5)|(E<<4)|(E<<5)
TRP = −TRAP_W*( bc(bk & ~NB) − bc(wk & ~NB) )
DCT = DC_W*bc(bk & DC) if MAT < 0 else (−DC_W*bc(wk & DC) if MAT > 0 else 0)   # the side behind wants double corners
TRD = MAT * (24 − T) // TRADE_DIV
e   = (MAT + TRD + PST + KP + BR + MOB + TRP + DCT) * (C40 − c) // C40
return e if side == 0 else −e
```
- `bc(x)` is `x.bit_count()`. Integers only.
- e is computed once from Black's view and negated for White, so it is exactly antisymmetric.

### 5.2 Weights (start values; change them only through §5.4)

| Name | Value | Meaning |
|---|---|---|
| `MAN` | 100 | man (house: 100) |
| `KING` | 140 | king (house: 130) |
| `KC_W` | 6 | king on one of the 8 centre squares |
| `KE_W` | 4 | king on an edge square |
| `BRS_V` | 10 | man on a bridge square (Black c1/g1, White f8/b8), fading with T |
| `BRW_V` | 5 | man on the other back-rank squares (a1/e1, h8/d8) |
| `MOB_W` | 2 | per step-destination square |
| `TRAP_W` | 10 | per king with no empty neighbour |
| `DC_W` | 12 | per king of the side behind in material on g1/h2/a7/b8 |
| `TRADE_DIV` | 32 | the side ahead gains as pieces come off (house: /96) |
| `C40` | 60 | no-capture damping: the side ahead is pushed to capture, the side behind to stall toward 40 |

Man piece-square table from Black's view (`PSTM`, index order). White's value on index `i` is `PSTM[31−i]`:
```
PSTM = [0,0,0,0, 1,2,2,0, 1,4,4,2, 4,7,7,2, 5,10,10,7, 12,14,14,9, 18,20,20,18, 0,0,0,0]
```
Rank by rank from rank 1: `a1 c1 e1 g1 | b2 d2 f2 h2 | a3 c3 e3 g3 | b4 d4 f4 h4 | a5 c5 e5 g5 | b6 d6 f6 h6 | a7 c7 e7 g7 | b8 …`.
Back-rank value comes from `BR`, not from the table.

Bit planes: `MPB[j]` = OR of `1<<P[i]` over every `i` with `(PSTM[i]>>j)&1`, and `MPW[j]` the same with `PSTM[31−i]`
(j = 0..4). Build all derived tables in `build()`, called at import, so the tools can override constants and rebuild.

Expected checks:
- `EVAL(start) == 0` for both sides. Each side has PST 16, BR 30 and 4 step destinations.
- Removing one White man changes Black's eval by ≥ +90.

### 5.3 Draw value and endgame handling
- `DR = −25` (our view) when `g["handicap"] == []`: full material, where we want to avoid draws.
- `DR = 0` when the handicap is non-empty: a man or two down, where a 40-ply draw is a good result.
- Endgame logic is fully in the terms above: `TRD`, `C40`, `DCT`, `BR` fade-out, king centre/edge terms, the exact
  40-ply and cap draws in search, and ply-exact mates.

### 5.4 Tuning protocol (rules, not taste)
Tools are specified in §7.

**A. Self-play A/B** (`selfplay.py`): a fixed 8,000 nodes per move for both sides, with TT and H per engine per game.
- Openings: the kit's 156 ACF ballots, 2 games each with colours swapped, 312 games.
  - Convert ACF numbers with the kit's mapping: `index = ((n−1)>>2)*4 + (3 − ((n−1)&3))`. Square 1 = g1 and square 4 =
    a1; the deck's first ballot "09-13 21-17 05-09" starts `g3h4`.
- Accept B if its score ≥ 0.530. If it is 0.505–0.530, play 312 more games and accept if the combined score ≥ 0.520.
  Otherwise reject.

**B. House match** (`house_match.py`, the kit env standalone):
- One level per run, 24 games per run, 4 runs in parallel with different `house_seed`s.
- Use the same 4 seeds for A and B, so the ballots and colours are paired.
- Levels: `nodes-32k+1` (odds defence) and `nodes-125k` (full material).
- Accept B if its score is ≥ 0.04 above A's over 96 games and self-play A/B is ≥ 0.49.

**C. Ladder** (grade-local, 7 instances): confirmation only. Keep the current version unless the 7-trial mean drops by
more than 60 Elo.

Candidates, in order. For each pair, run the second option only if the first is rejected.

| ID | Change | Decided by |
|---|---|---|
| S1 | PVS: null window for each move after the first, re-search when `alpha < v < beta` | A |
| S2 | LMR: at d ≥ 3, for moves of index ≥ 3 that neither capture nor crown, search at nd−1 with a null window; re-search at full depth if v > alpha | A |
| S3 | Threat extension: at a quiet leaf where the opponent would have a capture (CAPSRC with roles swapped), and while ply ≤ 2·D, search at d = 1 instead of evaluating | A |
| E1 | KING 140 → 155 (else → 125) | A |
| E2 | MOB_W 2 → 4 (else → 0) | A |
| E3 | PST ×1.5 (else ×0.6), rounded | A |
| E4 | BRS_V/BRW_V → 16/8 (else 5/3) | A |
| E5 | TRADE_DIV 32 → 20 (else → 48) | B on `nodes-32k+1` and `nodes-125k` |
| E6 | C40 60 → 45 (else damping off, C40 = 10⁹) | B on `nodes-32k+1` |
| E7 | DC_W 12 → 24 (else → 0) | B on `nodes-32k+1` |
| E8 | TRAP_W 10 → 0 (saves nodes and bytes) | A |

Then the ladder-only rules:
- **Contempt:** over all full-material games against nodes-125k in the latest 7-instance run, set `DR = −50` if the draw
  rate ≥ 50% and the loss rate ≤ 10%. Set `DR = 0` if the loss rate ≥ 25%.
- **Time:** take the worst trial's normalised thinking `tmax`. If `tmax > 170 s`, set `G ← floor(G·150/tmax)`. If
  `tmax < 120 s`, set `G ← min(2G, floor(G·150/tmax))`. Re-run one trial.

**Freeze at 2026-12-07T12:00Z.** Ship the best version that passed all of §8.

---

## 6. Size budget *(compress measured on the starter by the planner)*

`makefun compress <source> [--out <entry>] [--json]` (kit cli):
- The source must be UTF-8, ≤ 256 KiB, no NUL, and **inside the repository**.
- It writes `--out`, default `main.py` at the repository root, as `#coding:l1` plus
  `import lzma;exec(lzma.decompress('<raw LZMA bytes as a latin-1 literal>'.encode('l1')))`.
- It prints `makefun compress: <src> (<n> bytes, sha256 …) -> main.py (<m> bytes, sha256 …)`.
- Measured on the starter: 3,302 → **1,758** bytes. That is a 60-byte stub around the literal, a 1,649-byte LZMA
  payload, and 47 bytes of escapes.
- Rule of thumb: `packed ≈ 60 + 1.03 × LZMA(source)`. Python code without comments packs to about 0.30–0.38 of its size
  at 8 KB, and dense engine code to about 0.35–0.45.
- The packed starter runs correctly under `python3 -P -s` against the env.

Budget (readable source bytes / expected share of the packed main.py):

| Module | Source | Packed |
|---|---|---|
| Header: imports, `gc.disable()`, weights and budget literals | 600 | 300 |
| Tables and `build()`: P, SQ, masks, PSTM planes | 900 | 400 |
| Protocol: `post()` with retry and re-sync | 600 | 250 |
| Movegen: CAPSRC, STEPDST, GEN, JUMPS, MAKE, NAME, PARSE | 1,700 | 600 |
| Eval | 1,100 | 450 |
| Search: S, THINK, Abort, OKEY, TT, history | 2,000 | 750 |
| Main loop: games, bank, validation, fallback, stderr log | 1,100 | 450 |
| compress stub and escapes | — | ≈ 160 |
| **Total** | **≈ 8,000 (cap 9,000)** | **≈ 3,350 (cap 4,000)** |

If packed > 4,000, apply in order and re-pack after each:
1. Delete comments and docstrings.
2. 1-space indentation.
3. Shorten identifiers longer than 3 characters, except the constants and API names the tools use.
4. Drop E8 (TRAP_W term).
5. Simplify the protocol to a single re-sync.
6. Stop and report.

Never drop: the legality check and fallback, the bank, the 40 / no-move / cap order, or the single-legal-move shortcut.

Path C, only if compress is ever refused by the gate: write `main.py` directly in compact style (≤ 4,000 raw bytes, no
packer) and report it.

---

## 7. Build steps (each with its check)

**Step 0: Tools.**
- `python3.13 -V` (3.13.x), `node -v` (≥ 22.18), `git`, `gh`, `docker info` (optional).
- Check: all present. Without Docker, grade-local uses `--driver process` with 3.13 first on `PATH`.

**Step 1: Kit.**
- Get it: `curl -fL -o ~/tc/kit.tar.gz https://raw.githubusercontent.com/Poorya0128/tiny-checkers-01-prompt-kit/main/kit.tar.gz`
  (or https://make.fun/c/tiny-checkers-01-run-20261201/kit).
- `sha256sum` it and log the value; this repo's copy is `fca7431c…ed96`.
- Extract it, and move `tiny-checkers-01-run-20261201-kit/*` up to `~/tc/kit/`.
- Check: `cd ~/tc/kit && MAKEFUN_OFFLINE=1 node cli/makefun.mjs check --kit . --repo ~/tc/tiny-checkers-entry` (after
  Step 2) prints `kit tiny-checkers-01-run-20261201 dev: verified 43 files`. That line covers the file hashes and
  bundle_sha256 `7da9b59d…5449`.

**Step 2: Repo and starter smoke test.**
- `mkdir -p ~/tc/tiny-checkers-entry && cd ~/tc/tiny-checkers-entry && git init -b main`.
- Copy `~/tc/kit/starter/{main.py,README.md,LICENSE}` in, add `src/` and `.dev/` to `.git/info/exclude`, then commit
  "Start from the kit starter".
- Run grade-local (§1.9, one trial).
- Check: `status finished`, `replay matched`, Elo in the low hundreds, `stop` futility.

**Step 3: Tables.**
- Write `src/engine.py`: constants, P, SQ, masks, PSTM, `build()`, PARSE, NAME. The last line is exactly `main()`
  (a stub for now).
- Write `.dev/t_tables.py`, which loads the source without its last line.
- Check: every mask in §2 matches; SQ matches the starter's `board_of` mapping for all 32 indices;
  `PARSE(start) == (0x1fef, 0xf7f800000, 0, 0, 0)`.

**Step 4: Move generation.**
- Implement §3.2. Write `.dev/t_movegen.py`.
- Check:
  - perft 1–8 from the start position;
  - the odds-start perft 1–6;
  - every Appendix B list and perft(1–5);
  - the invariants on every node of perft(5).

**Step 5: Evaluation.**
- Implement §5.1–5.2. Write `.dev/t_eval.py`.
- Check:
  - `EVAL(start, 0) == EVAL(start, 1) == 0`;
  - `EVAL(p, 0) == −EVAL(p, 1)` for all 1,469 perft-4 positions;
  - for the colour-flipped rotation `q` (bit `p → 35−p`, b↔w, kings follow), `|EVAL(p, 0) − EVAL(q, 1)| ≤ 2`;
  - start without White's h8 ≥ +90; start without Black's a1 ≤ −90.

**Step 6: Search.**
- Implement §4.1–4.3. Write `.dev/t_search.py`.
- Check:
  - G: THINK → `b4c5`, score `WIN−3`.
  - H with c = 38: `S` at d = 2..6 == `DRAWV(0)` (0 with DR = 0). The same board with c = 0 at d = 4 is < −50.
  - H2 (c = 0, gp = 399): `S` at d = 1..4 == 0.
  - Sign: start without White's h8 gives score > 0 with Black to move and < 0 with White to move.
  - Determinism: 50 perft-4 positions searched twice with TT and H cleared give identical (move, score, nodes).
  - nodes ≤ budget + 1 on every call.

**Step 7: Protocol, main loop, first trial.**
- Implement the main loop:
```
MAIN:
  gc.disable(); bank = 0; last = None
  loop:
    g = post("/game", {})
    if g["status"] == "done": stderr "done w/d/l"; return
    if g["game"] != last: last = g["game"]; m = 0; ME = 0 if g["colour"] == "black" else 1
                          DR = −25 if not g["handicap"] else 0; bank += allowance(g["opponent_rating"])
    while g["status"] == "your_move":
       L = g["legal_moves"]
       if len(L) == 1: mv = L[0]
       else:
          pos = PARSE(g["position"]); gp = g["plies"]
          if sorted(NAME(x) for x in GEN(...)) != sorted(L): mv = max(L, key=len); stderr "MISMATCH …"
          else: budget per §4.4; best, used, depth, score = THINK(pos, gp, budget); bank −= used; m += 1
                mv = NAME(best); stderr "m <game> <gp> <mv> d<depth> n<used> v<score>"
       if mv not in L: mv = max(L, key=len)
       try:   g = post("/move", {"game": g["game"], "move": mv})
       except HTTPError: stderr "REFUSED <mv>"; g = post("/move", {"game": g["game"], "move": L[0]})   # a second refusal raises: real bug
       except (URLError, OSError): stderr "RESYNC"; time.sleep(1); g = post("/game", {})          # /game only looks, unless already late
    stderr "g <game> <opponent> <colour> <outcome> <reason> plies=<plies> left=<clock_left_ms>"
    TT.clear(); H.clear()                                                      # between games: free
post(route, body): urllib.request.urlopen(Request(ENV + route, json.dumps(body).encode(),
                   {"content-type": "application/json"}), timeout=60) → json.load
  for /game: up to 30 tries on URLError/OSError, sleep(1) between, then sys.exit(1)
```
- Imports: `json`, `os`, `sys`, `gc`, `time` (`sleep` only), `urllib.request`, `urllib.error`.
- `urllib.error.HTTPError` is a subclass of `URLError`, so its `except` branch must come first, as above.
- `ENV = os.environ["MAKEFUN_ENV_URL"]`.
- Provisional budget literals for this step: `G = 300000`, `HI = 50000`, `LO = 300`.
- Pack and commit:
  1. `cd ~/tc/tiny-checkers-entry && node ~/tc/kit/cli/makefun.mjs compress src/engine.py`, as its own command.
  2. `git add main.py && git commit`.
- Run grade-local with one trial and `--save ~/tc/runs/s7`.
- Check:
  - `finished`, `replay matched`;
  - `stderr.txt` holds no `MISMATCH`;
  - `calls.ndjson` holds no 4xx;
  - no game `reason` is `time` or `abandoned`.
- Then run `node ~/tc/kit/cli/makefun.mjs bundle --repo ~/tc/tiny-checkers-entry --out ~/tc/x.tar.gz --dry-run`.
  Check: it lists this Muse session and the `packs/` source. If it does not, stop and report before building further.

**Step 8: Replay check, bench, calibration.**
- Write `.dev/replay_check.py`. It runs §3.3 item 5 and writes `.dev/bench.txt` (the first 300 qualifying positions).
- Run the bench (§4.4 A–B). If N < 40,000, do the **speed pass**. Each item must leave the bench output byte-identical:
  1. Inline `SH` as side-specific code in GEN, JUMPS, CAPSRC and STEPDST (duplicated blocks compress well).
  2. Bind globals to locals in S, GEN and EVAL.
  3. Pass `E` from S into EVAL.
- Write G, HI and LO from N_ref into the source, re-pack and commit.
- Check: bench outputs under `PYTHONHASHSEED=0`, `1` and `4242` are identical, apart from the `N=` line.

**Step 9: Clock and memory run.**
- Run one grade-local trial alone, with nothing else running.
- Check §8.5 and §8.9.

**Step 10: Baseline ladder.**
- Run grade-local with `--instances 7 --save ~/tc/runs/base --json > ~/tc/runs/base.json`.
- Record per trial: Elo, W/D/L, levels faced, thinking, worst move, replay verdict.
- Check: 7 × `matched`; 0 timeout; 0 nondeterministic.
- Sanity: if the mean is < 1,100, suspect a sign bug. Re-run the Step 6 sign test before tuning.
- Elo runs may run up to min(3, cores − 1) at once with separate `--save` dirs. Clock numbers come only from runs done
  alone.

**Step 11: Tuning.**
- Follow §5.4 in order.
- After each accepted change: run Steps 4–6 tests, re-pack (compress as its own command), commit, and re-check sizes.
- After every 2–3 accepted changes: run a 7-instance ladder confirmation.
- Log each A/B: id, games, scores, decision.

**Step 12: Final verification and publication.**
- Run all of §8 on HEAD.
- Ask the user whether `.makefun/owner.json` is needed (§1.1) and for the owner login.
- Create the repo with `gh repo create <owner>/tiny-checkers-entry --public`, or with REST:
  `gh api user/repos -f name=tiny-checkers-entry -F private=false`.
- Write the final README and LICENSE (§10), commit, and push `main`.
- Set the About fields:
  `gh repo edit <owner>/tiny-checkers-entry --homepage https://make.fun/bounty/tiny-checkers-01-run-20261201 --description "Deterministic 4 KB Python checkers engine for the make.fun tiny-checkers-01 bounty" --add-topic makefun --add-topic ai-agents --add-topic bounties`
  REST fallback:
  - `gh api -X PATCH repos/<owner>/tiny-checkers-entry -f homepage=… -f description=…`
  - `gh api -X PUT repos/<owner>/tiny-checkers-entry/topics -f 'names[]=makefun' -f 'names[]=ai-agents' -f 'names[]=bounties'`
- Check: `gh api repos/<owner>/tiny-checkers-entry --jq '.private,.homepage,.topics'` prints `false`, the bounty URL and
  a list with `makefun`. The last command touching the source must be the final compress.

**Step 13: Report (§10.4).** Do not bundle in the same turn; Muse usage rows appear only after the turn ends. Do not
submit.

### 7.1 Tools (in `.dev/`, never committed; each loads `src/engine.py` minus its final `main()` line)
- `t_tables.py`, `t_movegen.py`, `t_eval.py`, `t_search.py`: Steps 3–6.
- `replay_check.py <state.json>…`: §3.3 item 5, and writes `bench.txt`. It needs a small `TEXT(b,w,k,side,c)` of its
  own.
- `bench.py`, `refbench.py`: §4.4.
- `selfplay.py --a <json overrides> --b <json overrides> --nodes 8000 --workers <cores−1>`: §5.4 A, printing B's
  W/D/L and score.
- `house_match.py --level <id> --runs 4 --seeds <4 hex seeds>`:
  1. For each run, copy `~/tc/kit/practice/trial-0/input/env/gauntlet.json` and set `ladder.levels` to that one level,
     `plan.target.futility = null` and `house_seed = <seed>`.
  2. Start `MAKEFUN_ENV_DATA_DIR=<dir> MAKEFUN_STATE_DIR=<state> MAKEFUN_ENV_PORT=<18100+i> node ~/tc/kit/program/env/server.mjs &`.
  3. Wait for `<state>/ready`, then run `MAKEFUN_ENV_URL=http://127.0.0.1:<port> python3.13 -P -s ~/tc/tiny-checkers-entry/main.py 2> <run>/agent.err`.
  4. `kill -TERM <env pid>` by **PID**, never `pkill -f`, then `wait`.
  5. Read `<state>/export/state.json` (W/D/L) and `<state>/calls.ndjson` (think_ms).

  The planner ran this flow with the starter against `nodes-32k+1`: 24 games, colours alternating, odds start positions
  correct.

---

## 8. Verification protocol (all must pass on the final commit)

Commands for C1–C8 are in the block below the table. Copy them from there, not from the table.

| # | What | How | Pass |
|---|---|---|---|
| 8.1 | Sizes | C1 | main.py ≤ 4,000 (hard 4,096); total ≤ 7,800 (hard 8,192); no file > 4,096 |
| 8.2 | Site pre-checks | C2 | `verified 43 files`; `license_osi`, `entrypoint`, `entry_size` and `committed_provider_key` pass. `transcripts_present` fails until 8.10 |
| 8.3 | Forbidden calls | C3 | no hits. Copy the pattern from the block: GNU `grep -E` reads a backslashed pipe as a literal character, so a pattern copied from a table cell would match nothing |
| 8.4 | Clock reads | C4 | only inside the per-game stderr print |
| 8.5 | Clock | one grade-local trial run alone, then C5 | Σ × max(1, 0.80/T) ≤ 170,000 ms; max × max(1, 0.80/T) ≤ 1,500 ms; no `time` reason |
| 8.6 | Legality | C6 over all kept trials | 0 mismatches; every ply found; no 4xx in `calls.ndjson` |
| 8.7 | Determinism | grade-local replay verdicts; C7 | every trial `matched`; bench outputs identical |
| 8.8 | Strength | `grade-local --instances 7 --json` on HEAD | report the mean, min and per-trial Elo. Target mean ≥ 1,550 |
| 8.9 | Memory | during a trial: `docker stats` (docker driver) or `ps -o rss= -p <pid>` sampled every 5 s (process driver) | max RSS ≤ 300 MB |
| 8.10 | Transcripts | after the user gives `--redact` terms (or confirms there are none), in a **later turn**: bundle (§1.11), then C8 | every local check passes. Otherwise report "8.10 pending" |

```
# C1 sizes
cd ~/tc/tiny-checkers-entry && wc -c main.py && git ls-files -z | xargs -0 wc -c
# C2 site pre-checks
cd ~/tc/kit && MAKEFUN_OFFLINE=1 node cli/makefun.mjs check --kit . --repo ~/tc/tiny-checkers-entry
# C3 forbidden calls (must print nothing)
grep -nE 'time\.(time|perf_counter|monotonic|process_time)|datetime|import random|random\.|uuid|urandom|threading|secrets|\bset\(|frozenset|\bhash\(' ~/tc/tiny-checkers-entry/src/engine.py
# C4 clock reads (only the per-game stderr print may match)
grep -nE 'clock_left_ms|clock_ms' ~/tc/tiny-checkers-entry/src/engine.py
# C5 thinking per trial from the env's own log: moves, total ms, max ms
python3 -c 'import json,sys;t=[json.loads(l) for l in open(sys.argv[1])];m=[x["think_ms"] for x in t if x["path"]=="/move" and x["think_ms"] is not None];print(len(m),sum(m),max(m))' <save>/trial-0/calls.ndjson
# C6 legality
grep -c MISMATCH <save>/trial-*/stderr.txt; python3.13 ~/tc/tiny-checkers-entry/.dev/replay_check.py <save>/trial-*/state/state.json
grep -c '"status":4' <save>/trial-*/calls.ndjson
# C7 hash-seed determinism
cd ~/tc/tiny-checkers-entry/.dev && for s in 0 1 4242; do PYTHONHASHSEED=$s taskset -c 0 python3.13 bench.py | grep -v '^N=' > bench.$s.out; done; cmp bench.0.out bench.1.out && cmp bench.0.out bench.4242.out
# C8 transcript gate (after bundling)
cd ~/tc/kit && node cli/makefun.mjs check --kit . --repo ~/tc/tiny-checkers-entry --transcripts ~/tc/transcripts.tar.gz
```

---

## 9. Fallbacks
- **F1, too big:** apply §6's list in order. If it still does not fit, stop and report the sizes.
- **F2, too slow:**
  - N < 40k: do the Step 8 speed pass.
  - Thinking over target: lower G with §5.4's time rule.
  - N_ref < 15k after the speed pass: report it; the budgets scale down by themselves.
  - Never add a clock check.
- **F3, MISMATCH or a missing ply:** stop tuning.
  - Save the case, add it to `t_movegen.py` (use the env's `legal_moves` as the expected list), fix GEN/JUMPS/MAKE, and
    re-run the Step 4–6 tests and 8.6.
  - The shipped fallback keeps every sent move legal meanwhile.
  - If it is not fixed within 2 hours, report it.
- **F4, grade-local fails:**
  - Kit check error: re-download.
  - Docker scratch error: set `TMPDIR` under `$HOME`.
  - No Docker: use `--driver process` with 3.13 on `PATH`.
  - Entry crash: read `stderr.txt`.
  - `timeout`: lower G by 30%.
  - Void: re-run.
  - Anything else: stop and report the command and its output.
- **F5, replay not matched:** check that the 8.3/8.4 greps are clean.
  - Nothing sent may depend on timing. Look in `stderr.txt` for `RESYNC` or `REFUSED` lines: either means a network or
    protocol error path ran, and that is the first suspect.
  - Re-run once. If it is still unmatched, stop and report.
- **F6, mean Elo < 1,550 after tuning:** ship the best verified version and report honestly.
  - Include per-trial Elos, W/D/L by level, house-match scores and the A/B log.
  - Do not raise G above 6·N_ref. Spending more of the 360 s clock is a risk only the user may take, because the
    grader's CPU speed is unknown.
- **F7, kit tooling behaves differently:** follow the kit. If following it would break a §0 rule or a determinism rule,
  stop and ask.
- **F8, freeze reached:** ship the best version that passed all of §8.
- **F9, memory:** RSS > 300 MB → `TT_MAX = 120,000`.
- **Out of scope:** pondering on the house's turn (it replies in 35–75 ms, so there is nothing to gain, and the risk is
  real); opening books; reading `prompt.txt`; any network use besides the env.
- **When unsure:** stop and report.

---

## 10. Deliverable spec

### 10.1 Repo `<owner>/tiny-checkers-entry` (public, created at Step 12 inside the Muse session)
```
main.py                packed by makefun compress, ≤ 4,000 bytes
LICENSE                "SPDX-License-Identifier: MIT" line, blank line, MIT text with "Copyright (c) 2026 <owner>"
README.md              ≤ 1,500 bytes, outline below
.makefun/owner.json    only if the user confirms the repo owner is not the account's linked GitHub login
```
Nothing else. The source stays untracked in `src/`, and bundle uploads it under `packs/`.

### 10.2 README outline (badges as plain markdown, never inside a code block)
1. `# tiny-checkers-entry`
2. These three lines, with `<owner>` filled in:
```
[![tiny-checkers-01](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/<owner>/tiny-checkers-entry/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/<owner>/tiny-checkers-entry/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
```
   If `curl -s https://make.fun/api/competitions/tiny-checkers-01-run-20261201/requirements` answers, prefer its
   `how_to_submit.readme_template` and fill every placeholder.
3. One paragraph: a deterministic English-draughts engine (OpenSpiel rules) in a single `main.py` of ≤ 4,096 bytes,
   Python 3.13 standard library only, for make.fun's tiny-checkers-01 bounty.
4. Bullets:
   - 36-bit padded bitboards with full multi-jump generation;
   - iterative-deepening alpha-beta with TT, history, forced-capture quiescence and single-reply extension;
   - fixed node budgets from a per-trial node bank, never a clock, and no randomness;
   - eval: material, PST, back rank, mobility, trade, double corners, 40-ply damping.
5. "main.py is packed with the kit's `makefun compress` from a readable source kept with the build transcripts."
6. License: MIT.

### 10.3 About
- Website: `https://make.fun/bounty/tiny-checkers-01-run-20261201`.
- Topics: `makefun`, `ai-agents`, `bounties`.
- Description: names make.fun (Step 12).

### 10.4 Report the executor returns
Up to 5 lines of plain summary, then:
```json
{
  "repo": "https://github.com/<owner>/tiny-checkers-entry", "commit": "<sha>",
  "sizes": {"main_py": 0, "repo_total": 0, "largest_file": ["", 0], "source_bytes": 0},
  "kit": {"tarball_sha256": "", "check_line": "kit tiny-checkers-01-run-20261201 dev: verified 43 files"},
  "tests": {"perft_1_8": [7,49,302,1469,7361,36768,179740,845931], "odds_perft": "pass", "appendix_b": "pass",
            "eval_checks": "pass", "search_checks": "pass", "replay_check_plies": 0, "hashseed_bench": "identical"},
  "speed": {"cpu": "", "refbench_T_s": 0.0, "N": 0, "N_ref": 0, "G": 0, "HI": 0, "LO": 0},
  "trials": [{"instance": 0, "elo": 0, "w": 0, "d": 0, "l": 0, "levels": {"nodes-125k": "W-D-L"},
              "think_total_ms": 0, "think_max_ms": 0, "replay": "matched"}],
  "mean_elo": 0, "min_elo": 0, "interval_90": [0, 0],
  "house_matches": [{"level": "nodes-32k+1", "games": 96, "score": 0.0}],
  "tuning": [{"id": "S1", "games": 312, "score": 0.0, "accepted": false}],
  "final_constants": {"MAN": 100, "KING": 140, "MOB_W": 2, "DC_W": 12, "TRADE_DIV": 32, "C40": 60, "DR_full": -25},
  "bundle_dry_run": "sessions found: …; packs: src/engine.py",
  "about": {"homepage": "", "topics": []},
  "deviations": [], "open_issues": []
}
```

---

## Appendix A: constants
```
MAN 100  KING 140  KC_W 6  KE_W 4  BRS_V 10  BRW_V 5  MOB_W 2  TRAP_W 10  DC_W 12  TRADE_DIV 32  C40 60
DR −25 at handicap [], 0 otherwise.  WIN 30000  INF 10**9  MAXD 40  TT_MAX 250000  TT off at gp ≥ 360
MAXPLIES = g["max_plies"] (400).  G = 6·N_ref  HI = N_ref  LO = max(300, N_ref//200)  divisor max(16, 48 − m)
allowance by opponent_rating: < 1000 → G//4, < 1200 → G//2, else G
```

## Appendix B: test positions (expected lists from the kit's referee)
| ID | Position | Pieces | Expected sorted `legal` / result |
|---|---|---|---|
| S | `bbbbbbbbbbbb........wwwwwwwwwwww b 0` | start | `a3b4 c3b4 c3d4 e3d4 e3f4 g3f4 g3h4` |
| A | `.....................b....ww.... b 0` | b d6; w e7 g7 | `["d6f8"]` (crowning ends the move) |
| B | `.........w...b.................. b 0` | b d4; w c3 | `["d4c5","d4e5"]` (no backward capture by a man) |
| B2 | same, `w 0` | White to move | `["c3b2","c3d2"]` |
| C | `.........B...w......ww.......... b 0` | B c3; w d4 b6 d6 | `["c3e5c7a5"]` |
| D | `.........b...w......ww.......... b 0` | b c3; w d4 b6 d6 | `["c3e5c7"]` |
| E | `........b.b.w.w.......w......... b 0` | b a3 e3; w b4 f4 f6 | `["a3c5","e3g5e7"]` (free choice) |
| G | `........b...bb......ww.......... b 0` | b a3 b4 d4; w b6 d6 | `["b4a5","b4c5","d4c5","d4e5"]`; THINK → `b4c5`, `WIN−3` |
| H | `B......................w.......W b 38` | B a1; w h6; W h8 | `["a1b2"]`; `S` at d ≥ 2 = draw score exactly |
| H2 | H with c = 0, gp = 399 | | `S` at d ≥ 1 = draw score exactly (cap) |

King and capture vectors: position, perft depths 1–5, env-order legal list.
```
b...b.Wbbb..b.b...ww.w..ww..ww.B w 5   2 6 32 153 1038        e5g3 g5e3
.W.........b...........bw.B...B. b 9   7 21 159 739 5379      g3f4 g3h4 h6g7 e7d8 e7d6 e7f6 f8g7
.....bb.Wbb...bbw.ww...www.w..ww b 4   2 8 18 67 319          f4d6b8 h4f6
.b..Wbb.b.....b.b..w..b.w...B.ww w 5   1 7 30 156 688         g5e3g1
.........WW..w........w..ww.w.B. w 5   12 13 69 130 1067      c3b4 c3b2 c3d2 e3f4 e3d2 e3f2 f6e5 f6g5 c7b6 c7d6 e7d6 b8a7
.bbbb..wb.b....w.b..w.w.w...wwww w 3   1 2 12 78 775          b6d4f2
bWbW.wb......b......www.ww..w..w b 2   1 1 3 3 4              e1c3
...W......W....ww...w......B.... b 4   4 36 81 715 2677       g7f8 g7h8 g7f6 g7h6
bbbb...b....b...b...B..bw..w..ww w 0   1 8 21 86 359          a7c5a3
bb.....bb...w.bw.....w...w..B.Bw b 3   1 4 23 73 468          a3c5e7
b..W...w.b................B....B b 5   8 8 63 315 2530        a1b2 c3b4 c3d4 e7d8 e7f8 e7d6 e7f6 h8g7
b...b....b.w.b..w..w..B....b.... b 1   1 1 1 0 0              f6h4f2
```

## Appendix C: Elo intuition (computed with the kit scorer's own `ratingOf`)
| 24-game record | Elo | SE |
|---|---|---|
| 24 draws vs nodes-125k | 1385 | 58 |
| 24 draws vs nodes-32k+1 | 1586 | 58 |
| 12W 10D 2L vs nodes-125k | 1584 | 68 |
| 8 vs n125k (4W 4D) + 16 vs n32k+1 (2W 10D 4L) | 1557 | 65 |
| 12 vs n125k (6W 6D) + 12 vs n32k+1 (12D) | 1596 | 62 |
| 8 vs n125k (5W 3D) + 16 vs n32k+1 (4W 9D 3L) | 1636 | 67 |
| 6 vs n125k (4W 2D) + 12 vs n32k+1 (4W 6D 2L) + 6 vs n125k+1 (1W 3D 2L) | 1661 | 68 |
| 24 vs n32k+1: 5W 12D 7L | 1547 | 67 |
| 24 vs nodes-125k: 8W 8D 8L | 1385 | 71 |
| 24 vs nodes-32k: 12W 8D 4L | 1456 | 70 |

**Reading this:**
- 1,550 needs roughly "never lose to nodes-125k at full material, and draw most games a man down against nodes-32k".
- By the calibration data (§1.5), the house itself needs about 8M nodes to score 46% a man down against nodes-32k.
- The levers in this plan are the 40-ply draw handling (`DR = 0`, `C40`, `DCT`), defence (back rank, trade term) and
  search efficiency. Report what they actually achieve.

## Appendix D: kit facts index
- Env: `program/env/server.mjs`.
  - rules: lines 46–369 (`legalMoves` 212, `Game.end` 361);
  - ACF deck and ballots: 370–541;
  - house engine: 543–1088 (eval 706–734, `negamax` 970, `root` 1043);
  - ladder levels and odds: 1089–1142;
  - Elo model and schedule: 1143–1496;
  - start positions: 1497–1526;
  - trial spec: 1527–1644;
  - Gauntlet: 1830–2058 (`overTime` 1918, `view` 1928, `done` 1963, routes 1988–2034);
  - server: 2059–2160.
- Scorer: `program/scorer/score.mjs` (`scoreAt` 982, `estimate` 1022, `ratingOf` 1040, prior 1402–1405,
  `scoreTrial` 1482).
- Instances: `practice/trial-<t>/input/env/gauntlet.json` (env) and `…/reference/gauntlet.json` (scorer:
  `elo_floor 0`, `elo_prior_draws 2`, `elo_prior_games 312`); `rules/instance.yaml` (7 practice, 7 scored).
- Calibration: `program/generator/calibration.json`: 19,236 games with ballot, result, reason and plies.
- CLI: `cli/makefun.mjs`. Run `node cli/makefun.mjs --help`, then read the `compress`, `grade-local`, `check`, `bundle`
  and `submit` sections.
