# 01 The kind on the server: `kspec/<key>.py`, `dev_<key>.py`, `tests/kinds/<key>.py`

True for `factory-next` **4bf2378** (the 33 stubs are in it). Line numbers are `sentient/hollow/` at that commit. "Proven" = a script ran it: `runs/devkit/scratch/server/` (`order.py` `who_makes.py` `edges.py` `traps.py` `harsh.py` `verify2.py` `st_on.py` `missing.py` `broken_import2.py`), `demo/server/run_demo.py`.

**If you read one paragraph.** (1) *Stocks and knowledge your row `makes` reach the hive only if your `work()` puts them; lines, water and everything in `eats` are the settle's and count twice if you put or draw them too* (2.8; `LESSONS.md`, framework fact 2, says the settle makes stocks too: proven otherwise). (2) A rule `["dev.st.on", "is", False]` is **true on a brand-new machine**: write `["dev.proc.stopped", "is", True]`. The browser gets no `st.on` either until the first stop (trap 28). (3) `on_enter` never runs for a woman put in out of the world. (4) In `give_back` and `on_free` her hold is already gone and the place already empty: use the arguments. (5) `harsh` guards nothing once you have a `Controls` table (`LESSONS.md` fact 1 describes the old kinds). (6) An exception in a hook is only reported: she stays held and nothing looks wrong, so assert `errors.counts() == {}`.

## 1. The skeleton
The made-up kind is the **Pulse Bench** (`demo`): two seats, a warm loop at each wrist, strain +0.04 a game hour, 40 ml of her blood in the loops and back on every way out, salt and anatomy for the hive.

```
cd /tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server && PYTHONDONTWRITEBYTECODE=1 python3 -B run_demo.py [seed]      # 3-6 s, ALL OK; HOLLOW_ROOT=<worktree> runs it on yours
```

