#!/usr/bin/env python3
"""Interleaved solo-CPU NPS audit (process_time), paired median ratio vs a reference engine.
usage: nps_audit.py <rounds> <nodes_per_pos> <ref.py> <eng2.py> [eng3.py ...]
Each engine runs in its own subprocess per round (fresh import), order rotated per round.
"""
import json, os, subprocess, sys, statistics

CHILD = r'''
import sys, time, gc, json
import os; sys.path.insert(0, os.environ.get("PIPELINE_DIR", "pipeline"))
gc.disable()
from engine_loader import load_engine, EngineProxy
M, names, _ = load_engine(sys.argv[1], None)
ep = EngineProxy(M, names)
lines = [l.strip() for l in open(os.environ.get("BENCH", "bench.txt")) if l.strip()]
nodes = int(sys.argv[2]); tot = 0; cpu = 0.0
for line in lines:
    pos_s, plies = line.rsplit("|", 1)
    pos = ep["PARSE"](pos_s); ep["TT"].clear()
    for hr in ep["H"]: hr[:] = [0] * len(hr)
    ep.set("ME", pos[3]); ep.set("DR", 0)
    t0 = time.process_time(); r = ep["THINK"](pos, int(plies), nodes); cpu += time.process_time() - t0
    tot += r[1]
print(json.dumps({"nodes": tot, "cpu": cpu}))
'''

def run(eng, nodes):
    out = subprocess.check_output([sys.executable, "-c", CHILD, eng, str(nodes)], text=True)
    return json.loads(out.strip().splitlines()[-1])

if __name__ == "__main__":
    rounds, nodes = int(sys.argv[1]), int(sys.argv[2])
    engs = sys.argv[3:]
    res = {e: [] for e in engs}
    for r in range(rounds):
        order = engs[r % len(engs):] + engs[:r % len(engs)]
        for e in order:
            d = run(e, nodes)
            res[e].append(d["nodes"] / d["cpu"])
            res[e + "#nodes"] = d["nodes"]
    ref = engs[0]
    for e in engs:
        ratios = [a / b for a, b in zip(res[e], res[ref])]
        print(f"{os.path.basename(e):28s} median_nps={statistics.median(res[e]):9.0f} paired_median_ratio_vs_{os.path.basename(ref)}={statistics.median(ratios):.4f} ({(statistics.median(ratios)-1)*100:+.2f}%) nodes={res[e + '#nodes']} rounds={[round(x) for x in res[e]]}")
