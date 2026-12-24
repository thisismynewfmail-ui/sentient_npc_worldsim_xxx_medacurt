"""Where the androids reach into the rest of the game (docs/androids.md "Hooks").

The existing systems call these small functions - each call site is a guarded line or two - so that what is particular to an
android is decided here and in the files round it, not scattered through npcs.py, brain.py, social.py and the rest:

* `make`: a record becomes an NPC or an AndroidNPC;  `kept`: the generic activation, a town's background life, traders and
  journeys leave them alone (manager.py brings them in; nothing happens to one behind the player's back);
* `update`: a head, a body with no way to move, one in a machine or in somebody's arms is the manager's, not the brain's;
* `brain` / `own` / `human`: what an android may do, what it does that people don't (acts.py), what people do about one (people.py);
* `percept`, `snapshot`, `after_hit`, `chat_act`, `small_talk`, `death`: senses, the wire, blows, words, ends;
* `refused`: machines made for living bodies (the Display Stand, the Breeder, the Hollow's) do not take one.
"""
import math

from ..core import errors
from ..life.npc import NPC
from . import is_android, HEAD, SLOT_NAMES
from . import catalog as K
from . import lines as X
from . import parts as P
from . import persona as AP
from . import pronoun as PN
from .person import AndroidNPC


def make(d):
    return AndroidNPC(d) if d.get("android") else NPC(d)


def M(mgr):
    return getattr(mgr.s, "androids", None)


def kept(sm):
    return bool(sm and sm.get("andr"))


def at_its_post(n):
    """One of those who run a reclamation plant (plant/staff.py): what goes on in the streets is nothing to them, they are indoors, and there is always
    one more on the line."""
    return bool(n.d.get("android") and n.d["android"].get("works"))


def summary(sm, d):
    """Its line in the index (npcs.py _summary)."""
    if d.get("android"):
        ad = d["android"]
        sm["andr"] = 1
        ps = ad.get("parts") or {}
        t = ps.get("torso")
        sm["thing"] = bool(ad.get("at") or ad.get("carried") or ad.get("pl") or ad.get("cube") or t is None or (P.has_legs(t) and not any((t.get("on") or {}).values())))
        for k, q in (("wk", "works"), ("inp", "pl")):                     # (one of those who work in a plant: plant/staff.py;  one that is in one)
            if ad.get(q):
                sm[k] = ad[q]
            else:
                sm.pop(k, None)
        sm["carrier"] = ad.get("carried")
        sm["acls"] = ad.get("cls")
        if ad.get("own") and not str(ad["own"]).startswith("town:"):
            sm["aown"] = ad["own"]                                    # (whose it is: somebody's, or the player's)
        else:
            sm.pop("aown", None)
        if ad.get("beat"):
            sm["beat"] = ad.get("round", "sweep")                    # (it has a round of its own: rounds.py)
        else:
            sm.pop("beat", None)
        if t is not None and t.get("c") == "errand":
            sm["chassis"] = K.model("errand", t["m"])["key"]          # (which of the yard machines it goes about on)
        else:
            sm.pop("chassis", None)
        if ad.get("at") and not ad["at"].get("p"):
            sm["unlaid"] = 1                       # (its machine goes up with the ground it stands on: manager._lay_plants)
    return sm


def update(mgr, n, dt, gh, now):
    m = M(mgr)
    return m.update(n, dt, gh, now) if m is not None else False


def eye_of(n, crouched=False):
    """How high its eyes are off its feet (a person's: life/npc.py eye_height; one of the Hollow in its true form: 1.62, crouched 1.25)."""
    if is_android(n):
        return n.eye_h
    if n.d.get("species"):
        return 1.25 if crouched else 1.62
    return n.eye_height(crouched)


# ====================================================================== the brain
def schedule(n, out):
    """No nights, no days off, no meals."""
    out["night"], out["meal"] = False, False
    out["working"] = bool(n.profession) and bool((n.d.get("job") or {}).get("key"))
    return out


def brain(br, ctx, n, out, add, sch):
    """Before anything a person might want: what an android cannot get out of.  True: these are all its candidates."""
    if not is_android(n):
        return False
    from . import acts
    try:
        return acts.bound(br, ctx, n, out, add, sch)
    except Exception:
        errors.report("an android's bounds", who=n.id)
        return False


def own(br, ctx, n, out, add, sch):
    """...and after: what it does that people don't."""
    if not is_android(n):
        return
    from . import acts
    try:
        acts.candidates(br, ctx, n, out, add, sch)
    except Exception:
        errors.report("an android's candidates", who=n.id)


