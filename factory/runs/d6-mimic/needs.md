# needs.md of WP-D6.2 `mimic` (first builder, Dec 23 09:49 UTC): what the shared code lacks

All found by READING factory-next f43b66c; none of it proven by a run. Line numbers are that commit's.

**For everyone:** do not name a mode of your kind `talk`. captive_mind._pick_mode reads that name as "engaged with the player" (`if rt.get("cm") == "talk" and not eng: rt["re"] = 0.0`) and would make her choose again at every tick.
The design files name such modes for several kinds (`talk [speak]`). Use another name with the same hold.m (mimic: `answer`, hm `speak`). Please confirm with a run before repeating it.

1. **Nothing reads `study.mimic`, so the package's pay-off has no reader** (a Mask's tell x (1 - 0.4 mimic); a town's suspicion growth x (1 - 0.25 mimic)). grep over sentient/ finds the writer (economy.learn / settle) and the allocator's
   need, nothing else. Proposed: one helper in economy.py, `tell_of(hive, integrity) = (1 - integrity) * (1 - 0.4 * study(hive, "mimic"))`, read in
   - `hooks.percept` (`pc["mask"]`) and `hooks.appearance` (1 - integrity * 0.85) - hooks.py, WP-30;
   - `alien_actions.willingness` (about line 2888, `- tell * 0.6`) - WP-23;
   - `town_watch._saw_mask` (about line 891, `rate = (0.0006 + 0.012 * tell * ...)`): tell as above, and the whole rate x (1 - 0.25 mimic).
   Until then the own check "a Mask's tell falls with mimic" must be skipped by name with its reason, never faked.
2. **Nothing decays knowledge.** ECONOMY gives mimic and lexicon 0.05 a game day, reckon 0.2, reflex 0.1, the others 0.02. Proposed: a table in economy._settle, value x exp(-rate x days) in closed form.
3. **The Mask's `seat` candidate is not in runs/wp23/interface.md.** ECONOMY 6.2 gives it: 0.8 while integrity >= 0.5 and a lure is planned in two days. Needed from WP-23: a worn Mask at home walks to `dev["mask_seat"]` (world cell, on the
   record) of a Mimic Glass that holds a woman, sits facing the glass (its own `sit`), stays while she is held there, and its unit id is findable. mimic recognises it as an active unit of caste mask within 0.9 m of that cell;
   out of the world as a Mask at home with `sm["mask_i"] >= 0.5`.
4. **A re-key of a timing lock from the device's own work().** After a lock is opened its input verb is refused ("lock_open") until `panel.rekey`; the drum must be catchable again for each NEW reel. Question for WP-21: may a kind call
   `panel.rekey(H, hive, dev, "drum")` from work() when a new reel starts? (The hive winds a fresh drum: its own hand, not the player's.)
