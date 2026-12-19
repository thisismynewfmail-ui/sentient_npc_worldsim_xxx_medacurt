# PAUSED for testing (Dec 19, 2026)

The owner paused the factory build so that what is finished can be tested. This branch holds every package that was
built, adversarially verified, repaired and merged (the trunk `factory`), plus `main`'s own newer commits, with every
suite run on the result. Nothing unfinished is in it.

## What is in this branch

Groundwork for the underground factory (the 33 new devices come after it, in waves):

- **Three-deck factory hives** (generator v2, WP-02 + WP-14): a new hive in a normal game grows as the three-deck
  factory - halls, stairs and wells, every one of the 33 new kinds' places reserved in every hive, routing on the decks,
  the hive's layout sent to browsers. The 14 existing devices are installed in it and crewed as before.
- **Adults only, everywhere** (WP-02, WP-14 and the travel hand-off): no one under 18 is routed into, set down in or
  led into a hive - by following the player, by fast travel, or by walking to a noise or a call for help.
- **The device framework v2** (WP-13 + WP-20): device records and the v2 tile (looks, slot cells, geometry, deck power,
  consoles); an old save migrates (its hives stay v1 hives and keep working).
- **The economy core, allocator and background simulation** (WP-05, WP-06, WP-17), **logistics v2** (WP-15) - built and
  proved on stand-in hives; they switch on in real hives when the ledger is wired (WP-30, not yet built).
- **The panel engine and the new device panels** (WP-11, WP-12) - built and proved; the game uses them once WP-21 wires
  them in (not yet built); until then the devices keep their current controls.
- **The browser**: the client split (WP-07), the part library and its art pass - bone, chitin, flesh and resin
  materials (WP-10, WP-10b), the renderer manager v2 with levels of detail and batching (WP-18), people v2 - looks,
  stand-ins and the cheap crowd far away, garments drawn whole, faces from her state (WP-19), the v1 devices' boundary
  fixes (WP-08, WP-09: the Memory Loom clears every head, the Hush Cradle open, the echo seated).
- `main`'s own commits since the last merge: the F6 inventory panel (your inventory under theirs, drag between them,
  Take everything) and the display stand's Shock interval.

## What is not in it yet (in progress when the build was paused)

The economy closer (the background tiers at their design cadence), WP-16 (growth and decline), WP-25 (decks, conduits
and the per-deck map in the browser), WP-26 (chores, effects and sound), a redraw of the v1 Lithic Cocoon (it still shows
a woman inside an amber pod - the redraw makes it an open frame), independent re-checks of the latest repairs; then
WP-21 to WP-32, the six device waves (the 33 new devices) and the integration (tuning, full-world tests, performance,
the visual tour, docs).

## Known issues

- `tests/test_hollow_plan_msg.py`: one check of hive growth's block writes ("place_blocks into a loaded chunk still
  waiting for its stamp") fails about two runs in five: the write finds its cell already holding the block the test
  expected to change - the test's prediction of the stamp, or an ordering in the stamp; under investigation. Growth is
  not used in a normal game yet.
- `tests/test_display_stand.py` (an older suite): "a guard who sees them goes for the captor" and "a wall opened: they get
  out" fail now and then under machine load - seen on the trunk as well as on this branch; with its server checks alone
  this branch passed 3 of 4 runs and the trunk 2 of 3. Its browser half crashes in the build container for lack of
  memory on every tree (main's too) - run it on your machine.
- `tests/test_hollow_capsule_place.py` (main's own, with the F6 inventory commit): "pinned exactly where the device holds
  her" fails - on main itself too, before this branch; the feature is main's (J at a Hollow device with a capsule).
- `tests/test_hollow_aliens.py` seed 777 sections 2 and 5 and seed 4242 section 8 fail with some hash seeds (the castes'
  timing; WP-23 owns them); `tests/test_hollow_captive_mind.py`'s 30-second mode check (WP-24).
- Far away (where the browser draws the cheap crowd), the giant wheel's three walkers may be drawn on the wrong sides:
  the browser's seat table and the server's walker cells disagree. Up close each woman is drawn where she is. Being
  re-checked.
- main's F6 "Take everything" also moves the clothes a person is wearing into the player's pack. That is main's own
  feature and was left as it is; inside the Hollow it would go against the rule that clothing is never taken.

## Fixed while merging main in

- main's display stand gained a Shock interval; the setting was being written onto v1 hives' gallery stands, which
  changed v1's frozen output (all 34 pinned digests of `tests/test_hive_v1_pin.py` - on main itself too). v1's stands now
  keep the settings v1 was frozen with (a stand fills the new one with its default, off); generator v2's stands take
  every current setting. A Hollow's stand never shocks (`display_cfg.hive_clamp`, like its neutral pose and no waist band).

## How the build resumes

`docs/factory-build/README.md` (the resume kit) and `docs/factory-build/STATUS.md`; the stopped jobs and how to restart
each are listed there. Every unfinished package's work is on its backup branch `claude/bold-tesla-5qkxg2-wip/<package>`.
