"""Where the Hollow reaches into the rest of the game (docs/hollow.md "Hooks").

The existing systems call these small functions (each call site is one guarded line), so the faction's rules live here
and not scattered through npcs.py, brain.py and the rest:

* who the hive keeps (index flag ax): never activated by the generic pass, never lived by the town background;
* the brain: a person held in a device runs only Held; a tethered or crowned one only her hold's action; an alien its
  caste's candidates; nothing else may switch them out (switch_ok);
* the body pinned (sync_record), the snapshot fields (al, cst, cloak, hold, lead, crown, mark), the appearance of the
  true form and the Mask's tell, the names people know them by;
* the percept fields that let people react (town_watch.py, captive_mind.py), the doors only the hive opens, the blame
  for a locked cage put on the hive (not the player), the vaults' goods that are the hive's, deaths.
"""
import math

from ..core import errors
from ..core.rng import clamp, hash64
from ..world import blocks as B
from . import is_hollow, masked, player_hidden, SPECIES, HOLLOW_GREEN, CASTES   # (player_hidden: for npcs.py, as is_hollow)

HOLLOW_DOOR = B.bid("hollow_door")


def H_of(mgr):
    return getattr(getattr(mgr, "s", None), "hollow", None)


# ====================================================================== the index: the hive keeps its own
def kept(sm):
    """The generic activation pass and the town background leave this person alone (the hive has her)."""
    return bool(sm and sm.get("ax") and sm.get("alive", True))


def pinned(n):
    """sync_record: held where she is (nobody walks her home while the player is away)."""
    d = n.d
    return bool(d.get("ahold") or d.get("crown") or d.get("tether") or
                (d.get("taken") or {}).get("stage") in ("pen", "held", "taken", "ufo", "gallery"))


# ====================================================================== the brain
def brain(br, ctx, n, out, add, sch):
    """Candidates for someone the Hollow holds, or for one of them.  True: these are all (the caller returns out)."""
    d = n.d
    if not (d.get("ahold") or d.get("species") == SPECIES or d.get("tether") or d.get("crown")):
        return False
    if d.get("ahold"):
        from .devices import Held
        add(6.0, Held, "I'm held in their machine", dev=d["ahold"].get("dev"))
        return True
    if d.get("species") == SPECIES:
        try:
            from . import alien_mind as AM
            AM.candidates(br, ctx, n, out, add, sch)
        except Exception:
            errors.report("the Hollow: an alien's candidates", who=n.id)
        return True
    try:
        from . import holds as HOLDS
        fn = getattr(HOLDS, "candidates", None)
        if fn is not None:
            return bool(fn(br, ctx, n, out, add, sch))
    except Exception:
        errors.report("the Hollow: a held person's candidates", who=n.id)
    return False


def human(br, ctx, n, out, add, sch):
    """Candidates for an ordinary person while the world has hives: the town watch's (terror, the curfew, the missing
    searched for, guards going for a revealed alien) and, for one of the hive's captives loose or in a pen, hers."""
    s = getattr(ctx, "s", None)
    H = getattr(s, "hollow", None) if s is not None else None
    if H is None or not H.hives:
        return
    try:
        if n.d.get("taken"):
            from . import captive_mind as CM
            fn = getattr(CM, "candidates", None)
            if fn is not None:
                fn(br, ctx, n, out, add, sch)
        if H.watch is not None:
            fn = getattr(H.watch, "candidates", None)
            if fn is not None:
                fn(br, ctx, n, out, add, sch)
    except Exception:
        errors.report("the Hollow: a person's candidates", who=n.id)


def switch_ok(n, act):
    """Brain.switch's gate: a hold lets only its own actions start."""
    d = n.d
    if d.get("ahold") and not getattr(act, "ahold_ok", False):
        return False
    if not d.get("ahold"):
        if d.get("tether") and not getattr(act, "tether_ok", False):
            return False
        if d.get("crown") and not getattr(act, "crown_ok", False):
            return False
    return True


def resumable():
    return ("hollow_held", "tethered", "crowned")


