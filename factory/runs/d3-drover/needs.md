# d3-drover: needs

## For everyone
1. An entry gate on `body.*` or `mind.*` is always False out of the world. Tested at f43b66c with kindspec.test: `[["med.tone","<",0.55],["body.energy",">=",0.4]]` with tone 0.3 gives False without a body, True with energy 0.9.
   From reading alloc.py and cantor.py, not run: only the Heart waives such clauses (`waive=` of K.context), the Cantor's greedy does not, so a kind gated on energy is never staffed in a hive nobody is near.
   Proposed: the greedy passes the same waiver for a woman out of the world. Until then a row can write the clause as `{"any": [...]}` with a branch for her.
2. No server file sends `hollow_jam` (grep over sentient/hollow/*.py: 0 hits); fx.js plays it. economy.sabotage only sets the flags. A kind with a jam sends it itself through dev_cradle.fx, or economy.sabotage does it once for all.
3. tests/test_hollow_controls_fuzz.py takes `--kinds <key>`, not `--kind`.

## Contract change proposed for drover (integration 2.2)
One more `st` key, `rest`: six entries, null for a walker, the world angle for a sitter. Without it a sitting woman is drawn at `A(t) + s * 60 deg` and slides along the floor with the boom. Reasons and the whole rule: design.md section 3.
