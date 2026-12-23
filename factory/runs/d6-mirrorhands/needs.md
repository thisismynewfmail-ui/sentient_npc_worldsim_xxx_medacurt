# needs.md: mirrorhands (first builder, main machine). Read in the code at f43b66c; none of these was reproduced by running anything.

## For everyone
- A KNOWLEDGE resource (`hands`, and by the same code others that are not in logistics' RIDES) is not carried by logistics.put/collect: a kind that fills a tray with one must empty it with its own `collect` hook.
- `ECO.learn` writes no statistics: a kind that only learns shows "made 0" unless it also counts it (economy._stat).
- cantor.note() removes every key outside its NOTE_KEYS from her note record on each call: do not keep private markers in hive["notes"].

## Lines for the coordinator
1. economy.py `_stale(.., "hands")` (~3782) lowers EVERY hands[skill] by 0.25. The design's `scramble` spoils only the last game hour's pattern of ONE skill, so spoiling a weaver's spool also makes the medicine pattern forget. Proposed: an optional sub in the effect (`stale:hands:<skill>`). tests/test_hollow_economy.py 752-758 pins today's rule for crafting.
2. "A fine plate at 0.1 x hands[crafting]" (selection, ECONOMY) is implemented nowhere: economy.mult (~1073) only applies x (1 + 0.3 v). Owner: the loom (v1 kinds' tables) or economy.
3. npcs.py `_summary` (~454) keeps no skills in the index mirror, so alloc's aptitude `skill.trade` reads 0 for a woman out of the world (cantor.py ~1005 passes sm.get("skills")): the Cantor cannot pick the skilled in a far hive. Proposed: mirror her best skill and its level.
4. "Entry: a trade skill not yet taken" cannot be written in the row DSL (no path to her main skill, none to study.hands). Proposed: a path such as `study.hands.trade` or a kind hook for entry. Until then the kind can only end her session early once its library is full.
5. panel.py, hive tab "lines": a KNOWLEDGE key like `hands` reads a dash. (By reading only.)
6. No public way to add a fault chance or wear to another device (growth.py keeps dev["wear"] and dev["flaw"]; the latter is the Lathe's): needed for "her quiet errors become flaws in the looms' work". Proposed: growth.wear(H, hive, dev, amount, why).
