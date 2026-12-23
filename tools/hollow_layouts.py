"""Every layout the hive generator gives a machine, and the place it stands in.

Where a device's places are, which cells are its own and what is round them the generator decides (sentient/hollow/
hive_gen2.py, the tables under hive2/): the Spark Gallery climbs 13 m round a column, the Censer hangs from vaults of two
heights, an alcove kind stands in a niche two cells deep.  A model or a picture made from a kind's default seats shows a
machine no hive has.  This tool takes every distinct layout of every kind out of the fifteen hives there are to build (three
sizes, five doctrines: the seed changes none), turned to facing 0 about its anchor, with the cells round it in the place it
stands in most often, into tools/hollow_layouts.json.  tools/hollow_layouts.mjs draws them (the galleries call it);
tests/test_hollow_layouts.py holds the file to the generator.

  python3 -B tools/hollow_layouts.py --check            is the file what the generator gives?  (exit 1 and the differences)
  python3 -B tools/hollow_layouts.py --write            make it again (about half a minute)
  python3 -B tools/hollow_layouts.py --show consoler    a kind's layouts in words and, floor by floor, the cells round them,
                                                        in the frame its model, seats and service points are written in
  python3 -B tools/hollow_layouts.py --stage consoler   the pictures' data (JSON): each layout as a real device record
                                                        (Devices.make with the kind's own code), a woman in every place

A layout: name; n (how many devices in the fifteen hives have it), as (of those: built with the hive, a growth slot's own
spec, a growth shell's), sizes, halls, decks; spec (the generator's, facing 0, the anchor at 0, 0, 0: the frame its model,
seats and service points are written in, -z the way it faces); box and cells (the blocks round it where it stands most
often: run lengths over the file's legend, y fastest, then z, then x); other (cells free there that are not in another
place with the same layout); clear (the least and the most free height over its stand); light (what the hive's own lamps
give its stand, 0 to 15).
"""
import collections
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True

FILE = os.path.join(ROOT, "tools", "hollow_layouts.json")
SEED = 1234
MARGIN = 2                  # cells round a layout's own on each side
UP = 15                     # at most this far up for its ceiling
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
AIR, NEIGHBOUR = "air", "neighbour"          # (a neighbour: another machine's cell, or a tank's)
PLACE_KEYS = ("room", "hall", "deck")        # where a device is, not how it is laid out


# ------------------------------------------------------------------------------------------------- turning
def turn(dx, dz, n):
    """A cell's offset after n turns of the anchor's facing (f + n)."""
    for _ in range(n & 3):
        dx, dz = -dz, dx
    return dx, dz


def turned(spec, n, at=(0, 0, 0)):
    """A generator's spec turned n facings about its anchor and moved there: the same fields, as Devices.make moves them."""
    from sentient.hollow import devices as D
    from sentient.hollow.stamp import world_meta
    from sentient.world import blocks as B
    a = spec["a"]

    def tw(x, y, z):
        dx, dz = turn(x - a[0], z - a[2], n)
        return at[0] + dx, at[1] + y - a[1], at[2] + dz
    out = {k: v for k, v in spec.items() if k not in ("id", "parts", "grown", "door", "inside", "surface")}
    out["f"] = (int(spec["f"]) + n) & 3
    out["a"] = list(at)
    if spec.get("stand"):
        out["stand"] = list(tw(*spec["stand"]))
    moved = {"f": out["f"]}
    D.Devices._spec_v2(moved, spec, tw, n & 3)
    for k, v in moved.items():
        out[k] = v
    parts = []
    for x, y, z, name, meta in spec["parts"]:
        bid = B.BY_NAME[name]["id"] if name in B.BY_NAME else 0
        parts.append(list(tw(x, y, z)) + [name, world_meta(bid, int(meta), n & 3) if bid else 0])
    out["parts"] = parts
    return out


# ------------------------------------------------------------------------------------------------- the hives
def hives(seed=SEED):
    """(size, doctrine, plan) of every hive there is to build."""
    from sentient.hollow import DOCTRINES
    from sentient.hollow import hive_gen2 as G
    for size in G.SIZES:
        for doc in DOCTRINES:
            yield size, doc, G.build_hive2(seed, doc, size)


