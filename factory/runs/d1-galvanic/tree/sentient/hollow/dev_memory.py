"""The Memory Loom (docs/hollow.md "memory"; design 7.8): the reclined bone chair under a halo of fine contact filaments
resting on her hair - nothing pierces her, nothing hurts - that reads out what she knows.

A session takes about READ_H game hours (slower while her will shields a memory: ah["shield"] 0..1, set by her mind).
As it passes each threshold the hive takes, in order: her home town (always), the places she knows (her landmarks and
discoveries, the towns she knows, an explorer's whole guild map), the women she loves in her town (her kin and close
friends: lure profiles for the Masks) and a face (a pattern a Mask can grow).  Then her record is marked read and the Cantor moves her
on.  Afterwards - at the end of the session, or when she is taken out early - she cannot recall some of those names for a
while (med.memgap: each name back within one to three game days, never later than MEMGAP_MAX_D = 5 - gaps_now reads only
the ones still missing) and she comes out dazed for a moment (ah["dazed"]: her mind's business).  Nothing bleeds and
nothing aches: the filaments only rest on her hair.

The session lives on the device record (dev["sess"][slot]: {"nid", "p", "k" stages passed, "kin", "done", "after"}), so
it runs on out of the world (bg): the home town from the index at its threshold, the rest from her record, loaded once
when the session ends.
"""
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..life.memory import GAME_HOUR, GAME_DAY
from . import target_ok
from .devices import register
from .dev_basic import Memory as _Memory

READ_H = 1.0                     # game hours for a whole session, unshielded
SHIELD_K = 0.7                   # a full shield slows the reading this much
BG_SHIELD = 0.25                 # (out of sight her will still holds a little back)
STAGES = (("home", 0.15), ("places", 0.40), ("kin", 0.65), ("face", 0.85))
SHIELD_EVERY = 12.0              # clock seconds between two "shield" events
LURES_MAX = 6
PLACES_MAX = 24                  # places read from her own memories in one session
GAPS_MAX = 24
MEMGAP_D = (1.0, 3.0)            # game days a name she cannot recall stays gone ...
MEMGAP_MAX_D = 5.0               # ... and never longer, whatever a record holds (the gaps are bounded: gaps_now)


def _power(hive, dev):
    if not dev.get("on", True) or dev.get("broken"):
        return 0.0
    return clamp(float(hive.get("power", 1.0)) / 0.2)


def _sess(dev, slot, nid, now):
    ss = dev.get("sess")
    n = int(dev.get("slots", 1) or 1)
    if not isinstance(ss, list) or len(ss) != n:
        ss = dev["sess"] = [None] * n
    s = ss[slot] if 0 <= slot < n else None
    if not isinstance(s, dict) or s.get("nid") != nid:
        s = {"nid": nid, "p": 0.0, "k": 0, "t": round(now, 1), "kin": [], "done": False, "after": False}
        if 0 <= slot < n:
            ss[slot] = s
    return s


def _explorer(H, nid):
    X = getattr(H.s, "explorers", None)
    try:
        return bool(X is not None and X.is_explorer(nid))
    except Exception:
        return False


def _img(H, s):
    """What the light cloud over her head shows while the filaments read (the stage being read now)."""
    k = int(s.get("k", 0) or 0)
    if k == 0:
        return ["home", "town"]
    if k == 1:
        return ["road", "map"] if _explorer(H, s.get("nid")) else ["road", "town"]
    if k in (2, 3):
        return ["face"]
    return ["home", "face"]


def _view_n(n):
    """What the filaments read in someone in the world."""
    return {"id": n.id, "town": n.d.get("town"), "family": n.d.get("family") or {}, "rel": n.mind.rel or {},
            "mem": n.mind.memories or [], "knows": n.d.get("knows_towns") or [],
            "voice": bool((n.d.get("med") or {}).get("voice"))}


def _view_rec(rec, sm):
    mind = rec.get("mind") or {}
    return {"id": rec.get("id"), "town": rec.get("town") or (sm or {}).get("town"), "family": rec.get("family") or {},
            "rel": mind.get("rel") or {}, "mem": mind.get("memories") or [], "knows": rec.get("knows_towns") or [],
            "voice": bool((rec.get("med") or {}).get("voice") or ((sm or {}).get("med") or {}).get("voice"))}


