# Map: how the Hollow is tested, toured and documented

For the designers and implementers of the factory expansion (30+ new device kinds, a multi-level underground factory).
Repository read: `/home/user/sentient_npc_worldsim_xxx_medacurt`, branch `claude/bold-tesla-5qkxg2` at `6405742` (read
only; every run below was made in a copy under `/tmp/claude-0/s/700943689241/scratchpad/factory/run/repo`, and
`git status` in the real repo stayed clean).

All file:line references are to that commit. "Measured" times are from this machine (4 cores, idle, Python 3.13.18,
Node 22.23.5, Playwright 1.63.0 with Chromium 1243 under `/opt/pw-browsers`, `NODE_PATH=/usr/local/lib/node_modules_global`).

Contents

0. The ten things to know first
1. Inventory: suites, tools, docs, run times
2. Harness conventions every Hollow suite shares
3. Stand-in hives (the fast, unit-level pattern) - how a captive is put in a device, how physiology / outputs / panels are asserted
4. Live worlds with hives (the integration pattern)
5. The browser code in Node (and the Playwright parts)
6. Walkability proofs (test_hive_gen.py, walkcheck.py, nav.py)
7. Pictures: the screenshot tour and the galleries (headless Chromium, software GL)
8. The docs: where a device kind is written down, section by section
9. THE TESTING AND DOCS CONTRACT FOR A NEW KIND (checklist + worked example)
10. Pitfalls (consolidated) - what a multi-level, 45-kind factory will break
11. Flaky spots and how to keep a check robust
12. Appendix: signatures and message shapes quoted from the code

---------------------------------------------------------------------------------------------------------------------

## 0. The ten things to know first

1. **Every suite is a plain script, not pytest.** `python tests/<name>.py [seed] [--flags]`; each check prints
   `ok   <what>` or `FAIL <what>` and the script exits 1 if anything failed (`tests/test_hive_gen.py` collects failures in a
   `Counter` and prints one line per kind of failure with an example). Run from the repo root with
   `PYTHONDONTWRITEBYTECODE=1` (only `tests/test_hollow_work_devices.py:28` sets `sys.dont_write_bytecode` itself).
2. **Three layers of test, use the cheapest that proves the point.** (a) stand-in hives - a fake `HollowManager` (`H`),
   a hive dict and a device dict, a *real* NPC from `make_npc`, the kind's hooks called directly: milliseconds;
   (b) a real 2048 world with `{"world": {"hollow": "always"}}`, ticked by hand with `s._tick(0.05)`: 10-12 s to make
   the world and found the hives, then seconds per check; (c) the browser's own ES modules run in Node with stand-ins
   (sub-second), and headless Chromium with SwiftShader for shaders and pictures.
3. **Time:** `s._tick(0.05)` = 1/20 real second; the clock runs `clock.scale` clock seconds per real second; **50 clock
   seconds = 1 game hour, 1200 = 1 game day** (`sentient/life/memory.py` `GAME_HOUR`/`GAME_DAY`). Device rates are per
   game hour and must be closed-form (a 1200 s step == 1200 one-second steps: `test_hollow_body_devices.py:606-646`).
4. **A new kind is registered in four registries that tests compare against each other:** the block
   `sentient/world/blocks.py:823-838` (`HOLLOW_DEVICE_DEFS`), the server kind (`@register` in `dev_basic.py` + full kind in
   `sentient/hollow/dev_<kind>.py`, auto-imported by `devices.load_kinds`, `devices.py:1222-1237`), the browser kind
   (`KIND.<kind>` in `web/js/hollow/devices.js`, `DEVICE_KINDS = Object.keys(KIND)` at :1577) and the blueprint
   (`sentient/hollow/hive_gen.py`). `test_hollow_devices.py:534` fails if a registry `hdev_*` block has no browser kind;
   `test_hive_gen.py:295-296` fails if **any** `B.HOLLOW_DEVICE` kind is missing from **any** of the 30 test hives.
5. **The content boundaries are enforced in a few exact places** (section 9.4 lists them with the tests that guard each):
   `hollow.target_ok` (`sentient/hollow/__init__.py:62-67`, `ADULT = 18.0` at :14) at every device entry
   (`devices.py:437-453` `_refuse`); `units.strip_items` (`units.py:147`) takes items, never the outfit; device touches
   on intimate parts are dropped (`devices.py:46-51`, `:879-883`; intimate = `chest`, `pelvis`, `buttocks` in
   `life/body.py:27-42`); the player's panel: `devices.py:1162-1168` passes **any** action string except `free` straight
   to `Kind.act` - **there is no framework allow-list**, each kind's `act()` is the only gate (frame accepts only `halt`,
   `dev_frame.py:411-413`; dynamo accepts `jam`, and `unjam` only for a hive unit, `dev_dynamo.py:162-167`, `:204-212`);
   "no device kills" is each kind's own arithmetic (frame stops at blood loss 0.32, cocoon's bone floor 0.6) - the
   framework calls `npcs._death` on a body's death event (`devices.py:957-960`).
6. **The browser-side Node harnesses copy only `web/js/*.js` and `web/js/hollow/*.js`** (no deeper folders) and rewrite
   only the exact text `from 'three'` (single quotes); `test_hollow_people.py:50-66` also renames to `.mjs` and rewrites
   relative imports only for module names matching `[a-z_]+`. New browser modules must live in `web/js/hollow/`, be
   named `[a-z_]+.js` and import three as `from 'three'` - or every harness must be changed.
7. **Walkability is proven three ways** on every doctrine x size: nav.py's own move rules re-implemented as a BFS
   (`test_hive_gen.py:110-171`), `tests/walkcheck.py` (4-neighbour, stairs, drops), and real `nav.PathSearch` runs from
   the gate (`:533-550`). Several of these checks hard-code today's two floors (`y in (1, -14)`, `:477`), the 60x60 core
   (`:570-571`), the box `BOX = (-10, 69)` (`:53`), the light box (`:518`) and "exactly two spawn y levels" (`:324`) -
   section 10 lists every one: a multi-level factory must generalise them, not delete them.
8. **Pictures:** `tools/hollow_devices_gallery.mjs` (3 s for two kinds: every device occupied/empty, day/night, close,
   30 m, power failing - no game server), `tools/hollow_people_gallery.mjs` (9 s for the `holds` sheet: every device
   pose from three sides), `tools/hollow_tour.mjs` (a live hive in the real game: 101 s for 8 shots with `--fps 6`).
   All use Chromium with `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist`.
   Two of them default their output **into the repo** (`.hollow_tour`, `.hollow_shots`): always pass `--data/--out`.
9. **Docs are a contract, not prose.** `docs/hollow.md` is "the contract between the server and the browser. Field names
   here are exact" (:13-14). A device kind appears in ~11 places in `docs/hollow.md`, 3 in `docs/client.md`, plus its
   suites' rows in `docs/testing.md` (section 8). One suite holds a hand copy of the docs' vocabulary: `DOC_MODES` in
   `test_hollow_captive_mind.py:55-57` must equal the `hold.m` list at `docs/hollow.md:133-135` (copied, not parsed).
