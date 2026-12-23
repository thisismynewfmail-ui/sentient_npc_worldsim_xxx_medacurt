"""A stone routed out of hoard chest 4 while its chunk alone is away; taken from chest 0; chest 4's chunk loads and the
player takes there (a) in that very tick, before any logistics step, (b) a tick later."""
import os, sys
for d in (os.path.join(os.getcwd(), "tests"), os.getcwd()):
    sys.path.insert(0, d)
import test_hollow_logistics as T
from sentient.hollow import economy as ECO, logistics as L
from sentient.items import items as I
for wait in (0, 1):
    H, hive = T.rig(); T.Interact(H)
    v = [tuple(c) for c in hive["a"]["vaults"]]
    print("vault chunks", sorted({(c[0] >> 4, c[2] >> 4) for c in v}), "of chest 0", (v[0][0] >> 4, v[0][2] >> 4), "chest 4", (v[4][0] >> 4, v[4][2] >> 4))
    hive["eco"]["stock"].update(gems=4.0, geodes=0.0); hive["vault_q"] = [I.make("gem_diamond", 1)]
    T.hall(H, hive); H.s.tick_n = 10000; H.logi.step(.05)
    w = H.s.world; real = w.get; rt = w.get_tile; gone = {v[4]}
    w.get = lambda x, y, z: None if (x, y, z) in gone else real(x, y, z)
    w.get_tile = lambda x, y, z: None if (x, y, z) in gone else rt(x, y, z)
    L.hoard_route(hive, 5); T.tick(H); H.s.tick_n += 100; H.logi.step(.05)
    H.s.player.open = {"kind": "container", "pos": list(v[0])}
    a = T.take_all(T.tile_of(H, v[0]), "gem_diamond"); T.tick(H)
    gone.clear()
    if wait:
        T.tick(H)
    H.s.player.open = {"kind": "container", "pos": list(v[4])}
    b = T.take_all(T.tile_of(H, v[4]), "gem_diamond")
    with T.Alarms():
        T.tick(H)
    print("take %d tick(s) after the load: from chest 0 %d, from chest 4 %d; gems %.0f owed %s" % (wait, a, b, ECO.stock_of(hive, "gems"), L._st(hive)["owed"]))
