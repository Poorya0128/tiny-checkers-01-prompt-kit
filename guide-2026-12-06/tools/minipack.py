"""Proxy packer: tokenize-level global rename + whitespace strip + LZMA(FORMAT_ALONE) sweep + latin-1 stub.
Absolute sizes differ from the team's pipeline; use it for deltas between variants.
usage: python minipack.py file.py [file2.py ...]
"""
import builtins, io, keyword, lzma, re, sys, tokenize
from collections import Counter

KEEP = set(dir(builtins)) | set(keyword.kwlist) | {
    "gc", "json", "os", "sys", "time", "ur", "ue", "lzma", "urllib", "struct",
    "key", "reverse", "timeout", "self", "__name__", "_", "match", "case"}

def toks(src):
    return list(tokenize.generate_tokens(io.StringIO(src).readline))

def rename(src, keep=()):
    keep = KEEP | set(keep)
    ts = toks(src)
    cnt = Counter()
    for i, t in enumerate(ts):
        if t.type == tokenize.NAME and t.string not in keep:
            prev = ts[i - 1].string if i else ""
            if prev == ".":
                continue
            cnt[t.string] += 1
    alpha = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    pool = [c for c in alpha] + [a + b for a in alpha for b in alpha + "0123456789_"]
    pool = [p for p in pool if p not in keep and not keyword.iskeyword(p)]
    names = [n for n, _ in cnt.most_common()]
    m = dict(zip(names, pool))
    out = []
    for i, t in enumerate(ts):
        s = t.string
        if t.type == tokenize.NAME and s in m and not (i and ts[i - 1].string == "."):
            s = m[s]
        out.append((t.type, s))
    return out

def emit(tl):
    lines, cur, depth = [], [], 0
    prev = None
    for typ, s in tl:
        if typ in (tokenize.COMMENT, tokenize.NL, tokenize.ENCODING):
            continue
        if typ == tokenize.INDENT:
            depth += 1
            continue
        if typ == tokenize.DEDENT:
            depth -= 1
            continue
        if typ == tokenize.NEWLINE:
            if cur:
                lines.append(" " * cur_depth + "".join(cur))
            cur, prev = [], None
            continue
        if typ == tokenize.ENDMARKER:
            break
        if not cur:
            cur_depth = depth
        if prev is not None:
            a, b = prev[1][-1], s[0]
            if (a.isalnum() or a == "_") and (b.isalnum() or b == "_"):
                cur.append(" ")
            elif prev[0] == tokenize.NUMBER and (b.isalpha() or b == "."):
                cur.append(" ")
        cur.append(s)
        prev = (typ, s)
    if cur:
        lines.append(" " * cur_depth + "".join(cur))
    return "\n".join(lines) + "\n"

def minify(src, keep=()):
    return emit(rename(src, keep))

def lz(data):
    best = None
    for lc in (0, 1, 2, 3, 4):
        for pb in (0, 1, 2):
            for nice in (64, 128, 273):
                for mf in ("bt4",):
                    f = [{"id": lzma.FILTER_LZMA1, "preset": 9 | lzma.PRESET_EXTREME, "lc": lc, "lp": 0, "pb": pb,
                          "nice_len": nice, "dict_size": 1 << 20}]
                    try:
                        c = lzma.compress(data, lzma.FORMAT_ALONE, filters=f)
                    except lzma.LZMAError:
                        continue
                    if best is None or len(c) < len(best):
                        best = c
    return best

def stub(c):
    body = []
    for i, ch in enumerate(c.decode("latin-1")):
        if ch == "\\":
            body.append("\\\\")
        elif ch == "\0":
            nxt = c[i + 1:i + 2]
            body.append("\\x00" if nxt and chr(nxt[0]) in "01234567" else "\\0")
        elif ch == "\r":
            body.append("\\r")
        else:
            body.append(ch)
    s = "".join(body).replace("'''", "\\'''")
    if s.endswith("'"):
        s = s[:-1] + "\\'"
    return ("#coding:l1\nimport lzma;exec(lzma.decompress(bytes('''" + s + "''','l1')))").encode("latin-1")

def pack(src, keep=()):
    m = minify(src, keep)
    compile(m, "m", "exec")
    c = lz(m.encode())
    st = stub(c)
    # round trip
    ns = {}
    code = st.decode("latin-1").split("\n", 1)[1]
    payload = eval(code[len("import lzma;exec(lzma.decompress("):-2])
    assert lzma.decompress(payload).decode() == m
    return len(m), len(c), len(st), st

if __name__ == "__main__":
    for p in sys.argv[1:]:
        src = open(p).read()
        n, c, s, _ = pack(src)
        print(f"{p}: minified {n} B, lzma {c} B, packed {s} B")
