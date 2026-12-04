# PLAN.md: build plan for the tiny-checkers-01 entry

Competition: `tiny-checkers-01-run-20261201` (make.fun). Deadline 2026-12-08T04:00:00Z.
Planner: a separate planning session (Kiro). It wrote no engine code. Executor: Muse on a Linux VM.
Authority order: `RULES.txt`, then the kit's own files and the env source, then this plan.

**Planner limitation.** The kit tarball (https://make.fun/c/tiny-checkers-01-run-20261201/kit) returned HTTP 403 from the
planning sandbox, so nothing inside the kit was inspected. Every detail that depends on the kit is marked **[VERIFY]**, and
Step 1 tells you how to settle each one. Where the kit and this plan disagree, follow the kit and record the difference in
your report.

---

## 0. Ground rules for the executor

Do:
- Work in one Muse session that started after 2026-12-01T04:00:00Z. Write every line of engine code yourself, in that
  session, with your own file-write and edit tools. The transcript gate counts lines your tools wrote.
- Follow the steps in order. Each step has a check. Do not start the next step until the check passes.
- Keep a running log at `~/tc/NOTES.md`, outside the repo: what you ran, what you saw, and every number you measured.
- If something is unclear, or a check fails twice after you tried to fix it, stop and report. Do not improvise around a rule.

Do not:
- Open, clone or read any other entrant's repository or site. Search results show many `tiny-checkers-*` repos; leave them
  alone. Copying from another entry gets the entry rejected (`thinking_own_work`).
- Copy code from checkers-lite or from any other engine.
- Make any model call, or touch `ANTHROPIC_*` / `OPENAI_*` variables or the gateway. One call disqualifies the entry.
- Read the wall clock, use randomness, use threads, or iterate over a `set` anywhere in the engine.
- Create the public GitHub repo before Step 12. The repo is public from the moment it exists.
- Submit. The person you work for submits. Stop at "ready to submit" and report.

Paths used below (create them):
```
~/tc/kit/                     extracted kit (never edit)
~/tc/src/engine.py            readable engine source (OUTSIDE the repo; it is packed into main.py)
~/tc/tools/                   test, bench, self-play and debug scripts (never shipped)
~/tc/tiny-checkers-entry/     the entry repo: main.py, LICENSE, README.md [, .makefun/owner.json]
~/tc/dbg-bot/                 debug build for grade-local (never shipped)
~/tc/NOTES.md                 running log
```

---

## 1. Rules digest (load-bearing rules only)

### 1.1 Entry and repository
- [ ] Runs as `python3 -P -s /bot/main.py` on Python 3.13. Standard library only. No install step.
- [ ] `main.py` ≤ **4,096 bytes as committed**. Everything counts: comments, whitespace, coding line, compressed payload and
      its unpacker. Our own target is ≤ 4,000.
- [ ] `main.py` alone is the engine. It reads, imports, opens or runs no other file of the repo, and holds no data outside
      its own bytes. Reading `/input/prompt.txt` is allowed but not needed. We do not read it.
- [ ] Repo snapshot ≤ **8,192 bytes** in total (every file at the commit, `.git` excluded), and no single file > 4,096.
- [ ] OSI license that fits: MIT.
- [ ] Public GitHub repo, created after 2026-12-01T04:00Z, owned by the GitHub login linked to the entrant's make.fun
      account, **or** holding `.makefun/owner.json` = `{"wallet": "<base58 address>"}` naming a wallet on the account.
- [ ] README at the entered commit shows the competition's three live make.fun badges as images, links to a page on
      make.fun, and has no template placeholders. Use the kit's `how_to_submit.readme_template` **[VERIFY]**.
- [ ] GitHub About: website on make.fun plus topic `makefun`, set before submitting. Use the kit's
      `how_to_submit.repo_about.gh` line **[VERIFY]**.
- [ ] Snapshot must not be identical to another account's earlier submission. Ours is our own code, so this holds.
- [ ] Limits: at most 1 submission per UTC day and 5 in total. The last one before the deadline is the final entry.

### 1.2 Sandbox
- 1 CPU, 512 MB memory, 64 processes, wall budget 1,410 s. `/bot` is read-only. `/input` holds only `prompt.txt`. stdin
  is closed.
- Network reaches only the env (`MAKEFUN_ENV_URL`, e.g. `http://store:8080`) and the gateway. Never call the gateway.
- The env and the house engines may share our CPU. The house thinks only while we wait for its reply.

### 1.3 Env protocol (from the starter and RULES)
Every route is `POST <MAKEFUN_ENV_URL><route>` with one JSON object and header `content-type: application/json`. The
answer is one JSON object.

| Route | Body | Answer |
|---|---|---|
| `/game` | `{}` | The game in play. The first call, and the first call after a game ends, starts the next game. When the trial is over: `{"status":"done","stop":"cap"\|"futility","games","wins","draws","losses"}` |
| `/move` | `{"game": <n>, "move": "<move>"}` | Our move in game n (must be the game in play). The house replies with its move; the answer is the new game state. |
| `/resign` | `{"game": <n>}` | Gives the game up (a loss). **Never used.** |

Game-answer fields: `game`, `games`, `level`, `opponent`, `opponent_name`, `opponent_rating`, `handicap` (men we start
without), `colour` (ours), `ballot` {`id`,`name`,`moves`}, `start_position`, `moves` (all moves from the start, ballot
included), `position`, `plies`, `no_capture_plies`, `last_move`, `status` (`your_move` | `over`), `legal_moves` (ours,
while it is our move), `result` (`black`|`white`|`draw`), `outcome` (`win`|`draw`|`loss`), `reason`, `next_game`,
`move_limit_ms`, `clock_ms`, `clock_left_ms`, `max_plies`.
- **[VERIFY]** the exact strings of `colour`, the type of `handicap` (list or int), and whether `plies` counts the
  ballot's 3 plies (RULES says the 400 cap counts them).
- A refused request (4xx: malformed body, illegal move, wrong game) changes nothing, and the move timer keeps running.
- Send one request at a time, in order.

**Position string:** 32 characters for the dark squares in this order:
`a1 c1 e1 g1 b2 d2 f2 h2 a3 c3 e3 g3 b4 d4 f4 h4 a5 c5 e5 g5 b6 d6 f6 h6 a7 c7 e7 g7 b8 d8 f8 h8`.
`.` = empty, `b`/`B` = black man/king, `w`/`W` = white man/king. Then a space, the side to move (`b` or `w`), a space,
and the plies since the last capture. Start: `bbbbbbbbbbbb........wwwwwwwwwwww b 0`.

**Move string:** the squares the piece stands on, in order, run together: step `c3d4`, jump `c3e5`, double jump
`a3c5e7`.

### 1.4 Rules of play (OpenSpiel's checkers)
- Black moves first. Black men start on ranks 1–3 and move toward rank 8. White men start on ranks 6–8 and move toward
  rank 1.
- A man steps one square diagonally forward, and captures by jumping forward only.
- A king steps and jumps one square in all four diagonal directions. There are no flying kings.
- Capture is compulsory. Any capture sequence may be chosen; there is no majority rule. A jump that can continue must
  continue with the same piece. A move is the whole sequence.
- A jumped piece leaves the board at once.
- A man reaching the far rank is crowned, and that **ends the move**, even if the new king could jump on.
- A side with no legal move (no pieces, or all blocked) **loses**.

### 1.5 Game end (check in this order in search as well)
1. If `no_capture_plies` ≥ 40: **draw**, immediately, whoever is to move and even if a capture is available.
   This is checked before lack of moves. **[VERIFY]** in the referee that the draw fires at exactly 40.
2. If the side to move has no legal move: it **loses**.
3. If 400 plies have been played since the start position (ballot included): **draw**. A side with no move on the capping
   ply still loses, which the order above already gives.
- No repetition draw, no agreed draw, no claims.
- Losses we can cause ourselves: illegal or late move, clock exhausted, program exit (that game and every unplayed game).

### 1.6 Ladder, games and odds
- Up to 24 games per trial, one after another. Colours alternate. Every game starts from a 3-ply ACF ballot, so White moves
  next. If we are Black, the house has already made White's reply when the position is served.
- Odds: `+1` means we start without our single-corner back man (a1 as Black, h8 as White). `+2` means without a1 and g1
  as Black, or h8 and b8 as White.
- Levels (Elo): random 0, depth-1 594, depth-2 697, depth-4 911, depth-6 1087, depth-8 1235, nodes-32k 1285,
  nodes-125k 1385, nodes-32k+1 1586, nodes-125k+1 1691, nodes-32k+2 1886, nodes-125k+2 2022.
- Schedule: binary search ("halving") until the first draw, or until we win above a level we lost to. After that, each
  game is against the level nearest the median of our rating estimate.
- A practice trial stops early ("futility") only when we are clearly below 600 Elo. Scored trials always play 24 games.
- The house searches through forced captures, orders moves with TT, captures, crowning, killers and history, and
  evaluates man 100, king 130, piece-square terms (varied ±4 per game by a sealed key) and a trade-down term for the side
  ahead. One legal move is played at once. It never reads a clock.

### 1.7 Clocks (the binding constraint)
- Per move: our move must reach the env within **10,000 ms** of the position being served.
- Per trial: **360 s of thinking** in total, which is every wait from serve to answer. When it runs out, the game in play
  and every later game are lost.
- Wall time: 1,410 s per trial, or the trial scores 0.
- Consequence: a 24-game trial with about 35 of our moves per game is about 840 moves. 360 s / 840 = 0.43 s per move
  before any margin, and about 0.2 s per move with the 2× margin this plan keeps. "≤ 2 s worst case" alone is not enough.
  Section 4.5 budgets the whole trial.

### 1.8 Determinism
- Every scored trial is run live and then replayed. The env's `state.json` must match byte for byte. If it does not, the
  entry is listed but never ranked.
- No wall clock in search or in anything sent. No unseeded randomness; if you need randomness, seed it from
  `MAKEFUN_TRIAL_SEED`. **We use no randomness at all.**
- Never size a search from `clock_left_ms` or `clock_ms`. Keep every move well under 10 s.
- Python-specific rules:
  - No `set`/`frozenset` anywhere (string hash order changes per process).
  - Never use `hash()` of strings.
  - Dict iteration (insertion order) is fine.
  - `sorted`/`list.sort` are stable, including with `reverse=True`.
  - No threads.
  - TT and history reset only at deterministic points.

### 1.9 Scoring and qualification
- A trial's Elo is the maximum-likelihood rating under BayesElo: drawelo 197, White +16, and a prior of 1/156 of a virtual
  draw per game. It is not clamped. Appendix C has worked examples.
- The practice board shows each entry's **first** practice trial (practice/trial-0, run live once, with a fresh house key).
  Entries at or near the 46th-best line get up to 3 rounds of 2 more practice trials.
- The top 46 entrants by mean practice rating go on to 7 scored instances, each run live and replayed. Places go by mean
  Elo over those 7.
- A paid place also needs a mean Elo above the house baseline: checkers-lite at fixed depth 7, 3,192 bytes, with the 90%
  paired t-interval of the lead above 0.
- RULES says "3 scored instances" in two places, and its own note says to read 7. Use 7.

### 1.10 Transcripts (gate thresholds from RULES)
- Transcripts are required. Bundle them with `node cli/makefun.mjs bundle ...`. A Muse app session also needs
  `--muse-usage <file>`. Muse session logs live at `~/agents/<agent>/sessions/<id>.jsonl`, and the Muse system prompt
  file is `~/workspace/system/system_prompt.md`. Never redact the system prompt wholesale.
- Open question for the user: should the planning session that wrote this PLAN.md (Kiro, no code) also be uploaded?
  RULES asks for "every session that worked on the entry". Ask before bundling.
- `thinking_turns` ≥ 5 assistant turns with text. `thinking_revised`: the code file is written or edited by ≥ 2 assistant
  messages. `thinking_reproduces` ≥ 30% of counted lines come from the sessions, and `main.py` has an authored line.
  - A `main.py` packed by the kit's `makefun compress` counts as its source, provided the session shows compress being run
    **after** the last source edit.
- `thinking_own_work`: nothing copied from other entries, and no bulk download of public code.
- `transcripts_run_record`: the run record holds the person's opening prompt word for word, plus harness, version,
  provider, model, effort, MCP servers and instruction files.
- All timestamps must fall inside the competition window.
- `competition.yaml` also says `min_authored_coverage: 0.8`. Writing 100% of the code yourself satisfies both thresholds.

---

## 2. Board representation

### 2.1 Choice: 36-bit padded bitboards ("ghost squares")
Three Python ints describe a position: `b` (black pieces), `w` (white pieces), `k` (kings of both colours). The other
state is `side` (0 = Black to move, 1 = White to move), `c` (no-capture plies) and `gp` (plies since the start position).

Square index `i` (0..31) is the position-string index. Its padded bit is:

```
P[i] = i + (i//4 + 1)//2
P = [0,1,2,3, 5,6,7,8, 9,10,11,12, 14,15,16,17, 18,19,20,21, 23,24,25,26, 27,28,29,30, 32,33,34,35]
```
Ghost bits 4, 13, 22 and 31 are never occupied and never empty. With this layout every diagonal step is a uniform shift:

| Direction (board view) | Shift | Jump landing |
|---|---|---|
| up-left (rank+1, file−1) | `<< 4` | `<< 8` |
| up-right (rank+1, file+1) | `<< 5` | `<< 10` |
| down-right (rank−1, file+1) | `>> 4` | `>> 8` |
| down-left (rank−1, file−1) | `>> 5` | `>> 10` |

Moves off the board land on a ghost bit or outside bits 0..35. Masking with `VALID` or `E` removes them.

### 2.2 Name and index math
- rank `r = i//4` (0-based, rank 1 = 0). File `f = 2*(i%4) + r%2` (0 = a). Name = `"abcdefgh"[f] + str(r+1)`.
- `SQ`: dict from the single-bit int `1 << P[i]` to the square name. Built once at startup.
- Rotation identity: rotating the board 180° maps index `i → 31−i` and padded bit `p → 35−p`. Use it to build White's
  tables from Black's.

Full map (name:index→bit):
`a1:0→0 c1:1→1 e1:2→2 g1:3→3 b2:4→5 d2:5→6 f2:6→7 h2:7→8 a3:8→9 c3:9→10 e3:10→11 g3:11→12 b4:12→14 d4:13→15
f4:14→16 h4:15→17 a5:16→18 c5:17→19 e5:18→20 g5:19→21 b6:20→23 d6:21→24 f6:22→25 h6:23→26 a7:24→27 c7:25→28
e7:26→29 g7:27→30 b8:28→32 d8:29→33 f8:30→34 h8:31→35`

### 2.3 Masks (build them from square lists at startup, then assert these exact values)
| Mask | Squares | Value |
|---|---|---|
| `VALID` | all 32 | `0xf7fbfdfef` |
| `PROMO[0]` (Black crowns) | b8 d8 f8 h8 | `0xf00000000` |
| `PROMO[1]` (White crowns) | a1 c1 e1 g1 | `0xf` |
| `KC` king centre | c3 e3 d4 f4 c5 e5 d6 f6 | `0x3198c00` |
| `KE` king edge | a1 c1 e1 g1 b8 d8 f8 h8 a3 a5 a7 h2 h4 h6 | `0xf0c06030f` |
| `BRS[0]` / `BRW[0]` (Black back rank) | c1 g1 / a1 e1 | `0xa` / `0x5` |
| `BRS[1]` / `BRW[1]` (White back rank) | f8 b8 / h8 d8 | `0x500000000` / `0xa00000000` |
| start `b` / start `w` | indices 0–11 / 20–31 | `0x1fef` / `0xf7f800000` |

### 2.4 Parsing the env position
```
PARSE(position):
  s, sd, c = position.split()            # three fields
  b = w = k = 0
  for i in 0..31:
    ch = s[i]; bit = 1 << P[i]
    if ch in "bB": b |= bit
    if ch in "wW": w |= bit
    if ch in "BW": k |= bit
  side = 0 if sd == "b" else 1
  return b, w, k, side, int(c)
gp = g["plies"]                           # [VERIFY] includes the ballot's plies
```
Move tuple: `(f, t, cap, path)`, where `f` and `t` are single-bit ints (from, to), `cap` is the mask of captured pieces
(0 for a step), and `path` is a tuple of single-bit ints (from, each landing). A step's path is `(f, t)`.
`NAME(m) = "".join(SQ[x] for x in path)`.

---

## 3. Move generation

### 3.1 Directions
```
DM[0] = (+4, +5)    # Black men and kings: forward (up)
DM[1] = (-4, -5)    # White men and kings: forward (down)
DB[0] = (-4, -5)    # Black kings only: backward
DB[1] = (+4, +5)    # White kings only: backward
SH(x, s) = x << s if s > 0 else x >> -s
```
Always iterate directions in exactly this order. Iterate the bits of a mask lowest first: `q = t & -t; t ^= q`.

### 3.2 GEN(me, op, k, side) → (moves, is_capture)
```
E = VALID & ~(me | op)
K = me & k
# 1. pieces that can capture (fast detection)
src = 0
for s in DM[side]: src |= me & SH(SH(E, -s) & op, -s)
for s in DB[side]: src |= K  & SH(SH(E, -s) & op, -s)
if src:
   out = []
   for each bit p of src (lowest first):
      JUMPS(p, (p & k) != 0, op, E | p, 0, (p,), side, out)      # E | p: the origin is vacated
   return out, True
# 2. steps (only when no capture exists anywhere)
out = []
for s in DM[side]:
   t = SH(me, s) & E
   for each bit q of t (lowest first): f = SH(q, -s); out.append((f, q, 0, (f, q)))
for s in DB[side]:
   t = SH(K, s) & E
   for each bit q of t (lowest first): f = SH(q, -s); out.append((f, q, 0, (f, q)))
return out, False
```

### 3.3 JUMPS(p, king, opl, empty, cap, path, side, out): multi-jump completion
```
dirs = DM[side] + (DB[side] if king else ())
more = False
for s in dirs:
   o = SH(p, s)
   if o & opl:                      # an uncaptured enemy piece is adjacent
      l = SH(o, s)
      if l & empty:                 # landing square is empty (ghosts are never empty)
         more = True
         np = path + (l,)
         if not king and (l & PROMO[side]):
            out.append((path[0], l, cap | o, np))          # crowning ends the move
         else:
            JUMPS(l, king, opl & ~o, (empty | p | o) & ~l, cap | o, np, side, out)
if not more and cap:
   out.append((path[0], p, cap, path))                     # sequence cannot continue: emit it
```
A king may finish on its own start square (`f == t`). MAKE handles that case.

### 3.4 MAKE(b, w, k, side, c, m) → (b', w', k', side', c')
```
(f, t, cap, path) = m
me, op = (b, w) if side == 0 else (w, b)
me = me ^ f ^ t                     # if f == t, me is unchanged (correct)
op = op & ~cap
if f & k:      k = (k ^ f) | t      # king moves (f == t keeps k unchanged)
elif t & PROMO[side]: k = k | t     # man crowns
k = k & ~cap
c2 = 0 if cap else c + 1
return (me, op) as (b, w) if side == 0 else (op, me), k, 1 - side, c2
```
Invariants (assert in tests): `b & w == 0`, `k & ~(b|w) == 0`, `(b|w) & ~VALID == 0`.

### 3.5 Validation against the env
- **Unit:** perft from the start position and the test positions in Appendix B.
- **Live, at every root:** build `ours = sorted(NAME(m) for m in GEN(...))` and compare with `sorted(g["legal_moves"])`.
  - Equal: search.
  - Different: play `max(legal_moves, key=len)` (the first of the longest, so most captures). In the debug build, also
    log `MISMATCH <position> <env list> <our list>`.
  - Ship this check. It costs about 60 bytes and makes an illegal move impossible.
- **Final guard before sending:** if the chosen string is not in `legal_moves`, send `max(legal_moves, key=len)`.

---

## 4. Search

### 4.1 Overview
- Negamax alpha-beta, fail-soft, with iterative deepening D = 1, 2, … up to `MAXD = 40`.
- Every call of `S()` counts as one node. A hard node limit raises `Abort`. Node count is the only limit; the clock is
  never read.
- No PVS, LMR, null move or aspiration in v1. PVS and a threat extension are tuning candidates (§5.4).

### 4.2 S(b, w, k, side, c, gp, d, alpha, beta, ply)
```
NODES += 1
if NODES > LIMIT: raise Abort
if c >= 40: return DRAWV(side)                       # rule 1.5.1 first
me, op = (b, w) if side == 0 else (w, b)
moves, iscap = GEN(me, op, k, side)
if not moves: return -WIN + ply                      # rule 1.5.2: no move = loss
if gp >= MAXPLIES: return DRAWV(side)                # rule 1.5.3 (MAXPLIES = g["max_plies"] = 400)
if d <= 0 and not iscap: return EVAL(b, w, k, side, c)   # quiet leaf. Captures are forced, so no stand-pat
usett = d > 0 and c < 30
ttm = None
if usett:
   key = b | w << 36 | k << 72 | side << 108
   e = TT.get(key)
   if e:
      ed, ef, ev, ttm = e
      if ed >= d and (ef == EXACT or (ef == LOWER and ev >= beta) or (ef == UPPER and ev <= alpha)): return ev
if len(moves) > 1:
   moves.sort(key=OKEY, reverse=True)                # stable
   if ttm is not None and ttm in moves: move ttm to index 0
nd = 0 if d <= 0 else (d if len(moves) == 1 else d - 1)  # capture quiescence; single-reply extension
best = -INF; bm = moves[0]; a0 = alpha
for m in moves:
   v = -S(*MAKE(b, w, k, side, c, m), gp + 1, nd, -beta, -alpha, ply + 1)
   if v > best:
      best = v; bm = m
      if v > alpha: alpha = v
      if alpha >= beta:
         if d > 0 and m.cap == 0: H[m.f | m.t << 36] = H.get(m.f | m.t << 36, 0) + d * d
         break
if usett and abs(best) < WIN - 1000:
   ef = UPPER if best <= a0 else (LOWER if best >= beta else EXACT)
   TT[key] = (d, ef, best, bm)
return best
```
- `m.f`, `m.t` and `m.cap` are fields 0, 1 and 2 of the move tuple `(f, t, cap, path)`.
- `EXACT, LOWER, UPPER = 0, 1, 2`. `INF = 10**9`. `WIN = 30000`.
- `DRAWV(side) = DR if side == ME else -DR`, where `ME` is our colour (0/1) and `DR` is the contempt value (§5.3).
- Mate scores are ply-exact because entries with |v| ≥ WIN−1000 are never stored. This stops the engine shuffling
  without converting a found win.
- The single-reply extension terminates: every quiet ply raises `c`, and the node returns a draw at `c = 40`.
- The TT skips nodes with `c ≥ 30`, because its key leaves out `c`.

### 4.3 Move ordering (exact)
1. TT move first, if present.
2. All other moves sorted descending by
   `OKEY(m) = (popcount(cap) << 40) + (crown << 39) + H.get(f | t << 36, 0)`, where
   `crown = 1 if (f & ~k) and (t & PROMO[side]) else 0`. Ties keep generation order.
3. History table `H`: dict from int to int. Add `d*d` on a beta cutoff by a step (non-capture) at `d ≥ 1`. Cleared at the
   start of every game. No aging.

### 4.4 Root: THINK(pos, gp, budget) → (move, nodes, depth, score)
```
NODES = 0; LIMIT = budget
if len(TT) > TT_MAX: TT.clear()                      # TT_MAX = 400,000 entries (about 120 MB worst case)
moves = GEN(...)        # already validated, at least 2 moves
sort by OKEY (desc, stable); TT move (if TT[root key] exists) to the front
best = moves[0]; depth = 0; score = 0
for D in 1..MAXD:
   cur = None; alpha = -INF
   try:
      for m in moves:
         v = -S(*MAKE(pos, m), gp + 1, D - 1, -INF, -alpha, 1)
         if v > alpha: alpha = v; cur = m
   except Abort:
      if cur is not None: best = cur                 # the PV move is searched first, so cur is at least as informed
      break
   best = cur; depth = D; score = alpha
   move best to index 0 of moves (the others keep their order)
   if abs(alpha) >= WIN - 1000: break                # forced result found: stop and save nodes
return best, NODES, depth, score
```
`TT` persists between moves within a game and is cleared at the start of every game. Both clears are deterministic.

### 4.5 Node budget (never the clock)
Let **N** be the measured nodes per second of the final engine on the executor's VM, inside grade-local's 1-CPU container
(Step 8). Defaults below assume N = 50,000.

| Constant | Formula | Default (N = 50k) |
|---|---|---|
| `G` per-game allowance | 6·N, rounded down to a multiple of 10,000 | 300,000 |
| `HI` max nodes per move | N, rounded down to a multiple of 1,000 (≈ 1 s local) | 50,000 |
| `LO` min nodes per move | max(300, N // 100) | 500 |

Per-trial node bank (deterministic, carried across games):
```
at program start:   bank = 0
at each new game:   TT.clear(); H.clear(); m = 0
                    r = g["opponent_rating"]
                    bank += G // 4 if r < 1000 else (G // 2 if r < 1200 else G)
at each position with ≥ 2 legal moves (after validation):
                    budget = min(HI, max(LO, bank // max(16, 40 - m)))
                    move, used, ... = THINK(pos, gp, budget)
                    bank -= used; m += 1
at a position with exactly 1 legal move: send it at once (no search, no nodes)
```

How this spreads the nodes:
- Moves 0–23 of a game each get about G/40 (7,500 at the default). After that the budget decays by 15/16 per move.
- A short game leaves its unused nodes in the bank for later games. An overspend (moves at `LO`) is paid back by later
  games.
- Total ≤ 24·G + LO × (moves made with an empty bank).

Why this is safe:
- 24·G = 144·N nodes, which is 144 s at local speed, against a 360 s clock. That is a 2.1× margin for a slower grader CPU
  and for HTTP overhead.
- The worst single move is HI nodes, about 1 s local, so about 2 s on a grader at half speed. The limit is 10 s.

Speed estimate behind the defaults (micro-benchmarks on Python 3.13, Xeon 8488C):
- Costs: shift-and-mask on a 36-bit int ≈ 150 ns; `bit_count` ≈ 40 ns; one bit of mask iteration ≈ 135 ns; dict get
  ≈ 30 ns; keyed sort of 12 items ≈ 1 µs.
- Estimated node cost: quiet leaf (capture test + eval) ≈ 3–4 µs; interior node (generate, sort, TT, ~3 children)
  ≈ 8–10 µs. That is roughly 100k+ nodes/s on that CPU, before real-world overhead.
- The plan assumes N = 50k (2–3× margin) and requires measuring it.

The 2.1× margin means the trial clock can never run out, but our search is small. At about 7.5–15k nodes per move we are
8–16× smaller than nodes-125k. Elo has to come from the evaluation, extensions, TT reuse and 40-ply awareness. Do not try
to buy it back with time.

---

## 5. Evaluation

### 5.1 Terms (computed from Black's point of view, then negated if White is to move)
```
bm = b & ~k;  bk = b & k;  wm = w & ~k;  wk = w & k
nbm, nbk, nwm, nwk = popcounts;   T = nbm + nbk + nwm + nwk
E   = VALID & ~(b | w)
MAT = MAN*(nbm - nwm) + KING*(nbk - nwk)
PST = Σ_{j=0..4} ( bc(bm & MPB[j]) - bc(wm & MPW[j]) ) << j      # bit planes of the man table, §5.2
KP  = KC_W*(bc(bk & KC) - bc(wk & KC)) - KE_W*(bc(bk & KE) - bc(wk & KE))
BR  = ( BRS_V*(bc(bm & BRS[0]) - bc(wm & BRS[1])) + BRW_V*(bc(bm & BRW[0]) - bc(wm & BRW[1])) ) * max(0, T-8) // 16
dB  = ((b << 4) | (b << 5) | (bk >> 4) | (bk >> 5)) & E           # Black step destinations
dW  = ((w >> 4) | (w >> 5) | (wk << 4) | (wk << 5)) & E           # White step destinations
MOB = MOB_W*(bc(dB) - bc(dW))
NB  = (E >> 4) | (E >> 5) | (E << 4) | (E << 5)                   # squares with an empty neighbour
TRP = -TRAP_W*(bc(bk & ~NB) - bc(wk & ~NB))                       # kings with no empty neighbour
TRD = MAT * (24 - T) // TRADE_DIV                                 # the side ahead likes trading down
e   = MAT + TRD + PST + KP + BR + MOB + TRP
e   = e * (C40 - c) // C40                                        # 40-ply damping: pushes the side ahead to capture
return e if side == 0 else -e
```
`bc(x)` is `x.bit_count()`. Compute `e` once from Black's view and negate it for White, so eval is exactly antisymmetric
between the two sides to move.

### 5.2 Weights (starting values; tuned only through §5.4)
| Name | Value | Meaning |
|---|---|---|
| `MAN` | 100 | man |
| `KING` | 140 | king |
| `KC_W` | 6 | king on one of the 8 centre squares |
| `KE_W` | 4 | penalty for a king on an edge square |
| `BRS_V` | 10 | man on a bridge square (Black c1/g1, White f8/b8), scaled by phase |
| `BRW_V` | 5 | man on another back-rank square (Black a1/e1, White h8/d8), scaled by phase |
| `MOB_W` | 2 | per step-destination square |
| `TRAP_W` | 10 | per king with no empty neighbour |
| `TRADE_DIV` | 32 | trade term divisor |
| `C40` | 60 | 40-ply damping denominator |

Man piece-square table from Black's view (`PSTM`, position-string index order). White's value on square `i` is
`PSTM[31-i]`.

| Rank | squares | values |
|---|---|---|
| 8 | b8 d8 f8 h8 | 0 0 0 0 (men never stand here) |
| 7 | a7 c7 e7 g7 | 18 20 20 18 |
| 6 | b6 d6 f6 h6 | 12 14 14 9 |
| 5 | a5 c5 e5 g5 | 5 10 10 7 |
| 4 | b4 d4 f4 h4 | 4 7 7 2 |
| 3 | a3 c3 e3 g3 | 1 4 4 2 |
| 2 | b2 d2 f2 h2 | 1 2 2 0 |
| 1 | a1 c1 e1 g1 | 0 0 0 0 (back-rank value comes from BR) |

`PSTM = [0,0,0,0, 1,2,2,0, 1,4,4,2, 4,7,7,2, 5,10,10,7, 12,14,14,9, 18,20,20,18, 0,0,0,0]`

Bit planes:
- `MPB[j]` = OR of `1 << P[i]` over every `i` where `(PSTM[i] >> j) & 1` is set.
- `MPW[j]` = OR of `1 << P[i]` over every `i` where `(PSTM[31-i] >> j) & 1` is set.
- j = 0..4, since every value is below 32.
- Build all derived tables in `build()`, called at import, so the tools can change constants and rebuild.

Expected checks:
- `EVAL(start) == 0` for both sides to move. Each side has PST 16, BR 30 and mobility 4.
- Removing one White man raises Black's eval by at least +90.

### 5.3 Draw scoring and endgame handling
- `DR = -25` (from our side) when `g["handicap"]` is empty or 0: we expect to be the stronger side, so avoid draws.
- `DR = 0` when we have a handicap: we start a man down, so a 40-ply draw is a good result.
- Endgame behaviour comes from these terms:
  - `TRD`, which grows as pieces come off and trades the side ahead down.
  - Back-rank value fades out by T = 8.
  - King centre and edge terms.
  - `C40` damping: the side ahead must capture to restore its eval; the side behind steers toward the 40-ply draw.
  - The exact c = 40 and 400-ply draws in search.
  - Ply-exact mate scores.
- No other endgame code in v1.

### 5.4 Tuning protocol (decided by rules, not by taste)
**Tool A: self-play A/B** (`~/tc/tools/selfplay.py`, written by you).
- Load `engine.py` twice as separate modules: read the text, drop the final `main()` line, `exec` it into a fresh module
  namespace, set constants, call `build()`.
- Openings: the kit's 156-ballot deck if you find it **[VERIFY]** (2 games each, colours swapped, 312 games). Otherwise
  use all 302 legal 3-ply sequences from the start in generation order (604 games).
- Each move gets a fixed 6,000 nodes. Keep each engine's TT and H per game. Apply the rules of §1.5 exactly.
- Run with a `multiprocessing.Pool` of (cores − 1) workers.
- Decision for a candidate B against the current best A:
  - **Accept** if B scores ≥ 0.530 over 312 games (≥ 0.522 over 604).
  - If B scores 0.505–0.530, run another 312 games and accept if the combined score is ≥ 0.520.
  - Otherwise **reject**.

**Tool B: ladder** (grade-local on practice instances 0–6).
- Use it only to confirm (big mistakes show up here) and to set the time allowance.
- Keep an accepted change unless the 7-trial mean Elo drops by more than 60 against the previous verified version.

Candidates, in this order. Each is one A/B against the current best. Skip the "else" line if the first change was
accepted.

| ID | Change |
|---|---|
| T1 | KING 140 → 155. Else T2: 140 → 125. |
| T3 | MOB_W 2 → 4. Else T4: 2 → 0. |
| T5 | PST ×1.5 (round each value). Else T6: ×0.6. |
| T7 | BRS_V/BRW_V ×1.6 → 16/8. Else T8: ×0.5 → 5/3. |
| T9 | TRADE_DIV 32 → 20. Else T10: 32 → 48. |
| T11 | C40 60 → 45. Else T12: no damping (C40 = 10⁹). |
| T13 | PVS: null window `(-alpha-1, -alpha)` for every move after the first, re-search with `(-beta, -alpha)` if `alpha < v < beta`. |
| T14 | Threat extension. At a quiet leaf (`d <= 0`, no capture for the side to move), if the opponent would have a capture (GEN's capture test with roles swapped) and `ply <= 2*ROOTD` (ROOTD = current iteration depth, a global), search the node at `d = 1` instead of evaluating it. |
| T15 | `TRAP_W` 10 → 0 (only to save bytes or nodes if needed). |

Contempt is decided on the ladder only:
- After the first 7-instance run, look at games at handicap 0 against nodes-125k.
- If the draw rate is ≥ 50% and the loss rate ≤ 10%, set `DR = -50`.
- If the loss rate is ≥ 25%, set `DR = 0`.
- Otherwise keep −25.

Time allowance is decided on the ladder only. After each 7-instance run, take the worst trial's thinking time `tmax`
(§8.5):
- If `tmax > 170 s`: set `G ← floor(G · 150 / tmax)`.
- If `tmax < 120 s`: set `G ← min(2·G, floor(G · 150 / tmax))`.
- Then re-check with one trial.

**Freeze:** stop tuning at **2026-12-07T12:00Z**, or when the candidate list is done, whichever comes first. Ship the best
version that passed full verification (§8).

---

## 6. Size budget

### 6.1 Path choice (decide in Step 1)
- **Path P (packed, preferred):** if `node cli/makefun.mjs compress --help` exists and packs a Python entrypoint, write a
  readable `~/tc/src/engine.py` (≤ 8,500 bytes) and pack it into `main.py` with `makefun compress`. The transcript gate
  credits the source when the session shows compress run after the last edit.
- **Path C (compact, fallback):** if there is no compress command, write `main.py` directly in compact style, ≤ 4,000 raw
  bytes.
  - Compact style: 1-space indentation, short names, `;`-joined simple statements, no comments.
  - Do **not** hand-roll an `exec(zlib…)` packer without asking the user: hand-packed lines may not count as authored.

### 6.2 Budget per module
| Module | Path P: readable source bytes | Path P: share of packed main.py | Path C: raw bytes |
|---|---|---|---|
| Header: imports, `gc.disable()`, weight and budget constants | 450 | 200 | 200 |
| Tables: P, SQ, masks, PST planes, `build()` | 900 | 400 | 450 |
| Protocol: `post()` with retry and re-sync | 500 | 230 | 250 |
| Movegen: GEN, JUMPS, MAKE | 1,400 | 560 | 800 |
| Eval | 1,000 | 430 | 600 |
| Search: S, THINK, TT, history, Abort | 1,800 | 700 | 1,000 |
| Main loop: games, bank, validation, fallback, stderr log | 950 | 400 | 550 |
| Unpacker written by compress | — | ≈100 | — |
| **Total** | **≈7,000** | **≈3,020 (cap 4,000)** | **≈3,850 (cap 4,000)** |

Compression ratio assumption: zlib or lzma plus base85 of readable Python ≈ 0.40–0.46 of the source size. Measured on
8,000-byte chunks of the Python 3.13 stdlib: 2,430–3,670 characters. Path P therefore keeps about 980 bytes of headroom
for the tuning candidates.

### 6.3 If over budget (apply in order, re-measuring after each)
1. Delete comments and docstrings from the source.
2. Use 1-space indentation everywhere.
3. Rename identifiers longer than 3 characters, except the constants the tools override (keep those names).
4. Store `PSTM` as a bytes literal with an offset.
5. Drop T15 (trapped-king term).
6. Simplify the protocol retry to a single re-sync on any `/move` exception.
7. Stop and report.

Never drop:
- the root legality check and fallback
- the node budget and bank
- the c ≥ 40 / no-move / 400-ply order
- the single-legal-move shortcut

Unpacker sketch, only to recognise what compress emits:
`import zlib,base64;exec(zlib.decompress(base64.b85decode(b'…'),-15))`.

---

## 7. Build steps

Each step lists its check. "Fail" means: fix the problem, re-run the check, and if it fails a second time, stop and
report.

**Step 0: Tools.** `python3.13 -VV` (3.13.x), `node --version` (≥ 22.18), `docker info` (daemon running), `git`, `gh`.
- Check: all present. If docker is missing, see F4.

**Step 1: Kit download and inspection.**
- Download and extract:
  `mkdir -p ~/tc/kit && curl -fL -o ~/tc/kit.download https://make.fun/c/tiny-checkers-01-run-20261201/kit && file ~/tc/kit.download`.
  Then extract to match what `file` reports (for a gzip tarball: `tar -xzf ~/tc/kit.download -C ~/tc/kit`, and move the
  contents up if they sit in a single top directory). The kit's root is the directory holding `kit.json` and `cli/`.
- Check: `kit.json` exists and its `bundle_sha256` equals `7da9b59dc718fdb3018c2844223208ec15138d9aa6f9c6567e3c6b5f9d2c5449`.
- Check: `node cli/makefun.mjs --help` prints its usage.
- Answer every question in Appendix D in NOTES.md, citing file and line. Most answers are in `program/env/`,
  `practice/trial-0/input/prompt.txt`, `starter/` and the requirements file.
- Decide Path P or Path C (§6.1).
- Check: every Appendix D question answered. If the referee contradicts §1.5, follow the referee, change the constants, and
  note it.

**Step 2: Pipeline smoke test with the starter.**
- Copy `~/tc/kit/starter/*` to `~/tc/starter-bot/` and run
  `cd ~/tc/kit && node cli/makefun.mjs grade-local --kit . --bot ~/tc/starter-bot --driver docker`.
- Check: the run finishes and prints Elo, the columns and a replay verdict.
- Record in NOTES.md: wall time; where the state export, cassette and agent stderr are written; the starter's Elo.

**Step 3: Source skeleton and tables.**
- Write `~/tc/src/engine.py`: constants, P, SQ, masks, PSTM, `build()`, PARSE, NAME, and a final line exactly `main()`
  (`main` can be a stub for now).
- Write `~/tc/tools/t_tables.py`. It loads the source without the final `main()` line, and asserts:
  - every mask value in §2.3;
  - SQ names equal the starter's `board_of` mapping for all 32 indices;
  - `PARSE(start) == (0x1fef, 0xf7f800000, 0, 0, 0)`.
- Check: all asserts pass.
- Path P: write the source in plain readable style. Path C: write it in compact style.

**Step 4: Move generation.**
- Implement SH, GEN, JUMPS and MAKE exactly as in §3.
- Write `~/tc/tools/t_movegen.py`:
  - perft 1..7 from the start position;
  - every position in Appendix B, comparing sorted `NAME` lists with the expected lists;
  - the §3.4 invariants on every node of perft(5).
- Check: perft = **7, 49, 302, 1469, 7361, 36768, 179740**. These are the published English-checkers perft counts
  (Aart Bik), which the planner could not re-fetch, so they are the reference rather than ground truth. All Appendix B
  lists match. Invariants hold.
- If perft differs but every Appendix B case passes: continue, flag it, and treat Step 7's live legality check (zero
  mismatches) as the deciding test.

**Step 5: Evaluation.**
- Implement §5.1–5.2. Write `~/tc/tools/t_eval.py`:
  - `EVAL(start, side=0) == 0` and `EVAL(start, side=1) == 0`;
  - for every position at perft depth 4 (1,469 positions), `EVAL(p, side=0) + EVAL(p, side=1) == 0` (antisymmetry by
    construction);
  - for the same positions, the colour-flipped rotation `q` (each bit `p → 35−p`, swap `b` and `w`, kings follow) gives
    `|EVAL(p, side=0) − EVAL(q, side=1)| ≤ 2`. Floor division explains up to 2; anything larger means a wrong White
    table or mask;
  - start position without White's h8 man: `EVAL(side=0) ≥ +90`;
  - start position without Black's a1 man: `EVAL(side=0) ≤ −90`.
- Check: all pass.

**Step 6: Search.**
- Implement §4.2–4.4 with the Abort exception, TT, H, OKEY and DRAWV. Write `~/tc/tools/t_search.py`:
  - Position G (Appendix B), ME = 0, DR = 0, budget 20,000: best move `b4c5`, score `WIN − 3`.
  - Position H (c = 38): direct `S(...)` at d = 2..6 returns exactly `DRAWV(0)` (0 with DR = 0).
    The same position with c = 0, d = 4, returns < −50.
  - Position H2 (H with c = 0 and gp = 399): `S` at d = 1..4 returns exactly 0.
  - Sign test: start position minus White's h8 man. THINK with Black to move gives score > 0. The same board with White
    to move gives score < 0.
  - Determinism: for 50 perft-4 positions, run THINK twice with TT and H cleared between runs. Both runs give the same
    (move, score, nodes).
  - Budget: `nodes ≤ budget + 1` on every call.
- Check: all pass.

**Step 7: Protocol, main loop and debug build.**
- Implement `post()` and `main()` per §4.5 and the pseudocode below.
- Create the debug build in `~/tc/dbg-bot/`:
  - `main.py` = the source with `DEBUG = 0` changed to `DEBUG = 1`, plus the starter's LICENSE and README.
  - Use it unpacked if grade-local accepts a `main.py` over 4,096 bytes. Otherwise pack it with compress into
    `~/tc/dbg-bot/main.py`.
  - `DEBUG` may only add stderr logging. It must not change any search decision.
- Run grade-local once on `~/tc/dbg-bot`.
- Check:
  - zero `MISMATCH` lines;
  - zero HTTP errors;
  - no game whose `reason` is a time loss or abandonment (use the reason strings from Appendix D);
  - replay verdict matches;
  - every game answer's position side equals `colour` when the status is `your_move`;
  - the third field of `position` equals `no_capture_plies`.
- Then run `node cli/makefun.mjs bundle --repo ~/tc/tiny-checkers-entry --dry-run` (use `bundle --help` for the Muse
  flags). Check: it finds this Muse session. If it does not, stop and report before building further, as RULES advises.

```
MAIN:
  gc.disable(); bank = 0; last = None
  loop:
    g = post("/game", {})
    if g["status"] == "done": print summary to stderr; return
    if g["game"] != last: new-game setup (§4.5: TT, H, m, bank, ME from g["colour"], DR from g["handicap"]); last = g["game"]
    while g["status"] == "your_move":
       L = g["legal_moves"]
       if len(L) == 1: mv = L[0]
       else:
          pos = PARSE(g["position"]); gp = g["plies"]
          ours = [NAME(m) for m in GEN(...)]
          if sorted(ours) != sorted(L): mv = max(L, key=len)     (DEBUG: log MISMATCH)
          else: budget, THINK, bank update (§4.5); mv = NAME(best)   (DEBUG: log POS, move, depth, nodes, score, clock_left_ms)
       if mv not in L: mv = max(L, key=len)
       try:   g = post("/move", {"game": g["game"], "move": mv})
       except HTTPError: g = post("/move", {"game": g["game"], "move": L[0]})    # second refusal: let it raise
       except (URLError, OSError): sleep(1); g = post("/game", {})           # re-sync; waiting is allowed
    stderr: game, opponent_name, colour, outcome, reason, plies, clock_left_ms
post(route, body): urlopen(Request(ENV + route, json.dumps(body).encode(), {"content-type": "application/json"}))
  for /game: up to 3 tries on URLError/OSError with sleep(1) between; then exit(1). HTTPError on /game: exit(1).
```
Imports allowed: `json`, `os`, `sys`, `gc`, `urllib.request`, `urllib.error`, `time` (for `time.sleep` only).
`ENV = os.environ["MAKEFUN_ENV_URL"]`. No other environment variable is read.

**Step 8: Benchmark, speed pass and calibration.**
- Build `~/tc/tools/bench.txt` from the `POS` lines of the Step 7 debug log: the first 300 positions with at least 2 legal
  moves, as `position|plies|colour`.
- Write `~/tc/tools/bench.py`. For each line: clear TT and H, run THINK with budget 20,000, and print one line
  `move score nodes depth`. Time the whole loop with `time.perf_counter` **in the harness only**. Print the speed as the
  last line, `N=<nodes per second>`.
- Run it pinned to one core: `taskset -c 0 python3.13 ~/tc/tools/bench.py`. Also run it with
  `docker run --rm --cpus=1 -v ~/tc:/tc python:3.13-slim python /tc/tools/bench.py`. Record both, and use the **lower**
  N for the budget formulas.
- Check (determinism across hash seeds): run the bench with `PYTHONHASHSEED=0`, `1` and `4242`. The three outputs, minus
  the N line, are byte-identical.
- Speed pass, only if N < 40,000. These items must keep the bench output byte-identical:
  - S1: at `d <= 0`, test for captures and for any step destination without building move lists; return the loss or EVAL
    directly.
  - S2: inline `SH` in GEN, JUMPS and EVAL as side-specific expressions.
  - S3: bind globals to locals inside hot functions.
  - S4: pass `E` from S into EVAL instead of recomputing it.
- Set G, HI and LO from N (§4.5) as literal constants in the source. Check: the constants are in the source, and the
  source reads no clock.

**Step 9: Pack and size.**
- Path P: run `makefun compress` on `~/tc/src/engine.py` into `~/tc/tiny-checkers-entry/main.py`, using the exact
  syntax from Appendix D.
- Write LICENSE and README (§10).
- Check: §8.1 size checks pass. `python3.13 -P -s main.py` with `MAKEFUN_ENV_URL` unset exits non-zero at once with a
  clear message.

**Step 10: Baseline ladder run.**
- `node cli/makefun.mjs grade-local --kit . --bot ~/tc/tiny-checkers-entry --driver docker --instances 7`.
- Then run the debug build (C5), never in parallel with a run whose clock you are measuring, to collect per-move clock
  data.
- Record per trial: Elo, W/D/L, levels played, thinking, worst move, replay verdict.
- Check: every replay matches, no time losses, every trial's thinking ≤ 170 s.
- Sanity: mean Elo ≥ 1250. If it is below 1100, suspect a sign bug in negamax or EVAL. Re-run the Step 6 sign test, then
  look at the games before tuning.

**Step 11: Tuning (§5.4).**
- Run the A/B candidates in order, then contempt and time allowance.
- After every accepted change: re-run Steps 4–6 tests, re-pack, re-check sizes. After every 2–3 accepted changes, run a
  7-instance ladder confirmation.
- Log every A/B (ID, change, games, score, decision).
- Stop at the freeze.

**Step 12: Final verification and repo.**
- Run all of §8 on the final `main.py`.
- Create the public repo `tiny-checkers-entry` (`gh repo create tiny-checkers-entry --public`, or
  `gh api user/repos -f name=tiny-checkers-entry -F private=false`).
- Commit `main.py`, `LICENSE` and `README.md` (plus `.makefun/owner.json` only if the user confirms it is needed and gives
  the wallet address), then push to `main`.
- Set the About website and topic with the kit's `repo_about.gh` line, or
  `gh api -X PATCH repos/<owner>/tiny-checkers-entry -f homepage=https://make.fun/c/tiny-checkers-01-run-20261201` and
  `gh api -X PUT repos/<owner>/tiny-checkers-entry/topics -f 'names[]=makefun'`.
- Check: `gh api repos/<owner>/tiny-checkers-entry --jq '.private,.homepage,.topics'` prints `false`, the make.fun URL,
  and a list containing `makefun`.
- Path P: the last command touching the source in the session must be the final `makefun compress`, and the committed
  `main.py` must be byte-identical to its output.

**Step 13: Report (§10.4).** Do not submit.

---

## 8. Verification protocol (all must pass on the final commit)

| # | What | Command (block below) | Pass |
|---|---|---|---|
| 8.1 | Sizes | C1 | main.py ≤ 4,000 (hard 4,096); total ≤ 7,800 (hard 8,192); no file > 4,096 |
| 8.2 | Syntax, stdlib only | C2 | parses; imports ⊆ the §7 Step 7 list |
| 8.3 | Forbidden calls | C3 | first grep: no hits. Second grep: every hit is inside a stderr print |
| 8.4 | Unit tests | C4 | all pass (Steps 3–6) |
| 8.5 | Clock | C5 (debug build, 7 instances, one at a time) | each trial: thinking = 360,000 − `clock_left_ms` of the last served position ≤ **170,000 ms**; worst single move (difference between consecutive `clock_left_ms` serves) ≤ **1,500 ms**; zero time losses |
| 8.6 | Legality | the same C5 runs | zero `MISMATCH`, zero 4xx, no illegal-move reasons |
| 8.7 | Determinism | C6, plus the replay verdict of every grade-local trial | the three bench outputs are byte-identical; every replay matches |
| 8.8 | Strength | C7 (shipped `main.py`) | report mean and minimum Elo. Target: mean ≥ 1,550 |
| 8.9 | Memory | run one local trial and watch `docker stats` (or `/usr/bin/time -v` with a process driver) | max RSS ≤ 400 MB |
| 8.10 | Site checks | C8 | every local check passes. Build the bundle only after the user provides the `--redact` terms (personal details) or confirms there are none. Otherwise report "8.10 pending bundle". |

```
# C1 sizes
cd ~/tc/tiny-checkers-entry && wc -c main.py && git ls-files -z | xargs -0 wc -c
# C2 syntax and imports
python3.13 -P -s -c "import ast;ast.parse(open('main.py').read())"
grep -nE "^\s*(import|from) " ~/tc/src/engine.py
# C3 forbidden calls
grep -nE "time\.(time|perf_counter|monotonic|process_time)|datetime|import random|random\.|uuid|urandom|threading|secrets|\bset\(|frozenset|\bhash\(" ~/tc/src/engine.py
grep -nE "clock_left_ms|clock_ms" ~/tc/src/engine.py
# C4 unit tests
cd ~/tc/tools && python3.13 t_tables.py && python3.13 t_movegen.py && python3.13 t_eval.py && python3.13 t_search.py
# C5 debug ladder (repeat per instance if the CLI can select one; otherwise --instances 7)
cd ~/tc/kit && node cli/makefun.mjs grade-local --kit . --bot ~/tc/dbg-bot --driver docker --instances 7
# C6 hash-seed determinism
for s in 0 1 4242; do PYTHONHASHSEED=$s taskset -c 0 python3.13 ~/tc/tools/bench.py | grep -v '^N=' > ~/tc/bench.$s; done
cmp ~/tc/bench.0 ~/tc/bench.1 && cmp ~/tc/bench.0 ~/tc/bench.4242
# C7 shipped ladder
cd ~/tc/kit && node cli/makefun.mjs grade-local --kit . --bot ~/tc/tiny-checkers-entry --driver docker --instances 7
# C8 site checks (after bundling, see 8.10)
cd ~/tc/kit && node cli/makefun.mjs check --kit . --repo ~/tc/tiny-checkers-entry --transcripts ~/tc/transcripts.tar.gz
```

---

## 9. Fallbacks

- **F1: Engine too big.** Apply §6.3 in order. If it still does not fit, stop and report the sizes.
- **F2: Too slow.**
  - If N < 40k, do the Step 8 speed pass (output-identical only).
  - If thinking > 170 s, lower G with the §5.4 formula.
  - Never add a clock check. If N < 15k after the speed pass, report it; budgets scale down automatically.
- **F3: Illegal move or MISMATCH.**
  - Stop tuning. Save the logged position, the env list and our list. Add the case to `t_movegen.py`, fix GEN/JUMPS/MAKE,
    and re-run 8.4 and one debug grade-local.
  - The shipped fallback keeps every sent move legal in the meantime.
  - If it is not fixed within 2 hours, report the failing case.
- **F4: grade-local fails.**
  - Kit file checks fail: re-download and re-extract.
  - Docker unavailable or permission denied: fix the docker group or daemon, or use a process driver if
    `grade-local --help` offers one. Clock numbers from a process driver need `taskset -c 0` and are approximate.
  - Engine crash: read the agent stderr traceback, add a unit test, fix.
  - Trial timeout (1,410 s): lower G by 30% and re-run.
  - Void: re-run.
  - Anything else: stop and report the command and its output.
- **F5: Replay mismatch.**
  - Run the hash-seed bench test and the 8.3 grep.
  - Confirm `DEBUG = 0` in the shipped source.
  - Confirm nothing sent depends on `clock_left_ms`, and that nothing iterates over a set or dict whose order depends on
    hashes.
  - If it is still unexplained, stop and report.
- **F6: Mean Elo below 1,550 after tuning.**
  - Ship the best verified version anyway, and report honestly: per-trial Elos, levels faced, W/D/L by level, the A/B log,
    and the untried candidates.
  - Do not go over the 170 s thinking target to chase Elo.
  - Do not submit; the user decides.
- **F7: Kit tooling differs from this plan** (compress, bundle, check, field names). Follow the kit. If following it would
  break a §0 rule or a determinism rule, stop and ask.
- **F8: Out of time.** At the freeze, ship the best version that passed all of §8.
- **F9: Memory.** If RSS > 400 MB, set `TT_MAX = 200,000`.
- **Explicitly out of scope:**
  - Pondering during the house's turn. It needs threads, has a determinism risk, and the CPU sharing is unclear.
  - Opening books.
  - Reading `prompt.txt`.
  - Any network use other than the env.
- **General rule:** if unsure, stop and report.

---

## 10. Deliverable spec

### 10.1 Repo `tiny-checkers-entry` (public, created at Step 12, inside the Muse session)
```
main.py                 packed (Path P) or compact (Path C) engine, ≤ 4,000 bytes
LICENSE                 MIT: the starter's LICENSE text, keeping its copyright line and adding "Copyright (c) 2026 <owner login>"
README.md               ≤ 1,500 bytes, outline below
.makefun/owner.json     only if the user confirms the make.fun account has no linked GitHub login for <owner>
```
Nothing else: no tests, no source, no `.gitignore`. The readable source stays outside the repo; `bundle` uploads it with
the transcripts **[VERIFY]** with `bundle --dry-run`.

### 10.2 README outline
1. `# tiny-checkers-entry`
2. The three badges from the kit's `readme_template`, owner and repo filled in, each linking to a make.fun page:
   - `https://make.fun/badge/tiny-checkers-01-run-20261201.svg`
   - `…/tiny-checkers-01-run-20261201/<owner>/tiny-checkers-entry/rank.svg`
   - `…/reward.svg`
3. One paragraph: a deterministic English-draughts engine (OpenSpiel rules) in a single `main.py` of ≤ 4,096 bytes,
   Python 3.13 standard library only, for make.fun's tiny-checkers-01.
4. Bullets:
   - 36-bit padded bitboards with full multi-jump generation;
   - iterative-deepening alpha-beta with TT, history ordering, forced-capture quiescence and single-reply extension;
   - fixed node budgets from a per-game node bank, never a clock, and no randomness;
   - eval terms: material, PST, back rank, mobility, trade term, 40-ply damping.
5. "main.py is packed with the kit's `makefun compress` from a readable source kept in the build transcripts" (Path P only).
6. License: MIT.

### 10.3 GitHub About
- Description: "Deterministic 4 KB Python checkers engine for make.fun tiny-checkers-01".
- Website: the make.fun URL from the kit's `repo_about.gh`, or `https://make.fun/c/tiny-checkers-01-run-20261201`.
- Topics: `makefun` (adding `checkers` is optional).

### 10.4 Report the executor returns
A plain summary of 5 lines or fewer, then this JSON:
```json
{
  "repo": "https://github.com/<owner>/tiny-checkers-entry", "commit": "<sha>", "path": "P|C",
  "sizes": {"main_py": 0, "repo_total": 0, "largest_file": ["", 0], "source_bytes": 0},
  "tests": {"perft": [7,49,302,1469,7361,36768,179740], "appendix_b": "pass", "eval_antisym": "pass",
            "search_tests": "pass", "hashseed_bench": "identical"},
  "speed": {"cpu": "<model>", "nps_local": 0, "G": 0, "HI": 0, "LO": 0},
  "trials": [{"instance": 0, "elo": 0, "wins": 0, "draws": 0, "losses": 0, "levels": {"nodes-125k": "W-D-L"},
              "thinking_ms": 0, "worst_move_ms": 0, "replay": "match"}],
  "mean_elo": 0, "min_elo": 0,
  "tuning": [{"id": "T1", "change": "KING 140->155", "games": 312, "score": 0.0, "accepted": false}],
  "final_constants": {"MAN": 100, "KING": 140, "MOB_W": 2, "DR_full": -25, "C40": 60, "TRADE_DIV": 32},
  "kit_answers": {"colour": "", "handicap_type": "", "plies_includes_ballot": true, "reasons": []},
  "check_8_10": "pass|pending|fail: …", "bundle_dry_run": "sessions found: …",
  "about": {"homepage": "", "topics": []},
  "deviations": [], "open_issues": []
}
```

---

## Appendix A: all constants in one place
`MAN 100, KING 140, KC_W 6, KE_W 4, BRS_V 10, BRW_V 5, MOB_W 2, TRAP_W 10, TRADE_DIV 32, C40 60, DR_FULL -25,
DR_ODDS 0, WIN 30000, MATE_GUARD 1000, INF 10**9, MAXD 40, TT_MAX 400000, TT_C_SKIP 30, MAXPLIES = g["max_plies"] (400),
G = 6·N (default 300000), HI = N (default 50000), LO = max(300, N//100) (default 500), divisor max(16, 40−m),
allowance by opponent_rating: <1000 → G//4, <1200 → G//2, else G.`

## Appendix B: test positions (hand-derived)
Position strings are 32 squares, then side, then no-capture plies. Expected lists are sorted.

| ID | Position | Pieces | Expected `legal` (sorted) / result |
|---|---|---|---|
| A | `.....................b....ww.... b 0` | b d6; w e7 g7 | `["d6f8"]` (crowning ends the move; no `d6f8h6`) |
| B | `.........w...b.................. b 0` | b d4; w c3 | `["d4c5","d4e5"]` (a man never captures backward) |
| B2 | `.........w...b.................. w 0` | same, White to move | `["c3b2","c3d2"]` |
| C | `.........B...w......ww.......... b 0` | B c3; w d4 b6 d6 | `["c3e5c7a5"]` (king triple jump, backward leg) |
| D | `.........b...w......ww.......... b 0` | b c3; w d4 b6 d6 | `["c3e5c7"]` (same with a man: stops at c7) |
| E | `........b.b.w.w.......w......... b 0` | b a3 e3; w b4 f4 f6 | `["a3c5","e3g5e7"]` (free choice, no majority rule) |
| G | `........b...bb......ww.......... b 0` | b a3 b4 d4; w b6 d6 | legal `["b4a5","b4c5","d4c5","d4e5"]`; THINK → `b4c5`, score `WIN−3` (b4c5, d6b4 forced, a3c5a7, White has no pieces) |
| H | `B......................w.......W b 38` | B a1; w h6; W h8 | `["a1b2"]`; `S` at d ≥ 2 = exactly the draw score (c reaches 40) |
| H2 | H with `c = 0`, `gp = 399` | — | `S` at d ≥ 1 = exactly the draw score (400-ply cap) |
| S | `bbbbbbbbbbbb........wwwwwwwwwwww b 0` | start | 7 moves: `a3b4 c3b4 c3d4 e3d4 e3f4 g3f4 g3h4` |

## Appendix C: Elo intuition (BayesElo model above, computed by the planner)
| 24-game record | Trial Elo |
|---|---|
| all draws vs nodes-125k (1385) | 1385 |
| 12W 10D 2L vs nodes-125k | 1584 |
| 8 vs nodes-125k (4W 4D 0L) + 16 vs nodes-32k+1 (2W 10D 4L) | 1557 |
| 8 vs nodes-125k (5W 3D 0L) + 16 vs nodes-32k+1 (4W 9D 3L) | 1636 |
| 6 vs nodes-125k (4W 2D) + 12 vs nodes-32k+1 (4W 6D 2L) + 6 vs nodes-125k+1 (1W 3D 2L) | 1661 |
| 24 vs nodes-32k+1: 5W 12D 7L | 1547 |

Reading: 1,550 needs about half wins and no losses against nodes-125k at full material, plus mostly draws when a man down
against nodes-32k. The odds games are where the 40-ply draw (`DR = 0`, `C40` damping) earns rating.

## Appendix D: kit questions to answer at Step 1 (cite file:line in NOTES.md)
1. Exact `colour` values (`"black"`/`"white"`?) and the type of `handicap` (list of squares or int).
2. Does `plies` include the ballot's 3 plies? What is `max_plies`?
3. Referee: exact draw condition on the no-capture count (≥ 40 at serve time?), and the order of the draw, no-move and
   cap checks.
4. All `reason` strings, especially those for time loss, abandonment, illegal move and futility.
5. `legal_moves` format: full landing paths, as in RULES?
6. `makefun compress`: usage, output format, the size of its unpacker, how `bundle` picks up the source, and whether
   compress prints a line naming it.
7. The requirements file: `how_to_submit.readme_template` and `how_to_submit.repo_about.gh`, verbatim.
8. Where the 156-ballot deck lives (generator or env), for self-play.
9. `grade-local --help`: per-instance selection, output and cassette directory, where agent stderr is kept, driver options.
10. Can `program/env/server.mjs` run on its own (to point a local engine at it)? With which arguments and seed files?
11. `starter/` file list and sizes (LICENSE text, README), and `practice/trial-0/input/prompt.txt` (levels and the
    perfect-record Elo), compared with §1.6.
12. `bundle --help`: the Muse flags (`--muse-usage`, `--system-prompt`), `--dry-run`, and how the run record is filled.
