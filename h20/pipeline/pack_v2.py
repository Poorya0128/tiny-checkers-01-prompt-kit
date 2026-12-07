#!/usr/bin/env python3
import lzma, sys, warnings

def escape_l1(data: bytes, q: str) -> str | None:
    out = []
    n = len(data)
    for i, b in enumerate(data):
        if b == 92:  # backslash
            out.append("\\\\")
        elif b == 13:  # \r
            out.append("\\r")
        elif b == 0:
            nxt = data[i + 1] if i + 1 < n else -1
            if 48 <= nxt <= 55:  # '0'..'7'
                out.append("\\x00")
            else:
                out.append("\\0")
        else:
            out.append(chr(b))
    s = "".join(out)
    if q in s or s.endswith(q[0]):
        return None
    return s

def pack_best(src: bytes):
    best = None  # (nbytes, desc, out_text)
    modes = []
    for ds in (1 << 20, 0x01010101):
        for lc in (1, 2, 3):
            for pb in (0, 2):
                for nl in (16, 32, 64, 128, 273):
                    flt = {"id": lzma.FILTER_LZMA1, "dict_size": ds, "lc": lc, "lp": 0, "pb": pb, "nice_len": nl, "mode": lzma.MODE_NORMAL, "mf": lzma.MF_BT4}
                    modes.append((f"ALONE ds={hex(ds)} lc={lc} pb={pb} nl={nl}", lzma.FORMAT_ALONE, flt, None))
    for lc in (2, 3):
        for pb in (0, 2):
            for nl in (16, 32, 64, 128, 273):
                flt = {"id": lzma.FILTER_LZMA1, "dict_size": 1 << 20, "lc": lc, "lp": 0, "pb": pb, "nice_len": nl, "mode": lzma.MODE_NORMAL, "mf": lzma.MF_BT4}
                if lc == 3 and pb == 2:
                    dec_arg = ",3,[{'id':33}]"
                else:
                    dec_arg = f",3,[{{'id':33,'lc':{lc},'pb':{pb}}}]"
                modes.append((f"RAW lc={lc} pb={pb} nl={nl}", lzma.FORMAT_RAW, flt, dec_arg))

    for desc, fmt, flt, dec_arg in modes:
        c = lzma.compress(src, format=fmt, filters=[flt])
        cnt = [0] * 256
        for b in c:
            cnt[b] += 1
        # Candidate XOR keys: 0 (no XOR) + top-6 lowest escape cost keys
        cand_k = [0]
        scored_k = sorted(range(256), key=lambda k: 2 * cnt[k] + cnt[92 ^ k] + cnt[13 ^ k] + len(str(k)))
        for k in scored_k[:6]:
            if k not in cand_k:
                cand_k.append(k)
        for k in cand_k:
            xc = c if k == 0 else bytes(b ^ k for b in c)
            for q in ("'''", '"""'):
                s = escape_l1(xc, q)
                if s is None:
                    continue
                if dec_arg is None:
                    if k == 0:
                        out = f"#coding:l1\nimport lzma;exec(lzma.decompress(bytes({q}{s}{q},'l1')))"
                    else:
                        out = f"#coding:l1\nimport lzma;exec(lzma.decompress(bytes(ord(c)^{k} for c in{q}{s}{q})))"
                else:
                    if k == 0:
                        out = f"#coding:l1\nimport lzma;exec(lzma.decompress(bytes({q}{s}{q},'l1'){dec_arg}))"
                    else:
                        out = f"#coding:l1\nimport lzma;exec(lzma.decompress(bytes(ord(c)^{k} for c in{q}{s}{q}){dec_arg}))"
                nb = len(out.encode("latin-1"))
                if best is None or nb < best[0]:
                    # Verify compile + decompress roundtrip
                    try:
                        with warnings.catch_warnings():
                            warnings.simplefilter("error")
                            code = compile(out, "main.py", "exec")
                        # Also verify exact decompression
                        import ast
                        tree = ast.parse(out)
                        for node in ast.walk(tree):
                            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "exec":
                                got = eval(compile(ast.Expression(node.args[0]), "x", "eval"), {"lzma": lzma})
                                assert got == src
                        best = (nb, f"{desc} k={k} q={q} raw_c={len(c)}", out)
                    except Exception:
                        pass
    return best

if __name__ == "__main__":
    src = open(sys.argv[1], "rb").read()
    nb, info, out = pack_best(src)
    open(sys.argv[2], "w", encoding="latin-1").write(out)
    print(f"packed bytes: {nb} ({info})")
