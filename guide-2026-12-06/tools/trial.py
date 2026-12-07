"""Run one local ladder trial: kit env server + engine pinned to one core, then the kit scorer.
usage: python trial.py <engine.py> <instance 0-6> <core> <outdir>
"""
import json, os, shutil, signal, subprocess, sys, time

KIT = os.environ.get("KIT", os.path.expanduser("~/tc/kit"))  # unpacked kit dir (has program/ and practice/)
PY = os.environ.get("PY313", "python3.13")  # Python 3.13 used to run the engine

def run(engine, inst, core, out):
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out + "/data")
    os.makedirs(out + "/state")
    gj = json.load(open(f"{KIT}/practice/trial-{inst}/input/env/gauntlet.json"))
    if os.environ.get("LEVELS"):
        keep = os.environ["LEVELS"].split(",")
        gj["ladder"]["levels"] = [l for l in gj["ladder"]["levels"] if l["id"] in keep]
    if os.environ.get("CLOCK"):
        gj["clock_ms"] = int(os.environ["CLOCK"])
    json.dump(gj, open(out + "/data/gauntlet.json", "w"))
    port = 18000 + int(core) * 10 + int(inst)
    env = dict(os.environ, MAKEFUN_ENV_DATA_DIR=out + "/data", MAKEFUN_STATE_DIR=out + "/state",
               MAKEFUN_ENV_PORT=str(port), MAKEFUN_ENV_HOST="127.0.0.1")
    srv = subprocess.Popen(["taskset", "-c", str(core), "node", f"{KIT}/program/env/server.mjs"], env=env,
                           stdout=open(out + "/env.out", "w"), stderr=subprocess.STDOUT)
    for _ in range(200):
        if os.path.exists(out + "/state/ready"):
            break
        time.sleep(0.05)
    t0 = time.time()
    eenv = dict(os.environ, MAKEFUN_ENV_URL=f"http://127.0.0.1:{port}", MAKEFUN_TRIAL_SEED="1")
    eenv.pop("PYENV_VERSION", None)
    for kv in os.environ.get("EVARS", "").split():
        a, b = kv.split("=", 1); eenv[a] = b
    p = subprocess.run(["taskset", "-c", str(core), PY, "-P", "-s", engine], env=eenv,
                       stdout=open(out + "/engine.out", "w"), stderr=open(out + "/engine.err", "w"), timeout=1410)
    wall = time.time() - t0
    srv.send_signal(signal.SIGTERM)
    srv.wait()
    senv = dict(os.environ, MAKEFUN_OUTPUT_DIR=out + "/state/export",
                MAKEFUN_REFERENCE_DIR=f"{KIT}/practice/trial-{inst}/reference", MAKEFUN_SCORES_DIR=out + "/scores")
    s = subprocess.run(["node", f"{KIT}/program/scorer/score.mjs"], env=senv, capture_output=True, text=True)
    calls = [json.loads(l) for l in open(out + "/state/calls.ndjson")]
    think = [c["think_ms"] for c in calls if c.get("think_ms") is not None]
    state = json.load(open(out + "/state/export/state.json"))
    games = []
    for g in state["games"]:
        games.append((g.get("level"), g.get("outcome"), g.get("reason"), len(g.get("moves", []))))
    res = {"engine": engine, "inst": inst, "rc": p.returncode, "wall": round(wall, 1),
           "think_s": round(sum(think) / 1000, 1), "max_think_ms": max(think) if think else None,
           "score": s.stdout.strip(), "err": s.stderr.strip(), "games": games}
    json.dump(res, open(out + "/result.json", "w"))
    print(json.dumps({k: res[k] for k in ("engine", "inst", "rc", "wall", "think_s", "max_think_ms", "score", "err")}))
    return res

if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
