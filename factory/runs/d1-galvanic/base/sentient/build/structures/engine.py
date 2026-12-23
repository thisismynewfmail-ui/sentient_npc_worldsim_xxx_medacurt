"""The STRUCTURE engine of generation 3: buildings of every shape from wings, styled by their culture, furnished by function.

Pipeline (StructureEngine.build):
  1. massing      - wings on the lot (massing.py), chosen by the archetype and the culture's design language
  2. shell        - foundation, floor slabs and walls of every wing; overlapping wings open into each other, abutting
                    wings keep a partition with doorways; windows in the culture's rhythm; corner posts, plinths, trims
  3. stairs       - straight runs along the core's walls (alternating rows, the slab opened above them and railed), or a
                    switchback stairwell for tall buildings; ladders up into towers
  4. roofs        - one heightfield per group of wings of equal height (roofs.py): hips, gables, eaves, cones, domes,
                    spires, terraces with railings on setbacks
  5. rooms        - each floor's walkable cells split into zones (by wing) and rooms (by the archetype's program);
                    furnished with the house engine's flood-fill furnisher (nothing ever cuts a room or a stand point off
                    from the door) and the generation-3 room kinds (rooms.py)
  6. features     - porches, porticos, balconies, chimneys, signs, lamps, awnings, flower boxes, yards (features.py)
  7. wear         - rundown streets age their buildings (cracked and mossy stone, patched walls, boarded windows)
  8. validation   - the movement rules NPC navigation uses (validate.py): every door, bed, seat, counter and station is
                    reachable from the street.  A design that fails is never built: build_structure falls back.

Conventions are the house engine's: local front at z = 0 facing north, the door at x = w // 2, storeys of four (slab and
three blocks of air), y = 0 the ground slab, anchors for everything people use.
"""
import random
from collections import deque

from ...world import blocks as B
from ..blueprint import Blueprint, PH_FOUND, PH_FLOOR, PH_WALL, PH_ROOF, PH_OPEN, PH_INTERIOR, PH_FURNISH
from ..house_engine import HouseEngine, Plan, BIG_ROOMS, N_, E_, S_, W_, DOOR_UPPER
from ..mega import stair_flight, stair_shaft_walls
from ..palettes import palette
from . import massing as M
from . import roofs as RF
from .rooms import SLEEP, PRIVACY3 as PRIVACY, BIG as BIG3

b = B.bid
NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))
SOFT_FLOORS = {b("dirt"), b("sand"), b("gravel"), b("ash"), b("cracked_earth")}


class BuildFailed(Exception):
    pass


