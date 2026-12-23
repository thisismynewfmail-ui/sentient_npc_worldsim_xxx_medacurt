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

The crop (dev.proc.items: item stacks): what was in her pockets lies there for CROP_H - all of it, with what the unit that
brought her took off her on the way - until one of the hive's passes the arch and carries it down to the ossuary (in its
haul; out of everybody's sight it is simply done; a factory's `collect` chore sends one).  Until then a hand can take it
back out.  The arch keeps a short book of who went through it and where it sent them (dev.proc.book).

The panel (Maw.controls, CONTROLS 4.4.9).  "Stay the banding" holds the band's hook for this one woman, while the light is
still on her: she goes through without a band, and the hive cannot find her by one when she runs (alien_actions'
recapture).  The jaw jammed, the arch takes nobody in: whoever brings her stands waiting before it (a busy arch), until a
Wright has freed it - its chore in a factory hive, or unseen after WRIGHT_S.
"""
from ..core import errors
from ..core.rng import clamp
from ..items import items as I
from ..life.memory import GAME_HOUR
from . import HOLLOW_GREEN
from . import economy as ECO
from . import panel as P
from . import panel_text as T
from . import player_hidden
from .devices import register, hive_hand, KINDS
from .dev_basic import Maw as _Maw
from .dev_cradle import f_, unseen, wright_round
from .dev_loom import halted
from .panel import Wd as W

T_SEARCH = 2.0         # real seconds after she is in: her pockets emptied into the tray, the scan
T_BAND = 4.0           # ... the band closed round her left wrist
T_THROUGH = 6.0        # ... done: she is moved on at the hive's next beat (a second or two near the player) ...
T_LATE = 8.0           # ... or, if it has not come, by the tick
TWITCH_GAP = 3.0       # real seconds between two twitches at the player
CROP_H = 1.0           # game hours the crop keeps what it took, then a unit of the hive at the arch carries it down ...
CROP_MAX = 24          # ... and the stacks it holds at most (the rest stays in the hands that brought them)
HAND_R = 4.0           # a unit of the hive this near the arch can empty the crop
BOOK_MAX = 8           # the last ones through, in the arch's book
PHASES = ("search", "scan", "band")      # the arch's work, in order (docs/hollow.md "maw")
NOW = {"search": "searching her pockets", "scan": "the light goes over her", "band": "closing the band on her wrist",
       "by": "letting her by without a band", "through": "opening: she goes through"}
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


def stage(mw):
    """Where the arch is with her: "search", "scan", "band" ("by": its band stayed) or "through"."""
    ph = int(f_((mw or {}).get("ph")))
    return "through" if ph >= 4 else ("by" if mw.get("stay") else "band") if ph == 3 else "scan" if ph == 2 else "search"


def crop(dev):
    """The item stacks lying in the arch's crop."""
    items = (dev.get("proc") or {}).get("items")
    return [it for it in items if isinstance(it, dict) and isinstance(it.get("k"), str)] if isinstance(items, list) else []


def crop_rows(dev):
    """The crop as the panel's tray has it: a row a stack, each by a name of its own that stays as others are taken."""
    seen, out = {}, []
    for it in crop(dev):
        j = seen[it["k"]] = seen.get(it["k"], 0) + 1
        out.append({"i": "%s.%d" % (it["k"], j), "k": it["k"], "label": str(it.get("name") or I.name_of(it))[:40],
                    "n": int(f_(it.get("n"), 1.0)) or 1})
    return out


