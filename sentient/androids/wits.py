"""What an android makes of whatever it was not expecting.

Anything at all can happen in front of one.  It has no reaction in store for each thing that might; it has a way of taking anything:

  SEEN     what there is in a thing that happens - how much harm, how far it goes against the way a place is kept, how much of a mess
           it makes, how loud, how odd, how badly somebody needs help in it, how kind it is - and how to say what it is ("standing on
           the counter").  Something nobody thought of is still so harmful, so odd, so loud (`meet` takes the measures themselves).
  meet     the same thing, to this one: what it is to somebody exact, or timid, or fond of the one who did it, or who belongs to them;
           in its own place or in somebody else's; for the first time, or the fourth.  Out of that come a feeling, a memory, a change in
           what it thinks of them - and the one thing, of all it might do, that is most like it: look and say nothing, remark on it, go
           and ask, tell them off, wring its hands, put it right, thank them, help, join in, get out of the way, fetch the watch
  Attend   doing that: it leaves what it was at (duty.py keeps its place there), and goes back to it

A head on a shelf sees it all too, and has only words.

`Wits.step` watches the player with the same eyes: what they stand on, how long they have been staring, whether they have moved at
all this last minute, whose head that is under their arm.  The world's edits, noises, blows and crimes come in from manager.py and
hooks.py.  Fear of a weapon, running, fighting, seeing to the wounded are everybody's (ai/): an android does those as people do.
"""
import math
import random

from ..ai import actions as A
from ..ai import nav
from ..ai import perception as PC
from ..core import errors
from ..core.rng import clamp
from ..world import blocks as B
from . import HEAD, PART, SLOT_NAMES, is_android
from . import catalog as K
from . import duty as DU
from . import lines as X
from . import persona as AP
from . import places as PL

#            how much of each there is in it;  what they are doing, and what they did (for the memory of it)
SEEN = {
    "broke": (dict(harm=0.25, rule=0.85, mess=0.8, noise=0.4, odd=0.4), "breaking the {thing}", "broke the {thing}"),
    "put_odd": (dict(rule=0.35, mess=0.5, odd=0.7), "putting a block of {thing} there", "put {a_thing} in the middle of {place}"),
    "put_nice": (dict(good=0.7, odd=0.35), "putting {a_thing} there", "brought {a_thing} for {place}"),
    "put_back": (dict(good=1.0, odd=0.25), "mending the {thing}", "mended the {thing}"),
    "litter": (dict(rule=0.3, mess=0.6, odd=0.15), "dropping {a_thing} on the floor", "dropped {a_thing} on the floor"),
    "took": (dict(rule=0.5, harm=0.1, odd=0.3), "taking the {thing}", "took the {thing}"),
    "climb": (dict(rule=0.55, mess=0.3, odd=0.8, harm=0.05), "standing on the {thing}", "stood on the {thing}"),
    "run": (dict(rule=0.32, noise=0.35, odd=0.22), "running indoors", "ran about in {place}"),
    "jump": (dict(rule=0.15, noise=0.3, odd=0.6), "jumping up and down", "jumped up and down"),
    "stare": (dict(odd=0.55), "looking at me", "stood and stared at me"),
    "close": (dict(odd=0.4, harm=0.08, rule=0.15), "standing so close", "stood very close to me"),
    "follow": (dict(odd=0.45), "following me about", "followed me about"),
    "way": (dict(rule=0.12, odd=0.1), "standing in the way", "stood in my way"),
    "sneak": (dict(odd=0.55, rule=0.25), "creeping about", "crept about"),
    "bare": (dict(odd=0.75, rule=0.4), "walking about with nothing on", "walked about with nothing on"),
    "rummage": (dict(rule=0.55, odd=0.3), "going through the {thing}", "went through the {thing}"),
    "behind": (dict(rule=0.4, odd=0.3), "standing on this side of the counter", "came round behind the counter"),
    "head": (dict(odd=0.6, need=0.35, harm=0.2), "carrying somebody's head", "was carrying somebody's head"),
    "limb": (dict(odd=0.55, harm=0.15), "carrying somebody's {thing}", "was carrying somebody's {thing}"),
    "fly": (dict(odd=1.0), "not touching the ground", "was off the ground, with nothing holding them up"),
    "music": (dict(good=0.65), "playing", "played something"),
    "shoved": (dict(harm=0.35, rule=0.5, odd=0.2), "pushing me", "pushed me"),
    "afk": (dict(odd=0.55, need=0.2), "standing there like that", "stood quite still for minutes together"),
    "down": (dict(need=1.0, harm=0.45, odd=0.5), "lying on the floor", "went down and did not get up"),
    "fight": (dict(harm=0.75, rule=0.8, noise=0.7, mess=0.4), "fighting", "were fighting"),
    "crime": (dict(harm=0.7, rule=0.9, odd=0.2), "doing that", "did that"),
    "kin": (dict(harm=0.75, need=0.6, odd=0.2), "doing that to one of us", "hurt one of us"),
    "bang": (dict(harm=0.55, noise=1.0, odd=0.5), "making that noise", "made that noise"),
    "thunder": (dict(noise=0.6, harm=0.1, odd=0.08), "thundering", "thundered"),
    "wall": (dict(rule=0.6, harm=0.35, odd=0.9), "walling me in", "walled me in"),
    "blood": (dict(mess=0.9, harm=0.5, odd=0.6, need=0.3), "leaving blood", "left blood on the floor"),
    "ruin": (dict(mess=1.0, harm=0.5, odd=0.5), "taking it all down", "took the place apart"),
    "odd": (dict(odd=0.6), "doing that", "did something I can't put a name to"),
}
# the lines there are for that thing in particular (the rest are said about anything)
OWN_LINE = {"broke": "w_broke", "took": "w_took", "stare": "w_stare", "close": "w_close", "follow": "w_follow", "way": "w_excuse", "bare": "w_bare", "head": "w_head", "limb": "w_limb", "fly": "w_fly",
            "shoved": "w_shoved", "afk": "w_afk", "down": "w_down", "fight": "w_fight", "crime": "w_crime", "kin": "w_kin", "bang": "w_bang", "thunder": "w_thunder", "wall": "w_wall", "blood": "w_blood",
            "ruin": "w_ruin"}
