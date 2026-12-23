"""The Hollow's logistics: conveyor belts, the gullets, the goods capsules, the ossuary vaults and the hoard.

A v1 hive (no ledger: no "gen", gen 1, or a gen-2 hive whose economy is not set up) - exactly as it always was:
* Belts (hollow_belt, full blocks; meta & 3 = the direction they carry) move the item entities lying on top of them -
  every tick their velocity is set along the belt (an item's own friction would stop it otherwise).
* The gullet (hollow_gullet, a container) swallows whatever a belt brings onto it and passes it on into a vault.
* Vaults (hollow_vault, 27-slot chests) hold the hive's goods: stolen items, gems, geodes, parts.  When a vault's chunk is
  not loaded the goods wait in the hive's vault queue (hive["vault_q"]) and are put away when it is.
Gems from the Harvest Frames (dev_frame.py) come down the line when the player is near enough to watch; far away they
go straight to the vaults.  Captives are never let near the vaults: a vault in the hive is the hive's (plot "hive:<id>").
A gen-2 hive's belt lines lie on decks 2 and 3, far from the surface centre: its items are looked for round every line
(sweeps) and its watch radius is its reach + 30 when that is farther than 96 m (layout.md 13.1, 20.3).

A v2 hive (economy.is_v2: the factory with its ledger) - economy_minds.md 2.8 with integration.md F-5, F-6, 3.6 and the
audit's D3 and F1(1) (plan.md WP-15).  Products travel; nothing is credited before it arrives:
* Two kinds of goods.  The hive's products are counts in the ledger's stocks (economy.py: the truth the economy draws
  on).  The things taken from people (strips, hauls, raids) are items in the hoard, hive["vault_q"]: by identity (their
  "owner" and "from" tags kept), oldest first, at most Q_MAX stacks.  The vault chests of the Vault Hall (deck 1) are a
  mirror of both for the player to see and loot.  Goods in a tray, on a belt, at a gullet or riding a capsule are in
  transit: pipeline() counts them, nobody draws them.
* Trays.  put(hive, res, n, dev) puts a product its kind keeps in a tray (the row's `tray`: TRAY_MAX by resource) into
  dev["tray"] (a full tray spills the rest, counted), anything else into the bank (economy.put: a debt paid first).
  While torque >= 0.3 the belts carry every tray's whole units to its deck's gullet within the beat - riding the belt
  as items when the player watches and a belt runs beside the device.  Under 0.3 the belts stand and the trays wait
  for a Drone (collect(), the castes' chore) - or, out of sight, empty by themselves after TRAY_H game hours (a loom's
  3, v1's).
* Belts by torque: (0.4 + 1.0 x torque) blocks a second x (0.9 + 0.1 x rhythm); they stand under torque 0.3.
* Gullets, one a deck (plan["gullets"]).  Deck 1's is in the Vault Hall: what reaches it is home.  Decks 2 and 3 send
  their goods up the Spine in goods capsules while pneuma >= 0.3 - one capsule a TRIP_S ride from each deck's station
  (one in the tube at a time, fx hollow_capsule between the deck's Spine station and the Fold's), up to CAPSULE_CRATES
  crates of CRATE_N units, 0.004 pneuma a crate.  Under 0.3 the crates wait at the gullet (eco["fb"]["walk"]) and
  Drones carry them by the stairs, a crate a trip (haul() at the gullet, arrive() at the Vault Hall) - out of sight
  HAUL_GH game hours a round trip a Drone.
* The Vault Hall mirror, every MIRROR_EVERY real seconds while the player is within MIRROR_R of the vaults: each chest
  shows its share of VAULT_LAYOUT (stock chests, then the hoard oldest first) and is written only while it holds just
  what was last written there (tile["mir"]).  A chest holding anything else is reconciled instead: a stack missing was
  taken by the player (the only one who opens the hive's chests: hooks.item_ok) - its stock or its hoard items debited,
  eco["stats"]["looted"] counted, the stock's attribution tag written (audit F1(1)) and, at most once in LOOT_EVERY real
  seconds, alarm.raise_alarm(H, hive, "loot", 0.03, by=player, pos=chest) - the one alarm door, silent in creative mode
  (F-5, F-6).  What the player put in becomes the hive's (food into the gut's queue, its products into their stocks,
  the rest into the hoard).  A stock with a reserve shows only what lies above it and nothing while a care debt
  stands: lumen above the care reserve (audit D3: the loot gate economy.take_loot keeps too), salt and haem above
  theirs.  A vault broken open spills what it showed: that is taken too.
* No chest offers more than a non-care hand may take: the mirror marks what each stock chest offers, and when what may
  be taken falls under it (the stock fell, a care debt on it stands, its reserve rose - more women in care) or the
  hoard changes, the mirror runs at once and a chest offering more than is there now is written over - the one the
  player holds open too (its window sent again).  The reserves are worked out every tick only while the player holds
  one of the hive's vaults open (the only chest a hand can take from before the next pass; the one just opened at its
  first tick), the levels and debts every tick near the Vault Hall.  A take is debited at once only from what a
  non-care hand may take - the reserves are care's (audit D3).  What a take outran (a draw landing between a chest's
  write and the take's booking: the hive's beat after the tick's logistics step, a panel verb in the same batch of
  messages, a chest opened and shut within one batch) is owed - eco["logi"]["owed"], counted in
  eco["stats"]["looted_short"] - and paid out of the stock's free goods as they come (eco["stats"]["looted_paid"])
  before any chest offers that stock again: nothing is made from nothing, nothing comes out of a reserve.
  Logistics.after_beat(hive), called right after a hive's beat (WP-30), writes a stale chest over before the next
  tick's takes, so the beat's draws never race one - nor its takes of hoard things, which have an identity and cannot
  be owed (a hoard thing another hand takes in the tick a chest still offers it is gone twice: the tick order closes
  that, the beat's after_beat; a panel verb in the same batch of messages needs a take booked at take time).
* The hoard's router: hoard_route(hive, n_max) sorts the oldest unsorted items - food to S["food"], tools to
  S["tools"], medicine to S["medicine"], coins to hive["money"], the hive's own products to their stocks; valuables
  (gems taken from people among them: a stone with an owner or a "from") stay, sorted, as the Masks' lure bait
  (take(hive, "bait", ...)); every routed identity is kept in
  eco["stats"]["routed"] (the last ROUTED_MAX).  A working Lexicon Well routes ROUTE_LEXICON a game hour (its device
  calls hoard_route); without one the Drones' sort routes ROUTE_DRONES a game hour (out of sight: here, in the beat).

    put(hive, res, n, dev=None) -> put           stock_items(hive, key) -> int      take(hive, key, n, why, out=None)
    hoard_add(hive, items, why, owner=None, frm=None)     hoard_route(hive, n_max) -> [routed]     belt_speed(hive)
    unsorted(hive, n=None) -> [(i, stack)]    lift(hive, n, out, only=None) -> int    route_items(hive, items, by)    keep(hive, n)
    collect(hive, dev) -> goods or None          gullet_put(hive, deck, goods)       haul(hive, deck) -> crate or None
    arrive(hive, goods, why)                     pipeline(hive) -> {res: n}          chest_rows(hive, n) -> [[items]]
    Logistics.beat(hive, now) / .mirror(hive) / .reconcile(hive)   (step() runs them; the tests call them directly)
    Logistics.after_beat(hive)                   (right after a hive's beat: what is owed paid, a stale chest written)

Python is run as PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I).
"""
import json
import math

from ..core import errors
from ..world import blocks as B
from ..items import items as I
from ..items.inventory import Inventory, same_kind
from . import economy as ECO
from . import kindspec as K

BELT = B.bid("hollow_belt")
GULLET = B.bid("hollow_gullet")
VAULT = B.bid("hollow_vault")
DIRS = B.DIRS
BELT_SPEED = 1.1               # blocks per second along a belt (a v1 hive's)
WATCH_R = 96.0                 # a gem comes down the line when the player is this near its hive (else: straight to a vault);
                               # a v2 hive's reach + 30 when that is farther
Q_MAX = 400                    # the vault queue (a v2 hive's hoard) keeps at most this many stacks (the oldest are
                               # lost: eaten by the hive)
GAME_HOUR = K.GAME_HOUR
GAME_DAY = K.GAME_DAY

# ---------------------------------------------------------------------- v2 (economy_minds.md 2.8, 2.2, Appendix A)
BELT_RUN = 0.3                 # torque the belts run at (under it they stand and the trays wait: E6)
BELT_V = (0.4, 1.0)            # a running belt: (0.4 + 1.0 x torque) blocks a second ...
RHYTHM_V = (0.9, 0.1)          # ... x (0.9 + 0.1 x rhythm)
PNEUMA_RUN = 0.3               # pneuma the goods capsules ride at (under it the crates wait at the gullets)
CRATE_PNEUMA = 0.004           # the goods post's pneuma a crate
CRATE_N = 6                    # units of goods a crate holds (a Drone's trip)
CAPSULE_CRATES = 4             # crates a goods capsule carries up the Spine at most (one capsule in the tube a deck)
TRAY_H = 2.0                   # game hours a tray waits before it empties by itself out of sight ...
TRAY_H_KIND = {"loom": 3.0}    # ... (a loom's v1 3 gh, kept)
TRIP_S = (0.0, 8.0, 14.0)      # clock seconds a goods capsule rides up the Spine from deck 1 (none), 2, 3
HAUL_GH = (1.0, 2.0, 3.0)      # game hours a Drone's round trip by the stairs from deck d's gullet to the Vault Hall
MIRROR_EVERY = 5.0             # real seconds between two passes of the Vault Hall mirror ...
MIRROR_R = 96.0                # ... while the player is this near the vaults
LOOT_LEVEL = 0.03              # the alarm when the hive finds goods missing (CONTROLS 3.9: missing goods +0.03-0.05)
LOOT_EVERY = 30.0              # real seconds: at most one loot alarm a hive in this
ROUTE_LEXICON = 10.0           # hoard items a game hour the Lexicon Well routes while a woman answers ...
ROUTE_DRONES = 3.0             # ... the Drones' sort at the Vault Hall without one (no study)
ROUTED_MAX = 64                # routed identities kept (a looted Lexicon tray can give a person's thing back)
BEAT_NEAR, BEAT_FAR = 1.0, 10.0    # clock seconds between two logistics beats: the player watching, not
CRATES_BEAT = 200              # crates a gullet sends up in one beat at most (a long beat's catch-up; the rest go next)
UNITS_MAX = 100000.0           # a count or a stack in transit is never more than this (a junk save made sane)
CHEST_SLOTS = 27
RIDE_D2 = 36.0                 # a belt cell this near a device (squared, height twice) carries its goods visibly
COUNTERS = ("faces", "reach", "money", "hoard")
FLUIDS = K.FLUIDS               # haem, ichor, gel: by vein straight into their bank (2.8): never a tray, a belt, a crate
RIDES = tuple(r for r in K.STOCKS if r not in COUNTERS and r not in FLUIDS)    # what trays send down the line
GEM0 = "gem_quartz"            # a stone of the founding stock (no recorded mix): the commonest

