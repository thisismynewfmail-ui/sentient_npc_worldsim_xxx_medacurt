"""The current an NPC Display Stand runs through whoever it holds (sim/display.py): the Shock Stick's own shock - the same harm
through the same wound model (life/wounds.py "shock") - let in at one cuff and out at another, again and again.

  a jolt    The field charges for a moment (CHARGE: it can be heard and seen to climb), then the current takes the way of least
            resistance from cuff to cuff (way()): hand to hand through the chest, hand to foot, foot to foot, the waist.  Sweat
            opens a way, charred skin closes it, and with the power right up it goes in at both wrists and out at both ankles.
            As long as it runs every muscle on the way is locked (d seconds), then it lets go of them in jerks (c seconds).  How
            long is a matter of the power and of the interval: at a jolt a second nobody gets to breathe out.
  for now   rt["el"] (never saved): the dose - what has piled up in them, half of it gone in some fifteen seconds -, the breath,
            the tremble, the sweat, the heart (stumbling, or stopped), a fit, the beat of it they have learned and the dread of
            the next one.  Enough of it and they pass out; more, and it is a fit.  A heart that stops, the field shocks back: a
            stand never lets anyone die.
  for good  n.d["volts"] (saved): how often, how much, how bad, by whom; how deep it is burnt into the skin under each cuff; a
            weak heart; singed hair; a stammer; the startle - and the beat they still count.  The hands and feet it went in and
            out at are numb and shake (life/body.py nerves).  It fades over days (fade()).

What they feel, say and do about it, and what everybody makes of it who sees or hears it, is ai/shocked.py.  The browser is told
of every jolt ({"t": "fx", "kind": "display_charge" | "display_jolt" | "display_heart"}) and of what is left of it (state(), the
snapshot's disp.el): web/js/weapons/volt.js moves the body, web/js/weapons/current.js draws the current.
"""
import math

from ..ai import shocked as SK
from ..core import errors
from ..core.rng import clamp
from ..life import anatomy as AN
from ..life import wounds as WD
from ..life.memory import GAME_DAY
from . import display_cfg as DC

CHARGE = 0.6                 # s the field charges before a jolt (less where they come faster than that)
EBB = 22.0                   # s in which what has piled up in them falls to a third
DMG = 0.9                    # what one of them does to the skin it goes through, at half the power (a Shock Stick's: .8)
KEEP = 0.35                  # (the field holds them as they are: no part under a cuff is ever burnt down below this)
REVIVE = 3.4                 # s a stopped heart is left before the field shocks it back
# the skin under each cuff: left wrist, right wrist, left ankle, right ankle, waist - (the part, how far down it)
CUFFS = (("l_forearm", 0.86), ("r_forearm", 0.86), ("l_shin", 0.88), ("r_shin", 0.88), ("abdomen", 0.7))
ENDS = ("l_hand", "r_hand", "l_foot", "r_foot")
# how much of it the heart gets, by the way it takes
HEART = {(0, 1): 0.9, (0, 2): 1.0, (0, 3): 1.0, (1, 2): 0.75, (1, 3): 0.75, (2, 3): 0.04, (0, 4): 0.7, (1, 4): 0.55, (2, 4): 0.05, (3, 4): 0.05}
ALL = 1.1


def _f(v, d=0.0):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return d
    return v if math.isfinite(v) else d


def human(n):
    b = n.body
    return b.species == "human" and not b.other and not n.d.get("species") and not n.d.get("android")


# ------------------------------------------------------------------------------------------------- for good
def volts(n, make=False):
    """What they carry with them of it (n.d["volts"]), made safe to use; None when there is nothing."""
    v = n.d.get("volts")
    if not isinstance(v, dict):
        if not make:
            return None
        v = n.d["volts"] = {}
    if v.get("ok") is not True:
        for k in ("n", "sum", "worst", "heart", "hair", "fits", "outs", "stops", "st", "stam", "wets"):
            v[k] = max(0.0, _f(v.get(k)))
        for k in ("n", "fits", "outs", "stops", "wets"):
            v[k] = int(v[k])
        c = v.get("cuff")
        v["cuff"] = [clamp(_f(x)) for x in c][:5] if isinstance(c, list) else []
        v["cuff"] += [0.0] * (5 - len(v["cuff"]))
        if not isinstance(v.get("by"), dict):
            v["by"] = {}
        v["ok"] = True
    return v


