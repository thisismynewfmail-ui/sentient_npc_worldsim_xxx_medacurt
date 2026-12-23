# WP-23 castes v2: the interface (for WP-30, wp30b, D1.6 throatway, D3.4 carillon, d5-censer, wp31r, every device package)

Branch `fp/wp23`. `sentient/hollow/chores.py` is committed and stable from bd65394: the names and signatures below do not change
any more. Section 4 (the actions) is what I am writing now against these names; what it says about hooks a kind may give is fixed.
`C` = `from . import chores as C`. `now` is clock seconds everywhere. Nothing here does anything in a hive of generator 1.

## 1. For WP-30 / wp30b: what to call, and when

| where | the call | note |
|---|---|---|
| `Devices.touch(dev, now=False)` (devices.py) | `chores.on_touch(self.H, dev)` | one set entry, no work: the index looks at the device again before anyone reads it. Without the line everything still works: a quiet touch is caught through `Devices.dirty`, the rest at the next beat |
| the beat | nothing | `alien_mind.bg_hive` calls `chores.beat(H, hive, dtc, now, near)` first (both beats call bg_hive after the devices' work and growth) |
| `manager._people` (gen 2) | `for u in chores.crews_v2(self, hive, rng):` -> `{"caste", "deck", "home": [x, y, z]}` in the order they are made (cantor, mask, pilot, seeker, reaper, keeper, wright, sentinel, drone) | totals 24 / 35 / 46. Write `d["hollow"]["home"] = u["home"]`, `d["hollow"]["deck"] = u["deck"]`, `d["pos"]` from the home cell, and on the index entry `hcaste`, `hdeck = u["deck"]`, `hhome = u["home"]`. Call it after the devices are made and `hive["a"]` is filled (it reads `rest_by_deck`, `spawn_by_deck`, `posts`, `decks`, the devices). A hive founded before has no decks written: `home_deck` works them out from the home cell |
| `hooks.snapshot`, the Hollow's own people (before that branch returns) | `t = chores.tend_of(n)`, `if t: e["tend"] = t` | `{"k", "j", "at"}`, only while `n.anim == "work"`; the same dict every tick while the chore lasts, so the delta sends it once. None costs two attribute reads |
| `hooks.snapshot`, the captives' part | `if chores.called_of(n): e["called"] = 1` | while she walks a call |
| a hive's record taken away (`unload`, an admin's removal) | `chores.forget(H, hive)` | its devices out of the index. (`hive` may be the id) |
| optional | `Devices.chores_open = lambda self, hive, caste, deck=None: chores.chores_open(self.H, hive, caste, deck)` | ECONOMY 1.6's name, if you want it on the object |

The index is `H.devices.chores` (`{job: {device id}}`) and `H.devices.chores_rt` (its running notes): plain data, made when first
needed, never saved. Saved on a device: `dev["ch"]` (open jobs), `dev["ch_t"]` ({job: clock time it opened}; growth's repair and
regrow times are the same field), `dev["svc_t"]` (its last service).

## 2. For every device package (and wp31r's U-C)

* A chore is a row of your `kspec` (`chores=`): `job, caste, when, w, dur, anim, needs, fn, unseen_h, claim, ttl, boost, score`.
  It is open while `when` is true; a rule on `med.*`, `ah.*`, `body.*` is asked of everyone in the device (true for any one).
* `fn` names your effect: a method of your `Kind` (or a function of your module) `fn(self, H, hive, dev, by=None, ...)`. It may take
  `now`, `out` and any keyword the caller gives. It returns `True` when it was done; or what it took out - a list of item dicts or a
  goods bundle `{"n": {res: units}, "q": [items]}` NOT YET STORED (the hands carry it: do not store it yourself) - anything else
  means "not done". Do not take the materials: `do` does, after your effect says it was done. Check nothing about `by`: `do` has.
* You need no code for: `repair`, `regrow`, `service`, `restart`, `unjam`, `collect` (and `scrape`), `crown`, `wall`, `spark`.
  If your kind has its own `restart` / `unjam` / `service` it runs first, then `economy.resume` (or the service round: `retune`, `alarm.found`
  for every record in `dev["sab"]`, `economy.mend`, `dev["svc_t"]`) clears the framework's marks. Your `restart` returning False
  means "not restarted" and nothing is cleared.
* A chore whose `needs` (or `hive.stock.*` / `hive.line.*` rule) want a ledger is closed in a factory hive without one.
* `C.do(H, hive, dev, job, by, now=None, out=None, **kw) -> bool`; `C.refusal(H, hive, dev, job, by) -> None | "gen" | "hand" | "no such
  chore" | "closed" | "materials"`; `C.refresh(H, hive, dev, now) -> (open jobs)`; `C.is_open(H, hive, dev, C.chore_of(kind, job), now)`;
  `C.specs(kind)`; `C.needs_of(spec, dev)`; `C.affordable(hive, needs)`; `C.beat(H, hive, dtc, now, near)` (the unseen hand is in it).