# ====================================================================== what is read
def read_home(H, hive, nid, tid):
    """Her home town into the hive's knowledge (learned or not before, she feels it taken: True when she has one)."""
    t = H.town(tid) if tid else None
    if t is None:
        return False
    H.learn_town(hive, t, how="memory", by=nid)
    return True


def read_places(H, hive, view, now):
    """The places she knows: (towns learned, places learned, a guild map read)."""
    nid = view["id"]
    s = H.s
    towns = places = 0
    kp = hive.setdefault("known_places", {})
    for tid in list(view.get("knows") or ())[:32]:
        t = H.town(tid)
        if t is not None and H.learn_town(hive, t, how="memory", by=nid):
            towns += 1
    for m in reversed(list(view.get("mem") or ())):
        if not isinstance(m, dict) or m.get("kind") not in ("landmark", "discovered"):
            continue
        w = m.get("where")
        if not isinstance(w, (list, tuple)) or len(w) < 3:
            continue
        tags = [str(x) for x in (m.get("tags") or ())]
        if "town" in tags or "hidden_town" in tags:
            t = next((s.town_by_id.get(x) for x in tags if s.town_by_id.get(x) is not None), None)
            if t is not None and H.learn_town(hive, t, how="memory", by=nid):
                towns += 1
            continue
        if places >= PLACES_MAX:
            continue
        try:
            x, z = int(w[0]), int(w[2])
            y = int(w[1]) if w[1] is not None else None
        except (TypeError, ValueError):
            continue
        key = str(m.get("place") or "%s@%d,%d" % (m.get("kind"), x, z))
        if key in kp:
            continue
        kind = next((x for x in tags if x in ("site", "ruin", "peak", "shop")), m.get("kind"))
        kp[key] = {"kind": kind, "x": x, "y": y, "z": z, "what": str(m.get("text") or "")[:80], "how": "memory", "by": nid,
                   "t": round(now, 1)}
        places += 1
    gmap = False
    X = getattr(s, "explorers", None)
    home = view.get("town")
    if X is not None and home:
        g = (getattr(X, "guilds", None) or {}).get(home)
        member = isinstance(g, dict) and nid in (g.get("members") or ())
        if not member:
            try:
                member = bool(X.is_explorer(nid))
            except Exception:
                member = False
        if member and isinstance(g, dict):
            for key, e in list((g.get("known") or {}).items()):
                if not isinstance(e, dict):
                    continue
                gmap = True
                t = s.town_by_id.get(e.get("id")) if e.get("kind") in ("town", "hidden_town") else None
                if t is not None:
                    if H.learn_town(hive, t, how="memory", by=nid):
                        towns += 1
                    continue
                if key not in kp:
                    kp[key] = {"kind": e.get("kind"), "name": e.get("name"), "x": e.get("x"), "y": e.get("y"), "z": e.get("z"),
                               "how": "memory", "by": nid, "guild": home, "t": round(now, 1)}
                    places += 1
    return towns, places, gmap


def read_kin(H, hive, view, now):
    """Lure profiles: the women she loves in her town - her mother, sisters, grown daughters, a woman partner, close women
    friends - alive, adult and not already the hive's.  Returns their ids, closest first."""
    nid = view["id"]
    idx = H.s.npcs.index
    fam = view.get("family") or {}
    cand = {}

    def add(oid, word, w):
        if oid and oid != nid and (oid not in cand or cand[oid][1] < w):
            cand[oid] = (word, w)
    add(fam.get("mother"), "mother", 1.0)
    for c in fam.get("children") or ():
        add(c, "daughter", 0.95)
    for sb in fam.get("siblings") or ():
        add(sb, "sister", 0.9)
    add(fam.get("spouse"), "partner", 0.9)
    for oid, r in (view.get("rel") or {}).items():
        if not isinstance(r, dict):
            continue
        k = r.get("kin")
        try:
            like = float(r.get("like", 0.0) or 0.0)
        except (TypeError, ValueError):
            like = 0.0
        if k == "mother":
            add(oid, "mother", 1.0)
        elif k == "child":
            add(oid, "daughter", 0.95)
        elif k == "spouse":
            add(oid, "partner", 0.9)
        elif k:
            add(oid, "kin", 0.8)
        elif like > 0.4:
            add(oid, "friend", 0.4 + 0.5 * min(1.0, like))
    lures = hive.setdefault("lures", {})
    out = []
    for oid, (word, w) in sorted(cand.items(), key=lambda kv: -kv[1][1]):
        sm = idx.get(oid)
        if not sm or not sm.get("alive") or sm.get("ax") or not target_ok(sm.get("sex"), sm.get("age")):
            continue                                      # (only adult women, and none the hive already has)
        if not view.get("town") or sm.get("town") != view.get("town"):
            continue                                      # (where the hive now knows to send a Mask)
        out.append(oid)
        old = lures.get(oid)
        if not isinstance(old, dict) or old.get("kin_of") == nid or (view.get("voice") and not old.get("voice")):
            lures[oid] = {"kin_of": nid, "name": sm.get("first") or str(sm.get("name") or "").split(" ")[0], "rel": word,
                          "voice": bool(view.get("voice")), "t": round(now, 1), "town": sm.get("town")}
        if len(out) >= LURES_MAX:
            break
    return out


