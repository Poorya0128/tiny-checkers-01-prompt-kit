// Endgame/tactic probe: engine (one side) vs house from a given position; reports result and plies.
// usage: node probe.mjs <engine.py> <house_nodes> <dr> <budget_per_move> "<pos text>" [more positions...]
import { spawn } from "node:child_process";
import { createInterface } from "node:readline";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { Game, moveText, alphabetaMove } from "./house.mjs";

const [engine, houseNodes, dr, budget, ...positions] = process.argv.slice(2);
const PYTHON = process.env.PYTHON || "python3";
const here = path.dirname(fileURLToPath(import.meta.url));
const py = spawn(PYTHON, [path.join(here, "l8_worker.py"), engine, "-"], { stdio: ["pipe", "pipe", "inherit"] });
const rl = createInterface({ input: py.stdout });
const waiters = [];
rl.on("line", (l) => { const w = waiters.shift(); if (w) w(l.trim()); });
const call = (m) => new Promise((r) => { waiters.push(r); py.stdin.write(m + "\n"); });

for (const pos of positions) {
  const g = new Game(pos, 400);
  const engSide = g.position.side; // engine moves first from the probe position
  await call(`NEWGAME|${engSide}|${dr}|400`);
  const line = [];
  while (g.end() === null) {
    const p = g.position;
    let mv;
    if (p.side === engSide) {
      const legal = p.legalMoves();
      mv = legal.length === 1 ? moveText(legal[0]) : (await call(`MOVE|${p.text()}|${g.moves.length}|${budget}`)).split("|")[0];
    } else mv = moveText(alphabetaMove(g, { depth: 64, nodes: parseInt(houseNodes) }));
    line.push(mv);
    if (!g.play(mv)) throw new Error("illegal " + mv);
  }
  const e = g.end();
  const res = e.winner === null ? "draw" : (e.winner === engSide ? "ENGINE_WIN" : "engine_loss");
  console.log(`PROBE ${path.basename(engine)} pos="${pos}" -> ${res} (${e.reason}) plies=${g.moves.length} final="${g.position.text()}"`);
}
py.stdin.end();
process.exit(0);
