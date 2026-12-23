# needs.md - d5-murmur (first builder, 09:45 UTC Dec 23). Faults in shared code, not fixed by me.

For everyone
1. `sentient/hollow/panel.py` `_effect` (~line 3947) calls `apply_effect(H, hive, dev, vb.effect, by)`, which calls `eco.sabotage(H, hive, dev, key, by)` (~line 3696) WITHOUT the verb's argument.
   Any effect with an `@deck:0` / argument suffix chosen by the player is therefore applied to the device's OWN deck (or arg 0).
   Here: `cut` with `line_zero:calm@deck:0` holds off deck 2's calm whichever vein the player picks. Read in the code, not run. Fix: pass `arg` through `_effect -> apply_effect -> eco.sabotage(..., arg=arg)`
   (`economy.sabotage(H, hive, dev, key, by, now=None, arg=None)` already takes it).
   Work-round that is right with and without the fix (design.md, "Cut veins"): the kind records the cut itself and reconciles `hive["eco"]["hold"]` at its next `work()`.
2. `economy.workers()` skips its own `running(dev)` and `failing` checks for a kind that defines `eco_units`: the kind must do them itself, and exceptions raised there are swallowed (a typo reads as "makes nothing").
3. `cantor._devices_snap` (what exit rules see) carries no `proc`: an exit rule on `dev.proc.*` never holds.
4. `mind.*` paths are False for a woman out of the world: an entry rule `["mind.fear","<",0.4]` alone means a far hive never staffs the kind. Give it an `any` branch.
5. `web/js/hollow/conduits.js` has NO public `front(type, point, speed)` at f43b66c, though CLIENT 6.22 has the Murmur call `conduits.front('speak', alcove point, 3 m/s)` on each phrase. Only an internal `this.front[d]` exists,
   fired by the Heart's beat (240, 1232, 1286-1305). The type `speak` is there (line 75: flesh, core, r .05, ribs 5, collar 2.6). Found by grep, conduits.js not read whole. Until its owner adds it: run the front along the model's own three veins,
   and call `front` only if it exists.