# what each vault chest shows (economy_minds.md 2.8): stock keys a chest; the chests after these show the hoard
VAULT_LAYOUT = (
    ("gems", "geodes"),                           # 0 gems by the mix the frames made; geodes as large stones
    ("plates", "silk", "lumen"),                  # 1 parts; the cells above the care reserve (audit D3)
    ("serum", "ichor", "haem", "bloom"),          # 2 vials and flasks (haem above its reserve)
    ("salt", "resin", "designs", "clotsilk"),     # 3 salt (above its reserve), resin, slates, bobbins
)
# the item a stock is shown as and how much of the stock one item is (integration 3.6; economy.LOOT's units)
ITEM_OF = {"plates": ("chitin_plate", 1.0), "silk": ("neural_silk", 1.0), "lumen": ("lumen_cell", 1.0),
           "serum": ("serum_vial", 1.0), "ichor": ("ichor_vial", 50.0), "haem": ("haem_flask", 1.0),
           "bloom": ("bloom_flask", 1.0), "salt": ("salt", 1.0), "resin": ("hush_resin", 1.0),
           "designs": ("design_slate", 1.0), "clotsilk": ("clot_silk", 1.0)}
# items that are the hive's own products: arriving anywhere they are banked in their stock (gems by their key)
PRODUCT = dict({k: (res, u) for res, (k, u) in ITEM_OF.items()}, hollow_gel=("gel", 0.2))
HEAL_FX = ("heal", "heal_part", "stop_bleeding", "set_fracture", "cure_poison")
BAIT_TAGS = ("luxury", "jewelry", "relic")


def _fin(v, d=0.0):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return d
    return v if math.isfinite(v) else d


def is_v2(hive):
    """A factory hive with its ledger (economy.is_v2): the v2 paths; anything else keeps v1's."""
    return ECO.is_v2(hive)


# ====================================================================== the state (hive["eco"]["logi"], saved)
def _bundle():
    """Goods somewhere on their way: {"n": {res: units}, "q": [item dicts]} (counts of products; things by identity)."""
    return {"n": {}, "q": []}


def _item_ok(it):
    if not isinstance(it, dict) or not isinstance(it.get("k"), str) or int(_fin(it.get("n"), 0)) <= 0:
        return None
    it["n"] = int(min(UNITS_MAX, _fin(it["n"])))
    return it


def _bundle_ok(b):
    """A copy of goods arriving from anywhere (a caller, a save), made sane: positive finite counts, real items."""
    if not isinstance(b, dict):
        return _bundle()
    n = b.get("n") if isinstance(b.get("n"), dict) else {}
    n = {str(k): min(UNITS_MAX, _fin(v)) for k, v in n.items() if _fin(v) > 1e-9}
    q = b.get("q") if isinstance(b.get("q"), list) else []
    q = [it for it in (_item_ok(dict(x)) for x in q if isinstance(x, dict)) if it is not None]
    return {"n": n, "q": q}


def _bundle_fix(b):
    """A bundle of the state made sane in place (the same dicts and lists stay: nothing holding them is cut off)."""
    if not (isinstance(b, dict) and isinstance(b.get("n"), dict) and isinstance(b.get("q"), list)):
        return _bundle_ok(b)
    n = b["n"]
    for k in list(n):
        v = _fin(n[k])
        if v > 1e-9 and isinstance(k, str):
            n[k] = min(UNITS_MAX, v)
        else:
            n.pop(k, None)
    b["q"][:] = [it for it in (_item_ok(x) for x in b["q"]) if it is not None]
    return b


_CLEAN = {}                     # id(state) -> the state: made sane once this run (held, so its id is never reused)


def _clean(lg, hive):
    """The state made sane in place, once a run (a save may carry junk: json reads NaN and Infinity back)."""
    if not isinstance(lg, dict):
        lg = {}
    t = lg.get("t")
    lg["t"] = None if t is None or not math.isfinite(_fin(t, float("nan"))) else round(_fin(t), 3)
    for key in ("line", "gullet"):
        v = lg.get(key)
        if isinstance(v, list) and len(v) == 3:
            for i in range(3):
                v[i] = _bundle_fix(v[i])
        else:
            lg[key] = [_bundle_ok(v[i]) if isinstance(v, list) and i < len(v) else _bundle() for i in range(3)]
    for key in ("line_t", "post", "gwait"):
        v = lg.get(key)
        lg[key] = [(round(_fin(v[i]), 3) if isinstance(v, list) and i < len(v) and v[i] is not None
                    and math.isfinite(_fin(v[i], float("nan"))) else None) for i in range(3)]
    v = lg.get("haul")
    lg["haul"] = [max(0.0, _fin(v[i])) if isinstance(v, list) and i < len(v) else 0.0 for i in range(3)]
    lg["sort"] = max(0.0, _fin(lg.get("sort")))
    fly = lg.get("fly") if isinstance(lg.get("fly"), list) else []
    keep = []
    for c in fly:
        if isinstance(c, dict) and math.isfinite(_fin(c.get("eta"), float("nan"))):
            c["id"] = int(_fin(c.get("id")))
            c["d"] = max(1, min(3, int(_fin(c.get("d"), 2))))
            c["eta"] = round(_fin(c["eta"]), 3)
            c["crates"] = max(1, min(CRATES_BEAT, int(_fin(c.get("crates"), 1))))
            c["goods"] = _bundle_fix(c.get("goods"))
            keep.append(c)
    lg["fly"] = keep
    tt = lg.get("tt") if isinstance(lg.get("tt"), dict) else {}
    lg["tt"] = {str(k): round(_fin(v), 3) for k, v in tt.items() if math.isfinite(_fin(v, float("nan")))}
    lg["sorted"] = max(0, int(_fin(lg.get("sorted"))))
    for key in ("gems_q", "geodes_q"):                  # (stones the game has, each at most UNITS_MAX)
        m = lg.get(key) if isinstance(lg.get(key), dict) else {}
        lg[key] = {k: int(min(UNITS_MAX, _fin(v))) for k, v in m.items() if _fin(v) >= 1.0 and _gem({"k": k})}
    sh = lg.get("shown") if isinstance(lg.get("shown"), list) else []
    lg["shown"] = [{k: int(min(UNITS_MAX, _fin(v))) for k, v in x.items() if _fin(v) >= 1.0 and _sig_item(k) is not None}
                   if isinstance(x, dict) else {} for x in sh]
    lg["seq"] = max(0, int(_fin(lg.get("seq"))))
    ow = lg.get("owed") if isinstance(lg.get("owed"), dict) else {}
    lg["owed"] = {k: round(min(UNITS_MAX, _fin(v)), 6) for k, v in ow.items() if k in K.STOCKS and _fin(v) > 1e-9}
    return lg


def _st(hive):
    """The hive's logistics state (hive["eco"]["logi"], saved with the hive; made on first use):
    t      clock time of the last beat          line   [3] goods on each deck's standing belt   line_t [3] since when
    gullet [3] goods at each deck's gullet      fly    capsules riding up: [{id, d, eta, goods}]
    tt     {dev id: since when its tray held a whole unit}   haul [3] / sort: out-of-sight work in progress
    sorted how many of the hoard's oldest stacks the router has looked at (the rest are unsorted)
    gems_q / geodes_q  {gem key: n}: the stones' mix          shown [chests]: {sig: n} last written to each vault
    seq    the capsules' ids      post [3] when each deck's last goods capsule left   gwait [3] since when goods wait
                                                                                      at each deck's gullet
    owed   {stock: units}: goods taken from a chest that outran a draw, paid out of the stock's free goods (_debit)"""
    eco = hive["eco"]
    lg = eco.get("logi")
    if not (isinstance(lg, dict) and _CLEAN.get(id(lg)) is lg):
        lg = eco["logi"] = _clean(lg, hive)
        if len(_CLEAN) > 512:
            _CLEAN.clear()
            _CLEAN[id(lg)] = lg
        _CLEAN[id(lg)] = lg
    q = hive.get("vault_q")
    nq = len(q) if isinstance(q, list) else 0
    if not 0 <= lg["sorted"] <= nq:
        lg["sorted"] = max(0, min(nq, int(_fin(lg["sorted"]))))
    return lg


def _units(b):
    """How many units of goods a bundle holds (a crate's measure): products in items (economy.LOOT's units), things."""
    u = 0.0
    for res, n in b["n"].items():
        u += n / (ITEM_OF.get(res, (None, 1.0))[1] or 1.0)
    return u + sum(int(it.get("n", 1)) for it in b["q"])


def _empty(b):
    return not b["q"] and not any(v > 1e-9 for v in b["n"].values())


def _merge(dst, src):
    for res, n in src["n"].items():
        dst["n"][res] = round(dst["n"].get(res, 0.0) + n, 6)
    dst["q"].extend(dict(it) for it in src["q"])
    return dst


def _split(b, cap):
    """Up to `cap` units out of bundle b (products first, then things, oldest first): the crate taken."""
    out = _bundle()
    room = float(cap)
    for res in sorted(b["n"]):
        if room <= 1e-9:
            break
        unit = ITEM_OF.get(res, (None, 1.0))[1] or 1.0
        have = b["n"][res]
        take = min(have, room * unit)
        if take > 1e-9:
            out["n"][res] = round(take, 6)
            b["n"][res] = round(have - take, 6)
            room -= take / unit
        if b["n"][res] <= 1e-9:
            b["n"].pop(res, None)
    while b["q"] and room >= 1.0 - 1e-9:
        it = b["q"][0]
        k = min(int(it.get("n", 1)), int(room + 1e-9))
        if k >= int(it.get("n", 1)):
            out["q"].append(b["q"].pop(0))
        else:
            part = dict(it)
            part["n"] = k
            it["n"] = int(it["n"]) - k
            out["q"].append(part)
        room -= k
    return out


def _sig(it):
    """An item's identity (everything but its count): two stacks with the same one are the same goods."""
    return json.dumps({k: v for k, v in it.items() if k != "n"}, sort_keys=True, separators=(",", ":"))


def _sig_item(s):
    """The item a sig names (everything but its count), or None for a string that is not one _sig writes (a junk
    save: no JSON, JSON that is no item - a list, a string, null, a dict without a key -, an item written otherwise)."""
    if not isinstance(s, str):
        return None
    try:
        it = json.loads(s)
    except ValueError:
        return None
    if not isinstance(it, dict) or not isinstance(it.get("k"), str) or "n" in it:
        return None
    try:
        return it if _sig(it) == s else None
    except (TypeError, ValueError):
        return None


def _unsig(s, n):
    """The item a sig names with its count, or None for a sig that names no item (a junk save)."""
    it = _sig_item(s)
    if it is None:
        return None
    it["n"] = int(n)
    return it


def _sigs(slots):
    out = {}
    for it in slots or ():
        if isinstance(it, dict) and isinstance(it.get("k"), str) and int(_fin(it.get("n"), 0)) > 0:
            s = _sig(it)
            out[s] = out.get(s, 0) + int(_fin(it["n"]))
    return out


# ====================================================================== what goods are
def _gem(it):
    return isinstance(it.get("k"), str) and it["k"].startswith("gem_") and I.get(it["k"]) is not None


