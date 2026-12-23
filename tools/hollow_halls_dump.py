"""A v2 hive as a browser gets it, without a game server: what tools/hollow_halls_gallery.mjs draws the halls from.

    PYTHONDONTWRITEBYTECODE=1 python3 -B tools/hollow_halls_dump.py --size medium --doctrine harvest --seed 1234 --out <dir>
        [--rot 0..3] [--at x,y,z] [--root <checkout>]

Builds the hive with the real generator (hive_gen2.build_hive2), lays it into plain land (grass, dirt, stone) with the real
stamp (stamp.compile_hive2, stamp.apply) and writes into <dir>, made whole and then renamed into place (two runs at once
never see half a dump):

    meta.json       {size, doctrine, seed, plan: the plan message (HollowManager.plan_msg), hive: {id, name, x, y, z, rot,
                    bounds}, devices: [{id, kind, deck, hall, a: [x, y, z], f}], settings: {graphics, controls: {fov}},
                    chunks: [[cx, cz, offset, bytes]], secs}
    chunks.bin      the chunk payloads one after another (Chunk.to_client: exactly what GET /chunk answers)
    registry.json   {blocks, stations, items, clothes} as GET /api/registry gives them
--root: the checkout whose generator, stamp and registry are used (default: the one this file is in).

Only the devices of the kinds the game has (devices.KINDS) stand in the halls, as in a hive founded today: every other
placement is an empty bay.  A path inside a repository is refused (exit 2): tool output never goes into one.
"""
import argparse
import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True

SIZES = ("small", "medium", "large")
DOCTRINES = ("harvest", "labor", "archive", "transport", "choir")
AT = (4096, 64, 4096)            # (where the hive stands: far from 0 as a real one is, its deepest floor well above 0)
MARGIN = 2                       # chunks of plain land round the chunks the hive writes (their neighbours: the mesher's light)


def repository_of(path):
    """The git working tree `path` is (or would be) inside, or None."""
    d = os.path.realpath(os.path.abspath(path))
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


class _Session:
    """What HollowManager.plan_msg reads of the manager: the plans it keeps and its growth progress."""

    def __init__(self, plans):
        from sentient.hollow.manager import HollowManager
        self.plans = plans
        self._growth_progress = HollowManager._growth_progress


def hive_record(plan, seed, doctrine, size, at=AT, rot=0, hid="h1"):
    """The part of a founded hive's record the stamp and the plan message read (manager._new_record, _make_record): its
    place, its bounds and its devices, by id."""
    from sentient.hollow import stamp as ST
    from sentient.hollow.devices import KINDS
    hive = {"id": hid, "name": "the drawn hive", "gen": 2, "seed": seed, "doctrine": doctrine, "size": size, "x": at[0], "y": at[1],
            "z": at[2], "rot": rot & 3, "devices": {}, "grown": [], "dead": False}
    to_world, r = ST.transform(hive, plan)
    ex = plan["extent"]
    pts = [to_world(x, 0, z) for x, z in ((ex[0], ex[1]), (ex[2], ex[3]), (ex[0], ex[3]), (ex[2], ex[1]))]
    hive["bounds"] = [min(p[0] for p in pts), min(p[2] for p in pts), max(p[0] for p in pts), max(p[2] for p in pts)]
    hive["extent"] = list(hive["bounds"])
    for spec in plan.get("devices") or ():
        k = spec.get("kind")
        if k in ("stand", "pen") or k not in KINDS:
            continue
        hive["devices"]["%s:%s" % (hid, spec["id"])] = {
            "id": "%s:%s" % (hid, spec["id"]), "kind": k, "deck": spec.get("deck"), "hall": spec.get("hall") or spec.get("room"),
            "a": list(to_world(*spec["a"])), "f": (int(spec["f"]) + r) & 3}
    return hive


def plan_message(plan, hive):
    from sentient.hollow.manager import HollowManager
    return HollowManager.plan_msg(_Session({hive["id"]: plan}), hive)