def bounds(br, ctx, n, out):
    """Last of all: one that belongs to somebody does not run from them, go for them, or break out (bond.py)."""
    from . import bond
    try:
        bond.bounds(n, ctx, out)
    except Exception:
        errors.report("whose an android is", who=n.id)


def instead(br, ctx, n, act):
    """...nor when something else tells it to (ai/brain.py switch): what it does in place of that, or None."""
    from . import bond
    from . import errand
    try:
        return errand.instead(n, bond.instead(n, act, ctx), ctx)
    except Exception:
        errors.report("whose an android is", who=n.id)
        return act


def knows_better(mgr, n, held, now):
    """Somebody held in something asks one that is the player's for help (ai/display_mind.py respond).  True: it has answered as one does
    that belongs to whoever put them there - and that is all that comes of it."""
    from . import bond
    if not is_android(n) or not bond.kept(n, mgr):
        return False
    soft = K.CLASS[n.ad["cls"]]["feel"] * n.phen["temper"].get("empathy", .4) > 0.3
    AP.say(mgr, n, "kb_soft" if soft else "kb_plain", force=True, who=held.d["first"], owner=mgr.name_of(n.ad["own"]))
    n.look = ("ent", held.id)
    n.mind.feel("guilt", 0.3 if soft else 0.05, held.id, "%s asked me, and I know better" % held.d["first"], None, now)
    held.mind.feel("sadness", 0.2, n.id, "%s could reach the switch, and would not" % n.d["first"], None, now)
    held.mind.adjust(n.id, trust=-0.05)
    return True


def human(br, ctx, n, out, add, sch):
    """What people do about the androids they see."""
    if is_android(n) or M(ctx) is None or not M(ctx).ids:
        return
    from . import people
    try:
        people.candidates(br, ctx, n, out, add, sch)
    except Exception:
        errors.report("a person's candidates about androids", who=n.id)


# ====================================================================== senses and the wire
def percept(mgr, n, o, pc):
    """How somebody sees an android: what it is, what shape it is in - never "undressed", never a corpse while it is somebody."""
    pc["android"] = o.ad["cls"]
    pc["form"] = "machine" if o.ad.get("at") else o.form()
    pc["immodest"] = 0.0
    pc["dark"] = bool(o.body.unconscious)
    pc["worn"] = round(1.0 - o.body.health(), 2)
    if o.ad.get("carried"):
        pc["held_by"] = o.ad["carried"]
    st = o.ad.get("stolen")
    if st and str(st[0]) == n.id and pc.get("dist", 99.0) < 12.0 and mgr.brains.get(n.id) is not None:
        # one's own, that was taken: that stops anybody in their tracks, whatever they were on their way to (recall.py: once in a day or so)
        from . import recall
        if recall.would_ask(n, o, mgr.now()):
            n.recall_t = 0.0
            n.next_think = min(getattr(n, "next_think", 0.0), mgr.now())


def snapshot(mgr, n, o):
    """The fields of a snapshot an android has besides a person's."""
    ad, b = n.ad, n.body
    a = {"f": n.form(), "l": b.gait(), "c": round(b.charge, 2), "g": round(b.glitch, 2)}
    at = ad.get("at")
    if at:
        a["m"] = at["m"]
        a["b"] = list(at["p"])
        a["d"] = at["f"]
    if ad.get("carried"):
        a["car"] = ad["carried"]
        if ad.get("dark"):
            a["dk"] = 1
    if n.thing and not at:
        a["r"] = [round(n.tilt[0], 2), round(n.tilt[1], 2)]
        if not n.on_ground or abs(n.vel[0]) + abs(n.vel[2]) > 0.05:
            a["v"] = [round(v, 2) for v in n.vel]
    if ad.get("pl"):
        a["pl"] = ad["pl"]                             # (on a hook, on a belt, in a machine: the plant draws it - web/js/android/plant)
    if ad.get("blind"):
        a["bl"] = 1
    if ad.get("rig"):
        a["rs"] = {k: 1 for k, on in (("hood", ad.get("hood")), ("lit", (ad.get("lit") or 0) > mgr.now()), ("set", ad.get("set")), ("sprung", ad.get("sprung"))) if on}
    if b.heat > 0.5:
        a["h"] = round(b.heat, 2)
    if ad.get("wired"):
        a["w"] = 1
    if ad.get("gr"):
        a["gr"] = ad["gr"]                             # (how far against its will, and in what way: bond.py)
    if n.__dict__.get("_sp") and not n.thing:
        a["sp"] = n._sp                                # (a yard machine: up a wall, somebody in its ribs, how much hangs on its rail: errand.py)
    pod = n.d.get("pod")
    if pod:
        a["pod"] = 1
    arms = [it for it in n.inv.slots if it and it.get("pl")] if n.held else ()
    if len(arms) > 1:
        a["ar"] = [arms[0]["k"], min(9, sum(int(it.get("n", 1)) for it in arms))]      # (an armful)
    o["ad"] = a
    o["sex"] = n.phen.get("sex", "f")
    if n.thing:
        o["anim"], o["pose"] = "head", None
        o["sit"] = o["sleep"] = False
    if o.get("uncon") and not n.thing:
        o["anim"] = "unconscious"


