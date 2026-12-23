"""Far hives and out-of-world occupants at little cost, by the same rules (economy_minds.md 9; plan.md WP-17; audit
2 #5, D6, 3.4): the cadence tiers, the device-work cursor, the I/O queue and the pending moves of a v2 hive.

A far or remote hive runs the SAME rules as a near one, in closed form.  Every device is worked over the clock time
since it was last worked (dev["wt"]), every occupant out of the world over the time since her own clock last moved,
the ledger settles over the beat's dtc (economy.settle), and a move out of the world takes the time its legs take.
So a hive the player comes back to has lived its days - its stocks, its machines, the women's bodies and their moves -
and nothing is frozen or faked.  The tiers change how often and how much at once, not what happens: the suite runs
one hive near, far and remote and compares them along the day and over the design's 3-day B-EQ horizon at ECONOMY
9.1's cadences (1 / 20 / 120 clock s), and D6's care rules in one-day steps too (a one-day step's power timeline is
approximate: economy._Window): before its ledger the beat
lands its due moves (ready()), and the ledger settles the beat in closed form within it, each of its events at its
clock time with its places worked to it (work_to, put_at) and the power makers' and the cells' makers' turns taken
inside it at their own cadence (turn_steps; this module's cursor passes over them).  Nothing here touches a body
except through a kind's own bg hook.

    tier(H, hive)           "near" | "far" | "remote" (9.1): the player within the hive's bounds + NEAR_PAD blocks
                            (horizontally), within FAR_R blocks of them, or beyond
    every(t), due(H, hive, now, last)    the beat's cadence of a tier (EVERY = ECONOMY 9.1's 1 / 20 / 120 clock s;
                            beat2's Cantor then decides every CANTOR_AT clock s) / whether a beat is due (the manager's
                            loop, WP-30)
    ambient_on(H, hive), social_mode(H, hive)   9.1's switches: the ambient record near only; social life "full"
                            near, "bg" far, "off" remote (rumours and plans frozen) - for ambient.py, social.py (WP-24)
    cursor(H, hive, dtc, now)   the beat's devices at work (9.2).  First the orders of women who left the world
                            become pending moves (6.4), then the moves whose time came land (their places worked to the
                            ETA), then a round-robin slice of ceil(N x dtc / CURSOR_FULL) devices in the stable order
                            of their ids (all of them once dtc >= CURSOR_FULL: every far and remote beat), each worked
                            over its own time since dev["wt"] (at most a game day) with its occupants out of the world
    work_one(H, hive, dev, now, stop=None, on_step=None, steps=None)   one device's turn (Devices.work's body, each
                            occupant on her own clock)
    ready(H, hive, dtc, now)    the beat's timeline before its ledger: the due moves landed at their ETAs - the record
                            economy.settle reads ({"t0", "land", "turns"})
    work_to(H, hive, dev, t, t0, steps), put_at(H, hive, nid, dev, slot, t)   a device worked up to t / her move at t
                            with both places worked to it: for the economy's events within a beat (a release, a dark
                            deck's move, a stepped device's turn)
    turn_steps(H, hive, dev, t1, t0)   a power maker's or a cells' maker's turns in the beat (every CURSOR_FULL while it
                            holds someone, at most TURNS_MAX; one for an empty device or a fixture) - the window's
    occ_of(H, dev)          one device's occupancy as the economy reads it, for a kind's ECO.made (cheap)
    flush(H, hive, now)     every device worked up to now (tests; a hive to be read whole)
    on_return(H, nid, now), left_world(H, nid, now)   her clock out of the world brought up to now as she comes into
                            the world (before the framework's catch_up) / started again as she leaves it (WP-30)
    move(H, hive, nid, to, why, prio, fb, now, end_t)   9.4: out of the world a pending move - her ETA the sum of her
                            legs' times, the target slot reserved; in the world an order for a Keeper (5.8: a higher
                            prio replaces a lower one).  Returns the record (a move has "eta") or a refusal string
    moves(H, hive, now)     the beat's pending moves: a woman who came into the world first -> an order with the legs
                            she has left; the queued operations run; stale reservations lifted.  Returns how many
                            moves landed in the beat
    pending(hive, nid), cancel(H, hive, nid)   her pending move / dropped with its reservation
    io(H, hive, key, fn, *args, loads=1, writes=1, prio=1)   9.3: a record operation from the background, queued
    io_step(H, hive, now)   the queue's work this beat, within what the beat's budget has left
    forget(hid=None)        what is kept in memory of a hive (or of every one) let go: its queue, its budget, its order
    io_moves(H, hive)       the allocator's bg budget a decision (5.10): what the beats can land, at most IO_MOVES
    legs(H, hive, frm, to)  LAYOUT's router (route.legs) where the hive has its graph, else 9.4's estimate (BLOCK_S a
                            block walked, DECK_S a deck crossed at the hive's column)
    moves_msg(H, hive, now=None, pos=None)   audit 2 #5: {t: 'hollow', kind: 'moves', hive, list: [{nid, lk, legs:
                            [{from, to, deck, t0, t1}]}]} - the legs on the player's deck within MOVES_R of her; None
                            when there are none (WP-30 sends it)
    reserve, unreserve, reserved, free_slot   a slot kept for a pending move: dev["res"][slot] = nid

The records: dev["wt"] (clock s: the device last worked), dev["ws"] ({slot: [nid, t]}: an occupant whose clock out of
the world stands at t, not at wt - she arrived since, or her move is due), dev["res"] (a list like dev["occ"]: the
slot's reserved woman), hive["moves"] ([{id, to, slot, why, eta, prio, fb, t, from, legs, end_t?}], at most
MOVES_MAX, one a captive), hive["_cur"] (the cursor).  The I/O queue and the beat's budget are runtime only: after a
reload the due moves land again from hive["moves"].

Rules that are this module's own (each written down where it is applied):
  * the slice is sized by the beat's dtc, not by the tier: ceil(N x dtc / CURSOR_FULL), all of them at dtc >=
    CURSOR_FULL - a near beat works ~N/20 devices, a far or remote beat all, and no device waits much over CURSOR_FULL;
    in a beat whose ledger took the stepped devices' turns (ready() marks it) the cursor passes over a power maker
    or a maker of cells unless it is overdue (2 x CURSOR_FULL behind);
  * a device's turn keeps Devices.work's order - the kind's work over the step, then each occupant's bg over it - the
    order the kinds' closed forms are written for (the Cocoon's shell reads her bone at the step's start);
  * a turn longer than CURSOR_FULL is worked in steps (the nearest whole number of CURSOR_FULL in it, at most SUB_MAX:
    a 30-40 s turn in two steps of 15-20 s, a 120 s turn in three of 40 s) when the device holds someone out of the
    world, so a kind's own decisions on her (the Dynamo's walkers, the loom's pace from her strain) are taken at close
    to the near granularity on a long turn too; an empty device or a fixture takes its turn in one step, and a one-day
    step stays cheap;
  * a device seen for the first time starts its clock at the previous beat (now - dtc) or at its own making (dev["t"]),
    whichever is later: what the stub (every device every beat) gave it;
  * a move lands at the start of the first cursor at or after its ETA with the I/O to do it: her old place and her new
    one are first worked to the ETA, so both places and her body run exactly to it at every tier - only the ledger's
    occupancy waits for the beat; while the budget makes her wait, the cursor stops her clock at the ETA;
  * landings (a put_record: one load, one write) and queued operations share one budget a hive a beat: IO_LOADS loads,
    IO_WRITES writes, each operation's declared cost spent before it runs;
  * a move never lands on a broken or switched-off device, a slot someone else holds or reserved, nor on a dark deck
    (audit D3: a dark deck's women are moved off it); its fallback kinds are tried, else it is dropped and she stays
    where she is (the Cantor decides again);
  * moves and orders are only for adult women who are the hive's captives (target_ok), and a failing woman only to
    recovery or a passage (the framework's rule, checked before a slot is reserved).
"""
import math

from ..core import errors
from . import kindspec as K
from . import target_ok, takeable

GAME_HOUR = K.GAME_HOUR
GAME_DAY = K.GAME_DAY

