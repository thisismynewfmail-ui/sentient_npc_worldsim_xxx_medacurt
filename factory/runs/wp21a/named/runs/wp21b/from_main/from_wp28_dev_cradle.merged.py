"""The Hush Cradle (docs/hollow.md "cradle"): a grey-green membrane chrysalis hanging on fleshy cords.  Its sweet vapour
sedates the woman curled inside, conditions her to the hive (med.hush) and lets the drained, the leached, the spent and
the hurt recover three times as fast as anywhere else.  This module also keeps the body bookkeeping that the four body
devices share (dev_berth, dev_frame, dev_cocoon and this one): see "Shared" below.

Rates are per game hour (GAME_HOUR = 50 clock seconds) unless a line says otherwise.  Every rate is applied in closed
form over dtc / GAME_HOUR, so one background step of a game day lands where 1200 one-second steps do.

* Sedation.  A ["sedation", 0.7, 30 s] effect is kept refreshed on the body: she is drowsy (consciousness about 0.44)
  but never out cold.  For the first 40 clock seconds after she is put in, if she is frantic (fear > 0.7), a
  ["sedation", 0.95, ...] effect knocks her out (consciousness about 0.24).  The tick returns "wake" once when that
  window ends.  When she leaves the cradle the vapour lingers: ["sedation", 0.5, 60-120 s] (groggy, about 0.6).
* Conditioning.  med.hush rises by 0.04 an hour, up to 1.0.  From nothing to the Cantor's 0.35 takes about 9 hours.
  A call the bells rang on her cradle's deck (the ambient record's "bell": a Calling Carillon's pattern) goes on in the
  haze for a shift: med.calls[pattern] rises by 0.04 an hour meanwhile (_hear).
* Recovery, at three times the outside rate (twice, for the factory's slower fields):
  - med.plasma falls 0.75 a game day; med.strain and med.hoarse fall 0.6 a game day.
  - med.hb (anaemia) falls 0.12 a game day and med.plt (platelets) 0.5; her muscle tone 0.1 (she lies still).
  - med.bone rises 0.01 an hour, on top of the body's own 0.05 a day (Body.tick).
  - energy rises 0.098 an hour, which is 0.05 net of the body's own drain.
  - Wounds mend half again as fast as the body mends them: part hp rises by 0.015 * max * (0.5 + immune) an hour,
    and by a third of that on a broken bone; a break knits half again as fast too (med.inj).
  - Blood comes back as the body makes it, 2 % of the full volume an hour.
  - Hunger and thirst ease toward 0.25 at 0.1 an hour (she is fed through the membrane; the framework also keeps them
    below FED_MAX).
* Power.  At hive power below 0.1 the vapour stops (st.on False).  The sedation then wears off, she wakes, and the
  outside rates apply.  At 0.05 the framework's power_fail lets her go.
* The panel (Cradle.controls, CONTROLS 4.4.4; a care kind: nothing here takes from the herd, nothing can be overloaded).
  "Purge the vapour" lets clean air in for the rest of her stay (dev.proc.purged, purged_t: the Cantor waives its hush mark
  for her, F-11): her sedation thins away over CLEAR_S clock seconds, no hush is gained, and the cradle mends her at half
  its rate (never slower than she would outside).  Cut down after that she comes out clear-headed.  "Scrape hush resin":
  the condensate a factory hive's cradle gathers in its tray.
* The tile.  st {"on", "pulse"}: pulse is the lavender glow's strength, 0 when empty, 0.55 for a sleeper, 0.95 under deep
  sedation, 0.25 in clean air and 0.15 with the vapour off.  snap {"pulse"}.

Shared: every body device of this family keeps these fields in med (n.d["med"] in the world, sm["med"] out of it):
* "bl" and "bl_t", the blood clock: her blood loss (0..1) at clock time bl_t.  blood_now() reads it less what the body
  has made since (REGEN a game hour).  A stasis pod moves bl_t on (time stands still for her blood).  The Harvest
  Frame's background draw adds to it.
* "bmax", her full blood volume in ml.
* "mt", the clock time of the last write.  An index mirror newer than her record is copied in (settle).
* "draw", the ml the frame drew while she was out of the world, applied (through the blood clock) when she comes back.
* "inj", the broken bones of her limbs ({part: how far it has knit}: devices, "what labour breaks").
Outside a cradle or a pod, drift(med, hours) moves med at the outside rates (OUT, per game day: economy_minds.md 8.3):
plasma -0.25, strain -0.2, hoarse -0.2, bone +0.05, hb -0.06, plt -0.25; what the hive taught her - the hush and each
learned call - -0.35, so that it is gone within three game days of her release (audit D7); her muscle tone falls at the
rate of the place that holds her (tone_r, which the framework keeps there: devices._place) or -0.05 in a niche; a broken
bone knits 0.03 an hour, 27 hours to the point where it holds, and keeps her strained until then (_knit, HURT); the
Fever Thorn's titre runs its course (_titre) - the Thorn's own to write while her dose keeps its times.  The frame and
the cocoon call it themselves.  A kind with
`med_drift = True` (the four here) needs nobody else to apply it.  Free again she is brought up to date in closed form
(fade: FREE's rates, her tone coming back too), whether the world saw the days between or not; taken again, up to that
moment (retaken).  Nothing the hive's machines left in a body lasts.
A hive glyph on the back of her hand (med["mark"] True: no Maw sets one now - it bands - but an older save may hold one)
is not drifted with the rest - drift runs only while the hive holds her, and the glyph fades after she got away:
mark_glows(d, now) reckons that fade in closed form from her release - it glows while she is the hive's and is gone
MARK_FADE_D (3) game days after she got away.  It never scars: a "scar" an older save wrote reads as faded (never shown).
Nothing about it ever hurts.
"""
import random

from ..core import errors
from ..core.rng import clamp
from ..life.memory import GAME_HOUR, GAME_DAY
from . import panel_math as PM
from . import panel_text as T

