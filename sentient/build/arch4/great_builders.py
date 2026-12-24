"""The great works themselves, one builder each (great.py has what they are raised with; docs/generation4.md what they are)."""
import math

from ...world import blocks as B, kit as K
from ..blueprint import PH_FLOOR, PH_WALL, PH_ROOF, PH_OPEN, PH_FURNISH
from ..house_engine import N_, E_, S_, W_
from ..structures.engine import BuildFailed
from .great import Great, Limb, KID, M, NEIGH, b, chamfer, disc, rect, rim, turned

# what is on the floors of a tower, four rooms each: from the street up, and the floors nobody has a post on
LOW = [("bakery_shop", "salon", "restaurant", "waiting"), ("office", "boardroom", "archive", "office"), ("studio", "office", "lounge", "office"), ("library", "lecture", "office", "gym"),
       ("ward", "waiting", "lab", "office")]
HIGH = [("office", "office", "boardroom", "office"), ("server", "control", "office", "office"), ("office", "lounge", "office", "archive"), ("studio", "office", "office", "waiting"),
        ("gym", "salon", "office", "lounge")]


class Builder(Great):
    # ================================================================================================ a tower
    def _shape(self, form, k, n, w, d, cx, cz):
        """The outline of a tower's storey."""
        t = k / float(max(1, n - 1))
        hw, hd = (w - 3) // 2, (d - 3) // 2
        if form == "setback":
            s = 0 if t < 0.32 else 3 if t < 0.62 else 5 if t < 0.84 else 7
            s = min(s, min(hw, hd) - 6)
            return chamfer(cx - hw + s, cz - hd + s, cx + hw - s, cz + hd - s, 0 if s == 0 else 2)
        if form == "round":
            r = min(hw, hd) * (0.80 + 0.20 * math.sin(math.pi * (0.12 + 0.80 * t)))
            return disc(cx, cz, max(7.0, r))
        if form == "turn":
            half = min(hw, hd) / 1.40 * (1.0 - 0.22 * t)
            return turned(cx, cz, max(6.0, half), math.radians(5.0) * k)
        if form == "taper":
            s = min(int(t * 7.0 + 0.3), min(hw, hd) - 6)
            return chamfer(cx - hw + s, cz - hd + s, cx + hw - s, cz + hd - s, 3 + s // 2)
        if form == "facet":                                                                            # (its corners cut deeper and shallower as it climbs)
            c = int(round(3 + 4.5 * (0.5 - 0.5 * math.cos(math.pi * 2.0 * t * 1.5))))
            s = int(t * 3.4)
            return chamfer(cx - hw + s, cz - hd + s, cx + hw - s, cz + hd - s, max(1, min(c, min(hw, hd) - s - 4)))
        if form == "garden":                                                                           # (slabs standing on open decks with trees on them)
            deck = k > 2 and k % 7 == 5 and k < n - 2
            s = 4 if deck else 0
            q = 1 if (k // 7) % 2 else 3
            return chamfer(cx - hw + s, cz - hd + s, cx + hw - s, cz + hd - s, q if not deck else 1)
        return chamfer(cx - hw, cz - hd, cx + hw, cz + hd, 2)

    def _tower(self, cx, cz, w, d, n, form, y0=0, k0=0, lobby=True, mid=()):
        """n storeys about a shaft of stairs, the first at y0.  Returns the outlines and the shaft."""
        cult, bp = self.cult, self.bp
        glassy = cult in ("meridian", "neo", "elder")
        glass, pier, span = self.glass, self.wall, self.wall2
        F = [self._shape(form, k, n, w, d, cx, cz) for k in range(n)]
        neon = b("rune_lamp") if cult == "elder" else None
        hue = ("neon_pink", "neon_cyan", "neon_violet", "neon_amber")[self.rr.randrange(4)] if cult == "neo" else None
        kw = KID["window_grid" if cult in ("iron", "stone", "frost") else "window"]
        wm = K.meta(0, M["cast_iron"] if cult in ("iron", "stone", "ashen") else self.carved)

        def skin(x, z, f, h):
            if f < 0:
                return pier
            a = abs((x - cx) if f in (0, 2) else (z - cz))
            edge = form != "turn" and sum((x + dx, z + dz) not in F[self._k] for dx, dz in NEIGH) >= 2
            if edge:
                return neon if neon is not None and form != "round" else pier
            if form == "turn":
                q = math.radians(5.0) * self._k
                u, v = abs((x - cx) * math.cos(q) + (z - cz) * math.sin(q)), abs((z - cz) * math.cos(q) - (x - cx) * math.sin(q))
                h_ = max(6.0, min((w - 3) // 2, (d - 3) // 2) / 1.40 * (1.0 - 0.22 * self._k / float(max(1, n - 1))))
                if min(u, v) > h_ - 1.0:                               # (the four edges, winding up round it)
                    return neon if neon is not None else pier
                return pier if h == 3 and cult == "elder" or min(u, v) < 0.6 else glass
            if form == "round":
                ang = (math.atan2(z - cz, x - cx) / math.tau * 16.0) % 1.0
                return pier if ang < 0.16 else glass
            if a % 4 == 0:
                return pier
            if glassy:
                return glass
            return (kw, (wm & ~3) | f) if h < 3 else span
        sx, sz = cx - 2, cz - 1
        for k in range(n):
            self._k = k
            y = y0 + 4 * k
            skip = ()
            if lobby and k == 1 and len(F[0]) > 280:                      # (the hall downstairs is two floors high, this one a gallery round it)
                edge = rim(F[1])
                skip = {c for c in F[1] if c not in edge and max(abs(c[0] - cx), abs(c[1] - cz)) > 7 and max(abs(c[0] - cx), abs(c[1] - cz)) < 11}
            self.storey(y, F[k], skin, edge=span if glassy else self.wall, skip=skip)
            if skip:
                self._well = skip
            if k + 1 < n and F[k] - F[k + 1]:
                over = F[k + 1]
                if form == "garden" and len(F[k] - over) > 60:
                    # a deck in the open: grass, trees, a rail, and the storeys over it on posts
                    self.lid(y + 4, F[k], over, roof=b("grass"), rail="iron_rail", rail_mat="steel")
                    edge = rim(over)
                    for (x, z) in sorted(F[k] - over):
                        if (x, z) in rim(F[k]) or any((x + dx, z + dz) in edge for dx, dz in NEIGH):
                            continue
                        r = self.rr.random()
                        if r < 0.05:
                            self._tree(x, y + 5, z, 3, *(("cherry", "blossom") if cult == "neo" else ("oak", "oak")))
                        elif r < 0.16:
                            bp.set(x, y + 5, z, KID["flower_tub"], K.meta(0, self.rr.randrange(8)))
                elif form == "setback" or len(F[k] - over) > 60:
                    self.lid(y + 4, F[k], over, rail="balustrade" if not glassy else "iron_rail", rail_mat=None if not glassy else "steel")
                    if form == "setback":
                        self.course(y + 4, F[k], "cornice")
                else:
                    self.lid(y + 4, F[k], over, rail=None)
        if hue:                                                            # (light run up its edges, and round it every so many floors)
            for k in range(n):
                c = F[k]
                self.pilasters(c, y0 + 4 * k, y0 + 4 * k + 3, lambda x, z, f: abs(x - cx) == abs(z - cz), mat=M[hue])
                if k % 6 == 5:
                    self.course(y0 + 4 * k + 4, c, "band", hue)
        top = y0 + 4 * n
        self.lid(top, F[-1], (), rail="balustrade" if not glassy else "iron_rail", rail_mat=None if not glassy else "steel")
        box, front = self.core(sx, sz, y0, top, wall=self.wall)
        # the shaft's head on the roof
        bp.phase = PH_ROOF
        for c in box:
            bp.set(c[0], top + 4, c[1], self.wall)
        # ways out onto the terraces
        bp.phase = PH_OPEN
        for k in range(n - 1):
            T = F[k] - F[k + 1]
            if form in ("setback", "garden") and T and len(T) > 40:
                rm = rim(F[k + 1])
                zz = min((z for (x, z) in rm if x == front[0]), default=None)
                if zz is not None and (front[0], zz - 1) in T:
                    for h in (1, 2):
                        bp.set(front[0], y0 + 4 * (k + 1) + h, zz, 0)
        return F, box, front

    def _floors(self, F, box, front, y0, low, first=0, names=LOW, more=HIGH, last="lounge"):
        n = len(F)
        for k in range(first, n):
            y = y0 + 4 * k
            if k == n - 1 and last:
                inner = F[k] - set(rim(F[k])) - box
                xs, zs = [c[0] for c in inner], [c[1] for c in inner]
                self.chamber(last, min(xs), min(zs), max(xs), max(zs), y, [front], k=k, cells=inner)
                continue
            nm = names[(k - first) % len(names)] if k < low else more[k % len(more)]
            if k >= low:
                self.quiet.add(y)
            cells = F[k]
            if k == 1 and getattr(self, "_well", None):
                self._gallery(y, cells, box, front)
                continue
            self.ring_rooms(y, k, cells, box, front, nm)

    def _gallery(self, y, cells, box, front):
        """The first floor: a gallery round the well of the hall below, with a rail."""
        well = self._well
        for (x, z) in well:
            for f, (dx, dz) in enumerate(NEIGH):
                c = (x + dx, z + dz)
                if c in cells and c not in well and self.standable(c[0], y + 1, c[1]):
                    self.bp.phase = PH_FURNISH
                    out = {q for q, (ex, ez) in enumerate(NEIGH) if (c[0] + ex, c[1] + ez) in well}
                    if len(out) == 1:
                        self.kit(c[0], y + 1, c[1], "iron_rail", (next(iter(out)) + 2) & 3, "steel")

    def _b_great_tower(self):
        w, d, cult, bp = self.w, self.d, self.cult, self.bp
        cx, cz = w // 2, d // 2
        n = max(8, min(28, (self.headroom - 20) // 4))
        if min(w, d) < 21 or self.headroom < 60:
            raise BuildFailed("tower: no room")
        forms = {"meridian": ("setback", "garden", "round", "facet"), "neo": ("facet", "turn", "round", "garden"), "elder": ("turn",), "iron": ("setback",)}.get(cult, ("setback",))
        form = forms[self.rr.randrange(len(forms))]
        base = self._shape(form, 0, n, w, d, cx, cz)
        self.ground(base, floor=b({"meridian": "marble_tiles", "neo": "polished_granite"}.get(cult, "checker_tiles")))
        self.floorb = b({"meridian": "parquet", "neo": "planks_dark", "iron": "parquet"}.get(cult, "marble_tiles"))
        F, box, front = self._tower(cx, cz, w, d, n, form)
        top = 4 * n
        # the crown
        bp.phase = PH_ROOF
        if cult in ("iron", "meridian") and form == "setback":
            r = 6
            for y in range(top + 1, top + 5):
                for c in rim(chamfer(cx - r, cz - r, cx + r, cz + r, 2)):
                    if bp.blocks.get((c[0], y, c[1])) is None:
                        bp.set(c[0], y, c[1], self.wall if (c[0] + c[1]) % 3 else self.lamp)
            for c in chamfer(cx - r, cz - r, cx + r, cz + r, 2):
                bp.set(c[0], top + 5, c[1], self.wall2)
            self.spire(cx, cz, 4, top + 6, min(12, self.headroom - top - 8), b("steel_frame") if cult == "meridian" else self.domeb)
            way = (cx, cz - r)
            for h in (1, 2):
                bp.set(way[0], top + h, way[1], 0)
        elif cult == "neo":
            for q in range(3):                                        # (rings of light over the roof, on masts)
                ring = self._shape(form, n - 1, n, w, d, cx, cz)
                if top + 4 + q * 2 < self.headroom - 2:
                    for c in rim(ring):
                        if bp.blocks.get((c[0], top + 4 + q * 2, c[1])) is None:
                            bp.set(c[0], top + 4 + q * 2, c[1], self.wall2)
                    self.course(top + 4 + q * 2, ring, "band", ("neon_pink", "neon_cyan", "neon_violet")[q])
            for (sx_, sz_) in ((-1, -1), (1, 1), (-1, 1), (1, -1)):
                r = max(1, int(min(max(abs(c[0] - cx) for c in F[-1]), max(abs(c[1] - cz) for c in F[-1])) * 0.62))
                for y in range(top + 1, min(self.headroom - 3, top + 9)):
                    bp.set(cx + sx_ * r, y, cz + sz_ * r, b("steel_frame"))
        else:
            self.beacon(cx + 3, top + 5, cz + 1, min(9, self.headroom - top - 8), b("steel_frame") if self.tech > 0.6 else b("iron_bars"))
        # what the street sees: a canopy over tall doors, the name going up the front
        fz = min(z for (x, z) in F[0] if x == cx)
        self._well_in = None
        self.doorway(cx, fz, N_, wide=1, high=3)
        bp.phase = PH_ROOF
        for x in range(cx - 4, cx + 5):
            for z in range(max(-2, fz - 3), fz):
                bp.set(x, 4, z, self.wall2 if cult != "neo" else b("metal_cladding"))
        if cult == "neo" and form in ("setback", "taper"):
            self._sign(cx + 5, 8, fz - 1, 9)
        inner = F[0] - set(rim(F[0])) - box
        xs, zs = [c[0] for c in inner], [c[1] for c in inner]
        self.chamber("lobby", min(xs), min(zs), max(xs), max(zs), 0, [(cx, fz + 1), front], stations=list(self.spec.get("stations") or []), k=0, cells=inner,
                     ceil=8 if getattr(self, "_well", None) else 4, light=False)
        for (x, z) in sorted(inner)[::11]:
            for y in (4, 8):
                if bp.blocks.get((x, y, z), (0,))[0] and B.OPAQUE[bp.blocks[(x, y, z)][0]]:
                    bp.set(x, y, z, self.lamp)
                    break
        self._floors(F, box, front, 0, min(6, n - 1), first=1)
        self.lawn(rect(0, 0, w - 1, d - 1) - F[0])
        self.close(n, max(k[1] for k in bp.blocks), form=form)

    def _sign(self, x, y0, z, n):
        """A sign as high as a house, down the front of the building."""
        hue = B.NEON[("pink", "cyan", "amber", "red", "green")[self.rr.randrange(5)]]
        word = "".join(ch for ch in str(self.spec.get("name") or "KAWA").upper() if ch in K.LETTERS)[:n] or "TOWER"
        self.bp.phase = PH_ROOF
        for i in range(len(word) * 2 + 1):
            y = y0 + (len(word) * 2 - i)
            if y < self.headroom - 2:
                self.bp.set(x + 1, y, z, hue)
                if i % 2 == 1:
                    self.bp.set(x, y, z, KID["letter"], K.meta(N_, K.LETTERS.index(word[i // 2])))

    # ================================================================================================ two towers, bridged
    def _b_great_twins(self):
        w, d, bp, cult = self.w, self.d, self.bp, self.cult
        if w < 41 or d < 23 or self.headroom < 70:
            raise BuildFailed("twins: no room")
        n = max(12, min(26, (self.headroom - 16) // 4))
        half = min(d, w // 2 - 4)
        half -= 1 - half % 2
        cxs, cz = (half // 2 + 1, w - 2 - half // 2), d // 2
        pod = chamfer(1, 2, w - 2, d - 3, 3)
        self.ground(pod, floor=b("marble_tiles"))
        self.floorb = b("planks_dark" if cult == "neo" else "parquet")
        P = 3                                                       # the podium's storeys: shops, a hall, a garden on its roof
        skin = lambda x, z, f, h: self.wall if f < 0 or (x + z) % 5 == 0 else self.glass                 # noqa: E731
        for k in range(P):
            self.storey(4 * k, pod, skin, edge=self.wall2)
        self.lid(4 * P, pod, (), roof=b("grass"), rail="iron_rail", rail_mat="steel")
        self.course(4 * P, pod, "band", "neon_cyan" if cult == "neo" else None)
        form = ("round", "taper", "turn")[self.rr.randrange(3)] if cult != "elder" else "turn"
        T = []
        for i, cx in enumerate(cxs):
            m = n if i == 0 else n - 3
            F, box, front = self._tower(cx, cz, half, half, m, form, lobby=False)
            T.append((cx, F, box, front, m))
        # bridges, glass over glass
        a, c = T[0], T[1]
        for lv in (n // 3, n // 2 + 1, n - 5):
            y = 4 * lv
            if lv >= c[4] - 1 or lv <= P:
                continue
            xa = max(x for (x, z) in a[1][lv] if z == cz)
            xb = min(x for (x, z) in c[1][lv] if z == cz)
            bp.phase = PH_FLOOR
            for x in range(xa, xb + 1):
                for z in range(cz - 2, cz + 3):
                    bp.set(x, y, z, self.wall2 if abs(z - cz) == 2 else self.floorb)
                    bp.set(x, y + 4, z, self.wall2 if abs(z - cz) == 2 or x % 4 == 0 else self.glass)
                    for h in range(1, 4):
                        side = abs(z - cz) == 2
                        bp.set(x, y + h, z, (self.glass if side and x % 4 else self.wall if side else 0))
                if cult == "neo":
                    for s_ in (-1, 1):
                        self.kit(x, y, cz + s_ * 3, "band", S_ if s_ > 0 else N_, "neon_pink")
        # inside: the podium is one house, the towers two
        both = T[0][2] | T[1][2]
        fz = min(z for (x, z) in pod if x == w // 2)
        self.doorway(w // 2, fz, N_, wide=1)
        inner = pod - set(rim(pod))
        low = {c_ for c_ in inner if c_ not in both and not any(c_ in rim(T[i][1][0]) for i in (0, 1))}
        for i in (0, 1):                                            # (the towers' own walls come down through the podium: ways through them)
            cx, F, box, front, m = T[i]
            rm = rim(F[0])
            for k in range(P):
                for x, z in (((cx, min(z for (x, z) in F[k] if x == cx))), (max(x for (x, z) in F[k] if z == cz) if i == 0 else min(x for (x, z) in F[k] if z == cz), cz)):
                    bp.phase = PH_OPEN
                    for h in (1, 2, 3):
                        bp.set(x, 4 * k + h, z, 0)
        mid = {c_ for c_ in low if c_ not in T[0][1][0] and c_ not in T[1][1][0]}
        for k, nm in enumerate(("lobby", "market", "restaurant")):
            fl = {c_ for c_ in inner if c_ not in both and c_ not in set(rim(T[0][1][k])) and c_ not in set(rim(T[1][1][k])) and c_ not in T[0][1][k] and c_ not in T[1][1][k]}
            xs, zs = [q[0] for q in fl], [q[1] for q in fl]
            ent = [(w // 2, fz + 1)] if k == 0 else []
            for i in (0, 1):
                cx, F = T[i][0], T[i][1]
                x = (max(q[0] for q in F[k] if q[1] == cz) + 1) if i == 0 else (min(q[0] for q in F[k] if q[1] == cz) - 1)
                ent.append((x, cz))
            self.chamber(nm, min(xs), min(zs), max(xs), max(zs), 4 * k, ent, stations=list(self.spec.get("stations") or []) if k == 0 else [], k=k, cells=fl)
        assert mid is not None
        for i in (0, 1):
            cx, F, box, front, m = T[i]
            for k in range(P):
                fl = F[k] - set(rim(F[k])) - box
                xs, zs = [q[0] for q in fl], [q[1] for q in fl]
                self.chamber(("lobby", "salon", "lounge")[k] if i == 0 else ("bakery_shop", "gym", "library")[k], min(xs), min(zs), max(xs), max(zs), 4 * k, [front, (cx, min(z for (x, z) in F[k] if x == cx) + 1)], k=k, cells=fl)
            self._floors(F, box, front, 0, P + 4, first=P + 1 if P + 1 < m else P)
            # out onto the podium's garden
            zz = min(z for (x, z) in rim(F[P]) if x == front[0])
            bp.phase = PH_OPEN
            for h in (1, 2):
                bp.set(front[0], 4 * P + h, zz, 0)
            fl = F[P] - set(rim(F[P])) - box
            xs, zs = [q[0] for q in fl], [q[1] for q in fl]
            self.chamber("lounge", min(xs), min(zs), max(xs), max(zs), 4 * P, [front, (front[0], zz + 1)], k=P, cells=fl)
            top = 4 * m
            self.beacon(cx + 3, top + 5, cz + 1, min(8, self.headroom - top - 8), b("steel_frame"))
            if cult == "neo" and top + 3 < self.headroom - 2:
                for c_ in rim(F[-1]):
                    if bp.blocks.get((c_[0], top + 3, c_[1])) is None:
                        bp.set(c_[0], top + 3, c_[1], self.wall2)
                self.course(top + 3, F[-1], "band", "neon_pink" if i else "neon_cyan")
        bp.phase = PH_FURNISH
        for (x, z) in sorted(inner):
            if self.standable(x, 4 * P + 1, z) and (x, z) not in T[0][1][P] and (x, z) not in T[1][1][P]:
                r = self.rr.random()
                if r < 0.03:
                    self._tree(x, 4 * P + 1, z, self.rr.randrange(3, 5))
                elif r < 0.10:
                    bp.set(x, 4 * P + 1, z, KID["flower_tub"], K.meta(0, self.rr.randrange(8)))
                elif r < 0.12:
                    bp.set(x, 4 * P + 1, z, KID["bench"], K.meta(self.rr.randrange(4), K.variant(self.cult, 2)))
        if cult == "neo":
            self._sign(w // 2 + 6, 14, 1, 8)
        self.lawn(rect(0, 0, w - 1, d - 1) - pod)
        self.close(n, max(k[1] for k in bp.blocks), form=form)

    def _tree(self, x, y, z, h, log="oak", leaf="oak"):
        for q in range(h):
            self.bp.set(x, y + q, z, b("log_" + log))
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                for dy in range(-1, 2):
                    if dx * dx + dz * dz + dy * dy * 2 <= 5 and (dx or dz or dy >= 0) and self.bp.blocks.get((x + dx, y + h + dy, z + dz)) is None:
                        self.bp.set(x + dx, y + h + dy, z + dz, b("leaves_" + leaf))

    # ================================================================================================ a spire that turns
    def _b_great_spire(self):
        w, d, bp = self.w, self.d, self.bp
        cx, cz = w // 2, d // 2
        if min(w, d) < 21 or self.headroom < 56:
            raise BuildFailed("spire: no room")
        n = max(8, min(20, (self.headroom - 24) // 4))
        hall = disc(cx, cz, min(w, d) // 2 - 1)
        self.ground(hall)
        # the hall at its foot: a ring of columns under a terrace
        self.storey(0, hall, lambda x, z, f, h: self.wall if int((math.atan2(z - cz, x - cx) / math.tau * 24) % 1.0 * 4) == 0 or f < 0 or h == 3 else self.glass)
        self.lid(4, hall, (), rail="balustrade")
        self.course(4, hall, "cornice")
        F, box, front = self._tower(cx, cz, w - 5, d - 5, n, "turn", y0=0, lobby=False)
        top = 4 * n
        # the star room, and the crystal over it
        r = 7
        star = disc(cx, cz, r)
        for y in range(top + 1, top + 5):
            for c in rim(star):
                if (c[0] - cx) % 3 or y == top + 4:
                    if bp.blocks.get((c[0], y, c[1])) is None:
                        bp.set(c[0], y, c[1], self.glass if y < top + 4 else self.wall)
        bp.phase = PH_FLOOR
        for c in star:
            if bp.blocks.get((c[0], top, c[1]), (0,))[0] == 0:
                bp.set(c[0], top, c[1], self.wall)
        self.dome(cx, cz, r, top + 5, 7, self.glass, rib=self.gold, ribs=8)
        bp.phase = PH_ROOF
        tip = min(self.headroom - 2, top + 24)
        for y in range(top + 12, tip):
            for c in disc(cx, cz, 1.4 * (tip - y) / float(max(1, tip - top - 12))):
                bp.set(c[0], y, c[1], b("crystal"))
        # doors: the street's, the terrace's
        fz = min(z for (x, z) in hall if x == cx)
        self.doorway(cx, fz, N_, wide=1)
        rm = rim(F[0])
        for f in (N_, E_, S_, W_):
            dx, dz = NEIGH[f]
            for k in range(3, 14):
                c = (cx + dx * k, cz + dz * k)
                if c in rm and f != N_ or c in rm and f == N_:
                    bp.phase = PH_OPEN
                    for h in (1, 2, 3):
                        bp.set(c[0], h, c[1], 0)
        zz = min(z for (x, z) in rim(F[1]) if x == front[0])
        bp.phase = PH_OPEN
        for h in (5, 6):
            bp.set(front[0], h, zz, 0)
        zz = min((z for (x, z) in rim(star) if x == cx), default=cz - r)
        inner = hall - set(rim(hall)) - F[0]
        xs, zs = [c[0] for c in inner], [c[1] for c in inner]
        self.chamber("gallery", min(xs), min(zs), max(xs), max(zs), 0, [(cx, fz + 1)], stations=list(self.spec.get("stations") or []), k=0, cells=inner)
        core0 = F[0] - set(rim(F[0])) - box
        xs, zs = [c[0] for c in core0], [c[1] for c in core0]
        self.chamber("chamber", min(xs), min(zs), max(xs), max(zs), 0, [front], k=0, cells=core0)
        for k in range(1, n):
            y = 4 * k
            inner = F[k] - set(rim(F[k])) - box
            if not inner or front not in inner:
                continue
            xs, zs = [c[0] for c in inner], [c[1] for c in inner]
            if k > 6:
                self.quiet.add(y)
            nm = ("library", "study", "gallery", "library", "lounge", "chapel", "study")[k % 7]
            self.chamber(nm, min(xs), min(zs), max(xs), max(zs), y, [front] + ([(front[0], zz)] if False else []), k=k, cells=inner)
        inner = star - set(rim(star)) - box
        bp.phase = PH_FURNISH
        for i, f in enumerate((N_, E_, S_, W_)):
            dx, dz = NEIGH[f]
            c = (cx + dx * 5, cz + dz * 5)
            if c in inner and self.standable(c[0], top + 1, c[1]):
                bp.set(c[0], top + 1, c[1], KID["telescope"], K.meta(f, K.variant(self.cult, 4)))
        self.lawn(rect(0, 0, w - 1, d - 1) - hall)
        self.close(n + 2, max(k[1] for k in bp.blocks), form="turn")

    # ================================================================================================ a basilica
    def _b_great_basilica(self):
        w, d, bp = self.w, self.d, self.bp
        if w < 37 or d < 49 or self.headroom < 52:
            raise BuildFailed("basilica: no room")
        cx = w // 2
        R = 13
        zc = d - 2 - R - 3                                          # the middle of the crossing
        nw, aw = 8, 5                                               # half the nave, an aisle
        z0 = 8
        nave = rect(cx - nw - 1, z0, cx + nw + 1, zc)
        aisles = rect(cx - nw - aw - 2, z0, cx + nw + aw + 2, zc)
        drum = disc(cx, zc, R + 1)
        arms = rect(max(1, cx - R - 5), zc - 6, min(w - 2, cx + R + 5), zc + 6)
        body = aisles | drum | arms
        self.ground(body, floor=self.floorb)
        Hn, Ha = 17, 9
        win = KID["window_arch"]

        def tall(top, y0=1, sill=3, kind=win, every=4):
            def skin(x, z, f, h):
                a = abs(x - cx) if f in (0, 2) else abs(z - zc)
                y = y0 - 1 + h
                if f < 0 or a % every != every // 2 or y < sill or y > top - 3:
                    return self.wall
                return (kind, K.meta(f, self.carved))
            return skin
        # the aisles, then the nave's walls over them on columns
        self.storey(0, body, tall(Ha, 1), h=Ha + 1)
        bp.phase = PH_ROOF
        for c in body:
            if c not in nave and c not in drum:
                bp.set(c[0], Ha + 1, c[1], self.roofb if c not in rim(body) else self.wall)
        self.course(Ha + 1, body, "cornice")
        self.storey(Ha + 1, nave, tall(Hn, Ha + 2, Ha + 4), h=Hn - Ha, floor=None, skip=nave)
        for (x, z) in nave:                                        # (a storey of nothing: the nave goes up through it)
            if (x, z) not in rim(nave):
                bp.blocks.pop((x, Ha + 1, z), None)
        bp.phase = PH_WALL
        for z in range(z0 + 3, zc - R + 2, 4):
            for x in (cx - nw - 1, cx + nw + 1):
                for y in range(1, 7):
                    bp.set(x, y, z, KID["column"], K.meta(0, self.carved))
                bp.set(x, 7, z, self.wall)
        for x in (cx - nw - 1, cx + nw + 1):
            for z in range(z0 + 1, zc - R + 2):
                for y in range(8, Ha + 2):
                    bp.set(x, y, z, self.wall)
        self.course(Hn, nave, "cornice")
        # the vault: a half round of ribs, coffered with gold
        bp.phase = PH_ROOF
        for z in range(z0, zc + 1):
            for x in range(cx - nw - 1, cx + nw + 2):
                t = (x - cx) / float(nw + 1.2)
                y = Hn + int(round(7.0 * math.sqrt(max(0.0, 1.0 - t * t))))
                nx = min(cx + nw + 1, x + 1) if x >= cx else max(cx - nw - 1, x - 1)
                t2 = (nx - cx) / float(nw + 1.2)
                y2 = Hn + int(round(7.0 * math.sqrt(max(0.0, 1.0 - t2 * t2))))
                for yy in range(min(y, y2 if abs(x - cx) <= nw else y), y + 1):
                    if (x - cx) ** 2 + (z - zc) ** 2 > (R - 1) ** 2:
                        bp.set(x, yy, z, self.gold if z % 6 == 0 else self.wall)
                bp.set(x, y + 1, z, self.roofb if (x - cx) ** 2 + (z - zc) ** 2 > R * R else self.wall)
            if z in (z0,):
                for x in range(cx - nw - 1, cx + nw + 2):
                    t = (x - cx) / float(nw + 1.2)
                    for y in range(Hn, Hn + int(round(7.0 * math.sqrt(max(0.0, 1.0 - t * t)))) + 1):
                        bp.set(x, y, z, self.wall if (x - cx) ** 2 + (y - Hn - 3) ** 2 > 5 else KID["window_stained"], 0 if (x - cx) ** 2 + (y - Hn - 3) ** 2 > 5 else K.meta(N_, self.carved))
        # the drum and the dome
        Yd = Hn + 6
        bp.phase = PH_WALL
        within = body - set(rim(body))
        for y in range(1, Yd + 7):
            for (x, z), f in rim(drum).items():
                deep = z < zc - 4 and abs(x - cx) <= nw
                if y <= Ha and (x, z) in within or y <= Hn - 1 and deep:
                    bp.set(x, y, z, 0)
                    continue
                a = (math.atan2(z - zc, x - cx) / math.tau * 16) % 1.0
                if y >= Yd - 1 and y <= Yd + 3 and 0.30 < a < 0.70:
                    bp.set(x, y, z, win, K.meta(f if f >= 0 else 0, self.carved))
                elif bp.blocks.get((x, y, z), (0,))[0] == 0:
                    bp.set(x, y, z, self.wall)
        self.pilasters(drum, Yd - 2, Yd + 5, lambda x, z, f: ((math.atan2(z - zc, x - cx) / math.tau * 16) % 1.0) < 0.12)
        self.pilasters(body, 1, Ha, lambda x, z, f: (abs(x - cx) if f in (0, 2) else abs(z - zc)) % 4 == 0)
        self.pilasters(nave, Ha + 2, Hn - 1, lambda x, z, f: f in (1, 3) and abs(z - zc) % 4 == 0)
        self.course(Yd + 6, drum, "cornice")
        self.course(Yd - 3, drum, "band")
        top = self.dome(cx, zc, R + 0.4, Yd + 7, R + 2, self.domeb, rib=self.gold, ribs=16, eye=3)
        lan = disc(cx, zc, 3)
        for y in range(top - 1, top + 6):
            for c in rim(lan):
                bp.set(c[0], y, c[1], self.wall if (c[0] - cx) * (c[1] - zc) or y in (top - 1, top + 5) else self.glass)
        self.dome(cx, zc, 3.4, top + 6, 4, self.gold)
        bp.set(cx, top + 4, zc, self.lamp)
        self.kit(cx, top + 11, zc, "finial", 0, "gold")
        # a gallery inside the drum
        ring = {c for c in disc(cx, zc, R) if c not in disc(cx, zc, R - 3)} - set(rim(drum))
        bp.phase = PH_FLOOR
        for c in ring:
            bp.set(c[0], 16, c[1], self.floorb)
        for (x, z) in rim(disc(cx, zc, R - 2)):
            if (x, z) in ring:
                out = {q for q, (dx, dz) in enumerate(NEIGH) if (x + dx, z + dz) not in ring and (x + dx, z + dz) not in rim(drum)}
                if len(out) >= 1:
                    self.kit(x, 17, z, "balustrade", (min(out) + 2) & 3)
        # the front: steps, eight columns, a pediment, two bell towers
        bp.phase = PH_WALL
        for z in range(1, z0):
            for x in range(cx - 12, cx + 13):
                bp.set(x, 0, z, self.pave)
        for i, x in enumerate(range(cx - 9, cx + 10, 3)):
            if x == cx:
                continue
            for y in range(1, 12):
                self.kit(x, y, 3, "column", 0)
                if i % 2 == 0 and abs(x - cx) > 3:
                    self.kit(x, y, 6, "column", 0)
        bp.phase = PH_ROOF
        for x in range(cx - 11, cx + 12):
            for z in range(2, z0):
                bp.set(x, 12, z, self.wall)
        self.course(12, rect(cx - 11, 2, cx + 11, z0 - 1), "cornice")
        for k in range(0, 7):
            a = 11 - k * 2
            if a < 0:
                break
            for x in range(cx - a, cx + a + 1):
                for z in range(2, z0):
                    if z == 2 or abs(x - cx) >= a - 1:
                        bp.set(x, 13 + k, z, self.wall if z == 2 and (abs(x - cx) < a - 1) else self.roofb)
        self.kit(cx, 13 + 6, 2, "finial", 0, "gold")
        T = []
        for s in (-1, 1):
            tx = cx + s * 15
            sq = rect(tx - 4, z0 - 3, tx + 4, z0 + 4)
            n = 9
            for k in range(n):
                self.storey(4 * k, sq, lambda x, z, f, h, tx=tx: (win, K.meta(f, self.carved)) if h < 3 and k and f >= 0 and abs((x - tx) if f in (0, 2) else (z - z0)) in (1, 2) else self.wall)
                if k % 3 == 2:
                    self.course(4 * k + 4, sq, "cornice")
            for k in range(3):
                self.hollow(sq, 4 * k + 1, 4 * k + 3)
            box, front = self.core(tx - 2, z0, 0, 4 * n - 4, wall=self.wall)
            Yt = 4 * n
            self.lid(Yt, sq, (), rail="balustrade")
            belf = rect(tx - 3, z0 - 2, tx + 3, z0 + 3)
            for y in range(Yt + 1, Yt + 6):
                for (x, z) in rim(belf):
                    if abs(x - tx) == 3 and z in (z0 - 2, z0 + 3) or y == Yt + 5:
                        bp.set(x, y, z, self.wall)
            for c in belf:
                bp.set(c[0], Yt + 6, c[1], self.wall)
            self.dome(tx, z0, 3.5, Yt + 7, 5, self.domeb, rib=self.gold, ribs=8)
            bp.set(tx, Yt + 5, z0, KID["chain_hook"], K.meta(0, K.LOADS.index("bell")))
            # a door from the porch into its foot, one from its third floor onto the aisle's roof
            bp.phase = PH_OPEN
            for h in (1, 2):
                bp.set(tx - s * 4, h, z0 - 2, 0)
            T.append((tx, s, sq, box, front))
        # the way in, and what is inside
        self.doorway(cx, z0, N_, wide=2, high=5)
        bp.phase = PH_FURNISH
        inner = (nave | drum) - set(rim(body)) - set(rim(nave))
        inner |= {(x, z0 + 1) for x in range(cx - 2, cx + 3)}
        cells = {c for c in inner if z0 < c[1]}
        xs, zs = [c[0] for c in cells], [c[1] for c in cells]
        self.chamber("nave", min(xs), min(zs), max(xs), max(zs), 0, [(cx, z0 + 1)], stations=list(self.spec.get("stations") or []), k=0, cells=cells, light=False)
        for s in (-1, 1):
            cells = {(x, z) for (x, z) in aisles if (cx - nw - 1 - x) * -s > 0 and s > 0 and x > cx + nw + 1 or s < 0 and x < cx - nw - 1} - set(rim(body))
            cells = {c for c in cells if c[1] < zc - R + 1 and not any(c in q[2] for q in T)}
            if cells:
                xs, zs = [c[0] for c in cells], [c[1] for c in cells]
                near = (cx + s * (nw + 2), z0 + 6)
                self.chamber("chapel" if s < 0 else "gallery", min(xs), min(zs), max(xs), max(zs), 0, [near if near in cells else min(cells, key=lambda c: abs(c[0] - near[0]) + abs(c[1] - near[1]))], k=0, cells=cells, ceil=Ha + 1)
        for z in range(z0 + 5, zc - R, 8):
            for q in range(3):
                bp.set(cx, Hn + 5 - q, z, b("chain") if "chain" in B.BY_NAME else b("iron_bars"))
            bp.set(cx, Hn + 2, z, KID["chandelier"] if "chandelier" in KID else b("chandelier"), K.meta(0, K.variant(self.cult, 4)) if "chandelier" in KID else 0)
        self.lawn(rect(0, 0, w - 1, d - 1) - body - T[0][2] - T[1][2] - rect(cx - 11, 0, cx + 11, z0))
        self.close(2, max(k[1] for k in bp.blocks))

    # ================================================================================================ a cathedral
    def _b_great_cathedral(self):
        w, d, bp = self.w, self.d, self.bp
        if w < 35 or d < 55 or self.headroom < 56:
            raise BuildFailed("cathedral: no room")
        if self.cult in ("frost", "hearth"):                          # (white stone under slate: black it is only where the delvers cut it)
            self.wall, self.wall2, self.carved = (b("marble"), b("polished_granite"), M["marble"]) if self.cult == "frost" else (b("limestone_bricks"), b("stone_bricks"), M["limestone"])
        cx, z0 = w // 2, 4
        nw, aw = 6, 6                                               # half the nave, an aisle with its wall
        zt = z0 + int((d - 14) * 0.62)                              # the middle of the transept
        ze = d - 11                                                 # where the choir ends and the apse begins
        nave = rect(cx - nw - 1, z0, cx + nw + 1, ze)
        apse = {c for c in disc(cx, ze, nw + 1) if c[1] >= ze}
        arms = rect(1, zt - 4, w - 2, zt + 4)
        aisles = rect(cx - nw - aw, z0, cx + nw + aw, ze)
        body = aisles | arms | apse
        self.ground(body)
        Ha, Hn = 10, 23
        st = KID["window_stained"]

        def skin(top, sill, every=5, o=2):
            def f_(x, z, f, h, y0=0):
                y = y0 + h
                a = abs(x - cx) if f in (0, 2) else abs(z - zt)
                if f < 0 or a % every not in (o, o + 1) or y < sill or y > top - 2:
                    return self.wall
                return (st, K.meta(f, self.carved))
            return f_
        low = skin(Ha, 3)
        self.storey(0, body, low, h=Ha + 1)
        core_ = nave | apse
        inner = core_ - set(rim(core_))
        bp.phase = PH_ROOF
        for c in body - core_:
            if c not in arms:
                k = min(c[0] - (cx - nw - aw), (cx + nw + aw) - c[0], 5) // 2
                bp.set(c[0], Ha + 1 + k, c[1], self.roofb)
                for q in range(k):
                    bp.set(c[0], Ha + 1 + q, c[1], self.wall if c in rim(aisles) else self.roofb)
        # the arcades, and the high walls with their windows over them
        bp.phase = PH_WALL
        for (x, z), f in rim(core_).items():
            if (x, z) in apse and z > ze:
                for y in range(1, Hn + 1):
                    a = int((math.atan2(z - ze, x - cx) / math.tau * 30) % 3.0)
                    bp.set(x, y, z, (st, K.meta(f if f >= 0 else 0, self.carved))[0] if a == 1 and 4 <= y <= Hn - 3 else self.wall, K.meta(f if f >= 0 else 0, self.carved) if a == 1 and 4 <= y <= Hn - 3 else 0)
                continue
            if z == z0:
                for y in range(1, Hn + 1):
                    bp.set(x, y, z, self.wall)
                continue
            pier = (z - z0) % 5 == 0
            open_ = abs(z - zt) <= 3
            for y in range(1, Hn + 1):
                if y <= Ha - 1 and (not pier or open_) or open_ and y <= Hn - 3 and not pier and y <= Hn - 4:
                    bp.set(x, y, z, 0)
                elif y >= Ha + 4 and y <= Hn - 2 and (z - z0) % 5 in (2, 3) and not open_:
                    bp.set(x, y, z, st, K.meta(f if f >= 0 else 1, self.carved))
                else:
                    bp.set(x, y, z, self.wall)
            if pier and not open_:
                for y in range(1, 8):
                    bp.set(x, y, z, KID["column"], K.meta(0, self.carved))
        # the arms, as high as the nave
        A = arms - core_
        for (x, z), f in rim(arms).items():
            if (x, z) in core_:
                continue
            for y in range(Ha + 1, Hn + 1):
                a = abs(x - cx) if f in (0, 2) else abs(z - zt)
                on = f >= 0 and (a <= 2 if f in (1, 3) else a % 5 in (2, 3)) and Ha + 2 <= y <= Hn - 2
                bp.set(x, y, z, st if on else self.wall, K.meta(f, self.carved) if on else 0)
        # steep roofs, two up for every one in
        bp.phase = PH_ROOF
        for z in range(z0, ze + 1):
            for i in range(nw + 2):
                for x in (cx - nw - 1 + i, cx + nw + 1 - i):
                    for q in (1, 2):
                        bp.set(x, Hn + 2 * i + q, z, self.roofb)
            if z in (z0, ze):
                for i in range(1, nw + 2):
                    for x in range(cx - nw - 1 + i, cx + nw + 2 - i):
                        for q in (1, 2):
                            if bp.blocks.get((x, Hn + 2 * (i - 1) + q, z)) is None:
                                bp.set(x, Hn + 2 * (i - 1) + q, z, self.wall)
            if (z - z0) % 2 == 0:
                self.kit(cx, Hn + 2 * nw + 5, z, "ridge_crest", E_)
        for x in list(range(1, cx - nw - 1)) + list(range(cx + nw + 2, w - 1)):
            for i in range(5):
                for z in (zt - 4 + i, zt + 4 - i):
                    for q in (1, 2):
                        bp.set(x, Hn + 2 * i + q, z, self.roofb)
            if x in (1, w - 2):
                for i in range(1, 5):
                    for z in range(zt - 4 + i, zt + 5 - i):
                        for q in (1, 2):
                            if bp.blocks.get((x, Hn + 2 * (i - 1) + q, z)) is None:
                                bp.set(x, Hn + 2 * (i - 1) + q, z, self.wall)
        for (x, z) in apse:
            r = math.hypot(x - cx, z - ze)
            if z > ze:
                for y in range(Hn + 1, Hn + 2 + int((nw + 1.4 - r) * 1.7)):
                    if y >= Hn + int((nw + 1.4 - r - 1.3) * 1.7):
                        bp.set(x, y, z, self.roofb)
        self.spire(cx, zt, 2, Hn + 2 * nw + 3, min(17, self.headroom - Hn - 2 * nw - 6), self.roofb)
        # buttresses: a pier by the outer wall, an arch flung from it to the high one
        for z in range(z0 + 10, ze - 1, 5):
            if abs(z - zt) <= 6:
                continue
            for s in (-1, 1):
                x = cx + s * (nw + aw + 1)
                bp.phase = PH_WALL
                for y in range(1, 17):
                    bp.set(x, y, z, self.wall)
                    if y < 9:
                        bp.set(x + s, y, z, self.wall)
                self.kit(x + s, 9, z, "gargoyle", E_ if s > 0 else W_)
                self.kit(x, 17, z, "pinnacle", 0)
                for i in range(aw - 1):
                    bp.set(x - s * (i + 1), 16 + (i + 1) // 1, z, self.steps, W_ if s > 0 else E_)
                    bp.set(x - s * (i + 1), 15 + (i + 1), z, self.wall)
        self.course(Ha + 1, body, "band")
        self.course(Hn, core_, "cornice")
        # the front: two towers to the sky, a rose between them
        n = max(8, min(13, (self.headroom - 34) // 4))
        T = []
        for s in (-1, 1):
            tx = cx + s * (nw + 6)
            sq = rect(tx - 4, 1, tx + 4, 9)
            lan = KID["window_arch"]
            for k in range(n):
                self.storey(4 * k, sq, lambda x, z, f, h, k=k, tx=tx: (lan if k < n - 2 else KID["lattice"], K.meta(f, self.carved)) if k and f >= 0 and h < 3 + (k >= n - 2) and abs((x - tx) if f in (0, 2) else (z - 5)) in ((0,) if k % 2 else (1, 2)) else self.wall)
                if k in (2, 5, 8, n - 1):
                    self.course(4 * k + 4, sq, "cornice" if k == n - 1 else "band")
            self.pilasters(sq, 1, 4 * n - 1, lambda x, z, f, tx=tx: abs((x - tx) if f in (0, 2) else (z - 5)) == 4, kind="buttress")
            for k in range(6):
                self.hollow(sq, 4 * k + 1, 4 * k + 3)
            box, front = self.core(tx - 2, 5, 0, 4 * n - 4, wall=self.wall)
            Yt = 4 * n
            self.lid(Yt, sq, (), rail="balustrade")
            for (ax, az) in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
                bp.phase = PH_ROOF
                for q in range(1, 4):
                    bp.set(tx + ax, Yt + q, 5 + az, self.wall)
                self.kit(tx + ax, Yt + 4, 5 + az, "pinnacle", 0)
            self.spire(tx, 5, 3, Yt + 1, min(24, self.headroom - Yt - 4), self.roofb)
            bp.phase = PH_OPEN                                      # from the nave's first bay into the foot of it
            for h in (1, 2):
                bp.set(tx - s * 4, h, 3 if s > 0 else 7, 0)
                bp.set(tx - s * 4, h, 7, 0)
                bp.set(cx + s * (nw + 1), h, 7, 0)
            if s > 0:                                                # (its stair stands against that side: in by the porch)
                self._door(tx - 4, 1, 3, W_, main=False)
            T.append((tx, sq, box, front))
        bp.phase = PH_WALL
        for x in range(cx - nw, cx + nw + 1):
            for y in range(1, Hn + 1):
                bp.set(x, y, 3, self.wall)
        for (x, y) in {(x, y) for (x, y) in disc(cx, 17, 4)}:
            r = math.hypot(x - cx, y - 17)
            a = (math.atan2(y - 17, x - cx) / math.tau * 8) % 1.0
            for z in (3, z0):
                bp.set(x, y, z, 0)
            bp.set(x, y, 3, st if r > 0.6 and not (a < 0.12 and r > 2) else self.gold, K.meta(N_, self.carved) if r > 0.6 and not (a < 0.12 and r > 2) else 0)
        for x in range(cx - 5, cx + 6, 5):
            bp.phase = PH_OPEN
            for q in (-1, 0, 1):
                for y in range(1, 6 if q == 0 else 5):
                    for z in (3, z0):
                        bp.set(x + q, y, z, 0)
            self.kit(x - 1, 5, 3, "arch_left", N_)
            self.kit(x + 1, 5, 3, "arch_right", N_)
        self._door(cx, 1, z0, N_, main=True)
        self.door_x, self.door_at = cx, (cx, 1, z0)
        for x in range(cx - nw, cx + nw + 1):
            self.kit(x, 7, 2, "corbel", N_)
            if (x - cx) % 3 == 0:
                bp.set(x, 8, 2, KID["bust"] if "bust" in KID else b("statue"), K.meta(N_, 0))
        # inside
        cells = {c for c in (inner | (A - set(rim(arms))))}
        xs, zs = [c[0] for c in cells], [c[1] for c in cells]
        self.chamber("nave", min(xs), min(zs), max(xs), max(zs), 0, [(cx, z0 + 1)], stations=list(self.spec.get("stations") or []), k=0, cells=cells, light=False)
        for s in (-1, 1):
            cells = {(x, z) for (x, z) in aisles if s * (x - cx) > nw + 1 and z > 10 and z < zt - 4} - set(rim(body))
            xs, zs = [c[0] for c in cells], [c[1] for c in cells]
            self.chamber("chapel" if s < 0 else "gallery", min(xs), min(zs), max(xs), max(zs), 0, [(cx + s * (nw + 2), z0 + 8)], k=0, cells=cells, ceil=Ha + 1)
        for z in range(z0 + 7, ze, 10):
            for q in range(6):
                bp.set(cx, Hn - q, z, b("iron_bars"))
            bp.set(cx, Hn - 6, z, b("chandelier"))
        self.lawn(rect(0, 0, w - 1, d - 1) - body - T[0][1] - T[1][1] - rect(cx - nw - 1, 0, cx + nw + 1, z0))
        self.close(n, max(k[1] for k in bp.blocks))

    # ================================================================================================ a terminus
    def _b_great_station(self):
        w, d, bp, cult = self.w, self.d, self.bp, self.cult
        if w < 41 or d < 51 or self.headroom < 50:
            raise BuildFailed("station: no room")
        cx = w // 2
        head, shed = rect(1, 3, w - 2, 15), rect(2, 15, w - 3, d - 2)
        self.ground(head | shed)
        win = KID["window_arch"]
        frame = b("steel_frame") if cult != "aurelian" else b("oxidized_copper")

        def skin(k):
            def f_(x, z, f, h):
                a = abs(x - cx) if f in (0, 2) else abs(z - 9)
                if f < 0 or a % 4 == 0 or h == 3 and k != 1:
                    return self.wall2 if k == 0 else self.wall
                return (win, K.meta(f, self.carved))
            return f_
        for k in range(3):
            self.storey(4 * k, head, skin(k), edge=self.wall2)
            self.course(4 * k + 4, head, "cornice" if k == 2 else "band")
        self.lid(12, head, (), rail="balustrade")
        self.pilasters(head, 5, 11, lambda x, z, f: f != S_ and (abs(x - cx) if f in (0, 2) else abs(z - 9)) % 4 == 0)
        # the clock tower
        tw = rect(cx - 5, 0, cx + 5, 10)
        n = max(9, min(14, (self.headroom - 20) // 4))
        for k in range(n):
            self.storey(4 * k, tw, lambda x, z, f, h, k=k: (win, K.meta(f, self.carved)) if k > 0 and k < n - 2 and f >= 0 and h < 3 and abs((x - cx) if f in (0, 2) else (z - 5)) in (2, 3) else self.wall2 if k < 3 else self.wall)
        for k in (3, 7, n - 3):
            self.course(4 * k, tw, "band")
        self.pilasters(tw, 13, 4 * n - 1, lambda x, z, f: abs((x - cx) if f in (0, 2) else (z - 5)) in (1, 5))
        Yt = 4 * n
        self.course(Yt, tw, "cornice")
        self.lid(Yt, tw, (), rail="balustrade")
        box, front = self.core(cx - 2, 6, 0, Yt, wall=self.wall)
        bp.phase = PH_ROOF
        for f in (N_, E_, S_, W_):
            dx, dz = NEIGH[f]
            for (u, v) in disc(0, 0, 4):
                x, z = (cx + u, 5 + dz * 5) if f in (0, 2) else (cx + dx * 5, 5 + u)
                y = Yt - 6 + v
                r = math.hypot(u, v)
                bp.set(x, y, z, self.gold if r > 3.4 or r < 0.6 else b("concrete_dark") if u == 0 and 0 < v < 3 or v == 0 and 0 < u * (1 if f in (0, 1) else -1) < 3 else b("concrete_white"))
                for c_ in ((x + dx, y, z + dz),):                      # (nothing hung over the dial)
                    bp.blocks.pop(c_, None)
        for (ax, az) in ((-4, -4), (4, -4), (-4, 4), (4, 4), (0, -4), (0, 4), (-4, 0), (4, 0)):
            for y in range(Yt + 1, Yt + 5):
                if bp.blocks.get((cx + ax, y, 5 + az), (0,))[0] == 0:
                    self.kit(cx + ax, y, 5 + az, "column", 0)
        for i, y in enumerate(range(Yt + 5, min(Yt + 14, self.headroom - 3))):
            r = max(0, 5 - i // 2 - (i > 5))
            for c in chamfer(cx - r, 5 - r, cx + r, 5 + r, 1 if r > 2 else 0):
                if i % 2 or c in rim(chamfer(cx - r, 5 - r, cx + r, 5 + r, 1 if r > 2 else 0)):
                    bp.set(c[0], y, c[1], self.domeb)
        # the shed: a vault of iron and glass
        pane = b("glass_blue") if cult != "meridian" else b("glass_teal")
        zc0, zc1 = 15, d - 2
        hw = cx - 2
        for (x, z), f in rim(shed).items():
            if z == 15:
                continue
            for y in range(1, 8):
                a = abs(z - 40)
                bp.set(x, y, z, self.wall if z == zc1 and abs(x - cx) > hw - 1 or a % 5 == 0 or y > 5 or f < 0 else (win if f in (1, 3) else self.glass), K.meta(f, self.carved) if f in (1, 3) and a % 5 and y <= 5 else 0)
        bp.phase = PH_ROOF
        Hv = 17
        for z in range(zc0, zc1 + 1):
            last = None
            for i in range(2 * hw + 1):
                x = cx - hw + i
                t = (x - cx) / float(hw + 0.6)
                y = 7 + int(round(Hv * math.sqrt(max(0.0, 1.0 - t * t))))
                lo, hi = (y, y) if last is None else (min(y, last), max(y, last))
                for yy in range(lo, hi + 1):
                    bp.set(x, yy, z, frame if z % 5 == 0 or abs(x - cx) in (0, hw) or i % 7 == 0 else pane)
                last = y
            if z in (zc0, zc1):
                for x in range(cx - hw, cx + hw + 1):
                    t = (x - cx) / float(hw + 0.6)
                    top = 7 + int(round(Hv * math.sqrt(max(0.0, 1.0 - t * t))))
                    for y in range(8 if z == zc1 else 13, top):
                        bp.set(x, y, z, frame if x % 4 == 0 or y % 5 == 0 else pane)
        # the ways between the hall and the platforms, and out at the back
        self.doorway(cx, 0, N_, wide=1, high=3)
        bp.phase = PH_OPEN
        for x in (cx, cx - 1, cx + 1, cx - 12, cx - 11, cx + 11, cx + 12):
            for z in (10, 15) if abs(x - cx) <= 1 else (15,):
                for y in range(1, 4):
                    if (x, z) not in box:
                        bp.set(x, y, z, 0)
        for s in (-1, 1):
            for y in range(1, 4):
                for z in (4, 8, 9):
                    bp.set(cx + s * 5, y, z, 0)
            for y in range(1, 4):
                bp.set(cx + s * 12, y, 3, 0)
                bp.set(cx + s * 9, y, zc1, 0)
            self._door(cx + s * 12, 1, 3, N_, main=False)
        for f in (4, 8):
            for h in (1, 2):
                for s in (-1, 1):
                    bp.set(cx + s * 5, f + h, 4, 0)
        # tracks and trains
        for s in (-1, 1):
            tx = cx + s * 6
            bp.phase = PH_FLOOR
            for z in range(18, zc1 + 1):
                for q in (-1, 0, 1):
                    bp.set(tx + q, 0, z, b("gravel"))
                bp.set(tx, 0, z, b("monorail_track"))
            self._train(tx, 22, min(zc1 - 3, 22 + 26), s)
        # rooms
        inner = head - set(rim(head)) - tw
        for s, nm in ((-1, ("waiting", "restaurant", "office")), (1, ("market", "lounge", "archive"))):
            for k in range(3):
                cells = {c for c in inner if s * (c[0] - cx) > 5}
                xs, zs = [c[0] for c in cells], [c[1] for c in cells]
                self.chamber(nm[k], min(xs), min(zs), max(xs), max(zs), 4 * k, [(cx + s * 6, 4)] + ([(cx + s * 12, 4), (cx + s * 12, 14)] if k == 0 else []), stations=list(self.spec.get("stations") or []) if k == 0 and s > 0 else [], k=k, cells=cells)
        in_t = tw - set(rim(tw)) - box
        for k in range(1, n):
            xs, zs = [c[0] for c in in_t], [c[1] for c in in_t]
            if k > 4:
                self.quiet.add(4 * k)
            if k in (3, 4, n - 1):
                self.chamber("office" if k < 5 else "lounge", min(xs), min(zs), max(xs), max(zs), 4 * k, [front], k=k, cells=in_t)
        for s, nm in ((-1, "market"), (1, "platform")):
            cells = {(x, z) for (x, z) in shed if s * (x - cx) > 8 and z > 16} - set(rim(shed))
            xs, zs = [c[0] for c in cells], [c[1] for c in cells]
            self.chamber(nm, min(xs), min(zs), max(xs), max(zs), 0, [(cx + s * 11, 16), (cx + s * 9, zc1 - 1)], k=0, cells=cells, ceil=7, light=False)
        cells = {(x, z) for (x, z) in shed if abs(x - cx) < 4 and z > 17} - set(rim(shed))
        xs, zs = [c[0] for c in cells], [c[1] for c in cells]
        self.chamber("waiting", min(xs), min(zs), max(xs), max(zs), 0, [(cx, 18)], k=0, cells=cells, ceil=7, light=False)
        bp.phase = PH_FURNISH
        for z in range(20, zc1 - 2, 10):
            for s in (-1, 1):
                if self.standable(cx + s * 3, 1, z):
                    bp.set(cx + s * 3, 1, z, KID["street_light"], K.meta(0, K.variant(cult, 2)))
        self.lawn(rect(0, 0, w - 1, d - 1) - head - shed - tw)
        self.close(n, max(k[1] for k in bp.blocks))

    def _train(self, tx, z0, z1, s):
        """An engine and its carriages, a door open in each."""
        bp, old = self.bp, self.cult in ("iron", "aurelian")
        body, band = (b("iron_block"), b("brass_block")) if old else (b("white_composite"), b("led_panel"))
        bp.phase = PH_WALL
        z = z0
        k = 0
        while z + 7 <= z1:
            L = 7
            for q in range(L):
                for x in range(tx - 1, tx + 2):
                    bp.set(x, 1 if k else 1, z + q, b("metal_plate"))
                    if k == 0 and old:                               # the engine: a boiler, a chimney, a cab
                        for y in (2, 3):
                            bp.set(x, y, z + q, body if q < 5 else (b("bricks_brown") if q == 6 and abs(x - tx) == 1 else 0))
                    else:
                        edge = abs(x - tx) == 1 or q in (0, L - 1)
                        for y in (2, 3):
                            bp.set(x, y, z + q, (self.glass if y == 3 and q % 3 and abs(x - tx) == 1 else body) if edge else 0)
                        bp.set(x, 4, z + q, band if q in (0, L - 1) else body)
            if k == 0 and old:
                bp.set(tx, 4, z + 1, b("smokestack"))
                bp.set(tx, 4, z + 3, b("brass_block"))
                for x in range(tx - 1, tx + 2):
                    for q in (5, 6):
                        bp.set(x, 5, z + q, body)
                bp.set(tx, 2, z - 1, self.lamp)
            z += L + 1
            k += 1

    # ================================================================================================ a stepped mountain
    def _b_great_ziggurat(self):
        w, d, bp, cult = self.w, self.d, self.bp, self.cult
        n = 7
        side = min(w, d - 10)
        side -= 1 - side % 2
        if side < 45 or self.headroom < 48:
            raise BuildFailed("ziggurat: no room")
        cx, z0 = w // 2, d - side - 1
        cz = z0 + side // 2
        half = side // 2
        F = [rect(cx - half + 3 * k, cz - half + 3 * k, cx + half - 3 * k, cz + half - 3 * k) for k in range(n)]
        self.ground(F[0])
        Y = lambda k: 4 * k                                                                                                       # noqa: E731

        def skin(x, z, f, h):
            a = abs(x - cx) if f in (0, 2) else abs(z - cz)
            if f >= 0 and h == 2 and a % 6 == 3 and self._k:
                return (KID["window_arch"], K.meta(f, self.carved))
            return self.gold if h == 3 and a % 6 == 0 and self._k % 2 == 0 else self.wall if (a // 3 + self._k) % 2 else self.wall2
        for k in range(n):
            self._k = k
            self.storey(Y(k), F[k], skin)
            over = F[k + 1] if k + 1 < n else ()
            self.lid(Y(k + 1), F[k], over, roof=b("grass") if cult != "ashen" else self.pave, rail="balustrade" if cult != "ashen" else "iron_rail")
            self.course(Y(k + 1), F[k], "cornice" if k % 2 == 0 else "band")
            if k == 0:                                                   # (above, the terraces are for walking round)
                self.pilasters(F[k], 1, 3, lambda x, z, f: (abs(x - cx) if f in (0, 2) else abs(z - cz)) % 6 == 0)
        top = Y(n)
        box, front = self.core(cx - 2, cz - 1, 0, top, wall=self.wall)
        # the great stair, straight up the front
        zt = cz - half + 3 * (n - 1)
        for i in range(top):
            z = zt - top + i
            y = i + 1
            for x in range(cx - 4, cx + 5):
                bp.phase = PH_ROOF
                if abs(x - cx) == 4:
                    for q in range(1, y + 1):
                        if q > y - 6 or z < cz - half:
                            bp.set(x, q, z, self.wall)
                    if i % 4 == 0:
                        self.kit(x, y + 1, z, "urn_stone", 0)
                    continue
                bp.set(x, y, z, self.steps, S_)
                for q in range(1, y):
                    if q > y - 6 or z < cz - half:
                        bp.set(x, q, z, self.wall)
                for q in (1, 2, 3):
                    bp.set(x, y + q, z, 0)
        for x in range(cx - 3, cx + 4):                              # (out onto the summit)
            for q in (1, 2, 3):
                bp.set(x, top + q, zt, 0)
        # the shrine on it
        sh = rect(cx - 4, cz - 4, cx + 4, cz + 4)
        for y in range(top + 1, top + 6):
            for (x, z), f in rim(sh).items():
                a = abs(x - cx) if f in (0, 2) else abs(z - cz)
                if (x, z) in box or a <= 1 and y < top + 4:
                    continue
                if bp.blocks.get((x, y, z)) is None:
                    if a % 2 == 0 and y < top + 5:
                        self.kit(x, y, z, "column", 0)
                    elif y == top + 5:
                        bp.set(x, y, z, self.wall)
        for c in sh:
            bp.set(c[0], top + 6, c[1], self.wall)
        self.course(top + 6, sh, "cornice")
        self.dome(cx, cz, 4, top + 7, 5, self.gold if cult != "ashen" else b("rusted_iron"), eye=1)
        bp.set(cx, min(self.headroom - 2, top + 13), cz, self.lamp)
        # doors: beside the stair at the foot, and out onto every terrace
        dx_ = cx - 9
        st = list(self.spec.get("stations") or [])
        self.doorway(dx_, cz - half, N_, wide=1)
        names = [("gallery", "baths", "pantry", "studio"), ("library", "dormitory", "lecture", "chapel"), ("lounge", "gallery", "salon", "library"), ("chamber", "archive", "chamber", "greenhouse"),
                 ("chapel", None, "chapel", None), (None, None, None, None), (None, None, None, None)]
        for k in range(n):
            y = Y(k)
            extra = {N_: [(dx_, cz - half + 1)]} if k == 0 else {}
            if k:
                h_ = half - 3 * k
                bp.phase = PH_OPEN
                for f, c in ((E_, (cx + h_, cz)), (W_, (cx - h_, cz)), (S_, (cx, cz + h_))):
                    for h in (1, 2, 3):                                # (and no half column in front of it)
                        if h < 3:
                            bp.set(c[0], y + h, c[1], 0)
                        bp.blocks.pop((c[0] + NEIGH[f][0], y + h, c[1] + NEIGH[f][1]), None)
                    ix, iz = c[0] - NEIGH[f][0], c[1] - NEIGH[f][1]
                    extra[f] = [(ix, iz)]
            self.ring_rooms(y, k, F[k], box, front, names[k], extra=extra, stations={"chapel": st, "gallery": st if k else [], "chamber": st, "library": st if k > 1 else []})
        # gardens
        bp.phase = PH_FURNISH
        for k in range(n - 1):
            for (x, z) in sorted(F[k] - F[k + 1] - set(rim(F[k]))):
                y = Y(k + 1) + 1
                if abs(x - cx) <= 4 and z < cz or not self.standable(x, y, z) or min(abs(x - cx), abs(z - cz)) <= 1:
                    continue
                ring = max(abs(x - cx), abs(z - cz)) - (half - 3 * k)
                if ring == -1 and (x + z) % 3 == 0:
                    if cult == "ashen":
                        bp.set(x, y, z, KID["part_heap"], K.meta(0, 0))
                    elif (x + z) % 9 == 0:
                        self._tree(x, y, z, 3, "palm" if cult == "sun" and "log_palm" in B.BY_NAME else "oak", "palm" if cult == "sun" and "leaves_palm" in B.BY_NAME else "oak")
                    else:
                        bp.set(x, y, z, KID["flower_tub"], K.meta(0, self.rr.randrange(8)))
        self.lawn(rect(0, 0, w - 1, d - 1) - F[0])
        self.close(n + 1, max(k[1] for k in bp.blocks))

    # ================================================================================================ a tree with a town in it
    def _b_great_tree(self):
        w, d, bp, cult = self.w, self.d, self.bp, self.cult
        if min(w, d) < 39 or self.headroom < 66:
            raise BuildFailed("tree: no room")
        cx, cz = w // 2, d // 2
        log, leaf, plank = {"elder": ("log_birch", "leaves_golden", "planks_birch"), "hearth": ("log_oak", "leaves_oak", "planks_oak")}.get(cult, ("log_jungle", "leaves_jungle", "planks_jungle"))
        log, leaf, plank = (b(q) if q in B.BY_NAME else b(alt) for q, alt in ((log, "log_oak"), (leaf, "leaves_oak"), (plank, "planks_oak")))
        leaf2 = b("leaves_willow") if "leaves_willow" in B.BY_NAME else leaf
        blossom = b("leaves_blossom") if "leaves_blossom" in B.BY_NAME else leaf
        self.floorb = plank
        rr = self.rr
        H = min(60, 4 * ((self.headroom - 26) // 4))
        base = disc(cx, cz, 9)
        self.ground(base, floor=plank, pave=b("moss_block"))
        limbs = []
        # roots, and the trunk leaning a little one way and the other
        for i in range(9):
            a = i * math.tau / 9 + 0.35 + rr.random() * 0.3
            if abs(math.sin(a - (-math.pi / 2))) < 0.42 and math.sin(a) < 0:
                continue                                              # (not across the way in)
            L_ = min(cx, cz) - 3 - rr.random() * 3
            limbs.append(Limb((cx + math.cos(a) * 5, 6, cz + math.sin(a) * 5), (cx + math.cos(a) * L_, 0, cz + math.sin(a) * L_), 2.6, 1.0, log))
        prev = (cx, 0, cz)
        for k in range(1, 7):
            y = H * k / 6.0
            q = (cx + math.sin(k * 1.9) * 0.7, y, cz + math.cos(k * 1.3) * 0.7)
            limbs.append(Limb(prev, q, 8.4 - (k - 1) * 0.42 if k > 1 else 9.0, 8.4 - k * 0.42, log))
            prev = q
        decks = [y for y in (12, 24, 36, 48) if y <= H - 8]
        rad = {12: min(w, d) / 2.0 - 4, 24: min(w, d) / 2.0 - 2, 36: min(w, d) / 2.0 - 5, 48: min(w, d) / 2.0 - 9}
        for y in decks:                                               # what holds the decks up
            for i in range(6):
                a = i * math.tau / 6 + y * 0.13
                limbs.append(Limb((cx + math.cos(a) * 5, y - 7, cz + math.sin(a) * 5), (cx + math.cos(a) * (rad[y] - 1.5), y - 1.2, cz + math.sin(a) * (rad[y] - 1.5)), 1.5, 0.8, log))
        for i in range(8):                                            # and the crown
            a = i * math.tau / 8 + 0.4
            limbs.append(Limb((cx, H - 4, cz), (cx + math.cos(a) * 13, H + 5 + (i % 3) * 3, cz + math.sin(a) * 13), 2.2, 0.9, log))
        self.solid(limbs, hollow=True)
        for f in range(0, H, 4):                                      # floors in the trunk
            for c in disc(cx, cz, 6):
                if f and (bp.blocks.get((c[0], f, c[1])) or (0,))[0] == 0:
                    bp.set(c[0], f, c[1], plank)
        for (x, z) in disc(cx, cz, 5):
            for y in range(1, H):
                if y % 4:
                    v = bp.blocks.get((x, y, z))
                    if v is not None and v[0] in (log,):
                        bp.set(x, y, z, 0)
        top = decks[-1]
        box, front = self.core(cx - 2, cz - 1, 0, top, wall=plank)
        # the crown: clouds of leaves, never lower than three over anybody's head
        blobs = []
        for i in range(20):
            a = rr.random() * math.tau
            r = (0.25 + 0.75 * rr.random()) * (min(w, d) / 2.0 - 7)
            y = H + 2 + rr.random() * 13 - r * 0.25
            blobs.append((cx + math.cos(a) * r, y, cz + math.sin(a) * r, 4.6 + rr.random() * 2.6))
        for y in decks:
            for i in range(5):
                a = i * math.tau / 5 + y
                blobs.append((cx + math.cos(a) * (rad[y] + 0.5), y - 3.5, cz + math.sin(a) * (rad[y] + 0.5), 2.6 + rr.random()))
        clear = {(x, y, z) for y0 in decks for (x, z) in disc(cx, cz, rad[y0]) for y in range(y0, y0 + 7)}
        leaves = {}
        for (bx, by, bz, r) in blobs:
            m = leaf if rr.random() < 0.6 else leaf2 if rr.random() < 0.6 else blossom
            for L_ in (Limb((bx, by, bz), (bx, by + 0.01, bz), r, r, m, k=(1.15, 0.72, 1.15)),):
                for c in L_.cells():
                    if 0 <= c[0] < w and 0 <= c[2] < d and 3 < c[1] < self.headroom - 1 and c not in clear:
                        leaves[c] = m
        bp.phase = PH_ROOF
        for (x, y, z), m in leaves.items():
            if all((x + dx, y + dy, z + dz) in leaves for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))) or bp.blocks.get((x, y, z)) is not None or rr.random() < 0.05:
                continue
            bp.set(x, y, z, m)
        # the decks: planks, a rail, ways out of the trunk on every side, round houses on them
        st = list(self.spec.get("stations") or [])
        names = [("restaurant", "bakery_shop", "salon", "market"), ("library", "lecture", "lounge", "studio"), ("chapel", "gallery", "lounge", "chamber"), ("chapel", "lounge")]
        for di, y in enumerate(decks):
            dk = disc(cx, cz, rad[y])
            trunk = disc(cx, cz, 7)
            bp.phase = PH_FLOOR
            for c in dk:
                if c not in box and (c not in disc(cx, cz, 5) or (bp.blocks.get((c[0], y, c[1])) or (0,))[0] == 0):
                    bp.set(c[0], y, c[1], plank if c not in rim(dk) else log)
            for (x, z) in dk - trunk:
                for q in range(1, 6):
                    v = bp.blocks.get((x, y + q, z))
                    if v is not None and v[0]:
                        bp.set(x, y + q, z, 0)
            for (x, z), f in rim(dk).items():
                if f >= 0:
                    self.rail(x, y + 1, z, f, "balustrade", "bamboo" if cult == "verdant" else "oak", dk)
            bp.phase = PH_OPEN
            for f, (dx, dz) in enumerate(NEIGH):
                for k in range(3, 10):
                    for side in (0, 1) if f != N_ else (0,):
                        x, z = cx + dx * k + (side if dz else 0), cz + dz * k + (side if dx else 0)
                        if (x, z) in box:
                            continue
                        for q in (1, 2, 3):
                            v = bp.blocks.get((x, y + q, z))
                            if v is not None and v[0]:
                                bp.set(x, y + q, z, 0)
            for (x, z) in disc(cx, cz, 6) - box:                         # (the passage round the stair)
                for q in (1, 2, 3):
                    v = bp.blocks.get((x, y + q, z))
                    if v is not None and v[0] in (log,):
                        bp.set(x, y + q, z, 0)
            m = len(names[di])
            for i in range(m):
                a = (i + 0.5) * math.tau / m + math.pi / 2 * 0
                R_ = min(rad[y] - 5.2, 13.5)
                hx, hz = int(round(cx + math.cos(a) * R_)), int(round(cz + math.sin(a) * R_))
                hut = disc(hx, hz, 4)
                if any(c not in dk or c in trunk for c in hut):
                    hut = disc(hx, hz, 3)
                    if any(c not in dk or c in disc(cx, cz, 6) for c in hut):
                        continue
                self.storey(y, hut, lambda x, z, f, h, hx=hx, hz=hz: plank if f < 0 or h == 3 or (x - hx) * (z - hz) else (KID["window_lattice"], K.meta(f, M["bamboo" if cult == "verdant" else "oak"])), floor=plank, edge=plank)
                r = max(abs(c[0] - hx) for c in hut) + 1
                bp.phase = PH_ROOF
                for q in range(0, r + 1):
                    for c in disc(hx, hz, r - q) if r - q > 0 else {(hx, hz)}:
                        if c not in (disc(hx, hz, r - q - 1) if r - q - 1 > 0 else {(hx, hz)} if q < r else set()) or q == r:
                            if bp.blocks.get((c[0], y + 4 + q, c[1])) is None or bp.blocks[(c[0], y + 4 + q, c[1])][0] == 0:
                                bp.set(c[0], y + 4 + q, c[1], b("thatch") if cult != "elder" else b("roof_copper"))
                f = min(range(4), key=lambda q: math.hypot(hx + NEIGH[q][0] * 4 - cx, hz + NEIGH[q][1] * 4 - cz))
                dr = r - 1
                dx, dz = hx + NEIGH[f][0] * dr, hz + NEIGH[f][1] * dr
                bp.phase = PH_OPEN
                self._door(dx, y + 1, dz, f, main=False)
                inner = hut - set(rim(hut))
                ent = (dx - NEIGH[f][0], dz - NEIGH[f][1])
                xs, zs = [c[0] for c in inner], [c[1] for c in inner]
                self.chamber(names[di][i], min(xs), min(zs), max(xs), max(zs), y, [ent], k=y // 4, cells=inner, stations=st if di == 0 else [])
            bp.phase = PH_FURNISH
            for (x, z) in sorted(rim(disc(cx, cz, rad[y] - 1))):
                if (x * 3 + z) % 7 == 0 and (bp.blocks.get((x, y - 1, z)) or (0,))[0] == 0 and (x, z) in dk:
                    bp.set(x, y - 1, z, b("hanging_lantern"))
        # the hall at its foot
        self.doorway(cx, min(z for (x, z) in base if x == cx) + 1, N_, wide=0, high=3)
        dz0 = self.door_at[2]
        for z in range(dz0 - 1, cz - 2):
            for x in (cx - 1, cx, cx + 1):
                for q in (1, 2, 3):
                    if (x, z) not in box and not (z == dz0 and x == cx) and (z != dz0):
                        bp.set(x, q, z, 0)
        inner = {c for c in disc(cx, cz, 6) if c not in box and self.standable(c[0], 1, c[1])}
        xs, zs = [c[0] for c in inner], [c[1] for c in inner]
        self.chamber("chamber", min(xs), min(zs), max(xs), max(zs), 0, [(cx, dz0 + 1), front], stations=st, k=0, cells=inner)
        self.lawn(rect(0, 0, w - 1, d - 1) - base)
        self.close(top // 4 + 2, max(k[1] for k in bp.blocks))

    # ================================================================================================ a gate cut for giants
    def _seated(self, cx, y0, z, H, mat, glow):
        """One who sits, hands on knees, looking out over everybody (north)."""
        u = H / 26.0
        P = lambda x, y, q: (cx + x * u, y0 + y * u, z + q * u)                                                           # noqa: E731
        L = [Limb(P(0, 3.5, 3), P(0, 3.6, 5), 5.2 * u, 5.2 * u, mat, (1.0, 0.75, 0.7), True), Limb(P(0, 9, 4), P(0, 17, 4), 4.2 * u, 5.0 * u, mat, (1.1, 1, 0.75))]
        for s in (-1, 1):
            L += [Limb(P(s * 2.9, 7.6, 3), P(s * 3.1, 7.6, -3), 2.3 * u, 2.1 * u, mat), Limb(P(s * 3.1, 7.4, -3.2), P(s * 3.1, 0.8, -3.4), 2.0 * u, 1.8 * u, mat, box=True), Limb(P(s * 3.1, 0.6, -3), P(s * 3.1, 0.6, -5.4), 1.5 * u, 1.3 * u, mat, box=True),
                  Limb(P(s * 5.6, 17, 4), P(s * 6.2, 11.2, 3.4), 1.8 * u, 1.5 * u, mat), Limb(P(s * 6.2, 11, 3.2), P(s * 3.6, 10, -2.6), 1.5 * u, 1.2 * u, mat)]
        L += [Limb(P(0, 19, 4), P(0, 20, 3.8), 1.8 * u, 1.8 * u, mat), Limb(P(0, 22.6, 3.4), P(0, 23.6, 3.4), 2.9 * u, 2.7 * u, mat, (1, 1.1, 1), True), Limb(P(0, 25.6, 3.6), P(0, 26.4, 3.6), 3.2 * u, 2.6 * u, self.wall2, (1, 0.6, 1), True)]
        got = self.solid(L, hollow=True)
        ey, ez = int(round(y0 + 23.2 * u)), None
        for s in (-1, 1):
            x = int(round(cx + s * 1.4 * u))
            ez = min((q for (a, y, q) in got if a == x and y == ey), default=None)
            if ez is not None:
                self.bp.set(x, ey, ez, glow)

    def _b_great_gate(self):
        w, d, bp, cult = self.w, self.d, self.bp, self.cult
        if w < 51 or d < 39 or self.headroom < 54:
            raise BuildFailed("gate: no room")
        cx = w // 2
        F = [chamfer(1, 7, w - 2, d - 2, 4), chamfer(6, 10, w - 7, d - 5, 4), chamfer(12, 14, w - 13, d - 8, 4)]
        n = (4, 4, 3)
        self.ground(F[0])
        glow = b("lamp_block") if cult == "frost" else b("rune_lamp")
        hall = rect(cx - 10, 11, cx + 10, d - 7)
        hw = rect(cx - 11, 10, cx + 11, d - 6)                        # (with its walls)
        y = 0
        win = KID["window_grid"]
        k = 0
        for t, cells in enumerate(F):
            for q in range(n[t]):
                def skin(x, z, f, h, t=t, q=q):
                    a = abs(x - cx) if f in (0, 2) else abs(z - d // 2)
                    if f < 0 or h == 3 or a % 5 != 2:
                        return self.wall if (a // 5 + q) % 7 else self.wall2
                    return (win, K.meta(f, self.carved))
                skip = hall if y < 16 and y > 0 else ()
                self.storey(y, cells, skin, skip=skip)
                y += 4
                k += 1
            over = F[t + 1] if t + 1 < len(F) else ()
            self.lid(y, cells, over, rail="wall", roof=self.pave)
            for (x, z), f in rim(cells).items():                      # (battlements)
                if (x, z) not in over and (x + z) % 2 == 0:
                    bp.set(x, y + 2, z, self.wall)
            self.course(y, cells, "cornice")
            self.pilasters(cells, y - 4 * n[t] + 1, y - 1, lambda x, z, f: (abs(x - cx) if f in (0, 2) else abs(z - d // 2)) % 10 == 0, kind="buttress")
        Yt = y
        # the hall: four storeys of nothing, and pillars nobody can put their arms round
        bp.phase = PH_WALL
        for yy in range(1, 17):
            for (x, z) in rim(hw):
                if z != 10:
                    bp.set(x, yy, z, self.wall if yy % 5 else self.gold if (x + z) % 3 == 0 else self.wall2)
        for yy in range(1, 16):
            for c in hall:
                if (bp.blocks.get((c[0], yy, c[1])) or (0,))[0]:
                    bp.set(c[0], yy, c[1], 0)
        for z in range(15, d - 10, 6):
            for s in (-1, 1):
                for (ax, az) in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    for yy in range(1, 16):
                        bp.set(cx + s * 6 - (1 if s < 0 else 0) + ax, yy, z + az, self.wall2 if yy in (1, 2, 14, 15) else self.wall)
                bp.set(cx + s * 4 if s > 0 else cx - 4, 8, z, glow)
        # the portal: an arch as high as the hall
        for x in range(cx - 7, cx + 8):
            h = 15 - max(0, abs(x - cx) - 3)
            for yy in range(1, h + 1):
                for z in range(5, 12):
                    if abs(x - cx) <= 5 and yy <= h - 1:
                        bp.set(x, yy, z, 0)
                    elif z < 8:
                        bp.set(x, yy, z, self.gold if yy == h else self.wall2)
        for x in range(cx - 7, cx + 8):
            for z in range(4, 12):
                bp.set(x, 0, z, self.floorb)
        bp.phase = PH_FURNISH                                        # (fires down both sides of it, and lights let into the pillars)
        for z in range(18, d - 9, 6):
            for s in (-1, 1):
                bp.set(cx + s * 9, 1, z, b("brazier"))
                bp.set(cx + s * 3, 1, z, b("brazier"))
                for yy in (4, 12):
                    bp.set(cx + (s * 5 if s > 0 else -5), yy, z - 3, self.lamp if yy == 4 else glow)
        for x in range(cx - 5, cx + 6):                              # (its doors, twelve high, and one in them for people)
            for yy in range(1, 14 - max(0, abs(x - cx) - 3)):
                bp.set(x, yy, 11, b("planks_dark") if yy % 4 and x != cx else self.gold if yy % 4 == 0 else b("iron_block"))
        self.doorway(cx - 3, 11, N_, wide=0, high=2)
        for s in (-1, 1):
            self._seated(cx + s * 15, 1, 6, 27, b("stone") if cult == "stone" else b("marble"), glow)
            for x in range(cx + s * 15 - 6, cx + s * 15 + 7):          # (each on its step, gold at the edge of it)
                for z in range(1, 8):
                    bp.set(x, 0, z, self.wall if z > 1 else self.gold)
            bp.set(cx + s * 8, 1, 3, b("brazier"))
        # two wings and the floors over the hall
        W = []
        for s in (-1, 1):
            sx = max(8, cx - 20) if s < 0 else cx + 16               # (the west one goes on up, inside the second tier's wall)
            W.append(self.core(sx, 26 if d > 41 else 23, 0, 16 if s > 0 else 28, wall=self.wall))
        names = [("briefing", "studio", "pantry", "lounge"), ("dormitory", "gym", "archive", "library"), ("office", "library", "lounge", "studio"), ("gallery", "chamber", "archive", "lounge")]
        for k in range(4):
            for s in (-1, 1):
                box, front = W[0 if s < 0 else 1]
                cells = {c for c in F[0] if s * (c[0] - cx) > 11} | {c for c in rim(hw) if s * (c[0] - cx) == 11}
                self.ring_rooms(4 * k, k, cells, box, front, names[k] if s < 0 else names[(k + 2) % 4])
        # from the hall into the wings
        bp.phase = PH_OPEN
        zw = 30 if d > 41 else 27
        for s in (-1, 1):
            z = zw
            for x in (cx + s * 11, cx + s * 12, cx + s * 13):
                for h in (1, 2):
                    if (x, z) not in W[0][0] and (x, z) not in W[1][0]:
                        bp.set(x, h, z, 0)
        box, front = W[0]
        for k in range(4, 7):
            self.ring_rooms(4 * k, k, F[1], box, front, (("throne", "chamber", "library", "gallery"), ("ballroom", "archive", "lounge", "salon"), ("gallery", "library", "lounge", "office"))[k - 4])
        cells = {c for c in hall}
        self.chamber("throne", cx - 10, 12, cx + 10, d - 7, 0, [(cx - 3, 12)] + [(cx + s * 10, zw) for s in (-1, 1)], stations=list(self.spec.get("stations") or []), k=0, cells={c for c in cells if c[1] >= 12}, light=False)
        self.lawn(rect(0, 0, w - 1, d - 1) - F[0] - rect(cx - 21, 0, cx + 21, 10))
        self.close(k + 1, max(q[1] for q in bp.blocks))

    # ================================================================================================ a landship, wrecked and lived in
    def _b_great_wreck(self):
        w, d, bp = self.w, self.d, self.bp
        if w < 55 or d < 29 or self.headroom < 40:
            raise BuildFailed("landship: no room")
        rr = self.rr
        cz = d // 2 + 1
        x0, x1 = 3, w - 4
        hull, dark, patch = b("rusted_iron"), b("metal_plate"), [b(q) for q in ("rusted_iron", "rusted_iron", "rusted_iron", "metal_plate", "concrete_stained", "roof_tin", "steel_beam", "dirty_bricks")]
        self.floorb, self.wall, self.wall2 = b("metal_plate"), hull, dark
        half = (d - 7) // 2

        def width(x, k):
            t = (x - x0) / float(x1 - x0)
            bow = 1.0 - max(0.0, (t - 0.66) / 0.34) ** 1.7               # (its bow to the east, its stern broken off square)
            return max(0, int(round((half - 3 + min(k, 2) * 1.5) * bow)))
        F = [{(x, z) for x in range(x0 + (2 if k == 0 else 0), x1 + 1) for z in range(cz - width(x, k), cz + width(x, k) + 1) if width(x, k) >= 1} for k in range(4)]
        self.ground(F[0], floor=dark, pave=b("cracked_earth"))
        tone = {}

        def skin(k):
            def f_(x, z, f, h):
                q = tone.setdefault((x // 4, (k * 4 + h) // 3, f), patch[rr.randrange(len(patch))])
                if k in (1, 2) and h == 2 and f in (0, 2) and x % 4 == 1:
                    return (KID["window_port"], K.meta(f, M["rust"]))
                if x < x0 + 9 and k and rr.random() < 0.30 + 0.05 * (x0 + 9 - x) and h > 1:
                    return None                                              # (where it was torn open)
                return q
            return f_
        for k in range(4):
            self.storey(4 * k, F[k], skin(k), floor=dark, edge=hull)
        self.lid(16, F[3], (), roof=dark, rail="iron_rail", rail_mat="rust")
        # its ribs, bare at the stern; plates and rivets down its side
        bp.phase = PH_ROOF
        for x in range(x0 - 2, x0 + 10, 3):
            hw = width(max(x, x0), 3) + 1
            for y in range(0, 21):
                t = y / 20.0
                o = int(round(hw * math.sqrt(max(0.0, 1.0 - max(0.0, t - 0.5) ** 2 * 2.6))))
                for s in (-1, 1):
                    if bp.blocks.get((x, y, cz + s * o), (0,))[0] == 0 or y > 16:
                        bp.set(x, y, cz + s * o, b("steel_beam"))
        for k in (1, 3):
            self.course(4 * k, F[k], "band", "rust")
        # the tracks it came here on
        for s in (-1, 1):
            zc = cz + s * (half - 1)
            for x in range(x0 + 6, x1 - 14):
                t = min(x - (x0 + 6), (x1 - 15) - x)
                top = min(6, 2 + t)
                for z in range(zc - 1, zc + 2):
                    if (x, z) in F[0]:
                        continue
                    for y in range(max(0, 2 - t), top + 1):
                        edge = y in (max(0, 2 - t), top) or z == zc + s
                        if edge or (x + y) % 5 == 0:
                            bp.set(x, y, z, b("gear_block") if edge and z == zc + s and (x - x0) % 7 in (3, 4) and 1 < y < top else dark if edge else b("steel_beam"))
        # the bridge: a tower of rooms a third of the way back from the bow, and what is left of the guns
        bx = x0 + int((x1 - x0) * 0.60)
        tw = rect(bx - 6, cz - 5, bx + 6, cz + 5)
        n = 8
        win = KID["window_boarded"]
        for k in range(4, n):
            q = rect(bx - 6 + (k > 5), cz - 5 + (k > 5), bx + 6 - (k > 5), cz + 5 - (k > 5))
            self.storey(4 * k, q, lambda x, z, f, h, k=k: ((self.glass if k == n - 1 else win), 0 if k == n - 1 else K.meta(f, M["rust"])) if h == 2 and f >= 0 and (x + z) % 3 else patch[(x // 3 + z // 3 + k) % len(patch)], floor=dark, edge=hull)
            if k in (5, n - 1):
                self.lid(4 * k + 4, q, () if k == n - 1 else rect(bx - 5, cz - 4, bx + 5, cz + 4), roof=dark, rail="iron_rail", rail_mat="rust")
        box, front = self.core(bx - 2, cz - 1, 0, 4 * n, wall=dark)
        bp.phase = PH_ROOF
        for i, fx in enumerate(x for x in (x0 + 12, x0 + 18, x0 + 24) if x + 3 < bx - 6):               # funnels
            H = 40 - i * 4
            for y in range(17, min(H, self.headroom - 3)):
                for c in rim(disc(fx, cz, 2.4)):
                    bp.set(c[0], y, c[1], hull if (y // 4) % 3 else dark)
            bp.set(fx, 18, cz, b("chimney_top") if "chimney_top" in B.BY_NAME else dark)
        guns = []
        for s in (-1, 1):
            guns.append(Limb((bx + 13, 18.5, cz + s * 2), (x1 + 3, 22 + s, cz + s * 2.4), 1.2, 1.0, b("steel_beam")))
        guns.append(Limb((bx + 11, 17, cz), (bx + 13, 19, cz), 3.6, 3.0, hull, (1, 0.8, 1)))
        self.solid(guns, keep=lambda x, y, z: y >= 17)                  # (the turret stands on the deck, not in the room under it)
        for (mx, H, a) in ((bx - 3, 52, 1), (bx + 4, 46, -1)):                 # masts, a crane's arm, wires
            for y in range(4 * n + 1, min(H, self.headroom - 3)):
                bp.set(mx, y, cz + a * 3, b("steel_frame"))
            for q in range(1, 9):
                bp.set(mx - q, min(H, self.headroom - 3) - 3, cz + a * 3, b("steel_beam") if q < 8 else self.lamp)
        for x in range(x0 + 4, x1 - 8, 5):                                    # washing, lamps, tarpaulins
            for s in (-1, 1):
                z = cz + s * (width(x, 3))
                if bp.blocks.get((x, 17, z)) is not None:
                    bp.set(x, 18, z, self.lamp if (x // 5) % 2 else b("wool_brown"))
        # ways in: a hole cut in her side, a stair up to the deck
        dx_ = x0 + 16
        fz = min(z for (x, z) in F[0] if x == dx_)
        for x in range(dx_ - 3, dx_ + 4):                                      # (between the tracks' wheels)
            for z in range(0, fz):
                for y in range(1, 8):
                    if (bp.blocks.get((x, y, z)) or (0,))[0]:
                        bp.set(x, y, z, 0)
                bp.set(x, 0, z, dark)
        self.doorway(dx_, fz, N_, wide=1)
        bp.phase = PH_ROOF
        for x in range(dx_ - 4, dx_ + 5):
            bp.set(x, 5, fz - 1, b("neon_amber") if x % 2 else dark)
        st = list(self.spec.get("stations") or [])
        names = [("market", "restaurant", "pantry", "engine_bay"), ("dormitory", "studio", "dormitory", "salon"), ("briefing", "studio", "gym", "cells"), ("lounge", "control", "library", "restaurant")]
        for k in range(4):
            extra = {}
            if k == 0:
                extra = {N_: [], W_: [(dx_, fz + 1)]}
            self.ring_rooms(4 * k, k, F[k], box, front, names[k], wall=dark, extra=extra, stations=st if k != 2 else None)
        for k in range(4, n):
            q = rect(bx - 6 + (k > 5), cz - 5 + (k > 5), bx + 6 - (k > 5), cz + 5 - (k > 5))
            inner = q - set(rim(q)) - box
            self.chamber(("office", "archive", "lounge", "control")[k - 4], bx - 5, cz - 4, bx + 5, cz + 4, 4 * k, [front], k=k, cells=inner)
        bp.phase = PH_OPEN                                                       # out of the bridge onto the deck
        for h in (1, 2):
            bp.set(front[0], 16 + h, cz - 5, 0)
        bp.phase = PH_FURNISH
        for (x, z) in sorted(rect(0, 0, w - 1, d - 1) - F[0]):
            if self.standable(x, 1, z) and abs(x - dx_) > 3 and rr.random() < 0.035:
                bp.set(x, 1, z, KID["part_heap"] if rr.random() < 0.6 else b("scrap_heap"), 0)
        self.close(n, max(q[1] for q in bp.blocks))

    # ================================================================================================ somebody very large
    def _colossus(self, cx, cz, y0, H, cult):
        """The limbs of a figure H high standing at y0, facing north: a robed one in the old world, a machine in the new."""
        u = H / 48.0
        P = lambda x, y, q: (cx + x * u, y0 + y * u, cz + q * u)                                                         # noqa: E731
        robot = cult in ("neo", "meridian", "ashen")
        m1, m2, m3 = {"neo": ("white_composite", "metal_cladding", "neon_red"), "meridian": ("concrete_white", "steel_beam", "neon_cyan"), "ashen": ("rusted_iron", "metal_plate", "lamp_block"),
                      "aurelian": ("marble", "limestone_bricks", "gold_block"), "sun": ("sandstone_bricks", "terracotta_orange", "gold_block"), "stone": ("stone", "polished_granite", "gold_block"),
                      "frost": ("marble", "stone", "iron_block"), "iron": ("oxidized_copper", "oxidized_copper", "gold_block"), "verdant": ("green_tiles", "moss_block", "jade_block"),
                      "elder": ("ancient_bricks", "white_composite", "gold_block")}.get(cult, ("limestone_bricks", "stone_bricks", "gold_block"))
        m1, m2, m3 = b(m1), b(m2), b(m3)
        if robot:
            L = []
            for s in (-1, 1):
                L += [Limb(P(s * 4.6, 1.4, -1), P(s * 4.6, 1.4, 1.6), 3.4 * u, 3.4 * u, m2, (1.0, 0.5, 1.15), True), Limb(P(s * 4.6, 3, 0), P(s * 4.6, 9.4, 0), 3.4 * u, 3.4 * u, m1, box=True),
                      Limb(P(s * 4.6, 10.6, 0), P(s * 4.6, 11.2, 0), 2.6 * u, 2.6 * u, m2), Limb(P(s * 4.6, 12.8, 0), P(s * 4.6, 18.8, 0), 3.3 * u, 3.3 * u, m1, box=True),
                      Limb(P(s * 9.8, 34, 0), P(s * 10.4, 34.4, 0), 3.4 * u, 3.4 * u, m1, box=True), Limb(P(s * 10.6, 31, 0), P(s * 11, 24.6, -0.6), 2.1 * u, 2.1 * u, m1, box=True),
                      Limb(P(s * 11, 23.4, -0.8), P(s * 11, 23, -1), 1.8 * u, 1.8 * u, m2)]
            L += [Limb(P(-11, 21.6, -1.4), P(-11, 15.6, -2.6), 2.2 * u, 2.2 * u, m1, box=True), Limb(P(-11, 13.6, -3), P(-11, 12.2, -3.4), 1.9 * u, 1.5 * u, m2, box=True),      # one arm down
                  Limb(P(11, 22.6, -2.4), P(12, 25.4, -8.6), 2.1 * u, 1.9 * u, m1, box=True), Limb(P(12, 26.4, -9.6), P(12, 27, -10.6), 1.8 * u, 1.4 * u, m2, box=True),              # one held out
                  Limb(P(-2.6, 20.4, 0), P(2.6, 20.4, 0), 3.4 * u, 3.4 * u, m2, (1.5, 0.8, 1.0), True), Limb(P(0, 23.4, 0), P(0, 26, 0), 3.8 * u, 4.4 * u, m2, (1.6, 1, 1.0)),
                  Limb(P(0, 29.6, 0), P(0, 33.6, 0), 5.0 * u, 5.0 * u, m1, (1.62, 0.8, 0.86), True), Limb(P(0, 38.4, 0), P(0, 39.6, 0), 1.7 * u, 1.7 * u, m2),
                  Limb(P(0, 42.4, -0.4), P(0, 43.8, -0.4), 3.2 * u, 3.0 * u, m1, (1, 1.05, 1), True)]
            for s in (-1, 1):
                L.append(Limb(P(s * 3.4, 43.4, 0.4), P(s * 5, 47.6, 1.4), 0.8 * u, 0.5 * u, m2))
            return L, m1, m2, m3, P(0, 43.2, -0.4), 3.2 * u
        L = [Limb(P(0, 1, 0), P(0, 12, 0), 7.4 * u, 6.2 * u, m1, (1.08, 1, 0.92)), Limb(P(0, 12, 0), P(0, 24, 0), 6.2 * u, 5.0 * u, m1, (1.08, 1, 0.92)), Limb(P(0, 24, 0), P(0, 32, 0), 5.0 * u, 5.8 * u, m1, (1.15, 1, 0.86)),
             Limb(P(-5.4, 34, 0), P(5.4, 34, 0), 3.2 * u, 3.2 * u, m1), Limb(P(0, 37, 0), P(0, 38.6, 0), 2.0 * u, 2.0 * u, m2), Limb(P(0, 41.6, -0.3), P(0, 42.8, -0.3), 3.3 * u, 3.1 * u, m1, (0.95, 1.12, 1.0)),
             Limb(P(-4.6, 26, -4.6), P(4.6, 19, -5.2), 1.2 * u, 1.2 * u, m3), Limb(P(0, 24.6, 0), P(0, 25.2, 0), 5.9 * u, 5.9 * u, m3, (1.08, 0.24, 0.92)),
             Limb(P(-7.6, 33, 0), P(-8.2, 25.4, -2.4), 2.1 * u, 1.8 * u, m1), Limb(P(-8.2, 25.2, -2.6), P(-5.4, 23.4, -6.6), 1.8 * u, 1.5 * u, m1),                        # a book, or a shield, held before it
             Limb(P(7.4, 34, 0), P(9.2, 40.6, -1.4), 2.1 * u, 1.8 * u, m1), Limb(P(9.2, 40.8, -1.4), P(8.6, 47.4, -2.6), 1.7 * u, 1.3 * u, m1)]
        if cult in ("stone", "frost", "hearth"):
            L += [Limb(P(-5.6, 14, -7.6), P(-5.6, 26, -7.6), 3.6 * u, 3.6 * u, m2, (1.0, 1, 0.3), True), Limb(P(8.6, 40, -3), P(8.6, 58, -3), 0.8 * u, 0.8 * u, m2), Limb(P(6.6, 57, -3), P(10.6, 57, -3), 1.9 * u, 1.9 * u, m3, box=True)]
        else:
            L += [Limb(P(-6.8, 24.6, -7.6), P(-3.4, 24.6, -7.6), 1.6 * u, 1.6 * u, m3, (1, 1.4, 0.4), True), Limb(P(8.6, 48.4, -2.8), P(8.6, 50, -2.8), 1.7 * u, 2.3 * u, m3), Limb(P(8.6, 52, -2.8), P(8.6, 54.4, -2.8), 1.8 * u, 0.7 * u, self.lamp)]
        for i in range(-3, 4):                                                    # rays, or the points of a crown
            L.append(Limb(P(i * 0.95, 45.4, -0.4 - (3 - abs(i)) * 0.5), P(i * 1.7, 48.6 + (3 - abs(i)) * 0.6, -0.4 - (3 - abs(i)) * 0.5), 0.55 * u, 0.4 * u, m3))
        return L, m1, m2, m3, P(0, 42.2, -0.3), 3.2 * u

    def _panels(self, got, cx, cz, y0, u, m1, m2, m3):
        """The seams between a machine's plates, the light in its chest, the marks of its number."""
        bp = self.bp
        bp.phase = PH_WALL
        for (x, y, z), m in got.items():
            if m != m1 or (bp.blocks.get((x, y, z)) or (0,))[0] != m1:
                continue
            q, v = abs(x - cx) / u, (y - y0) / u
            front, back = (x, y, z - 1) not in got, (x, y, z + 1) not in got
            if front and (q * q + (v - 31.4) ** 2) <= 5.2:
                bp.set(x, y, z, m3 if (q * q + (v - 31.4) ** 2) <= 2.6 else m2)
            elif int(round(y - y0)) % 6 == 0 or (front or back) and 1.9 < q <= 2.9 and 26 < v < 37 or front and abs(q - 4.6) < 0.5 and v < 19 and int(v) % 6 > 2:
                bp.set(x, y, z, m2)

    def _b_great_colossus(self):
        w, d, bp, cult = self.w, self.d, self.bp, self.cult
        if min(w, d) < 23 or self.headroom < 56:
            raise BuildFailed("colossus: no room")
        cx, cz = w // 2, d // 2
        ped = chamfer(1, 1, w - 2, d - 2, 3)
        self.ground(ped)
        win = KID["window_arch" if cult not in ("neo", "meridian", "ashen") else "window_grid"]
        for k in range(3):
            q = ped if k < 2 else chamfer(3, 3, w - 4, d - 4, 3)
            self.storey(4 * k, q, lambda x, z, f, h, k=k: (win, K.meta(f, self.carved)) if k and h < 3 and f >= 0 and abs((x - cx) if f in (0, 2) else (z - cz)) % 4 == 2 else self.wall if h < 3 else self.wall2)
            if k == 1:
                self.lid(8, ped, chamfer(3, 3, w - 4, d - 4, 3), rail="balustrade")
                self.course(8, ped, "cornice")
        self.lid(12, chamfer(3, 3, w - 4, d - 4, 3), (), rail="balustrade")
        self.course(12, chamfer(3, 3, w - 4, d - 4, 3), "cornice")
        self.pilasters(ped, 1, 7, lambda x, z, f: abs((x - cx) if f in (0, 2) else (z - cz)) % 4 == 0)
        H = min(54, int((self.headroom - 16) / 1.26))
        limbs, m1, m2, m3, face, fr = self._colossus(cx, cz, 12, H, cult)
        got = self.solid(limbs, hollow=True, keep=lambda x, y, z: y > 12)
        if cult in ("neo", "meridian", "ashen"):
            self._panels(got, cx, cz, 12, H / 48.0, m1, m2, m3)
        # its eyes
        ey = int(round(face[1] + 0.2 * fr))
        for s in (-1, 1):
            for q in ((0, 1) if cult not in ("neo", "meridian", "ashen") else (0, 1, 2)):
                x = int(round(face[0] + s * (0.32 * fr + q * 0.6)))
                z = min((c[2] for c in got if c[0] == x and c[1] == ey), default=None)
                if z is not None:
                    bp.set(x, ey, z, m3 if cult in ("neo", "meridian") else self.lamp)
        # the stair: up through the plinth, and on through whatever of the figure is wide enough
        robot = cult in ("neo", "meridian", "ashen")
        u = H / 48.0
        leg = -int(round(4.6 * u)) if robot else 0
        sx, sz = cx + leg - 2, cz - 1
        need = [(x, z) for x in range(sx - 1, sx + 5) for z in range(sz - 1, sz + 3)]
        top = 12
        while top + 8 < 12 + H * 0.72 and all((x, y, z) in got for (x, z) in need for y in range(top, top + 8)):
            top += 4
        box, front = self.core(sx, sz, 0, top, wall=self.wall2 if robot else m1)
        for y in range(12, top + 4):                                              # (nothing of the figure in the shaft)
            pass
        if top > 16:
            # a room behind its breast, open to the front: three windows, and the whole country
            y = top
            room = {(x, z) for (x, yy, z) in got if yy == y + 1 and (x, y + 2, z) in got and (x, y + 3, z) in got}
            inner = room - set(rim(room)) - box
            bp.phase = PH_FLOOR
            for c in room - box:
                bp.set(c[0], y, c[1], self.floorb)
            for c in inner:
                for h in (1, 2, 3):
                    if (bp.blocks.get((c[0], y + h, c[1])) or (0,))[0]:
                        bp.set(c[0], y + h, c[1], 0)
            bp.phase = PH_OPEN
            fz = min((z for (x, z) in room if x == cx), default=None)
            if fz is not None:
                for x in range(cx - 2, cx + 3):
                    for h in (2, 3):
                        zz = min((z for (q, z) in room if q == x), default=None)
                        if zz is not None and (x, zz) not in box:
                            bp.set(x, y + h, zz, self.glass)
            reach = {c for c in inner if self.standable(c[0], y + 1, c[1])}
            if front in reach and len(reach) >= 6:
                xs, zs = [c[0] for c in reach], [c[1] for c in reach]
                self.chamber("lounge", min(xs), min(zs), max(xs), max(zs), y, [front], k=y // 4, cells=reach)
        fz = min(z for (x, z) in ped if x == cx)
        self.doorway(cx, fz, N_, wide=1)
        for k, nm in enumerate(("gallery", "gallery", "chamber")):
            q = ped if k < 2 else chamfer(3, 3, w - 4, d - 4, 3)
            inner = q - set(rim(q)) - box
            xs, zs = [c[0] for c in inner], [c[1] for c in inner]
            ent = [front] + ([(cx, fz + 1)] if k == 0 else [])
            if k == 2:
                bp.phase = PH_OPEN
                zz = min(z for (x, z) in q if x == front[0])
                for h in (1, 2):
                    bp.set(front[0], 8 + h, zz, 0)
                ent.append((front[0], zz + 1))
            self.chamber(nm, min(xs), min(zs), max(xs), max(zs), 4 * k, ent, stations=list(self.spec.get("stations") or []) if k == 0 else [], k=k, cells=inner)
        bp.anchor("gather", cx, 1, 0, open_air=True)
        self.lawn(rect(0, 0, w - 1, d - 1) - ped)
        self.close(4, max(q[1] for q in bp.blocks))

    # ================================================================================================ the works
    def _b_great_works(self):
        """Where they come from.  An office with flowers in the window, and behind it the hall."""
        w, d, bp, cult = self.w, self.d, self.bp, self.cult
        if w < 53 or d < 43 or self.headroom < 50:
            raise BuildFailed("works: no room")
        rr = self.rr
        cx = w // 2
        self.wall, self.wall2, self.carved = {"meridian": (b("concrete_gray"), b("concrete_white"), M["concrete"]), "neo": (b("concrete_dark"), b("metal_cladding"), M["dark_concrete"]),
                                              "iron": (b("bricks"), b("limestone_bricks"), M["limestone"])}.get(cult, (b("rusted_iron"), b("metal_plate"), M["rust"]))
        frame, dark = b("steel_beam"), b("metal_plate")
        front_ = rect(1, 2, w - 2, 13)
        hall = rect(1, 13, w - 2, d - 2)
        self.floorb = b("terrazzo") if cult in ("meridian", "neo") else b("checker_tiles") if cult == "iron" else dark
        self.ground(front_ | hall)
        bp.phase = PH_FLOOR
        for (x, z) in hall:                                                 # (the hall's own floor: plate, and what has been washed across it)
            bp.set(x, 0, z, dark if (x // 3 + z // 3) % 5 else b("metal_grate"))
        win = KID["window_grid"]
        fh = 22                                                             # the hall is this high to its eaves
        # the hall: piers and tall windows
        bp.phase = PH_WALL
        for (x, z), f in rim(hall).items():
            if z == 13 and 1 < x < w - 2:
                for y in range(1, fh + 1):
                    bp.set(x, y, z, self.wall)
                continue
            a = abs(x - cx) if f in (0, 2) else abs(z - (d // 2 + 6))
            for y in range(1, fh + 1):
                if f >= 0 and a % 6 in (2, 3, 4) and (3 <= y <= 9 or 12 <= y <= 19):
                    bp.set(x, y, z, win, K.meta(f, M["cast_iron"] if cult != "meridian" else M["steel"]))
                else:
                    bp.set(x, y, z, self.wall if y % 11 else self.wall2)
        self.pilasters(hall, 1, fh, lambda x, z, f: (abs(x - cx) if f in (0, 2) else abs(z - (d // 2 + 6))) % 6 == 0, kind="buttress")
        self.course(fh + 1, hall, "cornice")
        # its roof: teeth of glass and tin, all facing away from the sun
        bp.phase = PH_ROOF
        pane = b("glass_tinted") if cult != "iron" else self.glass
        for x in range(1, w - 1):
            t = (x - 1) % 8
            for z in range(13, d - 1):
                edge = z in (13, d - 2)
                y = fh + 1 + t // 2 + (1 if t % 2 else 0) * 0
                bp.set(x, y, z, self.roofb if not edge else self.wall)
                if edge or x in (1, w - 2):
                    for q in range(fh + 1, y):
                        bp.set(x, q, z, self.wall)
                if t == 7:
                    for q in range(fh + 1, y + 1):
                        bp.set(x, q, z, (pane if z % 4 else frame) if not edge else self.wall)
        # girders under it
        for z in range(18, d - 3, 8):
            for x in range(2, w - 2):
                bp.set(x, fh, z, frame)
                if x % 4 == 0:
                    bp.set(x, fh - 1, z, frame)
        # the office block in front, four floors of it
        n = 4
        for k in range(n):
            def skin(x, z, f, h, k=k):
                a = abs(x - cx) if f in (0, 2) else abs(z - 8)
                if f == S_:
                    return self.wall
                if f < 0 or a % 4 == 0 or h == 3 and k:
                    return self.wall2 if k == 0 else self.wall
                return (KID["window_wide" if cult in ("meridian", "neo") else "window_grid"], K.meta(f, self.carved))
            self.storey(4 * k, front_, skin, edge=self.wall2)
            self.course(4 * k + 4, front_, "band" if k < n - 1 else "cornice")
        self.lid(4 * n, front_, rect(1, 13, w - 2, 13), rail="iron_rail", rail_mat="steel")
        box, fr = self.core(cx - 2, 7, 0, 4 * n, wall=self.wall)
        # chimneys, and what comes out of them
        bp.phase = PH_ROOF
        tops = []
        for i, x in enumerate((7, w // 3 + 1, w - w // 3 - 2, w - 8)):
            z, H = d - 6, min(self.headroom - 3, 66 - (i % 2) * 8 - i)
            for y in range(1, H):
                r = 3.0 if y < fh + 6 else 2.4 if y < H - 14 else 1.9
                for c in rim(disc(x, z, r)):
                    bp.set(c[0], y, c[1], self.wall2 if y % 16 in (13, 14) else b("bricks") if cult == "iron" else b("concrete_stained") if cult != "ashen" else b("rusted_iron"))
            bp.set(x, H - 1, z, b("chimney_top"))
            for q in range(1, 5):
                bp.set(x, H - 1 - q, z, b("smokestack") if "smokestack" in B.BY_NAME else 0)
            tops.append((x, z))
        # its name, over the front, in light
        word = "".join(ch for ch in ("ANDROIDS" if cult != "iron" else "AUTOMATA") if ch in K.LETTERS)
        for i, ch in enumerate(word):
            x = cx + len(word) - 1 - i * 2                              # (read from the street, which is to the north)
            bp.set(x, 4 * n + 2, 2, KID["letter"], K.meta(N_, K.LETTERS.index(ch)))
            bp.set(x, 4 * n + 1, 2, b("steel_frame"))
        # what they are building at the back of it
        ty, tz, H = 1, d - 15, 30
        limbs, m1, m2, m3, face, fr_ = self._colossus(cx, tz, ty - int(20 * H / 48.0), H, "neo" if cult in ("iron", "meridian", "neo") else "ashen")
        keep = lambda x, y, z: y >= 1 and not (x > cx + 5 and y < 14) and z > 16                                          # noqa: E731
        got = self.solid(limbs, hollow=True, keep=keep)
        got = {c: m for c, m in got.items() if keep(*c)}
        self._panels(got, cx, tz, ty - int(20 * H / 48.0), H / 48.0, m1, m2, m3)
        ey = int(round(face[1] + 0.2 * fr_))
        for s in (-1, 1):
            for q in (0, 1):
                x = int(round(face[0] + s * (0.32 * fr_ + q * 0.6)))
                z = min((c[2] for c in got if c[0] == x and c[1] == ey), default=None)
                if z is not None:
                    bp.set(x, ey, z, b("lamp_block") if s < 0 else dark)               # (one of its eyes is in)
        bp.phase = PH_WALL                                                     # the cage it stands in
        for s in (-1, 1):
            for z in (tz - 6, tz + 5):
                for y in range(1, fh):
                    bp.set(cx + s * 10, y, z, frame)
            for y in (8, 15, fh - 1):
                for z in range(tz - 6, tz + 6):
                    bp.set(cx + s * 10, y, z, frame)
        for y in (15, fh - 1):
            for x in range(cx - 10, cx + 11):
                bp.set(x, y, tz + 5, frame)
        # a gallery round the hall, two floors up, for whoever counts them
        y = 8
        ga = {(x, z) for (x, z) in hall if (x <= 4 or x >= w - 5 or z <= 16) and 1 < x < w - 2 and 13 < z < d - 10}
        bp.phase = PH_FLOOR
        for c in ga:
            if (bp.blocks.get((c[0], y, c[1])) or (0,))[0] == 0:
                bp.set(c[0], y, c[1], b("metal_grate"))
        for (x, z) in ga:
            out = {q for q, (dx, dz) in enumerate(NEIGH) if (x + dx, z + dz) not in ga and (x + dx, z + dz) in hall and (x + dx, z + dz) not in rim(hall)}
            if out:
                self.rail(x, y + 1, z, min(out), "iron_rail", "steel", None if len(out) == 1 else ga)
        bp.phase = PH_OPEN
        for x in (cx - 10, cx + 10):
            for h in (1, 2):
                bp.set(x, h, 13, 0)
                bp.set(x, y + h, 13, 0)
        for h in range(1, 5):                                                    # (a door at the back, for what goes out by it)
            for q in (-1, 0, 1):
                bp.set(cx + q + 14, h, d - 2, 0)
        # the way in, past the flowers
        self.doorway(cx, 2, N_, wide=1)
        names = [("lobby", "android_showroom", None, "waiting"), (None, "office", None, "lab"), (None, "archive", None, "boardroom"), (None, "server", None, "lounge")]
        st = list(self.spec.get("stations") or [])
        for k in range(n):
            extra = {}
            inner = front_ - set(rim(front_))
            if k == 0:                                                        # the ground floor is open from end to end: selling them wants light
                for s, nm in ((-1, "waiting"), (1, "android_showroom")):
                    cells = {c for c in inner if (s * (c[0] - cx) > 4 or c[1] < 6 and s * (c[0] - cx) > 0 or c[1] < 6 and s > 0 and c[0] == cx) and c not in box and c[1] < 13}
                    xs, zs = [c[0] for c in cells], [c[1] for c in cells]
                    self.chamber(nm, min(xs), min(zs), max(xs), max(zs), 0, [(cx + s, 3), (cx + s * 10, 12)] + ([(cx, 3)] if s > 0 else []), stations=[q for q in st if q == "android_desk"] if s > 0 else [], k=0, cells=cells)
                continue
            if k == 2:
                extra = {E_: [(cx + 10, 12)], W_: [(cx - 10, 12)]}
            self.ring_rooms(4 * k, k, front_, box, fr, names[k], extra=extra)
        # the floor of it: two lines, where they are put together and where they are taken down again
        back = d - 10
        for s, nm in ((-1, "android_works"), (1, "android_yard")):
            cells = {(x, z) for (x, z) in hall if 14 < z < back and s * (x - cx) > 10 and 1 < x < w - 2}
            xs, zs = [c[0] for c in cells], [c[1] for c in cells]
            self.chamber(nm, min(xs), min(zs), max(xs), max(zs), 0, [(cx + s * 11, 15), (cx + s * 11, back - 2)], stations=[q for q in st if q != "android_desk"] if s < 0 else [], k=0, cells=cells, ceil=8, light=True)
        # hooks over the middle, high up, going round for ever
        bp.phase = PH_FURNISH
        for z in range(18, d - 9, 1):
            for s in (-1, 1):
                x = cx + s * 8
                if bp.blocks.get((x, fh - 2, z)) is None:
                    bp.set(x, fh - 1, z, frame) if bp.blocks.get((x, fh - 1, z)) is None else None
                    bp.set(x, fh - 2, z, KID["hook_line"], K.meta(E_, K.LOADS.index("shell") if (z + s) % 3 == 0 else 0))
        for x in range(4, w - 4, 6):
            for z in range(20, d - 10, 8):
                if bp.blocks.get((x, fh - 2, z)) is None and abs(x - cx) > 9:
                    bp.set(x, fh - 1, z, b("led_panel") if cult in ("meridian", "neo") else b("lamp_block"))
        for i in range(10):                                                       # heaps of what was left over, round its feet
            x, z = cx - 8 + rr.randrange(17), tz - 9 + rr.randrange(4)
            if self.standable(x, 1, z) and abs(x - cx) > 1:
                bp.set(x, 1, z, KID["part_heap"], 0)
        for x in (3, 4, w - 5, w - 4):                                             # tanks by the back wall
            z = d - 4
            if self.standable(x, 1, z):
                bp.set(x, 1, z, KID["vat"], K.meta(0, K.variant(cult, 2)))
        self.lawn(rect(0, 0, w - 1, d - 1) - front_ - hall)
        self.close(n, max(q[1] for q in bp.blocks))

