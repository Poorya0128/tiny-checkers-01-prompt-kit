#!/usr/bin/env python3
"""Paired comparison of two eval_l8(_v2).mjs --save-json files on the same ballots.
usage: paired.py A.json B.json            -> A minus B
       paired.py --combined A8.json B8.json A9.json B9.json   -> equal-weight L8+L9 combined gate number
Prints mean pair-score difference, its SE, z, and pairs won/tied/lost.
"""
import json, math, sys

def load(p):
    return {r.get("ballot", i): r["pairScore"] for i, r in enumerate(json.load(open(p))["results"])}

def diff(a, b):
    A, B = load(a), load(b)
    d = [A[k] - B[k] for k in sorted(set(A) & set(B))]
    n = len(d); m = sum(d) / n
    se = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1)) / math.sqrt(n)
    return m, se, n, sum(x > 0 for x in d), sum(x == 0 for x in d), sum(x < 0 for x in d)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--combined":
        m8, s8, *_ = diff(a[1], a[2]); m9, s9, *_ = diff(a[3], a[4])
        m, s = (m8 + m9) / 2, math.sqrt(s8 ** 2 + s9 ** 2) / 2
        print(f"L8 {m8:+.4f}+-{s8:.4f}  L9 {m9:+.4f}+-{s9:.4f}  COMBINED {m:+.4f}+-{s:.4f} z={m / s:+.2f}")
    else:
        m, se, n, w, t, l = diff(a[0], a[1])
        print(f"{a[0]} - {a[1]}: dmean={m:+.4f} se={se:.4f} z={m / se if se else 0:+.2f} pairs +/=/-={w}/{t}/{l} n={n}")