# ---------------------------------------------------------------------------------------------------------- shared
REGEN = 0.02               # of the full blood volume a game hour: the body makes it back (Body.tick, nothing bleeding)
STOP_LOSS = 0.32           # no device of the Hollow ever takes her blood past this loss (the Harvest Frame's stop)
BONE_FLOOR = 0.6           # bone density never falls below this
BMAX0 = 4000.0             # ml: a woman's full blood volume when her own is not known (70 ml/kg, ~57 kg)
UNSEEN_R = 80.0            # a device this far from the player is out of anyone's sight: the hive's chores happen unseen
# a game day, outside (economy_minds.md 8.3; the hush and the learned calls at audit D7's rate)
OUT = {"plasma": -0.25, "strain": -0.2, "hoarse": -0.2, "hush": -0.35, "bone": 0.05,
       "hb": -0.06, "plt": -0.25, "tone": -0.05, "calls": -0.35, "titre": -0.05, "inj": 0.72}
OUT_BODY = {k: v for k, v in OUT.items() if k != "bone"}      # (in the world Body.tick moves the bone itself)
TONE0 = 0.8                # her muscle tone when she was taken (kindspec.MED_DEFAULTS): what it comes back to
FREE = dict(OUT_BODY, tone=0.2)      # after her release: as outside, her tone coming back on her own feet
TITRE = ((0.5, 5.0), (0.9, 3.0))     # the Fever Thorn's course (panel_math.thorn_titre): (top, days to it) of the first
                                     # dose and of a booster; past its peak it falls at OUT's titre rate
MARROW_D = 5.0             # game days after a tonic a marrow nobody collected has settled again (fade)
KNIT_OK = 0.8              # med.inj: knit so far, a broken bone holds - the break is over
HURT = 0.3                 # while one is open her strain falls no lower: no gate that asks for a rested body lets her through
V1_KEYS = ("plasma", "strain", "hoarse", "hush", "bone")     # the first generation's fields: kept to 6 digits
FINE = 9                   # digits kept of the factory's slower ones (a second's drift of her tone is 1e-5)


def f_(v, d=0.0):
    """A finite float, or d."""
    try:
        v = float(v)
    except (TypeError, ValueError):
        return d
    return d if v != v or v in (float("inf"), float("-inf")) else v


def med_of(n):
    """Her med record (n.d["med"]), made if missing."""
    med = n.d.get("med")
    if not isinstance(med, dict):
        med = n.d["med"] = {}
    return med


def sm_med(sm):
    """The index mirror's med (sm["med"]), made if missing."""
    med = sm.get("med")
    if not isinstance(med, dict):
        med = sm["med"] = {}
    return med


def fear_of(n):
    em = getattr(getattr(n, "mind", None), "emotions", None)
    return f_(em.get("fear", 0.0)) if isinstance(em, dict) else 0.0


def power_of(hive):
    return f_((hive or {}).get("power", 1.0), 1.0)


def dev_on(dev):
    return bool(dev.get("on", True)) and not dev.get("broken")


def occupied(dev):
    return [(i, o) for i, o in enumerate(dev.get("occ") or ()) if o]


def drift(med, hours, rates=None):
    """Move med over `hours` game hours by `rates` (per game day; OUT by default): each value straight toward its
    bound, never past it (a deficit, strain, hoarse and hush toward 0 or up to 1, bone up to 1).  A key a falling rate
    would move that med does not have is left out.  Her tone, the learned calls, the Thorn's titre and a broken bone move
    by their own rules (_tone, _calls, _titre, _knit).  Closed form: one long step lands where many short ones do."""
    days = max(0.0, f_(hours)) / 24.0
    if days <= 0:
        return
    rates = OUT if rates is None else rates
    for k, per_day in rates.items():
        own = _OWN.get(k)
        if own is not None:
            own(med, days, per_day)
            continue
        if k not in med:
            if per_day <= 0 or k == "bone":
                continue
            med[k] = 0.0
        v = f_(med.get(k), 1.0 if k == "bone" else 0.0)
        left = days
        if k == "strain" and per_day < 0 and med.get("inj"):
            left = max(0.0, days - _open_days(med, rates.get("inj", 0.0)))     # (the days after her last break held)
            v = max(min(v, HURT), v + per_day * (days - left))
        v += per_day * left
        lo = BONE_FLOOR if k == "bone" else 0.0
        med[k] = round(clamp(v, lo, 1.0), 6 if k in V1_KEYS else FINE)


def _tone(med, days, per_day):
    """Her muscle tone (0..1).  Held, it falls at the rate of the place that holds her (med["tone_r"], a game day - the
    framework sets it there and takes it off with her: devices._place; a wheel or a bench keeps her muscle, a machine
    that holds her still wastes it), else at the table's.  A rising rate (FREE: she is on her own feet again) brings it
    back to TONE0 and no further; one trained past it settles there as slowly as it wastes in a niche.  A med without a
    tone (a v1 hive's) stays without."""
    if med.get("tone") is None:
        return
    v = clamp(f_(med["tone"], TONE0))
    if per_day > 0:
        v = min(TONE0, v + per_day * days) if v <= TONE0 else max(TONE0, v + OUT["tone"] * days)
    else:
        r = med.get("tone_r")
        v = max(0.0, v + (per_day if r is None else min(0.0, f_(r, per_day))) * days)
    med["tone"] = round(v, FINE)


def _calls(med, days, per_day):
    """The learned calls ({pattern: 0..1}): each fades straight to nothing and is forgotten there."""
    c = med.get("calls")
    if not isinstance(c, dict) or not c:
        return
    out = {}                                         # (a new dict: the index's mirror shares the old one)
    for p, v in c.items():
        v = min(1.0, f_(v) + per_day * days)
        if v > 1e-9:
            out[p] = round(v, FINE)
    med["calls"] = out