def fade(n, now):
    """Every few seconds of the world, for whoever has been through it: a little less of it each day."""
    v = volts(n)
    if v is None:
        return
    dt = now - _f(v.get("tl"), now)
    v["tl"] = round(now, 1)
    if dt <= 0.0 or n.d.get("display"):
        return
    day = dt / GAME_DAY
    v["stam"] = round(v["stam"] * 0.5 ** (day / 0.8), 4)
    v["st"] = round(v["st"] * 0.5 ** (day / 2.5), 4)
    v["heart"] = round(v["heart"] * 0.5 ** (day / 4.0), 4)
    v["hair"] = round(max(0.0, v["hair"] - day / 9.0), 4)           # (it has to grow out)
    v["cuff"] = [round(max(0.0, x - day / 7.0), 4) for x in v["cuff"]]


# ------------------------------------------------------------------------------------------------- for now
def store(n, rt, now):
    """What is going on in them as long as it lasts (rt["el"])."""
    el = rt.get("el")
    if el is None:
        v = volts(n) or {}
        el = rt["el"] = {"n": 0, "dose": 0.0, "last": None, "t0": now, "until": -1e9, "lock": -1e9, "now": None, "pair": None,
                         "beat": v.get("beat"), "sure": 0.35 if v.get("beat") else 0.0, "dread": 0.0, "br": 0.0, "tr": 0.0, "sweat": 0.0,
                         "arr": -1e9, "stop": None, "stopped": -1e9, "under": None, "fit": None, "fitted": -1e9, "fainted": -1e9, "wet": 0.0, "nose": 0.0, "mouth": 0.0,
                         "was": None, "base": {}, "ow": {}, "told": 0, "mood": None}
    return el


def recent(n, now, within=12.0):
    """How lately, and how badly, somebody held is being shocked: 0 .. 1 (for whoever looks on)."""
    el = (getattr(n, "disp_rt", None) or {}).get("el")
    if not el or el["last"] is None or now - el["last"] > within:
        return 0.0
    return clamp(0.4 + 0.6 * el["dose"])


# ------------------------------------------------------------------------------------------------- the way it takes
def way(n, el, cfg, p, rng):
    """In at which cuffs, out at which (two lists)."""
    v = volts(n, True)
    if p >= 0.85 and rng.random() < (p - 0.8) * 2.0:
        return [0, 1], [2, 3]                                     # (all four at once)
    cuffs = [0, 1, 2, 3] + ([4] if cfg.get("waist") else [])
    last, ways = el.get("pair"), []
    r = [(1.0 if c != 4 else 1.25) * (1.0 - 0.4 * el["sweat"]) + 1.1 * v["cuff"][c] for c in range(5)]
    for a in cuffs:
        for z in cuffs:
            if a == z or a > z and a > 1:
                continue
            w = 1.0 / (r[a] + r[z]) ** 2
            if last == (a, z):
                w *= 0.22                                         # (the way it has just gone is burnt dry)
            elif last == (z, a):
                w *= 0.5
            if a > 1 and z > 1:
                w *= 0.6
            ways.append(((a, z), w))
    x = rng.random() * sum(w for _, w in ways)
    for pair, w in ways:
        x -= w
        if x <= 0.0:
            break
    return [pair[0]], [pair[1]]


def plan(n, el, cfg, p, iv, rng, back=False):
    """One jolt, as it is going to be: in at a, out at z, p how strong, d how long they are locked, c how long it jerks them."""
    room = iv if iv > 0.0 else 9.0
    if back:
        a, z, p = [0, 1], [2, 3], 1.0
    else:
        p = clamp(p * rng.uniform(0.93, 1.07), 0.05, 1.0)
        a, z = way(n, el, cfg, p, rng)
    d = 0.9 if back else min(0.42 * room, 0.35 + 1.25 * p + rng.uniform(0.0, 0.35))
    c = min(0.30 * room, 0.35 + 1.1 * p * rng.uniform(0.7, 1.2))
    return {"a": a, "z": z, "p": round(p, 3), "d": round(d, 2), "c": round(c, 2), "s": rng.randrange(1 << 16), "back": back}


def heart_share(a, z):
    if len(a) > 1:
        return ALL
    i, j = min(a[0], z[0]), max(a[0], z[0])
    return HEART.get((i, j), 0.5)


