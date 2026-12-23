
## 11:08 UTC: hand-offs for the wiring (each small; take them when you touch the place, else put them into your report for wp30b)
1. **The vaults** (wp15r3's report): the vault hook in `interact` must run on BOTH sides of the move (mirror before, booking after), and `logistics.mirror(hive)` must be called from `manager.on_block_broken` when a vault is broken open. Together with `after_beat` they close every double hand-out of a hoard thing.
2. **Studies that nobody reads** (d6-mimic 1): a Mask's tell x (1 - 0.4 study.mimic) in `hooks.percept` and `hooks.appearance`; suspicion growth x (1 - 0.25 study.mimic) in `town_watch._saw_mask` (wp23's file: leave that one).
3. N1 and N2 are repaired on fp/kits (7dcaa31 `economy.usable`, 2f68811 the Cantor's gates out of the world): merge fp/kits instead of patching `cantor.py` yourself. N4 (game.js refresh) is with kitc.
4. Every factory kind has code now (`origin/claude/bold-tesla-5qkxg2-wip/d*`; they join without a conflict): your world test should be able to run with them live (`KS.live` patched or the trial merge), v1's kinds alone stay the default.