def _dose(med):
    """The Fever Thorn's last dose on her med record, as the course reads it: (the dose, its clock time, its top, the
    days to it, the days of it reckoned so far, every dose's time or None) - or None without one."""
    dose = med.get("dose")
    if not isinstance(dose, dict):
        return None
    ts = dose.get("ts") if isinstance(dose.get("ts"), (list, tuple)) and dose.get("ts") else None
    t = f_(dose.get("t"), f_(ts[-1], None) if ts else None)
    if t is None:
        return None
    top, rise = TITRE[0 if f_(dose.get("n"), len(ts) if ts else 1.0) <= 1 else 1]
    peak = f_(dose.get("peak"), None)
    if peak is not None and peak > t:
        rise = (peak - t) / GAME_DAY
    return dose, t, top, rise, max(0.0, f_(dose.get("days"))) if dose.get("of") == t else 0.0, ts


def _titre(med, days, per_day):
    """The Fever Thorn's titre on its course.  While her dose keeps its times (med.dose.ts) it is a closed form of them
    (panel_math.thorn_titre), and the Thorn's to write for every woman of its hive: a drift, which knows no clock,
    leaves it alone, and _freed reckons it once she is free.  A dose without them runs by the days her body lived: from
    the dose it climbs straight from where it stood to the dose's top (TITRE: the first 0.5 in 5 days, a booster 0.9 in
    3; to med.dose.peak when one is set) and past its peak falls per_day a day - the same curve; med.dose keeps the days
    ("days", of the dose given at "of"), and a new "t" starts the course again.  A titre nobody dosed only falls."""
    d = _dose(med)
    v = clamp(f_(med.get("titre")))
    if d is None:
        if med.get("titre") is not None:
            med["titre"] = round(max(0.0, v + per_day * days), FINE)
        return
    dose, t, top, rise, age, ts = d
    if ts:
        return
    left = days
    if age < rise:
        up = min(left, rise - age)
        v += (max(v, top) - v) * up / (rise - age)
        left -= up
    if left > 0:
        v = max(0.0, v + per_day * left)
    med["dose"] = dict(dose, of=t, days=round(age + days, FINE))
    med["titre"] = round(clamp(v), FINE)


def breaks(med):
    """The broken bones on her med record that do not hold yet: {limb part: how far it has knit}."""
    inj = med.get("inj") if isinstance(med, dict) else None
    return {p: f_(k) for p, k in inj.items() if f_(k) < KNIT_OK - 1e-9} if isinstance(inj, dict) else {}


def _knit_rate(med, per_day):
    """What a game day does for her breaks: the table's rate - none of it in a place that mends them itself
    (med["inj_r"], which the framework keeps there: devices._place)."""
    r = med.get("inj_r")
    return max(0.0, f_(per_day if r is None else r))


def _open_days(med, per_day):
    """For how many days from now a break of hers stays open."""
    left, r = max([KNIT_OK - k for k in breaks(med).values()] or [0.0]), _knit_rate(med, per_day)
    return 0.0 if left <= 0 else left / r if r > 0 else float("inf")


def _knit(med, days, per_day):
    """Her broken bones, each toward KNIT_OK and no further: there it holds, and waits in the record until her body has
    been told (devices.bones)."""
    r = _knit_rate(med, per_day)
    if r > 0 and breaks(med):
        med["inj"] = {p: round(k if f_(k) >= KNIT_OK else min(KNIT_OK, f_(k) + r * days), FINE) for p, k in med["inj"].items()}


_OWN = {"tone": _tone, "calls": _calls, "titre": _titre, "inj": _knit}


def lingers(med):
    """Does anything the hive's machines did to her still linger in med (what fade brings back to nothing)?"""
    if any(f_(med.get(k)) > 0 for k in ("plasma", "hb", "plt", "strain", "hoarse", "hush", "titre")):
        return True
    if med.get("calls") or breaks(med) or (med.get("tone") is not None and abs(f_(med["tone"], TONE0) - TONE0) > 1e-9):
        return True
    d = _dose(med)
    if d is not None and d[4] < d[3]:
        return True                                  # (a dose still climbing: her titre may read nothing yet)
    mob = med.get("mob")
    return isinstance(mob, dict) and mob.get("t") is not None


def _freed(med, s, now):
    """med over s clock seconds of her own freedom, up to clock time `now`: FREE's rates, the titre of a dose that keeps
    its times (no Thorn writes it for her now: up to its peak, then 0.05 a day down), and a marrow nobody collected
    settled again."""
    if s > 0:
        drift(med, s / GAME_HOUR, FREE)
    d = _dose(med)
    if d is not None and d[5]:
        med["titre"] = round(PM.thorn_titre(d[5], now), FINE)
        med["dose"] = dict(d[0], of=d[1], days=round(max(0.0, f_(now) - d[1]) / GAME_DAY, FINE))
    mob = med.get("mob")
    if isinstance(mob, dict) and mob.get("t") is not None and f_(now) - f_(mob["t"], f_(now)) >= MARROW_D * GAME_DAY:
        med["mob"] = {k: v for k, v in mob.items() if k != "t"}


def fade(med, now, back=None):
    """What the hive left in a woman it no longer holds, brought up to clock time `now` in closed form at FREE's rates:
    every deficit made good, the hush and the calls forgotten, the titre's course run out, her tone back.  med["ft"]
    keeps how far it has been reckoned - the days between two looks count whole, whether she was in the world or not;
    the first time it is reckoned from her release (back; one nobody dated: from this look).  True while something
    lingers; then nothing is left to reckon and "ft" goes too."""
    if not isinstance(med, dict):
        return False
    for k in ("tone_r", "inj_r", "wear"):
        med.pop(k, None)
    if not lingers(med):
        med.pop("ft", None)
        return False
    now = f_(now)
    t = f_(med.get("ft"), f_(back, now))
    _freed(med, now - t, now)
    if not lingers(med):
        med.pop("ft", None)
        return False
    med["ft"] = round(max(t, now), 1)
    return True


def retaken(med, t):
    """A hive holds her again since clock time t: what the last one left is reckoned up to then, once, and closed (the
    hive's own drift has her from there).  True when there was something to close."""
    ft = f_(med.get("ft"), None) if isinstance(med, dict) else None
    if ft is None:
        return False
    t = f_(t, ft)
    _freed(med, t - ft, t)
    med.pop("ft", None)
    return True


