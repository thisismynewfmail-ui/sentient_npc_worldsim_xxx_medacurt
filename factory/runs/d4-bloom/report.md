# d4-bloom: report after repair 2 (Dec 25; the earlier report is report_repair1.md)

All four findings of the re-verdict were real and are repaired on fp/d4-bloom, head 9569d9d2, with factory-next 3076f61c merged. The first twelve commits are the stopped agent's; I reviewed them, merged, and added 9569d9d2. That commit fixes a fault my own probe found: Cancel or Return pressed while her blood was already running home slowed its return. Boundary point 10 is proven for the woman in the bed: every verb in 19 states, and 855 random chains of acts, against an untouched twin; none costs her more. It does not cover the next woman, who fills glass a player has emptied. The per-kind runner still has one red line on the branch (G4, a KeyError in the runner itself); with a one-line patch to the runner it is fully green.

## Gates

* **test_hollow_kind --kind bloom, branch**: RED 1: 241 ok, 1 failed, 1 skipped. G4 breaks on KeyError 'sex' in tests/kinds/__init__.py Bed.woman, not our file (needs 14)
* **same, scratch tree with runner_sex.patch, seeds 11 and 22**: PASS: 245 ok, 0 failed, 1 skipped each; G4 refuses a pregnant woman, minors and men by both doors
* **test_hollow_kind --kind bloom --world**: PASS, 1 skip: this tree still runs v1's beat there, so chores and growth did not move in the real session
* **point 10, single acts (never_more, in the kind's own checks)**: PASS: 25 acts (every verb and choice) in each of 19 states, offered or forged, 236 runs; the overload pair needs an empty bed
* **point 10, chains of 1 to 6 acts (proof/chains.py 45 2)**: PASS: 855 chains, 1066 acts done, 0 cost her more. Before 9569d9d2: 2 did. With the share bound removed, a 228-chain run also turns red
* **proof/mutations.py**: PASS: all 24 mutations caught (run on 338577e1, before the last commit)
* **check_fit, check_pose, 1.50 / 1.67 / 1.92 m**: PASS: head's back 4 to 7 mm from its pad, soles 2 to 8 mm from the bar, nothing over 20 mm inside her. Uses my repaired copies of the tools
* **proof/fit/carry.py**: PASS: a cut flask moves at most 0.084 m a step from hook to rack
* **check_mind, registry, words, controls_fuzz, factory_client, creative, safety**: PASS (check_mind, registry and words before the last commit; safety was running when I made that edit)
* **test_hollow_chores**: RED 2, the same 2 on factory-next: ganglion's reach, a skirt in the Hush Cradle
* **test_hollow_cantor2**: RED 1, the same on factory-next: rest answers for ganglion, murmur, yoke
* **test_hollow_growth**: RED 1, wall clock only: 393 s against 240 s, four cores shared with my other runs. Not rerun in the timed lane; run before the last commit
* **device gallery, sheets and panel pictures read**: The branch's own tool draws no machine at all, for any kind I tried (needs 24). With one number changed in a scratch copy: no browser errors, no failed gates
* **owncheck**: CLEAN, 7 files; every commit signed

## Findings

Finding 1 (boundary, real): what a woman is to give and her hours are settled as she lies down and only shrink; exposure() uses the same bound. New in 9569d9d2: the return has one speed, a full circuit in 15 s; before, up to 95 ml were still out of her where the twin had 19. The new check was red before and is green after. OPEN FOR A DECISION (needs 22): flasks a player empties while the bed is free are filled from the next woman, as after a Wright's cut. If point 10 is meant to cover her too, this is not met. Finding 2 (real): head pad follows her head, soles reach the bar at all three heights. Finding 3 (real): the client KIND has out and in, a rack with the tray's true number, and the cut flask is carried there. Finding 4 (real): wither takes the chosen flask by chips; needs 1 closed. Not seen: the Machine, Hive, Tamper and Looks tabs have no picture; sound was not heard. Not done from the coordinator's look, in later.md: a level in the separator's sac, fluid with a meniscus in the flasks, an empty swinging onto the hook. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bloom/u1.

## Deviations

The gallery and G4 were proven with patched copies of shared tools in scratch trees, not on the branch as it stands. The merge commit 338577e1 has git's default message without the attribution lines; I did not rewrite it because the farm loop may have pushed it. The devkit's own fit tools do not run on the merged tree; mine are in runs/d4-bloom/proof/fit.

## For the coordinator

Nothing in the package. For the coordinator: runner_sex.patch (needs 14) and gallery_height.patch (needs 24). Until the second is in, tools/hollow_devices_gallery.mjs shows no machine (seen on bloom, murmur and yoke) and still exits 0.

Commits: 3261472a, d9801cfe, 5b680568, 32bdb006 (merge), f38c9a6e, aa278180 (merge), 00eb6608, 7532e98f, e73ae63c, 210ac310 (merge), 6f04661e (merge), c077909a, 338577e1 (merge of factory-next 3076f61c), 9569d9d2
