"""The Echo Cistern (docs/hollow.md "echo"; design 7.13): a tall bell of dark glass over a woman seated upright on a low
bone seat, her hands in her lap, her head level; a resonator plate rests at the side of her jaw (never at the throat,
nothing at her mouth: her mouth moves only when she speaks).  It makes her speak - every SPEAK_EVERY clock seconds a
line is drawn out of her, aloud, calling the people she loves by name - and over about VOICE_H game hours it learns and
keeps her voice: med.voice, her record's taken.voice, and every lure profile the Memory Loom read from her
(hive["lures"], kin_of == her id) can now be called in her voice by a Mask.  Her mind may hold her voice back
(ah["silence"] 0..1): the plate gets less of it, more slowly.

The session lives on the device record (dev["sess"][slot]) so it runs on out of the world (bg; her record is loaded once,
when it ends).
"""
import random

from ..core import errors
from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from .devices import register
from .dev_basic import Echo as _Echo

VOICE_H = 1.0          # game hours to keep a voice, unresisted
SILENCE_K = 0.7        # a voice held back fully slows it this much
BG_SILENCE = 0.25      # (out of sight she still holds a little back)
SPEAK_EVERY = 30.0     # clock seconds between two forced lines (longer while she holds her voice back) ...
SPEAK_RT = 8.0         # ... and real seconds (whatever the clock's speed)


def _power(hive, dev):
    if not dev.get("on", True) or dev.get("broken"):
        return 0.0
    return clamp(float(hive.get("power", 1.0)) / 0.2)


def _sess(dev, slot, nid, now):
    ss = dev.get("sess")
    k = int(dev.get("slots", 1) or 1)
    if not isinstance(ss, list) or len(ss) != k:
        ss = dev["sess"] = [None] * k
    s = ss[slot] if 0 <= slot < k else None
    if not isinstance(s, dict) or s.get("nid") != nid:
        s = {"nid": nid, "p": 0.0, "t": round(now, 1), "say_t": round(now, 1), "done": False}
        if 0 <= slot < k:
            ss[slot] = s
    return s


def _ready(H, n, key, gap):
    """At least `gap` real seconds since her last `key` (a floor a fast clock cannot shorten; kept on the hold's runtime
    dict, never saved)."""
    rt = getattr(n, "ahold_rt", None)
    if not isinstance(rt, dict):
        return True
    t = H.s.tick_n * 0.05
    last = rt.get(key)
    if last is not None and 0.0 <= t - last < gap:
        return False
    rt[key] = t
    return True


def mark_lures(hive, nid):
    """Every lure profile read from her can be called in her voice now.  Returns how many."""
    k = 0
    for lp in (hive.get("lures") or {}).values():
        if isinstance(lp, dict) and lp.get("kin_of") == nid:
            lp["voice"] = True
            k += 1
    return k


def kin_name(H, hive, n):
    """A name she calls out: one of the women read from her (the hive's lure profiles), else someone she loves."""
    for lp in (hive.get("lures") or {}).values():
        if isinstance(lp, dict) and lp.get("kin_of") == n.id and lp.get("name"):
            return lp["name"]
    idx = H.s.npcs.index
    best = None
    for oid, r in (n.mind.rel or {}).items():
        if not isinstance(r, dict):
            continue
        sm = idx.get(oid)
        if not sm or not sm.get("alive") or not sm.get("first"):
            continue
        try:
            w = (1.0 if r.get("kin") else 0.0) + float(r.get("like", 0.0) or 0.0)
        except (TypeError, ValueError):
            continue
        if w > 0.4 and (best is None or w > best[0]):
            best = (w, sm["first"])
    return best[1] if best else None