10. **Known flaky checks at HEAD** (section 11): `test_hollow_people.py:500` ("a punishing crown brightens...") fails at
    random (2 of 4 runs here: the crown glow's random phase, `web/js/person.js:797`); `test_hollow_aliens.py 4242`
    ("struck, it fights back") once; `test_creative.py` (no set-down spot after a reload) and `test_npc_states.py`
    are flaky on the pre-Hollow base too.

---------------------------------------------------------------------------------------------------------------------

## 1. Inventory: suites, tools, docs, run times

### 1.1 The Hollow test suites

| suite | lines | layer | documented | measured here | flags | what a new kind must touch in it |
|---|---|---|---|---|---|---|
| `tests/test_hollow_devices.py` | 631 | Node: `devices.js` + `devpanel.js` | ~1 s | **0.5 s**, 51 ok | - | `ST` (:149-151), placement (:193-200, hanging y / multi-slot), personModel joints (:154-174), fallback registry (:489-490), any new panel field type (:395-478) |
| `tests/test_hollow_body_devices.py` | 887 | stand-in hive units + world | ~35 s | **33.7 s** (world part 31 s) | `[seed]` (777) | a `t_<kind>()` unit section like `t_frame` (:352-453); `t_load` module list (:279); `t_background` kinds (:631-632) |
| `tests/test_hollow_work_devices.py` | 984 | stand-in hive units + smoke world | ~25 s | **21.7 s** full (146 ok), **0.3 s** `--unit` (111 ok) | `[seed] [--unit]` | a `test_<kind>()` (:226-732 pattern), `MINE` module set (:31-32), the smoke world's panel section (:899-929) |
| `tests/test_hollow_captive_mind.py` | 1031 | stand-in hive mind + world | ~25 s | **23.5 s** full, **1.3 s** `--no-world` (109 ok) | `[--no-world] [seed]` | `scen()` cases (:304-429) for new modes, `sec_events` cases (:517-521), `sec_lines` kind list (:474), `DOC_MODES` (:55-57) |
| `tests/test_hollow_lines.py` | 385 | tables only, no world | ~1 s | **0.2 s**, 42 ok | - | `DEVICE_MODES` (:46-58): `"<kind>": ["enter", modes..., events...]` |
| `tests/test_hollow.py` | 504 | world end to end | ~50 s | **37.2 s** | `[seed]` (4242) | the kind list (:149-150); nothing else unless it changes the hard rules or capacity |
| `tests/test_hive_gen.py` | 616 | blueprint, no world | ~45 s | **40.1 s** | - | `WALK_IN` (:419), per-kind room checks (:346-368), PathSearch goals (:538), deep list (:503), every hard-coded geometry constant (section 10) |
| `tests/test_hollow_aliens.py` | 948 | world, castes | ~105-120 s | see 1.4 | `[seed]` (777) | the castes' `want` action names (:317-320) if a caste gets new work at a new kind |
| `tests/test_hollow_creative.py` | 1202 | world, F4 | ~30-55 s | see 1.4 | `[seed]` (777) | a survival-control + creative pair for any new device reaction to the player (Maw twitch pattern :553-567) |
| `tests/test_hollow_holds.py` | 710 | world, tether + crown | ~1 min | see 1.4 | `[seed]` | only if the kind is crowned forced labour (`devices.CROWNED = ("loom", "dynamo")`, `devices.py:52`) |
| `tests/test_hollow_ufo.py` | 633 | world, ships | ~40 s | see 1.4 | `[seed] [--keep]` | nothing (intake is via the Maw) |
| `tests/test_hollow_town_watch.py` | 430 | world, town watch | ~25 s | see 1.4 | `[seed] [--keep]` | nothing unless people react to the kind |
| `tests/test_hollow_people.py` | 630 | Node: person.js + poses.js + entities.js; Chromium shader compile | ~1-2 s | **1.9 s** (58 ok, 1 flaky FAIL) | `[--no-browser]` | a `pose('<k>', ...)` measurement and its checks (:126-172, :442-484); `H.lying` (:167, :481) if it lies |
| `tests/test_hollow_ufo_client.py` | 744 | Node: ufo.js, tether.js, fx.js, chain.js | ~1 s | **0.7 s**, 46 ok | - | the tether list (:503-543) if the kind hangs ropes/tubes; the fx list (:556-563) and sound helpers (:582-583) for new effects |
| `tests/test_hud.py` | - | Node + Chromium: icons, textures | ~1-2 min | - | `[--no-browser]` | automatic: every texture name of `HOLLOW_BLOCKS` must have a painter (:112-125, :265-266); icons set (:243) |
| `tests/walkcheck.py` | 74 | helper | - | - | - | none (generic) |

### 1.2 Tools that make pictures

| tool | what | needs | measured | default output |
|---|---|---|---|---|
| `tools/hollow_devices_gallery.mjs` | every device kind from `devices.js` on a stand-in world in Chromium, occupied and empty, day / hive night / power failing, close and 30 m; `belts.png`; the panel (`panel_full/armed/empty.png`) | Python (registry + appearances), Playwright | **3 s** (`--kinds frame,cradle,panel`) | `/tmp/claude-0/s/700943689241/scratchpad/shots/devices` (hard-coded scratch path) |
| `tools/hollow_people_gallery.mjs` | person.js + alien.js + poses.js sheets: castes, night, walk, stalker, mask, gear, cradle, **holds** (every device pose, 3 views) | Python (appearances, clothes), Playwright | **9 s** (`--only holds`) | `.../scratchpad/shots/people` |
| `tools/hollow_ufo_gallery.mjs` | ship, tethers, feed tubes, crown cables, needles, every fx at its peak | starts the server for files + registry | - | `--out` |
| `tools/hollow_ui_shots.mjs` | map, key, travel panel, F6 buttons, NPC menu, atlas of Hollow textures, item sprites, icons, compass - route mocks, no game server | Playwright | - | **`<repo>/.hollow_shots`** unless an out dir is given |
| `tools/hollow_tour.mjs` | a live hive in the real game: air by day/night, gate, pad, one shot per device kind (occupied first), racks aisle, belt hall, gallery, pen, a ship called over | starts `main.py`, creates world "HollowTour" (seed 4242, `hollow: always`) | **101 s** for 8 shots (`--only air,frame,berth,cradle,gate --fps 6`; world 8.8 s, first shot 24 s, then 6-15 s each) | **`<repo>/.hollow_tour`** (data) and `<data>/shots` unless `--data/--out` |
| `tools/atlas_preview.mjs` | block texture contact sheets (filter `hollow` or `hdev`) | a registry JSON from `tools/dump_registry.py <path>` (default `registry.json` in cwd) | - | argument |
| `tools/shots.mjs` | general live-game shots from a JSON list (pos, yaw, pitch, hour, weather, `send` messages) | starts `main.py` | - | **`<repo>/.shots`** unless `--data` |

### 1.3 The docs

| doc | Hollow content |
|---|---|
| `docs/hollow.md` (863 lines) | developer doc and server/browser contract: hard rules :16-28, files :30-53, blocks :55-74, items :76-80, appearance :82-98, snapshot fields :100-112, `hold.k` poses :114-131, `hold.m` modes :133-135, device tiles + `st` per kind + what the browser draws :137-179, the panel :181-190, ship :192-199, fx :201-210, map/travel/F6 :212-226, persistence :228-232, founding :244-262, the framework :272-301, Cantor :303-310, castes :312-664, hooks :666-685, creative mode :687-755, persistence :757-762, debugging :764-767, **the device kinds table :769-792**, gallery :794-798, captive mind :800-816, holds :818-831, ships :833-846, town watch :848-863 |
| `docs/client.md` | the Hollow in the interface :508-548 (textures incl. `HDEV_SIGIL` :510-530, sprites, icons :534-537, menus, compass); the Hollow's people and machines :550-585 (poses :566-572, devices :572-576, checks and galleries :582-585) |
| `docs/testing.md` (174 lines) | one row per suite :23-36 (columns: command, time, proves); writing a test :68-103; looking at it (Playwright, software rendering, memory) :105-135; the Display Stand's pixel-measuring pattern :137-153 |
| `docs/README.md:22` | the doc index line ("its thirteen machines") |

### 1.4 Every Hollow suite, measured in one session (sequential, idle 4-core machine, default seeds)

| suite | wall time | checks | notes |
|---|---|---|---|
| test_hollow_devices.py | 0.5 s | 51 ok | worst glow step 0.207 of the 0.25 limit (organ instances) |
| test_hollow_lines.py | 0.2 s | 42 ok | |
| test_hollow_ufo_client.py | 0.7 s | 46 ok | |
| test_hollow_people.py | 1.9 s | 58 ok, 1 FAIL | the crown check is flaky (2 of 4 runs failed), section 11 |
| test_hollow_work_devices.py --unit / full | 0.3 s / 21.7 s | 111 / 146 ok | world + hives 12.1 s, Maw 2.1 s, gallery 0.7 s, devices at work 4.8 s |
| test_hollow_captive_mind.py --no-world / full | 1.3 s / 23.5 s | 109 / 117 ok | 0.0062 ms per held person per tick (26 held; limit 0.25) |
| test_hollow_body_devices.py | 33.7 s | all ok | world + 3 hives 10.4 s; 30 s at 10x in 15.4 s (25.6 ms/tick, 53 people) |
| test_hive_gen.py | 40.1 s | all ok | 30 builds, 15 walks, 9 s PathSearch |
| test_hollow.py | 37.2 s | 65 ok | |
| test_hollow_aliens.py | 95.1 s | 85 ok | 1200 ticks 13.0 s (10.8 ms/tick); 0.063 ms per alien per tick (limit 1.0) |
| test_hollow_creative.py | 48.9 s | 85 ok | |
| test_hollow_holds.py | 49.6 s | 52 ok | |
| test_hollow_ufo.py | 35.4 s | 69 ok | |
| test_hollow_town_watch.py | 22.2 s | 43 ok | |
| **all Hollow suites** | **~6.5 min** sequential | | the four Node/table suites together take < 4 s: run them after every client edit |

---------------------------------------------------------------------------------------------------------------------

## 2. Harness conventions every Hollow suite shares

* Header docstring = what it proves, in the project's plain style, ending with the command line. `docs/testing.md`'s row
  is a condensed copy of that docstring - keep them in step.
* `ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`, `sys.path.insert(0, ROOT)` (and `tests/` for
  `walkcheck`). `FAILS = []`, `def check(ok, what): print(("ok   " if ok else "FAIL ") + what); FAILS.append(...)`.
  Values go into the message (`"... (%.3f)" % x`) so a failure explains itself. End: `print("ALL OK" / "%d FAILED")`,
  `sys.exit(1 if FAILS else 0)`.
* Worlds live in `tempfile.mkdtemp(prefix="hollow_...")` and are removed in `finally` (`app.unload()`,
  `writer.flush()` from `sentient.persist`, `shutil.rmtree`). Set `TMPDIR` to keep them off `/tmp`.
* `app.settings["llm"]["enabled"] = False` always (templates only: deterministic and offline);
  `test_hollow.py:159` also sets `app.settings["gameplay"]["autosave_minutes"] = 0`.
* Default seeds: 777 (most), 4242 (`test_hollow.py`, the tour), `(1234, 77)` (`test_hive_gen.py:555`); the doc rule is
  "every section sets up what it needs, so every check runs on any seed" (`test_hollow_creative.py:43-45`).
* Strings are kept deterministic where they matter: `zlib.crc32(text)` seeds (`test_hollow_captive_mind.py:38-40`),
  never `hash()` (salted per process).
* **Errors from the game loop are checked, not just exceptions**: the loop swallows exceptions into
  `sentient/core/errors.py` (`_seen` dict at :25, signature `(etype.__name__, (basename, lineno, func) x last 3 frames)`
  at :35-37). Three idioms:
  - module filter: `for sig, rec in errors._seen.items(): if any(isinstance(f, tuple) and f and f[0] in MINE for f in sig[1:])`
    (`test_hollow_work_devices.py:947-951`, `MINE` = file basenames at :31-32);
  - nothing at all: `e1 = errors.counts(); check(not e1, ...)` (`test_hollow_captive_mind.py:982-984`);
  - before/after count: `nerr = len(errors._seen)` ... `check(len(errors._seen) == nerr)` (`test_hollow.py:427-457`), and
    the data folder's `errors.log` scanned for "hollow" in `finally` (`test_hollow.py:494-497`).
* Cost probes: wrap the function and accumulate `time.perf_counter()` (captive mind `tick/step/face`:
  `test_hollow_captive_mind.py:934-960`, limit `< 0.25 ms` per held person per tick :967; aliens wrap
  `Brain.decide/step`, limit `< 1.0 ms` per alien per tick, `test_hollow_aliens.py:280-330`; measured 0.063 ms).

---------------------------------------------------------------------------------------------------------------------
## 3. Stand-in hives: the fast pattern (how a captive is put in a device, how her body, the outputs and the panel are asserted)

There are three stand-in `H` (HollowManager) variants. Copy the one whose shape matches what your kind touches.

### 3.1 The body-device stand-in (`tests/test_hollow_body_devices.py:49-210`)

What the four body kinds use of `session.hollow`:

```python
class FakeH:                                   # :124-143
    def __init__(self, wright=True):
        self.s = _S()          # .clock (t=1000.0, scale=1.0), .npcs (index{}, active{}, _death(n, cause)),
                               # .app.broadcast(m) -> app.sent, .entities.drop(item, pos, ...) -> drops, .player (pos, id "p"), .send(conn, m)
        self.logi = _Logi()    # .store(hive, items) -> stored ; .drop_on_line(hive, item, near) -> line, True
        self.devices = _Devs() # .touch(dev, now=False): dev["v"] += 1
        self.logs = []; self.wright = wright
    def now(self): return self.s.clock.t
    def log(self, text, hive=None, kind="hollow"): ...
    def units_of(self, hive, caste=None): return ["w1"] if self.wright and caste == "wright" else []
    def deposit(self, hive, items, money=0.0, why="haul"): self.logi.store(hive, items)

def woman(seed=3, nid="c1", age=30.0):         # :146-151  a REAL adult woman
    d = make_npc(random.Random(seed), nid, None, None, sex="f", age=age); n = NPC(d)
    n.d["med"] = {"plasma": 0.0, "bone": 1.0, "hush": 0.0, "strain": 0.0, "hoarse": 0.0, "memgap": [], "mark": True}
    return n

def a_hive(doctrine="harvest"):                # :154-156
    return {"id": "h1", "name": "the test hive", "doctrine": doctrine, "power": 1.0, "lumen": 10, "alarm": 0.0,
            "stats": {"gems": 0, "geodes": 0}, "x": 0, "z": 0}

def a_device(kind, a=(0, 60, 0), did=None):    # :159-164
    dev = {"id": did or "h1:%s:1" % kind, "kind": kind, "a": list(a), "f": 0, "stand": [a[0], a[1], a[2] - 1], "room": "hall",
           "slots": 1, "occ": [None], "cfg": {}, "st": {}, "on": True, "v": 1, "out": 0, "t": 0.0}
    dev["st"] = D.KINDS[kind].st0(dev)
```

**Putting her in** (what `Devices._put` does that a kind sees, `:167-179`):

```python
ah = {"dev": dev["id"], "kind": dev["kind"], "slot": slot, "by": None, "hive": hive["id"], "t": round(now, 1),
      "last": round(now, 1), "how": "keeper", "at": [0, 0, 0], "yaw": 0.0, "m": "enter"}
n.d["ahold"] = ah; dev["occ"][slot] = n.id
H.s.npcs.active[n.id] = n
H.s.npcs.index[n.id] = {"alive": True, "med": dict(n.d["med"]), "sex": "f", "age": n.age}
k.on_enter(H, hive, dev, slot, n, ah, now)
```

**Running her held** (the framework's own body step, `held()` :187-210): per real second, ten
`D.Devices._body(fs, n, k, hive, dev, ah, rt, 0.1, t)` (the hive's still air, `fed` kinds hold hunger/thirst under
`FED_MAX = 0.45`, stasis freezes the body), then `k.tick(H, hive, dev, slot, n, ah, sc, t)` (event words collected),
the index mirror refreshed (`index[n.id]["med"] = dict(n.d["med"])`), `k.work(...)` and `H.devices.touch(dev)` when it
returns True. Speed a run up with `H.s.clock.scale = 20.0` (each real second = 20 clock seconds; two game days =
`int(2 * 1200 / 20)` = 120 iterations, `:473`).

**Background** (`t_background` :606-712): occupant out of the world, only the index mirror `sm = {"alive", "med"}`:

```python
for _ in range(steps):
    H.s.clock.t += dtc
    k.work(H, hive, dev, dtc, H.s.clock.t)
    k.bg(H, hive, dev, 0, "c9", sm, dtc, H.s.clock.t)
```

and the **closed-form check** every rate must pass: `run(kind, 1, 1200.0, med0)` vs `run(kind, 1200, 1.0, med0)` land
within 0.01 on every med key (5 ml on `draw`), equal `st` numbers and stats, and the worst values stay inside the limits
(`plasma <= 1.0`, `bone >= 0.6`, `bl <= 0.32`) (`:631-640`). Back in the world: `del H.s.npcs.active[id]`, background
beats, put her back, `k.catch_up(H, hive, dev, 0, n, ah, H.s.clock.t - ah["last"], H.s.clock.t)` and compare her body
with `sm["med"]` (`:648-677`).

**Module loading** (`t_load` :275-286): for each of `dev_cradle, dev_frame, dev_cocoon, dev_berth, devices` a fresh
`python -c "import sentient.hollow.<m>"` subprocess must end with all four kinds registered by their own module
(`type(D.KINDS[k]).__module__`) - this catches circular-import order bugs. **Add every new `dev_<kind>` module and kind
to this list.**

### 3.2 The work-device stand-in (`tests/test_hollow_work_devices.py:45-222`)

Borrows real manager methods by class attribute so learning towns and logging are the real code:

```python
def fake_h():                                   # :133-154
    from sentient.hollow.manager import HollowManager
    class FakeH:
        learn_town = HollowManager.learn_town; log = HollowManager.log; town = HollowManager.town; hive_of = HollowManager.hive_of
        def __init__(self):
            self.s = FakeSession()   # app (broadcast, fx(kind) filter, settings), clock (t=5000.0), npcs (active, index, records,
                                     # load_record, _write, say, hear_noise, name_of), town_by_id, towns, explorers, player, seed 4242, tick_n, send
            self.events = []; self.hives = {}; self.logi = FakeLogi(); self.devices = FakeDevices()   # touch, devices_of
        def now(self): return self.s.clock.t
        def deposit(self, hive, items, money=0.0, why="haul"): self.logi.store(hive, items)
    return FakeH()

def hive_rec(H, hid="h1", **kw):                # :161-167 - the full hive keys the work kinds read
    h = {"id": hid, "name": "the hive under Ashford", "seed": 77, "x": 0, "z": 0, "y": 60, "rot": 0, "near": "t1",
         "devices": {}, "units": [], "captives": [], "known": {}, "known_places": {}, "lures": {}, "faces": 0,
         "power": 1.0, "reach": 0.6, "alarm": 0.0, "parts": 0, "stats": {"parts": 0}, "orders": [], "stands": [], "pens": []}

def dev_rec(hive, kind, i=1, slots=1, a=(0, 60, 0)):   # :170-175 (registers itself in hive["devices"])
def person(nid, sex="f", age=30.0, town_id=None, seed=1, first=None)  # :178-185 a make_npc record dict
def index_of(d, **kw)                                   # :188-192 an index mirror (id, name, first, sex, age, alive, town, med)
def hold(H, hive, dev, d, slot=0, by="a1")              # :195-208 NPC(d) held as the framework leaves her:
    # ah, d["taken"] = {"hive", "stage": "held", "mark": True}, d["med"], dev occ, npcs.active, index with ax="captive" and
    # taken={"hive","stage","dev","slot"}, hive["captives"]
def run_ticks(H, K, hive, dev, n, ah, secs, dtc=5.0, slot=0, before=None, real=None)   # :211-222
    # K.tick every dtc clock seconds; H.s.tick_n += real seconds * 20 (for real-time floors such as the echo's)
```

Useful idioms in it: an `alien_mind.on_alarm` call recorded by monkey-patching the module function and restoring it in
`finally` (`:471-480`); a real-time floor proven by a 60x clock (`run_ticks(..., 600.0, dtc=60.0, real=1.0)`,
`:577-582`); out-of-world record loads counted (`FakeNPCs.loads`) to prove "loaded once, at the end" (`:414-420`).

### 3.3 The captive-mind stand-in (`tests/test_hollow_captive_mind.py:62-300`)

`Session` (clock t=50000, hour 14; player "Wren"; `wx`; `mature_ack`), `Mgr` (say/shout recorded in `said` as
`(t, id, text, kind)`, `name_of`, `known_pos`, `weather_here`...), `Devices._rt` (the hold runtime dict), `FakeH` with one
town and one hive with a pen, a `Brain` stand-in whose `switch` refuses what `hooks.switch_ok` refuses (`:204-218`).

```python
def put(H, n, kd, days=1.0, by="a1", st=None):       # :240-255
    dev = device(kd, st); dev["occ"][0] = n.id
    n.d["taken"] = {"hive": "h1", "by": by, "t": now - days * 1200.0, "how": "grab", "town": ..., "stage": "held", "items": 0, "known": {}}
    n.d["ahold"] = {"dev": dev["id"], "kind": kd, "slot": 0, "by": by, "hive": "h1", "t": ..., "last": ..., "how": "keeper",
                    "at": list(n.pos), "yaw": 0.0, "m": "enter"}
    n.ahold_rt = None; n.hollow_cm = None
    CM.on_enter(H, n, H.hives["h1"], dev, KINDS.get(kd), by, "keeper")

def run(H, n, dev, kind, secs, setup=None, events=None, modes=None, signs=None):   # :279-300
    # per second: 10 x CM.step(H, n, ah, rt, 0.1); n.mind.decay(1.0);
    # CM.tick(H, n, hive, dev, kind, ah, rt, 1.0, H.now(), events.get(i, ())); CM.face(H, n, ah, rt)
    # records rt["cm"] (the internal mode) and rt["mode"] (the docs' hold.m)
```

`scen(n, H, kd, mode)` (`:304-429`) is a table of temperament/body/percept set-ups that should bring each mode about,
plus `forced` device events for kinds in `("frame", "dynamo", "echo", "memory", "organ")` (`:416-421`).
`sec_modes` (`:433-465`) then requires **every mode of every kind in `CM.KIND_MODES` to be reached** within three
90-second attempts, every `(sg, sa, ey)` sample in `[0, 1]`, and every `hold.m` in `DOC_MODES`.

### 3.4 Putting a captive in a device: the three real ways

| where | call | notes |
|---|---|---|
| in the world | `H.devices.put(n, dev_id, slot=None, by=None, how="keeper", quiet=False)` (`devices.py:428`) | returns `None` or a refusal word: "no such device", "it holds nobody", "dead", **"not an adult woman"**, "held elsewhere", "full", "taken" (`_refuse` :437-453); strips her, sets `n.d["ahold"]` and `dev["occ"]`, mirrors the index, starts the `Held` action, tells the browsers; someone already held goes through `transfer` |
| out of the world | `H.devices.put_record(nid, dev_id, ...)` (`:504`) | the same checks on the record |
| through the Maw | `dev_maw.intake(H, hive, maw, n, by)` | strip and scan at 2 s, mark at 4 s, through at 6 s to her first station or out with an order for a pen; the smoke world measures 6-9.5 s (`test_hollow_work_devices.py:813-833`) |

Let out: `H.devices.release(n, why, by)` / `release_record(nid, why, by)`; the player's panel goes
`free_slot_by(hive, dev, slot, by, conn)` (`:1172`), which picks `why = "freed"` for the player, `"rescued"` for anyone else.

### 3.5 Physiology assertions - the fields and the thresholds the suites use

| what | read | example assertion |
|---|---|---|
| blood | `n.body.blood`, `blood_max`, `blood_loss` | peak loss > 0.15 and never above `FR.STOP_LOSS` (0.32) (`test_hollow_body_devices.py:379`, `:415`) |
| plasma deficit | `n.d["med"]["plasma"]` | 0.5..0.6 at a session's end (the Cantor's rotation) (`:382`) |
| bone | `n.body.bone` and `med["bone"]` agree | exactly the floor 0.6 after two game days at scale 20 (`:475`) |
| consciousness / sedation | `b.consciousness`, `b.sedation`, `b.unconscious` | cradle: never below 0.25, ends near 0.44, sedation 0.7 (`:518`) |
| sickness | `b.nausea`, `b.energy`, `b.hunger`, `b.thirst`, `b.temp` | nausea >= 0.3 and alive (`:477`) |
| local pain | `n.body.parts["l_forearm"]["pain"]`, `["head"]["pain"]`, `["l_hand"]`, `["l_foot"]`, `["neck"]` | forearm pain >= 0.08 + 0.45 x strain (`test_hollow_work_devices.py:288-289`) |
| wounds | `parts[...]["hp"]` | forearm hp back above 25 of 30 in half a day in a cradle (`:548`) |
| effects | `n.body.effects` entries `(name, strength, seconds)` | one `("sedation", 0.5, 60..120)` when cut down (`:553-554`) |
| lasting state | `n.d["med"]` keys `plasma, bone, hush, strain, hoarse, memgap, mark, voice` and the blood clock `bl, bl_t, bmax, mt, draw` | background vs world agree (`:668-677`) |
| "nothing else moved" | `before = copy.deepcopy(b.to_json())` ... `moved = sorted(k for k in before if before[k] != after[k])` (**deep-copy: `Body.to_json()` returns the live `parts`/`organs` dicts**, `life/body.py:591-599`) | berth: `moved == ["consciousness"]` (`:578-584`) - works as is only for stasis (the body frozen); for a living body compare against a **control twin** (same seed) held in the same kind halted (9.6) |
| alive | `n.alive` | in every long run |

### 3.6 Output assertions

* Items: `H.logi.line` (dropped on the belt), `H.logi.stored` (vault), `H.s.entities.drops` (fell at the stand); every key
  in `I.ITEMS` (`from sentient.items import items as I`) and of the right family (`startswith("gem_")`) (`:383-385`).
  **Only existing items** - a new output item must be added to `items.py` first.
* Counters: `hive["stats"][...]`, `hive["lumen"]`, `hive["parts"]` (`:386`, `test_hollow_work_devices.py:252`).
* Effects: `[m for m in H.s.app.sent if m.get("kind") == "hollow_gem"]` with their fields (`pos` 3 long, `k` in ITEMS)
  (`:388-390`); `H.s.app.fx(kind)` helper in the work stand-in.
* Mind events: the event words returned by `tick` (`words.count("gem") == len(gems)`, `"dizzy" in words`) (`:391-392`).
* Shown state: `dev["st"]` exact dicts (`dev["st"] == {"fog": 0.6, "on": True}`), `k.snap(H, dev, 0, n, ah)` key set
  (`{"flow", "gem"}`), `k.vitals(H, dev, 0, n, sm)` key set (`{"plasma_ml", "deficit", "flow"}`) (`:394-397`, `:585`, `:603`).

### 3.7 Panel assertions, server side

* Offered actions: `k.actions(H, hive, dev, viewer)` - exact list, enabled flag and `why` when disabled
  (`[a["a"] for a in acts] == ["halt"]`, label "Halt the draw", `test_hollow_body_devices.py:427-436`).
* The lever works: `k.act(H, hive, dev, "halt", 0, "p", "conn")` returns True and changes `st` (`:431-434`).
* **No other lever**: `not k.act(H, hive, dev, "increase", 0, "p", None)` and nothing changed (`:437-438`); the dynamo:
  `K.act(H, hive, dev, "unjam", 0, "p1", None) is False` (`test_hollow_work_devices.py:517`); in the smoke world through
  the real message: `s._handle(conn, {"t": "hdev_act", "pos": dyn["a"], "a": "unjam", "slot": 0})` keeps it jammed (`:912-913`).
* Only the hive restarts: `k3.restart(H3, hive3, dev3, "w1")` (`:439`), `Y.unjam(H, hive, dev, "a7")` (`:518`).
* Settings: `k.fields(None, None, {"cfg": {...}})` keys and values, `k.clean_cfg(raw, cur)` drops unknown keys, clamps ranges,
  lower-cases colours, keeps the old value for junk (`:447-449`, `:599-602`).
* Through the framework in a world: `spec = H.devices.panel_spec(hive, dev, p.id)` (`devices.py:1067-1116`; returns
  `t, pos, kind, label, describe, dev, hive, occ[{slot,id,name,mode,words,vit}], st, cfg, pw, actions, fields, v`) and
  `H.devices.on_message(conn, {"t": "hdev_act", "pos": list(a), "a": "halt", "slot": 0})` (`test_hollow_body_devices.py:835-850`).
  The player must stand within `PANEL_R = 9.0` of the anchor's centre for acts/cfg and within `USE_R + 1 = 7` to open it
  (`devices.py:41-42`, `:1061`, `:1147`).

---------------------------------------------------------------------------------------------------------------------

## 4. Live worlds with hives (the integration pattern)

### 4.1 The skeleton (as every world suite writes it)

```python
from sentient.app import App
data = tempfile.mkdtemp(prefix="hollow_x_")
app = App(ROOT, data)
app.settings["llm"]["enabled"] = False
ok, wname = app.new_world({"name": "Hollow X", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
while not (app.job.get("done") or app.job.get("error")): time.sleep(0.2)
s = app.session; s.stop()                         # drive ticks yourself
ws = FakeWS(); conn = app.connect(ws)
s._handle(conn, {"t": "join", "mature": True})    # mature: the 18+ notice accepted (strong lines possible)
H = s.hollow
for i in range(800):                              # the roll and the founding queue (one hive a beat)
    s._tick(0.05)
    if H.rolled and not getattr(H, "_found_q", None) and H.hives and i > 40: break
```

(`test_hollow_work_devices.py:760-778`; `test_hollow_body_devices.py:740-755`; `test_hollow.py:168-179` with `join()`
:74-89.) Measured: world made and three hives founded in **10.4-12.1 s** (seed 777: `h1 medium labor, h2 small choir,
h3 large labor`). The option `"off"` grows none (`test_hollow.py:156-166`).

**Faster and controllable - exactly one hive of a chosen doctrine and size** (not used by the suites yet; verified here
with a probe, `scratchpad/factory/run/scripts/one_hive.py`): make the world with `{"hollow": "off"}` (the roll happens
after 2 s of ticks and grows nothing, `manager.py:966-972`, `ROLLS["off"] = (0.0, 0, 0.0)` :48-50), tick 60, then

```python
for t in s.towns[:12]:                                   # a town may offer no site: None
    hv = H.found_hive(t, random.Random(1), "labor", "small")   # found_hive(town, rng=None, doctrine=None, size=None, at=None, why="roll"), manager.py:334
    if hv: break
```

Measured: world ready 6.7 s, the hive founded in **0.27 s** (49 device records, 12 units, 11 captives held, every kind
of today's 14), 7.0 s in all - use this when a new kind is built only by some doctrines or sizes, or to keep a smoke
world small. Unknown doctrine/size fall back to a random one (`manager.py:366-367`). **Any such script must guard its
body with `if __name__ == "__main__":`** - the world generator, the town surveys and the NPC background run in `multiprocessing.get_context("spawn")` pools (`world/worldmap2.py:643`, `sim/towns.py:178`, `sim/npcs.py:5517`), which re-import the main module; an
unguarded probe ran itself again in every worker (50 s instead of 7).

`FakeWS` keeps what the browser would get: `send_json(m)` appends, `send_text(t)` parses JSON (broadcasts - `ents`, `fx`,
`hdev_state` - come as text) and trims the list (keep the last few thousand) (`test_hollow.py:56-71`;
`test_hollow_body_devices.py:716-730` keeps only `ents`).

### 4.2 Choosing a hive and a device, and getting its people into the world

```python
hive = max(H.hives.values(), key=lambda h: H.devices.held_count(h))            # or by occupied kinds
dev = next(d for d in hive["devices"].values() if d["kind"] == "frame" and any(d["occ"]))
a = dev["a"]; p = s.player
p.pos = [a[0] + 0.5, a[1] + 0.01, a[2] - 1.5]     # a step from it (the factory floor: feet at hive y - 14)
cx, cz = int(a[0]) >> 4, int(a[2]) >> 4
for dx in range(-4, 5):
    for dz in range(-4, 5): s.world.request(cx + dx, cz + dz)
for dx in range(-4, 5):
    for dz in range(-4, 5): s.world.wait_chunk(cx + dx, cz + dz, 60)
for _ in range(120): s._tick(0.05)
nid = next(o for o in dev["occ"] if o)
if nid not in s.npcs.active: H.activate(nid)      # the manager's own activation (72 blocks, nearest first, capped)
```

(`test_hollow_body_devices.py:757-786`.) Other helpers: `H.devices.devices_of(hive, kind)`, `free_slot(dev)`,
`held_count(hive)`, `capacity(hive)`, `get(dev_id) -> (hive, dev)`, `at(cell) -> (hive, dev)`, `H.units_of(hive, caste)`,
`H.captives_of(hive)`; `s.player.body.immortal = True` when aliens may strike; `set_hour(s, hour)`
(`test_hollow_aliens.py:69-75`: `t = ((day + hour/24) - 0.25) * 1200`, forward to the next such time).

### 4.3 What the world suites assert, and how

* Stamped blocks and tiles: `s.world.get(*a) == B.HOLLOW_DEVICE[kind]`; `t = s.world.get_tile(*a)`, `t["type"] == "hdev"`,
  `t["dev"] == dev["id"]`, `t["occ"] == dev["occ"]` (`test_hollow.py:221-231`).
* Held people: pinned (`math.dist(n.pos, n.d["ahold"]["at"]) < 0.05`), running only `hollow_held`
  (`s.npcs.brains[id].current.name`) (`test_hollow.py:237-240`).
* Snapshots: `[e for m in ws.sent if m.get("t") == "ents" for e in m["list"] if e.get("hold")]`; each `hold` carries
  `{"k","m","sg","sa","ey","at","f","s"}` and `pose == "hold"` (`test_hollow.py:241-247`), plus the kind's `snap()` extras
  (`"flow" in hold and "gem" in hold`, `test_hollow_body_devices.py:789-791`).
* Hard rules on real records: every captive `HL.target_ok(rec["sex"], rec["age"])`, no non-`cloth:` item and no coin
  (`test_hollow.py:192-202`); a man and a 16-year-old beside a device: `H.devices.put` refuses both, `put_record` too,
  `H.ufo_check(id)["ok"]` false, `H.take(n)` None (`:253-280`); `H.strip(n, None)` takes items and purse, outfit equal (`:281-295`).
* Capacity/prefill: `0.15 * cap <= len(captives) <= 0.45 * cap + 1` with `cap = H.devices.capacity(h) + 2 per surface pen`,
  `held >= 0.6 * captives`, `len(kinds held) >= 5` (`test_hollow.py:189-206`). **Adding many kinds changes capacity and
  the prefill mix - keep these bounds true.**
* The panel through the real message path: `s._handle(conn, {"t": "hdev_open", "pos": dev["a"]})`, read the `hdev_open`
  reply in `ws.sent`, `{"t": "hdev_act", ..., "a": "free", "slot": slot}`, then walk 40 blocks away and see `hdev_close`
  (`test_hollow.py:308-322`); the NPC menu `{"t": "npc_interact", "id": nid}` -> `npc_menu` with `"free"`, `"device"` and
  `labels` (`:302-307`).
* Power: `h["power"] = 0.04; H.devices.power_fail(h)` opens every device whose kind `needs_power` (default True,
  `devices.py:1206-1218`) (`test_hollow.py:330-337`).
* Death frees the device: `mgr._death(nw, "test")` -> `frame["occ"][slot] is None` (`:323-328`).
* Save/load: `keep = {d["id"]: copy.deepcopy(d["st"]) ...}`, `app.unload(); app.load_world(wname)`, wait for the job,
  compare `st` and who is held where (`test_hollow_body_devices.py:851-863`, `test_hollow.py:370-390`).
* Work at speed: `s.clock.scale = 10.0` and 600 ticks = 300 clock s in **15.4 s** real (25.6 ms a tick, 53 people in the
  world) (`test_hollow_body_devices.py:816-827`).

---------------------------------------------------------------------------------------------------------------------
## 5. The browser code in Node (and the Playwright parts)

### 5.1 The three Node harness shapes

| suite | copies | rewrites | result channel |
|---|---|---|---|
| `test_hollow_devices.py:494-527` | `web/js/*.js`, `web/js/hollow/*.js` into `tmp/js/...`, keeps `.js`; writes `package.json` `{"type": "module"}`, `reg.json` = `{"blocks": B.client_registry()}` (fallback list of 14 names if the server package is broken, :483-491), `run.mjs` | `from 'three'` -> `from 'file://.../web/lib/three.module.min.js'` | last line of **stdout** is one JSON object (`out`) |
| `test_hollow_people.py:50-66` | the same two folders, **renamed to `.mjs`** | `from './hollow/([a-z_]+).js'` and `from '(\.\.?)/([a-z_]+).js'` -> `.mjs`; `from 'three'`; an optional `models.mjs` stub (:285+) for `entities.js` | stdout last line |
| `test_hollow_ufo_client.py:607-625` | the same two folders (keeps `.js`), plus the old chain as `chain_orig.js` | `from 'three'` | **stderr** last line (`_warn(JSON.stringify(out))`) |

All three: `node = shutil.which("node")` (`test_hollow_devices.py` also tries `/opt/node22/bin/node`); no Node -> the suite
prints a skip line and exits 0 (so a CI without Node silently proves nothing - run it where Node is).
Inside `RUN_JS`: a **fake clock** (`performance.now`, `setTimeout`, `clearTimeout` driven by `advance(s)`), a **tiny DOM**
(`El` with children, classes, attributes, listeners, `querySelector(All)` on tag/class/attr selectors, `click()` honours
`disabled`) (`test_hollow_devices.py:41-106`), a **stand-in world** (chunks of `Uint16Array(16*16*128)` ids, meta,
`tiles` keyed by `String(((x&15)<<4|(z&15))*128 + y)`; `get/getMeta/getTile/lightAt/put/set` with listeners as world.js
applies edits) (:116-137), a **stand-in game** (`scene, camera, world, reg, entities.map, admin.cutAt(), ui.find/close,
player.pos, link.send -> sent[], audio, on/emit`) (:138-148), and a **person skeleton** with exactly the joints
`root, hips, spine, chest, neck, head, shoulderL/R, elbowL/R, gripL/R, hipL/R, kneeL/R` and person.js's `B` sizes
(:154-174). `devices.js` today reads `j.head`, `j.elbowL/R` and `j.kneeL/R` plus `B.armW, armD, lowerArm, shinW, shinD,
shinLen` and `m.s` (`devices.js:2178-2188`). **A new device that hangs anything on another joint (ankles, hips, chest,
neck, shoulders...) must add that joint to `personModel` here first** or the build throws in Node.

### 5.2 `test_hollow_devices.py`: what every browser kind must satisfy (the device-visual contract)

Section 1 (every kind, :187-264). Each `DEVICE_KINDS` kind is placed at `x = 2 + 3*i, z = 4` on a 3x3 deck, anchor at
y 40 (**`cradle`/`vine` at y 50: hanging kinds**), facing 1, tile from `tileFor(kind)` with `ST[kind]` as its state, and
an occupant (`dynamo`: slots 0-2) at `[x+.5, cradle ? y-3.6 : dynamo ? y-2.9 : y+0.06, z+.5]`; an empty twin at z 30.
Then, per kind: camera 4 m in front, 40 frames, then away 20 frames. (Occupants are found the way the game finds them:
every entity whose snapshot `hold.at` is the anchor cell, sorted by `hold.s` - `DeviceVisuals._indexOcc`,
`devices.js:1927-1940`; the test's people all say `hold.k: 'frame'`, so pose and device are not paired here. **The
server's snapshot must carry `hold.at` = the anchor cell and `hold.s` = the slot for every new kind**, or the browser
draws the device empty.)

| check (:529-550) | means for a new kind |
|---|---|
| `len(DEVICE_KINDS) >= 14 and not missing` | every registry `hdev_<kind>` has `KIND.<kind>` |
| `built[k] = {full, empty, meshes > 0}` | `D.devAt(x, y, z).vis` exists occupied and empty; `vis.grp.children.length + vis.att.children.length > 0` |
| `errors1 == []` | no exception caught per kind in `D._errs` while building/animating |
| cuffs within 0.02 m of the wrist; light raised > 0.2 | frame only (an example of "attachments follow joints": copy it for a new kind's cuffs) |
| cocoon face opening within 0.45 m of the head, 28 crystals, empty one split open | cocoon only |
| `alloc == {materials: 0, geometries: 0}` | **no `new Material`/`new BufferGeometry` per frame** (ids carry a running counter: :234-237) |
| `flash.maxDelta <= 0.25` with `watched > 30` | every glow uniform `uI`, `uGlowI`, `uInner` kept in an object's `userData.dv`, and every additive `InstancedMesh.instanceColor`, changes by <= 0.25 a frame while power flips 0.05 <-> 1 and `st` keys `hum, flow, busy, on, grow` flip every 90 frames (:238-259). Use `toward(cur, want, max)` (`devices.js:50`) for every glow. Measured worst today: **0.207 (organ.instances)** - small headroom. Glows under other uniform names are **not watched** (silently pass): use these names |
| dispose: group out of the scene, `devs.size == 0`, no errors | `vis` freed by `D.dispose()` |

Section 2 (states, unknowns, edits, LOD, belts, :266-348): newer/equal `v` taken and written back into the chunk tile,
older ignored, an older chunk payload never undoes a live state; unknown kinds (`'bogus'`, `'constructor'`), a tile on the
wrong block and a tile on stone ignored; a broken block frees its device; a device placed by an edit comes with its tile;
no facing in the tile -> the block meta's; `hdev_state` with `tile: null` forgets; **LOD**: built within `BUILD_R = 64`,
attachments dropped beyond `LOD_FULL = 48`, hidden beyond `LOD_ANY = 72`, freed after 3 s beyond `FREE_R = 80`
(`devices.js:26-29`), the F6 cutaway (`admin.cutAt()`) hides; belts one tread a chunk, running with power.

Section 2b (sound, :350-393): a Web Audio stand-in (`Osc`, `Param`, gain/filter nodes, `live` set); the organ's chord
has one voice per singer (`st.n`); **only the nearest three devices sound** (`D._loud`, within `SOUND_R = 18`); walking
away stops and releases every node; dispose leaves none.

Section 3 (the panel, :395-478): `devicePanel(game, spec)` -> `P` with `P.kind == "hdev"`, `P.el.id == "hdev-panel"`,
title `.ttl`, `.hdp-doing` (server words, then live from the occupant's snapshot `hold.m` via `MODE_WORDS`),
`.hdp-meter .hdp-ml` labels **`["Hive power", "Health", "Blood", "Fear", "Conscious", <OWN meter>]`**, `.hdp-desc`
(from the client table `DESC[kind]`, `devpanel.js:18-33`, **not** the server's `describe`), `button[data-a=...]`,
inputs `[data-k]`; `free` asks again ("Unclamp her?", class `armed`) and sends only on a second click within 3 s;
ranges send at once, then at most every 160 ms, plus a final `{"final": true}` on `change`; an echo never moves the value
being dragged; `hdev_close` on walking beyond 9 m or when the block goes; a malformed spec never throws. Field types
understood today: `color`, `range`, `check` (`devpanel.js`), unknown types tolerated.

**Client-side per-kind tables a new kind fills** (else generic fallbacks): `devpanel.js` `DESC` (:18-33), `MODE_WORDS`
(:35-45, every new `hold.m`), `OWN` (:46-50, the device's own meter `[vit key, label, colour, warning, test]`); `devices.js`
`KIND.<kind> = {at, parts(), ownGlow?, build(D, dev, v), frame(D, dev, v, f)}` (contract comment at :577-581).

### 5.3 `test_hollow_people.py`: the pose contract (`web/js/hollow/poses.js`)

`pose(k, hold, extra, secs)` (:126-160) builds a real `HumanModel(woman)`, runs `m.update(1/30, s, ...)` and
`m.holdPlace(s.hold, 1/30)` at 30 fps and returns measurements: `lie`, `rootX`, `hipLX/hipRX`, `knL`, `shLX/shLY/shRY/shLZ/shRZ`,
`elL`, `spineX`, `hipsY` vs `legLen`, `headPitch`, `gx/gz` (group rotation), walk `phase`, `elRange`/`hipRange` (motion after
the first second), `corr` (left/right elbow correlation), `spun`, `finite`, face keys -> `mouths` (field 5), `lids` (field 1).
Today's assertions (:442-484), the template for a new pose:

| k | assertion |
|---|---|
| berth | `lie > 0.95`, `rootX ~ -pi/2`, arms at the sides (abs(`shLZ`) < 0.2), legs straight; panic moves the elbows (`elRange > 0.02`) |
| frame | upright `lie < 0.05`, wrists a little out (`-0.35 < shLZ < -0.15`, `0.15 < shRZ < 0.35`); struggle `elRange > 0.25`, still `< 0.05`; sag: head lolls (+0.15) and knees give (hips -0.3) |
| cocoon | arms crossed (`shLY < -1`, `shRY > 1`, `elL > 1.6`) |
| loom | seated (`hipLX ~ 1.5`, `knL < -1.3`), forearms forward (`shLX > 0.6`), hands in turn (`corr < -0.5`, `elRange > 0.15`) |
| memory | seated reclined (`spineX > 0.1`), head back (`headPitch < -0.2`), eyes never closed in 12 s (`max(lids) == 0`) |
| cradle | curled (`hipLX > 1.7`, `knL < -2`, `shLX > 1`), on her side (abs(`gz`) > 1.2); upright again (`after` all 0) when the hold ends |
| organ | head back (`headPitch < -0.25`), mouth `"o"` on the hum |
| wheel | walking in place (`phase > 6`, `hipRange > 0.5`) |
| maw | arms out (`shLZ < -0.3`, `shRZ > 0.3`), trembling (`elRange > 0.01`) |
| echo | kneeling (`knL < -1.4`, hips below 0.75 standing), head raised, mouth `talk1/talk2` |
| beam / sling | turning (`spun > 0.5`) / reclined (`gx > 0.3`), upright after |
| odd | `zzz`, `'__proto__'`, `'constructor'`, `'toString'`, numbers, junk numbers, a non-object hold: finite, never lying |
| lying | `holdLying({k})` true for berth and cradle only (`poses.js:25-26`) - **add a lying kind there and here (:167, :481)** |

`poses.js` exports: `HOLD_KINDS` (:23), `holdLying`, `holdOf`, `MODES` (:32), `holdPose(m, p, s, hold, dt)` (:91),
`holdGroup(m, hold, dt)` (:267), `holdSpeed(hold)` (:291); lookups use `has()` (own properties) so `__proto__` is harmless.
The browser part (:574-598) launches Chromium with the SwiftShader flags, renders a person and a cloaked true form, and
requires programs with cache keys `person-shaded-v3` and `person-shaded-v3-glow` and `gl.getError() == 0`.

### 5.4 `test_hollow_ufo_client.py`: ropes and effects

Tethers (:503-543): mock people with snapshot fields; `Tethers.update` must make exactly
`c1:lead, c2:lead, c4:lead, c5:feed, c6:crown, c7:crown, c8:needles` (a lead per tether except a collar's chain, two feed
tubes on a frame, crown cables to a loom's desk and a dynamo's axle, ten needles on a memory loom, none for a loom
worker without a crown); object names counted: `tow-tether` 3, `feed-tube` 2, `crown-cable` 3, `memory-needle` 10; a hold
dropped from the snapshot frees its rope at once, out of range hidden then freed, back again rebuilt; dispose leaves
nothing (:705-720). **A new kind with tubes/cables/needles adds its key and name counts here.**
Effects (:545-597): every `hollow_*` fx in the list (plus junk: `hollow_nonsense`, `7`, `null`, a far gem, an unknown id)
runs with and without a sound card and ends; a flash and the lash's arc change <= 0.25 a frame; every sound helper
(`hollowSweep ... hollowLand`, :582-583) exists on `Audio.prototype` and plays with a card, silent without. **A new fx
kind goes into `kinds` (:556-563) and, if it has a sound, its helper into `helpers`.**

### 5.5 Textures and icons (`tests/test_hud.py`)

`hollow_textures()` (:178-181) = every texture name of `B.HOLLOW_BLOCKS`; in Node each must `hasPainter`, paint the same
twice, raise no warning and have >= 4 visible pixels; `len >= 50` (:265-266). A new `hdev_<kind>` block's
`hdev_top:<kind>` / `hdev_side:<kind>` pass automatically (`P.hdev_top/P.hdev_side` are parametrised,
`textures.js:4352`, `:4380`; `hasPainter` keys on the part before `:`, `:4506-4509`) - but a kind missing from
`HDEV_SIGIL` (`textures.js:4273`) silently gets the rest niche's sigil (`:4341`). The Hollow icon set
`{"hive", "ufo", "crown", "tether", "pod", "gland", "cocoon", "organ", "wheel", "maw", "bell", "cradle", "memory", "vine",
"sigil", "gem", "unlock"}` must stay a subset of the icons (:243); a new icon must be a well-formed SVG with its gradients
(lower-case gradient ids `ch`, `ag`, `lv`, `am`, `docs/client.md:534-537`).

### 5.6 Playwright in this environment

* `const { chromium } = createRequire(import.meta.url)('playwright')` (found via `NODE_PATH`).
* Launch args used by every Hollow tool: `['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
  '--ignore-gpu-blocklist']` (+ `'--disable-gpu-watchdog'` in the tour). `docs/testing.md:107-131` adds for long live
  sessions: `channel: 'chromium'` (full Chromium, new headless; the headless shell swells by tens of MB a second on a busy
  machine - `tests/labels_browser.mjs:78-79` falls back to the default), `window.AudioContext = undefined` in an init
  script (no sound card: the audio graph grows by gigabytes), `--disable-accelerated-2d-canvas`, and `--fps 8`/`4` with a
  smaller window and view distance for software rendering. **`tools/hollow_tour.mjs` does none of the three** (fine for
  a 2-minute tour; add them before a long one).
* Every page that goes through the start menu needs the 18+ notice accepted first:
  `await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) {} });` (`docs/testing.md:83-91`).
* Inside the game: `window.__boot.startGame()`, wait for `window.__boot.game.player.ready`, then
  `game.link.send({t: 'creative', on: true})` and `game.player.noclip = fly = true` to fly a camera; `/time <hour>` as chat.

---------------------------------------------------------------------------------------------------------------------
## 6. Walkability proofs (`tests/test_hive_gen.py`, `tests/walkcheck.py`, `sentient/ai/nav.py`)

`test_hive_gen.py` never makes a world: it builds `HG.build_hive(seed, doctrine, size)` for `DOCTRINES x HG.SIZES x
seeds (1234, 77)` = 30 blueprints (each twice: `h == h2` determinism, `:564-569`), checks them statically, and walks
the seed-1234 ones (15). Measured **40.1 s**: builds < 60 ms each; per hive nav 0.35-0.45 s + walkcheck 0.09-0.15 s
(+ the light flood for medium sizes and every harvest hive); 9 s of real PathSearch runs (3.0 s per size).

### 6.1 The world the walkers see (`World`, :67-95)

The blueprint dicts: `blocks {(x,y,z): (bid, meta)}`, `columns {(x,z): (fill_to, clear_from, top)}`, `tiles {(x,y,z): {...}}`.
A cell = the block if the blueprint has one; else the column's terrain (`fill_to-6 .. fill_to`: `top` at `fill_to`, dirt
below; air from `clear_from` to `HG.Y_MAX`); else **stone at y <= 0, air above** (flat land). `doors_shut` turns door
cells into `HOLLOW_BARS` (for the shut-pen test). `defined()` (:98-106) says whether the blueprint specifies a cell.

### 6.2 nav.py's moves, re-implemented as a BFS (`nav_reach`, :110-171)

From a start feet cell, for each of `nav._DIRS8` (8 directions) inside `BOX = (-10, 69)` (x and z), try feet levels
`(y, y+1, y-1, y-2, y-3)` in that order and take the first `nav.node_ok(world, nx, ny, nz)` (returns `(surface, headroom)`):
rise > `nav.STEP` is allowed only up to 1.0 and not diagonally - a stair facing the move (`(meta & 3) == nav._FACE[(dx,dz)]`,
not upside down) or a **hop** onto a plain cube (not furniture, container or station); drops down to -3.2 (`"drop"`
below -1.2) need `nav.column_clear`; any rise needs `nav.headroom >= rise + need - 0.05` (`need` = `nav.STAND_H`, or
`DUCK_H` where the headroom is low); diagonals need both side cells passable and no rise; a locked door
(`meta & B.DOOR_LOCKED`) only `keys=True`. Every move is recorded in `edges` so `back_reach(edges, goal)` (:174-184) gives
every cell that can get back to the gate.

### 6.3 walkcheck's moves (`tests/walkcheck.py`, shared with the building tests)

```python
def passable(bid): return bid == 0 or not B.SOLID[bid] or B.SHAPE[bid] in ('door', 'carpet', 'layer', 'gate')
def support(bid):  return bid != 0 and B.SOLID[bid] and B.SHAPE[bid] not in ('door', 'carpet', 'layer', 'fence', 'wall', 'pane', 'gate')
st(x, y, z) = passable(feet) and passable(head) and support(below)
```

4 neighbours only; step up only on a stair facing the move with two clear blocks over the climber; step/drop down 1-2
(intermediate cells passable); no headroom check on the way down; bounds = the blocks' extent +-4 (x, z), y from
min-1 to max+2; cells not in `bp.blocks` are `ground` at y <= 0 else air. **walkcheck has no keys: every door is
passable**, so the shut-pen test replaces the pen's door cells with bars (`doors_shut`, :490). It treats a display
stand's plate (solid) as a wall, which nav walks onto - the one accepted difference (:511-513). `reach(bp, start,
ground)` returns `(seen, st)`; the hive test feeds it `_BP(merged)` = columns' terrain + blocks (:204-217).

### 6.4 What must be reachable (`targets()`, :422-445)

Every device's `stand`; the **anchor** of the kinds people are walked onto: `WALK_IN = ("frame", "cocoon", "organ",
"echo", "maw", "rest", "nexus")` (:419) and a display stand's plate (nav only); every dynamo `walk` cell; each pen's
`outside` and `inside`; anchors of kind `vault, gullet, gate, pad, ramp_top, ramp_bottom, patrol, spawn, walker`; the
pad, the ramp's top and bottom, the gate's inside, the nexus, every rest niche. **A new carpet kind whose captive stands
on the anchor goes into `WALK_IN`; a multi-slot kind with walked cells publishes them like the dynamo's `walk`.**

### 6.5 The checks (`check_static` :250-398, `check_lining` :401-416, `check_walk` :453-530, `check_pathsearch` :533-550)

Static: every block inside `-SKIRT .. W+SKIRT-1` (x, z) and `Y_MIN .. Y_MAX` (-21..20), real ids, meta a byte, no
upside-down stairs, every seal-door locked with its other half; every column graded as specified and every column present
(`(W + 2*SKIRT)**2`); tiles only on blocks that take them (`hdev` on device anchors, `display` on stands, an empty
`chest` with `plot "hive"` on containers); **every `B.HOLLOW_DEVICE` kind built at least once in every hive** (:295-296);
device records carry `id, kind, a, f, slots, stand, room`, `room in hive["rooms"]`; the anchor holds
`(B.HOLLOW_DEVICE[kind], f)` and a tile exactly `{"type": "hdev", "kind", "dev", "f", "occ": [None]*slots, "v": 1,
"pw": 1.0, "st": {}, "cfg": {}}` (:302-308); kinds `stand` and `pen` have their own records, anything else is "a device of
an unknown kind"; `capacity == sum(slots of HG.CAPTIVE_KINDS)` (:315-316); anchors carry `k, p, s, f`; >= 30 distinct
spawn points spread >= 30 in x and z on **exactly two y levels** (:320-325); >= 10 belts in flow order ending at the
gullet, air over each; >= 4 vaults, one beside the gullet; per-kind room: the dynamo's 7x7x7 wheel volume empty
(**`range(-14, -7)` hard-coded**), one `walk` cell per slot; `cradle`/`vine` hang from a solid cube with their stand
under them and nothing in between; a berth's foot cell empty and **not walkable at y -14**; every `hollow_vein` facing
away from an opaque cube; pens locked with >= 4 cells; display stands with 3 clear blocks above, nothing at body height
round them, a clean neutral cfg (`DC.clean_cfg(cfg)[0] == cfg`, `arm <= 0.25`, `leg <= 0.1`, `tilt == 0`, `0 <= hip <= 10`,
`scan`, `DC.strain(cfg)[0] < 0.15`).

Lining: every non-opaque cell at y <= 0 has all six neighbours defined by the blueprint (no cave can open into a hall).

Walk: the gate's outside reachable; every target a standing cell, reachable from the gate (keys) and able to get back
(nav); no trapped cell in the compound; **no hop anywhere**; inside the compound every reachable cell at **`y in (1, -14)`
or on a catwalk (`hollow_grate` below) or a stair** (:471-477); without the key nothing inside `2..W-3` (:479-481); every
pen shuts its captive in by nav (door locked) and by walkcheck (door as bars), and no pen reaches the gate; walkcheck
reaches every target too; from the ramp bottom, the nexus and the stands of the deepest berth, cradle, stand, echo, frame,
pen, loom (a[1] < 0) walkcheck gets back to the gate (:502-509); the two walkers agree cell for cell near the compound
(:512-515); **no walked cell dark**: block light flooded from every emitter (`B.LIGHT`, one less per non-opaque step,
inside the box `(-8, -22, -8)..(67, 12, 67)`), at least 5 underground and 4 above (:516-529).

PathSearch: `nav.PathSearch(world, gate_outside, stand, max_nodes=400000, cost_fn=Keys())` to the nexus and the first
stand of `berth, cradle, stand, echo, memory, frame, pen, dynamo, rest, loom` - a path, ending exactly there (:538-549).
Measured today: 26-115 steps, 34-10 460 nodes expanded.

Main (:553-612): header `w == 60 and d == 60 and skirt == 6` (:570-571); JSON-friendly apart from the three cell-keyed
dicts; slowest build `< 0.5 s` (:584); gallery taste independent of doctrine/size and varied over seeds; unknown
doctrine/size default to harvest/medium.

### 6.6 How to extend it for a multi-level factory (what to change, not delete)

* Replace `y in (1, -14)` with the blueprint's published floor levels (e.g. `hive["floors"]`), and keep the rule
  "reachable only at a floor, on a catwalk or on a stair".
* Derive `BOX` from `HG.W/HG.D/HG.SKIRT` (+4), the light box from `Y_MIN/Y_MAX` and the footprint, the dynamo volume and
  the berth's `-14` from the device's own floor (`d["a"][1] + 1`), and the header check from `HG.W/HG.D/HG.SKIRT`.
* Replace "exactly two spawn y levels" by "at least one spawn point per floor".
* Replace "every `B.HOLLOW_DEVICE` kind in every hive" by an explicit table of which kinds each doctrine x size must
  build (and check that every kind is built by at least one), unless every hive really builds all ~45 kinds.
* Add every new kind that needs room (a wheel, a hanging rig, a long pod, a vat with a lid) to the per-kind room checks
  (:346-368) with the cells its browser model sweeps.
* Keep both walkers: walkcheck catches 4-neighbour/stair/headroom mistakes nav forgives and vice versa; keep the
  agreement check (:512-515). Budget: today 15 walks x ~0.5 s; a larger hive scales with walkable cells.

---------------------------------------------------------------------------------------------------------------------

## 7. Pictures: the screenshot tour and the galleries

### 7.1 `tools/hollow_tour.mjs` (a live hive in the real game)

Command (always outside the repo):

```
node tools/hollow_tour.mjs --data /tmp/.../tour --out /tmp/.../tour/shots [--seed 4242] [--port 8792] [--keep] [--fps 6]
                           [--only air,gate,pad,frame,berth,...] [--world HollowTour] [--width 1280 --height 720 --scale 1]
```

Flow (`tools/hollow_tour.mjs`):
1. `spawn('python3', ['main.py', '--no-browser', '--port', port, '--data', data], {cwd: ROOT, env: PYTHONDONTWRITEBYTECODE=1})`
   (:45); waits for `GET /api/state` (:51).
2. Loads the save named `--world` (default `HollowTour`) if it exists, else `POST /api/new {name, seed, size: 2048, party:
   false, start: 'town', player_name: 'Camera', world: {hollow: 'always'}}` (:52-57); waits for `st.job.done && st.session` (:58-63).
   `--fps` -> `POST /api/settings {graphics: {max_fps}}` (:65).
3. Chromium with the SwiftShader flags + `--disable-gpu-watchdog` (:66-67); console errors and page errors collected
   (:69-71); the 18+ key preset (:72); `__boot.startGame()`, wait for `player.ready`, creative on (:73-77).
4. Polls `GET /api/hollow/devices` up to 120 s for a hive (`manager.py:1289-1300`: `{hive, name, x, y, z, rot, a: {gate_out,
   gate_in, pad, belts, ...}, stands, pens, devices: [{id, kind, a, f, stand, occ: [ids], st, room}]}`, `?hive=<id>` for another).
5. Shot list (:84-134): `air_day`/`air_night` (48 up, 70 back, pitch -0.62, hours 12/23), `gate` (9 out from the gate along
   the gate-centre line, 17h), `pad` (21h), **one `dev_<kind>` per kind** - the occupied one first (for berths the lowest
   tier, else the highest), framed by `facing(d.a, d.f, back, up, pitch)` = camera `back` blocks out along `DIRS[f]`
   (`[[0,-1],[1,0],[0,1],[-1,0]]`), `up` above the anchor, `yaw = atan2(dx, dz)` (looking back at it) with the per-kind
   **`CAM` table** (:98-100: `berth [3.2, 0.85, -0.12]`, `frame [3.0, 1.7, -0.1]`, `cocoon [2.8, 1.7, -0.05]`,
   `loom [2.4, 1.8, -0.25]`, `memory [2.6, 1.9, -0.3]`, `cradle [3.4, -2.6, -0.12]`, `organ [3.4, 2.0, 0.0]`,
   `dynamo [7.0, -0.4, 0.05]`, `maw` special-cased from its stand (:106-112), `echo [1.7, 1.6, -0.25]`, `vine [5.5, 1.2, -0.05]`,
   `skinvat [2.6, 1.6, -0.15]`, `rest [2.6, 1.6, -0.1]`, `nexus [4.0, 2.4, -0.25]`; default `[3, 1.7, -0.1]`), all at 13h with
   `wait: 4`; `racks_aisle` (tag berth), `hall_belt` (tag frame), `gallery`, `pen`, `ufo_sky` (sends
   `{t: 'hollow_admin', op: 'ufo_fly', pos}` and waits 9 s). `--only` matches a shot's `tag` or `name`.
6. Per shot (:135-183): noclip + fly, viewmodel off, `setPos`, yaw, pitch, `/time <hour>` as chat, `#ui` hidden; wait (180 s
   max, polling 500 ms) until the 7x7 chunks round the camera have meshes and are not dirty (all but 2) and
   `world.loading.size === 0`; send the shot's messages; wait `wait` (default 3) s; set the camera again and
   `g.env.settle()`; hide every line object (`isLine`/`isLineSegments`) unless `userData.keepInShots`, hide the player
   outline; count entities (`npcs, held, aliens, ufo, models`) and print them with the file; `page.screenshot`.
7. Prints browser errors (or "no browser errors"); `POST /api/quit` unless `--keep`; kills the server.

Measured: `--only air,frame,berth,cradle,gate --fps 6` -> 8 PNGs (`air_day, air_night, gate, dev_frame, dev_cradle,
dev_berth, racks_aisle, hall_belt`), **101 s** total (world 8.8 s; first shot 23.8 s, then 6.2-15.0 s), 99 devices in the
seed-4242 hive, `{"npcs": 55, "held": 26, "aliens": 22, "ufo": 2}` in view underground, no browser errors.

Known weakness: the occupied device is chosen from the **server's** record; the captive may not be in the world yet
(activation radius and cap), so a `dev_<kind>` shot can show an empty device (here `dev_frame` showed the occupied frame
at the edge and an empty one in the middle). For a reliable picture of a new kind with its captive, (a) use the devices
gallery and the people gallery (deterministic), and (b) in the tour wait until an entity has `last.hold.at` equal to the
anchor before shooting.

**Adding a kind to the tour**: a `CAM[kind] = [back, up, pitch]` entry (the camera sits in front of whoever it holds;
for a hanging kind `up` is negative like the cradle's; for wide machines `back` like the dynamo's 7.0); a special case
like the Maw's when the front is enclosed; extra establishing shots for new halls/decks (tagged so `--only` finds them).
With many decks, add a shot per deck from its stair head and one down each long hall.

### 7.2 `tools/hollow_devices_gallery.mjs` (no game server)

Serves `web/` itself on `--port` (default 8831) with a bare page and import map; Python prints `{blocks:
B.client_registry(), apps: [4 women's appearances]}` (:29-49). In the page: a tiny chunk world (as the Node test's),
renderer 512x384 per cell, ambient + sun, stand-in meshes for the anchor blocks by shape (`carpet`, `stool`, `chair`,
`chain`, cube, :127-135), people from `person.js` in **stock** poses (`sleep`, sit, kneel, idle, walk - the device poses
of `poses.js` are not used here, :6-9), every kind occupied at z 8 and empty at z 78, 150 m apart along x, its tile with
`ST[kind]` (:152-154), hanging kinds (`HANG = {cradle, vine}`) at y 45 under a flesh block, the dynamo over a pit, a belt
for the frame, a wall for the organ; non-holding kinds (`vine, skinvat, rest, nexus`) never get an occupant (:172).
Each kind's sheet (3 columns): occupied day; occupied hive night; night from another side; empty day; empty night;
occupied at 30 m; close look day; close look night (the berth's lid opened); occupied with the hive's power failing
(`dev.pw = 0.1`). Camera tables: `VIEW[kind] = [up, dist, elevation, bearing, second bearing]` (:253-256) and
`DETAIL[kind] = [x, y, z, dist, bearing, elevation]` (:257-260). Also `belts.png` and three panel shots
(`panel_full`, `panel_armed` - a free action clicked once - and `panel_empty`). Exit 1 if any console *error*.
`--kinds frame,cradle,panel` limits it. Measured **3 s** for two kinds and the panels.

**Adding a kind to the gallery**: `ST[kind]` (its shown state), `VIEW[kind]` and `DETAIL[kind]` - **required: without
them `const [up, dist, el, az, az2] = VIEW[kind]` throws and the whole sheet run fails** - `HANG.add(kind)` if it hangs,
an occupant placement branch if the body is not upright on the anchor (:185-196), and add it to the non-holding list if
it holds nobody.

### 7.3 `tools/hollow_people_gallery.mjs` (poses)

Static server on a free port; Python makes six women and two men (outfits without hats) and the clothes registry
(:33-53). Sheets (`--only castes,night,walk,stalker,mask,gear,cradle,holds`, `--zoom`): **`holds`** renders each entry
of `HOLDS` (:117-136: kind, `hold` fields, optional prop `pod`/`stool`/`chair`, an odd mode `'__proto__'`) from three
views (3/4, side, back) after 90 frames of `model.update` + `model.holdPlace(hold, dt)` (:209-214), framing the whole
posed body. Output `hollow_holds.png`; exit 2 on any page error. Measured **9 s**. **A new pose gets a `HOLDS` row (one
per distinct mode look) and a prop if it sits or lies on something.**

### 7.4 `tools/hollow_ufo_gallery.mjs`, `tools/hollow_ui_shots.mjs`, `tools/atlas_preview.mjs`

The ufo gallery's `tethers` and `devices` sheets show the frame's tubes, the loom's cables and the memory needles
(`--only debug` draws the frame's tubes without the person); a new kind with ropes gets a row there. `hollow_ui_shots.mjs`
draws `hollow_atlas.png` (every Hollow texture flat and tiled 2x2 and each block's item icon) - the quickest look at a new
anchor block's top, side and icon; it writes to `<repo>/.hollow_shots` unless given an out dir. `atlas_preview.mjs`
needs `python3 tools/dump_registry.py /tmp/.../registry.json` first (it writes `registry.json` in the cwd by default).

### 7.5 Measuring a picture instead of looking at it (the Display Stand's method)

`tests/test_display_stand.py:2845-2869`: in the live page, project the device's bounding box to the screen, render the
frame with the device's group visible and hidden (`r.render(scene, cam)` + `gl.readPixels` each time), count pixels that
changed by more than 24 in any channel, and take the hue of the added light over the changed pixels where no channel is
clipped. For a Hollow device the group is `game.hollow.devices.group` (the hub: `web/js/hollow/index.js:19`,
`DeviceVisuals.group`; one device: `game.hollow.devices.devAt(x, y, z).vis.grp`). This gives an automatic "is it drawn,
how big, what colour is its glow" check for a new kind in the real game (`docs/testing.md:142-146`).

### 7.6 What to look for in the PNGs (read them with the Read tool)

Silhouette readable at 3 m and at 30 m; the captive in place (no limb through a rib, a lid, a cuff), her pose neutral and
the one the contract names; glows soft (no lone speck, no strobing - check two frames of the power-failing cell); the
night shot lit only by lumen nodes and the device's own glow; nothing inside a wall in the live tour; the panel legible
(title, meters, actions with reasons) at 1280x860.

---------------------------------------------------------------------------------------------------------------------
## 8. The docs: where a device kind is written down

`docs/hollow.md` calls itself "both the developer documentation and the contract between the server
(`sentient/hollow/`) and the browser (`web/js/hollow/`). Field names here are exact." (:13-14). The style is plain
declarative English, British spelling, no marketing, field names in backticks, numbers with units ("per game hour",
"clock seconds", "m"), the hard rule stated where it applies ("(it never kills)"). A device kind is written in these
places - the Harvest Frame shown as the worked example:

| # | where | what goes there | the frame today |
|---|---|---|---|
| 1 | `docs/hollow.md` "Files" :43 and `docs/README.md:22` | the count of device kinds ("the thirteen device kinds", "its thirteen machines") | update the count (also the docstrings `sentient/hollow/devices.py:25` "The thirteen kinds", `dev_basic.py:1` "The fourteen device kinds' bones") |
| 2 | "Blocks" :55-74 | the anchor block `hdev_<kind>` with its **shape** in parentheses, the id range in the heading ("ids 452-484") | ``hdev_frame` (carpet)`` |
| 3 | "`hold.k` kinds and poses" table :114-131 | columns: k; pose; p (A = anchor cell, c = its centre, d = DIRS[f], H = height) - the pose in words and the exact body position formula | k `frame`; pose "upright, wrists clamped a little out from the sides, head lolling as `sa` rises; `sg` struggle"; p "c, y = ay + 0.0625; yaw faces d" |
| 4 | "`hold.m` (mode)" list :133-135 | every mode name the browser can receive (the browser treats unknown modes as neutral) | (shared list) - **`test_hollow_captive_mind.py:55-57` `DOC_MODES` must be kept identical** |
| 5 | "Device tiles" :137-149 | the kind's `st` keys and ranges (`frame {"gem" 0..1 growth, "gk" gem item key, "flow" 0..1, "on"}`) and what its `snap()` adds to the snapshot's `hold` ("frame `flow`/`gem`") | as quoted |
| 6 | "What the browser draws" :151-179 | one bullet: **name** (Label): the model, what animates with which `st` key, what follows the captive's joints, glows | :157-160: "an upright frame of black ribs opened outward like a ribcage ... two glistening feed tubes (tether.js) from the gland to the inner forearms; a bone chute down to the belt in front." |
| 7 | "The device panel" :181-190 | the `free` label per kind and any extra action (`halt`, `jam`) | "Unclamp her"; `halt` (stop the draw) |
| 8 | "Effects" :201-210 | any new `{"t": "fx", "kind": "hollow_*", ...}` with its fields | `hollow_gem {pos, k}` |
| 9 | "Founding" :261-262 | only if the prefill or the doctrine's preference changes | "(the doctrine's twice as often)" |
| 10 | "The device kinds (dev_*.py)" table :779-792 | columns: kind; what it does (events for her mind): rates per game hour, limits that keep her alive, outputs and where they go, the events in backticks, the panel's actions and who else may act (hive-only operations named with their function) | :782 "plasmapheresis at 5 ml/s ... stopping at 0.32 (it never kills) ... `tingle`, `dizzy` (>0.18 loss), `cold` (>0.25), `faint`, `gem`. Panel: `halt` only; the hive's Wright restarts (`Frame.restart`)" |
| 11 | castes section, the caste that tends it (:608-617 Wright, :594-606 Keeper, :618-626 Drone) | the alien job: weight, seconds, the function it calls, the "unseen" fallback | "restart a halted Harvest Frame while the power is over 0.15 ... (1.25; `Frame.restart`, 4 s - the only start there is: the panel offers `halt` alone)" |
| 12 | "The captive's mind" :800-816 | a new `ah[...]` will key the device reads (like `resist`, `shield`, `break`, `silence`) | (frame: none) |
| 13 | `docs/client.md` textures :510-530 | the anchor's sigil in the `HDEV_SIGIL` list ("the pod, the ribcage under its gland, ...") or how a non-carpet anchor is drawn | "the ribcage under its gland" |
| 14 | `docs/client.md` icons :534-537 | a new icon name if the kind gets one | `gland` |
| 15 | `docs/client.md` people and machines :566-581 | a new pose in the poses bullet, a new rope in the ships/ropes bullet | "upright in a frame"; "feed tubes with blood pulsing at the frame's flow" |
| 16 | `docs/testing.md` rows :23-36 | the suites' rows: the time and what they prove (condensed docstring) | :30 (body devices) "a frame session draws up to 800 ml, raises med.plasma to the Cantor's rotation, slows past 0.2 blood loss and never takes her past 0.32, sets a gem every 250 ml ..." |

A suite's row format (`docs/testing.md:7-8`): `| \`python tests/<name>.py [args]\` | ~<time> | <what it proves> |`, the
time the honest wall time on an ordinary machine (with variants: "~25 s (`--unit`: the unit checks alone)"), the proof
a single sentence chain of what was checked, in the docstring's words.

---------------------------------------------------------------------------------------------------------------------
## 9. THE TESTING AND DOCS CONTRACT FOR A NEW KIND

"Done" for a new device kind means every box below is ticked, every suite in section 1.4 passes on the default seeds
and on at least two more (e.g. 4242 and 1234 for the world suites), and the pictures in 9.5 have been looked at.

### 9.1 Registries the tests compare (do these first, or the suites fail in confusing places)

| # | edit | file:line | the test that notices if it is missing |
|---|---|---|---|
| R1 | append `(kind, label, shape, colour, light)` to `HOLLOW_DEVICE_DEFS` - shape decides walking: `carpet` walk-in (walkcheck passable), `chain` hanging (non-solid), `stool`/`chair` seats (solid, a wall to walkcheck), `cube` a solid machine; `light` feeds the dark-cell check | `sentient/world/blocks.py:823-838` | `test_hollow_devices.py:534` (no browser kind), `test_hive_gen.py:295-296` (not built), `test_hud.py:265-266` (textures) |
| R2 | bones: `@register class X(Kind)` with `kind, label, noun, describe, pose, touches, free_label, free_s, stasis, fed, holds, capacity, draw, warmth, exertion, conscious_floor, slots, body_at()` | `sentient/hollow/dev_basic.py` (pattern :22-60) | `test_hollow.py:149-150` (registered) |
| R3 | the full kind `sentient/hollow/dev_<kind>.py` subclassing the bones and registering over them (hooks: `st0, on_enter, tick, catch_up, bg, work, on_free, actions, act, fields, clean_cfg, vitals, snap`; flags `med_drift`, `needs_power`) - **file name `dev_*.py` directly in `sentient/hollow/`** (`load_kinds` lists only that folder, `devices.py:1222-1237`; a broken import is reported and the bones stay) | new file | `t_load` (`test_hollow_body_devices.py:275-286`, add it), the unit section (9.2) |
| R4 | the browser kind `KIND.<kind> = {at, parts(), ownGlow?, build(D, dev, v), frame(D, dev, v, f)}` | `web/js/hollow/devices.js` (contract :577-581, berth example :584-640) | `test_hollow_devices.py` sections 1-2 |
| R5 | the blueprint places it (and, if it keeps a captive, `CAPTIVE_KINDS` :49, `SLOTS` :50, `COUNTS` :52-53, `PLUS` :54-55) with a record `{id, kind, a, f, slots, stand, room}` and an `hdev` tile | `sentient/hollow/hive_gen.py` | `test_hive_gen.py` static + walk checks |
| R6 | the pose: `HOLD_KINDS`, a `holdPose` branch (and `LYING`, `HEAD` if needed) | `web/js/hollow/poses.js:23-26`, `:69`, `:91-266` | `test_hollow_people.py` (9.3) |
| R7 | the mind: `KIND_MODES[kind]` (`captive_mind.py:187-198`; missing -> `NEUTRAL` :199), `SPEC` rows for new internal modes -> a docs `hold.m` (:142-185), `EVENTS` for device events (:213-245, overrides `EV_KEY`/`EV_MODE` :246-247), `WORDS` (:251+), `PAINS` (:957-960), `P_DEVICE` persona (:1924-1950), `LINE_KIND`/`HM_OVER` (:186, :200) | `sentient/hollow/captive_mind.py` | `test_hollow_captive_mind.py` sec_modes/sec_events/sec_talk |
| R8 | the lines: `LINES["<kind>.<mode>"]` for `enter`, every mode and every event key (>= 4 `(plain, strong)` pairs, unique, <= 110 chars, only the known `{name}` fields), `THOUGHTS["<kind>.<mode>"]` (>= 3) | `sentient/hollow/captive_lines.py` | `test_hollow_lines.py` (after adding `DEVICE_MODES[kind]` :46-58) |
| R9 | the panel's client tables `DESC[kind]`, `OWN[kind]` (optional own meter), `MODE_WORDS` for new modes | `web/js/hollow/devpanel.js:18-50` | `test_hollow_devices.py` panel section (only for the frame today - add the new kind's spec) |
| R10 | the anchor's sigil `HDEV_SIGIL[kind]` (or its own drawing in `P.hdev_top`/`P.hdev_side` for a non-carpet) | `web/js/textures.js:4273`, `:4352`, `:4380` | nothing fails without it (falls back to the rest niche's sigil, :4341) - look at `hollow_atlas.png` |
| R11 | the caste's job at it (who tends it, the hive-only operation) | `alien_mind.py` / `alien_actions.py` | `test_hollow_aliens.py` `want` (:317-320) if a new action name |
| R12 | the doc places of section 8 | docs | the docs-sync guard (9.4 G6) once added |

### 9.2 Server tests (unit level first, then one smoke-world section)

Put the kind in the suite of its family (`test_hollow_body_devices.py` for procedures on the body,
`test_hollow_work_devices.py` for labour/mind/fixtures) or a new `tests/test_hollow_<group>_devices.py` built from the
same stand-ins (and give it its `docs/testing.md` row). Every kind's unit section proves, with a real woman from
`make_npc` in a stand-in hive:

| # | proof | pattern to copy |
|---|---|---|
| U1 | the full kind is registered over the bones (`isinstance(K, Mod.Cls)` or `type(k).__module__.endswith("dev_<kind>")`) and `st0` is its documented `st` | `test_hollow_work_devices.py:233`, `test_hollow_body_devices.py:366` |
| U2 | `on_enter` sets what the doc says; a session of `held()`/`run_ticks()` changes exactly the documented body fields at the documented rates per game hour (tolerances like `abs(x - 0.05) < 0.002`) and **nothing else** (`to_json()` diff, :578-584) | `t_frame`, `t_berth`, `test_loom` |
| U3 | **it never kills**: the worst case it can meet (already drained, low energy, low bone, frightened) held for at least two game days at `clock.scale = 20` stays `n.alive`, and every limit it promises holds at its peak (`max/min` tracked in `each`) | `test_hollow_body_devices.py:400-418`, `:466-477` |
| U4 | every event word it emits appears in the session (`words`), and its mind hears it at the next tick | `:391-392`, `:486-487` |
| U5 | outputs: only existing items (`I.ITEMS`), counted in `hive["stats"]`, dropped/stored where the doc says, each with its fx and fields | `:383-390` |
| U6 | the panel: `actions()` exact (labels, enabled, `why` when disabled), the safe lever works through `act()`, **every other verb returns False and changes nothing** (9.4 G2), any hive-only operation refuses the player's id and works for a hive unit, `fields()` and `clean_cfg()` with junk | `:427-449`, `test_hollow_work_devices.py:505-518` |
| U7 | `snap()` and `vitals()` key sets exactly (they reach the snapshot and the panel) | `:394-397` |
| U8 | out of the world: `bg()` on the index mirror; **one 1200 s step lands where 1200 one-second steps do** (0.01 on med, equal `st` numbers); worst values inside the limits over days from a bad start; back in the world `catch_up` makes her body agree with `sm["med"]` | `t_background` :606-712 |
| U9 | if it reads her record out of the world: loaded once, at the end (`FakeNPCs.loads`) and written back with the index's med kept | `test_hollow_work_devices.py:398-426` |
| U10 | any device reaction to the player (a twitch, a sensor, an alarm) is gated by `hollow.player_hidden(s)` - add a survival + creative pair to `test_hollow_creative.py` (Maw twitch pattern :553-567) |  |

Then in the suite's smoke world (one per suite, it is the expensive part): the kind exists in a real hive (pick a hive
that builds it), its captive is in the world with `hold.k == <pose>` and the `snap()` extras in `ents`, the player's panel
opens (`s._handle(conn, {"t": "hdev_open", "pos": dev["a"]})`), shows her vitals and the kind's actions, a forbidden verb
sent as `hdev_act` changes nothing, the device works for 400 ticks near the player, and no error came from the new module
(add its file name to the suite's `MINE`, `test_hollow_work_devices.py:31-32`, and keep the `errors._seen` filter :947-951).
Also add the kind to `test_hollow.py:149-150`, its module to `t_load` (:279-286), and its modes/events to
`test_hollow_captive_mind.py` (`scen` :304-429 for any new mode, the forced-event kind list :418, `sec_events` :517-521,
`sec_lines` :474) and `test_hollow_lines.py` (`DEVICE_MODES` :46-58).

### 9.3 Browser tests

| # | proof | where |
|---|---|---|
| C1 | builds occupied and empty, animates, disposes, no `D._errs`; attachments follow the joints they claim (copy the cuff check: an attachment's world position within 0.02 m of the joint point) | `test_hollow_devices.py` section 1 (add `ST[kind]`, a placement branch if it hangs or has several slots :194-199, the joints to `personModel` :154-174) |
| C2 | no new material/geometry per frame; every glow through `userData.dv` keys `uI/uGlowI/uInner` (or an additive instanced colour) and `toward(...)`, <= 0.25 a frame through power failing and state flips | section 1 alloc/flash (:233-259) - **keep all kinds within ~60 m of each other in the layout** (LOD frees beyond 80 m: section 10) |
| C3 | its `hdev_state` handling is the framework's (newer `v` wins) - nothing kind-specific unless it adds tile fields | section 2 |
| C4 | sound only within `SOUND_R` and only for the nearest three; stops when walked away; no node left after dispose | section 2b (add it if it sounds) |
| C5 | its panel spec renders: title, `DESC`, meters incl. `OWN`, its actions enabled/disabled with `why`, its fields; new field types (if the factory adds richer controls) each get the drag/echo/final tests of :439-450 | section 3 |
| C6 | the pose: one `pose('<k>', {m: ...})` per distinct look, with numeric assertions (lie, joint angles, motion range, face keys) in `people_checks`; unknown modes harmless (already generic); `holdLying` updated if it lies | `test_hollow_people.py:126-172`, `:442-484` |
| C7 | ropes/tubes/needles: keys and object-name counts, freed with the hold | `test_hollow_ufo_client.py:503-543`, `:705-720` |
| C8 | new fx: in the `kinds` list with junk variants; a sound helper in `helpers`; flashes <= 0.25 a frame | `test_hollow_ufo_client.py:556-597` |

### 9.4 Guard tests to add once, for all kinds (the content boundaries as executable checks)

Today these rules are enforced in code but only partly tested; with 30+ new kinds a single generic guard per rule is
cheaper and safer than remembering them per kind. Suggested home: a new `tests/test_hollow_kinds.py` (no world, < 2 s).

| guard | check | why (where the rule lives today) |
|---|---|---|
| G1 touches | for every `K in D.KINDS.values()`, every `(part, kind, inten)` in `K.touches`: `part in body.PARTS` and `not PARTS[part][5]` (intimate: `chest`, `pelvis`, `buttocks`), `0 < inten <= 1` | the framework silently drops intimate/unknown parts (`devices.py:879-883`) - a typo or an intimate part would pass every test |
| G2 levers | for every holding kind: `[a["a"] for a in K.actions(H, hive, dev, "p")] <= {"halt", "jam"}` (or the documented safe set) and for verbs `("start", "restart", "resume", "unjam", "increase", "more", "faster", "harder", "tighten", "intensify", "pulse", "punish", "draw", "drain", "on", "go", "")`: `K.act(H, hive, dev, verb, 0, player_id, None) is False` and `dev["st"]` unchanged | `devices.py:1162-1168` forwards **any** action string to `act()`; each kind is its own gate (dynamo accepts `unjam` but refuses the player inside, `dev_dynamo.py:204-212`) |
| G3 no kill | for every holding kind: a worst-case woman (blood at 0.72 of max, energy 0.05, `med` at its documented worst) held two game days at scale 20 (section 3.1 `held()`), alive; `bg()` for ten game days from the worst `med`: every key inside its documented range | "no device kills" is per-kind arithmetic; the framework kills on a body death event (`devices.py:957-960`) |
| G4 adults only | in one small world: for each new kind, `H.devices.put` refuses a 17.9-year-old woman and a man; `put_record` too | `_refuse` (`devices.py:437-453`) via `target_ok` (`__init__.py:62-67`); `test_hollow.py:253-280` checks only a frame/berth |
| G5 items not clothes | after `put` (or `intake`): no non-`cloth:` item, wallet 0, `outfit` unchanged | `units.strip_items` (`units.py:147`); `test_hollow.py:281-295` |
| G6 words | extend `test_hollow.py`'s `scan_words` (`:114-129`, today only top-level `sentient/hollow/*.py`) to every `.py` under `sentient/hollow/` recursively, and scan string literals of `web/js/hollow/*.js` and the text of `docs/hollow.md` for the same `FORBIDDEN` list (:43-45: includes `breed`, `pregnan`, `womb`, `ovar`, `fertil` - **relevant to any "farm" vocabulary**, plus `strip her`, `undress`, `seduc`, ...) | the client's `DESC`/`MODE_WORDS`/labels and the docs are scanned by nothing today |
| G7 docs sync | `DOC_MODES` (`test_hollow_captive_mind.py:55-57`) parsed from `docs/hollow.md:133-135` instead of copied; every `SPEC[m][0]` in it; every `KIND_MODES` kind has `P_DEVICE`, `PAINS`, `LINES["<kind>.enter"]`; every `DEVICE_KINDS` kind has a "What the browser draws" bullet and a row in the device kinds table | the two copies drift silently today |
| G8 registry sync | `set(D.KINDS) >= set(B.HOLLOW_DEVICE)`; every holding kind's `pose` in `poses.js HOLD_KINDS` (read the file) or `beam`/`sling`; every kind in `HG.CAPTIVE_KINDS` has `capacity` True | four registries, one name each |
| G9 neutral poses | for every pose: no joint beyond the ranges of today's poses (shoulder spread like the frame's `0.15..0.35`, hips/knees as seated or kneeling, `lie` only for lying kinds) - a numeric envelope in `test_hollow_people.py` like the Display Stand's envelope test | "device poses neutral" (`docs/hollow.md:22-23`) |

### 9.5 Pictures, before calling it done

1. `node tools/hollow_devices_gallery.mjs --out /tmp/.../gal --kinds <kind>,panel` -> `<kind>.png` (9 cells) - add
   `ST`, `VIEW`, `DETAIL` (required), `HANG`, an occupant branch.
2. `node tools/hollow_people_gallery.mjs /tmp/.../ppl --only holds` -> `hollow_holds.png` - add a `HOLDS` row per look.
3. If it has ropes: `node tools/hollow_ufo_gallery.mjs --out /tmp/.../ufo --only tethers,devices`.
4. In the real game: `node tools/hollow_tour.mjs --data /tmp/.../tour --out /tmp/.../tour/shots --only <kind>,<its hall> --fps 6`
   (add `CAM[kind]`), and read every PNG; for an automatic check use the pixel-diff of 7.5.
5. `node tools/hollow_ui_shots.mjs /tmp/.../ui` -> `hollow_atlas.png` for the anchor block's textures and icon.

### 9.6 Worked example - a hypothetical new body kind, end to end

Illustrative only (the designers pick the real devices): **the Lacrimal Still** (`still`), a reclined hood whose glass
cups draw tears at the eyes into a condenser; seated reclined like the memory loom; the face and head only (no
intimate part); the player's levers are `free` ("Lift the hood") and `halt` ("Close the cups"); the hive's Wright
restarts it (`Still.restart`); the output is an *existing* item (`lumen_cell`) every N ml.

Server registries:

```python
# blocks.py HOLLOW_DEVICE_DEFS (appended - ids are only ever appended)
("still",   "Lacrimal Still",          "chair",  (60, 70, 80),    5),

# dev_basic.py (the bones)
@register
class Still(Kind):
    kind = "still"; label = "Lacrimal Still"; noun = "the lacrimal still"
    describe = "A reclined hood of chitin; glass cups at the eyes draw tears into a condenser that sets lumen salts."
    pose = "still"                                   # hold.k (docs table + poses.js)
    touches = (("head", "pressure", 0.35), ("l_forearm", "pressure", 0.2), ("r_forearm", "pressure", 0.2))   # never intimate
    free_label = "Lift the hood"; free_s = 2.5; draw = 0.015
    def body_at(self, dev, slot, n=None):
        cx, ay, cz = _c(dev)
        return [cx, ay + 0.5, cz], yaw_of(dev.get("f", 0))      # seated reclined, like the memory chair
```

The unit section, in the body-devices stand-in (section 3.1 helpers `FakeH`, `woman`, `a_hive`, `a_device`, `put`, `held`):

```python
def t_still():
    from sentient.items import items as I
    from sentient.hollow import devices as D
    from sentient.hollow import dev_still as SL
    print("-- the Lacrimal Still")
    random.seed(21)
    H = FakeH(); H.s.player.pos = [3.0, 60.0, 3.0]
    hive, dev, n = a_hive("harvest"), a_device("still"), woman(31)
    k, ah = put(H, hive, dev, n)
    check(type(k).__module__.endswith("dev_still") and dev["st"] == k.st0(dev), "U1: the still kind is registered (%s)" % dev["st"])
    # a control twin (same seed) held in a halted still: the hive's air, the feeding and time are the same, only the
    # procedure is missing - so the difference between the two bodies is exactly what the device does
    H2, hive2, dev2, n2 = FakeH(), a_hive("harvest"), a_device("still"), woman(31)
    k2, ah2 = put(H2, hive2, dev2, n2)
    dev2["st"]["on"] = False
    worst = {"thirst": 0.0}
    random.seed(21); evs = held(H, hive, dev, n, ah, 120, each=lambda i: worst.__setitem__("thirst", max(worst["thirst"], n.body.thirst)))
    random.seed(21); held(H2, hive2, dev2, n2, ah2, 120)
    a, b = copy.deepcopy(n.body.to_json()), copy.deepcopy(n2.body.to_json())   # (to_json shares parts/organs: deep-copy it)
    moved = sorted(kk for kk in a if a[kk] != b[kk])
    check(set(moved) <= set(SL.TOUCHES_BODY), "U2: only what it says moves (%s)" % moved)        # SL.TOUCHES_BODY: the documented keys
    check(n.alive and worst["thirst"] <= D.FED_MAX + 1e-9, "U3: alive, thirst held under the feed limit (%.2f)" % worst["thirst"])
    words = [e for _, e in evs]
    check("drawn" in words, "U4: her mind hears the draw (%s)" % sorted(set(words)))
    made = list(H.logi.line)
    check(made and all(m["k"] in I.ITEMS for m in made) and hive["stats"].get("salts", 0) == len(made), "U5: outputs (%s)" % made)
    acts = k.actions(H, hive, dev, "p")
    check([a["a"] for a in acts] == ["halt"] and acts[0]["label"] == "Close the cups", "U6: the panel offers only the halt")
    for verb in ("start", "restart", "resume", "increase", "faster", "on", ""):
        st0 = dict(dev["st"])
        check(not k.act(H, hive, dev, verb, 0, "p", None) and dev["st"] == st0, "U6: no lever '%s'" % verb)
    check(k.act(H, hive, dev, "halt", 0, "p", None) and dev["st"]["on"] is False, "U6: halt stops it")
    check(not k.restart(H, hive, dev, "p") and k.restart(H, hive, dev, "w1"), "U6: only the hive restarts it")
    # (stricter than today's Frame.restart, which trusts its callers - dev_frame.py:378-391 - and is safe only because
    #  act() never routes to it; a by-check in the hive-only operation is defence in depth)
    check(set(k.snap(H, dev, 0, n, ah)) == {"cups"} and set(k.vitals(H, dev, 0, n, {})) == {"ml", "salts"}, "U7: snap and vitals")
```

and `"still"` added to `t_background`'s kind list (U8) and to `t_load` (R3). Client: `KIND.still` in `devices.js`,
`ST.still = {cups: 0.7, on: 1}` in `test_hollow_devices.py` and the gallery, `VIEW.still`/`DETAIL.still`, a
`pose('still', {m: 'endure', ey: 1})` with "seated reclined, head back" assertions like the memory loom's, `DESC.still`,
`OWN.still = ['ml', 'Tears drawn', '#9fd8ff', 'parched', (v) => v > 0.8]`, `HDEV_SIGIL.still`, a `CAM.still` in the tour.
Mind: `KIND_MODES["still"] = ("endure", "plead", "struggle", "despair", ...)` from the existing `SPEC` modes (so no new
`hold.m`, no `DOC_MODES` change), `EVENTS["drawn"]`, `P_DEVICE["still"]`, `PAINS["still"]`, `WORDS[("still", m)]`; lines
`still.enter`, `still.<mode>`, `still.drawn` (>= 4 pairs each) and thoughts (>= 3); `DEVICE_MODES["still"]` in
`test_hollow_lines.py`. Blueprint: placed in a hall with its stand in front, `CAPTIVE_KINDS += ("still",)`, built by
every doctrine/size (or the per-doctrine table of 6.6). Docs: the 16 places of section 8, e.g. the `hold.k` row and
the kinds-table row:

```
| `still` | seated reclined, head back, eyes held under the cups | c, y = ay + 0.5; yaw faces d |
| still | tears drawn at N ml per game hour while ...; thirst held under 0.45 (it never kills); a lumen salt per N ml onto the
  line (`logistics.drop_on_line`); `drawn`. Panel: `halt` only; the hive's Wright restarts (`Still.restart`) |
```

---------------------------------------------------------------------------------------------------------------------
## 10. Pitfalls (consolidated) - what a multi-level, ~45-kind factory will break

### 10.1 Geometry hard-coded in `tests/test_hive_gen.py`

| line | constant | breaks when |
|---|---|---|
| :53 | `BOX = (-10, 69)` (walker bounds in x and z) | the footprint grows past 60 + skirt |
| :254, `hive_gen.py:33` | `Y_MIN, Y_MAX = -21, 20` | decks below -21 |
| :269-272 | the column grading formula and `len(columns) == (W + 2*SKIRT)**2` | the terrace or footprint changes |
| :295-296 | every `B.HOLLOW_DEVICE` kind built in **every** one of the 30 hives | a kind belongs to some doctrines/sizes only |
| :320-325 | >= 30 spawn points, spread >= 30, **exactly two y levels** | spawn points on more than two decks |
| :352 | the dynamo's wheel volume `range(-14, -7)` | a wheel on another deck |
| :367 | a berth's foot cell `nav.node_ok(w, x+dx, -14, z+dz)` | berths on another deck |
| :469, :480, :510 | the compound `0 <= x < W`, the no-key region `2..W-3`, the comparison window `-2..W+1` | the footprint grows |
| :477 | reachable cells only at **`y in (1, -14)`**, a catwalk or a stair | more than two floors |
| :503, :538 | the deep-place kinds and the PathSearch goals | new decks (add one goal per deck) |
| :518, :525 | light box `(-8, -22, -8)..(67, 12, 67)`; 5 underground / 4 above | deeper decks, a larger footprint (cells outside the box read as dark) |
| :570-571 | header `w == 60 and d == 60 and skirt == 6` | any size change |
| :584 | slowest build `< 0.5 s` | a much larger blueprint (keep the budget, it is the founding's cost) |

### 10.2 The browser harnesses

* Only `web/js/*.js` and `web/js/hollow/*.js` are copied (`test_hollow_devices.py:503-512`, `test_hollow_people.py:52-63`,
  `test_hollow_ufo_client.py:610-619`): no `web/js/hollow/factory/` subfolder.
* Only the exact text `from 'three'` is rewritten; `test_hollow_people.py` renames to `.mjs` and rewrites relative
  imports for names matching `[a-z_]+` only (no digits, no capitals: `dev2.js`, `factoryPanel.js` break it).
* `personModel` (`test_hollow_devices.py:154-174`) has no ankle or foot joints (devices.js computes wrists from the elbows
  and ankles from the knees) - only the joints listed in 5.1.
* Layout: kinds at `x = 2 + 3*i` (:194). 14 kinds span 41 m; ~45 kinds span ~134 m - beyond `FREE_R = 80` /
  `LOD_ANY = 72` (`devices.js:26-29`): during the flash check (:254-258) far devices are hidden or freed (the watch list
  skips `!d.vis`, so they are silently not checked), and a device rebuilt as the camera passes could trip the allocation
  check. Lay the kinds out in rows within ~60 m of the camera positions.
* The fallback registry (:489-490) hard-codes the 14 names - used only when the server package fails to import, but then
  every new kind reads as "missing".
* The flash margin is thin: 0.207 measured against 0.25. Additive instanced glows add up; use `toward(..., 0.2)` or less.
* Glows under uniform names other than `uI`, `uGlowI`, `uInner` (or non-additive instanced colours) are not watched.
* `devpanel.js` shows the client's `DESC[kind]`, never the server's `describe` - two texts to keep in step.
* `test_hollow_ufo_client.py` reads its JSON from **stderr**, the others from stdout.

### 10.3 Galleries and tour

* `hollow_devices_gallery.mjs`: `VIEW[kind]`/`DETAIL[kind]` missing -> `TypeError` in `page.evaluate` -> no sheet at all.
* Default outputs inside the repo: `hollow_tour.mjs` data `<repo>/.hollow_tour` (:24), `hollow_ui_shots.mjs`
  `<repo>/.hollow_shots`, `shots.mjs` `<repo>/.shots`, `dump_registry.py` `registry.json` in the cwd. `.gitignore` ignores
  only `__pycache__/` and `*.pyc`. Always pass `--data`/`--out`/a path.
* The tour picks "the occupied one" from the server's records, not from who is in the world; it does not stub
  `AudioContext` or use the full Chromium (`docs/testing.md:113-131`) - fine for minutes, not for a long session.
* The tour's `--only` matches `tag` or `name`: `frame` also takes `hall_belt`, `berth` also `racks_aisle`.

### 10.4 Server tests and the code they test

* `devices.load_kinds` imports only `sentient/hollow/dev_*.py` (no subpackages), `devices.py:1222-1237`.
* `test_hollow.py scan_words` scans only `sentient/hollow/*.py` at the top level (`:116-118`); its `FORBIDDEN` list
  (:43-45) includes **`breed`, `pregnan`, `womb`, `ovar`, `fertil`**, `strip her`, `undress`, `seduc`, `lust`, `lewd`,
  `panties`, `thong`, `lingerie` - a "human farm" must not reach for breeding/fertility vocabulary in any string (labels,
  `describe`, lines, notices, log text).
* `test_hollow_lines.py SEXUAL` (:87-91) includes **`thigh`, `thighs`, `buttock(s)`, `bosom`, `groin`** - a line or thought
  may not mention a thigh even though `l_thigh` is a non-intimate body part to the touch rules; `NOT_GIRLS` (`girl`, `lass`,
  `maiden`), `MODERN` slang, `*actions*` and lines over `LONGEST = 110` characters all fail.
* `test_hollow_captive_mind.py FORBIDDEN` (:51-53) scans everything a captive says, thinks, remembers and her persona:
  also `intimate`, `lovers?`, `kiss`, `bedroom`, `virgin`, `caress`, `sensual`.
* `DOC_MODES` (`test_hollow_captive_mind.py:55-57`) is a copy of `docs/hollow.md:133-135` - a new `hold.m` needs both.
* `test_hollow.py:189-206`: prefill 15-45 % of capacity (+ pens), most held in devices, at least 5 kinds held - new kinds
  change capacity and the prefill mix.
* The player's panel: any action string reaches `Kind.act` (`devices.py:1162-1168`) - G2 in 9.4.
* "No device kills" is per kind; the framework turns a body death event into `npcs._death` (`devices.py:957-960`) - G3.
* `errors._seen` keys frames by **basename**: two modules with the same file name in different folders cannot be told
  apart by the `MINE` filter.
* `Body.to_json()` returns the live `parts`/`organs` dicts (`life/body.py:597-598`): deep-copy before comparing.
* `FakeWS` lists are trimmed (`del out[:3000]` past 6000, `del sent[:1500]` past 3000): an index taken with
  `sent0 = len(ws.out)` before a long section can point past messages after a trim. With more devices there are more
  `ents`/`hdev_state`/`fx` messages - collect a section's messages in its own list, or keep the window short.
* Activation is capped (72 blocks, nearest first, `MAX_ACTIVE + HIVE_EXTRA`): with more captives, fewer of a given kind's
  are in the world - choose a device near the player and call `H.activate(nid)` (`test_hollow_body_devices.py:779-781`).
* Cost grows with people in the world: today 25.6 ms a tick at 10x with 53 people; 10.8 ms a tick with the aliens'
  1200-tick run; the captive mind 0.0062 ms per held person per tick (limit 0.25); an alien's mind 0.063 ms (limit 1.0).
* `dtc` vs real time: `tick()` gets clock seconds (`acc * clock.scale`, `devices.py:893-895`); a rate that must not speed
  up with the clock (a forced line, a punishment gap) needs a real-time floor on `H.s.tick_n` (20 a real second), proven
  with a 60x clock like `test_hollow_work_devices.py:577-582`.

---------------------------------------------------------------------------------------------------------------------

## 11. Flaky spots and how to keep a check robust

| where | symptom | cause / status |
|---|---|---|
| `test_hollow_people.py:500` "a punishing crown brightens over a moment, never in a jump" | FAIL in 2 of 4 runs here (maxStep 0.071-0.072 passes; `last > first + 0.3` fails) | the crown glow's phase is `Math.random() * 6` (`web/js/person.js:797`); the last sample can fall in a trough. Fix in the test: compare the mean of the last second with the first value, or seed the phase |
| `test_hollow_aliens.py 4242` "struck, it fights back" | failed once, passed on re-run (commit message of the creative work) | stochastic fight start |
| `test_display_stand.py` "a guard who sees them..." | failed once, passed on re-run | stochastic town response |
| `test_creative.py` (not a Hollow suite) | crashes at random setting a capsule down after a reload (`nearest_standable` gives None) | also on the pre-Hollow base (2 of 4 runs) |
| `test_npc_states.py` "and they see to it", "they know it is there to put on" | fail now and then | also on the pre-Hollow base |
| `tools/hollow_tour.mjs` `dev_<kind>` shots | an empty device in the middle of the picture | the occupant not activated yet (10.3) |

The project's own rule (`docs/testing.md:64-66`): run a failing stochastic test again before chasing it, and make the
check robust rather than lucky - wait for the spot to clear, sample a peak over a run instead of one moment, set the time
of day you need. The Hollow suites follow it: peaks tracked in `each` callbacks, three attempts per mode in `sec_modes`
(`test_hollow_captive_mind.py:442`), "or wherever there was room" alternatives for orders that race other Keepers
(`test_hollow_aliens.py:382-383`), "(the hive's own beat stocks the gallery ... the orders may be there already)"
(`test_hollow_work_devices.py:855-858`). Deterministic by construction: everything in Node (fake clock), the stand-in
units (seeded `random`), the blueprint (seeded builds).

---------------------------------------------------------------------------------------------------------------------

## 12. Appendix: signatures and message shapes, quoted from the code

### 12.1 Records

Device record (blueprint -> `Devices.make`, `devices.py:352`): `{"id": "h1:frame:3", "kind", "a": [x,y,z] (world), "f": 0..3,
"slots", "occ": [nid|None]*slots, "stand": [x,y,z], "room", "st": {...}, "cfg": {...}, "on": True, "v": int, ...}`
(+ kind-own keys such as `proc`, `walk`, `held_t`, `sess`, `made`, `tray_t`).

Hold record `n.d["ahold"]`: `{"dev", "kind", "slot", "by", "hive", "t", "last", "how", "at": [x,y,z], "yaw", "m"}` plus the
mind's will keys `resist`, `shield`, `break`, `silence` and kind keys (`read`, `voice_p`, `eff`, `spent`, `walking`, `dazed`).

Tile (`docs/hollow.md:139-142`): `{"type": "hdev", "kind", "dev", "v", "f", "occ": [nid|null per slot], "pw": 0..1,
"st": {...per kind...}, "cfg": {...cosmetic...}}`; blueprint tiles start `v 1, pw 1.0, st {}, cfg {}, occ [None]*slots`.

### 12.2 `Kind` (`devices.py:99-215`) - attributes and hooks

`kind, label, noun, describe, slots, pose, free_label, free_s, stasis, fed, holds, capacity, draw, warmth, exertion,
conscious_floor, touches` (+ `needs_power` read with default True, `med_drift`); hooks with these exact signatures:
`body_at(dev, slot, n=None) -> ([x,y,z], yaw)`, `st0(dev)`, `on_enter(H, hive, dev, slot, n, ah, now)`,
`tick(H, hive, dev, slot, n, ah, dtc, now) -> [event words]`, `catch_up(H, hive, dev, slot, n, ah, dtc, now)`,
`bg(H, hive, dev, slot, nid, sm, dtc, now)`, `work(H, hive, dev, dtc, now) -> bool (shown state changed)`,
`on_free(H, hive, dev, slot, nid, n, by, how)`, `actions(H, hive, dev, viewer) -> [{"a","label","slot","enabled","why"}]`,
`act(H, hive, dev, a, slot, by, conn) -> bool`, `fields(H, hive, dev) -> [{"k","type","label","value","min","max","step"}]`,
`clean_cfg(raw, cur)`, `vitals(H, dev, slot, n, sm)`, `snap(H, dev, slot, n, ah)`.

### 12.3 `Devices` (session.hollow.devices) methods tests call

`get(dev_id) -> (hive, dev)` :306, `at(cell)` :315, `devices_of(hive, kind=None, room=None)` :321, `free_slot(dev)` :331,
`occupants(dev)` :337, `capacity(hive)` :340, `held_count(hive)` :348, `touch(dev, now=False)` :386,
`put(n, dev_id, slot=None, by=None, how="keeper", quiet=False)` :428, `put_record(nid, dev_id, ...)` :504,
`transfer(n, dev_id, slot=None, by=None)` :599, `release(n, why, by=None, conn=None, spot=None)` :670,
`release_record(nid, why, by=None)` :721, `update_held(n, dt, gh, now)` :796, `_body(n, k, hive, dev, ah, rt, dt, now)` :937,
`open_panel(conn, cell)` :1055, `panel_spec(hive, dev, viewer=None)` :1067, `on_message(conn, msg)` :1127,
`free_slot_by(hive, dev, slot, by, conn=None)` :1172, `on_block_broken(...)` :1192, `power_fail(hive, devs=None)` :1206.
Constants: `PANEL_R = 9.0`, `USE_R = 6.0`, `PUSH_MIN = 1.2`, `HIVE_ENV`, `FED_MAX = 0.45`, `CROWNED = ("loom", "dynamo")` (:41-52).

### 12.4 Messages

* Browser -> server: `{"t": "hdev_open", "pos": [x,y,z]}`, `{"t": "hdev_act", "pos", "a", "slot"}`,
  `{"t": "hdev_cfg", "pos", "cfg": {...}, "final": bool}`, `{"t": "hdev_close", "pos"}`; `{"t": "npc_interact", "id"}`;
  `{"t": "hollow_admin", "op": "hive_found", "pos": [x,y,z], "here": true}`, `{"t": "hollow_admin", "op": "ufo_fly", "pos": [x,z]}`;
  `{"t": "creative", "on": true}`; `{"t": "join", "mature": true}`.
* Server -> browser: `hdev_open` (12.3 `panel_spec` fields; `"refresh": true` on re-sends), `{"t": "hdev_state", "pos",
  "tile"}` (newer `v` wins; `tile: null` = gone), `{"t": "fx", "kind": "hollow_*", ...}` (docs/hollow.md:203-210),
  `{"t": "chunks_refresh", "list": [[cx, cz], ...]}`, `{"t": "notify", "kind", "text"}`, `ents` snapshots with `hold`.
* HTTP: `GET /api/hollow/devices[?hive=id]`, `/api/hollow/debug`, `/api/hollow/hives`, `/api/hollow/ufos`
  (`manager.py:1276-1300`); app: `/api/state`, `/api/saves`, `POST /api/new`, `POST /api/load {dir}`,
  `POST /api/settings`, `POST /api/quit` (`sentient/app.py:245-330`).

### 12.5 Test helper signatures worth copying

* body stand-in: `FakeH(wright=True)`, `woman(seed=3, nid="c1", age=30.0)`, `a_hive(doctrine="harvest")`,
  `a_device(kind, a=(0, 60, 0), did=None)`, `put(H, hive, dev, n, slot=0) -> (k, ah)`,
  `held(H, hive, dev, n, ah, secs, slot=0, each=None) -> [(t, event)]` (`test_hollow_body_devices.py:124-210`).
* work stand-in: `fake_h()`, `hive_rec(H, hid="h1", **kw)`, `dev_rec(hive, kind, i=1, slots=1, a=(0, 60, 0))`,
  `person(nid, sex="f", age=30.0, town_id=None, seed=1, first=None)`, `index_of(d, **kw)`,
  `hold(H, hive, dev, d, slot=0, by="a1") -> (n, ah)`,
  `run_ticks(H, K, hive, dev, n, ah, secs, dtc=5.0, slot=0, before=None, real=None) -> [events]`
  (`test_hollow_work_devices.py:133-222`).
* mind stand-in: `person(H, nid, rng, town="t1", **tags)`, `put(H, n, kd, days=1.0, by="a1", st=None) -> (dev, k)`,
  `alien(H, nid="a1", desig="Vel-Kae", caste="keeper")`, `run(H, n, dev, kind, secs, setup=None, events=None, modes=None,
  signs=None)`, `scen(n, H, kd, mode) -> (setup, events)` (`test_hollow_captive_mind.py:221-429`).
* world: `join(app, around=4) -> (s, conn, ws)`, `ticks(s, n)` (`test_hollow.py:74-95`); `load(s, x, z, r=4)`,
  `set_hour(s, hour)` (`test_hollow_aliens.py:58-75`).
* walk: `World(hive, doors_shut=())`, `nav_reach(world, start, keys=True, edges=None)`, `back_reach(edges, goal)`,
  `walkcheck_reach(hive, start, doors_shut=()) -> (R, st, world)`, `light_map(world, lo, hi)`, `targets(hive, plates=True)`
  (`test_hive_gen.py:67-445`); `walkcheck.reach(bp, start, ground) -> (seen, st)`, `walkcheck.check(bp, ground=None)`.

### 12.6 The commands, in one place (run from the repo root; worlds and pictures outside it)

```
export PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/claude-0/s/700943689241/scratchpad/factory/tmp
python3 tests/test_hollow_devices.py && python3 tests/test_hollow_lines.py && python3 tests/test_hollow_ufo_client.py \
  && python3 tests/test_hollow_people.py                                   # < 4 s together: after every client edit
python3 tests/test_hollow_work_devices.py --unit; python3 tests/test_hollow_captive_mind.py --no-world   # ~2 s
python3 tests/test_hive_gen.py                                             # 40 s: after every blueprint edit
python3 tests/test_hollow_body_devices.py; python3 tests/test_hollow_work_devices.py; python3 tests/test_hollow_captive_mind.py
python3 tests/test_hollow.py; python3 tests/test_hollow_aliens.py; python3 tests/test_hollow_creative.py
python3 tests/test_hollow_holds.py; python3 tests/test_hollow_ufo.py; python3 tests/test_hollow_town_watch.py
python3 tests/test_hud.py --no-browser                                      # textures and icons
node tools/hollow_devices_gallery.mjs --out <dir> --kinds <kind>,panel
node tools/hollow_people_gallery.mjs <dir> --only holds
node tools/hollow_tour.mjs --data <dir> --out <dir>/shots --fps 6 [--only <kinds>]
```
