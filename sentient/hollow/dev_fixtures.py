"""The hive's fixtures - devices that hold nobody (docs/hollow.md "skinvat", "rest", "nexus"; design 7.16):

* the Skin Vat: a face grown for a Mask.  start() begins one (it needs a face the Memory Loom read out: hive["faces"],
  and uses it up); over GROW_H game hours st.grow rises - in a factory hive as fast as the ledger feeds the vat (its
  lumen, its deck's power and warmth); when it is grown the Mask's record is remasked (units.remask, in the people of the
  hive's nearest town) and it wears a face again (form "mask", integrity 1.0).  A Mask out of the world has its record
  written by the background's queue in a factory hive (background.io: a face lies ready in the vat until it is).
* the Rest Niche: rest() mends one of the Hollow standing at a niche.  Who stands there is its own record
  (dev["proc"]["who"]), not the ledger's: the Cantor draws the ichor its mending drinks (cantor.mend), once.
* the Cantor's Dais: speak() lights its ring of glyphs while the Cantor speaks for the hive (st.glyphs).

The panels (CONTROLS 4.4.12-14).  None of the three holds anybody, so nothing on them touches a captive:

* "Spoil the face" (the vat): what grew lets go, the fluid clouds, and the Mask waits a game day beside a clouded vat for
  another (dev["mask"] stays its own the while: no other face is begun); the hive smells it when its Wright comes round.
* "Foul the niche": nothing mends in it (rest() says so: FOULED) until a Drone or a Wright has cleaned it - the row's
  chore, their round unseen, or one of them that comes to mend and sets to work on it first.
* "Smear the glyph ring" (the dais): the Cantor's next allocation is lost - in a factory hive it reads every woman's
  aptitudes blurred for a decision (economy's stale:alloc, lifted here once a decision has gone out on it: nobody else
  does), and in any hive the orders to put someone to WORK that no Keeper carries yet are lost with it.  An order that
  takes her to rest, to a cradle, a berth or a pen always stands.  The ring is redrawn after a game hour.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..life.memory import GAME_HOUR, GAME_DAY
from . import CASTES, HOLLOW_GREEN, is_hollow
from . import economy as ECO
from . import kindspec as KS
from . import lore as LORE
from . import panel as P
from . import panel_text as T
from . import units as U
from .devices import register, KINDS, body_parts, found, hive_hand
from .dev_basic import SkinVat as _SkinVat, Rest as _Rest, Nexus as _Nexus
from .dev_cradle import WRIGHT_S, f_, wright_round
from .panel import Wd as W

GROW_H = GAME_DAY / GAME_HOUR      # a face takes about a game day
SPOIL_S = GAME_DAY                 # a spoilt vat clears over a game day before another face can grow in it
MEND_H = 0.25                      # a niche mends this share of a part's hit points per game hour
BLOOD_H = 0.05                     # ... and this share of the blood
NICHE_R = 2.5                      # standing this near a niche (its anchor or its stand) to be mended
FOULED = -1.0                      # rest()'s answer at a fouled niche: nothing mends there, not even the body's own rest
CLEAN_S = 30.0                     # a Drone or a Wright that comes to mend at a fouled niche cleans it first (clock s)
CLEANERS = ("drone", "wright")
WHOLE = 0.97                       # a unit this whole is not hurt (HollowRest's own mark)
SMEAR_S = GAME_HOUR                # the ring is redrawn a game hour after a hand smeared it
SMEARED = 0.4                      # how bright its glyphs burn the while
SENT_MAX = 12                      # the dais's memory of the orders sent from it
CARRIED_S = 90.0                   # a Keeper's claim on an order (alien_mind's own span)
NEEDS_S = 2.0                      # the dais reckons the hive's needs anew this often while somebody reads them (clock s)
FLUID = "#c8e0b0"                  # the vat's own fluid


def _power(hive, dev):
    if not dev.get("on", True) or dev.get("broken"):
        return 0.0
    return clamp(float(hive.get("power", 1.0)) / 0.2)


def nearest_town(H, hive):
    """The living town nearest the hive (the people its Masks pass among), else the one it grew beside."""
    best = None
    for t in getattr(H.s, "towns", None) or ():
        if t.get("destroyed"):
            continue
        d = math.hypot(t["x"] - hive["x"], t["z"] - hive["z"])
        if best is None or d < best[0]:
            best = (d, t)
    return best[1] if best else H.town(hive.get("near"))


def unit_name(H, nid):
    """One of the Hollow as the hive calls it: its caste and its designation ("Keeper Vess-Arath")."""
    n = H.s.npcs.active.get(nid)
    h = (n.d.get("hollow") if n is not None else None) or {}
    caste = h.get("caste") or (H.s.npcs.index.get(nid) or {}).get("hcaste")
    return ("%s %s" % (CASTES[caste][3] if caste in CASTES else "One of the Hollow",
                       h.get("desig") or LORE.designation(getattr(H.s, "seed", 0) or 0, nid)))[:60]


def _things(k, one, many):
    return "%d %s" % (k, one if k == 1 else many)


# ====================================================================== the skin vat
def spoilt(dev):
    """When a hand spoilt what grew in the vat (clock s) while its fluid is still clouded, else None."""
    return f_((dev.get("proc") or {}).get("spoilt_t"), None)


@register
class SkinVat(_SkinVat):

    # -- the panel (CONTROLS 4.4.12) ----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.gauge("grow", "The face", src="st.grow", lo=0, hi=1, dec=2,
                      marks=[(0.35, "a brow", 0), (0.65, "eyes", 0), (1.0, "a face", 1)],
                      tip="A face takes a game day to grow. Its brow comes first, its mouth last.")],
        tabs={
            "machine": [
                W.readout("for", "For", rows=[("mask", "Grown for", "fn:mask"), ("people", "In the likeness of", "fn:people"),
                                              ("left", "Ready in", "fn:left"), ("old", "The face it wears now", "fn:old")]),
                W.face("face", "What has come of it", src="fn:face", tip="Brow, eyes, mouth: how far each has grown."),
                W.flow("way", "How a face is grown",
                       nodes=[{"id": "read", "label": "a face read out", "x": 0.08, "y": 0.25}, {"id": "lumen", "label": "a lumen cell", "x": 0.08, "y": 0.8},
                              {"id": "vat", "label": "the vat", "x": 0.52, "y": 0.5}, {"id": "mask", "label": "the Mask", "x": 0.92, "y": 0.5}],
                       edges=[{"id": "e1", "a": "read", "b": "vat", "res": "silk"}, {"id": "e2", "a": "lumen", "b": "vat", "res": "power"},
                              {"id": "e3", "a": "vat", "b": "mask", "res": "silk"}], src="fn:way"),
                W.list("wait", "Masks without a face", cols=[("who", "Who"), ("face", "Its face")], src="fn:wait", max=6)],
            "hive": [W.readout("store", "Faces", rows=[("faces", "Read out and waiting", "fn:faces"), ("grown", "Grown here so far", "fn:grown")])]},
        verbs=[
            P.Verb("spoil", "sabotage", label="Spoil the face", effect="stale:face", alarm=P.Alarm(found=0.05, why="sabotage"),
                   when=lambda c: None if c.v["grow_n"] > 0.0 else "The fluid is clouded already." if c.v["cloudy"] else "Nothing grows.",
                   tip="What grew lets go. The Mask waits a day for another.")],
        overload=True,
        cos=[P.Cos("fluid", "color", "Fluid hue", FLUID)],
        presets={"Hive": {"fluid": FLUID}, "Milk glass": {"fluid": "#e8ece0"}},
        logs={"begun": "A face began to grow for {name}", "grown": "{name} wears a new face", "spoil": "The fluid clouded: what grew let go",
              "clear": "The fluid ran clear again", "lost": "A face was lost"},
        states={"clouded": ("its fluid is clouded", 1), "grows": ("growing a face", 0), "ready": ("a face lies ready", 0)})

    def _pace(self, hive, dev):
        """How fast a face grows (1: in GROW_H): by the hive's power in a v1 hive, as the ledger feeds the vat in a factory."""
        if not ECO.is_v2(hive):
            return _power(hive, dev)
        return 0.0 if dev.get("broken") or not dev.get("on", True) else clamp(f_(ECO.rate(hive, dev), 1.0), 0.0, 1.4)

    def lamp(self, H, hive, dev):
        if dev.get("broken") or dev.get("fault"):
            return None
        return "clouded" if spoilt(dev) is not None else None if not dev.get("mask") \
            else "ready" if f_((dev.get("st") or {}).get("grow")) >= 1.0 else "grows"

    def vals(self, H, hive, dev, slot, n, sm):
        now, idx = H.now(), H.s.npcs.index
        nid, g, pace, t0 = dev.get("mask"), f_((dev.get("st") or {}).get("grow")), self._pace(hive, dev), spoilt(dev)
        faces = int(f_(hive.get("faces")))
        grows = bool(nid) and t0 is None
        out = {"grow_n": g, "cloudy": t0 is not None, "mask": unit_name(H, nid) if nid else "nobody", "people": None, "old": None,
               "left": None if not nid else "the fluid clears first: %s" % T.held_words(max(0.0, SPOIL_S - (now - t0))) if t0 is not None
               else "it lies ready" if g >= 1.0 else "never, while the vat is starved" if pace <= 0.01
               else T.held_words((1.0 - g) * GROW_H * GAME_HOUR / pace),
               "face": {"brow": round(clamp(g / 0.4), 3), "eyes": round(clamp((g - 0.25) / 0.45), 3), "mouth": round(clamp((g - 0.55) / 0.45), 3)}
               if grows else None,
               "way": {"e": {"e1": 1.0 if grows else 0.0, "e2": round(min(1.0, pace), 2) if grows else 0.0, "e3": 1.0 if grows and g >= 1.0 else 0.0},
                       "n": {"vat": 2 if t0 is not None else 0, "read": 0 if faces or grows else 1, "lumen": 1 if grows and pace < 0.5 else 0}},
               "faces": "none: the Memory Loom has read no more" if faces <= 0 else _things(faces, "face", "faces"),
               "grown": int(f_((dev.get("proc") or {}).get("n"))), "wait": []}
        if nid:
            t = nearest_town(H, hive) or {}
            out["people"] = self._people(t)
            out["old"] = self._worn(idx.get(nid) or {})
        for m in hive.get("units") or ():
            s = idx.get(m) or {}
            if m != nid and s.get("alive") and s.get("hcaste") == "mask" and s.get("mask_i") is not None and f_(s.get("mask_i"), 1.0) < 0.5:
                out["wait"].append({"who": unit_name(H, m), "face": self._worn(s)})
        return out

    @staticmethod
    def _worn(s):
        """How the face a Mask wears stands (its index mirror's mask_i: 1 new .. 0 none)."""
        k = f_(s.get("mask_i"), 1.0)
        return "none: it goes in its own" if k <= 0.0 else "all but gone" if k < 0.2 else "wearing through" if k < 0.5 else "it still holds"

    @staticmethod
    def _people(t):
        from ..world import names as N
        label = (N.CULTURES.get(t.get("culture") or "hearth") or {}).get("label") or "its neighbours"
        return ("%s, as in %s" % (label, t["name"]) if t.get("name") else label)[:80]

    # -- the player's hand --------------------------------------------------------------------------------------------
    def do_spoil(self, H, hive, dev, slot, arg, by, conn):
        """What grew is lost (the face the Memory Loom read out with it); its Mask keeps its place before the vat."""
        dev.setdefault("st", {})["grow"] = 0.0
        p = dev.setdefault("proc", {})
        p["spoilt_t"] = p["halt_t"] = round(H.now(), 1)
        P.logged(H, dev, "spoil", 2)
        return None

    # -- the procedure ------------------------------------------------------------------------------------------------
    def st0(self, dev):
        return {"grow": 0.0}

    def start(self, H, hive, dev, mask_nid):
        """Begin growing a face for a Mask of this hive: True when it has begun (a face was read out and is used up)."""
        try:
            return self._start(H, hive, dev, mask_nid)
        except Exception:
            errors.report("the skin vat: a face begun", who=mask_nid)
            return False

    def _start(self, H, hive, dev, mask_nid):
        if dev is None or dev.get("mask") or dev.get("broken") or spoilt(dev) is not None:
            return False
        if int(hive.get("faces", 0) or 0) <= 0:
            return False
        sm = H.s.npcs.index.get(mask_nid)
        if not sm or not sm.get("alive") or sm.get("hcaste") != "mask" or mask_nid not in (hive.get("units") or ()):
            return False
        hive["faces"] = int(hive["faces"]) - 1
        dev["mask"] = mask_nid
        dev["mask_t"] = round(H.now(), 1)
        dev.setdefault("st", {})["grow"] = 0.0
        P.logged(H, dev, "begun", 0, name=unit_name(H, mask_nid))
        H.devices.touch(dev, now=True)
        H.log("A face began to grow in the skin vat of %s." % hive.get("name", "a hive"), hive.get("id"))
        return True

    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        nid = dev.get("mask")
        if dev.get("broken"):
            return self._lost(H, dev, st) if nid or st.get("grow") else False       # (what grew ran out with the glass)
        if spoilt(dev) is not None:
            return self._clears(H, hive, dev, now)
        if not nid:
            if st.get("grow"):
                st["grow"] = 0.0
                return True
            return False
        old = float(st.get("grow", 0.0) or 0.0)
        grow = min(1.0, old + self._pace(hive, dev) * max(0.0, float(dtc)) / (GROW_H * GAME_HOUR))
        st["grow"] = round(grow, 5)
        if grow >= 1.0:
            return self._grown(H, hive, dev, nid) or old < 1.0
        return int(grow * 100) != int(old * 100)

    def _clears(self, H, hive, dev, now):
        """The vat clouded by a spoiled face: its Wright smells it on its round, and after a game day the fluid is clear -
        the Mask that waited is grown another, if one was read out."""
        p = dev["proc"]
        over = now - spoilt(dev) >= SPOIL_S
        if over or wright_round(H, hive, dev, now):
            found(H, hive, dev, "spoil", "hive")
        if not over:
            return False
        for k in ("spoilt_t", "halt_t", "stale"):
            p.pop(k, None)
        P.logged(H, dev, "clear", 0)
        nid = dev.pop("mask", None)
        dev.pop("mask_t", None)
        if nid:
            self.start(H, hive, dev, nid)               # (none read out, or it is gone: the vat stands idle)
        return True

    def _lost(self, H, dev, st):
        if dev.get("mask"):
            P.logged(H, dev, "lost", 1)
        for k in ("mask", "mask_t"):
            dev.pop(k, None)
        for k in ("spoilt_t", "halt_t", "stale"):
            (dev.get("proc") or {}).pop(k, None)
        st["grow"] = 0.0
        return True

    def _grown(self, H, hive, dev, nid):
        """A face is grown: its Mask puts it on - in a factory hive one out of the world by the background's queue (its
        record read and written once), the face lying ready in the vat until then.  True when it is on."""
        if ECO.is_v2(hive) and nid not in H.s.npcs.active:
            from . import background as BG
            BG.io(H, hive, ("skinvat", dev["id"]), self._put_on, H, hive, dev, nid, loads=1, writes=1)
            return False
        self._put_on(H, hive, dev, nid)
        return True

    def _put_on(self, H, hive, dev, nid):
        """The grown face on the Mask it was grown for.  Returns the (loads, writes) it took."""
        st = dev.setdefault("st", {})
        if dev.get("mask") != nid or f_(st.get("grow")) < 1.0:
            return 0, 0                                   # (spoilt, or broken with the vat, since it was queued)
        world = nid in H.s.npcs.active
        ok = False
        try:
            ok = self.finish(H, hive, dev, H.now())
        except Exception:
            errors.report("the skin vat: a face grown", who=nid)
        dev.pop("mask", None)
        dev.pop("mask_t", None)
        st["grow"] = 0.0
        if ok:
            p = dev.setdefault("proc", {})
            p["n"] = int(f_(p.get("n"))) + 1
        P.logged(H, dev, "grown" if ok else "lost", 0 if ok else 1, name=unit_name(H, nid))
        H.devices.touch(dev)
        return (0, 0) if world else (1, 1 if ok else 0)

    def finish(self, H, hive, dev, now):
        """The face is grown: the Mask wears it - a new name and face among the people of the nearest town."""
        mgr = H.s.npcs
        nid = dev.get("mask")
        sm = mgr.index.get(nid)
        if not nid or not sm or not sm.get("alive"):
            return False                                  # (it died while its face grew: the face is wasted)
        t = nearest_town(H, hive) or {}
        culture = t.get("culture") or "hearth"
        rng = random.Random(hash64(hive.get("seed", 0), "skinvat", nid, int(now)))
        n = mgr.active.get(nid)
        d = n.d if n is not None else mgr.load_record(nid)
        if d is None:
            return False
        U.remask(rng, d, culture, H.s.seed, now)
        h = d.setdefault("hollow", {})
        h["form"] = "mask"
        h.setdefault("mask", {})["integrity"] = 1.0
        d["app_v"] = int(d.get("app_v", 0) or 0) + 1
        sm["name"], sm["first"] = d.get("name"), d.get("first")
        if n is not None:
            H.s.app.broadcast({"t": "npc_look", "id": nid, "app": n.appearance()})
        else:
            mgr._write(d)
        H.s.app.broadcast({"t": "fx", "kind": "hollow_mask", "id": nid})
        H.log("A Mask of %s wears a new face: %s." % (hive.get("name", "a hive"), d.get("name")), hive.get("id"))
        return True


