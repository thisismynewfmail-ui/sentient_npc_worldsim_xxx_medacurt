"""The Clot Spinneret in a real session: a founded factory hive, a woman of the world put in by the hive's own door, the
draw, the panel over the socket's own messages, the release sequence.  python3 -B world_scene.py <seed> [worktree]"""
import sys
W = sys.argv[2] if len(sys.argv) > 2 else "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-spinneret"
sys.path[:0] = [W, W + "/tests"]
import test_hollow_growth as G
from sentient.hollow import devices as D
from sentient.hollow import economy as ECO
from sentient.core import errors


def scene(X):
    H, h, s = X.H, X.h, X.s
    ds = [d for d in h["devices"].values() if d["kind"] == "spinneret"]
    print("spinnerets", [(d["id"], d.get("deck"), d.get("hall"), d["a"], d["f"], d["occ"]) for d in ds])
    G.check(ds, "the founded hive has a spinneret (%d)" % len(ds))
    if not ds:
        return
    dev = next((d for d in ds if not any(d["occ"])), ds[0])
    a = dev["a"]
    G.load_round(s, a[0], a[2], 1)
    if not any(dev["occ"]):
        who = [n for n in s.npcs.active.values() if n.alive and n.sex == "f" and 21 <= n.age < 45 and not n.d.get("ahold") and not getattr(n, "d", {}).get("hcaste")]
        print("women near", len(who))
        for n in who:
            r = H.devices.put(n, dev["id"], 0, by="scene")
            print("put", n.id, r)
            if any(dev["occ"]):
                break
    G.check(any(dev["occ"]), "a woman of this world stands in it")
    nid = dev["occ"][0]
    n = s.npcs.active.get(nid)
    print("her", nid, n is not None)
    for st in ("ichor",):
        print("stock", st, ECO.stock_of(h, st), "band", h.get("band"), "power", (h.get("eco") or {}).get("sat"))
    b0 = n.body.blood if n else None
    p = s.player
    p.pos = [a[0] + 0.5, a[1] + 0.1, a[2] + 0.5 - 2 * (1 if dev["f"] == 0 else -1)] if hasattr(p, "pos") else p.pos
    seen = set()
    for i in range(90):
        s.clock.t += 1.0
        G.ticks(s, 1)
        H.devices.work(h, 1.0, s.clock.t)
        if n is not None and n.d.get("ahold"):
            seen.add((n.d["ahold"].get("m")))
    k = D.KINDS["spinneret"]
    print("st", dev["st"], "place", dev["proc"]["s"], "med", (n.d.get("med") if n else None))
    print("modes", seen, "text", k.body_text(n, s.clock.t) if n else None)
    G.check(n is None or dev["proc"]["s"][0]["spun_ml"] > 0 or dev["occ"][0] is None, "it draws on her (%s ml spun)" % dev["proc"]["s"][0]["spun_ml"])
    G.check(dev["st"].get("clue"), "the glyphs' order is on the tile")
    if n is not None and dev["occ"][0] == nid:
        lent = dev["proc"]["s"][0]["circuit_ml"]
        was = n.body.blood
        H.devices.release(n, "freed")
        G.check(dev["occ"][0] is None and n.body.blood >= was + min(lent, n.body.blood_max - was) - 1, "out, and the %.0f ml with her (%.0f -> %.0f of %.0f, came with %.0f)" % (lent, was, n.body.blood, n.body.blood_max, b0))
    G.check(not errors.counts(), "no error %s" % (errors.counts(),))


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    G.WORLD = [("spinneret", scene)]
    G.world(int(sys.argv[1]))
    print("bad:", getattr(G, "FAILED", None) or getattr(G, "FAILS", None))
