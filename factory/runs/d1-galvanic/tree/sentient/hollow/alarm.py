"""The Hollow's one alarm door (CONTROLS 3.9; integration F-5, F-6; audit F1(1)).

Every alarm a player's act raises - the hive's level, the noise its Sentinels hear, the word its minds act on - goes
through raise_alarm; every sabotage the player leaves behind is a record on the device (`dev["sab"]`, saved) that says
who did it, when, what it did and until when its effect lasts; the hive raises a record when it finds it (found).  In
creative mode (player_hidden: the player is not there for the Hollow) nothing is raised and nothing is recorded - one
place, so no caller can forget it.

    raise_alarm(H, hive, why, level, by, nid=None, pos=None, noise=None) -> bool
        level onto hive["alarm"] (0..1; freed 0.35, decay 1/600 a clock s as today), noise -> H.s.npcs.hear_noise,
        and alien_mind.on_alarm(H, hive, why, nid, by, pos) when the level rose; False (nothing at all) for a hidden
        player
    noise(H, pos, loud, kind, by) -> bool       a sound the hive's people may hear, with no level (a noisy hold, a clack)
    record(H, hive, dev, verb, by, lv=0.0, fx=None, until=None, lk=()) -> dict or None
        the sabotage record dev["sab"][verb] = {"t", "by", "lv", "fx", "until", "lk"}: when, who, the level raised when
        it is found, the effect key (integration 3.9), the clock time its effect window ends (None: until the hive
        undoes it - a restart, an unjam, a regrowth - or finds it) and the locks forced for it; None for a hidden player
    found(H, hive, dev, verb, by_unit) -> [(verb, record)]
        the hive finds it (a Wright's service, a failed mission, a frozen census): raised (why "sabotage", by the
        recorded player, at the device), popped, and every lock forced for it re-keyed (a new pattern, a new clue);
        verb None finds every record of the device; never the player's hand

The effects themselves are the economy's (ECO.sabotage / ECO.take_loot apply them and raise nothing); the levels are
CONTROLS 3.9's and 4.x's.  devices.py re-exports raise_alarm and found (WP-21); manager.on_freed, the frame's halt, the
dynamo's jam and the organ's chord move to this door there.
"""
import math

from ..core import errors
from . import player_hidden

LEVEL_MAX = 1.0


def _player_id(H):
    try:
        return H.s.player.id
    except Exception:
        return None


def hidden(H, by):
    """Is `by` the player and the player hidden from the Hollow (creative mode)?"""
    try:
        return by is not None and by == _player_id(H) and player_hidden(H.s)
    except Exception:
        return False


def _level(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return 0.0
    f = float(v)
    if not math.isfinite(f) or f <= 0.0:
        return 0.0
    return min(f, LEVEL_MAX)


def _noise(nz):
    """(kind, loudness) from a tuple, a list or a dict; None for anything else."""
    if isinstance(nz, dict):
        nz = (nz.get("kind"), nz.get("loud"))
    if not isinstance(nz, (tuple, list)) or len(nz) != 2:
        return None
    kind, loud = nz
    if not isinstance(kind, str) or not kind:
        return None
    f = _level(loud)
    return (kind, f) if f > 0.0 else None


def _pos(pos):
    try:
        p = [float(pos[0]), float(pos[1]), float(pos[2])]
        return p if all(math.isfinite(v) for v in p) else None
    except (TypeError, ValueError, IndexError, KeyError):
        return None


def noise(H, pos, loud, kind, by):
    """A sound at pos the hive's people may hear (H.s.npcs.hear_noise), with no alarm level: a noisy hold's start, a
    lock's clack.  Nothing for a hidden player."""
    nz = _noise((kind, loud))
    p = _pos(pos)
    if nz is None or p is None or hidden(H, by):
        return False
    try:
        H.s.npcs.hear_noise(tuple(p), nz[1], nz[0], by)
        return True
    except Exception:
        errors.report("the Hollow: a noise heard")
        return False


def raise_alarm(H, hive, why, level, by, nid=None, pos=None, noise=None):
    """The one door for every alarm a player's act raises (CONTROLS 3.9).  Returns True when something was raised."""
    if hive is None or hidden(H, by):
        return False                                # creative mode: nothing at all
    lv = _level(level)
    nz = _noise(noise)
    p = _pos(pos)
    if lv <= 0.0 and nz is None:
        return False
    if lv > 0.0:
        try:
            cur = float(hive.get("alarm", 0.0) or 0.0)
        except (TypeError, ValueError):
            cur = 0.0
        if not math.isfinite(cur):
            cur = 0.0
        hive["alarm"] = round(min(LEVEL_MAX, max(0.0, cur) + lv), 4)
    if nz is not None and p is not None:
        try:
            H.s.npcs.hear_noise(tuple(p), nz[1], nz[0], by)
        except Exception:
            errors.report("the Hollow: an alarm's noise")
    if lv > 0.0:
        try:
            from . import alien_mind as AM
            AM.on_alarm(H, hive, why if isinstance(why, str) and why else "noise", nid, by,
                        pos=tuple(p) if p is not None else None)
        except Exception:
            errors.report("the Hollow: the alarm")
    return True


def record(H, hive, dev, verb, by, lv=0.0, fx=None, until=None, lk=()):
    """Write the sabotage record of a player's verb on the device (audit F1(1): who and until when).  A second record
    of the same verb keeps the earlier time and joins the forced locks."""
    if dev is None or not isinstance(verb, str) or hidden(H, by):
        return None
    try:
        now = float(H.now())
    except Exception:
        now = 0.0
    sab = dev.get("sab")
    if not isinstance(sab, dict):
        sab = dev["sab"] = {}
    old = sab.get(verb) if isinstance(sab.get(verb), dict) else {}
    u = None
    if isinstance(until, (int, float)) and not isinstance(until, bool) and math.isfinite(until):
        u = round(float(until), 1)
        if isinstance(old.get("until"), (int, float)):
            u = max(u, float(old["until"]))
    locks = [x for x in list(old.get("lk") or []) + list(lk or ()) if isinstance(x, str)]
    rec = {"t": old.get("t", round(now, 1)), "by": by, "lv": round(max(_level(lv), _level(old.get("lv"))), 4),
           "fx": fx if isinstance(fx, str) else old.get("fx"), "until": u, "lk": sorted(set(locks))}
    sab[verb] = rec
    return rec


def found(H, hive, dev, verb, by_unit):
    """The hive finds a sabotage (CONTROLS 3.9): each record found is raised, popped, and its forced locks re-keyed.
    Returns [(verb, record)] in the order found."""
    if dev is None or hive is None or by_unit is None or by_unit == _player_id(H):
        return []                                   # never the player's hand
    sab = dev.get("sab")
    if not isinstance(sab, dict) or not sab:
        return []
    keys = sorted(sab) if verb is None else ([verb] if verb in sab else [])
    out = []
    a = dev.get("a") or (0, 0, 0)
    pos = (a[0] + 0.5, a[1] + 0.5, a[2] + 0.5)
    for v in keys:
        rec = sab.pop(v, None)
        if not isinstance(rec, dict):
            continue
        out.append((v, rec))
        lv = _level(rec.get("lv"))
        if lv > 0.0:
            raise_alarm(H, hive, "sabotage", lv, rec.get("by"), pos=pos)
        for lid in rec.get("lk") or ():
            try:
                from . import panel
                panel.rekey(H, hive, dev, lid)
            except Exception:
                errors.report("the Hollow: a forced lock re-keyed", who=dev.get("id"))
    if not sab:
        dev.pop("sab", None)
    return out