LASTS = ("climb", "run", "jump", "stare", "close", "follow", "sneak", "bare", "behind", "head", "limb", "fly", "afk", "music")     # (what one can be seen to have stopped)
FIXABLE = ("broke", "put_odd", "litter", "blood")
QUIET = {"way": 9.0, "run": 26.0, "jump": 30.0, "stare": 60.0, "close": 45.0, "follow": 150.0, "sneak": 90.0, "bare": 90.0, "behind": 40.0, "head": 200.0, "limb": 200.0, "fly": 120.0, "music": 70.0,
         "afk": 260.0, "down": 60.0, "fight": 40.0, "bang": 7.0, "thunder": 45.0, "blood": 300.0, "ruin": 900.0, "climb": 14.0, "broke": 2.5, "put_odd": 5.0, "put_nice": 9.0, "wall": 40.0, "rummage": 30.0}


def see(world, n, pos):
    """Has it a clear line to there?"""
    eye = (n.pos[0], n.pos[1] + n.eye_h, n.pos[2])
    return PC.raycast_visibility(world, eye, (pos[0], pos[1] + 0.9, pos[2])) > 0.15 or PC.raycast_visibility(world, eye, (pos[0], pos[1] + 0.2, pos[2])) > 0.15


class Wits:
    """The watch they keep (AndroidManager.wits)."""

    def __init__(self, m):
        self.m, self.s = m, m.s
        self.t = self.t2 = 0.0
        self.on = {}                       # what the player is at just now: kind -> [since, thing]
        self.last = None                   # (position, yaw, when they last moved)
        self.hops, self.was_up = [], False
        self.path = []                     # where they have been: [(t, x, z)]
        self.near = {}                     # (kind, unit) -> since: staring at it, standing over it, going where it goes
        self.count = 0

    @property
    def mgr(self):
        return self.s.npcs

    # ================================================================== what the player is up to
    def step(self, dt, now):
        self.t += dt
        if self.t < 0.25:
            return
        dt, self.t = self.t, 0.0
        mine = [n for n in self.mgr.active.values() if is_android(n) and n.alive and not n.body.unconscious and not n.ad.get("dark") and n.ad.get("carried") != "box"]
        if not mine:
            self.on, self.near = {}, {}
            return
        p = self.s.player
        if p.body.alive and not getattr(p, "invisible", False):
            self._player(p, dt, now, mine)
        self.t2 += dt
        if self.t2 >= 1.0:
            self.t2 = 0.0
            for n in mine:
                try:
                    self._others(n, now)
                except Exception:
                    errors.report("an android looking round", who=n.id)
            self._books(p, now)

    def _player(self, p, dt, now, mine):
        w = self.s.world
        last = self.last or (list(p.pos), p.yaw, now)
        gone = math.dist(last[0], p.pos)
        speed = gone / max(dt, 0.05)
        if gone > 0.05 or abs(last[1] - p.yaw) > 0.02:
            still = now
        else:
            still = last[2]
        self.last = (list(p.pos), p.yaw, still)
        fly = bool(getattr(p, "flying", False))
        c = (int(math.floor(p.pos[0])), int(math.floor(p.pos[1] - 0.06)), int(math.floor(p.pos[2])))
        under = w.get(*c) or 0
        k = PL.KIND[under]
        cur = {}
        if not fly and k in ("counter", "table", "desk", "shelf", "stove", "keg", "store", "bed", "sink", "decor", "bench", "machine") and p.pos[1] - c[1] > 0.4 and p.on_ground:
            cur["climb"] = B.BLOCKS[under]["label"].lower()
        if (p.sprint and speed > 1.5 or speed > 5.2) and not fly and speed < 30.0:
            cur["run"] = None
        up = not p.on_ground and not fly
        if self.was_up and not up:
            self.hops = [t for t in self.hops if now - t < 5.0] + [now]
        self.was_up = up
        if len([t for t in self.hops if now - t < 5.0]) >= 4 and speed < 3.0:
            cur["jump"] = None
        if p.crouch and speed > 0.35 and not fly:
            cur["sneak"] = None
        if p.modesty() > 0.6:
            cur["bare"] = None
        if fly:
            cur["fly"] = None
        if now - still > 100.0 and not p.sitting:
            cur["afk"] = None
        it = p.held()
        if it and it.get("k") == HEAD:
            cur["head"] = None
        elif it and it.get("k") == PART:
            cur["limb"] = SLOT_NAMES.get((it.get("ap") or {}).get("s"), "limb")
        for k in [k for k in self.on if k not in cur]:
            del self.on[k]
        for k, th in cur.items():
            self.on.setdefault(k, [now, th])
        if not self.path or now - self.path[-1][0] > 2.0:
            self.path = [q for q in self.path if now - q[0] < 34.0] + [(now, p.pos[0], p.pos[2])]
        after = {"climb": 1.0, "run": 1.3, "jump": 0.0, "sneak": 3.5, "bare": 1.5, "fly": 1.5, "afk": 0.0, "head": 2.0, "limb": 2.0}
        fx, fz, fy = -math.sin(p.yaw) * math.cos(p.pitch), -math.cos(p.yaw) * math.cos(p.pitch), math.sin(p.pitch)
        for n in mine:
            d = math.dist(n.pos, p.pos)
            if d > 16.0:
                self.near.pop(("stare", n.id), None)
                self.near.pop(("follow", n.id), None)
                continue
            aware = float((n.d.get("aware") or {}).get(p.id, 0.0))
            if n.ad.get("carried") == p.id:
                continue
            if aware < 0.45 and d > 2.2:
                continue
            busy = self.mgr.engaged.get(n.id, 0) > now
            # over it, at it, after it
            to = (n.pos[0] - p.pos[0], n.pos[1] + n.eye_h - p.pos[1] - 1.6, n.pos[2] - p.pos[2])
            m_ = math.sqrt(to[0] ** 2 + to[1] ** 2 + to[2] ** 2) or 1.0
            looks = (to[0] * fx + to[1] * fy + to[2] * fz) / m_ > 0.985 and d < 7.0 and speed < 0.4
            for k, is_on, secs in (("stare", looks and not busy, 9.0), ("close", d < 0.95 and not busy and speed < 1.0, 4.0)):
                q = (k, n.id)
                if not is_on:
                    self.near.pop(q, None)
                    continue
                if now - self.near.setdefault(q, now) > secs:
                    self.meet(n, k, p.id, p.pos, now, secs=int(now - self.near[q]))
            if self._follows(n, d, now) and not n.d.get("party"):
                self.meet(n, "follow", p.id, p.pos, now)
            for k, (t0, th) in list(self.on.items()):
                if now - t0 < after.get(k, 1.0):
                    continue
                pl = self.m.places.here(n)
                if k in ("run", "jump", "climb", "sneak") and (pl is None or not PL.boxed(p.pos, pl.box)):
                    continue                                   # (what anybody does out of doors is nobody's business)
                if k == "afk" and d > 7.0:
                    continue
                self.meet(n, k, p.id, p.pos, now, thing=th, mins=int((now - t0) / 60.0) + 2)
            post = n.ad.get("post")
            if post and n.ad.get("role") in ("shop", "clerk", "tavern", "hotel", "library") and math.dist(p.pos, post[:3]) < 1.2 and math.dist(n.pos, post[:3]) < 4.0 and not busy:
                if now - self.near.setdefault(("behind", n.id), now) > 3.0:
                    self.meet(n, "behind", p.id, p.pos, now)
            else:
                self.near.pop(("behind", n.id), None)

    def _follows(self, n, d, now):
        tr = n.__dict__.setdefault("_trail", [])
        if not tr or now - tr[-1][0] > 2.0:
            tr.append((now, n.pos[0], n.pos[2]))
            del tr[:-17]
        if d > 6.0 or len(tr) < 15 or len(self.path) < 14:
            return False
        run = sum(math.hypot(a[1] - b[1], a[2] - b[2]) for a, b in zip(tr, tr[1:]))
        return run > 16.0 and sum(1 for a, b in zip(tr[-14:], self.path[-14:]) if math.hypot(a[1] - b[1], a[2] - b[2]) < 7.0) >= 13

    def still(self, kind, n, who, now):
        """Are they still at it?"""
        if who == self.s.player.id:
            if kind in ("stare", "close", "behind"):
                return (kind, n.id) in self.near
            if kind == "music":
                return now - getattr(self, "_music_t", -1e9) < 3.0
            if kind == "follow":
                return False
            return kind in self.on
        o = self.mgr.active.get(who)
        return bool(o is not None and (kind == "run" and o.anim == "run" or kind == "fight" and o.combat))

    # ================================================================== everybody else, and the state of the floor
    def _others(self, n, now):
        for pc in n.percepts:
            if pc.get("kind") not in ("person", "corpse") or pc["dist"] > 13.0:
                continue
            o = self.mgr.active.get(pc["id"])
            if o is None or is_android(o):
                continue
            if (o.body.unconscious and not o.sleeping or not o.alive) and pc["dist"] < 11.0:
                self.meet(n, "down", o.id, o.pos, now, alive=o.alive)
            elif isinstance(o.combat, str) and o.combat != n.id and o.anim not in ("idle", "walk") and o.combat != self.s.player.id:
                self.meet(n, "fight", o.id, o.pos, now)
            elif o.anim == "run" and o.age < 14 and o.mind.emotions.get("fear", 0.0) < 0.3:
                pl = self.m.places.of(n)
                if pl is not None and not pl.open_air and PL.boxed(o.pos, pl.box):
                    self.meet(n, "run", o.id, o.pos, now)
        for pos, lvl, kind, src, yaw in n.heard or ():
            if src == n.id or lvl < 0.12:
                continue
            if kind in ("gunshot", "explosion", "screech"):
                self.meet(n, "bang", src, pos, now, lvl=lvl)
            elif kind == "thunder" and lvl > 0.3:
                self.meet(n, "thunder", None, pos, now, lvl=lvl)
            elif kind == "music" and src == self.s.player.id and lvl > 0.2:
                self._music_t = now
                self.meet(n, "music", src, pos, now)
            elif kind in ("rummage", "rattle") and src == self.s.player.id:
                pl = self.m.places.of(n)
                if pl is not None and PL.boxed(pos, pl.box) and n.ad.get("own") != src:
                    self.meet(n, "rummage", src, pos, now, thing="cupboards" if kind == "rummage" else "locks")
        st = getattr(self.s, "stains", None)
        if st is not None and now - getattr(n, "_st_t", -1e9) > 4.0:
            n._st_t = now
            for o in st.near(n.pos, 5.0)[:3]:
                if o.k in (1, 2, 3, 5) and see(self.s.world, n, (o.x, o.y, o.z)):
                    self.meet(n, "blood", o.by, (o.x, o.y, o.z), now)
                    break
        if not n.thing:
            pl = self.m.places.of(n)
            if pl is not None:
                if getattr(n, "_peak_of", None) != pl.key:
                    n._peak_of, n._peak = pl.key, 0                       # (another place altogether)
                n._peak = max(n._peak, len(pl.spots))
                if n._peak >= 8 and (len(pl.spots) < n._peak * 0.3 or len(pl.holes) > 45) and PL.boxed(n.pos, pl.box, 6.0):
                    who = next((h[3] for h in reversed(list(pl.holes.values())) if h[3]), None)
                    self.meet(n, "ruin", who, n.pos, now)
                for en in pl.lying(now):
                    if en.thrown_by == self.s.player.id and en.age < 14.0 and en.id not in pl.marks and math.dist(en.pos, n.pos) < 12.0:
                        pl.marks[en.id] = "seen"
                        if en.item["k"] in PL.LITTER or not DU._keeps(en.item):
                            self.meet(n, "litter", self.s.player.id, en.pos, now, thing=DU.thing(en.item))

    def _books(self, p, now):
        """The library's own, going out under somebody's arm: written down as a loan, whatever they thought it was."""
        for pl in self.m.places.around(p.pos, 3.0):
            if pl.e is None or now - pl.kept_t > 60.0 or p.id in pl.loans:
                continue
            it = next((q for q in p.inv.slots if q and q.get("lib") == pl.key), None)
            if it is None:
                continue
            for n in self.mgr.active.values():
                if is_android(n) and not n.thing and self.m.places.of(n) is pl and not n.body.unconscious and math.dist(n.pos, p.pos) < 13.0 and see(self.s.world, n, p.pos):
                    from ..items import items as I
                    pl.loans[p.id] = [I.name_of(it), round(now, 1), 0]
                    AP.say(self.mgr, n, "took_book", force=True, title=I.name_of(it))
                    n.look, n.look_t = ("ent", p.id), now
                    n.mind.remember(now, "work", "%s took '%s' out" % (p.name, I.name_of(it)), p.id, [round(v) for v in n.pos], 0.1, 0.3, tags=["android", "book"])
                    break

    # ================================================================== the world's edits; what is done to others
    def _round(self, pos, r=16.0, but=None):
        return [n for n in self.mgr.active.values() if is_android(n) and n.alive and n.id != but and not n.body.unconscious and not n.ad.get("dark") and n.ad.get("carried") != "box"
                and math.dist(n.pos, pos) < r]

    def broke(self, c, bid, meta, tile, cause, now):
        who = cause[1] if isinstance(cause, (tuple, list)) and len(cause) > 1 and cause[0] in ("player", "npc") else None
        losses = {p.key: loss for p, loss in self.m.places.on_broken(c, bid, meta, tile, who, now)}
        if who is None:
            return
        pos = (c[0] + 0.5, c[1] + 0.5, c[2] + 0.5)
        nm = B.BLOCKS[bid]["label"].lower()
        for n in self._round(pos, 15.0, but=who):
            pl = self.m.places.of(n) or self.m.places.here(n)
            if pl is None or not losses.get(pl.key) and not (PL.boxed(pos, pl.box) and pl.e is not None and "natural" not in B.BLOCKS[bid]["tags"] and pl.key not in losses):
                continue
            if see(self.s.world, n, pos) or math.dist(n.pos, pos) < 6.0:
                self.meet(n, "broke", who, pos, now, thing=nm)

    def put(self, c, bid, actor, now):
        who = actor[1] if actor and len(actor) > 1 else None
        res = {p.key: r for p, r in self.m.places.on_put(c, bid, who, now)}
        if who is None or actor[0] != "player":
            return
        pos = (c[0] + 0.5, c[1] + 0.5, c[2] + 0.5)
        nm = B.BLOCKS[bid]["label"].lower()
        for n in self._round(pos, 13.0):
            pl = self.m.places.of(n)
            r = res.get(pl.key) if pl is not None else None
            if r and see(self.s.world, n, pos):
                self.meet(n, {"mended": "put_back", "nice": "put_nice", "odd": "put_odd"}[r], who, pos, now, thing=nm)
            if not n.thing and math.dist(n.pos, pos) < 2.6 and self._walled(n):
                self.meet(n, "wall", who, pos, now)

    def _walled(self, n):
        """Is there no way off the spot it stands on?"""
        w = self.s.world
        x, y, z = A.feet_cell(n)
        for dx, dz in B.DIRS:
            for dy in (0, 1, -1):
                if nav.node_ok(w, x + dx, y + dy, z + dz):
                    return False
            v = w.get(x + dx, y, z + dz)
            if v and B.SHAPE[v] == "door":
                return False
        return True

    def crime(self, n, crime, culprit, victim, pos, now):
        """It saw that (npcs.py witness)."""
        if crime == "theft" and culprit == n.ad.get("own") and now - (n.ad.get("bond") or {}).get("t", -1e9) < 3.0:
            return                                             # (it was what was stolen: bond.py has seen to what it makes of that)
        did = {"theft": "stealing", "assault": "hurting %s", "murder": "killing %s", "kidnapping": "taking %s away", "robbery": "robbing %s"}.get(crime, "doing that")
        if "%s" in did:
            did = did % (self.mgr.name_of(victim) if victim else "somebody")
        v = self.mgr.active.get(victim) if victim else None
        self.meet(n, "kin" if v is not None and is_android(v) else "crime", culprit, pos, now, doing=did, did=did)

    def kin(self, victim, by, now, what="doing that to one of us"):
        """Something is done to one of them in front of the others."""
        for n in self._round(victim.pos, 13.0, but=victim.id):
            if by != n.id and see(self.s.world, n, victim.pos):
                self.meet(n, "kin", by, victim.pos, now, doing=what, victim=victim.id)

    def in_the_way(self, n, now):
        """It has somewhere to go, and somebody is standing in it."""
        fx, fz = -math.sin(n.yaw), -math.cos(n.yaw)
        best = None
        p = self.s.player
        for pid, pos in [(p.id, p.pos)] + [(o.id, o.pos) for o in self.mgr.active.values() if o is not n and o.alive]:
            d = math.dist(pos, n.pos)
            if d < 1.35 and (pos[0] - n.pos[0]) * fx + (pos[2] - n.pos[2]) * fz > 0.1 and (best is None or d < best[0]):
                best = (d, pid, pos)
        if best is not None:
            self.meet(n, "way", best[1], best[2], now)
        return best is not None

    # ================================================================== and what it makes of it
    def meet(self, n, kind, who, pos, now, thing=None, lvl=0.5, **kw):
        """Something has happened in front of n.  kw: doing/did (words), harm, rule, mess, noise, odd, need, good (measures, over SEEN's)."""
        spec = SEEN.get(kind) or SEEN["odd"]
        q = n.__dict__.setdefault("_met", {})
        key = (kind, who if kind not in ("bang", "thunder", "blood") else None)
        rec = q.get(key)
        if rec is not None and now - rec[0] < QUIET.get(kind, 12.0) and now >= rec[0]:
            return None
        times = rec[1] + 1 if rec is not None and now - rec[0] < 420.0 else 0
        q[key] = (now, times)
        if len(q) > 60:
            for k in sorted(q, key=lambda k: q[k][0])[:20]:
                del q[k]
        ev = dict(spec[0], **{k: kw[k] for k in ("harm", "rule", "mess", "noise", "odd", "need", "good") if k in kw})
        H, R, S, N, O, D, G = (float(ev.get(k, 0.0)) for k in ("harm", "rule", "mess", "noise", "odd", "need", "good"))
        ad, m, tp, tg = n.ad, n.mind, DU.temper(n), n.tags
        c = K.CLASS[ad["cls"]]
        feel, gov = c["feel"], float(ad.get("gov", 0.6))
        T = lambda k: tp.get(k, 0.5)
        order, fuss, open_, soc, agree, bold = T("conscientiousness"), T("neuroticism"), T("openness"), T("extraversion"), T("agreeableness"), T("aggression")
        care = clamp(T("empathy") * (0.35 + 0.65 * min(1.3, feel)))
        nerve = n.stats.get("courage", 0.5)
        r = m.rel_of(who) if who and who != n.id else {"like": 0.0, "trust": 0.3, "fear": 0.0, "familiarity": 0.0}
        owner = who is not None and who == ad.get("own")
        mine = self.m.places.of(n)
        home = mine is not None and PL.boxed(pos, mine.box, 2.0)
        inn = 1.0 if home else 0.35
        dull = 0.75 ** min(6, times)                               # (the third time one is used to it - or has had enough of it: `wear`)
        loud = 0.5 + lvl
        s = H * (0.55 + 0.5 * fuss) + (R * (0.22 + 0.5 * order + 0.28 * gov) + S * (0.2 + 0.7 * order)) * inn * (0.45 if owner else 1.0) \
            + N * (0.15 + 0.5 * fuss) * loud + O * (0.22 + 0.4 * open_) * dull + D * (0.25 + 0.9 * care) + G * (0.35 + 0.4 * agree) * dull
        if s < 0.2:
            if n.look is None and random.random() < 0.6:
                n.look, n.look_t = ("ent", who) if who and who in n.d.get("aware", {}) else ("pos", (pos[0], pos[1] + 1.0, pos[2])), now
            return None
        # patience: how much of this they have had from this one lately
        pt = n.__dict__.setdefault("_patience", {})
        was = pt.get(who, (1.0, now))
        left = clamp(was[0] + (now - was[1]) * 0.004)
        if R or S:
            left = clamp(left - (R * 0.3 + S * 0.18 + N * 0.12) * (1.35 - agree) * inn * (0.35 if owner else 1.0))
        pt[who] = (left, now)
        level = 1 if left > 0.6 else 2 if left > 0.27 else 3
        fear = clamp(m.emotions.get("fear", 0.0) * 0.6 + r["fear"] * 0.6 + H * (1.1 - nerve) * 0.5)
        up = {"look": 0.24 + 0.25 * O + (0.25 if feel < 0.2 else 0.0),
              "remark": 0.16 + 0.5 * O * dull + 0.28 * soc + 0.1 * T("humor") - 0.25 * tg.get("shy", 0)}
        walks = not n.thing and n.body.gait() is not None
        if walks:
            up["ask"] = 0.08 + 0.55 * O * dull + 0.35 * open_ + 0.3 * D - 0.55 * fear - (0.3 if level > 1 or kind in ("bang", "thunder", "blood", "ruin", "kin", "crime") else 0.0)
            up["withdraw"] = 0.85 * fear + 0.4 * H + 0.28 * fuss - 0.62 * nerve + (0.15 if level == 3 else 0.0)
            up["join"] = G * 0.75 + 0.45 * T("musicality") + 0.25 * soc - 0.3 if kind == "music" else -1.0
            up["help"] = D * (0.45 + care) - 0.35 * fear + (0.25 if ad.get("role") == "clinic" else 0.0) if D > 0.5 else -1.0
        if who and not owner:
            up["scold"] = (R * 0.75 + N * 0.25 + S * 0.35) * inn * (0.45 + 0.55 * order) + 0.35 * bold + 0.22 * nerve + 0.14 * gov - 0.35 * agree - 0.6 * fear - 0.25 * r["like"] + 0.14 * (level - 1) \
                if R > 0.2 else -1.0
            if walks and H * 0.55 + R * 0.45 > 0.42 and (level > 1 or kind in ("crime", "kin")):
                up["report"] = (R * 0.4 + H * 0.5) * (0.55 + 0.5 * tg.get("lawful", 0)) + 0.16 * (level - 1) + 0.2 * (1.0 - nerve) - 0.3 * max(0.0, r["like"])
        if owner and (R or S):
            up["owner"] = 0.4 + 0.5 * gov + 0.25 * r["like"]
        up["fret"] = (0.72 * fuss + 0.35 * S + 0.4 * H - 0.45 * nerve) * min(1.0, 0.3 + feel) if R or S or H else -1.0
        if kind in FIXABLE and walks and home:
            up["fix"] = 0.5 * S + 0.4 * order + 0.12 * gov - 0.25 * fear
        if G > 0.5 and kind != "music":
            up["thank"] = 0.5 + 0.5 * G
        if n.thing:
            up = {"look": up["look"], "remark": up["remark"] + 0.2 + 0.3 * R + 0.3 * H, "fret": up["fret"], "thank": up.get("thank", -1.0)}
        do = max(up, key=lambda k: up[k] + random.uniform(-0.07, 0.07))
        words = DU.fill(thing=thing or "thing", place=(mine.name() if mine is not None else "this place"))
        ph = lambda t: t.format_map(X._Fill(words))
        said = dict(words, **DU.fill(doing=kw.get("doing") or ph(spec[1])), who=self.mgr.name_of(who) if who else "somebody", secs=kw.get("secs", 9), mins=kw.get("mins", 3))
        did = kw.get("did") or ph(spec[2])
        self._mark(n, kind, who, pos, now, (H, R * inn, S * inn, N, O * dull, D, G), (order, fuss, nerve, care, bold, feel), owner, did, times)
        n.debug["met"] = {"what": kind, "how": round(s, 2), "do": do, "patience": round(left, 2), "of": {k: round(v, 2) for k, v in sorted(up.items(), key=lambda kv: -kv[1])[:5] if v > 0}}
        w = {"k": kind, "who": who, "pos": [round(v, 2) for v in pos], "t": now, "do": do, "s": s, "lvl": level, "words": said, "times": times, "key": self._key(kind, do, level, times)}
        n.wit = w
        self.count += 1
        # more than two of them don't all say it at once
        cho = self.__dict__.setdefault("_said", {})
        t0, k0 = cho.get((kind, who), (-1e9, 0))
        k0 = 0 if now - t0 > 2.5 else k0
        quiet = k0 >= 2
        if do == "look" or quiet and do in ("remark", "fret", "thank", "owner"):
            n.look, n.look_t = ("ent", who) if who else ("pos", (pos[0], pos[1] + 1.0, pos[2])), now
            if kind in ("bang",) and walks:
                self._jolt(n, lvl, fuss, now)
            w["do"] = "look"
            return w
        cho[(kind, who)] = (now, k0 + 1)
        if kind == "bang":
            self._jolt(n, lvl, fuss, now)
        if do in ("remark", "thank", "owner", "fix") or n.thing or do == "fret" and s < 0.55:
            n.look, n.look_t = ("ent", who) if who else ("pos", (pos[0], pos[1] + 1.0, pos[2])), now
            self.speak(n, w)
            if do == "fix":
                n._pulls = None
                br = self.mgr.brains.get(n.id)
                if br is not None:
                    n.next_think = min(getattr(n, "next_think", now), now + 1.0)
            return w
        br = self.mgr.brains.get(n.id)
        if br is not None and (br.current is None or br.current.name not in ("fight", "flee", "follow_order")):
            br.interrupt = br.interrupt or "wits"
        return w

    def _jolt(self, n, lvl, fuss, now):
        """A fright goes into the hands."""
        if DU.carrying(n) and random.random() < clamp(0.15 + 0.7 * fuss) * clamp(0.4 + lvl):
            DU.spill(n, self.mgr, self.m.places.of(n), now)

    def _key(self, kind, do, level, times):
        own = OWN_LINE.get(kind)
        if do == "thank":
            return "w_mended" if kind == "put_back" else "w_nice"
        if do == "scold":
            return own if own and level == 1 and times == 0 and kind in ("broke", "took", "fight", "crime", "kin", "shoved", "wall", "close") else "w_scold%d" % level
        if do in ("owner", "fix", "withdraw", "join", "report"):
            return "w_" + do
        if own and (times == 0 or random.random() < 0.6):
            return own
        return {"ask": "w_ask", "fret": "w_fret", "help": "w_down"}.get(do, "w_remark")

    def speak(self, n, w):
        key = w["key"]
        if n.thing and key in ("w_remark", "w_ask", "w_fret", "w_broke") and random.random() < 0.7:
            key = "w_head_sees"
        return AP.say(self.mgr, n, key, 0.96, force=True, **w["words"])

    def _mark(self, n, kind, who, pos, now, D, me, owner, did, times):
        """What it does to it: feelings, what it thinks of them now, and that it will not be forgotten."""
        H, R, S, N, O, need, G = D
        order, fuss, nerve, care, bold, feel = me
        m = n.mind
        nm = self.mgr.name_of(who) if who else "somebody"
        why = "%s %s" % (nm, did)
        if O > 0.2:
            m.feel("surprise", 0.15 + 0.4 * O, who, why, None, now)
            if H < 0.2:
                m.feel("curiosity", 0.25 * O, who, why, None, now)
        if R + S > 0.3 and not owner:
            m.feel("anger", (0.5 * R + 0.25 * S) * (0.25 + 0.7 * bold + 0.35 * order), who, why, None, now)
        if (R + S) * fuss > 0.25 or H > 0.2:
            m.feel("anxiety", clamp((R + S) * 0.3 * fuss + H * 0.4 * fuss + N * 0.15), who, why, None, now)
        if H > 0.15:
            m.feel("fear", clamp(H * 0.55 * (1.15 - nerve)), who if kind not in ("bang", "down", "blood") else None, why, None, now)
        if kind in ("broke", "ruin") and feel > 0.3:
            m.feel("sadness", 0.3 * S, who, why, None, now)
        if need > 0.5 and care > 0.3:
            m.feel("sadness", 0.25 * need * care, who, why, None, now)
        if G > 0:
            m.feel("joy", 0.55 * G, who, why, None, now)
            m.feel("gratitude", 0.4 * G, who, why, None, now)
        if who:
            k = 0.35 if owner else 1.0
            soft = 0.12 if kind in ("down", "music", "stare", "way", "afk", "head", "limb", "fly", "bare") else 1.0
            m.adjust(who, like=0.12 * G - (0.09 * R + 0.05 * S) * k * soft - 0.12 * H * soft, trust=0.08 * G - (0.06 * R + 0.12 * H) * k * soft, fear=0.12 * H * (1.1 - nerve) * soft, familiarity=0.01)
        v = clamp(0.8 * G - 0.5 * R - 0.35 * S - 0.7 * H - 0.4 * need, -0.95, 0.95)
        if kind != "way" and times < 3:
            m.remember(now, "odd" if not (R or H or G) else "wrong" if v < 0 else "kindness", why, who, [round(x) for x in pos], v, clamp(0.25 + 0.4 * O + 0.35 * abs(v)), tags=["android", kind])

    def candidates(self, br, n, add, now):
        """What it has a mind to do about it, before the brain."""
        w = getattr(n, "wit", None)
        if w is None or w["do"] in ("look", "remark", "thank", "owner", "fix") or now - w["t"] > 9.0 or w.get("done") or n.thing:
            return
        fear = n.mind.emotions.get("fear", 0.0)
        s = 0.95 + 0.62 * min(1.4, w["s"]) + (0.25 if w["do"] == "help" else 0.0) - (0.4 * fear if w["do"] in ("ask", "scold", "join") else 0.0)
        th = X._Fill(w["words"])
        why = {"ask": "Why are they {doing}?", "scold": "That won't do: {doing}.", "withdraw": "I'd rather not be near that.", "join": "I know this one.", "help": "{who} needs somebody.",
               "report": "Somebody ought to be told.", "fret": "Oh, this is all wrong."}[w["do"]]
        add(s, Attend, why.format_map(th), wit=w)


