"""Encode a net (W1q rows + Pq) into U's NW string format, and splice nets into engine sources."""
import json, re

DEAD = set(range(28, 32)) | set(range(64, 68))

def encode(rows):
    out = []
    for row in rows:
        dec = [0] * 128
        for f in range(128):
            if f in DEAD:
                assert row[f] == 0
                continue
            p = ((dec[f - 4] if f > 3 else 0) + (dec[f - 1] if f else 0)) >> 1
            x = row[f]
            assert -43 <= x <= 42, x
            r = ((x - p + 43) % 86) - 43
            z = 2 * r if r >= 0 else -2 * r - 1
            o = z + 40
            if o >= 92:
                o += 1
            out.append(chr(o))
            dec[f] = ((p + r + 43) % 86) - 43
            assert dec[f] == x
    return "".join(out)

def splice(src, net, Q=None):
    rows = net["W1q"] + [net["Pq"]]
    nw = encode(rows)
    nb = net["B1q"] + net["W2q"] + [net["B2q"]]
    src = re.sub(r'^NW=".*"$', lambda m: 'NW="' + nw + '"', src, count=1, flags=re.M)
    src = re.sub(r"^NB=\[.*\]$", lambda m: "NB=" + repr(nb), src, count=1, flags=re.M)
    if Q is not None:
        src = re.sub(r"^Q=\d+$", f"Q={Q}", src, count=1, flags=re.M)
    nh = len(net["W1q"])
    src = re.sub(r"^NH=\d+$", f"NH={nh}", src, count=1, flags=re.M)
    return src
