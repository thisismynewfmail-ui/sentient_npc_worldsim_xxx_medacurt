"""The Mimic Glass (docs/hollow-kinds/mimic.md; economy_minds.md R1-R8, controls.md 4.1.9, layout.md 4.3): a tall oval of
dark glass in the Atelier of Faces.  A woman sits before it with her forearms cuffed along the rests; behind it a Mask in
its human face talks with her in her own town's words.  A veil of filaments hangs a hand's breadth from her face and
touches nothing: it records how a living face moves, and the drum over the glass winds the record into a reel.  The Masks
wear the reels: how well the hive's faces pass in a town is `eco["study"]["mimic"]`, and each reel mends (or, spoiled,
ruins) the manner of the one Mask it was wound for.

What she can do about it: hold her face blank (less to record: ah["blank"]), or give it the wrong faces on purpose
(ah["spoil"]: a frown for a joke, a smile for bad news).  A Mask that learns a spoiled reel slips in the street.

The process is linear in the clock and lives in the device (work): dev["st"]["rec"] the reel of this session 0..1,
dev["proc"] = {ran: the share of a session it has read her, bad: how much of that was false, mask: whom it is wound for, who / town: whose face, reel: the finished one}.
Nothing here touches her body: a session costs her two hours, and what her face gave away.
"""
import math

from ..core import errors
from ..core.rng import clamp
from . import background as BG
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import _c, from_spec
from .dev_cradle import f_, has_caste, shown, unseen
from .devices import DIRS, Kind, hive_hand, register, yaw_of
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

GH, DAY = PM.GAME_HOUR, KS.GAME_DAY
SEAT_Y, SEAT_Z = 0.66, 0.14  # her seat over the anchor's floor (its stool is 0.625 high), and back from its middle (kind_mimic.js)
SESSION_H = 2.0             # game hours to a full reel (the row's session cap)
BLANK_K = 0.6               # a face held blank takes this much of the gain (the row's `reads`)
BLANK_BG, SPOIL_BG = 0.15, 0.05                    # out of the world: the flags' constants (the row's `bg`)
DIM_K = 0.25                # the booth at its floor: the veil reads this much less in the dark
SPOIL_AT = 0.25             # this share of a reel false: the reel is spoiled
REEL_MIN = 0.3              # a session broken off before this much of a reel leaves nothing worth wearing
TELL = 0.1                  # what one true reel takes off its Mask's tell, or a spoiled (or missing) one adds
MASK_LOW = 0.2              # ... never past the point where the face itself would come away (that is wear's doing)
FADE_DAY = 0.05             # study.mimic fades a game day while nobody sits before a glass
LAG_0, LAG_1 = 0.5, 0.15    # seconds the face in the glass runs behind hers: a new reel, a full one
MIRROR_S, MIRROR_RT = 60.0, 20.0                   # clock and real seconds between two moments she sees it copy her
SEAT_R = 1.6                # a Mask this near the seat behind the glass sits at it
UNSEEN_H = {"collect": 2.0, "uncover": 1.0, "restart": 3.0}      # the row's chores, done with nobody watching
SHOWN = {"rec": 0.05, "cov": 0, "dim": 0.25, "spoil": 0, "mask": 0, "on": 0}


def _name1(H, nid):
    """A given name for the panel and the log ("" for nobody)."""
    if not nid:
        return ""
    return P._txt(str(H.name_of(nid) or "someone").split()[0])


def _sm(H, nid):
    return H.s.npcs.index.get(nid) or {} if nid else {}


def _town_of(H, nid):
    """Her home town's id (the index knows it out of the world too)."""
    sm = _sm(H, nid)
    n = H.s.npcs.active.get(nid) if nid else None
    d = n.d if n is not None else sm
    return d.get("town") or (d.get("taken") or {}).get("town") or (sm.get("taken") or {}).get("town")


def _town_name(H, tid):
    try:
        return P._txt((H.town(tid) or {}).get("name") or "") if tid else ""
    except Exception:
        return ""


# ------------------------------------------------------------------------------------------------ the Masks
def masks(H, hive):
    try:
        return list(H.units_of(hive, "mask") or ())
    except Exception:
        return []


def integrity(H, mid):
    """How whole a Mask's face is, 0..1 (hollow.mask.integrity; out of the world its index mirror)."""
    n = H.s.npcs.active.get(mid)
    if n is not None:
        return clamp(f_(((n.d.get("hollow") or {}).get("mask") or {}).get("integrity"), 1.0))
    return clamp(f_(_sm(H, mid).get("mask_i"), 1.0))