# ====================================================================== the rest niches
def fouled(dev):
    """Is the niche fouled (stopped by a hand: nothing mends in it until it is cleaned)?"""
    return (dev.get("st") or {}).get("on") is False or bool((dev.get("proc") or {}).get("stopped"))


@register
class Rest(_Rest):

    # -- the panel (CONTROLS 4.4.13) ----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.readout("mend", "Mending", rows=[("who", "In it", "fn:who"), ("ichor", "It drinks", "fn:ichor")])],
        tabs={"machine": [
            W.readout("how", "The one that mends", rows=[("whole", "How whole it is", "fn:whole"), ("pace", "How it mends", "fn:pace"),
                                                          ("left", "Whole again in", "fn:left"), ("n", "Mended here so far", "fn:n")]),
            W.spark("whole_s", "Its body, closing", src="fn:whole_n", lo=0, hi=1, every=2.0),
            W.flow("way", "What closes its wounds",
                   nodes=[{"id": "stock", "label": "the ichor to spare", "x": 0.08, "y": 0.5}, {"id": "ribs", "label": "the niche's ribs", "x": 0.5, "y": 0.3},
                          {"id": "unit", "label": "what stands in it", "x": 0.92, "y": 0.5}],
                   edges=[{"id": "e1", "a": "stock", "b": "ribs", "res": "ichor"}, {"id": "e2", "a": "ribs", "b": "unit", "res": "ichor"}], src="fn:way"),
            W.list("hurt", "The hive's hurt", cols=[("who", "Who"), ("how", "How whole"), ("where", "Where")], src="fn:hurt", max=8)]},
        verbs=[
            P.Verb("foul", "sabotage", label="Foul the niche", effect="stop", alarm=P.Alarm(found=0.03, why="sabotage"),
                   when=lambda c: "It is fouled." if c.v["foul"] else None, tip="Nothing mends in it until a Drone has cleaned it.")],
        overload=True,
        cos=[P.Cos("glow", "color", "Niche glow", HOLLOW_GREEN)],
        presets={"Hive": {"glow": HOLLOW_GREEN}, "Low ember": {"glow": "#ff9a5a"}},
        logs={"in": "{name} stood in to mend", "foul": "The niche was fouled", "clean": "The niche was cleaned"},
        states={"fouled": ("fouled", 2), "mends": ("mending one of the hive", 0)},
        hive_verbs=("restart",))

    def _in(self, dev, now):
        """Who stands in it to mend now: their id, or None (its own record lapses a few breaths after they step out)."""
        w = (dev.get("proc") or {}).get("who")
        return w[0] if isinstance(w, list) and len(w) == 2 and f_(w[1]) > now else None

    def lamp(self, H, hive, dev):
        if dev.get("broken") or dev.get("fault"):
            return None
        return "fouled" if fouled(dev) else "mends" if self._in(dev, H.now()) else None

    def vals(self, H, hive, dev, slot, n, sm):
        now, foul = H.now(), fouled(dev)
        nid = self._in(dev, now)
        u = H.s.npcs.active.get(nid) if nid else None
        fast, ml = self._fed(H, hive, nid, now)
        out = {"foul": foul, "who": unit_name(H, nid) if nid else "nobody", "whole": None, "whole_n": None, "left": None, "pace": None,
               "ichor": "nothing" if not nid or foul else "%d ml of ichor an hour" % ml if ml else "nothing: the hive has no ichor to spare",
               "n": int(f_((dev.get("proc") or {}).get("n"))), "hurt": [],
               "way": {"e": {"e1": 1.0 if nid and ml and not foul else 0.0, "e2": round(min(1.0, fast / 1.6), 2) if nid and not foul else 0.0},
                       "n": {"ribs": 3 if foul else 0, "unit": 1 if nid else 0}}}
        if u is not None:
            k = clamp(u.body.health())
            worst = max([1.0 - p["hp"] / p["max"] for _, p in body_parts(u.body) if p.get("max")] or [0.0])
            out["whole"], out["whole_n"] = "%d %%" % round(100.0 * k), round(k, 3)
            out["pace"] = "not at all: the niche is fouled" if foul else "fast, on the hive's ichor" if fast >= 1.3 else "slowly" if fast < 0.8 else "at its own pace"
            out["left"] = None if foul else "it is all but whole" if worst < 0.01 else T.held_words(worst / MEND_H / max(0.1, fast) * GAME_HOUR)
        for m in hive.get("units") or ():
            a = H.s.npcs.active.get(m)
            if a is not None and a.alive and m != nid:
                k = clamp(a.body.health())
                if k < WHOLE:
                    out["hurt"].append({"who": unit_name(H, m), "how": "%d %%" % round(100.0 * k),
                                        "where": "in the hive" if H.inside(hive, a.pos) else "beyond its walls", "k": k})
        out["hurt"].sort(key=lambda r: r["k"])
        for r in out["hurt"]:
            r.pop("k")
        return out

    def _fed(self, H, hive, nid, now):
        """How fast the one in it mends (1: the niche's own pace), and the ichor it drinks (ml a game hour) - the Cantor's
        word in a factory hive (cantor.mend_rate, which draws nothing); a v1 hive's niche needs none."""
        if not nid or not ECO.is_v2(hive):
            return 1.0, 0
        from . import cantor as CT
        a = H.s.npcs.active.get(nid)
        unit = dict(H.s.npcs.index.get(nid) or {})
        if a is not None:
            unit["hollow"] = a.d.get("hollow")
        blighted = CT._blighted(unit, now)
        return f_(CT.mend_rate(hive, unit, now), 1.0), (int(CT.MEND_ICHOR) * (2 if blighted else 1) if CT._ichor_surplus(hive) > 1e-9 else 0)

    # -- the player's hand, and the hive's ----------------------------------------------------------------------------
    def do_foul(self, H, hive, dev, slot, arg, by, conn):
        p = dev.setdefault("proc", {})
        p["halt_t"] = round(H.now(), 1)
        p.pop("clean", None)
        P.logged(H, dev, "foul", 2)
        return None

    def restart(self, H, hive, dev, by=None, push=True):
        """A fouled niche cleaned by a Drone or a Wright of the hive - never by the player (devices.hive_hand).  True when
        it was."""
        try:
            if (dev or {}).get("kind") != "rest" or not hive_hand(H, hive, by) or dev.get("broken") or not fouled(dev):
                return False
            found(H, hive, dev, "foul", by)
            ECO.resume(dev, by, hive)
            for k in ("halt_t", "clean"):
                (dev.get("proc") or {}).pop(k, None)
            P.logged(H, dev, "clean", 0)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a rest niche: cleaned", who=(dev or {}).get("id"))
            return False

    def work(self, H, hive, dev, dtc, now):
        p = dev.get("proc") or {}
        changed = False
        if p.get("who") and not self._in(dev, now):
            p.pop("who", None)
            changed = True
        if fouled(dev) and wright_round(H, hive, dev, now, WRIGHT_S, CLEANERS):
            changed = self.restart(H, hive, dev, "hive", push=False) or changed      # nobody watching: a Drone cleans it
        return changed

    def rest(self, H, n, dtc):
        """One of the Hollow standing at a rest niche of its hive mends over dtc clock seconds (its parts' hit points,
        its bleeding, its blood).  Returns how much was mended (0: nothing, or not at a niche; FOULED: it stands at a
        fouled one, where nothing mends)."""
        try:
            return self._rest(H, n, dtc)
        except Exception:
            errors.report("a rest niche", who=getattr(n, "id", None))
            return 0.0

    def _rest(self, H, n, dtc):
        if n is None or not is_hollow(n) or not n.alive:
            return 0.0
        hive = H.hive_of(n)
        dev = self._niche(H, hive, n) if hive is not None else None
        if dev is None:
            return 0.0
        dtc = max(0.0, float(dtc))
        if fouled(dev):
            return self._foul_rest(H, hive, dev, n, dtc)
        self._stands_in(H, dev, n, dtc)
        h = dtc / GAME_HOUR
        b = n.body
        mended = 0.0
        for _, p in body_parts(b):
            if p["hp"] < p["max"]:
                add = min(p["max"] - p["hp"], p["max"] * MEND_H * h)
                p["hp"] += add
                mended += add
            if p.get("bleed", 0.0) > 0:
                p["bleed"] = max(0.0, p["bleed"] * max(0.0, 1.0 - 4.0 * h) - 0.05 * dtc)
        if b.blood < b.blood_max:
            add = min(b.blood_max - b.blood, b.blood_max * BLOOD_H * h)
            b.blood += add
            mended += add / 100.0
        return round(mended, 3)

    def _foul_rest(self, H, hive, dev, n, dtc):
        """It has come to mend and the niche is foul: the hive knows of it now.  A Drone or a Wright sets to and cleans it
        (CLEAN_S), then mends; any other stands in the dark of it for nothing."""
        found(H, hive, dev, "foul", n.id)
        if (n.d.get("hollow") or {}).get("caste") in CLEANERS:
            p = dev.setdefault("proc", {})
            p["clean"] = round(f_(p.get("clean")) + dtc, 1)
            if p["clean"] >= CLEAN_S:
                self.restart(H, hive, dev, n.id)
        return FOULED

    def _stands_in(self, H, dev, n, dtc):
        """Who stands in it now, on its own record (never st.who or dev["who"], which the ledger would draw ichor for: the
        Cantor draws it as it mends)."""
        now = H.now()
        p = dev.setdefault("proc", {})
        if self._in(dev, now) != n.id:
            p["n"] = int(f_(p.get("n"))) + 1
            P.logged(H, dev, "in", 0, name=unit_name(H, n.id))
            H.devices.touch(dev)
        p["who"] = [n.id, round(now + 3.0 * dtc + 4.0, 1)]

    def _niche(self, H, hive, n):
        for dev in H.devices.devices_of(hive, "rest"):
            for c in (dev.get("a"), dev.get("stand")):
                if c and not dev.get("broken") and math.hypot(n.pos[0] - (c[0] + 0.5), n.pos[2] - (c[2] + 0.5)) <= NICHE_R \
                        and abs(n.pos[1] - c[1]) <= 2.5:
                    return dev
        return None


