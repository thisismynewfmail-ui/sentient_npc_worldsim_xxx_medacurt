"""The beat of a v2 hive (economy_minds.md 2.4; plan.md WP-05): what manager._hive_beat does for a factory hive, in the
design's order.  A v1 hive (no "gen", or gen 1) keeps manager's own beat, untouched; run() refuses one.

    run(H, hive, dtc, now)   one beat over dtc clock seconds (at most a game day):
      1  background.ready (the moves due land at their ETAs), then economy.settle over the beat being settled
         (power per deck in closed form within the beat - every band crossing, release, dark-deck move and the comfort
         lamps at their clock times, the power makers' and the cells' makers' turns taken there -, the lines, the
         stocks rationed with care first) and economy.dark_moves (a dark deck's women to the other decks' wards, D3)
      2  reach (v1's formula, the Organ's voices weighed by the chord's factors) and the alarm's decay (v1)
      3  the devices at work through background.cursor (each device's work; occupants out of the world: their kind's bg)
      4  growth.step                       wear, faults, repair, growth, decline (WP-16)
      5  cantor.advance, alien_mind.bg_hive   the missions over the land, the hive's people out of the world (v1)
      6  background.moves                  pending out-of-world moves whose time came (WP-17)
      7  cantor.decide, every CANTOR_EVERY clock seconds (cantor.decide as today until WP-22 dispatches on gen)
      8  ambient.update, social.bg         the ambient record and social life (WP-24)
      9  the gallery near the player (v1), the drift of bodies outside the devices that move them, escapes (v1)
    near(H, hive)            the player within NEAR_R of the hive (the beat's cadence and the gallery read it)

Every step is guarded on its own: one that fails is reported (errors.report) and the beat goes on.  growth, background,
ambient and social are called through their module functions only, so their owners (WP-16, WP-17, WP-24) replace the
stubs without touching this file.  The beat keeps its own clocks in the hive record (eco["cantor_t"], eco["gal_t"]).
"""
import math

from ..core import errors
from . import economy as ECO

GAME_HOUR = ECO.GAME_HOUR
CANTOR_EVERY = 30.0             # clock seconds between the Cantor's decisions (manager.CANTOR_EVERY)
NEAR_R = 220.0                  # the player this near: a near hive (manager's cadence, the gallery, the levels message)
GALLERY_EVERY = 30.0            # clock seconds between two gallery rounds while the player is near
REACH_TAU = 200.0               # clock seconds: reach moves toward what the voices make (v1)
ALARM_FADE = 600.0              # clock seconds for the alarm to fade by 1 (v1)
ESCAPED_R = 140.0               # a loose captive this far from her hive's centre has got away (manager.ESCAPED_R)


def near(H, hive):
    """Is the player within NEAR_R of the hive (horizontally)?"""
    try:
        p = H.s.player.pos
        return math.hypot(float(hive["x"]) - p[0], float(hive["z"]) - p[2]) < NEAR_R
    except Exception:
        return False


def _guard(what, hive, fn, *args):
    try:
        return fn(*args)
    except Exception:
        errors.report("the Hollow (v2 beat): %s" % what, who=(hive or {}).get("id"))
        return None


def run(H, hive, dtc, now):
    """One beat of a v2 hive (2.4's order).  Returns the settle's summary (None for a v1 hive: not this beat's)."""
    if not isinstance(hive, dict) or hive.get("gen") != 2:
        return None
    dtc = max(0.0, min(float(dtc or 0.0), ECO.GAME_DAY))
    eco = ECO.ensure(hive)
    with ECO.scope(hive):
        return _run(H, hive, dtc, now, eco)


