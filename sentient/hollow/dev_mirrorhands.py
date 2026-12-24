"""Mirror Hands (docs/hollow-kinds/mirrorhands.md): two sleeves of glass that learn a trade from the hands that have it.

A woman good at a trade sits at the bench with her forearms in the sleeves, over her own sleeves, and works at nothing.
Twenty-four filaments a side lie along her hands and follow them.  What they follow is wound on the reel:

    her hands   the best hand trade she has that the hive has least of (HANDS): st.sk, and the motions she makes
    fidelity    1 - 0.8 x her will to spoil it (the wrong knot, on purpose)
    library     eco.study.hands[skill]: +0.25 a working game hour x fidelity (what nobody refreshes fades: economy.settle)
    the reel    st.rec: a spool in SPOOL_H true hours, laid in the tray with how false it is
    the looms   a Wright cranks a fresh spool into the devices its trade serves (install); economy.mult reads the library.
                A loom that works to a false spool may fault: 0.02 a game hour x its falsehood (a flaw, which growth.py brings
                out); the Wright who mends it pulls the bad pattern out again

What it costs her: strain 0.03 a working game hour (nothing more at 0.4), aching hands, and watching them be kept.  She rests
while `off` holds: a game hour when the player rests her hands or draws the sleeves back; then the sleeves come forward by
themselves.  Nothing here ever lengthens her session.

run_on() is the one rule of what an hour does: tick, bg, work and the panel's exposure all integrate with it.
"""
import math

from ..core import errors
from ..core.rng import clamp, hash64
from ..items import items as I
from ..life.persona import PROF_SKILL
from . import devices as DV
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LG
from . import panel as P
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import f_, has_caste, med_of, shown, sm_med, unseen
from .devices import Kind, ache, register, yaw_of
from .panel import Alarm, Cos, Seq, Step, Verb
from .panel import Wd as W

GH = ECO.GAME_HOUR
ROW = KS.spec("mirrorhands")
STRAIN_H = ROW["med"]["strain"]["in"]
STOP = ROW["med"]["strain"]["cap"]            # past this strain nothing more is asked of her
TAKE_H = ROW["makes"]["hands"]                # of a trade, a working game hour, from hands that work true
SPOIL_K, SPOIL_BG = 0.8, ROW["mind"]["bg"]["spoil"]
SPOOL_H = 2.0                                 # true working hours to a full reel
REST_S = GH                                   # a rest, and how long drawn sleeves wait
WARM_S, WARM_K = 2.0 * GH, 0.6                # warmed sleeves: how long, and the strain they leave
FAULT_H = 0.02                                # a loom's chance of a fault a game hour on a wholly false pattern
SEAT = (0.64, 0.08)                           # her seat: over the anchor's floor, and toward the reel
DIRS = ((0, -1), (1, 0), (0, 1), (-1, 0))     # the way a device of facing 0..3 looks
TAKEN_AT = 0.25                               # she sees what the reel has of her when it holds this much of her trade
UNSEEN = {c["job"]: c["unseen_h"] for c in ROW["chores"]}

# the hand trades: skill -> (st.sk, what the panel calls it); a dressmaker's crafting is a needle's, not a shuttle's
HANDS = {
    "crafting": (0, "weaving"), "building": (1, "carving"), "woodcutting": (1, "woodwork"), "smithing": (1, "smithing"),
    "cooking": (2, "kneading"), "alchemy": (2, "mixing"), "fishing": (3, "net mending"), "medicine": (4, "bone setting"),
    "music": (5, "playing strings"), "farming": (3, "sheaf tying"),
}
STITCHERS = ("tailor", "clothier", "tanner", "barber")
CARVERS = ("carpenter", "jeweler", "fletcher", "potter")
MOTION = ("throws a shuttle", "carves", "kneads", "stitches", "sets a bone", "plays strings")
HZ = (1.1, 0.7, 0.6, 1.0, 0.35, 1.4)          # the hands' own beat (web/js/hollow/pose_mirrorhands.js keeps the same)
SERVES = {"crafting": ("loom",), "medicine": ("arbour", "cradle"), "cooking": ("palate",)}
CRAFTS = {0: "weaving", 1: "carving", 3: "stitching"}          # (crafting, by the motion her hands make of it)
USERS = {"crafting": "the looms", "medicine": "the cradles", "cooking": "the Palate"}      # (SERVES, in the panel's words)
ARMS = (("l_hand", "Left hand"), ("l_forearm", "Left forearm"), ("r_hand", "Right hand"), ("r_forearm", "Right forearm"))
SHOWN = {"crafting": "Craft", "medicine": "Bones", "cooking": "Knead", "building": "Carve", "smithing": "Forge", "music": "Play"}
WORKS, RESTS, STILL = 0, 1, 2                 # ah["mh"]: what the sleeves are to her now (body_text)
NOBODYS = {"skill": "crafting", "sk": 0, "who": "Someone", "bad": 0.0}      # (a spool in the tray that nobody signed)
FRESH = {"who": None, "prof": None, "sk": 0, "skill": "crafting", "alts": [], "fid": 1.0, "got": 0.0, "off": None, "sl": False,
         "warm": None, "wrk": None, "seen": False, "q": []}


def trade_of(skill, sk):
    """What the panel and the log call a trade: a tailor's crafting is stitching, a carpenter's carving."""
    return CRAFTS.get(sk, "weaving") if skill == "crafting" else HANDS[skill][1]


def full(reel):
    return f_((reel or {}).get("n")) >= 1.0 - 1e-6