# ------------------------------------------------------------------------------------------------- each tick
def tick(ds, n, d, cfg, rt, now, dt):
    """The whole of it, each tick of somebody held (DisplayStands._update_held, before their sensations are felt)."""
    iv = DC.SHOCK_S.get(cfg.get("shock", "0s"), 0.0)
    el = rt.get("el")
    due = None
    if iv > 0.0:
        if rt.get("shock_t") is None:
            rt["shock_t"] = now + iv                              # (the first of them an interval after it is set)
        elif rt.get("shock_iv") not in (None, iv):
            last = el["last"] if el is not None and el["last"] is not None else now
            rt["shock_t"] = max(now + 0.25, last + iv)            # (another interval: counted from the last one)
        rt["shock_iv"] = iv
        due = rt["shock_t"]
    elif rt.get("shock_t") is not None:
        rt["shock_t"] = rt["shock_iv"] = None
    hand = rt.get("hand")
    by_hand = hand is not None and (due is None or hand[0] <= due)
    if by_hand:
        due = hand[0]
    if due is None and el is None:
        return
    el = store(n, rt, now)
    pl = rt.get("volt_pl")
    if due is None:
        rt["volt_pl"] = None
    else:
        lead = CHARGE if by_hand or iv <= 0.0 else min(CHARGE, 0.3 * iv)
        if pl is None and now >= due - lead:
            pl = rt["volt_pl"] = plan(n, el, cfg, _f(cfg.get("volt"), 0.6), iv, ds.s.npcs.rng, back=by_hand and hand[1])
            _tell(ds, n, d, {"kind": "display_charge", "s": round(max(0.05, due - now), 2), "p": pl["p"], "a": pl["a"], "z": pl["z"], "sd": pl["s"]})
        if pl is not None and now >= due:
            rt["volt_pl"] = None
            if by_hand:
                rt["hand"] = None
                if iv > 0.0:
                    rt["shock_t"] = max(rt["shock_t"], now + min(iv, 1.0))
            else:
                rt["shock_t"] = due + iv if due + iv > now + 0.2 else now + iv
            jolt(ds, n, d, rt, el, pl, iv, now)
    ebb(ds, n, d, rt, el, now, dt)
    if iv <= 0.0 and rt.get("hand") is None and el["n"] == 0 and now - el["t0"] > 5.0 or \
            el["last"] is not None and now - el["last"] > 240.0 and el["dose"] < 0.01 and el["wet"] < 0.05 and iv <= 0.0:
        rt["el"] = None                                           # (it is over, and there is nothing left of it but what stays)


def by_hand(ds, n, rt, now, by=None):
    """The panel's "Jolt now": one of them, as soon as the field has charged.  False while one is on its way, or running."""
    el = rt.get("el")
    if rt.get("hand") is not None or rt.get("volt_pl") is not None or el is not None and (now < el["until"] - 0.15 or el["stop"] is not None):
        return False
    rt["hand"] = (now + CHARGE, False)
    return True


def _tell(ds, n, d, msg):
    at = d.get("at") or [0, 0, 0]
    ds.s.app.broadcast(dict({"t": "fx", "id": n.id, "at": list(at)}, **msg))


