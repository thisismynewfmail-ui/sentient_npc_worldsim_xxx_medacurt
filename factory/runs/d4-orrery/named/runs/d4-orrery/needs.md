# needs: d4-orrery

## For the coordinator (Dec 23)
- `fp/wp28` (3fcfc27) was cut over a line that carries main's "The Breeder" (sentient/sim/breeder*.py, web/js/breeder*.js) and 100+ tracked `.pyc` files. That machine is sexual and
  reproductive by its own docstring; decisions.md boundaries 1, 3 and 5 rule such things out of the Hollow, and its commit edits hot files the Hollow uses (web/js/person.js, hollow/fx.js,
  hollow/chores.js, tests/test_hollow_work_devices.py). factory-next does not have it. This package does not merge fp/wp28 and uses nothing of it. Proposal: take WP-28's own work through fp/wp28-b2 only.

## tests/test_hollow_panel_kind.py --kind orrery: 3 lines "never offered", varying from run to run (owner: the panel framework)
- Its world comes from the fuzz's Walker, which `tire()`s the woman at random, so the machine rightly ends the draw itself and `clamp` is not on offer; the device's tray is empty, so `flask` is not;
  and an `override` tried early lets her out before the later steps of the release.
- Proof (scratch copy: no tire() for this device, tray {"haem": 2}): clamp, ret and flask are offered and answered; one run of three is all green, the other two miss only the last steps because of the override.
- Proposed fix: a rested woman and a kind-supplied rack for that suite, the override tried last.

## A live kind whose kspec row names feelings breaks two purity checks (sentient/hollow/kindspec.py:958; owner: kindspec)
- `_event` imports life.mind for EMOTIONS as soon as a row has a mind event with a feeling; test_hollow_registry ("kindspec in a clean interpreter") and test_hollow_cantor2 ("purity: alloc") then see
  sentient.life and sentient.core loaded. Both green on factory-next, which has no such live row. Fix: keep the names of the emotions as a constant in kindspec and compare it with life.mind in a test.

## tests/kinds/__init__.py, Bed.let_out("transfer") with others=ctx.CARE (owner: the per-kind runner's package)
- It moves her to the first device with a free place, which can be the vine; the vine "holds nobody", the transfer is refused and she stays. Reproduction: `ctx.bed(others=ctx.CARE)`, put, `let_out(her, "transfer")`.
- Proposed fix: pick `to` among kinds whose row `holds`. This package's checks use a bed without neighbours for it.

## economy.LOOT["haem_flask"] is ("stock", ...): a flask is taken out of the bank, never off the Orrery's rack (sentient/hollow/economy.py:159; owner: the economy package)
- Reproduction: tray {"haem": 1.4}, bank 8.0, `take_loot(..., "take:haem_flask:1")` -> bank 7.0, the rack still full.
- Proposed fix: ("tray|stock", "haem", 1.0), as clot_silk and serum_vial.
- Worked around: Orrery.do_flask takes the flask off the rack itself (panel.Done(items=...)), tagged and counted as loot; it becomes redundant with the fix and can go then.

## The Orrery live leaves the looms emptier (sentient/hollow/alloc.py; owner: the allocator) - a real effect, for the coordinator to decide
- `tests/test_hollow_ground.py` days, seed 3: with this kind live "somebody at the looms" is 12 of 37 looks (medium harvest) and 10 of 37 (medium archive), 15 wanted; both pass on factory-next (19 and 16; same at 46b0af4).
- It is systematic. Ten seeds each, mean loom looks of 37: harvest 16.7 -> 11.6, archive 13.3 -> 9.1. Lowest bank: harvest 0.06 -> 0.09 (both under the 0.6 wanted), archive 0.37 -> 0.27.
  About half a woman lies in an Orrery at any time; likely (not proven) cause: the same rested women, who need recovery afterwards.
- The base is under the 15-look mark itself on 2 of 10 harvest and 7 of 10 archive seeds, so the margin was thin before.
- Proposed fix: the allocator's weight of haem against bolts while the bank is full, or the suite's floor with this kind live. Nothing in this package's row was bent for it.

- `test_hollow_ground.py` run whole shows 7 and 0 looks: its `locks` / `chosen` sections leave `devices.KINDS` changed for `days`. `--days` alone gives the true 12 and 10. Fix: put KINDS back.

## tests/test_hollow_kind.py + tests/kinds/__init__.py (now in factory-next): U-E cannot see this kind's haem
- `Bed.goods` counts trays through `logistics.pipeline`, which leaves out FLUIDS (haem, ichor, gel). This kind's rack is a tray of haem, so the first three units read as nothing: "off by -100.0 %".
  Fix: add `self.tray(res)` for `res in LG.FLUIDS`. With that line the rate is measured.
- `NOMINAL` holds no perfusion: the bank full of haem gives x 1.15. Fix: hold the haem bank where perfusion is 0.5. With both patches (scratch copy): 0.58 a game hour, exact; DIM x 0.75 and SHED x 0.367 ok.
- Four more lines then turn red for the runner's own reasons: `meet`/`pin` set blood loss, consciousness, pulse and `ah.drawn` before the body's step, which recomputes them (a pin of 140 beats is 124 when the
  machine reads her), and "half the salt" is measured over 30 hours in which the session ends. Own checks prove the five stops make no haem; by hand, half salt makes exactly half.
- Repeated in the repair round with both patches: haem 0.58 exact, DIM x 0.75, SHED x 0.367, half salt 0.287.