def spared(n, sm):
    """Whether the vital floor has eased her: her body is failing and nothing is asked of her (no load, no forecast)."""
    if n is not None:
        return bool((n.d.get("ahold") or {}).get("ease"))
    return bool((sm or {}).get("failing"))


def run_on(p, strain, t0, t1, eff):
    """What clock time t0..t1 does to a woman at `eff` of the machine's pace: (hours worked, her strain after, the time she
    last worked).  Rests, warmth and the strain's own stop fall where they fall, so one long step equals many short ones."""
    h, last = 0.0, None
    if eff <= 0.0 or t1 <= t0:
        return h, strain, last
    a, b = p.get("off") or (0.0, 0.0)
    warm = f_(p.get("warm"), -1e18)
    cuts = sorted({t0, t1} | {t for t in (a, b, warm) if t0 < t < t1})
    for s, e in zip(cuts, cuts[1:]):
        if a <= s < b or strain >= STOP:
            continue
        rate = STRAIN_H * eff * (WARM_K if s < warm else 1.0)
        secs = min(e - s, (STOP - strain) / rate * GH)
        h += secs / GH * eff
        strain = min(STOP, strain + rate * secs / GH)
        last = s + secs
    return h, strain, last


# ---------------------------------------------------------------------------------------------- the panel's pictures
# (sources of their own, not vals(): each is drawn only while its tab is open)
def show_ahead(c):
    """Her strain over the next three game hours if nothing changes, half an hour a point: the same rule the tick uses."""
    if not c.nid:
        return None
    v, p = c.fnv(), c.k.look(c.dev, c.slot)
    s, pts = v["strain"], []
    for i in range(7):
        pts.append([i * 0.5, round(s, 3)])
        s = run_on(p, s, c.now + i * GH / 2, c.now + (i + 1) * GH / 2, v["eff"])[1]
    return {"pts": pts, "now": 0.0}


def show_hairs(c):
    """Twelve of the filaments: those that agree with her hand stir, the rest lie flat."""
    v = c.fnv()
    lit = round(12 * clamp(v["fid"])) if v["busy"] else 0
    return [round(0.35 + 0.65 * abs(math.sin(i * 1.7 + c.now * 0.9)), 2) if i < lit else 0.05 for i in range(12)]


def show_flow(c):
    v, st, pr = c.fnv(), c.dev.get("st") or {}, c.dev.get("proc") or {}
    bad = any(e["bad"] > 0.3 for e in (pr.get("inst") or {}).values())
    lib = f_((ECO.study(c.hive, "hands", "crafting")))
    return {"e": {"in": 1.0 if v["busy"] else 0.0, "true": round(v["fid"], 2) if v["busy"] else 0.0, "reel": round(v["rate"], 2),
                  "spool": 1.0 if v["tray"] else 0.0, "loom": round(clamp(lib), 2)},
            "n": {"reel": 2 if st.get("scr") else 0, "looms": 2 if bad else 0}}


def show_drum(c):
    v = c.fnv()
    return {"angle": round((c.now * v["hz"] * 0.4) % math.tau, 2), "cells": [1 if i < v["wound"] * 12 else 0 for i in range(12)]}


def show_turns(c):
    return {"cells": [round(clamp(c.fnv()["wound"] * 8 - i), 2) for i in range(8)]}


def show_looms(c):
    """The hive's looms and whose hands each works to."""
    inst, out = (c.dev.get("proc") or {}).get("inst") or {}, []
    for d in sorted((d for d in (c.hive.get("devices") or {}).values() if d.get("kind") == "loom"), key=lambda d: str(d.get("id")))[:12]:
        e = inst.get(d.get("id"))
        out.append({"who": "Loom %d" % (len(out) + 1), "hand": e["who"] if e else "its own",
                    "true": "%d in 100" % round(100 * (1 - e["bad"])) if e else T.TEXT["dash"],
                    "how": "faulted" if d.get("fault") else "running" if ECO.running(d) and any(d.get("occ") or ()) else "still"})
    return out


