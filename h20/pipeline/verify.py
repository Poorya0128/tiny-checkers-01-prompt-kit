#!/usr/bin/env python3
import argparse, glob, json, os, resource, subprocess, sys, time, warnings
from engine_loader import load_engine, EngineProxy, extract_source

EXPECTED_PERFT = [7, 49, 302, 1469, 7361, 36768]
DEV_DIR = "/home/hatch/tc/tiny-checkers-entry/.dev"

def perft(GEN, PROMO, pos, d):
    b, w, k, side, c = pos
    me, op = (b, w) if side == 0 else (w, b)
    moves = GEN(me, op, k, side)
    if d == 1:
        return len(moves)
    tot = 0
    for m in moves:
        f, t, cap, path = m
        me2 = me ^ f ^ t
        op2 = op & ~cap
        k2 = ((k ^ f) | t) if f & k else (k | t if t & PROMO[side] else k)
        k2 &= ~cap
        nb, nw = (me2, op2) if side == 0 else (op2, me2)
        tot += perft(GEN, PROMO, (nb, nw, k2, 1 - side, 0 if cap else c + 1), d - 1)
    return tot

def trainer_z(net, pos_text):
    H, Q = net["H"], net["Q"]
    W1q, B1q, Pq, W2q, B2q = net["W1q"], net["B1q"], net["Pq"], net["W2q"], net["B2q"]
    buckets = net.get("buckets", 1)
    screlu = net.get("screlu", 0)
    arch = net.get("arch", "single")
    f = pos_text.split()
    board, side = f[0], (0 if f[1] == "b" else 1)

    if arch == "twotower":
        # Two-tower: shared W1q(120, H) applied from side perspective (us) and opp perspective (them)
        # B1q(H), W2q(buckets, 2*H), B2q(buckets), optional Pq(120)
        acc_us = B1q[:]
        acc_th = B1q[:]
        ps = 0
        cnt = 0
        kcnt = 0
        for i, ch in enumerate(board):
            if ch == ".":
                continue
            cnt += 1
            is_king = ch.isupper()
            if is_king:
                kcnt += 1
            is_black = ch.lower() == "b"
            own_us = (is_black == (side == 0))
            j_us = i if side == 0 else 31 - i
            j_th = 31 - i if side == 0 else i
            # feature index: own_man=0..31, own_king=32..63, opp_man=64..95, opp_king=96..127 (or 120 with dead dropped)
            # Wait: check feat_map in net if 120 or 128
            set_us = (0 if own_us else 2) + (1 if is_king else 0)
            set_th = (2 if own_us else 0) + (1 if is_king else 0)
            f_us = set_us * 32 + j_us
            f_th = set_th * 32 + j_th
            for jj in range(H):
                acc_us[jj] += W1q[f_us][jj]
                acc_th[jj] += W1q[f_th][jj]
            if Pq:
                ps += Pq[f_us]
        if net.get("phase_buckets"):
            ph = 2 * cnt - kcnt
            b = (ph > net["bt1"]) + (ph > net["bt2"])
        else:
            b = ((cnt > 8) + (cnt > 15)) if buckets == 3 else (min(buckets - 1, cnt // 6) if buckets > 1 else 0)
        w2 = W2q[b] if buckets > 1 else W2q
        b2 = B2q[b] if buckets > 1 else B2q
        z = 0
        for jj in range(H):
            a = min(max(acc_us[jj], 0), Q)
            z += w2[jj] * (a * a if screlu else a)
        for jj in range(H):
            a = min(max(acc_th[jj], 0), Q)
            z += w2[H + jj] * (a * a if screlu else a)
        div = (Q * Q) if screlu else Q
        z_out = z // div
        return z_out + 4 * ps + b2

    acc = B1q[:]
    ps = 0
    cnt = 0
    for i, ch in enumerate(board):
        if ch == ".":
            continue
        cnt += 1
        is_king = ch.isupper()
        own = (ch.lower() == "b") == (side == 0)
        s = (0 if own else 2) + (1 if is_king else 0)
        j = i if side == 0 else 31 - i
        feat = s * 32 + j
        wf = W1q[feat]
        for jj in range(H):
            acc[jj] += wf[jj]
        ps += Pq[feat]
    b = min(buckets - 1, cnt // 6) if buckets > 1 else 0
    w2 = W2q[b] if buckets > 1 else W2q
    b2 = B2q[b] if buckets > 1 else B2q
    if screlu:
        # match train_cpp2.cpp line 385 if old, or exact Q*Q
        z = sum(w2[j] * (min(max(acc[j], 0), Q) ** 2 // Q) for j in range(H))
        return z // Q + 4 * ps + b2
    return sum(w2[j] * min(max(acc[j], 0), Q) for j in range(H)) // Q + 4 * ps + b2

def mirror(pos_text):
    f = pos_text.split()
    board, side = f[0], f[1]
    swap = {"b": "w", "w": "b", "B": "W", "W": "B", ".": "."}
    nb = [swap[ch] for ch in reversed(board)]
    return "".join(nb) + " " + ("w" if side == "b" else "b") + " " + f[2]

def sample_positions(limit=1000):
    positions = []
    seen = set()
    for path in sorted(glob.glob(os.path.join(DEV_DIR, "data/s1/part-*.txt"))):
        for line in open(path):
            parts = line.rstrip("\n").split("|")
            if len(parts) != 6:
                continue
            gi, pos, plies, score, depth, result = parts
            if int(depth) < 4 or abs(int(score)) > 3000 or pos in seen:
                continue
            seen.add(pos)
            if int(gi) % 10 == 9:
                positions.append(pos)
                if len(positions) >= limit:
                    return positions
    return positions

def run_bench(ep, limit=50, nodes=16000):
    lines = [l.strip() for l in open(os.path.join(DEV_DIR, "bench.txt")) if l.strip()][:limit]
    PARSE, THINK, SQ = ep["PARSE"], ep["THINK"], ep["SQ"]
    TT, H = ep["TT"], ep.get("H")
    total_nodes = 0
    moves = []
    t0 = time.perf_counter()
    for line in lines:
        pos_s, plies = line.rsplit("|", 1)
        pos = PARSE(pos_s)
        TT.clear()
        if H is not None:
            if isinstance(H, dict):
                H.clear()
            else:
                for hr in H:
                    hr[:] = [0] * len(hr)
        if "KIL" in ep:
            KIL = ep["KIL"]
            if isinstance(KIL, dict):
                KIL.clear()
            else:
                for i in range(len(KIL)):
                    KIL[i] = [None, None]
        ep.set("ME", pos[3])
        ep.set("DR", 0)
        res = THINK(pos, int(plies), nodes)
        best, used = res[0], res[1]
        total_nodes += used
        moves.append("".join(map(SQ.get, best[3])))
    dt = time.perf_counter() - t0
    return moves, total_nodes, dt

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("engine")
    ap.add_argument("--names", default=None)
    ap.add_argument("--net", default=None)
    ap.add_argument("--ref", default=None)
    ap.add_argument("--ref-names", default=None)
    ap.add_argument("--bench-n", type=int, default=50)
    ap.add_argument("--bench-nodes", type=int, default=16000)
    ap.add_argument("--skip-det", action="store_true")
    ap.add_argument("--skip-perft", action="store_true")
    ap.add_argument("--skip-net", action="store_true")
    args = ap.parse_args()

    raw_bytes = os.path.getsize(args.engine)
    # Compile check with warnings as errors
    raw_text = open(args.engine, "rb").read().decode("latin-1")
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        compile(raw_text, args.engine, "exec")

    M, names, src = load_engine(args.engine, args.names)
    ep = EngineProxy(M, names)

    perft_ok = True
    if not args.skip_perft:
        start = ep["PARSE"]("bbbbbbbbbbbb........wwwwwwwwwwww b 0")
        bad = 0
        for d in range(1, 7):
            got = perft(ep["GEN"], ep["PROMO"], start, d)
            if got != EXPECTED_PERFT[d - 1]:
                bad += 1
                print(f"PERFT MISMATCH d={d} got={got} want={EXPECTED_PERFT[d-1]}")
        perft_ok = (bad == 0)

    exact_ok = sym_ok = None
    if not args.skip_net:
        pos_list = sample_positions(1000)
        PARSE = ep["PARSE"]
        try:
            NNEVAL = ep["NNEVAL"]
        except KeyError:
            _EVAL, _mkacc = ep["EVAL"], ep["mkacc"]
            NNEVAL = lambda b, w, k, side: _EVAL(side, 0, 0, 0, _mkacc(b, w, k))
        if args.net:
            net = json.load(open(args.net))
            bad_e = 0
            for pos in pos_list:
                b, w, k, side, c = PARSE(pos)
                ez = NNEVAL(b, w, k, side)
                tz = trainer_z(net, pos)
                if ez != tz:
                    bad_e += 1
                    if bad_e <= 3:
                        print(f"EXACT MISMATCH {pos}: engine={ez} trainer={tz}")
            exact_ok = f"{len(pos_list)-bad_e}/{len(pos_list)}"
        bad_s = 0
        for pos in pos_list:
            b, w, k, side, c = PARSE(pos)
            b2, w2, k2, side2, c2 = PARSE(mirror(pos))
            if NNEVAL(b, w, k, side) != NNEVAL(b2, w2, k2, side2):
                bad_s += 1
                if bad_s <= 3:
                    print(f"SYM MISMATCH {pos}")
        sym_ok = f"{len(pos_list)-bad_s}/{len(pos_list)}"

    moves, total_nodes, dt = run_bench(ep, args.bench_n, args.bench_nodes)
    nps = total_nodes / dt

    match_str = "n/a"
    if args.ref:
        Mr, nr, _ = load_engine(args.ref, args.ref_names)
        epr = EngineProxy(Mr, nr)
        ref_moves, _, _ = run_bench(epr, args.bench_n, args.bench_nodes)
        m = sum(1 for a, b in zip(moves, ref_moves) if a == b)
        match_str = f"{m}/{len(moves)}"

    det_ok = "skipped"
    if not args.skip_det:
        cmd = [sys.executable, __file__, args.engine, "--bench-n", "20", "--skip-det", "--skip-perft", "--skip-net"]
        if args.names:
            cmd += ["--names", args.names]
        r1 = subprocess.check_output(cmd, text=True)
        r2 = subprocess.check_output(cmd, text=True)
        # compare move hashes
        h1 = [l for l in r1.splitlines() if l.startswith("MOVES_HASH=")][0]
        h2 = [l for l in r2.splitlines() if l.startswith("MOVES_HASH=")][0]
        det_ok = "PASS" if h1 == h2 else "FAIL"

    rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
    import hashlib
    mh = hashlib.sha256(",".join(moves).encode()).hexdigest()[:12]
    print(f"FILE={args.engine} bytes={raw_bytes} perft={'PASS' if perft_ok else 'FAIL'} exact={exact_ok} sym={sym_ok} nps={nps:.0f} nodes={total_nodes} dt={dt:.3f}s match={match_str} det={det_ok} rss_mb={rss_mb:.1f}")
    print(f"MOVES_HASH={mh}")

if __name__ == "__main__":
    main()
