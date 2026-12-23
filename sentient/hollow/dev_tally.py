"""The Tally Spindle (key `tally`, Nyrouss-Esk, 'the count that does not sleep'): the hive's live census (plan WP-D3.2;
economy_minds.md 2.2, 12.3; controls.md 4.1.2; integration.md 2.1-2.4, F-6).

A tall drum of glass vials on a bone spindle.  Each vial is the twin of a band - the removable chitin bracelet the Maw or
the Carousel closes over a sleeve - and glows with what the band tells of its wearer.  It holds nobody.  What it knows it
knows only from bands:

    hive["census"][band] = {"nid", "name", "col", "why", "deck", "dev", "hall", "pos", "t", "q", "dim"}
        col   0 green, 1 amber, 2 red, 3 violet (COLOURS), why the word for it ("hungry", "drained" ...)
        t     the clock time of the last reading; q the quiet seconds since, counted only while the drum turns
        dim   no reading for DIM_IN (she is in the world) or DIM_OUT (out of it)
        also  silent (its alarm cut by the player), stray (a loose band answers for it), fd (dark until, by a hand), hush
              (it was last heard before the player came out of hiding from the Hollow: its glass goes dark and nobody is
              told, F-6)

One count (work, once a beat):
  1. a tangled drum, a dark deck, a broken or switched-off spindle counts nothing.  Nothing is forgotten and nothing is
     alarmed: q stands still with the drum, so a thaw or a relit deck never cries for the whole herd at once.
  2. every captive whose band is on is read where she is.
  3. a band with no wrist in it - a blank one from the tray, lying in a hall or carried through one - answers for the vial
     that last lost its own: the count shows her where the band is (the decoy).  A band the hidden (creative) player
     carries is not read at all, and one that lay about while the player was hidden calls nobody (F-6).
     The hiding is noted on every beat, whether the drum turns or not (note_hidden): what was done then under a tangled
     drum or in a dark deck is as little cried out when it turns again.
  4. a vial unread too long goes dim: the missing alarm, with her last place.
  5. what the colours ask for are the rounds (rounds()): a Keeper reads them at the lectern (read_rounds) and asks the
     Cantor for a rest for the drained and the strengthless.  Care never waits for this: with the drum tangled the Keepers
     still see for themselves (alien_mind's own checks).
  6. a Keeper who comes to where a lone band is finds it, on the floor or in the hands of whoever carries it: missing, with
     no last place, and the alarm +0.1.  Once: that vial is not fooled again.

Read by others: rounds(hive), counts(hive), stray bands never leave this module's record.
"""
import math

from ..core import errors
from ..life.memory import GAME_HOUR, GAME_DAY
from . import alarm as AL
from . import economy as ECO
from . import panel as P
from . import player_hidden
from . import route as ROUTE
from .dev_basic import from_spec
from .dev_cradle import blood_now, f_, fx
from .devices import Kind, hive_hand, register
from .panel import Alarm, Cos, Verb
from .panel import Wd as W

GREEN, AMBER, RED, VIOLET, DIM = range(5)
COLOURS = ("green", "amber", "red", "violet", "dim")
DIM_IN = 60.0              # clock s without a reading of a woman in the world before her vial goes dim
DIM_OUT = GAME_DAY         # ... of one out of it (nobody walks the roads to look)
FORGET = 3 * GAME_DAY      # a dark vial is emptied and hung blank after this
TANGLE_S = GAME_HOUR       # what `tangle` holds (its effect freeze:census:1 says the same to the economy)
DIM_CD = 600.0             # clock s between two vials the player may pinch out
DIM_HOLD = 90.0            # ... and how long a pinched vial stays dark though her band still speaks
MISS_LV = 0.05             # the alarm of a vial gone dark - a true one and a false one sound the same
STRAY_LV = 0.1             # ... of a band found with no wrist in it
FIND_R = 3.0               # a Keeper this near a lone band sees it
STRAY_UNSEEN = 6 * GAME_HOUR   # a lone band is found after this when no Keeper is in the world to walk to it
STRAY_CALL = 40.0          # clock s a vial reads someone loose before Keepers are sent to look
ROUND_AGAIN = 4 * GAME_HOUR    # one woman is not called for twice within this
BAND_H = 0.5               # blank bands budded a game hour ...
BAND_CAP = 12.0            # ... up to the hooks there are
BAND_SEED = 4.0            # hanging there when the spindle is new
HID_BANDS = 24             # lone bands remembered as laid with the player hidden ...
SAME_SPOT = 0.6            # ... each known again by where it lies (m)
ROWS = 8                   # rounds shown on the panel