# ------------------------------------------------------------------------------------------------- the jolt
def jolt(ds, n, d, rt, el, pl, iv, now):
    mgr, b, rng = ds.s.npcs, n.body, ds.s.npcs.rng
    p, a, z = pl["p"], pl["a"], pl["z"]
    man = human(n)
    out = b.unconscious
    v = volts(n, True)
    by = SK.known(mgr, n, d.get("by"))
    if el["was"] is None:
        el["was"] = {"hr": b.hr, "stamina": b.stamina, "adrenaline": b.adrenaline}
    # the harm of it: what a Shock Stick does, at every cuff it goes in or out at
    k0, s0 = len(b.effects), len(b.sensations)
    many = len(a) > 1
    for cuff, k in [(c, 1.0) for c in a] + [(c, 0.8) for c in z]:
        part, vv = CUFFS[cuff]
        q = b.parts[part]
        hp0 = q["hp"]
        el["base"].setdefault(part, q["pain"])
        face = 0 if rng.random() < 0.62 else 1
        try:
            b.hit(part, DMG * (0.5 + p) * k, "shock", by, rng, now=now, face=face, u=0.5 + rng.uniform(-0.04, 0.04), v=vv, shk=max(0.05, p * k * (0.8 if many else 1.0)))
        except Exception:
            errors.report("the display field: the harm of the current", who=n.id)
        q["hp"] = max(q["hp"], min(hp0, q["max"] * KEEP))
        c = v["cuff"][cuff]
        deep = c + (0.008 + 0.05 * p * p * min(1.6, pl["d"] + 0.3)) * k * (1.0 - 0.6 * c)
        v["cuff"][cuff] = round(min(1.0, deep), 4)
        _char(b, part, vv, v["cuff"][cuff], now, by)
        if man and cuff < 4:
            e = ENDS[cuff]
            b.nerves[e] = round(min(0.95, b.nerves.get(e, 0.0) + 0.02 * p * p * k * (1.0 - b.nerves.get(e, 0.0))), 4)
    del b.effects[k0:]                                            # (what it leaves in them is kept here, not piled up in there)
    del b.sensations[s0:]
    b.stamina = max(0.05, b.stamina)
    # what piles up
    end = n.stats.get("endurance", 0.5)
    frail = 1.25 - 0.5 * end + (0.2 if n.age > 60 else 0.0)
    el["n"] += 1
    el["dose"] = min(1.7, el["dose"] + 0.115 * p ** 1.3 * min(2.2, pl["d"]) * frail * (1.25 if many else 1.0))
    el["pair"] = (a[0], z[0]) if not many else None
    gap = now - el["last"] if el["last"] is not None else None
    early = _beat(el, gap)
    came = el["dread"]                                            # (did they see it coming?)
    el["last"], el["lock"], el["until"] = now, now + pl["d"], now + pl["d"] + pl["c"]
    el["now"] = [a, z, p, now, pl["d"], pl["c"], pl["s"]]
    el["sweat"] = min(1.0, el["sweat"] + 0.06 + 0.08 * p)
    el["tr"] = max(el["tr"], min(1.0, 0.25 + 0.45 * p + 0.35 * el["dose"]))
    dose = el["dose"]
    # the heart, a fit, passing out
    hs = heart_share(a, z)
    ev = {}
    if pl["back"]:
        if el["stop"] is not None:
            el["stop"] = el["under"] = None
            ev["back"] = 1
            el["arr"] = now + 8.0
            rt["ko_until"] = None
            b.unconscious = False
            b.consciousness = max(b.consciousness, 0.6)
            out = False
    elif man:
        if hs > 0.3 and rng.random() < (p - 0.42) * hs * (0.2 + 0.5 * dose) * (1.0 + v["heart"]):
            el["arr"] = now + rng.uniform(4.0, 9.0) * (0.7 + 0.6 * p)
            v["heart"] = round(min(1.0, v["heart"] + 0.03 * p), 4)
            b.organs["heart"] = max(0.6, b.organs["heart"] - 0.01)
            ev["arr"] = 1
        if hs > 0.5 and now - el["stopped"] > 90.0 and rng.random() < max(0.0, p - 0.8) * hs * max(0.0, dose - 0.65) * 1.1 * (1.0 + v["heart"]):
            el["stop"], el["stopped"] = now + pl["d"] + 0.3, now
            v["stops"] += 1
            v["heart"] = round(min(1.0, v["heart"] + 0.2), 4)
            ev["stop"] = 1
        elif not out and el["fit"] is None and now - el["fitted"] > 45.0 and rng.random() < (dose - 0.62 - 0.25 * end) * 0.45:
            secs = rng.uniform(7.0, 13.0) + 4.0 * p
            el["fit"], el["fitted"] = (now + pl["d"], secs), now
            v["fits"] += 1
            ev["fit"] = round(secs, 1)
        elif not out and now - el["fainted"] > 25.0 and rng.random() < max(0.0, dose - 0.45) * 0.24 * (1.35 - end):
            el["fainted"] = now
            v["outs"] += 1
            ev["ko"] = 1
        if not el["wet"] and ("fit" in ev or "stop" in ev or rng.random() < max(0.0, dose - 0.4) * 0.09 * (0.3 + b.bladder)) and b.bladder > 0.06:
            el["wet"] = round(clamp(0.45 + 0.55 * b.bladder), 2)
            v["wets"] += 1
            b.bladder = 0.02
            ev["wet"] = 1
        if not el["nose"] and p > 0.5 and rng.random() < 0.02 + 0.05 * dose:
            el["nose"] = 1.0
        if not el["mouth"] and rng.random() < 0.03 + 0.05 * p:
            el["mouth"] = 1.0                                     # (they have bitten into their tongue)
            ev["bit"] = 1
        v["hair"] = round(min(1.0, v["hair"] + 0.012 + 0.03 * p * p), 4)
    if "ko" in ev or "fit" in ev or "stop" in ev:
        rest = rng.uniform(6.0, 13.0) + 5.0 * max(0.0, dose - 0.6)
        at = el["stop"] if "stop" in ev else el["fit"][0] if "fit" in ev else el["until"] - 0.1
        el["under"] = (at, at + 1e4 if "stop" in ev else at + (el["fit"][1] if "fit" in ev else 0.0) + rest)     # (out cold: from when, until when)
    elif out and "back" not in ev and el["fit"] is None and el["stop"] is None and rng.random() < 0.15 + 0.35 * p:
        rt["ko_until"] = el["until"] + 0.3                        # (it tears them awake)
        ev["up"] = 1
    if "stop" in ev:
        rt["hand"] = (now + REVIVE + pl["d"], True)               # (the field has noticed: it charges)
        if rt.get("shock_t") is not None:
            rt["shock_t"] = max(rt["shock_t"], now + REVIVE + pl["d"] + iv)
        _tell(ds, n, d, {"kind": "display_heart", "s": round(REVIVE + pl["d"], 2)})
    # for good
    v["n"] += 1
    v["sum"] = round(v["sum"] + p * pl["d"], 2)
    v["worst"] = round(max(v["worst"], p), 3)
    v.setdefault("t0", round(now, 1))
    v["t"] = round(now, 1)
    if by:
        w = v["by"].get(by)
        if not isinstance(w, list) or len(w) != 2:
            w = v["by"][by] = [0, 0.0]
            if len(v["by"]) > 12:
                v["by"].pop(min(v["by"], key=lambda q: _f((v["by"][q] or [0])[0])), None)
        w[0], w[1] = int(_f(w[0])) + 1, round(_f(w[1]) + p, 2)
    v["st"] = round(min(1.0, v["st"] + (0.012 + 0.03 * p) * (1.0 - v["st"])), 4)
    v["stam"] = round(min(1.0, v["stam"] + (0.01 + 0.03 * p) * (1.0 - v["stam"])), 4)
    if el["beat"] and el["sure"] > 0.5:
        v["beat"] = round(el["beat"], 2)
    # seen and heard
    msg = {"kind": "display_jolt", "q": el["n"], "a": a, "z": z, "p": p, "d": pl["d"], "c": pl["c"], "k": round(dose, 2), "sd": pl["s"]}
    if out:
        msg["out"] = 1
    for k in ("fit", "ko", "arr", "stop", "back", "wet"):
        if k in ev:
            msg[k] = ev[k]
    _tell(ds, n, d, msg)
    mgr.hear_noise(n.pos, 0.55 + 0.6 * p, "zap", n.id, {"by": d.get("by")})
    # felt: as one blow of the nerves (NPCManager._feel, then ai/display_mind.py on_touch, which hands it to ai/shocked.py)
    b.sense(CUFFS[a[0]][0], "pain", clamp(0.45 + 0.6 * p), source=d.get("by"),
            data={"shock": True, "jolt": {"p": p, "a": a, "z": z, "d": pl["d"], "c": pl["c"], "ev": ev, "early": early, "came": came, "heart": hs, "out": out, "iv": iv}})
    _reaches(ds, n, d, p, now, rng)