def worn_rig(mgr, n, o):
    """Somebody with a head in something about them - a lantern, a frame on their back (rig_folk.py): what, for the browser to hang on them."""
    m = M(mgr)
    w = m.rigs.wearers.get(n.id) if m is not None else None
    if w:
        o["rg"] = w


def open_rig(mgr, conn, n):
    m = M(mgr)
    return m is not None and m.rigs.window(conn, n)


def rig_item(mgr, n):
    """What the player can turn to besides whoever is wearing it: the words on the button, or None."""
    m = M(mgr)
    w = m.rigs.wearers.get(n.id) if m is not None else None
    if not w:
        return None
    from .rig_table import RIGS
    return "Talk to the %s" % RIGS[w[2]]["label"].lower()


def shown(mgr, o, n):
    """Is that head out in the open on whoever has it - in their hands, or in what they have about them?  (Everything else they carry is in a bag.)"""
    m, i = M(mgr), n.id
    w = m.rigs.wearers.get(o.id) if m is not None else None
    if w and w[0] == i:
        return True
    return o.held == HEAD and in_hand(o, w) is not None and in_hand(o, w).get("aid") == i


def in_hand(o, worn=None):
    """Which of the heads and parts they have it is that they are holding."""
    return next((it for it in o.inv.slots if it and it.get("k") == o.held and it.get("look") and not (worn and it.get("aid") == worn[0])), None)


def stowed(n):
    """A head that is shut up in somebody's bag, or in a box: nobody sees it, and it is not drawn (npcs.py: who is looked at, and what the browsers
    are sent)."""
    c = n.ad.get("carried") if is_android(n) else None
    return bool(c) and (c == "box" or bool(n.ad.get("dark")))


def held_look(mgr, n, o):
    """Somebody with a part or a head in their hands: what it looks like (the browser draws it there)."""
    k = n.held
    if k not in (HEAD, "android_part"):
        return
    m = M(mgr)
    it = in_hand(n, m.rigs.wearers.get(n.id) if m is not None else None)
    if it is not None:
        o["hh"] = [it.get("aid"), it["look"], it.get("body")]


# ====================================================================== blows
def after_hit(mgr, tid, res, by, now):
    """After a blow has landed on one (npcs.py attack): limbs that let go fall where they are; a head sent flying; its looks."""
    n = mgr.active.get(tid)
    m = M(mgr)
    if n is None or m is None or not is_android(n):
        return
    ev = res.get("events") or []
    p0 = mgr.entity_pos(by)
    yaw = math.atan2(-(n.pos[0] - p0[0]), -(n.pos[2] - p0[2])) if p0 else 0.0
    for e in [e for e in ev if e.startswith("sever:")]:
        m.sever(n, e[6:], by)
    if n.thing and not n.ad.get("at") and not n.ad.get("carried"):
        k = min(1.0, 0.25 + float(res.get("dmg") or 0.0) / 30.0)
        m.kick(by, n, k, yaw, line=False)
    if "spark" in ev or any(e.startswith("sever:") for e in ev):
        m.look_changed(n)
    if "spark" in ev or res.get("dt") == "shock":
        mgr.s.app.broadcast({"t": "fx", "kind": "andr", "a": "spark", "id": n.id, "pos": [round(v, 2) for v in n.pos], "k": round(n.body.glitch, 2),
                             "cls": n.ad["cls"], "zap": res.get("dt") == "shock", "part": res.get("part")})
    if "dark" in ev:
        m.went_dark(n)
        return
    if n.body.unconscious:
        return
    if res.get("dt") == "shock":
        AP.say(mgr, n, "zapped", 0.95, force=True)
        n.mind.feel("fear", 0.35 + 0.35 * n.body.glitch, by, "the current went through me", None, now)
        n.mind.remember(now, "shocked", "%s put a current through me" % mgr.name_of(by), by, [round(x) for x in n.pos], -0.9, 0.9, tags=["android", "violation"])
    elif not any(e.startswith("sever:") for e in ev):
        AP.say(mgr, n, "hit", 0.5)
    m._sync(n)