| file there | becomes | note |
|---|---|---|
| `kspec_demo.py` | `kspec/<key>.py` | the stub's identity wins (block, label, deck, hall, slots, pose, tier, module, `st` keys: you may add one, never rename or drop: `LESSONS.md`, decisions) |
| `dev_demo.py` (234 lines) | `dev_<key>.py` | the whole kind; below is its core |
| `kinds_demo.py` | `tests/kinds/<key>.py` | runs on the per-kind runner: 33 ok, 0 failed, 1 skipped (`takeable` is not in the game yet), 0.9 s of CPU |
| `klines_demo.py` | `klines/<key>.py` | the mind section has the rules |
| `mount.py`, `run_demo.py` | nothing | puts the kind into the running game with no file in the repository; copy it to try yours early |
### 1.1 The row, whole (passes the strict check of a live kind)
```python
"""KindSpec row: the Pulse Bench (sentient/hollow/kindspec.py).  Plain data: imports nothing.  -> kspec/<key>.py"""

ROW = dict(
    # -- identity (a stub's values win: block, label, deck, hall, slots, pose, st keys, tier, module)
    key="demo", name="Pulse Bench", label="Pulse Bench", noun="the pulse bench",
    describe="Two bone seats at a low bar; a warm loop at each wrist counts the pulse of whoever sits there.",
    alien=("Ithur-Nael", "the counted warmth"), gen=(2,), tier="B", module="dev_demo", hooks=("restart",),
    deck=(2,), hall=("sanguine",),
    block={"id": 999, "label": "Pulse Bench", "shape": "stool", "rgb": (58, 52, 44), "light": 4},
    slots=2, holds=True, capacity=True, pose=("demo", "demo"), crowned=False, recovery=None, care=False, passage=False,
    free_label="Open the wrist loops", free_s=2.5, med_drift=True,        # (dev_demo drifts every med field itself)
    # -- power and the ledger, a game hour (makes: a woman at work)
    draw=0.01, idle=0.002, needs_power=True, shed=3,
    makes={"salt": 0.5, "anatomy": 0.01}, eats={}, stores={}, heat=0.0, mult=(), tray={"salt": 2},
    # -- the tile: key -> the least change worth a push (0: any); `on` is generic: a stop writes it, no stub declares it
    st={"beat": 0.05, "loop": 0.1},
    # -- her stay
    session={"kind": "session", "cap_h": 4.0, "min_h": 1.0},
    exit=[([["med.strain", ">=", 0.45]], ("cradle",), "strained")],
    entry=[["med.strain", "<", 0.3], ["med.plasma", "<", 0.3]],
    fit={"apt": (("calm", 1.0),), "hist": ("strained",)},
    # -- what the procedure does to her, a game hour, and where it ends (every field dev_demo moves, and no other)
    med={"strain": {"in": 0.04, "cap": 0.5}, "body.energy": {"in": -0.03}, "body.blood_loss": {"in": 0.0, "cap": 0.012}},
    stops=[[["med.strain", ">=", 0.5]]],                    # (read by the allocator alone: dev_demo stops itself)
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7), "stasis": False, "conscious_floor": 0.0,
          "posture": "seated", "touches": (("l_forearm", "pressure", 0.2), ("r_forearm", "pressure", 0.2), ("back", "pressure", 0.2))},
    # -- the castes' work on it: fn names a method of the Kind, fn(H, hive, dev, by=None, ...)
    chores=[{"job": "restart", "caste": ("wright",), "when": [["dev.proc.stopped", "is", True], ["dev.broken", "is", False]],
             "w": 1.2, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0}],
    # -- the player's verbs and the hive's levers: the compiled table's exactly ("free" comes with free_label, "dial" with a
    #    Dial, a "hive" entry with each of its hive_verbs)
    verbs={"free": "release", "dial": "care", "halt": "sabotage", "restart": "hive", "retune": "hive"},
    effects={"halt": "stop"}, harsh={"on": "up", "beat": "up"},
    mind={"modes": ("struggle", "watch", "endure", "plead", "slump", "despair"),
          "hm": {"slump": "slump"},
          "events": {"tally": ("watch", 6.0, None, (("fear", 0.03),), None),
                     "stiff": ("endure", 8.0, None, (("frustration", 0.05),),
                               ("My wrists locked stiff in the loops of %(noun)s.", -0.3, 0.3))},
          "will": {"struggle": "fidget"}, "reads": {"fidget": "the count x (1 - 0.35 fidget)"},
          "readers": {"fidget": "Demo.yield_of"}, "bg": {"fidget": 0.15},
          "pains": "demo", "persona": "demo", "scores": "scores", "body_text": "body_text",
          "lines": ("struggle", "watch", "endure", "plead", "slump", "despair"), "line_kind": "demo"},
    social={"adjacent": "pair", "range": 2.5, "channel": "whisper"}, amb={"sight": False, "adds": ()},
    doctrine={"wants": {"archive": 1.2}, "gate": None},
    live=True, distressing=True,
)
```
### 1.2 The module, its core (left out: `fill` :70, `yield_of` :158, `hours` :168, `restart` :190, `scores` :199, `body_text` :202, `snap` :205, `vals` :208, `vitals` :212, `exposure` :215, `controls` :225 - they are in the file, and in the panel and mind sections)
```python
from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LOGI
from . import panel as P
from .dev_basic import from_spec
from .dev_cradle import (BMAX0, OUT_BODY, REGEN, blood_mark, blood_now, dev_on, drift, every, f_, fresher, med_of, mirror,
                         settle, since, sm_med, stamp)
from .devices import Kind, hive_hand, register, stepped

SEAT_H = 0.63                                 # the seat over the cell's floor, m: kind_<key>.js `seats` and the pose the same
LOOP_ML, LOOP_S = 40.0, 0.25 * GAME_HOUR      # her blood in the two loops, and how long they take to fill
LOSS_MAX = 0.2                                # nothing more leaves her past this blood loss
TIRED = 0.1                                   # the bench tires her no further than this energy ...
WAKING = 0.045                                # ... beside what waking hours cost anyone (life/body.py:529), a game hour
DRIFT = {k: v for k, v in OUT_BODY.items() if k != "strain"}     # med_drift True: every field the bench does not move itself
FIDGET = 0.35                                 # what fidgeting costs the count
EVENT = {"tally": (60.0, 20.0), "stiff": (90.0, 30.0)}           # an event word: least clock s, least REAL s between two
@register                                     # (outermost: it compiles the controls against the row from_spec has copied)
@from_spec
class Demo(Kind):
    kind = "demo"
    def st0(self, dev):
        """The tile's keys, exactly the row's (called before dev has `body`, `g`; again when a broken one is regrown)."""
        return {"beat": 0.0, "loop": 0.0}
    def body_at(self, dev, slot, n=None):
        """Where she sits: her own cell's centre (the spec's `sc`), on the seat (the default is the floor + 0.0625)."""
        at, yaw = super().body_at(dev, slot, n)
        return [at[0], at[1] - 0.0625 + SEAT_H, at[2]], yaw
    def loop(self, dev, slot, nid):
        """The place's loop: whose blood stands in it, how many ml.  Made when first asked for: a woman put in out of the
        world, by the prefill or by a load never passed on_enter."""
        pr = dev.setdefault("proc", {})
        rows = pr.get("loop")
        if not isinstance(rows, list) or len(rows) != len(dev["occ"]):
            rows = pr["loop"] = [None] * len(dev["occ"])
        if not isinstance(rows[slot], dict) or rows[slot].get("who") != nid:
            rows[slot] = {"who": nid, "ml": 0.0}
        return rows[slot]
    def pace(self, hive, dev):
        """0 halted, jammed, broken or dark; else its power factor times the dial the player left (1.0 the hive's)."""
        if not ECO.running(dev) or not dev_on(dev):
            return 0.0
        return ECO.power_factor(hive, dev) * f_(P.dial(dev, "pace"), 1.0)
    def strain(self, med, h):
        r = self.sp["med"]["strain"]
        v = f_(med.get("strain"))
        med["strain"] = max(v, min(r["cap"], v + r["in"] * h))           # (a sum is never rounded; never lowered either)
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        mirror(n, med_of(n), now)                     # (her blood, bone and the stamp med["mt"] on record from the start)
    def fresh(self, H, n, ah, now):
        """Her med; what the background did in an absence too short for catch_up (25 clock s or less) taken over first."""
        med = med_of(n)
        return settle(H, n, now, now - f_(ah.get("last"), now)) if fresher(H, n, med) else med
    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        med, b = self.fresh(H, n, ah, now), n.body
        h = dtc / GAME_HOUR
        pace = 0.0 if b.unconscious else self.pace(hive, dev)
        self.strain(med, pace * h)
        b.energy = min(b.energy, max(TIRED, b.energy + self.sp["med"]["body.energy"]["in"] * pace * h))
        if pace > 0:
            b.blood -= self.fill(self.loop(dev, slot, n.id), b.blood_loss, b.blood_max, dtc)
        drift(med, h, DRIFT)
        mirror(n, med, now)
        if pace <= 0:
            return []
        evs = [w for w in ("tally",) if self.word(H, n, ah, w, now)]
        if med["strain"] > 0.35 and self.word(H, n, ah, "stiff", now):
            evs.append("stiff")
        return evs
    def word(self, H, n, ah, key, now):
        """An event word, at most once in its clock seconds AND its real seconds (at 60x a clock minute is one second)."""
        clock, real = EVENT[key]
        rt, t = n.ahold_rt or {}, H.s.tick_n * 0.05
        if t - rt.get("ev_" + key, -1e9) < real or not every(ah, key, now, clock):
            return False
        rt["ev_" + key] = t                           # (n.ahold_rt: this hold's own notes, never saved)
        return True
    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        med = self.fresh(H, n, ah, now)
        self.give_back(H, hive, dev, slot, n.id, n)
        drift(med, dtc / GAME_HOUR, DRIFT)
        mirror(n, med, now)
        return []
    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        """Back after dtc clock s of work out of the world: her med and blood are the background's, her body is told now."""
        settle(H, n, now, dtc)
        b, h = n.body, dtc / GAME_HOUR
        tire = WAKING * (1 + 0.8 * self.exertion) - self.sp["med"]["body.energy"]["in"] * self.pace(hive, dev)
        b.energy = min(b.energy, max(TIRED, b.energy - tire * h))
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med, h, pace = sm_med(sm), dtc / GAME_HOUR, self.pace(hive, dev)
        self.strain(med, pace * h)
        bmax = max(1000.0, f_(med.get("bmax"), BMAX0))
        loss = blood_now(med, now - dtc) or 0.0
        out = self.fill(self.loop(dev, slot, nid), loss, bmax, dtc) if pace > 0 else 0.0
        blood_mark(med, max(0.0, loss + out / bmax - REGEN * h), now)     # (what left her, and what she made since)
        drift(med, h, DRIFT)
        stamp(med, now)
    def give_back(self, H, hive, dev, slot, nid, n):
        """Her blood back out of the loop: onto her body, or out of the world onto her blood clock."""
        row = self.loop(dev, slot, nid)
        ml, row["ml"] = f_(row["ml"]), 0.0
        if ml > 0 and n is not None:
            n.body.blood = min(n.body.blood_max, n.body.blood + ml)
        elif ml > 0:
            med, now = sm_med(H.s.npcs.index.get(nid) or {}), H.now()
            loss = blood_now(med, now)
            if loss is not None:
                blood_mark(med, max(0.0, loss - ml / max(1000.0, f_(med.get("bmax"), BMAX0))), now)
                stamp(med, now)
        return ml
    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        self.give_back(H, hive, dev, slot, nid, n)     # (both worlds: from here on she only waits to be moved)
    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.loop(dev, slot, None)                     # (the place forgets her; her hold record is gone already)
    def eco_units(self, hive, dev, res, occ):
        """The ledger's question: how many women's work goes into `res` now (this answer replaces the ledger's own)."""
        if not ECO.running(dev):
            return 0.0
        return f_(P.dial(dev, "pace"), 1.0) * sum(self.yield_of(o["ah"]) for o in occ if not o["failing"])
    def work(self, H, hive, dev, dtc, now):
        st = dev["st"]
        for o in ECO.occ_of(H, dev).get(dev["id"], ()):
            h = self.hours(H, dev, o, dtc, now)
            for res, put in (("salt", LOGI.put), ("anatomy", ECO.put)):     # (goods to the tray, the rest to the bank)
                put(hive, res, ECO.made(H, hive, dev, res, h, {dev["id"]: [o]}), dev)
        full = [self.loop(dev, i, w)["ml"] / LOOP_ML for i, w in enumerate(dev["occ"]) if w]
        st["loop"] = round(sum(full) / len(full), 2) if full else 0.0
        st["beat"] = round(clamp(self.pace(hive, dev)), 2) if full else 0.0
        return stepped(dev)                            # True: the browsers are told (the row's `st` steps)
```