def product(it):
    """(stock, units an item) for the hive's own products - gems by their key ("geodes" for a stone flagged geode) -
    else None.  A stone taken from a person (it carries an "owner" or a "from") is not the hive's product but a
    valuable the hoard keeps by its identity: the Masks' lure bait (economy_minds.md 2.8; integration O-4)."""
    if not isinstance(it, dict):
        return None
    if _gem(it):
        if it.get("owner") is not None or it.get("from") is not None:
            return None
        return ("geodes" if it.get("geode") else "gems", 1.0)
    return PRODUCT.get(it.get("k"))


def klass(it):
    """What the hoard's router does with an item: "product", "food", "tools", "medicine", "money", "bait" - or None
    (it stays in the hoard, sorted)."""
    if product(it) is not None:
        return "product"
    d = I.get(it.get("k")) if isinstance(it, dict) else None
    if not d:
        return None
    tags = d.get("tags") or ()
    if "money" in tags:
        return "money"
    cat = d.get("cat")
    if cat == "food":
        return "food"
    if cat == "tool":
        return "tools"
    if cat == "medical":
        return "medicine"
    if cat == "potion":
        fx = [e[0] for e in ((d.get("potion") or {}).get("effects") or ()) if e]
        if any(f in HEAL_FX for f in fx) and "poison" not in fx:
            return "medicine"
        return None
    if "hollow" not in tags and (cat in ("valuable", "gem") or any(t in tags for t in BAIT_TAGS)):
        return "bait"
    return None


def _mix(hive, res):
    """The stones a stock of gems or geodes is ({gem key: n}, summing to its whole count): the mix recorded as they
    came (consumers drew the commonest first), the rest founding stones (GEM0)."""
    lg = _st(hive)
    key = "gems_q" if res == "gems" else "geodes_q"
    m = lg[key]
    have = int(math.floor(min(UNITS_MAX, max(0.0, ECO.stock_of(hive, res) - _fin(lg["owed"].get(res)))) + 1e-9))
    tot = sum(m.values())
    if tot > have:
        _level(m, tot - have)                       # (the commonest goes first)
        tot = sum(m.values())
    out = dict(m)
    if have > tot:
        out[GEM0] = out.get(GEM0, 0) + (have - tot)
    return out


def _level(m, k):
    """k stones out of the mix m (in place), one at a time from the commonest key (ties: the last key first) - in
    closed form: every key above a level L cut down to L, then the rest one each from the last keys at L.  (A junk
    save's huge counts cost no more than a few passes over the keys.)"""
    tot = sum(m.values())
    if k >= tot:
        m.clear()
        return
    if k <= 0:
        return
    lo, hi = 1, max(m.values())                     # the smallest level L that takes no more than k
    while lo < hi:
        mid = (lo + hi) // 2
        if sum(c - mid for c in m.values() if c > mid) <= k:
            hi = mid
        else:
            lo = mid + 1
    rest = k - sum(c - lo for c in m.values() if c > lo)
    at = sorted((x for x in m if m[x] >= lo), reverse=True)
    for x in at:
        m[x] = lo
    for x in at[:rest]:
        m[x] -= 1
    for x in [x for x in m if m[x] <= 0]:
        m.pop(x)


def _mix_add(hive, res, key, n):
    lg = _st(hive)
    m = lg["gems_q" if res == "gems" else "geodes_q"]
    if n > 0:
        m[key] = int(min(UNITS_MAX, m.get(key, 0) + int(n)))


def _mix_take(hive, res, key, n):
    """n stones of `key` left the stock (the stock itself already debited)."""
    lg = _st(hive)
    m = lg["gems_q" if res == "gems" else "geodes_q"]
    k = min(int(n), m.get(key, 0))
    if k > 0:
        m[key] -= k
        if m[key] <= 0:
            m.pop(key)


# ====================================================================== the bank side (economy.py's API)
def _bank(hive, res, amount):
    """Into the stock (economy.put: a debt paid first, the cap's excess spilled - counted); what reached it."""
    return ECO.put(hive, res, amount)


def _debit(hive, res, amount):
    """Out of a stock for goods really taken out of a chest: at once only what a non-care hand may take (_free: above
    the reserve, not owed already, nothing while a care debt stands) - the reserves are care's alone (audit D3: only
    care draws on the lumen care reserve; CONTROLS 3.8 salt, haem, gel, water), so a take never reaches under one.
    What the take outran - a draw landing between the chest's last write and the take's booking (the hive's beat
    after the tick's logistics step, a panel verb in the same batch of messages, a take from a chest never held open
    at a tick) - is owed: eco["logi"]["owed"], counted in eco["stats"]["looted_short"], and paid out of the stock's
    free goods as they come (_settle), before any chest offers that stock again.  No goods are made from nothing, none
    taken from a reserve.  Returns what was debited at once."""
    amount = max(0.0, _fin(amount))
    got = ECO.draw(hive, res, min(amount, _free(hive, res))) if amount > 0 else 0.0
    short = amount - got
    if short > 1e-9:
        _stat(hive, "looted_short", res, short)
        ow = _st(hive)["owed"]
        ow[res] = round(min(UNITS_MAX, _fin(ow.get(res)) + short), 6)
    return got


def _settle(hive):
    """What is owed (goods a take outran: _debit) paid out of each stock's free goods as they come - a non-care draw:
    above the reserve, nothing while a care debt stands (audit D3) - counted in eco["stats"]["looted_paid"].  Run by
    every beat and by the mirror before it writes.  Returns what was paid."""
    ow = _st(hive)["owed"]
    paid = 0.0
    for res in sorted(ow):
        n = _fin(ow[res])
        got = ECO.draw(hive, res, n) if n > 1e-9 else 0.0
        if got > 1e-12:
            _stat(hive, "looted_paid", res, got)
            paid += got
        if n - got > 1e-9:
            ow[res] = round(n - got, 6)
        else:
            ow.pop(res, None)
    return paid


def _free(hive, res, reserve=None):
    """What a non-care hand may take of a stock: above its reserve (lumen: the care reserve, audit D3; water, gel,
    salt, haem theirs) and not owed already (_debit), nothing while a care debt on it stands.  reserve: the reserve as
    last worked out (the cheap form: no pass over the devices)."""
    if _fin((hive["eco"].get("debt") or {}).get(res), 0.0) > 0:
        return 0.0
    rv = ECO.reserve_of(hive, res) if reserve is None else reserve
    return max(0.0, ECO.stock_of(hive, res) - rv - _fin(_st(hive)["owed"].get(res)))


def _stat(hive, key, res, amount):
    s = hive["eco"].setdefault("stats", {}).setdefault(key, {})
    s[res] = round(_fin(s.get(res)) + amount, 4)


def _tag_loot(hive, res, by, before, now):
    """The attribution tag of goods taken from the vaults (audit F1(1), as economy.take_loot's): the stock until it is
    back where it was (the hoard: a game day); lumen every deck and line:power too (the battery carries them all)."""
    try:
        if res == "hoard":
            ECO.tag(hive, "stock:hoard", ECO.SPOIL_H, by, None, "take:vault", now)
            return
        ECO.tag(hive, "stock:%s" % res, ECO.SPOIL_H, by, None, "take:vault", now, lvl=before)
        if res == "lumen":
            bands = list(hive["eco"]["power"]["band"])
            for d in range(3):
                ECO.tag(hive, "deck:%d" % (d + 1), ECO.TAG_MARGIN_H, by, None, "take:vault", now, band=bands[d])
            ECO.tag(hive, "line:power", ECO.TAG_MARGIN_H, by, None, "take:vault", now)
    except Exception:
        errors.report("the Hollow: a loot tag", who=hive.get("id"))


# ====================================================================== the hoard (hive["vault_q"])
def hoard_add(hive, items, why="haul", owner=None, frm=None):
    """Things into the hoard by identity: each keeps (or is given) its "owner" and "from"; a stack joins an older
    one that is the same goods up to its stack size, else it is the newest; past Q_MAX stacks the oldest are lost
    (eaten by the hive).  Returns how many items came in."""
    q = hive.setdefault("vault_q", [])
    lg = _st(hive) if is_v2(hive) else None
    n_in = 0
    for it in items or ():
        if not isinstance(it, dict) or not isinstance(it.get("k"), str) or int(_fin(it.get("n"), 1)) <= 0:
            continue
        it = dict(it)
        maxs = I.stack_size(it["k"])
        # (a caller's junk count made sane: never more than Q_MAX stacks of it - the oldest past that are lost anyway)
        it["n"] = int(min(_fin(it.get("n"), 1), UNITS_MAX, Q_MAX * max(1, maxs)))
        if owner is not None and "owner" not in it:
            it["owner"] = owner
        if frm is not None and "from" not in it:
            it["from"] = frm
        n_in += it["n"]
        if maxs > 1:
            for s in q:
                if isinstance(s, dict) and isinstance(s.get("k"), str) and same_kind(s, it) \
                        and int(_fin(s.get("n"), 1)) < maxs:
                    t = min(maxs - int(_fin(s.get("n"), 1)), it["n"])
                    s["n"] = int(_fin(s.get("n"), 1)) + t
                    it["n"] -= t
                    if it["n"] <= 0:
                        break
        while it["n"] > 0:
            part = dict(it)
            part["n"] = min(it["n"], max(1, maxs))
            it["n"] -= part["n"]
            q.append(part)
    if len(q) > Q_MAX:
        gone = len(q) - Q_MAX
        del q[:gone]
        if lg is not None:
            lg["sorted"] = max(0, lg["sorted"] - gone)
            lg["dirty"] = True                      # (a chest may show what is gone: the mirror's next pass at once)
    if lg is not None and n_in:
        _stat(hive, "hoard_in", why if isinstance(why, str) else "goods", n_in)
    return n_in


def _hoard_pop(hive, pred, n, out=None):
    """Up to n items of the hoard's stacks that pred(item, index) likes, oldest first; returns how many."""
    q = hive.get("vault_q")
    if not isinstance(q, list) or n <= 0:
        return 0
    lg = _st(hive) if is_v2(hive) else None
    got = 0
    i = 0
    while i < len(q) and got < n:
        s = q[i]
        if not isinstance(s, dict) or not pred(s, i):
            i += 1
            continue
        k = min(int(_fin(s.get("n"), 1)), n - got)
        part = dict(s)
        part["n"] = k
        if out is not None:
            out.append(part)
        got += k
        s["n"] = int(_fin(s.get("n"), 1)) - k
        if s["n"] <= 0:
            q.pop(i)
            if lg is not None and i < lg["sorted"]:
                lg["sorted"] -= 1
        else:
            i += 1
    if got and lg is not None:
        lg["dirty"] = True                          # (a chest may show what left: the mirror's next pass at once)
    return got


def unsorted(hive, n=None):
    """The hoard's things nobody has sorted yet, oldest first, at most n stacks: [(index in hive["vault_q"], the stack)].
    A look: nothing leaves, and the stacks are the hoard's own."""
    q = hive.get("vault_q")
    if not is_v2(hive) or not isinstance(q, list):
        return []
    out = []
    for i in range(_st(hive)["sorted"], len(q)):
        if n is not None and len(out) >= n:
            break
        if isinstance(q[i], dict) and isinstance(q[i].get("k"), str):
            out.append((i, q[i]))
    return out