# what a colour asks for: why -> (the round's word, the kinds it may go to, the best first)
ROUNDS = {
    "drained": ("mending", ("arbour", "cradle", "berth")), "hurt": ("mending", ("arbour", "cradle", "berth")),
    "feverish": ("mending", ("arbour", "cradle", "berth")), "spent": ("rest", ("arbour", "orchard", "cradle", "berth")),
    "hungry": ("a bowl", ("orchard", "vine")), "thirsty": ("a bowl", ("orchard", "vine")),
    "cold": ("warmth", ("orchard", "cradle")), "foul": ("a cleansing", ("lavage",)),
    "slack": ("a walk", ("drover",)),
}
ASKS = ("drained", "hurt", "feverish", "spent")          # these the Cantor is asked to rest (never more than a rest)
URGENT = {w: i for i, w in enumerate(("hurt", "drained", "feverish", "spent", "thirsty", "hungry", "cold", "foul", "slack"))}


# ====================================================================== reading one band
def colour(med, body, asleep, now):
    """(colour, why) of a woman from what her band can feel: her med record, and in the world her body."""
    med = med if isinstance(med, dict) else {}
    loss = f_(blood_now(med, now))
    if body is not None:
        loss = f_(getattr(body, "blood_loss", 0.0))
        try:
            if body.total_bleed() > 0.05:
                return RED, "hurt"
        except Exception:
            pass
        if f_(getattr(body, "temp", 37.0), 37.0) >= 38.5:
            return RED, "feverish"
    if loss >= 0.2 or f_(med.get("hb")) >= 0.5:
        return RED, "drained"
    if f_(med.get("strain")) >= 0.7:
        return RED, "spent"
    if asleep:
        return VIOLET, "asleep"
    if body is not None:
        if f_(getattr(body, "consciousness", 1.0), 1.0) < 0.6 or f_(getattr(body, "sedation", 0.0)) > 0.3:
            return VIOLET, "sedated"
        if f_(getattr(body, "thirst", 0.0)) >= 0.55:
            return AMBER, "thirsty"
        if f_(getattr(body, "hunger", 0.0)) >= 0.55:
            return AMBER, "hungry"
        if f_(getattr(body, "temp", 37.0), 37.0) < 35.7:
            return AMBER, "cold"
        if f_(getattr(body, "hygiene", 0.9), 0.9) < 0.3:
            return AMBER, "foul"
    if f_(med.get("tone", 0.8), 0.8) < 0.35:
        return AMBER, "slack"
    return GREEN, "well"


SLEEPERS = ("berth", "cradle", "somnarium")              # held in these out of the world: asleep in them


def place_words(hive, rec):
    """Where a vial says she is (or was): the hall's name, else the deck."""
    if not isinstance(rec, dict):
        return "no known place"
    hall = rec.get("hall")
    if hall:
        from .hive2 import room_title
        return room_title(hall)
    d = rec.get("deck")
    if not isinstance(d, int):
        return "no known place"
    return "the surface" if d == 0 else "deck %d" % d


def hall_words(rec):
    """Her hall as the finder's one short line has it: no article, and no deck in brackets where the panel adds the deck."""
    w = place_words(None, rec)
    if w.startswith("The "):
        w = w[4:]
    return w.split(" (")[0] if isinstance(rec.get("deck"), int) else w


def _hall_at(H, hive, pos):
    try:
        g = ROUTE.graph(H, hive)
        return g.room_at(pos) if g is not None else None
    except Exception:
        return None


def _inside(H, hive, pos):
    f = getattr(H, "inside", None)
    if f is None:
        return True
    try:
        return bool(f(hive, pos))
    except Exception:
        return False


def held_nids(hive):
    """Everyone in a device or a pen of the hive: {nid: device or None (a pen)}."""
    out = {}
    for dev in (hive.get("devices") or {}).values():
        for nid in dev.get("occ") or ():
            if nid:
                out[nid] = dev
    for pen in hive.get("pens") or ():
        for nid in pen.get("occ") or ():
            if nid:
                out.setdefault(nid, None)
    return out


def _row_ok(r):
    """Is this a row of the census that can be read at all?  (A damaged save may hold anything.)"""
    return isinstance(r, dict) and isinstance(r.get("nid"), str) and isinstance(r.get("why", ""), str)


WORDS = ("stray", "dev", "kind", "hall")                 # the fields of a row that are a key or nothing


def census(hive):
    """The hive's census; rows that no band can have written are dropped, and fields that are no key are emptied."""
    c = hive.get("census")
    if not isinstance(c, dict):
        c = hive["census"] = {}
    for band in [b for b, r in c.items() if not _row_ok(r)]:
        c.pop(band)
    for r in c.values():
        for k in WORDS:
            if k in r and not isinstance(r[k], (str, type(None))):
                r[k] = None
    return c