@A.register
class Attend(DU.Flow):
    """What it was doing can wait: this first."""
    name = "attend"
    label = "seeing what is going on"
    group = "curiosity"

    def start(self, n, ctx):
        self.n, self.ctx, self.dt, self.m = n, ctx, 0.05, DU.M(ctx)
        self.w = self.kw.get("wit")
        if not self.w or self.w.get("done"):
            return False
        self.pl = self.m.places.of(n)
        self.pace, self.rest = 1.0, 0.0
        who = ctx.name_of(self.w["who"]) if self.w["who"] else "it"
        self.label = {"ask": "asking %s about it" % who, "scold": "having a word with %s" % who, "fret": "wringing its hands", "withdraw": "keeping out of the way", "join": "joining in",
                      "help": "seeing to %s" % who, "report": "going for the watch"}.get(self.w["do"], self.label)
        self.w["done"] = True
        self.gen = getattr(self, "_" + self.w["do"], self._ask)()
        try:
            next(self.gen)
        except (StopIteration, DU.Bother):
            return False
        self.begun = True
        return True

    def step(self, n, ctx, dt):
        self.t += dt
        self.dt = dt
        if self.t > 45.0:
            return "done"
        try:
            next(self.gen)
            return "run"
        except StopIteration:
            self.over = True
            return "done"
        except DU.Bother:
            return "fail"

    def stop(self, n, ctx):
        if self.gen is not None:
            self.gen.close()
        super().stop(n, ctx)

    # ---- the ways of it
    def _up_to(self, dist, secs):
        """Within speaking distance; or a word from where it stands, if they won't be caught up with."""
        w = self.w
        if w["who"]:
            yield from self.up_to(w["who"], dist, secs)
            p = self.ctx.entity_pos(w["who"])
        else:
            p = w["pos"]
        for _ in range(5):
            if p:
                self.face(p, 14.0)
            yield

    def _word(self, key=None):
        if key:
            return AP.say(self.ctx, self.n, key, 1.0, force=True, **self.w["words"])
        return self.m.wits.speak(self.n, self.w)

    def _watch(self, secs):
        """Waiting to see whether they stop.  True: they have."""
        t, w = 0.0, self.w
        while t < secs:
            p = self.ctx.entity_pos(w["who"]) if w["who"] else w["pos"]
            if p:
                self.face(p)
            self.n.vel[0] = self.n.vel[2] = 0.0
            self.n.anim, self.n.look, self.n.look_t = "idle", ("ent", w["who"]) if w["who"] else None, self.ctx.now()
            self.n.pose = {1: "head_tilt", 2: "hands_on_hips", 3: "arms_crossed"}[w["lvl"]] if self.n.body.hands() else None
            t += self.dt
            yield
        return w["k"] in LASTS and not self.m.wits.still(w["k"], self.n, w["who"], self.ctx.now())

    def _ask(self):
        yield from self._up_to(3.0, 7.0)
        self._word()
        yield from self.act("talk", 1.6)
        yield from self._watch(3.2)

    def _scold(self):
        w, n, now = self.w, self.n, self.ctx.now
        yield from self._up_to(3.2 if w["lvl"] < 3 else 2.2, 7.0)
        self._word()
        yield from self.act("point" if n.body.hands() else "talk", 1.8)
        ok = yield from self._watch(3.5 if w["lvl"] < 3 else 2.0)
        pt = n.__dict__.setdefault("_patience", {})
        left = pt.get(w["who"], (1.0, now()))[0]
        if ok:
            pt[w["who"]] = (clamp(left + 0.2), now())
            if random.random() < 0.7:
                self._word("w_stopped")
                yield from self.act("nod", 1.0)
        elif w["k"] in LASTS:
            pt[w["who"]] = (clamp(left - 0.18), now())
            n.__dict__.setdefault("_met", {}).pop((w["k"], w["who"]), None)      # (they are still at it: it has not finished with them)

    def _fret(self):
        n = self.n
        self.n.look, self.n.look_t = ("pos", (self.w["pos"][0], self.w["pos"][1] + 0.8, self.w["pos"][2])), self.ctx.now()
        self._word()
        yield from self.act("fret", 3.4, at=None)
        if n.mind.emotions.get("sadness", 0.0) > 0.6 and K.CLASS[n.ad["cls"]]["show"] > 0.6:
            yield from self.act("cry", 3.0)

    def _withdraw(self):
        n, ctx, w = self.n, self.ctx, self.w
        self._word()
        bad = ctx.entity_pos(w["who"]) if w["who"] else w["pos"]
        bad = bad or w["pos"]
        to = None
        post = n.ad.get("post")
        if post and math.dist(post[:3], bad) > 5.0:
            to = (int(math.floor(post[0])), int(math.floor(post[1] + 0.05)), int(math.floor(post[2])))
        else:
            best = None
            L = [s["p"] for s in (self.pl.of("floor") if self.pl is not None else ())]
            for _ in range(10):
                a = math.atan2(n.pos[2] - bad[2], n.pos[0] - bad[0]) + random.uniform(-1.1, 1.1)
                g = nav.nearest_standable(ctx.world, int(n.pos[0] + math.cos(a) * 7), int(math.floor(n.pos[1] + 0.05)), int(n.pos[2] + math.sin(a) * 7), 2)
                if g:
                    L.append(g)
            for q in L:
                d = math.dist(q, bad)
                if 5.0 < d < 14.0 and (best is None or d - math.dist(q, n.pos) * 0.4 > best[0]):
                    best = (d - math.dist(q, n.pos) * 0.4, q)
            to = best[1] if best else None
        if to is not None:
            yield from self.walk(to, near=0.8, run=n.mind.emotions.get("fear", 0.0) > 0.45, nodes=2500)
        t, secs = 0.0, random.uniform(5.0, 10.0)
        while t < secs:
            p = ctx.entity_pos(w["who"]) if w["who"] else w["pos"]
            if p:
                self.face(p)
            n.vel[0] = n.vel[2] = 0.0
            n.anim, n.pose = "idle", "hug_self" if n.mind.emotions.get("fear", 0.0) > 0.35 and n.body.hands() == 2 else "hands_clasped" if n.body.hands() == 2 else None
            t += self.dt
            yield

    def _join(self):
        n, ctx, w = self.n, self.ctx, self.w
        yield from self._up_to(3.5, 7.0)
        self._word()
        t = 0.0
        while t < 16.0 and (t < 4.0 or self.m.wits.still(w["k"], n, w["who"], ctx.now())):
            n.vel[0] = n.vel[2] = 0.0
            n.anim = "dance" if n.body.gait() == "walk" and DU.temper(n).get("extraversion", 0.5) + DU.temper(n).get("musicality", 0.5) > 0.9 else "clap" if n.body.hands() == 2 else "nod"
            n.mind.needs["fun"] = min(1.0, n.mind.needs["fun"] + self.dt * 0.01)
            t += self.dt
            yield
        if w["who"]:
            n.mind.adjust(w["who"], like=0.06, familiarity=0.05)

    def _help(self):
        n, ctx, w = self.n, self.ctx, self.w
        yield from self._up_to(1.6, 9.0)
        self._word()
        o = ctx.active.get(w["who"])
        ctx.hear_noise(n.pos, 1.0, "help", n.id)               # (whoever can do more than it can will come)
        t = 0.0
        while t < 11.0:
            o = ctx.active.get(w["who"])
            if o is None or w["k"] == "down" and o.alive and not o.body.unconscious:
                break
            self.face(o.pos)
            n.vel[0] = n.vel[2] = 0.0
            n.anim, n.look, n.look_t = "kneel" if n.body.gait() == "walk" else "idle", ("ent", o.id), ctx.now()
            if o.alive and n.body.hands():
                for part in o.body.parts.values():
                    if part["bleed"] > 0.0:
                        part["bleed"] = max(0.0, part["bleed"] - self.dt * 0.05 * (2.0 if n.ad.get("role") == "clinic" else 1.0))
                        part["dressed"] = part["dressed"] or t > 5.0
            t += self.dt
            yield
        now = ctx.now()
        if o is not None and o.alive:
            o.mind.adjust(n.id, like=0.15, trust=0.15, familiarity=0.05)
            o.mind.remember(now, "help", "when I came round %s was there, holding on to me" % n.d["first"], n.id, None, 0.7, 0.7, tags=["android", "help"])
            n.mind.remember(now, "help", "I sat with %s when they went down" % ctx.name_of(o.id), o.id, None, 0.2, 0.6, tags=["android", "help"])

    def _report(self):
        n, ctx, w = self.n, self.ctx, self.w
        now = ctx.now()
        crime = {"broke": "vandalism", "ruin": "vandalism", "put_odd": "vandalism", "rummage": "theft", "took": "theft", "shoved": "assault", "kin": "assault"}.get(w["k"])
        if crime:
            mem = n.mind.remember(now, "witness", "I saw %s %s" % (ctx.name_of(w["who"]), X._Fill(w["words"]).get("doing", "do it")), w["who"], [round(v) for v in w["pos"]], -0.6, 0.7,
                                  tags=["crime", crime, "android"], place=self.pl.key if self.pl is not None else n.town)
            n.mind.intents.add("report", 1.0, now, target=w["who"], about=mem["id"], data={"crime": crime, "pos": [round(v) for v in w["pos"]], "victim": n.ad.get("own") if str(n.ad.get("own") or "").startswith("n") else None})
        self._word()
        yield from self.act("point" if n.body.hands() else "talk", 1.6)       # (and goes: ai/actions.py ReportCrime)


__all__ = ["Wits", "Attend", "SEEN", "see"]
