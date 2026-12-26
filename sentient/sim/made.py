"""What the great works of a metropolis make of people, where it has ended up (androids/plant/stations2.py WARES; world/kit.py MADE; items: "cloth:second_face",
"cloth:carapace").  Nothing here is a stage prop: each does the one thing that was left of whoever it was.

  Throat Organ    seven throats over one bellows: it plays when it is asked to, and by itself when the hour turns; whoever is near stops for it
  Quorum          eight minds in a jar.  They know where people are.  Asked, they say where the next one of those you know is, or who it is that is lying out there
  Grasping Rail   a fence of hands.  It knows who hung it: anybody hostile, any beast that would do harm, and at night any stranger, it takes hold of.  One that
                  nobody has hung (in a works, round a guardhouse) takes hold of you
  Sinew Hoist     a rope that pulls: whoever has hold of it is hauled up, or let down (web/js/player.js;  for people it is a ladder like any other)
  Gait Engine     four legs that walk on one shaft, into a coil.  Androids near it do not run down
  Relief          somebody, glazed.  The eyes follow; and it says, very low, what it said last
  Second Face     worn over one's own: who saw a crime saw that face commit it, and no guard knows you in it - unless somebody knows how you walk
  Carapace        the front of somebody's chest, on straps: it turns a blade as well as it did when they were behind it (ai/combat.py ARMOR)

  Made            a part of the world (session.py subsystems): what the pieces do by themselves, near the player
"""
import math
import random

from ..core import errors
from ..core.rng import hash64
from ..world import blocks as B
from ..world import kit as K
from ..world.chunk import H

KID = {k: B.KIT_ID[k] for k in K.MADE}
KIND = {v: k for k, v in KID.items()}
R = 22                                       # how far from the player the pieces are alive
GRIP, REST = 6.0, 9.0                        # seconds a rail holds somebody, and then has to rest its fingers
KEEP = ("who", "says", "look", "pin")        # what a piece keeps of whoever it was, in the hand and in the world
WINDS = ("north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west")

SAID = ("I was not finished.", "Is it morning? It smells like morning.", "Tell her the kettle is on.", "Don't move me. I can see the door from here.", "I had such nice hands.", "They were very careful. I'll say that.", "You have paint on your sleeve.",
        "It isn't cold. I thought it would be cold.", "Somebody should dust me.", "I can hear the street. I used to be in the street.", "If you're going out, leave the light.", "What day did they say it was?")
FACE_SEEN = ("...Sorry. I thought you were somebody. You are somebody.", "Your chin is coming away. Just there.", "That's a lovely face. Whose is it?", "Don't. Don't smile with it.", "I know that face. I don't know what's behind it.", "You're wearing it a little low.")
QUORUM_NOTHING = ("NOBODY. (Seven to one.)", "There is no one of yours to look for. Three of us are sorry about that.", "They confer. It takes a while. \"We have nobody for you,\" they say.")
RAIL_TAKES = ("The hands close.", "Eight hands have hold of you, and none of them knows the others have.", "It has your sleeve. Now it has your wrist.")
ORGAN_LINES = ("They come in one after another. The third is late. She was late then, too.", "It breathes in, all seven of it.", "The low one holds the note a little longer than the rest, as if somebody were listening.", "It is a hymn, or it was going to be.")
GAIT_ON = ("They find the step at once. They never forgot it.", "Left, and left, and right, and right. Something in the coil begins to sing.", "It walks. It will be in the same place tomorrow.")
GAIT_OFF = ("The legs run down, and stand, and one of them taps its foot.", "It stops with a knee in the air.")


def way(a, b):
    return WINDS[int(round(math.atan2(b[0] - a[0], -(b[2] - a[2])) / (math.tau / 8))) % 8]


def face_on(p):
    """The other face somebody has on over their own (the item), or None."""
    it = (getattr(p, "outfit", None) or {}).get("face")
    return it if it and it.get("k") == "cloth:second_face" else None


def knows(n, pid):
    """Somebody who knows them so well that a face makes no difference: by the walk."""
    r = n.mind.rel.get(pid) or {}
    return r.get("familiarity", 0.0) > 0.62 or n.d.get("spouse") == pid


