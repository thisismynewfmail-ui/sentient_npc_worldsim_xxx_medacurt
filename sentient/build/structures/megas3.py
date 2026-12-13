"""Megastructures of the structure library (generation 3).

The great works of a civilisation that no house grammar makes, each raised by a builder of its own on the same
blueprint, anchor and validation rules as every other building, so the people of the town use them like any other:

  stadium     an oval bowl of terraced stands round a pitch (an arena of sand in the old world): tunnels through the
              stands from gates on every side, a ring corridor under the upper tiers, aisles of steps up every side,
              the crowd's seats, a gathering point on the pitch for festivals; floodlight masts, a screen and a canopy
              in the modern game, arcades of blind arches in the old
  castle      a curtain wall with corner towers whose stairs lead up to the wall walk, a gatehouse with a portcullis
              and its guard rooms, a moat and drawbridge for the great ones, and a bailey holding a keep, barracks and
              stables - buildings of the library itself, set into the walls (the keep is the lord's household)
  biodome     a geodesic dome of glass ribbed with steel over a garden: paths, a fountain on its plaza, a pond with
              lilies and reeds, trees of the people's lands, flowers, benches and lamps; the entrance hall in front
  grand_arch  a triumphal arch of the old world (piers, a great archway and two lesser ones, columns, an attic with its
              inscription, statues on top) or the twin arches of the future over a reflecting pool
  sky_needle  an observation tower: a round glass lobby, a shaft of switchback stairs, and a two-storey pod - the
              viewing deck and a restaurant - under an antenna light

Every one is built in its culture's materials (the palette the style adapted), keeps within the height the world
leaves above its town (spec "headroom"), and is checked by validate.check like every building of the library.
"""
import math
from collections import deque

from ...world import blocks as B
from ..blueprint import (PH_FOUND, PH_FLOOR, PH_WALL, PH_ROOF, PH_OPEN, PH_INTERIOR, PH_FURNISH, rotate_xz, rotate_meta,
                         rotate_dir)
from ..house_engine import Plan, N_, E_, S_, W_, DOOR_UPPER
from ..mega import stair_flight
from .engine import StructureEngine, BuildFailed
from . import rooms as RM

b = B.bid

BUILDERS = ("stadium", "castle", "biodome", "grand_arch", "sky_needle")
# the trees a biodome grows: (log, leaves) by people
TREES = {"verdant": (("jungle", "jungle"), ("oak", "willow"), ("jungle", "oak")),
         "elder": (("cherry", "blossom"), ("birch", "golden"), ("cherry", "blossom")),
         "sun": (("palm", "palm"), ("acacia", "acacia"), ("palm", "palm")),
         "neo": (("cherry", "blossom"), ("maple", "maple"), ("cherry", "blossom")),
         "frost": (("pine", "spruce"), ("birch", "birch"), ("pine", "spruce")),
         "hearth": (("oak", "oak"), ("maple", "autumn"), ("birch", "birch")),
         "aurelian": (("oak", "oak"), ("acacia", "acacia"), ("cherry", "blossom"))}
SEAT_WOOL = {"neo": ("red", "white"), "meridian": ("blue", "gray"), "iron": ("red", "black"), "sun": ("orange", "yellow"),
             "elder": ("green", "cyan"), "verdant": ("green", "yellow"), "frost": ("blue", "white"), "ashen": ("brown", "gray"),
             "hearth": ("red", "green"), "stone": ("gray", "brown"), "aurelian": ("purple", "white")}
MAX_SEATS = 140                    # anchors for the crowd: enough to fill the stands with the town's people, not thousands


