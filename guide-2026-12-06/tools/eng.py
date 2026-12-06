import re, sys

def load(path):
    src = open(path).read()
    # drop a final top-level main() call so the module can be driven directly
    src = re.sub(r"\nmain\(\)\s*$", "\n", src)
    ns = {"__name__": "eng"}
    exec(compile(src, path, "exec"), ns)
    return ns

START = "bbbbbbbbbbbb........wwwwwwwwwwww b 0"

def make(ns, pos, m):
    if "MAKE" in ns:
        return ns["MAKE"](*pos, m)
    b, w, k, side, c = pos
    f, t, cap, path = m
    PROMO = ns["PROMO"]
    me, op = (b, w) if side == 0 else (w, b)
    me ^= f ^ t
    op &= ~cap
    if f & k:
        k = (k ^ f) | t
    elif t & PROMO[side]:
        k |= t
    k &= ~cap
    nc = 0 if cap else c + 1
    return (me, op, k, 1, nc) if side == 0 else (op, me, k, 0, nc)

def moves(ns, pos):
    b, w, k, side, c = pos
    me, op = (b, w) if side == 0 else (w, b)
    return ns["GEN"](me, op, k, side)

def perft(ns, pos, d):
    ms = moves(ns, pos)
    if d == 1:
        return len(ms)
    return sum(perft(ns, make(ns, pos, m), d - 1) for m in ms)

def acf_to_idx(n):
    n -= 1
    return 4 * (n // 4) + 3 - n % 4

def ballot_pos(ns, ballot):
    pos = ns["PARSE"](START)
    P = ns["P"]
    for mv in ballot.split("-")[::1]:
        pass
    nums = [int(x) for x in ballot.split("-")]
    for i in range(0, len(nums), 2):
        f = 1 << P[acf_to_idx(nums[i])]
        t = 1 << P[acf_to_idx(nums[i + 1])]
        cand = [m for m in moves(ns, pos) if m[0] == f and m[1] == t]
        assert len(cand) == 1, (ballot, i, cand)
        pos = make(ns, pos, cand[0])
    return pos

def postext(ns, pos):
    b, w, k, side, c = pos
    P = ns["P"]
    s = ""
    for i in range(32):
        bit = 1 << P[i]
        ch = "."
        if b & bit:
            ch = "B" if k & bit else "b"
        elif w & bit:
            ch = "W" if k & bit else "w"
        s += ch
    return f"{s} {'bw'[side]} {c}"