def teach(H, mid, d):
    """A Mask's manner d better (or worse) for a reel: its face's integrity, which is what a townswoman's eye
    (hooks.percept), the picture of it (hooks.appearance), its slips of speech and the Cantor's choice of who goes on a
    lure all read.  Never past MASK_LOW by a reel's doing.  Returns what moved."""
    if not mid or not d:
        return 0.0
    was = integrity(H, mid)
    lo = min(was, MASK_LOW)
    new = round(max(lo, min(1.0, was + d)), 4)
    n = H.s.npcs.active.get(mid)
    if n is not None:
        n.d.setdefault("hollow", {}).setdefault("mask", {})["integrity"] = new
    sm = H.s.npcs.index.get(mid)
    if sm is not None:
        sm["mask_i"] = new
    return new - was


def lures(hive):
    """{unit id: town id} of the Masks out on a lure."""
    return {m.get("unit"): m.get("tid") for m in hive.get("missions") or () if isinstance(m, dict) and m.get("kind") == "lure"}


def seated(H, hive, dev):
    """The Mask sitting behind the glass in person, or None (the castes' `seat` is the Mask's own: here only seen)."""
    c = dev.get("mask_seat")
    if not (isinstance(c, (list, tuple)) and len(c) == 3):
        return None
    for mid in masks(H, hive):
        n = H.s.npcs.active.get(mid)
        if n is not None and abs(n.pos[1] - c[1]) < 1.5 and math.hypot(n.pos[0] - c[0] - 0.5, n.pos[2] - c[2] - 0.5) <= SEAT_R:
            return mid
    return None


def chosen(H, hive, dev, town=None):
    """Whom the next reel is wound for: the Mask at the glass; else the one sent (or going) to her town; else the one
    whose face passes worst - the hive mends its weakest first.  None: a hive without a Mask (the glass then plays
    the last face it learnt, and the reel waits for a wearer)."""
    at = seated(H, hive, dev)
    if at:
        return at
    out = lures(hive)
    ms = masks(H, hive)
    if not ms:
        return None
    return min(ms, key=lambda m: (0 if town and out.get(m) == town else 1, integrity(H, m), str(m)))


