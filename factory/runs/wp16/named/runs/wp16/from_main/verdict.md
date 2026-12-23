# WP-16 Growth, repair and decline (ECON, I-C) - verifier's verdict

**Verdict: FAIL** - 2 boundary findings, 1 bug, 4 minor.

Branch `fp/wp16` at `e009e9d`; base `factory` `380301b`. I verified on fresh detached worktrees: `.claude/worktrees/v-wp16` (the branch) and `.claude/worktrees/v-wp16-base` (the base), both removed afterwards. My runs used `hrun wp16-v` / `wp16-vbase`. Logs are in `runs/wp16-v/logs/` and `runs/wp16-vbase/logs/`; my probes are in `runs/wp16/verify/`.

## What holds (checked, not just read)

* **Mechanical gates.**
  * owncheck is CLEAN: 2 files (`sentient/hollow/growth.py`, `tests/test_hollow_growth.py`).
  * All 6 commits carry `gpgsig` and both attribution lines.
  * `git merge-tree --write-tree factory HEAD` is clean, and the worktree is clean.
* **Acceptance suite.**
  * `test_hollow_growth.py` (full): ALL OK, 97 checks (`081842_15759`).
  * `--unit`: ALL OK in 2.1 s (`081835_15690`).
  * `--world` with world seed 777: ALL OK (`083926_24782`). Seed 31337 fails W2's own setup; see minor 7.
* **Mutations.** I re-ran three in scratch trees and all went red:
  * M2 (no re-placing at a break): 4 fails in U4.
  * M3 (dormancy without freeing): 2 fails in U10.
  * My own (per-kind cap check removed): 1 fail in U6.
* **Touched suites.**
  * Background B6, back to back on the heavy lane:
    * branch: near 2.38 / 5.76 ms, far 5.01 / 6.32 ms;
    * base: near 2.36-2.40 / 4.3 ms, far 4.8-5.7 / 6.9-8.95 ms.
    * A run under load failed every B6 line, across the board; it is not attributable to WP-16.
  * Passed: economy, logistics, `hivetwin --self-test`, words, v1 pin, and registry and cantor2 on the pinned lane (`084247`, `084249`). Their earlier failures were timing-only under load, and neither suite calls growth.
  * `test_hollow_plan_msg.py`: ALL OK on the branch (`083650_23219`). The base failed the known sec_place check in the same session (`083711_23382`).
* **Economy harness** (`tools/hollow_economy.py`).
  * 3-day steady run: identical to the base apart from wall time.
  * 14-day medium harvest decline: 0 errors, and in 336 beats no woman was ever inside a broken device.
* **Save and reload mid-growth.** A JSON round trip halfway through, then running on, gives the same hive as the unreloaded twin. The only difference is a stand-in device numbering artifact. Probe: `probe_reload.py`.
* **Other rules.**
  * Live kinds only: `_growable` checks the live flag.
  * Every device spec's `parts[0]` is its anchor, so a regrown anchor's meta matches the stamp (119 of 119).
  * `hollow_grow` matches WP-26's handler, which reads only `pos`.
  * No v1 hive is touched.
  * Junk and NaN input is handled.
* **A5 and content.**
  * Buds are a chitin burl or husk in every log line; there is no caul, membrane, pod or birth word.
  * Every new string was read: nothing sexual, no undressing, no harm verbs.
  * One comment mentions "damp" about device wear, which is fine.

## Findings

### 1. BOUNDARY - dormancy frees the women in place but leaves them locked in, unfed, with no way out

**What the code does.** `_go_dormant` calls `H.escaped` for each captive. That removes `taken`, but she stays physically where she was.

**Why she cannot leave.**
* Every pen keeps its `DOOR_LOCKED` seal-door. The halls' sap seal-doors are stamped locked too (`hive2/spots.py`, `hive_gen.door`).
* The doors warden only runs for living hives, and nothing unlocks a dead one.
* A freed woman has no key: `hooks.door_key` opens hive doors only for the hive's own people, a sigil bearer or a crowned thrall.
* She has no route:
  * `route.LegWalk._leg_hive` skips dead hives;
  * `H.hive_of` reads `taken`, which `escaped` has just removed;
  * the plain search cannot climb out of the decks.
* Nobody of a silent hive feeds her or opens anything. Starvation and dehydration at 1.0 are lethal (`life/body.py _check_death`).

**Evidence** (`probe_dormant_world.py`, log `083011_19998`, medium harvest hive):
* Woman A, in `h1:pen:1` when the crew died: after dormancy (`was_taken: dormant`) both door halves are still locked.
  * `has_key` is False, and no walk to the pen's outside exists. With every door opened to her, the same walk is found.
  * After 60 s of the world she is still in the pen, and her brain action is "plead".
* Woman B, freed from `h1:cocoon:1` on deck 3: the hive's own router gives no route out without a key (CAPTIVE walker: None), while a Keeper's walk exists (41 legs).

**What it breaks.**
* The coordinator's binding rule: "decline and dormancy never leave a woman unattended".
* Boundary 4: no death, no lasting harm.
* `doc_delta`'s claim that "she is an ordinary person again and makes her way home" is false.
* U10 and W5 never test either case.

**Fix.**
* At dormancy, open and unlock every seal-door and pen door of the hive, both halves:
  * through `manager.place_blocks`, so loaded chunks are written now and saved chunks are queued;
  * set `hive["doors"][id]["slack"]`;
  * call `route.doors_changed`.
