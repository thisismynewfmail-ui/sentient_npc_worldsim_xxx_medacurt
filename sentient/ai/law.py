"""What a guard does about somebody they have seen do something, or have been told about (npcs.py witness, confront).

What a guard carries kills, and most of what people do is not worth killing them for.  So they draw it, shout, and keep it on
them; when the hands are up they come closer step by step, take back what was taken, take the fine, and let them go.  Whoever
runs is run after - "Stop!", once a shot over their head - and is let go when they are out of sight, unless somebody has died of
it.  Whoever holds a weapon is told to let go of it, and whoever goes on hitting somebody with the guard's weapon on them has it
used on them.  Two who are at it with their fists hear one shot in the air first.  A child who has pocketed something gets a
talking-to, and no weapon comes out for that.

    answer(mgr, guard, who, crime, now)   what this guard does about it (False: nothing here fits, and it is a fight)
    took(mgr, who, item, owner, now)      somebody has taken what was not theirs (so that it can be taken back)
    keep(mgr, guard, inst, owner, now)    a weapon that lay about, taken in: it goes back to whoever it belongs to (Returns)
    struck(mgr, a, v, dead, now)          one of the townspeople has hit another: who began it, and who saw it?
    Arrest                                the action (a Brandish: everything that knows a weapon held on somebody knows this one)

The Hollow are nobody this is for: whoever sees one of them does what they always did."""
import math
import random

from ..core import errors
from ..core.rng import clamp
from ..items import items as I
from ..items import weapongen as WG
from . import actions as A
from . import gunpoint as GP
from . import handling as HD
from . import melee as ML
from . import society as SOCIETY
from . import weaponmind as WM
from .gunpoint_lines import LINES

UNIFORM = GP.UNIFORM
# how much is at stake: 0 a word and a fine, 1 somebody has been hurt or threatened, 2 robbed at the point of a weapon, 3 a life
BRAWL = "brawling"                                       # (blows from somebody who had their reasons: broken up, and no more said)
GRAVE = {"assault": 1, SOCIETY.THREAT: 1, SOCIETY.ROBBERY: 2, "kidnapping": 3, "torture": 3, "murder": 3}

LINES.update({
    "l_stop": {"any": ["Stop right there!", "Don't move!", "Hands where I can see them!", "You! Stay where you are!"],
               "theft": ["Stop! Thief!", "Put that back! Hands up!", "I saw that. Stop right there!", "That's not yours! Hands!"],
               "assault": ["Get away from them!", "Break it up! Hands up!", "Step back! Now!", "That's enough! Hands!"],
               "brawling": ["Break it up!", "That's enough! Let them be!", "Off them! Now!", "Hey! Leave them to me!"],
               "murder": ["Down! On the ground, now!", "Don't you move. Don't you dare move.", "What have you done? Hands! Now!"],
               "robbery": ["Give that back! Hands in the air!", "Not in my town! Hands up!"],
               "kidnapping": ["Let them go! Hands where I can see them!", "Take your hands off them! NOW!"],
               "torture": ["Turn that thing off! Step away from it! NOW!", "Get away from them! Hands! Let me see your hands!", "You're finished! Step away from that machine!"]},
    "l_again": {"any": ["Hands! Up! Now!", "I said stay where you are!", "Don't make me do this.", "I won't say it again.", "Easy now. Hands."]},
    "l_drop": {"any": ["Drop it! Drop it now!", "Weapon on the ground!", "Let go of it. Slowly.", "Put it down, or I put you down!"]},
    "l_run": {"any": ["Stop! Stop, I said!", "Come back here!", "Stop that one!", "Halt!", "You won't get far!"]},
    "l_air": {"any": ["The next one won't go over your head!", "That was the warning!", "Last warning! Stop!", "That's the only one you get for free!"]},
    "l_apart": {"any": ["ENOUGH! The pair of you!", "Apart! Now!", "That's enough!"]},
    "l_brawl": {"any": ["I don't care who started it.", "Next time it's a fine for the lot of you.", "Leave them to me. That's what I'm here for.", "It's finished. You hear me? Finished."]},
    "l_caught": {"any": ["Got you.", "That's far enough.", "End of the road. Hands up.", "And where did you think you were going?"]},
    "l_here": {"any": ["Come here. Slowly.", "Out of there. This way.", "To me. Now.", "Come over here, where I can reach you."],
               "up": ["Come down from there. Slowly.", "Down. I'm not climbing up after you.", "Down here. Now."]},
    "l_near": {"any": ["Easy. Nobody needs to get hurt.", "Stay just like that.", "Keep them up.", "Nice and slow.", None]},
    "l_back": {"any": ["I'll have that back.", "That isn't yours. I'll take it.", "And what's this, then? Not yours, I think."]},
    "l_fine": {"any": ["That's a fine of {coins} coins.", "{coins} coins. And think yourself lucky.", "That'll cost you {coins} coins."]},
    "l_owed": {"any": ["And you still owe {coins}. Pay it at the guardhouse.", "That leaves {coins} coins. At the guardhouse. Today, not tomorrow."]},
    "l_broke": {"any": ["Not a coin on you. Get out of my sight.", "Nothing on you? Then you can sweep the square."]},
    "l_arms": {"any": ["And the weapon. All of it.", "You won't be needing this any more.", "I'll hold on to that.", "Nobody's giving you this back."]},
    "l_go_far": {"any": ["Now get out of my sight. Everybody here will know what you did.", "Go. And pray I never see you with one in your hand again.",
                         "If it were up to me... Go. Before I change my mind."]},
    "l_go": {"any": ["Go on. Get out of here.", "Off with you. I'll be watching.", "Don't let me see you at it again.", "Move along, now."]},
    "l_lost": {"any": ["I know your face!", "Run, then! I know where you live!", "Damn it. Gone.", "That's not the end of it!"]},
    "l_cold": {"any": ["Gone. They'll turn up.", "Nobody. Hm.", "They were here. I'd swear to it.", "I'll know that face when I see it."], "rough": ["Slippery one."],
               "calm": ["Never mind. They have to eat somewhere."]},
    "l_again_you": {"any": ["There you are. Stop right there!", "You! I've been looking for you!", "I said I'd know your face!"], "calm": ["Ah. There you are."],
                    "rough": ["Thought I'd forgotten, did you?"]},
    "l_dealt": {"any": ["That's been dealt with.", "I've had a word already.", "Seen to. Thank you."]},
    "l_party": {"any": ["I didn't see that. Don't do it again.", "What are you doing? Stop it.", "Are you trying to get me thrown out of the guard?"]},
    "l_kid": {"any": ["Oi! Does that belong to you?", "Hands off what isn't yours.", "Put that back, there's a good soul.", "And what would your mother say?"]},
    "l_kid_sorry": {"any": ["Sorry...", "I was only looking...", "I didn't mean to...", "Please don't tell."]},
    "l_sorry": {"any": ["I'm sorry. I'm sorry.", "It won't happen again.", "I don't know what came over me.", "Take it. Please. Just take it."],
                "proud": ["Do you know who I am?", "You'll hear about this."], "rebellious": ["Whatever.", "Yeah, yeah."], "rough": ["Whatever.", "Are we done?"],
                "calm": ["Fair enough.", "All right. I had that coming."], "anxious": ["Please don't lock me up..."], "greedy": ["But... all of it?"]},
    # ---- a weapon that lay about, and whoever left it there
    "l_wait": {"any": ["You there! A moment!", "Hold up - I've something of yours.", "Wait a moment!"], "rough": ["Oi! You! Hold up!"], "calm": ["One moment, please."],
               "kin": ["Wait! I've something of yours."]},
    "l_yours": {"any": ["This is yours, isn't it? It was lying about.", "I think you dropped this.", "Lost something?", "I kept this for you."],
                "uniform": ["Yours, I believe. Next time I keep it.", "You left this lying in the street. Anybody could have had it.", "I've had this in keeping for you.", "Lost something?"]},
    "l_yours_hot": {"any": ["You can have this back. Have you calmed down?"],
                    "uniform": ["You can have this back. Once.", "I've had this in keeping. Are we going to have any more trouble?", "Here. It stays on your belt, or it stays with me.",
                                "Cooled down, have you? Then take it."]},
    "l_yours_dead": {"any": ["This was {them}'s. It ought to be with you.", "I kept this for you. It was {them}'s.", "I'm sorry about {them}. This is yours now."]},
    "l_mine": {"any": ["That's where it was! Thank you.", "I looked everywhere for that!", "Oh - thank you. I thought it was gone for good."], "proud": ["About time somebody found it."],
               "rough": ["Ha! There you are. Thanks."], "anxious": ["Oh thank goodness. I was so worried who had it."], "greedy": ["All there? ...Yes. Thank you."], "calm": ["Kind of you. Thank you."]},
    "l_mine_hot": {"any": ["No trouble. I promise.", "It won't happen again.", "Thank you. ...I lost my head."], "rough": ["Yeah, yeah. Thanks."], "proud": ["I should think so."],
                   "anxious": ["Yes. Yes! I mean no. No trouble."], "calm": ["Understood. Thank you."]},
    "l_full": {"any": ["Come and see me when you've a hand free.", "You've no room for it. It'll keep."]},
})


