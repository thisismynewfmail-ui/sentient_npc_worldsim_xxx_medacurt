"""Chunk storage: 16 x H x 16 blocks (H = 192; worlds were 128 blocks high until generation 4).

ids  : array('H') of block ids, column-major: index = ((lx << 4) | lz) * H + y
meta : bytearray, same indexing
heightmap : top non-air y per column (255 when the column is empty)
tiles : tile entities keyed by index (signs, chests, stations, flowers, graves...)

Serialisation formats
  * to_client(): little-endian header + ids (uint16 LE) + meta, plus a JSON
    trailer with tile entities the client needs (sign text, flower genomes);
    the HTTP layer gzips it.
  * to_save()/from_save(): zlib-compressed binary with all tile entities.  A chunk saved when worlds were 128 blocks
    high ("SWS1") is read back into the taller column: the same blocks, air above them.
"""
import json
import struct
import zlib
from array import array
import sys

from . import blocks as B

CS = 16
H = 192                 # the height of the world in blocks (web/js/shapes.js WORLD_H: the same)
OLD_H = 128             # ... and what it was for generations 1 to 3: their generators never build above it
COL = H
VOL = CS * CS * H
_LITTLE = sys.byteorder == "little"


def idx(lx, y, lz):
    return ((lx << 4) | lz) * H + y


def client_tile(t, culture=None):
    """What the browser gets of a tile (chunk payloads and live edits alike), or None: the text of signs, graves,
    statues and books (a sign also with its people - culture(plot key), the lettering's style - and whether it is the
    lost age's glyphs), flowers' colour and genome, stations' and containers' kind, tier and owner, a Display Stand's
    settings and occupant."""
    ty = t.get("type")
    if ty in ("sign", "grave", "statue", "book"):
        out = {"type": ty, "text": (t.get("text") or "")[:240]}
        if ty == "sign":
            if t.get("glyphs"):
                out["glyphs"] = True
            cu = culture(t.get("plot")) if culture and t.get("plot") else None
            if cu:
                out["cu"] = cu
        return out
    if ty == "flower":
        return {"type": ty, "color": t.get("color"), "genome": t.get("genome")}
    if ty == "chest" and t.get("bin"):
        # a bin, a rail or a heap at an android recycler's: what is in it is what one sees (androids/works.py)
        return {"type": "abin", "k": t["bin"], "f": int(t.get("f") or 0), "l": [it["look"] for it in t.get("inv") or () if it and it.get("look")]}
    if ty in ("station", "chest", "container"):
        return {"type": ty, "station": t.get("station"), "tier": t.get("tier", 1), "owner": t.get("owner_name")}
    if ty == "display":
        # the NPC Display Stand (sim/display.py): its version, occupant and settings (cfg copied: tiles are replaced,
        # never edited, but a copy costs nothing here)
        return {"type": ty, "v": int(t.get("v") or 0), "occ": t.get("occ"), "name": t.get("name"),
                "since": t.get("since"), "cool": t.get("cool") or 0, "cfg": dict(t.get("cfg") or {})}
    if ty == "breeder":
        # the Breeder machine (sim/breeder.py): its version, who is in each slot, its settings (cfg copied, same rule)
        return {"type": ty, "v": int(t.get("v") or 0), "male": t.get("male"), "female": t.get("female"),
                "name": t.get("name"), "by": t.get("by"), "cfg": dict(t.get("cfg") or {})}
    if ty == "amount":
        # an android's machine (androids/machines.py): which, facing where, and whose head is in it
        return {"type": ty, "k": t.get("k"), "f": int(t.get("f") or 0), "occ": t.get("occ"), "look": t.get("look"), "name": t.get("name"),
                "on": bool(t.get("on", True))}
    if ty == "hdev":
        # a Hollow device (hollow/devices.py Devices.tile): exactly the tile the devices push in hdev_state, so a browser
        # that loads the chunk draws the device as it is (its state, occupants, power and looks), not empty
        return hdev_tile(t)
    return None