class Made:
    def __init__(self, session):
        self.s = session
        self.rng = random.Random(hash64(session.seed, "made"))
        self.near = {}                       # kind -> [(x, y, z)]: the pieces about the player
        self.seen = {}                       # (cx, cz) -> (the chunk's version, what of ours is in it)
        self.t = self.t1 = 0.0
        self.hour = None
        self.held = {}                       # who a rail has hold of: id -> [the cell, till when, where they are held]
        self.rest = {}                       # rail cell -> till when its fingers rest
        self.freed = {}                      # who has just been let go -> till when they are left alone
        self.said = {}                       # relief cell / person id -> when it last said something
        session.world.listeners.append(self.changed)

    # ------------------------------------------------------------------ where they are
    def changed(self, x, y, z, bid, meta, cause):
        """A block changed (World listener).  What neither puts one of the pieces down nor takes one away - snow falling, a door, a house going up - is no
        reason to read a chunk again (look): when it snowed all of them were, every second."""
        old = self.seen.get((x >> 4, z >> 4))
        if old is not None:
            c = self.s.world.chunks.get((x >> 4, z >> 4))
            if c is not None and old[0] == (id(c), c.version - 1) and bid not in KIND and not any(q == (x, y, z) for _, q in old[1]):
                self.seen[(x >> 4, z >> 4)] = ((id(c), c.version), old[1])

    def look(self):
        """The pieces in the chunks about the player; a chunk is only read again when something in it has changed."""
        w, p = self.s.world, self.s.player.pos
        cx, cz, out, keep = int(p[0]) >> 4, int(p[2]) >> 4, {k: [] for k in K.MADE}, {}
        for i in range(cx - 2, cx + 3):
            for j in range(cz - 2, cz + 3):
                c = w.chunks.get((i, j))
                if c is None:
                    continue
                old = self.seen.get((i, j))
                if old is None or old[0] != (id(c), c.version):
                    old = ((id(c), c.version), self.scan(c, i, j))
                keep[(i, j)] = old
                for k, q in old[1]:
                    if abs(q[0] - p[0]) < R and abs(q[2] - p[2]) < R and abs(q[1] - p[1]) < 14:
                        out[k].append(q)
        self.seen, self.near = keep, out

    @staticmethod
    def scan(c, cx, cz):
        """[(kind, (x, y, z))] of a chunk.  (The kinds have the highest numbers there are: a chunk without one is told by its bytes, quickly.)"""
        raw, out = c.ids.tobytes(), []
        for bid, k in KIND.items():
            pat, at = bid.to_bytes(2, "little"), raw.find(bid.to_bytes(2, "little"))
            while at >= 0:
                if at % 2 == 0:
                    col, y = divmod(at >> 1, H)
                    out.append((k, ((cx << 4) + (col >> 4), y, (cz << 4) + (col & 15))))
                at = raw.find(pat, at + 1)
        return out

    def tile(self, q):
        t = self.s.world.get_tile(*q)
        return t if t and t.get("type") == "made" else {}

    # ------------------------------------------------------------------ from the hand into the world, and back
    def new_tile(self, bid, actor, inst):
        """What a piece keeps when it is set down: whose it is, and who it was (session.py place_block)."""
        t = {"type": "made", "owner": actor[1] if actor and actor[0] in ("player", "npc") else None}
        t.update({k: inst[k] for k in KEEP if inst and inst.get(k)})
        return t

    @staticmethod
    def kept(it, tile):
        """... and when it is taken up again (session.py block_drops)."""
        if tile and tile.get("type") == "made":
            it.update({k: tile[k] for k in KEEP if tile.get(k)})
        return it

    def on_block_placed(self, x, y, z, bid, meta, actor):
        if bid not in KIND:
            return
        self.t1 = 0.0
        use = K.BY_KIND[KIND[bid]]["use"]
        e = self.s.townreg.building_at(x, z)
        if use and e is not None and e.get("status") in ("built", None) and e.get("y", y) - 4 <= y <= e.get("y", y) + 60:
            # it belongs to that house now, and whoever lives there has something new to do (ai/townlife_actions.py UseProp)
            stand = self.s.townreg._stand_beside(x, y, z, meta)
            e["anchors"] = [a for a in e.get("anchors") or () if not (a["k"] == "prop" and list(a["p"]) == [x, y, z])]
            if stand:
                e["anchors"].append({"k": "prop", "u": use, "p": [x, y, z], "f": meta & 3, "s": stand, "placed": True})

    def on_block_broken(self, x, y, z, bid, meta, tile, cause):
        if bid in KIND:
            self.t1 = 0.0
            e = self.s.townreg.building_at(x, z)
            if e is not None:
                e["anchors"] = [a for a in e.get("anchors") or () if not (a["k"] == "prop" and list(a["p"]) == [x, y, z])]
            for k in [k for k, h in self.held.items() if h[0] == (x, y, z)]:
                self.let_go(k)

    # ------------------------------------------------------------------ by themselves
    def step(self, dt):
        self.t += dt
        self.t1 -= dt
        if self.t1 <= 0.0:
            self.t1 = 1.0
            self.look()
            for fn in (self._hours, self._charge, self._murmur, self._faces, self._home):
                try:
                    fn(1.0)
                except Exception:
                    errors.report("a thing made of people: " + fn.__name__)
        if self.near.get("grasp_rail") or self.held:
            self._rails(dt)

    def fx(self, a, at, **kw):
        self.s.app.broadcast(dict({"t": "fx", "kind": "andr", "a": a, "id": None, "pos": [round(v, 2) for v in at]}, **kw))

    def mumble(self, q, text, up=0.6):
        self.fx("mumble", (q[0] + 0.5, q[1] + up, q[2] + 0.5), text=text, secs=round(2.6 + len(text) * 0.05, 1))

    def _hours(self, dt):
        """When the hour turns, the organs know it."""
        h = int(self.s.clock.hour)
        was, self.hour = self.hour, h
        if was is None or was == h:
            return
        for q in self.near["throat_organ"]:
            if not self.tile(q).get("mute"):
                self.play(q, count=(h - 1) % 12 + 1)

    def play(self, q, count=0, by=None):
        """A phrase; or, with a count, the hour: so many breaths."""
        k = self.rng.randrange(8)
        at = (q[0] + 0.5, q[1] + 1.4, q[2] + 0.5)
        self.fx("organ", at, n=k, count=count or 0, seed=self.rng.randrange(1 << 16))
        now = self.s.clock.t
        self.s.npcs.hear_noise(at, 0.7, "music", by)
        for n in self.s.npcs.active.values():
            if not n.alive or n.sleeping or n.body.unconscious or math.dist(n.pos, at) > 15.0 or getattr(n, "combat", None):
                continue
            n.look, n.look_t = ("pos", list(at)), now
            t = (n.phen or {}).get("temper") or {}
            n.mind.needs["fun"] = min(1.0, n.mind.needs.get("fun", 0.6) + 0.05 + 0.05 * t.get("musicality", 0.5))
            n.mind.feel("sadness" if t.get("empathy", 0.5) > 0.6 and self.rng.random() < 0.5 else "contentment", 0.1, None, "seven of them sang, and I knew one of the voices" if n.d.get("android") else "the organ with the throats in it", None, now)

    def _charge(self, dt):
        """Whoever runs on a cell, near four legs that walk."""
        L = self.near["gait_engine"]
        if not L:
            return
        for n in self.s.npcs.active.values():
            if not n.d.get("android") or not n.alive:
                continue
            if any(math.dist(n.pos, (q[0] + 0.5, q[1], q[2] + 0.5)) < 7.0 for q in L):
                n.body.charge = min(1.0, n.body.charge + 0.004 * dt)

    def _murmur(self, dt):
        """Somebody goes by a Relief, and it says something.  It is always the same thing, if it had time to say one."""
        now, p = self.s.clock.t, self.s.player.pos
        for q in self.near["relief"]:
            at = (q[0] + 0.5, q[1] + 0.5, q[2] + 0.5)
            if math.dist(at, (p[0], p[1] + 1.2, p[2])) < 4.0 and now - self.said.get(q, -1e9) > 45.0 and self.rng.random() < 0.16:
                self.said[q] = now
                self.mumble(q, self.says(q))
            for n in self.s.npcs.active.values():
                if n.alive and not n.sleeping and not n.body.unconscious and math.dist(n.pos, at) < 3.4 and now - self.said.get((n.id, q), -1e9) > 600.0 and self.rng.random() < 0.2:
                    self.said[(n.id, q)] = now
                    n.look, n.look_t = ("pos", list(at)), now
                    who = self.tile(q).get("who")
                    if n.d.get("android"):
                        n.mind.feel("grief", 0.25, None, "%s is on the wall, and looked at me" % (who or "one of us"), None, now)
                    else:
                        n.mind.feel("curiosity" if n.stats.get("courage", 0.5) > 0.4 else "fear", 0.12, None, "the black glass on the wall has eyes, and they go after one", None, now)
        if len(self.said) > 400:
            for k in sorted(self.said, key=self.said.get)[:200]:
                del self.said[k]

    def says(self, q):
        t = self.tile(q)
        return t.get("says") or SAID[hash64(self.s.seed, *q) % len(SAID)]

    def _faces(self, dt):
        """The player goes about in somebody else's face: people notice that something is the matter with it."""
        p = self.s.player
        it = face_on(p)
        if it is None:
            return
        now = self.s.clock.t
        for n in self.s.npcs.active.values():
            if not n.alive or n.sleeping or n.body.unconscious or getattr(n, "combat", None) or n.d.get("species") or math.dist(n.pos, p.pos) > 3.6 or now - self.said.get(("f", n.id), -1e9) < 900.0:
                continue
            self.said[("f", n.id)] = now
            n.look, n.look_t = ("ent", p.id), now
            n.mind.feel("fear" if n.d.get("android") else "discomfort", 0.22, None, "it had %s face on, and it did not fit" % (("%s's" % it["who"]) if it.get("who") else "somebody's"), None, now)
            if self.rng.random() < 0.4 and not n.speech:
                self.s.npcs.say(n, "That's %s. That's %s's face." % (it["who"], it["who"]) if n.d.get("android") and it.get("who") and self.rng.random() < 0.6 else self.rng.choice(FACE_SEEN))
            break

    def _home(self, dt):
        """Somebody has come home with one of them (androids/plant/fancy.py)."""
        from ..androids.plant import fancy as FA
        FA.home_with_it(self.s.npcs)

    # ------------------------------------------------------------------ when it is one of them who uses it (ai/townlife_actions.py)
    def by(self, n, use, q, first=True):
        """Somebody is at it: what it does.  first: they have just sat down to it; else they are still at it."""
        now, at = self.s.clock.t, (q[0] + 0.5, q[1] + 1.0, q[2] + 0.5)
        if use == "organ":
            self.play(q, by=n.id)
        elif use == "quorum" and first:
            who = sorted(((r.get("familiarity", 0.0), k) for k, r in n.mind.rel.items() if k in self.s.npcs.index and (self.s.npcs.index[k].get("pos") or k in self.s.npcs.active)), reverse=True)[:6]
            self.fx("quorum", at)
            if not who:
                return self.mumble(q, self.rng.choice(QUORUM_NOTHING), 1.3)
            k = self.rng.choice(who)[1]
            o, sm = self.s.npcs.active.get(k), self.s.npcs.index[k]
            p = o.pos if o is not None else sm["pos"]
            d = math.hypot(p[0] - q[0], p[2] - q[2])
            self.mumble(q, "%s. %s." % ((sm.get("first") or sm.get("name") or "THAT ONE").upper(), "%d paces %s" % (int(round(d / 5.0) * 5) or 5, way(q, p)) if d > 6 else "Behind you"), 1.3)
            n.mind.think(now, self.rng.choice(("So that's where.", "They said it before I had asked.", "One of them didn't agree. I wonder which.")))
        elif use == "rail" and first:
            self.fx("shake", at)
        elif use == "relief" and first:
            self.said[q] = now
            self.mumble(q, self.says(q))

    # ------------------------------------------------------------------ the rails
    def owner(self, q):
        return self.tile(q).get("owner")

    def foe(self, n, own):
        """Would this rail take hold of this one?"""
        p = self.s.player
        if own is None or n.id == own:
            return False                                                   # (one that nobody hung keeps its hands for the player: _rails)
        if getattr(n, "combat", None) and own == p.id:
            return True
        if n.id in p.party or (n.mind.rel.get(own) or {}).get("familiarity", 0.0) > 0.12 or n.d.get("job") and n.profession in ("guard", "soldier"):
            return False
        h = self.s.clock.hour
        return h >= 22.0 or h < 5.0

    def _rails(self, dt):
        s, now = self.s, self.t
        for k, h in list(self.held.items()):
            n = s.npcs.active.get(k) or s.creatures.items.get(k)
            if n is None or now > h[1] or KIND.get(s.world.get(*h[0])) != "grasp_rail":
                self.let_go(k)
                continue
            n.pos[0], n.pos[2] = h[2][0] + math.sin(now * 23.0) * 0.03, h[2][1] + math.cos(now * 19.0) * 0.03
            n.vel[0] = n.vel[2] = 0.0
        L = [q for q in self.near["grasp_rail"] if self.rest.get(q, -1e9) < now]
        if not L:
            return
        for n in list(s.npcs.active.values()):
            if n.id in self.held or not n.alive or self.freed.get(n.id, -1e9) > now:
                continue
            for q in L:
                if abs(n.pos[0] - q[0] - 0.5) < 0.86 and abs(n.pos[2] - q[2] - 0.5) < 0.86 and -0.6 < n.pos[1] - q[1] < 1.1 and self.foe(n, self.owner(q)):
                    self.take(n, q)
                    break
        for n in self._beasts():
            if n.id not in self.held and self.freed.get(n.id, -1e9) <= now:
                for q in L:
                    if abs(n.pos[0] - q[0] - 0.5) < 0.9 and abs(n.pos[2] - q[2] - 0.5) < 0.9 and -0.6 < n.pos[1] - q[1] < 1.1 and self.owner(q):
                        self.take(n, q)
                        break
        # one that nobody hung: whoever is not from here is asked to stay
        p = s.player
        if p.gamemode == "creative" or not p.body.alive or face_on(p):
            return
        for q in L:
            if self.owner(q) is None and abs(p.pos[0] - q[0] - 0.5) < 0.86 and abs(p.pos[2] - q[2] - 0.5) < 0.86 and -0.4 < p.pos[1] - q[1] < 1.1 and not self.tile(q).get("open"):
                self.rest[q] = now + REST
                self.fx("grip", (q[0] + 0.5, q[1] + 0.8, q[2] + 0.5), who=p.id, secs=2.6)
                s.notify("info", self.rng.choice(RAIL_TAKES))
                break

    def _beasts(self):
        """What is about on four legs, and means harm."""
        return [c for c in self.s.creatures.items.values() if getattr(c, "alive", True) and c.hostile]

    def take(self, n, q):
        now = self.t
        self.held[n.id] = [q, now + GRIP, (n.pos[0], n.pos[2])]
        self.rest[q] = now + GRIP + REST
        self.fx("grip", (q[0] + 0.5, q[1] + 0.8, q[2] + 0.5), who=n.id, secs=GRIP)
        if hasattr(n, "mind"):
            n.mind.feel("fear", 0.6, None, "a fence took hold of me, with hands", None, self.s.clock.t)
            n.mind.remember(self.s.clock.t, "held", "a fence had hands, and they would not let go", None, [round(v) for v in n.pos], -0.5, 0.6, tags=["fear"])
            self.s.npcs.hear_noise(n.pos, 0.6, "scream", n.id)

    def let_go(self, k):
        if self.held.pop(k, None) is not None:
            self.freed[k] = self.t + 40.0                                  # (long enough to have gone on)
            if len(self.freed) > 60:
                self.freed = {a: b for a, b in self.freed.items() if b > self.t}

    # ------------------------------------------------------------------ what one does with them (sim/kituse.py)
    def use(self, U, c):
        """U: the KitUse it came through;  c: the piece, and who is at it."""
        return getattr(self, "u_" + c.verb)(U, c, (c.x, c.y, c.z))

    def u_organ(self, U, c, q):
        t = dict(self.tile(q) or {"type": "made", "owner": None})
        if c.here:
            t["mute"] = 0 if t.get("mute") else 1
            c.w.set_tile(*q, t)
            return U.say(c, "It will let the hours go by." if t["mute"] else "It will tell the hours.")
        self.play(q, by=c.p.id)
        U.calm(c, 0.12, 120.0)
        U.say(c, U.pick(c, ORGAN_LINES, int(self.s.clock.t // 60)))

    def u_quorum(self, U, c, q):
        """Where the next of those one knows is.  They take it in turns to say it."""
        L = self.known(q)
        self.fx("quorum", (q[0] + 0.5, q[1] + 1.2, q[2] + 0.5))
        t = dict(self.tile(q) or {"type": "made", "owner": None})
        if not L:
            self.mumble(q, self.rng.choice(QUORUM_NOTHING), 1.3)
            return U.say(c, "The eight of them confer, and have nobody for you.")
        i = int(t.get("i", -1)) + 1
        t["i"] = i % len(L)
        c.w.set_tile(*q, t)
        nm, at, what = L[i % len(L)]
        d = math.hypot(at[0] - q[0], at[2] - q[2])
        up = at[1] - q[1]
        text = "%s. %s. %s%s" % (nm.upper(), "%d paces %s" % (int(round(d / 5.0) * 5) or 5, way(q, at)) if d > 4 else "Here", "Above. " if up > 5 else "Below. " if up < -5 else "", what)
        self.mumble(q, text.split(". ")[0] + ". " + text.split(". ")[1] + ".", 1.3)
        U.say(c, "\"%s\" (%d of %d. Seven of them agree.)" % (text.strip(), i % len(L) + 1, len(L)))

    def known(self, q):
        """[(name, place, a word about them)]: one's own first, then who is lying about, then whoever one knows best."""
        s, pid, idx = self.s, self.s.player.id, self.s.npcs.index
        out, got = [], set()

        def add(aid, what):
            sm, o = idx.get(aid) or {}, s.npcs.active.get(aid)
            at = o.pos if o is not None else sm.get("pos")
            if aid in got or not at or not sm.get("alive", True):
                return
            got.add(aid)
            out.append((sm.get("first") or sm.get("name") or "somebody", list(at), what or (("%s." % getattr(getattr(s.npcs.brains.get(aid), "current", None), "label", "")).capitalize() if o is not None else "")))
        for aid in s.player.party:
            add(aid, "")
        A = getattr(s, "androids", None)
        for aid in (A.ids if A is not None else ()):
            sm = idx.get(aid) or {}
            if sm.get("own") == pid:
                add(aid, "Yours.")
        near = []
        for aid in (A.ids if A is not None else ()):
            sm = idx.get(aid) or {}
            if sm.get("thing") and not sm.get("own") and not sm.get("at") and sm.get("pos") and math.dist(sm["pos"], q) < 400.0:
                near.append((math.dist(sm["pos"], q), aid))
        for _, aid in sorted(near)[:3]:
            add(aid, "Lying down. Still counting.")
        known = []
        for aid, o in s.npcs.active.items():
            r = o.mind.rel.get(pid)
            if r and r.get("familiarity", 0.0) > 0.08:
                known.append((-r["familiarity"], aid))
        for _, aid in sorted(known)[:12]:
            add(aid, "")
        return out

    def u_rail(self, U, c, q):
        """A hand is taken.  Theirs, if it is not yours, is learned."""
        t = dict(self.tile(q) or {"type": "made", "owner": None})
        if c.here or t.get("owner") in (None,):
            if t.get("owner") is None and not c.here:
                t["open"] = 1
                c.w.set_tile(*q, t)
                self.fx("shake", (q[0] + 0.5, q[1] + 0.8, q[2] + 0.5))
                return U.say(c, "You take one of the hands and shake it. It holds on for a moment longer than one does, and then the whole row lets you by.")
            t["owner"] = c.p.id
            c.w.set_tile(*q, t)
            return U.say(c, "The hands go over yours, finger by finger. They will know you.")
        self.fx("shake", (q[0] + 0.5, q[1] + 0.8, q[2] + 0.5))
        U.say(c, U.pick(c, ("It gives your fingers a squeeze.", "It is warm. It was always warm.", "Four hands pat your sleeve, not together.", "One of them has a ring mark. It covers it when you look."), int(self.s.clock.t // 40)))

    def u_gait(self, U, c, q):
        on = c.kind.endswith("_off")
        t = c.w.get_tile(*q)
        U.swap(c, "gait_engine" if on else "gait_engine_off")
        if t:
            c.w.set_tile(*q, t)
        U.noise(c, 0.6, "machine")
        self.t1 = 0.0
        U.say(c, U.pick(c, GAIT_ON if on else GAIT_OFF, int(self.s.clock.t // 40)))

    def u_relief(self, U, c, q):
        t = self.tile(q)
        self.said[q] = self.s.clock.t
        self.mumble(q, self.says(q))
        U.say(c, ("%s, it says on the brass. The eyes have come round to you." % t["who"]) if t.get("who") else U.pick(c, ("The glaze is cold. What is under it is not.", "The brass plate says OF EIGHT. It does not say of whom.", "It blinks. It is a small sound, like a plate being put down."), int(self.s.clock.t // 60)))


__all__ = ["Made", "face_on", "knows", "KEEP"]
