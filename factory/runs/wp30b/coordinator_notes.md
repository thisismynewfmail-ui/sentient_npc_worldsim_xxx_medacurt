# Coordinator notes: WP-30b Wiring, part two (FRAME, I-E): the crews, their chores, the recovery wing, and the hive at full size

## Your base
`factory-next` after `wp30` (part one: the v2 beat, founding, messages, thefts, travel), `wp23` (castes v2, `chores.py`) and `wp28` (the floor, `tended`, recovery, med v2) are merged into it. Where a neighbour is still in its last
checks: build against its interface note, not against accidents of its code; before your final acceptance runs `git merge --no-ff factory-next` (signed), resolve, re-run what the merge touched. owncheck with `--base factory-next`.
Read first, in this order: `runs/wp23/interface.md`, `runs/wp28/interface.md`, the hand-off sections of `runs/wp23/report.md`, `runs/wp28/report.md`, `runs/wp30/report.md` + `needs.md` + `notes.md`, plan.md "### WP-30", audit D1, F1, F3, B6, B-EQ
(`design/audit.md`), economy_minds.md 8 and 10, decisions.md.

## Your brief
Part one made the factory's ledger run in the real game. You make its PEOPLE live in it: whoever walks into a hive must see a factory that is worked - Drones hauling crates up the stairs, Wrights bracing, bleeding and mending machines, Keepers walking
their rounds, fetching a woman a machine let go, calling others by the peal - every one of them for a cause he can find, none of it a loop played for him, and the same hive must go on in the same way when nobody looks.

You are now the one owner of `sentient/hollow/manager.py`, `hooks.py` and `tests/test_hollow_factory_world.py`; one-line touches in `devices.py` (the index) as the interface notes give them. Other files: findings go to their owners through
`runs/wp30b/needs.md` with file, function, reproduction and the fix you propose (a wiring fault is yours; a wrong number in economy / cantor / logistics / chores is theirs, with your measurement).

1. **Crews.** `manager._people` (gen 2) -> `chores.crews_v2(self, hive, rng)` exactly as `runs/wp23/interface.md` section 1 says (order, `home`, `deck`, the index entry's `hcaste`, `hdeck`, `hhome`; totals 24 / 35 / 46). Saves of v2 hives founded before it:
   topped up once, to the crew their size should have, by arrivals that have a cause (a ship, the crown's growth), never by people appearing in a room somebody is looking at.
2. **The chore index.** `Devices.touch(dev, now=False)` -> `chores.on_touch(self.H, dev)`; `chores.forget(H, hive)` wherever a hive's record goes (unload, an admin's removal, shutdown); `Devices.chores_open` if anybody reads it. Prove that no chore is lost
   and none is done twice between the seen hand and the unseen one.
3. **The snapshot**: `tend`, `called`, `band` as the notes give them; at no cost when absent; the delta sends a chore once. Check on the wire (a recorded client) and in the browser (the unit's tool in its hand, at the service point, the gesture
   changing the machine's look when it is done).
4. **The floor and recovery in a live hive** (audit D1): a woman let out by the floor, a dark deck or her session's bound is `tended`; the order `failing...` (prio 3) is served by a Keeper of ANY deck before everything else he does; she arrives in a recovery
   device; nobody retakes, lashes or crowns her on the way; the guard ends when it should. In the world and out of it, near and far, with every Keeper busy and her deck in SHED (D1(d)'s world part, as a test). Injuries at work (wp28 section 5) end in
   the recovery wing (the cradle until the Arbour lives).
5. **Taking and settling**: a newly taken woman comes in by the ship or the Maw, is led to her place by the deck's Keeper along the stairs, is asked for by the Cantor's plan - not set down in a machine by the code - whenever somebody is near enough to
   see it. Prefill at founding stays (nobody saw it).
6. **What the player does has consequences in the crews**: a sabotage nobody saw is found by the next service round (`alarm.found`), a thing taken from a tray is missed, a Wright turns a dial back, a Keeper who sees an open latch closes it - each through
   the code WP-23 built; you prove that it happens in the real world with a real player's messages, and what the panel's log then says is true.
7. **Creative mode**: an invisible creative player changes nothing in what the crews do (tests of WP-30 one and test_hollow_creative.py's pair, now with live crews).

## The world test at full size (`tests/test_hollow_factory_world.py`, heavy lane; the quick part <= 5 min, the rest behind `--full`)
* A small and a large v2 hive (v1's kinds live, the factory's stubs still not live; the closers of the waves run the same test with theirs), 2 game days at 40x, the player on each deck in turn: the ledger settles; castes are seen working on all three
  decks; every chore that opened was done or has a reason; no unit stands still for more than a game hour without one; a growth completes in an alcove; the four messages arrive.
* **Watched and unwatched twins** (B-EQ): staffing within 10 %, stocks within 15 %, the same chores done within 15 %, nobody better off for being looked at.
* **Three v2 hives close together, the player inside one** (B6): near beat <= 8 ms max, far <= 12 ms, in CPU time, with the crews alive; and what a tick of the whole world costs (the server must hold its 20 ticks a second at 1x with the player inside a large hive).
* Save and reload in the middle; the same hive three game days unloaded and back.
* `errors._seen` empty, nobody dead, no hard mark held, no one under 18 inside a hive's extent at any sample, no order older than its limit, no two women promised one place.
* **A log of the day**: the test writes a readable chronicle of one deck for one game day (who did what to which machine and why) into `runs/wp30b/chronicle_<size>.md`. READ it as a storyteller would: does cause lead to effect, does anything repeat like a clock,
  does anybody do something senseless? Fix what is wiring; report the rest.
Then play it yourself on the real server (as `tests/smoke_server.py` and part one's notes show): walk a shift behind a Keeper, behind a Drone and behind a Wright, watch one woman from the intake to her first machine, sabotage something and wait
for it to be found. Write down what you saw.

## Common
Emergence is the point (the owner: "ALL BEHAVIORS MUST BE EMERGENT AND ALL FINE-TUNED TO BE PERFECTLY ORGANIC AND EMERGENT AND DYNAMIC AND SYNERGISTIC ... SENTIENT MEANS SENTIENT"): causes visible and chained, nothing scripted, teleported or faked.
Content boundaries (decisions.md) override everything. Heavy world suites through hrun heavy (never more than one at a time yourself), Python always `PYTHONDONTWRITEBYTECODE=1 python3 -B`, commit each working step at once (signed), report.md current as you go.

## Added 11:00 UTC (creative mode, F-6; checks of the Tally)
- `sentient/hollow/manager.py:1369` (`escaped`) raises the hive's alarm by 0.2 also when a hidden (creative) player freed her, and a woman's `missing` count later calls the hive's people: whatever the hidden player does raises nothing, later either (store with the deed whether he was hidden). Prove it for every release, sabotage and loot verb of all 47 kinds.