def _rows(hive):
    """[(band, row)] of the census as it stands (pure)."""
    c = hive.get("census")
    return [(b, r) for b, r in c.items() if _row_ok(r)] if isinstance(c, dict) else []


def _part(dev, key):
    """dev[key], a dict whatever a save holds there."""
    d = dev.get(key)
    if not isinstance(d, dict):
        d = dev[key] = {}
    return d


def _first(name):
    """The first of her names, or "someone"."""
    w = str(name or "").split()
    return w[0] if w else "someone"


def counts(hive):
    """How many vials show each colour: [green, amber, red, violet, dim]."""
    n = [0] * 5
    for _b, r in _rows(hive):
        n[DIM if r.get("dim") else int(f_(r.get("col"))) % 4] += 1
    return n


def shares(n):
    """Counts as shares of the drum in steps of 0.05 that sum to 1 (an empty drum: all dim)."""
    tot = sum(n)
    if tot <= 0:
        return [0.0, 0.0, 0.0, 0.0, 1.0]
    raw = [20.0 * v / tot for v in n]
    cut = [int(v) for v in raw]
    for i in range(5):                                   # (one vial is always seen: no colour that is there rounds away)
        if n[i] and not cut[i]:
            cut[i] = 1
    while sum(cut) < 20:
        i = max(range(5), key=lambda j: raw[j] - cut[j])
        cut[i] += 1
    while sum(cut) > 20:
        i = max((j for j in range(5) if cut[j] > 1), key=lambda j: cut[j] - raw[j])
        cut[i] -= 1
    return [round(v * 0.05, 2) for v in cut]


def rounds(hive, now=None):
    """The rounds the vials call for now, the most urgent first: [{"band", "nid", "name", "what", "why", "to", "place",
    "due"}].  due: nobody was called for her within ROUND_AGAIN.  Read from the census alone (pure)."""
    kinds = {}
    for dev in (hive.get("devices") or {}).values():
        if not dev.get("broken"):
            kinds.setdefault(dev.get("kind"), dev)
    out = []
    for band, r in _rows(hive):
        if r.get("dim") or r.get("stray") or r.get("col") not in (AMBER, RED):
            continue
        e = ROUNDS.get(r.get("why"))
        if e is None or r.get("kind") in e[1]:           # (she is where the round would take her)
            continue
        to = next((k for k in e[1] if k in kinds), None)
        out.append({"band": band, "nid": r.get("nid"), "name": str(r.get("name") or "").strip() or "someone", "what": e[0], "why": r["why"],
                    "to": to, "place": place_words(hive, r),
                    "due": now is None or f_(now) - f_(r.get("rt"), -1e18) >= ROUND_AGAIN})
    out.sort(key=lambda x: (URGENT.get(x["why"], 99), x["name"], x["band"]))
    return out


# ====================================================================== the machine
def _spare(dev):
    tray = dev.get("tray")
    return max(0, int(f_(tray.get("census") if isinstance(tray, dict) else 0.0) + 1e-9))


def _proc(dev, key, d=None):
    pr = dev.get("proc")
    return f_(pr.get(key), d) if isinstance(pr, dict) else d


def _freeze(hive):
    """The ledger's frozen lines, a dict whatever a save holds there."""
    eco = hive.get("eco")
    fz = eco.get("freeze") if isinstance(eco, dict) else None
    return fz if isinstance(fz, dict) else {}


def _tangled(hive, dev, now):
    return f_(now) < max(_proc(dev, "tangle_until", -1e18), f_(_freeze(hive).get("census"), -1e18))


def turning(hive, dev, now):
    """Does the drum turn (and so count) now?"""
    if dev.get("broken") or not dev.get("on", True) or _tangled(hive, dev, now):
        return False
    try:
        return ECO.band(hive, dev) != "failed" if ECO.is_v2(hive) else f_(hive.get("power"), 1.0) > 0.05
    except Exception:
        return True


def lone_bands(H, hive):
    """[(key, pos, entity or None)] of the blank bands the drum can hear: lying in the hive, or in the player's
    pack inside it (never a hidden player's: F-6)."""
    out = []
    s = H.s
    p = getattr(s, "player", None)
    try:
        r = f_(hive.get("r"), 44.0) + 40.0
        for e in s.entities.near((f_(hive.get("x")), f_(hive.get("y")), f_(hive.get("z"))), r):
            it = getattr(e, "item", None)
            if isinstance(it, dict) and it.get("k") == "hive_band" and f_(it.get("n"), 1.0) >= 1 and _inside(H, hive, e.pos):
                out.append((str(e.id), [f_(v) for v in e.pos], e))
    except Exception:
        errors.report("the Tally Spindle: listening for lone bands", who=hive.get("id"))
    if p is not None and not player_hidden(s) and _carries_band(p) and _inside(H, hive, p.pos):
        out.append(("carried", [f_(v) for v in p.pos], None))
    out.sort(key=lambda b: b[0])
    return out