# ====================================================================== creative mode (F4): the player unseen
def forget_player(mgr, n):
    """Creative mode: one of the Hollow lets go of everything it holds about the player at once - where it last saw or
    heard them and how aware of them it was, its eyes on them (and the feel of theirs on it), who struck it (the blow is
    nobody's now), an alarm the player set off, a talk with them (the engagement, a language-model answer still on its
    way), and whatever it was doing to or about them (a fight, a chase, a screech, a flight, following them, running to
    an alarm they raised or to their footsteps: alien_mind tags those with by).  Idempotent and cheap: npcs._perceive
    calls it with each look while player_hidden(s, n), session._m_creative for every alien in the world the moment F4
    goes on.  Its memories and feelings stay, and so do a place in the player's party and a collar on it: in the party
    it follows nobody meanwhile (npcs.follow_target, the catch-up, fast travel's companions) - back in survival its next
    look sees the player again, and it follows them as before."""
    s = getattr(mgr, "s", None)
    p = getattr(s, "player", None)
    pid = getattr(p, "id", None)
    if pid is None:
        return
    d = n.d
    for k in ("lkp", "aware"):
        m = d.get(k)
        if m and pid in m:
            m.pop(pid, None)
    sl = getattr(n, "seen_last", None)
    if sl and pid in sl:
        sl.pop(pid, None)
    lk = getattr(n, "look", None)
    if lk and lk[0] == "ent" and lk[1] == pid:
        n.look = None
    if getattr(n, "combat", None) == pid:
        n.combat = True                             # (in a fight, as anyone looking at it can tell - with nobody it knows)
    n.p_seen = 0.0
    wb = getattr(n, "watched_by", None)
    if wb and any(w[0] == pid for w in wb):
        n.watched_by = [w for w in wb if w[0] != pid]      # (the player's eyes on it: gone - _watched rebuilds the rest)
    pcs = getattr(n, "percepts", None)
    if pcs and any(pc.get("id") == pid for pc in pcs):
        n.percepts = [pc for pc in pcs if pc.get("id") != pid]
    hd = getattr(n, "heard", None)
    if hd and any(len(h) > 3 and h[3] == pid for h in hd):
        n.heard = [h for h in hd if not (len(h) > 3 and h[3] == pid)]
    eng = getattr(mgr, "engaged", None)
    if eng:
        eng.pop(n.id, None)
    if "_pending_apply" in getattr(n, "__dict__", {}):
        del n._pending_apply                        # (a language model's answer still on its way: dropped when it comes)
    rt = getattr(n, "hv_rt", None)
    if rt:
        if rt.get("foe") == pid:
            rt.pop("foe", None)
            rt.pop("hit_t", None)
        if (rt.get("alarm") or {}).get("by") == pid:
            rt.pop("alarm", None)
    br = (getattr(mgr, "brains", None) or {}).get(n.id)
    cur = br.current if br is not None else None
    if cur is not None:
        kw = getattr(cur, "kw", None) or {}
        if getattr(cur, "target", None) == pid or getattr(cur, "threat", None) == pid or pid in kw.values():
            br.finish(mgr, interrupted=True)        # a fight, a chase, a screech, a flight, a run to their alarm: over
            n.next_think = min(getattr(n, "next_think", 0.0), mgr.now() + 0.3)


# ====================================================================== talking
def wont_stop(mgr, n):
    """npcs.wont_stop_for_player: (handled, reason).  The held answer (they can go nowhere); an alien in its true form does
    not stop for anyone; a Mask does, as a man would."""
    d = n.d
    if d.get("ahold") or d.get("tether") or d.get("crown"):
        return True, None
    if d.get("species") == SPECIES and not masked(n):
        return True, "busy"
    return False, None


def name_for(n):
    """The name people see over an alien's head: its designation in its true form, the Mask's name while masked."""
    h = n.d.get("hollow") or {}
    if n.d.get("species") == SPECIES and h.get("form") != "mask":
        return h.get("desig") or n.name
    return None