def chunks_of(plan, hive, margin=MARGIN):
    """The hive's chunks in plain land, `margin` chunks of land round them: [Chunk]."""
    from array import array

    from sentient.hollow import stamp as ST
    from sentient.world import blocks as B
    from sentient.world.chunk import CS, H, Chunk
    y = int(hive["y"])
    col_ids = array("H", [B.bid("stone")]) * H
    for yy in range(H):
        if yy > y:
            col_ids[yy] = 0
        elif yy == y:
            col_ids[yy] = B.bid("grass")
        elif yy >= y - 3:
            col_ids[yy] = B.bid("dirt")
    land = col_ids * (CS * CS)
    writes = ST.compile_hive2(hive, plan)
    x0, x1 = min(k[0] for k in writes) - margin, max(k[0] for k in writes) + margin
    z0, z1 = min(k[1] for k in writes) - margin, max(k[1] for k in writes) + margin
    out = []
    for cx in range(x0, x1 + 1):
        for cz in range(z0, z1 + 1):
            c = Chunk(cx, cz)
            c.ids[:] = land
            e = writes.get((cx, cz))
            if e is not None:
                ST.apply(c, e)
            out.append(c)
    return out


def settings():
    """The game's own settings that shape the picture: a new player's graphics and field of view."""
    from sentient.app import DEFAULT_SETTINGS as D
    return {"graphics": dict(D["graphics"]), "controls": {"fov": D["controls"]["fov"]}}


def registry():
    from sentient.items import clothing as C
    from sentient.items import items as I
    from sentient.world import blocks as B
    stations = [{"key": k, "label": lab, "prof": prof, "store": store, "color": "#%02x%02x%02x" % tuple(col), "motif": motif}
                for (k, lab, prof, store, col, motif) in B.STATION_DEFS]
    return {"blocks": B.client_registry(), "stations": stations, "items": I.client_registry(), "clothes": C.client_templates()}


def dump(out, size, doctrine, seed, at=AT, rot=0, plan=None):
    from sentient.hollow import hive_gen2 as G2
    t0 = time.time()
    plan = plan or G2.build_hive2(seed, doctrine, size)
    t1 = time.time()
    hive = hive_record(plan, seed, doctrine, size, at, rot)
    chunks = chunks_of(plan, hive)
    tmp = "%s.tmp%d" % (out.rstrip("/\\"), os.getpid())
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    index, off = [], 0
    with open(os.path.join(tmp, "chunks.bin"), "wb") as f:
        for c in chunks:
            b = c.to_client()
            f.write(b)
            index.append([c.cx, c.cz, off, len(b)])
            off += len(b)
    with open(os.path.join(tmp, "registry.json"), "w") as f:
        json.dump(registry(), f, separators=(",", ":"))
    meta = {"size": size, "doctrine": doctrine, "seed": seed, "plan": plan_message(plan, hive),
            "hive": {k: hive[k] for k in ("id", "name", "x", "y", "z", "rot", "bounds")},
            "devices": list(hive["devices"].values()), "settings": settings(), "chunks": index,
            "secs": {"plan": round(t1 - t0, 2), "all": round(time.time() - t0, 2)}}
    with open(os.path.join(tmp, "meta.json"), "w") as f:
        json.dump(meta, f, separators=(",", ":"))
    if os.path.isdir(out):
        shutil.rmtree(out, ignore_errors=True)
    try:
        os.rename(tmp, out)
    except OSError:                                  # (another run put the same dump there first: its files are the same)
        shutil.rmtree(tmp, ignore_errors=True)
        if not os.path.exists(os.path.join(out, "meta.json")):
            raise
    return meta


def main(argv=None):
    p = argparse.ArgumentParser(description="A v2 hive's chunks, plan message and registry, for the hall sheet tool.")
    p.add_argument("--size", default="medium", choices=SIZES)
    p.add_argument("--doctrine", default="harvest", choices=DOCTRINES)
    p.add_argument("--seed", type=int, default=1234)
    p.add_argument("--rot", type=int, default=0)
    p.add_argument("--at", default=",".join(map(str, AT)))
    p.add_argument("--root", default=ROOT)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    sys.path.insert(0, os.path.abspath(a.root))
    repo = repository_of(a.out)
    if repo is not None:
        print("hollow_halls_dump: refused - %s is inside a repository (%s); give a path outside it" % (a.out, repo), file=sys.stderr)
        return 2
    at = tuple(int(v) for v in a.at.split(","))
    m = dump(os.path.abspath(a.out), a.size, a.doctrine, a.seed, at, a.rot)
    print("dump: %s %s %d - %d chunks, %d halls, %d devices, plan %.1f s, all %.1f s -> %s" % (
        a.size, a.doctrine, a.seed, len(m["chunks"]), len(m["plan"]["halls"]), len(m["devices"]), m["secs"]["plan"], m["secs"]["all"], a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