* Ensure a freed woman inside a silent hive is routed out. Today the router excludes dead hives; that lives in route.py, another package's file, so it goes to the coordinator. Likewise a dormant hive's never-saved chunks must not be stamped with locked doors.
* Alternatively, keep the hive alive but crewless, with the women loose captives (CAPTIVE walkers may force slack doors), until the last has left; then fall silent.
* Add a world test: after dormancy, every freed woman leaves the hive's extent within a bounded time, from a pen and from a lower deck.

### 2. BOUNDARY - a woman on a gallery stand is never released at dormancy (wrong attribute name)

**What the code does.** `_go_dormant` reads the stands' manager as `getattr(H.s, "display", None)`. The session keeps it as `s.displays` (`sim/session.py:192`), and `gallery.py` reads `displays`. So `disp` is always None and the stand release never runs, but `H.escaped` still removes her `taken`.

**Consequences.**
* She stays held in the field of a stand in a silent hive, and no one will ever let her down.
* With `taken` gone, `DisplayStands.hive_of` returns None, so the gallery's neutral-pose clamp (audit E2) no longer applies to her on that stand.

**Evidence** (`probe_dormant_stand.py`, log `083408_21471`): she was placed with `gallery.place`, the hive fell silent with "no units", and afterwards `display` is True, the stand's occupant is still `n1457`, `taken` is None and `was_taken` is "dormant".

**Fix.**
* Use `getattr(H.s, "displays", None)` and release before `escaped`, as the code already does for devices.
* Add a U10/W5 check with a woman on a stand at dormancy.
* While there, release tethers and crowns through `holds.tether_off` / `crown_off(_record)` with a quiet or "power" reason. `escaped` only pops the keys, so the holds module's state and the inert crown are skipped (holds would slacken a crown on a dead hive itself, but `escaped` pops it first).

### 3. BUG - the per-kind cap (CAP_GROW 2) ignores queued growths

**What the code does.** `plan` and `_plannable` count only `hive["grown"]`. With one loom grown and both loom growth slots free, two daily plans queue two more looms, and a day later `hive["grown"]` holds three.

**Evidence:** `probe_caps_slices.py` P1 (`082601_17964`): "one loom grown + 2 queued = 3 looms (cap 2 a kind)", then "3 looms in hive['grown']".

**Fix:** count `_grown_of(hive, kind)` plus the queue's entries of that kind against CAP_GROW, in both functions. Add the case "one grown, one queued: the next is not that kind" to U6.

### 4. MINOR - the closed form breaks under slicing when chores compete for scarce materials

**Contention.** The materials go to whichever device's slice comes up first, not to the chore due first. P2 used two devices whose unseen repairs fall due 1 s or 3 s apart, with one clot-silk.
* One 2-gh beat repairs B, which was due first.
* 1-s beats repair A.
* 2 of 15 scenarios differ (`082601_17964`).

**Payment timing.** A growth's payment is backdated to the beat's start (`paid_t = t0`). When the materials only arrive during a long beat, a one-day step starts the grow chore up to a day earlier than 1-s beats would (P3: paid_t 5600, the beat start, although the bloom arrived in the beat ending 6200). The claim "one beat of a game day = 1200 beats of a second" holds only without contention.

**Fix.**
* Run the event-bearing devices (fault, broken, flaw, regrow: few) every beat in one queue across the hive, and slice only the fast wear path.
* Stamp a payment at the beat's end, or document the bias.
* Add a contention case to U1 and a mid-beat-materials case to U7.

### 5. MINOR - dormancy reports every release as an escape

`escaped` logs "<name> got away from <hive>." for each woman let go, raises the alarm by 0.2 each, and counts each one in `stats.lost`. A stand-in run with 3 women shows 3 "got away" lines, alarm 0.6 and lost 3, then "fell silent". Causes must be visible and true.

**Fix:** log the real cause (a dormancy line), and do not count releases as escapes or alarms. A quiet variant of `escaped`, or restoring alarm and lost afterwards, would do.

### 6. MINOR (economy.py, not WP-16's file) - the acceptance's "output halved" is not met end to end

`economy.mult` applies the fault's x0.5 inside its 0.6..1.4 clamp, so a faulted device still makes 60 %. U2 asserts `max(0.6, 0.5 m0)`, and `fp/econz` keeps the same clamp. The builder reported this in `doc_delta` 3.

**Fix** (econz / closer): apply the fault factor after the clamp. Then U2 can assert x0.5.

### 7. MINOR (test) - W2's setup depends on the world seed

With world seed 31337, the run reports "W2 the slot's chunk (70, 118) saved and not loaded" (`083942_24935`), so the saved-chunk path (`hive["edits"]`) goes unexercised. Seeds 4242 and 777 pass. Most likely the ticks spent waiting for the stamper unload the second slot's chunk (beyond view distance from the player over slot 1) before the test marks it touched.

**Fix:** stand the player by the second slot before loading it, or mark the chunk touched right after `wait_chunk`, or pick a slot whose chunk stays loaded.

## Notes

* **Harness decay.** The harness's stand-in hive has no Wrights. Now that growth runs, any harness run longer than about 10 game days shows decay with no repair: the 14-day medium harvest run ended with 28 of 108 devices broken and 0 repairs. Z1 / WP-05 should give the harness hive its crew before tuning on long runs.
* **What still stands.** Everything else in the builder's report checked out: the deviations (R6 delays, the queue shape `{slot, gr, w_s}`, no growth until a hive can hold 3 bloom, the exponential needs memory for B6) and the wiring left to WP-30, WP-23 and WP-22.