## Pins that a first live factory kind breaks (owners: the suites' packages)
- tests/test_hollow_factory_client.py: "every holding kind's pose is in HOLD_KINDS" - the harness does not import `poses_all.js`, so any new live pose is missing. Fix: import it.
- tests/test_hollow_chores.py: `Bd["named"] == 0` (no kind with service points), and "no hand over the footprint" for `collect` at this kind's named point, which lies on the machine. No hand comes nearer
  to her than 0.330 m (0.3 allowed). Fix: leave jobs with a service row out of both lines.
- tests/test_hollow_safety.py: "every v2 table offers only wave 0's verbs"; "no verb named for harm" lists `clamp`, which panel.PART_WORDS allows as a release; "nothing changed" compares the whole `st`
  and sees the lock's clue the panel itself writes when opened (no act, no free reached the kind); "each refusal is counted" loses the dynamo's key because devices.REFUSED keeps 500 keys and the run now makes
  over 500. Fix: read PART_WORDS, leave `st.clue` out, clear REFUSED before that check.
- tests/test_hollow_controls_fuzz.py: S4 calls `economy._fail`, which does not exist (red on the base too); F-8 wants the stand-ins' dials even with `--kinds orrery`.

## Smaller
- economy.apply_effect / take_loot tag an effect with the player's id in creative mode too (F-6). No alarm and no record on the device follow. Fix: skip `by` when alarm.hidden(H, by).
- FLUID_FRAG multiplies `uFlow` by the clock: any kind that eases `uFlow` makes the pattern jump, and a broken machine (no frame()) keeps flowing. This kind adds up a phase; its rings change by 5 pixels in
  half a second when broken, 0 when unpowered, stopped or jammed. Fix: a phase uniform.

## Repair round 2 (factory-next 90af7d5a)
Settled by factory-next since: U-E and the rack of haem, `--world`, economy._fail in the fuzz, HOLD_KINDS, the named service points, kindspec's import, panel_kind's "never offered", the safety pins.
- tests/test_hollow_kind.py `spared` (U-S; owner: the per-kind runner): `bring` sets a vital once and then runs a second; the body's own step comes before the machine's and mends it (loss 0.12 -> 0.1196, consciousness
  0.588 -> 0.638, pulse 131 -> 106.7), so the stop no longer holds when the machine reads her. Reproduction: probes/us.py. Fix: bring the rule about again right before Kind.tick, as probes/us2.py does; then all U-S lines are green.
  Also there: "after the player's speak: body.hr 77.19, 76.96 without it" compares a pulse with a tolerance of 0.005; a voice moves a pulse by more.
- same file, U5 "the ledger counts 0.0000 made, and 0.0000 came home": the haem bank is rounded to four places a beat while `tally` adds up unrounded, a residue of about 1.7e-5 a game hour against made 0 (everything stands in the
  rack). Reproduction: probes/u5.py. Fix: an absolute tolerance of 1e-3.
- `test_hollow_ground.py --days`, seed 3: factory-next alone is red too. With the Orrery live the lowest bank is 0.05 (archive; 0.50 without), 0.45 (harvest; 0.6 or more without), 0.35 (labor; 0.57 without). Cause not traced.

## Repair round 3 (factory-next 3076f61c)
- **BOUNDARY, for the coordinator and the owner: main's new people (web/js/folk/) look very young.** Large square heads, big low eyes and a short, slight trunk: a woman of 41 and 1.92 m still reads young, and a small one with twin tails
  reads as a child, though her record says 28. In a town that is a style; held in a machine of the Hollow it breaks the sense of dark.md section 2 rule 3, whatever the age in the data. It touches every machine that holds somebody, not this one alone, and no kind's
  file can cure it. Proposal: held people get visibly adult measures (smaller head, longer trunk, an adult face), or the Hollow keeps person.js's older figure, before anything with the new figure is shown or shipped. Seen in out/d4-orrery/r5/states/orrery.png.
- **A skirt leaves her legs bare in every machine that leans her past 0.5 rad** (web/js/person.js, `turned = ... Math.abs(ht.rx) > 0.5`: then `lap` is off and the cloth falls away under her legs; dark.md section 2 rule 2). Orrery cured by leaning 0.47 at most. `recline: 0.52` stands in pose_mindseye.js and
  pose_orchard.js; any kind that sends `hold.rc` over 0.5 is the same. Fix: `turned` only from about 0.9 for a seated pose, or no lean over 0.5.
- `tools/hollow_devices_gallery.mjs:248` and `runs/devkit/demo/look/_device.mjs:23` still have H = 128 (the world is 192 high): every sheet shows no machine at all, and the tool exits 0. Fix: H = 192. The gallery also never imports `/js/folk/index.js`, so it draws people the game no longer draws.
  `runs/devkit/demo/look/_mods.py` copies only web/js and hollow: person.js needs weapons, kit, fauna, folk, android too. Working copies: runs/d4-orrery/tools/ (game_gallery.mjs, state_gallery.mjs).
- `tests/test_hollow_people.py`, FIT_JS never imports `./folk/index.mjs`: the fit is measured on the old figure. runs/d4-orrery/tools/folkfit.py measures the game's (model._boxes, the drapes' triangles). drover, lexicon, inmost, murmur and ganglion are red there on factory-next itself.
- same suite, "the crowd's figure within 2 cm of the live woman": 13 to 37 cm off for every kind on factory-next alone; the crowd still has the old figure's measures.
