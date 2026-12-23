# WP-D4.3 `thorn` (Fever Thorn) - builder's notes and checklist

Worktree .claude/worktrees/fp-d4-thorn, branch fp/d4-thorn (from factory-next f43b66c). hrun tag: d4-thorn.
My seven files only (allow.txt). Out: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn/

## Checklist
- [x] coordinator_notes, EARLY_START, decisions, plan 0-0.4 / 2.0 / D4, design rows
- [x] kindspec.py, devices.py, Body.tick, dev_frame, dev_basic, dev_cradle
- [x] panel.py (Controls API), panel_math (thorn), economy.py (made/put/draw/sabotage/loot), alloc/cantor press at peak
- [ ] logistics trays, chores (units.py), captive_mind, klines loader, background, stand hive, suites
- [ ] client: kinds_common, biomech, bmat, poses, standins, galleries
- [ ] design.md
- [ ] draft kspec / dev / klines / checks / client / pose / docs
- [ ] stubs landed -> ff, lay drafts, commit step by step (signed)
- [ ] pictures read, live=True, acceptance, owncheck, report, doc_delta, builder_report.json

## Facts found while reading
- `med.plasma in > 0` makes the Thorn a DRAW kind for the Cantor: its entry always holds draw_h >= 24 (alloc DRAW_RULE),
  whatever the visit (dose or press); `_cand` counts every stay in a draw kind as a draw (cs["draw"]).
- Cantor press: `_plan_thorn` reads med.dose {t, peak, n, press, bar}: needs dose.t, not dose.press, not dose.bar;
  |now - peak| <= 12 gh -> appointment why "press" prio 2 through the row's own `entry` gate (no own gate).
- DSL paths of the dose: med.dose.n, med.dose.bar, med.dose.h (hours since dose.t), med.titre. No med.dose.press/peak path.
- exit rules: ctx["ah"] is None out of the world -> tell a dose stay from a press stay by med.dose.h, not ah.*
- `_v_state` lamp states come from T.STATES + Controls.states; `Kind.lamp(H, hive, dev)` may answer.
- panel exposure: only names of PM.EXPOSURE; monitor compares every component; body via hold_marks (hard=False).
- sabotage stock_spoil:serum:session takes min(bank, proc.yield.serum) from the BANK and zeroes it.
- LOOT serum_vial: tray first ("tray|stock", serum, 1.0), so vials looted come from dev["tray"]["serum"].
- economy test_hollow_economy DESIGN row: thorn tier A, makes serum heat, eats towndust power (no water).
