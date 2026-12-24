"""What a machine does takes as long as it takes, and everybody near can see it done.

A button of a machine that is somebody (devices.py, dark.py, menu.use), somebody of the town at one (people.Use): what comes of it is settled at once, as it
always was - the coin is paid, the memory is out, there are two of them now.  But what one gets of that comes when the machine has got to it: the answer when it
has been wrung out, the card when it has been stamped, the new head when it has been built, layer on layer, in front of the other one.

    Ops.run(n, fn, call, ...)    call() does it.  Whatever it would say, show, hand over or make a noise with is kept, and let out at its moment
    {"t": "andop", "p": [x, y, z], "k": kind, "id": whose head, "fn", "arg", "v": which of its ways, "seed", "dur", "at": when it comes to it, "by", "bp", "x": {...}}
                                 to every browser: web/js/android/dev/ has the machine do it
    {"t": "andop", "p", "end": 1}   it has been stopped

With nobody watching (no browser connected) there is no waiting: it happens at once.
"""
import random

from ..core import errors

# (kind, button) or button -> how long it takes, when it comes to it, how many ways it has of doing it
TIMES = {
    # ---- the first twelve
    "find": (8.4, 6.4, 3), "news": (7.2, 5.0, 3), "collect": (7.6, 5.4, 2), "ease": (7.0, 4.4, 2), "seen": (6.4, 4.2, 3), "tell": (7.8, 4.6, 3), "pitch": (6.0, 3.0, 4), "log": (6.6, 4.6, 3),
    ("head_vendor", "drink"): (7.8, 6.0, 3), "snack": (8.2, 6.4, 3), "sing": (9.0, 2.2, 4),
    # ---- the second lot
    "time": (6.2, 4.2, 3), ("head_clock", "call"): (5.6, 3.8, 2), "look": (7.0, 5.0, 3), "groom": (11.0, 8.6, 3), "fortune": (10.4, 8.0, 3), "paper": (9.6, 7.8, 3), "notice": (11.0, 8.8, 2), "forecast": (7.4, 5.0, 3), "alarm": (9.0, 2.6, 2),
    ("head_switch", "call"): (8.8, 6.6, 3), "ask": (7.4, 5.2, 2), "examine": (10.4, 8.0, 3), "dress": (13.0, 10.4, 3), "open": (7.6, 5.6, 2), "who": (6.4, 4.4, 2), "mend": (12.0, 9.8, 3), "value": (8.0, 6.0, 3), "sell": (8.4, 6.2, 2), "lesson": (13.0, 9.0, 3),
    "confess": (8.4, 5.6, 2), "whisper": (8.0, 5.4, 2), "hymn": (12.0, 2.4, 3), "higher": (6.6, 4.8, 3), "lower": (6.6, 4.8, 3), "strike": (6.4, 2.2, 3), ("head_fountain", "drink"): (5.6, 2.2, 3), "wash": (6.4, 2.4, 2), "stoke": (9.0, 6.2, 2),
    ("head_boiler", "ease"): (7.0, 4.6, 2), "lullaby": (13.0, 3.0, 2), "story": (11.0, 3.4, 2), "game": (13.0, 10.0, 3), "tap": (5.4, 1.8, 3), ("head_tank", "feed"): (7.6, 4.0, 2), "pick": (7.4, 5.0, 2), "water": (7.6, 4.6, 2), "hat": (6.0, 3.6, 2),
    "pint": (9.0, 7.0, 3), "heard": (7.0, 4.8, 2), "toast": (9.6, 7.6, 3), "cook": (12.0, 9.8, 2), "dish": (11.0, 9.0, 3),
    # ---- the dark ones
    "distil": (15.0, 11.6, 3), "pour": (12.0, 8.6, 2), "shelf": (6.0, 4.2, 2), "cork": (6.0, 4.0, 2), "think": (9.0, 6.0, 2), "peek": (5.0, 2.8, 2), "lid": (8.0, 5.4, 2), "dial": (3.0, 1.6, 3), "mirror": (7.0, 4.4, 2), "ask6": (6.0, 4.0, 2),
    "rinse": (16.0, 12.4, 3), "copy": (24.0, 19.0, 3), "two": (7.0, 4.6, 2), "crank": (9.0, 3.2, 3), "tank": (5.0, 3.0, 2), "reel": (11.0, 4.0, 3), "card": (7.0, 4.8, 2), "bind": (9.0, 6.2, 2), "loose": (6.4, 4.0, 2), "nights": (9.0, 6.4, 2),
    "dreamt": (8.4, 5.4, 2), "breathe": (8.0, 2.4, 2), "count": (6.0, 3.8, 2), "be": (12.0, 8.8, 3), "self": (8.4, 5.4, 2), "unbe": (9.0, 6.0, 2), "come": (8.0, 2.6, 2), "hush": (5.6, 3.2, 2), "true": (6.4, 4.2, 2),
    "tally": (7.0, 4.8, 2), "me": (10.0, 7.6, 2), "mark": (6.0, 3.6, 2), "put": (9.0, 6.0, 2), "supper": (9.4, 4.0, 2), "what": (7.0, 4.8, 2), ("head_vat", "feed"): (9.0, 5.4, 2), "graft": (13.0, 10.0, 2), "names": (7.6, 4.8, 3),
    "burn": (11.0, 7.4, 2), "body": (12.0, 8.0, 2), "read": (8.0, 5.0, 2), "next": (7.0, 4.8, 2), "still": (7.0, 4.2, 2), "quota": (7.0, 4.2, 2), "ease2": (7.0, 4.2, 2), "idle": (7.0, 4.8, 2), "played": (9.0, 4.4, 2), "about": (9.0, 5.4, 2),
    "eyes": (6.6, 4.0, 2), "slogan": (9.0, 6.4, 2), "tear": (9.0, 7.0, 2), "pray": (8.0, 5.0, 2), "truth": (7.0, 4.8, 2), "borrow": (9.0, 6.6, 2), "repay": (8.4, 6.0, 2), "howlong": (6.4, 4.4, 2), "plead": (11.0, 8.6, 2), "accuse": (11.0, 8.4, 2),
    "word": (7.0, 5.0, 2), "weave": (13.0, 10.6, 3), "lining": (13.0, 10.6, 2), "felt": (7.0, 4.8, 2), "wipe": (5.0, 1.6, 2), "soles": (6.4, 4.4, 2), "line": (9.0, 6.4, 2), "cord": (5.6, 2.6, 3), "shot": (7.0, 5.0, 2),
    "copy_down": (9.0, 6.0, 2), "mean": (7.0, 4.8, 2), "decode": (11.0, 8.4, 2), "askall": (9.6, 5.8, 2), "howmany": (7.4, 4.8, 2), "sever": (11.0, 7.4, 2), "listen": (8.4, 5.6, 2), "tellthem": (8.0, 4.6, 2), "callthem": (8.0, 4.6, 2),
    "play": (13.0, 2.4, 3), "note": (2.6, 0.5, 2), "sentry": (6.4, 4.2, 2), "till": (4.6, 2.8, 2),
    # ---- what a head is put into and taken out of; the press; the cradle
    "mount": (4.6, 3.4, 3), "crush": (12.0, 8.6, 3), "repair": (12.0, 10.0, 3),
}
AT_ONCE = {"market", "note"}                                             # (a book to look in, a key under a finger: nothing to wait for)
# what somebody of the town does at one (devices.serve): which of its buttons that is
SERVES = {"head_fountain": "drink", "head_boiler": "ease", "head_vendor": "drink", "head_beer": "pint", "head_range": "dish", "head_toaster": "toast", "head_mirror": "look", "head_mender": "mend", "head_examiner": "dress", "head_confessor": "confess",
          "head_jukebox": "sing", "head_organ": "hymn", "head_teller": "fortune", "head_press": "paper", "head_arcade": "higher", "head_striker": "strike", "head_tutor": "lesson", "head_chess": "game", "head_clock": "time", "head_cradle": "lullaby",
          "head_appraiser": "value", "head_tank": "tap", "head_planter": "water", "head_plinth": "tell", "cortex_terminal": "find", "head_merry": "crank", "head_dreadful": "reel", "head_still": "distil", "head_saint": "pray", "head_pawn": "borrow",
          "head_dreamer": "nights", "head_threnody": "play", "head_scraper": "wipe", "head_vane": "forecast", "head_sign": "pitch", "head_hatstand": "hat", "head_switch": "call", "head_breather": "breathe", "head_judge": "plead", "head_loom": "lining",
          "head_furnace": "body", "head_trough": "put", "head_litany": "askall", "head_understudy": "be", "head_safe": "open", "head_intercom": "log", "head_turnstile": "log", "head_lamp": "seen", "head_scarecrow": "seen"}
