"""The Sorting Maw (docs/hollow.md "maw"; design 7.2): the intake arch.  A Keeper walks a captive in (intake); the ribs
close round her and for a few real seconds she stands still while it works, in three phases - the search: what is still
in her pockets goes into the arch's tray ("what it took from her pockets": a Keeper's hands empty them, her clothes
stay hers); the scan: a pale light passes over her (an explorer's home town is known at once); the band: a band of
black chitin closes round her left wrist, the hive's tally of her (med["band"]).  It touches her only at the hands, and
lightly; nothing marks her skin and nothing hurts.  Then she goes on to her first station (H.first_station: a
transfer), or - nothing free - she is let out beside the arch with an order for a Keeper to take her to a pen.

The phases run in the kind's tick on ah["mw"] ({"t0": real seconds, "ph": 0..4}); the move on to her station is made in
the hive's beat (work), outside her own update.  Her mind hears "search", "band" and "through" (the maw_* lines).  The
player walking through the arch only makes its ribs twitch.  It holds nobody for long: no capacity.

The band is removable and hers only while she is the hive's: it comes off with her release (band_on).  Every intake that
bands her goes through band_record (the arch here, its out-of-world intake in bg).  The Maw marks nobody: a glyph on the
back of a woman's hand from an older save (or set by a Keeper's hand where no Maw was free) is painless, glows while she
is the hive's and is gone at most three game days after her release (dev_cradle.mark_glows) - it never scars, and an old
"scar" reads as faded.
"""
from ..core import errors
from . import player_hidden
from .devices import register, KINDS
from .dev_basic import Maw as _Maw

T_SEARCH = 2.0         # real seconds after she is in: her pockets emptied into the tray, the scan
T_BAND = 4.0           # ... the band closed round her left wrist
T_THROUGH = 6.0        # ... done: she is moved on at the hive's next beat (a second or two near the player) ...
T_LATE = 8.0           # ... or, if it has not come, by the tick
TWITCH_GAP = 3.0       # real seconds between two twitches at the player
PHASES = ("search", "scan", "band")      # the arch's work, in order (docs/hollow.md "maw")
TRAY = "What it took from her pockets"   # the arch's tray, as the panel names it
_twitch = {}           # dev id -> real time of the last twitch (cosmetic, not saved)


def _tt(H):
    return H.s.tick_n * 0.05


def _fx(H, dev, **kw):
    a = dev["a"]
    m = {"t": "fx", "kind": "hollow_maw", "pos": [a[0] + 0.5, a[1] + 1.5, a[2] + 0.5]}
    m.update(kw)
    H.s.app.broadcast(m)


def band_of(hive, nid):
    """The id of the band the hive closes round her wrist: one band per woman per hive."""
    return "%s/%s" % ((hive or {}).get("id") or "hive", nid)


def band_on(d):
    """Is the hive's band on her wrist (d: her record, n.d)?  While she is the hive's (d["taken"]) and its band is on her
    record; it comes off with her release."""
    med = d.get("med") if isinstance(d, dict) else None
    return bool(isinstance(med, dict) and med.get("band") and isinstance(d.get("taken"), dict))


def _band_rec(med, tk, band):
    """The band on a record: med["band"] (any glyph an older Maw left on her hand gives way to it) and the hive's note that
    it can find her in its halls (taken["mark"] - the hive's book, never anything on her skin)."""
    med["band"] = band
    med.pop("mark", None)
    if isinstance(tk, dict):
        tk["band"] = band
        tk["mark"] = True


def band_record(hive, d, nid):
    """What the Maw's band leaves on a record - her n.d, a saved record or an index entry (`nid`: hers): the band in her
    med and in the hive's book (_band_rec).  The one door for every intake that bands her, in the world or out of it (an
    intake that does not pass the arch should come through here too, rather than set a glyph).  Returns the band's id."""
    band = band_of(hive, nid)
    _band_rec(d.setdefault("med", {}), d.get("taken"), band)
    return band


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
            _fx(H, dev, id=n.id)                         # the ribs close round her: the search
            mw["ph"] = 1
            evs.append("search")
        if mw["ph"] == 1 and el >= T_SEARCH:
            mw["ph"] = 2
            try:
                H.strip(n, by, why="maw")                # (the framework emptied most of her pockets at the arch: the rest)
            except Exception:
                errors.report("the Sorting Maw: the search", who=n.id)
            self._scan(H, hive, n)
            _fx(H, dev, id=n.id)
        if mw["ph"] == 2 and el >= T_BAND:
            mw["ph"] = 3
            self._band(H, hive, dev, n, by)
            evs.append("band")
        if mw["ph"] == 3 and el >= T_THROUGH:
            mw["ph"] = 4
            mw["done"] = round(_tt(H), 2)
            evs.append("through")
        elif mw["ph"] >= 4 and el >= T_LATE:
            self.onward(H, hive, dev, n, ah)
        return evs

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Eased (the vital floor: her body is failing): the arch lets her through at once to her first station - nothing
        more is done to her."""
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

    def _band(self, H, hive, dev, n, by):
        """The band: black chitin closed round her left wrist, a pale vial in it lit for her - the hive's tally of her.
        Removable, painless (nothing burns, nothing aches) and hers only while she is the hive's."""
        band_record(hive, n.d, n.id)
        sm = H.s.npcs.index.get(n.id)
        if sm is not None:
            band_record(hive, sm, n.id)
        _fx(H, dev, id=n.id, band=True)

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
            H.log("%s was banded and sent to %s." % (n.name, k.noun if k else dev2["kind"]), hive.get("id"))
            return True
        H.devices.release(n, "intake", by)
        orders = hive.setdefault("orders", [])
        if not any(isinstance(o, dict) and o.get("id") == n.id for o in orders):
            orders.append({"id": n.id, "to": "pen", "why": "intake", "t": round(H.now(), 1)})
        H.log("%s was banded; no station was free for her." % n.name, hive.get("id"))
        return False

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        st = dev.setdefault("st", {})
        st["busy"] = any(o for i, o in enumerate(dev.get("occ") or ()) if o and i != slot)

    # -- out of the world (nobody to see it): the intake as the manager runs it for a record ----------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        mgr = H.s.npcs
        band_record(hive, sm, nid)
        med = sm["med"]
        rec = mgr.load_record(nid)
        if rec is not None:
            rec.setdefault("med", {}).update(med)
            band_record(hive, rec, nid)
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
        """Someone the hive did not bring walking under the arch: its ribs twitch after them, nothing more."""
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
