"""Packed-byte saving of each remaining optional search feature in uplus5.py (narrow LZMA sweep, no rename climb)."""
from packer2 import lzbest
from minipack import minify

src = open(__import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "../engines/engine-v3-src.py").read()
DROPS = {
 "IIR": [('''    if usett and ttm is None and d >= 4 and len(moves) > 1 and ply > 0:
        d -= 1
''', "")],
 "razoring (d==1, static+150<=alpha)": [('''        if d == 1 and static + 150 <= alpha:
            return static
''', "")],
 "reverse futility (static-90d>=beta)": [('''        if static - 90 * d >= beta:
            return static - 90 * d
''', "")],
 "forward futility (skip quiet moves)": [('''        if (i > 0 and static is not None and quiet
                and not crown
                and not iskil
                and static + 85 * d <= alpha):
            continue
''', "")],
 "LMR 2nd ply (d>=5,i>=6)": [('''(1 + (d >= 5 and i >= 6))''', "1")],
 "single-reply extension": [('''    nd = max(0, d - (len(moves) > 1))''', '''    nd = max(0, d - 1)''')],
 "soft stop at 48% budget": [('''        if NODES >= LIMIT * 48 // 100 and best == prev_best and score >= prev_score - 25:
            break
''', "")],
 "40-ply eval scaling (both sites)": [('''        r = NNEVAL(b, w, k, side)
        return r * (40 - c) // 20 if c > 19 else r''', '''        return NNEVAL(b, w, k, side)'''),
                                      ('''        r = NNEVAL(b, w, k, side)
        static = r * (40 - c) // 20 if c > 19 else r''', '''        static = NNEVAL(b, w, k, side)''')],
}

def size(s):
    return len(lzbest(minify(s).encode())[0])

base = size(src)
print("uplus5 narrow-sweep baseline:", base)
for name, reps in DROPS.items():
    s = src
    for a, b in reps:
        assert a in s, (name, a)
        s = s.replace(a, b)
    compile(s, "x", "exec")
    print(f"  drop {name:40s} {size(s) - base:+4d} B")
