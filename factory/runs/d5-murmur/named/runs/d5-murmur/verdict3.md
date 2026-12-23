# WP-D5.3 murmur: verdict 3 (head fac66f9b): FAIL

## Findings
- **minor** Her phrases still end at the machine's own wall: nothing runs on through the deck's conduits. CLIENT 6.22 asks each phrase to launch a front along the deck's speaking veins. The builder could not do it because the shared call was missing (needs.md 3). It now exists, and the coordinator's 12:05 note (binding, 'verifiers too') names the Murmur for it. It landed after repair 2, so this is not a fault of that repair; it is the only open item.
  - Evidence: from_coordinator.md, 12:05: 'New: ... D.wave (one wave of light through the deck conduits: for murmur and inmost)'. factory-next 3e7bfb43 has devices.js wave(dev, q, speed, k) and conduits.js wave(...), from 5bfa4dd5. kind_murmur.js on fac66f9b contains no 'wave' at all; _voice() moves s.front to PLEN + 1.6 and drops it.
  - Fix: Merge factory-next (3e7bfb43 or later; a trial merge had no conflict). In kind_murmur.js call D.wave(dev, [the veins' wall end, model frame], 3, strength) once per phrase, at the moment the front reaches the wall, only while st.say > 0 and the machine's own deck (2) has a whole vein (st.cut bit 1 clear). Pass D to _voice and use a constant point, so that the frame allocates nothing. Add a client check: one call a phrase; none when silent, switched off, or with that vein cut. Close needs.md 3.

## Checked, in order
- Re-verdict 1, eased out of the world: FIXED. mp2: failing for 140 s far off leaves hoarse 0.007 and st.ph 0, restless 0, no note, no ask, listener untouched. ease() and bg() both go through let_be().
- Attacked from the session's end: near and far agree when it falls inside a step (12.6 s spoken, hoarse 0.0202 both). Far, 4 to 24 s past it, the panel says 'done', st.say 0, rate 0.00, until she is set down.
- Re-verdict 2, far lights: FIXED. Rendered at 96 m, tier 2: speaking 0.74/0.55, half a voice 0.63/0.48, silent and empty 0.11/0.09, switched off 0/0.
- Re-verdict 3, her stop at hoarse 0.6: FIXED. Near run: whose 'worn', rate 0.00, st.say 0, calm 0.035, no blame. From 0.55 far off, steps of 1, 20 and 200 s all end at 0.6 with 4 phrases, no blame.
- Re-verdict 4, describe: FIXED in the row; the page and docstring agree with the model.
- Mutations: 9 of 9 new guards and 9 of 9 old guards turn the kind's own checks red. No line was removed from tests/kinds/murmur.py in repair 2.
- A place record without the new key `end`, and an st without `say`, heal on the next tick.
- Earlier findings still hold: near and far equal at 50 and 145 s; lights in the silent, rest, cowl, off and low-power cells; both Looks colours act; check_fit 0 failures in 6 modes at 3 heights; check_pose and check_mind 0 failures.
- Pictures without the anchor block (the 12:05 note): the seat, neck and step are the model's own; she sits on them at 1.50, 1.67 and 1.92 m.
- Owner's demand (LESSONS 137, 138): the product is calm, and it is shown leaving by pipe, crown knot and three lit veins into the wall; no solid goods, so no in/out points are needed.
- All commits of the branch signed with attribution; owncheck CLEAN, 7 files. Content boundaries in the changed texts and the pictures read: clothed adult, neutral pose, dry, nothing sexual, no control that starts harm.

## Tests
- test_hollow_kind --kind murmur, seeds 1-3: rc=1 each: 152 ok, 3 failed, 1 skipped. U5 twice (hollow_cm, a field name) and U-W hope: the runner's own (needs 8, 9). Same on both trial merges
- panel, panel_kind, lines, words, econz, devices, shaders, biomech, standins, saves, site2, panel_client, body_devices, work_devices, holds, minds2, captive_mind, factory_client, people --no-browser: rc=0 on the branch
- economy, decks: one timing check failed in each under load; rc=0 twice each in the timed lane
- test_hollow_registry: branch rc=1 (clean import, shared code); rc=0 merged with factory-next ecde7dd3 and 3e7bfb43, which repaired it
- test_hollow_chores: branch rc=1 (2); rc=0 merged with factory-next
- test_hollow_cantor2: branch rc=1 (2: F2 live registry, purity). Merged: purity green, F2 red, plus 2 A12 timing checks that are red on factory-next too
- test_hollow_growth: RED. factory-next 8; merged 9 (one more: 'a non-live kind', because this kind is live). On the branch W6 also failed in 1 of 4 runs; not in the other 3, nor merged, nor on factory-next; condition not found
- test_hollow_creative: rc=1 (I-ALARM) on the branch and merged, rc=0 on factory-next ecde7dd3. By needs.md 6 the suite presses `cut` without its deck; I did not trace it myself
- controls_fuzz --kinds murmur: rc=1 (3) on the branch and merged: S4 stops at the missing economy._fail, I-CARE has nothing to judge; not run on factory-next alone
- words and economy on factory-next: rc=1 on factory-next ecde7dd3 without this package (4 word hits in devices.py and kindspec.py; E11 recording): not this package's
- client run.py --kind murmur: all ok: 6 draws, 13,886 of 14,000 triangles; also rc=0 merged with 3e7bfb43
- devices gallery, all sheets; own far, state, fit and no-block sheets: rc 0; murmur.png, panel_murmur.png, panel_murmur_failing.png and my own sheets read; the other panel, fx, rows and together sheets not
- people gallery, castes2, ground, --world, floor2, balance: NOT RUN by me

## Notes
All four findings of the re-verdict are fixed at the root and I found no fault in repair 2. The FAIL rests only on the conduit wave, which became possible after that repair; the 11:45 note tells verifiers to report such gaps as findings. If the coordinator prefers to give the wave to the wave's closer, nothing else stands against this package. No change needed: (a) far off, proc.s[0].on stays 1 between her session's end and her being moved (at most half a game hour); panel lamp, light and wear are right. (b) At a clock of 20x with one hive beat in 5 real seconds a faithful reader in halls held at zero calm can be noted; 1 and 2 second beats at 20x and 40x do not do it. (c) The gallery's 'failing' panel shows a lit machine because its tile keeps demo.st; its load reads 0.00 IDLE. (d) The gallery still draws its own stand-in for the anchor block; the game no longer does. (e) 'Load 1.00 AT THE LIMIT' for ordinary speech is the shared formula. The verifier's mp1 probe stops on a missing key after its near case; the far case at 0.6 was covered by the own check and my long-step probe. Probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-murmur/verify_rv3/. Logs: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-murmur-rv3/logs, with -rv3-m (merged), -rv3-base and -rv3g beside it. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d5-murmur-rv3. Verdict files: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-murmur/verdict3.md and verdict3.json in the same folder. My worktrees are removed; nothing was committed.
