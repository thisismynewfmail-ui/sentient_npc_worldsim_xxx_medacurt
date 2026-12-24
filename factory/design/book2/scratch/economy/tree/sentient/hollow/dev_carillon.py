"""The Calling Carillon (docs/hollow-kinds/carillon.md; selection.md `carillon`): sixteen bone tubes on a ring of vertebrae
over the Bell-Well, struck from a pinned drum.  A fixture: it holds nobody, and it makes nothing but walks.

What it does, and what that does:

    the drum's day    six patterns ring at their hours of every shift (ROUNDS): work and sleep as the shift turns, the
                      arches, the ring, the troughs and the station only in a hive that has such a place to call to
    teaching          whoever lies in a Hush Cradle (or sits by a Consoler) while a pattern hangs in the air learns it:
                      med.calls[pattern] +0.04 a game hour (+0.02), for EAR_H game hours after each time it rings
    forgetting        every pattern anybody carries fades by 0.15 a game day anywhere else in the hive, and by 0.35 a day
                      from the hour she is free (settle): three days out, the bells are only bells
    calling           the Cantor's orders with a `call`: a Keeper at the stand asks for the pattern (play), it rings, and
                      the hushed who know it well enough get up and go (castes v2: HollowCall, HollowCalled).  Each grille
                      opened for one of them costs the sap line 0.002
    a dry line        with the sap under 0.25 no grille lifts: its rounds ring and teach, but it calls nobody (bar)
    silence           wedged, spindle locked, no power, broken, or the alarm at 0.4: it does not sound, the orders lose
                      their `call`, and Keepers lead by hand (feeding goes on as ever: F-12)
    noise             a scrambled drum, or a pattern with so much as one stroke on a muffled tube: it rings, nobody knows
                      it, nobody learns it, nobody comes

Nobody answers under hush 0.35 or a strength of 0.3 (answer); and no control of the player's rings it.  Who gets up is
who can: held on this deck, awake, no Keeper on his way to her (kept); nobody else is counted, promised or paid for.  A round
of the drum's day teaches and moves nobody: only an order does.

dev["proc"]: t (the clock time worked up to), rings [[pattern, t], ...] (readable, for teaching), last {"pat", "hall", "t",
"n", "ok"}, still (the alarm's one round has rung), spin_t (the spindle's catch holds until then), rows (the player's
pins), n_called, n_noise.
"""
import math
import weakref

from ..core import errors
from . import alloc as A
from . import economy as ECO
from . import kindspec as KS
from . import panel_text as T
from . import route as ROUTE
from .devices import Kind, hive_hand, register, stepped      # (first: it loads every kind, whoever imports this module)
from .dev_basic import from_spec
from . import dev_cradle as DCR
from .dev_cradle import clamp, f_, fx
from .panel import Alarm, ArgSpec, Controls, Cos, Lock, Seq, Step, Verb, ensure_clues
from .panel import Wd as W

GH, DAY = KS.GAME_HOUR, KS.GAME_DAY
TUBES = 16
GROUPS = 6                  # the drum's six bands of pins: the lock's columns, each its own stretch of the ring
STROKES = 12                # a peal's longest sequence (fx.js strikes at most this many, one every 0.45 s)
HUSH_MIN = 0.35             # below it the bells are only bells (audit; cantor.HUSH_CALL)
CALL_MIN = 0.3              # a pattern learned less than this moves nobody's feet
ANSWER = 0.3                # she gets up over this
ALARM_STILL = 0.4           # the hive at this alarm: one round of stillness, then no bells
TEACH = {"cradle": 0.04, "consoler": 0.02}      # strength a game hour, while a pattern hangs in the air
EAR_H = 4.0                 # game hours a pattern hangs in the ears of someone lying in the hush
FORGET = 0.15               # strength a game day, anywhere else in the hive
FORGET_FREE = 0.35          # ... and once she is free (integration 3.9: gone within three days of her release)
SAP = 0.002                 # a grille lifted for a woman who walks alone
STEP = 25.0                 # clock s: teaching and forgetting go in steps of this (half a game hour)
STEPS = 128                 # ... at most this many a call (a longer absence in longer steps)
SPIN_S = 60.0               # the drum pulls its spindle out of the catch after this long
CLAIM_S = 90.0              # a Keeper's claim on an order holds this long (castes v2: may_call)
NOISE_FRESH = 60.0          # clock s: an old round is not heard late
TELL = (("work", "Work"), ("sleep", "Sleep"), ("arches", "The arches"), ("ring", "The ring"), ("troughs", "The troughs"),
        ("station", "The station"), ("stillness", "Stillness"))
NAME = dict(TELL)
PATTERNS = tuple(p for p, _ in TELL)
CALLING = PATTERNS[:-1]     # stillness calls nobody anywhere
# whose places each pattern calls to; every other kind is reached through the arches
PLACES = {"work": ("loom", "galley", "yoke", "galvanic", "lattice", "mirrorhands", "ignition", "lung", "stepmill", "dynamo",
                   "organ", "inmost"),
          "sleep": ("cradle", "berth", "shelfward", "somnarium", "cocoon", "consoler", "orchard", "arbour", "vigil"),
          "ring": ("carousel", "drover"), "troughs": ("vine",), "station": ("throatway",)}
PAT_OF = {k: p for p, ks in PLACES.items() for k in ks}
# the drum's own day: game hours into each shift
ROUNDS = ((0.0, "work"), (0.5, "sleep"), (2.0, "arches"), (3.0, "ring"), (4.0, "troughs"), (5.5, "station"))
WHERE = {"work": "the looms and the oars", "sleep": "the cradles and the shelves", "arches": "the arches",
         "ring": "the hub", "troughs": "the vines", "station": "the throatway", "stillness": "where they stand"}
