"""The Sorting Maw (docs/hollow.md "maw"; design 7.2): the intake arch.  A Keeper walks a captive in (intake); the ribs
close and for a few real seconds she stands rigid while it works - the feelers sweep her, whatever is still on her is
pulled away down the chute, she is scanned (an explorer's home town is known at once), and the hive's mark is burned
into the back of her left hand.  Then she goes on to her first station (H.first_station: a transfer), or - nothing free -
she is let out beside the arch with an order for a Keeper to take her to a pen.

The phases run in the kind's tick on ah["mw"] ({"t0": real seconds, "ph": 0..4}); the move on to her station is made in
the hive's beat (work), outside her own update.  Her mind hears "feelers", "mark" and "through" (the maw_* lines).  The
player walking through the arch only makes the feelers twitch.  It holds nobody for long: no capacity.
"""
from ..core import errors
from . import player_hidden
from .devices import register, KINDS, ache, sense
from .dev_basic import Maw as _Maw

T_STRIP = 2.0          # real seconds after she is in: what is left on her pulled away, the scan
T_MARK = 4.0           # ... the mark burned in
T_THROUGH = 6.0        # ... done: she is moved on at the hive's next beat (a second or two near the player) ...
T_LATE = 8.0           # ... or, if it has not come, by the tick
TWITCH_GAP = 3.0       # real seconds between two twitches at the player
_twitch = {}           # dev id -> real time of the last twitch (cosmetic, not saved)


def _tt(H):
    return H.s.tick_n * 0.05


def _fx(H, dev, **kw):
    a = dev["a"]
    m = {"t": "fx", "kind": "hollow_maw", "pos": [a[0] + 0.5, a[1] + 1.5, a[2] + 0.5]}
    m.update(kw)
    H.s.app.broadcast(m)