NOTED = {"peek", "breathe", "stoke", "still", "collect", "put", "burn", "body", "quota", "ease2", "mark", "copy_down", "wipe", "wash", "borrow", "repay", "sentry", "note", "supper", "hush"}      # what these come to is only told, never said aloud


def times(kind, fn):
    return TIMES.get((kind, fn)) or TIMES.get(fn) or (6.0, 4.0, 2)


class Ops:
    def __init__(self, dv):
        self.dv = dv
        self.on = {}                     # cell -> what is going on there: {t0, end, outs: [[when, what]], fn, id}
        self.force = None                # (tests: True, as if somebody were watching)
        self.no = False                  # it has refused (beg, pay)
        self.x = None                    # what the browser has to know besides: the function that does it says (show)
        self.rng = random.Random()

    @property
    def slow(self):
        return self.force if self.force is not None else bool(getattr(self.dv.s.app, "clients", None))

    def show(self, **kw):
        """(called by whatever is being done: the look of the new head, what is in the glass)"""
        if self.x is not None:
            self.x.update(kw)

    def held(self, by):
        """What whoever is at the machine has in their hand: its kind, for the browser to put there."""
        s = self.dv.s
        if by is None or by == s.player.id:
            it = s.player.held()
        else:                                                           # (somebody of the town, or another android: they have the name of it in their hand)
            n = self.dv.mgr.active.get(by)
            it = getattr(n, "held", None)
        return it.get("k") if isinstance(it, dict) else it if isinstance(it, str) else None

    def busy(self, n):
        at = n.ad.get("at")
        q = self.on.get(tuple(at["p"])) if at else None
        return q if q and q["end"] > self.dv.mgr.now() else None

    def tell(self, cell, kind, fn, aid=None, by=None, dur=None, **x):
        """Something for the machine to do that nothing comes of: it closes on a neck, it lets go of one."""
        d, due, ways = times(kind, fn)
        p = self.dv.mgr.entity_pos(by) if by else None
        self.dv.s.app.broadcast({"t": "andop", "p": [int(v) for v in cell], "k": kind, "id": aid, "fn": fn, "arg": None, "v": self.rng.randrange(ways), "seed": self.rng.randrange(1 << 20), "dur": round(dur or d, 2),
                                 "at": round(due if dur is None else dur * due / d, 2), "by": by, "bp": [round(v, 2) for v in p] if p else None, "x": x})

    def run(self, n, fn, call, arg=None, by=None):
        """call() does it; everybody sees it done.  How long that takes, or 0 when there was nothing to see."""
        at = n.ad.get("at") if n is not None else None
        if not at or not self.slow or fn in AT_ONCE or self.x is not None:
            call()
            return 0.0
        return self.at(tuple(at["p"]), at["m"], fn, call, aid=n.id, arg=arg, by=by)

    def at(self, cell, kind, fn, call, aid=None, arg=None, by=None):
        dv = self.dv
        dur, due, ways = times(kind, fn)
        outs, queue0 = [], len(dv.queue)
        had = self.held(by)                                             # (what was in the hand that pressed it: it may be gone the moment after)
        self.no, self.x = False, {}
        try:
            with _Held(dv, outs, self.x):
                call()
        finally:
            x, self.x = self.x, None
        if self.no or not outs or all(k == "note" for k, _ in outs) and fn not in NOTED:
            for _, f in outs:                                           # (it would not: what there was to say about that is said now)
                f()
            return 0.0
        now = dv.mgr.now()
        for q in dv.queue[queue0:]:                                     # (a line that was to come a little after)
            q[0] += due
        if had:
            x.setdefault("h", had)
        L, said = [], 0
        for k, f in outs:
            t = due if k in ("fx", "note") else due + 0.5 if k == "give" else due + 2.8 * said if k == "say" else dur
            said += k == "say"
            L.append([now + t, f])
        L.sort(key=lambda q: q[0])
        if cell in self.on:
            self.stop(cell, tell=False)
        p = dv.mgr.entity_pos(by) if by else None
        self.on[cell] = {"t0": now, "end": now + dur, "outs": L, "fn": fn, "id": aid, "k": kind}
        dv.s.app.broadcast({"t": "andop", "p": list(cell), "k": kind, "id": aid, "fn": fn, "arg": arg, "v": self.rng.randrange(ways), "seed": self.rng.randrange(1 << 20), "dur": dur, "at": due, "by": by,
                            "bp": [round(v, 2) for v in p] if p else None, "x": x})
        return dur

    def stop(self, cell, tell=True):
        """It is stopped in the middle: whatever it had is let go of, and nothing more is said."""
        q = self.on.pop(tuple(cell), None)
        if q is None:
            return
        for _, f in q["outs"]:
            if getattr(f, "goods", False):
                f()
        if tell:
            self.dv.s.app.broadcast({"t": "andop", "p": list(cell), "end": 1})

    def step(self, now):
        for cell, q in list(self.on.items()):
            while q["outs"] and q["outs"][0][0] <= now:
                _, f = q["outs"].pop(0)
                try:
                    f()
                except Exception:
                    errors.report("a machine, at %s" % q["fn"])
            if now >= q["end"] and not q["outs"]:
                if self.on.get(cell) is q:
                    del self.on[cell]


