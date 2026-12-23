"""Halls of every placement and growth slot (built, alcove specs, shells) of a v2 hive: for the rows' `hall`."""
import collections, json, sys, os
sys.path.insert(0, os.getcwd())
from sentient.hollow import hive_gen2 as G
rooms = collections.defaultdict(collections.OrderedDict)
al_rooms = collections.defaultdict(collections.OrderedDict)
shells = collections.defaultdict(collections.OrderedDict)
for size in ("small", "medium", "large"):
    for doc in ("harvest", "labor", "archive", "transport", "choir"):
        p = G.build_hive2(777, doc, size, blocks=False)
        for d in p["devices"]:
            rooms[d["kind"]].setdefault((d.get("deck"), d.get("hall") or d.get("room")), 0)
            rooms[d["kind"]][(d.get("deck"), d.get("hall") or d.get("room"))] += 1
        for al in p["alcoves"]:
            if al.get("spec"):
                al_rooms[al["spec"]["kind"]].setdefault((al["deck"], al["spec"].get("hall") or al.get("hall")), 0)
                al_rooms[al["spec"]["kind"]][(al["deck"], al["spec"].get("hall") or al.get("hall"))] += 1
            else:
                for k in al.get("kinds") or ():
                    shells[k].setdefault((al["deck"], al.get("hall")), 0)
                    shells[k][(al["deck"], al.get("hall"))] += 1
out = {}
for k in sorted(set(rooms) | set(al_rooms) | set(shells)):
    out[k] = {"built": [[a, b, n] for (a, b), n in rooms[k].items()], "slots": [[a, b, n] for (a, b), n in al_rooms[k].items()],
              "shells": [[a, b, n] for (a, b), n in shells[k].items()]}
    print(k, json.dumps(out[k]))
json.dump(out, open(sys.argv[1], "w"), indent=1)
