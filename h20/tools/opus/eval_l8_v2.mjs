import { spawn } from "node:child_process";
import { createInterface } from "node:readline";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { Game, moveText, alphabetaMove, BOOK, startPositionOf, ballotFits, perturbationOf, UNPERTURBED, Stream } from "./house.mjs";

// Usage: node eval_l8.mjs <engine.py> [--names <names.json>] [--pairs 96] [--workers 4] [--clock kit | --nodes 32000] [--dr 20] [--handicap a1] [--house-nodes 32000]
const args = process.argv.slice(2);
const engine = args[0];
function opt(name, def) {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : def;
}
const namesPath = opt("--names", "-");
const PAIRS = parseInt(opt("--pairs", "96"));
const WORKERS = parseInt(opt("--workers", "4"));
const CLOCK = opt("--clock", "kit");
const FIXED_NODES = opt("--nodes", null) ? parseInt(opt("--nodes", "0")) : null;
const DR_VAL = parseInt(opt("--dr", "20"));
const HANDICAP_SQ = opt("--handicap", "a1");
const HOUSE_NODES = parseInt(opt("--house-nodes", "32000"));
const BANK_SCALE = parseFloat(opt("--bank-scale", "1"));
const HOUSE_SEED = opt("--house-seed", null);
const EG_FLOOR = parseInt(opt("--eg-floor", "0"));
const EG_MODE = opt("--eg-mode", "all");
const SHARD = opt("--shard", null);
const SAVE_JSON = opt("--save-json", null);
const PYTHON = process.env.PYTHON || `${process.env.HOME}/.local/bin/python3`;

const handicap = HANDICAP_SQ === "none" ? [] : HANDICAP_SQ.split(",");
const validBallots = handicap.length
  ? BOOK.filter((b) => ballotFits(b, handicap, "black") && ballotFits(b, handicap, "white"))
  : BOOK;

if (PAIRS > validBallots.length) {
  throw new Error(`Requested ${PAIRS} pairs, only ${validBallots.length} valid ballots (out of ${BOOK.length})`);
}

const selfPath = fileURLToPath(import.meta.url);

if (SHARD === null && WORKERS > 1) {
  const t0 = Date.now();
  const promises = [];
  for (let w = 0; w < WORKERS; w++) {
    promises.push(new Promise((res, rej) => {
      const childArgs = [selfPath, ...args, "--shard", `${w}/${WORKERS}`];
      const p = spawn("node", childArgs, { stdio: ["ignore", "pipe", "inherit"] });
      let out = "";
      p.stdout.on("data", (d) => { out += d.toString(); });
      p.on("exit", (code) => {
        if (code !== 0) return rej(new Error(`Shard ${w} exited ${code}`));
        const line = out.trim().split("\n").find((l) => l.startsWith("SHARD_JSON="));
        if (!line) return rej(new Error(`Shard ${w} missing SHARD_JSON: ${out}`));
        res(JSON.parse(line.slice("SHARD_JSON=".length)));
      });
    }));
  }
  const shards = await Promise.all(promises);
  const results = [];
  for (const s of shards) results.push(...s);
  let W = 0, D = 0, L = 0, sumUsed = 0;
  const pairScores = [];
  for (const r of results) {
    pairScores.push(r.pairScore);
    sumUsed += r.used;
    for (const s of [r.s1, r.s2]) {
      if (s === 1) W++;
      else if (s === 0.5) D++;
      else L++;
    }
  }
  const n = pairScores.length;
  const mean = pairScores.reduce((a, b) => a + b, 0) / n;
  const sd = Math.sqrt(pairScores.reduce((a, b) => a + (b - mean) ** 2, 0) / Math.max(1, n - 1));
  const se = sd / Math.sqrt(n);
  const ci90 = 1.645 * se;
  const eloDiff = mean > 0 && mean < 1 ? 400 * Math.log10(mean / (1 - mean)) : 0;
  const dt = (Date.now() - t0) / 1000;
  console.log(`L8_RESULT engine=${path.basename(engine)} pairs=${n} games=${n*2} W/D/L=${W}/${D}/${L} mean=${mean.toFixed(4)} se=${se.toFixed(4)} ci90=[${(mean-ci90).toFixed(4)},${(mean+ci90).toFixed(4)}] elo_vs_opp=${eloDiff.toFixed(1)} avg_nodes_game=${Math.round(sumUsed/(n*2))} wall=${dt.toFixed(1)}s`);
  if (SAVE_JSON) {
    const fs = await import("node:fs");
    fs.writeFileSync(SAVE_JSON, JSON.stringify({ engine, pairs: n, games: n * 2, W, D, L, mean, se, ci90, elo_vs_opp: eloDiff, avg_nodes_game: Math.round(sumUsed / (n * 2)), wall: dt, results }));
  }
  process.exit(0);
}

function makeWorker() {
  const workerScript = path.join(path.dirname(selfPath), "l8_worker.py");
  const py = spawn(PYTHON, [workerScript, engine, namesPath], { stdio: ["pipe", "pipe", "inherit"] });
  const rl = createInterface({ input: py.stdout });
  const waiters = [];
  rl.on("line", (l) => {
    const w = waiters.shift();
    if (w) w(l.trim());
  });
  const call = (msg) => new Promise((res) => { waiters.push(res); py.stdin.write(msg + "\n"); });
  return {
    newGame: (me, dr, maxPlies) => call(`NEWGAME|${me}|${dr}|${maxPlies}`),
    move: (posText, gp, budget) => call(`MOVE|${posText}|${gp}|${budget}`),
    end: () => py.stdin.end(),
  };
}

