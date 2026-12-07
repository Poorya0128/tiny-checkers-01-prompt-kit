import json, glob, sys, collections, math

def tally(pattern):
    c = collections.Counter()
    for f in sorted(glob.glob(pattern + "/state/export/state.json")):
        s = json.load(open(f))
        for g in s["games"]:
            c[g["outcome"]] += 1
            c["lv%s" % g["level"]] += 0
    n = c["win"] + c["draw"] + c["loss"]
    sc = (c["win"] + 0.5 * c["draw"]) / n if n else 0
    var = (c["win"] * (1 - sc) ** 2 + c["draw"] * (0.5 - sc) ** 2 + c["loss"] * sc ** 2) / max(1, n - 1)
    se = math.sqrt(var / max(1, n))
    return n, c["win"], c["draw"], c["loss"], sc, se

if __name__ == "__main__":
    for p in sys.argv[1:]:
        n, w, d, l, sc, se = tally(p)
        print(f"{p:28s} n={n:3d} W{w:3d} D{d:3d} L{l:3d}  score {sc:.3f} ± {se:.3f}")