MARK_FADE_D = 3.0          # game days: a hive glyph on her hand is gone this long after her release


def mark_glows(d, now):
    """Does a hive glyph still glow on the back of her left hand (d: her record or n.d)?  While she is the hive's
    (d["taken"]) a glyph she has (med["mark"] True) glows; once she got away (d["was_taken"]["back"], her release) it
    fades and is gone MARK_FADE_D game days later, and a glyph whose release nobody knows has faded already.  A "scar"
    (the word older saves wrote at her release - any string) reads as faded: it never shows.  (No Maw sets a glyph now:
    it closes a removable band - dev_maw.)"""
    med = d.get("med") if isinstance(d, dict) else None
    m = med.get("mark") if isinstance(med, dict) else None
    if not m or isinstance(m, str):
        return False                                 # (none - or an older save's "scar": faded)
    if isinstance(d.get("taken"), dict):
        return True
    wt = d.get("was_taken")
    back = f_(wt.get("back"), None) if isinstance(wt, dict) else None
    if back is None:
        return False
    return f_(now) - back < MARK_FADE_D * GAME_DAY


def blood_now(med, now):
    """The blood loss (0..1) the blood clock reckons she has at `now` (what the body made since taken off), or None."""
    bl, t = med.get("bl"), med.get("bl_t")
    if bl is None or t is None:
        return None
    return max(0.0, f_(bl) - REGEN * max(0.0, f_(now) - f_(t)) / GAME_HOUR)


def blood_mark(med, loss, now, bmax=None):
    med["bl"] = round(clamp(f_(loss)), 6)
    med["bl_t"] = round(f_(now), 1)
    if bmax:
        med["bmax"] = int(round(f_(bmax, BMAX0)))


def stamp(med, now):
    med["mt"] = round(f_(now), 1)


def mirror(n, med, now):
    """In the world, once a second: the blood clock, her blood volume and bone from her body."""
    b = n.body
    blood_mark(med, b.blood_loss, now, b.blood_max)
    med["bone"] = round(b.bone_density(), 6)
    stamp(med, now)


FRESH_S = 30.0             # a blood clock marked this close to her last second in the world (a far beat) is hers


def settle(H, n, now, away, regen=True):
    """Back in the world (catch_up, or a first tick that finds the index newer than her record): what the background did
    becomes hers.  The index mirror's med is copied over her record's, and her bone follows med.bone.  Her blood: a
    blood clock marked since she was last in the world (`away` clock seconds ago) is the truth (a frame's draw, the
    gland's blood given back).  An older one may not know of a wound since: then the greater loss of the clock's and
    her body's own, less what the body would have made back meanwhile (not in a stasis pod, nor while a wound
    bleeds).  Never past the frame's stop, nor past the loss she already had.  Returns med."""
    med = med_of(n)
    try:
        sm = H.s.npcs.index.get(n.id)
    except Exception:
        sm = None
    if isinstance(sm, dict) and isinstance(sm.get("med"), dict) and sm["med"] is not med:
        med.update(sm["med"])
    b = n.body
    if "bone" in med:
        b.bone = clamp(f_(med["bone"], 1.0), BONE_FLOOR, 1.0)
    own = b.blood_loss
    if regen and not b.total_bleed() > 0:
        own = max(0.0, own - REGEN * max(0.0, f_(away)) / GAME_HOUR)
    clock = blood_now(med, now)
    if clock is None:
        loss = own
    elif f_(med.get("bl_t"), -1e18) >= f_(now) - max(0.0, f_(away)) - FRESH_S:
        loss = clock
    else:
        loss = max(own, clock)
    b.blood = b.blood_max * (1.0 - clamp(min(loss, max(STOP_LOSS, b.blood_loss))))
    med.pop("draw", None)
    mirror(n, med, now)
    return med


def fresher(H, n, med):
    """Is the index mirror's med newer than her record's (the background ran since her record was written)?"""
    try:
        sm = H.s.npcs.index.get(n.id)
    except Exception:
        return False
    if not isinstance(sm, dict) or not isinstance(sm.get("med"), dict) or sm["med"] is med:
        return False
    return f_(sm["med"].get("mt"), -1.0) > f_(med.get("mt"), -1.0) + 0.5


def since(dev, slot, nid, now):
    """When this occupant came into this slot, as the device keeps it (dev["held_t"]: [nid, t] per slot)."""
    n = max(1, int(dev.get("slots", 1) or 1))
    ht = dev.get("held_t")
    if not isinstance(ht, list) or len(ht) != n:
        ht = dev["held_t"] = [None] * n
    if not (0 <= slot < n):
        return f_(now)
    e = ht[slot]
    if not isinstance(e, list) or len(e) != 2 or e[0] != nid:
        e = ht[slot] = [nid, round(f_(now), 1)]
    return f_(e[1], f_(now))


def unseen(H, dev):
    """Out of the player's sight (the hive's chores done there happen in the abstract)."""
    try:
        p = H.s.player.pos
        a = dev["a"]
        return (a[0] + 0.5 - p[0]) ** 2 + (a[2] + 0.5 - p[2]) ** 2 > UNSEEN_R * UNSEEN_R
    except Exception:
        return True


def has_caste(H, hive, caste):
    try:
        return bool(H.units_of(hive, caste))
    except Exception:
        return False


WRIGHT_S = 3.0 * GAME_HOUR     # a stopped or jammed machine nobody watches: the hive's Wright has come round after this


def wright_round(H, hive, dev, now, wait=WRIGHT_S, castes=("wright",)):
    """Has the hive's Wright (or another of `castes`) had the time to come round, unseen, to a machine a verb stopped or
    jammed (its proc.halt_t; a record that never said when counts from now)?  The kind's work() then puts it right by its
    own restart or unjam, by "hive".  In the world a Wright walks to it (alien_mind, the kinds' chores)."""
    p = dev.setdefault("proc", {})
    t0 = f_(p.get("halt_t"), None)
    if t0 is None:
        p["halt_t"] = round(f_(now), 1)
        return False
    return not dev.get("broken") and f_(now) - t0 >= wait and unseen(H, dev) and any(has_caste(H, hive, c) for c in castes)


