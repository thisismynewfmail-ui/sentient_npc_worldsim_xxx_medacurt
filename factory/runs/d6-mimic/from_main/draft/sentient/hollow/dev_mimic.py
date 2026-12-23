"""The Mimic Glass (docs/hollow-kinds/mimic.md): a Mask sits behind a tall oval of dark glass and talks with a captive while a
veil of lit threads records how her face moves; what it learns the hive's Masks wear.  Her will is in it: a shut face teaches
little (blank), wrong faces spoil the reel, and the Mask that wore them slips in town (spoil).

DRAFT of the first builder: it loads; no procedure of it has been run yet."""
from ..core import errors
from ..core.rng import clamp
from . import background as BG
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LG
from . import panel as P
from .dev_basic import from_spec
from .dev_cradle import f_, shown
from .devices import Kind, hive_hand, register
from .kspec.mimic import ROW
from .panel import Alarm, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

GH = KS.GAME_HOUR
SESSION_GH = 2.0                    # (the row's cap_h)
BLANK_K, BLANK_BG = 0.6, 0.15       # what a wholly shut face takes from the gain; her share out of the world
SPOIL_BG = 0.05
SPOIL_GH = 0.4                      # full wrong faces for this many game hours and the reel is no use
SLIP = 0.1                          # what a spoiled or a stolen reel does to that Mask's face (its tell is 1 - integrity)
SEAT_M = 0.9                        # a Mask within this of dev["mask_seat"] sits behind the glass
REH_MAX = 6


