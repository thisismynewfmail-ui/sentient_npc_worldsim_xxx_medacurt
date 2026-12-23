"""The Consoler (docs/hollow-kinds/consoler.md).  DRAFT: never imported, never run; written from the readings in runs/d5-consoler/notes.md.

  * The hive measured that fear spoils its work and that a frightened woman calms beside someone who holds an open hand over hers and hums.
    A game hour beside it: fear -0.15 (never under 0.2), stress -0.1 - half of that from the hand, half from the hum.
  * The hum teaches her: med.hush and med.calls (this hall's call) +0.02 a game hour, capped at 0.45; half with a plain hum, nothing in silence.
  * She may turn away (the will flag `turn`): its hand lifts and waits, the comfort is halved, the teaching falls to three tenths; when she has been
    calm for HAND_S clock seconds the hand comes back.
  * With a voice the Echo Cistern keeps and she loves, a reed of it stands in the throat (tray `voices`): the hum is in that voice (st.vc).
    She knows it: grief, a memory, a rumour that her kin is here.
Closed form over any step; every rate of med is the row's own."""
from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_text as PT
from . import social as SOC
from .dev_basic import from_spec
from .dev_cradle import dev_on, every, f_, fear_of, fresher, med_of, mirror, settle, sm_med, stamp
from .devices import Kind, lower_end, register, stepped

FEAR, FLOOR, STRESS = 0.15, 0.2, 0.1          # what an hour of it takes from her, and the fear it never goes under
DONE_FEAR = 0.25                              # the row's exit
HAND_S = 10.0                                 # how long she has been calm before the hand comes back, clock s
PLAIN, TURN_HUSH, TURN_COMFORT = 0.5, 0.7, 0.5
REED_H = 6.0                                  # a looted reed grows back in this many game hours, while an Echo Cistern works in the hive
SEAT = (-0.10, 0.46, 0.02)                    # HER SEAT in the device's frame (-z the way it faces, +x its right): the client's `seats` row, the same numbers


