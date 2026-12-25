p, g = x.s.player, x.h["a"]["gate_out"]
p.pos = T.mid(g); p.body.immortal = True
T.load_round(x.s, x.h["x"], x.h["z"], 4)
print(len(T.settle(x, 777))); T.ticks(x, 40)
print(len([1 for u in x.h["units"] if u in x.mgr.active]), sum(1 for d in x.h["devices"].values() if d["kind"]=="berth"))