def placements(plan):
    """(spec, how) of every device a plan builds or may grow: 'built' with the hive, a 'slot' with a spec of its own, a
    'shell' any of its kinds may take."""
    from sentient.hollow import hive_gen2 as G
    out = [(d, "built") for d in plan["devices"] if d.get("parts")]
    for al in plan["alcoves"]:
        if al["spec"]:
            out.append((al["spec"], "slot"))
        else:
            out += [(G.grown_spec(al, k), "shell") for k in al["kinds"]]
    return out


class Place:
    """The cells round a device in its hive, every machine and tank in place: names of blocks, in the device's own frame."""

    def __init__(self, plan):
        from sentient.hollow import hive_gen2 as G
        from sentient.hollow.hive2 import walk
        from sentient.world import blocks as B
        self.B = B
        self.over = G.overlay(dict(plan), standins=True, tanks=True)
        self.W = walk.World(plan["grid"], plan["columns"], plan["y_max"], overlay=self.over)

    def cell(self, spec, c, mine):
        """(name, meta) of the cell at offset c from the spec's anchor, the spec turned to facing 0."""
        from sentient.hollow.stamp import world_meta
        if c in mine:
            return AIR, 0
        dx, dz = turn(c[0], c[2], spec["f"])
        w = (spec["a"][0] + dx, spec["a"][1] + c[1], spec["a"][2] + dz)
        bid, meta = self.W.cell(*w)
        if w in self.over and self.B.BLOCKS[bid]["furniture"] == "hdev":
            return NEIGHBOUR, 0
        if bid <= 0:
            return AIR, 0
        return self.B.BLOCKS[bid]["name"], world_meta(bid, int(meta), (4 - spec["f"]) & 3)

    def solid(self, name):
        return name == NEIGHBOUR or (name != AIR and bool(self.B.BY_NAME[name]["solid"]))


def own_box(spec):
    """The smallest box round what is the device's own, its stand and its places (a spec at facing 0, anchor 0, 0, 0)."""
    pts = [(0, 0, 0)] + [tuple(p[:3]) for p in spec["parts"]] + [tuple(c[:3]) for c in spec.get("sc") or ()]
    if spec.get("stand"):
        pts.append(tuple(spec["stand"]))
    if spec.get("fp"):
        pts += [tuple(spec["fp"][:3]), tuple(spec["fp"][3:])]
    return [int(min(p[i] for p in pts)) for i in range(3)], [int(max(p[i] for p in pts)) for i in range(3)]


def clear_over(P, spec, base, mine):
    """The free height over a cell (UP at most)."""
    for y in range(base[1], base[1] + UP + 1):
        if P.solid(P.cell(spec, (base[0], y, base[2]), mine)[0]):
            return y - base[1]
    return UP


def light_at(P, spec, c, mine):
    """The light the hive's own lamps and its other machines give a cell, as the browser's mesher floods it (one less a
    step, through what is not opaque); the machine's own is left out."""
    def world(o):
        dx, dz = turn(o[0], o[2], spec["f"])
        return spec["a"][0] + dx, spec["a"][1] + o[1], spec["a"][2] + dz
    own, blocks, cell = {world(m) for m in mine}, P.B.BLOCKS, P.W.cell
    front, seen, best = [world(c)], {world(c)}, 0
    for d in range(15):
        if best >= 15 - d:
            break
        nxt = []
        for x, y, z in front:
            b = blocks[max(0, cell(x, y, z)[0])] if (x, y, z) not in own else blocks[0]
            if b["light"] - d > best:
                best = b["light"] - d
            if b["opaque"] and d:
                continue
            for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                if q not in seen:
                    seen.add(q)
                    nxt.append(q)
        front = nxt
    return best


