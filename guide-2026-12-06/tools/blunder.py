"""For lost L8 games: find our moves where a 10x deeper search disagrees strongly. usage: python blunder.py NODES_DEEP"""
import glob, json, sys
from multiprocessing import Pool
from eng import load, moves, make, postext

ENG = "engine-v2-champion.py"

def mat(pos, me_black):
    b, w, k, side, c = pos
    return (b.bit_count() - w.bit_count()) * (1 if me_black else -1)

def job(args):
    ns = load(ENG)
    NAME = lambda m: "".join(map(ns["SQ"].get, m[3]))
    g, deep = args
    me_black = g["colour"] == "black"
    pos = ns["PARSE"](g["start_position"])
    hist = []
    for i, mv in enumerate(g["moves"]):
        ms = moves(ns, pos)
        m = [x for x in ms if NAME(x) == mv][0]
        mine = (pos[3] == 0) == me_black
        hist.append((pos, m, mine, len(ms), i))
        pos = make(ns, pos, m)
    # first ply where material <= start-2 (start is -1 for us)
    m0 = mat(hist[0][0], me_black)
    crash = next((i for i, h in enumerate(hist) if mat(h[0], me_black) <= m0 - 2), len(hist))
    cands = [h for h in hist[:crash] if h[2] and h[3] > 1][-8:]
    out = []
    for pos, m, mine, nl, i in cands:
        def srch(p, n):
            ns["TT"].clear(); ns["H"].clear()
            ns["ME"] = pos[3]; ns["DR"] = 20
            return ns["THINK"](p, i, n)
        bm, _, dpt, sc = srch(pos, deep)
        if bm == m:
            out.append((i, "same", sc, sc, dpt)); continue
        after = make(ns, pos, m)
        _, _, d2, sc2 = srch(after, deep)
        out.append((i, "diff", sc, -sc2, dpt))
    return g["game"], g["colour"], crash, len(g["moves"]), out

if __name__ == "__main__":
    deep = int(sys.argv[1])
    G = []
    for f in sorted(glob.glob("runs/L8-base*/state/export/state.json")):
        for g in json.load(open(f))["games"]:
            if g["outcome"] == "loss":
                G.append(g)
    G = G[:24]
    with Pool(8) as p:
        res = p.map(job, [(g, deep) for g in G])
    nb = 0
    big = 0
    for gid, col, crash, n, out in res:
        bl = [(i, a, b) for i, kind, a, b, d in out if kind == "diff" and a - b >= 60]
        nb += bool(bl)
        big += bool([x for x in bl if x[1] - x[2] >= 150])
        print(gid, col[0], "crash@", crash, "/", n, "deep-disagree(>=60cp):", [(i, a, b) for i, a, b in bl])
    print(f"losses analysed {len(res)}; with a >=60cp deep-search improvement before the crash: {nb}; >=150cp: {big}")
