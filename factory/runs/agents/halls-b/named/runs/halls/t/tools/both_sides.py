# both_sides.py <file>...: a merge's conflicts of the kind "each side adds its own line": both kept; two `this.parts = [...]` lines become one with every part, in the first one's order
import re, sys
for p in sys.argv[1:]:
    s = open(p).read(); n = 0
    def one(m):
        global n
        a, b = m.group(1), m.group(2); n += 1
        if "this.parts = [" in a and "this.parts = [" in b:
            L = [re.findall(r"this\.\w+", x[x.index("[") + 1:x.index("]")]) for x in (a, b)]; out = list(L[0])
            for i, q in enumerate(L[1]):
                if q not in out: out.insert(out.index(L[1][i - 1]) + 1 if i and L[1][i - 1] in out else len(out), q)
            i = out.index("this.halls") if "this.halls" in out else -1; j = out.index("this.ways") if "this.ways" in out else -1
            if i >= 0 and 0 <= j < i: out.insert(i, out.pop(j))          # (the halls before the racks, as A, B and C draw them)
            return a[:a.index("[")] + "[" + ", ".join(out) + a[a.index("]"):]
        return a + b
    s = re.sub(r"^<<<<<<< [^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n", one, s, flags=re.S | re.M); open(p, "w").write(s); print(p.rsplit("/", 1)[1], n, "conflicts joined")