def note_hidden(H, hive, dev, now=None):
    """The player is hidden from the Hollow now (creative mode): kept on the drum, turning or not, so that nothing done up
    to this moment is ever cried out (F-6).  proc.hid_t is when, proc.hid_b where the lone bands lay then (an entity's id
    does not outlive a save; a band on the floor stays where it is)."""
    pr = _part(dev, "proc")
    pr["hid_t"] = round(f_(H.now() if now is None else now), 1)
    pr["hid_b"] = [[round(v, 2) for v in pos] for _k, pos, ent in lone_bands(H, hive) if ent is not None][:HID_BANDS]


def _hid_spots(dev):
    b = (dev.get("proc") or {}).get("hid_b") if isinstance(dev.get("proc"), dict) else None
    return [[f_(v) for v in p] for p in b if isinstance(p, (list, tuple)) and len(p) == 3] if isinstance(b, list) else []


def _hidden_then(H, dev, r, pos=None):
    """Did this vial fall quiet, or was the lone band at pos laid down, with the player hidden - now or then?"""
    return (player_hidden(H.s) or f_(r.get("t"), -1e18) <= _proc(dev, "hid_t", -1e19)
            or pos is not None and any(math.dist(p, pos) <= SAME_SPOT for p in _hid_spots(dev)))


def _in_hive_rec(c):
    return c.row.get("_rec") or {} if isinstance(c.row, dict) else {}


def _held_row(c):
    nid = c.row.get("_nid") if isinstance(c.row, dict) else None
    return bool(nid) and nid in held_nids(c.hive)


def _when_dim(c):
    if c.row is None:
        return None
    if not _held_row(c):
        return "She is not held here."
    if _in_hive_rec(c).get("dim"):
        return "Her vial is dark already."
    if c.now - _proc(c.dev, "dim_t", -1e18) < DIM_CD:
        return "Too soon: the Keepers are still looking."
    return None


def _when_silence(c):
    if c.row is None:
        return None
    if _held_row(c):
        return "She is still held here."
    return "Her vial is silent already." if _in_hive_rec(c).get("silent") else None


def _when_tangle(c):
    return "The spindle is already tangled." if _tangled(c.hive, c.dev, c.now) else None


