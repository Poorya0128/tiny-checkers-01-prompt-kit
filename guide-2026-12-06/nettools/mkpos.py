"""Collect quiet positions from all recorded games (+ short random walks), write features + teacher eval.
usage: python mkpos.py out.bin [walks_per_pos]"""
import glob, json, random, struct, sys
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__file__), "..", "tools"))
from eng import load, moves, make

ns = load(__import__("os").environ.get("ENGINE", __import__("os").path.join(__import__("os").path.dirname(__file__), "..", "engines", "engine-v4-src.py")))
P = ns["P"]; CAPSRC = ns["CAPSRC"]; VALID = ns["VALID"]; NNEVAL = ns["NNEVAL"]
SQI = {1 << P[i]: i for i in range(32)}
NAME = lambda m: "".join(map(ns["SQ"].get, m[3]))

def feats(b, w, k, side):
    own, opp = (b, w) if side == 0 else (w, b)
    out = []
    for t, x in enumerate((own & ~k, own & k, opp & ~k, opp & k)):
        while x:
            q = x & -x; x ^= q
            i = SQI[q]
            out.append(t * 32 + (i if side == 0 else 31 - i))
    return out

def quiet(pos):
    b, w, k, side, c = pos
    me, op = (b, w) if side == 0 else (w, b)
    return not CAPSRC(me, op, k, side, VALID & ~(b | w))

seen = set()
rows = []
def add(pos):
    key = pos[:4]
    if key in seen or not quiet(pos) or not (pos[0] and pos[1]):
        return
    seen.add(key)
    rows.append((feats(*pos[:4]), NNEVAL(*pos[:4])))

rnd = random.Random(7)
walks = int(sys.argv[2]) if len(sys.argv) > 2 else 2
files = sorted(glob.glob(__import__("os").environ.get("RUNS", "../tools/runs") + "/*/state/export/state.json"))
for fi, f in enumerate(files):
    for g in json.load(open(f))["games"]:
        pos = ns["PARSE"](g["start_position"])
        for mv in g["moves"]:
            ms = moves(ns, pos)
            m = [x for x in ms if NAME(x) == mv]
            if not m:
                break
            pos = make(ns, pos, m[0])
            add(pos)
            for _ in range(walks):
                q = pos
                for _ in range(rnd.randint(1, 6)):
                    ms2 = moves(ns, q)
                    if not ms2:
                        break
                    q = make(ns, q, rnd.choice(ms2))
                add(q)
rnd.shuffle(rows)
with open(sys.argv[1], "wb") as fo:
    for fs, t in rows:
        fo.write(struct.pack("<Bh", len(fs), t) + bytes(fs))
print(len(files), "files,", len(rows), "positions; target mean |t|", sum(abs(t) for _, t in rows) / len(rows))