def lift(hive, n, out=None, only=None):
    """Up to n of the hoard's oldest unsorted things taken in hand, by identity, into `out` (a list): a load for a Lexicon
    Well's tray, a chore's fetch.  only(stack): a choice among them.  What was lifted is the caller's to put away:
    route_items() where the hoard's router would, or hoard_add() back to the end of the queue.  Returns how many."""
    if not is_v2(hive):
        return 0
    srt = _st(hive)["sorted"]
    return _hoard_pop(hive, lambda s, i: i >= srt and isinstance(s.get("k"), str) and (only is None or bool(only(s))),
                      int(_fin(n)), out)


def keep(hive, n=1):
    """The oldest n unsorted stacks stay in the hoard as they are: sorted, a valuable now the Masks' bait.  How many."""
    got = min(max(0, int(_fin(n))), len(unsorted(hive)))
    if got:
        lg = _st(hive)
        lg["sorted"] = unsorted(hive, got)[-1][0] + 1
        lg["dirty"] = True
    return got


def route_items(hive, items, by="lexicon"):
    """These very things (lifted before) put where the hoard's router would put them: food, tools, medicine, coins and the
    hive's own products to their stocks, each remembered by identity; a valuable and anything odd back into the hoard,
    sorted.  Returns the records of what was routed out, as hoard_route does."""
    if not is_v2(hive):
        return []
    lg = _st(hive)
    q = hive.setdefault("vault_q", [])
    out = []
    for it in items or ():
        if not isinstance(it, dict) or not isinstance(it.get("k"), str) or int(_fin(it.get("n"), 1)) <= 0:
            continue
        it = dict(it, n=int(_fin(it.get("n"), 1)))
        c = klass(it)
        if c in (None, "bait"):
            q.insert(lg["sorted"], it)
            lg["sorted"] += 1
            lg["dirty"] = True
            continue
        out.append(_routed(hive, it, c, by))
    if len(q) > Q_MAX:                                  # (things came in while these were in hand: the bound holds)
        lg["sorted"] = max(0, lg["sorted"] - (len(q) - Q_MAX))
        del q[:len(q) - Q_MAX]
    return _remember(hive, out)


def _routed(hive, it, c, by):
    """One thing gone to its sink: the record of it."""
    rec = {"k": it["k"], "n": it["n"], "to": _route_one(hive, it, c), "t": round(_fin(hive["eco"].get("t")), 1), "by": by}
    for f in ("owner", "from"):
        if f in it:
            rec[f] = it[f]
    return rec


def _remember(hive, out):
    """The routed identities kept (the last ROUTED_MAX): a looted Lexicon tray can give a person's thing back."""
    if out:
        st = hive["eco"].setdefault("stats", {})
        rt = st.get("routed") if isinstance(st.get("routed"), list) else []
        rt.extend(out)
        st["routed"] = rt[-ROUTED_MAX:]
        _st(hive)["dirty"] = True
    return out


def hoard_route(hive, n_max, by="drones"):
    """The hoard's router (the Lexicon Well's, or the Drones' sort): up to n_max of the oldest unsorted items - food
    to S["food"], tools to S["tools"], medicine to S["medicine"], coins to hive["money"], the hive's own products to
    their stocks; valuables and anything else stay, sorted (valuables are the Masks' bait).  Every item routed out is
    remembered by identity in eco["stats"]["routed"].  Returns the records [{k, n, to, owner, from, t}]."""
    if not is_v2(hive):
        return []
    lg = _st(hive)
    q = hive.setdefault("vault_q", [])
    budget = int(_fin(n_max))
    out = []
    while budget > 0 and lg["sorted"] < len(q):
        i = lg["sorted"]
        s = q[i]
        if not isinstance(s, dict) or not isinstance(s.get("k"), str):
            lg["sorted"] += 1
            continue
        c = klass(s)
        n = int(_fin(s.get("n"), 1))
        if c in (None, "bait"):
            lg["sorted"] += 1                       # (kept: the oldest sorted stacks lead the hoard)
            budget -= min(n, budget)
            continue
        k = min(n, budget)
        part = dict(s)
        part["n"] = k
        s["n"] = n - k
        if s["n"] <= 0:
            q.pop(i)
        budget -= k
        out.append(_routed(hive, part, c, by))
    return _remember(hive, out)


def _route_one(hive, it, c):
    n = int(it.get("n", 1))
    if c == "product":
        res, unit = product(it)
        got = _bank(hive, res, n * unit)
        if res in ("gems", "geodes"):
            _mix_add(hive, res, it["k"], min(n, int(round(got))))
        return res
    if c == "money":
        coins = _fin(it.get("coins"), _fin((I.get(it["k"]) or {}).get("value"), 0.0))
        if coins > 0:
            _bank(hive, "money", coins * n)
        return "money"
    _bank(hive, c, float(n))                            # (food, tools, medicine: counted items in their stock)
    return c


def _receive(hive, items, why, gut=False):
    """Goods arriving at the Vault Hall: the hive's products banked in their stocks (stones into their mix); with
    gut=True (put in by the player) food into the gut's queue; everything else into the hoard."""
    rest = []
    for it in items or ():
        if not isinstance(it, dict) or not isinstance(it.get("k"), str):
            continue
        n = int(_fin(it.get("n"), 1))
        if n <= 0:
            continue
        pr = product(it)
        if pr is not None:
            got = _bank(hive, pr[0], n * pr[1])
            if pr[0] in ("gems", "geodes"):
                _mix_add(hive, pr[0], it["k"], min(n, int(round(got))))
            continue
        if gut and klass(it) == "food":
            _bank(hive, "food", float(n))
            continue
        rest.append(it)
    if rest:
        hoard_add(hive, rest, why)


def arrive(hive, goods, why="goods"):
    """Goods at the Vault Hall (a capsule unloaded, a Drone's crate put down, deck 1's gullet): counts into their
    stocks, things by identity (products into theirs, the rest into the hoard)."""
    if not is_v2(hive) or not isinstance(goods, dict):
        return
    b = _bundle_ok(goods)
    for res, n in sorted(b["n"].items()):
        _bank(hive, res, n)
    _receive(hive, b["q"], why)


# ====================================================================== trays, lines and gullets
def _row_tray(dev):
    r = ECO.row((dev or {}).get("kind"))
    return dict((r or {}).get("tray") or {})


def put(hive, res, amount, dev=None):
    """A product into its device's tray if the kind keeps one for it (at most its TRAY_MAX: a full tray spills the
    rest, counted in eco["stats"]["spill"]), else into the bank (economy.put).  Returns what went in.

    What no hand carries (all that is not in RIDES: haem, ichor and gel, the counters, the knowledge) never lies in a tray
    by this door: it is banked at once.  A kind with a bowl of it keeps dev["tray"][res] itself and empties it in its own
    `collect` (the validator refuses a collect chore on a fluid without one)."""
    amount = _fin(amount)
    if amount <= 0 or not is_v2(hive):
        return 0.0
    cap = _row_tray(dev).get(res) if isinstance(dev, dict) else None
    if not cap or res not in RIDES:
        return ECO.put(hive, res, amount, dev)
    tray = dev.get("tray") if isinstance(dev.get("tray"), dict) else {}
    dev["tray"] = tray
    have = _fin(tray.get(res))
    add = max(0.0, min(amount, float(cap) - have))
    if add > 0:
        tray[res] = round(have + add, 6)
    if amount - add > 1e-9:
        _stat(hive, "spill", res, amount - add)
    return add


def _whole(tray):
    return {r: int(_fin(v) + 1e-9) for r, v in (tray or {}).items() if r in RIDES and int(_fin(v) + 1e-9) > 0}


def collect(hive, dev):
    """A Drone takes a tray's whole units (the castes' `collect` chore): the goods it carries to its deck's gullet
    (gullet_put), or None for an empty tray - or one that holds only what no hand carries (put)."""
    if not is_v2(hive) or not isinstance(dev, dict):
        return None
    whole = _whole(dev.get("tray"))
    if not whole:
        return None
    tray = dev["tray"]
    for r, k in whole.items():
        tray[r] = round(_fin(tray[r]) - k, 6)
    _st(hive)["tt"].pop(str(dev.get("id")), None)
    return {"n": {r: float(k) for r, k in whole.items()}, "q": []}


def gullet_put(hive, deck, goods):
    """Goods put into deck `deck`'s gullet (1..3): deck 1's is in the Vault Hall - home at once; the others wait for
    a capsule or a Drone."""
    if not is_v2(hive) or not isinstance(goods, dict):
        return
    d = max(1, min(3, int(_fin(deck, 1)))) - 1
    b = _bundle_ok(goods)
    if _empty(b):
        return
    if d == 0:
        arrive(hive, b, "goods")
        return
    _merge(_st(hive)["gullet"][d], b)


def haul(hive, deck):
    """A Drone takes a crate from deck `deck`'s gullet to carry by the stairs (the castes' `haul` chore): the crate
    (put it down with arrive() at the Vault Hall), or None when nothing waits."""
    if not is_v2(hive):
        return None
    d = max(1, min(3, int(_fin(deck, 2)))) - 1
    b = _st(hive)["gullet"][d]
    if _empty(b):
        return None
    return _split(b, CRATE_N)


def pipeline(hive):
    """Goods in transit (the Cantor's `pipeline`: counted in its needs, never drawable): every tray's goods, the
    standing belts', the gullets' and the capsules' - {res: units} (things: their products' stocks)."""
    out = {}
    if not is_v2(hive):
        return out

    def add(res, n):
        if n > 1e-9:
            out[res] = round(out.get(res, 0.0) + n, 6)
    for dev in (hive.get("devices") or {}).values():
        for r, v in (dev.get("tray") or {}).items():
            if r in RIDES:
                add(r, _fin(v))
    lg = _st(hive)
    bundles = list(lg["line"]) + list(lg["gullet"]) + [c["goods"] for c in lg["fly"]]
    for b in bundles:
        for r, v in b["n"].items():
            add(r, v)
        for it in b["q"]:
            pr = product(it)
            if pr is not None:
                add(pr[0], int(it.get("n", 1)) * pr[1])
    return out


def made_here(hive, line):
    """Does a built device of the hive make this line?  A line nobody makes yet holds where the hive was founded
    (economy.py's rule: kinds come online wave by wave) - the goods post then rides on it without wearing it down."""
    for dev in (hive.get("devices") or {}).values():
        if dev.get("broken"):
            continue
        r = ECO.row(dev.get("kind"))
        if r is not None and line in (r.get("makes") or {}):
            return True
    return False


def belt_speed(hive):
    """Blocks a second along the hive's belts: a v1 hive's BELT_SPEED; a factory's by the line shaft - (0.4 + 1.0 x
    torque) x (0.9 + 0.1 x rhythm), and 0 under torque 0.3 (the belts stand)."""
    if not is_v2(hive):
        return BELT_SPEED
    tq = ECO.level(hive, "torque")
    if tq < BELT_RUN:
        return 0.0
    return (BELT_V[0] + BELT_V[1] * tq) * (RHYTHM_V[0] + RHYTHM_V[1] * ECO.level(hive, "rhythm"))


