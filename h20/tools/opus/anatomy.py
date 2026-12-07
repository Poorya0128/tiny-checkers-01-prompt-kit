#!/usr/bin/env python3
"""Draw/loss anatomy from an eval_l8.mjs --save-json file (final position, reason, material)."""
import json, sys, collections

def mat(final, black_is_us):
    sq = final.split()[0]
    bm, bk, wm, wk = sq.count("b"), sq.count("B"), sq.count("w"), sq.count("W")
    return ((bm, bk), (wm, wk)) if black_is_us else ((wm, wk), (bm, bk))

for path in sys.argv[1:]:
    j = json.load(open(path))
    rows = []
    for r in j["results"]:
        for key, black in (("g1", True), ("g2", False)):
            g = r[key]
            us, th = mat(g["final"], black)
            rows.append((g["score"], g["reason"], us, th, g["plies"]))
    print(f"== {path}: {len(rows)} games")
    for res in (1.0, 0.5, 0.0):
        sub = [x for x in rows if x[0] == res]
        reasons = collections.Counter(x[1] for x in sub)
        print(f" result={res}: n={len(sub)} reasons={dict(reasons)} mean_plies={sum(x[4] for x in sub)/max(1,len(sub)):.0f}")
    draws = [x for x in rows if x[0] == 0.5]
    def cls(x):
        (um, uk), (tm, tk) = x[2], x[3]
        du = um + uk - tm - tk
        kings_only = um == 0 and tm == 0
        return ("UP" if du > 0 else "DOWN" if du < 0 else "EVEN") + ("_kingsonly" if kings_only else "_men")
    c = collections.Counter(cls(x) for x in draws)
    print(" draws by final material (us vs them):", dict(sorted(c.items())))
    tot = collections.Counter(f"{x[2][0]+x[2][1]}v{x[3][0]+x[3][1]}" for x in draws)
    print(" draw piece counts us v them (top 12):", tot.most_common(12))
    up = [x for x in draws if (x[2][0] + x[2][1]) > (x[3][0] + x[3][1])]
    print(f" draws where we are UP material at the end: {len(up)}  e.g. {[(x[2], x[3]) for x in up[:8]]}")