@register
@from_spec
class Tally(Kind):
    kind = "tally"

    controls = P.Controls(
        head=[W.gauge("census", "Census", src="fn:share", lo=0, hi=1, dec=2,
                      tip="How many of those held here wear a band the drum can hear."),
              W.lamp("missing", "Dark vials", {"none": ("none", 0), "dark": ("missing", 3)}, src="fn:miss",
                     tip="Red while any vial has gone dark.")],
        tabs={
            "machine": [
                W.bars("vials", "Vials", [("green", "Well", "fn:n0"), ("amber", "Want", "fn:n1"), ("red", "Hurt", "fn:n2"),
                                          ("violet", "Asleep", "fn:n3"), ("dim", "Dark", "fn:n4")], lo=0, hi=100, dec=0,
                       tip="Of every hundred vials that hang for a band. The drum shows the same shares."),
                W.lamp("drum", "Spindle", {"turning": ("turning", 0), "tangled": ("tangled", 1), "still": ("standing", 2)},
                       src="fn:drum", tip="A drum that stands counts nobody."),
                W.readout("spare", "Spare bands", [("n", "On the hooks", "fn:spare"), ("b", "Heard, of those held", "fn:banded"),
                                                   ("c", "Vials, in all", "fn:all")],
                          tip="A blank band answers for whoever last lost hers - wherever it lies."),
            ],
            "hive": [
                W.list("rounds", "Rounds", [("what", "What"), ("who", "Who"), ("to", "Where to")], src="fn:rounds", max=ROWS,
                       tip="What the vials ask of the Keepers now."),
            ]},
        verbs=[
            Verb("dim", "sabotage", on="row", label="Dim her vial", when=_when_dim,
                 tip="A false loss: the Keepers go and look where she last was."),
            Verb("silence", "sabotage", on="row", label="Silence her vial", when=_when_silence, alarm=Alarm(found=0.05),
                 tip="For one who is free: her vial goes dark and nobody is told."),
            Verb("tangle", "sabotage", label="Tangle the spindle", when=_when_tangle, hold=2.0, effect="freeze:census:1",
                 alarm=Alarm(found=0.05), tip="The count stops for a game hour. Care goes on by the Keepers' own eyes."),
            Verb("bands", "loot", label="Take spare bands", gives=("hive_band", 1), tab="machine",
                 when=lambda c: None if _spare(c.dev) >= 1 else "No spare bands.",
                 tip="Up to two. The drum hears a band wherever it is - in your pack too."),
        ],
        cos=[Cos("palette", "enum", "Vial palette", "hive", choices=["hive", "ember", "frost"]),
             Cos("glyph", "range", "Glyph glow", 0.6, lo=0.0, hi=1.0, step=0.05)],
        presets={"Hive": {"palette": "hive", "glyph": 0.6}, "Ember": {"palette": "ember", "glyph": 0.5},
                 "Frost": {"palette": "frost", "glyph": 0.8}},
        logs={"missing": "{name}'s vial went dark at {place}", "round": "Round called: {what} to {place}",
              "resort": "The Cantor re-sorts the ledger", "tangle": "The spindle stopped"},
        find={"modes": ("name", "town", "kin"), "acts": ("dim", "silence")}, overload=True,
        state="fn:drum", states={"turning": ("counting", 0), "tangled": ("tangled", 1), "still": ("not counting", 2)})

    def st0(self, dev):
        return {"c": [0.0, 0.0, 0.0, 0.0, 1.0], "sort": 0, "tg": 0, "dimv": 0, "bd": int(BAND_SEED)}

    # ------------------------------------------------------------------------------------------------ the count
    def work(self, H, hive, dev, dtc, now):
        dtc = max(0.0, f_(dtc))
        st, pr = _part(dev, "st"), _part(dev, "proc")
        for k, v in self.st0(dev).items():
            if type(st.get(k)) is not type(v):           # (a damaged save)
                st[k] = v
        was = (list(st["c"]), st["sort"], st["tg"], st["dimv"], st["bd"])
        tg = 1 if _tangled(hive, dev, now) else 0
        if st.get("tg") and not tg:
            self._loosen(H, hive, dev)
        st["tg"] = tg
        if player_hidden(H.s):
            note_hidden(H, hive, dev, now)
        elif pr.get("hid_b"):                            # (picked up since: the place means nothing any more)
            left = [p for _k, p, ent in lone_bands(H, hive) if ent is not None]
            pr["hid_b"] = [q for q in _hid_spots(dev) if any(math.dist(p, q) <= SAME_SPOT for p in left)]
        if turning(hive, dev, now):
            self._bud(dev, dtc)
            read = self._read(H, hive, dev, now)
            self._unhang(H, hive, read)
            self._strays(H, hive, dev, dtc, now, read)
            self._quiet(H, hive, dev, dtc, now, read)
            n = counts(hive)
            st["c"] = shares(n)
            pr["miss"] = n[DIM]
            pr["due"] = sum(1 for r in rounds(hive, now) if r["due"])
            self._sort(H, hive, dev)
        else:
            pr["due"] = 0                                # (nothing to read: no Keeper is called to a dead drum)
        st["bd"] = _spare(dev)
        return was != (st["c"], st["sort"], st["tg"], st["dimv"], st["bd"])

    def _bud(self, dev, dtc):
        """Blank bands bud on the spindle's hooks while it turns (closed form)."""
        tray = _part(dev, "tray")
        have = max(0.0, f_(tray.get("census"), BAND_SEED))
        tray["census"] = round(max(have, min(BAND_CAP, have + BAND_H * dtc / GAME_HOUR)), 6)

    def _read(self, H, hive, dev, now):
        """Every band on a wrist read.  Returns the bands heard this beat."""
        cz, mgr, held, read = census(hive), H.s.npcs, held_nids(hive), set()
        for nid in list(hive.get("captives") or ()):
            sm = mgr.index.get(nid) or {}
            n = mgr.active.get(nid)
            med = (n.d.get("med") if n is not None else sm.get("med")) or {}
            band = med.get("band") if isinstance(med, dict) else None
            if not isinstance(band, str) or not band:
                continue
            if not (n.alive if n is not None else sm.get("alive")):
                cz.pop(band, None)                       # (her vial emptied and hung blank)
                continue
            d2 = held.get(nid)
            pos = self._where(n, sm, d2)
            if n is not None and nid not in held and not _inside(H, hive, pos):
                continue                                 # (out of the drum's hearing: on a road, in a ship's hold)
            if n is not None:
                col, why = colour(med, n.body, bool(getattr(n, "sleeping", False)), now)
            else:
                col, why = colour(med, None, d2 is not None and d2.get("kind") in SLEEPERS, now)
            r = cz.get(band)
            if not isinstance(r, dict):
                r = cz[band] = {}
            hall = (d2.get("hall") or d2.get("room")) if d2 is not None else _hall_at(H, hive, pos) if pos else None
            r.update(nid=nid, name=str(sm.get("name") or getattr(n, "name", None) or nid), col=col, why=why,
                     deck=d2.get("deck") if d2 is not None else ROUTE.deck_of(hive, pos) if pos else r.get("deck"),
                     dev=d2.get("id") if d2 is not None else None, kind=d2.get("kind") if d2 is not None else None,
                     hall=hall, pos=[round(f_(v), 1) for v in pos] if pos else r.get("pos"), t=round(now, 1), q=0.0)
            for k in ("stray", "calls", "called", "hush"):
                r.pop(k, None)
            if f_(r.get("fd"), -1e18) > now:
                r["dim"] = True                          # (pinched out by a hand: her band speaks, the glass does not)
            else:
                r["dim"] = False
                r.pop("fd", None)
            read.add(band)
        return read

    @staticmethod
    def _where(n, sm, d2):
        if d2 is not None and d2.get("a"):
            a = d2["a"]
            return [a[0] + 0.5, a[1] + 0.5, a[2] + 0.5]
        p = n.pos if n is not None else sm.get("pos")
        return list(p) if isinstance(p, (list, tuple)) and len(p) >= 3 else None

    @staticmethod
    def _unhang(H, hive, read):
        """The vials of those whose wrist will never answer (dead, or gone from the world's books) are hung blank: nobody
        is sought, and no lone band speaks for them."""
        cz, idx = census(hive), H.s.npcs.index
        for band in [b for b in cz if b not in read]:
            sm = idx.get(cz[band]["nid"])
            if sm is None or not sm.get("alive"):
                cz.pop(band)

    # ---------------------------------------------------------------------------------------- bands without a wrist
    def _strays(self, H, hive, dev, dtc, now, read):
        """A lone band answers for the vial that last lost its own, until a Keeper stands over it."""
        cz = census(hive)
        lost = [(b, r) for b, r in cz.items() if b not in read and not r.get("dim") and not r.get("silent")
                and not r.get("fooled")]
        if not lost:
            return
        bands = lone_bands(H, hive)
        if not bands:
            return
        kept = {r.get("stray"): b for b, r in lost if r.get("stray")}
        lost.sort(key=lambda x: (-f_(x[1].get("t")), x[0]))
        for key, pos, ent in bands:
            band = kept.get(key) or next((b for b, r in lost if not r.get("stray") and b not in read), None)
            if band is None or band in read:
                continue
            r = cz[band]
            if _hidden_then(H, dev, r, pos if ent is not None else None):
                r["hush"] = True                         # (F-6: whatever comes of this band, the hive is not told)
            if self._found(H, hive, r, pos, ent, dtc, now):
                self._take(H, hive, dev, r, ent)
                read.add(band)
                continue
            r.update(stray=key, t=round(now, 1), q=0.0, pos=[round(v, 1) for v in pos], deck=ROUTE.deck_of(hive, pos),
                     dev=None, kind=None, hall=_hall_at(H, hive, pos), col=GREEN, why="well")
            read.add(band)

    def _found(self, H, hive, r, pos, ent, dtc, now):
        """Has a Keeper come to the band - to where it lies, or to whoever carries it (ent None: the player)?  After
        STRAY_CALL the drum sends them to look: a captive loose, it thinks."""
        mgr = H.s.npcs
        keepers = [mgr.active[u] for u in H.units_of(hive, "keeper") if u in mgr.active and mgr.active[u].alive]
        for u in keepers:
            if math.dist(u.pos, pos) <= FIND_R:
                return True
        r["calls"] = round(f_(r.get("calls")) + dtc, 1)
        if keepers:
            if r["calls"] >= STRAY_CALL and now - f_(r.get("called"), -1e18) >= STRAY_CALL:
                r["called"] = round(now, 1)
                if not r.get("hush"):
                    self._send(H, hive, "stray", pos)
            return False
        return ent is not None and bool(H.units_of(hive, "keeper")) and r["calls"] >= STRAY_UNSEEN

    @staticmethod
    def _send(H, hive, why, pos):
        """The hive's people turned to a place - no louder than a look (no alarm level)."""
        try:
            from . import alien_mind as AM
            AM.on_alarm(H, hive, why, None, None, pos=tuple(pos))
        except Exception:
            errors.report("the Tally Spindle: a look sent for", who=hive.get("id"))

    def _take(self, H, hive, dev, r, ent):
        """The band found: nobody in it.  Missing, with no last place; the vial is not fooled twice.  One on the floor is
        picked up; one in the player's pack stays there."""
        place = place_words(hive, r)
        if ent is not None:
            n = int(f_(ent.item.get("n"), 1.0))
            if n > 1:
                ent.item["n"] = n - 1
            else:
                H.s.entities.remove(ent.id)
            tray = _part(dev, "tray")
            tray["census"] = max(f_(tray.get("census")), min(BAND_CAP, f_(tray.get("census")) + 1.0))    # (back on its hook)
        for k in ("stray", "pos", "hall", "deck", "calls", "called"):
            r.pop(k, None)
        r["fooled"] = True
        self._dark(dev, r)
        if not r.get("hush"):
            H.devices.log(dev, "stray", 2, place=place)
            AL.raise_alarm(H, hive, "missing", STRAY_LV, None)
        self._glass(H, dev)

    # ------------------------------------------------------------------------------------------------ gone quiet
    def _quiet(self, H, hive, dev, dtc, now, read):
        cz, mgr = census(hive), H.s.npcs
        for band in list(cz):
            r = cz[band]
            if band in read:
                continue
            nid = r["nid"]
            if _hidden_then(H, dev, r):
                r["hush"] = True                         # (F-6: it may be the hidden player's doing, and no band can say)
            r["q"] = round(f_(r.get("q")) + dtc, 1)
            r.pop("stray", None)
            if r.get("dim"):
                if r["q"] >= FORGET:
                    cz.pop(band)
                continue
            if r["q"] >= (DIM_IN if nid in mgr.active else DIM_OUT):
                self._dark(dev, r)
                self._missing(H, hive, dev, r)

    @staticmethod
    def _dark(dev, r):
        r["dim"] = True
        st = _part(dev, "st")
        st["dimv"] = (int(f_(st.get("dimv"))) + 1) % 1000

    def _missing(self, H, hive, dev, r, by=None):
        """A vial gone dark: the hive told, with her last place - unless it was silenced, or fell quiet with the player
        hidden."""
        self._glass(H, dev)
        if r.get("silent") or r.get("hush") or AL.hidden(H, by):
            return
        H.devices.log(dev, "missing", 2, name=_first(r.get("name")), place=place_words(hive, r))
        pos = r.get("pos")                                # (her name goes with the place she was last read at, never without it:
        AL.raise_alarm(H, hive, "missing", MISS_LV, by, nid=r.get("nid") if pos else None, pos=pos)   # the minds would look her up)

    @staticmethod
    def _glass(H, dev):
        a = dev["a"]
        pos = [a[0] + 0.5, a[1] + 2.2, a[2] + 0.5]
        fx(H, {"t": "fx", "kind": "hollow_missing", "pos": pos}, pos)

    # ------------------------------------------------------------------------------------------------- the sorting
    def _sort(self, H, hive, dev):
        """After each of the Cantor's decisions the drum is laid out anew, if anything in it changed."""
        eco = hive.get("eco") if isinstance(hive.get("eco"), dict) else {}
        pr, st = _part(dev, "proc"), _part(dev, "st")
        ct = f_(eco.get("cantor_t"), None) if eco.get("cantor_t") is not None else None
        if ct is None or ct == pr.get("sort_t"):
            return
        pr["sort_t"] = ct
        sig = counts(hive)
        if sig != pr.get("sig"):
            pr["sig"] = sig
            st["sort"] = (int(f_(st.get("sort"))) + 1) % 1000
            H.devices.log(dev, "resort")

    def _loosen(self, H, hive, dev):
        _part(dev, "proc").pop("tangle_until", None)
        _part(dev, "st")["tg"] = 0
        H.devices.log(dev, "free")

    # ------------------------------------------------------------------------------------------- the hive's hands
    def read_rounds(self, H, hive, dev, by=None, now=None):
        """A Keeper at the lectern reads the vials due: each woman hurt, drained or spent is asked a rest for (the
        Cantor's next decision: never a harsher place, never a longer stay); every round is called and logged."""
        if not hive_hand(H, hive, by):
            return False
        now = H.now() if now is None else f_(now)
        due = [r for r in rounds(hive, now) if r["due"]]
        if not turning(hive, dev, now):
            return False                                 # (a drum that stands has nothing new to say)
        cz = census(hive)
        for r in due:
            cz[r["band"]]["rt"] = round(now, 1)
            if r["why"] in ASKS and r["nid"]:
                try:
                    from . import cantor
                    cantor.ask_v2(H, hive, dev, r["nid"], "replaced")
                except Exception:
                    errors.report("the Tally Spindle: a round asked for", who=r["nid"])
        for r in due[:3]:
            H.devices.log(dev, "round", 1, what=r["what"], place=r["place"])
        _part(dev, "proc")["due"] = 0
        H.devices.touch(dev)
        return True

    def collect(self, H, hive, dev, by=None):
        """The budded bands carried off: things now, into the hive's stores."""
        n = _spare(dev)
        if n < 1 or not hive_hand(H, hive, by):
            return []
        dev["tray"]["census"] = round(f_(dev["tray"]["census"]) - n, 6)
        _part(dev, "st")["bd"] = _spare(dev)
        H.devices.touch(dev)
        return [{"k": "hive_band", "n": n}]

    def service(self, H, hive, dev, by=None, now=None):
        """A Wright's round: the tendons unpicked, the drum jerks free."""
        if not hive_hand(H, hive, by):
            return False
        now = H.now() if now is None else f_(now)
        if not _tangled(hive, dev, now):
            return False
        _freeze(hive).pop("census", None)
        self._loosen(H, hive, dev)
        return True

    # ------------------------------------------------------------------------------------------------- the panel
    def vals(self, H, hive, dev, slot, n, sm):
        now = f_(H.now())
        c = counts(hive)
        held = held_nids(hive)
        heard = {r["nid"] for _b, r in _rows(hive) if not r.get("dim")}
        b = sum(1 for nid in held if nid in heard)
        drum = "tangled" if _tangled(hive, dev, now) else "turning" if turning(hive, dev, now) else "still"
        rows = []
        for r in rounds(hive)[:ROWS]:
            to = P.T.label(r["to"], r["to"]) if r["to"] else "a Keeper's eye"
            rows.append({"what": "%s: %s" % (r["why"], r["what"]), "who": "%s, %s" % (_first(r["name"]), r["place"]), "to": to})
        tot = sum(c)
        pct = [int(round(100.0 * v / tot)) if tot else 0 for v in c]
        return {"share": round(b / len(held), 2) if held else 0.0, "banded": "%d of %d" % (b, len(held)),
                "miss": "dark" if c[DIM] else "none", "all": tot, "n0": pct[0], "n1": pct[1], "n2": pct[2],
                "n3": pct[3], "n4": pct[4],
                "drum": drum, "spare": _spare(dev), "rounds": rows}

    def find(self, H, hive, dev, q, by, page):
        """The census as the vials tell it: the framework's rows, each with the hall she was read in and nothing before it
        (the panel's line holds some thirty letters, the deck among them), and in its note (up to 60, on lines of its own)
        the vial's state, when it was read, and whose kin she is or, else, her town."""
        census(hive)
        rows = P.census_rows(H, hive, q, by, H.devices)
        for r in rows:
            rec = r.get("_rec") or {}
            col = DIM if rec.get("dim") else int(f_(rec.get("col"))) % 4
            r["tone"] = (0, 1, 3, 0, 2)[col]
            word = "dark" if col == DIM else "%s, %s" % (COLOURS[col], rec.get("why") or "well")
            r["note"] = " - ".join(x for x in (word, r.get("ago"), r.get("note") or r.get("town")) if x)[:60]
            r["ago"] = r["town"] = None                  # (said in the note, where they cut nothing off)
            r["place"] = hall_words(rec) if rec.get("hall") else None if isinstance(rec.get("deck"), int) else "no known place"
        return rows

    # -------------------------------------------------------------------------------------------- the player's hand
    def do_dim(self, H, hive, dev, slot, arg, by, conn):
        r = census(hive).get(arg)
        if not isinstance(r, dict):
            return False
        now = f_(H.now())
        r["fd"] = round(now + DIM_HOLD, 1)
        _part(dev, "proc")["dim_t"] = round(now, 1)
        self._dark(dev, r)
        self._recount(hive, dev)
        self._missing(H, hive, dev, r, by)
        return True

    def do_silence(self, H, hive, dev, slot, arg, by, conn):
        r = census(hive).get(arg)
        if not isinstance(r, dict):
            return False
        r["silent"] = True
        return True

    def do_tangle(self, H, hive, dev, slot, arg, by, conn):
        _part(dev, "proc")["tangle_until"] = round(f_(H.now()) + TANGLE_S, 1)
        _part(dev, "st")["tg"] = 1
        H.devices.log(dev, "tangle", 1)
        return True

    def do_bands(self, H, hive, dev, slot, arg, by, conn):
        n = min(2, _spare(dev))
        if n < 1:
            return "No spare bands."
        got = sum(int(f_(ECO.take_loot(H, hive, dev, "take:hive_band:1", by).get("n"))) for _ in range(n))
        _part(dev, "st")["bd"] = _spare(dev)
        return P.Done(items=[{"k": "hive_band", "n": got}]) if got else False

    @staticmethod
    def _recount(hive, dev):
        n = counts(hive)
        _part(dev, "st")["c"] = shares(n)
        _part(dev, "proc")["miss"] = n[DIM]


def _carries_band(p):
    for it in getattr(getattr(p, "inv", None), "slots", None) or ():
        if isinstance(it, dict) and it.get("k") == "hive_band":
            return True
    return False
