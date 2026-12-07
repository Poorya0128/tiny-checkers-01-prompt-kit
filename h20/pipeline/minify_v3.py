#!/usr/bin/env python3
"""Scope-aware minifier: globals renamed globally (names.json compatible),
function locals renamed per-function reusing single-char names.
Usage: minify_v3.py in.py out.py
"""
import ast, builtins, json, string, sys, keyword
from collections import Counter
sys.path.insert(0, "/home/hatch/workspace/makefun-checkers/work")
from minify_v2 import token_minify, KEEP

def module_globals(tree):
    g = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            g.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                for n in ast.walk(t):
                    if isinstance(n, ast.Name):
                        g.add(n.id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            g.add(node.target.id)
        elif isinstance(node, ast.Import):
            for a in node.names:
                g.add(a.asname or a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            for a in node.names:
                g.add(a.asname or a.name)
        elif isinstance(node, (ast.For, ast.While, ast.If, ast.Try)):
            for n in ast.walk(node):
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                    g.add(n.id)
    # Python 3 comprehension targets have comprehension scope, not module global
    return g

def func_locals(fnode, globals_set):
    declared_global = set()
    stored = set()
    for n in ast.walk(fnode):
        if isinstance(n, ast.Global):
            declared_global.update(n.names)
    for n in ast.walk(fnode):
        if isinstance(n, ast.arg):
            stored.add(n.arg)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            stored.add(n.id)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n is not fnode:
            stored.add(n.name)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            stored.add(n.name)
        elif isinstance(n, ast.comprehension):
            for t in ast.walk(n.target):
                if isinstance(t, ast.Name):
                    stored.add(t.id)
    return stored - declared_global, declared_global

class ScopedRenamer(ast.NodeTransformer):
    def __init__(self, gmap, globals_set, pref_map=None):
        self.gmap = gmap
        self.globals = globals_set
        self.pref_map = pref_map or {}
        self.stack = []  # list of local maps
    def _visit_comp(self, node):
        if self.stack:
            return self.generic_visit(node)
        tvars = {n.id for g in node.generators for n in ast.walk(g.target) if isinstance(n, ast.Name)}
        used_g = {self.gmap[n.id] for n in ast.walk(node) if isinstance(n, ast.Name) and n.id in self.gmap and n.id not in tvars}
        cmap = {}
        for v in sorted(tvars):
            if v in used_g:
                cmap[v] = next(c for c in string.ascii_letters if c not in used_g and c not in cmap.values() and not keyword.iskeyword(c))
        self.stack.append(cmap)
        self.generic_visit(node)
        self.stack.pop()
        return node
    visit_ListComp = visit_DictComp = visit_SetComp = visit_GeneratorExp = _visit_comp
    def lookup(self, name):
        for m in reversed(self.stack):
            if name in m:
                return m[name]
        return self.gmap.get(name, name)
    def visit_FunctionDef(self, node):
        node.name = self.gmap.get(node.name, node.name)
        locals_, _ = func_locals(node, self.globals)
        counts = Counter()
        for n in ast.walk(node):
            if isinstance(n, ast.Name):
                counts[n.id] += 1
        # reserve only minified forms of globals actually referenced in this function
        reserved = set(KEEP)
        for n in ast.walk(node):
            if isinstance(n, ast.Name) and n.id in self.gmap and n.id not in locals_:
                reserved.add(self.gmap[n.id])
        ordered = sorted(locals_, key=lambda n: (-counts[n], n))
        lmap = {}
        def gen_names():
            for c in string.ascii_letters:
                if c not in reserved and not keyword.iskeyword(c):
                    yield c
            for a in string.ascii_letters:
                for b in string.ascii_letters + string.digits:
                    cand = a + b
                    if cand not in reserved and not keyword.iskeyword(cand):
                        yield cand
        for name in ordered:
            p = self.pref_map.get(name)
            if p and p not in reserved:
                lmap[name] = p
                reserved.add(p)
        gen = gen_names()
        for name in ordered:
            if name not in lmap:
                cand = next(gen)
                lmap[name] = cand
                reserved.add(cand)
        self.stack.append(lmap)
        self.generic_visit(node)
        self.stack.pop()
        return node
    visit_AsyncFunctionDef = visit_FunctionDef
    def visit_Name(self, node):
        node.id = self.lookup(node.id)
        return node
    def visit_arg(self, node):
        node.arg = self.lookup(node.arg)
        return node
    def visit_Global(self, node):
        node.names = [self.gmap.get(n, n) for n in node.names]
        return node
    def visit_alias(self, node):
        if node.asname:
            node.asname = self.gmap.get(node.asname, node.asname)
        return node
    def visit_ExceptHandler(self, node):
        if node.name:
            node.name = self.lookup(node.name)
        self.generic_visit(node)
        return node
    def visit_Constant(self, node):
        if node.value is True:
            node.value = 1
        elif node.value is False:
            node.value = 0
        return node

def minify_file(in_path, out_path):
    src = open(in_path).read()
    tree = ast.parse(src)
    globals_set = module_globals(tree) - KEEP
    counts = Counter()
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            counts[n.id] += 1
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            counts[n.name] += 1
    ordered = sorted(globals_set, key=lambda n: (-counts[n], -len(n), n))
    gmap = {}
    used = set(KEEP)
    gen1 = (c for c in string.ascii_letters if c not in used and not keyword.iskeyword(c))
    idx = 0
    singles = []
    while idx < len(ordered):
        cand = next(gen1, None)
        if cand is None:
            break
        gmap[ordered[idx]] = cand
        used.add(cand)
        singles.append(cand)
        idx += 1
    # 2-char for remaining globals
    def gen2():
        for a in singles + [c for c in string.ascii_letters if c not in singles]:
            for b in string.ascii_letters + string.digits:
                cand = a + b
                if cand not in used and not keyword.iskeyword(cand):
                    yield cand
    g2 = gen2()
    while idx < len(ordered):
        cand = next(g2)
        gmap[ordered[idx]] = cand
        used.add(cand)
        idx += 1
    loc_tot, loc_fn = Counter(), Counter()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            locs, _ = func_locals(node, globals_set)
            for nm in locs:
                loc_fn[nm] += 1
            for n in ast.walk(node):
                if isinstance(n, ast.Name) and n.id in locs:
                    loc_tot[n.id] += 1
                elif isinstance(n, ast.arg) and n.arg in locs:
                    loc_tot[n.arg] += 1
    top_g = set(list(gmap.values())[:22])
    avail = [c for c in string.ascii_letters if c not in top_g] + [c for c in string.ascii_letters if c in top_g]
    pref_map = {}
    for nm, _ in sorted(loc_tot.items(), key=lambda kv: (-loc_fn[kv[0]] * 10 - kv[1], kv[0])):
        if avail:
            pref_map[nm] = avail.pop(0)
    tree = ScopedRenamer(gmap, globals_set, pref_map).visit(tree)
    ast.fix_missing_locations(tree)
    unparsed = ast.unparse(tree)
    minified = token_minify(unparsed)
    ref_dump = ast.dump(ast.parse(minified))
    stack, spans, in_str, k_i = [], [], None, 0
    while k_i < len(minified):
        ch = minified[k_i]
        if in_str:
            if ch == "\\":
                k_i += 2; continue
            if ch == in_str:
                in_str = None
        else:
            if ch in ("'", '"'):
                in_str = ch
            elif ch == "(":
                stack.append(k_i)
            elif ch == ")" and stack:
                spans.append((stack.pop(), k_i))
        k_i += 1
    for s_i, e_i in sorted(spans, key=lambda x: -x[0]):
        if e_i >= len(minified) or minified[s_i] != "(" or minified[e_i] != ")":
            continue
        l_sp = " " if (s_i > 0 and (minified[s_i - 1].isalnum() or minified[s_i - 1] == "_") and (minified[s_i + 1].isalnum() or minified[s_i + 1] == "_")) else ""
        r_sp = " " if (e_i + 1 < len(minified) and (minified[e_i + 1].isalnum() or minified[e_i + 1] == "_") and (minified[e_i - 1].isalnum() or minified[e_i - 1] == "_")) else ""
        cand = minified[:s_i] + l_sp + minified[s_i + 1:e_i] + r_sp + minified[e_i + 1:]
        try:
            if ast.dump(ast.parse(cand)) == ref_dump:
                minified = cand
        except SyntaxError:
            pass
    compile(minified, out_path, "exec")
    open(out_path, "w").write(minified)
    open(out_path + ".names.json", "w").write(json.dumps(gmap))
    return len(minified), len(gmap), gmap

if __name__ == "__main__":
    nbytes, nren, _ = minify_file(sys.argv[1], sys.argv[2])
    print(f"renamed_globals={nren} raw_bytes={nbytes}")
