"""The change to tests/kinds/__init__.py (fp/wp31r) that lets the runner reach the verbs of a find row: Panel.find asks the
device's search for the women on its census, as a player would, when the verb is one of the find page's `acts`."""
import sys
p=sys.argv[1]; s=open(p).read()
a='''                if (verb, place) in ent:
                    return place, ent[(verb, place)]
        return None
'''
assert s.count(a)==1
s=s.replace(a,'''                if (verb, place) in ent:
                    return place, ent[(verb, place)]
        find = P.kind_of(self.dev, self.bed.H, self.bed.hive)[1].find
        if find and verb in find["acts"]:                   # (a verb of a find row: offered once the census has been asked)
            for r in list((self.bed.hive.get("census") or {}).values()):
                name = str((self.bed.H.s.npcs.index.get(r.get("nid")) or {}).get("name") or "")[:32]
                if len(name) >= 2:
                    self.bed.wait(0.3)
                    self._send({"t": "hdev_find", "pos": list(self.dev["a"]), "q": name, "by": "name", "page": 0, "rid": 0})
                    if (verb, None) in self.offers:
                        return None, self.offers[(verb, None)]
        return None
''')
open(p,"w").write(s)
