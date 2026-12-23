import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import vtool as V
out = {}
for size in ("small", "medium", "large"):
    h, plan, spans = V.build(0, size)
    out[size] = {"contacts": sorted(map(list, V.contacts(plan, spans))), "links": sorted([a, b] for a, b, _ in plan["links"]), "rooms": sorted(plan["rooms"]),
                 "extent": plan["extent"]}
    sep = V.separation(plan)
    print(size, len(out[size]["contacts"]), "contacts", len(out[size]["links"]), "links; decks not apart at", len(sep), "columns", sep[:6], "extent", plan["extent"])
json.dump(out, open(os.path.join(os.path.dirname(__file__), "base_contacts.json"), "w"))