def _gaps(med, kin, now, rng):
    gaps = med.get("memgap")
    if not isinstance(gaps, list):
        gaps = med["memgap"] = []
    gaps[:] = gaps_now(med, now)
    for oid in kin:
        gaps.append({"who": oid, "until": round(now + rng.uniform(*MEMGAP_D) * GAME_DAY, 1)})
    if len(gaps) > GAPS_MAX:
        del gaps[:len(gaps) - GAPS_MAX]


def gaps_now(med, now):
    """The names she still cannot recall at `now` (med["memgap"] entries not yet back): a gap lasts one to three game days
    and never more than MEMGAP_MAX_D, whatever a record holds - the after-effect is bounded and fades by itself."""
    gaps = (med or {}).get("memgap") if isinstance(med, dict) else None
    out = []
    for g in gaps if isinstance(gaps, list) else ():
        if not isinstance(g, dict):
            continue
        try:
            until = float(g.get("until", 0.0) or 0.0)
        except (TypeError, ValueError):
            continue
        if now < until <= now + MEMGAP_MAX_D * GAME_DAY:
            out.append(g)
    return out


@register
class Memory(_Memory):

    def st0(self, dev):
        return {"on": False, "img": []}

    # -- in the world -------------------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        s = _sess(dev, slot, n.id, now)
        ah["read"] = round(s["p"], 3)
        ah.pop("dazed", None)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        s = _sess(dev, slot, n.id, now)
        if s["done"]:
            return []
        if float(s["p"]) <= 0.0 and (n.d.get("taken") or {}).get("read"):
            # read already in this captivity (the index forgot it on a move): nothing new to take - she goes on at once
            s.update(p=1.0, k=len(STAGES), done=True, after=True)
            ah["read"] = 1.0
            sm = H.s.npcs.index.get(n.id)
            if sm is not None and isinstance(sm.get("taken"), dict):
                sm["taken"]["read"] = True
            return []
        h = max(0.0, float(dtc)) / GAME_HOUR
        shield = clamp(float(ah.get("shield", 0.0) or 0.0))
        pw = _power(hive, dev)
        evs = []
        s["p"] = round(min(1.0, float(s["p"]) + pw * (1.0 - SHIELD_K * shield) * h / READ_H), 4)
        ah["read"] = s["p"]
        if s["p"] > 0.05:
            ah["dazed"] = True                       # (the filaments are reading: whenever she comes out, she comes out dazed)
        if shield > 0.3 and pw > 0 and now - float(ah.get("sh_t", -1e9)) >= SHIELD_EVERY:
            ah["sh_t"] = round(now, 1)
            evs.append("shield")
        view = None
        while s["k"] < len(STAGES) and s["p"] >= STAGES[s["k"]][1]:
            view = view or _view_n(n)
            ev = self._stage(H, hive, STAGES[s["k"]][0], view, s, now)
            s["k"] += 1
            if ev:
                evs.append(ev)
        got = ah.setdefault("got", {})
        if s["k"] >= 1 and "home" not in got:
            got["home"] = (H.town(n.d.get("town")) or {}).get("name")
        if s["kin"]:
            got["kin"] = [((hive.get("lures") or {}).get(o) or {}).get("name") for o in s["kin"]]
        if s.get("map"):
            got["map"] = True
        if s["p"] >= 1.0:
            self._finish_live(H, hive, n, ah, s, now)
            evs.append("read")
        return evs

    def _stage(self, H, hive, name, view, s, now):
        """One threshold passed: what the hive takes, and the word her mind hears of it."""
        nid = view["id"]
        if name == "home":
            return "taken_home" if read_home(H, hive, nid, view.get("town")) else None
        if name == "places":
            towns, places, gmap = read_places(H, hive, view, now)
            s["map"] = bool(gmap)
            return "taken_map" if (towns or places or gmap) else None
        if name == "kin":
            s["kin"] = read_kin(H, hive, view, now)
            return "taken_kin" if s["kin"] else None
        if name == "face":
            hive["faces"] = int(hive.get("faces", 0) or 0) + 1
            return "taken_face"
        return None

    def _finish_live(self, H, hive, n, ah, s, now):
        s["done"] = True
        tk = n.d.get("taken")
        if isinstance(tk, dict):
            tk["read"] = True
        sm = H.s.npcs.index.get(n.id)
        if sm is not None and isinstance(sm.get("taken"), dict):
            sm["taken"]["read"] = True
        if not s.get("after"):
            self._after_live(H, n, s, now)
        ah["dazed"] = True
        H.log("%s's memories were read out." % n.name, hive.get("id"))

    def _after_live(self, H, n, s, now):
        """What a session leaves behind: some names gone for a while (bounded: gaps_now).  Nothing bleeds, nothing aches."""
        s["after"] = True
        rng = random.Random(hash64(n.id, int(now), "memgap"))
        _gaps(n.d.setdefault("med", {}), s.get("kin") or (), now, rng)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        sm = H.s.npcs.index.get(n.id) or {}
        if isinstance(sm.get("med"), dict) and sm["med"]:
            n.d.setdefault("med", {}).update(sm["med"])
        s = _sess(dev, slot, n.id, now)
        ah["read"] = round(s["p"], 3)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        ss = dev.get("sess")
        if not isinstance(ss, list) or not (0 <= slot < len(ss)):
            return
        s = ss[slot]
        if isinstance(s, dict) and s.get("nid") == nid and float(s.get("p", 0.0)) > 0.05 and not s.get("after"):
            try:
                if n is not None:
                    self._after_live(H, n, s, H.now())
                else:
                    # lifted early out of the world: the names it took are gone a while (on the index's med, which her
                    # record takes when she is let go or comes back)
                    s["after"] = True
                    sm = H.s.npcs.index.get(nid)
                    if isinstance(sm, dict):
                        now = H.now()
                        _gaps(sm.setdefault("med", {}), s.get("kin") or (), now, random.Random(hash64(nid, int(now), "memgap")))
            except Exception:
                errors.report("the Memory Loom: lifted early", who=nid)
        ss[slot] = None

    # -- out of the world ---------------------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        s = _sess(dev, slot, nid, now)
        if s["done"]:
            return
        if float(s["p"]) <= 0.0 and (sm.get("taken") or {}).get("read"):
            s.update(p=1.0, k=len(STAGES), done=True, after=True)
            return
        h = max(0.0, float(dtc)) / GAME_HOUR
        s["p"] = round(min(1.0, float(s["p"]) + _power(hive, dev) * (1.0 - SHIELD_K * BG_SHIELD) * h / READ_H), 4)
        if s["k"] == 0 and s["p"] >= STAGES[0][1]:
            read_home(H, hive, nid, sm.get("town"))
            s["k"] = 1
        if s["p"] >= 1.0:
            self._finish_record(H, hive, nid, sm, s, now)

    def _finish_record(self, H, hive, nid, sm, s, now):
        """The session's end for someone out of the world: her record read once, marked and written back."""
        mgr = H.s.npcs
        s["done"] = True
        rec = mgr.load_record(nid)
        if rec is None:
            if isinstance(sm.get("taken"), dict):
                sm["taken"]["read"] = True            # (nothing to read: let the Cantor move her on all the same)
            return
        tk = rec.get("taken")
        if isinstance(tk, dict) and tk.get("read"):
            s.update(k=len(STAGES), after=True)          # (read before in this captivity: nothing new is taken)
            if isinstance(sm.get("taken"), dict):
                sm["taken"]["read"] = True
            return
        med = rec.setdefault("med", {})
        if isinstance(sm.get("med"), dict):
            med.update(sm["med"])                        # (the index mirror is newer than the record)
        view = _view_rec(rec, sm)
        while s["k"] < len(STAGES):
            self._stage(H, hive, STAGES[s["k"]][0], view, s, now)
            s["k"] += 1
        if isinstance(tk, dict):
            tk["read"] = True
        rng = random.Random(hash64(nid, int(now), "memgap"))
        _gaps(med, s.get("kin") or (), now, rng)
        s["after"] = True
        mgr._write(rec)
        sm["med"] = dict(med)
        if isinstance(sm.get("taken"), dict):
            sm["taken"]["read"] = True
        H.log("%s's memories were read out." % (rec.get("name") or nid), hive.get("id"))

    # -- her session's end on the clock (integration F-1, audit F4) ---------------------------------------------------
    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """Her session's end on the clock before the reading is done (a slow reading: her will holding back, the hive's
        power low): what was read so far is all the hive takes, and the reading counts as done for scheduling (audit F4)
        - her record marked read (the index's, and hers), so the Cantor moves her on ("read") and never sends her back
        for the rest.  Out of the world the thresholds the reading passed are taken from her record now, as at a
        session's end (what the same reading took in the world); nothing past them.  The names it took go missing a
        while when she leaves the chair (on_free, as for a woman taken out early): one set of gaps, never a second
        session's.  Nothing touches her body."""
        try:
            sl = int(slot)
        except (TypeError, ValueError):
            sl = -1
        ss = dev.get("sess") if isinstance(dev.get("sess"), list) else None
        s = ss[sl] if ss is not None and 0 <= sl < len(ss) else None
        if isinstance(s, dict) and s.get("nid") == nid:
            if s.get("done"):
                return None                              # (read to its end: _finish_live / _finish_record marked her)
            s["done"] = True                             # (no further threshold: the tile goes dark, nothing more read)
        else:
            s = None
        sm = sm if isinstance(sm, dict) else H.s.npcs.index.get(nid)
        if n is not None:
            if s is not None:
                self._passed(H, hive, _view_n(n), s, now)
            tk = n.d.get("taken")
            if isinstance(tk, dict):
                tk["read"] = True
        elif isinstance(sm, dict):
            mgr = H.s.npcs
            rec = mgr.load_record(nid)                   # (her record once, as at a reading's end: _finish_record)
            tk = rec.get("taken") if isinstance(rec, dict) else None
            if isinstance(tk, dict) and not tk.get("read"):
                if s is not None:
                    self._passed(H, hive, _view_rec(rec, sm), s, now)
                tk["read"] = True
                mgr._write(rec)
        if isinstance(sm, dict) and isinstance(sm.get("taken"), dict):
            sm["taken"]["read"] = True
        return None

    def _passed(self, H, hive, view, s, now):
        """The thresholds her reading has passed and the hive has not yet taken (in order: STAGES)."""
        while s["k"] < len(STAGES) and float(s["p"]) >= STAGES[s["k"]][1]:
            self._stage(H, hive, STAGES[s["k"]][0], view, s, now)
            s["k"] += 1

    # -- the device ---------------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        """The tile's state from the sessions: on while one reads, the light cloud showing what it is reading now."""
        st = dev.setdefault("st", {})
        occ = dev.get("occ") or []
        ss = dev.get("sess") if isinstance(dev.get("sess"), list) else []
        on = False
        img = []
        pw = _power(hive, dev)
        for slot, nid in enumerate(occ):
            s = ss[slot] if slot < len(ss) else None
            if not nid or not isinstance(s, dict) or s.get("nid") != nid:
                continue
            if not s.get("done") and pw > 0:
                on = True
                img = _img(H, s)
                break
        changed = on != bool(st.get("on")) or img != list(st.get("img") or [])
        st["on"] = on
        st["img"] = img
        return changed

    def vitals(self, H, dev, slot, n, sm):
        ss = dev.get("sess") if isinstance(dev.get("sess"), list) else []
        occ = dev.get("occ") or []
        s = ss[slot] if 0 <= slot < len(ss) else None
        nid = occ[slot] if 0 <= slot < len(occ) else None
        p = float(s.get("p", 0.0)) if isinstance(s, dict) and nid and s.get("nid") == nid else 0.0
        return {"read": round(p, 2)}
