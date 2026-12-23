p='sentient/hollow/dev_galley.py'; t=open(p).read()
def R(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
R('''    GROUPS = {"bench": ("shipped", "bare", "wrap", "grease", "pad", "limp", "pull", "rate"),
''','''    GROUPS = {"bench": ("shipped", "limp", "pull", "rate"), "kept": ("bare", "wrap", "grease", "pad"),
''')
a=t.index('        """In groups, each worked out when'); b=t.index('    def _her(self, H,')
t=t[:a]+'''        """In groups, each worked out when something of it is read: the slot map asks for eight benches, twice a second, and
        wants two numbers of each (_bench: at once, and as little as that takes)."""
        occ = dev.get("occ") or ()
        seated = slot is not None and slot < len(occ) and bool(occ[slot])
        ah = (n.d.get("ahold") or {}) if n is not None else None
        v = Vals(self, H, hive, dev, slot, n, sm, ah, seated)
        v.update(self._bench(H, hive, dev, slot, n, sm, ah, seated))
        v._did.add("bench")
        return v

    _turn = (None, None)                                  # (this moment's drum and share of a turn: the same for eight benches)

    def _bench(self, H, hive, dev, slot, n, sm, ah, seated):
        p = P._place(dev, slot) if slot is not None else FRESH
        ship, limp = bool(p.get("ship")), bool(p.get("limp"))
        v = {"shipped": ship, "limp": limp, "pull": 0.0, "rate": 0.0}
        if not seated or spared(dev, slot, ah) is not None:
            return v
        st, own = dev.get("st") or {}, dev.get("p") or {}
        key = (id(dev), H.now(), st.get("cpl"), st.get("on"), st.get("jam"), dev.get("on"), dev.get("jam"), dev.get("broken"),
               own.get("stroke"))
        if self._turn[0] != key:
            self._turn = (key, (f_(P.dial(dev, "stroke"), 1.0), share(hive, dev)) if coupled(dev) else None)
        now = self._turn[1]
        if now is None:
            return v
        if not ship and not limp:
            v["pull"] = round(now[0] * (1.0 - RESIST_K * fight(ah)), 2) if ah is None or ah.get("resist") else now[0]
        med = (n.d if n is not None else sm or {}).get("med") or {}
        v["rate"] = round(now[1] * bite(f_(med.get("strain")), f_(n.body.energy, 1.0) if n is not None else 1.0)
                          * (GREASE_K if p.get("grease") else 1.0), 3)
        return v

    def _kept(self, H, hive, dev, slot, *_):
        p = P._place(dev, slot) if slot is not None else FRESH
        return {k: bool(p.get(k)) for k in Vals.GROUPS["kept"]}

'''+t[b:]
open(p,'w').write(t)