# ------------------------------------------------------------------------------------------------- the layouts
def collect(seed=SEED):
    """{kind: [layout]} of every hive, and the legend of the blocks' names."""
    found = {}
    for size, doc, plan in hives(seed):
        P = Place(plan)
        for spec, how in placements(plan):
            t = turned(spec, (4 - spec["f"]) & 3)
            geo = {k: v for k, v in t.items() if k not in PLACE_KEYS}
            key = json.dumps(geo, sort_keys=True)
            e = found.setdefault(spec["kind"], {}).setdefault(key, {
                "spec": geo, "n": 0, "as": collections.Counter(), "sizes": [], "halls": collections.Counter(), "decks": set(), "places": {}, "clear": []})
            e["n"] += 1
            e["as"][how] += 1
            if size not in e["sizes"]:
                e["sizes"].append(size)
            e["halls"][spec.get("hall") or spec.get("room") or "?"] += 1
            e["decks"].add(int(spec.get("deck", 0)))
            mine = {tuple(p[:3]) for p in geo["parts"]}
            lo, hi = own_box(geo)
            near = tuple(P.cell(spec, (x, y, z), mine)[0] for x in range(lo[0] - 1, hi[0] + 2) for z in range(lo[2] - 1, hi[2] + 2)
                         for y in range(lo[1] - 1, max(hi[1], lo[1] + 3) + 1))
            solid = tuple(P.solid(n) for n in near)
            e["clear"].append(clear_over(P, spec, geo.get("stand") or (0, 0, 0), mine))
            pl = e["places"].setdefault(solid, [0, None])
            pl[0] += 1
            if pl[1] is None:                                    # (the first place of its sort stands for all of them)
                top = max(hi[1], lo[1] + 3)
                for c in ((0, max(hi[1], 0), 0), tuple(geo.get("stand") or (0, 0, 0))):
                    top = max(top, c[1] + clear_over(P, spec, c, mine))
                top = min(top, lo[1] + UP + 1)
                b = [lo[0] - MARGIN, lo[1] - 1, lo[2] - MARGIN, hi[0] + MARGIN, top, hi[2] + MARGIN]
                pl[1] = (b, [P.cell(spec, (x, y, z), mine) for x in range(b[0], b[3] + 1) for z in range(b[2], b[5] + 1) for y in range(b[1], b[4] + 1)], lo, hi,
                         light_at(P, spec, tuple(geo.get("stand") or (0, 0, 0)), mine))
    names = collections.Counter()
    for by in found.values():
        for e in by.values():
            for name, _m in e["places"][max(e["places"], key=lambda s: e["places"][s][0])][1][1]:
                names[name] += 1
    legend = [AIR, NEIGHBOUR] + sorted(n for n in names if n not in (AIR, NEIGHBOUR))
    kinds = {}
    for kind in sorted(found):
        out = []
        for key, e in found[kind].items():
            best = max(e["places"], key=lambda s: e["places"][s][0])           # (the first of the most common)
            b, cells, lo, hi, light = e["places"][best][1]
            cols = [(x, y, z) for x in range(lo[0] - 1, hi[0] + 2) for z in range(lo[2] - 1, hi[2] + 2) for y in range(lo[1] - 1, max(hi[1], lo[1] + 3) + 1)]
            other = sorted({c for s in e["places"] for i, c in enumerate(cols) if s[i] and not best[i]})
            out.append({"name": "", "n": e["n"], "as": dict(sorted(e["as"].items())), "sizes": e["sizes"], "halls": sorted(e["halls"]), "decks": sorted(e["decks"]),
                        "clear": [min(e["clear"]), max(e["clear"])], "light": light, "spec": e["spec"], "box": b, "cells": pack(cells, legend), "other": [list(c) for c in other]})
        out.sort(key=lambda r: (-r["n"], json.dumps(r["spec"], sort_keys=True)))
        _names(out)
        kinds[kind] = out
    return {"legend": legend, "kinds": kinds}


def halls_said(halls, most=99):
    """Halls in words: rooms that differ by a number (the ring's niches) as one."""
    out = []
    for h in halls:
        g = re.sub(r"_\d{2,}$", "_*", h)
        if g not in out:
            out.append(g)
    return ", ".join(out[:most]) + (" and %d more" % (len(out) - most) if len(out) > most else "")


