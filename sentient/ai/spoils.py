"""What the dead leave lying: a weapon beside a body, and somebody who has seen it.

That is not everybody's idea of a find.  Somebody hard, or greedy, or in fear for their life goes and takes it, and what
rounds there are for it besides.  Most look round first; many kneel by whoever it was and say a word to them; some get as far
as that, and cannot do it.  Few do it with others looking on - and those who do look on have something to say about it, to you
as to anybody else: most of all whoever was fond of the dead, who wants it put back (and it may be).

Taking a weapon up off the ground at all is here as well (take_up): down on a knee, the hand on it where it lies, and up with it.
And so is one that lies there in the middle of a fight (at_hand): whoever has nothing in their hands goes for it, if they think
they will get there; whoever still has theirs sends it out of the other's reach with a boot."""
import math
import random

from ..core.rng import clamp
from ..items import weapongen as WG
from . import actions as A
from . import gunpoint as GP
from . import gunpoint_lines as GL
from . import perception as P
from . import weaponmind as WM

UNIFORM = GP.UNIFORM
ADULT = 18
DOWN, UP = 0.85, 0.6                          # seconds until the hand has it; and until they are up with it


def on_the_ground(mgr, eid):
    """A weapon, where people bend down to it?"""
    e = mgr.s.entities.items.get(eid)
    return e is not None and WG.spec(e.item) is not None


# ================================================================== down to it, and up with it
def take_up(mgr, n, act, eid, dt, how=None):
    """One step of it for whoever stands by it: "run", "done" (they have it, act.got), "fail" (it is gone, or they have no room)."""
    now = mgr.now()
    e = mgr.s.entities.items.get(eid)
    if getattr(act, "up_id", None) != eid:
        act.up_id, act.up, act.got = eid, 0.0, None
        act.fast = 1.6 if n.combat or n.mind.emotions.get("fear", 0.0) > 0.5 or now - getattr(n, "struck_t", -1e9) < 6.0 else 1.0       # (no time to lose)
    act.up += dt * act.fast
    if e is None and act.got is None:
        end_up(n)
        return "fail"
    at = act.up_at = tuple(e.pos) if e is not None else act.up_at
    n.vel[0] = n.vel[2] = 0.0
    n.anim, n.pose = "idle", None
    dx, dz = at[0] - n.pos[0], at[2] - n.pos[2]
    d = math.hypot(dx, dz)
    if d > 0.15:
        GP._turn(n, math.atan2(-dx, -dz), min(1.0, dt * 8.0))
    n.look = ("pos", at)
    GP.show(n, "takeup", clamp(n.mind.emotions.get("fear", 0.0)), now, 1)
    if act.got is None:
        n.wp_on = ("takeup", eid, "item", 0, 0.5, 0.5)
        if d > 0.72:
            GP._slide(mgr, n, dx / d, dz / d, min(1.5, (d - 0.55) * 3.0))
        if act.up > DOWN:
            if not mgr.npc_pickup(n, eid, how):
                end_up(n)
                return "fail"
            act.got, act.want = act.up, getattr(n, "hd_want", None)
            n.wp_on = n.hd_want = None                   # (a look at it once they are up again)
        return "run"
    if act.up > act.got + UP:
        end_up(n, act)
        return "done"
    return "run"


def end_up(n, act=None):
    """(on their feet again, or called away in the middle of it)"""
    if getattr(n, "wp", None) is not None and n.wp[0] in ("takeup", "kneelby", "lookout", "bowed", "stare") and n.wp[2] is None:
        n.wp = None
    n.wp_on = None
    if act is not None and getattr(act, "want", None) is not None:
        n.hd_want, act.want = act.want, None


# ================================================================== in the middle of a fight
NEAR = 6.0                                    # how far off anybody goes for one with somebody at them (m)
BOOT = 0.34                                   # seconds until the boot is at it


def _clear_to(mgr, n, pos):
    return P.raycast_visibility(mgr.s.world, [n.pos[0], n.pos[1] + 1.62, n.pos[2]], [pos[0], pos[1] + 0.12, pos[2]]) > 0.4


def _lying(mgr, n, d, far, have, now, tp=None, down=False):
    """The best for them of what lies about, in the fight they are in (d: how far off the other is, far: how far this goes - ai/melee.py):
    (how much sense it makes to go for it, the thing) - or None."""
    from . import melee as ML
    best = None
    for e in mgr.s.entities.near(n.pos, NEAR):
        w = WG.spec(e.item)
        if w is None or e.pickup_delay > 0.3 or abs(e.pos[1] - n.pos[1]) > 1.1 or ML.harm_of(e.item) > far or _not(n).get(w["id"], -1e9) > now:
            continue
        di = math.dist(e.pos, n.pos)
        if e.owner != n.id and di > 1.5 and not (_clear_to(mgr, n, e.pos) if di < 3.6 else _sees(mgr, n, e.pos, NEAR)):
            continue                                    # (what lies close by they have taken in, whichever way they look now; not what is behind a wall)
        v = WM.effectiveness(n, e.item, d, mgr)
        if v < have * 1.5:
            continue
        k = 0.25 + min(0.5, (v / have - 1.5) * 0.15) + GP.nerve(n) * 0.25 - di * 0.11 + (0.15 if e.owner == n.id else 0.0)
        if tp is not None:
            k += 0.3 if down else (-0.35 if math.dist(e.pos, tp) < di - 0.4 else 0.0) - (0.2 if d < 1.6 else 0.0)
        if best is None or k > best[0]:
            best = (k, e)
    return best


