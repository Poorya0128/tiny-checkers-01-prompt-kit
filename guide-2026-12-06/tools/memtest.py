"""Peak RSS when the TT fills to 1M entries without clearing. usage: MAKEFUN_ENV_URL=x python memtest.py <engine.py>"""
import sys, resource, gc
from play import load

ns = load(sys.argv[1])
gc.disable()
lines = [l for l in open("bench.txt").read().split("\n") if l]
i = 0
while len(ns["TT"]) < 1_000_000:
    p, g = lines[i % len(lines)].split("|")
    pos = ns["PARSE"](p)
    ns["ME"] = pos[3]
    ns["DR"] = 0
    ns["THINK"](pos, int(g), 140000)
    i += 1
print(sys.argv[1], "TT", len(ns["TT"]), "after", i, "searches; peak RSS",
      resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, "MB")
