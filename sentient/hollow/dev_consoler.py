"""The Consoler (WP-D5.2; docs/hollow-kinds/consoler.md): a faceless effigy of warm resin on a two-seat bench.  It lays a
long hand out over hers and hums - in the voice of somebody she loves, when the Echo Cistern has kept it.

    she is seated       a loose cuff on her right wrist; its head turns to her; the reeds wake (st.hum)
    HAND_S real s       the hand comes out over the back of hers, and never touches it (st.hand 1; the word "hand")
    a voice is sought   one of her own whose voice this hive keeps, and a reed of it drawn from the bank into the throat
                        (the tray's one `voices`): st.vc 1, the word "voice" - and a `kin` rumour: she is held here
    each game hour      fear -0.15 (to a floor of 0.2) and stress -0.1, all x its comfort; under the hum lies the ward call:
                        hush +0.02 and calls["ward"] +0.02
    she turns away      it draws back at once, waits WAIT_S real s with the hand in the air, and tries again (will flag `turn`:
                        comfort x (1 - 0.5 turn), hush x (1 - 0.7 turn))
    fear < 0.25, or 2 game hours: on to the device she was meant for, or home (the row's exit rules)

It never grips.  One rule serves tick, bg, exit_t and exposure: comfort() and hush_h(), over acts() - what the machine really
does to her now: nothing while her body fails (the vital floor's ease) or once her time is over; it then draws back and is
silent.  Out of the world her fear cannot be reached: what an hour there took off it is added up in the sitting (`cf`) and hers
the moment she is back (catch_up, or her first second); let out or moved on out there, it is kept under her name (`owed`) and
hers wherever she is next seen, less what the time since has worn away.  What the player eases (a plain hum,
silence, the hand lifted, the call turned down, the reeds tuned to a song of hers) never makes it hold her longer: her end is
first lowered to the finish the hive would have had (keep_ends, audit F4); the hive's own hand puts it all back once she has
left (attune).  dev["proc"]: plain silent lifted (bool), song (0..1, how true the player tuned the reeds), hum (st.hum before
rounding), vo (whose voice), reed_of (whose voice the reed in the tray is), s (this sitting), owed ({nid: [comfort hours, since]}), eased, eased_t, off_t,
reed_t.  The tile's st.calm is the calm it sends down its trunk into the deck, as a share of the row's; st.reed the reed in its tray."""
import math

from ..core import errors
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import _c, from_spec
from .dev_cradle import f_, has_caste, med_of, sm_med, tell, shown, unseen
from .dev_echo import _ready
from .devices import DIRS, Kind, hive_hand, lower_end, register, yaw_of
from .kspec.consoler import ROW
from .panel import ArgSpec, Alarm, Cos, Dial, Lock, Verb
from .panel import Wd as W
from ..core.rng import clamp

KIND = "consoler"
GH = KS.GAME_HOUR
FEAR_H, FEAR_FLOOR = 0.15, 0.2                     # what an hour takes off her fear, and where it stops
FEAR_DONE = ROW["exit"][0][0][0][2]                # ... and the fear at which the hive is content (the row's exit)
STRESS_H = 0.10
HUSH_H = ROW["med"]["hush"]["in"]                  # == panel_math.CONSOLER_HUSH
CALLS_H = ROW["med"]["calls"]["in"]
CALM_H = ROW["makes"]["calm"]
CALL = "ward"                                      # the call under the hum: the bell that means "back to your niche"
CAP_H = ROW["session"]["cap_h"]
TURN_BG = ROW["mind"]["bg"]["turn"]
TURN_COMFORT, TURN_HUSH = 0.5, 0.7                 # what a full `turn` takes (the row's `reads`)
SILENT_K, LIFT_K, SONG_K = 0.35, 0.25, 0.25        # comfort lost without the hum, without the hand; won by a song of hers
TURN_HAND = 0.4                                    # she has pulled her hand away past this much of `turn`
HAND_S, VOICE_S, WAIT_S = 6, 14, 10                # real seconds: the hand comes down, the voice is known, the hand waits
VOICE_AGAIN_S, VOICE_AGAIN_REAL = 60.0, 75.0       # the voice strikes her again no sooner than this (clock s, real s)
REED_BACK_H = 6.0                                  # game hours before another reed is grown into a robbed throat
SONG_MIN = 0.35                                    # reeds set worse than this only whistle
UNSEEN_H = {c["job"]: c["unseen_h"] for c in ROW["chores"]}
FLAGS = ("plain", "silent", "lifted")
DUE_MAX = CAP_H * (1.0 + SONG_K)                    # the most comfort (its full hours) one sitting can leave due to her
DUE_WEAR = 0.25                                    # ... and what each game hour away from it wears off that again
OWED_MAX = 12                                      # women remembered so
SITTING = {"nid", "asked", "knew", "lean", "turn", "cf", "sil", "song"}
REL_WORDS = ("mother", "father", "sister", "brother", "daughter", "son", "wife", "husband", "aunt", "uncle", "cousin",
             "grandmother", "grandfather", "niece", "nephew", "spouse")


def turn_of(ah):
    """Her will against it, 0..1 (ah None: out of the world, the row's constant)."""
    return KS.will(ah, "turn", TURN_BG)


def effort(hive, dev):
    """The share of this turn the machine really ran, 0..1 (off, jammed, broken, dark: 0)."""
    if not ECO.running(dev):
        return 0.0
    return min(1.0, ECO.rate(hive, dev) / max(0.6, f_(dev.get("mx"), 1.0)))


def rests(ah, sm, now):
    """Why it does nothing to her now: "ease" (her body fails: the vital floor's soft mark), "over" (her time is up), or None."""
    if isinstance(ah, dict):
        if ah.get("ease"):
            return "ease"
        end = ah.get("end_t")
        return "over" if end is not None and now >= f_(end) else None
    return "ease" if isinstance(sm, dict) and sm.get("failing") else None