def stay(dev, nid, make=False):
    """What a hand has set for the woman nid while she is in this device - sleeves stilled, an hour's rest, a crown lifted
    off - {} when nothing: her own record on the device (dev["proc"]["stay"][nid]), so that it neither outlives her stay
    nor falls to the next woman (unstay() as she leaves)."""
    p = dev.get("proc")
    if not isinstance(p, dict):
        if not make:
            return {}
        p = dev["proc"] = {}
    s = p.get("stay")
    if not isinstance(s, dict):
        if not make:
            return {}
        s = p["stay"] = {}
    r = s.get(nid)
    if not isinstance(r, dict):
        if not make or not nid:
            return {}
        r = s[nid] = {}
    return r


def unstay(dev, nid):
    """She has left: what was set for her goes with her."""
    s = (dev.get("proc") or {}).get("stay")
    if isinstance(s, dict):
        s.pop(nid, None)
        if not s:
            dev["proc"].pop("stay", None)


def near_player(H, pos, r=128.0):
    try:
        p = H.s.player.pos
        return (pos[0] - p[0]) ** 2 + (pos[2] - p[2]) ** 2 <= r * r
    except Exception:
        return False


def fx(H, msg, pos):
    """An effect for the browsers that can see it (nobody far away needs it)."""
    if not near_player(H, pos):
        return
    try:
        H.s.app.broadcast(msg)
    except Exception:
        errors.report("a Hollow device: an effect")


def shown(dev, steps):
    """Has the tile's state moved enough since the browsers were last told (steps: {key: least change worth telling},
    0 for any change)?  Records what they are about to be told."""
    st = dev.get("st") or {}
    last = dev.get("shown")
    if not isinstance(last, dict):
        last = dev["shown"] = {}
    moved = False
    for k, step in steps.items():
        v, w = st.get(k), last.get(k)
        num = isinstance(v, (int, float)) and isinstance(w, (int, float)) and not isinstance(v, bool) and not isinstance(w, bool)
        if (abs(v - w) >= step and v != w) if num else v != w:
            moved = True
    if moved:
        for k in steps:
            last[k] = st.get(k)
    return moved


def tell(H, dev, steps, now=False):
    """Push the tile when its state moved enough (from a tick; work() answers True instead)."""
    if shown(dev, steps):
        try:
            H.devices.touch(dev, now=now)
        except Exception:
            errors.report("a Hollow device: telling the browsers", who=dev.get("id"))


def every(ah, key, now, gap):
    """Rate-limit an event word: True (and noted in ah["evt"]) at most once per `gap` clock seconds."""
    t = ah.get("evt")
    if not isinstance(t, dict):
        t = ah["evt"] = {}
    if f_(now) - f_(t.get(key), -1e9) < gap:
        return False
    t[key] = round(f_(now), 1)
    return True


def sedate(b, mag, secs):
    """Keep a sedation effect of this strength running for at least `secs` clock seconds (refreshing our own entry)."""
    for e in b.effects:
        if isinstance(e, list) and len(e) >= 3 and e[0] == "sedation" and abs(f_(e[1]) - mag) < 1e-6:
            e[2] = max(f_(e[2]), float(secs))
            return
    b.effects.append(["sedation", mag, float(secs)])


def unsedate(b, *mags):
    b.effects = [e for e in b.effects if not (isinstance(e, list) and len(e) >= 3 and e[0] == "sedation"
                                              and any(abs(f_(e[1]) - m) < 1e-6 for m in mags))]


# ---------------------------------------------------------------------------------------------------------- the cradle
# (imported only here: devices.py loads every kind as it is imported, and the other body kinds import the helpers
#  above from this module - defined before devices.py can come looking for them, whichever module is imported first)
from .devices import register, body_parts, gen_of      # noqa: E402
from . import dev_basic            # noqa: E402
from . import kindspec as KS       # noqa: E402  (the per-kind contract: imports nothing of the game)
from . import panel as P           # noqa: E402
from .panel import Wd as W         # noqa: E402

SED = 0.7                  # the vapour: drowsy, never out cold (consciousness ~0.44)
SED_S = 30.0               # clock seconds each dose lasts (refreshed every tick)
DEEP = 0.95                # a frantic woman's first breaths of it: out cold (consciousness ~0.24) ...
DEEP_S = 40.0              # ... for the first 40 clock seconds
FRANTIC = 0.7              # fear above this is frantic
LINGER = 0.5               # out of the cradle: groggy (~0.6) ...
LINGER_S = (60.0, 120.0)   # ... for a minute or two
HUSH_UP = 0.04             # med.hush an hour
BONE_UP = 0.01             # med.bone an hour, on top of the body's own
ENERGY_UP = 0.098          # energy an hour (0.05 net of the body's drain at the cradle's exertion)
ENERGY_NET = 0.05          # the same, net (out of the world the body drains nothing)
MEND = 0.015               # part hp an hour, * max * (0.5 + immune): half again the body's own 0.03 ...
BODY_MEND = 0.03           # (... the body's own rate: catch_up mends at both for time spent out of the world)
FEED = 0.1                 # hunger and thirst ease toward FED_TO an hour
FED_TO = 0.25
VAPOUR_MIN = 0.1           # hive power the vapour needs
CALL_UP = 0.04             # a learned call an hour, for the pattern last rung on her cradle's deck ...
CALL_H = 8.0               # ... while it goes on in the haze: a shift (the Carillon rings the next one then)
# a game day in the vapour: the five fields of v1 (what the row declares: kspec/cradle.py's rates, checked equal) ...
IN_CRADLE = {"plasma": -0.75, "strain": -0.6, "hoarse": -0.6, "hush": HUSH_UP * 24.0, "bone": OUT["bone"] + BONE_UP * 24.0}
IN_CRADLE_BODY = {k: v for k, v in IN_CRADLE.items() if k != "bone"}
# ... and the factory's (economy_minds.md 8.3); the learned calls do not fade here (_hear raises them)
IN_CRADLE_V2 = {"hb": -0.12, "plt": -0.5, "tone": -0.1, "titre": OUT["titre"], "inj": 1.5 * OUT["inj"]}
_VAPOUR = dict(IN_CRADLE, **IN_CRADLE_V2)
_VAPOUR_BODY = dict(IN_CRADLE_BODY, **IN_CRADLE_V2)
CLEAR_S = 30.0             # clock seconds: the vapour purged, her sedation thins away over this
CLEAN = 0.5                # in clean air the cradle mends at this much of its rate ...
# ... never slower than she would mend outside, and her hush falls as it does there
IN_CLEAN = {k: v if k == "hush" else (max if v > 0 else min)(v, _VAPOUR.get(k, v) * CLEAN) for k, v in OUT.items()}
IN_CLEAN_BODY = {k: v for k, v in IN_CLEAN.items() if k != "bone"}
AWAKE_SED = 0.3            # sedation under this: she can climb down herself
# the rows of "When she is moved on": the Cantor's own marks (the row's `exit`), in her panel's words
REST_ROWS = (("plasma", "Her blood made good"), ("bone", "Her bone made good"), ("strain", "Strain gone"),
             ("hoarse", "Her voice back"), ("hush", "Hushed"))


