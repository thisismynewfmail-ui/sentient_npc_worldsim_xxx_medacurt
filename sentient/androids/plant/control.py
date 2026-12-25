"""The room in the middle of a great works, and the desk in it: every machine in the house, every belt, everybody on it.

  Desk.open     somebody sits down at it: {"t": "plant_desk", "a": "open", ...} - what there is (labels, ways of working, what can be asked for now, cameras)
  Desk.live     twice a second while they sit there: what each machine is at, who is where, what has been made, what has happened
  Desk.op       {"t": "plant_op", "op": "d_...", ...}: what the desk can do.  All of it is done to the same plant everybody else is in: a machine that is
                told to go by steps goes by steps for whoever is lying in it

  WAYS   the ways a machine has of doing what it does: left alone it draws one each time; told to, it keeps to it
  NOW    what can be asked of one besides: not to wait for the sixth, to let the wagon go, to breathe

Those who work there have seen people sit in that chair before (staff.py `saw`: "desk").  They like it.  It is only when somebody is let go that they do not.
"""
from . import cargo as C
from . import grand as GR
from . import stations as S
from . import stations2 as S2

WAYS = {
    "scale": [("weigh", "once"), ("weigh_twice", "twice, to be sure")],
    "rigger": [("hook", "straight up"), ("hook_turn", "turned about on the way"), ("hook_one", "by one arm first")],
    "strapper": [("strap", "brow, then jaw"), ("strap_jaw", "by the jaw"), ("strap_blind", "over the eyes")],
    "bleeder": [("bleed", "at the hip"), ("bleed_high", "at the throat"), ("bleed_two", "both taps at once")],
    "assessor": [("scan", "a look"), ("scan_slow", "a long look"), ("scan_twice", "and then once more")],
    "peeler": [("peel", "jets"), ("peel_steam", "steam"), ("peel_brush", "wire")],
    "facelift": [("lift", "in one pull"), ("lift_slow", "slowly"), ("lift_twice", "let it slip, and pull again")],
    "facering": [("dry", "as they come"), ("dry_smile", "smiling"), ("dry_weep", "weeping")],
    "tailor": [("beat", "six blows"), ("beat_quick", "nine, quickly"), ("beat_twice", "and over again")],
    "wheel": [("round", "to the line"), ("twice", "once round for nothing"), ("wrong", "to the wrong one first")],
    "rosette": [("turn_saw", "saws"), ("turn_shear", "shears"), ("turn_wrench", "wrenches")],
    "unmaker": [("arms_first", "arms first"), ("legs_first", "legs first"), ("corners", "corner to corner"), ("any", "anyhow")],
    "gutter": [("gut", "on the hook"), ("gut_hand", "by the handful"), ("gut_drum", "straight on the drum")],
    "voicer": [("draw", "in one draw"), ("draw_long", "drawn out"), ("draw_catch", "with a catch in it")],
    "choir": [("tune", "from below"), ("tune_flat", "flat, then up"), ("tune_sharp", "sharp, then down")],
    "oculist": [("eyes_lr", "left, then right"), ("eyes_rl", "right, then left")],
    "reader": [("read", "from the beginning"), ("read_fast", "at a gallop"), ("read_back", "backwards")],
    "quorum": [("seat", "seated"), ("seat_slow", "lowered"), ("seat_quarrel", "with an argument")],
    "grip": [("shake", "a handshake"), ("crush", "till one of them gives")],
    "row": [("cast", "reaching"), ("cast_wave", "waving"), ("cast_fist", "in fists")],
    "stringer": [("string", "one at a time"), ("string_quick", "quickly"), ("string_snap", "till they snap")],
    "maypole": [("plait", "in and out"), ("plait_back", "the other way about"), ("plait_catch", "with a stumble")],
    "truing": [("run", "running"), ("run_skip", "skipping"), ("run_dance", "dancing")],
    "crank": [("build", "in step"), ("build_kick", "with a kick in it")],
    "spreader": [("lay", "laid"), ("lay_tilt", "tilted"), ("lay_hard", "pressed down hard")],
    "calender": [("roll", "rolled"), ("roll_slow", "slowly"), ("roll_back", "rolled back, and in again")],
    "kiln": [("fire", "bright"), ("fire_black", "black"), ("fire_crack", "crazed")],
    "chandelier": [("lower", "down"), ("lower_stop", "stopping just over it"), ("lower_turn", "turning"), ("lower_slow", "slowly")],
    "magpie": [("swoop", "carried"), ("swoop_shake", "shaken"), ("swoop_lose", "dropping one")],
    "skip": [("haul", "steady"), ("haul_jerk", "in jerks"), ("haul_slip", "slipping back once")],
    "jaw": [("crush", "at once"), ("crush_slow", "slowly"), ("crush_tease", "almost, and up again")],
    "shredder": [("feet", "feet first"), ("side", "sideways"), ("catch", "with a catch in it")],
    "drop": [("drop", "dropped"), ("drop_spin", "spun first"), ("drop_late", "after a while")],
    "compactor": [("xzy", "sides, back, lid"), ("zxy", "back, sides, lid"), ("yxz", "lid, sides, back")],
    "crucible": [("dip", "dipped"), ("dip_slow", "slowly"), ("dip_stop", "stopping at the knees")],
    "ladle": [("pour", "poured"), ("pour_slop", "slopping"), ("pour_thin", "in a thread")],
    "quench": [("dunk", "in and out"), ("dunk_long", "held under")],
    "forge": [("arm", "into an arm"), ("leg", "into a leg")],
    "assize": [("show", "held up"), ("show_turn", "turned about"), ("show_close", "held close to the glass"), ("show_drop", "let fall, and caught")],
    "boiler": [("burn", "shovelled"), ("burn_choke", "choking on it")],
    "packer": [("crate", "four nails"), ("crate_bent", "five, one of them bent"), ("crate_twice", "stamped twice")],
    "dock": [("load", "set down"), ("load_swing", "swung"), ("load_drop", "dropped")],
}
NOW = {
    "scale": [("bell", "Ring for the next")],
    "wheel": [("line:a", "All to the first line"), ("line:b", "All to the second"), ("line:c", "All to the third"), ("line:", "As it pleases")],
    "chandelier": [("now", "Down, with as many as there are")],
    "magpie": [("now", "Pick up what is there")],
    "choir": [("play", "Let me hear them")],
    "quorum": [("now", "Shut the jar as it is"), ("hush", "Quiet in there")],
    "maypole": [("now", "Begin with what there is")],
    "crank": [("now", "Begin with what there is")],
    "truing": [("now", "Run it")],
    "boiler": [("stoke", "Stoke it")],
    "lungs": [("blow", "Breathe")],
    "dock": [("leave", "Send the wagon")],
    "recruit": [("now", "Put another one together")],
    "tank": [("drain", "Let it down a little")],
    "well": [("flare", "Make it flare")],
    "crucible": [("flare", "Make it flare")],
    "facering": [("face", "Have them all look this way")],
    "row": [("clench", "Have them all take hold")],
    "tip": [("now", "Have a cart in")],
}
# what each of them is at (staff.py Tend, staff2.py Ways), as somebody sees it who only has a lens
DOING = {"lever": "has a hand on a lever", "watch": "watching", "taunt": "talking to somebody who cannot leave", "prod": "prodding somebody", "toy": "has hold of somebody's foot", "gossip": "talking behind a hand", "visitor": "has seen a visitor",
         "round": "going round", "sweep": "sweeping", "mock": "doing an impression of somebody", "fire": "looking into the fire", "knock": "knocking on a cube", "polish": "polishing somebody", "rite": "standing very still", "run_it": "running the house",
         "tannoy": "speaking to all of them", "judge": "judging", "shovel": "shovelling", "dangle": "hanging over somebody", "swing": "crossing overhead", "snip": "snipping", "whet": "whetting its shears", "haul": "carrying limbs", "toss": "throwing limbs",
         "peer": "looking into somebody's eye", "words": "taking down last words", "read_out": "reading them out", "prowl": "on the prowl", "bark": "barking at somebody", "sniff": "has found somebody", "conduct": "conducting", "glean": "picking up what fell",
         "pester": "pulling at somebody's toes", "try_on": "trying on a face", "fit_one": "fitting a face", "horn": "sounding the horn", "chalk": "writing on the slate"}