# ====================================================================== the browser
def snapshot(mgr, n, e):
    """Fields of the ents snapshot for the Hollow's people and the people they hold."""
    d = n.d
    if d.get("species") == SPECIES:
        h = d.get("hollow") or {}
        if h.get("form") != "mask":
            e["al"] = 1
            e["cst"] = h.get("caste")
            e["name"] = h.get("desig") or e.get("name")
            e["act"] = None if e.get("act") else None
            if h.get("cloak"):
                e["cloak"] = round(clamp(float(h.get("cloak", 0.0))), 2)
        return
    if not n.alive:
        return
    H = H_of(mgr)
    if d.get("ahold") and H is not None:
        try:
            e["hold"] = H.devices.snap(n)
            e["pose"] = "hold"
            e["held"] = None
        except Exception:
            errors.report("the Hollow: a held snapshot", who=n.id)
    tt = d.get("tether")
    if tt:
        e["lead"] = [tt.get("by"), round(float(tt.get("len", 4.2)), 2), 1 if tt.get("sling") else 0]
        if tt.get("sling"):
            awake = not n.body.unconscious
            m = tt.get("m") if awake and tt.get("m") in ("struggle", "panic") else "limp"
            e["hold"] = {"k": "sling", "m": m, "sg": 0.6 if awake else 0.0, "sa": 0.5 if awake else 1.0, "ey": 1.0 if awake else 0.0}
            e["pose"] = "hold"
    bm = d.get("beam")
    if bm:
        e["hold"] = {"k": "beam", "m": "struggle" if not n.body.unconscious else "limp",
                     "sg": 0.0 if n.body.unconscious else 0.7, "sa": 1.0 if n.body.unconscious else 0.2,
                     "ey": 0.0 if n.body.unconscious else 1.0, "lift": round(float(bm.get("lift", 0.0)), 2)}
        e["pose"] = "hold"
    cr = d.get("crown")
    if cr:
        e["crown"] = [round(clamp(float(cr.get("grip", 0.8))), 2), round(clamp(float(cr.get("pulse", 0.0))), 2)]
    med = d.get("med") or {}
    if med.get("mark"):
        e["mark"] = 2 if med.get("mark") == "scar" else 1


def appearance(n, app):
    """NPC.appearance(): the true form for the browser (alien.js), or the Mask's tell."""
    d = n.d
    if d.get("species") != SPECIES:
        return app
    h = d.get("hollow") or {}
    if h.get("form") == "mask":
        m = h.get("mask") or {}
        app["mask"] = {"tell": round(clamp(1.0 - float(m.get("integrity", 1.0)) * 0.85), 2)}
        return app
    caste = h.get("caste") or "drone"
    app["alien"] = {"form": "true", "caste": caste, "rank": CASTES.get(caste, (1,))[0], "hue": HOLLOW_GREEN,
                    "seed": hash64(n.id, "alien") % 100000, "variant": h.get("variant")}
    app["glow"] = HOLLOW_GREEN
    app["hairstyle"] = {"style": "bald"}
    app["outfit"] = {}
    app["makeup"] = None
    app["form"] = "skinny"
    return app


# ====================================================================== perception
def percept(mgr, n, o, pc):
    """Fields on a person percept for what the Hollow are (and hold): 'hollow' (a true form in sight), 'mask' (a Mask: the
    tell 0..1, for suspicion), 'held' (a woman in one of their machines), 'taken' (one of the hive's captives loose)."""
    d = o.d
    if d.get("species") == SPECIES:
        h = d.get("hollow") or {}
        if h.get("form") == "mask":
            m = h.get("mask") or {}
            pc["mask"] = round(clamp(1.0 - float(m.get("integrity", 1.0))), 2)
        else:
            pc["hollow"] = h.get("caste") or "drone"
            cl = float(h.get("cloak", 0.0) or 0.0)
            if cl > 0:
                pc["cloak"] = round(cl, 2)
        try:
            from . import alien_mind as AM
            AM.percept(mgr, n, o, pc)
        except Exception:
            pass
        return
    if d.get("ahold"):
        pc["held"] = d["ahold"].get("kind")
        pc["held_by"] = d["ahold"].get("by")
    elif d.get("tether"):
        pc["held"] = "tether"
        pc["held_by"] = d["tether"].get("by")
    elif d.get("crown"):
        pc["held"] = "crown"
        pc["held_by"] = d["crown"].get("by")
    if d.get("taken"):
        pc["taken"] = (d.get("taken") or {}).get("hive")


def cloak_of(o):
    """How thick a Stalker's cloak is right now (0..1; 0 for anyone else): npcs perception and its witnesses see it
    that much less (sight * (1 - cloak))."""
    try:
        return clamp(float(((o.d.get("hollow") or {}).get("cloak")) or 0.0))
    except (TypeError, ValueError, AttributeError):
        return 0.0


