#!/usr/bin/env python3
import gc, sys
gc.disable()
from engine_loader import load_engine, EngineProxy

eng = sys.argv[1]
names_path = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "-" else None
M, names, _ = load_engine(eng, names_path)
ep = EngineProxy(M, names)

PARSE = ep["PARSE"]
THINK = ep["THINK"]
SQ = ep["SQ"]
TT = ep["TT"]
H = ep.get("H")

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    parts = line.split("|")
    if parts[0] == "NEWGAME":
        # NEWGAME|me_colour|dr|max_plies
        TT.clear()
        if H is not None:
            if isinstance(H, dict):
                H.clear()
            else:
                for hr in H:
                    hr[:] = [0] * len(hr)
        if "KIL" in ep:
            KIL = ep["KIL"]
            if isinstance(KIL, dict):
                KIL.clear()
            else:
                for i in range(len(KIL)):
                    KIL[i] = [None, None]
        ep.set("ME", int(parts[1]))
        ep.set("DR", int(parts[2]))
        ep.set("MAXPLIES", int(parts[3]))
        print("OK", flush=True)
    elif parts[0] == "MOVE":
        # MOVE|pos_text|gp|budget
        pos = PARSE(parts[1])
        res = THINK(pos, int(parts[2]), int(parts[3]))
        best, used = res[0], res[1]
        print(f"{''.join(map(SQ.get, best[3]))}|{used}", flush=True)
