"""What stands alone in a generation-4 town (docs/generation4.md): the mill, the light on the point, the market hall, the mine.

Their engines turn: the sails on their hub (kit "mill_sails"), the lens and its beams ("beacon_lens"), the wheels over the shaft
("sheave_wheel").  Inside there is a floor to every storey and somebody's work on it; validate.check walks them all.
"""
import math

from ...world import blocks as B, kit as K
from ..blueprint import PH_FLOOR, PH_WALL, PH_ROOF, PH_OPEN, PH_FURNISH
from ..house_engine import N_, E_, S_, W_
from ..structures.engine import BuildFailed
from ..structures.megas3 import flights
from .great import KID, M, NEIGH, b, chamfer, disc, rect, rim
from .grounds import Grounds
from .places import LEFT, STAIR_OF, dye

# mill walls: foot, body, what the cap is roofed with, its form
MILLS = {"hearth": ("stone_bricks", "plaster_white", "thatch", "cone"), "iron": ("bricks", "bricks", "roof_slate", "cone"), "sun": ("sandstone_bricks", "plaster_white", "thatch", "cone"), "frost": ("cobblestone", "planks_dark", "roof_shingle", "hip"),
         "verdant": ("mossy_cobblestone", "planks_jungle", "thatch", "hip"), "aurelian": ("limestone_bricks", "plaster_cream", "roof_terracotta", "cone"), "meridian": ("concrete_white", "white_composite", "white_composite", "mast"),
         "ashen": ("rusted_iron", "metal_plate", "roof_tin", "cone"), "stone": ("basalt_bricks", "stone_bricks", "roof_copper", "dome"), "neo": ("concrete_dark", "metal_cladding", "metal_cladding", "mast"), "elder": ("ancient_bricks", "white_composite", "jade_block", "dome")}
# the light: two colours of its tower, its cap
LIGHTS = {"hearth": ("plaster_white", "concrete_red", "roof_red"), "iron": ("bricks", "plaster_white", "roof_slate"), "sun": ("sandstone_bricks", "terracotta_orange", "roof_terracotta"), "frost": ("stone_bricks", "planks_dark", "roof_slate"),
          "verdant": ("planks_jungle", "moss_block", "roof_green"), "aurelian": ("limestone_bricks", "marble", "roof_terracotta"), "meridian": ("concrete_white", "concrete_red", "white_composite"), "ashen": ("rusted_iron", "metal_plate", "roof_tin"),
          "stone": ("basalt_bricks", "polished_granite", "roof_copper"), "neo": ("concrete_dark", "metal_cladding", "metal_cladding"), "elder": ("white_composite", "ancient_trim", "jade_block")}


