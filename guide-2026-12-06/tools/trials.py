"""Run several trials in parallel, one per core. usage: python trials.py <engine> <tag> <core:inst> [<core:inst> ...]"""
import json, subprocess, sys

eng, tag = sys.argv[1], sys.argv[2]
procs = []
for ci in sys.argv[3:]:
    core, inst = ci.split(":")
    out = f"runs/{tag}-i{inst}-c{core}"
    procs.append(subprocess.Popen([sys.executable, "trial.py", eng, inst, core, out]))
for p in procs:
    p.wait()