def at_hand(act, n, mgr, dt, tp, d, now):
    """One step of a fight with a weapon lying there.  True: that is what they are busy with."""
    g = act.__dict__.get("grab")
    if g is not None:
        return (_booting if g["kick"] else _grabbing)(act, n, mgr, g, dt, tp, d, now)
    b = act.bout
    if now < act.__dict__.get("grab_t", 0.0) or n.age < ADULT or b.wind or b.slip is not None:
        return False
    act.grab_t = now + random.uniform(0.25, 0.45)
    if now < max(getattr(n, "reel_until", 0.0), getattr(n, "reload_until", None) or 0.0):
        return False
    from . import melee as ML
    held = mgr._held_inst(n) if n.held else None
    down = bool(ML.is_down(mgr, act.target))
    spare = WM.best_weapon(n, d, mgr, upto=b.far)[1]
    have = max([2.0] + [WM.effectiveness(n, x, d, mgr) for x in (held, spare) if x is not None])
    best = _lying(mgr, n, d, b.far, have, now, tp, down)
    if best is not None and best[0] + random.uniform(-0.1, 0.1) > 0.3:
        act.grab = {"kick": False, "id": best[1].id, "t": now, "last": now, "stuck": 0.0, "hit": False, "has": False}
        act.mover = act.search = None
        n.held = n.hw = n.wact = None                   # (whatever that was in their hand, it was no use to them)
        n.wdrawn = False
        if random.random() < 0.5:
            _word(mgr, n, "sp_dive", by=act.target, now=now, loud=True)
        return True
    if held is None and spare is not None:
        # (they have another one on them)
        mgr.draw_weapon(n, d, upto=b.far, foe=act.target)
        act.cool, b.wait = max(act.cool, 0.8), max(b.wait, 0.2)
        if random.random() < 0.6:
            _word(mgr, n, "sp_other", by=act.target, now=now, loud=True)
        return False
    if held is not None and ML.harm_of(held) and mgr._weapon_of(act.target) is None:
        been = act.__dict__.setdefault("booted", set())
        for e in mgr.s.entities.near(n.pos, 1.7):
            if e.id in been or WG.spec(e.item) is None or e.owner == n.id or not e.rest or abs(e.pos[1] - n.pos[1]) > 0.5 or math.dist(e.pos, tp) > 4.5:
                continue
            been.add(e.id)                              # (they think of it once)
            if random.random() < 0.5 + GP.lean(n, "calm", "disciplined", "clever") * 0.3 + (0.3 if n.profession in UNIFORM else 0.0):
                act.grab = {"kick": True, "id": e.id, "t": now, "at": None}
                act.mover = act.search = None
                return True
    return False


def _let_be(act, n, mgr, d, now):
    act.grab, act.grab_t, act.up_id = None, now + 1.5, None
    end_up(n)
    if not n.held:
        mgr.draw_weapon(n, d, upto=act.bout.far, foe=act.target)
    return False


def _grabbing(act, n, mgr, g, dt, tp, d, now):
    from . import melee as ML
    e = mgr.s.entities.items.get(g["id"])
    late, g["last"] = now - g["last"] > 0.3, now
    if late and not g["has"]:                           # (knocked about in the middle of it: from the beginning)
        act.up_id = None
        end_up(n)
    hurt = not g["hit"] and getattr(n, "struck_t", -1e9) > g["t"]
    g["hit"] = g["hit"] or hurt
    if not g["has"]:
        if e is None or now - g["t"] > 4.0 or (hurt and random.random() < 0.5):
            return _let_be(act, n, mgr, d, now)
        dx, dz = e.pos[0] - n.pos[0], e.pos[2] - n.pos[2]
        di = math.hypot(dx, dz)
        if di > 1.0 and act.__dict__.get("up_id") != g["id"]:
            GP._turn(n, math.atan2(-dx, -dz), min(1.0, dt * 12.0))
            n.anim, n.look = "run", ("pos", tuple(e.pos))
            q = min(n.walk_speed() * 2.3, max(1.2, di * 4.5))
            g["stuck"] += 0.0 if ML._go(n, mgr, dx / di * q, dz / di * q) else dt
            return True if g["stuck"] < 0.5 else _let_be(act, n, mgr, d, now)
    r = take_up(mgr, n, act, g["id"], dt, how="grabbed")
    if r == "fail":
        return _let_be(act, n, mgr, d, now)
    if act.got is not None and not g["has"]:
        g["has"], act.want = True, None                 # (no time to look it over)
        inst = getattr(n, "hw", None)
        mgr.draw_weapon(n, d, upto=max(act.bout.far, ML.harm_of(inst) if inst is not None else 0), foe=act.target)
        act.cool, act.aim = max(act.cool, 0.4), 0.0
        if random.random() < 0.75:
            if mgr.is_creature(act.target):
                ML.words(mgr, n, "more", now, act.bout, sure=1.0)      # (what one says to a hound)
            else:
                _word(mgr, n, "sp_armed", by=act.target, now=now, loud=True)
    if r == "done":
        act.grab, act.grab_t = None, now + 1.0
        return False
    return True


def _booting(act, n, mgr, g, dt, tp, d, now):
    """The other one's weapon, out of the other one's reach."""
    from . import melee as ML
    e = mgr.s.entities.items.get(g["id"])
    if e is None or now - g["t"] > 1.8 or now < getattr(n, "reel_until", 0.0):
        act.grab = None
        return False
    dx, dz = e.pos[0] - n.pos[0], e.pos[2] - n.pos[2]
    di = math.hypot(dx, dz) or 1e-3
    n.vel[0] = n.vel[2] = 0.0
    n.anim = "fight_stance"
    if g["at"] is None:
        GP._turn(n, math.atan2(-dx, -dz), min(1.0, dt * 13.0))
        n.look = ("pos", tuple(e.pos))
        turned = math.cos(math.atan2(-dx, -dz) - n.yaw) > 0.9
        if abs(di - 0.45) > 0.12 and not (turned and now - g["t"] > 0.7 and di < 0.8):
            v = max(-2.2, min(2.8, (di - 0.45) * 7.0))
            ML._go(n, mgr, dx / di * v, dz / di * v)
        elif turned:
            g["at"], g["gone"] = now, False
            mgr.s.app.broadcast({"t": "fx", "kind": "kicked", "by": n.id, "id": e.id, "s": BOOT, "p": [round(x, 2) for x in e.pos]})
        return True
    if not g["gone"] and now - g["at"] >= BOOT:
        # away from both of them; with the other one right behind it, off to one side
        g["gone"] = True
        ax, az = e.pos[0] - tp[0], e.pos[2] - tp[2]
        al = math.hypot(ax, az) or 1e-3
        x, z = dx / di * 0.7 + ax / al, dz / di * 0.7 + az / al
        if math.hypot(x, z) < 0.6:
            s = random.choice((-1.0, 1.0))
            x, z = dx / di * 0.35 - dz / di * s, dz / di * 0.35 + dx / di * s
        k = random.uniform(5.6, 7.2) / math.hypot(x, z)
        e.vel, e.rest, e.skid, e.pickup_delay = [x * k, 0.9, z * k], False, True, 0.4
        if random.random() < 0.7:
            _word(mgr, n, "sp_kick", by=act.target, now=now)
    if now - g["at"] > BOOT + 0.38:
        act.grab = None
        return False
    return True