# ====================================================================== constants (ECONOMY 9, Appendix A)
NEAR_PAD = 60.0                 # near: the player within the hive's bounds + this many blocks, horizontally (9.1)
FAR_R = 1000.0                  # far: within this many blocks of them; remote beyond
HALF0 = 64.0                    # a hive record without bounds: this many blocks round its centre
TIERS = ("near", "far", "remote")
EVERY_DESIGN = {"near": 1.0, "far": 20.0, "remote": 120.0}      # ECONOMY 9.1's table: clock s between two beats
# The beats as run: the design's.  The remote tier beat at the far cadence until the economy settled a beat in closed
# form within it (plan WP-ECONZ): the settle now reads who was where and what the power makers made over the beat
# being settled (ready() lands the due moves and works the power makers first), and its per-beat rules are clock
# rules - a band crossed, a deck dark or lit again (TRUNK_BACK_H, the wheel's climb), RELEASE's next device
# (economy.RELEASE_EVERY), the reserve spent, a dark deck's moves (DARK_GRACE_H) - each at its time within the beat
# with its places worked to it.  So a 20 s and a 120 s beat take the near beat's decisions at the near beat's clock
# times (tests/test_hollow_background.py EQ, B-EQ, D6); a one-day step keeps every clock rule and the care rules (D6)
# with an approximate power timeline (its stepped devices' turns at most TURNS_MAX in the step, the other devices in
# at most SUB_MAX steps, satisfaction and multipliers read once - economy._Window).
EVERY = dict(EVERY_DESIGN)                                       # clock s between two beats (near: ~1 real s)
CANTOR_AT = {"near": 30.0, "far": 40.0, "remote": 120.0}        # clock s between two decisions at those cadences
CURSOR_FULL = 20.0              # clock s: every device worked at least this often (9.2)
TURNS_MAX = 12                  # a power maker's or a maker of cells' turns in one beat, at most (turn_steps)
SUB_MAX = 3                     # a longer turn of a device holding someone is worked in at most this many steps of
                                # >= CURSOR_FULL (a remote beat: 3 x 40 s - as close to the near beat as 6 x 20 s on the
                                # equivalence test, at half the cost; a one-day step: 3 x 400 s)
IO_LOADS = 4                    # record loads a hive a beat from the background (9.3)
IO_WRITES = 4                   # record writes a hive a beat from the background (9.3)
IO_MOVES = 6                    # out-of-world moves a decision (5.10's bg budget)
IO_MAX = 256                    # queued operations a hive (more are refused: the callers try again)
MOVES_MAX = 64                  # pending moves a hive (9.6); one a captive
DECK_S = 30.0                   # clock s a deck crossed (9.4's estimate without the router)
BLOCK_S = 1.0                   # clock s a block walked (9.4's estimate)
MOVES_R = 72.0                  # the moves message: legs on the player's deck within this of her (audit 2 #5)
DECK_FEET = {0: 1, 1: -14, 2: -25, 3: -36}      # a deck's feet, local y (decisions 2) - when the record has no decks

_ORD = {}                       # hive id -> (n, [device ids sorted], the devices dict): the cursor's stable order
_IOQ = {}                       # hive id -> {"hive": the record, "q": [operation], "k": {key}}: the I/O queue (runtime
                                # only; a record replaced - a reload - starts an empty one)
_SEQ = [0]
_BUD = {}                       # hive id -> [now, loads left, writes left, the record]: the beat's I/O budget
LAST = {}                       # hive id -> the last beat's {"worked", "landed", "loads", "writes", "ops", "t"} (tests)


# ====================================================================== small helpers
def _num(v, d=0.0):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return d
    return float(v) if math.isfinite(v) else d


def _clip(dt):
    """A span of clock time as the closed forms take it: 0 .. a game day."""
    return max(0.0, min(GAME_DAY, _num(dt)))


def _t(now):
    return round(_num(now), 3)


def _v2(hive):
    return isinstance(hive, dict) and hive.get("gen") == 2


_KINDS = []


def _turned(hive):
    """The ids of the devices whose turns the ledger's window takes (economy.stepped_ids: the power makers and the
    makers of cells, from the economy's device table)."""
    try:
        from . import economy as ECO
        return ECO.stepped_ids(hive)
    except Exception:
        return ()


def _kinds():
    if not _KINDS:
        from . import devices as D
        _KINDS.append(D.KINDS)
    return _KINDS[0]


# ====================================================================== 9.1 the tiers
def bounds(hive):
    """(x0, z0, x1, z1): the hive's horizontal bounds (LAYOUT's `bounds`, manager._make_record) - or HALF0 (its `half`
    when it has one) round its centre."""
    b = hive.get("bounds") or hive.get("extent")
    if isinstance(b, (list, tuple)) and len(b) == 4:
        v = [_num(x, None) for x in b]
        if None not in v:
            return min(v[0], v[2]), min(v[1], v[3]), max(v[0], v[2]), max(v[1], v[3])
    x, z = _num(hive.get("x")), _num(hive.get("z"))
    h = _num(hive.get("half"), HALF0)
    h = h if h > 0 else HALF0
    return x - h, z - h, x + h, z + h


def distance(hive, pos):
    """Horizontal blocks from pos to the hive's bounds (0 inside them)."""
    x0, z0, x1, z1 = bounds(hive)
    px, pz = _num(pos[0], math.inf), _num(pos[2], math.inf)
    dx = max(x0 - px, 0.0, px - x1)
    dz = max(z0 - pz, 0.0, pz - z1)
    return math.hypot(dx, dz)


def tier(H, hive):
    """The hive's cadence tier (ECONOMY 9.1): near with the player within its bounds + NEAR_PAD (horizontally), far
    within FAR_R of them, remote beyond.  No player to measure from: far (the stub's answer)."""
    try:
        d = distance(hive, H.s.player.pos)
    except Exception:
        return "far"
    if not math.isfinite(d):
        return "far"
    return "near" if d <= NEAR_PAD else "far" if d <= FAR_R else "remote"


def every(t):
    """Clock seconds between two beats of a hive at tier t."""
    return EVERY.get(t, EVERY["far"])


def due(H, hive, now, last):
    """Is the hive's beat due (the manager's loop: WP-30)?  last None: its first beat is now."""
    if last is None:
        return True
    return _num(now) - _num(last) >= every(tier(H, hive))


def ambient_on(H, hive):
    """The ambient record runs near only (9.1)."""
    return tier(H, hive) == "near"


def social_mode(H, hive):
    """Social life: "full" near, "bg" far (the background's closed form), "off" remote (rumours and plans frozen)."""
    return {"near": "full", "far": "bg"}.get(tier(H, hive), "off")


# ====================================================================== 9.2 the cursor
def _ids(hive):
    """The cursor's stable order: the hive's device ids sorted (rebuilt when the count changes or a round ends)."""
    devs = hive.get("devices") or {}
    hid = hive.get("id")
    got = _ORD.get(hid)
    if got is None or got[0] != len(devs) or got[2] is not devs:
        got = (len(devs), sorted(devs), devs)
        _ORD[hid] = got
    return got[1]


def _start_clocks(devs, now, dtc):
    """A device without a clock starts it at the previous beat or at its own making, whichever is later (what working
    every device every beat gave it)."""
    t0 = now - dtc
    for dev in devs.values():
        if "wt" not in dev:
            made = _num(dev.get("t"), t0)
            dev["wt"] = _t(min(now, max(t0, made)))


def cursor(H, hive, dtc, now):
    """The devices at work this beat (ECONOMY 9.2).  A v1 hive: every device every beat (the v1 beat's way).  Returns
    how many devices were worked."""
    if not isinstance(hive, dict):
        return 0
    if not _v2(hive):
        H.devices.work(hive, dtc, now)
        return len(hive.get("devices") or ())
    dtc = _clip(dtc)
    now = _num(now, _num(getattr(H, "now", lambda: 0.0)()))
    try:
        adopt(H, hive, now)
    except Exception:
        errors.report("the Hollow (background): orders out of the world", who=hive.get("id"))
    devs = hive.get("devices") or {}
    ids = _ids(hive)
    n = len(ids)
    rec = LAST.setdefault(hive.get("id"), {})
    rec.update(worked=0, t=round(now, 1))
    if not n or dtc <= 0.0:
        return 0
    _start_clocks(devs, now, dtc)
    k = n if dtc >= CURSOR_FULL else max(1, min(n, int(math.ceil(n * dtc / CURSOR_FULL - 1e-9))))
    start = int(_num(hive.get("_cur"), 0.0)) % n
    _budget(hive, now)
    worked = 0
    with _eco_scope(hive):
        try:
            _land(H, hive, now)
        except Exception:
            errors.report("the Hollow (background): landing the moves", who=hive.get("id"))
        stop = _due(hive, now)
        turned = _turned(hive) if LAST.get(hive.get("id"), {}).get("turns") == _t(now) else ()
        for i in range(k):
            dev = devs.get(ids[(start + i) % n])
            if dev is None:
                continue
            wt = _num(dev.get("wt"), -math.inf)
            if wt < now - 1e-9 and not (dev.get("id") in turned and now - wt < 2.0 * CURSOR_FULL - 1e-9):
                work_one(H, hive, dev, now, stop)              # (one already worked to now - a place the economy let
            worked += 1                                        #  go - is passed over, and a power maker or a maker of
                                                               #  cells takes its turns in the ledger's window unless
                                                               #  it is overdue: turn_steps)
    hive["_cur"] = (start + k) % n
    if start + k >= n:
        _ORD.pop(hive.get("id"), None)              # (a round ended: the order is read again, growth included)
    rec["worked"] = worked
    return worked