SHORT = {"work": "looms, oars", "sleep": "cradles", "arches": "arches", "ring": "hub", "troughs": "vines", "station": "throatway",
         "stillness": "nowhere"}
FREE, CAUGHT, HUSHED = 0, 1, 2      # st.still: the drum turns; its spindle is caught; the alarm's stillness


# ====================================================================== the patterns
def _seed(hive):
    v = (hive or {}).get("seed")
    if isinstance(v, int) and not isinstance(v, bool):
        return v
    x = 7
    for ch in str((hive or {}).get("id") or "h"):
        x = (x * 131 + ord(ch)) & 0x7FFFFFFF
    return x


def _mix(*xs):
    h = 2166136261
    for x in xs:
        h = ((h ^ (int(x) & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
        h ^= h >> 13
    return h


_BANK = {}


def rows_of(hive):
    """{pattern: its six bands of pins}: this hive's own, the same for ever - three or four pins a row, any two rows at
    least two pins apart."""
    s = _seed(hive)
    got = _BANK.get(s)
    if got is None:
        got, used = {}, []
        for i, p in enumerate(PATTERNS):
            k = 0
            while True:
                bits = _mix(s, i, k) % 64
                row = [bool(bits >> j & 1) for j in range(GROUPS)]
                k += 1
                if 2 <= sum(row) <= 4 and all(sum(a != b for a, b in zip(row, u)) >= 2 for u in used):
                    break
            used.append(row)
            got[p] = row
        if len(_BANK) > 64:
            _BANK.clear()
        _BANK[s] = got
    return got


def seq_of(hive, pat, rows=None):
    """The tubes a pattern strikes, in order (0..15): each pinned band strikes in its own stretch of the ring, twice
    round."""
    row = (rows or rows_of(hive)).get(pat)
    if row is None:
        return []
    s, out = _seed(hive), []
    on = [j for j in range(GROUPS) if row[j]]
    for turn in range(2):
        for j in on:
            lo, hi = j * TUBES // GROUPS, (j + 1) * TUBES // GROUPS
            out.append(lo + _mix(s, PATTERNS.index(pat), j, turn) % (hi - lo))
    return out[:STROKES]


def pattern_of(hive, order):
    """The pattern that calls for an order (or None): by the kind of the place she is to go to."""
    if not isinstance(order, dict):
        return None
    if order.get("call") in CALLING:
        return order["call"]
    dev = ((hive or {}).get("devices") or {}).get(order.get("to"))
    return PAT_OF.get((dev or {}).get("kind"), "arches")


def strength(med, pat):
    c = (med or {}).get("calls")
    return clamp(f_(c.get(pat))) if isinstance(c, dict) else 0.0


def answer(hush, known, resist=0.0, fear=0.0):
    """How strongly she answers, 0..1 (ECONOMY 5.8): nothing at all under hush 0.35 or a strength of 0.3."""
    if hush < HUSH_MIN or known < CALL_MIN:
        return 0.0
    return clamp(1.2 * known * (hush - 0.2) - 0.4 * max(0.0, resist) - 0.3 * max(0.0, fear))


def enough(hush, resist=0.0, fear=0.0):
    """The strength over which a pattern moves her (answer > ANSWER, solved for what she knows); 2: none would."""
    if hush < HUSH_MIN:
        return 2.0
    return max(CALL_MIN - 1e-9, (ANSWER + 0.4 * max(0.0, resist) + 0.3 * max(0.0, fear)) / (1.2 * (hush - 0.2)))


def answer_of(H, hive, nid, pat):
    """The same for one of the hive's women, in the world (castes v2's own reading when it is there: one truth) or out."""
    n = H.s.npcs.active.get(nid)
    if n is None:
        med = (H.s.npcs.index.get(nid) or {}).get("med")
        return answer(f_((med or {}).get("hush")), strength(med, pat))
    settle(n.d, H.now())
    try:
        from . import alien_actions as AA
        fn = getattr(AA, "call_answer", None)
        if fn is not None:
            return f_(fn(n, pat))
    except Exception:
        errors.report("a Hollow device: who answers the Carillon", who=nid)
    med = n.d.get("med") or {}
    em = getattr(n.mind, "emotions", None) or {}
    hold = n.d.get("ahold") or {}
    return answer(f_(med.get("hush")), strength(med, pat), f_(hold.get("resist")), f_(em.get("fear")))


def _deck(hive, dev):
    d = dev.get("deck")
    return d if isinstance(d, int) and not isinstance(d, bool) else ROUTE.deck_of(hive, dev["a"])


def kept(H, hive, deck, nid, o, now):
    """What keeps this woman from getting up for bells on that deck, whatever she knows, in a word for the panel (None:
    nothing does): out of the world, not held, unconscious, walking already, on another deck; and by her order (o, or
    None), a failing body, which is carried, or a Keeper on his way to her.  The same rule as castes v2's may_call."""
    n = H.s.npcs.active.get(nid)
    if n is None or not getattr(n, "alive", True):
        return "not here"
    if not n.d.get("ahold"):
        return "loose"
    if getattr(n.body, "unconscious", False):
        return "out cold"
    if getattr(n, "hv_called", False):
        return "on her way"
    if ROUTE.deck_of(hive, n.pos) != deck:
        return "too far"
    if o:
        if str(o.get("why")).startswith("failing"):
            return "carried"
        by = o.get("by")
        if by and by in H.s.npcs.active and now - f_(o.get("bt")) < CLAIM_S:
            return "led"
    return None


def those_up(H, hive, dev, due, pat, now):
    """The orders whose women get up for this pattern now: the most urgent CALL_MAX of those in reach, if they answer."""
    deck = _deck(hive, dev)
    can = sorted((o for o, _ in due if kept(H, hive, deck, o.get("id"), o, now) is None), key=lambda o: (-f_(o.get("prio")), str(o.get("id"))))
    return [o for o in can[:A.CALL_MAX] if answer_of(H, hive, o["id"], pat) > ANSWER]


def _framework_forgets():
    """Has the framework's own drift taken the learned calls over (WP-28: dev_cradle.OUT, fade)?  Then they fade there."""
    return "calls" in DCR.OUT, hasattr(DCR, "fade")


def settle(d, now):
    """What a woman who got away (d: her record or n.d) has forgotten since: every pattern FORGET_FREE a game day from the
    hour of her release (was_taken.back) to now, or to the hour she was taken again.  Reckoned from the clock, so it is
    the same however seldom anybody looks; was_taken.calls_t is the hour it is settled to.
    # until wp28: dev_cradle.fade does this for every field of her med, from the framework"""
    wt = d.get("was_taken") if isinstance(d, dict) else None
    med = d.get("med") if isinstance(d, dict) else None
    calls = med.get("calls") if isinstance(med, dict) else None
    if not isinstance(wt, dict) or not isinstance(calls, dict) or not calls or _framework_forgets()[1]:
        return
    back = f_(wt.get("back"), None)
    if back is None:
        return
    tk = d.get("taken")
    end = min(now, max(back, f_(tk.get("t"), back))) if isinstance(tk, dict) else now
    since = max(back, f_(wt.get("calls_t"), back))
    if end > since:
        _fade(calls, FORGET_FREE * (end - since) / DAY)
        wt["calls_t"] = round(end, 2)


def _fade(calls, by):
    for p in list(calls):
        v = f_(calls[p]) - by
        if v > 1e-4:
            calls[p] = round(v, 5)
        else:
            del calls[p]


_HEARD = weakref.WeakKeyDictionary()          # {the manager: {device id: (clock time, captives, what heard() found)}}


def heard(H, hive, dev, now):
    """What the hive's captives make of the bells: ([(hush, id, calls)] the deepest first, {pattern: best known},
    {pattern: how many would get up for it: they know it, and nothing keeps them (kept)}).  Everybody is asked once a clock second at most: an open panel reads five times."""
    book = _HEARD.setdefault(H, {})
    got, who = book.get(dev.get("id")), hive.get("captives") or ()
    if got and 0.0 <= now - got[0] < 1.0 and got[1] == len(who):
        return got[2]
    hear, know, moved = [], dict.fromkeys(CALLING, 0.0), dict.fromkeys(CALLING, 0)
    idx, act, deck = H.s.npcs.index, H.s.npcs.active, _deck(hive, dev)
    given = {o.get("id"): o for o in hive.get("orders") or () if isinstance(o, dict)}
    for nid in who:
        o = act.get(nid)
        med = (o.d.get("med") if o is not None else (idx.get(nid) or {}).get("med")) or {}
        hush, calls = f_(med.get("hush")), med.get("calls")
        if not isinstance(calls, dict) or not calls:
            if hush >= 0.05:
                hear.append((hush, nid, {}))
            continue
        hear.append((hush, nid, calls))
        need = 2.0
        if hush >= HUSH_MIN and kept(H, hive, deck, nid, given.get(nid), now) is None:
            need = enough(hush, f_((o.d.get("ahold") or {}).get("resist")), f_((getattr(o.mind, "emotions", None) or {}).get("fear")))
        for p, v in calls.items():
            if type(v) is not float:
                v = f_(v)
            if p in know:
                if v > know[p]:
                    know[p] = v
                if v > need:
                    moved[p] += 1
    hear.sort(key=lambda x: (-x[0], x[1]))
    book[dev.get("id")] = (now, len(who), (hear, know, moved))
    return hear, know, moved


# ====================================================================== can it sound, and does it make sense
def proc_of(dev):
    pr = dev.get("proc")
    if not isinstance(pr, dict):
        pr = dev["proc"] = {}
    return pr


def silent(hive, dev, now):
    """Why it cannot sound now, or None."""
    st = dev.get("st") or {}
    if dev.get("broken"):
        return "broken"
    if st.get("wedge") or not ECO.running(dev):
        return "wedged"
    if now < f_((dev.get("proc") or {}).get("spin_t"), -1e18):
        return "locked"
    if f_(hive.get("alarm")) >= ALARM_STILL:
        return "alarm"
    if ECO.power_factor(hive, dev) <= 0.0:
        return "dark"
    return None


def garbled(hive, dev, pat, now):
    """Would nobody know the pattern: the drum scrambled, or any stroke of it on a muffled tube?"""
    if ECO.locked_out(hive, dev, now):
        return True
    muf = int(f_((dev.get("st") or {}).get("muf")))
    return bool(muf) and any(muf >> t & 1 for t in seq_of(hive, pat))


def dry(hive):
    """Is the sap line too low to lift a grille?  Then nobody is called; the rounds ring and teach all the same."""
    return ECO.is_v2(hive) and f_(((hive.get("eco") or {}).get("line") or {}).get("sap")) < A.CALL_SAP


def bar(hive, dev, pat, now):
    """Why this pattern would bring nobody if it were asked for now (None: it would): the one rule of what it does (play),
    what it hands to the Keepers (work) and what the panel promises (vals)."""
    return silent(hive, dev, now) or ("dry" if dry(hive) else "noise" if garbled(hive, dev, pat, now) else None)


def scr_of(dev):
    """A scrambled drum's key (st.scr): 1, and twice the eighteen places of its three rows as the hand left them, the first the
    lowest bit; so the drum in the world wears them.  Rows nobody set stay empty."""
    rows = proc_of(dev).get("rows")
    flat = [bool(x) for r in rows for x in r][:3 * GROUPS] if isinstance(rows, list) and all(isinstance(r, list) for r in rows) else []
    return 1 | sum(2 << i for i, x in enumerate(flat) if x)


def still_of(hive, dev, now):
    """What holds the drum (st.still; the wedge, the dark and a break have their own keys)."""
    if dev.get("broken"):
        return FREE
    if now < f_((dev.get("proc") or {}).get("spin_t"), -1e18):
        return CAUGHT
    return HUSHED if f_(hive.get("alarm")) >= ALARM_STILL else FREE


def rounds(hive):
    """The rounds this hive's drum is pinned for: a pattern calls only where the hive has a place for it."""
    have = {d.get("kind") for d in (hive.get("devices") or {}).values() if isinstance(d, dict)}
    out = []
    for at, p in ROUNDS:
        if p in ("work", "sleep", "arches") or any(k in have for k in PLACES[p]):
            out.append((at, p))
    return out


def rounds_between(hive, t0, t1):
    """[(clock time, pattern)] of the drum's day in (t0, t1]."""
    out, rs = [], rounds(hive)
    for n in range(A.shift_n(t0), A.shift_n(t1) + 1):
        s = A.shift_start(n)
        for at, p in rs:
            t = s + at * GH
            if t0 < t <= t1:
                out.append((t, p))
    return out


def next_round(hive, now):
    got = rounds_between(hive, now, now + A.SHIFT_H * GH)
    return got[0] if got else None


def orders_for(H, hive, pat=None):
    """The Cantor's orders that wait for the bells (for this pattern)."""
    out = []
    for o in hive.get("orders") or ():
        if isinstance(o, dict) and o.get("call") and isinstance(o.get("id"), str):
            p = pattern_of(hive, o)
            if pat is None or p == pat:
                out.append((o, p))
    return out


def kin_of(hive):
    """Who lies where they learn: [(nid, strength a game hour)]."""
    out = []
    for d in (hive.get("devices") or {}).values():
        r = TEACH.get(d.get("kind")) if isinstance(d, dict) else None
        if r and not d.get("broken"):
            out.extend((nid, r) for nid in d.get("occ") or () if nid)
    return out


def _med(H, nid):
    """Her med: the live one in the world, else the index's."""
    n = H.s.npcs.active.get(nid)
    if n is not None:
        return n.d.setdefault("med", {})
    sm = H.s.npcs.index.get(nid)
    m = sm.get("med") if isinstance(sm, dict) else None
    return m if isinstance(m, dict) else None


@register
@from_spec
class Carillon(Kind):
    kind = "carillon"

    def st0(self, dev):
        return {"wedge": 0, "muf": 0, "scr": 0, "call": 0, "still": 0, "clue": 0}

    def pins(self, H, hive, dev, lid):
        """The drum lock's three rows: the hive's three busiest patterns."""
        r = rows_of(hive)
        return [list(r[p]) for p in PATTERNS[:3]]

    def amb(self, H, hive, dev, rec, now):
        last = (dev.get("proc") or {}).get("last")
        if isinstance(last, dict):
            rec["bell"] = {"pat": last.get("pat"), "hall": last.get("hall"), "t": last.get("t")}

    # ------------------------------------------------------------------ the peal
    def _ring(self, H, hive, dev, pat, t, now, n=0):
        """The striker goes round: heard, seen, remembered.  True when the pattern could be told."""
        st, pr = dev.setdefault("st", {}), proc_of(dev)
        ok = not garbled(hive, dev, pat, t)
        muf = int(f_(st.get("muf")))
        rows = None
        if ECO.locked_out(hive, dev, t) and isinstance(pr.get("rows"), list):
            rows = dict(rows_of(hive))
            for p, r in zip(PATTERNS, pr["rows"]):
                rows[p] = r
        seq = seq_of(hive, pat, rows)
        st["call"] = (int(f_(st.get("call"))) + 1) % 100000
        pr["last"] = {"pat": pat, "hall": dev.get("hall") or "bell_well", "t": round(t, 1), "n": int(n), "ok": ok}
        if ok and pat in CALLING:
            pr["rings"] = [r for r in pr.get("rings") or () if t - f_(r[1]) < EAR_H * GH + STEP] + [[pat, round(t, 2)]]
        elif not ok:
            pr["n_noise"] = int(f_(pr.get("n_noise"))) + 1
        if now - t <= NOISE_FRESH:
            pos = dev.get("peal") or [dev["a"][0] + 0.5, dev["a"][1] + 6, dev["a"][2] + 0.5]
            fx(H, {"t": "fx", "kind": "hollow_peal", "pos": [round(f_(v), 2) for v in pos], "pat": pat,
                   "seq": [s for s in seq if not muf >> s & 1]}, pos)
            if not ok:
                H.devices.log(dev, "noise", 1)
        return ok

    def play(self, H, hive, dev, pattern, by=None):
        """A Keeper at the stand asks for a call (castes v2: HollowCall).  pattern: one of CALLING, or an order's own
        `call`.  True: it rang and could be told; False: nobody will come, lead them by hand.  Never the player's."""
        try:
            now = H.now()
            if not hive_hand(H, hive, by):
                return False
            if pattern not in CALLING:
                pattern = next((p for o, p in orders_for(H, hive) if o.get("call") == pattern), "arches")
            due = orders_for(H, hive, pattern)
            why = bar(hive, dev, pattern, now)
            if why and why != "noise":
                self._by_hand(due)
                return False
            up = 0 if why else len(those_up(H, hive, dev, due, pattern, now))
            ok = self._ring(H, hive, dev, pattern, now, now, up)
            if ok and up:
                pr = proc_of(dev)
                pr["n_called"] = int(f_(pr.get("n_called"))) + up
                ECO.draw_line(hive, "sap", SAP * up)
            if ok:
                H.devices.log(dev, "call", pattern=NAME[pattern], n=up)
            else:
                self._by_hand(due)
            H.devices.touch(dev, now=True)
            return ok
        except Exception:
            errors.report("a Hollow device: the Carillon called", who=(dev or {}).get("id"))
            return False

    @staticmethod
    def _by_hand(orders):
        for o, _ in orders:
            o["call"] = None

    # ------------------------------------------------------------------ its time
    def work(self, H, hive, dev, dtc, now):
        st, pr = dev.setdefault("st", {}), proc_of(dev)
        was = f_(pr.get("t"), now - max(0.0, f_(dtc)))
        if was > now or now - was > max(0.0, f_(dtc)) + 4 * DAY:
            was = now - max(0.0, f_(dtc))
        # 1. the drum's own pins again when the lockout is over; the spindle out of its catch
        out = ECO.locked_out(hive, dev, now)
        st["scr"] = scr_of(dev) if out else 0
        if not out:
            pr.pop("rows", None)
        if "spin_t" in pr and now >= f_(pr["spin_t"]):
            pr.pop("spin_t")
        if not isinstance(st.get("clue"), dict):        # (the drum wears its own pins before any panel opens: the devices' publishing
            ensure_clues(H, hive, dev)                  # cuts a clue only where the record has none, and this row's begins as 0)
        # 2. the alarm: one round of stillness, then none until it is over
        alarm = f_(hive.get("alarm")) >= ALARM_STILL
        if alarm and not pr.get("still"):
            pr["still"] = True
            if not dev.get("broken") and not st.get("wedge") and ECO.running(dev) and ECO.power_factor(hive, dev) > 0 \
                    and "spin_t" not in pr:
                self._ring(H, hive, dev, "stillness", now, now)
        elif not alarm:
            pr.pop("still", None)
        st["still"] = still_of(hive, dev, now)
        # 3. the drum's day, the teaching and the forgetting, in even steps from where it stopped
        n = int((now - was + 1e-6) // STEP)
        if n > 0:
            for o in list(H.s.npcs.active.values()):      # (who got away forgets too, wherever she is in the world)
                if o.d.get("was_taken"):
                    settle(o.d, now)
            size = STEP if n <= STEPS else STEP * math.ceil(n / STEPS)
            due = rounds_between(hive, was, was + n * STEP)
            why, t, end = silent(hive, dev, now), was, was + n * STEP
            taught = kin_of(hive)
            while t < end - 1e-6:
                t1 = min(end, t + size)
                if not why:
                    for at, p in due:
                        if t < at <= t1:
                            self._ring(H, hive, dev, p, at, now)
                self._minds(H, hive, taught, pr, t, t1)
                t = t1
            pr["t"] = round(end, 3)
        else:
            pr["t"] = round(was, 3)
        # 4. it cannot call: those who wait for the bells are led by hand
        self._by_hand([x for x in orders_for(H, hive) if bar(hive, dev, x[1], now)])
        return stepped(dev)

    def _minds(self, H, hive, taught, pr, t0, t1):
        """What the last (t1 - t0) clock seconds did to what everybody knows."""
        air = {}
        for p, t in pr.get("rings") or ():
            a, b = max(t0, f_(t)), min(t1, f_(t) + EAR_H * GH)
            if b > a:
                air.setdefault(p, []).append((a, b))
        share = {p: _union(v) / GH for p, v in air.items()}
        in_hush = {}
        for nid, r in taught:
            in_hush[nid] = max(r, in_hush.get(nid, 0.0))
        if share:
            for nid, r in in_hush.items():
                med = _med(H, nid)
                if med is None:
                    continue
                calls = med.get("calls")
                if not isinstance(calls, dict):
                    calls = med["calls"] = {}
                for p, hrs in share.items():
                    calls[p] = round(min(1.0, f_(calls.get(p)) + r * hrs), 5)
        if _framework_forgets()[0]:
            return
        for nid in hive.get("captives") or ():
            calls = None if nid in in_hush else (_med(H, nid) or {}).get("calls")
            if calls and isinstance(calls, dict):
                _fade(calls, FORGET * (t1 - t0) / DAY)

    # ------------------------------------------------------------------ the hive's hands
    def restart(self, H, hive, dev, by=None):
        """A Wright draws the wedge out of the striker."""
        if not hive_hand(H, hive, by) or dev.get("broken") or (ECO.running(dev) and not (dev.get("st") or {}).get("wedge")):
            return False
        ECO.resume(dev, by, hive=hive)
        dev["st"]["wedge"] = 0
        proc_of(dev).pop("spin_t", None)
        dev["st"]["still"] = still_of(hive, dev, H.now())
        H.devices.touch(dev, now=True)
        return True

    def tune(self, H, hive, dev, by=None):
        """A Wright cuts the muffles off the tubes, one after another."""
        if not hive_hand(H, hive, by) or dev.get("broken") or not (dev.get("st") or {}).get("muf"):
            return False
        dev["st"]["muf"] = 0
        H.devices.touch(dev, now=True)
        return True

    # ------------------------------------------------------------------ the player's
    def do_spindle(self, H, hive, dev, slot, arg, by, conn):
        proc_of(dev)["spin_t"] = round(H.now() + SPIN_S, 2)
        dev["st"]["still"] = CAUGHT

    def do_wedge(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["wedge"] = 1
        proc_of(dev).pop("spin_t", None)
        dev["st"]["still"] = still_of(hive, dev, H.now())
        self._by_hand(orders_for(H, hive))
        H.devices.log(dev, "wedged", 1)

    def do_muffle(self, H, hive, dev, slot, arg, by, conn):
        i = int(f_(arg, -1))
        muf = int(f_(dev["st"].get("muf")))
        if not 0 <= i < TUBES or muf >> i & 1:
            return "That chime is muffled."
        dev["st"]["muf"] = muf | 1 << i

    def do_pins(self, H, hive, dev, slot, arg, by, conn):
        flat = [bool(x) for r in arg for x in (r if isinstance(r, (list, tuple)) else (r,))] if isinstance(arg, (list, tuple)) else []
        if len(flat) == 3 * GROUPS:
            proc_of(dev)["rows"] = [flat[i * GROUPS:(i + 1) * GROUPS] for i in range(3)]
        dev["st"]["scr"] = scr_of(dev)

    # ------------------------------------------------------------------ what the panel reads
    def vals(self, H, hive, dev, slot, n, sm):
        now, st, pr = H.now(), dev.get("st") or {}, dev.get("proc") or {}
        muf, why = int(f_(st.get("muf"))), silent(hive, dev, now)
        scr = ECO.locked_out(hive, dev, now)
        free = [i for i in range(TUBES) if not muf >> i & 1]
        rows = rows_of(hive)
        shown = dict(rows)
        if scr and isinstance(pr.get("rows"), list):
            shown.update(zip(PATTERNS, pr["rows"]))
        due, ahead = orders_for(H, hive), rounds_between(hive, now, now + A.SHIFT_H * GH)
        nxt = None
        if due:
            pat = due[0][1]
            same = [o for o, p in due if p == pat]
            to = ((hive.get("devices") or {}).get(same[0].get("to")) or {}).get("kind")
            place = (KS.SPECS.get(to) or {}).get("label") or WHERE[pat]
            nxt = (pat, place, "when a Keeper asks for it", [(o, pat) for o in same])
        else:
            r = ahead[0] if ahead else None
            if r:
                nxt = (r[1], WHERE[r[1]], "in " + T.held_words(r[0] - now), None)
        # what stops it: an order answers to the whole rule (bar); a round only has to sound, and with a dry line it still teaches
        noise = bool(nxt) and garbled(hive, dev, nxt[0], now)
        stop = (bar(hive, dev, nxt[0], now) if nxt and nxt[3] else None) or why or ("noise" if noise else "dry" if dry(hive) else None)
        hear, know, moved = heard(H, hive, dev, now)
        moved = dict(moved)
        for p in CALLING:                               # (nobody walks to noise, on a dry line, or to a drum that cannot ring)
            if moved[p] and bar(hive, dev, p, now):
                moved[p] = 0
        cond, deck = [], _deck(hive, dev)
        given = {o.get("id"): o for o in hive.get("orders") or () if isinstance(o, dict)}
        for hush, nid, calls in hear[:12]:
            known = sorted((p for p in CALLING if f_(calls.get(p)) >= CALL_MIN), key=lambda p: -f_(calls.get(p)))
            pat = nxt[0] if nxt and nxt[0] in CALLING else known[0] if known else "work"
            go = kept(H, hive, deck, nid, given.get(nid), now) or \
                ("walks" if not bar(hive, dev, pat, now) and answer_of(H, hive, nid, pat) > ANSWER else "stays")
            cond.append({"who": str(H.name_of(nid) or "someone")[:28], "hush": "%.2f" % hush,
                         "knows": (NAME[known[0]] + (" +%d" % (len(known) - 1) if len(known) > 1 else "")) if known
                         else "a little" if calls else "nothing",
                         "go": go})
        seq = seq_of(hive, nxt[0], shown) if nxt else []
        last = pr.get("last") if isinstance(pr.get("last"), dict) else {}
        since = now - f_(last.get("t"), now) if last else None
        sap = f_(((hive.get("eco") or {}).get("line") or {}).get("sap"))
        kin = kin_of(hive)
        air = sorted({p for p, t in pr.get("rings") or () if now - f_(t) < EAR_H * GH}, key=PATTERNS.index)
        day = []
        for t, p in ahead:
            day.append({"in": T.held_words(t - now), "pat": NAME[p], "for": SHORT[p],
                        "how": "as noise" if garbled(hive, dev, p, now) else "clear"})
        # who gets up: only an order moves anybody; a round is for the ears in the cradles
        n_go = len(those_up(H, hive, dev, nxt[3], nxt[0], now)) if nxt and nxt[3] and not stop else 0
        would = "none: silent" if why else "none" if not nxt else "none: no sap" if stop == "dry" and nxt[3] else "none: noise" if noise \
            else str(n_go) if nxt[3] else "none: a round"
        words = {None: "The striker hangs ready. Whoever learned a pattern in the hush will hear it as her own thought.",
                 "noise": "It swings, but what it rings next is noise. Nobody knows it, nobody learns it, nobody comes.",
                 "dry": "The sap line is too low to lift a grille. Its rounds ring and teach, but nobody is called: Keepers go and fetch them.",
                 "wedged": "The striker is held. Nobody is called: Keepers go and fetch them.",
                 "locked": "The spindle is caught. The drum strains against it and will pull free.",
                 "alarm": "The hive listens. The drum stands and the arm is folded until it is calm.",
                 "dark": "The deck is too dim for the drum to turn.", "broken": "It is broken, and says nothing."}[stop]
        return {
            "wedge": bool(st.get("wedge")), "locked": why == "locked", "free": free, "scr": scr, "why": why, "striker": stop or "ready",
            "nx_pat": NAME[nxt[0]] if nxt else "none", "nx_where": nxt[1] if nxt else "nowhere",
            "nx_when": "not while it is silent" if why else nxt[2] if nxt else "never", "nx_n": would,
            "cond": cond, "day": day, "word": words, "sap": round(sap, 3),
            "chimes": ["-" if muf >> i & 1 else str(i + 1) for i in range(TUBES)],
            "seq": {"cells": [1.0 if i in seq else 0.0 for i in range(TUBES)]},
            "order": " ".join(str(t + 1) for t in seq) or "none",
            "rows": [list(map(bool, shown[p])) for p in PATTERNS], **{"know_" + p: round(know[p], 2) for p in CALLING},
            **{"mv_" + p: str(moved[p]) for p in CALLING},
            "la_pat": NAME.get(last.get("pat"), "none yet"), "la_ago": T.held_words(since) if since is not None else "never",
            "la_how": "none yet" if not last else "clear" if last.get("ok") else "as noise", "la_n": str(int(f_(last.get("n")))),
            "n_called": str(int(f_(pr.get("n_called")))), "n_noise": str(int(f_(pr.get("n_noise")))),
            "n_rang": str(int(f_(st.get("call")))), "n_hush": str(len(kin)), "n_muf": "%d of %d" % (TUBES - len(free), TUBES),
            "air": ", ".join(NAME[p] for p in air) or "nothing", "n_wait": str(len(due)),
            "train": {"e": {"drum": 0.0 if why else 1.0, "arm": 0.0 if why else 0.8,
                            "air": 0.0 if why else round(len(free) / TUBES, 2),
                            "teach": round(clamp(len(kin) / 6.0), 2) if air and not why else 0.0,
                            "walk": round(clamp(n_go / 6.0), 2) if not why else 0.0, "sap": round(clamp(sap), 2)},
                      "n": {"striker": 2 if why == "wedged" else 1 if why else 0, "tubes": 1 if muf else 0, "drum": 1 if scr else 0}}}

    controls = Controls(
        head=[W.readout("next", "Next call", rows=[("pat", "Pattern", "fn:nx_pat"), ("where", "To", "fn:nx_where"),
                                                   ("when", "When", "fn:nx_when"), ("n", "Would get up", "fn:nx_n")],
                        tip="What the drum stands at: an order the Cantor has given to the bells, or the next round of the day."),
              W.lamp("striker", "The striker", {"ready": ("Ready", 0), "noise": ("Rings as noise", 1), "dry": ("Calls nobody: low sap", 1), "wedged": ("Held", 2), "locked": ("Spindle caught", 1),
                                                "alarm": ("Still: alarm", 1), "dark": ("No light", 1), "broken": ("Broken", 2)},
                     src="fn:striker")],
        tabs={
            "machine": [
                W.section("drum", "The score-drum", [
                    W.pins("pins", "Pins", rows=len(PATTERNS), cols=GROUPS, labels=[NAME[p] for p in PATTERNS], src="fn:rows",
                           tip="Each band of pins trips the striker over its own stretch of the ring. Every hive has its own score."),
                    W.ring("seq", "Strokes of the next pattern", n=TUBES, src="fn:seq",
                           tip="Lit: struck by the next pattern. Muffle any one of them and nobody will know it."),
                    W.readout("order", "In order", rows=[("o", "Chimes", "fn:order")], tip="The strokes, first to last, by the chimes' numbers.")]),
                W.note("word", "The striker", src="fn:word"),
                W.flow("train", "From pin to footstep", src="fn:train",
                       nodes=[{"id": "drum", "label": "Drum", "x": 0.0, "y": 0.5, "kind": "bone"},
                              {"id": "striker", "label": "Striker", "x": 0.25, "y": 0.5, "kind": "bone"},
                              {"id": "tubes", "label": "Tubes", "x": 0.5, "y": 0.5, "kind": "bone"},
                              {"id": "hush", "label": "Hush", "x": 0.75, "y": 0.1, "kind": "gland"},
                              {"id": "grille", "label": "Grilles", "x": 0.75, "y": 0.9, "kind": "bone"},
                              {"id": "line", "label": "Sap line", "x": 0.4, "y": 1.0, "kind": "gland"}],
                       edges=[{"id": "drum", "a": "drum", "b": "striker", "res": "torque"},
                              {"id": "arm", "a": "striker", "b": "tubes", "res": "torque"},
                              {"id": "teach", "a": "tubes", "b": "hush", "res": "nerve"},
                              {"id": "walk", "a": "tubes", "b": "grille", "res": "nerve"},
                              {"id": "sap", "a": "line", "b": "grille", "res": "sap"}]),
                W.list("day", "The drum's day", cols=[("in", "In"), ("pat", "Pattern"), ("for", "Calls to"), ("how", "Will sound")],
                       src="fn:day", max=8),
                W.readout("last", "Last peal", rows=[("pat", "Pattern", "fn:la_pat"), ("ago", "Ago", "fn:la_ago"),
                                                     ("how", "Sounded", "fn:la_how"), ("n", "Answered", "fn:la_n")]),
                ],
            "hive": [
                W.list("cond", "In hearing", cols=[("who", "Name"), ("hush", "Hush"), ("knows", "Knows"), ("go", "If called")],
                       src="fn:cond", max=12,
                       tip="Who has lain in the hush, and what each would do if the next pattern were for her. A Keeper fetches whoever cannot or will not come."),
                W.section("learn", "What the hush has taught", [
                    W.bars("know", "Best known, by pattern", items=[(p, NAME[p], "fn:know_" + p) for p in CALLING],
                           tip="Taught in the Hush Cradles while the pattern hangs in the air. It fades in a few days."),
                    W.readout("moved", "Would get up for it now", rows=[(p, NAME[p], "fn:mv_" + p) for p in CALLING],
                              tip="Held on this deck, awake, and deep enough in the hush to follow it. One peal lifts %d grilles at most." % A.CALL_MAX),
                    W.readout("air", "In the cradles", rows=[("n", "Lying in the hush", "fn:n_hush"), ("air", "Learning now", "fn:air")])]),
                W.readout("count", "Its count", rows=[("wait", "Orders waiting for the bells", "fn:n_wait"),
                                                      ("called", "Walked without a Keeper", "fn:n_called"),
                                                      ("rang", "Peals", "fn:n_rang"), ("noise", "Rang as noise", "fn:n_noise"),
                                                      ("muf", "Chimes muffled", "fn:n_muf")]),
                W.meter("sap", "Sap for the grilles", src="fn:sap", lo=0.0, hi=1.0, marks=[(A.CALL_SAP, "no grille lifts below this", 1)]),
                W.spark("sapline", "Sap, the last minute", src="fn:sap", n=60, every=1.0)],
            "tamper": [
                W.seq("wedgeseq"),
                W.section("mute", "Muffle a chime", [
                    W.strip("chimes", "Still ringing", n=TUBES, labels=["Chime %d" % (i + 1) for i in range(TUBES)], src="fn:chimes",
                            tip="A dash: that chime is bound.")] + [
                    W.button("muffle", label="Chime %d" % (i + 1), w="mute%d" % (i + 1), arg=i) for i in range(TUBES)]),
                W.lock("drum")]},
        verbs=[
            Verb("spindle", "sabotage", label="Lock the spindle", hold=1.0, effect="(step)", tab="tamper",
                 when=lambda c: "The striker is held already." if c.v["wedge"] else "The spindle is caught." if c.v["locked"] else None,
                 tip="A catch on the drum's axle. The drum strains, and pulls free in about a minute."),
            Verb("wedge", "sabotage", label="Slide a wedge under the striker", hold=2.0, effect="stop", tab="tamper",
                 noise=("scrape", 0.4), alarm=Alarm(found=0.05, why="noise"),
                 when=lambda c: "The striker is held already." if c.v["wedge"] else None if c.v["locked"] else "Lock the spindle first.",
                 tip="In beside the drum, where the striker's pull begins. Nobody is called until a Wright draws it out."),
            Verb("muffle", "sabotage", label="Muffle a chime", arg=ArgSpec.num(0, TUBES - 1, 1, dec=0), effect="-", tab="tamper",
                 alarm=Alarm(found=0.03, why="noise"), when=lambda c: None if c.v["free"] else "Every chime is muffled.",
                 tip="Dark sinew round a tube. Every pattern that strikes it rings as noise until a Wright cuts it free."),
            Verb("pins", "sabotage", label="Set the pins", effect="lockout:24", tab="tamper",
                 when=lambda c: "The drum is scrambled already." if c.v["scr"] else None)],
        seqs=[Seq("wedgeseq", "sabotage", on="device", label="Wedge the striker", steps=[
            Step("spindle", done=lambda v: v["locked"] or v["wedge"]),
            Step("wedge", done=lambda v: v["wedge"], ready=lambda v: v["locked"], why="Lock the spindle first.")])],
        locks=[Lock("drum", "pins", label="Scramble the drum", verb="pins", rows=3, cols=GROUPS, ok_text="The drum turns over, wrong.",
                    bad_text="The drum clunks back.")],
        overload=True, hive_verbs=("restart", "tune", "retune", "rekey"),
        cos=[Cos("glow", "color", "Tube glow", "#a8ffd0"),
             Cos("peal", "range", "Peal volume (what you hear)", 0.7, lo=0.0, hi=1.0, step=0.05)],
        presets={"Hive": {"glow": "#a8ffd0", "peal": 0.7}, "Bone": {"glow": "#f0e6d0", "peal": 0.5},
                 "Hush": {"glow": "#8fa8c8", "peal": 0.3}},
        logs={"call": "Called '{pattern}': {n} answered", "noise": "A pattern rang as noise", "wedged": "The striker stopped"},
        exposure=(), procedure=())


def _union(spans):
    """The length covered by intervals that may overlap."""
    total, end = 0.0, -math.inf
    for a, b in sorted(spans):
        if b > end:
            total += b - max(a, end)
            end = b
    return total

