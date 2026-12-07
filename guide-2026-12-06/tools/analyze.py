import json, sys, glob, collections
from eng import load, moves, make, postext
ns = load(__import__("os").environ.get("ENGINE", "../engines/engine-v3-src.py"))
NAME = lambda m: "".join(map(ns["SQ"].get, m[3]))

def replay(g):
    pos = ns["PARSE"](g["start_position"])
    hist = [pos]
    for mv in g["moves"]:
        ms = [m for m in moves(ns, pos) if NAME(m) == mv]
        assert ms, (mv, postext(ns, pos))
        pos = make(ns, pos, ms[0])
        hist.append(pos)
    return hist

def mat(pos, me_black):
    b, w, k, side, c = pos
    bm, bk = (b & ~k).bit_count(), (b & k).bit_count()
    wm, wk = (w & ~k).bit_count(), (w & k).bit_count()
    mine = (bm, bk) if me_black else (wm, wk)
    theirs = (wm, wk) if me_black else (bm, bk)
    return mine, theirs

if __name__ == "__main__":
    lvl = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    stats = collections.Counter()
    for f in sorted(glob.glob(sys.argv[1])):
        s = json.load(open(f))
        for g in s["games"]:
            if g["level"] != lvl or not g["moves"]:
                continue
            h = replay(g)
            me_black = g["colour"] == "black"
            fin = mat(h[-1], me_black)
            # material diff (men=1, kings=1.3) over time
            def diff(p):
                (a, b2), (c, d) = mat(p, me_black)
                return round(a + 1.3 * b2 - c - 1.3 * d, 1)
            traj = [diff(h[i]) for i in range(0, len(h), 20)]
            print(f"{g['game']:2d} {g['colour'][0]} {g['outcome']:4s} {g['reason']:10s} plies {len(g['moves']):3d} final me{fin[0]} them{fin[1]} traj {traj}")
            stats[(g["outcome"], fin[0][0] + fin[0][1] - fin[1][0] - fin[1][1])] += 1
    print(stats)
