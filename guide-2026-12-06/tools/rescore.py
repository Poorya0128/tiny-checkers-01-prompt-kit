import glob, json, os, re, subprocess, sys
KIT = os.environ.get("KIT", os.path.expanduser("~/tc/kit"))
for d in sorted(glob.glob("runs/P-*-LALL-s*")):
    r = json.load(open(d + "/result.json"))
    if re.search(r"elo \d+", r.get("score", "")): continue
    st = json.load(open(d + "/state/export/state.json"))
    st["house_trial_seed"] = "0" * 64
    os.makedirs(d + "/rs", exist_ok=True)
    json.dump(st, open(d + "/rs/state.json", "w"))
    senv = dict(os.environ, MAKEFUN_OUTPUT_DIR=d + "/rs", MAKEFUN_REFERENCE_DIR=f"{KIT}/practice/trial-{r['job'][3]}/reference", MAKEFUN_SCORES_DIR=d + "/scores")
    sc = subprocess.run(["node", f"{KIT}/program/scorer/score.mjs"], env=senv, capture_output=True, text=True)
    r["score"] = (sc.stdout + sc.stderr).strip().replace("\n", " | ")
    json.dump(r, open(d + "/result.json", "w"))