class _NoScope:
    def __enter__(self):
        return None

    def __exit__(self, *a):
        return False


def _eco_scope(hive):
    """The economy's per-beat scope of the hive (economy.scope: its device table built once) held over the cursor's
    turn: a kind's ECO.put reads every stock's cap and ECO.made a device's occupancy, and without the scope the caps
    walk every device of the hive - at a far beat once for every device that makes something.  The scope checks its
    table against the device set at every read and reads broken flags and occupancy live, so it never goes stale; an
    open beat's scope (beat2) is shared."""
    try:
        from . import economy as ECO
        return ECO.scope(hive)
    except Exception:
        return _NoScope()


def _her_clock(dev, slot, nid):
    """The clock time up to which her device has worked her out of the world: her own (dev["ws"]) or the device's."""
    e = (dev.get("ws") or {}).get(str(slot))
    if isinstance(e, (list, tuple)) and len(e) == 2 and e[0] == nid:
        return _num(e[1], _num(dev.get("wt"), 0.0))
    return _num(dev.get("wt"), None)


def _set_clock(dev, slot, nid, t):
    dev.setdefault("ws", {})[str(slot)] = [nid, _t(t)]


def _mv(hive):
    """The hive's pending moves as saved, read leniently: the dicts that name a woman (junk where a save may hold it -
    a record that is not a list, entries that are not moves - is passed over)."""
    lst = hive.get("moves") if isinstance(hive, dict) else None
    if not isinstance(lst, list):
        return ()
    return [m for m in lst if isinstance(m, dict) and isinstance(m.get("id"), str)]


def _due(hive, now):
    """{nid: eta} of the pending moves whose time has come: her old place works her up to her ETA and no further."""
    out = {}
    for m in _mv(hive):
        eta = _num(m.get("eta"), math.inf)
        if eta <= now:
            out[m["id"]] = eta
    return out


def work_one(H, hive, dev, now, stop=None, on_step=None, steps=None):
    """One device's turn (Devices.work's body): over the time since dev["wt"] - in the nearest whole number of
    CURSOR_FULL steps, at most SUB_MAX - the kind's work over each step, then for every occupant out of the world her kind's bg over it
    (from her own clock where it stands elsewhere, and only up to her ETA when her move is due: `stop`, {nid: eta}).  A
    dead woman's place is freed first; a failing one in a place of recovery is mended through the I/O queue.
    on_step(t0, t1): called before each step's work; steps: that many steps instead (the economy's window takes a
    stepped device's turn in one: turn_steps).  Returns True when the device was worked."""
    mgr = H.s.npcs
    wt = dev.get("wt")
    wt = wt if type(wt) is float and -math.inf < wt < math.inf else _num(wt, now)      # (NaN compares false: junk)
    dtc = now - wt
    dtc = 0.0 if dtc < 0.0 else GAME_DAY if dtc > GAME_DAY else dtc
    start = now - dtc
    dev["wt"] = round(now, 3)
    ws = dev.pop("ws", None)                        # (after this turn every occupant's clock is the device's, but ...)
    k = _kinds().get(dev.get("kind"))
    if k is None:
        return False
    out = []                                        # (slot, nid, sm, where her clock stands, where it is to stop)
    ahead = {}                                      # slot -> her own clock where it stands past this turn's end
    active, index = mgr.active, mgr.index
    for slot, nid in enumerate(dev.get("occ") or ()):
        if not nid or nid in active:
            continue                                # (nobody; or in the world: the world ticks her)
        sm = index.get(nid)
        if sm is None or not sm.get("alive"):
            dev["occ"][slot] = None                 # (died, or the record is gone: the place is free)
            H.devices._leftovers(hive, dev, slot, nid, None, None, "death" if sm is not None else "gone")
            H.devices.touch(dev)
            continue
        s0 = start
        if ws:
            own = ws.get(str(slot))
            if isinstance(own, (list, tuple)) and len(own) == 2 and own[0] == nid:
                t_own = _num(own[1], start)
                s0 = max(now - GAME_DAY, min(now, t_own))
                if now < t_own <= now + GAME_DAY:
                    ahead[slot] = t_own             # (the world ticked her past this turn's end - she left it after
                                                    #  the time this turn works to, a landing's ETA: no bg for her now)
        e = now
        if stop and nid in stop:
            e = min(now, _num(stop[nid], now))
        out.append((slot, nid, sm, s0, e))
    n = max(1, min(SUB_MAX, int(dtc / CURSOR_FULL + 0.5))) if out else 1   # (nobody to couple to: one step)
    if steps is not None:
        n = max(1, int(steps))
    step = dtc / n
    touched = False
    for i in range(n):
        t0 = start + i * step
        t1 = now if i == n - 1 else start + (i + 1) * step
        dev["wt"] = round(t1, 3)                    # (worked to here: what economy.made weighs her hours up to)
        if on_step is not None:
            try:
                on_step(t0, t1)
            except Exception:
                errors.report("the Hollow (background): a step noted", who=dev.get("id"))
        try:
            if k.work(H, hive, dev, t1 - t0, t1):
                touched = True
        except Exception:
            errors.report("a Hollow device at work", who=dev.get("id"))
        for slot, nid, sm, s0, e in out:
            if i and not (slot < len(dev.get("occ") or ()) and dev["occ"][slot] == nid):
                continue                            # (let go in an earlier step of this turn: no more of it for her)
            lo = s0 if i == 0 else max(t0, s0)      # (a clock behind the device's runs from its own time)
            hi = min(t1, e)
            if hi - lo > 1e-9:
                try:
                    k.bg(H, hive, dev, slot, nid, sm, hi - lo, hi)
                except Exception:
                    errors.report("a Hollow device: a background occupant", who=nid)
    if touched:
        H.devices.touch(dev)
    if not out:
        return True
    occ = dev.get("occ") or ()
    for slot, nid, sm, s0, e in out:
        if not (slot < len(occ) and occ[slot] == nid):
            continue
        if slot in ahead:
            _set_clock(dev, slot, nid, ahead[slot])     # (... hers where it stands past the turn's end: kept)
        elif e < now:
            _set_clock(dev, slot, nid, max(s0, e))  # (... hers, stopped at her ETA: she is on her way)
    if getattr(k, "recovery", False) and not getattr(k, "stasis", False):
        for slot, nid, sm, s0, e in out:
            if sm.get("failing") and slot < len(occ) and occ[slot] == nid:
                _mend(H, hive, dev, slot, nid, sm, now)
    return True


def _mend(H, hive, dev, slot, nid, sm, now):
    """A failing woman out of the world in a place of recovery: her record mended (Devices._mend_record, once a game
    hour at most) through the I/O queue - one load, one write."""
    from . import devices as D
    fl = sm.get("failing")
    chk = _num(fl.get("chk"), None) if isinstance(fl, dict) else None
    if chk is not None and now - chk < getattr(D, "MEND_EVERY", GAME_HOUR):
        return
    fn = getattr(H.devices, "_mend_record", None)
    if fn is None:
        return
    did = dev.get("id")

    def run():
        hv, d2 = H.devices.get(did)
        occ = (d2 or {}).get("occ") or ()
        sm2 = H.s.npcs.index.get(nid)
        if d2 is None or slot >= len(occ) or occ[slot] != nid or nid in H.s.npcs.active \
                or not (sm2 or {}).get("failing"):
            return 0, 0
        fn(hv, d2, slot, nid, sm2, H.now())
        return None
    io(H, hive, ("mend", nid), run, loads=1, writes=1, prio=2)


def occ_of(H, dev):
    """The economy's occupancy of one device ({dev id: [{slot, nid, med, ah, world, failing}]}) for a kind's work:
    ECO.made(H, hive, dev, res, h, occ=occ_of(H, dev)) - economy.occ_of (made() reads it by itself without occ)."""
    from . import economy as ECO
    return ECO.occ_of(H, dev)


