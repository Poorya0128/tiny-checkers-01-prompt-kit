"""Paired rung-test pool. Runs (engine, tag, level, instance, seed) jobs, 8 at a time, one per logical CPU.
House seed is fixed per (seed, instance) by turning the instance into a scored one (futility null), so two
engines with the same seeds meet the same house variations, ballots and colours.
usage: python pool.py JOBSPEC [JOBSPEC ...]
  JOBSPEC = engine.py:tag:level:seeds   e.g.  v3.py:v3:nodes-32k+1:1-8
  env: GS_<tag>=... not used; extra engine env via EV_<tag>="K=V K2=V2"
"""
import hashlib, json, os, shutil, signal, subprocess, sys, time

KIT = os.environ.get("KIT", os.path.expanduser("~/tc/kit"))
PY = os.environ.get("PY313", "python3.13")
NCPU = int(os.environ.get("NCPU", "8"))

def prep(engine, tag, level, inst, seed):
    out = f"runs/P-{tag}-L{level}-s{seed}"
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out + "/data"); os.makedirs(out + "/state")
    gj = json.load(open(f"{KIT}/practice/trial-{inst}/input/env/gauntlet.json"))
    if level != "ALL":
        gj["ladder"]["levels"] = [l for l in gj["ladder"]["levels"] if l["id"] == level]
    gj["clock_ms"] = int(os.environ.get("CLOCK", "3000000"))
    gj["plan"]["target"]["futility"] = None
    gj["house_seed"] = hashlib.sha256(f"pair-{seed}".encode()).hexdigest()
    json.dump(gj, open(out + "/data/gauntlet.json", "w"))
    return out

def start(job, core, port):
    engine, tag, level, inst, seed = job
    out = prep(engine, tag, level, inst, seed)
    env = dict(os.environ, MAKEFUN_ENV_DATA_DIR=out + "/data", MAKEFUN_STATE_DIR=out + "/state",
               MAKEFUN_ENV_PORT=str(port), MAKEFUN_ENV_HOST="127.0.0.1")
    srv = subprocess.Popen(["taskset", "-c", str(core), "node", f"{KIT}/program/env/server.mjs"], env=env,
                           stdout=open(out + "/env.out", "w"), stderr=subprocess.STDOUT)
    for _ in range(400):
        if os.path.exists(out + "/state/ready"):
            break
        time.sleep(0.05)
    eenv = dict(os.environ, MAKEFUN_ENV_URL=f"http://127.0.0.1:{port}", MAKEFUN_TRIAL_SEED="1")
    eenv.pop("PYENV_VERSION", None)
    for kv in os.environ.get("EV_" + tag.replace("-", "_"), "").split():
        a, b = kv.split("=", 1); eenv[a] = b
    eng = subprocess.Popen(["taskset", "-c", str(core), PY, "-P", "-s", engine], env=eenv,
                           stdout=open(out + "/engine.out", "w"), stderr=open(out + "/engine.err", "w"))
    return {"job": job, "out": out, "srv": srv, "eng": eng, "t0": time.time(), "core": core}

def finish(r):
    r["srv"].send_signal(signal.SIGTERM); r["srv"].wait()
    calls = [json.loads(l) for l in open(r["out"] + "/state/calls.ndjson")]
    think = [c["think_ms"] for c in calls if c.get("think_ms") is not None]
    res = {"job": r["job"], "rc": r["eng"].returncode, "wall": round(time.time() - r["t0"], 1),
           "think_s": round(sum(think) / 1000, 1), "max_think_ms": max(think) if think else None}
    if r["job"][2] == "ALL":
        senv = dict(os.environ, MAKEFUN_OUTPUT_DIR=r["out"] + "/state/export",
                    MAKEFUN_REFERENCE_DIR=f"{KIT}/practice/trial-{r['job'][3]}/reference", MAKEFUN_SCORES_DIR=r["out"] + "/scores")
        sc = subprocess.run(["node", f"{KIT}/program/scorer/score.mjs"], env=senv, capture_output=True, text=True)
        res["score"] = (sc.stdout + sc.stderr).strip().replace("\n", " | ")
    json.dump(res, open(r["out"] + "/result.json", "w"))
    err = open(r["out"] + "/engine.err").read()[-300:]
    print(json.dumps(res), ("ERR " + err) if r["eng"].returncode else "", flush=True)

def main(specs):
    jobs = []
    for sp in specs:
        engine, tag, level, seeds = sp.split(":")
        a, b = map(int, seeds.split("-"))
        for s in range(a, b + 1):
            jobs.append((engine, tag, level, s % 7, s))
    running, free = [], list(range(NCPU))
    port = 19000
    while jobs or running:
        while jobs and free:
            core = free.pop(0); port += 1
            running.append(start(jobs.pop(0), core, port))
        time.sleep(1)
        for r in running[:]:
            if r["eng"].poll() is not None:
                finish(r); running.remove(r); free.append(r["core"])

if __name__ == "__main__":
    main(sys.argv[1:])
