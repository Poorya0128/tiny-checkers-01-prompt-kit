import sys, time, json
from eng import *

exp = [7, 49, 302, 1469, 7361, 36768]
for path in sys.argv[1:]:
    ns = load(path)
    pos = ns["PARSE"](START)
    got = [perft(ns, pos, d) for d in range(1, 7)]
    print(path, got, "OK" if got == exp else "MISMATCH")