def flush(H, hive, now):
    """Every device of the hive worked up to now (and every occupant out of the world with it).  Returns how many."""
    devs = hive.get("devices") or {}
    _start_clocks(devs, now, 0.0)
    stop = _due(hive, now)
    n = 0
    with _eco_scope(hive):
        for did in sorted(devs):
            dev = devs[did]
            if _num(dev.get("wt"), now) < now:
                work_one(H, hive, dev, now, stop)
                n += 1
    return n


def work_to(H, hive, dev, t, t0=None, steps=None):
    """dev worked up to clock time t - its kind's work and every occupant out of the world with it, as a landing works a
    place to its ETA - before something happens to it at t (the economy lets its women go at t, moves one out of it at
    t, or takes the turn of a power maker or a maker of cells at its time: plan WP-ECONZ (a)-(d)).  A device without a
    clock starts it at t0 (the beat's start) or at its making.  steps: that many steps (work_one's own rule without).
    True when it was behind t and was worked."""
    if not _v2(hive) or not isinstance(dev, dict):
        return False
    t = _num(t)
    if "wt" not in dev:
        _start_clocks({dev.get("id"): dev}, t, max(0.0, t - _num(t0, t)))
    if _num(dev.get("wt"), t) >= t - 1e-9:
        return False
    return bool(work_one(H, hive, dev, t, _due(hive, t), steps=steps))


def turn_steps(H, hive, dev, t1, t0=None):
    """The ends of dev's turns up to t1 when one is due (CURSOR_FULL since its clock: every far and remote beat; near
    when its slice would come), else [] - a turn every CURSOR_FULL while it holds someone (its walkers' pace, a gland's
    gems: their own cadence at every tier, at most TURNS_MAX in a beat - a one-day step's every 100 s), one for an
    empty device or a fixture.  The economy's window takes the turns of the power makers and the makers of cells at
    these times, each with the ledger as it stands then (plan WP-ECONZ (a): the beat settled on what was made over
    it), so a near, a far and a remote beat read the same generation and the same cells; the cursor passes over them."""
    if not _v2(hive) or not isinstance(dev, dict):
        return []
    t1 = _num(t1)
    if "wt" not in dev:
        _start_clocks({dev.get("id"): dev}, t1, max(0.0, t1 - _num(t0, t1)))
    span = _clip(t1 - _num(dev.get("wt"), t1))
    if span < CURSOR_FULL - 1e-9:
        return []
    held = any(dev.get("occ") or ())
    n = max(1, min(TURNS_MAX, int(span / CURSOR_FULL + 1e-6))) if held else 1
    start = t1 - span
    return [start + span * (k + 1) / n for k in range(n - 1)] + [t1]


def put_at(H, hive, nid, dev, slot, t, by=None, how="keeper", t0=None):
    """Put her (out of the world) into dev at clock time t, as a pending move lands at its ETA (_complete): her old place
    and dev both worked up to t first - the old one holding her, dev without her - then put_record (her old place
    released in the same step), her clock in dev from t, off every pen's list.  For the economy's own moves within a
    beat (a dark deck's women to the lit decks' wards at their time: audit D3).  Returns None or the refusal."""
    if not _v2(hive) or not isinstance(dev, dict):
        return "no such device"
    t = _num(t)
    sm = H.s.npcs.index.get(nid)
    h0, d0, s0 = _held_at(H, nid, sm)
    for d in (d0, dev):
        if d is not None:
            work_to(H, hive, d, t, t0)
    t_sw = _work_her(H, hive, d0, s0, nid, sm, t) if d0 is not None and sm is not None else t
    why = H.devices.put_record(nid, dev["id"], slot, by=by, how=how)
    if why is not None:
        return why
    _out_of_pens(hive, nid)
    occ = dev.get("occ") or ()
    s2 = slot if isinstance(slot, int) and 0 <= slot < len(occ) and occ[slot] == nid else \
        (list(occ).index(nid) if nid in occ else None)
    if s2 is not None:
        _set_clock(dev, s2, nid, min(t, t_sw))
    return None


def ready(H, hive, dtc, now):
    """The beat's moves before its ledger - so the settle reads who was where over the beat being settled
    (economy_minds.md 2.4.1 in closed form within the beat; plan WP-ECONZ (a)): the orders of women who left the world
    adopted as pending moves, and the moves due by now landed at their ETAs (each place worked to its ETA: the cursor's
    own landing, done first).  Returns the record economy.settle reads: {"t0", "land": [(eta, from device id or None,
    to device id or None, nid, failing, her session's end there or None, the seat she left or None)], "turns": True} -
    its window counts each woman in her old place until her ETA and in the new one after it, and takes the turns of the
    power makers and the makers of cells at their times (turn_steps; this beat's cursor then passes over them).  A v1
    hive, or a beat of no time: None."""
    if not _v2(hive):
        return None
    dtc = _clip(dtc)
    now = _num(now, _num(getattr(H, "now", lambda: 0.0)()))
    if dtc <= 0.0:
        return None
    t0 = now - dtc
    try:
        adopt(H, hive, now)
    except Exception:
        errors.report("the Hollow (background): orders out of the world", who=hive.get("id"))
    devs = hive.get("devices") or {}
    _start_clocks(devs, now, dtc)
    _budget(hive, now)
    rec = {"t0": round(t0, 3), "land": [], "turns": True}
    with _eco_scope(hive):
        try:
            _land(H, hive, now)
        except Exception:
            errors.report("the Hollow (background): landing the moves", who=hive.get("id"))
        try:
            _bounds(H, hive, now)
        except Exception:
            errors.report("the Hollow (background): the session clock's bounds", who=hive.get("id"))
        last = LAST.setdefault(hive.get("id"), {})
        rec["land"] = list(last.get("land") or ())
        last["turns"] = _t(now)                     # (this beat's window takes the stepped devices' turns: the
    return rec                                      #  cursor passes over them)


def _bounds(H, hive, now):
    """The session clock's bounds due by now (devices.Devices.bounds_due: audit F3, her end + HELD_BOUND with no move
    under way) at their clock times, in time order: her place worked up to the bound holding her (work_to - her bg's own
    bound sets her down at that very moment), the leaving noted for the settle (LAST["land"]: (t, her place, None, nid,
    failing, her session's end, her seat) - the window counts her in her place until t, her work until its end).  So the
    bound falls at its clock time at every cadence, as a landing does at its ETA.  Returns how many were set down."""
    from . import devices as D
    fn = getattr(H.devices, "bounds_due", None)
    if not callable(fn):
        return 0
    rec = LAST.setdefault(hive.get("id"), {})
    stepped = set(_turned(hive))                    # (a power maker or a maker of cells takes its turns in the
    n = 0                                           #  ledger's window at fixed clock times at every cadence: its own
    for t, nid, did in fn(hive, now):               #  turn sets her down there, never one taken ahead of the ledger)
        hv, dev = H.devices.get(did)
        if dev is None or hv is not hive or did in stepped:
            continue
        fl = bool(D.failing(H, nid))
        tk = (H.s.npcs.index.get(nid) or {}).get("taken") or {}
        end, slot = _num(tk.get("end_t"), None), tk.get("slot")
        work_to(H, hive, dev, t)
        tk = (H.s.npcs.index.get(nid) or {}).get("taken") or {}
        if tk.get("dev") != did:
            rec.setdefault("land", []).append((round(t, 3), did, None, nid, fl, end, slot))    # (as _complete notes it)
            n += 1
    return n


def _held_at(H, nid, sm=None):
    """(hive, dev, slot) of the place that holds her (the index's taken record), or (None, None, None)."""
    sm = sm if sm is not None else H.s.npcs.index.get(nid)
    tk = (sm or {}).get("taken") or {}
    did = tk.get("dev")
    if not did:
        return None, None, None
    hv, dev = H.devices.get(did)
    try:
        slot = int(tk.get("slot"))
    except (TypeError, ValueError):
        slot = None
    occ = (dev or {}).get("occ") or ()
    if dev is None or slot is None or not (0 <= slot < len(occ)) or occ[slot] != nid:
        if dev is not None and nid in occ:
            return hv, dev, list(occ).index(nid)
        return None, None, None
    return hv, dev, slot


def _work_her(H, hive, dev, slot, nid, sm, upto):
    """Her device's bg for her alone, from her clock up to `upto` (a move's ETA, her return to the world).  Returns the
    time her clock stands at after it."""
    t_her = _her_clock(dev, slot, nid)
    if t_her is None:
        t_her = upto
    if upto > t_her:
        k = _kinds().get(dev.get("kind"))
        if k is not None:
            try:
                k.bg(H, hive, dev, slot, nid, sm, _clip(upto - t_her), upto)
            except Exception:
                errors.report("a Hollow device: a background occupant", who=nid)
        _set_clock(dev, slot, nid, upto)
        return upto
    return t_her