def _names(rows):
    """Each layout of a kind named by what tells it from the others."""
    for r in rows:
        s, said = r["spec"], []
        if s.get("station"):
            said.append(str(s["station"]))
        if s.get("var") not in (None, "") and s["var"] != s.get("station"):
            said.append(("part %s" if isinstance(s["var"], int) else "%s") % s["var"])
        if s.get("tier") is not None:
            said.append("tier %s" % s["tier"])
        if s.get("wall"):
            said.append("%s wall" % s["wall"])
        if set(r["as"]) == {"shell"}:
            said.append("a niche's shell" if (s.get("stand") or [0, 0, 0])[0] == 0 else "a ring's shell")
        elif r["halls"] != said:
            said.append(halls_said(r["halls"], 2))
        r["name"] = "; ".join(said)
    seen = collections.Counter(r["name"] for r in rows)
    for name, n in seen.items():
        for i, r in enumerate([r for r in rows if r["name"] == name] if n > 1 else []):
            r["name"] += " (%d of %d)" % (i + 1, n)


def pack(cells, legend):
    """Run lengths: [count]letter[:meta,] - a letter the legend's name."""
    at = {n: LETTERS[i] for i, n in enumerate(legend)}
    out, last, n = [], None, 0
    for c in list(cells) + [None]:
        if c == last:
            n += 1
            continue
        if last is not None:
            out.append((str(n) if n > 1 else "") + at[last[0]] + (":%x," % last[1] if last[1] else ""))
        last, n = c, 1
    return "".join(out)


def unpack(s, legend):
    out = []
    for n, letter, meta in re.findall(r"(\d*)([A-Za-z])(?::([0-9a-f]+),)?", s):
        out += [(legend[LETTERS.index(letter)], int(meta, 16) if meta else 0)] * (int(n) if n else 1)
    return out


def cells_of(rec, legend):
    """{(dx, dy, dz): (name, meta)} of a layout's box, all of it."""
    b, L = rec["box"], unpack(rec["cells"], legend)
    pts = [(x, y, z) for x in range(b[0], b[3] + 1) for z in range(b[2], b[5] + 1) for y in range(b[1], b[4] + 1)]
    if len(pts) != len(L):
        raise ValueError("a layout's cells do not fill its box (%d of %d)" % (len(L), len(pts)))
    return dict(zip(pts, L))


def load():
    with open(FILE, encoding="utf-8") as f:
        return json.load(f)


def dump(data):
    """The file's text: one line a layout."""
    L = ["{", ' "legend": %s,' % json.dumps(data["legend"]), ' "kinds": {']
    for i, (k, rows) in enumerate(data["kinds"].items()):
        L.append('  %s: [' % json.dumps(k))
        L += ["   %s%s" % (json.dumps(r, separators=(",", ":")), "," if j < len(rows) - 1 else "") for j, r in enumerate(rows)]
        L.append("  ]" + ("," if i < len(data["kinds"]) - 1 else ""))
    return "\n".join(L + [" }", "}", ""])


def differences(old, new):
    """What of a file is not what the generator gives, in words."""
    out = []
    if old.get("legend") != new["legend"]:
        out.append("the legend of blocks")
    for k in sorted(set(old.get("kinds") or {}) | set(new["kinds"])):
        a, b = (old.get("kinds") or {}).get(k), new["kinds"].get(k)
        if a is None or b is None:
            out.append("%s: %s" % (k, "not in the file" if a is None else "no longer built"))
        elif a != b:
            na, nb = [r["name"] for r in a], [r["name"] for r in b]
            what = [f for f in ("n", "spec", "cells", "box", "other", "clear", "light", "halls", "as") if [r.get(f) for r in a] != [r.get(f) for r in b]] if na == nb else ["layouts %s, now %s" % (na, nb)]
            out.append("%s: %s" % (k, ", ".join(what)))
    return out