## 2. Reference
### 2.1 Units and clocks
| thing | unit | where |
|---|---|---|
| `now`, `dtc`, `end_t`, every `_t` | clock seconds; `H.now()` = `H.s.clock.t` | |
| game hour `gh` / day | 50 / 1200 clock s; `h = dtc / GAME_HOUR`. Every rate in a row is a game hour's | `life/memory.py` |
| `dtc` of `tick`, `ease` | real seconds since the last x `clock.scale`: ~1 at 1x, 40+ at 40x, 200 at the fastest. **Closed forms in `tick` too** | `_update_held` :2558 |
| `dtc` of `work`, `bg` | the beat: 1 near, 20 far, 120 remote, up to a day caught up at once | `background.py` |
| real seconds | `H.s.tick_n * 0.05` (20 ticks a second) | |
| a chatty event | needs a clock floor AND a real one (at 60x a clock minute is one real second): `every(ah, key, now, gap)` (dev_cradle :294) for the clock, a stamp in `n.ahold_rt` for the real one. There is no shared helper: `word()` above | |
| session kinds | `cap_h` x 50; `"shift"` without `cap_h` = 400 clock s; `cap_vol` alone, `stay`, `hold` = **no clock** unless your `session_s` gives one | `row_session_s` :590 |
### 2.2 The order of calls (proven: `order.py`)
| situation | calls, in order |
|---|---|
| made (`Devices.make` :1703), regrown (`growth.py:923`: `st0` again) | `st0(dev)` (no `body`, no `g` yet) > `body_at(dev, i)` for every place, `n` None |
| put in the world (`_put` :2091) | refusals > `body_at(dev, slot, n)` > `session_s` > record, place, look, index written > `on_enter` > her mind > pushed now |
| put out of the world (`put_record` :2145), prefill, a load | `session_s` > pushed. **Never `on_enter`, never `body_at`** |
| ten times a real second | the vital floor, her body's own step, the pin to `ah["at"]` |
| once a REAL second (first at ~1.05 s) | `tick(dtc)` > body held to its marks > floor > `sm["med"] = dict(med)` > her mind gets the words `tick` returned |
| a beat (`Devices.work` :3114) | `work(dtc)` (True: pushed) > `bg(dtc)` for each occupant out of the world. `work` runs **before** `bg` |
| a vital past its soft mark | `ease(dtc)` instead of `tick`, each second until clear; the hive asked every 30 clock s |
| the second her session ends in | `session_done(n)` once > the hive asked > `tick`(the part before the end) > `ease`(the rest); from then on `ease`. *What `session_done` emptied that last `tick` fills again: `ease` must give back too* (proven) |
| end + 25 clock s and no move | `give_back` > `on_free("bound")` > set down at `stand` |
| every release (`_let_go` :2277) | `n.d["ahold"]` popped and `occ[slot] = None` > look cleared > `give_back(n)` (not on `death`) > `on_free(by, how)` > body held to its marks > pushed > her mind |
| transfer | the same with `how="transfer"`, then the whole put in the next device |
| back in the world after 25 clock s or less | straight to `tick` |
| after more | `catch_up(dtc = the time away, cut at end_t)` > `tick` |
| a far beat across her end | `bg(dtc)` cut at `end_t` > `session_done(n=None)` > the ask; at end + 25 `give_back(n=None)` > `on_free("bound", n=None)` |

