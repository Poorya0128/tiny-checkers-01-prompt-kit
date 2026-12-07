#!/usr/bin/env python3
"""Post-train audit for a twotower net JSON (gates A1, A2.4, A3 of the H20 plan).
usage: net_audit.py <net.json> <positions file or dir of part-*.txt> [max_positions]
Reports: alive neurons (pre-activation crosses into (0, Q) on some position, both towers),
8-bit SWAR lane range of the pre-activation (must stay within -115..+115),
tempo set of antisymmetric W2 (must be one value), K, and synthetic extremes.
"""
import glob, json, os, sys

def feats(board, side):
    us, th = [], []
    for i, ch in enumerate(board):
        if ch == ".":
            continue
        king = ch.isupper(); own = (ch.lower() == "b") == (side == 0)
        su = (0 if own else 2) + king; st = (2 if own else 0) + king
        us.append(su * 32 + (i if side == 0 else 31 - i)); th.append(st * 32 + (31 - i if side == 0 else i))
    return us, th

def main():
    net = json.load(open(sys.argv[1])); src = sys.argv[2]; cap = int(sys.argv[3]) if len(sys.argv) > 3 else 100000
    H, Q, W1, B1, W2 = net["H"], net["Q"], net["W1q"], net["B1q"], net["W2q"]
    files = sorted(glob.glob(os.path.join(src, "part-*.txt"))) if os.path.isdir(src) else [src]
    pos = []
    for f in files:
        for line in open(f):
            p = line.split("|")
            if len(p) >= 2 and len(p[1]) >= 34:
                pos.append(p[1])
                if len(pos) >= cap:
                    break
        if len(pos) >= cap:
            break
    # synthetic extremes: piece-count extremes on legal-ish squares (men off their crowning rank)
    def mk(bl, wl):
        s = ["."] * 32
        for i, ch in bl + wl:
            s[i] = ch
        return "".join(s)
    ext = [mk([(i, "b") for i in range(12)], [(31, "w")]), mk([(0, "b")], [(i, "w") for i in range(20, 32)]),
           mk([(i, "B") for i in range(12)], [(i, "W") for i in range(20, 32)]), mk([(i, "b") for i in range(12)], [(i, "w") for i in range(20, 32)]),
           mk([(i, "B") for i in range(20, 32)], [(i, "W") for i in range(12)]), mk([(i, "b") for i in range(16, 28)], [(i, "w") for i in range(4, 16)])]
    lo, hi = 10 ** 9, -10 ** 9; elo, ehi = 10 ** 9, -10 ** 9
    act = [[0, 0] for _ in range(H)]  # [count active-in-(0,Q), count samples]
    for k, t in enumerate(pos + [e + " b 0" for e in ext] + [e + " w 0" for e in ext]):
        board, side = t[:32], (0 if t[33] == "b" else 1)
        us, th = feats(board, side)
        for fl in (us, th):
            for j in range(H):
                a = B1[j] + sum(W1[f][j] for f in fl)
                if k < len(pos):
                    lo, hi = min(lo, a), max(hi, a)
                    act[j][1] += 1
                    if 0 < a < Q:
                        act[j][0] += 1
                else:
                    elo, ehi = min(elo, a), max(ehi, a)
    alive = sum(1 for c, n in act if c > 0 and c < n)
    tempos = sorted({W2[h] + W2[H + h] for h in range(H)})
    ok_swar = -115 <= lo and hi <= 115 and -115 <= elo and ehi <= 115
    print(f"NET={sys.argv[1]} H={H} Q={Q} K={net.get('K')} positions={len(pos)} alive={alive}/{H} "
          f"swar_data=[{lo},{hi}] swar_extremes=[{elo},{ehi}] SWAR={'PASS' if ok_swar else 'FAIL'} "
          f"tempos={tempos if len(tempos) < 4 else str(len(tempos)) + ' values'} "
          f"Lq_MSE={net.get('Lq_MSE')} L_mat={net.get('L_mat')} ratio={net.get('Lq_MSE', 0) / max(1e-9, net.get('L_mat', 1)):.4f}")
    print("active-share per neuron:", [round(c / max(1, n), 3) for c, n in act])

if __name__ == "__main__":
    main()