# ====================================================================== the Cantor's dais
# what the hive's stocks, lines and studies are, said plainly (the Cantor's needs: economy.needs, alloc.need_vector)
RES = {
    "power": "power", "torque": "turning force", "charge": "a full charge", "light": "light", "lumen": "lumen cells",
    "haem": "blood", "clotsilk": "clot-silk", "ichor": "ichor", "serum": "serum", "bloom": "bloom",
    "silk": "neural silk", "plates": "chitin plate", "tools": "tools", "gems": "gems", "geodes": "geodes", "crowns": "crowns",
    "towndust": "town dust", "designs": "designs", "food": "food", "money": "coin", "hoard": "its hoard", "faces": "faces",
    "water": "water", "gel": "gel", "salt": "salt", "resin": "hush resin", "medicine": "medicine",
    "heat": "warmth", "calm": "quiet", "nerve": "nerve", "sap": "sap", "pneuma": "breath", "rhythm": "a steady rhythm",
    "flow": "the heart's flow", "brine": "brine", "temper": "temper", "mainspring": "wound springs", "reach": "a longer reach",
    "reflex": "how bodies flinch", "anatomy": "how bodies are made", "mimic": "faces that move", "lexicon": "the towns' speech",
    "reckon": "its reckoning", "hands": "what hands can make", "gel_q": "a better gel", "ledger": "the measure of its herd",
}
FAMILIES = (("b_power", "Power", ("power", "torque", "charge", "light", "lumen", "mainspring")),
            ("b_blood", "Blood", ("haem", "clotsilk", "ichor", "serum", "bloom")),
            ("b_goods", "Goods", ("silk", "plates", "tools", "gems", "geodes", "crowns", "towndust", "designs", "food", "faces")),
            ("b_care", "Care", ("water", "gel", "salt", "resin", "medicine", "brine")),
            ("b_heat", "Warmth", ("heat",)),
            ("b_calm", "Quiet", ("calm", "nerve", "sap", "pneuma", "rhythm", "flow", "temper")),
            ("b_know", "Knowing", ("reach", "reflex", "anatomy", "mimic", "lexicon", "reckon", "hands", "gel_q", "ledger")))