def turns_on(mgr, n, tid):
    """Somebody has struck them, they have nothing in their hands, and there lies something: do they go for it, rather than run?"""
    from . import melee as ML
    now = mgr.now()
    if n.age < ADULT or n.d.get("species") or not hasattr(mgr, "gp_h") or now < getattr(n, "gp_yield", 0.0) or n.body.health() < 0.45 or not GP._can(n):
        return False
    tp = mgr.entity_pos(tid)
    if tp is None or _left(mgr, n, tid, now):
        return False
    E = n.mind.emotions
    if n.stats.get("courage", 0.5) * 0.7 + E.get("anger", 0.0) * 0.4 + GP.lean(n, "aggressive", "rough", "menacing") * 0.25 - E.get("fear", 0.0) * 0.45 < 0.32:
        return False
    d = math.dist(tp, n.pos)
    far = 3 if mgr.is_creature(tid) else ML.how_far(mgr, n, tid)
    spare = WM.best_weapon(n, d, mgr, upto=far)[1]
    best = _lying(mgr, n, d, far, max(2.0, WM.effectiveness(n, spare, d, mgr) if spare is not None else 0.0), now, tp, bool(ML.is_down(mgr, tid)))
    return best is not None and best[0] > 0.35


def _left(mgr, n, tid, now):
    from . import outofreach as OOR
    return OOR.left(mgr, n, tid, now)


# ================================================================== whose it was
def body_by(mgr, e):
    """Whoever lies dead beside it, if it was theirs as far as anybody can tell - or None."""
    was = getattr(e, "dead", None)
    best = None
    for v in ([mgr.active[was]] if was in mgr.active else mgr.active.values()):
        if v.alive or not v.d.get("corpse"):
            continue
        d = math.dist(v.pos, e.pos)
        if d < (2.6 if v.id == was else 1.5) and (best is None or d < best[0]):
            best = (d, v)
    return best[1] if best else None


def qualms(mgr, n, v):
    """How much it goes against the grain with this one to take a weapon off that one, dead: 0 not at all .. 1 they could not."""
    if v.d.get("species"):
        return 0.05
    T = GP.lean
    r = n.mind.rel.get(v.id) or {}
    if r.get("kin"):
        return 0.3                                      # (who else should have it)
    like = r.get("like", 0.0)
    q = 0.22 + n.values.get("honesty", 0.5) * 0.3 + T(n, "pious", "spiritual") * 0.35 + T(n, "kind", "empathetic", "gentle") * 0.25 + T(n, "lawful") * 0.15 \
        - T(n, "greedy") * 0.45 - T(n, "aggressive", "menacing", "rough", "tough") * 0.3 - T(n, "rebellious", "curious") * 0.12 - WM.protection_need(n) * 0.35 \
        + max(0.0, like) * 0.4 - max(0.0, -like) * 0.5 - {"soldier": 0.2, "guard": 0.25, "hunter": 0.12, "gunsmith": 0.08}.get(n.profession, 0.0)
    won = getattr(n, "hd_beat", None)
    if won is not None and won[0] == v.id:
        q -= 0.6                                        # (it was turned on them a moment ago)
    return clamp(q * GP.steady(n, "dead"))


def _not(n):
    o = n.__dict__.setdefault("sp_not", {})
    if len(o) > 12:
        o.pop(next(iter(o)))
    return o


def leave_it(n, wid, now, secs=600.0):
    _not(n)[wid] = now + secs


def wanted(mgr, n, eid, inst, score, reasons, now):
    """A weapon on the ground that they want that much: (what they do about it, how much they want it now, the thought, its
    arguments) - or None: they leave it."""
    e = mgr.s.entities.items.get(eid)
    wid = WG.spec(inst)["id"]
    if e is None or _not(n).get(wid, -1e9) > now:
        return None
    line = WM.want_line(n, inst, reasons)
    v = body_by(mgr, e)
    if v is None or not hasattr(mgr, "gp_h"):
        return A.PickUp, score, line, {"item": eid}
    if n.age < ADULT:
        return None                                     # (nor do the young go near it)
    r = n.mind.rel.get(v.id) or {}
    if r.get("kin") or r.get("like", 0.0) > 0.45:
        # (somebody of their own: them first, and it is a while before they think of anything else - ai/aftermath.py)
        was = (getattr(n, "af_was", None) or {}).get(v.id)
        if (was is None and now - float((v.d.get("corpse") or {}).get("t", -1e9)) < 280.0) or (was is not None and now - was < 12.0):
            return None
    q = qualms(mgr, n, v)
    going = n.__dict__.setdefault("sp_go", {})
    if going.get("w") != wid:                           # (they make up their mind about it once)
        if q > 0.66 and random.random() < 0.75 and not (n.mind.rel.get(v.id) or {}).get("kin"):
            leave_it(n, wid, now)
            return None
        going["w"] = wid
    score -= q * 0.3
    if score < 0.08:
        return None
    return FromTheDead, score, line, {"item": eid, "body": v.id, "qualm": q}


def _word(mgr, n, key, by=None, them=None, inst=None, now=None, loud=False):
    now = mgr.now() if now is None else now
    GP._state(mgr)
    w = WG.spec(inst) if inst is not None else None
    r = n.mind.rel.get(them if key in CLOSE else by) if (by or them) else None
    t = mgr.active.get(them) if them else None
    known = t is not None and r is not None and (r.get("kin") or r.get("familiarity", 0.0) > 0.05 or r.get("like", 0.0) > 0.1)
    text = GL.line(n, key, r, kin=t.d["first"] if known and r.get("kin") else None, them=t.d["first"] if known else None,
                   gun=(WG.ARCH[w["a"]]["noun"].lower() if w is not None and GP.knows(mgr, n, w, w["a"]) >= 0.4 else "thing") if w is not None else None)
    if not text:
        return False
    n.gp_spoke = mgr.gp_said = now
    (mgr.shout if loud else mgr.say)(n, text)
    return True