def _char(b, part, vv, deep, now, by):
    """The skin under a cuff, burnt a little deeper every time: a ring of it, seen from in front and from behind."""
    if deep < 0.22:
        return
    want = round(min(1.0, 0.1 + deep * 0.95), 2)
    for face in (0, 1):
        if face and deep < 0.45:
            break
        mk = next((m for m in WD.marks_of(b) if m.get("p") == part and m.get("k") == "burn" and m.get("f") == face and not m.get("scar") and abs(_f(m.get("v")) - vv) < 0.2), None)
        if mk is None:
            WD.add_mark(b, part, "burn", want, now, face, 0.5, vv, None, by)
        elif want - _f(mk.get("s")) > 0.07:
            mk["s"], mk["t"] = want, round(now, 1)
            b.mark_v = int(getattr(b, "mark_v", 0) or 0) + 1
    q = b.parts[part]
    q["burn"] = round(max(q["burn"], min(1.0, deep * 0.85)), 4)


def _beat(el, gap):
    """They learn how often it comes.  True when this one was sooner than they thought."""
    if gap is None:
        return False
    beat = el["beat"]
    if beat and abs(gap - beat) < 0.18 * beat + 0.1:
        el["beat"] = beat + (gap - beat) * 0.4
        el["sure"] = min(1.0, el["sure"] + 0.22)
        return False
    early = bool(beat) and gap < beat and el["sure"] > 0.4
    if el["sure"] < 0.4 or not beat:
        el["beat"], el["sure"] = gap, 0.3
    else:
        el["sure"] = max(0.15, el["sure"] - 0.4)
    return early