def on_return(H, nid, now):
    """She comes into the world: her place's work on her out of the world brought up to now first (the framework's
    catch_up then takes her body from there).  The manager calls this at activation (WP-30).  True if a place held
    her."""
    hv, dev, slot = _held_at(H, nid)
    sm = H.s.npcs.index.get(nid)
    if dev is None or sm is None or not _v2(hv):
        return False
    _work_her(H, hv, dev, slot, nid, sm, _num(now))
    return True


def left_world(H, nid, now):
    """She has left the world in a device: her clock out of the world starts where the world's stopped - at its last
    second of work on her (Devices.her_clock: up to a real second ago, minutes of a fast clock), else now."""
    hv, dev, slot = _held_at(H, nid)
    if dev is None or not _v2(hv):
        return False
    now = _num(now)
    t, inw = H.devices.her_clock(nid, dev)
    _set_clock(dev, slot, nid, t if inw and t is not None and 0.0 <= now - t <= GAME_DAY else now)
    return True


# ====================================================================== reservations (9.3: a move keeps its slot)
def reserved(dev, slot):
    res = dev.get("res")
    if isinstance(res, list) and 0 <= slot < len(res):
        return res[slot]
    return None


def reserve(dev, slot, nid):
    occ = dev.get("occ") or ()
    res = dev.get("res")
    if not isinstance(res, list) or len(res) != len(occ):
        res = [None] * len(occ)
        dev["res"] = res
    if 0 <= slot < len(res):
        res[slot] = nid
        return True
    return False


def unreserve(dev, slot=None, nid=None):
    """A reservation lifted: the slot's, or every one of nid's in this device.  Returns how many."""
    res = dev.get("res")
    if not isinstance(res, list):
        return 0
    n = 0
    for i, r in enumerate(res):
        if r is not None and (slot is None or i == slot) and (nid is None or r == nid):
            res[i] = None
            n += 1
    if not any(res):
        dev.pop("res", None)
    return n


def free_slot(dev, nid=None, hive=None, sm=None):
    """The first slot free and not reserved for anyone else (one reserved for nid first), and hers to have (the kind's
    slot_ok, devices.slot_ok: hive and sm - her index entry - are what it is asked with)."""
    from .devices import slot_ok
    occ = dev.get("occ") or ()
    res = dev.get("res") if isinstance(dev.get("res"), list) else ()
    mine = None
    first = None
    for i, o in enumerate(occ):
        if o:
            continue
        r = res[i] if i < len(res) else None
        if r is not None and r == nid:
            mine = i
            break
        if r is None and first is None and slot_ok(hive, dev, i, sm):
            first = i
    return mine if mine is not None else first


def _unreserve_all(hive, nid):
    for dev in (hive.get("devices") or {}).values():
        if dev.get("res"):
            unreserve(dev, nid=nid)


def _orders(hive):
    """The hive's orders, read leniently (a record that is not a list reads as none; entries that are not dicts are
    passed over)."""
    lst = hive.get("orders")
    return [o for o in lst if isinstance(o, dict)] if isinstance(lst, list) else []


def _sweep(H, hive):
    """Reservations nobody stands behind any more (no pending move, no order for her to that device, or the slot taken)
    are lifted."""
    want = set()
    for m in _mv(hive):
        want.add((m["id"], m.get("to") if isinstance(m.get("to"), str) else None))
    for o in _orders(hive):
        if isinstance(o.get("id"), str) and isinstance(o.get("to"), str):
            want.add((o["id"], o["to"]))
    for dev in (hive.get("devices") or {}).values():
        res = dev.get("res")
        if not res:
            continue
        if not isinstance(res, list):
            dev.pop("res", None)                    # (junk where a save may hold it)
            continue
        occ = dev.get("occ") or ()
        for i, r in enumerate(list(res)):
            if r is None:
                continue
            if not isinstance(r, str) or (r, dev.get("id")) not in want or (i < len(occ) and occ[i]):
                res[i] = None
        if not any(res):
            dev.pop("res", None)


# ====================================================================== 9.3 the I/O queue
def _budget(hive, now):
    """The beat's I/O budget of the hive [now, loads left, writes left, the record]: landing moves (the cursor) and
    queued operations (moves()) share it; a new `now` is a new beat."""
    hid = hive.get("id")
    b = _BUD.get(hid)
    now = _num(now)
    if b is None or b[0] != now or b[3] is not hive:
        b = _BUD[hid] = [now, IO_LOADS, IO_WRITES, hive]
        LAST.setdefault(hid, {}).update(loads=0, writes=0, ops=0, landed=0, land=[])
    return b


def _queue(hive):
    """The hive's I/O queue {"hive", "q", "k"}: a new, empty one for a record that replaced the one it was made for."""
    hid = hive.get("id")
    e = _IOQ.get(hid)
    if e is None or e["hive"] is not hive:
        e = _IOQ[hid] = {"hive": hive, "q": [], "k": set()}
    return e


def _spend(hive, now, loads, writes):
    b = _budget(hive, now)
    if b[1] < loads or b[2] < writes:
        return False
    b[1] -= loads
    b[2] -= writes
    rec = LAST.setdefault(hive.get("id"), {})
    rec["loads"] = rec.get("loads", 0) + loads
    rec["writes"] = rec.get("writes", 0) + writes
    return True


def _refund(hive, now, loads, writes):
    """What an operation declared and did not use goes back to the beat's budget."""
    b = _budget(hive, now)
    b[1] = min(IO_LOADS, b[1] + max(0, loads))
    b[2] = min(IO_WRITES, b[2] + max(0, writes))
    rec = LAST.setdefault(hive.get("id"), {})
    rec["loads"] = rec.get("loads", 0) - max(0, loads)
    rec["writes"] = rec.get("writes", 0) - max(0, writes)


def _charge(hive, now, declared, got):
    """An operation ran with `declared` (loads, writes) spent: refund what it reports it did not use."""
    if isinstance(got, tuple) and len(got) == 2:
        dl = declared[0] - min(declared[0], max(0, int(_num(got[0], declared[0]))))
        dw = declared[1] - min(declared[1], max(0, int(_num(got[1], declared[1]))))
        if dl or dw:
            _refund(hive, now, dl, dw)


def io(H, hive, key, fn, *args, loads=1, writes=1, prio=1):
    """Queue a record operation from the background: fn(*args) runs in a later io_step with budget for its loads and
    writes (an upper bound; fn may return the (loads, writes) it really did).  A key already queued is not queued again.
    Returns True when queued."""
    hid = hive.get("id")
    e = _queue(hive)
    q, keys = e["q"], e["k"]
    if key is not None and key in keys:
        return False
    if len(q) >= IO_MAX:
        errors.note(("hollow-io-full", hid), "[hollow] the background's I/O queue of %s is full (%d): operations wait"
                    % (hid, IO_MAX))
        return False
    _SEQ[0] += 1
    q.append({"key": key, "fn": fn, "args": args, "loads": max(0, min(IO_LOADS, int(loads))),
              "writes": max(0, min(IO_WRITES, int(writes))), "prio": _num(prio, 1.0), "n": _SEQ[0]})
    if key is not None:
        keys.add(key)
    return True


def queued(hive, key=None):
    """How many operations wait in the hive's queue (or whether `key` does)."""
    e = _IOQ.get(hive.get("id"))
    if e is None or e["hive"] is not hive:
        return False if key is not None else 0
    return key in e["k"] if key is not None else len(e["q"])


def forget(hid=None):
    """What this module keeps in memory of the hive `hid` - or, None, of the whole world - let go: the cursor's order, the
    I/O queue, the beat's budget and the last beat's count.  Each holds the hive's record, so a world unloaded or a hive
    gone stays in memory until this is called.  Operations still queued are dropped with the queue (their hive is not
    there to work on; a caller tries again).  Nothing of the record itself changes, and a hive forgotten while it lives
    begins these afresh at its next beat.  Any number of times."""
    for kept in (_ORD, _IOQ, _BUD, LAST):
        if hid is None:
            kept.clear()
        else:
            kept.pop(hid, None)