@register
@from_spec
class Mimic(Kind):
    kind = "mimic"

    def body_at(self, dev, slot, n=None):
        cx, ay, cz = _c(dev)
        dx, dz = DIRS[int(dev.get("f", 0)) & 3]
        return [cx - dx * SEAT_Z, ay + SEAT_Y, cz - dz * SEAT_Z], yaw_of(dev.get("f", 0))

    # ------------------------------------------------------------------------------------------------ its state
    def st0(self, dev):
        return {"rec": 0.0, "cov": 0, "dim": 0.0, "spoil": 0, "mask": 0, "clue": 0}

    def _proc(self, dev):
        return dev.setdefault("proc", {})

    def _place(self, dev):
        """Her place's own record, for writing (`s.` on the panel): the veil."""
        s = self._proc(dev).setdefault("s", [{}])
        if not s:
            s.append({})
        return s[0]

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self._begin(H, hive, dev, dev["occ"][slot] if slot < len(dev.get("occ") or ()) else getattr(n, "id", None))

    def _begin(self, H, hive, dev, nid):
        """A blank reel on the drum, for her face and for one Mask; the veil comes down."""
        pr = self._proc(dev)
        if f_((dev.get("tray") or {}).get("mimic")) >= 1:
            self._wear(H, hive, dev)                      # (a finished reel nobody fetched: its Mask takes it now)
        town = _town_of(H, nid)
        pr.update(who=nid, t0=round(H.now(), 1), town=town, bad=0.0, ran=0.0, mask=chosen(H, hive, dev, town))
        self._place(dev)["veil"] = False
        dev.setdefault("st", {}).update(rec=0.0, spoil=0)
        P.rekey(H, hive, dev, "drum")                     # (a new reel, a new turn: a drum forced once is shut again)

    def _recording(self, dev, ah=None):
        """The veil reads somebody now: the device runs, the glass is open, the veil is down, and the floor is not
        sparing her (nothing is taken from a woman who is failing)."""
        return (ECO.running(dev) and not (dev.get("st") or {}).get("cov") and not P._place(dev, 0).get("veil")
                and not (ah or {}).get("ease"))

    def _light(self, dev):
        return 1.0 - DIM_K * f_(self._dimmed(dev))

    @staticmethod
    def _dimmed(dev):
        """How far the booth is dimmed: 0 the hive's setting, 1 the dial's floor."""
        return clamp((1.0 - f_(P.dial(dev, "booth", kind="mimic"), 1.0)) / 0.8)

    # ------------------------------------------------------------------------------------------------ the process
    def work(self, H, hive, dev, dtc, now):
        """Whoever sits there, in the world or out of it: the gain in mimicry and the reel, both linear in the clock."""
        st, pr = dev.setdefault("st", {}), self._proc(dev)
        nid = (dev.get("occ") or [None])[0]
        h = max(0.0, dtc) / GH
        if nid:
            if pr.get("who") != nid:                      # (put in out of the world: no on_enter came)
                self._begin(H, hive, dev, nid)
            n = H.s.npcs.active.get(nid)
            end = P.end_of(n, _sm(H, nid))
            over = 0.0
            if end is not None and end < now:             # (her session ends inside this step: two hours, never more)
                over = min(h, (now - end) / GH)
                h -= over
            ah = (n.d.get("ahold") or {}) if n is not None else None
            if h > 0 and self._recording(dev, ah) and ECO.is_v2(hive):
                blank = KS.will(ah, "blank", BLANK_BG)
                spoil = KS.will(ah, "spoil", SPOIL_BG)
                k = (1.0 - BLANK_K * blank) * self._light(dev)
                ECO.learn(hive, "mimic", ECO.made(H, hive, dev, "mimic", h, occ=BG.occ_of(H, dev)) * k)
                r0 = f_(pr.get("rec"), f_(st.get("rec")))
                r1 = min(1.0, r0 + h / SESSION_H * min(1.0, ECO.rate(hive, dev)) * k)
                pr["rec"] = r1
                x = h / SESSION_H                         # (the share of a session it has read her, and of that the lies)
                pr["ran"], pr["bad"] = f_(pr.get("ran")) + x, f_(pr.get("bad")) + x * spoil
                st["rec"] = round(r1, 3)
                false = 1 if r1 > 0.02 and pr["bad"] > SPOIL_AT * pr["ran"] else 0
                if false and not st.get("spoil") and pr.get("told") != nid:
                    pr["told"] = nid
                    self._log(H, dev, "spoiled", 1, name=_name1(H, nid))
                st["spoil"] = false
            if n is None:
                self._fade(hive, dev, over, past=True)    # (out of the world she is let out after this step, not in it)
        else:
            self._fade(hive, dev, h)
        st["dim"] = round(self._dimmed(dev) * 4.0) / 4.0
        at = seated(H, hive, dev)
        st["mask"] = 1 if at else 0
        if at and nid and st["rec"] < 0.1:
            pr["mask"] = at                               # (the Mask that sat down to her is the one that will wear her)
        self._unseen(H, hive, dev, dtc, now)
        return shown(dev, SHOWN)

    def _fade(self, hive, dev, h, past=False):
        """What the Masks learnt goes stale: 0.05 a game day, by the hive's first glass, while no glass has anybody
        (past: this glass's own woman is past her session's end)."""
        if not ECO.is_v2(hive) or h <= 0:
            return
        gl = [d for d in (hive.get("devices") or {}).values() if d.get("kind") == "mimic"]
        if not gl or gl[0] is not dev or any((d.get("occ") or [None])[0] for d in gl if not (past and d is dev)):
            return
        ECO.learn(hive, "mimic", -min(ECO.study(hive, "mimic"), FADE_DAY * h * GH / DAY))

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her mind's side of it (her body gives nothing): it greets her, it copies her, and near the end the drum is
        lifted off and she sees what it is for."""
        ev = []
        if not self._recording(dev, ah) or f_(hive.get("power"), 1.0) <= 0.05:
            return ev
        m = ah.setdefault("mimic", {"s": 0.0, "rt": 0.0, "mt": 0.0})
        m["s"], m["rt"] = round(f_(m.get("s")) + dtc, 1), round(f_(m.get("rt")) + 1.0, 1)
        if not m.get("greet") and m["rt"] >= 6.0:
            m["greet"], m["mt"], m["mr"] = True, m["s"], m["rt"]
            ev.append("greet")
        elif m["s"] - f_(m.get("mt")) >= MIRROR_S and m["rt"] - f_(m.get("mr")) >= MIRROR_RT and f_(ah.get("blank")) < 0.4:
            m["mt"], m["mr"] = m["s"], m["rt"]
            ev.append("mirror")
        if not m.get("reel") and (f_(self._proc(dev).get("rec")) >= 0.8 or m["s"] >= 0.9 * SESSION_H * GH):
            m["reel"] = True
            ev.append("reel")
        return ev

    # ------------------------------------------------------------------------------------------------ the reel
    def _finish(self, H, hive, dev):
        """Her reel comes off the drum (on her way out, whichever way): into the tray, named for its Mask."""
        pr = self._proc(dev)
        st = dev.setdefault("st", {})
        rec = f_(pr.get("rec"))
        if pr.get("who") is None or rec < REEL_MIN or not ECO.is_v2(hive):
            return False
        lex = ECO.study(hive, "lexicon", pr.get("town"))
        mask = pr.get("mask") if pr.get("mask") in masks(H, hive) else chosen(H, hive, dev, pr.get("town"))
        pr["reel"] = {"q": round(rec * (0.7 + 0.3 * lex), 4), "bad": bool(st.get("spoil")), "mask": mask,
                      "face": _name1(H, pr.get("who")), "town": pr.get("town"), "t": round(H.now(), 1)}
        pr["nfaces"] = int(f_(pr.get("nfaces"))) + 1       # (the tally of the glass: how many faces, and whose the last were)
        pr["faces"] = [str(x) for x in pr.get("faces") or ()][-3:] + [pr["reel"]["face"] or "someone"]
        dev.setdefault("tray", {})["mimic"] = 1
        self._log(H, dev, "reel", mask=_name1(H, mask) or "no one yet")
        return True

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        if f_(self._proc(dev).get("rec")) >= 0.8 and not (dev.get("st") or {}).get("spoil"):
            CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        if not self._finish(H, hive, dev):
            dev.setdefault("st", {})["rec"] = 0.0
        self._proc(dev).update(who=None, rec=0.0, bad=0.0, ran=0.0)
        self._proc(dev).pop("told", None)
        self._place(dev)["veil"] = True

    def _wear(self, H, hive, dev):
        """The finished reel worn by its Mask: a true one takes up to TELL off its tell, a spoiled one adds TELL."""
        pr = self._proc(dev)
        reel = pr.pop("reel", None)
        dev.setdefault("tray", {})["mimic"] = 0
        if not (dev.get("occ") or [None])[0]:
            dev.setdefault("st", {}).update(rec=0.0, spoil=0)
        if not isinstance(reel, dict):
            return 0.0
        ms = masks(H, hive)
        mid = reel.get("mask") if reel.get("mask") in ms else chosen(H, hive, dev, reel.get("town"))
        d = teach(H, mid, -TELL if reel.get("bad") else TELL * f_(reel.get("q")))
        if mid:
            worn = [x for x in pr.get("worn") or () if isinstance(x, dict) and x.get("m") != mid][-5:]
            worn.append({"m": mid, "face": reel.get("face"), "bad": bool(reel.get("bad")), "t": round(H.now(), 1)})
            pr["worn"] = worn
            self._log(H, dev, "worn_bad" if reel.get("bad") else "worn", 1 if reel.get("bad") else 0, mask=_name1(H, mid),
                      name=reel.get("face") or "someone")
        return d

    def _lose(self, H, hive, dev, part=1.0):
        """The reel is gone (wiped, or in your pack): its Mask goes out as it is, and worse for the missed rehearsal."""
        pr = self._proc(dev)
        reel = pr.pop("reel", None) or {}
        mid = reel.get("mask") or pr.get("mask")
        dev.setdefault("tray", {})["mimic"] = 0
        teach(H, mid if mid in masks(H, hive) else None, -TELL * clamp(part))
        return mid, reel

    # ------------------------------------------------------------------------------------------- the hive's hands
    def collect(self, H, hive, dev, by=None):
        """The chore: the reel carried across to its Mask."""
        if not hive_hand(H, hive, by) or f_((dev.get("tray") or {}).get("mimic")) < 1:
            return False
        self._wear(H, hive, dev)
        return self._touched(H, dev)

    def carry(self, H, hive, dev, by=None):
        """The row's effect of `collect`: a reel is no goods for the belts (the castes' own collect stores what it is handed),
        it goes straight onto its Mask."""
        return self.collect(H, hive, dev, by)

    def uncover(self, H, hive, dev, by=None):
        """The chore: the shutter drawn back off the glass."""
        st = dev.setdefault("st", {})
        if not hive_hand(H, hive, by) or not st.get("cov") or dev.get("broken"):
            return False
        st["cov"] = 0
        return self._touched(H, dev)

    def restart(self, H, hive, dev, by=None, push=True):
        if not hive_hand(H, hive, by) or dev.get("broken") or ECO.running(dev):
            return False
        ECO.resume(dev, by, hive=hive)
        dev.setdefault("st", {}).pop("on", None)          # (the row publishes no `on`: the framework's own is dev["on"])
        return self._touched(H, dev) if push else True

    def _touched(self, H, dev):
        D = getattr(H, "devices", None)
        if D is not None and hasattr(D, "touch"):
            D.touch(dev, now=True)
        return True

    def _unseen(self, H, hive, dev, dtc, now):
        """The chores done with nobody watching, the row's `unseen_h` after they came up."""
        pr, st = self._proc(dev), dev["st"]
        due = {"collect": f_((dev.get("tray") or {}).get("mimic")) >= 1, "uncover": bool(st.get("cov")),
               "restart": not ECO.running(dev) and not dev.get("broken")}
        t = pr.setdefault("due", {})
        for job, up in due.items():
            if not up:
                t.pop(job, None)
                continue
            t0 = t.setdefault(job, round(now - dtc, 1))
            if now - t0 < UNSEEN_H[job] * GH or not unseen(H, dev):
                continue
            if not (has_caste(H, hive, "wright") or (job != "restart" and has_caste(H, hive, "drone"))):
                continue
            try:
                if getattr(self, job)(H, hive, dev, "hive"):
                    t.pop(job, None)
            except Exception:
                errors.report("a Hollow device: the glass's %s" % job, who=dev.get("id"))

    def _log(self, H, dev, key, tone=0, **kw):
        D = getattr(H, "devices", None)
        if D is not None and hasattr(D, "log"):
            D.log(dev, key, tone, **kw)

    def snap(self, H, dev, slot, n, ah):
        """vl: her veil is up (the browser draws it lifted before the cuffs open)."""
        return {"vl": 1 if P._place(dev, slot).get("veil") else 0}

    # ------------------------------------------------------------------------------------------- her mind (7.2)
    def scores(self, c, d, cm, now):
        """answer: she is spoken to kindly, in her own town's words - the lonely and the outgoing answer; blank: she has
        seen what it is for; spoil: 0.6 resist + 0.4 will + 0.2 intellectual, and the nerve to do it with a straight
        face; watch: the clever study it back."""
        g = lambda k: f_(c.get(k))
        st = c.get("st") or {}
        shut = bool(st.get("cov"))
        lonely = 0.0 if c.get("fel") else 0.1
        return {
            "answer": -1.0 if shut else 0.36 + 0.3 * g("outgoing") + 0.15 * g("cheerful") + 0.15 * g("kind") + lonely
            + 0.12 * f_(st.get("mask")) - 0.3 * g("Ag") - 0.15 * g("stub") + 0.2 * g("S"),
            "blank": 0.0 if shut else 0.66 * d["resist"] + 0.22 * g("selfc") + 0.2 * g("shy") + 0.15 * g("proud") + 0.1 * f_(st.get("rec")),
            "spoil": -1.0 if shut else 0.6 * d["resist"] + 0.4 * g("will") + 0.2 * g("intellectual") - 0.2 * g("F") - 0.02,
            "watch": d["watch"] + 0.15 + (0.3 if shut else 0.0),
            "endure": d["endure"] - 0.05 + (0.2 if shut else 0.0),
        }

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """What being copied does to her: unease that levels off, eased where the glass is covered or the booth dim."""
        st = c.get("st") or {}
        if st.get("cov"):
            n.mind.approach("anxiety", 0.15, 0.02, None, "the glass is shut and nothing is looking at me", None, now)
            return
        n.mind.approach("disgust", 0.28 - 0.1 * f_(st.get("dim")), 0.015, None, "it wears my face half a second after I do", None, now)
        if rt.get("cm") == "spoil" and st.get("spoil"):
            n.mind.approach("pride", 0.35, 0.03, None, "I am teaching it wrong", None, now)

    def body_text(self, n, now):
        """The persona's sentence of what is before her now."""
        ah = n.d.get("ahold") or {}
        s = f_((ah.get("mimic") or {}).get("s"))
        if s < 0.25 * SESSION_H * GH:
            return "The face behind the glass copies yours, half a second late."
        if s < 0.8 * SESSION_H * GH:
            return "The face behind the glass copies yours almost as you make it; your cheeks are tired of being watched."
        return "The face behind the glass smiles when you do, and once it smiled first."

    # ------------------------------------------------------------------------------------------- the panel's hooks
    def emergency(self, H, hive, dev, slot):
        super().emergency(H, hive, dev, slot)
        self._place(dev)["veil"] = True

    def lamp(self, H, hive, dev):
        st = dev.get("st") or {}
        if not ECO.running(dev) or dev.get("broken"):
            return None
        if st.get("cov"):
            return "covered"
        if (dev.get("occ") or [None])[0]:
            return "unveiled" if P._place(dev, 0).get("veil") else "learning"
        return None

    def vals(self, H, hive, dev, slot, n, sm):
        st, pr, now = dev.get("st") or {}, dev.get("proc") or {}, H.now()
        nid = (dev.get("occ") or [None])[0]
        ah = (n.d.get("ahold") or {}) if n is not None else None
        rec, on = f_(st.get("rec")), self._recording(dev, ah) and bool(nid)
        veil = bool(P._place(dev, 0).get("veil"))
        blank = KS.will(ah, "blank", BLANK_BG) if nid else 0.0
        spoil = KS.will(ah, "spoil", SPOIL_BG) if nid else 0.0
        share = clamp(f_(pr.get("bad")) / max(0.02, f_(pr.get("ran")))) if nid else 0.0
        k = (1.0 - BLANK_K * blank) * self._light(dev) if on else 0.0
        rate = min(1.0, ECO.rate(hive, dev)) if on else 0.0
        lag = LAG_0 + (LAG_1 - LAG_0) * rec
        start = f_(pr.get("t0"), now) if nid else now       # (when she sat down: not `taken.t`, when she was caught)
        reel = pr.get("reel") if f_((dev.get("tray") or {}).get("mimic")) >= 1 else None
        reel = reel if isinstance(reel, dict) else None
        out, ms = lures(hive), masks(H, hive)
        town = _town_name(H, pr.get("town")) if nid else ""
        rows = []
        for mid in ms[:6]:
            w = next((x for x in reversed(pr.get("worn") or ()) if x.get("m") == mid), None)
            tid = out.get(mid)
            rows.append({"who": _name1(H, mid), "tell": "%d %%" % round(100.0 * (1.0 - integrity(H, mid))),
                         "face": ("%s%s" % (w.get("face") or "?", ", wrongly" if w.get("bad") else "")) if w else "none yet",
                         "out": "in %s" % (_town_name(H, tid) or "a town") if tid else
                         "at the glass" if st.get("mask") and mid == pr.get("mask") else "at home"})
        lex = ECO.study(hive, "lexicon", pr.get("town")) if nid else 0.0
        done = rec >= 0.999
        return {
            "covered": bool(st.get("cov")), "idle": not nid or not ECO.running(dev) or veil, "on": on, "veil": veil,
            "rec": rec, "spoiled": bool(st.get("spoil")), "blank": blank, "spoil": spoil, "share": share,
            "face": self._face(n, on, blank, spoil, now), "twin": self._face(n, on, blank, spoil, now - lag),
            "lag": "%.2f s" % lag if on else "none", "session": round(clamp((now - start) / (SESSION_H * GH)), 3) if nid else 0.0,
            "gain": round(100.0 * KS.spec("mimic")["makes"]["mimic"] * rate * k, 1),
            "clear": round(rate * k, 2),
            "word": self._word(st, nid, on, blank, spoil, veil, bool((ah or {}).get("ease"))),
            "mask": (_name1(H, pr.get("mask")) or "no one yet") if nid else "nobody", "town": town or "none she names",
            "has_reel": f_((dev.get("tray") or {}).get("mimic")) >= 1,
            "reel_for": (_name1(H, reel.get("mask")) or "no one yet") if reel else "",
            "reel_of": (reel.get("face") or "someone") if reel else "",
            "drum": "reel" if reel or f_((dev.get("tray") or {}).get("mimic")) >= 1 else "winding" if on and not done else "still",
            "marks": [round(clamp(rec * 8.0 - i), 2) for i in range(8)],
            "ahead": {"pts": [[round(i * 0.25, 2), round(min(1.0, rec + i * 0.25 / SESSION_H * rate * k), 3)] for i in range(9)], "now": 0},
            "train": {"e": {"hang": round(k if on else 0.0, 2), "wind": round(rate * k, 2), "wear": 1.0 if reel else 0.0,
                            "go": 1.0 if out else 0.0}, "n": {"glass": 1 if st.get("cov") else 0, "drum": 1 if st.get("spoil") else 0}},
            "masks": rows, "study": ECO.study(hive, "mimic"), "words": lex, "seat": "there" if st.get("mask") else "empty",
            "nmask": len(ms), "nout": len(out), "nfaces": int(f_(pr.get("nfaces"))),
            "faces": P._txt(", ".join(str(x) for x in reversed(pr.get("faces") or ()))) or "none yet"}

    @staticmethod
    def _face(n, on, blank, spoil, t):
        """What the veil reads of her face, brow / eyes / mouth 0..1: her feelings, less what she holds back, and out of
        step where she lies with it."""
        if not on:
            return {"brow": 0.0, "eyes": 0.0, "mouth": 0.0}
        e = n.mind.emotions if n is not None else {}
        g = lambda k: f_(e.get(k))
        a = 0.5 + 0.5 * math.sin(t * 0.9)
        b = 0.5 + 0.5 * math.sin(t * 0.57 + 1.3 + 2.0 * spoil)
        still = 1.0 - 0.85 * blank
        brow = (0.15 + 0.5 * max(g("anger"), g("anxiety"), g("fear")) + 0.2 * a) * still + 0.3 * spoil * b
        eyes = (0.25 + 0.4 * max(g("surprise"), g("sadness"), g("curiosity")) + 0.15 * b) * still + 0.2 * spoil * a
        mouth = (0.2 + 0.3 * max(g("joy"), g("affection"), g("sadness")) + 0.35 * a * b) * still + 0.45 * spoil * (1.0 - a)
        return {"brow": round(clamp(brow), 2), "eyes": round(clamp(eyes), 2), "mouth": round(clamp(mouth), 2)}

    @staticmethod
    def _word(st, nid, on, blank, spoil, veil, eased=False):
        if not nid:
            return "The seat is empty. The glass keeps the last face it learnt."
        if veil:
            return "The veil is up. Nothing records her."
        if st.get("cov"):
            return "The glass is covered. It hears her and sees nothing."
        if eased:
            return "The veil hangs still. It is sparing her."
        if not on:
            return "The glass is dead. She looks at herself in it."
        if spoil >= 0.4:
            return "She frowns at its jokes and smiles at its bad news. It is learning all of it."
        if blank >= 0.4:
            return "She has let her face go empty. The veil hangs still."
        return "It asks after people she knows. The veil moves when she answers."

    # ------------------------------------------------------------------------------------------- the player's verbs
    def do_cover(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["cov"] = 1
        self._log(H, dev, "covered")

    def do_wipe(self, H, hive, dev, slot, arg, by, conn):
        pr, st = self._proc(dev), dev["st"]
        self._lose(H, hive, dev, 1.0 if isinstance(pr.get("reel"), dict) else f_(st.get("rec")))
        pr.update(rec=0.0, bad=0.0, ran=0.0)
        st.update(rec=0.0, spoil=0)

    def do_veil(self, H, hive, dev, slot, arg, by, conn):
        self._place(dev)["veil"] = True

    def do_catch(self, H, hive, dev, slot, arg, by, conn):
        """The timing lock was right: the reel, with the name of the Mask it was wound for on its rim."""
        from ..items import items as I
        reel = self._proc(dev).get("reel") or {}
        who, face = _name1(H, reel.get("mask")), reel.get("face") or "someone"
        it = I.make("mimic_reel", 1, name="Mimic Reel: %s, for %s" % (face, who) if who else "Mimic Reel: %s" % face)
        inv = getattr(H.s.player, "inv", None)
        if inv is None or not P._can_add(inv, [it]):
            return "Your pack is full."
        self._lose(H, hive, dev)
        if not (dev.get("occ") or [None])[0]:
            dev["st"].update(rec=0.0, spoil=0)
        if who:
            return P.Done("The reel comes free. It is %s's face, wound for the Mask called %s." % (face, who), items=[it])
        return P.Done("The reel comes free. It is %s's face. No Mask is named on it." % face, items=[it])

    # ================================================================================================= the table
    controls = P.Controls(
        head=[W.gauge("reel", "Reel", src="st.rec", lo=0, hi=1, dec=2, marks=[(REEL_MIN, "enough to wear", 0)], proj=None,
                      tip="How much of her face this session has wound on the drum. Two game hours fill it.")],
        tabs={
            "held": [
                W.section("faces", "The veil", [
                    W.face("face", "The expression", src="fn:face", scope="slot", tip="Brow, eyes and mouth as the filaments read them."),
                    W.face("twin", "The face in the glass", src="fn:twin", scope="slot", tip="Hers, a moment late. The moment shrinks as the reel fills."),
                    W.readout("lag", "The copy", rows=[("lag", "Behind her by", "fn:lag"), ("mask", "Wound for", "fn:mask"),
                                                       ("town", "It speaks as in", "fn:town")], scope="slot"),
                    W.note("word", "What it sees", src="fn:word", scope="slot")]),
                W.section("hers", "What she does with it", [
                    W.meter("blank", "Her blanking", src="fn:blank", scope="slot", tip="A face held empty: the glass learns more slowly."),
                    W.meter("spoil", "Wrong faces", src="fn:spoil", scope="slot", tip="Faces she makes to mislead it."),
                    W.meter("share", "False on this reel", src="fn:share", scope="slot", marks=[(SPOIL_AT, "the reel is spoiled", 1)])]),
                W.meter("session", "Session", src="fn:session", scope="slot", tip="Two game hours at the most."),
                W.seq("out"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.flow("train", "Where her face goes", src="fn:train",
                       nodes=[{"id": "her", "label": "Her face", "x": 0, "y": 0.5, "kind": "bone"}, {"id": "glass", "label": "Veil and glass", "x": 0.25, "y": 0.5, "kind": "gland"},
                              {"id": "drum", "label": "Drum", "x": 0.5, "y": 0.2, "kind": "bone"}, {"id": "mask", "label": "Mask", "x": 0.75, "y": 0.5, "kind": "bone"},
                              {"id": "town", "label": "A town", "x": 1, "y": 0.8, "kind": "bone"}],
                       edges=[{"id": "hang", "a": "her", "b": "glass", "res": "nerve"}, {"id": "wind", "a": "glass", "b": "drum", "res": "silk"},
                              {"id": "wear", "a": "drum", "b": "mask", "res": "silk"}, {"id": "go", "a": "mask", "b": "town", "res": "calm"}]),
                W.lamp("drum", "Reel drum", {"still": ("Still", 0), "winding": ("Winding", 0), "reel": ("A reel on it", 1)}, src="fn:drum",
                       tip="It dims and brightens as it turns, here and on the drum itself: catch the reel at its dimmest."),
                W.series("marks", "Slates in the rack", n=8, src="fn:marks", tip="One for each turn of the drum. Eight are a full reel."),
                W.curve("ahead", "The reel, from now", src="fn:ahead", xhi=2, yhi=1, xunit="h", marks=[(REEL_MIN, "enough to wear", 0)]),
                W.meter("clear", "How well it reads her", src="fn:clear", tip="Power, the booth's light, and how much she gives."),
                W.spark("wound", "The reel, the last minute", src="st.rec", n=60, every=1.0),
                W.list("masks", "Masks", cols=[("who", "Mask"), ("tell", "Tell"), ("face", "Last learnt"), ("out", "Now")], src="fn:masks",
                       tip="A Mask's tell is what gives it away among people."),
                W.dial("booth"), W.toggle("cover", "Cover the glass", on="Covered", off="Open", src="st.cov")],
            "hive": [
                W.meter("study", "What the Masks have learnt", src="fn:study", tip="It fades a little each day with nobody at the glass."),
                W.meter("words", "Words of her town", src="fn:words", tip="From the Lexicon Well. A Mask with her words gets a truer reel."),
                W.readout("abroad", "The Masks", rows=[("n", "In this hive", "fn:nmask"), ("o", "Out among people", "fn:nout"), ("g", "Learnt in an hour, %", "fn:gain")]),
                W.readout("before", "Those before her", rows=[("n", "Faces taken here", "fn:nfaces"), ("w", "The last of them", "fn:faces")]),
                W.lamp("seat", "The seat behind the glass", {"there": ("A Mask sits there", 1), "empty": ("Empty", 0)}, src="fn:seat")],
            "tamper": [
                W.readout("onit", "The reel on the drum", rows=[("of", "Whose face", "fn:reel_of"), ("for", "Wound for", "fn:reel_for")]),
                W.lock("drum"), W.button("wipe")]},
        dials=[Dial("booth", "Booth light", unit="x", hive=1.0, lim=0.2, step=0.1, dir=-1,
                    tip="A dimmer booth is easier on her, and the veil reads her less well. A Wright's service puts it back.")],
        verbs=[
            Verb("cover", "care", label="Cover the glass", when=lambda c: "It is covered." if c.v["covered"] else
                 "Nobody is held there." if c.empty else None),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look", "breathe")),
            Verb("tap", "care", on="slot", label="Tap on the frame", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            Verb("veil", "release", on="slot", label="Lift the veil", when=lambda c: "The veil is up." if c.v["veil"] else None),
            Verb("free", "release", on="slot", label="Open the cuffs", fx="free", when=lambda c: None if c.v["veil"] else "Lift the veil first."),
            Verb("wipe", "sabotage", label="Wipe the reel", hold=1.0, effect="stale:reel", tab="tamper", alarm=Alarm(found=0.05),
                 when=lambda c: None if c.v["rec"] > 0 or c.v["has_reel"] else "The reel is blank."),
            Verb("catch", "loot", label="Catch the reel", effect="take:mimic_reel:1", tab="tamper",
                 when=lambda c: None if c.v["has_reel"] else "No reel on the drum.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("veil", done=lambda v: bool(v["veil"])),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: bool(v["veil"]), why="Lift the veil first.")])],
        locks=[Lock("drum", "timing", label="The drum's turn", verb="catch", ok_text="The reel comes free.", bad_text="The reel snaps back.",
                    tab="tamper")],
        override="Break the cuffs", overload=True, hive_verbs=("restart", "retune", "rekey"),
        toll={"covered": "fn:covered", "idle": "fn:idle"},
        vit=("hr", "stress", "pain", "energy", "con"),
        states={"learning": ("learning her", 1), "covered": ("covered", 0), "unveiled": ("veil up", 0)},
        cos=[Cos("tint", "color", "Glass tint", "#203830"),
             Cos("veil", "color", "Colour of the veil", "#9fe8d0"),
             Cos("shimmer", "range", "Shimmer of the veil", 0.5, lo=0, hi=1, step=0.05),
             Cos("dark", "range", "How dark the glass is", 0.5, lo=0, hi=1, step=0.1),
             Cos("contour", "check", "Show the learnt face in the glass", True),
             Cos("tick", "range", "The ticking of the drum (what you hear)", 0.5, lo=0, hi=1, step=0.1)],
        presets={"Hive": {"tint": "#203830"}, "Smoke": {"tint": "#303030", "dark": 0.8, "veil": "#d8d8d8"}, "Sea": {"tint": "#183048", "veil": "#8fc8ff"},
                 "Lamplight": {"tint": "#382c18", "veil": "#ffd8a0", "lk_hue": "#ffb060"}},
        looks={"lk_hue": "#8fe0c8"},
        logs={"reel": "A reel for {mask}", "spoiled": "{name} spoiled the reel", "worn": "{mask} learnt {name}'s face",
              "worn_bad": "{mask} learnt {name}'s face wrongly", "covered": "The glass was covered"},
        exposure=("held_s",), procedure=("dev.on",))