def hold_of(n):
    return (n.d.get("ahold") or {}) if n is not None else None


def acts(hive, dev, n, sm, now):
    """THE share of its work that reaches her now, 0..1: tick, bg, the panel, the exposure and the picture all read this."""
    return 0.0 if rests(hold_of(n), sm, now) else effort(hive, dev)


def proc_of(dev):
    p = dev.get("proc")
    return p if isinstance(p, dict) else {}


def heal(dev):
    """dev["proc"] to write in: whatever an old or a broken save left there that is not what it should be starts anew."""
    p = dev.get("proc")
    if not isinstance(p, dict):
        p = dev["proc"] = {}
    vo = p.get("vo")
    if vo is not None and not (isinstance(vo, dict) and all(isinstance(vo.get(k), str) for k in ("of", "name", "rel"))):
        p["vo"] = None
    s = p.get("s")
    if not isinstance(s, dict) or not SITTING <= set(s) or not isinstance(s["nid"], str):
        p.pop("s", None)
    else:                                               # (its numbers numbers, its marks marks)
        for k in ("lean", "turn"):
            s[k] = max(0.0, f_(s[k]))
        s["song"], s["cf"] = clamp(f_(s["song"])), clamp(f_(s["cf"]), 0.0, DUE_MAX)
        for k in ("asked", "knew", "sil"):
            s[k] = s[k] is True
    return p


def owed_left(o, now):
    """The comfort hours still due from a line of proc["owed"], [hours, since when]; 0 for anything else."""
    if not isinstance(o, (list, tuple)) or len(o) != 2:
        return 0.0
    return max(0.0, clamp(f_(o[0]), 0.0, DUE_MAX) - DUE_WEAR * max(0.0, now - f_(o[1])) / GH)


def comfort(dev, turn):
    """What of its comfort reaches her (1: the hive's own setting, she lets it): never more than SONG_K over that."""
    p = proc_of(dev)
    k = 1.0 - (SILENT_K if p.get("silent") else 0.0) - (LIFT_K if p.get("lifted") else 0.0)
    if not p.get("silent"):
        k += SONG_K * clamp(f_(p.get("song")))
    return k * (1.0 - TURN_COMFORT * clamp(turn))


def under(dev):
    """How loud the call lies under the hum, 0..1: the dial, drowned by a silence or by a song of hers."""
    p = proc_of(dev)
    if p.get("silent"):
        return 0.0
    return clamp(f_(P.dial(dev, "under"), 1.0)) * (1.0 - clamp(f_(p.get("song"))))


def hush_h(dev, turn):
    """The hush a game hour of it leaves in her."""
    return HUSH_H * under(dev) * (0.5 if proc_of(dev).get("plain") else 1.0) * (1.0 - TURN_HUSH * clamp(turn))


def calls_h(dev, turn):
    """The ward call learned a game hour (a plain hum has no call in it)."""
    return 0.0 if proc_of(dev).get("plain") else CALLS_H * under(dev) * (1.0 - TURN_HUSH * clamp(turn))


def on_med(med, dev, turn, h):
    """THE rule on her med over h working game hours (tick and bg alike)."""
    a, b = hush_h(dev, turn) * h, calls_h(dev, turn) * h
    if a > 0.0:
        med["hush"] = min(1.0, max(0.0, f_(med.get("hush"))) + a)
    if b > 0.0:
        calls = med.get("calls")
        if not isinstance(calls, dict):
            calls = med["calls"] = {}
        calls[CALL] = min(1.0, max(0.0, f_(calls.get(CALL))) + b)


def fear_of(n):
    e = getattr(getattr(n, "mind", None), "emotions", None)
    return clamp(f_(e.get("fear"))) if isinstance(e, dict) else None


# ------------------------------------------------------------------------------------------------ whose voice
def _kept(hive, sm, oid):
    """Does THIS hive keep this woman's voice?  (her record's own mark, and her or a lure read from her in its hands)"""
    tk = sm.get("taken") if isinstance(sm.get("taken"), dict) else {}
    med = sm.get("med") if isinstance(sm.get("med"), dict) else {}
    if tk.get("voice") and tk.get("hive") == hive.get("id"):
        return True
    if med.get("voice") and tk.get("hive") == hive.get("id"):
        return True
    return any(isinstance(lp, dict) and lp.get("kin_of") == oid and lp.get("voice") for lp in (hive.get("lures") or {}).values())


def voice_for(H, hive, nid, n=None):
    """The kept voice that will reach her: {"of": id, "name", "rel"} of somebody she loves, or None.  In the world her own
    ties are asked (kin first, then the best liked); out of it only the lures the hive has read (keyed by whom they are for)."""
    idx = H.s.npcs.index
    best = None
    rels = getattr(getattr(n, "mind", None), "rel", None)
    for oid, r in (rels.items() if isinstance(rels, dict) else ()):
        if not isinstance(r, dict) or oid == nid:
            continue
        w = (1.0 if r.get("kin") else 0.0) + f_(r.get("like"))
        sm = idx.get(oid)
        if w <= 0.45 or not isinstance(sm, dict) or not _kept(hive, sm, oid):
            continue
        if best is None or (w, oid) > best[:2]:
            kin = str(r.get("kin") or "").lower()
            best = (w, oid, kin if kin in REL_WORDS else "friend")
    if best is None:
        lp = (hive.get("lures") or {}).get(nid)
        if isinstance(lp, dict) and lp.get("voice") and isinstance(lp.get("kin_of"), str) and lp["kin_of"] != nid:
            r = rels.get(lp["kin_of"]) if isinstance(rels, dict) else None
            kin = str((r or {}).get("kin") or "").lower()
            best = (0.0, lp["kin_of"], kin if kin in REL_WORDS else "friend")
    if best is None:
        return None
    sm = idx.get(best[1]) or {}
    name = str(sm.get("first") or sm.get("name") or H.name_of(best[1]) or "").split(" ")[0]
    return {"of": best[1], "name": name[:24], "rel": best[2]} if name else None


