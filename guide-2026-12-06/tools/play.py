import json, os, sys, time
from eng import *

KIT = os.environ.get("KIT", os.path.expanduser("~/tc/kit"))
try:
    BALLOTS = json.load(open(KIT + "/practice/trial-0/input/env/gauntlet.json"))["ballots"]
except OSError:
    BALLOTS = []

def reset(ns):
    ns["TT"].clear()
    if "H" in ns:
        ns["H"].clear()
    if "KIL" in ns:
        K = ns["KIL"]
        for i in range(len(K)):
            K[i][0] = K[i][1] = None

def think(ns, pos, gp, budget):
    r = ns["THINK"](pos, gp, budget)
    return r[0], r[1], r[-1]

def play(nsA, nsB, ballot, a_black, nodes, collect=None, maxplies=400):
    """Return result from A's view: 1 win, 0.5 draw, 0 loss."""
    pos = ballot_pos(nsA, ballot)
    gp = 6 // 2  # placeholder, fixed below
    gp = len(ballot.split("-")) // 2
    for ns, mine in ((nsA, 0 if a_black else 1), (nsB, 1 if a_black else 0)):
        reset(ns)
        ns["ME"] = mine
        ns["DR"] = 0
        ns["MAXPLIES"] = maxplies
    while True:
        b, w, k, side, c = pos
        if c >= 40:
            return 0.5, gp
        ms = moves(nsA, pos)
        if not ms:
            loser_is_A = (side == 0) == a_black
            return (0.0 if loser_is_A else 1.0), gp
        if gp >= maxplies:
            return 0.5, gp
        a_to_move = (side == 0) == a_black
        ns = nsA if a_to_move else nsB
        if len(ms) == 1:
            m = ms[0]
        else:
            if collect is not None:
                collect.append((postext(nsA, pos), gp))
            m, used, score = think(ns, pos, gp, nodes)
        pos = make(nsA, pos, m)
        gp += 1

if __name__ == "__main__":
    pass