# ====================================================================== the vault-read API
def stock_items(hive, key):
    """How many of `key` the hive holds: a stock key - its whole units (food, tools, medicine: and the hoard's
    unsorted items of that kind); "hoard" - every item in the hoard; "bait" - the sorted valuables; an item key - the
    hoard's items of it, plus what its stock is when it is one of the hive's products (a gem: its share of the mix)."""
    raw = hive.get("vault_q") if isinstance(hive.get("vault_q"), list) else []
    q = [(i, s) for i, s in enumerate(raw) if isinstance(s, dict) and isinstance(s.get("k"), str)]
    v2 = is_v2(hive)
    if key == "hoard":
        return sum(int(_fin(s.get("n"), 1)) for _, s in q)
    if key == "bait":
        if not v2:
            return 0
        srt = _st(hive)["sorted"]
        return sum(int(_fin(s.get("n"), 1)) for i, s in q if i < srt and klass(s) == "bait")
    if key in K.STOCKS or key == "water":
        if not v2:
            return 0
        unit = ITEM_OF.get(key, (None, 1.0))[1]
        n = int(math.floor(max(0.0, ECO.stock_of(hive, key) - _fin(_st(hive)["owed"].get(key))) / unit + 1e-9))
        if key in ("food", "tools", "medicine"):
            srt = _st(hive)["sorted"]
            n += sum(int(_fin(s.get("n"), 1)) for i, s in q if i >= srt and klass(s) == key)
        return n
    n = sum(int(_fin(s.get("n"), 1)) for _, s in q if s.get("k") == key)
    if v2:
        pr = product({"k": key})
        if pr is not None and pr[0] in ("gems", "geodes"):
            n += _mix(hive, pr[0]).get(key, 0)
        elif pr is not None:
            n += int(math.floor(max(0.0, ECO.stock_of(hive, pr[0]) - _fin(_st(hive)["owed"].get(pr[0]))) / pr[1]
                                + 1e-9))
    return n


def take(hive, key, n, why="use", out=None):
    """Remove up to n (the vault-read API): a stock key - whole units from above its reserve, never while a care debt
    stands (gems and geodes: the commonest stones first); food, tools and medicine then the hoard's unsorted items of
    that kind; "bait" - the sorted valuables, oldest first; "hoard" - any item, the oldest unsorted first (lift), the bait
    last; an item key - the hoard's items of it, oldest first, then its stock.  Things taken from the hoard leave with their identity into `out` (a
    list).  Returns how many."""
    n = int(_fin(n))
    if n <= 0:
        return 0
    v2 = is_v2(hive)
    got = 0
    if key == "bait":
        if not v2:
            return 0
        srt = _st(hive)["sorted"]
        return _hoard_pop(hive, lambda s, i: i < srt and klass(s) == "bait", n, out)
    if key == "hoard":
        got = lift(hive, n, out)
        return got + _hoard_pop(hive, lambda s, i: True, n - got, out)
    if key in K.STOCKS or key == "water":
        if v2 and key not in COUNTERS:
            unit = ITEM_OF.get(key, (None, 1.0))[1]
            k = min(n, int(math.floor(_free(hive, key) / unit + 1e-9)))
            if k > 0:
                if key in ("gems", "geodes"):
                    _mix(hive, key)                     # (the mix trimmed to the stock first)
                ECO.draw(hive, key, k * unit)
                got = k
                _st(hive)["dirty"] = True
                if key in ("gems", "geodes"):
                    _mix(hive, key)                     # (the commonest stones left with the draw)
            if got < n and key in ("food", "tools", "medicine"):
                srt = _st(hive)["sorted"]
                got += _hoard_pop(hive, lambda s, i: i >= srt and klass(s) == key, n - got, out)
        return got
    got = _hoard_pop(hive, lambda s, i: s.get("k") == key, n, out)
    if got < n and v2:
        pr = product({"k": key})
        if pr is not None:
            res, unit = pr
            if res in ("gems", "geodes"):
                k = min(n - got, _mix(hive, res).get(key, 0), int(math.floor(_free(hive, res) + 1e-9)))
                if k > 0:
                    ECO.draw(hive, res, float(k))
                    _mix_take(hive, res, key, k)
                    got += k
                    _st(hive)["dirty"] = True
            else:
                k = min(n - got, int(math.floor(_free(hive, res) / unit + 1e-9)))
                if k > 0:
                    ECO.draw(hive, res, k * unit)
                    got += k
                    _st(hive)["dirty"] = True
    return got


# ====================================================================== the Vault Hall's chests
def _stock_stacks(hive, res):
    """What a stock key shows in its chest: one stack per item key of min(what may be taken, a stack) - stones by
    their mix (geodes flagged), the rest above their reserve and none while a care debt stands; an item the game does
    not have yet is not shown."""
    if res in ("gems", "geodes"):
        if _fin((hive["eco"].get("debt") or {}).get(res), 0.0) > 0:
            return []
        mix = _mix(hive, res)
        out = []
        for key in sorted(mix, key=lambda k: (-mix[k], k)):
            if I.get(key) is None:
                continue
            k = min(mix[key], I.stack_size(key))
            if k > 0:
                out.append(I.make(key, k, geode=1) if res == "geodes" else I.make(key, k))
        return out
    key, unit = ITEM_OF.get(res, (None, 1.0))
    if key is None or I.get(key) is None:
        return []
    k = min(int(math.floor(_free(hive, res) / unit + 1e-9)), I.stack_size(key))
    return [I.make(key, k)] if k > 0 else []


def chest_rows(hive, n):
    """What each of n vault chests shows (VAULT_LAYOUT): the stock chests, then the hoard oldest first, 27 stacks a
    chest - [[item dicts]] (a list for every chest, maybe empty)."""
    rows = []
    for i in range(min(n, len(VAULT_LAYOUT))):
        row = []
        for res in VAULT_LAYOUT[i]:
            row.extend(_stock_stacks(hive, res))
        rows.append(row[:CHEST_SLOTS])
    cur = []
    for s in hive.get("vault_q") or ():
        if len(rows) >= n:
            break
        if not isinstance(s, dict) or not isinstance(s.get("k"), str) or int(_fin(s.get("n"), 0)) <= 0:
            continue
        left = int(_fin(s["n"]))
        maxs = max(1, I.stack_size(s["k"]))
        while left > 0 and len(rows) < n:
            part = dict(s)
            part["n"] = min(left, maxs)
            left -= part["n"]
            cur.append(part)
            if len(cur) >= CHEST_SLOTS:
                rows.append(cur)
                cur = []
    if cur and len(rows) < n:
        rows.append(cur)
    while len(rows) < n:
        rows.append([])
    return rows


def _mir_of(t):
    """What the mirror last wrote into a vault chest (tile["mir"]: [[sig, n]] as _mir_list writes it) as {sig: n}: {}
    for a chest it never wrote (no record: old contents, the hive's once read); None for a record that is not one the
    mirror writes (a junk save - its sigs are read where a difference needs them: mirror)."""
    m = t.get("mir") if isinstance(t, dict) else None
    if m is None:
        return {}
    if not isinstance(m, (list, tuple)):
        return None
    out = {}
    for e in m:
        if not (isinstance(e, (list, tuple)) and len(e) == 2 and isinstance(e[0], str)):
            return None
        n = _fin(e[1])
        if not 1.0 <= n <= UNITS_MAX:
            return None
        out[e[0]] = out.get(e[0], 0) + int(n)
    return out


def _mir_list(sigs):
    return [[s, int(n)] for s, n in sorted(sigs.items())]