def where_is(H, hive, oid):
    """Where the one whose voice it is, is now - in the panel's words."""
    sm = H.s.npcs.index.get(oid) or {}
    tk = sm.get("taken") if isinstance(sm.get("taken"), dict) else None
    if not tk or tk.get("hive") != hive.get("id"):
        return "not held here"
    dev = (hive.get("devices") or {}).get(tk.get("dev")) if tk.get("dev") else None
    if not isinstance(dev, dict):
        return "held here, in the pens" if tk.get("stage") == "pen" else "held here, on her way somewhere"
    s = "held here: %s, deck %d" % (T.label(dev.get("kind"), "a device"), KS.deck_index(dev) + 1)
    return s + (", place %d" % (int(tk["slot"]) + 1) if isinstance(tk.get("slot"), int) and int(dev.get("slots", 1) or 1) > 1 else "")


def whose(H, dev, quiet=False):
    """'Whose voice' on the panel."""
    p, vo = proc_of(dev), proc_of(dev).get("vo")
    if quiet or p.get("silent") or not ECO.running(dev):
        return "nobody's: it is silent"
    if f_(p.get("song")) > 0:
        return "its own, singing the song you taught it"
    if not any(dev.get("occ") or ()):
        return "its own"
    if (dev.get("st") or {}).get("vc") and vo:
        return "her %s %s's, kept by the Echo Cistern" % (vo["rel"], vo["name"])
    if p.get("plain"):
        return "its own: a plain hum"
    return "its own: the voice she knows is not in its throat" if vo else "its own: none she loves is kept"