def _run(H, hive, dtc, now, eco):
    nr = near(H, hive)
    from . import growth, background, ambient, social
    # 1. the ledger over the beat being settled: the moves due land at their ETAs first (background.ready), so the
    #    settle reads who was where over the beat; its own events (a band crossed, a deck dark or lit again, RELEASE's
    #    devices, the reserve spent, a dark deck's moves, the power makers' and the cells' makers' turns, the comfort
    #    lamps) happen at their clock times within it, each place worked to that time
    rec = _guard("the beat's timeline", hive, background.ready, H, hive, dtc, now)
    summary = _guard("the ledger", hive, ECO.settle, H, hive, dtc, now, rec)
    _guard("the dark decks", hive, ECO.dark_moves, H, hive, now)
    # 2. reach and the alarm
    _guard("reach", hive, reach, H, hive, dtc)
    hive["alarm"] = round(max(0.0, float(hive.get("alarm", 0.0) or 0.0) - dtc / ALARM_FADE), 4)
    # 3. the devices at work (the cursor slices them: WP-17; the stub works every device every beat)
    _guard("the devices", hive, background.cursor, H, hive, dtc, now)
    # 4. growth, repair and decline (it may grow, break or mend devices: the beat's scope reads the device set anew)
    _guard("growth", hive, growth.step, H, hive, dtc, now)
    ECO.invalidate(hive)
    # 5. the missions over the land, the hive's people out of the world (v1)
    from . import cantor as CANTOR
    _guard("the missions", hive, CANTOR.advance, H, hive, dtc, now, nr)
    from . import alien_mind as AM
    _guard("the hive's people (background)", hive, AM.bg_hive, H, hive, dtc, now, nr)
    # 6. pending moves out of the world
    _guard("the pending moves", hive, background.moves, H, hive, now)
    # 7. the Cantor decides
    if float(now) - float(eco.get("cantor_t", -1e18) or -1e18) >= CANTOR_EVERY:
        eco["cantor_t"] = round(float(now), 1)
        _guard("the Cantor", hive, CANTOR.decide, H, hive, now, nr)
    # 8. the ambient record and social life
    _guard("the ambient record", hive, ambient.update, H, hive, now)
    _guard("social life", hive, social.bg, H, hive, dtc, now)
    # 9. the gallery (near), the drift of bodies outside the devices that move them, escapes
    if nr and float(now) - float(eco.get("gal_t", -1e18) or -1e18) > GALLERY_EVERY:
        eco["gal_t"] = round(float(now), 1)
        from . import gallery as GAL
        _guard("the gallery", hive, GAL.stock, H, hive)
    _guard("drift and escapes", hive, drift_and_escapes, H, hive, dtc, now, (summary or {}).get("own"))
    return summary


def reach(H, hive, dtc):
    """The hive's reach (v1: the Choir Organ's voices and a living Cantor) - each voice weighed by the chord's factors
    in a v2 hive, x (0.85 + 0.15 rhythm) x (0.8 + 0.2 calm at the Organ's deck) (ECONOMY 2.2's `reach`)."""
    voices = 0.0
    for dev in (hive.get("devices") or {}).values():
        if dev.get("kind") != "organ":
            continue
        n = sum(1 for o in dev.get("occ") or () if o)
        if n:
            f = (0.85 + 0.15 * ECO.level(hive, "rhythm")) * (0.8 + 0.2 * ECO.level(hive, "calm", dev))
            voices += n * f
    want = min(1.0, max(0.0, 0.25 + 0.15 * voices)) if hive.get("cantor") else 0.1
    r = float(hive.get("reach", 0.5) or 0.0)
    hive["reach"] = round(r + (want - r) * min(1.0, dtc / REACH_TAU), 4)


def drift_body(H, nid, hours):
    """nid's body mends and forgets for `hours` game hours by itself (dev_cradle.drift) - in the world the fields her
    live body has no part in, out of it the index's."""
    from . import dev_cradle as DCR
    mgr = H.s.npcs
    n, sm = mgr.active.get(nid), mgr.index.get(nid)
    if n is not None and isinstance(n.d.get("med"), dict):
        DCR.drift(n.d["med"], hours, DCR.OUT_BODY)
        try:
            n.d["med"]["bone"] = round(n.body.bone_density(), 4)
        except Exception:
            pass
        sm["med"] = dict(n.d["med"])
    elif n is None and isinstance((sm or {}).get("med"), dict):
        DCR.drift(sm["med"], hours)


def drift_and_escapes(H, hive, dtc, now, own=None):
    """v1's step 8 (manager._hive_beat), for a v2 hive: a body outside the devices that move it themselves mends and
    forgets (drift_body); a captive loose far enough from her hive is free.  own: {nid: game hours} still due to the
    women who changed places within the beat (the settle's "own": it gave them the drift up to the change) - anyone
    else the whole beat's, or none in a kind that moves her body itself (Kind.med_drift)."""
    from . import devices as D
    mgr = H.s.npcs
    beat_h = dtc / GAME_HOUR
    own = own if isinstance(own, dict) else {}
    for nid in list(hive.get("captives") or ()):
        sm = mgr.index.get(nid)
        if sm is None or not sm.get("alive"):
            hive["captives"].remove(nid)
            continue
        hours = own.get(nid)
        try:
            if hours is None:
                n = mgr.active.get(nid)
                ah = (n.d.get("ahold") if n is not None else
                      (sm.get("taken") or {}).get("dev") and {"dev": (sm.get("taken") or {})["dev"]})
                k = D.KINDS.get(((H.devices.get(ah.get("dev"))[1] or {}).get("kind")) if ah else None)
                hours = 0.0 if k is not None and getattr(k, "med_drift", False) else beat_h
            if hours > 0:
                drift_body(H, nid, min(beat_h, hours))
        except Exception:
            errors.report("the Hollow (v2 beat): a captive mending", who=nid)
        tk = sm.get("taken") or {}
        if tk.get("stage") == "loose":
            pos = sm.get("pos")
            if pos and math.hypot(pos[0] - hive["x"], pos[2] - hive["z"]) > ESCAPED_R:
                H.escaped(nid, hive)