def _ring_cells(w, d, x0=0, z0=0):
    """The cells of the ellipse inscribed in the w x d rectangle at (x0, z0), each with its ring: 0 on the outline, then
    1, 2 ... inward (8-neighbour distance from the outside, so every ring is a closed walk of 4-connected cells)."""
    cx, cz = x0 + (w - 1) / 2.0, z0 + (d - 1) / 2.0
    ax, az = w / 2.0, d / 2.0
    inside = set()
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            if ((x - cx) / ax) ** 2 + ((z - cz) / az) ** 2 <= 1.0:
                inside.add((x, z))
    ring = {}
    dq = deque()
    for (x, z) in inside:
        if any((x + dx, z + dz) not in inside for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
            ring[(x, z)] = 0
            dq.append((x, z))
    while dq:
        c = dq.popleft()
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                n = (c[0] + dx, c[1] + dz)
                if n in inside and n not in ring:
                    ring[n] = ring[c] + 1
                    dq.append(n)
    return ring


def flights(bp, sx, sz, f0, f1, step, landing, floor):
    """Switchback flights (mega.stair_flight) from slab f0 up to slab f1, every block resting on another (as the walls of a
    generation-2 stair shaft hold them): the middle step of the way back by a block beside it, high over the floor, and
    the first step of every flight above the first - over the opening the climber's head needs in the floor below - by a
    block beside it against the shaft's side.  Nothing in the way of anyone's feet or head on the stairs."""
    for f in range(f0, f1, 4):
        stair_flight(bp, sx, sz, f, step, landing)
        bp.set(sx + 2, f + 3, sz + 2, landing)              # (above the heads of whoever walks the floor below it)
        if f > f0:
            bp.set(sx + 1, f + 1, sz - 1, landing)


def _toward(dx, dz):
    """The cardinal direction (N_ E_ S_ W_) closest to the vector (dx, dz) (north is -z)."""
    if abs(dx) > abs(dz):
        return E_ if dx > 0 else W_
    return S_ if dz > 0 else N_


class MegaEngine(StructureEngine):
    """A megastructure: the palette and design language of the structure library, a builder of its own."""

    def __init__(self, spec, arch, style):
        super().__init__(spec, arch, style, massing_kind=arch.builder)
        self.headroom = int(spec.get("headroom") or 72)
        self.top_all = 0
        self.roof_built = arch.builder
        self.extra = {}
        self.court_cells = set()
        self.layout = []
        self.allcells = set()
        self.door_at = None

    def build(self):
        bp = self.bp
        getattr(self, "_b_" + self.arch.builder)()
        bp.phase = PH_FURNISH
        if self.wear > 0.05 and self.arch.builder in ("castle", "grand_arch"):
            self.style.weather(self)
        self.top_all = max((k[1] for k, v in bp.blocks.items() if v[0]), default=0)
        self._finish()
        if self.door_at is not None:
            bp.meta["door"] = tuple(self.door_at)
        bp.meta.update(self.extra)
        bp.meta["unplaced_stations"] = list(getattr(self, "left_stations", []))
        return bp

    # ------------------------------------------------------------------------------------------------ helpers
    def m(self, key, default):
        v = self.p.get(key)
        return v if isinstance(v, int) and v > 0 else b(default)

    def free(self, x, y, z):
        v = self.bp.blocks.get((x, y, z))
        if v is None:
            return y > 0
        return v[0] == 0 or not B.SOLID[v[0]] or B.SHAPE[v[0]] in ("door", "carpet", "layer", "gate")

    def support(self, x, y, z):
        v = self.bp.blocks.get((x, y, z))
        if v is None:
            return y <= 0
        return bool(v[0]) and B.SOLID[v[0]] and B.SHAPE[v[0]] not in ("door", "carpet", "layer", "fence", "wall", "pane", "gate")

    def standable(self, x, y, z):
        return self.free(x, y, z) and self.free(x, y + 1, z) and self.support(x, y - 1, z)

    def room(self, name, x0, z0, x1, z1, y, entries, stations=None, k=0, privacy=None, cells=None, light=True, ceil=4):
        """Furnish a room of the megastructure (floor slab at y; bounds inclusive; `cells` limits it to part of the
        rectangle) with the furnishers of rooms.py, keeping every entry reachable."""
        plan = Plan(self.w, self.d)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (cells is None or (x, z) in cells) and self.standable(x, y + 1, z):
                    plan.mark(x, z, "free")
        ent = []
        for e in entries:
            if plan.get(e[0], e[1]) in ("free", "res"):
                plan.mark(e[0], e[1], "res")
                ent.append((e[0], e[1]))
        if not ent:
            return None
        plan.entries = ent
        reach = plan.reach()
        for c, v in list(plan.cells.items()):
            if v == "free" and c not in reach:
                plan.mark(c[0], c[1], "used")
        st = stations if stations is not None else []
        RM.furnish(self, name, x0, z0, x1, z1, y, k, plan, st)
        if light:
            self._lights([(name, x0, z0, x1, z1)], y, ceil, plan)
        self.bp.room(name, x0, z0, x1, z1, y + 1, privacy or RM.PRIVACY3.get(name, "public"), floor=k)
        self.plans.append(plan)
        return plan

    def _lights(self, rects, y, storey_h, plan):
        """Lamps over the room's own cells only (a megastructure's rooms are rings, strips and halls of any shape): set
        into the ceiling when they are blocks of light, hung from it otherwise - never over a stairwell."""
        bp, p = self.bp, self.p
        light = p["light_in"]
        embedded = B.SHAPE[light] == "cube" and B.LIGHT[light] > 0
        if B.SHAPE[light] == "hanging":
            lamp = light
        elif light in (b("lantern"), b("torch"), b("brazier"), b("lamp_block"), b("candle")):
            lamp = b("lantern")
        else:
            lamp = light
        ceil_y = y + storey_h
        cells = sorted(c for c, v in (plan.cells.items() if plan is not None else ()) if v in ("free", "res", "used"))
        pts = [c for c in cells if c[0] % 4 == 2 and c[1] % 4 == 2]
        if not pts and cells:
            mx = sum(c[0] for c in cells) / float(len(cells))
            mz = sum(c[1] for c in cells) / float(len(cells))
            pts = [min(cells, key=lambda c: (c[0] - mx) ** 2 + (c[1] - mz) ** 2)]
        for (cx, cz) in pts:
            if embedded:
                v = bp.blocks.get((cx, ceil_y, cz))
                if v is not None and v[0] and B.SHAPE[v[0]] == "cube":
                    bp.setp(cx, ceil_y, cz, light, 0, v[2])      # (laid with the slab it is set into)
            else:
                self._hang_light(cx, y, cz, lamp, ceil_y)

    def paste(self, sub, ox, oz, rot=0, slot_off=0, tag=None):
        """Set a building of the library into this one at (ox, oz), turned by rot: its blocks, tiles, anchors (its own
        front door becomes a door into it from the court) and rooms."""
        bp = self.bp
        w, d = sub.w, sub.d

        def tw(p):
            rx, rz = rotate_xz(p[0], p[2], w, d, rot)
            return (ox + rx, p[1], oz + rz)
        for (x, y, z), (bid, meta, ph) in sub.blocks.items():
            rx, rz = rotate_xz(x, z, w, d, rot)
            bp.setp(ox + rx, y, oz + rz, bid, rotate_meta(bid, meta, rot) if bid else 0, ph)
        for (x, y, z), data in sub.tiles.items():
            rx, rz = rotate_xz(x, z, w, d, rot)
            bp.tile(ox + rx, y, oz + rz, dict(data))
        for a in sub.anchors:
            na = dict(a)
            na["pos"] = tw(a["pos"])
            if "face" in a:
                na["face"] = rotate_dir(a["face"], rot)
            for key in ("stand", "front", "inside", "outside", "customer", "foot", "top", "table", "desk"):
                if a.get(key) is not None:
                    na[key] = tw(a[key])
            if na["kind"] == "door" and na.get("main"):
                na["main"] = False
                na["sub"] = tag
            if na["kind"] == "bed" and slot_off:
                na["slot"] = int(na.get("slot", 0)) + slot_off
            elif na["kind"] == "bed" and int(na.get("slot", 0)) < 10:
                self.beds_placed += 1
            bp.anchors.append(na)
        for r in sub.rooms:
            ax, az = rotate_xz(r["x0"], r["z0"], w, d, rot)
            bx, bz = rotate_xz(r["x1"], r["z1"], w, d, rot)
            nr = dict(r)
            nr["x0"], nr["x1"] = ox + min(ax, bx), ox + max(ax, bx)
            nr["z0"], nr["z1"] = oz + min(az, bz), oz + max(az, bz)
            bp.rooms.append(nr)

    def sub_building(self, arch_id, w, d, seed_k, floors=None, residents=None):
        """A building of the library for the inside of this one (built and validated like any other), or None."""
        from . import catalogue as CAT
        from . import build_structure
        a = CAT.get(arch_id)
        if a is None or w < a.min_size[0] or d < a.min_size[1]:
            return None
        spec = {"kind": a.kind, "arch": a.id, "culture": self.cult, "tier": max(2, self.tier), "tech": self.tech, "w": w, "d": d,
                "seed": int(self.spec.get("seed", 1)) * 31 + seed_k * 7919, "variant": int(self.spec.get("variant", 0)) + seed_k,
                "residents": a.default_residents() if residents is None else residents, "gen": 3,
                "quarter": self.spec.get("quarter"), "district": self.spec.get("district"), "name": a.label_for(self.cult, self.tech)}
        if floors:
            spec["floors"] = floors
        if self.era:
            spec["era"] = self.era
        stations = list(a.stations) or []
        if stations:
            spec["stations"] = stations
        try:
            bp = build_structure(spec)
        except Exception:
            return None
        if bp is None or not bp.meta.get("arch"):
            return None
        return bp

    def bench(self, x, y, z, face, block=None):
        blk = block or (b("bench") if self.tier < 3 or self.tech < 0.6 else b("sofa"))
        self.bp.set(x, y, z, blk, face)
        self.bp.anchor("seat", x, y, z, face=face, block=blk, park=True)

    # ================================================================================================ stadium
    def _b_stadium(self):
        bp, p = self.bp, self.p
        w, d = self.w, self.d
        cult, tech = self.cult, self.tech
        ring = _ring_cells(w, d)
        maxr = max(ring.values())
        pitch_r = max(4, int(maxr * 0.38))
        T = min(maxr - 3 - pitch_r, 14, self.headroom - 9)
        if T < 4:
            raise BuildFailed("stadium: no room for its stands")
        modern = (tech >= 0.6 and cult != "aurelian") or tech >= 0.8
        if self.era in ("ancient", "medieval"):
            modern = False
        cxi, czi = w // 2, d // 2
        cx, cz = (w - 1) / 2.0, (d - 1) / 2.0
        found = self.m("found", "stone_bricks")
        if modern:
            wall = b("white_composite") if tech >= 0.8 else B.CONCRETE["white"]
            fin = b("steel_frame") if tech >= 0.7 else B.CONCRETE["gray"]
            band = b("hex_glass") if tech >= 0.86 else b("glass_tinted")
            stand = B.CONCRETE["gray"]
            prom = B.CONCRETE["white"] if tech < 0.8 else b("white_composite")
            step = B.STAIRS["composite"] if tech >= 0.8 else B.STAIRS["concrete"]
            c1, c2 = SEAT_WOOL.get(cult, ("blue", "white"))
            seat1, seat2 = B.WOOL[c1], B.WOOL[c2]
            pitch = b("grass")
            apron = b("brick_pavers") if tech < 0.8 else B.CONCRETE["red"]
        else:
            stone = {"sun": b("sandstone_bricks"), "aurelian": b("limestone_bricks"), "elder": b("limestone_bricks"),
                     "stone": b("stone_bricks"), "ashen": b("dirty_bricks"), "iron": b("bricks")}.get(cult, b("stone_bricks"))
            wall = stone
            fin = self.m("trim", "limestone") if B.SHAPE[self.m("trim", "limestone")] == "cube" else b("limestone")
            band = wall
            stand = stone
            prom = {"sun": b("sandstone"), "aurelian": b("limestone"), "elder": b("marble")}.get(cult, b("stone"))
            step = {"sun": B.STAIRS["sandstone"], "aurelian": B.STAIRS["limestone"], "elder": B.STAIRS["marble"]}.get(cult, B.STAIRS["stone"])
            seat1 = seat2 = prom
            pitch = b("sand") if cult != "ashen" else b("coarse_dirt")
            apron = prom
        noble = b("marble") if not modern else B.WOOL["white"]

        def h_of(r):
            if r in (1, 2):
                return T
            if 3 <= r <= T + 1:
                return T + 2 - r
            return 0
        Hw = T + 3
        corridor = T >= 6                             # a ring corridor under the promenade at ground level
        # -- the ground, the bowl, the wall
        for (x, z), r in ring.items():
            bp.setp(x, -1, z, found, 0, PH_FOUND)
        order = sorted(((x, z) for (x, z), r in ring.items() if r == 0),
                       key=lambda c: math.atan2((c[1] - cz) / d, (c[0] - cx) / w))
        bay = {c: i for i, c in enumerate(order)}
        for (x, z), r in ring.items():
            h = h_of(r)
            if r == 0:
                i = bay[(x, z)]
                pil = i % 4 == 0
                for y in range(0, Hw + 1):
                    blk = wall
                    if modern:
                        if pil:
                            blk = fin
                        elif y in (T + 1, T + 2):
                            blk = band
                        elif y == Hw and tech >= 0.8:
                            blk = b("led_panel")
                    else:
                        if pil or y == Hw or (y % 4 == 0 and y > 0):
                            blk = fin
                    bp.setp(x, y, z, blk, 0, PH_WALL)
                if not modern and not pil:
                    # the arcades of the old arenas: a balustraded gallery round the top of the stands, doorways into the
                    # ring corridor at the foot, blind arches (niches) up the wall between
                    for y in range(1, Hw):
                        if y == T + 1 and i % 2 == 1:
                            bp.setp(x, y, z, b("stone_wall"), 0, PH_WALL)
                        elif (y == T + 2 and i % 2 == 1) or (y in (1, 2) and corridor and i % 4 == 2) or \
                                (3 < y < T and y % 4 in (1, 2) and i % 4 == 2):
                            bp.setp(x, y, z, 0, 0, PH_OPEN)
            elif h > 0:
                for y in range(0, h + 1):
                    bp.setp(x, y, z, stand, 0, PH_WALL)
                if r <= 2:
                    bp.setp(x, h, z, prom, 0, PH_FLOOR)
                else:
                    tier = r - 3
                    ang = math.atan2(z - cz, x - cx)
                    sector = int((ang + math.pi) / (2 * math.pi) * 8) % 8
                    blk = seat1 if (sector + (tier // 4)) % 2 == 0 else seat2
                    if r >= T and modern:
                        blk = noble                         # the front rows (the boxes of the great)
                    bp.setp(x, h, z, blk, 0, PH_FLOOR)
            else:
                bp.setp(x, 0, z, apron if r <= T + 3 else pitch, 0, PH_FLOOR)
        # -- the ring corridor under the promenade
        if corridor:
            for (x, z), r in ring.items():
                if r in (1, 2):
                    for y in (1, 2, 3):
                        bp.setp(x, y, z, 0, 0, PH_OPEN)
                    bp.setp(x, 0, z, apron if modern else prom, 0, PH_FLOOR)
        # -- the pitch: lines (or the arena's sand), the gathering point
        prx = max(3, int(cx) - (T + 4) - 1)
        prz = max(3, int(cz) - (T + 4) - 1)
        rx0, rx1 = int(round(cx - prx * 0.72)), int(round(cx + prx * 0.72))
        rz0, rz1 = int(round(cz - prz * 0.72)), int(round(cz + prz * 0.72))
        if modern:
            line = B.WOOL["white"]
            for x in range(rx0, rx1 + 1):
                for z in (rz0, rz1):
                    if ring.get((x, z), 0) >= T + 4:
                        bp.setp(x, 0, z, line, 0, PH_FURNISH)
            for z in range(rz0, rz1 + 1):
                for x in (rx0, rx1, cxi):
                    if ring.get((x, z), 0) >= T + 4:
                        bp.setp(x, 0, z, line, 0, PH_FURNISH)
            for a in range(32):
                t = a / 32.0 * 2 * math.pi
                x, z = int(round(cx + 3 * math.cos(t))), int(round(cz + 3 * math.sin(t)))
                if ring.get((x, z), 0) >= T + 4:
                    bp.setp(x, 0, z, line, 0, PH_FURNISH)
            # goals at the ends of the long axis
            post = B.FENCE["birch"]
            if w >= d:
                for gx in (rx0, rx1):
                    for gz in (czi - 2, czi + 2):
                        if ring.get((gx, gz), 0) >= T + 4:
                            bp.setp(gx, 1, gz, post, 0, PH_FURNISH)
                            bp.setp(gx, 2, gz, post, 0, PH_FURNISH)
                    for gz in range(czi - 2, czi + 3):
                        if ring.get((gx, gz), 0) >= T + 4:
                            bp.setp(gx, 3, gz, post, 0, PH_FURNISH)
            else:
                for gz in (rz0, rz1):
                    for gx in (cxi - 2, cxi + 2):
                        if ring.get((gx, gz), 0) >= T + 4:
                            bp.setp(gx, 1, gz, post, 0, PH_FURNISH)
                            bp.setp(gx, 2, gz, post, 0, PH_FURNISH)
                    for gx in range(cxi - 2, cxi + 3):
                        if ring.get((gx, gz), 0) >= T + 4:
                            bp.setp(gx, 3, gz, post, 0, PH_FURNISH)
        else:
            # the arena: a raised dais at the centre where the champions are crowned
            for (x, z) in ((cxi, czi), (cxi + 1, czi), (cxi, czi + 1), (cxi + 1, czi + 1)):
                if ring.get((x, z), 0) >= T + 4:
                    bp.setp(x, 0, z, prom, 0, PH_FURNISH)
        bp.anchor("gather", cxi, 1, czi, open_air=True)
        # -- tunnels through the stands from the four gates
        gates = []
        axes = ((cxi, None, N_), (cxi, None, S_), (None, czi, W_), (None, czi, E_))
        for (gx, gz, face) in axes:
            if gx is not None:
                strip = [(x, z) for x in (gx - 1, gx, gx + 1) for z in range(d) if (x, z) in ring and ring[(x, z)] <= T + 1
                         and ((z < cz) if face == N_ else (z > cz))]
            else:
                strip = [(x, z) for z in (gz - 1, gz, gz + 1) for x in range(w) if (x, z) in ring and ring[(x, z)] <= T + 1
                         and ((x < cx) if face == W_ else (x > cx))]
            for (x, z) in strip:
                for y in (1, 2, 3):
                    bp.setp(x, y, z, 0, 0, PH_OPEN)
                bp.setp(x, 0, z, apron, 0, PH_FLOOR)
            mouth = [(x, z) for (x, z) in strip if ring[(x, z)] == 0]
            gates.append((face, mouth))
        # the main gates (the front, local north): doors across the tunnel's mouth, the gate's name over it
        door = B.DOOR["glass"] if modern else (B.DOOR["dark"] if self.tier >= 2 else B.DOOR["wood"])
        front = [c for c in gates[0][1]]
        main = None
        bp.phase = PH_OPEN
        for (x, z) in sorted(front):
            if x == cxi:
                main = (x, z)
        if main is None:
            raise BuildFailed("stadium: no front gate")
        for (x, z) in front:
            bp.setp(x, 3, z, fin if not modern else wall, 0, PH_WALL)          # the lintel over the gates
            if (x, z) == main:
                continue
            bp.set(x, 1, z, door, N_)
            bp.set(x, 2, z, door, N_ | DOOR_UPPER)
        self.p["door"] = door
        self._door(main[0], 1, main[1], N_, main=True)
        self.door_x = main[0]
        self.door_at = (main[0], 1, main[1])
        # -- aisles of steps up the stands, two to a side
        q = max(4, w // 5)
        qz = max(4, d // 5)
        aisles = [((cxi - q, None), N_), ((cxi + q, None), N_), ((cxi - q, None), S_), ((cxi + q, None), S_),
                  ((None, czi - qz), W_), ((None, czi + qz), W_), ((None, czi - qz), E_), ((None, czi + qz), E_)]
        bp.phase = PH_WALL
        for ((ax, az), face) in aisles:
            dx, dz = B.DIRS[face]
            if ax is not None:
                path = [(ax, z) for z in (range(czi, -1, -1) if face == N_ else range(czi, d))]
            else:
                path = [(x, az) for x in (range(cxi, -1, -1) if face == W_ else range(cxi, w))]
            prev = None
            for c in path:
                if c not in ring:
                    break
                r = ring[c]
                if r >= T + 2:
                    prev = 0
                    continue
                h = h_of(r)
                if prev is not None and h == prev + 1:
                    bp.set(c[0], h, c[1], step, face)
                elif prev is not None and h > prev + 1:
                    raise BuildFailed("stadium: an aisle too steep")
                prev = h
                if r <= 2:
                    break                                  # (up on the promenade)
        # -- the crowd's seats: every few places of every other tier, facing the pitch
        seats = [(x, z, r) for (x, z), r in ring.items() if 3 <= r <= T + 1 and (r - 3) % 2 == 0]
        seats = [s for s in seats if self.free(s[0], h_of(s[2]) + 1, s[1]) and self.free(s[0], h_of(s[2]) + 2, s[1])
                 and self.support(s[0], h_of(s[2]), s[1]) and B.SHAPE[bp.get(s[0], h_of(s[2]), s[1])] != "stairs"]
        seats.sort(key=lambda s: (s[2], math.atan2(s[1] - cz, s[0] - cx)))
        stride = max(2, len(seats) // MAX_SEATS + 1)
        for (x, z, r) in seats[::stride][:MAX_SEATS]:
            bp.anchor("seat", x, h_of(r) + 1, z, face=_toward(cx - x, cz - z), audience=True, natural=True)
        # -- the modern game: floodlights at the four quarters, the screen, the canopy over the promenade
        bp.phase = PH_FURNISH
        if modern:
            for (sx, sz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                best = None
                for (x, z), r in ring.items():
                    if r != 1:
                        continue
                    v = (x - cx) * sx / w + (z - cz) * sz / d
                    if best is None or v > best[0]:
                        best = (v, x, z)
                if best is None:
                    continue
                _, mx, mz = best
                top = min(self.headroom - 2, Hw + 9)
                for y in range(T + 1, top):
                    bp.set(mx, y, mz, b("steel_beam") if tech < 0.8 else b("steel_frame"))
                for (ox, oz) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (mx + ox, mz + oz) in ring:
                        bp.set(mx + ox, top, mz + oz, b("led_panel") if tech >= 0.7 else b("lamp_block"))
            # the screen over the far stands, facing the pitch
            for x in range(cxi - 3, cxi + 4):
                zz = max((z for (xx, z), r in ring.items() if r == 0 and xx == x), default=None)
                if zz is None:
                    continue
                for y in range(Hw + 1, Hw + 4):
                    bp.set(x, y, zz, b("big_screen"), N_)
            if tech >= 0.75 and Hw + 3 < self.headroom - 2:
                cy = Hw + 2
                for (x, z), r in ring.items():
                    if r == 0:
                        bp.set(x, Hw + 1, z, wall)
                        bp.set(x, cy, z, wall)
                    elif r <= 3:
                        bp.set(x, cy, z, B.SLAB["composite"] if tech >= 0.8 else b("glass"))
                # (the screen stands under the canopy's rim)
                for x in range(cxi - 3, cxi + 4):
                    zz = max((z for (xx, z), r in ring.items() if r == 0 and xx == x), default=None)
                    if zz is not None:
                        bp.set(x, Hw + 1, zz, b("big_screen"), N_)
                        bp.set(x, cy, zz, b("big_screen"), N_)
        else:
            # banners on the arcade, torches at the gates
            ban = self.style.banner_block(self)
            for (x, z) in order[2::8]:
                f = _toward(x - cx, z - cz)
                fx, fz = B.DIRS[f]
                if (x + fx, z + fz) not in ring and self.free(x + fx, T, z + fz):
                    bp.set(x + fx, T, z + fz, ban, f)
        # lamps on the promenade
        light = b("lantern") if not modern else b("street_lamp")
        for (x, z) in order[4::10]:
            for (xx, zz), r in ((c, ring[c]) for c in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)) if c in ring):
                if r == 1 and self.free(xx, T + 1, zz) and self.free(xx, T + 2, zz):
                    bp.set(xx, T + 1, zz, light)
                    break
        self.floors = 1
        self.storey_h = T + 1
        self.extra.update({"tiers": T, "stadium": "modern" if modern else "arena", "seats": min(MAX_SEATS, len(seats[::stride]))})

    # ================================================================================================ castle
    def _b_castle(self):
        bp, p = self.bp, self.p
        w, d = self.w, self.d
        cult = self.cult
        great = w >= 35 and d >= 33 and self.tier >= 2 and cult not in ("ashen", "sun", "neo")
        m = 2 if great else 0                       # the moat
        prj = 1 if m else 0                         # towers stand out of the walls over the moat
        X0, Z0, X1, Z1 = m, m, w - 1 - m, d - 1 - m
        stone = {"sun": b("sandstone_bricks"), "aurelian": b("limestone_bricks"), "elder": b("limestone_bricks"),
                 "frost": b("stone_bricks"), "stone": b("basalt_bricks"), "ashen": b("dirty_bricks"), "neo": b("stone_bricks"),
                 "iron": b("bricks"), "verdant": b("mossy_stone_bricks"), "meridian": b("stone_bricks")}.get(cult, b("stone_bricks"))
        if self.wear > 0.4:
            stone = b("mossy_stone_bricks") if cult not in ("sun", "ashen") else stone
        trim = {"sun": b("sandstone"), "aurelian": b("limestone"), "elder": b("marble"), "neo": B.PLASTER["white"]}.get(cult, b("stone"))
        floor = self.m("floor", "planks_oak") if B.SHAPE[self.m("floor", "planks_oak")] == "cube" else B.PLANKS["oak"]
        court = {"sun": b("sandstone"), "aurelian": b("limestone"), "neo": b("gravel"), "frost": b("gravel"),
                 "elder": b("marble_tiles")}.get(cult, b("cobblestone"))
        Hw = 8                                       # the wall walk's floor
        cxi = w // 2
        bp.phase = PH_FOUND
        for x in range(w):
            for z in range(d):
                bp.set(x, -1, z, b("stone"))
        # the moat, its drawbridge
        if m:
            for x in range(w):
                for z in range(d):
                    if x < m or z < m or x > w - 1 - m or z > d - 1 - m:
                        bp.set(x, -1, z, b("water"))
                        bp.set(x, 0, z, b("water"))
        # the court
        bp.phase = PH_FLOOR
        for x in range(X0, X1 + 1):
            for z in range(Z0, Z1 + 1):
                bp.set(x, 0, z, court)
        # the curtain wall: two thick, the walk on top, merlons on the outer row
        bp.phase = PH_WALL
        wall_cells = set()
        for x in range(X0, X1 + 1):
            for z in (Z0, Z0 + 1, Z1 - 1, Z1):
                wall_cells.add((x, z))
        for z in range(Z0, Z1 + 1):
            for x in (X0, X0 + 1, X1 - 1, X1):
                wall_cells.add((x, z))
        outer = {(x, z) for (x, z) in wall_cells if x in (X0, X1) or z in (Z0, Z1)}
        for (x, z) in wall_cells:
            for y in range(1, Hw + 1):
                bp.set(x, y, z, stone if y < Hw else trim)
            if (x, z) in outer and (x + z) % 2 == 0:
                bp.set(x, Hw + 1, z, stone)
        # corner towers: 7 x 7, four storeys, stairs from the court to the wall walk and the top
        towers = []
        for (sx, sz) in ((0, 0), (1, 0), (0, 1), (1, 1)):
            tx0 = (X0 - prj) if sx == 0 else (X1 + prj - 6)
            tz0 = (Z0 - prj) if sz == 0 else (Z1 + prj - 6)
            towers.append((tx0, tz0, sx, sz))
        tower_cells = set()
        for (tx0, tz0, sx, sz) in towers:
            for x in range(tx0, tx0 + 7):
                for z in range(tz0, tz0 + 7):
                    tower_cells.add((x, z))
                    bp.set(x, -1, z, b("stone"))
                    bp.set(x, 0, z, stone)
                    for y in range(1, 13):
                        edge = x in (tx0, tx0 + 6) or z in (tz0, tz0 + 6)
                        bp.set(x, y, z, stone if edge else 0)
                    if (x in (tx0, tx0 + 6) or z in (tz0, tz0 + 6)) and (x + z) % 2 == 0:
                        bp.set(x, 13, z, stone)
            ix0, iz0 = tx0 + 1, tz0 + 1
            for k, y in enumerate((4, 8, 12)):
                for x in range(ix0, ix0 + 5):
                    for z in range(iz0, iz0 + 5):
                        bp.set(x, y, z, floor if y < 12 else trim)
            bp.phase = PH_WALL
            flights(bp, ix0, iz0 + 1, 0, 12, B.STAIRS["stone"] if cult not in ("sun", "aurelian") else B.STAIRS["sandstone"],
                    trim, floor)
            for f in (0, 4, 8):
                for (x, z) in ((ix0 + 1, iz0 + 1), (ix0 + 2, iz0 + 1), (ix0 + 3, iz0 + 1), (ix0 + 3, iz0 + 2), (ix0 + 2, iz0 + 2),
                               (ix0 + 1, iz0 + 2)):
                    self.stair_cells.add((x, f // 4, z))
            # a rail round the stair's hole in the roof
            for (x, z) in ((ix0 + 1, iz0), (ix0 + 2, iz0), (ix0 + 3, iz0), (ix0 + 4, iz0 + 1), (ix0 + 4, iz0 + 2), (ix0 + 1, iz0 + 3),
                           (ix0 + 2, iz0 + 3), (ix0 + 3, iz0 + 3)):
                if self.free(x, 13, z) and self.support(x, 12, z):
                    bp.set(x, 13, z, B.FENCE["dark"])
            # the door from the court (on the side facing it), and doorways onto the two wall walks
            bp.phase = PH_OPEN
            if sz == 0:
                dzc, dzi = tz0 + 6, iz0 + 4
            else:
                dzc, dzi = tz0, iz0
            dxc = ix0 + 2
            self._door(dxc, 1, dzc, S_ if sz == 0 else N_, main=False)
            # wall walks: the side wall (x fixed) and the front/back wall (z fixed)
            wz = (Z0 + 1) if sz == 0 else (Z1 - 1)          # the walk row of the front/back wall
            wx = (X0 + 1) if sx == 0 else (X1 - 1)          # the walk row of the side wall
            side_x = (tx0 + 6) if sx == 0 else tx0
            for y in (Hw + 1, Hw + 2):
                bp.set(side_x, y, wz, 0)
                bp.set(wx, y, (tz0 + 6) if sz == 0 else tz0, 0)
        # the gatehouse over the front wall: a passage under a portcullis, guard rooms either side, the walk across
        bp.phase = PH_WALL
        gx0, gx1 = cxi - 5, cxi + 5
        gz0, gz1 = Z0 - prj, Z0 + 4
        for x in range(gx0, gx1 + 1):
            for z in range(gz0, gz1 + 1):
                bp.set(x, -1, z, b("stone"))
                bp.set(x, 0, z, stone)
                for y in range(1, 13):
                    bp.set(x, y, z, stone)
                if (x in (gx0, gx1) or z in (gz0, gz1)) and (x + z) % 2 == 0:
                    bp.set(x, 13, z, stone)
        bp.phase = PH_OPEN
        for x in range(cxi - 1, cxi + 2):
            for z in range(gz0, gz1 + 1):
                for y in (1, 2, 3):
                    bp.set(x, y, z, 0)
                bp.set(x, 0, z, court)
        for z in range(gz0 + 1, gz1 + 1):
            bp.set(cxi, 4, z, 0)
        for x in range(cxi - 1, cxi + 2):
            bp.set(x, 3, gz0 + 1, b("iron_bars"))            # the portcullis, raised
        # the walk passes through the gatehouse towers and over the passage
        for x in range(gx0, gx1 + 1):
            for y in (Hw + 1, Hw + 2):
                bp.set(x, y, Z0 + 1, 0)
            bp.set(x, Hw, Z0 + 1, trim)
        guard = []
        for (rx0, rx1, wallx, f) in ((gx0 + 1, cxi - 3, cxi - 2, E_), (cxi + 3, gx1 - 1, cxi + 2, W_)):
            for x in range(rx0, rx1 + 1):
                for z in range(gz0 + 1, gz1):
                    for y in (1, 2, 3):
                        bp.set(x, y, z, 0)
                    bp.set(x, 0, z, floor)
            dz_ = gz0 + 2
            self._door(wallx, 1, dz_, f, main=False)
            guard.append((rx0, gz0 + 1, rx1, gz1 - 1, (wallx - B.DIRS[f][0], dz_)))
        # the gate: doors across the passage's mouth, the bridge over the moat
        door = B.DOOR["dark"] if self.tier >= 1 else B.DOOR["wood"]
        self.p["door"] = door
        for x in (cxi - 1, cxi + 1):
            bp.set(x, 1, gz0, door, N_)
            bp.set(x, 2, gz0, door, N_ | DOOR_UPPER)
        self._door(cxi, 1, gz0, N_, main=True)
        self.door_x = cxi
        self.door_at = (cxi, 1, gz0)
        if m:
            for x in range(cxi - 1, cxi + 2):
                for z in range(0, gz0):
                    bp.set(x, 0, z, B.PLANKS["dark"])
                    bp.set(x, -1, z, b("water"))
            for z in range(0, gz0):
                bp.set(cxi - 2, 1, z, B.FENCE["dark"])
                bp.set(cxi + 2, 1, z, B.FENCE["dark"])
                bp.set(cxi - 2, 0, z, B.PLANKS["dark"])
                bp.set(cxi + 2, 0, z, B.PLANKS["dark"])
        # banners over the gate, lanterns either side of it
        ban = self.style.banner_block(self)
        for x in (cxi - 3, cxi + 3):
            if self.free(x, 6, gz0 - 1):
                bp.set(x, 6, gz0 - 1, ban, N_)
        # -- the bailey: the keep at the back facing the gate, barracks and stables along the walls, a well
        bx0, bz0, bx1, bz1 = X0 + 2, Z0 + 2, X1 - 2, Z1 - 2
        used = set()
        for (x, z) in tower_cells:
            used.add((x, z))
        for x in range(gx0, gx1 + 1):
            for z in range(gz0, gz1 + 2):
                used.add((x, z))
        kw = min(17, (bx1 - bx0 + 1) - 12, 15)
        kw = max(kw, 11)
        kd = min(15, (bz1 - bz0 + 1) - 10)
        keep_arch = "stone_keep"
        placed = []
        if kd >= 11:
            kbp = self.sub_building(keep_arch, kw, kd, 1, floors=3, residents=self.residents)
            if kbp is not None:
                kx0 = cxi - kbp.w // 2
                kz0 = bz1 - kbp.d
                self.paste(kbp, kx0, kz0, 0, tag="keep")
                placed.append(("keep", kx0, kz0, kx0 + kbp.w - 1, kz0 + kbp.d - 1))
                for x in range(kx0 - 1, kx0 + kbp.w + 1):
                    for z in range(kz0 - 1, kz0 + kbp.d + 1):
                        used.add((x, z))
        if not placed:
            raise BuildFailed("castle: no keep")
        kz0 = placed[0][2]
        # the barracks and the stables in the front court either side of the way to the keep, facing it
        k = 2
        rz0, rz1 = bz0 + 6, kz0 - 3
        for (aid, alt, side) in (("barracks", "smithy", "west"), ("stables", "chapel", "east")):
            rx0, rx1 = (bx0, cxi - 4) if side == "west" else (cxi + 4, bx1)
            rw, rd = rx1 - rx0 + 1, rz1 - rz0 + 1
            done = False
            for a_id in (aid, alt):
                if done:
                    break
                for rot in ((E_ if side == "west" else W_), N_):
                    # (turned a quarter its width runs along z, its depth along x)
                    lw, ld = (rd, rw) if rot != N_ else (rw, rd)
                    lw, ld = min(lw, 17), min(ld, 13)
                    sbp = self.sub_building(a_id, lw, ld, k, floors=2 if a_id == "barracks" else None, residents=0)
                    k += 1
                    if sbp is None:
                        continue
                    fw, fd = (sbp.d, sbp.w) if rot != N_ else (sbp.w, sbp.d)
                    ox = rx0 if side == "west" else rx1 - fw + 1
                    oz = rz0 + (rd - fd) // 2
                    if fw > rw or fd > rd:
                        continue
                    self.paste(sbp, ox, oz, rot, slot_off=100, tag=a_id)
                    placed.append((a_id, ox, oz, ox + fw - 1, oz + fd - 1))
                    for x in range(ox - 1, ox + fw + 1):
                        for z in range(oz - 1, oz + fd + 1):
                            used.add((x, z))
                    done = True
                    break
        # the well in the court, training posts, lamps
        bp.phase = PH_FURNISH
        wx, wz = cxi, (gz1 + 3 + placed[0][2]) // 2
        if (wx, wz) not in used and (wx + 1, wz) not in used:
            bp.set(wx, 1, wz, b("well"))
            bp.anchor("water_source", wx, 1, wz, stand=(wx, 1, wz - 1) if self.standable(wx, 1, wz - 1) else (wx + 1, 1, wz))
            used.add((wx, wz))
        for (x, z) in ((cxi - 4, wz), (cxi + 4, wz)):
            if (x, z) not in used and self.standable(x, 1, z):
                bp.set(x, 1, z, b("target_dummy"), S_)
                used.add((x, z))
        light = self.p.get("light_out") or b("lantern")
        for (x, z) in ((bx0 + 1, gz1 + 2), (bx1 - 1, gz1 + 2), (bx0 + 1, bz1 - 1), (bx1 - 1, bz1 - 1)):
            if (x, z) not in used and self.standable(x, 1, z):
                if B.SHAPE[light] == "lamp_post":
                    bp.set(x, 1, z, light)
                else:
                    bp.set(x, 1, z, B.FENCE["dark"])
                    bp.set(x, 2, z, b("lantern"))
        # the guard rooms: the gate's watch (their guard post, a bench, a rack of arms)
        stations = list(self.spec.get("stations") or self.arch.stations or [])
        for i, (x0, z0, x1, z1, ent) in enumerate(guard):
            self.room("guardroom" if i == 0 else "armory", x0, z0, x1, z1, 0, [ent], stations=stations if i == 0 else [])
        self.left_stations = stations
        self.floors = 3
        self.extra.update({"castle": "great" if m else "hold", "parts": [pl[0] for pl in placed]})

    # ================================================================================================ biodome
    def _b_biodome(self):
        bp, p = self.bp, self.p
        w, d = self.w, self.d
        cult, tech = self.cult, self.tech
        vest = 4
        cx = (w - 1) / 2.0
        cz = (vest + d - 1) / 2.0
        Rx = (w - 1) / 2.0 - 0.3
        Rz = (d - vest) / 2.0 - 0.3
        Ry = min(min(Rx, Rz) * 0.92, self.headroom - 5)
        if min(Rx, Rz) < 9 or Ry < 8:
            raise BuildFailed("biodome: too small")
        cxi = w // 2
        czi = int(round(cz))
        glass = b("hex_glass") if tech >= 0.84 else (b("glass_teal") if cult in ("elder", "verdant") else b("glass"))
        frame = {"elder": b("jade_block"), "sun": b("gold_block") if self.tier >= 3 else b("sandstone"),
                 "verdant": B.LOG["jungle"]}.get(cult, b("white_composite") if tech >= 0.8 else b("steel_frame"))
        if cult == "verdant":
            frame = b("steel_frame") if tech >= 0.7 else B.PLANKS["jungle"]
        thick = 1.45 / min(Rx, Rz, Ry)
        inside = {}
        bp.phase = PH_FOUND
        for x in range(w):
            for z in range(d):
                u = ((x - cx) / Rx) ** 2 + ((z - cz) / Rz) ** 2
                bp.set(x, -1, z, b("dirt"))
                if u < 1.0:
                    inside[(x, z)] = u
                    bp.set(x, 0, z, b("grass"))
                else:
                    bp.set(x, 0, z, b("brick_pavers") if tech >= 0.5 else self.m("path", "path"))
        # the dome
        bp.phase = PH_WALL
        n_m, n_p = 14, 4
        top = 0
        for (x, z), u in inside.items():
            for y in range(1, int(Ry) + 2):
                s = math.sqrt(u + (y / Ry) ** 2)
                if s >= 1.0 or s < 1.0 - thick:
                    continue
                th = math.atan2((z - cz) / Rz, (x - cx) / Rx)
                ph = math.asin(min(1.0, y / Ry))
                a = (th / (2 * math.pi) * n_m) % 1.0
                e = (ph / (math.pi / 2) * n_p) % 1.0
                dg = (th / (2 * math.pi) * n_m + ph / (math.pi / 2) * n_p) % 1.0
                rib = a < 0.07 or a > 0.93 or e < 0.06 or e > 0.94 or dg < 0.045 or dg > 0.955 or y <= 1
                bp.set(x, y, z, frame if rib else glass)
                top = max(top, y)
        # the crown of the dome: a ring and a light
        bp.set(cxi, top + 1, czi, b("led_panel") if tech >= 0.6 else (b("rune_lamp") if cult == "elder" else b("lamp_block")))

        def interior(x, y, z):
            u = inside.get((x, z))
            if u is None:
                return False
            return math.sqrt(u + (y / Ry) ** 2) < 1.0 - thick - 0.04
        # the entrance hall in front, the way through the dome's foot
        bp.phase = PH_WALL
        hx0, hx1 = cxi - 3, cxi + 3
        wallm = b("white_composite") if tech >= 0.8 else (self.m("wall", "stone_bricks"))
        tiles = b("marble_tiles") if tech < 0.8 else b("terrazzo")
        for x in range(hx0, hx1 + 1):
            for z in range(0, vest + 1):
                if (x, z) in inside:
                    continue                              # (the dome's own foot closes the hall at the back)
                bp.set(x, 0, z, tiles)
                edge = x in (hx0, hx1) or z == 0
                for y in (1, 2, 3):
                    if edge:
                        bp.set(x, y, z, glass if (y == 2 and x not in (hx0, hx1)) else wallm)
                    else:
                        bp.set(x, y, z, 0)
                bp.set(x, 4, z, wallm)
        for x in range(cxi - 1, cxi + 2):
            for z in range(1, czi):
                if (x, z) in inside and interior(x, 3, z):
                    break
                for y in (1, 2, 3):
                    bp.set(x, y, z, 0)
                bp.set(x, 0, z, tiles)
                if z > vest:
                    for y in range(4, 6):
                        if (x, z) in inside and not interior(x, y, z) and bp.get(x, y, z) in (None, 0):
                            bp.set(x, y, z, frame)
        door = B.DOOR["glass"] if tech >= 0.5 else B.DOOR["wood"]
        self.p["door"] = door
        bp.phase = PH_OPEN
        self._door(cxi, 1, 0, N_, main=True)
        self.door_x = cxi
        self.door_at = (cxi, 1, 0)
        bp.set(cxi - 1, 1, 0, door, N_)
        bp.set(cxi - 1, 2, 0, door, N_ | DOOR_UPPER)
        bp.set(cxi + 1, 1, 0, door, N_)
        bp.set(cxi + 1, 2, 0, door, N_ | DOOR_UPPER)
        # the garden
        bp.phase = PH_FURNISH
        pave = b("brick_pavers") if tech >= 0.5 else b("gravel")
        path = set()
        for (x, z), u in inside.items():
            on_axis = abs(x - cxi) <= 1 or abs(z - czi) <= 0
            on_ring = abs(math.sqrt(u) - 0.55) < 0.045 * (12.0 / min(Rx, Rz)) + 0.03
            plaza = (x - cx) ** 2 + (z - cz) ** 2 <= 9.5
            if on_axis or on_ring or plaza:
                bp.set(x, 0, z, pave)
                path.add((x, z))
        # the fountain on the plaza
        bp.set(cxi, 1, czi, b("fountain"))
        bp.anchor("water_source", cxi, 1, czi, stand=(cxi, 1, czi - 1))
        bp.anchor("gather", cxi, 1, czi - 2, open_air=True)
        # the pond in one quarter, lilies and reeds
        qx = cx - Rx * 0.48
        qz = cz + Rz * 0.42
        pr = max(2.2, min(Rx, Rz) * 0.2)
        pond = set()
        for (x, z), u in inside.items():
            if (x, z) in path:
                continue
            if ((x - qx) / (pr * 1.3)) ** 2 + ((z - qz) / pr) ** 2 <= 1.0:
                pond.add((x, z))
        for (x, z) in pond:
            bp.set(x, 0, z, b("water"))
            bp.set(x, -1, z, b("water"))
            bp.set(x, -2, z, b("clay"))
        for (x, z) in sorted(pond):
            if (x * 7 + z * 3) % 5 == 0:
                bp.set(x, 1, z, b("lily_pad"))
        for (x, z) in sorted(pond):
            for (nx, nz) in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if (nx, nz) in inside and (nx, nz) not in pond and (nx, nz) not in path and bp.get(nx, 1, nz) in (None, 0) \
                        and (nx * 5 + nz) % 3 == 0:
                    bp.set(nx, 1, nz, b("cattail") if cult not in ("sun",) else b("reeds"))
        # trees of the people's lands
        kinds = TREES.get(cult, (("oak", "oak"), ("birch", "birch"), ("maple", "maple")))
        cand = [(x, z) for (x, z) in inside if (x, z) not in path and (x, z) not in pond
                and all((x + dx, z + dz) not in path and (x + dx, z + dz) not in pond for dx in (-1, 0, 1) for dz in (-1, 0, 1))]
        cand.sort(key=lambda c: ((c[0] * 73856093) ^ (c[1] * 19349663)) & 1023)
        trees = []
        for (x, z) in cand:
            if any(abs(x - tx) + abs(z - tz) < 5 for (tx, tz, _h) in trees):
                continue
            room_h = 0
            while room_h < 12 and interior(x, room_h + 1, z):
                room_h += 1
            if room_h < 6 or not all(interior(x + dx, room_h - 2, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                continue
            logk, leafk = kinds[len(trees) % len(kinds)]
            th = min(room_h - 3, 4 + (x + z) % 3)
            if logk == "palm":
                th = min(room_h - 2, 6)
            ok = True
            for y in range(1, th + 1):
                if not self.free(x, y, z):
                    ok = False
            if not ok:
                continue
            log = B.LOG.get(logk, B.LOG["oak"])
            leaf = B.LEAVES.get(leafk, B.LEAVES["oak"])
            for y in range(1, th + 1):
                bp.set(x, y, z, log, 0)
            if logk == "palm":
                for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
                    if interior(x + dx, th, z + dz) and bp.get(x + dx, th, z + dz) in (None, 0):
                        bp.set(x + dx, th, z + dz, leaf)
                bp.set(x, th + 1, z, leaf)
            else:
                for y in range(th - 1, th + 2):
                    rad = 2 if y < th + 1 else 1
                    for dx in range(-rad, rad + 1):
                        for dz in range(-rad, rad + 1):
                            if (dx, dz) == (0, 0) and y <= th:
                                continue
                            if dx * dx + dz * dz > rad * rad + 1:
                                continue
                            if y < 3 and ((x + dx, z + dz) in path):
                                continue
                            if interior(x + dx, y, z + dz) and bp.get(x + dx, y, z + dz) in (None, 0):
                                bp.set(x + dx, y, z + dz, leaf)
            trees.append((x, z, th))
        # flowers and ferns on the grass
        flora = [b("flower"), b("fern"), b("tall_grass"), b("flower")] + ([b("berry_bush")] if cult in ("verdant", "hearth") else [])
        for (x, z) in inside:
            if (x, z) in path or (x, z) in pond or bp.get(x, 1, z) not in (None, 0):
                continue
            hsh = ((x * 92837111) ^ (z * 689287499)) & 255
            if hsh < 70 and interior(x, 2, z):
                bp.set(x, 1, z, flora[hsh % len(flora)])
        # benches beside the ring path, facing the plaza; lamps along it
        n = 0
        ring_cells = sorted((c for c in path if abs(math.sqrt(inside[c]) - 0.55) < 0.12 and abs(c[0] - cxi) > 1 and abs(c[1] - czi) > 0),
                            key=lambda c: math.atan2(c[1] - cz, c[0] - cx))
        for i, (x, z) in enumerate(ring_cells):
            if i % 6:
                continue
            f = _toward(cx - x, cz - z)
            dx, dz = B.DIRS[f]
            bx, bz = x - dx, z - dz                       # the cell outside the ring, the bench facing in
            if (bx, bz) in inside and (bx, bz) not in path and (bx, bz) not in pond and self.free(bx, 1, bz) and interior(bx, 2, bz):
                if bp.get(bx, 1, bz) not in (None, 0) and B.SOLID[bp.get(bx, 1, bz)]:
                    continue
                if i % 12 == 0:
                    self.bench(bx, 1, bz, f)
                    n += 1
                elif interior(bx, 3, bz):
                    bp.set(bx, 1, bz, b("street_lamp") if tech >= 0.4 else B.FENCE["dark"])
                    if tech < 0.4:
                        bp.set(bx, 2, bz, b("lantern"))
        # the kiosk: tables in the entrance hall's corners
        for (x, z) in ((hx0 + 1, 1), (hx1 - 1, 1)):
            if self.standable(x, 1, z):
                bp.set(x, 1, z, b("potted_plant"))
        self.floors = 1
        self.storey_h = int(Ry)
        self.extra.update({"dome": round(Ry, 1), "trees": len(trees), "pond": len(pond)})

    # ================================================================================================ arches
    def _b_grand_arch(self):
        if self.tech >= 0.84 and self.era not in ("ancient", "medieval"):
            return self._twin_arches()
        return self._triumphal_arch()

    def _plaza(self, mat, edge=None):
        bp = self.bp
        bp.phase = PH_FOUND
        for x in range(self.w):
            for z in range(self.d):
                bp.set(x, -1, z, b("stone"))
                bp.set(x, 0, z, edge if (edge and (x in (0, self.w - 1) or z in (0, self.d - 1))) else mat)

    def _triumphal_arch(self):
        bp, p = self.bp, self.p
        w, d = self.w, self.d
        cult = self.cult
        stone = {"sun": b("sandstone_bricks"), "aurelian": b("limestone_bricks"), "elder": b("marble"), "stone": b("basalt_bricks"),
                 "iron": b("bricks")}.get(cult, b("limestone_bricks"))
        trim = {"sun": b("sandstone"), "elder": b("gold_block") if self.tier >= 3 else b("marble"), "stone": b("polished_granite")
                }.get(cult, b("limestone"))
        col = b("column_marble") if cult not in ("sun", "stone") else (b("sandstone") if cult == "sun" else b("polished_granite"))
        self._plaza(b("marble_tiles") if self.tier >= 3 else (b("brick_pavers") if self.tech >= 0.4 else b("cobblestone")), trim)
        zc = d // 2
        z0, z1 = zc - 2, zc + 2
        cxi = w // 2
        Ha = int(min(self.headroom - 3, 4 + 0.7 * w, 22))
        cw = 5 if w >= 21 else 3
        ch = max(6, int(Ha * 0.55))
        bx0, bx1 = 1, w - 2
        bp.phase = PH_WALL
        for x in range(bx0, bx1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(1, Ha + 1):
                    bp.set(x, y, z, stone)
        bp.phase = PH_OPEN

        def cut(xa, xb, hh):
            r = (xb - xa + 1) / 2.0
            mid = (xa + xb) / 2.0
            for x in range(xa, xb + 1):
                rise = math.sqrt(max(0.0, r * r - (x - mid) ** 2))
                top = int(hh - r + rise)
                for z in range(z0, z1 + 1):
                    for y in range(1, top + 1):
                        bp.set(x, y, z, 0)
                # the archivolt: a course of trim over the opening on both faces
                for z in (z0, z1):
                    if self.bp.get(x, top + 1, z) not in (None, 0):
                        bp.set(x, top + 1, z, trim)
        cut(cxi - cw // 2, cxi + cw // 2, ch)
        side = []
        if w >= 19:
            pier = max(2, ((bx1 - bx0 + 1) - cw - 6) // 4)
            lx0 = cxi - cw // 2 - pier - 3
            rx0 = cxi + cw // 2 + pier + 1
            if lx0 - pier >= bx0:
                for sx in (lx0, rx0):
                    cut(sx, sx + 2, max(4, int(ch * 0.62)))
                    side.append(sx)
        # columns on both faces between the openings, the entablature over them
        bp.phase = PH_WALL
        cols = [bx0 + 1, bx1 - 1, cxi - cw // 2 - 2, cxi + cw // 2 + 2] + [sx - 2 for sx in side] + [sx + 4 for sx in side]
        cols = sorted(set(c for c in cols if bx0 <= c <= bx1))
        ent = ch + 2
        for z in (z0 - 1, z1 + 1):
            for x in cols:
                for y in range(1, ent):
                    bp.set(x, y, z, col)
                bp.set(x, ent, z, trim)
            for x in cols:
                bp.set(x, ent + 1, z, trim)
        for x in range(bx0, bx1 + 1):
            for z in (z0, z1):
                bp.set(x, ent + 1, z, trim)
                bp.set(x, Ha, z, trim)
        # the attic's inscription, statues on top
        name = (self.spec.get("name") or "Arch of Triumph")[:28]
        bp.phase = PH_FURNISH
        sy = min(Ha - 2, ent + 3)
        if self.free(cxi, sy, z0 - 1):
            bp.set(cxi, sy, z0 - 1, b("sign"), N_)
            bp.tile(cxi, sy, z0 - 1, {"type": "sign", "text": name})
            bp.anchor("sign", cxi, sy, z0 - 1, text=name)
        for x in (bx0, bx1):
            for z in (z0, z1):
                bp.set(x, Ha + 1, z, b("statue"), N_ if z == z0 else S_)
        for x in (cxi - 1, cxi, cxi + 1):
            bp.set(x, Ha + 1, zc, b("statue") if x == cxi else self.style.banner_block(self), N_)
        # the plaza's benches and lamps, facing the arch
        for x in (2, w - 3):
            for z in (1, d - 2):
                if self.standable(x, 1, z):
                    self.bench(x, 1, z, S_ if z == 1 else N_)
        light = self.p.get("light_out") or b("lantern")
        for (x, z) in ((0, 0), (w - 1, 0), (0, d - 1), (w - 1, d - 1)):
            if B.SHAPE[light] == "lamp_post":
                bp.set(x, 1, z, light)
            else:
                bp.set(x, 1, z, B.FENCE["dark"])
                bp.set(x, 2, z, b("lantern"))
        self._gateway(cxi, 0)                        # (the way in is from the street, across the plaza, through the arch)
        self.floors = 1
        self.storey_h = Ha
        self.extra.update({"arch_kind": "triumphal", "height": Ha})

    def _gateway(self, x, z):
        """The way through a monument: its 'door' (no door to it - the passage itself)."""
        self.door_x = x
        self.door_at = (x, 1, z)
        self.bp.anchor("door", x, 1, z, face=N_, outside=(x, 1, z - 1), inside=(x, 1, z + 1), main=True, open_air=True)

    def _twin_arches(self):
        bp, p = self.bp, self.p
        w, d = self.w, self.d
        tech = self.tech
        white = b("white_composite")
        self._plaza(b("terrazzo") if tech < 0.9 else B.CONCRETE["white"], b("white_composite"))
        cxi = w // 2
        cx = (w - 1) / 2.0
        xa, xb = 2, w - 3
        half = (xb - xa) / 2.0
        Ha = int(min(self.headroom - 4, 1.5 * (xb - xa), 64))
        planes = (d // 2 - 3, d // 2 + 2) if d >= 13 else (d // 2 - 2, d // 2 + 1)
        cells = set()
        steps = int((xb - xa) * 12)
        for i in range(steps + 1):
            x = xa + (xb - xa) * i / float(steps)
            y = Ha * (1.0 - ((x - cx) / half) ** 2)
            for ox in (-0.9, -0.45, 0.0, 0.45, 0.9):
                for oy in (-0.9, -0.45, 0.0, 0.45, 0.9):
                    if ox * ox + oy * oy <= 0.9:
                        xi, yi = int(math.floor(x + ox + 0.5)), int(math.floor(y + oy + 0.5))
                        if yi >= 0:
                            cells.add((xi, yi))
        bp.phase = PH_WALL
        lowest = {}
        for (x, y) in cells:
            if x < 0 or x >= w:
                continue
            lowest[x] = min(lowest.get(x, 10 ** 6), y)
            for z in planes:
                for dz in (0, 1):
                    bp.set(x, max(1, y), z + dz, white)
        # the light along the underside, the crown of glass
        for x, y in lowest.items():
            if 4 <= y and abs(x - cx) < half - 1:
                for z in planes:
                    bp.set(x, max(1, y), z, b("led_panel"))
        apex = max(y for (x, y) in cells)
        for z in planes:
            for dz in (0, 1):
                bp.set(cxi, apex + 1, z + dz, b("hex_glass"))
        # the reflecting pool between the arches, fountains at its ends
        bp.phase = PH_FURNISH
        pz0, pz1 = planes[0] + 2, planes[1] - 1
        for x in range(xa + 3, xb - 2):
            for z in range(pz0, pz1 + 1):
                bp.set(x, 0, z, b("water"))
                bp.set(x, -1, z, b("glass_blue") if tech >= 0.9 else B.CONCRETE["blue"])
        for x in (xa + 2, xb - 2):
            bp.set(x, 1, (pz0 + pz1) // 2, b("fountain"))
            bp.anchor("water_source", x, 1, (pz0 + pz1) // 2, stand=(x, 1, (pz0 + pz1) // 2 - 1) if self.standable(x, 1, (pz0 + pz1) // 2 - 1)
                      else (x, 1, planes[0] - 1))
        for x in range(1, w - 1, 4):
            for z in (1, d - 2):
                if self.standable(x, 1, z) and abs(x - cxi) > 1:
                    if (x // 4) % 2:
                        self.bench(x, 1, z, S_ if z == 1 else N_)
                    else:
                        bp.set(x, 1, z, b("street_lamp"))
        bp.anchor("gather", cxi, 1, planes[0] - 1, open_air=True)
        self._gateway(cxi, 0)
        self.floors = 1
        self.storey_h = Ha
        self.extra.update({"arch_kind": "twin", "height": Ha})

    # ================================================================================================ sky needle
    def _b_sky_needle(self):
        bp, p = self.bp, self.p
        w, d = self.w, self.d
        tech, cult = self.tech, self.cult
        cxi, czi = w // 2, d // 2
        Rp = min(w, d) // 2 - 0                       # the pod's radius
        RL = min(w, d) // 2 - 1                       # the lobby's
        Hp = 4 * ((self.headroom - 16) // 4)
        Hp = max(0, min(Hp, 64))
        if Hp < 24 or Rp < 7:
            raise BuildFailed("sky needle: no room")
        shaft = b("white_composite") if tech >= 0.8 else B.CONCRETE["white"]
        glass = b("hex_glass") if tech >= 0.88 else b("glass_tinted")
        accent = {"neo": B.NEON["pink"], "meridian": b("led_panel"), "elder": b("rune_lamp"), "sun": b("gold_block")}.get(cult, b("led_panel"))
        floor = b("terrazzo") if tech < 0.9 else b("marble_tiles")

        def disc(r):
            return [(x, z) for x in range(w) for z in range(d) if (x - cxi) ** 2 + (z - czi) ** 2 <= r * r + r * 0.6]
        lob = set(disc(RL))
        bp.phase = PH_FOUND
        for x in range(w):
            for z in range(d):
                bp.set(x, -1, z, b("stone"))
                bp.set(x, 0, z, floor if (x, z) in lob else b("brick_pavers"))
        sx0, sz0 = cxi - 3, czi - 3                   # the shaft: 7 x 7, a stairwell of 5 x 5 inside
        shaft_cells = {(x, z) for x in range(sx0, sx0 + 7) for z in range(sz0, sz0 + 7)}
        # the lobby: a ring of glass between piers under a roof of its own
        bp.phase = PH_WALL
        rim = {c for c in lob if any((c[0] + dx, c[1] + dz) not in lob for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        for (x, z) in rim:
            ang = math.atan2(z - czi, x - cxi)
            pier = int((ang + math.pi) / (2 * math.pi) * 16) % 2 == 0 and (x + z) % 3 == 0
            for y in range(1, 5):
                bp.set(x, y, z, shaft if (pier or y == 4) else glass)
        bp.phase = PH_ROOF
        for (x, z) in lob:
            if (x, z) not in shaft_cells:
                bp.set(x, 5, z, shaft)
        # the shaft and its stairs, all the way up to the pod's two floors
        bp.phase = PH_WALL
        top = Hp + 4
        ix0, iz0 = sx0 + 1, sz0 + 1
        for y in range(1, top + 4):
            for (x, z) in shaft_cells:
                edge = x in (sx0, sx0 + 6) or z in (sz0, sz0 + 6)
                if edge:
                    blk = shaft
                    if (x in (sx0, sx0 + 6) and z in (sz0, sz0 + 6)) and tech >= 0.7:
                        blk = accent if y % 4 == 0 else shaft
                    elif y % 8 in (2, 3) and (x == cxi or z == czi) and y > 6:
                        blk = glass
                    bp.set(x, y, z, blk)
        for f in range(0, top + 1, 4):
            for x in range(ix0, ix0 + 5):
                for z in range(iz0, iz0 + 5):
                    if f > 0:
                        bp.set(x, f, z, floor)
            for y in range(f + 1, f + 4):
                for x in range(ix0, ix0 + 5):
                    for z in range(iz0, iz0 + 5):
                        bp.set(x, y, z, 0)
        step = B.STAIRS["composite"] if tech >= 0.8 else B.STAIRS["concrete"]
        landing = B.SLAB["composite"] if tech >= 0.8 else B.CONCRETE["gray"]
        flights(bp, ix0, iz0 + 1, 0, top, step, landing, floor)
        for f in range(0, top, 4):
            for (x, z) in ((ix0 + 1, iz0 + 1), (ix0 + 2, iz0 + 1), (ix0 + 3, iz0 + 1), (ix0 + 3, iz0 + 2), (ix0 + 2, iz0 + 2),
                           (ix0 + 1, iz0 + 2)):
                self.stair_cells.add((x, f // 4, z))
        # a rail round the stair's hole at the top
        for (x, z) in ((ix0 + 1, iz0), (ix0 + 2, iz0), (ix0 + 3, iz0), (ix0 + 4, iz0 + 1), (ix0 + 4, iz0 + 2), (ix0 + 1, iz0 + 3),
                       (ix0 + 2, iz0 + 3), (ix0 + 3, iz0 + 3)):
            if self.free(x, top + 1, z) and self.support(x, top, z):
                bp.set(x, top + 1, z, b("glass_railing"))
        # the pod: the viewing deck (Hp) and the restaurant (Hp + 4) in a ring of glass, the roof, the antenna
        pod = set(disc(Rp))
        prim = {c for c in pod if any((c[0] + dx, c[1] + dz) not in pod for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        for k, r in enumerate(range(Rp - 1, 3, -2)):
            y = Hp - 1 - k
            if y <= 6:
                break
            for (x, z) in disc(r):
                if (x, z) not in shaft_cells:
                    bp.set(x, y, z, shaft)
        for lvl in (Hp, Hp + 4):
            for (x, z) in pod:
                if (x, z) in shaft_cells:
                    continue
                bp.set(x, lvl, z, floor if (x, z) not in prim else shaft)
                for y in range(lvl + 1, lvl + 4):
                    bp.set(x, y, z, glass if (x, z) in prim else 0)
        for (x, z) in pod:
            bp.set(x, Hp + 8, z, accent if (x, z) in prim and (x, z) not in shaft_cells else shaft)
        # doorways from the stairwell onto both floors of the pod (and the lobby), on all four sides
        bp.phase = PH_OPEN
        for lvl in (Hp, Hp + 4):
            for (x, z) in ((cxi, sz0), (cxi, sz0 + 6), (sx0 + 6, czi)):
                for y in (lvl + 1, lvl + 2):
                    bp.set(x, y, z, 0)
        self._door(cxi, 1, sz0, N_, main=False)
        ant_top = min(self.headroom - 1, Hp + 8 + 10)
        bp.phase = PH_FURNISH
        for y in range(Hp + 9, ant_top):
            bp.set(cxi, y, czi, b("steel_frame") if tech >= 0.7 else b("iron_bars"))
        bp.set(cxi, ant_top, czi, b("led_panel") if tech >= 0.6 else b("lamp_block"))
        # the main door, the lobby's desk and benches
        front_z = min(z for (x, z) in rim if x == cxi)
        self.p["door"] = B.DOOR["glass"]
        self._door(cxi, 1, front_z, N_, main=True)
        self.door_x = cxi
        self.door_at = (cxi, 1, front_z)
        for x in range(w):
            for z in range(front_z):
                bp.set(x, 0, z, b("brick_pavers"))
        lob_cells = lob - shaft_cells - rim
        self.room("lobby", 0, 0, w - 1, d - 1, 0, [(cxi, front_z + 1), (cxi, sz0 - 1)], stations=[], cells=lob_cells, ceil=5)
        pod_cells = pod - shaft_cells - prim
        self.room("lounge", 0, 0, w - 1, d - 1, Hp, [(cxi, sz0 - 1), (cxi, sz0 + 7), (sx0 + 7, czi)], stations=[], k=1,
                  cells=pod_cells)
        self.room("restaurant", 0, 0, w - 1, d - 1, Hp + 4, [(cxi, sz0 - 1), (cxi, sz0 + 7), (sx0 + 7, czi)], stations=[], k=2,
                  cells=pod_cells)
        self.floors = top // 4 + 1
        self.storey_h = 4
        self.extra.update({"needle": Hp, "height": ant_top})


def build(spec, arch, style):
    eng = MegaEngine(spec, arch, style)
    return eng, eng.build()