@register
@from_spec
class Mimic(Kind):
    kind = "mimic"

    def st0(self, dev):
        return {"rec": 0.0, "cov": 0, "dim": 0.0, "spoil": 0, "mask": 0, "clue": {}}

    # ---------------------------------------------------------------------------------------- the Mask behind the glass
    def mask_at(self, H, hive, dev):
        """The id of the Mask at the glass: in the world one of the hive's own near the seat; out of it one at home whose
        face still holds.  None: nobody, and nothing is recorded."""
        cell, away = dev.get("mask_seat"), set()
        for m in hive.get("missions") or ():
            if isinstance(m, dict) and m.get("state") in ("out", "work", "back"):
                away.add(m.get("unit"))
        npcs, best = H.s.npcs, None
        for nid in H.units_of(hive, "mask"):
            if nid in away:
                continue
            n, sm = npcs.active.get(nid), npcs.index.get(nid) or {}
            if n is not None:
                if cell and max(abs(n.pos[0] - cell[0] - 0.5), abs(n.pos[2] - cell[2] - 0.5)) <= SEAT_M:
                    return nid
            elif f_(sm.get("mask_i"), 0.0) >= 0.5 and best is None:
                best = nid
        return best

    def slip(self, H, nid, by=SLIP):
        """That Mask's tell rises by `by`: its tell IS 1 - integrity, in the world on its record, out of it in the index."""
        n, sm = H.s.npcs.active.get(nid), H.s.npcs.index.get(nid)
        face = ((n.d.get("hollow") or {}).get("mask") if n is not None else None)
        if isinstance(face, dict):
            face["integrity"] = clamp(f_(face.get("integrity"), 1.0) - by)
        if isinstance(sm, dict) and "mask_i" in sm:
            sm["mask_i"] = clamp(f_(sm["mask_i"], 1.0) - by)

    # ---------------------------------------------------------------------------------------- her part
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        ah.update(wrong=0.0)
        (dev.setdefault("proc", {})).update(up=False, had=0)
        dev["st"].update(rec=0.0, spoil=0)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        st, pr, ev = dev["st"], dev.setdefault("proc", {}), []
        if st.get("mask") and not pr.get("had"):
            ev.append("sat")
        if st.get("cov") and not pr.get("covd"):
            ev.append("covered")
        pr["had"], pr["covd"] = int(bool(st.get("mask"))), int(bool(st.get("cov")))
        if self._wrong(H, hive, dev, ah, KS.will(ah, "spoil", SPOIL_BG), dtc, now):
            ev.append("spoiled")
        return ev

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        self._wrong(H, hive, dev, dev.setdefault("proc", {}), SPOIL_BG, dtc, now)

    def _wrong(self, H, hive, dev, rec, spoil, dtc, now):
        """Wrong faces add up while the reel turns; at SPOIL_GH the reel is no use and its Mask slips.  True on the crossing."""
        st = dev["st"]
        if st.get("spoil") or not self.recording(dev):
            return False
        rec["wrong"] = f_(rec.get("wrong")) + spoil * dtc / GH
        if rec["wrong"] < SPOIL_GH:
            return False
        st["spoil"] = 1
        who = dev["proc"].get("who")
        if who:
            self.slip(H, who)
            r = dev["proc"].setdefault("reh", {}).setdefault(str(who), {})
            r.update(bad=True, t=round(now, 1))
        return True

    # ---------------------------------------------------------------------------------------- the machine
    def recording(self, dev):
        st, pr = dev.get("st") or {}, dev.get("proc") or {}
        return bool(any(dev.get("occ") or ()) and st.get("mask") and not st.get("cov") and not pr.get("up") and ECO.running(dev))

    def work(self, H, hive, dev, dtc, now):
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        who = self.mask_at(H, hive, dev) if any(dev.get("occ") or ()) else None
        pr["who"], st["mask"] = who, int(who is not None)
        st["dim"] = round(1.0 - f_(P.dial(dev, "booth"), 1.0), 3)
        if self.recording(dev):
            n = H.s.npcs.active.get((dev.get("occ") or [None])[0])
            ah = n.d.get("ahold") if n is not None else None
            share = 1.0 - BLANK_K * KS.will(ah, "blank", BLANK_BG)      # (one call site: her hold in the world, the constant out of it)
            q = ECO.made(H, hive, dev, "mimic", dtc / GH, occ=BG.occ_of(H, dev)) * share
            if not st.get("spoil"):
                ECO.learn(hive, "mimic", q)
            st["rec"] = min(1.0, f_(st.get("rec")) + share * dtc / GH / SESSION_GH)
        return shown(dev, ROW["st"])

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """The reel drops into the tray and its Mask has rehearsed: named for it, good or spoiled."""
        st, pr = dev["st"], dev.setdefault("proc", {})
        who = pr.get("who")
        if f_(st.get("rec")) < 0.05:
            return
        dev.setdefault("tray", {})["mimic"] = 1
        pr["reel"] = {"mask": who, "of": nid, "q": round(f_(st["rec"]), 2), "bad": bool(st.get("spoil"))}
        reh = pr.setdefault("reh", {})
        if who:
            reh[str(who)] = {"t": round(now, 1), "q": pr["reel"]["q"], "bad": pr["reel"]["bad"]}
        while len(reh) > REH_MAX:
            reh.pop(min(reh, key=lambda k: f_(reh[k].get("t"))))
        st["rec"] = 0.0
        H.devices.log(dev, "spoiled" if pr["reel"]["bad"] else "reel", 1 if pr["reel"]["bad"] else 0,
                      name=H.name_of(nid), mask=H.name_of(who) if who else "nobody")

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        dev["st"].update(rec=0.0, spoil=0)
        dev.setdefault("proc", {}).update(wrong=0.0, up=False)

    def restart(self, H, hive, dev, by=None, push=True):
        """A hive hand opens the lids and lets the veil down again; never the player's."""
        try:
            if not hive_hand(H, hive, by) or dev.get("broken"):
                return False
            dev["st"]["cov"] = 0
            dev.setdefault("proc", {})["up"] = False
            ECO.resume(dev, by, hive=hive)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: opening the mimic glass", who=(dev or {}).get("id"))
            return False

    def collect(self, H, hive, dev, by=None):
        goods = LG.collect(hive, dev)               # (UNVERIFIED for a tray key that is no stock: `mimic` is knowledge)
        if goods:
            (dev.get("proc") or {}).pop("reel", None)
            LG.gullet_put(hive, int(dev.get("deck", 1)), goods)
        return bool(goods)

    # ---------------------------------------------------------------------------------------- the player's hands
    def do_cover(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["cov"] = 1
        return True

    def do_wipe(self, H, hive, dev, slot, arg, by, conn):
        dev["st"].update(rec=0.0, spoil=0)
        return True

    def do_veil(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["up"] = True
        return True

    def do_catch(self, H, hive, dev, slot, arg, by, conn):
        who = ((dev.get("proc") or {}).pop("reel", None) or {}).get("mask")
        if who:
            self.slip(H, who)
        return True

    def vals(self, H, hive, dev, slot, n, sm):
        ah = (n.d.get("ahold") or {}) if n is not None else {}
        cm = (n.d.get("cmind") or {}) if n is not None else {}
        return {"blank": clamp(f_(ah.get("blank"), 0.0)) if n is not None else BLANK_BG, "up": bool((dev.get("proc") or {}).get("up")),
                "reel_on": bool((dev.get("tray") or {}).get("mimic")), "idle": not self.recording(dev), "covered": bool((dev.get("st") or {}).get("cov")),
                "masks": self._masks(H, dev), "face": {"brow": 0.3, "eyes": 0.5, "mouth": 0.3}}

    def _masks(self, H, dev):
        out = []
        for nid, r in ((dev.get("proc") or {}).get("reh") or {}).items():
            out.append({"who": H.name_of(nid), "how": "taught wrong" if r.get("bad") else "%d %%" % round(100 * f_(r.get("q")))})
        return out

    # ---------------------------------------------------------------------------------------- her mind
    def scores(self, c, d, cm, now):
        known = c["held_d"] > 0.5 * GH or c["st"].get("spoil")      # (she must first see what it wants of her)
        return {"answer": 0.35 + 0.25 * c["kind"] + 0.15 * c["outgoing"] - 0.3 * c["Ag"],
                "blank": 0.6 * d["resist"] + 0.3 * c["disciplined"],
                "spoil": 0.6 * d["resist"] + 0.4 * c["will"] + 0.2 * c["intellectual"] if known else -1.0,
                "watch": 0.2 + 0.35 * c["Cu"] + 0.2 * c["calm"],
                "endure": 0.25 + 0.4 * d["endure"] + 0.2 * c["tired"]}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        w, st = n.d.get("hollow_where"), c["st"]
        if st.get("cov"):
            n.mind.approach("fear", 0.1, 0.02, None, "the glass is shut and nothing is looking at me", w, now)
        elif st.get("mask"):
            n.mind.approach("discomfort", 0.25, 0.01, None, "being looked at by something that is learning how", w, now)

    def body_text(self, n, now):
        return "Your back is straight and your face is tired from being looked at."

    # ---------------------------------------------------------------------------------------- the panel (CONTROLS 4.1.9)
    controls = P.Controls(
        head=[W.gauge("reel", "Reel", src="st.rec", lo=0, hi=1, dec=2)],
        tabs={"held": [W.face("face", "The expression", regions=["brow", "eyes", "mouth"], src="fn:face"),
                       W.meter("blank", "Her blanking", src="fn:blank", lo=0, hi=1),
                       W.seq("out")],
              "machine": [W.list("masks", "Masks", cols=[("who", "Mask"), ("how", "Rehearsed")], src="fn:masks"),
                          W.lamp("drum", "Reel drum", {"turning": ("Turning", 0), "still": ("Still", 1), "full": ("A reel on it", 2)},
                                 src=lambda c: "full" if c.v["reel_on"] else "still" if c.v["idle"] else "turning"),
                          W.lock("drum"), W.dial("booth")]},
        dials=[Dial("booth", "Booth light", unit="x", hive=1.0, lim=0.2, step=0.1, dir=-1, tip="The light on the Mask's side. A Wright's service puts it back.")],
        verbs=[Verb("cover", "care", label="Cover the glass", when=lambda c: "Nobody sits here." if c.empty else "It is covered." if c.v["st.cov"] else None),
               Verb("wipe", "sabotage", label="Wipe the reel", hold=1.5, effect="stale:reel", alarm=Alarm(found=0.05), when=lambda c: None if f_(c.v["st.rec"]) > 0 else "The reel is blank."),
               Verb("veil", "release", on="slot", label="Lift the veil", hold=1.0, when=lambda c: "It is lifted." if c.v["up"] else None),
               Verb("free", "release", on="slot", label="Open the cuffs", fx="free", alarm=Alarm(now=0.35, why="freed"), when=lambda c: None if c.v["up"] else "Lift the veil first."),
               Verb("catch", "loot", label="Catch the reel", effect="take:mimic_reel:1", when=lambda c: None if c.v["reel_on"] else "No reel on the drum.")],
        seqs=[Seq("out", "release", "slot", "Free her", steps=[Step("veil", done=lambda v: v["up"]), Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["up"], why="Lift the veil first.")])],
        locks=[Lock("drum", "timing", "device", "The drum's turn", n=1, k=1, verb="catch", ok_text="The reel comes free.", bad_text="It snaps back.", tries=3, lock_s=30.0)],
        cos=[Cos("tint", "color", "Glass tint", "#203830")], presets={"Hive": {}, "Smoke": {"tint": "#303030"}, "Sea": {"tint": "#183048"}},
        overload=True, exposure=("held_s",), procedure=())