@register
class Echo(_Echo):

    def st0(self, dev):
        return {"on": False}

    # -- in the world -------------------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        s = _sess(dev, slot, n.id, now)
        ah["voice_p"] = round(s["p"], 3)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        s = _sess(dev, slot, n.id, now)
        med = n.d.setdefault("med", {})
        if not s["done"] and float(s["p"]) <= 0.0 and med.get("voice"):
            s.update(p=1.0, done=True)                   # (kept already: nothing more to take)
            mark_lures(hive, n.id)
        h = max(0.0, float(dtc)) / GAME_HOUR
        silence = clamp(float(ah.get("silence", 0.0) or 0.0))
        pw = _power(hive, dev)
        evs = []
        if not s["done"]:
            s["p"] = round(min(1.0, float(s["p"]) + pw * (1.0 - SILENCE_K * silence) * h / VOICE_H), 4)
        ah["voice_p"] = s["p"]
        # (the plate makes her speak as long as she is under the bell, her voice kept or not)
        if pw > 0 and not n.body.unconscious and now - float(s.get("say_t", now)) >= SPEAK_EVERY * (1.0 + silence) \
                and _ready(H, n, "echo_say", SPEAK_RT):
            s["say_t"] = round(now, 1)
            if silence > 0.5 and random.random() < silence * 0.6:
                evs.append("silence")                    # she holds it in, this time
            else:
                try:
                    H.s.npcs.say(n, self.line(H, hive, n))
                    from . import captive_mind as CM
                    CM.spoke(H, n, now)              # (one voice: her mind says nothing over the plate's line)
                except Exception:
                    errors.report("the Echo Cistern: a forced line", who=n.id)
                evs.append("speak")
        if s["p"] >= 1.0 and not s["done"]:
            s["done"] = True
            self._kept(H, hive, n)
            evs.append("voice")
        return evs

    def line(self, H, hive, n):
        """What the plate draws out of her (captive_lines' "echo.speak", with a loved one's name)."""
        kin = kin_name(H, hive, n)
        try:
            from . import captive_lines as CL
        except ImportError:
            CL = None
        if CL is not None:
            try:
                return CL.pick(H.s.npcs, "echo.speak", n, kin=kin)
            except Exception:
                errors.report("the Echo Cistern: the line tables", who=n.id)
        return ("%s... is that you?... can you hear me?..." % kin) if kin else "Is anyone there?... can anyone hear me?..."

    def _kept(self, H, hive, n):
        med = n.d.setdefault("med", {})
        med["voice"] = True
        tk = n.d.get("taken")
        if isinstance(tk, dict):
            tk["voice"] = True
        sm = H.s.npcs.index.get(n.id)
        if sm is not None:
            sm.setdefault("med", {})["voice"] = True
            if isinstance(sm.get("taken"), dict):
                sm["taken"]["voice"] = True
        k = mark_lures(hive, n.id)
        H.log("The Echo Cistern of %s kept %s's voice (%d to call with it)." % (hive.get("name", "a hive"), n.name, k),
              hive.get("id"))

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        sm = H.s.npcs.index.get(n.id) or {}
        if isinstance(sm.get("med"), dict) and sm["med"]:
            n.d.setdefault("med", {}).update(sm["med"])
        ah["voice_p"] = round(_sess(dev, slot, n.id, now)["p"], 3)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        ss = dev.get("sess")
        if isinstance(ss, list) and 0 <= slot < len(ss):
            ss[slot] = None

    # -- out of the world ---------------------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        s = _sess(dev, slot, nid, now)
        if s["done"]:
            return
        med = sm.setdefault("med", {})
        if float(s["p"]) <= 0.0 and med.get("voice"):
            s.update(p=1.0, done=True)
            mark_lures(hive, nid)
            return
        h = max(0.0, float(dtc)) / GAME_HOUR
        s["p"] = round(min(1.0, float(s["p"]) + _power(hive, dev) * (1.0 - SILENCE_K * BG_SILENCE) * h / VOICE_H), 4)
        if s["p"] < 1.0:
            return
        s["done"] = True
        med["voice"] = True
        if isinstance(sm.get("taken"), dict):
            sm["taken"]["voice"] = True
        mark_lures(hive, nid)
        mgr = H.s.npcs
        rec = mgr.load_record(nid)
        if rec is not None:
            rec.setdefault("med", {}).update(med)
            tk = rec.get("taken")
            if isinstance(tk, dict):
                tk["voice"] = True
            mgr._write(rec)
        H.log("The Echo Cistern of %s kept %s's voice." % (hive.get("name", "a hive"), sm.get("name") or nid), hive.get("id"))

    # -- the bell -----------------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        ss = dev.get("sess") if isinstance(dev.get("sess"), list) else []
        on = False
        if _power(hive, dev) > 0:
            for slot, nid in enumerate(dev.get("occ") or ()):
                s = ss[slot] if slot < len(ss) else None
                if nid and not (isinstance(s, dict) and s.get("nid") == nid and s.get("done")):
                    on = True
                    break
        changed = on != bool(st.get("on"))
        st["on"] = on
        return changed

    def vitals(self, H, dev, slot, n, sm):
        ss = dev.get("sess") if isinstance(dev.get("sess"), list) else []
        occ = dev.get("occ") or []
        s = ss[slot] if 0 <= slot < len(ss) else None
        nid = occ[slot] if 0 <= slot < len(occ) else None
        p = float(s.get("p", 0.0)) if isinstance(s, dict) and nid and s.get("nid") == nid else 0.0
        return {"voice": round(p, 2)}
