import sys, math
def rd(t):
    return {int(l.split("|")[0]): float(l.split("|")[1]) for l in open(f"res/{t}.txt")}
ref = rd(sys.argv[1])
for t in sys.argv[1:]:
    g = rd(t); v = list(g.values()); n = len(v); m = sum(v) / n
    se = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1) / n)
    line = f"{t:14s} n={n:5d} W{sum(x==1 for x in v):4d} D{sum(x==.5 for x in v):4d} L{sum(x==0 for x in v):4d} score {m:.3f} ± {se:.3f}"
    if t != sys.argv[1]:
        c = sorted(set(g) & set(ref)); d = [g[k] - ref[k] for k in c]; md = sum(d) / len(d)
        sd = math.sqrt(sum((x - md) ** 2 for x in d) / (len(d) - 1) / len(d))
        line += f"  paired {md:+.3f} ± {sd:.3f}"
    print(line)