def seen_by(mgr, n, now):
    """After a person's perception pass: hand what they saw of the Hollow to the town watch (terror, suspicion, hope), and
    to someone they once held, the flashback it brings (captive_mind.flashback)."""
    H = H_of(mgr)
    if H is None:
        return
    fn = getattr(H.watch, "perceived", None) if H.watch is not None else None
    scar = n.d.get("hollow_scar") if not n.d.get("taken") else None
    for pc in getattr(n, "percepts", ()) or ():
        if pc.get("kind") != "person":
            continue
        if not (pc.get("hollow") or pc.get("mask") is not None or pc.get("held") or pc.get("taken")):
            continue
        if fn is not None:
            try:
                fn(n, pc, now)
            except Exception:
                errors.report("the Hollow: what someone saw", who=n.id)
        if scar and (pc.get("hollow") or (pc.get("mask") or 0.0) > 0.5):
            try:
                from . import captive_mind as CM
                CM.flashback(H, n, "alien" if pc.get("hollow") else "mask", pc.get("id"))
            except Exception:
                errors.report("the Hollow: a flashback", who=n.id)


# ====================================================================== doors, cages, goods
def hive_door(world, x, y, z):
    return world.get(x, y, z) == HOLLOW_DOOR


def door_key(mgr, n, x, y, z):
    """has_key: the hive's own people open its seal-doors (and whoever carries its sigil)."""
    if not hive_door(mgr.s.world, x, y, z):
        return None
    if n.d.get("species") == SPECIES:
        return True
    cr = n.d.get("crown")
    if cr and float(cr.get("will", 0.0) or 0.0) < float(cr.get("grip", 0.8) or 0.8):
        return True                             # (the hive walks its thralls through its doors - while the crown has her)
    try:
        if n.inv.has("hive_sigil"):
            return True
    except Exception:
        pass
    return False


def cage_blame(mgr, n):
    """situation: who shut her in, when the room is locked.  In a hive: the hive (the alien that brought her, else its
    Cantor), never the player.  None: not a hive (the caller keeps its own rule)."""
    H = H_of(mgr)
    if H is None or not H.hives:
        return None
    hive = H.hive_at(n.pos, pad=16.0)                 # (the hive's reach + 16: v1 60, v2 its farthest hall's + 16)
    if hive is None:
        return None
    tk = n.d.get("taken") or {}
    return tk.get("by") or hive.get("cantor") or ("hive:" + hive["id"])


def item_ok(mgr, n, owner):
    """interesting_item: the hive's goods (on its belts, in its vaults) are nobody's to pick up - least of all a captive's."""
    return not (isinstance(owner, str) and owner.startswith("hive:"))


# ====================================================================== deaths and other ends
def on_death(mgr, n):
    H = H_of(mgr)
    if H is None:
        return
    try:
        d = n.d
        fl = getattr(n, "hollow_floor", None)
        from .devices import FLOOR_WATCH
        if fl and H.now() - float(fl[0]) < FLOOR_WATCH:
            # (the vital floor let her out of a device a little before: a body past saving when it came - or a gap in
            #  the floor; either way said aloud, once a kind - docs/hollow.md "The safety layer")
            errors.note(("hollow-death-after-floor", fl[1]), "[hollow] %s died (%s) %.0f clock s after the vital floor let her "
                        "out of a %s (%s%s)" % (n.id, getattr(n.body, "cause_of_death", None), H.now() - float(fl[0]), fl[1],
                                                fl[2], ", a step from death" if fl[3] else ""))
        if d.get("ahold"):
            H.devices.release(n, "death")
        d.pop("tether", None)
        d.pop("crown", None)
        d.pop("beam", None)
        if d.get("species") == SPECIES:
            h = d.get("hollow") or {}
            hive = H.hives.get(h.get("hive"))
            haul = h.get("haul") or []
            for it in haul:
                try:
                    mgr.s.entities.drop(it, (n.pos[0], n.pos[1] + 0.6, n.pos[2]))
                except Exception:
                    pass
            h["haul"] = []
            if hive is not None:
                if n.id in hive.get("units", []):
                    hive["units"].remove(n.id)
                if hive.get("cantor") == n.id:
                    hive["cantor"] = None
                    H.log("The Cantor of %s is dead." % hive["name"], hive["id"])
                    try:
                        from . import holds as HOLDS
                        for o in list(mgr.active.values()):
                            if (o.d.get("crown") or {}).get("hive") == hive["id"]:
                                HOLDS.crown_off(H, o, why="cantor")
                    except Exception:
                        errors.report("the Hollow: crowns failing")
                hive["alarm"] = clamp(hive.get("alarm", 0.0) + 0.5)
            # the tethers it held fall slack
            for o in list(mgr.active.values()):
                if (o.d.get("tether") or {}).get("by") == n.id:
                    try:
                        from . import holds as HOLDS
                        HOLDS.tether_off(H, o, why="holder_dead")
                    except Exception:
                        o.d.pop("tether", None)
            sm = mgr.index.get(n.id)
            if sm is not None:
                sm.pop("ax", None)
        else:
            tk = d.get("taken") or {}
            hive = H.hives.get(tk.get("hive"))
            if hive is not None and n.id in hive.get("captives", []):
                hive["captives"].remove(n.id)
            sm = mgr.index.get(n.id)
            if sm is not None:
                sm.pop("ax", None)
    except Exception:
        errors.report("the Hollow: a death", who=getattr(n, "id", None))