def hdev_tile(t):
    """A Hollow device's tile as browsers get it (chunk payloads, block edits, hdev_state): its own fields, copied one level
    down (a state's lists and dicts are the device record's; the HTTP thread must never see them change mid-copy)."""
    def cp(v):
        return list(v) if isinstance(v, list) else dict(v) if isinstance(v, dict) else v
    try:
        f = int(t.get("f") or 0)
        v = int(t.get("v") or 0)
        pw = float(t.get("pw", 1.0))
    except (TypeError, ValueError):
        f, v, pw = 0, 0, 1.0
    return {"type": "hdev", "kind": t.get("kind"), "dev": t.get("dev"), "v": v, "f": f, "occ": list(t.get("occ") or []),
            "pw": pw, "st": {k: cp(x) for k, x in dict(t.get("st") or {}).items()},
            "cfg": {k: cp(x) for k, x in dict(t.get("cfg") or {}).items()}}


class Chunk:
    __slots__ = ("cx", "cz", "ids", "meta", "tiles", "heightmap", "version", "dirty", "generated", "spawns", "structures",
                 "touched", "biomes", "marks", "sited", "kept")

    def __init__(self, cx, cz):
        self.cx = cx
        self.cz = cz
        self.ids = array("H", bytes(VOL * 2))
        self.meta = bytearray(VOL)
        self.tiles = {}
        self.heightmap = bytearray([255]) * (CS * CS)
        self.version = 0
        self.dirty = False       # changed since last save
        self.generated = False
        self.spawns = []         # creature spawn records produced by the generator (consumed once)
        self.structures = []     # structure ids overlapping this chunk (towns plots, wild structures)
        self.touched = False     # modified by players/NPCs (must be saved)
        self.biomes = None       # bytes(256): biome id per column, index (lx << 4) | lz (None until known)
        self.marks = None        # {building site: how far its crew had got} when this was made or saved (towns.mark_sites)
        self.sited = False       # ... and whether what they have built since has been laid into it (towns.apply_constructions)
        self.kept = None         # what its containers held when it was last on disk (held)

    # -- access ----------------------------------------------------------
    def get(self, lx, y, lz):
        if y < 0 or y >= H:
            return 0
        return self.ids[((lx << 4) | lz) * H + y]

    def get_meta(self, lx, y, lz):
        if y < 0 or y >= H:
            return 0
        return self.meta[((lx << 4) | lz) * H + y]

    def set(self, lx, y, lz, bid, meta=0):
        if y < 0 or y >= H:
            return False
        i = ((lx << 4) | lz) * H + y
        self.ids[i] = bid
        self.meta[i] = meta & 255
        if bid == 0:
            self.tiles.pop(i, None)
        c = (lx << 4) | lz
        hm = self.heightmap[c]
        if bid != 0:
            if hm == 255 or y > hm:
                self.heightmap[c] = y
        elif hm == y:
            self._recompute_column(lx, lz)
        self.version += 1
        self.dirty = True
        return True

    def _recompute_column(self, lx, lz):
        base = ((lx << 4) | lz) * H
        ids = self.ids
        for y in range(H - 1, -1, -1):
            if ids[base + y]:
                self.heightmap[(lx << 4) | lz] = y
                return
        self.heightmap[(lx << 4) | lz] = 255

    def recompute_heightmap(self):
        ids = self.ids
        hm = self.heightmap
        for c in range(CS * CS):
            base = c * H
            top = 255
            for y in range(H - 1, -1, -1):
                if ids[base + y]:
                    top = y
                    break
            hm[c] = top

    def fill_column(self, lx, lz, y0, y1, bid, meta=0):
        """Set blocks y0..y1 (inclusive) of one column (fast slice assignment)."""
        if y1 < y0:
            return
        y0 = max(0, y0)
        y1 = min(H - 1, y1)
        base = ((lx << 4) | lz) * H
        n = y1 - y0 + 1
        self.ids[base + y0:base + y1 + 1] = array("H", [bid]) * n
        self.meta[base + y0:base + y1 + 1] = bytes([meta]) * n

    def tile(self, lx, y, lz):
        return self.tiles.get(((lx << 4) | lz) * H + y)

    def set_tile(self, lx, y, lz, data):
        i = ((lx << 4) | lz) * H + y
        if data is None:
            self.tiles.pop(i, None)
        else:
            self.tiles[i] = data
        self.dirty = True

    def held(self):
        """What the containers of this chunk hold, as a number (None: there is none that has been opened).  Their slots are
        changed where they lie - a stack moved, a count - which nothing notices by itself: World.save compares."""
        L = [(i, t["inv"]) for i, t in list(self.tiles.items()) if t.get("inv")]
        if not L:
            return None
        L.sort(key=lambda q: q[0])
        return zlib.crc32(json.dumps(L, separators=(",", ":"), sort_keys=True, default=str).encode("utf-8"))

    # -- serialisation -----------------------------------------------------
    def _ids_bytes(self):
        if _LITTLE:
            return self.ids.tobytes()
        a = array("H", self.ids)
        a.byteswap()
        return a.tobytes()

    def to_client(self, culture=None):
        """Binary payload for the browser: magic, cx, cz, version, ids, meta, json tiles (client_tile; culture(plot key)
        names the people whose town a plot belongs to)."""
        tiles = {}
        for i, t in list(self.tiles.items()):          # (read from the HTTP thread: a copy, the game thread may add one)
            ct = client_tile(t, culture)
            if ct is not None:
                tiles[str(i)] = ct
        tj = json.dumps(tiles, separators=(",", ":")).encode("utf-8")
        head = struct.pack("<4siiII", b"SWC1", self.cx, self.cz, self.version & 0xffffffff, len(tj))
        out = head + self._ids_bytes() + bytes(self.meta) + tj
        if self.biomes is not None and len(self.biomes) == CS * CS:
            out += b"BIOM" + bytes(self.biomes)     # trailer: the climate of every column (older clients ignore it)
        return out

    def to_save(self):
        tiles = {str(i): t for i, t in self.tiles.items()}
        extra = {"tiles": tiles, "touched": self.touched}
        if self.marks:
            extra["marks"] = self.marks
        if self.biomes is not None:
            extra["bio"] = bytes(self.biomes).hex()
        tj = json.dumps(extra, separators=(",", ":")).encode("utf-8")
        raw = struct.pack("<4siiIH", b"SWS2", self.cx, self.cz, len(tj), H) + self._ids_bytes() + bytes(self.meta) + tj
        return zlib.compress(raw, 6)

    @classmethod
    def from_save(cls, data):
        raw = zlib.decompress(data)
        magic, cx, cz, tl = struct.unpack_from("<4siiI", raw, 0)
        off = struct.calcsize("<4siiI")
        if magic == b"SWS2":
            (sh,) = struct.unpack_from("<H", raw, off)       # the height it was saved with
            off += 2
        elif magic == b"SWS1":
            sh = OLD_H
        else:
            raise ValueError("bad chunk save")
        vol = CS * CS * sh
        c = cls(cx, cz)
        ids = array("H")
        ids.frombytes(raw[off:off + vol * 2])
        if not _LITTLE:
            ids.byteswap()
        off += vol * 2
        meta = bytearray(raw[off:off + vol])
        off += vol
        extra = json.loads(raw[off:off + tl].decode("utf-8"))
        tiles = {int(k): v for k, v in extra.get("tiles", {}).items()}
        for g in B.GONE:                                      # (pieces there are none of any more: air where one stood)
            if g in ids:
                for i, v in enumerate(ids):
                    if v == g:
                        ids[i] = meta[i] = 0
                        tiles.pop(i, None)
        if sh != H:
            # saved in a world of another height: every column's blocks at their own heights, air above
            n = min(sh, H)
            for col in range(CS * CS):
                c.ids[col * H:col * H + n] = ids[col * sh:col * sh + n]
                c.meta[col * H:col * H + n] = meta[col * sh:col * sh + n]
            c.tiles = {(i // sh) * H + i % sh: t for i, t in tiles.items() if i % sh < H}
        else:
            c.ids = ids
            c.meta = meta
            c.tiles = tiles
        c.touched = extra.get("touched", True)
        c.marks = extra.get("marks")
        c.kept = c.held()
        if extra.get("bio"):
            try:
                c.biomes = bytes.fromhex(extra["bio"])
            except ValueError:
                c.biomes = None
        c.generated = True
        c.recompute_heightmap()
        return c

    def to_worker(self):
        """Compact pickle-friendly tuple (used to move chunks between processes)."""
        return (self.cx, self.cz, self.ids.tobytes(), bytes(self.meta), self.tiles, self.spawns, self.structures,
                bytes(self.biomes) if self.biomes is not None else None)

    @classmethod
    def from_worker(cls, t):
        cx, cz, ib, mb, tiles, spawns, structures = t[:7]
        c = cls(cx, cz)
        c.biomes = t[7] if len(t) > 7 else None
        c.ids = array("H")
        c.ids.frombytes(ib)
        c.meta = bytearray(mb)
        c.tiles = tiles
        c.spawns = spawns
        c.structures = structures
        c.generated = True
        c.recompute_heightmap()
        return c