@register
@from_spec
class Consoler(Kind):
    kind = "consoler"

    # ---------------------------------------------------------------- the record
    def st0(self, dev):
        return {"hum": 0.0, "vc": 0, "hand": 0, "ph": 0}

    def body_at(self, dev, slot, n=None):
        """On the bench: the cell's floor centre, moved by SEAT in the device's own frame."""
        from .devices import DIRS
        from .dev_basic import yaw_of
        a, f = dev["a"], dev.get("f", 0)
        dx, dz = DIRS[f]                       # (local -z)
        rx, rz = -dz, dx                       # (local +x)
        x, h, z = SEAT
        return [a[0] + 0.5 + rx * x - dx * z, a[1] + h, a[2] + 0.5 + rz * x - dz * z], yaw_of(f)

    def rec(self, dev, nid):
        """What this session has asked of it (the player's easings) and when she last turned away; new for a new woman."""
        pr = dev.setdefault("proc", {})
        r = pr.get("her")
        if not isinstance(r, dict) or r.get("who") != nid:
            r = pr["her"] = {"who": nid, "plain": False, "sil": False, "lift": False, "turn_t": None, "known": False}
        return r

    # ---------------------------------------------------------------- the numbers, one place for both worlds
    def power(self, hive, dev):
        return ECO.rate(hive, dev) if ECO.running(dev) and dev_on(dev) else 0.0

    def turned(self, ah):
        """How far she has turned away, 0..1 (her mind's will flag; 0.2 of the women nobody watches)."""
        return clamp(KS.will(ah, "turn", self.sp["mind"]["bg"]["turn"]))

    def comfort(self, hive, dev, r, turn):
        """The share of its hourly comfort she gets: half the hand's, half the hum's, halved again by a turned back."""
        half = (0.0 if r["lift"] else 0.5) + (0.0 if r["sil"] else 0.5)
        return self.power(hive, dev) * half * (1.0 - TURN_COMFORT * turn)

    def teach(self, hive, dev, r, turn):
        """The share of its hourly teaching (hush, calls): none in silence, half with a plain hum, three tenths to a turned back."""
        return self.power(hive, dev) * (0.0 if r["sil"] else PLAIN if r["plain"] else 1.0) * (1.0 - TURN_HUSH * turn)

    def pattern(self, dev):
        """The call she learns here: her hall's (cantor.py reads an order's call as a hall's name).  OPEN: agree it with the Carillon's kind."""
        return str(dev.get("hall") or dev.get("room") or "call")

    def learn(self, dev, med, k, h):
        for key in ("hush", "calls"):
            row = self.sp["med"][key]
            if key == "hush":
                v = f_(med.get("hush"))
                med["hush"] = max(v, min(row["cap"], v + row["in"] * k * h))
            elif k > 0:
                c = med.get("calls")
                c = med["calls"] = c if isinstance(c, dict) else {}
                p = self.pattern(dev)
                v = f_(c.get(p))
                c[p] = max(v, min(row["cap"], v + row["in"] * k * h))

    # ---------------------------------------------------------------- the kept voice and its reed
    def voice(self, H, hive, nid):
        """The voice it can hum to her in: the lure kept for her ({"kin_of", "name", "rel"}), or None.
        TODO: also a captive with a kept voice she is close to (n.mind.rel / sm["kin"]), the strongest tie first."""
        row = (hive.get("lures") or {}).get(nid)
        return row if isinstance(row, dict) and row.get("voice") else None

    def echo_works(self, H, hive):
        return any(d.get("kind") == "echo" and not d.get("broken") and ECO.running(d) for d in H.devices.of_hive(hive))   # TODO: the real accessor

    def reed(self, H, hive, dev, dtc):
        """The reed in the throat: grown while an Echo Cistern works; a looted one takes REED_H game hours."""
        tr, pr = dev.setdefault("tray", {}), dev.setdefault("proc", {})
        if f_(tr.get("voices")) >= 1:
            pr["reed"] = 1.0
        elif self.echo_works(H, hive):
            pr["reed"] = min(1.0, f_(pr.get("reed")) + dtc / (REED_H * GAME_HOUR))
            if pr["reed"] >= 1.0:
                tr["voices"] = 1.0
        return f_(tr.get("voices")) >= 1

    # ---------------------------------------------------------------- what the browsers see
    def show(self, H, hive, dev, r, fear, now, kept):
        st, pw = dev["st"], self.power(hive, dev)
        st["hum"] = 0.0 if r is None or r["sil"] else round(clamp(0.4 + 0.6 * fear) * min(1.0, pw), 2)
        st["vc"] = int(bool(r and kept and not r["plain"] and not r["sil"] and f_((dev.get("tray") or {}).get("voices")) >= 1))
        away = r is None or r["lift"] or pw <= 0 or (r["turn_t"] is not None and now - r["turn_t"] < HAND_S)
        st["hand"] = 0 if away else 1

    # ---------------------------------------------------------------- a woman in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.rec(dev, None)
        self.rec(dev, n.id)
        mirror(n, med_of(n), now)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        med = med_of(n)
        if fresher(H, n, med):
            med = settle(H, n, now, now - f_(ah.get("last"), now))
        r, h, turn, evs = self.rec(dev, n.id), dtc / GAME_HOUR, self.turned(ah), []
        if turn > 0.5:
            if r["turn_t"] is None or now - r["turn_t"] >= HAND_S:
                H.devices.log(dev, "turned", name=n.name)
            r["turn_t"] = now
        k, fear = self.comfort(hive, dev, r, turn), fear_of(n)
        if fear > FLOOR:
            n.mind.emotions["fear"] = max(FLOOR, fear - FEAR * k * h)
        n.mind.stress = max(0.0, f_(n.mind.stress) - STRESS * k * h)
        self.learn(dev, med, self.teach(hive, dev, r, turn), h)
        kept = self.voice(H, hive, n.id)
        self.show(H, hive, dev, r, fear_of(n), now, kept)
        if dev["st"]["vc"] and not r["known"]:
            r["known"] = True
            evs.append("voice")
            SOC.learn(H, hive, n.id, "kin", s=0.9, who=(n.id, kept.get("kin_of")), now=now)
        self.phrase(H, dev, ah)
        mirror(n, med, now)
        return evs

    def phrase(self, H, dev, ah):
        """A phrase the player says through it: seen in the reeds (st.ph), written in the log.  The mind takes the word itself."""
        key = ah.get("phrase_ev")
        if key:
            dev["st"]["ph"] = (int(f_(dev["st"].get("ph"))) + 1) % 1000
            H.devices.log(dev, "spoke", phrase=PT.PHRASES.get(key, key))

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        self.show(H, hive, dev, self.rec(dev, n.id), fear_of(n), now, None)
        self.phrase(H, dev, ah)
        return []

    # ---------------------------------------------------------------- a woman out of it (sm: her index mirror)
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med, r = sm_med(sm), self.rec(dev, nid)
        self.learn(dev, med, self.teach(hive, dev, r, self.turned({})), dtc / GAME_HOUR)
        stamp(med, now)

    # ---------------------------------------------------------------- the device's own work, and the ways out
    def work(self, H, hive, dev, dtc, now):
        self.reed(H, hive, dev, dtc)
        if not any(dev["occ"]):
            self.show(H, hive, dev, None, 0.0, now, None)
        return stepped(dev)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        dev.setdefault("proc", {}).pop("her", None)

    def exit_t(self, H, hive, dev, slot, n, sm):
        """When it will be done with her at the hive's own rate (no easing lengthens it): her fear at the row's exit."""
        now = H.now()
        if n is None:
            return None                         # (out of the world only the cap ends it)
        rate = max(0.05, self.power(hive, dev))
        return now + max(0.0, fear_of(n) - DONE_FEAR) / (FEAR * rate) * GAME_HOUR

    def eased(self, H, hive, dev, slot):
        """A care verb never lengthens her stay (audit F4)."""
        nid = dev["occ"][slot] if slot is not None else next((w for w in dev["occ"] if w), None)
        n = H.s.npcs.active.get(nid) if nid else None
        t = self.exit_t(H, hive, dev, slot, n, None) if n is not None else None
        if t is not None:
            lower_end(H, nid, t, H.now())

    # ---------------------------------------------------------------- the player's hand
    def _set(self, H, hive, dev, slot, key):
        nid = next((w for w in dev["occ"] if w), None)
        r = self.rec(dev, nid)
        if r[key]:
            return False
        self.eased(H, hive, dev, slot)
        r[key] = True
        st = dev["st"]
        if key == "sil":
            st["hum"] = 0.0
        if key in ("sil", "plain"):
            st["vc"] = 0
        if key == "lift":
            st["hand"] = 0
        return True

    def do_plain(self, H, hive, dev, slot, arg, by, conn):
        return self._set(H, hive, dev, slot, "plain")

    def do_silence(self, H, hive, dev, slot, arg, by, conn):
        return self._set(H, hive, dev, slot, "sil")

    def do_lift(self, H, hive, dev, slot, arg, by, conn):
        return self._set(H, hive, dev, slot, "lift")

    def do_reed(self, H, hive, dev, slot, arg, by, conn):
        """The loot itself (the tray's reed) is the panel's; here the throat forgets it."""
        dev.setdefault("proc", {})["reed"] = 0.0
        dev["st"]["vc"] = 0
        return True

    # ---------------------------------------------------------------- her mind, the snapshot, the panel
    def scores(self, c, d, cm, now):
        F, stub, proud = f_(c.get("F")), f_(c.get("stub")), f_(c.get("proud"))
        return {"rigid": 0.35 + 0.8 * F, "turn": 0.7 * f_(d.get("resist")) + 0.4 * proud, "lean": 0.5 + 0.6 * F * (1.0 - stub),
                "weep": f_(d.get("despair")), "listen": f_(d.get("listen"))}

    def body_text(self, n, now):
        return "Your left sleeve lies in a soft cuff on the arm rest. The bench is warm. The thing beside you holds its open hand above yours."

    def snap(self, H, dev, slot, n, ah):
        return {"hn": int(dev["st"].get("hand") or 0)}

    def her(self, dev):
        nid = next((w for w in dev["occ"] if w), None)
        return self.rec(dev, nid) if nid else {"plain": False, "sil": False, "lift": False}

    def vals(self, H, hive, dev, slot, n, sm):
        r = self.her(dev)
        return {"hush_rate": self.sp["med"]["hush"]["in"], "plain": bool(r["plain"]), "silent": bool(r["sil"])}

    def exposure(self, H, hive, dev, slot, n, sm):
        nid = dev["occ"][slot]
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        row, h = self.sp["med"]["hush"], P.horizon_s(H, hive, dev, slot, self, n, sm) / GAME_HOUR
        return {"hush": max(0.0, min(row["cap"] - f_(med.get("hush")), row["in"] * self.teach(hive, dev, self.rec(dev, nid), 0.0) * h))}

    # controls: see draft/panel.md (written apart: the widget names are checked against panel.Wd there)