DECKS = ("The Surface", "The Fold", "The Sanguine Works", "The Engine Deck")      # a factory hive's levels
DECKS_V1 = ("The surface", "The halls below")
WILL = {"harvest": "harvest: blood, stone and silk before all", "labor": "labour: every bench and wheel with hands at it",
        "archive": "archive: faces, voices and places kept", "transport": "transport: the store full, and moving",
        "choir": "choir: the organ breathing, the cradles full"}
WHY = {
    "drained": "she is drained", "leached": "her bones are leached", "voiceless": "her voice is gone", "spent": "she is spent",
    "rested": "she is rested", "read": "she has been read", "heard": "she has been heard", "voice kept": "her voice is kept",
    "needed": "a place stands empty", "staff": "the wheel must turn", "failing": "her body is failing", "eased": "a machine let her be",
    "gallery": "to be shown", "ufo": "newly landed", "intake": "newly taken in", "to work": "her watch begins", "to sleep": "her watch ends",
    "heart": "the heart stands empty", "handover": "the heart changes hands", "prep": "to be made calm first", "frantic": "she is frantic",
    "grade": "to be measured", "pair": "to be paired", "dark": "her deck has gone dark", "bound": "her hours are over",
    "move": "it has decided", "after": "what it meant her for", "done": "its work with her is done",
}