LEVELS = [(24, "T", "The top of the house"), (12, "M", "The upper floor"), (0, "G", "The street"), (-12, "F", "The fire")]
# where there is nobody any more when it has done
ENDS = {"lattice", "jaw", "shredder", "crucible", "quorum", "calender", "chandelier", "compactor"}
SHORT = {"basic": "b", "fembot": "f", "nandroid": "n", "labor": "l", "tracked": "t", "errand": "o"}


class Desk:
    def __init__(self, ps):
        self.ps = ps
        self.key = self.sid = None                            # the works whose desk somebody is at
        self.t = 0.0
        self.sat = 0.0

    @property
    def m(self):
        return self.ps.m

    @property
    def s(self):
        return self.ps.m.s

    def console(self, p):
        return next((k for k, s in p.st.items() if s["k"] == "console"), None)

    # ------------------------------------------------------------------ sitting down, and getting up
    def open(self, conn, p):
        sid = self.console(p)
        if sid is None:
            return False
        first = self.key != p.key
        self.key, self.sid, self.sat = p.key, sid, self.m.now()
        self.s.player.open = {"kind": "plant", "pos": [round(v) for v in self.s.player.pos]}
        self.s.send(conn, self.all(p))
        self.live(p)
        if first:
            self.ps.staff.saw(p, "desk", self.s.player.id)
        return True

    def close(self):
        self.key = None

    def step(self, dt):
        if self.key is None:
            return
        p = self.ps.all.get(self.key)
        if p is None or not p.near or not self.s.player.body.alive or not self.at(p):
            self.close()
            self.s.app.broadcast({"t": "plant_desk", "a": "close"})
            return
        self.t -= dt
        if self.t <= 0:
            self.t = 0.5
            self.live(p)

    def at(self, p):
        return self.s.player.gamemode == "creative" or self.ps.reach(p, self.sid, self.s.player.pos)

    # ------------------------------------------------------------------ what there is
    def all(self, p):
        from .staff import BEATS
        L = p.lay
        st = []
        for k, s in p.st.items():
            q, d = L.st[k], S.KIND[s["k"]]
            w, dd = (q["w"], q["d"]) if q["f"] % 2 == 0 else (q["d"], q["w"])
            st.append({"id": k, "k": s["k"], "label": d["label"], "words": d["words"], "x": q["x"], "h": q["h"], "z": q["z"], "w": w, "d": dd, "hi": q["hi"], "ways": WAYS.get(s["k"], []), "now": NOW.get(s["k"], [])})
        ed = [{"id": e["id"], "k": e["k"], "v": e["v"], "a": e.get("a"), "b": e.get("b"), "pts": [[round(v, 1) for v in q] for q in e["pts"]]} for e in L.ed.values() if not e.get("hide")]
        cams = [[n, [round(v, 2) for v in p.pl.p(*e)], [round(v, 2) for v in p.pl.p(*t)]] for n, e, t in getattr(L, "cams", ())]
        return {"t": "plant_desk", "a": "open", "key": p.key, "name": p.name, "w": L.w, "d": L.d, "rot": p.pl.rot, "org": [round(v, 2) for v in p.pl.p(0, 0, 0)], "st": st, "ed": ed, "cams": cams, "levels": [q for q in LEVELS if q[0] in L.levels()],
                "said": S2.SAID, "wares": {k: v[2] for k, v in S2.WARES.items()}, "beats": {b[0]: b[3] if len(b) > 3 else b[0] for b in BEATS.get(L.name, ())}, "void": list(getattr(L, "void", ())), "pod": list(GR.POD) if L.name == "grand" else []}

    def live(self, p):
        now = self.m.now()
        st = {}
        for k, s in p.st.items():
            r = s["runs"][0] if s["runs"] else None
            st[k] = [1 if s["on"] else 0, len(s["runs"]), len(s["hold"]), len(s["out"]), s["n"], round(s.get("pace", 1.0), 2), 1 if s.get("hand") else 0, 1 if s.get("broken") else 0, r["name"] if r else "", round(r["t"] / max(0.1, r["dur"]), 2) if r else 0,
                     self.next_beat(r), s.get("way") or "", self.gauge(p, s)]
        units = []
        for c in p.c.values():
            aid = c.get("aid")
            if not aid:
                continue
            sm = self.m.mgr.index.get(aid) or {}
            units.append([c["id"], sm.get("first") or c.get("nm"), SHORT.get(sm.get("acls"), "b"), c.get("grade") or "", c["at"][1] if len(c["at"]) > 1 else "", 1 if c.get("by") == self.s.player.id else 0, "free" if c.get("spare") else c.get("fate") or "", 1 if c.get("bare") else 0, c["k"]])
        out = {"t": "plant_desk", "a": "live", "key": p.key, "run": p.run, "st": st, "units": units, "sp": p.sp, "count": p.count_, "judge": p.judge, "rate": getattr(p, "rate", 1.0), "steam": round(getattr(p, "steam", 1.0), 2),
               "routes": getattr(p, "routes", {}), "orders": getattr(p, "orders", {}), "wares": getattr(p, "wares", {}), "stock": p.stock, "log": [[round(now - t, 1), k, w, round(t, 1)] for t, k, w in list(p.log)[-40:]], "staff": self.staff(p), "ask": self.asking(p),
               "calls": getattr(p, "calls", [])[-4:]}
        self.s.app.broadcast(out)

    @staticmethod
    def next_beat(r):
        if not r or r["i"] >= len(r["b"]):
            return ""
        return r["b"][r["i"]][1]

    @staticmethod
    def gauge(p, s):
        """[what it is full of, how much, of how much]: for the bar under its name."""
        k = s["k"]
        if k == "crucible":
            return ["steel", round(s.get("bath", 30.0)), 160]
        if k == "well":
            return ["steel", round(s.get("bath", 200.0)), 320]
        if k == "boiler":
            return ["fire", round(s.get("fuel", 60.0)), 100]
        if k == "tank":
            return ["blue", round(s.get("lv", 70.0)), 100]
        if k == "quorum":
            return ["minds", len(s.get("in") or ()), 8]
        if k == "choir":
            return ["pipes", len(s.get("pipes") or ()), 8]
        if k == "chandelier":
            return ["hooks", len(s["hold"]) + (1 + len(s.get("with") or ()) if s["runs"] else 0), 6]
        if k == "dock":
            return ["wagon", len(s.get("load") or ()), 24]
        if k == "bay":
            return ["limbs", len(s["hold"]), 13]
        if k == "crank":
            return ["legs", len(s["hold"]), 6]
        if k == "maypole":
            return ["bobbins", len(s["hold"]), 3]
        if k == "row":
            return ["arms", len(s["runs"]), 8]
        if k == "facering":
            return ["faces", len(s["runs"]), 10]
        if k == "rosette":
            return ["arms", len(s["runs"]), 6]
        if k == "recruit":
            return ["wait", round(max(0.0, 100 - s.get("wait", 40.0))), 100]
        return None

    def staff(self, p):
        out = []
        for n in self.ps.staff.here(p):
            x, h, z = p.pl.back(*n.pos)
            br = self.s.npcs.brains.get(n.id)
            cur = getattr(br, "current", None)
            what = DOING.get(getattr(cur, "at_", None) or "") or getattr(cur, "label", "") or ""
            out.append([n.id, n.d["first"], n.ad["works"][1], round(x, 1), round(h, 1), round(z, 1), what, n.label()])
        return out

    def asking(self, p):
        """Whoever is at the glass: who they are, and what would be done with them by rule."""
        s = p.st.get("assize")
        if not s or not s["runs"]:
            return None
        r = s["runs"][0]
        c = p.c.get(r["c"] or "")
        said = any(b[1] == "say" for b in r["b"][:r["i"]])
        if c is None or said or r["t"] < 2.0:
            return None
        return dict(self.who(p, c), wait=1 if s.get("asks") else 0, left=round(max(0.0, 40.0 - (p.now() - s["asks"])), 1) if s.get("asks") else None, rule=c.get("to"))

    def who(self, p, c):
        """Everything the house knows about one of them."""
        out = self.ps.card(p, c)
        w = C.Who(self.m, c["aid"]) if c.get("aid") else None
        if w:
            a = w.app()
            out.update({"head": a.get("head"), "body": a.get("body"), "outfit": a.get("outfit"), "model": w.d.get("model") or "", "sex": (w.d.get("phen") or {}).get("sex", "f"), "nerve": round(w.nerve(), 2), "kg": C.kilos(c, w), "by": p.giver(c) if c.get("by") else None,
                        "thinks": p.memory_of(w), "hist": [q[1] for q in (w.ad.get("hist") or ())[-4:]], "spare": bool(c.get("spare")), "fate": c.get("fate"), "mute": bool(w.ad.get("mute")), "bare": bool(c.get("bare"))})
        return out

    # ------------------------------------------------------------------ what it does
    def op(self, conn, p, msg):
        """True: it was the desk's."""
        op, sid, arg = str(msg.get("op") or ""), str(msg.get("id") or ""), msg.get("arg")
        if not op.startswith("d_"):
            return False
        if self.key != p.key or not self.at(p):
            return True
        op, pl, s = op[2:], self.s.player, p.st.get(sid)
        fn = getattr(self, "_" + op, None)
        if fn is None:
            return True
        try:
            fn(conn, p, s, sid, arg, pl)
        except (TypeError, ValueError, KeyError):
            return True
        self.live(p)
        return True

    @staticmethod
    def num(v, lo, hi):
        v = float(v)
        return max(lo, min(hi, v)) if v == v else lo

    def _look(self, conn, p, s, sid, arg, pl):
        """What there is to know of one of them."""
        c = p.c.get(str(arg))
        if c is not None:
            self.s.send(conn, dict(self.who(p, c), t="plant_desk", a="who", key=p.key))

    def _on(self, conn, p, s, sid, arg, pl):
        if s is not None:
            p.switch(sid, bool(arg), pl.id)

    def _kind(self, conn, p, s, sid, arg, pl):
        """All of a kind of them."""
        for k, q in p.st.items():
            if q["k"] == sid:
                p.switch(k, bool(arg), pl.id)

    def _floor(self, conn, p, s, sid, arg, pl):
        for k, q in p.st.items():
            if abs(p.lay.st[k]["h"] - float(sid)) < 6.0 and q["k"] not in ("console", "mains"):
                p.switch(k, bool(arg), pl.id)

    def _power(self, conn, p, s, sid, arg, pl):
        if bool(arg) != p.run:
            self.ps.stop(conn, p)

    def _pace(self, conn, p, s, sid, arg, pl):
        if s is not None:
            v = round(self.num(arg, 0.25, 2.5), 2)
            if abs(v - 1.0) < 0.03:
                s.pop("pace", None)
            else:
                s["pace"] = v
            p.tell("st", sid, p.view_st(s))

    def _hand(self, conn, p, s, sid, arg, pl):
        if s is not None:
            if arg:
                s["hand"] = 1
            else:
                s.pop("hand", None)
                s.pop("go", None)
            p.tell("st", sid, p.view_st(s))

    def _go(self, conn, p, s, sid, arg, pl):
        if s is not None:
            s["hand"], s["go"] = 1, 1

    def _way(self, conn, p, s, sid, arg, pl):
        if s is not None:
            if arg and any(q[0] == arg for q in WAYS.get(s["k"], ())):
                s["way"] = str(arg)
            else:
                s.pop("way", None)

    def _speed(self, conn, p, s, sid, arg, pl):
        """How fast a belt or a rail goes; sid "": all of them."""
        v = round(self.num(arg, 0.0, 2.2), 2)
        for e in [sid] if sid in p.e else list(p.e) if sid == "" else ():
            if abs(v - 1.0) < 0.03:
                p.sp.pop(e, None)
            else:
                p.sp[e] = v
        p.tell("sp", p.sp)

    def _eject(self, conn, p, s, sid, arg, pl):
        if s is not None and s["k"] not in ("well", "magpie", "dock", "recruit", "console", "mains"):
            self.ps.eject(conn, p, sid, at=p.landing(sid) if hasattr(p, "landing") else None)
            p.book("hand", "%s was made to let go of what was in it" % S.KIND[s["k"]]["label"])

    def _routes(self, conn, p, s, sid, arg, pl):
        if sid in getattr(p, "routes", {}):
            p.routes[sid] = round(self.num(arg, 0, 100))
            if not any(p.routes.values()):
                p.routes[sid] = 1

    def _orders(self, conn, p, s, sid, arg, pl):
        if sid in getattr(p, "orders", {}):
            p.orders[sid] = round(self.num(arg, 0, 100))

    def _rate(self, conn, p, s, sid, arg, pl):
        p.rate = round(self.num(arg, 0.0, 2.5), 2)

    def _judge(self, conn, p, s, sid, arg, pl):
        p.judge = "hand" if arg == "hand" else "rule"
        p.book("hand", "whoever has the desk is at the Window" if p.judge == "hand" else "the Window goes by the rule again")
        if p.judge == "hand":
            self.ps.staff.saw(p, "judging", pl.id)

    def _decide(self, conn, p, s, sid, arg, pl):
        q = self.asking(p)
        if p.decide(str(arg), pl.id):
            if arg == "free":
                self.ps.staff.saw(p, "spared", pl.id)
            else:
                self.ps.staff.saw(p, "judged", pl.id, arg)
            if q and q.get("aid"):
                n = self.m.person(q["aid"])
                if n is not None and not n.body.unconscious:
                    n.mind.adjust(pl.id, like=0.5 if arg == "free" else -0.6, trust=0.4 if arg == "free" else -0.7, familiarity=0.1)

    def _fate(self, conn, p, s, sid, arg, pl):
        """One of them, wherever they are: this is what is to be done with them when they get to the Window."""
        c = p.c.get(sid)
        if c is None or c["k"] != "unit":
            return
        c.pop("spare", None)
        c.pop("fate", None)
        if arg == "free":
            c["spare"] = 1
        elif arg in S2.SAID:
            c["fate"] = str(arg)

    def _spare(self, conn, p, s, sid, arg, pl):
        """Let down, there and then; or, when a machine has hold of them, the moment it has done with them (grandflow.py, step)."""
        c = p.c.get(sid)
        if c is None or not c.get("aid"):
            return
        if p.fast(c) and p.st[c["at"][1]]["k"] in ENDS:                                    # (there would be nothing to let down afterwards)
            p.snatch(c)
            return self.let_down(p, c, pl.id, 2)
        if p.fast(c):
            c["spare"], c["let"] = 2, pl.id
            w = p.who(c)
            return self.s.send(conn, {"t": "plant_desk", "a": "let", "key": p.key, "id": c["id"], "nm": w.first if w else c.get("nm") or "", "now": 0})
        self.let_down(p, c, pl.id)

    def let_down(self, p, c, by=None, how=1):
        cid, by = c["id"], by or c.get("let")
        n = p.free(c, by=by)
        if n is None:
            return None
        whole = n.form() == "whole"
        p.book("free", ("%s was let down, and is standing on the floor" if whole else "%s was taken out of it, what there is of them, and is lying on the floor") % n.d["first"])
        self.ps.staff.saw(p, "spared", by)
        if not n.body.unconscious:
            from .. import persona as AP
            n.ad["own"] = None
            AP.say(self.m.mgr, n, "p_spared", force=True)
            n.mind.feel("joy", 1.0, by, "the hook opened, and I was standing on the floor" if whole else "it stopped, and somebody had put me on the floor", None, self.m.now())
            if by:
                n.mind.adjust(by, like=0.5, trust=0.5, familiarity=0.1)
        self.s.app.broadcast({"t": "plant_desk", "a": "let", "key": p.key, "id": cid, "aid": n.id, "nm": n.d["first"], "now": how, "whole": int(whole)})
        return n

    def _call(self, conn, p, s, sid, arg, pl):
        if hasattr(p, "call"):
            p.call(arg, pl.id)

    def _now(self, conn, p, s, sid, arg, pl):
        if s is None or not s["on"] or not p.run or not any(q[0] == arg for q in NOW.get(s["k"], ())):
            return
        k, arg = s["k"], str(arg)
        if arg == "bell":
            p.newcomer("whole", at="in" + sid[-1] if "in" + sid[-1] in p.e else None)
        elif arg.startswith("line:"):
            if arg[5:]:
                s["line"] = arg[5:]
            else:
                s.pop("line", None)
        elif arg == "now":
            s["since"], s["wait"], s["press"] = 999.0, 0.0, 1
        elif arg == "play" and not s["runs"] and s.get("pipes"):
            p.start(s, None, "x", "play", 9.0, [(1.0, "up", None), (2.0, "chord", 0), (3.6, "chord", 1), (5.2, "chord", 2), (6.8, "chord", 3)])
        elif arg == "hush":
            s["say"] = 240.0
            p.mumble(s, "q_hush")
        elif arg == "stoke" and not s["runs"]:
            p.start(s, None, "x", "stoke_fast", 6.0, [(1.2, "open", None), (2.2, "shovel", None), (3.4, "shovel", None), (5.0, "close", None)])
        elif arg == "blow":
            s["blow"] = round(p.now() + 20.0, 1)
            for q in p.st.values():
                if q["k"] == "boiler":
                    q["fuel"] = max(0.0, q.get("fuel", 60.0) - 2.0)
            p.steam = min(1.0, getattr(p, "steam", 1.0) + 0.15)
            p.tell("cue2", sid, "blow", 20.0)
        elif arg == "leave" and not s["runs"] and s.get("load"):
            s["since"] = 0.0
            p.start(s, None, "x", "leave", 19.0, [(1.0, "bell", None), (2.6, "gate", None), (4.4, "go", None), (10.0, "gone", None), (13.0, "new", None), (17.0, "shut", None)])
        elif arg == "drain":
            s["lv"] = max(8.0, s.get("lv", 70.0) - 22.0)
            p.tell("st", sid, p.view_st(s))
        elif arg in ("flare", "face", "clench"):
            p.tell("cue2", sid, arg, 6.0)
        p.book("hand", "%s: %s" % (S.KIND[k]["label"], next(q[1] for q in NOW[k] if q[0] == arg).lower()))


__all__ = ["Desk", "WAYS", "NOW", "LEVELS"]