`how` is one of: freed rescued power gone death escape transfer admin floor bound intake capture.
### 2.3 Every hook (`class Kind` :1275). `slot` an int, `n` her NPC or None out of the world, `sm` her index mirror, `ah` = `n.d["ahold"]`
| hook | returns | when, and what it is for |
|---|---|---|
| `st0(self, dev)` :1330 | dict | exactly the row's `st` keys. The stub inherits `{}`: write it first |
| `body_at(self, dev, slot, n=None)` :1318 | `([x, y, z], yaw)` | default: the place's own cell (`dev["sc"][slot]`), else the anchor, floor + 0.0625. **A seat is its surface** (loom +.625): see trap 14. Becomes `ah["at"]`, `dev["body"]`, `g.sc` |
| `on_enter(self, H, hive, dev, slot, n, ah, now)` :1335 | - | in the world only |
| `tick(self, H, hive, dev, slot, n, ah, dtc, now)` :1338 | event words (the row's `mind.events`) | the procedure |
| `ease(...)` same :1343 | words | stopped for her: floor, session over. Give back, drift |
| `catch_up(...)` same :1349 | - | after > 25 clock s away: her BODY is told what `bg` did to her med. Default copies `sm["med"]` |
| `bg(self, H, hive, dev, slot, nid, sm, dtc, now)` :1357 | - | out of the world, on `sm["med"]` alone, closed form. Cut at `end_t` for you (`_session_bg` :166). No record loads: `background.io(...)` if you must |
| `work(self, H, hive, dev, dtc, now)` :1362 | bool | the machine, once a beat whoever is in it: outputs, `st`. **Not cut at `end_t`**. Return `stepped(dev)` |
| `give_back(self, H, hive, dev, slot, nid, n)` :1446 | ml | everything of her body the device holds, back: onto `n.body`, or onto her blood clock (`n` None). Called twice by an override: keep nothing to give twice |
| `on_free(self, H, hive, dev, slot, nid, n, by, how)` :1367 | - | the place forgets her. Never writes to her body |
| `session_s(self, H, hive, dev, slot, med)` :1440 | clock s or None | default the row's. A volume cap converts here |
| `session_done(self, H, hive, dev, slot, nid, n, sm, now)` :1479 | - | once, either world. A goal kind marks its goal met |
| `exit_t(self, H, hive, dev, slot, n, sm)` :1474 | clock t or None | a goal session's projected end (the exposure horizon) |
| `emergency(self, H, hive, dev, slot)` :1453 | - | the override: every step's safe end at once; default `give_back` |
| `exposure(self, H, hive, dev, slot, n, sm)` :1433 | `{component: amount >= 0}` | what it will still do to her up to `P.horizon_s(H, hive, dev, slot, self, n, sm)` clock s: your `tick`'s arithmetic, integrated, within 10 % |
| `restart(self, H, hive, dev, by=None, push=True)` :1372, `unjam`, `service`, any chore `fn` | bool or goods | the hive's hand: first line `if not hive_hand(H, hive, by): return False` (:734: refuses the player and None); then `ECO.resume(dev, by, hive)` |
| `retune(self, H, hive, dev, by)` :1469 | bool | dials back to the hive's; inherited |
| `snap(self, H, dev, slot, n, ah)` :1420 | small dict | rides her `hold`: never k m sg sa ey at f s |
| `vals(self, H, hive, dev, slot, n, sm)` :1461, `vitals(self, H, dev, slot, n, sm)` :1416 | dict, same keys always | the panel's `fn:` sources; her card. `slot` may be None |
| `lamp` :1487, `find` :1465 | state word / rows, or None | None = the framework's |
| `controls` :1429 | `P.Controls(...)` | the panel section |

Not in the base class, found by name when you define them: `do_<verb>(self, H, hive, dev, slot, arg, by, conn)` (None, True, `P.Done` = done; False = nothing changed; a string = why not), `eco_units(self, hive, dev, res, occ)` (2.8), `eco_power(hive, dev, occ)` economy :1380, `eco_reach(hive, dev)` :2488, `amb(self, H, hive, dev, rec, now)` ambient :198, `safe_circuit`, `scale_session`, `pins` (panel); and three for her mind: `scores` (named by the row), `feel(self, H, n, ah, rt, cm, c, now, dt)` (fixed name), `body_text(self, n, now)` (named by the row). There is no `shown` hook: it is a function of dev_cradle (:266), older than `stepped`.
### 2.4 The record, the places, the tile
| key of `dev` (all plain JSON: it is the save) | what | who writes |
|---|---|---|
| `id` ("h1:dm0") `kind` `a` anchor cell `f` 0-3 `stand` `room` `deck` `hall` `var` `sc` `slots`, and the layout's own (`hub hang spire gut path walk shaft wheel peal gates wall tier` ...: :455-460) | from the layout | `make`, once |
| `occ` | a nid or None a place | **the framework alone.** A bare `occ[i] = None` leaves her look and your store behind |
| `st` | what the browser sees: the row's `st` keys and `on fault broken gr clue`; anything else stays in the record, unseen (proven) | you, in `work`/`tick`/levers; never `clue` (the panel's locks write it) |
| `proc` | your private state, any plain JSON | you |
| `p` dials, `locks`, `sab`, `ov` | panel and alarm | the framework; read a dial with `P.dial(dev, "pace")` |
| `on` `jam` `fault` `broken` `out` | switch, jam, wear, broken | `ECO.sabotage/resume/mend`, growth |
| `tray` `held_t` `shown` `looks` `body` `g` `sat` `mx` `res` | goods, since when, last pushed, looks, places, geometry, satisfaction, multiplier, reserved places | the framework |

* **Her hold** `n.d["ahold"]`: `dev kind slot hive by how t last at yaw m end_t ease ease_t sdone evt` + the will flags. `n.ahold_rt`: a runtime dict of this hold, never saved. **Out of the world** `H.s.npcs.index[nid]["taken"]`: `dev slot hive how stage t end_t sdone`; there is no `ah`.
* **Several places:** state per place in `dev["proc"]`, by slot, made when first asked for and tagged with her nid (`loop()` above). Test with two women, the second in slot 1: one-place tests hid every slot-index fault the verifiers found (wp13).
* **Fixtures** (`holds=False`, `slots=0`): no body, session or mind; `st0`, `work`, `restart`, `do_<verb>`, chores and makes only.
* **Moving holds:** `_pin` (:3053) puts her at `ah["at"]` every tick and only `_put`/`put_record` write it: *nothing on the server moves a held body.* Publish the phase in `st`; the client's `slotFrame` (`carried: true`) places her. `geometry` (:1780): `g.sc` = `dev["body"]` minus the anchor's floor centre, `g.ax` the model's origin, `g.var`, and a few kinds' own (`h c land R win sp seg chute len`).
* **The tile** (`tile(hive, dev)` :1828): `{"type": "hdev", "kind": "demo", "dev": "h1:dm0", "v": 3, "f": 0, "occ": ["w", null], "pw": 1.0, "st": {"beat": 1.0, "loop": 0.09}, "cfg": {}}`; `pw` is the deck's bank, 0 while `dev["on"]` is off. `state()` adds `lk` (looks) and `g`; `TILE_V2` is False (:466), so tiles do not carry them yet.
* **Pushing:** `stepped(dev)` (:513) is True when a number moved by its row step or anything else changed at all (a list too). `H.devices.touch(dev)` pushes within 1.2 real s (`PUSH_MIN`), `now=True` at once.
* **Saves:** a tuple comes back a list, an int key a string. Read every key with a default: older records and the panel's `_restore` (:4255) replace the dicts, so **never keep a reference to `dev["proc"]` across calls**.
### 2.5 The row (`FIELDS` :1030, checked by `_K` :1104). A live holding kind gives them all; `*` = a stub must too
| field | value (default) | read by |
|---|---|---|
| `key* name* label noun* describe* alien` | strings; `alien` (name, translation), required live | panel, lore, mind text (`noun` with its article: "the pulse bench") |
| `gen* tier* module* block*` | (2,), A/B/C, `dev_<letters>` (no digits), id = 471 + place in `kspec.KINDS` | the stub's |
| `hooks` ((,)) | names of methods that exist (levers, `makes._how`) | registry R-2 |
| `deck* hall* slots* holds* capacity* pose*` | pose: one name or one a place (then exactly `slots` of them) | allocator, client; where it really stands is the layout's tables (`hive2/`) |
| `crowned` `care` `passage` `recovery` | F F F None; recovery `{treats, prio 1-3, rates}` | floor, allocator, ledger. Recovery kinds are never eased or let out |
| `free_label` `free_s` | "Unfasten her"; 2.0 (0-60) | the label is the verb's. **`free_s` must be there and nothing reads it**: the free is at once, after a confirm. A timed one is your own `Verb("free", "release", on="slot", hold=...)` (panel :1345, :1370) |
| `med_drift` (F) | True: **you** drift every med field you do not move; False: the beat drifts her even while held | `beat2` |
| `draw idle` (0-1 pu) `needs_power` (T) `shed` (3; 1-5, None never) | power while used / unused | ledger |
| `makes eats stores` | `{res: units a game hour a worker}`; `makes` may hold `"_how": hook`; `eats` plain numbers | 2.8 |
| `heat mult tray` | heat a game hour; factor names (`MULT` :70); `{res: whole cap}` | ledger, `logistics` |
| `st*` | `{key: least change worth a push, 0 any}` | `stepped`, tile, rules |
| `session` | `{"kind": session shift stay pass appointment hold transit, cap_h, min_h, cap_vol}` | `session_s`, allocator |
| `exit` | `[(rule, (kind, ... or "@wants", ...), "why")]`, first true wins | the Cantor |
| `entry` `fit` `stops` | rule or None; `{"apt": ((path, weight), ...), "hist": (words)}`; rules | **the allocator alone**: your `tick` and `bg` must stop by themselves |
| `med` | `{med field, "body.x" or "ah.x": {"in": a game hour, "cap": x}}` | allocator, docs, U2/U3. Every field you move, and no other; `in` 0 + `cap` = moved by events |
| `body` | `fed` T, `warmth` 0-3, `exertion` 0-1, `temp_band`, `stasis` F, `conscious_floor` 0.0, `posture`, `touches ((part, kind, 0-1), ...)` | the framework's body step; touches every 3-7 clock s |
| `chores` | `job caste when w fn` + `dur unseen_h needs claim ttl boost score` | the castes; repair, regrow, service come by themselves (:1545) |
| `verbs effects` | **exactly the compiled table's**: with `free` "release", `dial` "care" if you have a dial, `override`/`ov_open`/`ov_push`, and every `hive_verbs` entry as "hive" | registry R-3 |
| `harsh` | `{"on": "up"}` | only `_act_kept` (:3273), reached only by v1 tables: no protection for yours |
| `mind social amb doctrine distressing` | see the mind and economy sections | |
| `live*` | F | True: hives build it (`hive_gen2.py:78`, `manager.py:746`, `:2154`). False: its place is an empty bay, listed in the plan's `reserved` (`hive_gen2.py:194`) |
| `v2` | only for gen (1, 2) kinds | - |