def io_step(H, hive, now=None):
    """The queue's work this beat: operations by priority, then age, while the beat's budget lasts (IO_LOADS loads and
    IO_WRITES writes a beat, shared with the moves the cursor landed; each operation's declared cost is spent before it
    runs, so the caps are never passed).  Returns how many ran."""
    hid = hive.get("id")
    now = _num(now, _num(H.now()))
    _budget(hive, now)
    e = _queue(hive)
    q, keys = e["q"], e["k"]
    if not q:
        return 0
    q.sort(key=lambda op: (-op["prio"], op["n"]))
    ran = 0
    while q:
        op = q[0]
        if not _spend(hive, now, op["loads"], op["writes"]):
            break
        q.pop(0)
        keys.discard(op["key"])
        try:
            got = op["fn"](*op["args"])
        except Exception:
            errors.report("the Hollow (background): a queued record operation", who=hid)
            got = None
        _charge(hive, now, (op["loads"], op["writes"]), got)
        ran += 1
    rec = LAST.setdefault(hid, {})
    rec["ops"] = rec.get("ops", 0) + ran
    return ran


def io_moves(H, hive):
    """The allocator's bg budget a decision (5.10): the moves the beats between two decisions at the hive's tier can
    land (IO_WRITES a beat), less the moves and operations already waiting - at most IO_MOVES."""
    t = tier(H, hive)
    per = max(1, int(round(CANTOR_AT[t] / EVERY[t])))
    waiting = queued(hive) + len(_mv(hive))
    return max(0, min(IO_MOVES, IO_WRITES * per - waiting))


# ====================================================================== legs (LAYOUT's router, or 9.4's estimate)
_ROUTE = []


def _router():
    if not _ROUTE:
        try:
            from . import route as R                # (LAYOUT's router: on the trunk with generator v2's part 2, MG1)
            _ROUTE.append(R if hasattr(R, "legs") else None)
        except Exception:
            _ROUTE.append(None)
    return _ROUTE[0]


def deck_at(hive, pos):
    """The deck of a position, 0 the surface and 1..3 the decks below (the record's deck bands, else layout.md 20.1's
    heights)."""
    try:
        ly = float(pos[1]) - float(hive.get("y", 0))
    except (TypeError, ValueError, IndexError):
        return None
    for dk in ((hive.get("eco") or {}).get("decks") or ()):
        try:
            lo, hi = dk["band"]
            if lo <= ly <= hi + 1:
                return int(dk["id"])
        except (KeyError, TypeError, ValueError):
            continue
    return 0 if ly >= -3 else 1 if ly >= -15 else 2 if ly >= -26 else 3


def _column(hive, deck):
    """Where a walker crosses to another deck: the deck's station stand (the Throatway's spine) when the record has one,
    else the hive's centre at the deck's feet."""
    for st in ((hive.get("a") or {}).get("stations") or ()):
        try:
            if int(st.get("deck")) == deck and st.get("stand"):
                return [float(v) for v in st["stand"]]
        except (TypeError, ValueError):
            continue
    feet = None
    for dk in ((hive.get("eco") or {}).get("decks") or ()):
        if dk.get("id") == deck and dk.get("feet") is not None:
            feet = _num(hive.get("y")) + _num(dk.get("feet"))
    if feet is None:
        feet = _num(hive.get("y")) + DECK_FEET.get(deck, 1)
    return [_num(hive.get("x")) + 0.5, feet, _num(hive.get("z")) + 0.5]


def _walk_s(a, b):
    return BLOCK_S * (abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2]))


def _leg(kind, a, b, deck, s):
    return {"kind": kind, "from": [round(float(v), 2) for v in a], "to": [round(float(v), 2) for v in b],
            "deck": deck, "est_s": round(max(0.0, s), 2)}


def legs(H, hive, frm, to):
    """The legs of a walk from frm to to: [{kind, from, to, deck, est_s}] - LAYOUT's router (route.legs) where the hive
    has its graph, else 9.4's estimate (BLOCK_S a block walked, DECK_S a deck crossed at the hive's column)."""
    R = _router()
    if R is not None:
        try:
            got = R.legs(H, hive, frm, to)
            if got:
                return [_leg(g.get("kind", "walk"), g["from"], g["to"], int(g.get("deck", 0)), _num(g.get("est_s")))
                        for g in got]
        except Exception:
            errors.report("the Hollow (background): the router's legs", who=hive.get("id"))
    d0, d1 = deck_at(hive, frm), deck_at(hive, to)
    if d0 is None or d1 is None or d0 == d1:
        return [_leg("walk", frm, to, d1 if d1 is not None else d0, _walk_s(frm, to))]
    c0, c1 = _column(hive, d0), _column(hive, d1)
    return [_leg("walk", frm, c0, d0, _walk_s(frm, c0)), _leg("stair", c0, c1, d1, DECK_S * abs(d1 - d0)),
            _leg("walk", c1, to, d1, _walk_s(c1, to))]


def _dev_pos(dev):
    p = dev.get("stand") or dev.get("a") or (0, 0, 0)
    return [_num(p[0]) + 0.5, _num(p[1]), _num(p[2]) + 0.5]


def _pen_of(hive, sm):
    """The pen that holds her (her taken record's stage "pen" and a pen of the hive by that id), or None."""
    tk = (sm or {}).get("taken") or {}
    pid = tk.get("pen") if tk.get("stage") == "pen" else None
    if not pid:
        return None
    for pen in hive.get("pens") or ():
        if isinstance(pen, dict) and pen.get("id") == pid:
            return pen
    return None


def _place_id(H, hive, nid, sm):
    """The id of the place that holds her now - her device, her pen - or None (loose, carried, on a ship)."""
    hv, dev, slot = _held_at(H, nid, sm)
    if dev is not None:
        return dev.get("id")
    pen = _pen_of(hive, sm)
    return pen.get("id") if pen is not None else None


def _place_pos(H, hive, nid, sm):
    """Where she is now and the id of the place (_place_id): the place holding her, her pen's door, or her index
    position."""
    hv, dev, slot = _held_at(H, nid, sm)
    if dev is not None:
        return _dev_pos(dev), dev.get("id")
    pen = _pen_of(hive, sm)
    if pen is not None:
        c = pen.get("door") or (pen.get("cells") or [None])[0]
        if isinstance(c, (list, tuple)) and len(c) == 3:
            return [_num(c[0]) + 0.5, _num(c[1]), _num(c[2]) + 0.5], pen.get("id")
    pos = (sm or {}).get("pos")
    at = ([_num(pos[0]), _num(pos[1]), _num(pos[2])] if isinstance(pos, (list, tuple)) and len(pos) == 3 else
          [_num(hive.get("x")) + 0.5, _num(hive.get("y")) + 1.0, _num(hive.get("z")) + 0.5])
    return at, (pen.get("id") if pen is not None else None)


def _loose(sm):
    return ((sm or {}).get("taken") or {}).get("stage") == "loose"


def _stale(H, hive, m, sm):
    """Is her pending move stale?  She is loose now (let go, freed: out of the world the Keepers' to catch, as in the
    world - no move re-takes her), or no longer in the place it was planned from (moved meanwhile by another hand: the
    dark's moves, a put, a release)."""
    return _loose(sm) or _place_id(H, hive, m.get("id"), sm) != m.get("from")


def _xyz(p):
    if isinstance(p, (list, tuple)) and len(p) == 3:
        v = [_num(x, None) for x in p]
        if None not in v:
            return v
    return None


def _legs_of(m):
    """A move's legs as saved, read leniently: the dicts with finite times t0 <= t1, three finite numbers from and to,
    and a deck (junk where a save may hold it is left out)."""
    lst = m.get("legs") if isinstance(m, dict) else None
    out = []
    for lg in lst if isinstance(lst, list) else ():
        if not isinstance(lg, dict):
            continue
        t0, t1, dk = _num(lg.get("t0"), None), _num(lg.get("t1"), None), _num(lg.get("deck"), None)
        a, b = _xyz(lg.get("from")), _xyz(lg.get("to"))
        if None in (t0, t1, dk, a, b) or t1 < t0:
            continue
        out.append({"kind": lg.get("kind") if isinstance(lg.get("kind"), str) else "walk", "from": a, "to": b,
                    "deck": int(dk), "t0": t0, "t1": t1})
    return out


def _fb_of(x):
    """An order's or a move's fallback kinds, read leniently."""
    fb = x.get("fb") if isinstance(x, dict) else None
    return [k for k in fb if isinstance(k, str)] if isinstance(fb, (list, tuple)) else []