def _reaches(ds, held, d, p, now, rng):
    """Whoever has their hands on the plate as it goes off gets some of it."""
    mgr, at = ds.s.npcs, d.get("at") or [0, 0, 0]
    for o in list(mgr.active.values()):
        if o is held or not o.alive or o.d.get("display") or abs(o.pos[0] - at[0] - 0.5) > 2.4 or abs(o.pos[2] - at[2] - 0.5) > 2.4:
            continue
        cur = getattr(mgr.brains.get(o.id), "current", None)
        if cur is None or cur.name != "free_field" or getattr(cur, "phase", None) != "pry" or o.anim != "hammer" or rng.random() > 0.3 + 0.4 * p:
            continue
        try:
            SK.bitten(mgr, o, held, p, now)
        except Exception:
            errors.report("the display field: the current in somebody at the plate", who=o.id)


# ------------------------------------------------------------------------------------------------- between them
def ebb(ds, n, d, rt, el, now, dt):
    b = n.body
    el["dose"] *= math.exp(-dt / EBB)
    dose = el["dose"]
    if now < el["until"]:
        el["br"] = min(1.0, 0.45 + 0.5 * dose + 0.3 * (el["now"][2] if el["now"] else 0.5))         # (held as long as it runs: then torn)
    else:
        el["now"] = None
        el["br"] *= math.exp(-dt / (3.5 + 6.0 * dose))
    if el["under"] is not None and now >= el["under"][0]:
        rt["ko_until"], el["under"] = el["under"][1], None
        b.unconscious = True
    if now >= el["until"]:
        el["tr"] = max(min(0.6, 0.5 * dose), el["tr"] * math.exp(-dt / 9.0))
    el["sweat"] *= math.exp(-dt / 70.0)
    if el["wet"]:
        el["wet"] = max(0.0, el["wet"] - dt / 900.0)
    for k, secs in (("nose", 90.0), ("mouth", 60.0)):
        if el[k]:
            el[k] = max(0.0, el[k] - dt / secs)
    burnt = (volts(n) or {}).get("cuff") or [0.0] * 5
    for i, (part, _) in enumerate(CUFFS):
        if part in el["base"]:
            q = b.parts[part]
            lo = min(1.0, el["base"][part] + 0.4 * burnt[i])
            if q["pain"] > lo:
                q["pain"] = max(lo, q["pain"] - 0.045 * dt)
    was = el["was"]
    if was is not None:
        # (no blood is pumped any faster for it in the end: the field gives the body back as it was)
        stop = el["stop"] is not None and now >= el["stop"]
        want = 0.0 if stop else min(190.0, was["hr"] + 70.0 * dose + 25.0 * el["dread"])
        b.hr += (want - b.hr) * min(1.0, dt * (1.5 if stop else 0.3))
        b.stamina = min(max(was["stamina"], b.stamina), b.stamina + 0.02 * dt)
        b.adrenaline = max(min(was["adrenaline"], b.adrenaline), b.adrenaline - 0.03 * dt)
    fit = el["fit"]
    if fit is not None and now > fit[0] + fit[1]:
        el["fit"] = None
        el["br"] = 0.9
    # the dread of the next one: it grows as it comes near, and has nothing to go by when it doesn't
    want = 0.0
    if rt.get("volt_pl") is not None:
        want = 1.0                                                # (they can hear it climb)
    elif el["beat"] and el["last"] is not None and el["sure"] > 0.3 and now >= el["until"]:
        lead = min(1.6, 0.45 * el["beat"])
        left = el["last"] + el["beat"] - now
        if left < lead:
            want = clamp((lead - left) / lead) if left > -0.2 else math.exp((left + 0.2) / 6.0)
        want *= clamp(el["sure"] * 1.2)
    elif rt.get("shock_t") is not None and el["n"] == 0:
        want = 0.5
    el["dread"] += (want - el["dread"]) * min(1.0, dt * (7.0 if want > el["dread"] else 2.5))