def _sees(mgr, o, at, far=15.0):
    """Are they looking this way, and is there nothing in between?"""
    if math.dist(o.pos, at) > far:
        return False
    a = math.atan2(-(at[0] - o.pos[0]), -(at[2] - o.pos[2])) - mgr._view_yaw(o)
    if abs(math.atan2(math.sin(a), math.cos(a))) > 1.25 and math.dist(o.pos, at) > 3.0:
        return False
    return P.raycast_visibility(mgr.s.world, (o.pos[0], o.pos[1] + 1.62, o.pos[2]), (at[0], at[1] + 0.9, at[2])) > 0.3


def _about(mgr, o):
    return o.alive and not o.sleeping and not o.body.unconscious and not o.d.get("species") and not o.d.get("collar") and not o.d.get("display")


def watcher(mgr, n, v):
    """Who is looking on, of those whose opinion counts: the one that matters most - or None."""
    best = None
    for o in mgr.active.values():
        if o is n or o is v or o.age < 10 or not _about(mgr, o) or not _sees(mgr, o, n.pos, 14.0):
            continue
        r = o.mind.rel.get(v.id) or {}
        k = 1.0 + (2.0 if r.get("kin") or r.get("like", 0.0) > 0.5 else 0.0) + (1.5 if o.profession in UNIFORM else 0.0) - math.dist(o.pos, n.pos) * 0.05
        if best is None or k > best[0]:
            best = (k, o.id)
    p = mgr.s.player
    d = math.dist(p.pos, n.pos)
    if d < 11.0 and p.body.alive and not getattr(p, "noclip", False):
        a = math.atan2(-(n.pos[0] - p.pos[0]), -(n.pos[2] - p.pos[2])) - p.yaw
        if abs(math.atan2(math.sin(a), math.cos(a))) < 1.0 and P.raycast_visibility(mgr.s.world, (p.pos[0], p.pos[1] + 1.6, p.pos[2]), (n.pos[0], n.pos[1] + 0.9, n.pos[2])) > 0.3 \
                and (best is None or 1.3 - d * 0.05 > best[0]):
            best = (1.3 - d * 0.05, p.id)
    return best[1] if best else None