def why_words(why):
    """An order's reason, said plainly."""
    why = str(why or "")
    head, _, kind = why.partition(":")
    k = KINDS.get(kind) if kind else None
    if head in ("need", "reassign") and kind:
        return ("a place stands empty: %s" % (k.label if k is not None else kind))[:80]
    return WHY.get(head) or (why.replace("_", " ")[:80] if why else "it has decided")


def smeared(dev, now):
    """Is the ring smeared (a hand's work within the last game hour)?"""
    t = f_((dev.get("proc") or {}).get("smear_t"), None)
    return t is not None and now - t < SMEAR_S


def _res_words(key):
    res, _, deck = str(key).partition(":")
    return RES.get(res, res) + (" on deck %s" % deck if deck else "")


@register
class Nexus(_Nexus):

    # -- the panel (CONTROLS 4.4.14) ----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.readout("will", "Its will", rows=[("wants", "It wants", "fn:wants"), ("sends", "It has just willed", "fn:sends")])],
        tabs={
            "machine": [
                W.bars("needs", "Needs", items=[(k, label, "fn:" + k) for k, label, _ in FAMILIES], tip="What the hive lacks, line by line and stock by stock: 0 it has enough, 1 it has none."),
                W.list("lacks", "What it lacks most", cols=[("res", "What"), ("how", "How badly")], src="fn:lacks", max=6),
                W.list("alloc", "Planned moves", cols=[("who", "Who"), ("to", "Where to"), ("why", "Why"), ("when", "When")], src="fn:alloc", max=12),
                W.readout("mind", "How it is minded", rows=[("doctrine", "Its doctrine", "fn:doctrine"), ("short", "Wants hands at", "fn:short"),
                                                            ("watch", "The watch changes in", "fn:watch"), ("out", "Out on its word", "fn:out")])],
            "hive": [
                W.list("orders", "Orders", cols=[("who", "Who"), ("to", "Where to"), ("ago", "Sent"), ("by", "Carried by")], src="fn:orders", max=SENT_MAX),
                W.list("decks", "Its decks", cols=[("deck", "Deck"), ("power", "Power"), ("held", "Places held")], src="fn:decks", max=4)]},
        verbs=[
            P.Verb("smear", "sabotage", label="Smear the glyph ring", effect="stale:alloc",
                   alarm=P.Alarm(found=0.05, why="noise", noise=("scrape", 0.2)),
                   when=lambda c: "It is smeared." if c.v["smear"] else None,
                   tip="Its next orders to put anyone to work are lost. Orders that take her to rest still stand.")],
        cos=[P.Cos("ring", "color", "Ring hue", HOLLOW_GREEN)],
        presets={"Hive": {"ring": HOLLOW_GREEN}, "Cold star": {"ring": "#9fc8ff"}},
        logs={"speaks": "The Cantor spoke for the hive", "smear": "The ring was smeared: orders lost, {n}", "redrawn": "The ring was drawn anew"},
        states={"speaks": ("it speaks for the hive", 1), "smeared": ("its ring is smeared", 2), "listens": ("it listens", 0)})

    def lamp(self, H, hive, dev):
        if dev.get("broken") or dev.get("fault"):
            return None
        return "smeared" if smeared(dev, H.now()) else "speaks" if f_((dev.get("st") or {}).get("glyphs")) > 0.0 else "listens"

    _cache = (None, -1e9, {})                            # (hive id, clock s, its needs): one reading for every eye on it

    def _needs(self, H, hive, now):
        """The hive's needs {resource: 0..1}: the ledger's own vector in a factory hive (economy.needs - None before its
        carriers' first round, whose record that call would start: a panel only reads); in a v1 hive what its few counters
        say."""
        hid, t, v = self._cache
        if hid == hive.get("id") and 0.0 <= now - t < NEEDS_S:
            return v
        if ECO.is_v2(hive):
            if not isinstance(hive["eco"].get("logi"), dict):
                return None
            v = {k: f_(x) for k, x in ECO.needs(H, hive).items()}
        else:
            v = {"power": clamp((0.95 - f_(hive.get("power"), 1.0)) / 0.95), "lumen": clamp((8.0 - f_(hive.get("lumen"))) / 8.0),
                 "reach": clamp((0.7 - f_(hive.get("reach"), 0.5)) / 0.7), "faces": 0.0 if f_(hive.get("faces")) > 0 else 0.3}
        self._cache = (hive.get("id"), now, v)
        return v

    def vals(self, H, hive, dev, slot, n, sm):
        now, idx = H.now(), H.s.npcs.index
        need = self._needs(H, hive, now)
        counted, need = need is not None, need or {}
        top = sorted((e for e in need.items() if e[1] >= 0.02), key=lambda e: (-e[1], e[0]))
        out = {"smear": smeared(dev, now), "lacks": [{"res": _res_words(k), "how": self._how(x)} for k, x in top[:6]],
               "wants": "%s, %s" % (_res_words(top[0][0]), self._how(top[0][1])) if top else
               "nothing: every store is full" if counted else "its stores are not counted yet",
               "doctrine": WILL.get(hive.get("doctrine"), "its own"), "alloc": self._planned(H, hive, now), "decks": [], "short": None,
               "watch": "it keeps no watches", "out": None}
        for k, _, fam in FAMILIES:
            xs = [x for r, x in need.items() if r.partition(":")[0] in fam]
            out[k] = round(max(xs), 3) if xs else None
        sent = self._sent(H, hive, dev)
        out["orders"] = [{"who": P.first_name(idx.get(r[0]) or "someone"), "to": self._where(H, r[1]), "ago": T.held_words(max(0.0, now - r[2])),
                          "by": self._carrier(H, hive, r[0], now)} for r in sent]
        out["sends"] = "nothing yet" if not sent else ("%s to %s" % (out["orders"][0]["who"], out["orders"][0]["to"]))[:80]
        ms = [m for m in hive.get("missions") or () if isinstance(m, dict)]
        out["out"] = "nobody" if not ms else _things(len(ms), "errand", "errands")
        self._decks(H, hive, now, out)
        return out

    @staticmethod
    def _cs(hive):
        """The Cantor's own record in a factory hive, as it stands (nothing decided yet: {})."""
        cs = hive["eco"].get("cantor") if ECO.is_v2(hive) else None
        return cs if isinstance(cs, dict) else {}

    @staticmethod
    def _how(x):
        return "desperately" if x >= 0.85 else "badly" if x >= 0.6 else "soon" if x >= 0.3 else "a little"

    def _where(self, H, to):
        """A destination, said plainly: a device's own name, a pen, the Maw, a stand."""
        to = str(to or "")
        _, d = H.devices.get(to)
        if d is not None:
            k = KINDS.get(d["kind"])
            return k.label if k is not None else d["kind"]
        k = KINDS.get(to)                                # (the Maw by its name; the Cantor's record of its moves names the kind)
        return k.label if k is not None else "the gallery" if to.startswith("stand:") else "a ship" if to.startswith("ship:") \
            else "a pen" if to == "pen" else "somewhere in the hive"

    def _planned(self, H, hive, now):
        """The moves it means to make: the orders no Keeper has carried out yet, and a factory's moves under way."""
        idx, rows = H.s.npcs.index, []
        for o in hive.get("orders") or ():
            if isinstance(o, dict) and o.get("id") in idx:
                has = o.get("by") and now - f_(o.get("bt"), -1e9) < CARRIED_S
                rows.append((0.0, o["id"], o.get("to"), o.get("why"), "a Keeper has her in hand" if has else "when a Keeper comes"))
        for m in hive.get("moves") or ():
            if isinstance(m, dict) and m.get("id") in idx:
                eta = f_(m.get("eta"), now)
                rows.append((1.0 + max(0.0, eta - now), m["id"], m.get("to"), m.get("why"), "in " + T.held_words(max(0.0, eta - now))))
        rows.sort(key=lambda r: r[0])
        return [{"who": P.first_name(idx[r[1]]), "to": self._where(H, r[2]), "why": why_words(r[3]), "when": r[4]} for r in rows[:12]]

    def _carrier(self, H, hive, nid, now):
        for o in hive.get("orders") or ():
            if isinstance(o, dict) and o.get("id") == nid:
                return unit_name(H, o["by"]) if o.get("by") and now - f_(o.get("bt"), -1e9) < CARRIED_S else "nobody yet"
        for m in hive.get("moves") or ():
            if isinstance(m, dict) and m.get("id") == nid:
                return "on her way"
        return "carried out"

    def _sent(self, H, hive, dev):
        """The orders sent last, the newest first: [(who, where to, clock s)] - what the dais remembers of the orders, and in
        a factory hive the Cantor's own record of where it moved whom."""
        rows = {}
        for r in (dev.get("proc") or {}).get("sent") or ():
            if isinstance(r, list) and len(r) == 3:
                rows[r[0]] = (r[0], r[1], f_(r[2]))
        for nid, r in (self._cs(hive).get("mv") or {}).items():
            if isinstance(r, (list, tuple)) and len(r) >= 2 and (nid not in rows or f_(r[0]) > rows[nid][2] + 1.0):
                rows[nid] = (nid, r[1], f_(r[0]))
        return sorted(rows.values(), key=lambda r: -r[2])[:SENT_MAX]

    def _decks(self, H, hive, now, out):
        """Its decks: the power on each, the places held; what stands short of hands; when the watch changes."""
        decks, short = {}, {}
        for d in (hive.get("devices") or {}).values():
            k = KINDS.get(d.get("kind"))
            if k is None or not getattr(k, "holds", True) or not d.get("occ"):
                continue
            row = decks.setdefault(int(f_(d.get("deck"), None) if d.get("deck") is not None else H.deck_of(hive, d["a"])), [0, 0, d])
            free = sum(1 for o in d["occ"] if not o)
            row[0] += len(d["occ"]) - free
            row[1] += len(d["occ"])
            if free:
                short[d["kind"]] = short.get(d["kind"], 0) + free
        v2 = ECO.is_v2(hive)
        names = DECKS if hive.get("gen") == 2 else DECKS_V1
        for i in sorted(decks):
            held, places, d = decks[i]
            out["decks"].append({"deck": names[max(0, min(len(names) - 1, i))], "held": "%d of %d" % (held, places),
                                 "power": T.POWER.get(P.band_at(hive, d), ("-", 0))[0].split()[-1]})
        want = [k for k in KS.doctrine_wants(hive.get("doctrine"), 2 if v2 else 1) or () if k in short]
        if v2:
            view = self._cs(hive).get("view")            # (what its last decision found)
            view = view if isinstance(view, dict) else {}
            want = [k for d in (view.get("decks") or {}).values() if isinstance(d, dict) for k in d.get("short") or ()] or want
            t = f_((view.get("shift") or {}).get("next_t"), None)
            if t is not None:
                out["watch"] = T.held_words(max(0.0, t - now))
        names = []
        for k in want:
            label = KINDS[k].label if k in KINDS else None
            if label and label not in names:
                names.append(label)
        out["short"] = ", ".join(names[:3])[:80] if names else "nothing: its places are full"

    # -- the player's hand --------------------------------------------------------------------------------------------
    def do_smear(self, H, hive, dev, slot, arg, by, conn):
        """The next allocation lost: the orders to work no Keeper carries yet go with the glyphs (the ledger's part, every
        aptitude blurred for a decision, is the engine's: stale:alloc)."""
        now = H.now()
        orders = [o for o in hive.get("orders") or () if isinstance(o, dict)]
        keep = [o for o in orders if not self._to_work(H, o, now)]
        if len(keep) != len(orders):
            hive["orders"] = keep
        p = dev.setdefault("proc", {})
        p["smear_t"] = round(now, 1)
        st = dev.setdefault("st", {})
        if f_(st.get("glyphs")) > SMEARED:
            st["glyphs"] = SMEARED
        P.logged(H, dev, "smear", 2, n=len(orders) - len(keep))
        return None

    @staticmethod
    def _to_work(H, o, now):
        """An order that would put somebody to work, with no Keeper on it yet: the smear loses it.  An order for somebody
        whose body asks for it, or to a place that rests, mends or stores her, is never lost."""
        if o.get("by") and now - f_(o.get("bt"), -1e9) < CARRIED_S or f_(o.get("prio")) >= 3.0:
            return False
        if str(o.get("why") or "").partition(":")[0] in ("failing", "eased", "drained", "leached", "voiceless", "spent", "to sleep", "dark", "bound",
                                                         "done", "frantic"):
            return False
        _, d = H.devices.get(str(o.get("to") or ""))
        if d is None:
            return False                                 # (a pen, the Maw, a stand: no work)
        sp = KS.SPECS.get(d["kind"]) or {}
        return not (sp.get("recovery") or sp.get("care") or d["kind"] in KS.store_kinds(1) or d["kind"] in KS.store_kinds(2))

    # -- the procedure ------------------------------------------------------------------------------------------------
    def st0(self, dev):
        return {"glyphs": 0.0}

    def work(self, H, hive, dev, dtc, now):
        p = dev.setdefault("proc", {})
        self._remember(hive, p)
        eco = hive.get("eco") if ECO.is_v2(hive) else None
        if eco is not None and eco.get("stale_alloc"):
            # (the decision after the smear went out on blurred readings: the next reads her true again)
            if p.get("lost_t") is None:
                p["lost_t"] = round(f_(p.get("smear_t"), now), 1)
            if f_((eco.get("cantor") or {}).get("t"), -1e9) > f_(p.get("lost_t")):
                eco.pop("stale_alloc", None)
                p.pop("lost_t", None)
        if p.get("smear_t") is None or smeared(dev, now):
            return False
        for k in ("smear_t", "stale"):
            p.pop(k, None)
        found(H, hive, dev, "smear", "hive")             # (the Cantor draws its ring anew, and knows why it had to)
        P.logged(H, dev, "redrawn", 0)
        return True

    @staticmethod
    def _remember(hive, p):
        """The orders sent since the last beat, kept a while (SENT_MAX): the panel's "Orders"."""
        orders = hive.get("orders")
        if not orders:
            return
        sent = p.get("sent")
        if not isinstance(sent, list):
            sent = []
        have = {(r[0], r[1]) for r in sent if isinstance(r, list) and len(r) == 3}
        new = [[o["id"], str(o.get("to")), round(f_(o.get("t")), 1)] for o in orders
               if isinstance(o, dict) and isinstance(o.get("id"), str) and (o["id"], str(o.get("to"))) not in have]
        if new:
            ids = {r[0] for r in new}
            p["sent"] = ([r for r in sent if isinstance(r, list) and len(r) == 3 and r[0] not in ids] + new)[-SENT_MAX:]

    def speak(self, H, hive, dev, on):
        """The Cantor at its dais: the ring of glyphs lights while it speaks for the hive (and dims when it stops)."""
        try:
            return self._speak(H, hive, dev, on)
        except Exception:
            errors.report("the Cantor's dais", who=(dev or {}).get("id"))
            return False

    def _speak(self, H, hive, dev, on):
        if dev is None:
            return False
        st = dev.setdefault("st", {})
        blurred = smeared(dev, H.now())
        g = 0.0 if not on else SMEARED if blurred else 1.0
        if on and blurred:
            found(H, hive, dev, "smear", hive.get("cantor"))      # (it stands before its own ring: it sees)
        if st.get("glyphs") == g:
            return False
        if on:
            P.logged(H, dev, "speaks", 0)
        st["glyphs"] = g
        H.devices.touch(dev, now=True)
        return True


# ====================================================================== shorthands for alien_mind
def start(H, hive, dev, mask_nid):
    k = KINDS.get("skinvat")
    return k.start(H, hive, dev, mask_nid) if isinstance(k, SkinVat) else False


def rest(H, n, dtc):
    k = KINDS.get("rest")
    return k.rest(H, n, dtc) if isinstance(k, Rest) else 0.0


def speak(H, hive, dev, on):
    k = KINDS.get("nexus")
    return k.speak(H, hive, dev, on) if isinstance(k, Nexus) else False
