import sys, time, hashlib
from play import *

def bench(path, nodes=16000, n=104, step=2, quiet=False):
    ns = load(path)
    lines = open("bench.txt").read().split("\n")[:-1][: n * step : step]
    tot_nodes = 0
    t0 = time.perf_counter()
    res = []
    for ln in lines:
        p, g = ln.split("|")
        pos = ns["PARSE"](p)
        reset(ns)
        ns["ME"] = pos[3]
        ns["DR"] = 0
        r = ns["THINK"](pos, int(g), nodes)
        best, used, score = r[0], r[1], r[-1]
        tot_nodes += used
        res.append((ns["NAME"](best) if "NAME" in ns else "".join(map(ns["SQ"].get, best[3])), score, used))
    dt = time.perf_counter() - t0
    h = hashlib.md5(repr(res).encode()).hexdigest()[:10]
    if not quiet:
        print(f"{path}: {len(lines)} pos, nodes {tot_nodes}, {dt:.2f}s, NPS {tot_nodes/dt:,.0f}, sig {h}")
    return res, tot_nodes / dt

if __name__ == "__main__":
    nodes = int(sys.argv[1])
    for p in sys.argv[2:]:
        bench(p, nodes)