@register
@from_spec
class Consoler(Kind):
    kind = KIND

    def body_at(self, dev, slot, n=None):
        cx, ay, cz = _c(dev)                                # (kind_consoler.js SX, SEAT, SZ: over the plinth)
        dx, dz = DIRS[int(dev.get("f", 0)) & 3]
        x, z = -0.1, -0.12                                  # her right is (-dz, dx), her back (-dx, -dz)
        return [cx - dz * x - dx * z, ay + 0.9, cz + dx * x - dz * z], yaw_of(dev.get("f", 0))

    def st0(self, dev):
        return {"hum": 0.1, "vc": 0, "hand": 0, "ph": 0, "jam": 0, "calm": 0, "reed": 0}

    # ------------------------------------------------------------------------------------------- a sitting
    def _sit(self, H, hive, dev, nid, n):
        """This sitting's record, begun when it is hers for the first time (in the world or out of it)."""
        pr = heal(dev)
        s = pr.get("s")
        if s is None or s["nid"] != nid:
            s = pr["s"] = {"nid": nid, "asked": False, "knew": False, "lean": 0.0, "turn": 0.0,
                           "cf": 0.0, "sil": bool(pr.get("silent")), "song": f_(pr.get("song"))}
            pr["vo"] = None
            pr["eased"] = False
        if not s["asked"]:
            s["asked"] = n is not None                      # (out of the world only the lures are known: asked again in it)
            pr["vo"] = voice_for(H, hive, nid, n)
        return s

    def _reed(self, hive, dev, now):
        """A reed of the voice she knows in its throat: drawn from the hive's bank when there is one to draw.  Somebody
        else's reed never sings for her: it goes back to the bank for hers, or - the bank empty - stays there, mute."""
        pr = heal(dev)
        tray = dev.setdefault("tray", {})
        of = (pr.get("vo") or {}).get("of")
        had = f_(tray.get("voices"))
        if had >= 1.0 and of and pr.get("reed_of") == of:
            return True
        t = pr.get("reed_t")
        if not of or (t is not None and now - f_(t) < REED_BACK_H * GH):
            return False
        if not ECO.is_v2(hive) or ECO.stock_of(hive, "voices") - ECO.reserve_of(hive, "voices") < 1.0:
            return False
        got = ECO.draw(hive, "voices", 1.0)
        if got < 1.0:
            if got > 0:
                self._bank(hive, got)
            return False
        if had > 0:
            self._bank(hive, had)
        tray["voices"] = got
        pr["reed_of"] = of
        pr["reed_t"] = None
        return True

    @staticmethod
    def _bank(hive, k):
        """A reed back among the kept voices (a thing moved, not a thing made: no statistics)."""
        hive["eco"]["stock"]["voices"] = f_(hive["eco"]["stock"].get("voices")) + k

    def _voice(self, hive, dev, now):
        """st.vc: a kept voice hums now."""
        pr = proc_of(dev)
        on = bool(any(dev.get("occ") or ()) and pr.get("vo") and ECO.running(dev) and not pr.get("plain")
                  and not pr.get("silent") and f_(pr.get("song")) <= 0 and self._reed(hive, dev, now))
        dev["st"]["vc"] = 1 if on else 0
        return on

    @staticmethod
    def _soothe(n, k):
        """THE rule on her feelings over k game hours of its full comfort: down to the floor, never up."""
        if k <= 0.0:
            return
        e = n.mind.emotions
        F = clamp(f_(e.get("fear")))
        if F > FEAR_FLOOR:
            e["fear"] = max(FEAR_FLOOR, F - FEAR_H * k)
        n.mind.stress = max(0.0, f_(getattr(n.mind, "stress", 0.0)) - STRESS_H * k)

    def _due(self, n, s):
        """What it took off her while she was out of the world, hers now."""
        k, s["cf"] = max(0.0, f_(s.get("cf"))), 0.0
        self._soothe(n, k)

    @staticmethod
    def _owe(pr, nid, k, now):
        """She is let out or moved on while nobody sees her: her record holds her mind as it was when she was last in the
        world, and no hook of a release may write it.  What those hours took off her fear is kept here under her name."""
        old = pr.get("owed") if isinstance(pr.get("owed"), dict) else {}
        k = min(DUE_MAX, k + owed_left(old.pop(nid, None), now))
        if k > 0.0:
            old[nid] = [round(k, 4), round(now, 1)]
        while len(old) > OWED_MAX:
            old.pop(next(iter(old)))
        pr["owed"] = old

    def _settle(self, H, pr, now):
        """... and hers the moment she is in the world again, wherever that is."""
        owed = pr.get("owed")
        for nid in list(owed) if isinstance(owed, dict) else ():
            k, n = owed_left(owed[nid], now), H.s.npcs.active.get(nid)
            if n is not None:
                self._soothe(n, k)
            if n is not None or k <= 0.0:
                del owed[nid]
        if not owed or not isinstance(owed, dict):
            pr.pop("owed", None)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)      # (her med: the background ran on the mirror's)
        self._due(n, self._sit(H, hive, dev, n.id, n))

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        heal(dev).pop("s", None)
        self._sit(H, hive, dev, n.id, n)
        dev["st"]["hand"] = 0
        rt = getattr(n, "ahold_rt", None)
        if isinstance(rt, dict):
            rt.pop("cons", None)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        """Once a real second, dtc clock seconds of it.  Returns the words that reach her."""
        ev, st = [], dev["st"]
        s = self._sit(H, hive, dev, n.id, n)
        pr, w, h = dev["proc"], effort(hive, dev), dtc / GH
        turn = turn_of(ah) if ah.get("turn") else 0.0      # (the one call site is turn_of: R-5 reads this line)
        rt = getattr(n, "ahold_rt", None)
        r = rt.setdefault("cons", {"age": 0, "wait": 0}) if isinstance(rt, dict) else {"age": 99, "wait": 0}
        r["age"] += 1
        on_med(med_of(n), dev, turn, w * h)
        # her fear and her stress: the comfort she cannot help taking (and what an absence too short for catch_up left due)
        self._due(n, s)
        self._soothe(n, comfort(dev, turn) * w * h)
        # its hand: down after a while, up at once when she pulls away; it waits, and tries again
        hand = 0
        if w > 0 and not pr.get("lifted") and r["age"] >= HAND_S:
            if turn > TURN_HAND and (st.get("hand") or r["wait"] <= 0):
                if st.get("hand") and _ready(H, n, "c_lift", 45.0):
                    ev.append("lifted")
                r["wait"] = WAIT_S
            elif r["wait"] > 0:
                r["wait"] -= 1
            else:
                hand = 1
                if not r.get("met"):
                    r["met"] = True
                    ev.append("hand")
        st["hand"] = hand
        # the hum: a voice she knows, a silence, a song of hers
        if self._voice(hive, dev, now) and r["age"] >= VOICE_S:
            if now - f_(r.get("vt"), -1e9) >= VOICE_AGAIN_S and _ready(H, n, "c_voice", VOICE_AGAIN_REAL):
                r["vt"] = now
                ev.append("voice")
                self._known(H, hive, dev, n, s, pr["vo"], now)
        if bool(pr.get("silent")) != s["sil"]:
            s["sil"] = bool(pr.get("silent"))
            if s["sil"]:
                ev.append("still")
        song = f_(pr.get("song"))
        if song > s["song"] and not s["sil"]:
            s["song"] = song
            ev.append("song")
        if ah.get("phrase_ev"):                             # (the player's words go out through its reeds: it flares once)
            st["ph"] = (int(f_(st.get("ph"))) + 1) % 1000
            self._log(H, dev, "spoke", n)
        m = (rt or {}).get("cm")
        if m == "lean":
            s["lean"] += dtc
        elif m == "turn":
            s["turn"] += dtc
        for k_, key in (("lean", "leaned"), ("turn", "turned")):
            if s[k_] >= 0.25 * GH and not s.get("l_" + k_):
                s["l_" + k_] = True
                self._log(H, dev, key, n)
        tell(H, dev, ROW["st"])
        return ev

    def _known(self, H, hive, dev, n, s, vo, now):
        """She knows the voice: so its owner is, or was, in the hive's hands - news her ward can carry."""
        if s["knew"] or not vo:
            return
        s["knew"] = True
        self._log(H, dev, "heard", n)
        try:
            from . import social as SOC
            SOC.learn(H, hive, n.id, "kin", deck=KS.deck_index(dev) + 1, s=0.8, who=[n.id, vo["of"]], now=now, src="voice")
        except Exception:
            errors.report("a Hollow device: a voice known at the Consoler", who=n.id)

    def _log(self, H, dev, key, n):
        try:
            H.devices.log(dev, key, name=str(getattr(n, "first", None) or n.name or "someone").split(" ")[0])
        except Exception:
            errors.report("a Hollow device: the Consoler's log", who=dev.get("id"))

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        turn, h = turn_of(None), acts(hive, dev, None, sm, now) * dtc / GH
        on_med(sm_med(sm), dev, turn, h)
        s = self._sit(H, hive, dev, nid, None)
        s["cf"] = f_(s.get("cf")) + comfort(dev, turn) * h

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her body fails, or her time is up: it draws its hand back and is silent.  Nothing is done to her."""
        self._withdraw(dev)
        tell(H, dev, ROW["st"])
        return []

    @staticmethod
    def _withdraw(dev):
        dev["st"].update(hum=0.0, hand=0, vc=0, calm=0.0)

    def work(self, H, hive, dev, dtc, now):
        """The effigy itself, sat with or not: the hum follows what it should be; the hive's service, unseen."""
        st, pr = dev.setdefault("st", {}), heal(dev)
        if "owed" in pr:
            self._settle(H, pr, now)
        nid = next((o for o in (dev.get("occ") or ()) if o), None)
        n = H.s.npcs.active.get(nid) if nid else None
        runs = ECO.running(dev)
        idle = rests(hold_of(n), H.s.npcs.index.get(nid), now) if nid else None
        if idle:
            self._sit(H, hive, dev, nid, n)
        elif nid:
            self._sit(H, hive, dev, nid, n)
            self._voice(hive, dev, now)
            if n is None:
                st["hand"] = 1 if runs and not pr.get("lifted") else 0
        else:
            st["vc"] = st["hand"] = 0
        want = 0.0 if not runs or pr.get("silent") else 0.1 if not nid else 0.75 if st["vc"] or f_(pr.get("song")) > 0 else 0.55
        st["hum"] = want                                    # (the browser lets it swell and sink)
        if idle:
            self._withdraw(dev)
        # what it makes: calm, down its trunk into the deck (as the hive's own ledger counts it); and the reed in its throat
        st["calm"] = clamp(ECO.made(H, hive, dev, "calm", 1.0) / CALM_H) if nid and runs and not idle else 0.0
        st["reed"] = 1 if f_((dev.get("tray") or {}).get("voices")) >= 1.0 else 0
        if "clue" not in st:                                # (the stops of its reeds stand right before anyone opens a panel)
            P.ensure_clues(H, hive, dev)
        # a stop or a pithed throat, and what the player eased: a Wright's hand, unseen after a while
        self._unseen(H, hive, dev, now, dtc, "off_t", not runs and not dev.get("broken"), "clear", self.restart)
        eased = not nid and self.is_eased(dev)
        pr["eased"] = eased
        self._unseen(H, hive, dev, now, dtc, "eased_t", eased, "attune", self.attune)
        return shown(dev, ROW["st"])

    def _unseen(self, H, hive, dev, now, dtc, key, on, job, fn):
        pr = dev["proc"]
        if not on:
            pr.pop(key, None)
            return
        t0 = pr.setdefault(key, round(now - dtc, 1))
        if now - f_(t0) >= UNSEEN_H[job] * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
            fn(H, hive, dev, "hive", push=False)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        pr = heal(dev)
        s = pr.pop("s", None)
        if s and s["nid"] == nid and s["cf"] > 0.0 and how != "death":
            if n is not None:
                self._soothe(n, s["cf"])
            else:
                self._owe(pr, nid, s["cf"], H.now())
        pr["vo"] = None
        dev["st"].update(hand=0, vc=0, calm=0.0, hum=min(0.1, f_(dev["st"].get("hum"))))
        pr["eased"] = self.is_eased(dev)

    # ------------------------------------------------------------------------------------------- the hive's own hand
    def is_eased(self, dev):
        p = proc_of(dev)
        return any(p.get(k) for k in FLAGS) or f_(p.get("song")) > 0

    def attune(self, H, hive, dev, by=None, push=True):
        """The `attune` chore: everything a stranger's hand eased, back to the hive's setting (nobody sits there)."""
        if not hive_hand(H, hive, by) or any(dev.get("occ") or ()) or not (self.is_eased(dev) or proc_of(dev).get("eased")):
            return False
        pr = dev["proc"]
        for k in FLAGS + ("song", "eased_t"):
            pr.pop(k, None)
        pr["eased"] = False
        if push:
            H.devices.touch(dev, now=True)
        return True

    def restart(self, H, hive, dev, by=None, push=True):
        """The `clear` chore: the packed throat cleared, a stop undone."""
        if not hive_hand(H, hive, by) or dev.get("broken") or ECO.running(dev):
            return False
        ECO.resume(dev, by, hive=hive)
        dev["st"]["jam"] = 0
        dev["st"].pop("on", None)                           # (its tile publishes no switch: running() reads the record)
        heal(dev).pop("off_t", None)
        if push:
            H.devices.touch(dev, now=True)
        return True

    # ------------------------------------------------------------------------------------------- her mind (captive_mind)
    def scores(self, c, d, cm, now):
        F, stub, st = c["F"], c["stub"], c.get("st") or {}
        voice = 1.0 if st.get("vc") else 0.0
        hum = f_(st.get("hum"))
        met = clamp(c["held_d"] / 60.0)                     # (nobody leans in the first minute)
        used = clamp(f_(cm.get("cons_v")) / 3.0)            # (the voice wounds less, and fools less, each time)
        return {"rigid": 0.55 + 0.25 * c["disciplined"] + 0.25 * F - 0.35 * met - 0.25 * c["tired"],
                "turn": 0.7 * d["resist"] + 0.4 * c["proud"] + 0.12 * voice * (1.0 - used),
                "lean": (0.5 + 0.6 * F * (1.0 - stub) + 0.25 * c["tired"] + 0.2 * c["quell"] - 0.3 * c["Ag"]) * (0.5 + 0.5 * met),
                "weep": 0.8 * max(0.0, d["despair"]) + 0.35 * c["S"] + 0.25 * voice,
                "listen": 0.1 + 0.35 * hum + 0.25 * c["Cu"] + 0.25 * c["curious"] + 0.2 * c["intellectual"] + 0.2 * voice * used,
                "ask": 0.15 + 0.35 * c["outgoing"] + 0.25 * c["kind"] + 0.3 * met - 0.5 * F - 0.2 * c["Ag"]}

    def _place(self, H, ah):
        """The hive she is in, by its name (what her feelings are about)."""
        find = getattr(getattr(H, "devices", None), "get", None)
        got = find(ah.get("dev")) if callable(find) else None
        return (got[0] or {}).get("name") if isinstance(got, tuple) else None

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """The false comfort, both ways: warmth and the shame of it; pride and the cold of it."""
        w, st, mode = self._place(H, ah), c.get("st") or {}, rt.get("cm")
        if mode == "lean":
            n.mind.approach("contentment", 0.3, 0.02, None, "it is warm, and I am tired", w, now)
            n.mind.approach("shame", 0.15 + 0.3 * c["stub"], 0.015, None, "I leaned on the thing they made to keep me quiet", w, now)
        elif mode == "turn":
            n.mind.approach("pride", 0.25 + 0.2 * c["stub"], 0.02, None, "I took my hand back", w, now)
        if st.get("vc"):
            if not rt.get("cons_h"):
                rt["cons_h"] = True
                cm["cons_v"] = f_(cm.get("cons_v")) + 1.0
            n.mind.approach("sadness", 0.35 - 0.1 * clamp(f_(cm.get("cons_v")) / 3.0), 0.02, None,
                            "it has the voice of someone I love, and nothing behind it", w, now)
        elif c["held_d"] > 30.0 and mode in ("ask", "listen"):
            n.mind.approach("curiosity", 0.35, 0.02, None, "what sort of thing was made only to hold a hand", w, now)

    def body_text(self, n, now):
        d = n.d.get("med") or {}
        s = "A long hand of pale bone is held over the back of yours, near enough to feel the warmth; it never touches, and it lifts when you turn away."
        if f_(d.get("hush")) > 0.35:
            return s + " Your thoughts come slow and round, and the hum seems to come from inside your own chest."
        return s + " You feel the hum through the bench more than you hear it."

    # ------------------------------------------------------------------------------------------- her end, the measure
    def _finish(self, H, dev, n, w):
        """When she would be calm enough, at w of its work; None: it cannot tell (quiet already: only the hive's next
        decision, or her clock, ends it)."""
        F = fear_of(n) if n is not None else None
        r = FEAR_H * comfort(dev, turn_of(hold_of(n))) * w
        if F is None or r <= 0 or F <= FEAR_DONE:
            return None
        return H.now() + (F - FEAR_DONE) / r * GH

    def exit_t(self, H, hive, dev, slot, n, sm):
        return self._finish(H, dev, n, acts(hive, dev, n, sm, H.now()))

    def keep_ends(self, H, hive, dev):
        """Before anything that slows it: her end lowered to the finish she has now (audit F4) - reckoned at the machine's
        own rate even while her body rests from it, so that no act then ever costs her time."""
        for nid in dev.get("occ") or ():
            n = H.s.npcs.active.get(nid) if nid else None
            t = self._finish(H, dev, n, effort(hive, dev)) if n is not None else None
            if t is not None:
                lower_end(H, nid, math.floor(t * 10.0) / 10.0)      # (it rounds to a tenth: never up)

    def exposure(self, H, hive, dev, slot, n, sm):
        """What it still leaves in her over the next game hour, or up to her exit if that is sooner."""
        h = min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm)) / GH * acts(hive, dev, n, sm, H.now())
        return {"hush": hush_h(dev, turn_of(hold_of(n))) * h}

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """Her time is up, calmer or not: it counts as done.  The hive notes where she did well - not one who turned away."""
        s = proc_of(dev).get("s") or {}
        if f_(s.get("turn")) <= f_(s.get("lean")):
            CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    def emergency(self, H, hive, dev, slot):
        self.keep_ends(H, hive, dev)
        H.devices.give_back(hive, dev, slot, "override")

    def lamp(self, H, hive, dev):
        return "hushed" if ECO.running(dev) and proc_of(dev).get("silent") else None

    # ------------------------------------------------------------------------------------------- the panel
    def vals(self, H, hive, dev, slot, n, sm):
        st, pr, now = dev.get("st") or {}, proc_of(dev), H.now()
        occ = bool(any(dev.get("occ") or ()))
        F = fear_of(n) if n is not None else None
        turn = turn_of(hold_of(n)) if occ else 0.0
        idle = rests(hold_of(n), sm, now) if occ else None
        w, k = 0.0 if idle else effort(hive, dev), comfort(dev, turn)
        r = FEAR_H * k * w if occ else 0.0
        hum, song, vc = f_(st.get("hum")), f_(pr.get("song")), bool(st.get("vc"))
        run = ECO.running(dev)
        on = occ and run and not idle                       # (it acts on her now)
        F0 = F if F is not None else 0.0
        left = max(0.0, F0 - FEAR_DONE) / r * GH if r > 0 else 0.0
        hz = 0.2 if hum > 0.02 else 0.0
        beat = int(now * 1.2) % 7
        vo = pr.get("vo") if isinstance(pr.get("vo"), dict) else None
        reed = f_((dev.get("tray") or {}).get("voices")) >= 1.0
        calls = (n.d.get("med") or {} if n is not None else (sm or {}).get("med") or {}).get("calls")
        return {
            "fear": round(F, 3) if F is not None else None,
            "stress": round(clamp(f_(getattr(n.mind, "stress", 0.0))), 3) if n is not None else None,
            "plain": bool(pr.get("plain")), "silent": bool(pr.get("silent")), "lifted": bool(pr.get("lifted")), "song": round(song, 2),
            "run": run, "reed": reed, "hush_rate": round(HUSH_H * under(dev), 5) if on else 0.0, "quiet": not run or bool(idle) or bool(pr.get("silent")),
            "takes": round(clamp(k * w) if occ else 0.0, 3), "turned": round(turn, 2), "down": round(r, 3),
            "learnt": round(clamp(f_(calls.get(CALL)) if isinstance(calls, dict) else 0.0), 3),
            "left": "not here now" if not occ else "already quiet enough for them" if F is not None and F <= FEAR_DONE else
                    "it is waiting" if idle else "it cannot tell" if F is None or r <= 0 else T.held_words(min(left, CAP_H * GH)),
            "voice_of": whose(H, dev, bool(idle)),
            "is_at": where_is(H, hive, vo["of"]) if vo else "-",
            "hum_w": {"hz": hz, "amp": round(hum, 2), "ph0": 0.0},
            "breath": {"hz": 0.2, "amp": 0.5 if run else 0.1, "ph0": 0.0},
            "humword": "silent" if hum < 0.03 else "song" if song > 0 else "kin" if vc else "plain",
            "handword": "resting" if st.get("hand") else "lifted",
            "crown": {"angle": 0.0, "cells": [round(hum * (1.0 if i == beat else 0.45), 2) for i in range(7)]},
            "way": {"e": {"keep": 1.0 if reed else 0.0, "sing": round(hum, 2), "calm": round(clamp(k * w) if occ else 0.0, 2),
                          "call": round(clamp(hush_h(dev, turn) / HUSH_H) if on else 0.0, 2), "deck": round(f_(st.get("calm")), 2) if on else 0.0},
                    "n": {"throat": 2 if not run else 0, "reed": 0 if reed else 1}},
            "ahead": {"pts": [[round(i * 0.25, 2), round(max(min(F0, FEAR_FLOOR), F0 - r * i * 0.25), 3)] for i in range(9)], "now": 0},
            "word": self._word(dev, occ, turn, vc, song, idle),
            "tray": [{"i": 0, "k": "voice_reed", "label": "Voice-reed", "n": 1}] if reed else []}

    def _word(self, dev, occ, turn, vc, song, idle=None):
        pr = proc_of(dev)
        if not ECO.running(dev):
            return "It sits with its hands open. Nothing hums."
        if not occ:
            return "It waits, its head hanging toward the hall. The seat beside it is warm."
        if idle == "ease":
            return "Her body is failing. It has taken its hand back, and is silent, and waits."
        if idle:
            return "Her time beside it is over. It has taken its hand back, and does not hum."
        if pr.get("silent"):
            return "It has turned to her and is silent, and does not know why."
        if song > 0:
            return "It sings what you taught it and understands none of it."
        if turn > TURN_HAND:
            return "She has pulled away. It holds its hand in the air and waits."
        if pr.get("lifted"):
            return "Its hand hangs over hers and does not come down."
        return "It hums to her in a voice it has never understood." if vc else "It hums to her and keeps its hand over hers."

    def do_plain(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)
        heal(dev)["plain"] = True
        self._changed(H, hive, dev)

    def do_silence(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)
        heal(dev)["silent"] = True
        self._changed(H, hive, dev)

    def do_lift(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)
        heal(dev)["lifted"] = True
        dev["st"]["hand"] = 0
        self._changed(H, hive, dev)

    def do_song(self, H, hive, dev, slot, arg, by, conn):
        q = clamp(f_(arg))
        if q < SONG_MIN:
            return "The reeds whistle against each other. That is no song."
        if q <= f_(proc_of(dev).get("song")):
            return "It sings truer than that already."
        self.keep_ends(H, hive, dev)
        heal(dev)["song"] = round(q, 2)
        self._changed(H, hive, dev)
        H.devices.log(dev, "sung", v=int(round(q * 100)))

    def do_pith(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)                        # (its effect is the jam)
        dev["st"]["hand"] = dev["st"]["vc"] = 0

    def do_collar(self, H, hive, dev, slot, arg, by, conn):
        return P.Done("The collar grinds round. No order finds this seat for two hours.")

    def do_reed(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)
        heal(dev)["reed_t"] = round(H.now(), 1)
        dev["st"]["vc"] = dev["st"]["reed"] = 0

    def _changed(self, H, hive, dev):
        dev["st"]["vc"] = 1 if dev["st"].get("vc") and not any(proc_of(dev).get(k) for k in ("plain", "silent", "song")) else 0

    controls = P.Controls(
        head=[W.gauge("fear", "Her fear", src="fn:fear", lo=0, hi=1, dec=2, marks=[(FEAR_FLOOR, "the floor it works toward", 0),
                                                                                (FEAR_DONE, "the hive is content", 1)],
                      bands=[(0.6, 1.0, 2)], tip="What they brought her here for. It works at this and at nothing else.", scope="slot")],
        tabs={
            "held": [
                W.note("word", "What it is doing", src="fn:word"),
                W.section("herself", "What it does to her", [
                    W.spark("fear_t", "Fear, the last two minutes", src="fn:fear", n=60, every=2.0, marks=[(FEAR_DONE, "content", 1)], scope="slot"),
                    W.spark("stress_t", "Strain of mind", src="fn:stress", n=60, every=2.0, scope="slot"),
                    W.bars("both", "Given and taken", items=[("takes", "Comfort that reaches her", "fn:takes"),
                                                            ("turned", "Turned away from it", "fn:turned"),
                                                            ("learnt", "The ward call, learned", "fn:learnt"),
                                                            ("hush", "Hush in her", "med.hush")], scope="slot"),
                    W.curve("ahead", "If she stays", src="fn:ahead", xhi=2, yhi=1, xunit="h", marks=[(FEAR_DONE, "content", 1)], scope="slot")]),
                W.section("whom", "The voice", [
                    W.readout("voice", "Whose voice", rows=[("of", "It hums in", "fn:voice_of"), ("at", "She is", "fn:is_at"),
                                                           ("left", "Until she is calm", "fn:left")], scope="slot"),
                    W.phrases("speak", tip="Your words, through its reeds, in its voice. She will know they are not its own.")]),
                W.button("lift"), W.button("free")],
            "machine": [
                W.lamp("hum", "The hum", {"kin": ("A kept voice", 1), "plain": ("Its own hum", 0), "song": ("A song of hers", 0),
                                          "silent": ("Silent", 1)}, src="fn:humword"),
                W.lamp("hand", "Its hand", {"resting": ("Over hers", 0), "lifted": ("Lifted", 1)}, src="fn:handword"),
                W.wave("humw", "The hum in the bench", src="fn:hum_w", shape="breath"),
                W.wave("breath", "Its breath: grown, not needed", src="fn:breath", shape="breath"),
                W.ring("crown", "The reed crown", n=7, src="fn:crown"),
                W.flow("way", "Where the comfort goes", src="fn:way",
                       nodes=[{"id": "echo", "label": "Echo Cistern", "x": 0, "y": 0.2, "kind": "gland"},
                              {"id": "reed", "label": "Kept reed", "x": 0.25, "y": 0.2, "kind": "bone"},
                              {"id": "throat", "label": "Throat", "x": 0.5, "y": 0.5, "kind": "gland"},
                              {"id": "she", "label": "Her", "x": 0.75, "y": 0.5, "kind": "bone"},
                              {"id": "deck", "label": "The deck, calmer", "x": 1.0, "y": 0.2, "kind": "gland"},
                              {"id": "ward", "label": "The ward call", "x": 1.0, "y": 0.8, "kind": "gland"}],
                       edges=[{"id": "keep", "a": "echo", "b": "reed", "res": "nerve"}, {"id": "sing", "a": "reed", "b": "throat", "res": "nerve"},
                              {"id": "calm", "a": "throat", "b": "she", "res": "calm"}, {"id": "call", "a": "she", "b": "ward", "res": "calm"},
                              {"id": "deck", "a": "she", "b": "deck", "res": "calm"}]),
                W.dial("under"), W.button("plain"), W.button("silence"), W.lock("reeds")],
            "hive": [W.meter("bank", "Voices the hive keeps", src="stock.voices", lo=0, hi=40, dec=0),
                     W.meter("deck_calm", "Calm on this deck", src="line.calm", lo=0, hi=1)],
            "tamper": [W.lock("collar"), W.button("pith"), W.button("reed")]},
        dials=[Dial("under", "The call under the hum", unit="x", hive=1.0, lim=0.0, step=0.05, dir=-1,
                    tip="Under the hum lies the bell that means: go back to your niche. Turn it down and she learns less of it.")],
        verbs=[
            Verb("plain", "care", label="Change to a plain hum", tip="No borrowed voice, and nothing lies under the hum.",
                 when=lambda c: "It is broken." if c.dev.get("broken") else "It is silent." if proc_of(c.dev).get("silent") else
                 "It hums plainly already." if proc_of(c.dev).get("plain") else None),
            Verb("silence", "care", label="Silence the hum", when=lambda c: "It is silent." if proc_of(c.dev).get("silent") else None),
            Verb("lift", "care", label="Lift its hand away", tip="It will not put it back while she sits here.",
                 when=lambda c: "Its hand is lifted." if proc_of(c.dev).get("lifted") else None),
            Verb("song", "care", label="Set the seven reeds",
                 when=lambda c: "It is silent." if proc_of(c.dev).get("silent") else None),
            Verb("speak", "care", on="slot", label="Speak through it", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look"),
                 when=lambda c: T.WHY["broken"] if c.dev.get("broken") else "Its throat is packed." if not ECO.running(c.dev) else None),
            Verb("free", "release", on="slot", label="Open the cuff", fx="free", hold=1.0),
            Verb("pith", "sabotage", label="Pack its throat", tab="tamper", needs="metal_or_plate", hold=2.0, effect="jam",
                 noise=("scrape", 0.3), alarm=Alarm(now=0.03, found=0.05, why="noise", noise=("scrape", 0.4)),
                 when=lambda c: "Its throat is packed." if not ECO.running(c.dev) else None),
            Verb("collar", "sabotage", label="Turn the throat collar", tab="tamper", effect="lockout:2", alarm=Alarm(found=0.04)),
            Verb("showsigil", "sabotage", label="Show the collar a sigil", tab="tamper", needs="sigil", hold=1.0, opens="collar",
                 effect="lockout:2", alarm=Alarm(found=0.02)),
            Verb("reed", "loot", label="Take the voice-reed", tab="tamper", gives=("voice_reed", 1), effect="take:voice_reed:1",
                 alarm=Alarm(found=0.03), when=lambda c: None if f_((c.dev.get("tray") or {}).get("voices")) >= 1.0 else "No kept voice is in it.",
                 tip="The voice goes with you. It falls back on its own hum until the Echo Cistern has another.")],
        locks=[Lock("reeds", "align", label="Seven glass reeds, three stops", n=3, verb="song", ok_text="It takes the tune, and sings it back.",
                    bad_text="The reeds whistle against each other.", found=0.0),         # (a care: nothing for the hive to find)
               Lock("collar", "match", label="The throat collar", verb="collar", sigil="showsigil",
                    ok_text="The collar grinds round.", bad_text="It slips back a tooth.")],
        override="Tear the cuff open", overload=True,
        toll={"hush_rate": "fn:hush_rate", "plain": "fn:plain", "silent": "fn:quiet"},
        vit=("hr", "stress", "energy", "con"), states={"hushed": ("Silent", 1)},
        cos=[Cos("inner", "color", "The light inside it", "#ffbf70"),
             Cos("hum", "range", "Its hum (what you hear)", 0.6, lo=0, hi=1, step=0.05),
             Cos("veins", "range", "Veins in the resin", 0.6, lo=0, hi=1, step=0.05),
             Cos("clouds", "range", "How clouded it is", 0.5, lo=0, hi=1, step=0.05)],
        presets={"Hive": {}, "Candle": {"inner": "#ffd9a0", "hum": 0.4, "veins": 0.35},
                 "Cold": {"inner": "#b0c8ff", "hum": 0.5}, "Ember": {"inner": "#ff8a4a", "clouds": 0.8, "veins": 0.8}},
        looks={"lk_hue": "#ffb060", "lk_hum": 0.6},
        logs={"leaned": "{name} leaned", "turned": "{name} turned away", "spoke": "It spoke to {name}: no order for it is known",
              "heard": "{name} knew the voice", "sung": "Its reeds are {v} parts in 100 off the pattern"},
        exposure=("hush",), procedure=("st.hand",), hive_verbs=("restart", "attune"))