class Lone(Grounds):
    # ------------------------------------------------------------------------------------------------ fitting out a floor
    def fit(self, y, cells, entries, items):
        """Things along the walls of a floor (its slab at y), every one with room before it and nobody shut in by any.
        items: a kind of the kit, "station:<name>", "bed", or (kind, variant)."""
        bp = self.bp
        free = {c for c in cells if self.standable(c[0], y + 1, c[1])}
        entries = [c for c in entries if c in free]
        if not entries:
            return []
        keep = set(entries)
        order = sorted(free, key=lambda c: (sum((c[0] + dx, c[1] + dz) not in cells for dx, dz in NEIGH) == 0, self.rr.random()))
        left = []

        def reach(no):
            seen, todo = {entries[0]}, [entries[0]]
            while todo:
                x, z = todo.pop()
                for dx, dz in NEIGH:
                    c = (x + dx, z + dz)
                    if c in free and c not in no and c not in seen:
                        seen.add(c)
                        todo.append(c)
            return seen
        for it in items:
            kind, v = it if isinstance(it, tuple) else (it, None)
            done = False
            for (x, z) in order:
                if (x, z) not in free or (x, z) in keep:
                    continue
                for f in (N_, E_, S_, W_):
                    dx, dz = NEIGH[f]
                    st = (x + dx, z + dz)
                    wall = (x - dx, z - dz)
                    if st not in free or wall in cells:
                        continue
                    if kind == "bed":
                        ft = st
                        side = next(((ft[0] + ex, ft[1] + ez) for ex, ez in NEIGH if (ft[0] + ex, ft[1] + ez) in free and (ft[0] + ex, ft[1] + ez) not in ((x, z), ft)), None)
                        if side is None or ft in keep:
                            continue
                        no, st = {(x, z), ft}, side
                    else:
                        no = {(x, z)}
                    seen = reach(no)
                    if st not in seen or not all(k in seen for k in keep):
                        continue
                    bp.phase = PH_FURNISH
                    if kind == "bed":
                        bd = self.p.get("bed") or B.BED["blue"]
                        bp.set(x, y + 1, z, bd, ((f + 2) & 3) | 4)
                        bp.set(ft[0], y + 1, ft[1], bd, (f + 2) & 3)
                        bp.anchor("bed", x, y + 1, z, face=(f + 2) & 3, foot=(ft[0], y + 1, ft[1]), stand=(st[0], y + 1, st[1]), room="bedroom", slot=self.beds_placed)
                        self.beds_placed += 1
                    elif kind.startswith("station:"):
                        name = kind[8:]
                        sid = B.STATIONS[name]
                        bp.set(x, y + 1, z, sid, f)
                        bp.tile(x, y + 1, z, {"type": "station", "station": name, "tier": 1, "owner": None, "inv": []})
                        bp.anchor("station", x, y + 1, z, face=f, block=sid, station=name, stand=(st[0], y + 1, st[1]))
                    else:
                        self.put(x, y + 1, z, kind, f, v)
                        from ...world import kit as K
                        d = K.BY_KIND[kind]
                        a = {"seat": "seat", "storage": "storage", "stove": "stove", "table": "table", "desk": "desk", "wardrobe": "wardrobe", "fireplace": "hearth"}.get(d["furniture"])
                        if a:
                            bp.anchor(a, x, y + 1, z, face=f, block=KID[kind], stand=(st[0], y + 1, st[1]))
                    free -= no
                    keep.add(st)
                    done = True
                    break
                if done:
                    break
            if not done:
                left.append(it)
        return left

    def way_in(self, x, z, f=N_, kind=None):
        """The main door, and what the engine wants to know of it."""
        bp = self.bp
        bp.phase = PH_OPEN
        self._door(x, 1, z, f, main=True)
        self.door_x = x
        self.door_at = (x, 1, z)

    # ================================================================================================ the mill
    def _b_windmill(self):
        w, d, cx, cz, bp, c = self.w, self.d, self.cx, self.cz, self.bp, self.c
        foot, body, cap, form = MILLS[c]
        if min(w, d) < 7:
            raise BuildFailed("mill: no room")
        R = min(w, d) // 2
        stations = list(self.spec.get("stations") or ["millstone"])
        self.bp.air(0, 1, 0, w - 1, 6, d - 1)
        tall = min(w, d) >= 9
        round_ = lambda r: chamfer(cx - r, cz - r, cx + r, cz + r, 1 if r <= 3 else int(round(r * 0.55)))          # noqa: E731
        base = round_(R)
        self.ground(base, floor=self.floorb if c not in ("ashen",) else b("metal_plate"), pave=self.pv[0] if self.c != "meridian" else b("sidewalk"))
        m1, m2 = b(foot), b(body)
        sx, sz = cx - 2, cz
        if form == "mast":
            # one round room of glass, and a mast on it
            cells = base
            self.storey(0, cells, lambda x, z, f, q: m1 if f < 0 or q == 3 else (self.glass if abs((x - cx) if f in (0, 2) else (z - cz)) <= 1 else m1), h=5)
            bp.phase = PH_ROOF
            for q in cells:
                bp.set(q[0], 5, q[1], m2)
            self.course(5, cells, "cornice", self.carve)
            top = 21 if tall else 17
            top = min(top, self.headroom - 8)
            bp.phase = PH_WALL
            for y in range(6, top + 1):
                r = 1 if y < top * 0.62 else 0
                for q in rect(cx - r, cz - r, cx + r, cz + r) if r else {(cx, cz)}:
                    if r and abs(q[0] - cx) + abs(q[1] - cz) == 2 and y > top * 0.38:
                        continue
                    bp.set(q[0], y, q[1], m2)
                if c == "neo" and y % 5 == 0 and r:
                    for f, (dx, dz) in enumerate(NEIGH):
                        self.put(cx + dx * 2, y, cz + dz * 2, "neon_tube", f, M["neon_cyan"]) if y <= top * 0.38 else None
            for z in range(cz - 2, cz + 3):
                bp.set(cx, top + 1, z, m2)
            self.put(cx, top + 1, cz - 3, "mill_sails", N_)
            self.put(cx, top + 2, cz + 1, "vane", 0, M["steel"])
            self.way_in(cx, cz - R)
            left = self.fit(0, cells - set(rim(cells)), [(cx, cz - R + 1)], ["station:" + s for s in stations] + ["filing_cabinet", "workbench", "crate", "low_bookcase"])
            self.left_stations = [s[8:] for s in left if isinstance(s, str) and s.startswith("station:")]
            bp.phase = PH_FURNISH
            self.put(cx, 4, cz, "ceiling_light", 0)
            bp.room("mill", cx - R + 1, cz - R + 1, cx + R - 1, cz + R - 1, 1, "staff", floor=0)
            self.close(1, top + 2)
            return
        n = 3
        shapes = [round_(R), round_(R), round_(R - 1 if tall else R)]
        frame = M["white_paint"] if c in ("hearth", "aurelian", "iron") else M["pine"] if c == "frost" else self.carve
        win = KID["window_lattice" if c in ("sun", "verdant") else "window_grid"]
        for k in range(n):
            mm = m1 if k == 0 else m2
            cc = shapes[k]
            self.storey(4 * k, cc, lambda x, z, f, q, k=k, mm=mm: (win, (self._mv(frame) & ~3) | f) if f in (1, 3) and q == 2 and z == cz or f == 2 and q == 2 and x == cx and k else mm)
            if k and shapes[k - 1] - cc:
                self.lid(4 * k, shapes[k - 1], cc, rail=None)
            self.course(4 * k + 4 if k < n - 1 else 12, cc, "band" if k < n - 1 else "cornice", self.carve) if k < n else None
        top = shapes[-1]
        bp.phase = PH_ROOF
        for q in top:
            bp.set(q[0], 12, q[1], self.ceil)
        r = R - 1 if tall else R
        capm = b(cap)
        if form == "cone":
            self.spire(cx, cz, r + 1, 13, r + 3, capm)
        elif form == "dome":
            self.dome(cx, cz, r + 0.2, 13, r + 1, capm)
            self.put(cx, 13 + r + 2, cz, "finial", 0, M["gold"])
        else:
            self.hip(cx - r - 1, cz - r - 1, cx + r + 1, cz + r + 1, 13, capm)
        front = min(z for (x, z) in top if x == cx)
        out = min(z for (x, z) in base if x == cx) - 2                                       # (an axle long enough for the sails to clear the storeys below)
        bp.phase = PH_ROOF
        for z in range(out + 1, front):
            bp.set(cx, 10, z, B.LOG["dark"] if c not in ("ashen", "iron", "stone") else b("steel_beam"), 2 if c not in ("ashen", "iron", "stone") else 0)
        self.put(cx, 10, out, "mill_sails", N_)
        flights(bp, sx, sz, 0, 8, B.STAIRS["oak"] if c != "ashen" else self.steps, B.PLANKS["oak"], B.PLANKS["oak"])
        self.way_in(cx, cz - R)
        well = {(x, z) for x in range(sx + 1, sx + 4) for z in (sz, sz + 1)}
        inner = lambda cc: cc - set(rim(cc))                                                 # noqa: E731
        goods = {"ashen": "part_heap"}.get(c, "sacks")
        left = self.fit(0, inner(shapes[0]) - well, [(cx, cz - R + 1), (sx, sz), (sx, sz + 1)], ["station:" + s for s in stations] + [goods, "cask", "handcart" if tall else "basket", "crate"])
        self.left_stations = [s[8:] for s in left if isinstance(s, str) and s.startswith("station:")]
        self.fit(4, inner(shapes[1]) - well, [(sx, sz + 1), (sx, sz)], [goods, "sacks", "trunk", "gear_train" if False else "sacks", "workbench"])
        self.fit(8, inner(shapes[2]) - well, [(sx, sz + 1)], ["crate", "sacks"])
        bp.phase = PH_FURNISH
        for y in (0, 4, 8):
            bp.set(cx, y + 3, cz - 1, b("lantern")) if (bp.blocks.get((cx, y + 4, cz - 1)) or (0,))[0] else None
        for k, nm in enumerate(("mill", "loft", "cap")):
            bp.room(nm, cx - R + 1, cz - R + 1, cx + R - 1, cz + R - 1, 4 * k + 1, "staff", floor=k)
        bp.anchor("stairs", sx + 1, 1, sz, face=E_, stand=(sx, 1, sz), floor=0)
        self.close(n, 13 + r + 3)

    def _mv(self, mat):
        from ...world import kit as K
        return K.meta(0, mat)

    # ================================================================================================ the light
    def _b_lighthouse(self):
        w, d, cx, cz, bp, c = self.w, self.d, self.cx, self.cz, self.bp, self.c
        if min(w, d) < 7:
            raise BuildFailed("light: no room")
        a_, b_, cap = LIGHTS[c]
        R = min(w, d) // 2
        tall = min(w, d) >= 9
        n = min((6 if tall else 5) + (self.rr.random() < 0.5) + (self.tier >= 3), (self.headroom - 14) // 4)
        n = max(3, n)
        self.bp.air(0, 1, 0, w - 1, 6, d - 1)
        shape = lambda r: chamfer(cx - r, cz - r, cx + r, cz + r, 1 if r <= 3 else int(round(r * 0.55)))          # noqa: E731
        S = [shape(R if not tall or k < n // 2 else R - 1) for k in range(n)]
        self.ground(S[0], floor=self.stone if c != "verdant" else self.floorb, pave=self.pv[0])
        ma, mb = b(a_), b(b_)
        frame = self._mv(M["white_paint"] if c in ("hearth", "iron", "meridian") else self.carve)
        port = KID["window_port"]
        for k in range(n):
            mm = ma if k % 2 == 0 or c in ("iron", "aurelian", "frost") and k < n - 1 else mb

            def skin(x, z, f, q, k=k, mm=mm):
                if q == 2 and f in (1, 3) and z == cz and k % 2 == 1:
                    return (port, (frame & ~3) | f)
                if c in ("iron", "aurelian", "frost", "stone") and q == 3:
                    return mb
                return mm
            self.storey(4 * k, S[k], skin)
            if k and S[k - 1] - S[k]:
                self.lid(4 * k, S[k - 1], S[k], rail=None)
            if k and k % 2 == 0:
                self.course(4 * k, S[k], "band", self.carve)
            if c == "neo":
                for f, (dx, dz) in enumerate(NEIGH):
                    r = R if not tall or k < n // 2 else R - 1
                    self.put(cx + dx * (r + 1), 4 * k + 3, cz + dz * (r + 1), "neon_tube", f, M["neon_pink" if k % 2 else "neon_cyan"]) if k else None
        Yt = 4 * n
        r = R - 1 if tall else R
        deck = shape(r + 1) if tall else shape(r)
        self.lid(Yt, deck, (), rail="iron_rail", rail_mat=self.railm)
        self.course(Yt, deck, "cornice", self.carve)
        sx, sz = cx - 2, cz
        flights(bp, sx, sz, 0, Yt, B.STAIRS["stone"] if c not in ("verdant",) else B.STAIRS["oak"], self.stone, self.stone)
        # the lantern: a lens on its drum, posts, a cap
        bp.phase = PH_WALL
        lz = cz - 1
        bp.set(cx, Yt + 1, lz, self.stone)
        bp.phase = PH_FURNISH
        self.put(cx, Yt + 2, lz, "beacon_lens", 0)
        bp.phase = PH_WALL
        posts = [(cx + ox, cz + oz) for ox in (-r, r) for oz in (-1 if r < 3 else -2, 1 if r < 3 else 2)] + [(cx + ox, cz + oz) for oz in (-r, r) for ox in (-1 if r < 3 else -2, 1 if r < 3 else 2)]
        for (x, z) in posts:
            if (x, z) in deck:
                for y in range(Yt + 1, Yt + 5):
                    self.put(x, y, z, "post", 0, M["cast_iron"] if c not in ("verdant", "ashen") else self.postm)
        bp.phase = PH_ROOF
        lidc = shape(r)
        for q in lidc:
            bp.set(q[0], Yt + 5, q[1], self.stone)
        self.course(Yt + 5, lidc, "cornice", self.carve)
        if c in ("neo", "elder", "meridian", "stone"):
            self.dome(cx, cz, r - 0.1, Yt + 6, r, b(cap))
            self.put(cx, Yt + 7 + r, cz, "finial" if c != "meridian" else "aerial", 0, M["gold"] if c == "elder" else M["steel"])
        else:
            self.spire(cx, cz, r, Yt + 6, r + 2, b(cap))
        self.way_in(cx, cz - R)
        well = {(x, z) for x in range(sx + 1, sx + 4) for z in (sz, sz + 1)}
        inner = lambda cc: cc - set(rim(cc))                                                 # noqa: E731
        rooms = (["bed", "trunk"], ["range", "crate"], ["side_table", "cask"], ["cask", "trunk"], ["crate"], ["cask"], ["crate"], ["cask"])
        for k in range(n):
            ent = [(cx, cz - R + 1), (sx, sz), (sx, sz + 1)] if k == 0 else [(sx, sz + 1), (sx, sz)]
            items = list(rooms[min(k, len(rooms) - 1)])
            if k == 0:
                items = ["station:" + s for s in self.spec.get("stations") or ()] + items
            left = self.fit(4 * k, inner(S[k]) - well, ent, items)
            if k == 0:
                self.left_stations = [s[8:] for s in left if isinstance(s, str) and s.startswith("station:")]
            bp.phase = PH_FURNISH
            if (bp.blocks.get((cx, 4 * k + 4, cz - 1)) or (0,))[0] and not (bp.blocks.get((cx, 4 * k + 3, cz - 1)) or (0,))[0]:
                bp.set(cx, 4 * k + 3, cz - 1, b("lantern"))
            bp.room("keeper" if k == 0 else "stairwell" if k > 1 else "kitchen", cx - R + 1, cz - R + 1, cx + R - 1, cz + R - 1, 4 * k + 1, "home" if k < 2 else "staff", floor=k)
        bp.anchor("stairs", sx + 1, 1, sz, face=E_, stand=(sx, 1, sz), floor=0, kind2="stairwell", floors=n)
        self.close(n, Yt + 8 + r)

    # ================================================================================================ the pagoda
    def _b_pagoda(self):
        """Roof over roof, each reaching out past the walls under it and turned up at its corners; a mast of rings on the last."""
        w, d, cx, cz, bp, c = self.w, self.d, self.cx, self.cz, self.bp, self.c
        Rm = (min(w, d, 13) - 1) // 2
        if Rm < 4:
            raise BuildFailed("pagoda: no room")
        n = max(3, min(5 if self.tier >= 2 else 4, (self.headroom - 12) // 4))
        R0 = Rm - 1 if Rm >= 5 else Rm                                                       # (its eaves need the room: one block past the lot, no more)
        rad = [max(3, R0 - (k * (R0 - 3) + n // 2) // max(1, n - 1)) for k in range(n)]
        red, dark, tile = {"neo": ("lacquer_red", "planks_dark", "roof_kawara"), "verdant": ("planks_jungle", "log_jungle", "roof_green"), "elder": ("white_composite", "ancient_trim", "jade_block")}.get(c, ("planks_acacia", "planks_dark", "roof_shingle"))
        red, dark, tile = b(red), b(dark), b(tile)
        step = STAIR_OF.get(tile, b("stairs_marble"))
        pale = b("plaster_white" if c != "elder" else "ancient_tiles")
        gold = M["gold"] if self.tier >= 2 else M["brass"]
        self.bp.air(0, 1, 0, w - 1, 6, d - 1)
        sq = lambda r: rect(cx - r, cz - r, cx + r, cz + r)                                  # noqa: E731
        self.ground(sq(rad[0]), floor=b("tatami") if c == "neo" else self.floorb, pave=self.pv[0])
        shoji = KID["window_shoji" if c != "elder" else "window_lattice"]
        for k in range(n):
            r = rad[k]

            def skin(x, z, f, q, r=r, k=k):
                e = max(abs(x - cx), abs(z - cz)) == r and abs(x - cx) == abs(z - cz)
                t = (x - cx) if f in (0, 2) else (z - cz)
                if e or f < 0 or (t % 2 == 0 and abs(t) == r - (r & 1)) or r >= 5 and abs(t) == 2:
                    return red
                if q == 3:
                    return dark
                if q == 1:
                    return pale if k else dark if abs(t) > 1 else pale
                return (shoji, K.meta(f, self.postm if c != "neo" else M["black_lacquer"]))
            self.storey(4 * k, sq(r), skin, floor=dark if c != "neo" else b("parquet"), edge=dark)
            Y = 4 * k + 4
            up = rad[k + 1] if k + 1 < n else None
            out = min(r + 2, Rm + 1)
            bp.phase = PH_ROOF
            if up is not None:                                                                # a skirt of tiles between this storey and the next
                for t in range(up + 1, out + 1):
                    y = Y - 1 + (out - t)
                    for (x, z) in rim(sq(t)):
                        a, e = x - cx, z - cz
                        f = E_ if a == -t else W_ if a == t else S_ if e == -t else N_
                        if abs(a) == t and abs(e) == t:
                            f = S_ if e < 0 else N_
                        bp.set(x, y, z, step, f)
                        if t <= r:
                            for yy in range(Y, y):
                                bp.set(x, yy, z, tile)
            else:
                for q in sq(r):
                    bp.set(q[0], Y, q[1], dark)
                top = self.hip(cx - out, cz - out, cx + out, cz + out, Y - 1, tile, tip=False, deck=False)
            for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):              # the corners turn up; a bell or a lantern under each
                bp.set(cx + sx * out, Y, cz + sz * out, KID["eave_tip"], K.meta((N_, E_, S_, W_)[i], M["kawara"] if c == "neo" else self.carve))
                if k:
                    self.put(cx + sx * out, Y - 2, cz + sz * out, "lantern_eave", 0, dye("red") if c == "neo" else dye("teal"))
            for f, (dx, dz) in enumerate(NEIGH):                                             # brackets under the eaves, a rail before the upper windows
                lx, lz = abs(dz), abs(dx)
                for t in range(-r, r + 1, 2):
                    q = (cx + dx * (r + 1) + lx * t, Y - 2, cz + dz * (r + 1) + lz * t)
                    if k and not (bp.blocks.get(q) or (0,))[0]:
                        self.put(q[0], q[1], q[2], "corbel", f, M["lacquer"] if c == "neo" else self.carve)
        # the mast
        for i, (kind, mm) in enumerate((("urn_stone", gold), ("post", gold), ("cornice", None), ("post", gold), ("post", gold), ("finial", gold))):
            if kind == "cornice":
                bp.set(cx, top + i, cz, b("gold_block") if self.tier >= 2 else b("brass_block"))
            else:
                self.put(cx, top + i, cz, kind, 0, mm)
        sx, sz = cx - 2, cz
        flights(bp, sx, sz, 0, 4 * (n - 1), B.STAIRS["dark"], b("planks_dark"), b("planks_dark"))
        self.way_in(cx, cz - rad[0])
        well = {(x, z) for x in range(sx + 1, sx + 4) for z in (sz, sz + 1)}
        rooms = (["house_shrine", "incense", "candle_stand", "floor_cushion", "floor_cushion", "vase"], ["bookcase", "low_table", "floor_cushion", "bookcase"], ["trunk", "floor_cushion", "folding_screen"], ["low_table", "floor_cushion", "bookcase"],
                 ["telescope", "floor_cushion", "trunk"])
        for k in range(n):
            r = rad[k]
            inner = sq(r) - set(rim(sq(r)))
            ent = [(cx, cz - r + 1), (sx, sz), (sx, sz + 1)] if k == 0 else [(sx, sz + 1), (sx, sz)]
            items = list(rooms[-1] if k == n - 1 else rooms[min(k, 3)])
            if k == 0:
                items = ["station:" + s for s in self.spec.get("stations") or ()] + items
            left = self.fit(4 * k, inner - well, ent, items)
            if k == 0:
                self.left_stations = [s[8:] for s in left if isinstance(s, str) and s.startswith("station:")]
                for (x, y, z), v in list(bp.blocks.items()):
                    if v[0] == KID["house_shrine"]:
                        f = v[1] & 3
                        bp.anchor("worship", x, y, z, face=f, block=v[0], stand=(x + NEIGH[f][0], y, z + NEIGH[f][1]))
            bp.phase = PH_FURNISH
            if not (bp.blocks.get((cx + 1, 4 * k + 3, cz - 1)) or (0,))[0] and ((bp.blocks.get((cx + 1, 4 * k + 4, cz - 1)) or (0,))[0]):
                self.put(cx + 1, 4 * k + 3, cz - 1, "lantern_eave", 0, dye("cream") if c == "neo" else dye("white"))
            bp.room("shrine" if k == 0 else "stairwell", cx - r + 1, cz - r + 1, cx + r - 1, cz + r - 1, 4 * k + 1, "public", floor=k)
        bp.anchor("stairs", sx + 1, 1, sz, face=E_, stand=(sx, 1, sz), floor=0, kind2="stairwell", floors=n)
        self.close(n, top + 6)

    # ================================================================================================ the market hall
    def _b_market_hall(self):
        """A roof over the market: open on every side, stalls in rows, a street through the middle and one across."""
        w, d, cx, cz, bp, c, rr = self.w, self.d, self.cx, self.cz, self.bp, self.c, self.rr
        if w < 15 or d < 13:
            raise BuildFailed("market hall: no room")
        self.lay(self.p_check(4))
        self.left_stations = []
        H = {"iron": 6, "aurelian": 6, "sun": 6, "stone": 6, "meridian": 6, "elder": 6, "neo": 5}.get(c, 5)
        # what holds the roof: posts round the edge, two rows inside
        xs = sorted({0, w - 1} | {int(round(i * (w - 1) / float(max(3, (w - 1) // 4)))) for i in range(max(3, (w - 1) // 4) + 1)})
        zs = sorted({0, d - 1} | {int(round(i * (d - 1) / 3.0)) for i in range(4)})
        # the middle bay stands open for the way through
        xs = [x for x in xs if abs(x - cx) > 1]
        posts = {(x, z) for x in xs for z in (0, d - 1)} | {(x, z) for x in (0, w - 1) for z in zs if abs(z - cz) > 1} | {(x, z) for x in xs[1:-1] for z in (3, d - 4)}
        slim = c in ("iron", "meridian", "neo", "ashen", "verdant", "hearth", "frost")
        bp.phase = PH_WALL
        for (x, z) in posts:
            self.busy.add((x, z))
            for y in range(1, H + 1):
                if slim:
                    self.put(x, y, z, "post", 0, self.postm)
                else:
                    self.put(x, y, z, "column", 0, self.carve)
        for x in range(w):
            for z in (0, d - 1):
                self.beam(x, H + 1, z)
        for z in range(d):
            for x in (0, w - 1):
                self.beam(x, H + 1, z)
        if c not in ("iron", "meridian", "neo", "ashen"):                                     # spandrels: the beam comes down to every post
            for (x, z) in posts:
                for f, (dx, dz) in enumerate(NEIGH):
                    q = (x + dx, z + dz)
                    if self.inside(q) and (z in (0, d - 1) and dz == 0 or x in (0, w - 1) and dx == 0) and q not in posts:
                        self.put(q[0], H, q[1], "arch_left" if (dx > 0) == (z == 0) and dz == 0 or (dz > 0) == (x == w - 1) and dx == 0 else "arch_right", (0 if z == 0 else 2) if dz == 0 else (1 if x == w - 1 else 3), self.carve if c in ("sun", "aurelian", "stone", "elder") else self.postm)
        getattr(self, "_roof_" + {"hearth": "timber", "frost": "timber", "verdant": "timber", "iron": "glass", "meridian": "glass", "sun": "domes", "elder": "domes", "aurelian": "domes", "stone": "timber", "ashen": "shed", "neo": "deck"}[c])(H + 1)
        # the stalls: four rows, two and two back to back... counters toward the long street
        todo = list(self.spec.get("stations") or [])
        spots = []
        for x0, x1 in ((2, cx - 3), (cx + 3, w - 3)):
            n = max(1, (x1 - x0 + 2) // 4)
            for i in range(n):
                x = x0 + 1 + i * 4
                if x + 1 <= x1:
                    spots += [(x, cz - 2, S_), (x, cz + 2, N_)]
        spots.sort(key=lambda q: abs(q[0] - cx))
        GO = {"grocer_stall": ("vegetables", "fruit"), "butcher_block": ("meat", "meat"), "fishmonger_table": ("fish", "fish"), "florist_bench": ("flowers", "herbs"), "cheese_press": ("cheese", "bread"), "general_counter": ("pots", "cloth"), "bakery_oven": ("bread", "bread")}
        from ...world import kit as K
        G = {g: i for i, g in enumerate(K.GOODS)}
        any_ = [g for g in ("vegetables", "fruit", "bread", "cloth", "pots", "tools", "wool", "herbs") if g in G]
        for (x, z, f) in spots:
            dx, dz = NEIGH[f]
            st = todo[0] if todo else None
            front, vend = (x, z + dz), (x, z - dz)
            row = [(x - 1, z), (x, z), (x + 1, z)]
            back = [(x - 1, z - 2 * dz), (x + 1, z - 2 * dz)]
            if any(q in self.busy for q in row + back + [front, vend]) or not self.can(row + back, [front, vend]):
                continue
            self.take(row + back, [front, vend])
            g = [q for q in GO.get(st, (any_[rr.randrange(len(any_))], any_[rr.randrange(len(any_))])) if q in G] or [any_[0]]
            bp.phase = PH_FURNISH
            if st:
                todo.pop(0)
                sid = B.STATIONS[st]
                bp.set(x, 1, z, sid, f)
                bp.tile(x, 1, z, {"type": "station", "station": st, "tier": 1, "owner": None, "inv": []})
                bp.anchor("station", x, 1, z, face=f, block=sid, station=st, stand=(vend[0], 1, vend[1]), customer=(front[0], 1, front[1]), stall=True)
            else:
                self.put(x, 1, z, "goods_bin", f, G[g[0]])
            for i, (a, q) in enumerate(((-1, row[0]), (1, row[2]))):
                self.put(q[0], 1, q[1], "goods_bin" if g[0] not in ("cheese",) else "glass_case", f, G[g[i % len(g)]])
            for i, q in enumerate(back):
                self.put(q[0], 1, q[1], ("display_shelf", "crate")[i], f if i == 0 else f, G[g[-1]] if i == 0 else None)
            col = dye(("red_stripe", "green_stripe", "blue_stripe", "yellow_stripe", "orange", "black_stripe")[rr.randrange(6)])
            for q in ((x - 1, z), (x, z), (x + 1, z), (x - 1, z - dz), (x, z - dz), (x + 1, z - dz)):
                self.put(q[0], 4, q[1], "canopy", 0, col)
            for q in ((x - 1, z), (x + 1, z)):
                self.put(q[0], 3, q[1], "hanging_goods", f, G[g[0]]) if rr.random() < 0.6 else None
            for q in ((x - 2, z), (x + 2, z)):                                               # (what holds the cloth)
                if self.can([q]):
                    self.take([q])
                    for y in range(1, 5):
                        self.put(q[0], y, q[1], "post", 0, self.postm)
        self.left_stations = todo
        if todo:
            self.market_anywhere()
        if c == "ashen" or self.cold and c in ("iron", "neo"):                               # (the other market, at the back)
            for x in range(2, w - 2):
                if abs(x - cx) > 2 and (x, d - 2) not in self.busy:
                    self.put(x, H, d - 2, "hook_line", S_, rr.randrange(4)) if (bp.blocks.get((x, H + 1, d - 2)) or (0,))[0] else None
        for (x, z, f) in ((cx - 2, 2, E_), (cx + 2, d - 3, W_)):
            self.seat(x, z, f)
        self.piece(cx + 2, 2, "scales", N_) if False else self.piece(cx + 2, 2, "notice_board", N_)
        self.piece(cx - 2, d - 3, "water_pump", E_)
        for (x, z) in ((cx, cz), (cx - w // 4 - 1, cz), (cx + w // 4 + 1, cz)):
            y = next((q for q in range(H, H + 14) if (bp.blocks.get((x, q + 1, z)) or (0,))[0]), None)
            if y:
                for q in range(H, y + 1):
                    bp.set(x, q, z, b("chain")) if q > H else None
                self.put(x, H, z, "chandelier" if self.tier >= 3 else "pendant", 0)
        seen = self.settle()
        bp.anchor("door", cx, 1, 0, face=N_, outside=(cx, 1, -1), inside=(cx, 1, 1), main=True, open_air=True)
        g = min(seen or {(cx, 1)}, key=lambda q: abs(q[0] - cx) + abs(q[1] - cz))
        bp.anchor("gather", g[0], 1, g[1])
        bp.room("market", 0, 0, w - 1, d - 1, 1, "public", floor=0)
        self.door_x, self.door_at = cx, (cx, 1, 0)
        self.close(1, max(k[1] for k in bp.blocks))

    def beam(self, x, y, z):
        self.bp.phase = PH_ROOF
        self.bp.set(x, y, z, {"hearth": b("planks_oak"), "frost": b("planks_dark"), "verdant": b("planks_jungle"), "iron": b("iron_block"), "meridian": b("steel_frame"), "ashen": b("rusted_iron"), "neo": b("concrete_dark")}.get(self.c, self.stone))

    def _roof_timber(self, y):
        """One great roof, a turret with a bell on its ridge."""
        w, d, bp, cx = self.w, self.d, self.bp, self.cx
        mat = {"hearth": B.ROOF["red"] if self.tier >= 2 else B.ROOF["shingle"], "frost": B.ROOF["shingle"], "verdant": b("thatch"), "stone": b("roof_copper")}[self.c]
        from .places import STAIR_OF
        end = {"hearth": b("timber_frame"), "frost": b("planks_pine"), "verdant": b("planks_jungle"), "stone": b("stone_bricks")}[self.c]
        top = self.gable(-1, w, -1, d, y + 1, mat, along="x", steps=STAIR_OF.get(mat), end=None)
        k = 0
        while 0 + k <= d - 1 - k:                                                             # gable ends, set back under the eaves
            for z in range(k, d - k):
                for x in (0, w - 1):
                    if not (bp.blocks.get((x, y + 1 + k, z)) or (0,))[0]:
                        bp.set(x, y + 1 + k, z, end)
            k += 1
        for x in (3, w - 4):                                                                  # tie beams
            for z in range(1, d - 1):
                self.beam(x, y, z)
        cz = d // 2
        bp.phase = PH_ROOF
        for q in rect(cx - 1, cz - 1, cx + 1, cz + 1):                                         # an open turret, and the bell that opens the market
            for h in range(top - 2, top + 1):
                bp.set(q[0], h, q[1], end if h < top else self.ceil)
            if abs(q[0] - cx) == 1 and abs(q[1] - cz) == 1:
                for h in (top + 1, top + 2):
                    self.put(q[0], h, q[1], "post", 0, self.postm)
            bp.set(q[0], top + 3, q[1], self.ceil)
        bp.set(cx, top + 2, cz, b("bell")) if "bell" in B.BY_NAME else None
        self.hip(cx - 2, cz - 2, cx + 2, cz + 2, top + 4, mat, deck=False)

    def _roof_glass(self, y):
        """A vault of iron and glass."""
        w, d, bp = self.w, self.d, self.bp
        pane = b("glass_teal") if self.c == "iron" else b("glass_blue")
        rib = b("oxidized_copper") if self.c == "iron" else b("steel_frame")
        half = (d - 1) / 2.0
        rise = max(4, int(half * 0.8))
        bp.phase = PH_ROOF
        for x in range(0, w):
            last = None
            for i in range(d):
                t = (i - half) / (half + 0.4)
                h = y + 1 + int(round(rise * math.sqrt(max(0.0, 1.0 - t * t))))
                lo, hi = (h, h) if last is None else (min(h, last), max(h, last))
                for q in range(lo, hi + 1):
                    bp.set(x, q, i, rib if x % 4 == 0 or x == w - 1 or abs(i - half) < 0.6 else pane)
                if x in (0, w - 1):
                    for q in range(y + 1, h):
                        bp.set(x, q, i, rib if (i % 4 == 0 or q == y + 1) else pane)
                last = h

    def _roof_domes(self, y):
        """A flat roof with domes set in it."""
        w, d, bp, cx, cz = self.w, self.d, self.bp, self.cx, self.cz
        bp.phase = PH_ROOF
        r = min(4, (d - 5) // 2)
        mids = {cx: r}
        for r2 in (3, 2):
            off = r + r2 + 1
            if len(mids) == 1 and cx - off - r2 >= 1 and cx + off + r2 <= w - 2:
                mids.update({cx - off: r2, cx + off: r2})
        holes = {q for m, r_ in mids.items() for q in disc(m, cz, r_ - 0.6)}
        deck = rect(0, 0, w - 1, d - 1)
        skin = B.ROOF["blue"] if self.c == "sun" else self.domeb
        for q in deck - holes:
            bp.set(q[0], y + 1, q[1], self.stone if q in rim(deck) else self.pv[0])
        for m, big in mids.items():
            for q in disc(m, cz, big) - holes:
                bp.set(q[0], y + 1, q[1], self.stone)
            for h in (y + 2,):
                for q in rim(disc(m, cz, big)):
                    bp.set(q[0], h, q[1], self.stone if (q[0] + q[1]) % 2 else self.glass)
            self.dome(m, cz, big, y + 3, big + 1 if big > 2 else 2, skin)
            self.put(m, y + 4 + (big + 1 if big > 2 else 2), cz, "finial", 0, M["gold"])
        for (x, z), f in rim(deck).items():
            self.rail(x, y + 2, z, f, "balustrade", self.carve, deck) if f >= 0 else None

    def _roof_shed(self, y):
        """Tin, holding on."""
        w, d, bp, rr = self.w, self.d, self.bp, self.rr
        bp.phase = PH_ROOF
        for x in range(w):
            for z in range(d):
                h = y + 1 + int((d - 1 - z) / 4.0)
                edge = x in (0, w - 1) or z in (0, d - 1)
                if edge or rr.random() > 0.05:
                    bp.set(x, h, z, b("roof_tin") if rr.random() < 0.72 else b("rusted_iron"))
                if (d - 1 - z) % 4 == 0 and z != d - 1:
                    bp.set(x, h - 1, z, b("rusted_iron"))
                if x in (0, w - 1):
                    for q in range(y + 1, h):
                        bp.set(x, q, z, b("metal_plate") if (q + z) % 3 else b("rusted_iron"))
        for x in (4, w - 5):
            self.put(x, y + 2 + (d - 1 - 2) // 4, 2, "chimney_pots", 0, M["rust"])
        for x in range(2, w - 2, 5):                                                          # (props under the high side)
            pass

    def _roof_deck(self, y):
        """A slab with light under its edges, gardens and signs on top."""
        w, d, bp, cx, cz = self.w, self.d, self.bp, self.cx, self.cz
        bp.phase = PH_ROOF
        deck = rect(0, 0, w - 1, d - 1)
        lamp = b("led_panel")
        for q in deck:
            edge = q in rim(deck)
            bp.set(q[0], y + 1, q[1], b("concrete_dark") if edge else lamp if (q[0] % 5 == 2 and q[1] % 4 == 1) else b("metal_cladding"))
        hue = M[("neon_pink", "neon_cyan", "neon_violet")[self.rr.randrange(3)]]
        for x in range(0, w):
            self.put(x, y, -1, "neon_tube", N_, hue)
        for (x, z), f in rim(deck).items():
            if f >= 0:
                self.rail(x, y + 2, z, f, "iron_rail", M["steel"], deck)
        for x in range(2, w - 2):
            for z in (2, 3, d - 4, d - 3):
                if self.rr.random() < 0.35:
                    self.put(x, y + 2, z, "flower_tub", 0, self.rr.randrange(8))
        for i, x in enumerate((cx - 2, cx, cx + 2)):
            self.put(x, y + 2, 1, "vent_unit", N_, M["steel"])
        for x in range(cx - 3, cx + 4):
            for h in (y + 2, y + 3, y + 4):
                bp.set(x, h, cz, b("big_screen") if 0 < h - y - 1 and abs(x - cx) < 3 else b("concrete_dark"))

    # ================================================================================================ the mine
    def _b_mine(self):
        """The old workings under a new head: legs of timber to the wheels over the shaft, rails to the door, heaps."""
        from ..structures import _gen2_checked
        w, d, bp, c, rr = self.w, self.d, self.bp, self.c, self.rr
        sub = _gen2_checked({k: v for k, v in dict(self.spec, w=9, d=9).items() if k not in ("arch",)})
        ox, oz = (w - 9) // 2, d - 9
        self.need = []
        if w >= 13 and d >= 13:
            oz = d - 10
        self.lay(lambda x, z: self.pv[0] if rr.random() < 0.4 else b("gravel") if rr.random() < 0.6 else b("coarse_dirt"))
        self.paste(sub, ox, oz)
        wall = {"hearth": "planks_pine", "iron": "bricks", "sun": "adobe", "frost": "planks_dark", "verdant": "planks_jungle", "aurelian": "limestone_bricks", "meridian": "metal_cladding", "ashen": "rusted_iron", "stone": "basalt_bricks", "neo": "metal_cladding", "elder": "ancient_bricks"}[c]
        leg = {"iron": b("steel_beam"), "meridian": b("steel_beam"), "neo": b("steel_beam"), "ashen": b("rusted_iron"), "stone": b("polished_granite")}.get(c, B.LOG["dark"])
        old = {b("planks_pine"), b("stone_bricks")}
        for (x, y, z), v in list(bp.blocks.items()):                                         # its walls in the people's own stuff
            if y >= 1 and v[0] in old and ox <= x < ox + 9 and oz <= z < oz + 9 and (x in (ox, ox + 8) or z in (oz, oz + 8)):
                bp.setp(x, y, z, b(wall), 0, v[2])
        for y in range(6, 15):                                                               # the old head comes off
            for x in range(ox, ox + 9):
                for z in range(oz, oz + 9):
                    if (x, y, z) in bp.blocks and y >= 6:
                        del bp.blocks[(x, y, z)]
        for x in range(ox - 1, ox + 10):
            for z in range(oz - 1, oz + 10):
                bp.blocks.pop((x, 5, z), None)
        # its corners posts, windows either side, a roof that slopes up to the stage the head stands on
        bp.phase = PH_WALL
        box = rect(ox, oz, ox + 8, oz + 8)
        for (x, z) in ((ox, oz), (ox + 8, oz), (ox, oz + 8), (ox + 8, oz + 8)):
            for y in range(1, 5):
                bp.set(x, y, z, leg)
        for z in (oz + 2, oz + 4, oz + 6):
            for (x, f) in ((ox, W_), (ox + 8, E_)):
                for y in (2, 3):
                    if (bp.blocks.get((x, y, z)) or (0,))[0]:
                        self.put(x, y, z, "window_grid", f, M["cast_iron"] if c in ("iron", "ashen", "meridian", "neo") else M["oak"])
        bp.phase = PH_ROOF
        roof = B.ROOF["tin"] if c in ("ashen", "iron", "meridian", "neo") else B.ROOF["shingle"] if c in ("hearth", "frost") else b("thatch") if c == "verdant" else B.ROOF["terracotta"] if c in ("sun", "aurelian") else B.ROOF["slate"]
        from .places import STAIR_OF
        for q in box:
            bp.set(q[0], 5, q[1], self.ceil)
        for k in range(3):
            a, e, g, i = ox - 1 + k, oz - 1 + k, ox + 9 - k, oz + 9 - k
            for (x, z) in rim(rect(a, e, g, i)):
                f = S_ if z == e else N_ if z == i else E_ if x == a else W_
                bp.set(x, 5 + k, z, STAIR_OF.get(roof, self.steps), f)
        for q in rect(ox + 2, oz + 2, ox + 6, oz + 6):
            bp.set(q[0], 7, q[1], roof)
        for q in rect(ox + 1, oz + 1, ox + 7, oz + 7):
            if not (bp.blocks.get((q[0], 6, q[1])) or (0,))[0]:
                bp.set(q[0], 6, q[1], roof)
        # the head: four legs leaning in, a stage, two wheels turning
        X, Z = ox + 4, oz + 4
        top = 15
        for sx in (-1, 1):
            for sz in (-1, 1):
                last = None
                for y in range(7, top + 1):
                    t = (y - 7) / float(top - 7)
                    c_ = (X + sx * int(round(2.9 - 1.6 * t)), Z + sz * int(round(2.9 - 1.6 * t)))
                    if last and c_ != last:
                        bp.set(last[0], y, last[1], leg)
                    bp.set(c_[0], y, c_[1], leg)
                    last = c_
        for y in (11,):
            for k in range(-2, 3):
                for (x, z) in ((X + k, Z - 2), (X + k, Z + 2), (X - 2, Z + k), (X + 2, Z + k)):
                    if not (bp.blocks.get((x, y, z)) or (0,))[0]:
                        bp.set(x, y, z, b("planks_dark") if c not in ("iron", "meridian", "neo", "ashen") else b("steel_beam"))
        for q in rect(X - 2, Z - 2, X + 2, Z + 2):
            bp.set(q[0], top + 1, q[1], b("planks_dark") if c not in ("iron", "meridian", "neo", "ashen") else b("metal_grate"))
        bp.phase = PH_FURNISH
        for x in (X - 1, X + 1):
            self.put(x, top + 2, Z, "sheave_wheel", N_)
        for (x, z), f in rim(rect(X - 2, Z - 2, X + 2, Z + 2)).items():
            self.rail(x, top + 2, z, f, "iron_rail", self.railm, rect(X - 2, Z - 2, X + 2, Z + 2))
        # the yard
        self.busy |= rect(ox, oz, ox + 8, oz + 8)
        self.start = (self.cx, 0)
        main = next(a for a in bp.anchors if a["kind"] == "door" and a.get("sub") is None and tuple(a["pos"]) == (ox + 4, 1, oz)) if any(tuple(a["pos"]) == (ox + 4, 1, oz) for a in bp.anchors if a["kind"] == "door") else None
        dx = ox + 4
        if oz >= 3:
            self.need = [(dx, z) for z in range(0, oz)]
            self.start = (dx, 0)
            z = 1
            self.need += [(x, z) for x in ()]
            for x in range(0, w):
                if abs(x - dx) > 0:
                    self.put(x, 1, oz - 1, "rail_track", E_) if x > dx and (x, oz - 1) not in self.busy else None
            for k, (x, z_) in enumerate(((dx + 2, oz - 1), (dx + 4, oz - 1))):
                if self.can([(x, z_)]):
                    self.take([(x, z_)])
                    self.put(x, 1, z_, "ore_tub", E_)
                    bp.anchor("storage", x, 1, z_, block=KID["ore_tub"], stand=(x, 1, z_ - 1))
            for i in range(3):                                                               # heaps of what came up
                x, z_ = 1 + rr.randrange(max(1, ox + 2)), 1 + rr.randrange(max(1, oz - 2))
                heap = disc(x, z_, 1.2)
                if self.can(heap):
                    self.take(heap)
                    bp.phase = PH_WALL
                    for q in heap:
                        bp.set(q[0], 1, q[1], b("gravel") if rr.random() < 0.5 else b("slag") if "slag" in B.BY_NAME else b("cobblestone"))
                    bp.set(x, 2, z_, b(("coal_ore", "iron_ore", "copper_ore")[rr.randrange(3)]))
                    bp.phase = PH_FURNISH
            self.piece(dx - 2, oz - 1, "signpost", N_) if (dx - 2, oz - 1) not in self.busy else None
            self.light(dx + 2, 1, N_)
            self.light(dx - 2, 1, N_)
            self.piece(1, oz - 1, "beam_engine" if c != "verdant" else "handcart", N_, front=True) if ox >= 2 else None
        for a in bp.anchors:
            if a["kind"] == "door" and tuple(a["pos"]) == (ox + 4, 1, oz):
                a["main"] = True
                a.pop("sub", None)
                a["outside"] = (ox + 4, 1, oz - 1)
        self.settle()
        self.left_stations = []
        self.door_x, self.door_at = dx, (dx, 1, oz)
        bp.meta.update({k: v for k, v in sub.meta.items() if k in ("depth",)})
        self.extra["depth"] = sub.meta.get("depth")
        self.close(1, top + 4)
        assert main is None or main


assert LEFT and W_ and PH_FLOOR