# ------------------------------------------------------------------------------------------------- what the browser and the inspector are told
def state(n, rt, now):
    """The snapshot's disp.el: only what there is of it.  q how many, k the dose, d dread, b out of breath, t the tremble, s sweat, w wet, n a
    nose that bleeds, m a bitten tongue, z a fit [how long already, how long in all], h the heart (1 it stumbles, 2 it stands still), c how
    deep each cuff has burnt, r singed hair, j the jolt that is running [in, out, power, how long already, lock, jerks, seed]."""
    el = (rt or {}).get("el")
    v = volts(n)
    if el is None and v is None:
        return None
    o = {}
    if v is not None:
        if v["hair"] > 0.04:
            o["r"] = round(v["hair"], 2)
        if max(v["cuff"]) > 0.04:
            o["c"] = [round(x, 2) for x in v["cuff"]]
    if el is not None:
        o["q"] = el["n"]
        for k, x in (("k", el["dose"]), ("d", el["dread"]), ("b", el["br"]), ("t", el["tr"]), ("s", el["sweat"]), ("w", el["wet"])):
            if x > 0.03:
                o[k] = round(x, 2)
        for k, x in (("n", el["nose"]), ("m", el["mouth"])):
            if x > 0.0:
                o[k] = 1
        if el["fit"] is not None and now >= el["fit"][0]:
            o["z"] = [round(now - el["fit"][0], 1), round(el["fit"][1], 1)]
        if el["stop"] is not None:
            o["h"] = 2 if now >= el["stop"] else 1
        elif now < el["arr"]:
            o["h"] = 1
        j = el["now"]
        if j is not None and now < el["until"]:
            o["j"] = [j[0], j[1], j[2], round(now - j[3], 2), j[4], j[5], j[6]]
    return o or None


def debug(n, rt, now):
    """For the F6 inspector."""
    el, v = (rt or {}).get("el"), volts(n)
    o = {}
    if el is not None:
        o.update({"jolts": el["n"], "dose": round(el["dose"], 2), "dread": round(el["dread"], 2), "breath": round(el["br"], 2),
                  "beat": round(el["beat"], 1) if el["beat"] else None, "sure": round(el["sure"], 2),
                  "fit": el["fit"] is not None, "heart": "stopped" if el["stop"] is not None else "stumbling" if now < el["arr"] else "beating"})
    if v is not None:
        o["ever"] = {"jolts": v["n"], "worst": v["worst"], "fits": v["fits"], "outs": v["outs"], "stops": v["stops"], "burnt": [round(x, 2) for x in v["cuff"]],
                     "startle": round(v["st"], 2), "stammer": round(v["stam"], 2), "hair": round(v["hair"], 2)}
        if n.body.nerves:
            o["ever"]["numb"] = {k: round(x, 2) for k, x in n.body.nerves.items()}
    return o or None


# ------------------------------------------------------------------------------------------------- let go
def let_go(ds, n, rt, now):
    """The field has opened: their legs don't hold them, and it goes on in them for a while (after display_mind.on_release)."""
    el = (rt or {}).get("el")
    if el is None or el["n"] == 0:
        return
    rt["el"] = None
    b, dose, mgr = n.body, el["dose"], ds.s.npcs
    since = now - (el["last"] if el["last"] is not None else now)
    k = clamp(max(dose, el["tr"] * 0.7, 0.5 * math.exp(-since / 40.0) if el["n"] > 3 else 0.0))
    if human(n):
        if k > 0.05:
            b.effects.append(["tremor", round(min(1.0, 0.25 + 0.7 * k), 2), round(40.0 + 160.0 * k, 1)])
        if el["nose"] and "nose" not in b.inner:
            AN.nosebleed(b, [], 0.3 * el["nose"])
        if el["wet"]:
            from . import struck as STRUCK
            STRUCK.wets(mgr, n, now, el["wet"], fresh=False)
    SK.let_go(mgr, n, el, k, since, now)
    if k > 0.12 and not n.d.get("species"):
        from . import struck as STRUCK
        STRUCK.down(mgr, n, now, 2.0 + 7.0 * k)