def owned_here(mgr, n):
    """Is it the player's?  Then a shut door is only a door: it does not take itself for a prisoner (ai/situation.py)."""
    if n.ad.get("own") != mgr.s.player.id:
        return False
    if n.d.get("captive") or getattr(n, "situ", None):
        n.d.pop("captive", None)
        n.situ = None
    return True


def said(mgr, who, name, text, pos):
    """Something was said aloud, by anybody.  Now and then there is somebody in the wall (dark.py: the Walled Ear)."""
    m = M(mgr)
    if m is not None and text and m.devices.ears:
        m.devices.heard(who, name, str(text), pos, mgr.now())


def overseen(mgr, n):
    """How much more gets made with a lamp over the bench that counts (dark.py: the Overseer)."""
    m = M(mgr)
    return m.devices.overseen(n) if m is not None and m.devices.watch else 1.0


def cover(mgr):
    """What the player is holding between themselves and a blow (rigs.py), or None: nothing."""
    m = M(mgr)
    return m.rigs.cover if m is not None and (m.rigs.belt.get("shield") or m.rigs.belt.get("frame")) else None


def cover_of(mgr, n):
    m = M(mgr)
    return m.rigs.theirs(n) if m is not None and n.id in m.rigs.wearers else None


def spares(mgr, an, now):
    m = M(mgr)
    return m is not None and "shield" in m.rigs.belt and m.rigs.spares(an, now)


def loud(mgr, src):
    m = M(mgr)
    return m.rigs.loud() if m is not None and src == mgr.s.player.id else 1.0


def till(s, way, key=None, aloud=False):
    """What a reckoner on the player's belt, or the shopkeeper's, does to a price (econ/market.py): way 1 buying, -1 selling."""
    m = getattr(s, "androids", None)
    return m.rigs.till(way, key, aloud) if m is not None else 1.0


def held(mgr, n):
    """Is the player's hand on it (its window open)?  Then it stops, whatever it was doing (npcs.py wont_stop_for_player)."""
    m = M(mgr)
    return m is not None and m.menu.held(n)


def spoken_to(mgr, n, text, conn):
    """Said to one that cannot answer (npcs.py player_talk).  True: seen to."""
    m = M(mgr)
    return bool(m is not None and n.body.unconscious and m.menu.into_the_dark(conn, n, text, mgr.now()))


def detail(mgr, nid, n):
    """For the overseer's view and the inspector (npcs.py detail): what its own window shows."""
    m = M(mgr)
    if m is None or not is_android(n) or nid not in mgr.active:
        return {}
    try:
        st = m.menu.state(n)
        st.pop("app", None)
        return {"android": st, "sex": "f" if PN.she(n) else "none"}          # (n.sex is what asks after kin and children: nobody's business here)
    except Exception:
        errors.report("inspecting an android", who=nid)
        return {}


def saw(mgr, n, crime, culprit, victim, pos, now):
    """It saw that done (npcs.py witness)."""
    m = M(mgr)
    if m is not None and is_android(n):
        try:
            m.wits.crime(n, crime, culprit, victim, pos, now)
        except Exception:
            errors.report("an android seeing a crime", who=n.id)


def shoved(mgr, n, by, now):
    """Pushed (npcs.py _player_action)."""
    m = M(mgr)
    if m is not None and is_android(n) and not n.body.unconscious:
        m.wits.meet(n, "shoved", by, mgr.entity_pos(by) or n.pos, now)


