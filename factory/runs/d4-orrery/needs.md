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