@register
@from_spec
class MirrorHands(Kind):
    kind = "mirrorhands"
    alien = ROW["alien"]

    def st0(self, dev):
        return {"sk": 0, "rec": 0.0, "scr": 0, "rest": 0, "sp": 0}

    def body_at(self, dev, slot, n=None):
        # on the stool's pad, a little toward the reel (the browser's seat: kind_mirrorhands.js SEAT_Y, SEAT_Z)
        a, f = dev["a"], int(dev.get("f", 0))
        dx, dz = DIRS[f % 4]
        return [a[0] + 0.5 + dx * SEAT[1], a[1] + SEAT[0], a[2] + 0.5 + dz * SEAT[1]], yaw_of(f)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        """Back in the world: the strain of the hours nobody saw, and what they took of her body."""
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        h, b = max(0.0, f_(dtc)) / GH, n.body
        b.energy = max(min(b.energy, 0.1), b.energy - 0.056 * h)
        b.thirst = max(b.thirst, min(0.8, b.thirst + 0.052 * h))
        b.hunger = max(b.hunger, min(0.8, b.hunger + 0.036 * h))

    # ------------------------------------------------------------------------------------------------ her place's record
    def look(self, dev, slot):
        """The place's record for reading (a copy, with defaults)."""
        return dict(FRESH, **P._place(dev, slot))

    def place(self, dev, slot):
        """The place's record for writing (made on the first write)."""
        s = dev.setdefault("proc", {}).setdefault("s", [])
        while len(s) <= slot:
            s.append(dict(FRESH, alts=[], q=[]))
        return s[slot]

    def effort(self, hive, dev):
        """How much of its pace the machine keeps, 0..1: its power; nothing when it is dark, stopped or broken."""
        if not ECO.running(dev):
            return 0.0
        return min(1.0, ECO.rate(hive, dev) / max(0.6, f_(dev.get("mx"), 1.0)))

    # ------------------------------------------------------------------------------------------------ whose trade
    def _seat(self, hive, dev, slot, nid, skills, prof):
        """Whose hands these are now: her best hand trade, weighed down by what the library has of it, and the rest of her
        trades behind it."""
        p = self.place(dev, slot)
        p.update(FRESH, who=nid, prof=prof, alts=[], q=[], warm=p.get("warm"))   # (warmth is the glass's, not hers: it outlasts whoever sits there)
        sk = {k: clamp(f_(v)) for k, v in (skills or {}).items() if k in HANDS}
        main = PROF_SKILL.get(prof)
        if not sk:
            sk = {main if main in HANDS else "crafting": 0.5}
        order = sorted(sk, key=lambda k: (-sk[k] * (1.0 - 0.6 * ECO.study(hive, "hands", k)), k))
        best = [k for k in order if ECO.study(hive, "hands", k) < 0.95] or order
        p["skill"] = best[0]
        p["alts"] = [k for k in best[1:] if sk[k] >= 0.35][:3]
        p["sk"] = self._motion(p["skill"], prof)
        self._show(dev, slot)
        return p

    def _motion(self, skill, prof):
        if skill == "crafting":
            return 3 if prof in STITCHERS else 1 if prof in CARVERS else 0
        return HANDS[skill][0]

    def _show(self, dev, slot):
        dev.setdefault("st", {})["sk"] = self.look(dev, slot)["sk"]

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        med_of(n).setdefault("strain", 0.0)
        self._seat(hive, dev, slot, n.id, n.skills, n.d.get("profession"))
        dev["st"]["rest"] = 0

    def _mine(self, H, hive, dev, slot, nid):
        """Her place's record, made for a woman who was set here out of the world (no hook runs for her then)."""
        p = P._place(dev, slot)
        if p.get("who") == nid:
            return p
        n = H.s.npcs.active.get(nid)
        sm = H.s.npcs.index.get(nid) or {}
        return self._seat(hive, dev, slot, nid, n.skills if n is not None else sm.get("skills"),
                          n.d.get("profession") if n is not None else sm.get("prof"))

    # ------------------------------------------------------------------------------------------------ her body
    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        p = self._mine(H, hive, dev, slot, n.id)
        out = n.body.unconscious or n.body.collapsed
        spoil = clamp(f_(ah.get("spoil", 0.0)))              # (her will; out of the world: SPOIL_BG, in bg)
        p["fid"] = 1.0 - SPOIL_K * spoil
        med = med_of(n)
        h, med["strain"], _ = run_on(p, f_(med.get("strain")), now - dtc, now, 0.0 if out else self.effort(hive, dev))
        p["wrk"] = h > 0.0
        p["out"] = out
        a, b = p.get("off") or (0.0, 0.0)
        ah["mh"] = RESTS if a <= now < b else WORKS if h > 0.0 else STILL
        for part in ("l_hand", "r_hand"):
            ache(n.body, part, 0.05 + 0.3 * med["strain"])
        evs = list(p["q"])
        p["q"] = []
        if p["got"] >= TAKEN_AT and not p["seen"]:
            p["seen"] = True
            evs.append("taken")
        return evs

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her body failing, or her session over: the filaments lie still and nothing is asked of her."""
        self.place(dev, slot)["wrk"] = False
        ah["mh"] = STILL
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        p = self._mine(H, hive, dev, slot, nid)
        p["fid"] = 1.0 - SPOIL_K * SPOIL_BG
        p["out"] = False
        p["q"] = []
        med = sm_med(sm)
        h, med["strain"], _ = run_on(p, f_(med.get("strain")), now - dtc, now, 0.0 if spared(None, sm) else self.effort(hive, dev))
        p["wrk"] = h > 0.0

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        p = self.place(dev, slot)
        p.update(FRESH, alts=[], q=[], warm=p.get("warm"))
        dev.setdefault("st", {})["rest"] = 0

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """A session the hive learned much in: it remembers where she did well."""
        p = P._place(dev, slot)
        if f_(p.get("got")) >= 0.5:
            from . import cantor as CANTOR
            CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    # ------------------------------------------------------------------------------------------------ the machine
    def work(self, H, hive, dev, dtc, now):
        """The machine from now - dtc to now, cut wherever something changes (a rest over, a reel full, a trade all taken, an
        unwatched Wright's hour come): one long step does what many short ones do."""
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        v2 = ECO.is_v2(hive)
        eff = self.effort(hive, dev)
        hands = [w for w in (self._hands(H, hive, dev, slot, nid, now) for slot, nid in enumerate(dev.get("occ") or ()) if nid) if w]
        hidden = v2 and unseen(H, dev) and has_caste(H, hive, "wright")
        t, guard = now - dtc, 0
        while t < now and guard < 400:
            guard += 1
            t2 = now
            self._cut_free(H, dev, t, eff)                           # (a full reel that waited for its cradle)
            due = self._due(dev, t) if v2 else None                  # (the next chore's hour, out of sight)
            if hidden and due is not None and t < due < t2:
                t2 = due
            for w in hands:
                t2 = self._cut(hive, dev, w, t, t2, eff)
            for w in hands:
                self._wind(H, hive, dev, w, t, t2, eff)
            if v2:
                self._looms(H, hive, dev, t, t2)
                due = self._due(dev, t2)
                if hidden and due is not None and t2 >= due - 1e-6:
                    got = getattr(self, pr["job"])(H, hive, dev, "hive", t2)
                    if isinstance(got, dict):
                        LG.gullet_put(hive, int(dev.get("deck", 3)), got)
            t = t2
        self._cut_free(H, dev, now, eff)
        # (a rest that is over stays in her record: her own body is integrated over this step only after this, in tick or bg)
        st["rest"] = 1 if any(w["p"].get("off") and w["p"]["off"][1] > now for w in hands) else 0
        st["sp"] = 1 if f_((dev.get("tray") or {}).get("hands")) >= 1.0 else 0
        return shown(dev, ROW["st"])

    def _hands(self, H, hive, dev, slot, nid, now):
        """What the machine needs to know of the woman at a place: her record, her strain, her truth, the end of her time."""
        p = self._mine(H, hive, dev, slot, nid)
        n = H.s.npcs.active.get(nid)
        sm = H.s.npcs.index.get(nid) or {}
        if n is not None:
            ah = n.d.get("ahold") or {}
            w = {"s": f_(med_of(n).get("strain")), "end": ah.get("end_t"), "fid": f_(p["fid"], 1.0),
                 "still": bool(ah.get("ease")) or bool(p.get("out"))}
        else:
            w = {"s": f_((sm.get("med") or {}).get("strain")), "end": (sm.get("taken") or {}).get("end_t"),
                 "fid": 1.0 - SPOIL_K * SPOIL_BG, "still": bool(sm.get("failing"))}
        w.update(p=p, nid=nid, slot=slot, end=f_(w["end"], 1e18))
        return None if w["still"] else w

    def _cut_free(self, H, dev, t, eff):
        """A full reel and an empty cradle: it is cut, whether or not she who filled it still sits there."""
        reel = dev["proc"].get("reel")
        if eff > 0.0 and full(reel) and f_((dev.get("tray") or {}).get("hands")) < 1.0:
            self._spool(H, dev, dev["proc"], reel, reel["who"], t)
            dev["st"]["rec"] = 0.0

    def _reel(self, dev, w):
        """The winding on the reel: hers, or a new one laid over the last woman's (never over a full one: that waits)."""
        p = w["p"]
        r = dev["proc"].setdefault("reel", {"n": 0.0, "h": 0.0, "bad": 0.0, "skill": p["skill"], "sk": p["sk"], "who": w["nid"], "t": None})
        if (r["who"] != w["nid"] or r["skill"] != p["skill"]) and not full(r):
            r.update(n=0.0, h=0.0, bad=0.0, skill=p["skill"], sk=p["sk"], who=w["nid"])
        return r

    def _cut(self, hive, dev, w, t, t2, eff):
        """The first moment in t..t2 when her work changes what it does: a window's edge, her end, the reel or a trade full."""
        p, end = w["p"], min(t2, w["end"])
        for x in (p.get("off") or ()):
            if t < x < t2:
                t2 = x
        if t < w["end"] < t2:
            t2 = w["end"]
        h, _, last = run_on(p, w["s"], t, min(end, t2), eff)
        if h <= 0.0:
            return t2
        full = []
        if w["fid"] > 0.0:
            if f_((dev.get("tray") or {}).get("hands")) < 1.0:
                full.append((1.0 - self._reel(dev, w)["n"]) * SPOOL_H / w["fid"])
            full.append((1.0 - ECO.study(hive, "hands", p["skill"])) / (TAKE_H * w["fid"]))
        for need in full:
            if 1e-9 < need < h:
                t2 = min(t2, t + need / eff * GH)
        return t2

    def _wind(self, H, hive, dev, w, t, t2, eff):
        """t..t2 of her hands: into the library, and onto the reel."""
        p, fid, st = w["p"], w["fid"], dev["st"]
        h, w["s"], last = run_on(p, w["s"], t, min(t2, w["end"]), eff)
        if h <= 0.0:
            return
        q = TAKE_H * h * fid
        ECO.learn(hive, "hands", q, p["skill"])
        if ECO.is_v2(hive):
            ECO._stat(hive["eco"], "made", "hands", q)
        p["got"] = f_(p["got"]) + q
        reel = self._reel(dev, w)
        if not full(reel):                                     # (a full one takes no more: it waits for its cradle)
            reel["h"] += h
            reel["bad"] += h * (1.0 - fid)
            reel["n"] = min(1.0, reel["n"] + h * fid / SPOOL_H)
        reel["t"] = last
        if reel["n"] >= 0.1:
            st["scr"] = 0                                      # (new turns cover the scrambled ones)
        if full(reel) and f_((dev.get("tray") or {}).get("hands")) < 1.0:
            self._spool(H, dev, dev["proc"], reel, w["nid"], t2)
        st["rec"] = round(reel["n"], 6)
        if ECO.study(hive, "hands", p["skill"]) >= 1.0 - 1e-6:  # (this trade is all taken: her next one, or she is done)
            if p["alts"]:
                p["skill"] = p["alts"].pop(0)
                p["sk"] = self._motion(p["skill"], p.get("prof"))
                self._show(dev, w["slot"])
            else:
                DV.lower_end(H, w["nid"], last)
                w["end"] = min(w["end"], last)

    def _spool(self, H, dev, pr, reel, nid, t):
        """A full reel cut off into the tray: whose hands, what trade, how false."""
        dev.setdefault("tray", {})["hands"] = 1
        bad = clamp(reel["bad"] / max(1e-9, reel["h"]))
        pr["spool"] = {"skill": reel["skill"], "sk": reel["sk"], "who": self._first(H, nid), "bad": round(bad, 4)}
        pr["fresh"] = reel["skill"] in SERVES
        pr["job"], pr["job_t"] = ("install" if pr["fresh"] else "collect"), t
        reel.update(n=0.0, h=0.0, bad=0.0)
        H.devices.log(dev, "pattern", skill=trade_of(reel["skill"], reel["sk"]))

    def _first(self, H, nid):
        return P._txt(str(H.name_of(nid) or "someone").split()[0])

    # ------------------------------------------------------------------------------------------------ the looms
    def _looms(self, H, hive, dev, t0, now):
        """The installed pattern at work: a loom on a false one runs up a hazard of FAULT_H x its falsehood a game hour, and
        faults when that passes its draw (exponential, a new one for every pattern and after every fault: the same chance in
        any length of step)."""
        inst = dev["proc"].get("inst")
        if not inst:
            return
        devs = hive.get("devices") or {}
        for did, e in list(inst.items()):
            d = devs.get(did)
            if d is None or f_(d.get("rep_t"), -1.0) > e["t"] or d.get("broken"):
                inst.pop(did)                                   # (gone, or mended: the Wright drew the pattern out)
                continue
            if d.get("kind") != "loom" or e["bad"] <= 0.0 or d.get("fault") or d.get("flaw") or not ECO.running(d):
                continue
            rate = FAULT_H * e["bad"] / GH
            u = (hash64(hive.get("seed", 0), dev.get("id"), did, e["n"], "mirrorhands") % 1000003 + 1) / 1000005.0
            due = -math.log(u)
            e["haz"] += rate * (now - t0)
            if e["haz"] >= due:
                d["flaw"] = {"t": round(max(t0, now - (e["haz"] - due) / rate), 1), "by": None}
                e["haz"], e["n"] = 0.0, self._draw(dev["proc"], did)
                H.devices.log(dev, "spoiled", 2)

    @staticmethod
    def _draw(pr, did):
        """The number of a loom's next draw: counted for good, so a mended loom's next bad pattern has a fate of its own."""
        n = pr.setdefault("falls", {})
        n[did] = int(f_(n.get(did))) + 1
        return n[did]

    def users(self, hive, skill):
        return [d for d in (hive.get("devices") or {}).values() if d.get("kind") in SERVES.get(skill, ())]

    def install(self, H, hive, dev, by=None, at=None):
        """The install chore's fn: the fresh spool cranked into every device its trade serves."""
        try:
            pr = dev.get("proc") or {}
            sp = pr.get("spool") or NOBODYS
            if not DV.hive_hand(H, hive, by) or not pr.get("fresh") or f_((dev.get("tray") or {}).get("hands")) < 1:
                return False
            to = [d for d in self.users(hive, sp["skill"]) if not d.get("broken")]
            inst, now = pr.setdefault("inst", {}), f_(at, H.now())
            devs = hive.get("devices") or {}
            pr["falls"] = {k: n for k, n in (pr.get("falls") or {}).items() if k in devs}
            for d in to:
                was = inst.get(d["id"])
                inst[d["id"]] = {"who": sp["who"], "skill": sp["skill"], "bad": sp["bad"], "t": now,
                                 "haz": f_(was.get("haz")) if was else 0.0, "n": int(f_(was.get("n"))) if was else self._draw(pr, d["id"])}
            pr["fresh"], pr["job"], pr["job_t"] = False, "collect", now
            H.devices.log(dev, "install", n=len(to), name=sp["who"])
            H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: installing a hand pattern", who=(dev or {}).get("id"))
            return False

    def collect(self, H, hive, dev, by=None, at=None):
        """The collect chore's fn: the spool out of the cradle, as goods in the hands that took it (a thing, not a count);
        whoever carries it puts it in the deck's gullet."""
        try:
            if not DV.hive_hand(H, hive, by) or f_((dev.get("tray") or {}).get("hands")) < 1:
                return False
            dev["tray"]["hands"] = 0
            dev.setdefault("st", {})["sp"] = 0
            pr = dev.setdefault("proc", {})
            pr["spool"], pr["fresh"] = None, False
            H.devices.touch(dev)
            return {"n": {}, "q": [I.make("hand_spool", 1)]} if I.get("hand_spool") else True
        except Exception:
            errors.report("a Hollow device: a hand pattern carried off", who=(dev or {}).get("id"))
            return False

    def _due(self, dev, t):
        """When a Wright nobody watches will have seen to the spool in the tray (None: there is none)."""
        pr = dev["proc"]
        if f_((dev.get("tray") or {}).get("hands")) < 1.0:
            pr["job"] = None
            return None
        job = "install" if pr.get("fresh") else "collect"
        if pr.get("job") != job:
            pr["job"], pr["job_t"] = job, t
        return f_(pr.get("job_t"), t) + UNSEEN[job] * GH

    # ------------------------------------------------------------------------------------------------ her mind
    def scores(self, c, d, cm, now):
        worn = c["strain"] / STOP
        rest = bool(c["st"].get("rest"))
        slack = (1.0 - c["will"]) * (1.0 - c["disciplined"])         # (little to hold her hands up with: they slow sooner)
        out = {"perform": 0.45 - 0.15 * slack + 0.25 * c["disciplined"] + 0.15 * c["calm"] + 0.1 * c["shy"],
               "spoil": 0.6 * d["resist"] + 0.3 * c["proud"] + 0.1 * c["intellectual"] - 0.1,
               "tire": 0.7 * worn + 0.6 * c["tired"] + 0.55 * slack - 0.15,
               "watch": 0.2 + d["watch"] + 0.25 * c["curious"] + (0.35 if rest else 0.0)}
        if rest:                                        # (nothing in her hands: nothing to do well, or badly)
            out["perform"] -= 0.6
            out["spoil"] = -1.0
        return out

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        w = n.d.get("hollow_where")
        if c["strain"] > 0.1:
            n.mind.approach("discomfort", 0.15 + 0.6 * c["strain"], 0.03, None, "my hands ache from working at nothing", w, now)
        if rt.get("cm") == "spoil":
            cm["hope"] = clamp((cm.get("hope") or 0.0) + 0.002 * dt)
        elif c["held_d"] > 60.0 and not c["st"].get("rest"):
            n.mind.approach("sadness", 0.25, 0.01, None, "something behind the glass is learning my hands", w, now)

    def body_text(self, n, now):
        s = f_((n.d.get("med") or {}).get("strain"))
        does = (n.d.get("ahold") or {}).get("mh")            # (tick and ease keep it: this hook gets no device)
        if does == RESTS:
            return "The sleeves have drawn back and your hands lie in your lap. They still twitch with the work."
        if does == STILL:
            ache_ = " Your wrists ache to the elbow." if s > 0.25 else ""
            return "The threads lie still along your fingers and nothing follows your hands." + ache_
        if s > 0.25:
            return "Your fingers are slow and hot, your wrists ache to the elbow, and the work goes on."
        return "Your hands make the motions of your trade on empty air, and the threads lie along every finger."

    # ------------------------------------------------------------------------------------------------ what the panel reads
    def exposure(self, H, hive, dev, slot, n, sm):
        secs = P.horizon_s(H, hive, dev, slot, self, n, sm)
        s = f_((med_of(n) if n is not None else (sm or {}).get("med") or {}).get("strain"))
        now = H.now()
        return {"hand": run_on(self.look(dev, slot), s, now, now + secs, 0.0 if spared(n, sm) else self.effort(hive, dev))[1] - s}

    def lamp(self, H, hive, dev):
        if any(dev.get("occ") or ()) and (dev.get("st") or {}).get("rest"):
            return "resting"
        return None

    def snap(self, H, dev, slot, n, ah):
        p = P._place(dev, slot)
        a, b = p.get("off") or (0.0, 0.0)
        return {"fd": round(f_(p.get("fid"), 1.0), 2), "wm": 1 if f_(p.get("warm")) > H.now() else 0,
                "wk": 0 if p.get("wrk") is False or a <= H.now() < b else 1,      # (not known before her first tick: following)
                "sp": 1 if f_((dev.get("tray") or {}).get("hands")) >= 1 else 0}

    def vals(self, H, hive, dev, slot, n, sm):
        st, pr, now = dev.get("st") or {}, dev.get("proc") or {}, H.now()
        slot = slot or 0
        p = self.look(dev, slot)
        occ = (dev.get("occ") or [None])[slot]
        strain = f_(((n.d.get("med") if n is not None else (sm or {}).get("med")) or {}).get("strain")) if occ else 0.0
        eff = 0.0 if occ and spared(n, sm) else self.effort(hive, dev)
        a, b = p["off"] or (0.0, 0.0)
        off = a <= now < b
        warm = f_(p["warm"]) > now
        busy = bool(occ) and eff > 0.0 and not off and strain < STOP and not p.get("out")
        lib = hive["eco"]["study"].get("hands") or {} if ECO.is_v2(hive) else {}
        reel = pr.get("reel") or {}
        spool = (pr.get("spool") or NOBODYS) if f_((dev.get("tray") or {}).get("hands")) >= 1 else None
        fresh = reel.get("t") is not None and now - f_(reel["t"]) < GH and f_(reel.get("n")) > 0.005
        inst = pr.get("inst") or {}
        fid = f_(p["fid"], 1.0)
        rate = (WARM_K if warm else 1.0) * eff if busy else 0.0
        hz = HZ[int(p["sk"]) % 6] * eff if busy else 0.0
        trade = trade_of(p["skill"], p["sk"])
        parts = [DV.body_part(n.body, k) for k, _ in ARMS] if occ and n is not None else None
        aches = [f_((x or {}).get("pain")) for x in parts] if parts else [0.05 + 0.3 * strain if "hand" in k else 0.0 for k, _ in ARMS]
        return {
            **{"ache_" + k: round(a, 3) if occ else None for (k, _), a in zip(ARMS, aches)},
            "fid": fid if occ else None, "strain": strain, "hz": hz, "eff": eff, "busy": busy, "off": off, "back": bool(p["sl"]) and off, "warmed": warm,
            "rate": rate, "resting": not busy, "fresh": fresh, "wound": f_(reel.get("n")),
            "trade": trade if occ else T.TEXT["dash"], "motion": MOTION[int(p["sk"]) % 6] if busy else "lie still" if occ else T.TEXT["dash"],
            "got": "%d in 100 of it" % round(100 * f_(p["got"])) if occ else T.TEXT["dash"],
            "left": T.held_words(b - now) if off else "no rest now",
            "keeps": "%d in 100" % round(100 * f_(lib.get(p["skill"]))) if occ else T.TEXT["dash"],
            "next": trade_of(p["alts"][0], self._motion(p["alts"][0], p.get("prof"))) if occ and p["alts"] else "nothing it wants",
            "warmth": T.held_words(f_(p["warm"]) - now) if warm else "cold glass",
            "wave": {"hz": round(hz, 2), "amp": round(0.25 + 0.6 * fid, 2) if busy else 0.0, "ph0": 0.0},
            "shade": {"hz": round(hz, 2), "amp": round(0.85 * fid * fid, 2) if busy else 0.0, "ph0": 0.4},
            "word": self._word(occ, busy, off, p, strain, fid, eff),
            "reel": "scrambled" if st.get("scr") else "full" if full(reel) else "winding" if busy else "still",
            "whose": "%s, %s" % (self._first(H, reel["who"]), trade_of(reel["skill"], reel["sk"]))
                     if reel.get("who") and f_(reel.get("n")) > 0 else "bare",
            "speed": "x %.2f" % (1 + 0.3 * clamp(f_(lib.get("crafting")))),
            "mend": "x %.2f" % (1 + 0.3 * clamp(f_(lib.get("medicine")))),
            "falsest": max([e["bad"] for e in inst.values()] or [0.0]),
            "tray": [{"i": 0, "k": "hand_spool", "label": "%s, %s" % (spool["who"], trade_of(spool["skill"], spool["sk"])), "n": 1}] if spool else [],
            "spooln": "for %s" % USERS[spool["skill"]] if spool and pr.get("fresh") else "for the vaults" if spool else "none yet",
        }

    def _word(self, occ, busy, off, p, strain, fid, eff):
        if not occ:
            return "The sleeves hang open. The filaments feel along each other for something to follow."
        if off:
            return "The sleeves have drawn back. In a little while they will want her again."
        if strain >= STOP:
            return "It asks nothing more of her hands."
        if eff <= 0.0:
            return "Dark. The filaments lie on her sleeves like hair."
        if fid < 0.75:
            return "Her hands say one thing and the reel hears another. The figure on the glass does not close."
        return "She %s, on nothing. The filaments are half a breath behind her." % MOTION[int(p["sk"]) % 6]

    # ------------------------------------------------------------------------------------------------ the player's hands
    def _hold_off(self, H, dev, slot, now):
        p = self.place(dev, slot)
        p["off"], p["sl"] = [now, now + REST_S], False     # (never rounded: the window begins now)
        p["wrk"] = False
        dev["st"]["rest"] = 1
        return p

    def do_rest(self, H, hive, dev, slot, arg, by, conn):
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                p = self._mine(H, hive, dev, i, nid)
                self._hold_off(H, dev, i, H.now())["q"] = (p.get("q") or []) + ["eased"]
                H.devices.log(dev, "rest", name=self._first(H, nid))

    def do_warm(self, H, hive, dev, slot, arg, by, conn):
        for i in range(max(1, len(dev.get("occ") or ()))):
            self.place(dev, i)["warm"] = round(H.now() + WARM_S, 3)

    def do_sleeves(self, H, hive, dev, slot, arg, by, conn):
        self._mine(H, hive, dev, slot, dev["occ"][slot])
        self._hold_off(H, dev, slot, H.now())["sl"] = True

    def do_scramble(self, H, hive, dev, slot, arg, by, conn):
        """The reel run backwards: its winding is noise (and, by the effect, every library loses the last hour)."""
        dev["proc"]["reel"].update(n=0.0, h=0.0, bad=0.0, t=None)
        dev["st"].update(scr=1, rec=0.0)
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                p = self._mine(H, hive, dev, i, nid)
                p["got"] = max(0.0, f_(p["got"]) - TAKE_H)
                p["q"] = (p.get("q") or []) + ["undone"]

    def do_spool(self, H, hive, dev, slot, arg, by, conn):
        """The spool in the player's pack: what it held, the library half forgets, and no loom will be given it."""
        pr = dev["proc"]
        sp = pr.get("spool") or {}
        lib = hive["eco"]["study"].get("hands") or {} if ECO.is_v2(hive) else {}
        if sp.get("skill") in lib:
            lib[sp["skill"]] = round(max(0.0, f_(lib[sp["skill"]]) - TAKE_H), 6)
        pr["spool"], pr["fresh"] = None, False
        dev["st"]["sp"] = 0

    # ================================================================================================= the table
    controls = P.Controls(
        head=[W.gauge("fid", "Fidelity", src="fn:fid", lo=0, hi=1, dec=2, bands=[(0.0, 0.5, 2), (0.5, 0.75, 1)], scope="slot",
                      tip="How true her hands are taken. When it falls, look at her hands, not at the machine.")],
        tabs={
            "held": [
                W.section("work", "Her hands", [
                    W.meter("hand", "Hand strain", src="med.strain", lo=0, hi=1, marks=[(STOP, "it lets them be", 1)]),
                    W.wave("motion", "What her hands do", src="fn:wave", shape="sine", scope="slot"),
                    W.wave("shade", "What the filaments heard", src="fn:shade", shape="sine", scope="slot",
                           tip="Lay it against the line above. They match when she works true."),
                    W.bars("bones", "Where it aches", items=[(k, label, "fn:ache_%s" % k) for k, label in ARMS], scope="slot"),
                    W.curve("ahead", "Her strain, three hours on", src=show_ahead, xhi=3, yhi=0.5, xunit="h",
                            marks=[(STOP, "it stops", 1)], scope="slot")]),
                W.readout("taken", "Taken from her", rows=[
                    ("trade", "Her trade", "fn:trade"), ("motion", "Her hands", "fn:motion"), ("got", "This session", "fn:got"),
                    ("keeps", "The library has", "fn:keeps"), ("next", "It wants next", "fn:next")], scope="slot"),
                W.readout("ease", "Her ease", rows=[("left", "Rest left", "fn:left"), ("warmth", "Warmth left", "fn:warmth")],
                          scope="slot"),
                W.note("word", "In the glass", src="fn:word", scope="slot"),
                W.button("rest"), W.button("warm"), W.seq("out")],
            "machine": [
                W.flow("path", "From hand to loom", src=show_flow, nodes=[
                    {"id": "hands", "label": "Hands", "x": 0, "y": 0.5, "kind": "bone"},
                    {"id": "left", "label": "Sleeves", "x": 0.22, "y": 0.5, "kind": "gland"},
                    {"id": "reel", "label": "Reel", "x": 0.46, "y": 0.5, "kind": "bone"},
                    {"id": "cradle", "label": "Spool", "x": 0.7, "y": 0.2, "kind": "bone"},
                    {"id": "looms", "label": "Looms", "x": 0.95, "y": 0.6, "kind": "gland"}],
                       edges=[{"id": "in", "a": "hands", "b": "left", "res": "nerve"},
                              {"id": "true", "a": "left", "b": "reel", "res": "silk"},
                              {"id": "reel", "a": "reel", "b": "cradle", "res": "torque"},
                              {"id": "spool", "a": "cradle", "b": "looms", "res": "silk"},
                              {"id": "loom", "a": "reel", "b": "looms", "res": "nerve"}]),
                W.strip("hairs", "Filaments", n=12, src=show_hairs, tip="Lit: a filament that agrees with her hand."),
                W.section("reel", "The reel", [
                    W.lamp("reelst", "It is", {"winding": ("Winding", 0), "full": ("Full", 1), "still": ("Still", 0),
                                               "scrambled": ("Scrambled", 2)}, src="fn:reel"),
                    W.ring("drum", "Turns", n=12, src=show_drum), W.series("turns", "Layers", n=8, src=show_turns),
                    W.spark("wind", "Wound, the last minute", src="st.rec", n=60, every=1.0),
                    W.readout("whose", "Wound from", rows=[("whose", "Whose hands", "fn:whose"), ("spooln", "The spool", "fn:spooln")])]),
                W.bars("library", "Library", items=[(k, word, "study.hands.%s" % k) for k, word in SHOWN.items()],
                       tip="What the hive's machines know of each trade. It fades if nobody refreshes it."),
                W.readout("use", "What it buys them", rows=[
                    ("speed", "Looms run", "fn:speed"), ("mend", "Cradles mend", "fn:mend")]),
                W.list("looms", "Used by", cols=[("who", "Loom"), ("hand", "Works to"), ("true", "True"), ("how", "Now")],
                       src=show_looms, max=12),
                W.meter("falsest", "The falsest pattern in use", src="fn:falsest", lo=0, hi=1,
                        tip="The falser it is, the sooner a loom that works to it will fault."),
                W.tray("spool", "The spool cradle", src="fn:tray")],
            "hive": [W.meter("plates", "Chitin plates", src="stock.plates", lo=0, hi=99, dec=0),
                     W.meter("silk", "Neural silk", src="stock.silk", lo=0, hi=99, dec=0)]},
        verbs=[
            Verb("rest", "care", label="Rest her hands", tip="The sleeves draw back for a game hour. Her session ends no later.",
                 when=lambda c: None if c.v["busy"] else "Nobody is held there." if c.empty else "Her hands rest."),
            Verb("warm", "care", label="Warm the sleeves", tip="Breath and palms on the glass: for two hours the work costs her less.",
                 when=lambda c: "The sleeves are warm." if c.v["warmed"] else None),
            Verb("scramble", "sabotage", label="Scramble the spool", effect="stale:hands", alarm=Alarm(found=0.05),
                 tip="Run the reel backwards. The last hour's pattern is lost, here and in the library.",
                 when=lambda c: None if c.v["fresh"] else "Nothing new on the spool."),
            Verb("sleeves", "release", on="slot", label="Draw the sleeves back",
                 when=lambda c: "They are back." if c.v["back"] else None),
            Verb("free", "release", on="slot", label="Free her", fx="free",
                 when=lambda c: None if c.v["back"] else "Draw the sleeves back first."),
            Verb("spool", "loot", label="Take a Hand-Pattern Spool", effect="take:hand_spool:1",
                 tip="Somebody's years at a trade, wound small. The library forgets an hour of it.",
                 when=lambda c: None if c.v["tray"] else "No spool.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("sleeves", done=lambda v: bool(v["back"]) or v["occ"] is None),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: bool(v["back"]), why="Draw the sleeves back first.")])],
        overload=True, hive_verbs=("install", "collect"),
        vit=("hr", "pain", "stress", "energy", "con"), states={"resting": ("Resting", 0)},
        cos=[Cos("sleeve", "color", "Sleeve glow", "#c0f0ff")],
        presets={"Hive": {"sleeve": "#c0f0ff"}, "Pearl": {"sleeve": "#f0e8f8"}},
        logs={"pattern": "Taken: {skill}", "spoiled": "A spoiled pattern", "install": "{name}'s hands cranked into {n} looms",
              "rest": "{name}'s hands let be for an hour"},
        exposure=("hand",), procedure=("s.wrk",))