* **Finding it:** `kindspec._load` (:1182) imports `kspec/<key>.py` for each key of `kspec.KINDS` (in `kspec/__init__.py`: 47 keys; there is no `kindspec.KINDS`), checks it, and derives `CROWNED` (:1269), `WILL_READS`, `BLOCK_ORDER`. `KS.spec(k)` (:1212, KeyError if unknown), `KS.live(k)` (:1220), `KS.field(k, name, gen)` (:1230). `devices.load_kinds` (:3415) then imports `dev_*.py`; **one that fails to import is only reported, and a new kind is then not registered at all**: its device is still built, with an empty `st` and one place, and every put answers "it holds nobody" (proven). Only the 14 old kinds fall back to their bones.
* **Class = row:** `@from_spec` copies label, noun, describe, pose, slots, free_*, draw, holds, capacity, recovery, verbs, needs_power, med_drift, passage, harsh and the body's touches, warmth, exertion, fed, stasis, conscious_floor onto the class (`dev_basic.py:19-36`). Never set them by hand; read numbers from `self.sp`.
* **Will:** `KS.will(ah, "fidget", bg)` (:1481): the flag 0-1 from her hold, `bg` when `ah` is None.
* **`tools/dump_kindspec.py --out <path>`** writes all rows as JSON; a path inside any git tree is refused (exit 2).

**Rules** (`check_rule` :553): None = always; a list of `[path, op, value]` = all of them; `{"any": [rule, ...]}`. Ops `< <= > >= == != in, not in, is`. **The paths are a fixed list** (`PATHS` :152, `PREFIXES` :153); any other is a ValueError at load:
`med.` plasma bone hush strain hoarse voice mark tone hb plt titre band draw_h calls memgap marrow `dose.`(n bar h) `mob.`(n bar days) `grade.`(build stamina voice nerve mind) | `body.` blood_loss consciousness hr sys_bp spo2 temp energy hunger thirst nausea pain sedation dehyd starve hygiene bone stamina unconscious bleeding head_pain fracture | `dev.` on jam fault broken slots deck wear up out p_low occ free sab svc_h mask, and `dev.st.<a key your row publishes>` `dev.proc.*` `dev.p.*` `dev.tray.*` | `hive.` alarm power lumen doctrine size gen reach faces money pw band walls `line.*` `stock.*` | `taken.` and `idx.` read voice stage how hive mark (*not* `end_t`) | `ah.*` `mind.*` `notes.*` `ledger.*` `held_h` `now` `roll`.

| rule on | new | stopped | resumed | jammed |
|---|---|---|---|---|
| `["dev.st.on", "is", False]` | **True** | True | False | **True** |
| `["dev.st.on", "==", False]` | False | True | False | False |
| `["dev.proc.stopped", "is", True]` | False | True | False | False |
| `["dev.jam", "is", True]` | False | False | False | True |

**When the thing is not there** (proven for these families with every operator: `missing.py`; `LESSONS.md` 42, "a rule on a path that is not there yet is False", is not true of the bold cell or of the second row):

| missing | `is False`, `!=`, `not in` | every other operator |
|---|---|---|
| `dev.st.*` `dev.proc.*` `dev.p.*` | **True** | False |
| `med.*` `ah.*` `notes.*` `dev.tray.*` | read as the default: 0 (`bone` 1, `tone` .8, hours since something 1e9) | the same: `["ah.t", "==", 0.0]` and `["ah.falter", "<", 0.5]` are True for every woman out of the world |
| `body.*` `mind.*`, she is out of the world | False | False |

The allocator's `dev` is only `id kind deck hall slots free on jam fault broken` (cantor :920), no `st`, `proc` or `tray`. So write `exit` on `med.*` and tell the Cantor of an event with `cantor.note(hive, nid, key, n)`; write `entry` as designed (its `body.*`/`mind.*` clauses keep a far hive from staffing you until WP-30 waives them there: `LESSONS.md` fact 3). An exit to a kind that does not exist passes `_K` and fails at `_load`.
### 2.6 `med`: her lasting record (`MED_DEFAULTS` :103). `n.d["med"]` in the world, `sm["med"]` out of it
| field | range, meaning | drift outside a game DAY |
|---|---|---|
| `plasma` `hb` `plt` | 0-1 deficits, 0 = whole | plasma -.25; the others WP-28 |
| `strain` `hoarse` `hush` | 0-1 | -.2, -.2, -.15 |
| `bone` | 1 whole, never under .6 (`BONE_FLOOR`) | +.05 |
| `tone` | .8 usual, 0-1 | WP-28 |
| `titre dose mob grade calls band draw_t` | the procedures' own notes | WP-28 |
| `voice` `memgap` `mark` | the Echo's, the Memory Loom's, the Maw band's: leave them | - |
| `bl bl_t bmax mt` | her blood clock and stamp: only through `blood_mark`, `blood_now`, `stamp`, `mirror` | - |