@register
class Maw(_Maw):

    # -- the panel (CONTROLS 4.4.9) -----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.readout("phase", "The Maw", rows=[("now", "Now", "fn:now"), ("who", "In it", "fn:who")])],
        tabs={
            "held": [W.section("arch", "The arch round her", [
                        W.gauge("t", "Through it", src="fn:t", lo=0, hi=T_LATE, unit="s", dec=1, scope="slot",
                                marks=[(T_SEARCH, "the light", 1), (T_BAND, "the band", 2), (T_THROUGH, "through", 0)]),
                        W.flow("way", "What it does with her",
                               nodes=[{"id": "search", "label": "her pockets", "x": 0.08, "y": 0.6},
                                      {"id": "scan", "label": "the light", "x": 0.36, "y": 0.6},
                                      {"id": "band", "label": "the band", "x": 0.64, "y": 0.25},
                                      {"id": "through", "label": "through", "x": 0.92, "y": 0.6}],
                               edges=[{"id": "e1", "a": "search", "b": "scan", "res": "nerve"},
                                      {"id": "e2", "a": "scan", "b": "band", "res": "nerve"},
                                      {"id": "e3", "a": "band", "b": "through", "res": "nerve"},
                                      {"id": "e4", "a": "scan", "b": "through", "res": "calm"}], src="fn:way", scope="slot")]),
                     W.readout("her", "What it knows of her", rows=[("home", "Her town", "fn:home"), ("band", "The hive's band", "fn:band"),
                                                                    ("to", "It means to send her to", "fn:to")], scope="slot"),
                     W.tray("back", "What it took", w="took", src="fn:took", cols=[("label", "From her pockets"), ("n", "Count")],
                            tip="It lies in the crop until one of the hive carries it down to the ossuary.")],
            "machine": [W.readout("arch_s", "The arch", rows=[("jaw", "Its jaw", "fn:jaw_s"), ("crop", "Its crop", "fn:crop_s"),
                                                               ("n", "Taken in by it", "fn:n")]),
                        W.wave("ribs", "Its ribs", src="fn:ribs", shape="breath")],
            "hive": [W.list("book", "Who went through", cols=[("who", "Who"), ("to", "Sent on to"), ("ago", "How long ago")],
                            src="fn:book", max=BOOK_MAX),
                     W.readout("tally", "The hive's tally", rows=[("held", "It holds", "fn:held"), ("banded", "With its band", "fn:banded")])]},
        verbs=[
            P.Verb("stay", "care", on="slot", label="Stay the banding",
                   when=lambda c: "The band stays open for her." if c.v["let_by"] else "It is on her already." if c.v["wears"]
                   else "Too late." if c.v["late"] else None,
                   effect="-", tip="She goes through without a band: the hive cannot find her by it."),
            P.Verb("free", "release", on="slot", label="Pull her out", fx="free", tip="Out from under the ribs, before it is done."),
            P.Verb("back", "loot", label="Take back what it took", arg=P.ArgSpec.pick(lambda c: [r["i"] for r in c.v["took"]]),
                   effect="take:hoard", when=lambda c: None if c.v["took"] else "Its crop is empty."),
            P.Verb("jaw", "sabotage", label="Jam the jaw", effect="jam", alarm=P.Alarm(found=0.05, why="noise", noise=("bang", 0.7)),
                   when=lambda c: "It is jammed already." if c.v["jammed"] else "Someone is in it." if c.v["full"] else None,
                   tip="The arch takes nobody in until a Wright has freed it.")],
        overload=True,
        cos=[P.Cos("throat", "color", "Throat glow", HOLLOW_GREEN)],
        presets={"Hive": {"throat": HOLLOW_GREEN}, "Pale bone": {"throat": "#ffe2b0"}},
        logs={"intake": "{name} taken in", "banded": "{name} was banded", "by": "{name} went through without a band",
              "sent": "{name} was sent on: {to}", "carried": "The crop was emptied: {n} carried down to the ossuary",
              "jaw": "The jaw jammed, the ribs half shut", "freed_jaw": "The jaw was freed"},
        states={"search": ("searching her", 1), "scan": ("the light on her", 1), "band": ("banding her", 1),
                "by": ("letting her by", 0), "through": ("sending her on", 1)},
        exposure=("held_s",), procedure=("st.busy",), hive_verbs=("unjam",))

    def _mw(self, dev, slot, n):
        """What the arch does with her (her hold's own record), {} for nobody in the world."""
        ah = n.d.get("ahold") if n is not None else None
        mw = ah.get("mw") if isinstance(ah, dict) and ah.get("dev") == dev["id"] else None
        return mw if isinstance(mw, dict) else {}

    def lamp(self, H, hive, dev):
        nid = next((o for o in dev.get("occ") or () if o), None)
        if nid is None or halted(dev) or dev.get("broken") or dev.get("fault"):
            return None
        return stage(self._mw(dev, 0, H.s.npcs.active.get(nid)))

    def vals(self, H, hive, dev, slot, n, sm):
        now, idx = H.now(), H.s.npcs.index
        occ = dev.get("occ") or []
        slot = slot if isinstance(slot, int) and 0 <= slot < len(occ) else 0
        nid = n.id if n is not None else occ[slot] if occ else None
        n = n if n is not None else H.s.npcs.active.get(nid) if nid else None
        p, jam = dev.get("proc") or {}, halted(dev)
        mw = self._mw(dev, slot, n)
        t = min(T_LATE, max(0.0, _tt(H) - f_(mw.get("t0"), _tt(H)))) if mw else 0.0
        at = stage(mw) if nid else None
        rows = crop_rows(dev)
        left = CROP_H * GAME_HOUR - (now - f_(p.get("crop_t"), now))
        breath = 0.0 if jam or dev.get("broken") or not dev.get("on", True) else 1.0 if nid else 0.35
        held = [x for x in hive.get("captives") or () if x in idx]
        out = {"now": ("jammed: the ribs stand half shut" if jam else "open, and waiting") if at is None else NOW[at],
               "who": P.first_name(n if n is not None else idx.get(nid)) if nid else "nobody", "full": bool(nid), "jammed": jam, "t": round(t, 2),
               "way": {"e": {"e%d" % (i + 1): 0.0 for i in range(4)}, "n": {}}, "took": rows, "home": None, "band": None, "to": None,
               "let_by": bool(mw.get("stay")), "late": at in ("band", "by", "through") or bool(nid) and not mw, "wears": False,
               "jaw_s": "jammed half shut" if jam else "shut round her" if nid else "open",
               "crop_s": "empty" if not rows else "%d thing%s in it" % (len(rows), "" if len(rows) == 1 else "s") + (
                   ", waiting to be carried down" if left <= 0.0 else ", carried down in %s" % T.held_words(left)),
               "n": int(f_(p.get("n"))), "ribs": {"hz": round(0.25 + 0.35 * breath, 2) if breath else 0.0, "amp": round(0.9 * breath, 2), "ph0": 0.0},
               "book": [{"who": str(b.get("who"))[:40], "to": str(b.get("to"))[:60], "ago": T.held_words(max(0.0, now - f_(b.get("t"), now)))}
                        for b in reversed(p.get("book") or ()) if isinstance(b, dict)],
               "held": len(held), "banded": sum(1 for x in held if (idx[x].get("taken") or {}).get("band"))}
        if not nid:
            return out
        e, i = out["way"]["e"], ("search", "scan", "band", "by", "through").index(at)
        e["e1"], e["e2"], e["e3"] = 1.0 if i >= 1 else round(min(1.0, t / T_SEARCH), 2), 0.0, 0.0
        if mw.get("stay"):
            e["e4"] = 1.0 if i >= 3 else 0.4
        else:
            e["e2"], e["e3"] = 1.0 if i >= 2 else 0.0, 1.0 if i >= 4 else 0.0
        out["way"]["n"] = {("scan" if at == "by" else at): 1}
        d = n.d if n is not None else sm if isinstance(sm, dict) else idx.get(nid) or {}
        out["wears"] = band_on(d) and not mw
        town = H.town(d.get("town")) if d.get("town") else None
        out["home"] = str(town.get("name"))[:40] if at not in ("search",) and town and self._known(H, nid) else "it does not know"
        out["band"] = ("held open: she goes by without one" if mw.get("stay") else "round her left wrist" if at in ("band", "through") or not mw
                       else "in %s s" % ("%.0f" % max(0.0, T_BAND - t)))
        out["to"] = self._means(H, hive, n if n is not None else d)
        return out

    def _known(self, H, nid):
        """Does the light know her town at once (an explorer carries it in everything about her)?"""
        X = getattr(H.s, "explorers", None)
        return bool(X is not None and X.is_explorer(nid))

    def _means(self, H, hive, n):
        """Where the hive would send her now: her first station's name, or a pen."""
        dev2 = H.first_station(hive, n)
        k = KINDS.get(dev2["kind"]) if dev2 is not None else None
        return "a pen" if dev2 is None else k.label if k is not None else dev2["kind"]

    # -- the player's hand --------------------------------------------------------------------------------------------
    def do_stay(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(dev["occ"][slot])
        mw = self._mw(dev, slot, n)
        if not mw or int(f_(mw.get("ph"))) >= 3:
            return "Too late."
        mw["stay"] = True
        return None

    def do_back(self, H, hive, dev, slot, arg, by, conn):
        """One thing (a stack of them) back out of the crop."""
        for r, it in zip(crop_rows(dev), crop(dev)):
            if r["i"] == arg:
                p = dev["proc"]
                p["items"] = [x for x in crop(dev) if x is not it]
                if not p["items"]:
                    for k in ("items", "crop_t", "due"):
                        p.pop(k, None)
                return P.Done(items=[dict(it)])
        return "Its crop is empty."

    def do_jaw(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["halt_t"] = round(H.now(), 1)
        P.logged(H, dev, "jaw", 2)
        return None

    # -- the hive's own hand ------------------------------------------------------------------------------------------
    def unjam(self, H, hive, dev, by=None, push=True):
        """The jaw freed by a Wright of the hive - never by the player (devices.hive_hand).  True when it was."""
        try:
            if (dev or {}).get("kind") != "maw" or not hive_hand(H, hive, by) or dev.get("broken") or not halted(dev):
                return False
            ECO.resume(dev, by, hive)
            (dev.get("proc") or {}).pop("halt_t", None)
            P.logged(H, dev, "freed_jaw", 0)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("the Sorting Maw: its jaw freed", who=(dev or {}).get("id"))
            return False

    def collect(self, H, hive, dev):
        """What lies in the crop, taken out by a unit of the hive to carry down (its items; none: [])."""
        items = crop(dev)
        p = dev.get("proc") or {}
        for k in ("items", "crop_t", "due"):
            p.pop(k, None)
        if items:
            P.logged(H, dev, "carried", 0, n=len(items))
            H.devices.touch(dev)
        return items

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
        if occ and occ[0] and occ[0] != n.id or halted(dev):
            return "busy"                                # (or its jaw jammed: whoever brings her waits before it)
        why = H.devices.put(n, dev["id"], 0, by, how="intake")
        if why is None:
            self._empty(H, dev, H.s.npcs.active.get(by) if by else None)
        return why

    def _empty(self, H, dev, a):
        """What the unit at her side took off her - at the arch, and on the way - goes into the arch's crop."""
        h = a.d.get("hollow") if a is not None else None
        haul = h.get("haul") if isinstance(h, dict) else None
        if not haul:
            return
        p = dev.setdefault("proc", {})
        items = crop(dev)
        k = max(0, CROP_MAX - len(items))
        got = [it for it in haul[:k] if isinstance(it, dict) and it.get("k")]
        if got:
            p["items"], p["crop_t"] = items + got, round(H.now(), 1)
            h["haul"] = haul[k:]

    # -- the procedure ------------------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        ah["mw"] = {"t0": round(_tt(H), 2), "ph": 0}
        dev.setdefault("st", {})["busy"] = True
        self._took_in(H, dev, n)

    def _took_in(self, H, dev, who):
        p = dev.setdefault("proc", {})
        p["n"] = int(f_(p.get("n"))) + 1
        P.logged(H, dev, "intake", 1, name=P.first_name(who))

    def _sent(self, H, dev, who, to):
        """The arch's book: who went through it, and where it sent her."""
        p = dev.setdefault("proc", {})
        p["book"] = (list(p.get("book") or ()) + [{"who": P.first_name(who), "to": to, "t": round(H.now(), 1)}])[-BOOK_MAX:]
        P.logged(H, dev, "sent", 0, name=P.first_name(who), to=to)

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
                if H.strip(n, by, why="maw"):            # (the framework emptied most of her pockets at the arch: the rest)
                    self._empty(H, dev, H.s.npcs.active.get(by) if by else None)
            except Exception:
                errors.report("the Sorting Maw: the search", who=n.id)
            self._scan(H, hive, n)
            _fx(H, dev, id=n.id)
        if mw["ph"] == 2 and el >= T_BAND:
            mw["ph"] = 3
            if mw.get("stay"):                           # (the band's hook held open for her: none)
                P.logged(H, dev, "by", 0, name=P.first_name(n))
            else:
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
        P.logged(H, dev, "banded", 1, name=P.first_name(n))
        _fx(H, dev, id=n.id, band=True)

    def onward(self, H, hive, dev, n, ah):
        """Through: to her first station, or out beside the arch with an order for a Keeper (a pen)."""
        by = ah.get("by")
        how = "was let by without a band" if (ah.get("mw") or {}).get("stay") else "was banded"
        dev2 = None
        try:
            dev2 = H.first_station(hive, n)
        except Exception:
            errors.report("the Sorting Maw: the first station", who=n.id)
        if dev2 is not None and H.devices.transfer(n, dev2["id"], None, by) is None:
            k = KINDS.get(dev2["kind"])
            self._sent(H, dev, n, k.label if k else dev2["kind"])
            H.log("%s %s and sent to %s." % (n.name, how, k.noun if k else dev2["kind"]), hive.get("id"))
            return True
        H.devices.release(n, "intake", by)
        self._sent(H, dev, n, "a pen")
        orders = hive.setdefault("orders", [])
        if not any(isinstance(o, dict) and o.get("id") == n.id for o in orders):
            orders.append({"id": n.id, "to": "pen", "why": "intake", "t": round(H.now(), 1)})
        H.log("%s %s; no station was free for her." % (n.name, how), hive.get("id"))
        return False

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        st = dev.setdefault("st", {})
        st["busy"] = any(o for i, o in enumerate(dev.get("occ") or ()) if o and i != slot)

    # -- out of the world (nobody to see it): the intake as the manager runs it for a record ----------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        """Through in one go - in a factory hive by the background's queue (background.io: her record read and written a
        few times over, a few of those a beat)."""
        if ECO.is_v2(hive):
            from . import background as BG
            BG.io(H, hive, ("maw", nid), self._later, H, hive, dev, nid, loads=3, writes=3)
        else:
            self._through(H, hive, dev, nid, sm)

    def _later(self, H, hive, dev, nid):
        sm = H.s.npcs.index.get(nid)
        if nid in H.s.npcs.active or nid not in (dev.get("occ") or ()) or not isinstance(sm, dict):
            return 0, 0                                   # (back in the world, or gone, meanwhile: the arch has her itself)
        self._through(H, hive, dev, nid, sm)
        return 3, 3

    def _through(self, H, hive, dev, nid, sm):
        mgr = H.s.npcs
        med = sm.setdefault("med", {})
        rec = mgr.load_record(nid)
        mw = ((rec or {}).get("ahold") or {}).get("mw") or {}
        by = bool(mw.get("stay"))                         # (its band stayed for her while somebody could see it: none now)
        if not by:
            band_record(hive, sm, nid)
        if rec is not None:
            rec.setdefault("med", {}).update(med)
            if not by:
                band_record(hive, rec, nid)
            mgr._write(rec)
        if not mw:
            self._took_in(H, dev, sm)
        dev2 = H.first_station(hive, {"med": dict(med)})
        if dev2 is not None and H.devices.put_record(nid, dev2["id"], None, by=hive.get("cantor"), how="intake") is None:
            k = KINDS.get(dev2["kind"])
            self._sent(H, dev, sm, k.label if k else dev2["kind"])
            return
        H.devices.release_record(nid, "intake")
        self._sent(H, dev, sm, "a pen")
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
        if halted(dev):
            if wright_round(H, hive, dev, now):
                changed = self.unjam(H, hive, dev, "hive", push=False) or changed
        elif not busy:
            self._twitch(H, dev)
        self._carry(H, hive, dev, now)
        return changed

    def _carry(self, H, hive, dev, now):
        """What has lain in the crop for CROP_H is due to go down to the ossuary (proc.due: a factory's `collect` chore reads
        it): in the hands of a unit of the hive at the arch (its haul; it puts that away itself), or, out of everybody's
        sight, of whichever came by."""
        p = dev.get("proc") or {}
        if not p.get("items") or f_(now) - f_(p.get("crop_t"), now) < CROP_H * GAME_HOUR:
            return
        p["due"] = True
        c, act = dev.get("stand") or dev["a"], H.s.npcs.active
        for uid in hive.get("units") or ():
            u = act.get(uid)
            if u is not None and u.alive and not u.body.unconscious and abs(u.pos[1] - c[1]) <= 2.5 \
                    and (u.pos[0] - c[0] - 0.5) ** 2 + (u.pos[2] - c[2] - 0.5) ** 2 <= HAND_R * HAND_R:
                items = self.collect(H, hive, dev)
                u.d.setdefault("hollow", {}).setdefault("haul", []).extend(items)
                return
        if unseen(H, dev):
            H.deposit(hive, self.collect(H, hive, dev), why="haul")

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


def collect(H, hive, dev):
    """Module-level shorthand for the hive's chores: what lies in the arch's crop (see Maw.collect)."""
    k = KINDS.get("maw")
    return k.collect(H, hive, dev) if isinstance(k, Maw) else []