# ------------------------------------------------------------------------------------------------- the pictures' data
def stage(kinds, facing=None):
    """What the pictures are made from: the registry as the browsers get it and, a row a layout, a device of its own in a hive
    of the layout's size - Devices.make with the kind's own code on this tree -, a woman held in every place where that
    code holds her, its tile as the browsers get it, the blocks round it: all of it turned to the layout's facing, the
    anchor at 0, 0, 0. facing: that one for all; None: 1, 2, 3, 1 ... (a model that follows its layout at one facing only is
    seen at once)."""
    tests = os.path.join(ROOT, "tests")
    if tests not in sys.path:
        sys.path.insert(0, tests)
    import hollowstand as HS
    from sentient.hollow import devices as D
    from sentient.hollow.stamp import world_meta
    from sentient.items import clothing as C
    from sentient.items import items as I
    from sentient.world import blocks as B
    data = load()
    H = HS.stand_h()
    hive = HS.v1_hive(H)
    out, seq = [], 0
    for kind in kinds:
        for i, rec in enumerate(data["kinds"].get(kind) or ()):
            f = int(facing) & 3 if facing is not None else 1 + i % 3
            r = {"kind": kind, "i": i, "of": len(data["kinds"][kind]), "name": rec["name"], "n": rec["n"], "f": f, "clear": rec["clear"], "light": rec["light"],
                 "halls": halls_said(rec["halls"]), "sizes": rec["sizes"], "people": []}
            try:
                hive["size"] = rec["sizes"][0]
                spec = dict(rec["spec"], deck=rec["decks"][0], hall=rec["halls"][0], room=rec["halls"][0], id="%s:%d" % (kind, i))
                at = (16 + 64 * seq, 40, 16)
                seq += 1
                dev = H.devices.make(hive, dict(turned(dict(spec, parts=rec["spec"]["parts"]), f, at), id=spec["id"]), lambda x, y, z: (x, y, z), 0)
                hive["devices"][dev["id"]] = dev
                H.devices.index_hive(hive)
                held = [HS.woman(H, "w_%s_%d_%d" % (kind, i, s), seed=100 + 17 * seq + s, age=24.0 + (seq + s) % 18) for s in range(int(dev["slots"]))] if kind in D.KINDS else []
                for s, w in enumerate(held):
                    HS.hold_in(H, hive, dev, w, s)
                    H.devices._look_slot(dev, s, D.look_of(w))      # (as put() leaves it: the crowd's figure of her)
                r["tile"] = H.devices.state(hive, dev)
                for s, w in enumerate(held):
                    p = dev["body"][s]
                    r["people"].append({"id": w.id, "s": s, "p": [round(p[0] - at[0], 3), round(p[1] - at[1], 3), round(p[2] - at[2], 3)], "yaw": p[3],
                                        "hold": {k: v for k, v in H.devices.snap(w).items() if k != "at"}, "app": w.appearance(), "name": w.d["first"]})
            except Exception as e:                                  # (a kind whose code fails: said in its picture)
                r["error"] = "%s: %s" % (type(e).__name__, e)
            t = turned(dict(rec["spec"], room=None, hall=None), f)
            r["parts"], r["stand"], r["fp"] = t["parts"], t.get("stand"), t.get("fp")
            b, cells = rec["box"], []
            for (x, y, z), (name, meta) in cells_of(rec, data["legend"]).items():
                if name == AIR:
                    continue
                dx, dz = turn(x, z, f)
                bid = B.BY_NAME[name]["id"] if name in B.BY_NAME else 0
                cells.append([dx, y, dz, name, world_meta(bid, meta, f) if bid else 0])
            r["cells"] = cells
            c0, c1 = turn(b[0], b[2], f), turn(b[3], b[5], f)
            r["box"] = [min(c0[0], c1[0]), b[1], min(c0[1], c1[1]), max(c0[0], c1[0]), b[4], max(c0[1], c1[1])]
            r["other"] = [[turn(c[0], c[2], f)[0], c[1], turn(c[0], c[2], f)[1]] for c in rec["other"]]
            out.append(r)
    return {"blocks": B.client_registry(), "stations": [{"key": k, "label": lab, "prof": prof, "store": store, "color": "#%02x%02x%02x" % tuple(col), "motif": motif}
                                                        for (k, lab, prof, store, col, motif) in B.STATION_DEFS],
            "items": I.client_registry(), "clothes": C.client_templates(), "layouts": out}


