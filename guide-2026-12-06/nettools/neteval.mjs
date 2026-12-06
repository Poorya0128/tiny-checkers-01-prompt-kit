import { readFileSync } from "node:fs";
export function makeNet(path, scaleQuiet = true) {
  const n = JSON.parse(readFileSync(path, "utf8"));
  const H = n.W1q.length, Q = n.Q || 32;
  const W = new Int32Array(128 * H);
  for (let j = 0; j < H; j++) for (let f = 0; f < 128; f++) W[f * H + j] = n.W1q[j][f];
  const P = Int32Array.from(n.Pq), B1 = Int32Array.from(n.B1q), W2 = Int32Array.from(n.W2q), B2 = n.B2q;
  const acc = new Int32Array(H);
  const add = (x, base, flip) => {
    let ps = 0;
    for (let m = x; m !== 0; m &= m - 1) {
      const sq = 31 - Math.clz32(m & -m);
      const f = base + (flip ? 31 - sq : sq), o = f * H;
      for (let j = 0; j < H; j++) acc[j] += W[o + j];
      ps += P[f];
    }
    return ps;
  };
  return function (black, white, kings, side, quiet) {
    const own = side === 0 ? black : white, opp = side === 0 ? white : black, fl = side !== 0;
    acc.set(B1);
    let ps = add(own & ~kings, 0, fl) + add(own & kings, 32, fl) + add(opp & ~kings, 64, fl) + add(opp & kings, 96, fl);
    let z = 0;
    for (let j = 0; j < H; j++) { const a = acc[j]; if (a > 0) z += W2[j] * (a < Q ? a : Q); }
    let r = Math.floor(z / Q) + 4 * ps + B2;
    if (scaleQuiet && quiet > 19) r = Math.floor(r * (40 - quiet) / 20);
    return r;
  };
}