A taken woman's record holds only `plasma bone hush strain hoarse mark memgap` until someone writes more (proven): read all with a default (`f_(med.get("tone"), .8)`). You write the fields your row's `med` names, `mirror` writes the clock, nobody writes another kind's. No field is ever rounded.
### 2.7 Helpers you may import
| from | |
|---|---|
| `.devices` | `register`, `Kind`, `stepped`, `hive_hand`, `touchable(part)` :809 (head neck abdomen back, upper arms, forearms, hands, thighs, shins, feet; never chest pelvis buttocks), `ache(b, part, level, add=False)` :832 (pain to at least `level`; False and nothing done on another part), `sense(b, part, kind, intensity)` :845, `body_part`, `body_parts(b)`, `private`, `set_private`, `gen_of` |
| `.dev_cradle` | `f_(v, d)`, `med_of(n)`, `sm_med(sm)`, `dev_on(dev)`, `drift(med, hours, rates)` (rates a DAY), `blood_now(med, now)`, `blood_mark(med, loss, now, bmax)`, `stamp`, `mirror(n, med, now)`, `settle(H, n, now, away)` (the background's med and blood onto her), `fresher(H, n, med)`, `since(dev, slot, nid, now)`, `unseen(H, dev)`, `every`, `fx(H, msg, pos)`, `sedate`, `unsedate`; `REGEN` .02 of her blood a gh, `STOP_LOSS` .32, `BMAX0` 4000 ml |
| `.economy` | 2.8 |
| `H.devices` | `put(n, dev_id, slot, by, how, end_t=None)` and `put_record(nid, ...)` give None or the refusal word; `transfer`, `release(n, why, by)`, `release_record(nid, why, by)`, `lower_end` (D.lower_end :674: `end_t` only ever goes down), `new_session` |
### 2.8 Who books what (proven: `who_makes.py`, one game hour, two women, `work()` empty)
| in the row | booked by | if you do the other thing |
|---|---|---|
| stocks (`salt haem gel serum food ...`) | **your `work()`**: `LOGI.put(hive, res, ECO.made(H, hive, dev, res, h, occ), dev)` (goods to the tray up to its cap, the rest spilled; fluids to the bank) | nothing is ever made: settle alone 0.0000 |
| knowledge `reflex anatomy mimic reckon gel_q designs_p` | **your `work()`**: `ECO.put(hive, key, x)` | the same |
| `hands home lexicon` | `ECO.learn(hive, key, x, sub=<skill or town>)` | `ECO.put` answers 0.0 and drops it |
| `census grade ledger seen known known_places lures voices` | their own code | `ECO.put` drops it |
| stored lines `sap pneuma charge brine`, `water` | the settle | counts twice |
| instant lines `torque rhythm flow temper nerve calm heat`, power | the settle | `ECO.put` answers 0.5 and banks a stray stock nobody reads |
| all of `eats` | the settle (short: your rate falls through `ECO.rate`) | counts twice |

`ECO.made` = row rate x working units x `ECO.rate` (satisfaction x power x multiplier, 0-1.4) x h. Working units are the women not failing, or your `eco_units(hive, dev, res, occ)`, which **replaces** them and is asked even while the machine is stopped, with exceptions swallowed: begin it with `if not ECO.running(dev): return 0.0`. `ECO.running(dev)` :587, `ECO.power_factor(hive, dev)` :1133 (1 at a full bank, 0 on a shed deck for `shed` <= 2), `ECO.level(hive, line, dev)` :2858, `ECO.draw(hive, res, amount)` :1006 for a verb's or an event's own cost.
### 2.9 What the framework does to whatever you write
* **Who:** every put asks `target_ok(sex, age, alive)` (`__init__.py:76`: an adult woman, 18 or over): 17.9 years or a man gives `"not an adult woman"` from `put` and `put_record` alike, and `_update_held` lets anyone under age out at once (proven: within .2 s). Never write `occ` or `ahold` yourself: that is the only way round it. (`hollow.takeable`, one more condition, is on its way in: section 6.)
* **The guard** (`run_hook` :1127, `hold_marks` :1001) runs round every hook with her body in hand and puts back what went too far, counted in `D.GUARDED[(kind, hook, what)]` and said once. *`on_enter tick ease catch_up`:* no vital past its hard mark (or past where it was), never a wound, break, burn, infection, poison, harmed organ or death. A `tick` that empties her is stopped only at 40 % loss: **your own caps are yours**. *Every release (`give_back`, `on_free`), `session_done` and the player's verbs:* not one vital, and no part's pain, higher than before; no sedation or lowered consciousness either. After-effects belong in `ease` or `med`, never in `on_free`.
* **The vital floor** (`FLOOR` :104, `_floor` :2790): blood loss, thirst, hunger, air, cold, heat as clear/soft/hard/lethal; blood .33/.36/.40/.50. Soft: `ah["ease"]` = the vital, `ease` runs, the hive is asked to move her. Hard: out to a recovery kind. **It pops `ah["ease"]` the moment all is clear, whoever set it**: keep a flag of your own for your own stops.
* **The session clock:** `end_t` stands in `ah` and in `taken`; the sooner one counts; only `lower_end` moves it, and only down. Pausing or easing never lengthens a session.
* **The monitor** round a player's verb (`panel._measure` :4142, `_breaches` :4180): someone put in, `dev["on"]` turned on, a truth in `procedure` that was false, a dial turned the harsh way, a later `end_t`, any `exposure` component up, her body worse. Any of them: the act is undone, answered "Nothing happens.", counted in `P.MONOTONE`. **What is in neither `procedure` nor `exposure` is not watched** (proven: a care verb raised `st.beat`, `harsh: "up"`, and it stood).
* **Looks, crown, set-down:** her look is cached on the place at the put and cleared at every release; the crown of a `crowned` kind goes on in `put` and off in `release`; she is set down at `dev["stand"]`. Nothing for you to do.
* **A creative or invisible player** (`player_hidden`, `__init__.py:66`) raises no alarm and leaves no record: test your alarms in survival.
* **Lets-out by the framework:** a power failure, a broken anchor, the floor, the bound, an admin, a load that finds her place gone. All pass through `give_back` and `on_free`.
### 2.10 A stand-in hive with your machine and a held person (proven on today's stubs and on a live kind: `ten_lines.py <key>`)
```python
import sys; W = "<your worktree>"; sys.path[:0] = [W, W + "/tests"]
import hollowstand as HS
from sentient.hollow import devices as D; D.load_kinds()
H = HS.stand_h(); hive = HS.v2_hive(H, kinds=())             # clock 5000 at 1x, nobody near; a v2 hive with its ledger, no device
spec = {"id": "x0", "kind": KEY, "a": [20, 0, 20], "f": 0, "stand": [20, 0, 18], "room": "hub", "deck": 1, "hall": "hub"}      # + sc, var ...
dev = H.devices.make(hive, spec, lambda x, y, z: (x, y, z), 0); hive["devices"][dev["id"]] = dev; H.devices.index_hive(hive)
n = HS.woman(H, "w0", seed=1, age=30.0); H.s.npcs.active["w0"] = n               # without the second half she is out of the world
print(H.devices.put(n, dev["id"]))                                              # None, or why not
for _ in range(24):                                                             # 1.2 real seconds: the first tick comes after 1.0
    H.s.tick_n += 1; H.s.clock.t += .05; H.devices.update_held(n, .05, .05 / 50, H.now())
H.devices.work(hive, 1.2, H.now()); H.devices.release(n, "freed", by="p")
```

`HS.hold_out(H, hive, dev, n)` puts her in out of the world. `demo/server/mount.py` adds `ticks`, `leave`, `come`, `halted()` (a do-nothing twin: what differs is your procedure) and `press(H, dev, verb, tab, slot, arg)` (the real panel door; tabs held, machine, hive, tamper). The runner's `ctx.bed()` does all of this better: use it for `tests/kinds/<key>.py` (`runs/wp31r/interface.md`).

Its traps: `HS.device` leaves out `proc p locks sab looks g` (use `make`, as above). `HS.run` moves `tick_n` by 1 a step, so real-time floors hardly pass: count 20 ticks a real second yourself. One `clock.scale` a scene: a change re-weighs the real time already gathered. She makes 2 % of her blood an hour, which hides 40 ml: start 10 % down. `hold_in` writes records without a put (no `on_enter`, no `end_t`). To stretch a session set `end_t` in `ah` **and** in `taken`. A new stand-in's haem is over its cap, so a put spills: lower `hive["eco"]["stock"]["haem"]` first.

## 3. What the tests enforce
Runner = `PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_kind.py --kind <key> [--only U2,U8]` (`fp/wp31r`; half its checks stand at 09e9906: U1 U2 U3 U8 U9 G1 G4 G5 OWN; seconds; a failed run comes back with the `FUZZ_SEED` it prints). Registry = `... tests/test_hollow_registry.py` (all kinds at once).

| rule | number | enforced by |
|---|---|---|
| your class registered over the bones; `st0` = the row's `st` keys; JSON | | runner U1; registry `todays_values` :479 |
| in one game hour only the fields of the row's `med` move, each at its `in` | 10 % or .005 | runner U2 |
| the weakest woman lives two game days at scale 20: caps hold, no part hurt, `GUARDED` empty, no error | +.005 | runner U3 |
| `bg` + `work`: one 1200 s step = 1200 one-second steps | .01 | runner U8 |
| no record read or written before a session's end; then | 1 read, 1 write | runner U9 |
| touches known and never intimate; 17.9 years, a girl, a man refused by both doors; clothes untouched | | runner G1 G4 G5 |
| makes and eats at the row's rates x `ECO.rate`; a will flag costs what `mind.reads` says ("the count x (1 - 0.35 fidget)") | 2 %, 5 % | runner U-E, U-W (to come) |
| every event word heard, every fx sent, offers in every state, `snap`/`vals`/`vitals` keys steady, chores open and shut, every mood reached | | runner U4-U7, U-C, U-M (to come) |
| your own scenarios | at least one | runner OWN; a live kind with none fails |
| the row's `verbs` and `effects` = the compiled table's; class = row; levers and `makes._how` exist; unique block label and id | | registry `rows_validate` :159, `todays_values`, `block_pin` :182 |
| every will flag has a reader: `"Class.method"`, whose source holds the text `ah.get("<flag>"` (the docstring counts: do that when you use `KS.will`) | | registry :587-592 |
| the row's words | see trap 20 | registry `strings` :1284; `tests/test_hollow_words.py` (every string and comment) |
| no player's verb makes anything worse, in any state | 0 | `tests/test_hollow_controls_fuzz.py --kinds <key>` (this one is `--kinds`) |
| all ways out give back; nothing worse after a release | | `tests/test_hollow_safety.py --unit`, `test_hollow_panel.py --unit` |

Known red at 4bf2378 without any change of yours: the registry suite has **12 failures** (it still expects 14 rows; one of them is the word scan refusing "Carousel"). Save its output before you start and compare: only new lines are yours. The fuzz and minds suites' own reds: `LESSONS.md` 43.

## 4. Traps
| # | you see | because | do |
|---|---|---|---|
| 1 | the hive never gets a unit of what your row makes | the settle books lines, water and `eats` only | `work()` puts stocks and knowledge (2.8) |
| 2 | a chore stands open on every new machine | `is False` (and `!=`, `not in`) is true of a missing key; no stub has `on` in its `st` | `["dev.proc.stopped", "is", True]` |
| 3 | KeyError for women who were there at a load, or put in far away | `on_enter` never ran for them | state per place made on first use (`loop()`) |
| 4 | `give_back` finds nobody: `occ[slot]` is None, `n.d["ahold"]` gone | they are cleared first | use `slot`, `nid`, `n`; your store is in `proc` |
| 5 | near and far drift apart; U8 red | a sum rounded to 4 places (.0900 for .0840 over 150 steps), a "per call" count, a random roll a call | closed forms, no rounding of sums (round only what goes into `st`), whole things as events |
| 6 | what happened to her in the last seconds away is gone | within 25 clock s there is no `catch_up`, and the first `tick` writes her old `med` over the mirror (loom, organ, dynamo, memory, echo have it: .0261 became .0032) | `fresh()` above: `settle` when `fresher` |
| 7 | 200 clock s in one tick and she is far past the cap | `dtc` grows with the clock | `min(cap, v + rate * h)`, never an `if` a tick |
| 8 | she chatters without end at 60x | a clock floor alone | both floors: `word()` |
| 9 | your own pause ends by itself | the floor pops `ah["ease"]` | your own key in `proc` |
| 10 | goods from a woman whose session is over | out of the world only `bg` is cut at `end_t`; `ECO.made` still counts her until she is set down | hand it your own hours: `hours()` in the file |
| 11 | a stopped machine still makes | `eco_units` is asked first and believed; what it raises is swallowed and it makes by the default | begin with `ECO.running(dev)`, and test it by a call of your own |
| 12 | a care verb of yours "raised" something and it stood, or was undone | `harsh` is not read for you; only `procedure`, `exposure`, dials, the clock and her body are | name every truth that means "it acts on her" in `procedure` |
| 13 | the label is "Unfasten her" whatever the row says | `@from_spec` above `@register` | `@register` outermost |
| 14 | she stands inside the seat | `body_at`'s default is the floor | the seat's surface (a stool block is .625 high: .63; the loom's .625, the memory loom's chair .5); one number with the client's `seats` and the pose (`06_look.md` 2.6) |
| 15 | everything works, nothing happens | an exception in a hook is reported and counted, no more | `errors.counts() == {}` in every scene of yours |
| 16 | after an undone act your code writes into nowhere | `_restore` swapped the dicts | no cached `dev["proc"]` |
| 17 | U2 shows a second drift, or none at all | `med_drift` True: you owe `drift(med, h, DRIFT)` in `tick`, `ease` and `bg`; False: the beat does it | choose one and test a halted twin |
| 18 | the machine works on past the row's `stops` | only the allocator reads them | stop yourself |
| 19 | a session that never ends | `cap_vol`, `stay` and `hold` have no clock | `session_s` returns clock seconds |
| 20 | the registry refuses harmless words | it looks for letters inside words: "c**arous**el", "c**lust**er", "sc**rape**r", "d**rape**s", "t**rape**ze", "b**egg**ing", "**caul**ked" | other words until it is fixed |
| 21 | a touch in the row is never felt | an intimate or unknown part is dropped without a word; the row check lets it pass | only `touchable` parts; G1 finds it |
| 22 | she fidgets while unconscious | the flags stand still when she is out cold | `if n.body.unconscious` before you read one |
| 23 | a drained hive, or a released woman still short of blood | out of the world `give_back` can only reach her blood clock, and `release_record` (:2440) never carries it to her body (framework fault, routed) | give back as shown; do not work round it |
| 24 | your `on_free` hurt or drowsed her and nothing came of it | put back, counted in `GUARDED` | see 2.9 |
| 25 | the second woman gets the first one's numbers | a slot index lost | test two women, slot 1 filled first |
| 26 | the exposure on the panel is a lie | it says "a day", or forgets the cap, the dial, the power | the same arithmetic as `tick`, up to `horizon_s`; compare it with what happened |
| 27 | an event of yours does nothing: no mood, no memory | a literal `%` in its memory text; the text is %-formatted and the error only reported (proven) | write `%%`; `%(noun)s`, `%(town)s`, `%(kin)s` are filled in |
| 28 | your model stands still from the start and moves only after a stop and a restart | the tile has no `st.on` until the first stop writes False and `restart` True (proven, `st_on.py`); `st.on ? ... : 0` in the client section's skeleton reads "missing" as off | in the browser `st.on !== false`, as the old models do (`devices.js:382`); or declare `on` in the row's `st` and return it from `st0` |

## 5. Before the final gate
- [ ] The stub's identity untouched; `live=True`; `KS._K(**ROW)` passes; row `verbs`/`effects` = the compiled table's.
- [ ] `st0` = the row's `st` keys; `body_at` = the seat's surface; every place its own cell.
- [ ] `@register` above `@from_spec`; the module imports in a clean interpreter.
- [ ] Every stock and knowledge of `makes` is put by `work()`, once; no line, water or `eats` is.
- [ ] `work()` counts nobody past her `end_t` (`hours()`); `eco_units` answers 0 when stopped and leaves out the failing and, for a line or an `eats` (the settle asks it alone), `ah.get("ease")` and `ah.get("sdone")` too.
- [ ] `med` names every field that moves and no other; caps hold at 200 clock s a tick.
- [ ] `tick`, `catch_up` and `bg` share one set of formulas; no rounded sums, no dice a call.
- [ ] `fresher`/`settle` before the first tick's work; `mirror` or `stamp` after it.
- [ ] Per-place state survives a put out of the world, a load, a regrowth (`st0` again).
- [ ] `give_back` empties the store and is safe to call twice; `ease` and `session_done` call it.
- [ ] `on_free` only forgets. Every way out of 2.2 tried in both worlds, two women, second place first.
- [ ] A stop, a jam and a break each leave it doing nothing to her; `restart` refuses the player and None.
- [ ] No chore open on a new machine; each chore's `fn` returns True only when it did it.
- [ ] Event words: clock floor and real floor, heard at 60x.
- [ ] `exposure` within 10 % of what a session does; `procedure` names every truth that acts on her.
- [ ] Saved and loaded through `json`: the same device.
- [ ] A far day in one step = 1200 steps; a twin that does nothing shows no difference but yours.
- [ ] `errors.counts()`, `D.GUARDED`, `D.REFUSED`, `P.MONOTONE` empty at the end of every scene.
- [ ] 17.9 years and a man refused; touches never intimate; poses neutral; nobody undressed, nobody marked for good.
- [ ] Runner green with a printed seed and two others; fuzz `--kinds <key>`; registry: no line that is not in your baseline.
- [ ] No other kind's file, no shared file touched.

## 6. What is still moving (read the named file again before your gate)
* **The runner** (`fp/wp31r`): U4-U7, U-E, U-W, U-C, U-M, `--world`: `runs/wp31r/interface.md`.
* **The registry suite**: its counts for 47 rows are being corrected; the word scan (trap 20) and the literal `ah.get(` are routed.
* **`takeable`** (`fp/nopreg`) at every taking beside `target_ok`: nothing for a kind to do, one more refusal word to expect.
* **The guard** (`fp/wp21a`): a release and a player's verb may also not leave hunger, thirst or nausea higher, energy or stamina lower.
* **Session ends out of the world** (`fp/integ`) will fall at their clock time at every tier; `end_t` must be a clock time in `taken`; a kind that leaves her to the beat's drift must not declare `med_drift`.
* **The v2 beat** (`fp/wp30`): on the preview `manager._hive_beat` (:1534) still runs v1's beat for every hive, so neither the settle nor the v2 allocator runs in a real session yet: prove numbers on the stand-in.
* **Med fields** `hb plt tone titre dose mob`, their drift in and out of a cradle, and the draw budget: WP-28, `runs/wp28/interface.md` (its branch: `LESSONS.md`, branch names).
* **Chores** (`fp/wp23`): `runs/wp23/interface.md`; a chore's `fn` may return goods not yet stored; `do` spends the `needs`.
* **`ECO.resume`** writes `st["on"] = True` where the row has none, `eco_units` hides exceptions, seats and service points: `kits` and `kitc`, `LESSONS.md`.