def _st(mgr):
    if getattr(mgr, "law_done", None) is None:
        mgr.law_done, mgr.law_took, mgr.law_began, mgr.law_open = {}, {}, {}, {}     # who has been dealt with, when; what they took; who struck whom first; what they are wanted for
        mgr.law_kept = {}                                 # weapons somebody has taken in: {weapon: who has it, whose it is, since when, was there trouble, whose body it lay by}
    return mgr


def _keep(d, n, t):
    """(only the last few of them)"""
    if len(d) > n:
        for k in sorted(d, key=t)[:n // 2]:
            d.pop(k, None)


def took(mgr, who, item, owner, now):
    """Somebody has taken what was not theirs."""
    if not item or not who:
        return
    w = WG.spec(item)
    _st(mgr).law_took[who] = (w["id"] if w is not None else None, item.get("k"), int(item.get("n") or 1), owner, now)
    _keep(mgr.law_took, 24, lambda k: mgr.law_took[k][4])


def whose(mgr, who, item):
    """Whose is this thing that somebody has in their hands: theirs - unless it is what they took from somebody."""
    r = getattr(mgr, "law_took", {}).get(who)
    if r is None or not item:
        return who
    w = WG.spec(item)
    return (r[3] or who) if (w["id"] == r[0] if w is not None else r[0] is None and item.get("k") == r[1]) else who


def struck(mgr, aid, vid, dead, now):
    """Somebody has hit somebody.  Hitting back is no crime, nor is a guard's own work; whoever saw who began it does what
    people do who see a thing like that (npcs.py witness: for the player's blows it has been told already).  Whoever goes
    for somebody because of what they saw them do is pulled off them, and that is all."""
    p = mgr.s.player
    a, v = mgr.active.get(aid), mgr.active.get(vid)
    if aid == vid or (a is None and aid != p.id) or (v is None and vid != p.id):
        return
    if any(x is not None and x.d.get("species") for x in (a, v)) or (a is not None and (a.profession in UNIFORM or a.age < 10)):
        return
    L = _st(mgr).law_began
    k = (aid, vid) if aid < vid else (vid, aid)
    r = L.get(k)
    if r is None or now - r[1] > 90.0:
        r = L[k] = [aid, now, -1e9]
        _keep(L, 32, lambda q: L[q][1])
    r[1] = now
    if r[0] == aid and v is not None and not dead and (a is None or not _reason(mgr, a, vid, now)):
        complains(mgr, v, aid, now)
    if a is None or r[0] != aid or (now - r[2] < 6.0 and not dead):
        return
    r[2] = now
    pos = list(v.pos if v is not None else p.pos)
    if dead or not _reason(mgr, a, vid, now):
        mgr.witness(pos, "murder" if dead else "assault", aid, vid)
        return
    for g in list(mgr.active.values()):
        if g.profession in UNIFORM and g.alive and not g.sleeping and not g.body.unconscious and math.dist(g.pos, pos) < 24.0 \
                and any(pc.get("id") == aid for pc in (g.percepts or ())):
            answer(mgr, g, aid, BRAWL, now)
            break


def complains(mgr, v, by, now):
    """Whoever it was done to has a mind to tell the watch of it themselves, once they can: by what they are like, how badly they
    were hurt, and who it was."""
    if v.age < 10 or v.profession in UNIFORM or not v.alive or any(x.get("target") == by for x in v.mind.intents.of("report")):
        return
    t, r = v.tags, v.mind.rel.get(by) or {}
    k = (0.5 + 0.35 * t.get("lawful", 0) + 0.25 * t.get("community", 0) + 0.15 * t.get("proud", 0) - 0.45 * t.get("rebellious", 0) - 0.3 * t.get("menacing", 0)
         - 0.4 * max(0.0, r.get("like", 0.0)) - (0.35 if r.get("kin") else 0.0) + (0.25 if v.body.total_bleed() > 0.5 or v.body.health() < 0.85 else 0.0))
    if k < 0.4:
        return
    mem = next((m for m in reversed(v.mind.mem.items[-20:]) if m.get("kind") == "assault" and m.get("who") == by), None)
    v.mind.intents.add("report", min(1.2, k), now, target=by, about=(mem or {}).get("id"),
                       data={"crime": "assault", "pos": [round(x) for x in v.pos], "victim": v.id}, ttl=1200.0)


def _reason(mgr, a, vid, now):
    """Have they seen this one do something, just now?  (Or is it the player, with half the town's fines owing?)"""
    if vid == mgr.s.player.id and getattr(mgr.s.player, "bounty", 0.0) >= 60.0:
        return True
    for m in reversed(a.mind.mem.items[-60:]):
        if m.get("who") == vid and "crime" in (m.get("tags") or ()) and now - m.get("t", -1e9) < 240.0:
            return True
    return False


def dealt_with(mgr, who, now, secs=240.0):
    return now - _st(mgr).law_done.get(who, -1e9) < secs


def case(mgr, who, now):
    """What this one is wanted for, if a guard has only just seen to it that they put their weapon down and nothing has come of it yet."""
    r = _st(mgr).law_open.get(who)
    return r[0] if r is not None and now - r[1] < 90.0 and mgr.law_done.get(who, -1e9) < r[1] else None


def takes_in(mgr, g, who, now):
    """The weapon is down, and there is still what they did with it (gunpoint.py wants): False if there is nothing."""
    crime = case(mgr, who, now)
    br = mgr.brains.get(g.id)
    return bool(crime) and g.profession in UNIFORM and br is not None and br.switch(Arrest(target=who, crime=crime, calm=True), mgr)


def answer(mgr, g, who, crime, now, seen=True):
    """What this guard does about it.  False: nothing here fits (one of the Hollow, a guard with nothing in their hands), and
    it is a fight."""
    p = mgr.s.player
    v = mgr.active.get(who)
    br = mgr.brains.get(g.id)
    if br is None or g.d.get("species") or (v is None and who != p.id) or (v is not None and v.d.get("species")) or g.age < 18:
        return False
    _st(mgr)
    grave = GRAVE.get(crime, 0)
    if v is not None and v.age < 14:
        _talking_to(mgr, g, v, now)
        return True
    if not seen and dealt_with(mgr, who, now):
        HD.say(mgr, g, "l_dealt", None, now)
        return True
    cur = br.current
    old = case(mgr, who, now)
    if crime != BRAWL:
        mgr.law_open[who] = (crime if old is None or GRAVE.get(old, 0) <= grave else old, now)
        _keep(mgr.law_open, 40, lambda k: mgr.law_open[k][1])
    if isinstance(cur, Arrest) and cur.target == who:
        cur.again(g, mgr, crime, now)
        return True
    if cur is not None and cur.name in ("fight", "brandish") and mgr.entity_alive(getattr(cur, "target", None)) \
            and (cur.target == who and cur.name == "fight" or cur.target != who and grave < 3):
        return True                                     # (at it already; or one at a time)
    if grave < 3 and g.d.get("party") and (who == p.id or (v is not None and v.d.get("party"))):
        HD.say(mgr, g, "l_party", None, now, by=who)       # (whoever they go about with: a word, and it stays between them)
        GP.overlay(g, "disapprove", 2.6, 0.1, now)
        return True
    h = GP._state(mgr).get(who)
    if grave >= 3 and h is not None and h.out and WM.weapon_slots(g):
        g.gp_want = ("shoot", who)                      # (somebody has died of it, and it is still in their hand: no words, until it is not)
        return True
    return br.switch(Arrest(target=who, crime=crime, seen=seen), mgr)


def after(mgr, g, now):
    """Whom this guard has a mind to go after now: the strongest reason - but whoever is gone is let be until they are seen again."""
    p = mgr.s.player
    for it in sorted(g.mind.intents.of("pursue"), key=lambda x: -x["w"]):
        d, tid = it.get("data") or {}, it.get("target")
        if d.get("cold") is None:
            return it
        if dealt_with(mgr, tid, now) or tid == p.id and getattr(p, "bounty", 0.0) < 1.0:
            g.mind.intents.drop(it)                     # (it has been settled since)
        elif any(pc.get("id") == tid and pc.get("dist", 99.0) < 16.0 for pc in (g.percepts or ())):
            d.pop("cold")
            d["again"] = 1
            return it
    return None


def cold(mgr, g, it, now, say=True):
    """Nobody to be seen where they were last: it is let be, for now."""
    tid = it.get("target")
    (g.d.get("lkp") or {}).pop(tid, None)
    it.setdefault("data", {})["cold"] = round(now, 1)
    if say:
        HD.say(mgr, g, "l_cold", None, now, force=True)
        GP.overlay(g, random.choice(("disapprove", "sag")), 1.8, 0.0, now)


def at_it(mgr, g, who):
    """Is this guard busy with that very one at this moment?  (Then nobody has to come and tell them.)"""
    br = mgr.brains.get(g.id)
    cur = br.current if br is not None else None
    return cur is not None and cur.name in ("brandish", "fight") and getattr(cur, "target", None) == who


def closed(mgr, who, pos, now):
    """Everybody about has seen it dealt with: nobody has to go and tell a guard of it any more, and the other guards can leave it."""
    for q in mgr.active.values():
        uni = q.profession in UNIFORM
        if not uni and (not q.alive or math.dist(q.pos, pos) > 26.0):
            continue
        for x in list(q.mind.intents.of("pursue" if uni else "report")):
            if x.get("target") == who:
                q.mind.intents.drop(x)


def _talking_to(mgr, g, v, now):
    """A child, and something that was not theirs."""
    told, took = getattr(v, "law_told", -1e9), _st(mgr).law_took.get(v.id)
    if now - told < (4.0 if took is not None and took[4] > told else 60.0):
        return                                          # (told already, and by one of them - unless they have helped themselves again since)
    v.law_told = mgr.law_done[v.id] = now
    d = math.dist(g.pos, v.pos)
    HD.say(mgr, g, "l_kid", None, now, force=True, loud=d > 7.0)
    GP.overlay(g, "disapprove", 3.0, 0.05, now)
    g.look, g.look_t = ("ent", v.id), now
    GP._state(mgr)
    mgr.gp_q.append((now + random.uniform(1.2, 1.9), v.id, _owns_up, {"g": g.id}))


def _owns_up(mgr, v, now, g=None):
    guard = mgr.active.get(g)
    closed(mgr, v.id, v.pos, now)
    HD.say(mgr, v, "l_kid_sorry", None, now, force=True, by=g)
    GP.overlay(v, "sob" if random.random() < 0.3 else "nervous", 2.6, 0.3, now)
    v.mind.feel("shame", 0.3, g, "I was told off for taking something", None, now)
    v.mind.remember(now, "scolded", "%s told me off for taking what belonged to somebody else" % mgr.name_of(g), g, [round(x) for x in v.pos], -0.25, 0.4, tags=["law"])
    if guard is not None:
        give_back(mgr, guard, v, now)


def give_back(mgr, g, v, now):
    """What they took goes back to whoever it belongs to (into the guard's keeping, if they are not about): what it was, or None."""
    r = _st(mgr).law_took.pop(v.id, None)
    if r is None:
        return None
    wid, k, n, owner, t = r
    p = mgr.s.player
    same = lambda s: (WG.spec(s) or {}).get("id") == wid if wid else s.get("k") == k and WG.spec(s) is None
    i = next((i for i, s in enumerate(v.inv.slots) if s and same(s)), None)
    if i is not None:
        if wid and v is not p and v.held:
            HD.put_away(v)
        part = v.inv.take_slot(i, min(n, v.inv.slots[i].get("n", 1)))
    else:                                               # (thrown down when they were told to let go of it)
        near = sorted((math.dist(e.pos, v.pos), e.id) for e in mgr.s.entities.items.values()
                      if same(e.item) and math.dist(e.pos, v.pos) < (60.0 if e.owner in (owner, v.id) else 8.0))
        e = mgr.s.entities.items.get(near[0][1]) if near else None
        if e is not None and near[0][0] > 8.0:
            # (let go of on the way, a good deal back: it lies there, and whose it is will see to that)
            e.owner = owner
            o = mgr.active.get(owner) if owner else None
            if o is not None and o.alive and math.dist(o.pos, e.pos) < 40.0:
                o.hd_want = ("fetch", e.id, now + random.uniform(1.0, 2.5))
            elif owner == p.id:
                mgr.s.notify("law", "Your %s lies where they let go of it." % str(I.name_of(e.item)).lower())
            return None
        part = e.item if e is not None else None
        if e is not None:
            mgr.s.entities.remove(e.id)
            mgr.s.app.broadcast({"t": "pickup", "id": e.id, "by": g.id, "k": part.get("k"), "n": part.get("n", 1)})
    if not part:
        return None
    if wid and v is not p and getattr(v, "hw", None) is not None and (WG.spec(v.hw) or {}).get("id") == wid:
        v.hw = v.held = None
        v.wdrawn = False
    what = WG.describe(part) if wid else str(I.name_of(part)).lower()
    if v is p:
        mgr.s.push_inventory()
    o = mgr.active.get(owner) if owner else None
    if owner == p.id and p.inv.add(dict(part)) is None:
        mgr.s.push_inventory()
        mgr.s.notify("law", "%s has got your %s back for you." % (g.d["first"], what.split(" ", 1)[-1] if wid else what))
    elif o is not None and o.alive and o.inv.add(part) is None:
        o.mind.remember(now, "given", "%s got %s back for me" % (mgr.name_of(g.id), what), g.id, [round(x) for x in o.pos], 0.4, 0.45, tags=["law"])
        o.mind.adjust(g.id, like=0.08, trust=0.1)
    elif g.inv.add(part) is not None:
        mgr.s.entities.drop(part, (g.pos[0], g.pos[1] + 0.3, g.pos[2]))
    elif wid:
        keep(mgr, g, HD.mine(g, wid), owner, now)
    return what


# ---- taken in, and given back
COOL, HOT = 15.0, 240.0                                   # (how long it is kept: from somebody who only lost it, from somebody there was trouble with)


def keep(mgr, g, inst, owner, now, body=None):
    """Somebody has taken a weapon in that lay about (a guard; or whoever was sent for it by a child): it is not theirs, and
    they know whose it is."""
    w = WG.spec(inst)
    if w is None or not owner or owner == g.id:
        return
    K = _st(mgr).law_kept
    K[w["id"]] = {"by": g.id, "to": owner, "t": now, "hot": dealt_with(mgr, owner, now) or case(mgr, owner, now) is not None, "dead": body.id if body is not None else None}
    _keep(K, 40, lambda k: K[k]["t"])
    if body is None:                                      # (what lay by somebody dead: ai/spoils.py remembers that)
        g.mind.remember(now, "secured", "I took charge of %s that %s had left lying about" % (WG.describe(inst), mgr.name_of(owner)), owner, [round(x) for x in g.pos], 0.0, 0.35,
                        tags=["weapon", "law"])


def returns(mgr, g, add, now):
    """Here comes whoever it belongs to."""
    K = getattr(mgr, "law_kept", None)
    for wid, r in list(K.items()) if K else ():
        if r["by"] != g.id or now - r["t"] < (HOT if r["hot"] else COOL):
            continue
        if HD.mine(g, wid) is None:
            K.pop(wid, None)                              # (sold, or lost again)
            continue
        p, o = mgr.s.player, mgr.active.get(r["to"])
        if not any(pc.get("id") == r["to"] and pc.get("dist", 99) < 14.0 for pc in g.percepts if pc.get("kind") == "person"):
            continue
        if (r["to"] == p.id and not p.sleeping and getattr(p, "bounty", 0.0) < 1.0) or (o is not None and o.alive and o.age >= 18 and HD._free(mgr, o, True)):
            add(1.2, Returns, "That belongs to %s" % mgr.name_of(r["to"]), wid=wid, other=r["to"])
            return


@A.register
class Returns(HD.WithSomebody):
    """What was taken in off the street, to whoever left it there; what lay by somebody dead, to theirs."""
    name = "giveback"
    label = "giving somebody their weapon back"
    secs = 6.4
    gap = 1.35
    calls = "l_wait"

    def beats(self, npc, ctx, o):
        wid, inst, you = self.kw.get("wid"), self.inst, isinstance(o, HD.You)
        r = _st(ctx).law_kept.get(wid) or {}
        hot, dead, what = r.get("hot"), r.get("dead"), WG.describe(inst)

        def offer(n, mgr, o, now):
            HD.act(mgr, n, "give", 3.6, now, inst)
            HD.say(mgr, n, "l_yours_dead" if dead else "l_yours_hot" if hot else "l_yours", inst, now, force=True, by=o.id, them=dead)

        def take(n, mgr, o, now):
            if not you:
                HD.say(mgr, o, "sp_thanks" if dead else "l_mine_hot" if hot else "l_mine", inst, now, force=True, by=n.id, them=dead)
                self.at.take = (self.at.t, self.at.t + 1.4)

        def over(n, mgr, o, now):
            if not (_to_you(mgr, n, inst) if you else HD.pass_on(mgr, n, o, inst, "back", now)):
                r["t"] = now + 60.0                       # (no room for it: another time)
                HD.say(mgr, n, "l_full", inst, now, force=True, by=o.id)
                return False
            _st(mgr).law_kept.pop(wid, None)
            name = o.p.name if you else o.d["first"]
            n.mind.remember(now, "gave", "I gave %s back %s" % (name, what), o.id, [round(x) for x in n.pos], 0.2, 0.3, tags=["weapon", "law"])
            n.mind.feel("contentment", 0.12, o.id, "%s has it back" % name, None, now)
            if you:
                mgr.s.notify("law", "%s gave you back %s." % (n.d["first"], what))
                return False
            o.mind.remember(now, "given back", "%s gave me back %s%s" % (mgr.name_of(n.id), what, " that was %s's" % mgr.name_of(dead) if dead else ""), n.id, [round(x) for x in o.pos], 0.4, 0.5,
                            tags=["weapon", "law"])
            o.mind.adjust(n.id, like=0.06 if hot else 0.12, trust=0.15)
            o.mind.feel("gratitude", 0.2 if hot else 0.4, n.id, "%s kept it for me" % n.d["first"], None, now)
            self.at.secs = self.at.t + 0.9                # (a look at it, and it goes where it belongs)
            return False
        return [(0.8, offer), (2.4, take), (3.4, over)]


def _to_you(mgr, n, inst):
    p = mgr.s.player
    i = next((i for i, s in enumerate(n.inv.slots) if s is inst), None)
    part = n.inv.take_slot(i, 1) if i is not None and None in p.inv.slots else None
    if part is None:
        return False
    if p.inv.add(dict(part)) is not None:
        n.inv.add(part)
        return False
    HD.put_away(n)
    n.hw = None
    mgr.s.push_inventory()
    return True


def tell(mgr, g, v, now, warned=0, shot=False):
    """A guard has told somebody to put their hands up: do they?"""
    u = getattr(v, "gp", None)
    br = mgr.brains.get(v.id)
    cur = br.current if br is not None else None
    if cur is None or not GP._can(v):
        return
    wild = GP.lean(v, "rebellious") * 0.28 + GP.lean(v, "aggressive") * 0.22 + GP.lean(v, "proud") * 0.12 - GP.lean(v, "lawful", "disciplined") * 0.25
    if cur.name in ("fight", "brandish"):
        # at blows with somebody: does it get through to them?
        p = 0.35 + 0.2 * warned + (0.35 if shot else 0.0) - wild * 0.6 - v.mind.emotions.get("anger", 0.0) * 0.2
        if random.random() < p:
            v.gp_want = ("yield", g.id)
        return
    if u is None or u.h.id != g.id or not u.resp or GP._given_up(mgr, v) or cur.name != "gunpoint" or cur.mode in ("run", "go", "leave", "drop"):
        return
    GP.appraise(mgr, v, u, now)
    will = u.f * 1.1 + 0.22 + 0.1 * warned - wild - max(0.0, u.nerve - 0.55) * 0.5 + random.uniform(-0.12, 0.12)
    out = u.h is not None and bool(v.held)
    if will < GP.WILL["drop" if out else "hands"]:
        u.refused += 1
        GP.speak(mgr, v, "no", u, now)
        u.order = "run" if u.d > 4.5 and random.random() < 0.3 + GP.lean(v, "impulsive") * 0.4 else "defy"
        return
    u.wins += 1
    u.order = "drop" if out else "up"


def over_their_heads(mgr, g, now):
    """One shot into the air."""
    inst = mgr._held_inst(g)
    w = WG.spec(inst)
    if w is None or WM.rounds(inst) < 1:
        return False
    inst["ld"] = max(0, WM.rounds(inst) - 1)
    ux, uz = -math.sin(g.yaw), -math.cos(g.yaw)
    eye = (g.pos[0] + ux * 0.15, g.pos[1] + 2.2, g.pos[2] + uz * 0.15)
    to = [round(g.pos[0] + ux * 6.0, 2), round(g.pos[1] + 30.0, 2), round(g.pos[2] + uz * 6.0, 2)]
    HD.discharge(mgr, g, inst, eye, to, now)
    return True


def _in_reach(ctx, n, p):
    from . import outofreach as OOR
    return OOR.at_hand(ctx, n, p, 2.6)


class Arrest(A.Brandish):
    """A guard, and somebody who has done something: told to stop, covered, closed in on, dealt with, let go - or run after."""
    label = "making an arrest"

    def start(self, npc, ctx):
        self.target, self.crime = self.kw.get("target"), self.kw.get("crime") or "theft"
        self.grave = GRAVE.get(self.crime, 0)
        self.secs, self.down_t = 70.0, 0.0
        tp = ctx.entity_pos(self.target) if self.target else None
        if tp is None:
            return False
        ctx.draw_weapon(npc, math.dist(tp, npc.pos))
        if not npc.held or WG.spec(ctx._held_inst(npc)) is None:
            return False
        now = ctx.now()
        self.gun = HD.kind_of(WG.spec(ctx._held_inst(npc))) in HD.GUNS
        self.t0 = self.told = now
        self.next = now + random.uniform(2.8, 4.0)
        self.tell_t = now + random.uniform(0.7, 1.2)
        self.warn, self.still, self.runs, self.v, self.away = 0, 0.0, 0.0, 0.0, 0.0
        self.air, self.air_t = 0, 0.0                    # (the shot into the air: 0 not yet, 1 the arm going up, 2 fired)
        self.was, self.d, self.ch, self.repath, self.said, self.over, self.block = None, 9.0, 0.0, 0.0, False, False, 0.0
        self.unseen, self.last, self.look0 = 0.0, tp, None
        # (a shot over somebody's head, for a loaf of bread?  It depends on the guard, and on what it was)
        t = _st(ctx).law_took.get(self.target)
        dear = t is not None and (t[0] is not None or float((I.get(t[1]) or {}).get("value", 0.0) or 0.0) * t[2] >= 40.0)
        self.airs = self.grave >= 1 or dear or random.random() < 0.15 + GP.lean(npc, "aggressive", "menacing", "impulsive") * 0.45
        npc.vel[0] = npc.vel[2] = 0.0
        self._to("call")
        if self.kw.get("seen", True):                    # (told of it by somebody: "You're under arrest" has been said - npcs.py confront)
            self._shouts(npc, ctx, now)
        v = ctx.active.get(self.target)
        if v is None and self.target == ctx.s.player.id and now - getattr(ctx, "law_hint", -1e9) > 180.0:
            ctx.law_hint = now
            ctx.s.notify("law", "%s has a weapon on you. Stand still with nothing in your hands, and it ends with a fine." % npc.d["first"])
        if v is not None and math.dist(v.pos, npc.pos) < 20.0:
            v.d.setdefault("aware", {})[npc.id] = max(0.9, GP._aware(v, npc.id))      # (that was meant for them, and they know it)
            v.next_perceive = 0
        return True

    def _to(self, stage):
        self.stage, self.st = stage, 0.0
        self.still = self.runs = self.block = 0.0

    def _shouts(self, npc, ctx, now):
        h = GP._state(ctx).get(self.target)
        HD.say(ctx, npc, "l_drop" if h is not None and h.out and self.grave else "l_stop", None, now,
               also=("robbery" if self.crime == SOCIETY.ROBBERY else self.crime,), force=True, loud=True)

    def again(self, npc, ctx, crime, now):
        """Another one, with the weapon already on them."""
        if GRAVE.get(crime, 0) > self.grave:
            self.grave, self.crime = GRAVE[crime], crime
        if GRAVE.get(crime, 0) < 1:
            return
        h = GP._state(ctx).get(self.target)
        if crime == "murder" and not (h is not None and h.out):
            # (dead - of a pair of fists, or whatever it was they have let go of)
            self.told, self.tell_t = now, now + random.uniform(0.6, 1.0)
            self._shouts(npc, ctx, now)
            if self.stage in ("close", "settle"):
                self._to("call")
            return
        if now - self.told < 0.9 and crime != "murder":
            return
        if self.air == 0 and crime != "murder" and self.gun and not (h is not None and h.out and h.gun):
            self.air, self.air_t, self.told = 1, now, now
        elif self.air != 1:
            npc.gp_want = ("shoot", self.target)
            self.over = True

    # ---- every step
    def step(self, npc, ctx, dt):
        self.t += dt
        self.st += dt
        now, tid = ctx.now(), self.target
        if self.over or self.t > self.secs or npc.body.health() < 0.4 or npc.body.unconscious or GP.settled(ctx, tid):
            return "done"
        if _st(ctx).law_done.get(tid, -1e9) > self.t0 and self.stage != "settle":
            return "done"                               # (somebody else in the same uniform has seen to it)
        v = ctx.active.get(tid)
        tp, real = ctx.known_pos(npc, tid, 8.0), ctx.entity_pos(tid)
        if tp is None or real is None:
            return self._lost(npc, ctx, now)
        seen = any(pc.get("id") == tid for pc in (npc.percepts or ()))
        # (a moment round the corner: they know which way that went, and there are the steps to go by)
        self.unseen = 0.0 if seen else self.unseen + dt
        if self.unseen < 3.0:
            self.last = tp = (real[0], real[1], real[2])
        elif self.stage == "chase":
            tp = self.last
        d = math.hypot(tp[0] - npc.pos[0], tp[2] - npc.pos[2])
        if self.was is not None and dt > 0.0:
            sp = math.hypot(real[0] - self.was[0], real[2] - self.was[2]) / dt
            self.v += (min(sp, 9.0) - self.v) * min(1.0, dt * 4.0)
            self.away += (clamp((d - self.d) / dt, -9.0, 9.0) - self.away) * min(1.0, dt * 3.0)
        self.was, self.d = (real[0], real[1], real[2]), d
        h = GP._state(ctx).get(tid)
        out = h is not None and h.out
        if out and now - max(h.shot, h.hurt) < 1.5 and max(h.shot, h.hurt) > self.t0 + (0.6 if h.gun else 1.4) and ML.harm_of(h.inst) > 1:
            npc.gp_want = ("shoot", tid)                # (told, and they use it all the same)
            return "done"
        if out and h.hurt > self.told + 1.4 and now - h.hurt < 1.0 and self.air != 1:
            self.again(npc, ctx, "assault", now)        # (a club or a prod: a shot in the air first, and only then at them)
            if self.over:
                return "done"
        npc.look = ("ent", tid)
        npc.wdrawn = bool(npc.held)
        if self.air == 1 and self._airs(npc, ctx, v, tp, now):
            return "run"
        return getattr(self, "_" + self.stage)(npc, ctx, v, tp, d, h if out else None, seen, now, dt)

    def _cover(self, npc, ctx, tp, dt):
        npc.vel[0] = npc.vel[2] = 0.0
        if self.mover is not None:
            self.mover.release_doors(ctx.world, npc)
        self.mover = self.search = None
        GP._turn(npc, math.atan2(-(tp[0] - npc.pos[0]), -(tp[2] - npc.pos[2])), min(1.0, dt * 9.0))
        npc.anim = "aim" if ctx.weapon_reach(npc) > 5.0 else "fight_stance"
        npc.aim_t = self.t

    def _airs(self, npc, ctx, v, tp, now):
        """The arm goes up, and one goes off over everybody's heads."""
        t = now - self.air_t
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        if t < 0.1 and getattr(npc, "wact", None) is None:
            HD.act(ctx, npc, "aloft", 1.35, now)
        if t < 0.6:
            return True
        if not self.said:
            self.said = True
            if not over_their_heads(ctx, npc, now):
                self.air, self.said = 3, False
                return False
            brawl = v is not None and getattr(ctx.brains.get(v.id), "current", None) is not None and ctx.brains[v.id].current.name == "fight"
            HD.say(ctx, npc, "l_apart" if brawl else "l_air", None, now, force=True, loud=True)
            if v is not None:
                v.mind.feel("fear", 0.35 * (1.3 - GP.nerve(v)), npc.id, "%s fired a shot in the air" % ctx.name_of(npc.id), None, now)
                self._stops(ctx, npc, v, now)
                foe = ctx.active.get(getattr(ctx.brains[v.id].current, "target", None)) if brawl else None
                if foe is not None and foe.profession not in UNIFORM and not foe.d.get("species") and random.random() < 0.8:
                    foe.gp_want = ("yield", npc.id)       # (the pair of them)
        if t < 1.35:
            return True
        self.air, self.said, self.told, self.next = 2, False, now, now + random.uniform(2.0, 3.0)
        return False

    def _stops(self, ctx, npc, v, now):
        """Somebody running (or hitting somebody) has just heard a shot go off behind them: is that enough?"""
        br = ctx.brains.get(v.id)
        cur = br.current if br is not None else None
        if cur is None or not GP._can(v):
            return
        if cur.name in ("fight", "brandish"):
            tell(ctx, npc, v, now, self.warn, shot=True)
        elif cur.name in ("flee", "shelter") or (cur.name == "gunpoint" and cur.mode in ("run", "go", "leave")):
            p = 0.25 + v.mind.emotions.get("fear", 0.0) * 0.35 + (0.6 - GP.nerve(v)) * 0.6 - GP.lean(v, "rebellious", "impulsive") * 0.25 - 0.15 * self.grave
            if random.random() < p:
                v.gp_want = ("yield", npc.id)

    # ---- told to stop where they are
    def _call(self, npc, ctx, v, tp, d, h, seen, now, dt):
        self._cover(npc, ctx, tp, dt)
        if v is not None and now >= self.tell_t:
            self.tell_t = now + random.uniform(2.6, 4.0)
            tell(ctx, npc, v, now, self.warn)
        fighting = v is not None and getattr(ctx.brains.get(v.id), "current", None) is not None and ctx.brains[v.id].current.name == "fight"
        self.runs = self.runs + dt if self.v > 1.5 and (self.away > 0.7 or d > 9.0) and not fighting else max(0.0, self.runs - dt * 2.0)
        if self.runs > 0.7 or d > 20.0:
            self.ch, self.next = 0.0, now + 0.4
            self._to("chase")
            return "run"
        if h is None and not fighting and (GP._given_up(ctx, v) if v is not None else self.v < 0.7 and self.t > 1.4):
            self.still += dt
        elif h is None and not fighting and v is not None and self.v < 0.5 and self.t > 3.0:
            self.still += dt * 0.35                      # (hands or no hands: they are not going anywhere)
        else:
            self.still = max(0.0, self.still - dt)
        if self.still > (0.5 if v is not None else 1.3):
            self._to("close")
            HD.say(ctx, npc, "l_near", None, now, force=True)
            return "run"
        if now >= self.next:
            self.warn += 1
            self.next = now + random.uniform(3.2, 4.6)
            if fighting and (h is None or ML.harm_of(h.inst) < 2) and self.warn >= 2 and self.air == 0 and self.gun:
                self.air, self.air_t = 1, now
                return "run"
            HD.say(ctx, npc, "l_drop" if h is not None else "l_again", None, now, force=True, loud=True)
            if h is not None:
                if self.warn >= 2:
                    HD.warns(ctx, npc, now, 0.0)
                if self.warn >= 3 and (self.grave >= 2 or fighting or GP.menacing(ctx, h, npc)):
                    npc.gp_want = ("shoot", self.target)
                    return "done"
                if self.warn == 4 and v is None:
                    SOCIETY.fine(ctx, SOCIETY.DRAWN, now)
            elif fighting and self.warn >= 4:
                npc.gp_want = ("fight", self.target)
                return "done"
        if d > 6.0 and self.t > 1.5 and h is None:
            GP._slide(ctx, npc, (tp[0] - npc.pos[0]) / d, (tp[2] - npc.pos[2]) / d, 0.8)
        return "run"

    # ---- hands up: closer, step by step, the weapon on them all the while
    way = None                       # something in between, and a way round it: None not looked for yet, True on it, False there is none

    def _close(self, npc, ctx, v, tp, d, h, seen, now, dt):
        if self.way and h is None and self.v < 1.7:
            if (self.mover is not None or self.search is not None) and self.st < 26.0 and not (d < 2.2 and _in_reach(ctx, npc, tp)):
                self.move(npc, ctx, dt)
                npc.anim = "walk" if self.mover is not None else "aim" if self.gun else "fight_stance"
                return "run"
            self.way, self.st, self.block = False, min(self.st, 9.0), 0.0
        self._cover(npc, ctx, tp, dt)
        if h is not None or (self.v > 1.7 and self.away > 0.8):
            self.runs += dt
            if h is not None or self.runs > 0.5:
                self._to("call")
                self.next = min(self.next, now + 0.3)
            return "run"
        self.runs = max(0.0, self.runs - dt)
        if d > 2.0 and self.st < 14.0 and self.block < 0.8:
            if not GP._slide(ctx, npc, (tp[0] - npc.pos[0]) / d, (tp[2] - npc.pos[2]) / d, 1.25):
                self.block += dt
            return "run"
        if self.st < 14.0 and not _in_reach(ctx, npc, tp):
            # (up on something, behind something: round it, if there is a way; told to come here, if there is none - and in the end
            # it is settled from where they are)
            if self.way is None:
                self.way = bool(self.go(npc, ctx, (int(math.floor(tp[0])), int(math.floor(tp[1] + 0.05)), int(math.floor(tp[2]))), near=1.4, max_nodes=1500)) \
                    and (self.mover is not None or self.search is not None)
                if self.way:
                    return "run"
            if now >= self.next:
                self.next = now + random.uniform(4.0, 6.0)
                HD.say(ctx, npc, "l_here", None, now, also=("up",) if tp[1] - npc.pos[1] > 1.2 else (), force=True, loud=True)
            return "run"
        self._to("settle")
        return "run"

    # ---- what comes of it
    def _settle(self, npc, ctx, v, tp, d, h, seen, now, dt):
        self._cover(npc, ctx, tp, dt)
        if self.st > 0.7:
            npc.anim = "idle"                            # (lowered; it is only a matter of money now)
        if not self.said and self.st > 0.5:
            self.said = True
            ctx.law_done[self.target] = now
            _keep(ctx.law_done, 40, ctx.law_done.get)
            try:
                self._deal(npc, ctx, v, now)
            except Exception:
                errors.report("the law: somebody let off with a fine", who=npc.id)
        if self.st < 4.0:
            return "run"
        HD.say(ctx, npc, "l_go_far" if self.grave >= 3 else "l_go", None, now, force=True)
        g = getattr(v, "gp", None) if v is not None else None
        if g is not None and g.h.id == npc.id:
            g.order = "go"
        if self.crime != BRAWL:
            npc.mind.remember(now, "arrest", "I caught %s: %s" % (ctx.name_of(self.target), self.crime), self.target, [round(x) for x in npc.pos], 0.05, 0.45,
                              tags=["law", self.crime])
        closed(ctx, self.target, npc.pos, now)            # (and that is the end of it, for the others as well)
        return "done"

    def _deal(self, npc, ctx, v, now):
        amt = SOCIETY.FINES.get(self.crime, 30.0)
        if self.crime == BRAWL:
            HD.say(ctx, npc, "l_brawl", None, now, force=True, by=self.target)
            return
        if v is None:
            # the player: what they took, and what they owe, there and then; what they cannot pay stays owing
            p = ctx.s.player
            what = give_back(ctx, npc, p, now)
            owed = round(getattr(p, "bounty", 0.0), 1)
            fee = round(min(p.wallet, owed), 2)
            p.wallet, p.bounty = round(p.wallet - fee, 2), round(owed - fee, 1)
            HD.say(ctx, npc, "l_back" if what else "l_fine" if fee >= 1.0 else "l_broke", None, now, force=True, coins="%.0f" % fee)
            if p.bounty >= 1.0:
                ctx.gp_q.append((now + 2.0, npc.id, _still_owes, {"coins": "%.0f" % p.bounty}))
            ctx.s.push_inventory()
            ctx.s.notify("law", "%s%s%s." % ("%s took the %s back" % (npc.d["first"], what.split(" ", 1)[-1]) if what else "", " and " if what and fee >= 1.0 else "",
                                             ("you paid a fine of %.0f coins" if what else "You paid a fine of %.0f coins") % fee if fee >= 1.0 else
                                             "" if what else "You had nothing to pay the fine with"))
            return
        what = give_back(ctx, npc, v, now)
        arms = _disarm(ctx, npc, v) if self.grave >= 2 else 0
        fee = round(min(v.wallet, amt), 2)
        v.wallet = round(v.wallet - fee, 2)
        HD.say(ctx, npc, "l_back" if what else "l_arms" if arms else "l_fine" if fee >= 1.0 else "l_broke", None, now, force=True, by=v.id, coins="%.0f" % fee)
        v.mind.feel("shame", 0.35, npc.id, "I was caught", None, now)
        v.mind.adjust(npc.id, like=-0.06 - 0.1 * GP.lean(v, "rebellious", "proud"), trust=-0.03, fear=0.08)
        v.mind.remember(now, "fined", "%s caught me: %s. It cost me %.0f coins%s" % (ctx.name_of(npc.id), self.crime, fee, " and %s" % what if what else ""), npc.id,
                        [round(x) for x in v.pos], -0.45, 0.6, tags=["law", self.crime])
        ctx.gp_q.append((now + random.uniform(1.5, 2.2), v.id, _answers, {"g": npc.id}))

    # ---- run after
    def _chase(self, npc, ctx, v, tp, d, h, seen, now, dt):
        self.ch += dt
        running = self.v > 1.3
        if self.unseen >= 3.0 and (d < 1.7 or self.look0 is not None):
            return self._looks(npc, ctx, now, dt)        # (this is where they went; and they are not here)
        self.look0 = None
        if d < 1.9 and self.unseen < 1.2 and _in_reach(ctx, npc, tp):
            npc.vel[0] = npc.vel[2] = 0.0
            HD.say(ctx, npc, "l_caught", None, now, force=True)
            if v is not None and GP._can(v):
                v.gp_want = ("yield", npc.id)             # (a hand on their collar)
            self._to("call")
            self.next = now + random.uniform(2.5, 3.5)
            return "run"
        self.block = self.block + dt if self.unseen < 1.0 and not running else 0.0
        if self.block > 0.6 and d < 15.0 and seen:
            self._to("call")                             # (they have thought better of it)
            self.next = now + 1.5
            return "run"
        if self.ch > 16.0 + 8.0 * self.grave or d > 32.0:
            return self._lost(npc, ctx, now)
        self.repath -= dt
        if (self.mover is None and self.search is None) or self.repath <= 0:
            self.repath = 1.0
            cell = (int(math.floor(tp[0])), int(math.floor(tp[1] + 0.05)), int(math.floor(tp[2])))
            if not self.go(npc, ctx, cell, near=1.3, run=True, max_nodes=2500):
                self.lost += 1.0
                if self.lost > 4.0:
                    return self._lost(npc, ctx, now)
        self.move(npc, ctx, dt)
        npc.anim = "run" if self.mover is not None else "idle"
        if now >= self.next:
            self.next = now + random.uniform(3.4, 5.2)
            HD.say(ctx, npc, "l_run", None, now, force=True, loud=True)
        if self.gun and seen and running and 3.0 < d < 24.0:
            if self.air == 0 and self.airs and self.ch > 2.0 and not ctx.indoors(npc) and WM.can_fire(npc, ctx._held_inst(npc)):
                self.air, self.air_t = 1, now
                self.mover = self.search = None
            elif self.air == 2 and self.grave >= 3 and now - self.told > 2.2:
                npc.gp_want = ("shoot", self.target)     # (they were told what would come next)
                return "done"
        return "run"

    lost = 0.0

    def _looks(self, npc, ctx, now, dt):
        """This way?  That way?  Then it is over."""
        if self.look0 is None:
            self.look0, self.st = npc.yaw, 0.0
        self.mover = self.search = None
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim, npc.look = "idle", None
        GP._turn(npc, self.look0 + (1.3 if self.st < 1.4 else -1.4), dt * 4.0)
        return self._lost(npc, ctx, now) if self.st > 2.9 else "run"

    def _lost(self, npc, ctx, now):
        HD.say(ctx, npc, "l_lost", None, now, force=True, loud=True)
        it = npc.mind.intents.add("pursue", 0.8 + 0.1 * self.grave, now, target=self.target, data={"crime": self.crime, "pos": [round(x) for x in self.last], "ran": 1}, ttl=SOCIETY.GAME_DAY)
        if self.grave < 1 or self.crime == BRAWL:
            it["data"]["cold"] = round(now, 1)           # (not worth turning the town over for - but they will know that face again)
        npc.mind.remember(now, "arrest", "%s got away from me" % ctx.name_of(self.target), self.target, [round(x) for x in npc.pos], -0.2, 0.4, tags=["law", self.crime])
        return "done"

    def stop(self, npc, ctx):
        super().stop(npc, ctx)
        if npc.combat is True:
            npc.combat = None


def _disarm(mgr, g, v):
    """Whatever they could do it again with stays with the guard."""
    k = 0
    HD.put_away(v)
    for i, s in list(WM.weapon_slots(v)):
        if WG.spec(s) is None and (I.get(s.get("k")) or {}).get("cat") != "weapon":
            continue                                    # (a hammer is somebody's living)
        part = v.inv.take_slot(i, 1)
        if part and g.inv.add(part) is not None:
            mgr.s.entities.drop(part, (g.pos[0], g.pos[1] + 0.3, g.pos[2]))
        k += 1
    return k


def _still_owes(mgr, g, now, coins=None):
    HD.say(mgr, g, "l_owed", None, now, force=True, coins=coins)


def _answers(mgr, v, now, g=None):
    """What they have to say for themselves."""
    HD.say(mgr, v, "l_sorry", None, now, force=True, by=g)
