"""Build training records: features, net0 eval, search label, result, tag, game id.
usage: python prep.py out.bin data_glob [anchor_pos.bin]
record: <B n><h ev0><h s (-32768 missing)><B R (0 loss,1 draw,2 win,255 none)><B tag><I gi><n bytes feats>"""
import glob, struct, sys
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__file__), "..", "tools"))
from eng import load

ns = load(__import__("os").environ.get("ENGINE", __import__("os").path.join(__import__("os").path.dirname(__file__), "..", "engines", "engine-v4-src.py")))
NNEVAL, PARSE = ns["NNEVAL"], ns["PARSE"]
P = ns["P"]
SQI = {1 << P[i]: i for i in range(32)}
def feats(b, w, k, side):
    own, opp = (b, w) if side == 0 else (w, b)
    o = []
    for t, x in enumerate((own & ~k, own & k, opp & ~k, opp & k)):
        while x:
            q = x & -x; x ^= q
            i = SQI[q]
            o.append(t * 32 + (i if side == 0 else 31 - i))
    return o
TAG = {"L8": 1, "L9": 2, "L7": 3}
out = open(sys.argv[1], "wb")
n = 0
for f in sorted(glob.glob(sys.argv[2])):
    for l in open(f):
        p = l.rstrip("\n").split("|")
        if len(p) != 7:
            continue
        gi, text, plies, s, dep, res, tag = p
        pos = PARSE(text)
        b, w, k, side, c = pos
        fs = feats(b, w, k, side)
        ev0 = NNEVAL(b, w, k, side)
        sv = -32768 if s == "x" else max(-3000, min(3000, int(s)))
        stm = "b" if side == 0 else "w"
        R = 1 if res == "d" else (2 if res == stm else 0)
        out.write(struct.pack("<BhhBBI", len(fs), ev0, sv, R, TAG[tag], int(gi)) + bytes(fs))
        n += 1
if len(sys.argv) > 3:
    raw = open(sys.argv[3], "rb").read()
    i = 0
    while i < len(raw):
        m, t = struct.unpack_from("<Bh", raw, i)
        fs = raw[i + 3:i + 3 + m]
        i += 3 + m
        out.write(struct.pack("<BhhBBI", m, t, -32768, 255, 0, 0) + fs)
        n += 1
print("records", n)
