import glob, json, re, sys, math
def elos(tag):
    out = {}
    for d in glob.glob(f"runs/P-{tag}-LALL-s*"):
        try: r = json.load(open(d + "/result.json"))
        except OSError: continue
        m = re.search(r"elo (\d+)", r.get("score", ""))
        if m: out[int(re.search(r"-s(\d+)$", d).group(1))] = (int(m.group(1)), r["think_s"])
    return out
tags = sys.argv[1:]; ref = elos(tags[0])
for t in tags:
    e = elos(t); v = [x[0] for x in e.values()]
    if not v: print(t, "none"); continue
    m = sum(v) / len(v); se = math.sqrt(sum((x - m) ** 2 for x in v) / max(1, len(v) - 1) / len(v))
    line = f"{t:10s} trials {len(v):2d} mean Elo {m:7.1f} ± {se:4.1f}  max think {max(x[1] for x in e.values()):.0f}s"
    if t != tags[0]:
        c = sorted(set(e) & set(ref)); d = [e[k][0] - ref[k][0] for k in c]
        if len(d) > 1:
            md = sum(d) / len(d); sd = math.sqrt(sum((x - md) ** 2 for x in d) / (len(d) - 1) / len(d))
            line += f"   paired vs {tags[0]}: {md:+.1f} ± {sd:.1f} over {len(d)}"
    print(line)
