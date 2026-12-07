#!/usr/bin/env python3
"""Live-only trial runner on the kit's real env + scorer (no replay pass).
usage: trial.py <main.py> <trial_idx 0-6> <port> <outdir> [house_trial_seed_hex]
Prints one JSON line: elo, W/D/L, spare, bot_think_s (sum of env think_ms), max_move_s, bot_cpu_s, wall_s.
"""
import json, os, resource, subprocess, sys, time

KIT = os.environ.get("KIT", "tiny-checkers-01-run-20261201-kit")
PY = os.environ.get("PY313", "python3")
SERVER = os.environ.get("SERVER", "server_seeded.mjs")

def main():
    bot, k, port, out = os.path.abspath(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    seed = sys.argv[5] if len(sys.argv) > 5 else None
    import shutil; shutil.rmtree(out, ignore_errors=True); os.makedirs(out, exist_ok=True)
    st = os.path.join(out, "state")
    os.makedirs(st, exist_ok=True)
    env = dict(os.environ, MAKEFUN_STATE_DIR=st, MAKEFUN_ENV_DATA_DIR=f"{KIT}/practice/trial-{k}/input/env",
               MAKEFUN_ENV_PORT=str(port), MAKEFUN_ENV_HOST="127.0.0.1")
    if seed:
        env["HOUSE_TRIAL_SEED"] = seed
    srv = subprocess.Popen(["node", SERVER], env=env, stdout=subprocess.DEVNULL, stderr=open(os.path.join(out, "env.err"), "w"))
    for _ in range(200):
        if os.path.exists(os.path.join(st, "ready")):
            break
        time.sleep(0.05)
    benv = {"PATH": os.environ["PATH"], "HOME": os.environ.get("HOME", "/tmp"),
            "MAKEFUN_ENV_URL": f"http://127.0.0.1:{port}", "MAKEFUN_TRIAL_SEED": "00" * 32,
            "MAKEFUN_PROMPT_FILE": f"{KIT}/practice/trial-{k}/input/prompt.txt"}
    t0 = time.time()
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    bp = subprocess.run([PY, "-P", "-s", bot], env=benv, cwd=os.path.dirname(os.path.abspath(bot)),
                        stdout=open(os.path.join(out, "bot.out"), "w"), stderr=open(os.path.join(out, "bot.err"), "w"))
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    wall = time.time() - t0
    srv.terminate(); srv.wait(timeout=60)
    sc = os.path.join(out, "scores")
    senv = dict(os.environ, MAKEFUN_OUTPUT_DIR=os.path.join(st, "export"),
                MAKEFUN_REFERENCE_DIR=f"{KIT}/practice/trial-{k}/reference", MAKEFUN_SCORES_DIR=sc)
    subprocess.run(["node", f"{KIT}/program/scorer/score.mjs"], env=senv, stdout=subprocess.DEVNULL, check=True)
    scores = json.load(open(os.path.join(sc, "scores.json")))
    think = [json.loads(l).get("think_ms") for l in open(os.path.join(st, "calls.ndjson"))]
    think = [t for t in think if t is not None]
    state = json.load(open(os.path.join(st, "export", "state.json")))
    games = [(g["level"], g["colour"], g["outcome"], g["reason"], len(g["moves"])) for g in state["games"]]
    print(json.dumps({"bot": bot, "trial": k, "seed": state.get("house_trial_seed"), "rc": bp.returncode,
                      "elo": scores["elo"], "W": scores["wins"], "D": scores["draws"], "L": scores["losses"],
                      "spare": scores["spare_plies"], "bot_think_s": round(sum(think) / 1000, 2),
                      "max_move_s": round(max(think) / 1000, 3) if think else None,
                      "bot_cpu_s": round((r1.ru_utime + r1.ru_stime) - (r0.ru_utime + r0.ru_stime), 2),
                      "wall_s": round(wall, 1), "games": games}))

if __name__ == "__main__":
    main()