# ====================================================================== 9.4 pending moves
def _prio(x):
    """An order's or a move's priority 0..3 (5.8); a v1 order has none: the floor's ask 3, else 1."""
    p = x.get("prio") if isinstance(x, dict) else None
    if isinstance(p, (int, float)) and not isinstance(p, bool) and math.isfinite(p):
        return int(max(0, min(3, p)))
    return 3 if (x or {}).get("why") in ("failing", "dark") else 1


def pending(hive, nid):
    for m in _mv(hive):
        if m["id"] == nid:
            return m
    return None


def _moves_list(hive):
    """hive["moves"] as a list of moves to append to (a save's junk there dropped)."""
    lst = hive.get("moves")
    if not isinstance(lst, list) or any(not (isinstance(m, dict) and isinstance(m.get("id"), str)) for m in lst):
        hive["moves"] = lst = list(_mv(hive))
    return lst


def cancel(H, hive, nid):
    """Her pending move dropped, and its reservation with it.  True if there was one."""
    lst = hive.get("moves")
    if not isinstance(lst, list):
        return False
    out = [m for m in lst if not (isinstance(m, dict) and m.get("id") == nid)]
    if len(out) == len(lst):
        return False
    hive["moves"] = out
    _unreserve_all(hive, nid)
    return True


def _ours(hive, nid, sm):
    tk = (sm or {}).get("taken") or {}
    return tk.get("hive") == hive.get("id") or nid in (hive.get("captives") or ())


def _deck_dark(hive, dev):
    pw = ((hive.get("eco") or {}).get("power") or {})
    failed = pw.get("failed")
    if not isinstance(failed, list) or len(failed) < 3:
        return False
    return bool(failed[K.deck_index(dev)])


def _refuse(H, hive, nid, sm, dev):
    """Why she may not be moved into dev, or None: dead, not an adult woman (target_ok), not the hive's captive, held
    elsewhere, a device that holds nobody or is down, a failing woman to anything but recovery or a passage."""
    from . import devices as D
    if sm is None or not sm.get("alive"):
        return "dead"
    if not target_ok(sm.get("sex"), sm.get("age")):
        return "not an adult woman"
    if (sm.get("taken") or {}).get("dev") is None and not takeable(sm):
        return "not one it takes"               # (as Devices.put: asked of one no device holds yet)
    if not _ours(hive, nid, sm):
        return "not the hive's"
    if sm.get("state") == "capsule":
        return "held elsewhere"
    k = _kinds().get(dev.get("kind"))
    if k is None or not getattr(k, "holds", True) or not dev.get("occ"):
        return "it holds nobody"
    if dev.get("broken") or dev.get("on", True) is False:
        return "down"
    if not (getattr(k, "recovery", False) or getattr(k, "passage", False)) and D.failing(H, nid):
        return "failing"
    return None


def _order(H, hive, o):
    """An order for a Keeper (5.8): a higher-prio order replaces a lower one for the same woman; a higher one standing
    refuses it.  Returns the order or a refusal."""
    orders = hive.get("orders")
    if not isinstance(orders, list):
        orders = hive["orders"] = []                # (junk where a save may hold it)
    mine = [x for x in orders if isinstance(x, dict) and x.get("id") == o["id"]]
    if any(_prio(x) > o["prio"] for x in mine):
        return "an order stands"
    orders[:] = [x for x in orders if not (isinstance(x, dict) and x.get("id") == o["id"])]
    orders.append(o)
    return o


def move(H, hive, nid, to, why="", prio=1, fb=(), now=None, end_t=None):
    """Move one of the hive's women to device `to` (ECONOMY 9.4, 5.8): out of the world a pending move - legs from where
    she is, the ETA their sum, the target slot reserved; in the world an order for a Keeper.  Returns the move (with
    "eta") or the order, or a refusal string.  Out of the world a woman who is loose (let go, freed) is refused: no
    pending move takes her - out of the world as in it she is the Keepers' to catch."""
    if not _v2(hive):
        return "v1 hive"
    now = _num(now, _num(H.now()))
    mgr = H.s.npcs
    hv, dev = H.devices.get(to) if isinstance(to, str) else (None, None)
    if dev is None or hv is not hive:
        return "no such device"
    sm = mgr.index.get(nid)
    why_not = _refuse(H, hive, nid, sm, dev)
    if why_not:
        return why_not
    prio = _prio({"prio": prio})
    fb = [k for k in (fb or ()) if isinstance(k, str)]
    if nid in mgr.active:
        cancel(H, hive, nid)
        o = {"id": nid, "to": dev["id"], "why": why or "move", "t": round(now, 1), "prio": prio, "fb": fb}
        return _order(H, hive, o)
    if _loose(sm):
        return "loose"
    old = pending(hive, nid)
    if old is not None:
        if _prio(old) > prio:
            return "a move stands"
        cancel(H, hive, nid)
    hv0, d0, s0 = _held_at(H, nid, sm)
    if d0 is dev:
        return "there already"
    lst = _moves_list(hive)
    if len(lst) >= MOVES_MAX:
        return "moves full"
    _unreserve_all(hive, nid)
    slot = free_slot(dev, nid, hive, sm)
    if slot is None:
        return "full"
    frm, frm_id = _place_pos(H, hive, nid, sm)
    t = now
    out = []
    for lg in legs(H, hive, frm, _dev_pos(dev)):
        t0, t = t, t + lg["est_s"]
        out.append({"kind": lg["kind"], "from": lg["from"], "to": lg["to"], "deck": lg["deck"], "t0": round(t0, 1),
                    "t1": round(t, 1)})
    m = {"id": nid, "to": dev["id"], "slot": slot, "why": why or "move", "eta": round(t, 1), "prio": prio, "fb": fb,
         "t": round(now, 1), "from": frm_id, "legs": out}
    if end_t is not None and math.isfinite(_num(end_t, math.nan)):
        m["end_t"] = round(_num(end_t), 1)
    reserve(dev, slot, nid)
    lst.append(m)
    return m


def adopt(H, hive, now):
    """Orders for women who are out of the world become pending moves (6.4: out of the world the same order is a move
    whose ETA is the sum of its legs) - before the v1 background (alien_mind._bg_orders) would carry them out at once.
    Orders to a pen, the Maw, a niche or a stand are left as they are.  Returns how many were adopted."""
    orders = hive.get("orders")
    if not orders or not isinstance(orders, list):
        return 0
    mgr = H.s.npcs
    devs = hive.get("devices") or {}
    n = 0
    for o in list(orders):
        if not isinstance(o, dict):
            continue
        nid, to = o.get("id"), o.get("to")
        if not isinstance(nid, str) or nid in mgr.active or not isinstance(to, str) or to not in devs:
            continue
        why = o.get("why") if isinstance(o.get("why"), str) else "order"
        got = move(H, hive, nid, to, why=why or "order", prio=_prio(o), fb=_fb_of(o), now=now)
        if (isinstance(got, dict) and "eta" in got) or got == "a move stands":
            if o in orders:
                orders.remove(o)
            n += 1
    return n


def _to_order(H, hive, m, now):
    """She came into the world before her move was done: an order for a Keeper with the legs she has left (9.4)."""
    left = [{k: lg[k] for k in ("kind", "from", "to", "deck", "t0", "t1")} for lg in _legs_of(m) if lg["t1"] > now]
    slot = m.get("slot")
    o = {"id": m.get("id"), "to": m.get("to"), "why": (m.get("why") if isinstance(m.get("why"), str) else None) or "move",
         "t": round(now, 1), "prio": _prio(m), "fb": _fb_of(m), "legs": left or None,
         "slot": slot if isinstance(slot, int) and not isinstance(slot, bool) else None}
    got = _order(H, hive, o)
    lst = hive.get("moves") or []
    if m in lst:
        lst.remove(m)
    if not isinstance(got, dict):
        _unreserve_all(hive, m.get("id"))
    return got


def _gone(H, hive, m, sm):
    """Is her move to be dropped?  She is dead, no longer the hive's, its device is gone (or not the hive's), or it is
    stale (_stale: loose now, or no longer where it was planned from)."""
    nid = m.get("id")
    if sm is None or not sm.get("alive") or not _ours(hive, nid, sm):
        return True
    to = m.get("to")
    hv, dev = H.devices.get(to) if isinstance(to, str) else (None, None)
    return dev is None or hv is not hive or _stale(H, hive, m, sm)


def _usable(hive, dev, slot, nid):
    """May her move land in (dev, slot)?  Up, not on a dark deck, the slot free and not anyone else's."""
    if dev is None or dev.get("broken") or dev.get("on", True) is False or _deck_dark(hive, dev):
        return False
    occ = dev.get("occ") or ()
    if slot is None or not (0 <= slot < len(occ)) or (occ[slot] and occ[slot] != nid):
        return False
    r = reserved(dev, slot)
    return r is None or r == nid