def detail(mgr, nid, n, out):
    """npc_inspect (F6): the ship button's state; what the hive has done to her (or what it is)."""
    H = H_of(mgr)
    if H is None:
        return
    try:
        out["ufo"] = H.ufo_check(nid)
    except Exception:
        out["ufo"] = {"ok": False, "why": "unavailable", "hive": None}
    d = n.d if n is not None else (mgr.load_record(nid) or {})
    if d.get("species") == SPECIES:
        h = d.get("hollow") or {}
        out["hollow"] = {"caste": h.get("caste"), "desig": h.get("desig"), "form": h.get("form"), "hive": h.get("hive"),
                         "task": (h.get("task") or {}).get("k"), "mask": (h.get("mask") or {}).get("integrity"),
                         "drives": h.get("drives"), "haul": len(h.get("haul") or [])}
    elif d.get("taken") or d.get("ahold") or d.get("med"):
        tk = d.get("taken") or {}
        ah = d.get("ahold") or {}
        out["hollow"] = {"hive": tk.get("hive"), "stage": tk.get("stage"), "how": tk.get("how"), "since": tk.get("t"),
                         "device": ah.get("kind"), "mode": ah.get("m"), "med": d.get("med"), "crown": bool(d.get("crown")),
                         "tether": bool(d.get("tether"))}
        if n is not None and (d.get("tether") or d.get("crown")):
            try:
                from . import holds as HOLDS
                out["hollow"]["hold"] = HOLDS.describe(H, n)
            except Exception:
                pass


# ====================================================================== words
def persona(npc, ctx):
    """The language model's clause for one of the Hollow or someone they hold (social.persona_prompt)."""
    d = npc.d
    try:
        if d.get("species") == SPECIES:
            from . import alien_mind as AM
            fn = getattr(AM, "persona_clause", None)
            return fn(npc, ctx) if fn else ""
        from . import captive_mind as CM
        fn = getattr(CM, "persona_clause", None)
        return fn(npc, ctx) if fn else ""
    except Exception:
        errors.report("the Hollow: a persona clause", who=npc.id)
        return ""


def reply(rng, npc, text, ctx, player):
    """A template answer (no language model) for one of the Hollow or someone they hold; None: the ordinary one."""
    d = npc.d
    try:
        if d.get("species") == SPECIES:
            from . import alien_mind as AM
            fn = getattr(AM, "reply", None)
        else:
            from . import captive_mind as CM
            fn = getattr(CM, "reply", None)
        return fn(rng, npc, text, ctx, player) if fn else None
    except Exception:
        errors.report("the Hollow: a reply", who=npc.id)
        return None


# ====================================================================== the NPC menu (npcs.py npc_interact / _player_action)
def menu(mgr, n):
    """(menu entries, labels) for someone the Hollow holds or one of them; None for anyone else."""
    d = n.d
    if d.get("ahold"):
        from .devices import KINDS
        k = KINDS.get(d["ahold"].get("kind"))
        return (["talk", "free", "device", "thoughts", "inventory", "favorite", "insult", "attack"],
                {"free": getattr(k, "free_label", "Free her"), "device": "Device"})
    if d.get("tether") or d.get("crown"):
        try:
            from . import holds as HOLDS
            label = HOLDS.free_label(n)
        except Exception:
            label = None
        label = label or ("Break the tether" if d.get("tether") else "Prise the crown off")
        return (["talk", "free", "thoughts", "inventory", "favorite", "attack"], {"free": label})
    if d.get("species") == SPECIES:
        if masked(n):
            return (["talk", "give", "compliment", "insult", "push", "attack", "thoughts", "inventory", "favorite"], {})
        return (["talk", "thoughts", "inventory", "attack"], {})
    return None


def greet(mgr, n):
    try:
        from . import captive_lines as CL
        return CL.pick(mgr, "greet", n)
    except Exception:
        return "Please... please help me."
