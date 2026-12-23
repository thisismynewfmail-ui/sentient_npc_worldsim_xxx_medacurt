"""Verifier probe: the fixture's frozen copies against 2ace123's functions (AST, modulo self->H and imports)."""
import ast, subprocess, sys
REPO = "/home/user/sentient_npc_worldsim_xxx_medacurt"
WT = REPO + "/.claude/worktrees/v-wp03"

def src_at(rev, path):
    return subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (rev, path)], capture_output=True, text=True, check=True).stdout

def funcs(tree):
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            out.setdefault(node.name, node)
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    out.setdefault("=" + t.id, node)
    return out

class Norm(ast.NodeTransformer):
    def visit_Name(self, node):
        if node.id == "self":
            node.id = "H"
        return node
    def visit_arg(self, node):
        if node.arg == "self":
            node.arg = "H"
        node.annotation = None
        return node
    def visit_Attribute(self, node):
        self.generic_visit(node)
        # self.s / self.devices / self.log ... -> H.s ...
        return node

def dump(node):
    node = Norm().visit(ast.parse(ast.unparse(node)))
    # drop docstrings
    for n in ast.walk(node):
        if isinstance(n, ast.FunctionDef) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:]
    return ast.dump(node, include_attributes=False)

fx = funcs(ast.parse(open(WT + "/tests/fixtures/cantor_v1.py").read()))
cantor = funcs(ast.parse(src_at("2ace123", "sentient/hollow/cantor.py")))
manager = funcs(ast.parse(src_at("2ace123", "sentient/hollow/manager.py")))
for name, where in (("_order", cantor), ("_free_dev", cantor), ("_orders", cantor), ("_stock", cantor), ("_staff", cantor),
                    ("_rested", cantor), ("=DOCTRINE_WANTS", cantor), ("first_station", manager), ("_prefill", manager)):
    a, b = fx.get(name), where.get(name)
    if a is None or b is None:
        print("MISSING", name, a is None, b is None)
        continue
    da, db = dump(a), dump(b)
    print("%-16s %s" % (name, "identical" if da == db else "DIFFERS"))
    if da != db:
        import difflib
        ua = ast.unparse(Norm().visit(ast.parse(ast.unparse(a)))).splitlines()
        ub = ast.unparse(Norm().visit(ast.parse(ast.unparse(b)))).splitlines()
        for l in difflib.unified_diff(ub, ua, "2ace123", "fixture", lineterm="", n=1):
            print("   ", l)