@register
class Maw(_Maw):

    def st0(self, dev):
        return {"busy": False}

    def intake(self, H, hive, dev, n, by):
        """A Keeper (`by`) walks a captive who is in the world through the Maw: she is held in it while it works, then sent
        on.  None, or a refusal (a short reason)."""
        try:
            return self._intake(H, hive, dev, n, by)
        except Exception:
            errors.report("the Sorting Maw: an intake", who=getattr(n, "id", None))
            return "error"

    def _intake(self, H, hive, dev, n, by):
        if dev is None or dev.get("kind") != "maw" or n is None:
            return "not a maw"
        occ = dev.get("occ") or []
        if occ and occ[0] and occ[0] != n.id:
            return "busy"
        return H.devices.put(n, dev["id"], 0, by, how="intake")

    # -- the procedure ------------------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        ah["mw"] = {"t0": round(_tt(H), 2), "ph": 0}
        dev.setdefault("st", {})["busy"] = True

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        mw = ah.get("mw")
        if not isinstance(mw, dict):
            mw = ah["mw"] = {"t0": round(_tt(H), 2), "ph": 0}
        el = _tt(H) - float(mw.get("t0", 0.0))
        if el < 0.0:
            mw["t0"] = round(_tt(H), 2)                  # (the real-time count began again: a reload mid-intake)
            el = 0.0
        by = ah.get("by")
        evs = []
        if mw["ph"] == 0:
            _fx(H, dev, id=n.id)                         # the ribs close, the feelers sweep
            mw["ph"] = 1
            evs.append("feelers")
        if mw["ph"] == 1 and el >= T_STRIP:
            mw["ph"] = 2
            try:
                H.strip(n, by, why="maw")                # (the framework took most of it at the arch: whatever is left)
            except Exception:
                errors.report("the Sorting Maw: stripping", who=n.id)
            self._scan(H, hive, n)
            _fx(H, dev, id=n.id)
        if mw["ph"] == 2 and el >= T_MARK:
            mw["ph"] = 3
            self._mark(H, n, by)
            evs.append("mark")
        if mw["ph"] == 3 and el >= T_THROUGH:
            mw["ph"] = 4
            mw["done"] = round(_tt(H), 2)
            evs.append("through")
        elif mw["ph"] >= 4 and el >= T_LATE:
            self.onward(H, hive, dev, n, ah)
        return evs

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Eased (the vital floor: her body is failing): the arch lets her through at once to her first station - no
        mark burned in."""
        self.onward(H, hive, dev, n, ah)
        return []

    def _scan(self, H, hive, n):
        """The scan: an explorer carries her town in everything about her."""
        X = getattr(H.s, "explorers", None)
        try:
            if X is not None and X.is_explorer(n.id):
                H.learn_explorer(hive, n.id, n.d)
        except Exception:
            errors.report("the Sorting Maw: the scan", who=n.id)

    def _mark(self, H, n, by):
        """The hive's mark, burned into the back of her left hand: it glows while she is theirs, and scars."""
        med = n.d.setdefault("med", {})
        med["mark"] = True
        tk = n.d.get("taken")
        if isinstance(tk, dict):
            tk["mark"] = True
        b = n.body
        ache(b, "l_hand", 0.6)
        sense(b, "l_hand", "pain", 0.6, source=by)
        sm = H.s.npcs.index.get(n.id)
        if sm is not None:
            sm.setdefault("med", {})["mark"] = True
        H.s.app.broadcast({"t": "fx", "kind": "hollow_mark", "id": n.id})

    def onward(self, H, hive, dev, n, ah):
        """Through: to her first station, or out beside the arch with an order for a Keeper (a pen)."""
        by = ah.get("by")
        dev2 = None
        try:
            dev2 = H.first_station(hive, n)
        except Exception:
            errors.report("the Sorting Maw: the first station", who=n.id)
        if dev2 is not None and H.devices.transfer(n, dev2["id"], None, by) is None:
            k = KINDS.get(dev2["kind"])
            H.log("%s was marked and sent to %s." % (n.name, k.noun if k else dev2["kind"]), hive.get("id"))
            return True
        H.devices.release(n, "intake", by)
        orders = hive.setdefault("orders", [])
        if not any(isinstance(o, dict) and o.get("id") == n.id for o in orders):
            orders.append({"id": n.id, "to": "pen", "why": "intake", "t": round(H.now(), 1)})
        H.log("%s was marked; no station was free for her." % n.name, hive.get("id"))
        return False

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        st = dev.setdefault("st", {})
        st["busy"] = any(o for i, o in enumerate(dev.get("occ") or ()) if o and i != slot)

    # -- out of the world (nobody to see it): the intake as the manager runs it for a record ----------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        mgr = H.s.npcs
        med = sm.setdefault("med", {})
        med["mark"] = True
        rec = mgr.load_record(nid)
        if rec is not None:
            rec.setdefault("med", {}).update(med)
            tk = rec.get("taken")
            if isinstance(tk, dict):
                tk["mark"] = True
            mgr._write(rec)
        dev2 = H.first_station(hive, {"med": dict(med)})
        if dev2 is not None and H.devices.put_record(nid, dev2["id"], None, by=hive.get("cantor"), how="intake") is None:
            return
        H.devices.release_record(nid, "intake")
        pen = H.pen_for(hive)
        if pen is not None:
            H.pen_put_record(hive, pen, nid)

    # -- the arch at rest ---------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        mgr = H.s.npcs
        busy = False
        for slot, nid in enumerate(list(dev.get("occ") or ())):
            if not nid:
                continue
            n = mgr.active.get(nid)
            if n is None:
                busy = True
                continue
            ah = n.d.get("ahold") or {}
            if ah.get("dev") != dev["id"]:
                continue
            if int((ah.get("mw") or {}).get("ph", 0)) >= 4:
                try:
                    self.onward(H, hive, dev, n, ah)
                except Exception:
                    errors.report("the Sorting Maw: moving her on", who=nid)
                continue
            busy = True
        changed = bool(st.get("busy")) != busy
        st["busy"] = busy
        if not busy:
            self._twitch(H, dev)
        return changed

    def _twitch(self, H, dev):
        """Someone the hive did not bring walking under the arch: the feelers twitch after them, nothing more."""
        if player_hidden(H.s):
            return                                  # (creative mode: nobody is there for the hive)
        p = H.s.player
        a = dev["a"]
        if abs(p.pos[0] - (a[0] + 0.5)) > 1.6 or abs(p.pos[2] - (a[2] + 0.5)) > 1.6 or not (a[1] - 0.5 <= p.pos[1] <= a[1] + 3.5):
            return
        tt = _tt(H)
        if 0.0 <= tt - _twitch.get(dev["id"], -1e9) < TWITCH_GAP:
            return
        _twitch[dev["id"]] = tt
        _fx(H, dev, twitch=True)


def intake(H, hive, dev, n, by):
    """Module-level shorthand for alien_mind: a Keeper walks `n` through the Maw (see Maw.intake)."""
    k = KINDS.get("maw")
    return k.intake(H, hive, dev, n, by) if isinstance(k, Maw) else "no maw"