class Logistics:
    def __init__(self, H):
        self.H = H
        self.s = H.s
        self._t1 = -1e9
        self._loot_t = {}               # hid -> real time of the last loot alarm raised (at most one in LOOT_EVERY)
        self._mir_near = {}             # hid -> was the player near the Vault Hall at the last mirror pass
        self._marks = {}                # hid -> {stock a chest shows: (its level, a care debt on it) at the last pass}
        self._opened = {}               # hid -> the hive's vault the player held open at the last tick (or None)
        self._geo = {}                  # hid -> _geom(): sweeps, their box, the Vault Hall's middle, the vault cells

    def to_json(self):
        return {}

    def from_json(self, d):
        pass

    # ------------------------------------------------------------------ storing
    def store(self, hive, items):
        """Put items in the hive's vaults (the loaded ones), the rest in the queue.  A v2 hive: into the hoard
        (economy_minds.md 2.8: "v1 store() becomes" hoard_add - strips, hauls, a v1 kind's delivery); the chests show
        them, and the router banks the hive's own products among them in their stocks as it sorts."""
        left = [dict(it) for it in items if it]
        if not left:
            return
        if is_v2(hive):
            hoard_add(hive, left, "store")
            return
        left = self._into_vaults(hive, left)
        if left:
            q = hive.setdefault("vault_q", [])
            q.extend(left)
            if len(q) > Q_MAX:
                del q[:len(q) - Q_MAX]

    def _into_vaults(self, hive, items):
        w = self.s.world
        for c in (hive.get("a") or {}).get("vaults") or ():
            if not items:
                break
            if not c or w.get(c[0], c[1], c[2]) != VAULT:
                continue
            t = w.get_tile(c[0], c[1], c[2])
            if not t or t.get("type") != "chest":
                t = {"type": "chest", "inv": [None] * 27, "owner": None, "plot": "hive:" + hive["id"]}
            inv = Inventory(27, [dict(s) if s else None for s in (t.get("inv") or [None] * 27)][:27])
            rest = []
            changed = False
            for it in items:
                lo = inv.add(it)
                if lo is None or lo.get("n", 0) < it.get("n", 1):
                    changed = True
                if lo:
                    rest.append(lo)
            if changed:
                nt = dict(t)
                nt["inv"] = inv.slots
                w.update_tile(c[0], c[1], c[2], nt, notify=False)
            items = rest
        return items

    def flush(self, hive):
        """The vault queue into the loaded vaults (v1); a v2 hive's hoard stays where it is (its chests mirror it)."""
        if is_v2(hive):
            return
        q = hive.get("vault_q")
        if q:
            hive["vault_q"] = self._into_vaults(hive, list(q))

    @staticmethod
    def watch_r(hive):
        return max(WATCH_R, float(hive.get("r", 0.0) or 0.0) + 30.0)

    @staticmethod
    def sweeps(hive):
        """Where items on the hive's belts are looked for: (centre, radius) - v1 60 round the surface centre; v2 every belt
        line's box + 4 (its lines lie on decks 2 and 3, far from the surface centre) and every deck's gullet + 3."""
        a = hive.get("a") or {}
        lines = a.get("belt_lines")
        if not lines:
            return [((hive["x"], hive["y"], hive["z"]), 60.0)]
        out = []
        for ln in lines:
            cs = ln.get("cells") or ()
            if not cs:
                continue
            lo = [min(c[k] for c in cs) for k in range(3)]
            hi = [max(c[k] for c in cs) + 1 for k in range(3)]
            ctr = tuple((lo[k] + hi[k]) / 2.0 for k in range(3))
            out.append((ctr, math.dist(lo, hi) / 2.0 + 4.0))
        for g in a.get("gullets") or ():
            p = g.get("a") if isinstance(g, dict) else None
            if p:
                out.append(((p[0] + 0.5, p[1] + 0.5, p[2] + 0.5), 3.0))
        return out or [((hive["x"], hive["y"], hive["z"]), 60.0)]

    def _geom(self, hive):
        """(key, sweeps, the box round them all, the sweeps with their radii squared, the Vault Hall's middle, the
        vault cells) - the hive's static plan data, worked out once (again only when its plan lists or its place
        change)."""
        a = hive.get("a") or {}
        lines, gul, vs = a.get("belt_lines"), a.get("gullets"), a.get("vaults")
        key = (id(a), id(lines), len(lines or ()), id(gul), len(gul or ()), id(vs), len(vs or ()),
               hive.get("x"), hive.get("y"), hive.get("z"))
        g = self._geo.get(hive.get("id"))
        if g is not None and g[0] == key:
            return g
        sw = self.sweeps(hive)
        box = tuple(min(c[k] - r for c, r in sw) for k in range(3)) + tuple(max(c[k] + r for c, r in sw)
                                                                          for k in range(3))
        cells = frozenset((int(c[0]), int(c[1]), int(c[2])) for c in vs or () if c)
        g = (key, sw, box, tuple((c, r * r) for c, r in sw), self._hall(hive), cells)
        if len(self._geo) > 256:
            self._geo.clear()
        self._geo[hive.get("id")] = g
        return g

    def _gather(self, ents, geo):
        """The item entities inside any of the hive's sweeps: one pass over them with the box round every sweep
        first (most entities are far from the lines: one test each), no sort."""
        sw = geo[1]
        items = getattr(ents, "items", None)
        if not isinstance(items, dict):
            seen = {}
            for ctr, rad in sw:
                for e in ents.near(ctr, rad):
                    seen[e.id] = e
            return list(seen.values())
        x0, y0, z0, x1, y1, z1 = geo[2]
        sw2 = geo[3]
        out = []
        for e in items.values():
            p = e.pos
            px, py, pz = p[0], p[1], p[2]
            if px < x0 or px > x1 or pz < z0 or pz > z1 or py < y0 or py > y1:
                continue
            for (cx, cy, cz), r2 in sw2:
                if (px - cx) ** 2 + (py - cy) ** 2 + (pz - cz) ** 2 <= r2:
                    out.append(e)
                    break
        return out

    def _watched(self, hive, pad=0.0):
        """Is the player near enough to watch the hive's goods travel (its watch radius, + pad)?"""
        try:
            p = self.s.player.pos
            return math.hypot(hive["x"] - p[0], hive["z"] - p[2]) < self.watch_r(hive) + pad
        except Exception:
            return False

    def _belt_cell(self, hive, near):
        """The belt cell nearest `near` (within 6, height counted twice) with its belt block in the world, or None."""
        belts = (hive.get("a") or {}).get("belts") or ()
        best = None
        for b in belts:
            d = (b[0] - near[0]) ** 2 + (b[2] - near[2]) ** 2 + (b[1] - near[1]) ** 2 * 4
            if best is None or d < best[0]:
                best = (d, b)
        if best is not None and best[0] < RIDE_D2 and self.s.world.get(best[1][0], best[1][1], best[1][2]) == BELT:
            return best[1]
        return None

    def _ride(self, hive, item, cell):
        self.s.entities.drop(dict(item), (cell[0] + 0.5, cell[1] + 1.05, cell[2] + 0.5), (0.0, 0.5, 0.0),
                             owner="hive:" + hive["id"], delay=3.0)

    # ------------------------------------------------------------------ the line
    def drop_on_line(self, hive, item, near):
        """A made thing (a gem from a gland) put on the belt nearest `near` (a cell) - watched near the player - or straight
        into a vault.  A v2 hive: on the belt while the player watches (lying still on a standing one); out of sight
        the belt carries it to its deck's gullet within the beat, or it waits on the standing belt."""
        if is_v2(hive):
            return self._drop2(hive, item, near)
        p = self.s.player
        belts = (hive.get("a") or {}).get("belts") or ()
        w = self.s.world
        if belts and math.hypot(hive["x"] - p.pos[0], hive["z"] - p.pos[2]) < self.watch_r(hive):
            best = None
            for b in belts:
                d = (b[0] - near[0]) ** 2 + (b[2] - near[2]) ** 2 + (b[1] - near[1]) ** 2 * 4
                if best is None or d < best[0]:
                    best = (d, b)
            if best is not None and best[0] < 36 and w.get(best[1][0], best[1][1], best[1][2]) == BELT:
                b = best[1]
                self.s.entities.drop(dict(item), (b[0] + 0.5, b[1] + 1.05, b[2] + 0.5), (0.0, 0.5, 0.0), owner="hive:" + hive["id"],
                                     delay=3.0)
                return True
        self.store(hive, [item])
        return False

    def _drop2(self, hive, item, near):
        if not isinstance(item, dict):
            return False
        if self._watched(hive):
            cell = self._belt_cell(hive, near)
            if cell is not None:
                self._ride(hive, item, cell)
                return True
        d = ECO.deck_of_pos(hive, near)
        d = 0 if d is None else d
        goods = {"n": {}, "q": [dict(item)]}
        if ECO.level(hive, "torque") >= BELT_RUN:
            gullet_put(hive, d + 1, goods)
        else:
            self._line_add(hive, d, goods)
        return False

    def _line_add(self, hive, d, goods):
        lg = _st(hive)
        if lg["line_t"][d] is None:
            lg["line_t"][d] = round(self.H.now(), 3)
        _merge(lg["line"][d], _bundle_ok(goods))

    def _gullet_deck(self, hive, x, y, z):
        """The deck (1..3) of the gullet at a block: the plan's gullets, else by the deck bands, else deck 1."""
        for g in (hive.get("a") or {}).get("gullets") or ():
            p = g.get("a") if isinstance(g, dict) else None
            if p and int(p[0]) == x and int(p[1]) == y and int(p[2]) == z:
                return int(g.get("deck", 1) or 1)
        d = ECO.deck_of_pos(hive, (x, y, z))
        return 1 if d is None else d + 1

    def step(self, dt):
        H = self.H
        if not H.hives:
            return
        w = self.s.world
        p = self.s.player
        ents = self.s.entities
        for hive in H.hives.values():
            if hive.get("dead"):
                continue
            v2 = is_v2(hive)
            if v2:
                try:
                    self._beat_due(hive)
                    # (the mirror at once when the open chest was changed - a take booked before the hive can draw
                    # on goods the player holds -, or a chest may offer more than is there for a non-care hand: the
                    # hoard changed, a stock fell, went into a care debt or under a reserve that rose)
                    if self._near_hall(hive) and (self._open_changed(hive) or _st(hive).get("dirty")
                                                  or self._dropped(hive, full=self._held(hive) is not None)):
                        self._mir_near[hive.get("id")] = True
                        self.mirror(hive)
                except Exception:
                    errors.report("the Hollow: a hive's logistics", who=hive.get("id"))
            if math.hypot(hive["x"] - p.pos[0], hive["z"] - p.pos[2]) > self.watch_r(hive) + 40:
                continue
            a = hive.get("a") or {}
            g = a.get("gullet")
            speed = belt_speed(hive) if v2 else BELT_SPEED
            geo = self._geom(hive)
            sw = geo[1]
            if len(sw) == 1:
                lst = ents.near(sw[0][0], sw[0][1])     # (v1: the one 60 m sweep round the centre, as it always was)
            else:
                lst = self._gather(ents, geo)
            for e in lst:
                x, y, z = int(math.floor(e.pos[0])), int(math.floor(e.pos[1] - 0.05)), int(math.floor(e.pos[2]))
                bid = w.get(x, y, z)
                if bid == BELT:
                    f = w.get_meta(x, y, z) & 3
                    dx, dz = DIRS[f]
                    e.rest = False
                    e.vel[0] = dx * speed
                    e.vel[2] = dz * speed
                    # keep it centred across the belt
                    if dx == 0:
                        e.vel[0] += (x + 0.5 - e.pos[0]) * 2.0
                    if dz == 0:
                        e.vel[2] += (z + 0.5 - e.pos[2]) * 2.0
                elif bid == GULLET or (g and abs(e.pos[0] - (g[0] + 0.5)) < 0.9 and abs(e.pos[2] - (g[2] + 0.5)) < 0.9
                                       and abs(e.pos[1] - (g[1] + 1.0)) < 1.2):
                    ents.remove(e.id)
                    if v2:
                        d = self._gullet_deck(hive, x, y, z) if bid == GULLET else 1
                        try:
                            gullet_put(hive, d, {"n": {}, "q": [e.item]})
                        except Exception:
                            errors.report("the Hollow: a gullet", who=hive.get("id"))
                    else:
                        self.store(hive, [e.item])
                    self.s.app.broadcast({"t": "fx", "kind": "hollow_gulp", "pos": [x + 0.5, y + 1.0, z + 0.5]})
        tt = self.s.tick_n * 0.05
        if tt - self._t1 >= MIRROR_EVERY:
            self._t1 = tt
            for hive in H.hives.values():
                try:
                    if is_v2(hive):
                        if not hive.get("dead"):
                            self._mirror_pass(hive)
                    elif hive.get("vault_q"):
                        self.flush(hive)
                except Exception:
                    errors.report("the Hollow: the vault queue", who=hive.get("id"))

    def after_beat(self, hive):
        """Right after a hive's beat (its economy's draws; WP-30 calls this right after the v2 beat): what is owed
        paid and - near the Vault Hall - every chest offering more than a non-care hand may take now written over at
        once, the one held open too.  Logistics' own step runs before the beat in a tick and a take comes with the
        next tick's messages, before both; without this a draw of the beat lands between a chest's write and the
        next take, which then outruns it (owed: _debit).  Returns True when the mirror ran."""
        if not is_v2(hive) or hive.get("dead"):
            return False
        try:
            if _st(hive)["owed"]:
                _settle(hive)
            if self._near_hall(hive) and (_st(hive).get("dirty") or self._dropped(hive, full=True)):
                self._mir_near[hive.get("id")] = True
                self.mirror(hive)
                return True
        except Exception:
            errors.report("the Hollow: logistics after a beat", who=hive.get("id"))
        return False

    # ------------------------------------------------------------------ the beat (a v2 hive's goods on their way)
    def _beat_due(self, hive):
        lg = _st(hive)
        now = float(self.H.now())
        every = BEAT_NEAR if self._watched(hive) else BEAT_FAR
        if lg["t"] is None or now - lg["t"] >= every or now < lg["t"]:
            self.beat(hive, now)

    def beat(self, hive, now=None):
        """One logistics beat of a v2 hive, closed form over the clock time since the last: capsules unloaded at the
        Vault Hall; trays and standing belts emptied into their gullets (the belts running, or out of sight after
        TRAY_H); deck 1's gullet home; the others' crates up the Spine while pneuma lasts (_post: a capsule a ride),
        else by the Drones' stairs out of sight; the Drones' sort out of sight without a working Lexicon Well; belt
        items left out of sight delivered.  Returns a summary (None for a v1 hive)."""
        if not is_v2(hive):
            return None
        H = self.H
        lg = _st(hive)
        now = float(H.now()) if now is None else float(now)
        dtc = 0.0 if lg["t"] is None or now < lg["t"] else min(now - lg["t"], GAME_DAY)
        lg["t"] = round(now, 3)
        h = dtc / GAME_HOUR
        watched = self._watched(hive)
        runs = ECO.level(hive, "torque") >= BELT_RUN
        out = {"arrived": 0, "trays": 0, "launched": 0, "crates": 0, "hauled": 0, "routed": 0}
        # 1. capsules at the Vault Hall
        left = []
        for c in lg["fly"]:
            if c["eta"] <= now + 1e-9:
                arrive(hive, c["goods"], "capsule")
                out["arrived"] += 1
            else:
                left.append(c)
        lg["fly"] = left
        # 2. belt items out of sight: the belts deliver them unseen (their items would wait there forever)
        if not self._watched(hive, 40.0):
            self._sweep_up(hive, runs)
        # 3. the trays
        for dev in (hive.get("devices") or {}).values():
            whole = _whole(dev.get("tray"))
            did = str(dev.get("id"))
            if not whole:
                lg["tt"].pop(did, None)
                continue
            since = lg["tt"].setdefault(did, round(now, 3))
            if not runs and (watched or now - since < TRAY_H_KIND.get(dev.get("kind"), TRAY_H) * GAME_HOUR):
                continue                            # (the belts stand: the tray waits for a Drone)
            goods = collect(hive, dev)
            if goods is None:
                continue
            out["trays"] += 1
            d = ECO.deck_index(dev)
            if runs and watched:
                cell = self._belt_cell(hive, dev.get("a") or (0, 0, 0))
                if cell is not None:
                    for res, k in sorted(goods["n"].items()):
                        key = ITEM_OF.get(res, (None, 1.0))[0]
                        if key is not None and I.get(key) is not None and k >= 1:
                            self._ride(hive, I.make(key, int(k)), cell)
                            goods["n"][res] = 0.0
            gullet_put(hive, d + 1, goods)
        # 4. the standing belts' goods
        for d in range(3):
            b = lg["line"][d]
            if _empty(b):
                lg["line"][d] = _bundle()
                lg["line_t"][d] = None
                continue
            since = lg["line_t"][d] if lg["line_t"][d] is not None else now
            lg["line_t"][d] = since
            if runs or (not watched and now - since >= TRAY_H * GAME_HOUR):
                lg["line"][d] = _bundle()
                lg["line_t"][d] = None
                gullet_put(hive, d + 1, b)
        # 5. the gullets: deck 1's home; the others up the Spine while pneuma lasts, else the Drones' stairs
        if not _empty(lg["gullet"][0]):
            b, lg["gullet"][0] = lg["gullet"][0], _bundle()
            arrive(hive, b, "goods")
        drones = None
        lung = None
        for d in (1, 2):
            b = lg["gullet"][d]
            if _empty(b):
                lg["gullet"][d] = _bundle()
                lg["haul"][d] = 0.0
                lg["gwait"][d] = None
                continue
            if lg["gwait"][d] is None:
                lg["gwait"][d] = round(now, 3)       # (goods seen waiting here from this beat on)
            if ECO.level(hive, "pneuma") >= PNEUMA_RUN:
                lg["haul"][d] = 0.0
                if lung is None:
                    lung = made_here(hive, "pneuma")
                self._post(hive, lg, d, b, now, now - dtc, lung, out)
                continue
            if watched:
                continue                            # (the Drones' haul is a chore the player can see: the castes')
            if drones is None:
                drones = self._count(hive, "drone")
            if drones <= 0:
                continue
            lg["haul"][d] += h * drones / HAUL_GH[d]
            while lg["haul"][d] >= 1.0 and not _empty(b):
                arrive(hive, _split(b, CRATE_N), "haul")
                lg["haul"][d] -= 1.0
                out["hauled"] += 1
            if _empty(b):
                lg["haul"][d] = 0.0
        # 6. the Drones' sort out of sight, without a working Lexicon Well
        q = hive.get("vault_q") or []
        if not watched and lg["sorted"] < len(q) and not self._lexicon(hive):
            if drones is None:
                drones = self._count(hive, "drone")
            if drones > 0:
                lg["sort"] += h * ROUTE_DRONES
                k = int(lg["sort"] + 1e-9)
                if k > 0:
                    out["routed"] = len(hoard_route(hive, k, by="drones"))
                    lg["sort"] -= k
        else:
            lg["sort"] = 0.0
        # 7. what takes outran (_debit) paid out of the stocks' free goods as they come
        if lg["owed"]:
            _settle(hive)
        return out

    def _count(self, hive, caste):
        try:
            return len(self.H.units_of(hive, caste))
        except Exception:
            return 0

    def _lexicon(self, hive):
        """A Lexicon Well at work (a woman answering in a running one): it routes the hoard itself."""
        for dev in (hive.get("devices") or {}).values():
            if dev.get("kind") == "lexicon" and any(dev.get("occ") or ()) and ECO.running(dev):
                return True
        return False

    def _sweep_up(self, hive, runs):
        """The hive's own items left on its belts while nobody watches: delivered to their line's gullet (the belt
        running) or kept on the standing line - goods are never lost on a belt nobody looks at."""
        w = self.s.world
        ents = self.s.entities
        own = "hive:" + str(hive.get("id"))
        for ln in (hive.get("a") or {}).get("belt_lines") or ():
            cs = ln.get("cells") or ()
            if not cs:
                continue
            cells = {(int(c[0]), int(c[1]), int(c[2])) for c in cs}
            lo = [min(c[k] for c in cs) for k in range(3)]
            hi = [max(c[k] for c in cs) + 1 for k in range(3)]
            ctr = tuple((lo[k] + hi[k]) / 2.0 for k in range(3))
            got = []
            for e in ents.near(ctr, math.dist(lo, hi) / 2.0 + 4.0):
                if getattr(e, "owner", None) != own:
                    continue
                cell = (int(math.floor(e.pos[0])), int(math.floor(e.pos[1] - 0.05)), int(math.floor(e.pos[2])))
                if cell in cells and w.get(*cell) == BELT:
                    ents.remove(e.id)
                    got.append(dict(e.item))
            if not got:
                continue
            d = max(1, min(3, int(_fin(ln.get("deck"), 2))))
            goods = {"n": {}, "q": got}
            if runs:
                gullet_put(hive, d, goods)
            else:
                self._line_add(hive, d - 1, goods)

    def _post(self, hive, lg, d, b, now, t0, lung, out):
        """Deck d+1's goods post (d 1 or 2): one goods capsule in the tube at a time - the next leaves its Spine
        station when the last is up (TRIP_S), never before the goods were seen waiting or before the beat began (t0)
        - each with up to CAPSULE_CRATES crates of the gullet's goods, CRATE_PNEUMA a crate where a Lung is built.
        Closed form over the beat: a long beat sends the capsules it held (at most CRATES_BEAT crates; those already
        up land at the next beat), and only a capsule still riding is seen (fx, for the rest of its ride)."""
        trip = TRIP_S[d]
        last, gw = lg["post"][d], lg["gwait"][d]
        t = max(t0, gw if gw is not None and gw <= now else now)
        if last is not None and last <= now:                # (a clock set back forgets the post's last launch)
            t = max(t, last + trip)
        crates = 0
        while t <= now + 1e-9 and not _empty(b) and crates < CRATES_BEAT:
            load = _bundle()
            k = 0
            while k < CAPSULE_CRATES and not _empty(b) and ECO.level(hive, "pneuma") >= PNEUMA_RUN:
                if lung and ECO.draw_line(hive, "pneuma", CRATE_PNEUMA) < CRATE_PNEUMA - 1e-9:
                    break
                _merge(load, _split(b, CRATE_N))
                k += 1
            if not k:
                break
            crates += k
            lg["seq"] += 1
            eta = round(t + trip, 3)
            lg["fly"].append({"id": lg["seq"], "d": d + 1, "eta": eta, "crates": k, "goods": load})
            lg["post"][d] = round(t, 3)
            out["launched"] += 1
            out["crates"] += k
            if eta > now + 1e-9:
                self._capsule_fx(hive, d + 1, lg["seq"], round(eta - now, 3))
            t += trip

    def _capsule_fx(self, hive, deck, cid, dur):
        """A goods capsule riding from deck `deck`'s Spine station to the Fold's for `dur` more seconds (integration
        3.5 hollow_capsule)."""
        try:
            sts = {st.get("name"): st for st in (hive.get("a") or {}).get("stations") or () if isinstance(st, dict)}
            frm = sts.get("spine_d%d" % deck)
            to = sts.get("fold")
            if not frm or not to or not frm.get("dock"):
                return
            from .dev_cradle import fx
            p = frm["dock"]
            fx(self.H, {"t": "fx", "kind": "hollow_capsule", "id": "goods:%s:%d" % (hive.get("id"), cid),
                        "from": frm.get("dev"), "to": to.get("dev"), "dur": dur, "cargo": "goods",
                        "nid": None}, [p[0] + 0.5, p[1] + 1.0, p[2] + 0.5])
        except Exception:
            errors.report("the Hollow: a goods capsule's effect", who=hive.get("id"))

    # ------------------------------------------------------------------ the Vault Hall mirror
    def _hall(self, hive):
        """Where the Vault Hall is (the vaults' middle; else deck 1's gullet), or None."""
        vs = [c for c in (hive.get("a") or {}).get("vaults") or () if c]
        if vs:
            n = float(len(vs))
            return (sum(c[0] for c in vs) / n + 0.5, sum(c[1] for c in vs) / n, sum(c[2] for c in vs) / n + 0.5)
        g = (hive.get("a") or {}).get("gullet")
        return (g[0] + 0.5, g[1], g[2] + 0.5) if g else None

    def _near_hall(self, hive):
        c = self._geom(hive)[4]
        if c is None:
            return False
        try:
            p = self.s.player.pos
            return math.dist((p[0], p[1], p[2]), c) <= MIRROR_R
        except Exception:
            return False

    def _mirror_pass(self, hive):
        """The 5-second pass: near the Vault Hall the mirror (reconcile and write); the first pass after the player
        has gone, one last reconcile (reads only); far away nothing at all."""
        hid = hive.get("id")
        if self._near_hall(hive):
            self._mir_near[hid] = True
            self.mirror(hive)
        elif self._mir_near.pop(hid, False):
            self.reconcile(hive)
            self._marks.pop(hid, None)              # (back near the Vault Hall: the mirror runs at once)

    def reconcile(self, hive):
        """The vault chests read against what was last written there - differences only (nothing is written but the
        chests' own record of it).  Returns how many items were found missing."""
        return self.mirror(hive, write=False)

    def _open_chest(self):
        try:
            op = self.s.player.open
            if isinstance(op, dict) and op.get("kind") == "container":
                return tuple(int(v) for v in op.get("pos"))
        except Exception:
            pass
        return None

    def mirror(self, hive, write=True):
        """The Vault Hall mirror (economy_minds.md 2.8): every vault chest, in the stable order of a["vaults"], shows
        its share of VAULT_LAYOUT.  Every chest is read first: one holding anything but what was last written there is
        reconciled (_book) and its record moved to what it holds.  Then a chest holding just what was last written is
        written when that differs from its share (not the one the player has open), and a chest the player changed
        stays as it is until the next pass - unless a chest offers more of something than the hive holds for it now
        (a stock fell, the hoard changed, a gift now banked or shown in the hoard's chest): that one is written at
        once, the one held open too (the player's window is sent what it holds now).  So no chest ever offers what is
        gone.  A vault no longer standing spilled what it last showed.  Returns how many items were found missing.  A
        v1 hive: 0."""
        if not is_v2(hive):
            return 0
        w = self.s.world
        lg = _st(hive)
        lg.pop("dirty", None)
        vaults = [c for c in (hive.get("a") or {}).get("vaults") or ()]
        while len(lg["shown"]) < len(vaults):
            lg["shown"].append({})
        opened = self._open_chest()
        missing = 0
        seen = []                                   # (index, cell, tile, what it holds, held just as last written)
        # 1. every chest read against its record first (a take or a gift changes the stocks the others show)
        for i, c in enumerate(vaults):
            if not c:
                continue
            x, y, z = int(c[0]), int(c[1]), int(c[2])
            bid = w.get(x, y, z)
            if bid is None:
                continue                            # (its chunk is not loaded: nothing to read or write)
            if bid != VAULT:
                if lg["shown"][i]:
                    missing += self._book(hive, i, (x, y, z), {}, lg["shown"][i])
                    lg["shown"][i] = {}
                continue
            t = w.get_tile(x, y, z)
            if not isinstance(t, dict) or t.get("type") != "chest" or not isinstance(t.get("inv"), list):
                t = {"type": "chest", "inv": [None] * CHEST_SLOTS, "owner": None, "plot": "hive:%s" % hive.get("id")}
            cur = _sigs(t["inv"])
            mir = _mir_of(t)
            if mir is not None and cur != mir and any(_sig_item(s) is None for s, k in mir.items() if k != cur.get(s)):
                mir = None                          # (a sig that names no item: a junk record)
            lg["shown"][i] = dict(cur)
            if mir is None:
                # a record that is not one the mirror writes (a junk save) is taken as what the chest holds: nothing
                # is booked (read as never written, the goods it mirrors would be banked a second time), the record
                # is put right and the chest is mirrored as one held just as last written
                nt = dict(t)
                nt["mir"] = _mir_list(cur)
                w.update_tile(x, y, z, nt, notify=False)
                seen.append((i, (x, y, z), nt, cur, True))
                continue
            if cur != mir:
                missing += self._book(hive, i, (x, y, z), cur, mir)
                nt = dict(t)
                nt["mir"] = _mir_list(cur)
                w.update_tile(x, y, z, nt, notify=False)
                seen.append((i, (x, y, z), nt, cur, False))
                continue
            seen.append((i, (x, y, z), t, cur, True))
        if not write:
            return missing
        if lg["owed"]:
            _settle(hive)                           # (what takes outran paid before a stock is offered again)
        # 2. what each chest should show now: written where it held just what was last written (not the one held
        #    open), and - wherever it is - where it offers more of something than its share (a stale offer)
        rows = chest_rows(hive, len(vaults))
        for i, cell, t, cur, steady in seen:
            want = rows[i]
            ws = _sigs(want)
            if ws == cur:
                continue
            over = any(n > ws.get(s, 0) for s, n in cur.items())
            if not over and (not steady or cell == opened):
                continue                            # (what the player did stays a pass; the open chest offers no more)
            nt = dict(t)
            nt["inv"] = [dict(it) for it in want[:CHEST_SLOTS]] + [None] * max(0, CHEST_SLOTS - len(want))
            nt["mir"] = _mir_list(ws)
            nt.setdefault("owner", None)
            w.update_tile(cell[0], cell[1], cell[2], nt, notify=False)
            lg["shown"][i] = dict(ws)
            if cell == opened:
                self._show_open()
        self._mark(hive)
        return missing

    def _show_open(self):
        """The chest the player holds open was written over (it offered more than a non-care hand may take): the
        player's window is sent what it holds now - the game's own container message (interact), as after every item
        moved - to the connection that holds it: the one p.open names (p.open["conn"], the connection's id - interact
        recording the opener there is a hand-off), else every connection that joined the game, never a socket that
        did not (a menu tab: no window of its own to refresh)."""
        ia = getattr(self.s, "interact", None)
        send = getattr(ia, "_send_container", None)
        if send is None:
            return
        op = getattr(self.s.player, "open", None)
        want = op.get("conn") if isinstance(op, dict) else None
        for c in list(getattr(self.s.app, "clients", None) or ()):
            if not isinstance(c, dict) or c.get("player") is None:
                continue                            # (never joined: the menu)
            if want is not None and c.get("id") != want:
                continue                            # (another tab: it did not open this chest)
            try:
                send(c)
            except Exception:
                errors.report("the Hollow: an open vault's window")

    def _mark(self, hive):
        """What the stock chests offer of each stock (in the stock's units) as the mirror leaves them, with the stock's
        reserve as it stood then: _dropped holds what a non-care hand may take now against it."""
        lg = _st(hive)
        offer = {}
        for i in range(min(len(lg["shown"]), len(VAULT_LAYOUT))):
            for s, n in lg["shown"][i].items():
                pr = product(_sig_item(s))
                if pr is not None and pr[0] in VAULT_LAYOUT[i]:
                    offer[pr[0]] = offer.get(pr[0], 0.0) + n * pr[1]
        self._marks[hive.get("id")] = {r: (n, ECO.reserve_of(hive, r)) for r, n in offer.items()}

    def _held(self, hive):
        """The cell of the hive's vault the player holds open, or None."""
        op = self._open_chest()
        return op if op is not None and op in self._geom(hive)[5] else None

    def _open_changed(self, hive):
        """Does the hive's vault the player holds open (or held open at the last tick) hold anything but what was last
        written there - a take or a gift not booked yet?  (Only that chest: the player changes no other between two
        passes; one chest read a tick while it is open.)"""
        hid = hive.get("id")
        op = self._held(hive)
        cells = [op] if op is not None else []
        last = self._opened.get(hid)
        if last is not None and last != op:
            cells.append(last)                      # (closed since the last tick: read once more)
        self._opened[hid] = op
        w = self.s.world
        for c in cells:
            t = w.get_tile(c[0], c[1], c[2])
            if isinstance(t, dict) and isinstance(t.get("inv"), list) and _sigs(t["inv"]) != _mir_of(t):
                return True
        return False

    def _dropped(self, hive, full=True):
        """Does a stock chest offer more of a stock than a non-care hand may take of it now (_free: the stock fell, a
        care debt on it stands, its reserve rose)?  full: with the reserves worked out now (lumen's care reserve,
        salt's, haem's: a pass over the devices) - every tick while the player holds one of the hive's vaults open,
        the only chest a hand can take from before the next pass (and the one just opened, at its first tick);
        else with the reserves as they stood at the last pass (a level and a debt a stock: every tick near the Vault
        Hall).  No pass yet: yes."""
        mk = self._marks.get(hive.get("id"))
        if mk is None:
            return True
        for r, (n0, rv) in mk.items():
            if _free(hive, r, None if full else rv) < n0 - 1e-9:
                return True
        return False

    def _book(self, hive, i, cell, cur, mir):
        """A chest's differences from what was last written there: a stack missing was taken by the player - from the
        stock that chest shows it for (only above its reserve: _debit), else from the hoard by identity (or, the
        router having moved it since, from where it went); the alarm (at most one in LOOT_EVERY real s) and the tags.
        What was put in is the hive's.  Returns how many items were taken."""
        now = _fin(self.H.now(), _fin(hive["eco"].get("t")))
        try:
            by = self.s.player.id
        except Exception:
            by = None
        keys = VAULT_LAYOUT[i] if i < len(VAULT_LAYOUT) else ()
        taken = 0
        for s, n0 in sorted(mir.items()):
            n = n0 - cur.get(s, 0)
            if n <= 0:
                continue
            it = _unsig(s, n)
            if it is None:
                continue                            # (a sig that names no item: a junk save's - nothing to book)
            pr = product(it)
            res = pr[0] if pr is not None and pr[0] in keys else None
            if res is not None:
                unit = pr[1]
                before = ECO.stock_of(hive, res)
                _debit(hive, res, n * unit)
                if res in ("gems", "geodes"):
                    _mix_take(hive, res, it["k"], n)    # (the stones taken are gone: what is owed comes out later)
                _stat(hive, "looted", res, n * unit)
                _tag_loot(hive, res, by, before, now)
            else:
                sig = _sig(it)
                got = _hoard_pop(hive, lambda st, j: _sig(st) == sig, n)
                if got < n:
                    self._unroute(hive, it, n - got)
                _stat(hive, "looted", "hoard", n)
                _tag_loot(hive, "hoard", by, None, now)
            taken += n
        put_in = [it for it in (_unsig(s, k - mir.get(s, 0)) for s, k in sorted(cur.items()) if k > mir.get(s, 0))
                  if it is not None]
        if put_in:
            _receive(hive, put_in, "vault", gut=True)
        if taken:
            self._loot_alarm(hive, cell, by)
        return taken

    def _unroute(self, hive, it, n):
        """Things the player took from a chest that the router had already moved on since it was written: taken from
        where they went (their stock, the gut's queue, the purse) - never twice the goods."""
        c = klass(it)
        if c == "product":
            res, unit = product(it)
            _debit(hive, res, n * unit)
        elif c == "money":
            coins = _fin(it.get("coins"), _fin((I.get(it.get("k")) or {}).get("value"), 0.0))
            if coins > 0:
                _debit(hive, "money", coins * n)
        elif c in ("food", "tools", "medicine"):
            _debit(hive, c, float(n))

    def _loot_alarm(self, hive, cell, by):
        """The hive finds goods missing (integration F-5): the one alarm door, at most once in LOOT_EVERY real seconds a
        hive; creative mode raises nothing (alarm.raise_alarm keeps it silent)."""
        hid = hive.get("id")
        tt = self.s.tick_n * 0.05
        if tt - self._loot_t.get(hid, -1e18) < LOOT_EVERY:
            return False
        try:
            from . import alarm as AL
            ok = AL.raise_alarm(self.H, hive, "loot", LOOT_LEVEL, by, pos=(cell[0] + 0.5, cell[1] + 0.5, cell[2] + 0.5))
        except Exception:
            errors.report("the Hollow: the loot alarm", who=hid)
            return False
        if ok:
            self._loot_t[hid] = tt
            try:
                self.H.log("Goods are missing from the vaults of %s." % hive.get("name", "a hive"), hid)
            except Exception:
                pass
        return ok
