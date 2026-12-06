"""Escape-aware LZMA sweep + rename-assignment hill climb (lossless). usage: python packer2.py in.py out_main.py [iters]"""
import io, keyword, lzma, random, sys, tokenize
from collections import Counter
from minipack import KEEP, emit, stub

def lzbest(data, wide=False):
    best = None
    mfs = ("bt4", "bt3", "bt2", "hc4") if wide else ("bt4",)
    nices = (16, 24, 32, 48, 64, 96, 128, 192, 273) if wide else (32, 64)
    for lc in ((0, 1, 2, 3, 4) if wide else (2, 3)):
        for pb in ((0, 1) if wide else (0,)):
            for nice in nices:
                for mf in mfs:
                    for depth in ((0, 32, 128, 512) if wide else (0,)):
                        f = [{"id": lzma.FILTER_LZMA1, "preset": 9 | lzma.PRESET_EXTREME, "lc": lc, "lp": 0, "pb": pb,
                              "nice_len": nice, "dict_size": 1 << 16, "mf": getattr(lzma, "MF_" + mf.upper()), "depth": depth}]
                        try:
                            c = lzma.compress(data, lzma.FORMAT_ALONE, filters=f)
                        except lzma.LZMAError:
                            continue
                        s = stub(c)
                        if best is None or len(s) < len(best[0]):
                            best = (s, c)
    return best

def main(inp, outp, iters):
    src = open(inp).read()
    ts = list(tokenize.generate_tokens(io.StringIO(src).readline))
    cnt = Counter()
    pos = []
    for i, t in enumerate(ts):
        if t.type == tokenize.NAME and t.string not in KEEP and not (i and ts[i - 1].string == "."):
            cnt[t.string] += 1
            pos.append(i)
    alpha = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    pool = [c for c in alpha] + [a + b for a in alpha for b in alpha + "0123456789_"]
    pool = [p for p in pool if p not in KEEP and not keyword.iskeyword(p)]
    names = [n for n, _ in cnt.most_common()]
    assign = pool[:len(names)]

    def build(assign):
        m = dict(zip(names, assign))
        tl = [(t.type, m.get(t.string, t.string) if (t.type == tokenize.NAME and not (i and ts[i - 1].string == ".")) else t.string)
              for i, t in enumerate(ts)]
        return emit(tl)

    def cost(assign):
        return len(lzbest(build(assign).encode())[0])

    cur = cost(assign)
    print("start", cur, "(narrow sweep)")
    rnd = random.Random(1)
    spare = pool[len(names):len(names) + 30]
    for it in range(iters):
        a = assign[:]
        if rnd.random() < 0.8:
            i, j = rnd.randrange(len(a)), rnd.randrange(len(a))
            a[i], a[j] = a[j], a[i]
        else:
            i = rnd.randrange(len(a))
            a[i] = rnd.choice([p for p in spare if p not in a] or [a[i]])
        c = cost(a)
        if c <= cur:
            if c < cur:
                print(f"  iter {it}: {c}")
            cur, assign = c, a
    m = build(assign)
    compile(m, "m", "exec")
    s, c = lzbest(m.encode(), wide=True)
    assert lzma.decompress(c).decode() == m
    open(outp, "wb").write(s)
    print("final (wide sweep):", len(s), "B ->", outp)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 300)