# ------------------------------------------------------------------------------------------------- in words
def show(kind):
    data = load()
    rows = data["kinds"].get(kind)
    if not rows:
        print("%s: no hive builds or grows it (kinds: %s)" % (kind, ", ".join(data["kinds"])))
        return 1
    from sentient.world import blocks as B
    print("%s: %d layout%s. The machine faces north (-z, up the page); x to the right, z down; the anchor's floor is y 0." % (kind, len(rows), "" if len(rows) == 1 else "s"))
    print("  A its anchor  o its further cells  S where its keeper stands  # a full block  + a lower or thinner one  d another machine  ? free here, not in every such place\n")
    for i, r in enumerate(rows):
        s = r["spec"]
        print("%d. %s: %d in the fifteen hives (%s; %s); halls %s; free height over its stand %s m; the hive's light there %d of 15" % (
            i + 1, r["name"], r["n"], ", ".join("%d %s" % (n, how) for how, n in r["as"].items()), ", ".join(r["sizes"]), halls_said(r["halls"]),
            r["clear"][0] if r["clear"][0] == r["clear"][1] else "%d to %d" % tuple(r["clear"]), r["light"]))
        print("   " + json.dumps({k: v for k, v in s.items() if k not in ("kind", "a", "f", "parts")}))
        parts = collections.OrderedDict()
        for x, y, z, name, meta in s["parts"]:
            parts.setdefault(name, []).append([x, y, z])
        print("   its blocks: " + "; ".join("%s %s" % (n, " ".join("%d,%d,%d" % tuple(c) for c in v[:12]) + (" ... (%d)" % len(v) if len(v) > 12 else "")) for n, v in parts.items()))
        cells, b = cells_of(r, data["legend"]), r["box"]
        mine = {tuple(p[:3]) for p in s["parts"]}
        other = {tuple(c) for c in r["other"]}
        planes = []
        for y in range(b[1], b[4] + 1):
            rowsz = []
            for z in range(b[2], b[5] + 1):
                line = ""
                for x in range(b[0], b[3] + 1):
                    c = (x, y, z)
                    n = cells[c][0]
                    ch = "A" if c == (0, 0, 0) else "o" if c in mine else "S" if list(c) == (s.get("stand") or []) else "?" if c in other else "." if n == AIR else "d" if n == NEIGHBOUR else \
                        "#" if B.BY_NAME[n]["opaque"] else "+"
                    line += ch
                rowsz.append(line)
            planes.append((y, rowsz))
        w = max(6, b[3] - b[0] + 1)
        per = max(1, 150 // (w + 2))
        for k in range(0, len(planes), per):
            some = planes[k:k + per]
            print("   " + "  ".join(("y %d" % y).ljust(w) for y, _ in some))
            for j in range(len(some[0][1])):
                print("   " + "  ".join(rz[j].ljust(w) for _, rz in some))
            print()
        print("   (x %d to %d, z %d to %d)\n" % (b[0], b[3], b[2], b[5]))
    return 0


def main(argv):
    if "--write" in argv or "--check" in argv:
        new = collect()
        if "--write" in argv:
            with open(FILE, "w", encoding="utf-8", newline="\n") as f:
                f.write(dump(new))
            print("%s: %d kinds, %d layouts" % (FILE, len(new["kinds"]), sum(len(v) for v in new["kinds"].values())))
            return 0
        diff = differences(load() if os.path.exists(FILE) else {}, json.loads(json.dumps(new)))
        print("\n".join(diff) if diff else "the file is what the generator gives (%d layouts)" % sum(len(v) for v in new["kinds"].values()))
        return 1 if diff else 0
    if "--show" in argv:
        names = argv[argv.index("--show") + 1:argv.index("--show") + 2]
        return max([show(k) for n in names for k in n.split(",")] or [2])
    if "--stage" in argv:
        ks = argv[argv.index("--stage") + 1].split(",")
        facing = argv[argv.index("--facing") + 1] if "--facing" in argv else None
        print(json.dumps(stage(ks, facing)))
        return 0
    print(__doc__)
    return 0 if "--help" in argv or "-h" in argv else 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except BrokenPipeError:                      # (its reader had seen enough)
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