def rest_marks(gen=1):
    """The marks the hive moves her on at: {"plasma": ("<", 0.12), ...}, read from the row's exit rule."""
    ex = KS.field("cradle", "exit", gen) or ()
    return {c[0].split(".", 1)[1]: (c[1], f_(c[2])) for c in (ex[0][0] if ex else ())
            if isinstance(c, (list, tuple)) and len(c) == 3 and str(c[0]).startswith("med.")}


@register
class Cradle(dev_basic.Cradle):
    med_drift = True           # moves med itself (nobody else needs to drift it)
    needs_power = True
    exertion = 0.03            # curled still, breathing slow
    warmth = 1.3               # the membrane keeps her warm

    # -- the panel (CONTROLS 4.4.4) --------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.gauge("hush", "Hush", src="med.hush", lo=0, hi=1, dec=2, marks=[(0.35, "calm enough to be moved on", 1)],
                      tip="What the vapour teaches her: to lie still for the hive.")],
        tabs={
            "held": [W.section("her", "In the chrysalis", [
                        W.meter("sed", "Sedation", src="fn:sed", lo=0, hi=1, dec=2,
                                marks=[(0.3, "awake enough to climb down", 0), (0.9, "out cold", 2)], scope="slot"),
                        W.readout("rested", "When she is moved on",
                                  rows=[(k, lab, "fn:r_" + k) for k, lab in REST_ROWS] + [("eta", "All of it met", "fn:eta")], scope="slot"),
                        W.readout("mend", "Mending", rows=[("worst", "Her worst hurt", "fn:worst"),
                                                           ("rate", "It mends her", "fn:mends")], scope="slot")]),
                     W.wave("breath", "Her breath in the membrane", src="fn:breath", shape="breath", scope="slot"),
                     W.button("free", tip="Now, as she is: the vapour stays in her a minute or two.")],
            "machine": [W.lamp("vapour", "Vapour", {"on": ("sweet and thick", 1), "purged": ("purged: clean air", 0),
                                                    "off": ("none: too little power", 2)}, src="fn:vapour"),
                        W.meter("resin", "Resin on the cords", src="fn:resin", lo=0, hi=4, dec=1,
                                marks=[(1, "enough to scrape", 1)]),
                        W.spark("pulse_s", "The glow", src="st.pulse", lo=0, hi=1)],
            "hive": [W.readout("ward", "The recovery ward", rows=[("full", "Women mending", "fn:full"),
                                                                    ("open", "Cradles hanging empty", "fn:open")])]},
        verbs=[
            P.Verb("purge", "care", on="slot", label="Purge the vapour",
                   when=lambda c: None if c.v["vapour"] == "on" else "Her air is clean.",
                   tip="Clean air for the rest of her stay. She clears, and gains no more hush; she mends at half the pace."),
            P.Verb("free", "release", on="slot", label="Cut her down", fx="free"),
            P.Verb("resin", "loot", label="Scrape hush resin", effect="take:hush_resin:1", alarm=P.Alarm(found=0.03, why="noise"),
                   when=lambda c: None if c.v["resin"] >= 1 else "No resin yet.",
                   tip="What the vapour leaves on the cords.")],
        seqs=[P.Seq("out", "release", on="slot", label="Bring her down", steps=[
            P.Step("purge", done=lambda v: v["vapour"] != "on" and v["sed"] < AWAKE_SED, run=lambda v: v["vapour"] == "purged",
                   prog=lambda v: clamp(1.0 - v["sed"] / SED)),
            P.Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["vapour"] != "on" and v["sed"] < AWAKE_SED,
                   why="Let her clear first.")])],
        cos=[P.Cos("glow", "color", "Chrysalis glow", "#b388ff")],
        presets={"Hive": {"glow": "#b388ff"}, "Pale": {"glow": "#e0d0ff"}},
        logs={"woke": "{name} stirred", "purged": "The sweetness went out of {name}'s air", "clear": "{name} is clear-headed",
              "scraped": "The resin was scraped from the cords"},
        exposure=("hush", "sed"), procedure=("st.on",))

    def exposure(self, H, hive, dev, slot, n, sm):
        """The hush it teaches her over her horizon, and how deep the vapour holds her."""
        if not self.vapour(hive, dev) or self.purged(dev) is not None:
            return {"hush": 0.0, "sed": SED * self.clearing(dev, H.now()) if self.vapour(hive, dev) else 0.0}
        med = med_of(n) if n is not None else sm_med(sm)
        h = P.span_s(H, hive, dev, slot, self, n, sm) / GAME_HOUR
        return {"hush": min(HUSH_UP * h, max(0.0, 1.0 - f_(med.get("hush")))), "sed": SED}

    def vals(self, H, hive, dev, slot, n, sm):
        on = self.vapour(hive, dev)
        pt = self.purged(dev)
        ward = [d for d in (hive.get("devices") or {}).values() if isinstance(d, dict) and d.get("kind") == self.kind]
        full = sum(1 for d in ward if any(d.get("occ") or ()))
        out = {"vapour": "off" if not on else "purged" if pt is not None else "on", "purged": pt is not None,
               "rate": 1.0 if on else 0.0, "resin": f_((dev.get("tray") or {}).get("resin")), "sed": 0.0,
               "full": full, "open": len(ward) - full, "eta": None, "worst": None, "mends": None,
               "breath": {"hz": 0.0, "amp": 0.0, "ph0": 0.0}}
        out.update(("r_" + k, None) for k, _ in REST_ROWS)
        if n is None and not sm:
            return out
        now = H.now()
        med = med_of(n) if n is not None else sm_med(sm)
        gassed = on and pt is None
        out["sed"] = clamp(f_(n.body.sedation)) if n is not None else SED * self.clearing(dev, now) if on else 0.0
        rates = IN_CRADLE if gassed else IN_CLEAN if on else OUT
        eta = 0.0
        for k, (op, mark) in rest_marks(gen_of(hive)).items():
            v = f_(med.get(k), 1.0 if k == "bone" else 0.0)
            met = v < mark if op == "<" else v > mark if op == ">" else v >= mark
            if k == "hush" and pt is not None and not met:
                out["r_" + k] = "no matter: her air is clean"
                continue
            out["r_" + k] = "yes" if met else "%.2f, %.2f too much" % (v, v - mark) if op == "<" else "%.2f of %.2f" % (v, mark)
            if not met:
                per_h = f_(rates.get(k)) / 24.0
                need = mark - v
                eta = max(eta, need / per_h if per_h and need / per_h > 0 else float("inf"))
        out["eta"] = ("now" if eta <= 0 else "not in here" if eta == float("inf") else "in about %s" % T.held_words(eta * GAME_HOUR))
        out["mends"] = ("three times as fast as outside" if gassed else "at half that: her air is clean" if on
                        else "as slowly as outside: no power")
        if n is not None:
            hurt = [(p["hp"] / p["max"], pn) for pn, p in body_parts(n.body) if p["hp"] < p["max"] - 0.5]
            out["worst"] = "none"
            if hurt:
                pn = min(hurt)[1]
                p = n.body.parts[pn]
                side = {"l_": "left ", "r_": "right "}.get(pn[:2], "")
                out["worst"] = "%s, %.0f of %.0f%s" % (side + (pn[2:] if side else pn).replace("_", " "), p["hp"], p["max"],
                                                       ", broken" if p["frac"] else "")
        out["breath"] = {"hz": round(0.28 - 0.14 * out["sed"], 3), "amp": 0.7 if gassed else 0.5, "ph0": 0.0}
        return out

    def do_purge(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        now = round(H.now(), 1)
        dev.setdefault("proc", {}).update({"purged": nid, "purged_t": now})
        n = H.s.npcs.active.get(nid)
        if n is not None:
            unsedate(n.body, DEEP)
        dev.setdefault("st", {})["pulse"] = 0.25
        P.logged(H, dev, "purged", 0, name=P.first_name(n or H.s.npcs.index.get(nid)))
        return None

    def purged(self, dev, nid=None):
        """When the vapour was purged for her (nid: a woman on her way out, her place already empty; else the woman in it
        now) - clock time, or None."""
        p = dev.get("proc") or {}
        her = p.get("purged")
        return f_(p.get("purged_t"), None) if her and (her == nid if nid else her in (dev.get("occ") or ())) else None

    def clearing(self, dev, now, nid=None):
        """How much of the vapour is still in her, 1..0: all of it unless it was purged for her."""
        t = self.purged(dev, nid)
        return 1.0 if t is None else clamp(1.0 - (f_(now) - t) / CLEAR_S)

    def st0(self, dev):
        return {"on": True, "pulse": 0.0}

    def vapour(self, hive, dev):
        return dev_on(dev) and power_of(hive) >= VAPOUR_MIN

    # -- an occupant in the world ----------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        t0 = f_(ah.get("t", now), now)
        since(dev, slot, n.id, t0)
        ah["deep"] = round(t0 + DEEP_S, 1)
        b = n.body
        if self.vapour(hive, dev):
            if fear_of(n) > FRANTIC:
                sedate(b, DEEP, max(1.0, t0 + DEEP_S - now))
                ah["deep_on"] = True
            sedate(b, SED, SED_S)
        mirror(n, med_of(n), now)
        st = dev.setdefault("st", {})
        st["on"] = self.vapour(hive, dev)
        st["pulse"] = 0.95 if ah.get("deep_on") else 0.55

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if not n.alive or not n.d.get("ahold"):
            return []
        evs = []
        med = med_of(n)
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        b = n.body
        h = max(0.0, f_(dtc)) / GAME_HOUR
        on = self.vapour(hive, dev)
        if on and self.purged(dev) is not None:
            left = SED * self.clearing(dev, now)           # (clean air: what is in her thins away, and she comes to)
            unsedate(b, SED, DEEP, f_(ah.get("sed"), SED))
            if left > 0.02:
                ah["sed"] = round(left, 3)
                sedate(b, ah["sed"], SED_S)
            elif ah.pop("sed", None) is not None:
                evs.append("wake")
                P.logged(H, dev, "clear", 0, name=P.first_name(n))
            ah.pop("deep_on", None)
            self._tend(b, h, CLEAN)
            drift(med, h, IN_CLEAN_BODY)
        elif on:
            left = f_(ah.get("deep"), 0.0) - now
            if left > 0 and fear_of(n) > FRANTIC:
                sedate(b, DEEP, left)
                ah["deep_on"] = True
            elif left <= 0 and ah.pop("deep_on", None):
                unsedate(b, DEEP)
                evs.append("wake")             # out of the deep sleep: she comes to, curled in the dark
                P.logged(H, dev, "woke", 0, name=P.first_name(n))
            sedate(b, SED, SED_S)
            self._tend(b, h, 1.0)
            drift(med, h, _VAPOUR_BODY)
            self._hear(hive, dev, med, dtc, now)
        else:
            ah.pop("deep_on", None)
            drift(med, h, OUT_BODY)
        mirror(n, med, now)
        st = dev["st"]
        st["on"] = on
        st["pulse"] = 0.15 if not on else 0.25 if self.purged(dev) is not None else 0.95 if ah.get("deep_on") else 0.55
        tell(H, dev, {"on": 0, "pulse": 0.1})
        return evs

    def _hear(self, hive, dev, med, dtc, now):
        """The bells in the haze: the pattern a Calling Carillon last rang on this deck (the ambient record's "bell") goes
        on in her sleep for CALL_H after it - her knowing it (med.calls[pattern]) rises CALL_UP an hour of that; the
        others she keeps.  A hive without a Carillon rings nothing."""
        amb = ((hive or {}).get("eco") or {}).get("amb")
        rec = amb[KS.deck_index(dev)] if isinstance(amb, list) and len(amb) == 3 else None
        bell = rec.get("bell") if isinstance(rec, dict) else None
        t = f_(bell.get("t"), None) if isinstance(bell, dict) else None
        pat = bell.get("pat") if t is not None else None
        if not isinstance(pat, str) or not pat:
            return
        dt = min(f_(now), t + CALL_H * GAME_HOUR) - max(f_(now) - max(0.0, f_(dtc)), t)
        if dt > 0:
            c = med.get("calls") if isinstance(med.get("calls"), dict) else {}
            med["calls"] = dict(c, **{pat: round(min(1.0, f_(c.get(pat)) + CALL_UP * dt / GAME_HOUR), FINE)})

    def _tend(self, b, h, k):
        """The chrysalis's care of a body in the world for h game hours, at k of its rate: energy, wounds, food, bone."""
        b.energy = min(1.0, b.energy + (ENERGY_UP - ENERGY_NET * (1.0 - k)) * h)
        self._mend(b, MEND * k * h)
        if b.hunger > FED_TO:
            b.hunger = max(FED_TO, b.hunger - FEED * h)
        if b.thirst > FED_TO:
            b.thirst = max(FED_TO, b.thirst - FEED * h)
        b.bone = min(1.0, b.bone_density() + BONE_UP * k * h)

    def _mend(self, b, k):
        if k <= 0:
            return
        for _, p in body_parts(b):                  # (never an intimate part: they mend at the body's own pace)
            if p["hp"] < p["max"] and p["bleed"] < 0.1:
                p["hp"] = min(p["max"], p["hp"] + p["max"] * k * (0.5 + b.immune) * (0.3 if p["frac"] else 1.0))

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        settle(H, n, now, dtc, regen=True)
        b = n.body
        h = max(0.0, f_(dtc)) / GAME_HOUR
        if self.vapour(hive, dev):
            # (out of the world her body stood still: what the cradle did to it meanwhile, it does now)
            k = 1.0 if self.purged(dev) is None else CLEAN
            b.energy = min(1.0, b.energy + ENERGY_NET * k * h)
            self._mend(b, (MEND * k + BODY_MEND) * h)
            b.hunger = min(b.hunger, FED_TO + 0.1)
            b.thirst = min(b.thirst, FED_TO + 0.1)
            left = round(SED * self.clearing(dev, now), 3)
            unsedate(b, SED, DEEP, f_(ah.get("sed"), SED))
            if left > 0.02:
                sedate(b, left, SED_S)
                b.consciousness = min(b.consciousness, 1.0 - left * 0.8)
        mirror(n, med_of(n), now)

    # -- an occupant out of the world --------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm_med(sm)
        since(dev, slot, nid, now)
        h = max(0.0, f_(dtc)) / GAME_HOUR
        gassed = self.vapour(hive, dev) and self.purged(dev) is None
        drift(med, h, OUT if not self.vapour(hive, dev) else _VAPOUR if gassed else IN_CLEAN)
        if gassed:
            self._hear(hive, dev, med, dtc, now)
        stamp(med, now)

    # -- the cradle itself -------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        on = self.vapour(hive, dev)
        occ = occupied(dev)
        st["on"] = on
        if not occ:
            st["pulse"] = 0.0
        elif not on:
            st["pulse"] = 0.15
        elif not any(o in H.s.npcs.active for _, o in occ):
            st["pulse"] = 0.55 if self.purged(dev) is None else 0.25       # (in the world the tick sets it, deep or not)
        st.setdefault("pulse", 0.0)
        return shown(dev, {"on": 0, "pulse": 0.1})

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        left = self.clearing(dev, H.now(), nid)
        if n is not None and how != "death":
            b = n.body
            was = max([f_(e[1]) for e in b.effects if isinstance(e, list) and len(e) >= 3 and e[0] == "sedation"
                       and f_(e[2]) > 0.0] or [0.0])
            unsedate(b, SED, DEEP, f_((n.d.get("ahold") or {}).get("sed"), SED))
            left = min(LINGER * left, was)                  # the vapour lingers: she comes out groggy ...
            if left > 0.02:
                sedate(b, round(left, 3), random.uniform(*LINGER_S))    # (... as much of it as is left in her, never more)
        for x in ("purged", "purged_t"):
            (dev.get("proc") or {}).pop(x, None)
        ht = dev.get("held_t")
        if isinstance(ht, list) and 0 <= slot < len(ht):
            ht[slot] = None
        if not any(o for i, o in enumerate(dev.get("occ") or ()) if i != slot):
            dev.setdefault("st", {})["pulse"] = 0.0

    def snap(self, H, dev, slot, n, ah):
        return {"pulse": round(clamp(f_((dev.get("st") or {}).get("pulse"))), 2)}
