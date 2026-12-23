# WP-31, half two (wp31r): the per-kind runner - report

Branch `fp/wp31r`, worktree `.claude/worktrees/fp-wp31r`. (Draft: the numbers marked @ are filled in from the last runs.)

## What is there

* **`tests/test_hollow_kind.py`**: `--kind <key>[,<key>]`, `--only U3,U8`, `--live`, `--all`, `--list`, `--world [--keep DIR]`, `--self-test [--world]`,
  `--respec`, `--jobs N`, `-v`; `FUZZ_SEED=<n>`. The generic suite of plan WP-31 (U1-U9, U-E, U-W, U-C, U-M, G1, G4, G5), two checks more that the
  coordinator's notes and LESSONS 110/111 asked for (MIND: her words as they are written, asked of the suites that own the rules; U-S: at its stops,
  eased, and once a hand stopped it nothing goes on with her and no act of the player's sets it on her again), and then the kind's own file. Nothing in
  it names a kind: it reads the KindSpec row, the Kind hooks, the chores and the layout's specs.
* **`tests/kinds/__init__.py`**: what a kind's own file is written against (`ctx`, `Bed`, `Her`, `Panel`): a stand-in factory hive with one such machine
  in it, the real `Devices`, economy, panel engine, logistics and captive mind, every multiplier at 1.0 and held there. `tests/kinds/_mind.py` (MIND),
  `_world.py` (the real session), `_broken.py` (the broken copies), `specs.json` (the layout's own specs of every kind, by `--respec`).
* **The interface** is written up in `runs/wp31r/interface.md` (second version).

## Commits

@

## Acceptance (plan, WP-31, the runner's half)

@

## How each check is proved

@

## Findings in the kinds and the framework (not mine; nothing was changed there)

@

## Deviations and decisions

@