# ================================================================== at it
@A.register
class FromTheDead(A.Action):
    """There is a weapon beside somebody dead, and they want it."""
    name = "loot"
    label = "standing over somebody's body"
    group = "curiosity"

    def start(self, npc, ctx):
        self.eid, self.vid, self.q = self.kw.get("item"), self.kw.get("body"), float(self.kw.get("qualm", 0.4))
        e, v = ctx.s.entities.items.get(self.eid), ctx.active.get(self.vid)
        if e is None or v is None or v.alive or not GP._can(npc):
            return False
        r = npc.mind.rel.get(self.vid) or {}
        self.kin = bool(r.get("kin"))
        self.duty = npc.profession in UNIFORM           # (it is their work: into keeping with it, before anybody else finds it)
        self.knew = self.kin or r.get("familiarity", 0.0) > 0.15 or r.get("like", 0.0) > 0.3
        self.inst, self.wid = e.item, WG.spec(e.item)["id"]
        self.pt, self.said, self.seen, self.more, self.got, self.want = 0.0, set(), None, [], None, None
        self.phase = "go"
        T = GP.lean
        self.bold = clamp(1.0 - self.q * 1.6 + T(npc, "rebellious", "menacing", "aggressive") * 0.4 - T(npc, "anxious", "shy") * 0.4)
        self.secs = (0.3 if self.q < 0.15 else 0.8 + self.q * 1.5) * random.uniform(0.8, 1.2)
        self.peer = random.uniform(1.1, 2.0)
        self.knelt = random.uniform(1.7, 2.6)
        return self.go(npc, ctx, A._cell_of(e.pos), near=1.2, max_nodes=1500)

    def _to(self, phase):
        self.phase, self.pt = phase, 0.0
        self.said = set()

    def _once(self, key, at=0.0):
        if key in self.said or self.pt < at:
            return False
        self.said.add(key)
        return True

    def step(self, npc, ctx, dt):
        self.t += dt
        self.pt += dt
        now = ctx.now()
        e, v = ctx.s.entities.items.get(self.eid), ctx.active.get(self.vid)
        if self.t > 70.0 or v is None or v.alive or not GP._can(npc) or getattr(npc, "gp", None) is not None:
            return "done"
        if now - getattr(npc, "struck_t", -1e9) < 1.0:
            return "fail"
        if e is None and self.phase in ("go", "over", "about", "kneel"):
            # (somebody was quicker)
            if math.dist(v.pos, npc.pos) < 5.0:
                _word(ctx, npc, "sp_late", now=now)
            return "done"
        return getattr(self, "_" + self.phase)(npc, ctx, v, e, dt, now)

    def _still(self, npc, at, dt):
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim, npc.pose = "idle", None
        GP._turn(npc, math.atan2(-(at[0] - npc.pos[0]), -(at[2] - npc.pos[2])), min(1.0, dt * 6.0))

    def _go(self, npc, ctx, v, e, dt, now):
        r = self.move(npc, ctx, dt)
        if r == "stuck":
            leave_it(npc, self.wid, now, 60.0)
            return "fail"
        if r == "arrived" or math.dist(e.pos, npc.pos) < 1.4:
            self.mover = self.search = None
            self._to("over")
        return "run"

    # ---- so that is what it looks like
    def _over(self, npc, ctx, v, e, dt, now):
        self._still(npc, v.pos, dt)
        npc.look = ("ent", self.vid)
        if self.q > 0.45:
            GP.show(npc, "bowed" if GP.lean(npc, "pious", "spiritual") > 0.4 or self.knew else "stare", 0.2, now, 1)
        npc.gp_face = (("sad" if self.knew else "worried" if self.q > 0.3 else "neutral", 0.35 + self.q * 0.5), now + 0.6)
        if self.pt > self.secs:
            self._to("about" if (self.q > 0.18 or self.kin) and not self.duty else "take")
        return "run"

    # ---- nobody looking?
    def _about(self, npc, ctx, v, e, dt, now):
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim, npc.pose = "idle", None
        if not self.kin:
            GP.show(npc, "lookout", 0.3, now, 1)
            npc.look = ("yaw", npc.yaw + 1.2 * math.sin(self.pt * 3.4))
        if self.seen is None and self._once(int(self.pt / 0.3)) and self.pt > 0.3:
            self.seen = watcher(ctx, npc, v)
            if self.seen is not None and not self.kin:
                if self.bold < 0.45:
                    # (not with somebody watching: they were only looking)
                    npc.look, npc.look_t = ("ent", self.seen), now
                    GP.overlay(npc, "nervous", 1.8, 0.35, now)
                    _word(ctx, npc, "sp_watched", by=self.seen, now=now)
                    leave_it(npc, self.wid, now, 180.0)
                    npc.mind.feel("shame", 0.25, self.seen, "they saw me by the body", None, now)
                    return "done"
                self.peer = self.pt + 1.0
                _word(ctx, npc, "sp_brazen", by=self.seen, now=now)
        if self.seen is not None and not self.kin:
            GP.show(npc, "disapprove", 0.0, now, 1)
            npc.look, npc.look_t = ("ent", self.seen), now
            at = ctx.entity_pos(self.seen)
            if at is not None:
                GP._turn(npc, math.atan2(-(at[0] - npc.pos[0]), -(at[2] - npc.pos[2])), min(1.0, dt * 5.0))
        if self.pt > self.peer or self.kin:
            self._to("kneel" if self.q > 0.27 or self.knew else "take")
        return "run"

    # ---- by them; and what there is to say
    def _kneel(self, npc, ctx, v, e, dt, now):
        from . import aftermath as AF
        lay = AF.lain(v)
        a, b = (lay["hips"], lay["neck"]) if lay is not None else ((v.pos[0], v.pos[2]), (v.pos[0], v.pos[2]))
        k = clamp(((npc.pos[0] - a[0]) * (b[0] - a[0]) + (npc.pos[2] - a[1]) * (b[1] - a[1])) / (((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) or 1.0), 0.45, 0.9)
        at = (a[0] + (b[0] - a[0]) * k, v.pos[1] + 0.2, a[1] + (b[1] - a[1]) * k)
        self._still(npc, at, dt)
        dx, dz = at[0] - npc.pos[0], at[2] - npc.pos[2]
        d = math.hypot(dx, dz)
        if abs(d - 0.66) > 0.1 and d > 0.05:
            s = 1.0 if d > 0.66 else -1.0
            GP._slide(ctx, npc, dx / d * s, dz / d * s, min(1.4, abs(d - 0.66) * 3.0))
        GP.show(npc, "kneelby", 0.2, now, 1)
        npc.wp_on = ("kneelby", self.vid, "chest", 0, 0.5, 0.4)
        npc.look = ("ent", self.vid)
        npc.gp_face = (("sad", 0.6), now + 0.6)
        if self._once("sorry", 0.55):
            _word(ctx, npc, "sp_sorry", them=self.vid, now=now)
        if self.pt > self.knelt:
            npc.wp_on = None
            if not self.kin and random.random() < (self.q - 0.45) * 1.6 - WM.protection_need(npc) * 0.6:
                self._to("leave")
            else:
                self._to("take")
        return "run"

    # ---- no
    def _leave(self, npc, ctx, v, e, dt, now):
        self._still(npc, v.pos, dt)
        GP.show(npc, "bowed", 0.1, now, 1)
        npc.look = ("ent", self.vid)
        if self._once("no", 0.4):
            _word(ctx, npc, "sp_leave", them=self.vid, now=now)
        if self.pt < 2.4:
            return "run"
        leave_it(npc, self.wid, now, 900.0)
        npc.mind.feel("contentment", 0.1, None, "I left it with them", None, now)
        npc.mind.remember(now, "left", "I could have taken %s off %s's body, and let it lie" % (WG.describe(self.inst), ctx.name_of(self.vid)), self.vid,
                          [round(x) for x in npc.pos], 0.05, 0.35, tags=["weapon", "death"])
        return "done"

    # ---- and yes
    def _take(self, npc, ctx, v, e, dt, now):
        was = self.got
        r = take_up(ctx, npc, self, self.eid, dt, how="fetched" if self.duty else "dead")
        if r == "fail":
            return "fail"
        if self.got is not None and was is None:
            self.inst = getattr(npc, "hw", None) or self.inst
            if self.duty:
                _word(ctx, npc, "sp_keeping", inst=self.inst, now=now)
            elif self.q < 0.3 and not self.kin:
                _word(ctx, npc, "sp_take", inst=self.inst, now=now)
            self._after(npc, ctx, v, now)
        if r != "done":
            return "run"
        ammo = WG.spec(self.inst)["st"].get("ammo")
        self.more = [x.id for x in ctx.s.entities.near(npc.pos, 2.8) if ammo and x.item.get("k") == ammo and (not x.owner or x.owner == npc.id or self.kin or self.q < 0.5)][:3]
        if not self.more:
            return "done"
        self.keep, npc.hd_want = getattr(npc, "hd_want", None), None
        self._to("rounds")
        return "run"

    # ---- and what there is to feed it
    def _rounds(self, npc, ctx, v, e, dt, now):
        eid = self.more[0]
        x = ctx.s.entities.items.get(eid)
        if x is not None:
            self._still(npc, x.pos, dt)
            dx, dz = x.pos[0] - npc.pos[0], x.pos[2] - npc.pos[2]
            d = math.hypot(dx, dz)
            if d > 0.72:
                GP._slide(ctx, npc, dx / d, dz / d, min(1.6, (d - 0.55) * 3.0))
            npc.look = ("pos", tuple(x.pos))
        GP.show(npc, "takeup", 0.0, now, -1)            # (with the hand that has nothing in it)
        npc.wp_on = ("takeup", eid, "item", 0, 0.5, 0.5)
        if x is not None and self.pt < 0.8:
            return "run"
        if x is not None and ctx.npc_pickup(npc, eid, "dead"):
            npc.held, npc.wdrawn = self.inst["k"], True
            npc.hw = self.inst
            if self._once("rounds"):
                _word(ctx, npc, "sp_rounds", now=now)
        self.more.pop(0)
        self.pt = 0.0
        if self.more:
            return "run"
        end_up(npc)
        npc.hd_want, self.keep = self.keep, None
        return "done"

    def _after(self, npc, ctx, v, now):
        """What it leaves with them."""
        what, who = WG.describe(self.inst), ctx.name_of(self.vid)
        if self.duty and not self.kin:
            npc.mind.remember(now, "secured", "I took charge of %s that lay by %s's body" % (what, who), self.vid, [round(x) for x in npc.pos], 0.0, 0.4, tags=["weapon", "death"])
            return
        npc.mind.remember(now, "looted", "I kept %s that was %s's" % (what, who) if self.kin else "I took %s off %s's body" % (what, who), self.vid,
                          [round(x) for x in npc.pos], 0.1 - self.q * 0.7, 0.4 + self.q * 0.3, tags=["weapon", "death"])
        if self.q > 0.3 and not self.kin:
            npc.mind.feel("guilt", (self.q - 0.15) * 0.6, self.vid, "I took what was %s's" % who, None, now)
        elif self.kin:
            npc.mind.feel("grief", 0.25, self.vid, "it was %s's" % who, None, now)

    def stop(self, npc, ctx):
        end_up(npc, self)
        if self.__dict__.get("keep") is not None:
            npc.hd_want, self.keep = self.keep, None    # (called away while they were after the rounds: the look at it is still to come)
        super().stop(npc, ctx)


# ================================================================== and what others think of it
def robbed(mgr, who, inst, v, now):
    """Somebody takes a weapon off somebody dead, and there are people about."""
    if not hasattr(mgr, "gp_h") or v.d.get("species"):
        return
    p = mgr.s.player
    a = None if who == p.id else mgr.active.get(who)
    if a is None and who != p.id:
        return
    pos = p.pos if a is None else a.pos
    theirs = (a.mind.rel.get(v.id) or {}) if a is not None else {}
    if theirs.get("kin") or (a is not None and a.profession in UNIFORM):
        return                                          # (who else; and whoever takes it into keeping)
    last = getattr(mgr, "sp_last", None)
    if last is not None and last[0] == (who, v.id) and now - last[1] < 12.0:
        return                                          # (they have heard it)
    mgr.sp_last = ((who, v.id), now)
    seen = []
    for o in mgr.active.values():
        if o is a or o is v or o.age < 6 or not _about(mgr, o) or isinstance(o.combat, str) or getattr(o, "gp", None) is not None or not _sees(mgr, o, pos):
            continue
        r = o.mind.rel.get(v.id) or {}
        near = bool(r.get("kin")) or r.get("romance", 0.0) > 0.4 or r.get("like", 0.0) > 0.45
        seen.append((0 if near else 1 if o.profession in UNIFORM and o.age >= 18 else 2, math.dist(o.pos, pos), o.id, near))
    seen.sort()
    what, name, taker, said, wid = WG.describe(inst), mgr.name_of(v.id), mgr.name_of(who), 0, WG.spec(inst)["id"]
    for rank, d, oid, near in seen:
        o = mgr.active[oid]
        r = o.mind.rel.get(who) or {}
        own = r.get("kin") or r.get("like", 0.0) > 0.6
        T = GP.lean
        if o.age < 13:
            key, pose, rank = None, "sob" if near else "stare", 0        # (a child only looks; and it stays with them)
            o.mind.remember(now, "robbed", "%s took %s off %s's body" % (taker, what, name if near else "somebody"), who, [round(x) for x in pos], -0.5, 0.5, tags=["death", "weapon"], about=v.id)
        elif near:
            o.mind.adjust(who, like=-0.12 if own else -0.35, trust=-0.15 if own else -0.4)
            o.mind.feel("anger", 0.3 if own else 0.65, who, "%s took it off %s's body" % (taker, name), None, now)
            o.mind.remember(now, "robbed", "%s took %s off %s's body" % (taker, what, name), who, [round(x) for x in pos], -0.7, 0.7, tags=["death", "weapon"], about=v.id)
            key, pose = "sp_theirs", "protest"
            if o.age >= ADULT and wid not in _owed(mgr):
                _owed(mgr)[wid] = {"who": who, "to": o.id, "body": v.id, "until": now + 600.0}
        elif rank == 1:
            key, pose = "sp_law", "disapprove"
        elif o.age >= 13 and T(o, "lawful", "community", "pious", "spiritual", "kind") * 0.7 + o.values.get("honesty", 0.5) * 0.5 > 0.55:
            o.mind.adjust(who, like=-0.02 if own else -0.08, trust=-0.02 if own else -0.08)
            o.mind.remember(now, "robbed", "%s took %s off somebody's body" % (taker, what), who, [round(x) for x in pos], -0.35, 0.35, tags=["death", "weapon"], about=v.id)
            key, pose = "sp_shame", "disapprove"
        elif T(o, "greedy", "rough", "curious") > 0.5:
            key, pose = "sp_more", "wonder"
        else:
            continue
        if said >= 3 or (said and rank == 2 and random.random() < 0.5):
            continue
        mgr.gp_q.append((now + 0.45 + said * 1.5 + random.uniform(0.0, 0.5), oid, _tell, {"key": key, "by": who, "them": v.id, "pose": pose, "wid": wid}))
        said += 1


def _tell(mgr, o, now, key=None, by=None, them=None, pose=None, wid=None, lying=False):
    """... out loud, to their face."""
    if not GP._can(o):
        return
    o.look, o.look_t = ("ent", by), now
    GP.overlay(o, pose, 2.8, 0.2, now)
    at = mgr.entity_pos(by)
    if at is not None:
        GP._turn(o, math.atan2(-(at[0] - o.pos[0]), -(at[2] - o.pos[2])))
    if key:
        _word(mgr, o, key, by=by, them=them, now=now, loud=key == "sp_theirs")
    a = mgr.active.get(by)
    if a is not None and key in ("sp_theirs", "sp_law"):
        mgr.gp_q.append((now + random.uniform(1.3, 2.0), by, _answer, {"to": o.id, "wid": wid, "body": them, "law": key == "sp_law"}))


def _answer(mgr, n, now, to=None, wid=None, body=None, law=False, lying=False):
    """Whoever has it hears that: they put it back, or they do not."""
    from . import handling as HD
    inst = HD.mine(n, wid)
    o = mgr.active.get(to)
    if inst is None or o is None or not GP._can(n) or isinstance(n.combat, str):
        return
    v = mgr.active.get(body)
    q = qualms(mgr, n, v) if v is not None else 0.4
    r = n.mind.rel.get(to) or {}
    gives = q * 1.3 + (0.35 if law else 0.15) + max(0.0, r.get("like", 0.0)) * 0.4 - WM.protection_need(n) * 0.4 - GP.lean(n, "greedy", "rebellious", "menacing", "proud") * 0.35 + random.uniform(-0.15, 0.15)
    n.look, n.look_t = ("ent", to), now
    if gives < 0.5:
        GP.overlay(n, "defy", 2.4, 0.0, now)
        _word(mgr, n, "sp_defy", by=to, now=now)
        o.mind.adjust(n.id, like=-0.15)
        return
    _word(mgr, n, "sp_back", by=to, now=now)
    n.mind.feel("shame", 0.35, to, "I was told to put it back", None, now)
    leave_it(n, wid, now, 1200.0)
    if not (n.held and getattr(n, "hw", None) is inst and mgr._drop_held(n, "surrender")):
        i = next((i for i, s in enumerate(n.inv.slots) if s is inst), None)
        part = n.inv.take_slot(i, 1) if i is not None else None
        if part:
            mgr._let_fall(n, part, "surrender")
    br = mgr.brains.get(n.id)
    if br is not None and br.current is not None and br.current.name in ("handle", "loot", "pickup"):
        br.finish(mgr, interrupted=True)
    e = min((x for x in mgr.s.entities.items.values() if (WG.spec(x.item) or {}).get("id") == wid), key=lambda x: math.dist(x.pos, n.pos), default=None)
    if e is None or not put_down(mgr, n.id, e, now) and not law:
        o.mind.adjust(n.id, like=0.08)


# ---- given back
def _owed(mgr):
    """{a weapon taken off somebody's body: who has it, and which of their own said it should be put back}"""
    o = mgr.__dict__.setdefault("sp_owed", {})
    if len(o) > 24:
        now = mgr.now()
        for k in [k for k, x in o.items() if x["until"] < now] or [next(iter(o))]:
            o.pop(k)
    return o


def _claim(mgr, wid, now, who=None, to=None):
    x = _owed(mgr).get(wid)
    if x is None or x["until"] < now or (who is not None and x["who"] != who) or (to is not None and x["to"] != to):
        return None
    o = mgr.active.get(x["to"])
    return (x, o) if o is not None and o.alive else None


def _made_good(mgr, o, x, inst, now):
    """... to whoever wanted it back: that counts, if not for everything."""
    _owed(mgr).pop(WG.spec(inst)["id"], None)
    name = mgr.name_of(x["body"])
    o.mind.adjust(x["who"], like=0.3, trust=0.3)
    o.mind.feel("gratitude", 0.45, x["who"], "%s gave back what was %s's" % (mgr.name_of(x["who"]), name), None, now)
    o.mind.remember(now, "given back", "%s gave back %s that was %s's" % (mgr.name_of(x["who"]), WG.describe(inst), name), x["who"], [round(v) for v in o.pos], 0.4, 0.55,
                    tags=["weapon", "death"], about=x["body"])


def put_down(mgr, who, e, now):
    """A weapon laid down or thrown down: if it came off somebody dead, and one of theirs who wanted it back is near, it is theirs to keep."""
    if WG.spec(e.item) is None or not hasattr(mgr, "gp_h"):
        return False
    q = _claim(mgr, WG.spec(e.item)["id"], now, who)
    if q is None:
        return False
    x, o = q
    v = mgr.active.get(x["body"])
    if min(math.dist(o.pos, e.pos), math.dist(v.pos, e.pos) + 4.0 if v is not None else 99.0) > 12.0 or not GP._can(o):
        return False
    e.owner = o.id
    _made_good(mgr, o, x, e.item, now)
    o.hd_want = ("fetch", e.id, now + 1.5)
    mgr.gp_q.append((now + 0.7, o.id, _thanks, {"to": who, "them": x["body"]}))
    return True


def _thanks(mgr, o, now, to=None, them=None, lying=False):
    if GP._can(o):
        o.look, o.look_t = ("ent", to), now
        GP.overlay(o, "thanks", 2.2, 0.0, now)
        _word(mgr, o, "sp_thanks", by=to, them=them, now=now)


def given_back(mgr, n, inst, by, now):
    """Put into their hands (ai/handling.py gift): is it that one?  Then: what they do with it."""
    w = WG.spec(inst)
    q = _claim(mgr, w["id"], now, by, n.id) if w is not None else None
    if q is None:
        return None
    from . import handling as HD
    _made_good(mgr, n, q[0], inst, now)
    _thanks(mgr, n, now, by, q[0]["body"])
    a = next((x for x in ("polish", "wipe", "heft") if x in HD.ACTS[HD.kind_of(w)]), None)
    return [("wait", None, None, 2.4)] + ([(a, "sp_kept", None)] if a else [])


CLOSE = ("sp_sorry", "sp_leave", "sp_theirs", "sp_thanks", "sp_kept")           # (what is said of the dead: how these two were counts, not how they are with whoever hears it)
GL.LINES.update({
    "sp_sorry": {"any": ["Forgive me. You won't be needing it.", "Sorry, friend. I need it more than you do now.", "I'd ask, if you could still answer.", "Rest easy. I'll put it to some use."],
                 "pious": ["Go in peace. And forgive me this.", "May you walk in light. I'm only borrowing it."], "rough": ["No hard feelings.", "You'd do the same."],
                 "anxious": ["Please don't open your eyes. Please don't open your eyes.", "I'm sorry, I'm sorry, I'm sorry."], "greedy": ["Nothing personal."],
                 "uniform": ["I'll see that somebody gets it."], "old": ["I've outlived another one. Lend me this, will you?"], "teen": ["Oh no. Okay. Quick. Quick."],
                 "kin": ["You'd want me to have it. I know you would.", "I'll keep it for you, {them}. I promise."], "friend": ["I'll look after it for you, {them}.", "You always said I should have one."],
                 "calm": ["It's no use to you here."]},
    "sp_take": {"any": ["That's coming with me.", "Don't mind if I do.", "Look at that. Just lying there.", None], "rough": ["Finders keepers.", "Didn't do you much good, did it?"],
                "greedy": ["Well, well. What have we here?", "Now that's worth something."], "curious": ["Let's see what you were carrying."], "uniform": ["This comes with me."],
                "proud": ["Better in my hand."], "anxious": ["Mine now. Mine. Go, go, go."]},
    "sp_keeping": {"any": ["I'll hold on to that.", "Before anybody else finds it.", "One less on the street."], "uniform": ["That goes into keeping.", "Nobody else touches this. It's evidence."]},
    "sp_thanks": {"any": ["...Thank you.", "Thank you. It was {them}'s. It's all I have of them.", "I'm sorry I shouted. Thank you."], "kin": ["Thank you. {them} would have... thank you."],
                  "proud": ["You did the right thing."], "rough": ["Right. Good. ...Thanks."], "anxious": ["Oh, thank you. Thank you."], "old": ["There's some decency left, then."]},
    "sp_kept": {"any": ["I'll keep it safe.", "It still has the marks of their hand.", None], "kin": ["I'll look after it. I promise."], "rough": ["Stupid thing. Look at it."]},
    "sp_dive": {"any": ["No you don't!", "Get away from that!", None, None], "anxious": ["Please, please, please -"], "rough": ["Mine!"]},
    "sp_armed": {"any": ["Now then.", "My turn.", "Come on, then!", "Back! Get back!"], "anxious": ["Stay back! I'll use it! I'll USE it!"], "rough": ["Now we're talking."], "proud": ["That's better."],
                 "uniform": ["Down! On the ground!"], "calm": ["That will do."]},
    "sp_other": {"any": ["I've got another.", "Did you think that was all?", None], "rough": ["Plenty more where that came from."], "proud": ["I never carry just the one."]},
    "sp_kick": {"any": ["You won't be needing that.", "Forget it.", "Don't even think about it."], "rough": ["Fetch."], "uniform": ["Leave it. Hands where I can see them."], "proud": ["Looking for this?"]},
    "sp_rounds": {"any": ["And the rounds.", "Any more for it? ...There.", "You had some to spare. Good.", None], "rough": ["All of it."], "greedy": ["Every last one."]},
    "sp_watched": {"any": ["I was only... seeing if they were breathing.", "I was just looking.", "Somebody ought to cover them up."], "anxious": ["I wasn't going to take anything!"],
                   "proud": ["What? I was paying my respects."], "pious": ["I was only praying for them."], "teen": ["I didn't touch it! I didn't touch anything!"]},
    "sp_brazen": {"any": ["What are you looking at?", "They don't need it.", "Got something to say?"], "rough": ["Keep walking."], "greedy": ["I saw it first."], "uniform": ["Move along."],
                  "calm": ["It's only going to rust out here."]},
    "sp_leave": {"any": ["No. ...No. I can't.", "Leave them what's theirs.", "What am I doing?"], "pious": ["The dead keep what is theirs."], "anxious": ["I can't. I can't touch it."],
                 "rough": ["Ah - keep it."], "friend": ["No. It's yours, {them}. It stays yours."]},
    "sp_late": {"any": ["I saw that first.", "Somebody was quicker.", None], "greedy": ["That was mine!"]},
    "sp_theirs": {"any": ["That's {them}'s! Put it down!", "Get your hands off that! That was {them}'s!", "They're not even cold!"],
                  "kin": ["That was {them}'s! You put that back! You put that BACK!", "Don't you touch them! Don't you TOUCH them!"], "friend": ["That's {them} lying there! Leave it!"],
                  "calm": ["Put that back. It was {them}'s."], "anxious": ["Please... please, that's {them}'s."], "old": ["Have you no shame? That's {them} lying there!"]},
    "sp_law": {"any": ["Leave that where it is.", "Hands off the body.", "Nobody takes anything from here. Put it back.", "That's not yours to take."]},
    "sp_shame": {"any": ["Robbing the dead. What have we come to?", "Have some respect.", "They were somebody, you know."], "pious": ["Shame on you. Shame.", "The dead will remember that."],
                 "old": ["In my day we buried them first."], "rough": ["That's low."], "teen": ["That's... really messed up."]},
    "sp_more": {"any": ["Anything left?", "Good find.", None], "greedy": ["Did you check the pockets?", "Halves?"], "curious": ["What is it? What've they got?"], "rough": ["Nice one."]},
    "sp_back": {"any": ["All right. All right. Here.", "I didn't know. I'm sorry.", "Take it. I shouldn't have.", "There. It's back. All right?"], "anxious": ["I'm sorry! I'm sorry. Here."],
                "rough": ["Fine. Keep it."], "pious": ["You're right. Forgive me."], "teen": ["Okay! Okay. I'm putting it down."]},
    "sp_defy": {"any": ["They've no use for it now.", "It's mine now.", "No."], "rough": ["You want it? Come and get it."], "greedy": ["Finders keepers."], "proud": ["I don't answer to you."],
                "anxious": ["I need it! You don't understand, I need it!"]},
    "sp_mine": {"any": ["You kept it well, whoever you were.", "It'll do more good here than in the mud.", "Still warm...", "Well. You're with me now."], "pious": ["I'll carry it for both of us."],
                "rough": ["Didn't do them much good."], "greedy": ["What would they give me for this?"], "anxious": ["Now let them try. Now let them try it."]},
})