class _Held:
    """While something is being decided: whatever is said, shown, told or handed over is put by, in its order, and nobody hears of it yet."""

    def __init__(self, dv, outs, x):
        self.dv, self.outs, self.x = dv, outs, x

    def __enter__(self):
        dv, outs, x = self.dv, self.outs, self.x                        # (x: the browser gets to know what is coming, so that it can be made in front of one)
        m, mgr, app = dv.m, dv.mgr, dv.s.app
        self.put = [(mgr, "say"), (m, "notify"), (dv, "give"), (app, "broadcast"), (m.menu, "push")]
        self.was = [(o, k, o.__dict__.get(k, _NO)) for o, k in self.put]
        say, notify, give, broadcast, push = (getattr(o, k) for o, k in self.put)

        def keep(kind, f, goods=False):
            if goods:
                f = _goods(f)
            outs.append((kind, f))

        def _say(n, text, *a, **kw):
            x.setdefault("w", str(text)[:140])
            keep("say", lambda: say(n, text, *a, **kw))

        def _notify(conn, text, *a, **kw):
            keep("note", lambda: notify(conn, text, *a, **kw))

        def _give(conn, it):
            if it is not None:
                x.setdefault("it", {k: it[k] for k in ("k", "v", "look", "body", "q") if it.get(k) is not None})
                keep("give", lambda: give(conn, it), True)

        def _broadcast(msg):
            if msg.get("t") == "fx" and msg.get("kind") == "andr":
                x.setdefault("fx", {k: v for k, v in msg.items() if k not in ("t", "kind", "id", "pos")})
                return keep("fx", lambda: broadcast(msg))
            return broadcast(msg)

        def _push(n, *a, **kw):
            keep("push", lambda: push(n, *a, **kw))
        for (o, k), f in zip(self.put, (_say, _notify, _give, _broadcast, _push)):
            o.__dict__[k] = f
        return self

    def __exit__(self, *e):
        for o, k, v in self.was:
            if v is _NO:
                o.__dict__.pop(k, None)
            else:
                o.__dict__[k] = v
        return False


_NO = object()


class _goods:
    """(something handed over: it is theirs whatever becomes of the machine)"""
    goods = True

    def __init__(self, f):
        self.f = f

    def __call__(self):
        return self.f()


__all__ = ["Ops", "TIMES", "SERVES", "times"]