class StructureEngine(HouseEngine):
    """One building of the structure library.  `arch` is its archetype (catalogue.Archetype), `style` the culture's
    design language (style.Style)."""

    def __init__(self, spec, arch, style, massing_kind=None):
        self.spec = spec
        self.arch = arch
        self.style = style
        self.rng = random.Random((int(spec.get("seed", 1)) * 1000003) ^ hash_str(arch.id))
        self.cult = spec.get("culture", "hearth")
        self.tier = max(0, min(4, int(spec.get("tier", 1))))
        self.tech = float(spec.get("tech", 0.5))
        self.era = spec.get("era")
        self.p = palette(self.cult, self.tier, spec.get("variant", 0), self.tech, self.era)
        self.p["tech"] = self.tech
        style.adapt_palette(self)
        for k, v in (spec.get("overrides") or {}).items():
            self.p[k] = v
        self.kind = arch.kind
        self.w = max(5, int(spec["w"]))
        self.d = max(5, int(spec["d"]))
        self.prog = {"public": arch.public, "tall": False}
        self.base = 0
        self.bp = Blueprint(self.w, self.d, self.kind)
        self.plans = []
        self.door_x = self.w // 2
        self.stairs = []
        self.stair_cells = set()
        self.ladder_cells = set()
        self.storey_h = 4
        self.massing_kind = massing_kind
        self.wings = []
        self.residents = int(spec.get("residents", arch.default_residents()))
        self.beds_needed = spec.get("beds")
        if self.beds_needed is None:
            if arch.inn_beds:
                self.beds_needed = arch.inn_beds
            elif self.residents <= 0:
                self.beds_needed = 0
            else:
                self.beds_needed = max(1, self.residents - (1 if self.residents >= 2 else 0))
        self.beds_placed = 0
        self.floors = 1
        self.units = []
        self.wear = float(spec.get("wear", style.wear_of(self)))
        self.notes = []

    # ================================================================================================== build
    def build(self):
        bp = self.bp
        self._choose_massing()
        self._shell()                              # (foundation, slabs, walls: their own phases)
        self._junctions()
        self._place_stairs()                       # (the stairs go up with their storey: PH_WALL)
        bp.phase = PH_OPEN
        self._court()
        self._windows()
        self._main_door()
        bp.phase = PH_WALL
        self.style.shell_details(self)
        self._roofs()                              # (PH_ROOF)
        bp.phase = PH_INTERIOR
        self._rooms()
        bp.phase = PH_FURNISH
        self.front_done = set()
        self.style.facade(self)
        for feat in self.arch.features:
            if feat in self.front_done:
                continue
            fn = self.style.feature(feat)
            if fn:
                fn(self)
        self.style.yard(self)
        if self.wear > 0.05:
            self.style.weather(self)
        self._finish()
        return self.bp

    # ================================================================================================== massing
    def _choose_massing(self):
        arch, rng = self.arch, self.rng
        floors = self.spec.get("floors")
        if floors is None:
            lo, hi = arch.floors_for(self.tier, self.tech, self.cult)
            floors = rng.randint(lo, hi)
        floors = max(1, min(int(floors), arch.max_floors))
        room = self.spec.get("headroom")
        if room:
            # the sky above the lot: storeys, the roof and what crowns it stay under the top of the world
            floors = max(1, min(floors, (int(room) - 14) // 4))
        # (a hall the town's own crew raises keeps an ordinary storey: nobody reaches a ceiling eight blocks up from the floor)
        tall = arch.tall if not self.spec.get("crew") else False
        if tall:
            floors = 1
        if min(self.w, self.d) < 7:
            floors = 1
        if self.massing_kind:
            kinds = [self.massing_kind]
        else:
            kinds = self.style.massing_order(self, rng)
            want = self.spec.get("massing")                  # (the shape the town's architects chose for this lot)
            if want and want in M.GENERATORS:
                kinds = [want] + [k for k in kinds if k != want]
        wings = None
        for kind in kinds:
            wings = M.make(kind, self.w, self.d, floors, rng, arch.massing_opts)
            if wings:
                self.massing_kind = kind
                break
        if not wings:
            wings = M.make("rect", self.w, self.d, floors, rng, {})
            self.massing_kind = "rect"
        if tall:
            for wg in wings:
                wg.floors = 1
                if wg.core or "nave" in wg.tags or tall == "all" or wg.width * wg.depth >= 0.45 * self.w * self.d:
                    wg.h = 7
        # a core too small to climb inside keeps one storey (its lower wings follow)
        core = wings[0]
        if core.floors > 1 and not self._stairs_fit(core):
            for wg in wings:
                if "tower" not in wg.tags or wg.core:
                    wg.floors = 1
            for wg in wings:
                if "roofonly" in wg.tags:
                    wg.floors = core.floors
        self.wings = wings
        self.floors = max(wg.floors + wg.lift for wg in wings if wg.core or "tower" not in wg.tags)
        self.storey_h = 8 if all(wg.h == 7 for wg in wings) else 4

    def _interior_rect(self, core):
        """The core's interior as a rectangle, if it is one (rectangles, and blocks with their corners cut by one)."""
        inner = core.interior()
        if not inner:
            return None
        xs = [c[0] for c in inner]
        zs = [c[1] for c in inner]
        x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
        if len(inner) != (x1 - x0 + 1) * (z1 - z0 + 1):
            return None
        return x0, z0, x1, z1

    def _stairs_fit(self, core):
        r = self._interior_rect(core)
        if r is None:
            return False
        ix, iz = r[2] - r[0] + 1, r[3] - r[1] + 1
        if core.floors >= 4 or (core.floors >= 3 and core.width >= 11 and core.depth >= 9):
            return ix >= 7 and iz >= 4
        return (ix >= 6 and iz >= 4) or (iz >= 6 and ix >= 4)

    # ================================================================================================== levels
    def slab_y(self, wg, k):
        return self.base + k * wg.sh

    def airspan(self, wg):
        """(y0, y1) inclusive ranges of air of every storey of a wing."""
        out = []
        for k in range(wg.lift, wg.lift + wg.floors):
            y0 = self.slab_y(wg, k)
            out.append((y0 + 1, y0 + wg.h))
        return out

    def _opened(self, c, y, wg):
        """Cell c at height y lies in the open interior of another wing (overlapping wings open into each other)."""
        for o in self.wings:
            if o is wg or c not in o.interior():
                continue
            for (a, z) in self.airspan(o):
                if a <= y <= z:
                    return True
        return False

    def wings_at_floor(self, k):
        return [wg for wg in self.wings if wg.has_floor(k) and wg.h == 3 or (k == 0 and wg.h == 7 and wg.lift == 0)]

    def taller_cells(self, top):
        s = set()
        for wg in self.wings:
            if wg.top(self.base) > top:
                s |= wg.cells
        return s

    # ================================================================================================== shell
    def _shell(self):
        bp, p = self.bp, self.p
        w, d = self.w, self.d
        allcells = M.footprint(self.wings)
        top_all = max(wg.top(self.base) for wg in self.wings)
        bp.phase = PH_FOUND
        for wg in self.wings:
            for (x, z) in wg.cells:
                for y in range(self.base + 1, wg.top(self.base) + 1):
                    bp.clear(x, y, z)
        for (x, z) in allcells:
            bp.set(x, self.base - 1, z, p["found"])
        floor_mat = p["floor"] if p["floor"] not in SOFT_FLOORS or self.tier == 0 else B.PLANKS["oak"]
        ceil = p["ceil"] if p["ceil"] not in SOFT_FLOORS else B.PLANKS["oak"]
        upper_floor = floor_mat if floor_mat not in SOFT_FLOORS else B.PLANKS["oak"]
        bp.phase = PH_FLOOR
        for wg in self.wings:
            inner = wg.interior()
            for k in range(wg.lift, wg.lift + wg.floors + 1):
                y = self.slab_y(wg, k)
                for c in wg.cells:
                    if self._opened(c, y, wg):
                        continue
                    if k == 0:
                        mat = floor_mat if c in inner else p["found"]
                    elif k < wg.lift + wg.floors:
                        mat = upper_floor if c in inner else ceil
                    else:
                        mat = ceil
                    bp.set(c[0], y, c[1], mat)
        bp.phase = PH_WALL
        wall2 = p.get("wall2")
        for wg in self.wings:
            per = wg.perimeter()
            for i, k in enumerate(range(wg.lift, wg.lift + wg.floors)):
                y0 = self.slab_y(wg, k)
                mat = p["wall"] if (k == 0 or not wall2) else wall2
                if "tower" in wg.tags and self.style.tower_wall(self):
                    mat = self.style.tower_wall(self)
                for y in range(y0 + 1, y0 + wg.h + 1):
                    for c in per:
                        if self._opened(c, y, wg):
                            continue
                        bp.set(c[0], y, c[1], mat)
        self.allcells = allcells
        self.top_all = top_all

    def outside_at(self, c, y):
        """Nothing of the building stands in cell c at height y (it is open air beside the walls)."""
        for wg in self.wings:
            if c in wg.cells:
                ys = self.slab_y(wg, wg.lift)
                if ys <= y <= wg.top(self.base):
                    return False
        return True

    # ================================================================================================== junctions
    def _junctions(self):
        """Doorways through the partitions where wings abut, on every floor both of them have."""
        bp = self.bp
        self.junction_doors = []
        n = len(self.wings)
        for i in range(n):
            for j in range(i + 1, n):
                a, c = self.wings[i], self.wings[j]
                shared = a.perimeter() & c.perimeter()
                if not shared:
                    continue
                for k in range(max(a.lift, c.lift), min(a.lift + a.floors, c.lift + c.floors)):
                    if a.h != c.h and k > 0:
                        continue
                    y0 = self.slab_y(a, k)
                    if self.slab_y(c, k) != y0:
                        continue
                    cands = []
                    for (x, z) in shared:
                        if bp.get(x, y0 + 1, z) in (None, 0):
                            continue
                        for f in (0, 1):
                            dx, dz = NEIGH[f]
                            p1, p2 = (x + dx, z + dz), (x - dx, z - dz)
                            if (p1 in a.interior() and p2 in c.interior()) or (p2 in a.interior() and p1 in c.interior()):
                                cands.append((x, z, f))
                    if not cands:
                        continue
                    mx = sum(q[0] for q in cands) / len(cands)
                    mz = sum(q[1] for q in cands) / len(cands)
                    cands.sort(key=lambda q: (abs(q[0] - mx) + abs(q[1] - mz), q[0], q[1]))
                    picks = [cands[0]]
                    if len(cands) >= 9 and self.arch.public:
                        far = max(cands, key=lambda q: abs(q[0] - cands[0][0]) + abs(q[1] - cands[0][1]))
                        if abs(far[0] - cands[0][0]) + abs(far[1] - cands[0][1]) >= 5:
                            picks.append(far)
                    for (x, z, f) in picks:
                        bp.clear(x, y0 + 1, z)
                        bp.clear(x, y0 + 2, z)
                        self.junction_doors.append((x, z, k, f))

    # ================================================================================================== stairs
    def _place_stairs(self):
        core = self.wings[0]
        n = core.floors
        self.stair_kind = None
        if n <= 1 and not any("tower" in wg.tags and wg.floors > core.floors for wg in self.wings):
            return
        bp = self.bp
        if n > 1:
            if n >= 4 or (n >= 3 and core.width >= 11 and core.depth >= 9) or (self.arch.units and core.width >= 11):
                self._stairwell(core)
            else:
                self._stair_runs(core)
        for wg in self.wings[1:]:
            if "tower" in wg.tags and wg.floors > core.floors:
                self._tower_ladder(wg, core)

    def _stair_runs(self, core):
        """Straight runs of four steps (the house engine's geometry) along the core's walls, alternating between its back
        and front rows (or east and west columns of a deep, narrow core)."""
        bp, p = self.bp, self.p
        st = p["stairs_in"]
        support = p["floor"] if p["floor"] not in SOFT_FLOORS else B.PLANKS["oak"]
        cx0, cz0, cx1, cz1 = self._interior_rect(core)
        along_x = (cx1 - cx0 + 1) >= 6 and (cz1 - cz0 + 1) >= 4
        for k in range(core.lift, core.lift + core.floors - 1):
            f = self.slab_y(core, k)
            even = (k - core.lift) % 2 == 0
            if along_x:
                if even:
                    row, side, sgn = cz1, -1, 1
                    run = [(cx0 + 1 + i, row) for i in range(4)]
                    face = E_
                    approach = (cx0, row)
                    land = [(cx0 + 5, row), (cx0 + 4, row + side)]
                    rails = [(run[i][0], row + side) for i in (0, 1, 2)] + [approach]
                else:
                    row, side, sgn = cz0, 1, -1
                    run = [(cx1 - 1 - i, row) for i in range(4)]
                    face = W_
                    approach = (cx1, row)
                    land = [(cx1 - 5, row), (cx1 - 4, row + side)]
                    rails = [(run[i][0], row + side) for i in (0, 1, 2)] + [approach]
            else:
                if even:
                    col, side = cx1, -1
                    run = [(col, cz0 + 1 + i) for i in range(4)]
                    face = S_
                    approach = (col, cz0)
                    land = [(col, cz0 + 5), (col + side, cz0 + 4)]
                    rails = [(col + side, run[i][1]) for i in (0, 1, 2)] + [approach]
                else:
                    col, side = cx0, 1
                    run = [(col, cz1 - 1 - i) for i in range(4)]
                    face = N_
                    approach = (col, cz1)
                    land = [(col, cz1 - 5), (col + side, cz1 - 4)]
                    rails = [(col + side, run[i][1]) for i in (0, 1, 2)] + [approach]
            bp.phase = PH_WALL
            for i, (x, z) in enumerate(run):
                bp.set(x, f + 1 + i, z, st, face)
                for yy in range(f + 1, f + 1 + i):
                    bp.set(x, yy, z, support)
                for yy in range(f + 2 + i, f + 4 + i):
                    if yy != f + 4 or i < 3:
                        bp.clear(x, yy, z)
            for i in (0, 1, 2):
                bp.clear(run[i][0], f + 4, run[i][1])
            uy = f + 5
            inner = core.interior()
            for (rx, rz) in rails:
                if (rx, rz) in inner:
                    bp.set(rx, uy, rz, p["rail"])
            cells_upper = list(run) + [c for c in rails if c in inner]
            s = {"k": k, "cells_lower": list(run), "cells_upper": cells_upper, "approach_lower": approach,
                 "approach_upper": [c for c in land if c in inner], "kind": "run"}
            self.stairs.append(s)
            for c in run:
                self.stair_cells.add((c[0], k, c[1]))
            for c in cells_upper:
                self.stair_cells.add((c[0], k + 1, c[1]))
            bp.anchor("stairs", run[0][0], f + 1, run[0][1], face=face, stand=(approach[0], f + 1, approach[1]),
                      top=(run[3][0], f + 5, run[3][1]), floor=k)
        self.stair_kind = "run"
        bp.phase = PH_INTERIOR

    def _stairwell(self, core):
        """A switchback stairwell at the core's east or west end (mega.stair_flight's geometry), one flight per storey."""
        bp, p = self.bp, self.p
        modern = self.tech > 0.62 or self.cult == "meridian"
        step = B.STAIRS["concrete"] if modern else (B.STAIRS["stone"] if self.tier >= 2 else B.STAIRS["oak"])
        landing = B.CONCRETE["gray"] if modern else b("stone_bricks")
        wall = B.CONCRETE["gray"] if modern else b("stone_bricks")
        r = self._interior_rect(core)
        if r is None:
            raise BuildFailed("stairwell needs a rectangular core")
        cx0, cz0, cx1, cz1 = r
        sx = cx1 - 3                         # shaft x sx+1..sx+3, its east wall sx+4 = the core's east wall
        sz = max(cz0 + 1, min(cz1 - 2, (cz0 + cz1) // 2))
        if sz - 1 < cz0 - 1 or sz + 2 > cz1 + 1 or sx < cx0:
            raise BuildFailed("stairwell does not fit")
        top = core.top(self.base)
        y0 = self.slab_y(core, core.lift)
        bp.phase = PH_WALL
        stair_shaft_walls(bp, sx, sz, y0 + 1, top - 1, wall)
        for k in range(core.lift, core.lift + core.floors - 1):
            stair_flight(bp, sx, sz, self.slab_y(core, k), step, landing)
        bp.phase = PH_INTERIOR
        yt = self.slab_y(core, core.lift + core.floors - 1) + 1
        if core.floors > 1:
            bp.set(sx + 1, yt, sz, b("iron_bars") if modern else B.FENCE["oak"])
        bp.anchor("stairs", sx + 1, y0 + 1, sz, face=E_, stand=(sx, y0 + 1, sz), floor=core.lift, kind2="stairwell",
                  floors=core.floors)
        shaft = [(x, z) for x in range(sx + 1, sx + 5) for z in range(sz - 1, sz + 3)]
        for k in range(core.lift, core.lift + core.floors):
            for c in shaft:
                self.stair_cells.add((c[0], k, c[1]))
        self.shaft = {"sx": sx, "sz": sz, "cells": shaft, "access": [(sx, sz), (sx, sz + 1)]}
        self.stairs.append({"k": -1, "kind": "well", "access": [(sx, sz), (sx, sz + 1)], "cells": shaft})
        self.stair_kind = "well"

    def _tower_ladder(self, tw, core):
        """A ladder from the core's top floor up through every storey of a tower that rises above it, against the tower's
        inner wall, the slabs opened round it: the lookout at the top is a floor of its own (no furniture anyone needs)."""
        bp = self.bp
        inner = sorted(tw.interior() & core.interior(), key=lambda c: (c[1], c[0])) if tw.interior() & core.interior() else []
        cands = []
        for (x, z) in sorted(tw.interior()):
            for f, (dx, dz) in enumerate(NEIGH):
                if (x + dx, z + dz) in tw.perimeter() and (x - dx, z - dz) in tw.interior():
                    cands.append((x, z, (f + 2) & 3))
        if not cands:
            return
        k0 = core.lift + core.floors - 1           # the core's top floor
        # prefer a cell away from the core's stairs and the door
        cands.sort(key=lambda q: (any((q[0], k, q[1]) in self.stair_cells for k in range(k0 + 1)), abs(q[0] - self.door_x) + q[1] < 3, q))
        x, z, face = cands[0]
        y_from = self.slab_y(core, k0) + 1
        y_to = self.slab_y(tw, tw.lift + tw.floors - 1)
        bp.phase = PH_WALL
        for y in range(y_from, y_to + 1):
            bp.set(x, y, z, b("ladder"), face)
        bp.phase = PH_INTERIOR
        for k in range(k0, tw.lift + tw.floors):
            self.ladder_cells.add((x, k, z))
        self.tower_top = (tw, y_to + 1)

    # ================================================================================================== the court
    def _court(self):
        """An open court the wings enclose (a courtyard house, a cloister, a palace's court of honour) gets a door from
        the ground floor, so the people of the house can sit by its fountain."""
        self.court_cells = set()
        self.court_door = None
        self.reserve0 = set()
        foot = self.allcells
        open_ = {(x, z) for x in range(self.w) for z in range(self.d) if (x, z) not in foot}
        if not open_:
            return
        seen = set()
        dq = deque()
        for (x, z) in open_:
            if x in (0, self.w - 1) or z in (0, self.d - 1):
                seen.add((x, z))
                dq.append((x, z))
        while dq:
            x, z = dq.popleft()
            for dx, dz in NEIGH:
                n = (x + dx, z + dz)
                if n in open_ and n not in seen:
                    seen.add(n)
                    dq.append(n)
        court = open_ - seen
        if len(court) < 6:
            return
        y = self.base + 1
        stairs0 = {(x, z) for (x, k, z) in self.stair_cells if k == 0}
        stairs0 |= {s["approach_lower"] for s in self.stairs if s.get("kind") == "run" and s["k"] == 0}
        for s in self.stairs:
            if s.get("kind") == "well":
                stairs0 |= set(s["access"])
        cxm = sum(c[0] for c in court) / len(court)
        czm = sum(c[1] for c in court) / len(court)
        cands = []
        for (x, z) in court:
            for f, (dx, dz) in enumerate(NEIGH):
                wx, wz = x + dx, z + dz
                ix, iz = x + 2 * dx, z + 2 * dz
                if (wx, wz) not in foot or (ix, iz) not in foot:
                    continue
                v = self.bp.get(wx, y, wz)
                if not v or B.SHAPE[v] != "cube":
                    continue
                if (ix, iz) in stairs0 or not any((ix, iz) in wg.interior() and wg.has_floor(0) for wg in self.wings):
                    continue
                if self.bp.get(ix, y, iz) not in (None, 0) or self.bp.get(ix, y + 1, iz) not in (None, 0):
                    continue
                # a door in a straight stretch of wall (both neighbours along the wall are wall)
                ax, az = (dz, dx)
                if (wx + ax, wz + az) not in foot or (wx - ax, wz - az) not in foot:
                    continue
                pri = 0 if (wx, wz) in self.wings[0].cells else 1
                cands.append((pri, abs(x - cxm) + abs(z - czm), wx, wz, ix, iz, (f + 2) & 3))
        if not cands:
            return
        cands.sort()
        _, _, wx, wz, ix, iz, face = cands[0]
        self._door(wx, y, wz, face)
        self.court_cells = court
        self.court_door = (wx + NEIGH[face][0], wz + NEIGH[face][1])
        self.reserve0 = {(ix, iz)}

    # ================================================================================================== windows, doors
    def _windows(self):
        bp, p = self.bp, self.p
        style = self.style.window_style(self)
        win = p["window"]
        for wg in self.wings:
            per = wg.perimeter()
            for k in range(wg.lift, wg.lift + wg.floors):
                y0 = self.slab_y(wg, k)
                if wg.h >= 7:
                    ys = [y0 + 2, y0 + 3, y0 + 4, y0 + 5] if style != "small" else [y0 + 3, y0 + 4]
                elif style in ("tall", "band"):
                    ys = [y0 + 2, y0 + 3]
                elif style == "full":
                    ys = [y0 + 1, y0 + 2, y0 + 3]
                else:
                    ys = [y0 + 2]
                runs = {}
                for c in per:
                    if self._opened(c, y0 + 2, wg):
                        continue
                    outs = [f for f, (dx, dz) in enumerate(NEIGH) if self.outside_at((c[0] + dx, c[1] + dz), y0 + 2)]
                    if len(outs) != 1:
                        continue
                    f = outs[0]
                    key = (f, c[1] if f in (0, 2) else c[0])
                    runs.setdefault(key, []).append(c[0] if f in (0, 2) else c[1])
                for (f, line), vals in runs.items():
                    vals.sort()
                    segs, cur = [], [vals[0]]
                    for v in vals[1:]:
                        if v == cur[-1] + 1:
                            cur.append(v)
                        else:
                            segs.append(cur)
                            cur = [v]
                    segs.append(cur)
                    for seg in segs:
                        for pos in self._window_positions(seg, style):
                            x, z = (pos, line) if f in (0, 2) else (line, pos)
                            if k == 0 and f == 0 and abs(x - self.door_x) <= 1 and z == 0:
                                continue
                            if any((x, kk, z) in self.stair_cells for kk in (k, k + 1)) and style != "band":
                                pass
                            for y in ys:
                                v = bp.get(x, y, z)
                                if v and B.SHAPE[v] == "cube" and v != b("ladder"):
                                    self._win(x, y, z, win)

    def _window_positions(self, seg, style):
        n = len(seg)
        if n < 3:
            return []
        inner = seg[1:-1]                        # never at a corner
        if style in ("band", "full"):
            return inner
        if style == "pairs":
            out = []
            i = 0
            while i < len(inner):
                out.append(inner[i])
                if i + 1 < len(inner):
                    out.append(inner[i + 1])
                i += 4
            return out
        if style == "small":
            step = 4
        elif style == "tall":
            step = 2 if len(inner) <= 5 else 3
        else:
            step = 3
        mid = len(inner) // 2
        out = []
        for i in range(len(inner)):
            if (i - mid) % step == 0:
                out.append(inner[i])
        return out

    def _main_door(self):
        y = self.base + 1
        self._door(self.door_x, y, 0, N_, main=True)
        # (the cells in front of and behind the door are air: a doorway nothing blocks)
        self.bp.clear(self.door_x, y, 1)
        self.bp.clear(self.door_x, y + 1, 1)

    # ================================================================================================== roofs
    def _roofs(self):
        groups = {}
        for wg in self.wings:
            groups.setdefault(wg.top(self.base), []).append(wg)
        p = self.p
        for top, wings in sorted(groups.items()):
            skip = self.taller_cells(top)
            kinds = {wg: self.style.roof_kind(self, wg) for wg in wings}
            want = self.spec.get("roof")
            if want in ("gable", "steep", "hip", "eave", "flat", "shed", "mansard", "dome", "cone"):
                for wg in wings:
                    if wg.core and "roofonly" not in wg.tags:
                        kinds[wg] = want
            if not hasattr(self, "roof_built"):
                core = self.wings[0]
                if core in kinds:
                    self.roof_built = kinds[core]
            ov = self.style.overhang(self)
            rest = []
            for wg in wings:
                k = kinds[wg]
                if k == "dome" and self.style.dome_ok(self, wg):
                    RF.flat(self, [wg], top, None, skip)
                    RF.dome(self, wg, top, self.style.dome_mat(self), finial=self.style.finial(self),
                            drum=1 if wg.width >= 11 else 0, drum_mat=p.get("trim") or p["wall"])
                elif k == "spire" and wg.is_rect() and wg.width <= 9:
                    RF.spire(self, wg, top, p["roof"], p["roof_st"], finial=self.style.finial(self))
                else:
                    rest.append(wg)
            flats = [wg for wg in rest if kinds[wg] == "flat"]
            sloped = [wg for wg in rest if kinds[wg] != "flat"]
            if flats:
                terrace = any(top < wgt.top(self.base) and (wg.cells & wgt.cells) for wg in flats for wgt in self.wings)
                RF.flat(self, flats, top, self.style.parapet(self), skip,
                        rail=self.style.terrace_rail(self) if terrace else None)
                self.style.roof_top(self, flats, top, skip)
            if sloped:
                steep = any(kinds[wg] in ("steep",) for wg in sloped) or self.style.steep(self)
                kk = {wg: ("gable" if kinds[wg] == "steep" else ("hip" if kinds[wg] == "spire" else kinds[wg])) for wg in sloped}
                cap = 2 if any(kinds[wg] == "mansard" for wg in sloped) else None
                surf = RF.heightfield(self, sloped, top, kk, ov if not steep else max(ov, 1), 2 if steep else 1,
                                      p["roof"], p["roof_st"], p.get("wall2") or p["wall"], skip, cap=cap)
                RF.gable_windows(self, sloped, top, surf, 2 if steep else 1, p["window"])
                if any(kk[wg] == "eave" for wg in sloped):
                    RF.eave_tips(self, [wg for wg in sloped if kk[wg] == "eave"], top, ov, p["roof"], p["roof_st"], skip)
                self.style.roof_details(self, sloped, top, surf, skip)

    # ================================================================================================== rooms
    def floor_walkable(self, k):
        """Cells of floor k someone can stand in: floor slab under, two blocks of air, inside a wing of that floor."""
        bp = self.bp
        out = set()
        for wg in self.wings_at_floor(k):
            y0 = self.slab_y(wg, k) if wg.h == 3 else self.base
            for c in wg.cells:
                if c in out:
                    continue
                g = bp.get(c[0], y0, c[1])
                if not g or not B.SOLID[g]:
                    continue
                if bp.get(c[0], y0 + 1, c[1]) not in (None, 0) or bp.get(c[0], y0 + 2, c[1]) not in (None, 0):
                    continue
                out.add(c)
        return out

    def _rooms(self):
        arch = self.arch
        stations = list(self.spec.get("stations") or arch.stations or [])
        n_floors = max(wg.lift + wg.floors for wg in self.wings if wg.h == 3) if any(wg.h == 3 for wg in self.wings) else 1
        layout = []
        for k in range(n_floors):
            y = self.base + k * 4
            walk = self.floor_walkable(k)
            if not walk:
                continue
            plan = Plan(self.w, self.d)
            for c in walk:
                plan.mark(c[0], c[1], "free")
            for (x, kk, z) in self.stair_cells:
                if kk == k:
                    plan.mark(x, z, "used")
            for (x, kk, z) in self.ladder_cells:
                if kk == k:
                    plan.mark(x, z, "used")
            for s in self.stairs:
                if s["kind"] == "run":
                    if s["k"] == k:
                        plan.mark(s["approach_lower"][0], s["approach_lower"][1], "res")
                    if s["k"] == k - 1:
                        land = None
                        for c in s["approach_upper"]:
                            if plan.get(c[0], c[1]) in ("free", "res"):
                                plan.mark(c[0], c[1], "res")
                                land = land or c
                        if land:
                            plan.entries.append(land)
                elif s["kind"] == "well":
                    for c in s["access"]:
                        if plan.get(c[0], c[1]) in ("free", "res", "used"):
                            plan.mark(c[0], c[1], "res")
                    if k > 0:
                        plan.entries.append(s["access"][1])
            for (x, z, kk, f) in self.junction_doors:
                if kk == k:
                    plan.mark(x, z, "res")
                    dx, dz = NEIGH[f]
                    for c in ((x + dx, z + dz), (x - dx, z - dz)):
                        if plan.free(c[0], c[1]):
                            plan.mark(c[0], c[1], "res")
            if k == 0:
                for c in getattr(self, "reserve0", ()):
                    if plan.get(c[0], c[1]) in ("free", "res"):
                        plan.mark(c[0], c[1], "res")
                plan.mark(self.door_x, 1, "res")
                if plan.free(self.door_x, 2):
                    plan.mark(self.door_x, 2, "res")
                plan.entries.insert(0, (self.door_x, 1))
            if not plan.entries:
                continue
            reach = plan.reach()
            for c in walk:
                if c not in reach and plan.get(c[0], c[1]) == "free":
                    plan.mark(c[0], c[1], "used")        # (a pocket nobody can get into is no room)
            rects = None
            if self.arch.units and k >= 1 and self.stair_kind == "well":
                rects = self._units_floor(plan, k, y)
            if rects is None:
                rects = self._zone_rooms(plan, k, y)
            layout.append((k, y, plan, rects))
            self.plans.append(plan)
        self.layout = layout
        # 1) beds for the household, upper floors first
        bed_rects = [(k, y, plan, r) for (k, y, plan, rects) in reversed(layout) for r in rects if r[0] in SLEEP]
        for (k, y, plan, (name, x0, z0, x1, z1)) in bed_rects:
            area = (x1 - x0 + 1) * (z1 - z0 + 1)
            if name == "inn":
                for i in range(1 if area < 16 else 2):
                    self._place_bed(plan, x0, z0, x1, z1, y, name, owner_slot=10 + k * 4 + i + (x0 % 3) * 7)
                continue
            if name in ("bunks", "dormitory", "cells"):
                for i in range(1 if area < 12 else (2 if area < 22 else 3)):
                    self._place_bed(plan, x0, z0, x1, z1, y, name, owner_slot=10 + k * 5 + i + (x0 % 5) * 9,
                                    bed=b("bed_straw") if name == "cells" else None)
                continue
            if name == "barracks":
                for i in range(1 if area < 14 else (2 if area < 28 else 3)):
                    self._place_bed(plan, x0, z0, x1, z1, y, name, owner_slot=self.beds_placed)
                continue
            cap = 1 if area < 14 else (2 if area < 30 else 3)
            for i in range(cap):
                if self.beds_placed >= self.beds_needed:
                    break
                self._place_bed(plan, x0, z0, x1, z1, y, name, owner_slot=self.beds_placed)
        if self.beds_placed < self.beds_needed:
            for (k, y, plan, rects) in reversed(layout):
                for (name, x0, z0, x1, z1) in rects:
                    if PRIVACY.get(name, "public") == "public" and self.arch.public:
                        continue
                    while self.beds_placed < self.beds_needed:
                        if not self._place_bed(plan, x0, z0, x1, z1, y, name, owner_slot=self.beds_placed):
                            break
        # 2) everything else
        from . import rooms as RM
        for (k, y, plan, rects) in layout:
            for (name, x0, z0, x1, z1) in rects:
                RM.furnish(self, name, x0, z0, x1, z1, y, k, plan, stations)
            self._lights(rects, y, 4 if k > 0 or self.storey_h == 4 else self.storey_h, plan)
        # 2b) every home has a fire - and so does the shop or workshop someone lives above: a stove or a fireplace in the
        #     living quarters (to cook at, to warm up and dry out by)
        lives = self.arch.role == "home" or any(a["kind"] == "bed" and a.get("slot", 0) < 10 for a in self.bp.anchors)
        if lives and not any(a["kind"] in ("stove", "hearth") for a in self.bp.anchors):
            fire = self.p.get("stove") or b("stove")
            homey = ("living", "kitchen", "cottage", "hall", "dining", "bedroom", "inn", "suite", "storage")
            done = False
            for pass_ in (0, 1, 2):
                for (k, y, plan, rects) in layout:
                    if pass_ < 2:
                        for (name, x0, z0, x1, z1) in sorted(rects, key=lambda r: -((r[3] - r[1] + 1) * (r[4] - r[2] + 1))):
                            if (pass_ == 1 or name in homey) and self._place_item(plan, x0, z0, x1, z1, y, fire, kind="stove"):
                                done = True
                                break
                    elif self._place_item(plan, 0, 0, self.w - 1, self.d - 1, y, fire, kind="stove"):
                        done = True
                    if done:
                        break
                if done:
                    break
        # 3) leftover stations: anywhere on the ground floor, then any floor
        for (k, y, plan, rects) in layout:
            if not stations:
                break
            for st in list(stations):
                if not self._place_station(st, 0, 0, self.w - 1, self.d - 1, y, plan, stations):
                    self._place_station(st, 0, 0, self.w - 1, self.d - 1, y, plan, stations, anywhere=True)
        # 4) beds still owed to residents
        for (k, y, plan, rects) in reversed(layout):
            while self.beds_placed < self.beds_needed:
                if not self._place_bed(plan, 0, 0, self.w - 1, self.d - 1, y, "bedroom" if k else "living", self.beds_placed):
                    break
        self.bp.meta["unplaced_stations"] = list(stations)

    def _lights(self, rects, y, storey_h, plan):
        """The house engine's lamps - with the ones set into the ceiling laid as part of the slab they replace (a block of
        light in the ceiling is no hole in it while the storey above goes up: no rain, no snow through it)."""
        ceil_y = y + storey_h
        bl = self.bp.blocks
        before = {k: v for k, v in bl.items() if k[1] == ceil_y}
        super()._lights(rects, y, storey_h, plan)
        for k, v0 in before.items():
            v = bl.get(k)
            if v is not None and v[0] != v0[0] and v[2] != v0[2]:
                bl[k] = (v[0], v[1], v0[2])
        self.bp._ordered = None

    def _units_floor(self, plan, k, y):
        """A floor of flats: a corridor along the stairwell's landing, flats either side, each behind its own door, with
        its bed(s), wardrobe, stove, larder, table and privy (every anchor of a flat carries its unit, so a household
        keeps to its own flat).  None when the floor does not suit it (the ordinary rooms are laid out instead)."""
        bp, p = self.bp, self.p
        sh = self.shaft
        sx, sz = sh["sx"], sh["sz"]
        cells = [c for c, v in plan.cells.items() if v in ("free", "res")]
        if not cells:
            return None
        core = self.wings[0]
        r = self._interior_rect(core)
        if r is None:
            return None
        x0, z0, x1, z1 = r
        zc = sz                                    # the corridor runs along the stairwell's access rows
        north = (x0, z0, x1, zc - 2)
        south = (x0, zc + 3, x1, z1)
        if (north[3] - north[1] + 1) < 3 and (south[3] - south[1] + 1) < 3:
            return None
        part = self.style.partition(self)
        modern = self.tech > 0.6
        # corridor walls (only where nothing of the stairwell stands)
        for x in range(x0, x1 + 1):
            for zz in (zc - 1, zc + 2):
                if plan.get(x, zz) in ("free", "res") and z0 <= zz <= z1:
                    for yy in range(y + 1, y + 4):
                        if bp.get(x, yy, zz) in (None, 0):
                            bp.set(x, yy, zz, part)
                    plan.mark(x, zz, "wall")
        for x in range(x0, sx + 1):
            for zz in (zc, zc + 1):
                if plan.get(x, zz) in ("free", "res", "used"):
                    if plan.get(x, zz) != "used":
                        plan.mark(x, zz, "res")
        self.bp.room("corridor", x0, zc, sx, zc + 1, y + 1, "public", floor=k)
        rects = []
        rng = self.rng
        for side, (ux0, uz0, ux1, uz1) in (("n", north), ("s", south)):
            if uz1 - uz0 + 1 < 3:
                continue
            door_z = zc - 1 if side == "n" else zc + 2
            face = S_ if side == "n" else N_
            # split the strip into flats along x; every flat must reach the corridor (x <= sx)
            xs = []
            a = ux0
            while a <= ux1:
                wdt = rng.randint(5, 7)
                bnd = min(ux1, a + wdt - 1)
                if ux1 - bnd < 4 or bnd + 2 > sx:
                    bnd = ux1
                xs.append((a, bnd))
                a = bnd + 2
            for ui, (fx0, fx1) in enumerate(xs):
                if fx1 - fx0 + 1 < 3:
                    continue
                if fx1 + 1 <= ux1:
                    for zz in range(uz0, uz1 + 1):
                        if plan.get(fx1 + 1, zz) in ("free", "res"):
                            for yy in range(y + 1, y + 4):
                                bp.set(fx1 + 1, yy, zz, part)
                            plan.mark(fx1 + 1, zz, "wall")
                dx = min(fx0 + 1, sx)
                if dx < fx0 or dx > fx1:
                    continue
                inside = (dx, uz1) if side == "n" else (dx, uz0)
                outside = (dx, door_z + (1 if side == "n" else -1))
                if plan.get(inside[0], inside[1]) not in ("free", "res") or plan.get(outside[0], outside[1]) not in ("free", "res"):
                    continue
                self._door(dx, y + 1, door_z, face)
                plan.mark(dx, door_z, "res")
                plan.mark(inside[0], inside[1], "res")
                uid = "%d-%s%d" % (k, side, ui)
                fplan = Plan(self.w, self.d)
                for x in range(fx0, fx1 + 1):
                    for zz in range(uz0, uz1 + 1):
                        if plan.get(x, zz) in ("free", "res"):
                            fplan.mark(x, zz, plan.get(x, zz))
                fplan.entries = [inside]
                beds_before = self.beds_placed
                nb = 2 if (fx1 - fx0 + 1) * (uz1 - uz0 + 1) >= 24 else 1
                for i in range(nb):
                    if self._place_bed(fplan, fx0, uz0, fx1, uz1, y, "bedroom", owner_slot=min(9, i)):
                        self.bp.anchors[-1]["unit"] = uid
                stove = p["stove"] if p["stove"] not in (b("fireplace"), b("brazier")) else b("stove")
                for blk, kind in ((p["wardrobe"], "wardrobe"), (stove, "stove"), (b("fridge") if modern else p["storage"], "storage"),
                                  (b("toilet") if (self.tier >= 1 or modern) else b("outhouse_seat"), "toilet")):
                    self._place_item(fplan, fx0, uz0, fx1, uz1, y, blk, kind=kind, unit=uid)
                self._place_center(fplan, fx0, uz0, fx1, uz1, y, p["table"], kind="table", chairs=2)
                if self.tier >= 3:
                    self._place_item(fplan, fx0, uz0, fx1, uz1, y, b("sofa"), kind="seat", unit=uid)
                for c, v in fplan.cells.items():
                    if v in ("used", "res") and plan.get(c[0], c[1]) in ("free", "res"):
                        plan.mark(c[0], c[1], v)
                self.bp.room("unit", fx0, uz0, fx1, uz1, y + 1, "private", floor=k, unit=uid)
                self.units.append({"id": uid, "type": "home", "floor": k, "beds": self.beds_placed - beds_before})
        return rects

    def _zones(self, plan, k):
        """Walkable cells of a floor grouped by the wing they belong to (overlaps go to the largest wing)."""
        wings = sorted(self.wings_at_floor(k), key=lambda wg: (-len(wg.cells), wg.name))
        zones = {}
        for (x, z), v in plan.cells.items():
            if v not in ("free", "res"):
                continue
            owner = None
            for wg in wings:
                if (x, z) in wg.interior():
                    owner = wg
                    break
            if owner is None:
                for wg in wings:
                    if (x, z) in wg.cells:
                        owner = wg
                        break
            if owner is None:
                continue
            zones.setdefault(owner, set()).add((x, z))
        return zones

    def _zone_rooms(self, plan, k, y):
        program = list(self.arch.rooms_for(k, self))
        zones = self._zones(plan, k)
        if not zones:
            return []
        order = sorted(zones.items(), key=lambda kv: (0 if (k == 0 and (self.door_x, 1) in kv[1]) else 1, -len(kv[1]), kv[0].name))
        caps = []
        for wg, cells in order:
            a = len(cells)
            caps.append(1 if a < 20 else (2 if a < 54 else 3))
        if k == 0 and self.arch.single_room:
            caps = [1] * len(caps)
        # rooms to zones: the first zone takes the first room, then each zone in turn
        assign = [[] for _ in order]
        i = 0
        rest = list(program)
        while rest and any(len(assign[j]) < caps[j] for j in range(len(order))):
            if len(assign[i]) < caps[i]:
                assign[i].append(rest.pop(0))
            i = (i + 1) % len(order)
        for j, (wg, cells) in enumerate(order):
            if not assign[j]:
                assign[j] = [self.arch.filler_for(k, j, self)]
        rects = []
        for j, (wg, cells) in enumerate(order):
            rects += self._split_zone(plan, cells, assign[j], y, k)
        return rects

    def _split_zone(self, plan, cells, names, y, k):
        """Split one zone into its rooms with partition walls and doorways (the house engine's cuts, on any footprint)."""
        bp, p = self.bp, self.p
        xs = [c[0] for c in cells]
        zs = [c[1] for c in cells]
        x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
        n = min(len(names), 3)
        horizontal = (x1 - x0) >= (z1 - z0)
        start, end = (x0, x1) if horizontal else (z0, z1)
        weights = [2.0 if r in BIG_ROOMS or r in BIG3 else 1.0 for r in names[:n]]
        cuts = []
        a = start
        for i in range(n - 1):
            remaining = sum(weights[i:])
            length = end - a + 1
            ideal = a + int(round(length * weights[i] / remaining))
            lo = a + 3
            need = 3 * (n - 1 - i) + (n - 2 - i)
            hi = end - need
            if lo > hi:
                break
            c = self._zone_cut(plan, cells, ideal, lo, hi, horizontal)
            if c is None:
                break
            cuts.append(c)
            a = c + 1
        names = list(names[:len(cuts) + 1])
        starts = [start] + [c + 1 for c in cuts]
        ends = [c - 1 for c in cuts] + [end]
        rects = []
        for i, nm in enumerate(names):
            if horizontal:
                rects.append((nm, starts[i], z0, ends[i], z1))
            else:
                rects.append((nm, x0, starts[i], x1, ends[i]))
        part = self.style.partition(self)
        for ci, c in enumerate(cuts):
            line = [q for q in cells if (q[0] == c if horizontal else q[1] == c)]
            dpos = self._zone_doorway(plan, cells, c, horizontal)
            for (cx, cz) in line:
                if plan.get(cx, cz) in ("used", "res"):
                    continue
                for yy in range(y + 1, y + 4):
                    bp.set(cx, yy, cz, part)
                plan.mark(cx, cz, "wall")
            dx_, dz_ = (c, dpos) if horizontal else (dpos, c)
            bp.clear(dx_, y + 1, dz_)
            bp.clear(dx_, y + 2, dz_)
            plan.mark(dx_, dz_, "res")
            for (ox, oz) in (((1, 0), (-1, 0)) if horizontal else ((0, 1), (0, -1))):
                if plan.free(dx_ + ox, dz_ + oz):
                    plan.mark(dx_ + ox, dz_ + oz, "res")
            inner = names[ci + 1] if ci + 1 < len(names) else None
            if inner and self.tier >= 1 and PRIVACY.get(inner) in ("private", "staff"):
                self._door(dx_, y + 1, dz_, E_ if horizontal else S_)
        for (name, rx0, rz0, rx1, rz1) in rects:
            privacy = PRIVACY.get(name, "public")
            if not self.arch.public and privacy == "public":
                privacy = "home"
            self.bp.room(name, rx0, rz0, rx1, rz1, y + 1, privacy, floor=k)
        return rects

    def _zone_cut(self, plan, cells, ideal, lo, hi, horizontal):
        best = None
        for off in (0, -1, 1, -2, 2, -3, 3, -4, 4):
            c = ideal + off
            if c < lo or c > hi:
                continue
            line = [q for q in cells if (q[0] == c if horizontal else q[1] == c)]
            if len(line) < 2:
                continue
            cost = abs(off)
            ok = True
            for q in line:
                s = plan.get(q[0], q[1])
                if s == "res":
                    ok = False
                    break
                if s == "used":
                    cost += 4
            if not ok:
                continue
            if self._zone_doorway(plan, cells, c, horizontal) is None:
                continue
            # both sides must keep cells (a cut along the zone's edge makes no room)
            if not any((q[0] < c if horizontal else q[1] < c) for q in cells) or not any((q[0] > c if horizontal else q[1] > c) for q in cells):
                continue
            if best is None or cost < best[0]:
                best = (cost, c)
        return None if best is None else best[1]

    def _zone_doorway(self, plan, cells, c, horizontal):
        cands = []
        line = [q for q in cells if (q[0] == c if horizontal else q[1] == c)]
        if not line:
            return None
        mid = sum((q[1] if horizontal else q[0]) for q in line) / len(line)
        for (x, z) in line:
            if not plan.free(x, z):
                continue
            if horizontal:
                if plan.walk(x - 1, z) and plan.walk(x + 1, z):
                    cands.append((abs(z - mid), z))
            else:
                if plan.walk(x, z - 1) and plan.walk(x, z + 1):
                    cands.append((abs(x - self.door_x), x))
        if not cands:
            return None
        cands.sort()
        return cands[0][1]

    # ================================================================================================== finish
    def _finish(self):
        bp = self.bp
        top = self.top_all
        units = self.units or None
        bp.meta.update({"floors": self.floors, "top": top, "door": (self.door_x, self.base + 1, 0), "kind": self.kind,
                        "tier": self.tier, "culture": self.cult, "base": self.base, "beds": self.beds_placed,
                        "storey_h": self.storey_h, "name": self.spec.get("name"), "arch": self.arch.id,
                        "massing": self.massing_kind, "wings": len(self.wings), "units": units,
                        "roof": getattr(self, "roof_built", None), "win": self.style.window_style(self),
                        "quarter": self.spec.get("quarter"), "wear": round(self.wear, 2)})
        bp.meta["order"] = "storey"
        bp._ordered = None


def hash_str(s):
    h = 2166136261
    for ch in s:
        h = ((h ^ ord(ch)) * 16777619) & 0xffffffff
    return h
