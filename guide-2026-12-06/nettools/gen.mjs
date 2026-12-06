// Self-play-vs-house data generator and net screener.
// node gen.mjs <mode gen|eval> <net.json> <seedFrom> <seedTo> <out> [teachNodes] [labelNodes] [labelProb]
// mode gen : teacher (house search + net eval) vs perturbed house from L8/L9/L7-like starts; labels quiet positions
// mode eval: same games, no labels; prints results (for paired net screening)
import { writeFileSync, appendFileSync } from "node:fs";
import * as h from "./house.mjs";
import { makeNet } from "./neteval.mjs";

const [mode, netPath, sFrom, sTo, out, tn, ln, lp] = process.argv.slice(2);
const TEACH = Number(tn || 64000), LABEL = Number(ln || 120000), LP = Number(lp || 0.3);
const net = makeNet(netPath);
const teachStyle = { pst: h.UNPERTURBED.pst, ties: null, net };
function rngOf(seed) {
  let a = seed >>> 0;
  return (n) => { a = (a + 0x6D2B79F5) >>> 0; let t = Math.imul(a ^ a >>> 15, a | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) % n; };
}
const LEVELS = [
  { nodes: 32000, hc: ["a1"], tag: "L8" }, { nodes: 32000, hc: ["a1"], tag: "L8" }, { nodes: 32000, hc: ["a1"], tag: "L8" },
  { nodes: 32000, hc: ["a1"], tag: "L8" }, { nodes: 32000, hc: ["a1"], tag: "L8" }, { nodes: 32000, hc: ["a1"], tag: "L8" },
  { nodes: 32000, hc: ["a1"], tag: "L8" }, { nodes: 125000, hc: ["a1"], tag: "L9" },
  { nodes: 125000, hc: [], tag: "L7" }, { nodes: 125000, hc: [], tag: "L7" }];
writeFileSync(out, "");
let W = 0, D = 0, L = 0;
for (let gi = Number(sFrom); gi <= Number(sTo); gi++) {
  const R = rngOf(1000003 * (gi + 1) + 77);
  const lv = mode === "eval" ? LEVELS[0] : LEVELS[gi % LEVELS.length];
  const colour = (gi >> 1) % 2 === 0 ? "black" : "white";
  const tside = colour === "black" ? 0 : 1;
  let bi = (gi * 61) % 156;
  while (!h.ballotFits(h.BOOK[bi], lv.hc, colour)) bi = (bi + 1) % 156;
  const houseStyle = h.perturbationOf(rngOf(R(2 ** 31)), 4);
  const tStyle = mode === "gen" ? { pst: h.UNPERTURBED.pst, ties: h.perturbationOf(rngOf(R(2 ** 31)), 4).ties, net } : teachStyle;
  const g = new h.Game(h.startPositionOf(lv.hc, colour), 400);
  for (const m of h.BOOK[bi].moves) g.play(m);
  const recs = [];
  let end;
  while ((end = g.end()) === null) {
    const p = g.position;
    const L2 = p.legalMoves();
    let m;
    if (L2.length === 1) m = L2[0];
    else {
      if (mode === "gen" && !p.hasCapture() && p.quiet < 30) {
        if (R(1000) < LP * 1000) {
          const st = {};
          h.alphabetaMove(g, { depth: 64, nodes: LABEL }, teachStyle, st);
          recs.push([p.text(), g.moves.length, st.score, st.depth]);
        } else recs.push([p.text(), g.moves.length, "x", 0]);
      }
      m = p.side === tside ? h.alphabetaMove(g, { depth: 64, nodes: TEACH }, tStyle)
                           : h.alphabetaMove(g, { depth: 64, nodes: lv.nodes }, houseStyle);
    }
    g.play(h.moveText(m));
  }
  const res = end.winner === null ? "d" : end.winner === 0 ? "b" : "w";
  const tres = end.winner === null ? 0.5 : end.winner === tside ? 1 : 0;
  if (tres === 1) W++; else if (tres === 0) L++; else D++;
  let txt = "";
  if (mode === "gen") for (const r of recs) txt += `${gi}|${r[0]}|${r[1]}|${r[2]}|${r[3]}|${res}|${lv.tag}\n`;
  else txt = `${gi}|${tres}|${g.moves.length}|${end.reason}\n`;
  appendFileSync(out, txt);
}
console.log(JSON.stringify({ out, W, D, L, score: (W + D / 2) / (W + D + L) }));
