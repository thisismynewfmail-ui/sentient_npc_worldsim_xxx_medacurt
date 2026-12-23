"""Real women's outfits (every wardrobe set of generated adult women) as appearances + the server's own look strings."""
import json, os, random, sys
sys.path.insert(0, sys.argv[1])
from sentient.life.npc import make_npc, NPC
from sentient.items import clothing as C
from sentient.hollow import devices as D
rng = random.Random(19)
out = []
skins = ['#f7dcc4', '#e8c3a0', '#d9a57d', '#b97f55', '#8d5a3c', '#5a3a26', '#3d2618', '#c9a27e']
for i in range(420):
    cul = rng.choice(["neo", "elder", "hearth"])
    d = make_npc(rng, "w%d" % i, None, None, culture=cul, sex="f", age=rng.uniform(18, 70), wealth_tier=rng.choice([0, 1, 2, 3]))
    n = NPC(d)
    for name, kit in ((a, b) for a, b in (d.get("wardrobe") or {}).items() if isinstance(b, dict) and any(isinstance(g, dict) and "k" in g for g in b.values())):
        n.outfit = dict(kit)
        app = n.appearance()
        out.append({"app": app, "look": D.look_of_app(app), "set": name})
        # the same outfit with every garment dyed in (and near) her own skin tone, on eight skins
        if i % 6 == 0:
            for sk in skins:
                app2 = json.loads(json.dumps(app)); app2["skin"] = sk
                for slot, g in (app2.get("outfit") or {}).items():
                    if isinstance(g, dict) and "col" in g:
                        c = int(sk[1:], 16); e = rng.choice([0, 0, 6, 14, 24])
                        rgb = [max(0, min(255, ((c >> s) & 255) + rng.choice([-1, 1]) * e)) for s in (16, 8, 0)]
                        g["col"] = "#%02x%02x%02x" % tuple(rgb)
                out.append({"app": app2, "look": D.look_of_app(app2), "set": name + "+dyed skin"})
json.dump({"clothes": C.client_templates(), "people": out}, open(sys.argv[2], "w"))
print("people", len(out), "sets", sorted({o["set"] for o in out}))