# ====================================================================== words
def chat_act(mgr, n, act, conn):
    """What an android agreed to in conversation (npcs.py _chat_act).  None: as with anybody."""
    p = mgr.s.player
    m = M(mgr)
    said = getattr(n, "_chat_query", None)
    if said and getattr(n, "_heard", None) != said and act in (None, "none", "nod"):
        from . import duty
        duty.heard(n, mgr, p.id, said, mgr.now())      # (a language model spoke for it: what was asked of it is weighed and taken on all the same)
    if n.thing:
        # no legs, no hands: going along means being carried
        if act == "follow":
            n.ad["willing"] = p.id
        return "none" if act not in ("laugh", "cry", "nod") else act
    if act == "follow":
        own = n.ad.get("own")
        n.d["job_was"] = n.d.get("job") or n.d.get("job_was")
        n.d["job"] = None
        n.ad.pop("post", None)
        n.ad["was"], n.ad["orders"] = None, []
        if own != p.id and m is not None:
            m.take_over(n, p.id, own, n.pos, how="won")
        AP.hist(n, mgr.now(), "went along with %s" % p.name)
    elif act in ("stop_following", "wait_here") and n.ad.get("own") == p.id and not n.ad.get("post"):
        from . import duty
        duty.assign(n, mgr, p.id, mgr.now(), quiet=True)       # (left somewhere: it keeps it, whatever it is)
        return None
    elif act in ("leave", "go_home", "flee", "attack") and n.ad.get("own") == p.id and n.ad.get("bond"):
        return "none"                                         # (it is theirs: it says so, and stays)
    elif act == "go_home" and n.d.get("job_was"):
        n.d["job"] = n.d.pop("job_was")
        if n.id in p.party:
            p.party.remove(n.id)
        n.d["party"] = False
        mgr.index[n.id]["party"] = False
        return "go_home"
    elif act == "give_gift":
        return None
    return None


def in_talk(mgr, *who):
    """Is one of them in the middle of a word with one of its own (kin.py)?  Then there is no small talk with it."""
    m = M(mgr)
    return m is not None and bool(m.kin.talks) and any(is_android(q) and m.kin.talking(q) for q in who)


def small_talk(mgr, a, b):
    """A line of an android's own in a chat with somebody (npcs.py conversation_turn), and what the other makes of it.  None: a's
    no android."""
    if not is_android(a):
        return None
    rng = mgr.rng
    kin = is_android(b)
    if kin and b.thing:
        key = "kin_head"
    elif kin and b.body.health() < 0.55:
        key = "kin_hurt"
    else:
        key = rng.choice(("idle", "about_work", "greet_friend", "serve" if (a.d.get("job") or {}).get("store") else "idle"))
    line = X.garble(rng, X.pick(rng, a, key, who=b.d["first"], town=mgr.town_name(a)), a.body.glitch) or "..."
    mgr.say(a, line)
    if kin:
        b.mind.adjust(a.id, like=0.03, trust=0.03)
        a.mind.adjust(b.id, like=0.03, trust=0.03)
        return X.pick(rng, b, rng.choice(("greet_friend", "idle")), who=a.d["first"])
    like = 0.02 + 0.02 * b.tags.get("kind", 0) - 0.03 * b.tags.get("rude", 0)
    b.mind.adjust(a.id, like=like, familiarity=0.03)
    return rng.choice(["Ha. Listen to it.", "Is that so?", "They've got you talking, have they?", "Hm. Good point, actually.", "You're a funny one."]) if rng.random() < 0.7 else None


def death(mgr, n, cause, killer=None):
    """Nothing kills one but the press: whatever else would have (a fall, a fire, an unseen hand) breaks the head instead, and
    whoever is in it waits in the dark for somebody to have it mended.  True: seen to."""
    if not is_android(n):
        return False
    m = M(mgr)
    h = n.part("head")
    if h is not None:
        h["q"], h["hp"] = 0, 1.0
    n.body.alive, n.body.cause_of_death = True, None
    n.body.unconscious = True
    AP.hist(n, mgr.now(), "head broken (%s)" % (cause or "nobody knows how"))
    if m is not None:
        m.went_dark(n)
    return True


def refused(d):
    """Is this one an android, for the machines that only take the living?"""
    d = d if isinstance(d, dict) else getattr(d, "d", None) or {}
    return bool(d.get("android") or d.get("andr"))


def client_item(it):
    """What the browser is told of a part lying about (sim/entities.py snapshot)."""
    out = {}
    if it.get("look"):
        out["look"] = it["look"]
    if it.get("body"):
        out["body"] = it["body"]
    return out


__all__ = ["shown", "stowed", "make", "kept", "summary", "update", "eye_of", "schedule", "brain", "own", "bounds", "instead", "human", "percept", "snapshot", "held_look", "after_hit", "saw", "shoved", "held", "spoken_to", "owned_here", "detail", "chat_act",
           "small_talk", "death", "refused", "client_item", "is_android", "SLOT_NAMES"]