* The unseen hand: `unseen_h` game hours after the chore opened, the device more than 80 m from the player or on another deck, one of
  the caste alive in the hive, nobody at it. `repair`, `regrow`, `grow`, `wall`, `apply` are left to `growth.step`, trays the ledger fills to
  `logistics.beat`. `unseen_h: None` = never unseen.
* Your gate: `python3 -B tests/test_hollow_castes2.py --kind <key> --unit` (a second): for each chore: closed at a sound machine,
  opens when its rule comes true, the player / nobody / a woman / a stranger refused, each material missing -> nothing done and
  nothing spent, done by its caste with exactly its materials spent, closed after, and the unseen hand in sight / out of sight.
* What the browser shows of a chore: `tend = {"k": your key, "j": the job, "at": the anchor cell}` with anim `work` for the chore's `dur`.

## 3. The Throatway (D1.6) and the far deck's Keeper (audit F3)

* `C.reserve_keeper(H, hive, nid, deck, now=None, not_by=None) -> keeper id | None`: promises the free Keeper on that deck nearest its
  station, writes `order["far"] = {"by", "deck", "t"}`; the same one again while the promise holds (90 clock s, renewed by every call).
* `C.launch_ok(H, hive, nid, now=None) -> bool`: ask it before a capsule with a captive leaves. `C.reserved_keeper(...)` -> who.
  `C.release_keeper(hive, nid)`: the promise given up (she got out, she walks instead).
* What the near Keeper does: leads her to your station's `stand`, reserves the far Keeper, then `H.devices.put(her, station id, None,
  by=keeper, how="keeper")`, then calls your `send(H, hive, dev, slot, to, by=None)` if your Kind has one (`to`: the far station's device
  id; True: it goes, or will as soon as it is sealed). While nobody can be promised he waits with her at the station up to 20 clock s,
  then walks her by the stairs.
* The order while she rides: `order["via"] = <the far station's id>`, `order["ride"] = <clock time she was put in>`, `by`/`bt` cleared.
* When the capsule docks, make her hold the far station's: `H.devices.transfer(...)` (or `put` with `how="capsule"`), so
  `n.d["ahold"]["dev"]` is the far station. The promised Keeper is already on his way (`HollowHandoff`): he waits at your `stand`, opens
  (`H.devices.release(her, "transfer", by=keeper)`), takes her by the cord and goes on with the order. Your own 60 clock s
  equalise-and-open runs when `C.reserved_keeper` is None or nobody of the hive stands within 4 m of the station.
* A kind is a station when its session kind is `transit` (kindspec `session.kind`), exactly as cantor.py reads it. Before yours is live
  nothing rides: `C`'s and the Keeper's code simply finds no station and walks.
* A floor order (prio 3, `why` "failing..."): any free Keeper drops what else he does; after 10 clock s of the order she goes by capsule
  to the station of the recovery wing when there is a live one with pneuma >= 0.3, else on foot. The guard on her
  (WP-28's `tended`) is not touched.

## 4. The actions (alien_actions.py), by name

| action | who | kw | what it leaves |
|---|---|---|---|
| `HollowTend` | wright, drone, keeper | `chore` (an offer of `C.offer`), or v1's `job, dev, cell, mask` | `tend` set, `C.do` at the end, the goods on its hands |
| `HollowGoods` | drone | `deck` | a crate from a lower deck's gullet up the stairs: `tend {k: "gullet", j: "goods"}` the whole way, `logistics.arrive` at the Vault Hall |
| `HollowHandoff` | keeper | `target`, `order` | takes a captive out of a docked capsule and goes on with her order |
| `HollowCall` | keeper | `dev` (the Carillon) | a round of calls for the orders with a `call` |
| `HollowCalled` | a captive | `order`, `by` | her walk to the place the call is for; `C.called_of(n) == 1`; `n.anim` drift |

## 5. The Carillon (D3.4)

* The Cantor's order carries `call` (the pattern's name). A Keeper at your `stand` plays it (`HollowCall`, 4 s): then your
  `play(H, hive, dev, pattern, by=None)` if your Kind has one (set `st.call`, send `hollow_peal`); return False when it cannot sound (wedged,
  `lockout`, muffled): then nobody answers and Keepers lead by hand (`st.on` False or `st.wedge` True is read the same way).
* Who answers is worked out here, in one place: `AA.call_answer(n, pattern) -> 0..1` (nothing under hush 0.35, nothing under
  `calls[pattern]` 0.3, else clamp(1.2 calls (hush - 0.2) - 0.4 resist - 0.3 fear)); above 0.3 she goes.
  Under it she hums: `calls[pattern] -= 0.05`, `hush -= 0.02`, her tier's neighbours' `calls` -0.02.
* No verb of the player's may reach either.

## 6. The Censer (d5-censer)

`breathe` is your row: caste keeper, `when` `st.dq >= 0.6` (or your ward's), `w` 0.8, `dur` 4, `needs` {}, `fn` "breathe", `unseen_h` 0.5; your
method spends its own charge and keeps its own limits, and returns True when it breathed. A Keeper who sees a frantic woman with no free
Consoler asks for the same job at the Censer of her hall with `kw["nid"]` (take `nid=None` if you want it).
