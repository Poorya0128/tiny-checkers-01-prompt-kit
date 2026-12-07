#!/usr/bin/env python3
"""Build an sp53-template engine (H20_CAND6_real.py layout) for any H from a twotower net JSON.

usage: build_engine.py <template.py> <net.json> <out.py> [--offset N] [--pool N]
Encodes NW exactly like plan §4.3 (offset 52 default, Pq mirror predictor on the last row),
writes B1q / W2q (antisymmetric short form when W2q[H+h] == TEMPO - W2q[h] for one TEMPO),
and rewrites every H-dependent constant (lanes, shifts, struct format, to_bytes width, B2).
"""
import json, re, sys

def encode_nw(rows, offset):
    out = []
    last = len(rows) - 1
    for ri, row in enumerate(rows):
        dec = [0] * 132
        for f in range(128):
            if 27 < f < 32 or 63 < f < 68:
                continue
            p = -dec[f ^ 95] if (ri == last and f >= 64) else ((dec[f - 4] + dec[f - 1]) >> 1)
            d = row[f] - p
            ch = offset + d
            if not (32 <= ch <= 126) or ch in (34, 92):
                return None
            out.append(chr(ch))
            dec[f] = row[f]
    return "".join(out)

def build(template, net, offset=52, pool=None):
    H = net["H"]
    W1q, B1q, Pq, W2q, B2q = net["W1q"], net["B1q"], net["Pq"], net["W2q"], net["B2q"]
    rows = [[W1q[f][h] for f in range(128)] + [0] * 4 for h in range(H)] + [list(Pq) + [0] * 4]
    nw = None
    for off in ([offset] + [o for o in (52, 54, 56, 58, 60, 64, 72) if o != offset]):
        nw = encode_nw(rows, off)
        if nw is not None:
            offset = off
            break
    assert nw is not None, "no printable offset"
    t = template
    def sub(pat, rep, flags=re.M):
        nonlocal t
        t2, n = re.subn(pat, rep, t, flags=flags)
        assert n == 1, f"template line not found exactly once: {pat!r} (found {n})"
        t = t2
    def rp(a, b):
        nonlocal t
        assert t.count(a) == 1, f"template text not found exactly once: {a!r} (found {t.count(a)})"
        t = t.replace(a, b)
    sub(r'^NW="[^"]*"', lambda m: "NW=" + json.dumps(nw))
    rp("for j in range(21):", f"for j in range({H + 1}):")
    rp("if j == 20 and f >= 64", f"if j == {H} and f >= 64")
    rp("ord(next(it)) - 52", f"ord(next(it)) - {offset}")
    rp("W, Pq = rows[:20], rows[20]", f"W, Pq = rows[:{H}], rows[{H}]")
    sub(r"^    B1q = \[.*\]$", lambda m: "    B1q = " + str(list(B1q)))
    tempos = {W2q[h] + W2q[H + h] for h in range(H)}
    if len(tempos) == 1:
        T = tempos.pop()
        w2line = f"    w = {list(W2q[:H])}; W2q = w + [" + (f"{T} - x" if T else "-x") + " for x in w]"
    else:
        w2line = f"    W2q = {list(W2q)}"
    sub(r"^    (w = \[.*\]; W2q = .*|W2q = \[.*\])$", lambda m: w2line)
    rp("for j in range(20)) for f in range(128)]", f"for j in range({H})) for f in range(128)]")
    rp("(128 + B1q[j]) << (8 * j) for j in range(20))", f"(128 + B1q[j]) << (8 * j) for j in range({H}))")
    L = 8 * H
    rp("ACC0 = BASE + (BASE << 160) + (0x8000800 << 320)", f"ACC0 = BASE + (BASE << {L}) + (0x8000800 << {2 * L})")
    rp("(COL[f ^ 95] << 160) + (Pq[f] << 320) + (Pq[f ^ 95] << 336) + (1 << 352)",
       f"(COL[f ^ 95] << {L}) + (Pq[f] << {2 * L}) + (Pq[f ^ 95] << {2 * L + 16}) + (1 << {2 * L + 32})")
    sub(r'for j in range\(40\)\) \+ f"\)//24\+4\*t\[\{40 \+ sd\}\][+-]\d+"',
        lambda m: f'for j in range({2 * H})) + f")//24+4*t[{{{2 * H} + sd}}]{-8192 + B2q:+d}"')
    rp("W2q[20:] + W2q[:20]", f"W2q[{H}:] + W2q[:{H}]")
    rp('struct.Struct("<40B2HB")', f'struct.Struct("<{2 * H}B2HB")')
    rp('acc.to_bytes(45, "little")', f'acc.to_bytes({2 * H + 5}, "little")')
    n = t.count("acc >> 352 <= 5"); assert n == 2, f"expected 2 piece-count gates, found {n}"
    t = t.replace("acc >> 352 <= 5", f"acc >> {2 * L + 32} <= 5")
    if pool is not None:
        sub(r"pool = \d+", lambda m: f"pool = {pool}")
    return t, offset

if __name__ == "__main__":
    a = sys.argv[1:]
    off = int(a[a.index("--offset") + 1]) if "--offset" in a else 52
    pool = int(a[a.index("--pool") + 1]) if "--pool" in a else None
    t, used = build(open(a[0]).read(), json.load(open(a[1])), off, pool)
    open(a[2], "w").write(t)
    print(f"wrote {a[2]} offset={used}")
