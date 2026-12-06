import sys
from bench import bench
nodes = int(sys.argv[1])
files = sys.argv[2:]
best = {f: 0 for f in files}
sig = {}
for rep in range(3):
    for f in files:
        res, nps = bench(f, nodes, quiet=True)
        best[f] = max(best[f], nps)
        sig[f] = hash(repr(res)) & 0xffffff
base = best[files[0]]
for f in files:
    print(f"{f:28s} NPS {best[f]:9,.0f}  {100*(best[f]/base-1):+5.1f}%  sig {sig[f]:06x}{'  SAME' if sig[f]==sig[files[0]] else '  DIFF'}")
