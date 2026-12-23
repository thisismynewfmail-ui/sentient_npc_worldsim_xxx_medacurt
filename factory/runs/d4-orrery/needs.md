# needs: d4-orrery

## For the coordinator (Dec 23)
- `fp/wp28` (3fcfc27) was cut over a line that carries main's "The Breeder" (sentient/sim/breeder*.py, web/js/breeder*.js) and 100+ tracked `.pyc` files. That machine is sexual and
  reproductive by its own docstring; decisions.md boundaries 1, 3 and 5 rule such things out of the Hollow, and its commit edits hot files the Hollow uses (web/js/person.js, hollow/fx.js,
  hollow/chores.js, tests/test_hollow_work_devices.py). factory-next does not have it. This package does not merge fp/wp28 and uses nothing of it. Proposal: take WP-28's own work through fp/wp28-b2 only.

## The panel suites' stand-in kind is registered under the real key `orrery` (tests/test_hollow_panel.py:471, tests/test_hollow_controls_fuzz.py:103; owner: the panel framework's package)
- What happens: `test_hollow_panel.py` puts its own class in `devices.KINDS["orrery"]`, and `test_hollow_controls_fuzz.py` lists `orrery` among STANDINS. With the real Haem Orrery registered, every
  "--kind orrery" run of the fuzz suite (and of the devkit's gate.py, which loads it) tests the stand-in, not this kind, and skips U-EXP for it: green runs that prove nothing.
- Reproduction: register the kind, run `gate.py --kind orrery`: the exposure reads 230 ml and `ret` is never offered; this kind's own exposure says something else.
- Proposed fix: rename the stand-in to `tk_orrery` in both files (`sed 's/"orrery"/"tk_orrery"/g'` in test_hollow_panel.py; the one STANDINS entry in the fuzz suite).
- Until then: this package is tested against copies of the two suites with that rename (nothing of it is committed here).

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
- Smaller: `hollow_where` is counted among the effects; `--world` is not there yet.

## Pins that a first live factory kind breaks (owners: the suites' packages)
- tests/test_hollow_factory_client.py: "every holding kind's pose is in HOLD_KINDS" - the harness does not import `poses_all.js`, so any new live pose is missing. Fix: import it.
- tests/test_hollow_minds2.py: "no factory kind is live yet". Fix: drop the line or list the live kinds.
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
