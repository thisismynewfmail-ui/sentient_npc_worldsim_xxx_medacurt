"""Scratch monkeypatches: what WP-30 proposes to the owners of cantor.py / alloc.py (needs.md), to see the live economy past
those faults.  Never part of the branch."""
from sentient.hollow import alloc as A, cantor as C, kindspec as K, devices as D


def _unseen(rule):
    """The entry rule without its clauses on her live body or feelings (nobody sees them out of the world)."""
    if rule is None:
        return None
    if isinstance(rule, dict):
        return {"any": [_unseen(r) or [] for r in rule.get("any") or ()]}
    out = []
    for c in rule:
        if isinstance(c, dict):
            out.append(_unseen(c))
        elif isinstance(c, (list, tuple)) and c and isinstance(c[0], str) and c[0].split(".", 1)[0] in ("body", "mind"):
            continue
        else:
            out.append(c)
    return out


def apply(on=True, body=True):
    if on:
        def st_off(dev):
            st = dev.get("st") or {}
            if "on" not in st or st.get("on"):
                return False
            k = D.KINDS.get(dev.get("kind"))
            try:
                st0 = k.st0(dev) if k is not None else {}
            except Exception:
                st0 = {}
            return st0.get("on", True) is not False         # (a kind that starts off is off because nobody works it)

        def _dev_usable(hive, dev):
            st = dev.get("st") or {}
            if dev.get("broken") or dev.get("on", True) is False or dev.get("jam") or st.get("jam"):
                return False
            return not st_off(dev)
        C._dev_usable = _dev_usable
        ds0 = C._devices_snap

        def _devices_snap(H, hive):
            out = ds0(H, hive)
            devs = hive.get("devices") or {}
            for d in out:
                dev = devs.get(d["id"]) or {}
                d["on"] = dev.get("on", True) is not False and not st_off(dev)
            return out
        C._devices_snap = _devices_snap
    if body:
        gm0 = A._Need.gate_mask
        cache = {}

        def entry_out(plan, kd):
            key = (id(plan), kd.key)
            if key not in cache:
                cache[key] = plan.ast(_unseen(kd.entry_rule), kd.key + ".entry (unseen)")
            return cache[key]

        def gate_mask(self, kd):
            m, relax = gm0(self, kd)
            un = 0
            for i, c in enumerate(self.cands):
                if c.get("body") is None:
                    un |= 1 << i
            if un and kd.world_paths:
                base = self.elig | (self.off if kd.light and not kd.draw else 0)
                stops = self.ev.mask(kd.stops) if kd.stops else 0
                n0 = len(self.D.plan.clauses)
                ast = entry_out(self.D.plan, kd)
                x = base & un & self.ev.mask(ast) & ~stops
                if x and kd.bars:
                    for i in A._bits(x):
                        if self.D.barred(self.cands[i], kd):
                            x &= ~(1 << i)
                m |= x
            return m, relax
        A._Need.gate_mask = gate_mask

        def _work_ok(D_, kd, c, ctx):
            ectx = ctx
            if kd.world_paths and c.get("body") is None:
                ectx = dict(ctx, waive=tuple(ctx.get("waive") or ()) + kd.world_paths)
            if not kd.entry_fn(ectx):
                return False
            if kd.stops_fn is not None and kd.stops_fn(ctx):
                return False
            return not D_.barred(c, kd)
        A._work_ok = _work_ok


def ahead():
    """N5: a session's end seen coming: the Cantor reads as "done" a woman whose session ends before it decides again."""
    import math
    from sentient.hollow import background as BG, beat2
    c0 = C._cand

    def _cand(H, hive, cs, plan, nid, sm, where, pen, now, *a, **k):
        c = c0(H, hive, cs, plan, nid, sm, where, pen, now, *a, **k)
        e = c.get("end_t")
        if c.get("st") == "sess" and e is not None and not c.get("ask"):
            ev = max(1.0, BG.every(BG.tier(H, hive)))
            if e <= now + ev * math.ceil(beat2.CANTOR_EVERY / ev):
                c["ask"] = "done"
        return c
    C._cand = _cand
    m0 = BG.move

    def move(H, hive, nid, to, why="", **k):
        m = m0(H, hive, nid, to, why=why, **k)
        if isinstance(m, dict) and "eta" in m and why == "done":
            e = ((H.s.npcs.index.get(nid) or {}).get("taken") or {}).get("end_t")
            if e is not None and e > m["eta"]:
                m["eta"] = round(e, 1)
        return m
    BG.move = move
