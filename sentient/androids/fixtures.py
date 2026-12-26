"""What androids stand in, hang from and are fixed to, all over the world: (x, y, z) -> what it is, and who is in it.

A large world has thousands of them, and whoever asks mostly means those close by: every chunk that comes in, everybody who looks round for
something to do.  So they are kept by the chunk too.  Otherwise it is a dict like any other, and whichever way one asks, they come in the order
of its items()."""
import math


class Fixtures(dict):
    __slots__ = ("_at", "_no", "_n")

    def __init__(self, src=()):
        super().__init__()
        self._at, self._no, self._n = {}, {}, 0               # chunk -> its cells;  cell -> the how many-th to be put there
        self.update(src)

    def __setitem__(self, c, f):
        if c not in self:
            self._n += 1
            self._no[c] = self._n
            self._at.setdefault((int(c[0]) >> 4, int(c[2]) >> 4), {})[c] = None
        dict.__setitem__(self, c, f)

    def __delitem__(self, c):
        dict.__delitem__(self, c)
        del self._no[c]
        k = (int(c[0]) >> 4, int(c[2]) >> 4)
        q = self._at[k]
        del q[c]
        if not q:
            del self._at[k]

    def setdefault(self, c, f=None):
        if c not in self:
            self[c] = f
        return self[c]

    def pop(self, c, *other):
        if c not in self:
            return dict.pop(self, c, *other)
        f = self[c]
        del self[c]
        return f

    def popitem(self):
        c, f = dict.popitem(self)
        dict.__setitem__(self, c, f)
        del self[c]
        return c, f

    def update(self, src=(), **_):
        for c, f in list(src.items() if hasattr(src, "items") else src):
            self[c] = f

    def clear(self):
        dict.clear(self)
        self._at.clear()
        self._no.clear()

    def chunk(self, cx, cz):
        """Those in one chunk: [(cell, what)]."""
        return [(c, self[c]) for c in self._at.get((cx, cz), ())]

    def near(self, x, z, r):
        """Those within r of (x, z), and a few further off: [(cell, what)]."""
        a, b = math.floor(x - r - 1) >> 4, math.floor(x + r + 1) >> 4
        p, q = math.floor(z - r - 1) >> 4, math.floor(z + r + 1) >> 4
        L = [c for i in range(a, b + 1) for j in range(p, q + 1) for c in self._at.get((i, j), ())]
        L.sort(key=self._no.__getitem__)
        return [(c, self[c]) for c in L]
