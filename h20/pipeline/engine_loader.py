import ast, json, lzma, os, re

def extract_source(path):
    raw = open(path, "rb").read()
    text = raw.decode("latin-1")
    if "lzma.decompress" in text:
        tree = ast.parse(text)
        # Find lzma.decompress(...) inside exec(...)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "exec":
                arg_code = compile(ast.Expression(node.args[0]), path, "eval")
                data = eval(arg_code, {"lzma": lzma})
                return data.decode("utf-8") if isinstance(data, bytes) else data
    return raw.decode("utf-8")

def load_engine(path, names_path=None):
    src = extract_source(path)
    tree = ast.parse(src)
    if tree.body and isinstance(tree.body[-1], ast.Expr) and isinstance(tree.body[-1].value, ast.Call) and not tree.body[-1].value.args:
        tree.body.pop()
    ast.fix_missing_locations(tree)
    M = {}
    exec(compile(tree, path, "exec"), M)
    if names_path is None and os.path.exists(path + ".names.json"):
        names_path = path + ".names.json"
    names = json.load(open(names_path)) if names_path and os.path.exists(names_path) else {}
    return M, names, src

class EngineProxy:
    def __init__(self, M, names):
        self.M = M
        self.names = names
    def get(self, k, default=None):
        rk = self.names.get(k, k)
        return self.M.get(rk, default)
    def set(self, k, v):
        rk = self.names.get(k, k)
        self.M[rk] = v
    def __getitem__(self, k):
        return self.M[self.names.get(k, k)]
    def __contains__(self, k):
        return self.names.get(k, k) in self.M
