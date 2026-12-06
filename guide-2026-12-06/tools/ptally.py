"""Tally paired runs. usage: python ptally.py LEVEL TAG [TAG ...]   (first TAG is the reference for paired diffs)"""
import glob, json, math, re, sys

def games(tag, level):
    out = {}
    for d in glob.glob(f"runs/P-{tag}-L{level}-s*"):
        f = d + "/state/export/state.json"
        try:
            s = json.load(open(f))
        except OSError:
            continue
        seed = int(re.search(r"-s(\d+)$", d).group(1))
        for g in s["games"]:
            out[(seed, g["game"])] = {"win": 1.0, "draw": 0.5, "loss": 0.0}[g["outcome"]]
    return out

def stats(v):
    n = len(v)
    m = sum(v) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in v) / max(1, n - 1))
    return n, m, sd / math.sqrt(n)

def elo(s):
    s = min(max(s, 1e-3), 1 - 1e-3)
    return -400 * math.log10(1 / s - 1)

if __name__ == "__main__":
    level, tags = sys.argv[1], sys.argv[2:]
    G = {t: games(t, level) for t in tags}
    ref = G[tags[0]]
    for t in tags:
        g = G[t]
        if not g:
            print(f"{t:22s} no games"); continue
        v = list(g.values())
        n, m, se = stats(v)
        w = sum(x == 1 for x in v); d = sum(x == 0.5 for x in v); l = n - w - d
        line = f"{t:22s} n={n:4d} W{w:4d} D{d:4d} L{l:4d}  score {m:.3f} ± {se:.3f}  (Δelo vs 50% {elo(m):+5.0f})"
        if t != tags[0]:
            common = sorted(set(g) & set(ref))
            if common:
                diff = [g[k] - ref[k] for k in common]
                nn, md, sed = stats(diff)
                line += f"   paired vs {tags[0]}: {md:+.3f} ± {sed:.3f} over {nn}"
        print(line)
