"""Probe D3/F1(2): where dark_moves puts a dark deck's women.  _ward_kinds() lists the recovery kinds first, so a
healthy woman taken out of a stasis berth on the dark deck is put into a Hush Cradle (hush +0.04 a gh) before any free
berth - the twin harness sees the hush the move adds."""
import os, sys
WT = os.getcwd()
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
import hivetwin as TW
import test_hollow_economy as T
from sentient.hollow import economy as ECO, kindspec as KS
print("_ward_kinds() =", ECO._ward_kinds(), " recovery_for =", KS.recovery_for(None, 2), " store_kinds =", KS.store_kinds(2))
T.register_standins()
try:
    H, hive, d = T.hive_with([("sx_gen", 3, 0), ("berth", 1, 2), ("cradle", 2, 0), ("cradle", 2, 0), ("berth", 2, 0),
                              ("berth", 2, 0)], lumen=40)
    for i in range(3):
        H.s.clock.t += 2.0; ECO.settle(H, hive, 2.0, H.now())
    who = [o for o in d[1]["occ"] if o]
    print("in the deck-1 berth (stasis):", who, "hush", [H.s.npcs.index[n]["med"].get("hush") for n in who])

    def dark(H_, hive_):
        hive_["eco"]["power"]["bank"][0] = 0.04         # deck 1 goes dark (a power sabotage's end state)
    worse, ta, tb = TW.check(H, hive["id"], dark, 3 * TW.GAME_HOUR, dt=10.0, seed=3)
    for nid in who:
        print("  %s: base in %s hush %.3f | lever in %s hush %.3f" % (
            nid, ta["end"]["people"][nid]["in"], ta["end"]["people"][nid]["hush"],
            tb["end"]["people"][nid]["in"], tb["end"]["people"][nid]["hush"]))
    print("twin harness differences:", [w for w in worse if w[0] in who][:6])
    free_berths = [dv["id"] for dv in (d[4], d[5]) if not any(dv["occ"])]
    print("free berths on the lit deck 2 in the base twin:", free_berths)
finally:
    T.forget_standins()