async function playGame(worker, ballot, netIsBlack, bi) {
  let style = UNPERTURBED;
  if (HOUSE_SEED !== null) { const st = new Stream(HOUSE_SEED.padStart(64, "0"), `l8/${bi}/${netIsBlack ? 1 : 0}`); style = perturbationOf((n) => st.int(n)); }
  const netColourNum = netIsBlack ? 0 : 1;
  const netColourStr = netIsBlack ? "black" : "white";
  const g = new Game(startPositionOf(handicap, netColourStr), 400);
  for (const m of ballot.moves) if (!g.play(m)) throw new Error("ballot rejected " + m);
  await worker.newGame(netColourNum, DR_VAL, 400);
  let bank = Math.floor(6200 * 122 * BANK_SCALE); // 756,400 nodes for rating >= 1350 (x BANK_SCALE for equal-time tests)
  let mCount = 0;
  let totalUsed = 0;
  while (g.end() === null) {
    const p = g.position;
    const netTurn = (p.side === 0) === netIsBlack;
    let mv;
    if (netTurn) {
      const legal = p.legalMoves();
      if (legal.length === 1) {
        mv = moveText(legal[0]);
      } else {
        let budget = FIXED_NODES !== null ? FIXED_NODES : Math.min(140000, Math.max(415, Math.floor(bank / Math.max(10, 28 - mCount))));
        if (EG_FLOOR > 0) { const sq = p.text().slice(0, 32); const n = 32 - (sq.split(".").length - 1);
          const ours = netIsBlack ? (sq.split("b").length + sq.split("B").length - 2) : (sq.split("w").length + sq.split("W").length - 2);
          if (n <= 5 && (EG_MODE === "all" || ours > n - ours)) budget = Math.max(budget, EG_FLOOR); }
        const rep = await worker.move(p.text(), g.moves.length, budget);
        const [mStr, usedStr] = rep.split("|");
        const used = parseInt(usedStr);
        bank -= used;
        totalUsed += used;
        mCount++;
        mv = mStr;
      }
    } else {
      mv = moveText(alphabetaMove(g, { depth: 64, nodes: HOUSE_NODES }, style));
    }
    if (!g.play(mv)) throw new Error(`move rejected: ${mv} at ${p.text()}`);
  }
  const e = g.end();
  const score = e.winner === null ? 0.5 : ((e.winner === 0) === netIsBlack ? 1.0 : 0.0);
  return { score, used: totalUsed, reason: e.reason, plies: g.moves.length, final: g.position.text(), q: g.position.quiet };
}

const selected = validBallots.slice(0, PAIRS);
const [shardIdx, shardTotal] = SHARD ? SHARD.split("/").map(Number) : [0, 1];
const w = makeWorker();
const shardResults = [];
for (let i = shardIdx; i < selected.length; i += shardTotal) {
  const ballot = selected[i];
  const r1 = await playGame(w, ballot, true, i);
  const r2 = await playGame(w, ballot, false, i);
  shardResults.push({ pairScore: (r1.score + r2.score) / 2, s1: r1.score, s2: r2.score, used: r1.used + r2.used, ballot: i, g1: r1, g2: r2 });
}
w.end();
if (SHARD !== null) {
  console.log("SHARD_JSON=" + JSON.stringify(shardResults));
} else {
  let W = 0, D = 0, L = 0, sumUsed = 0;
  const pairScores = [];
  for (const r of shardResults) {
    pairScores.push(r.pairScore);
    sumUsed += r.used;
    for (const s of [r.s1, r.s2]) { if (s === 1) W++; else if (s === 0.5) D++; else L++; }
  }
  const n = pairScores.length;
  const mean = pairScores.reduce((a, b) => a + b, 0) / n;
  const sd = Math.sqrt(pairScores.reduce((a, b) => a + (b - mean) ** 2, 0) / Math.max(1, n - 1));
  const se = sd / Math.sqrt(n);
  const ci90 = 1.645 * se;
  const eloDiff = mean > 0 && mean < 1 ? 400 * Math.log10(mean / (1 - mean)) : 0;
  console.log(`L8_RESULT engine=${path.basename(engine)} pairs=${n} games=${n*2} W/D/L=${W}/${D}/${L} mean=${mean.toFixed(4)} se=${se.toFixed(4)} ci90=[${(mean-ci90).toFixed(4)},${(mean+ci90).toFixed(4)}] elo_vs_opp=${eloDiff.toFixed(1)} avg_nodes_game=${Math.round(sumUsed/(n*2))}`);
  if (SAVE_JSON) {
    const fs = await import("node:fs");
    fs.writeFileSync(SAVE_JSON, JSON.stringify({ engine, pairs: n, games: n * 2, W, D, L, mean, se, ci90, elo_vs_opp: eloDiff, avg_nodes_game: Math.round(sumUsed / (n * 2)), results: shardResults }));
  }
}
process.exit(0);