def _landing(H, hive, m, sm, dev):
    """Where her move lands: its reserved slot, another free one in the same device, else the first device of its
    fallback kinds with a slot - or None.  A device that would refuse her now (she has begun to fail since the move
    was planned and it is no place of recovery; it broke) is passed over for the fallbacks (a failing woman: recovery
    only)."""
    from . import devices as D
    nid = m.get("id")
    slot = m.get("slot")
    if dev is not None and _refuse(H, hive, nid, sm, dev) is None:
        if isinstance(slot, int) and _usable(hive, dev, slot, nid):
            return dev, slot
        s2 = free_slot(dev, nid, hive, sm)
        if s2 is not None and _usable(hive, dev, s2, nid):
            return dev, s2
    fail = D.failing(H, nid)
    for kind in _fb_of(m):
        if fail and kind not in D.RECOVERY:
            continue
        for d2 in sorted(H.devices.devices_of(hive, kind), key=lambda d: d.get("id")):
            s3 = free_slot(d2, nid, hive, sm)
            if s3 is not None and _usable(hive, d2, s3, nid) and _refuse(H, hive, nid, sm, d2) is None:
                return d2, s3
    return None


def _out_of_pens(hive, nid):
    for pen in hive.get("pens") or ():
        occ = pen.get("occ") if isinstance(pen, dict) else None
        if isinstance(occ, list) and nid in occ:
            occ.remove(nid)


def _complete(H, hive, nid, now):
    """Land her move (its time has come): her old place and her new one are both worked up to her ETA first - the old
    one holding her, the new one without her - then she is put in (put_record: her old place released in the same
    step), her clock in the new place starting at the ETA.  So both places and her body run exactly to the ETA at every
    tier.  The landing is noted for the ledger (LAST[hive]["land"]: when, from where, to where, who, failing - the
    settle reads who was where over the beat).  Returns the (loads, writes) done."""
    from . import devices as D
    m = pending(hive, nid)
    if m is None:
        return 0, 0
    mgr = H.s.npcs
    sm = mgr.index.get(nid)
    if _gone(H, hive, m, sm):
        cancel(H, hive, nid)                        # (dead, not the hive's, her target gone, or stale: dropped)
        return 0, 0
    if nid in mgr.active:
        _to_order(H, hive, m, now)
        return 0, 0
    hv, dev = H.devices.get(m.get("to"))
    land = _landing(H, hive, m, sm, dev)
    if land is None:
        cancel(H, hive, nid)                        # (nowhere to land: she stays; the Cantor decides again)
        return 0, 0
    d2, s2 = land
    eta = min(now, _num(m.get("eta"), now))
    h0, d0, s0 = _held_at(H, nid, sm)
    stop = _due(hive, eta)
    for d in (d0, d2):
        if d is not None and _num(d.get("wt"), now) < eta:
            work_one(H, hive, d, eta, stop)         # (each place to the ETA: who was in it until then, and who not)
    t_sw = _work_her(H, hive, d0, s0, nid, sm, eta) if d0 is not None else eta
    end = _num((sm.get("taken") or {}).get("end_t"), None) if d0 is not None else None     # (her session's there)
    lst = hive.get("moves") or []
    if m in lst:
        lst.remove(m)
    _unreserve_all(hive, nid)
    why = H.devices.put_record(nid, d2["id"], s2, by=hive.get("cantor"), how="keeper",
                               end_t=D.end_now(H, hive, d2, s2, sm.get("med"), min(now, t_sw), m.get("end_t")))
    if why is not None:                             # (her session's clock from her ETA, whatever the beat that lands her;
        #                                              never past the end she keeps from the place a stop took her out of)
        return (1, 0) if why in ("no record", "held elsewhere") else (0, 0)
    _out_of_pens(hive, nid)
    _set_clock(d2, s2, nid, min(now, t_sw))
    rec = LAST.setdefault(hive.get("id"), {})
    rec["landed"] = rec.get("landed", 0) + 1
    rec.setdefault("land", []).append((round(min(now, t_sw), 3), d0.get("id") if d0 is not None else None, d2["id"],
                                       nid, bool(D.failing(H, nid)), end, s0))  # (end: her session's there - over before
    return 1, 1                                     #  her Keeper came, the ledger counts her work up to it; s0: her seat)


def _land(H, hive, now):
    """The moves whose time has come landed at the start of the beat's turn of the devices (so the places are worked to
    each ETA before the slice), by priority then ETA, while the beat's I/O budget lasts (a put_record: one load, one
    write); the rest wait for the next beat with their clocks stopped at their ETAs.  Returns how many landed."""
    due = [m for m in _mv(hive) if _num(m.get("eta"), math.inf) <= now]
    if not due:
        return 0
    due.sort(key=lambda m: (-_prio(m), _num(m.get("eta")), str(m.get("id"))))
    n = 0
    for m in due:
        if pending(hive, m.get("id")) is not m:
            continue
        if not _spend(hive, now, 1, 1):
            break
        try:
            got = _complete(H, hive, m.get("id"), now)
        except Exception:
            errors.report("the Hollow (background): a move landing", who=m.get("id"))
            got = None
        _charge(hive, now, (1, 1), got)
        n += 1 if got == (1, 1) else 0
    return n


def moves(H, hive, now):
    """The beat's pending moves (ECONOMY 9.4, 9.3): a woman who has come into the world before her move landed -> an
    order for a Keeper with the legs she has left; one dead, gone from the hive or whose place is gone -> dropped; the
    queued operations run with what the beat's I/O budget has left; reservations nobody stands behind lifted.  The moves
    themselves land at the start of the cursor (their places worked to the ETA first).  Returns how many moves landed in
    this beat."""
    if not _v2(hive):
        return 0
    now = _num(now, _num(H.now()))
    mgr = H.s.npcs
    hid = hive.get("id")
    _budget(hive, now)
    if hive.get("moves"):
        for m in list(_moves_list(hive)):
            nid = m["id"]
            try:
                sm = mgr.index.get(nid)
                if _num(m.get("eta"), None) is None or _gone(H, hive, m, sm):
                    cancel(H, hive, nid)            # (no time it could land at; dead, gone, or stale: dropped)
                    continue
                if nid in mgr.active:
                    _to_order(H, hive, m, now)
            except Exception:
                errors.report("the Hollow (background): a pending move", who=nid)
                cancel(H, hive, nid)                # (one bad record never stops the queue and the sweep)
    io_step(H, hive, now)
    _sweep(H, hive)
    return int(LAST.get(hid, {}).get("landed", 0))


# ====================================================================== audit 2 #5: the moves message
def _seg_dist(p, a, b):
    """Horizontal distance from p to the segment a-b."""
    ax, az, bx, bz = a[0], a[2], b[0], b[2]
    dx, dz = bx - ax, bz - az
    L = dx * dx + dz * dz
    u = 0.0 if L <= 1e-12 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[2] - az) * dz) / L))
    return math.hypot(p[0] - (ax + u * dx), p[2] - (az + u * dz))


def moves_msg(H, hive, now=None, pos=None):
    """The browser's `moves` message (audit 2 #5): every pending move of a woman out of the world with a leg still to
    walk on the player's deck within MOVES_R of the player - {t: 'hollow', kind: 'moves', hive, list: [{nid, lk, legs:
    [{from, to, deck, t0, t1}]}]} (lk: her look, the index's look cache sm["hl"], or None) - or None."""
    lst = hive.get("moves") if isinstance(hive, dict) else None
    if not lst:
        return None
    try:
        p = [float(v) for v in (pos if pos is not None else H.s.player.pos)]
    except Exception:
        return None
    now = _num(now, _num(H.now()))
    pd = deck_at(hive, p)
    mgr = H.s.npcs
    out = []
    for m in _mv(hive):
        if m["id"] in mgr.active:
            continue
        got = []
        for lg in _legs_of(m):                      # (read leniently: junk legs where a save may hold them left out)
            if lg["deck"] != pd or lg["t1"] <= now or _seg_dist(p, lg["from"], lg["to"]) > MOVES_R:
                continue
            got.append({"from": lg["from"], "to": lg["to"], "deck": lg["deck"], "t0": lg["t0"], "t1": lg["t1"]})
        if got:
            sm = mgr.index.get(m["id"]) or {}
            out.append({"nid": m["id"], "lk": sm.get("hl"), "legs": got})
    if not out:
        return None
    return {"t": "hollow", "kind": "moves", "hive": hive.get("id"), "list": out}
