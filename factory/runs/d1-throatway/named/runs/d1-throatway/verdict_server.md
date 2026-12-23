# Verdict (server and mind): d1-throatway at f350f157: FAIL

## Findings
1. **bug** `reroute` teleports her. She is let out at the player's station the moment the verb is pressed, while her car is still drawn travelling for seconds; the alarm and the freed count come at once too.
   - Evidence: sentient/hollow/dev_throatway.py do_reroute sends the capsule fx (dur 4-12 s), then calls H.devices.release(n, 'freed', spot=dst['stand']) in the same call. verify/probe4.py: _set_down is called 0.01 s after the press at the player's stand [32,35,27], and its car arrives in 6.27 s; that station's tile stays dock 0, who 0, so no car ever docks there. integration G-17: the release comes 'when she climbs out'; CONTROLS 4.3.9: 'freed +0.35 when it opens'. The owner's rule: nothing teleported. The kind's own check asserts the instant release (tests/kinds/throatway.py _hands), so the suites stay green.
   - Fix: Move the ride, not her: carry the trip record to dst with _carry (same cid, frm None, the fx dur), marked e.g. `turned: by`; on arrival go docked -> eq -> open, then release as 'freed' with on_freed at dst and drop the order (drop it at the press, so that no Keeper meets her). Keep her end_t. The mark must never launch again and must not wait for a Keeper. Rewrite the check to see her held until the car is in.
2. **bug** With a Keeper at the station who does nothing, a docked car stays shut for two game hours. Plan F3 (binding): a transit waits at most 1 gh, 'never 2'. The hatch does not open even then: the session bound sets her down out of a closed car.
   - Evidence: KEEP_S = 100.0 in sentient/hollow/dev_throatway.py (1 gh = 50 clock s) and session cap_h 2.0 in kspec/throatway.py. verify/probe3.py keeper_trace: docked and shut until +99.5 s, 'eq' then, and at +104 s she is out with phase eq and dock 1: 'open' was never reached. Waiting to launch with a Keeper beside her: open after 105 s.
   - Fix: Cap the wait with a Keeper present at 1 gh or at WAIT_S, never 100 s; set cap_h to the longest ride plus 1 gh and make sure eq and open finish before end_t + 0.5 gh. Add a check with an idle Keeper at the station; correct the page ('The 60 become 100').
3. **bug** The floor gate (definition of done 4) is red for this kind. A failing woman the car lets out by itself is released with the reason 'opened', which the framework does not count as the hive's own let-out, so no Keeper is sent for her at that moment.
   - Evidence: test_hollow_floor2.py from fp/wp28 (9fca724f) merged with the package in a scratch tree: FAIL F-Z on seed 31 ('all at once', 200x, in the world: set down failing (blood), 16 places free, and no Keeper sent) and on seed 32 ('anaemic'); cradle and frame pass on seed 31. devices.FETCHED_OUT = floor, power, bound, gone, intake. In the failing cases her standing order was already gone. With the release reason changed to 'bound' in the scratch copy, seeds 31-34 all pass. The report does not name this suite as not run.
   - Fix: In _advance's open phase release with 'bound' (at least when she is failing), look at what her mind says for that reason, and run the floor suite from fp/wp28.
4. **boundary** Two texts in the words file touch the boundaries: a thought that refers to her birth, and 'a girl from the quarries' for a captive (adults only; the lines suite refuses 'girl', but the module docstring is not scanned).
   - Evidence: sentient/hollow/klines/throatway.py line 100: 'I was born in a smaller room than this.'; line 2: 'a girl from the quarries who puts her boot in every door'. decisions.md, Dec 19: nothing in any text of the Hollow refers to pregnancy, birth or offspring.
   - Fix: For example 'I've slept in a smaller room than this.' and 'a quarrywoman who puts her boot in every door'.
5. **minor** `equalise` alone frees her without a trace: the player lets the air in and walks away, the hatch opens by itself and she climbs out with no freed count and no alarm, and her order stands.
   - Evidence: verify/probe2.py aired: out after 17 s, freed 0, alarm 0.0, orders 1. CONTROLS puts the freed alarm on the opening the player brings about.
   - Fix: Note in the trip who let the air in; when a player did and she climbs out, release as 'freed' with on_freed, or have the page and the verb's tip say that this way is silent, as a decision.
6. **minor** `reroute` is offered only for a car in the tubes, not for one that waits. The deviation is not reported.
   - Evidence: vals()['rides'] lists phase 'fly' only; probe3 waiting_reroute: rides [], the act is 'not offered'. CONTROLS 4.3.9: 'a captive's capsule in flight or waiting'.
   - Fix: Offer sealed, waiting cars too, or record the deviation in the page and doc_delta.md.
7. **minor** interface.md, asked for by from_coordinator.md item 7 (the Litters are built on it), does not exist.
   - Evidence: ls runs/d1-throatway/interface.md: no such file; the builder's report does not mention it.
   - Fix: Write it after the reroute repair: _carry, _advance, _coast, send, target, the trip record, saves, out of the world, the tile and the fx.
8. **minor** Her foot in the hatch is computed for the panel but shown nowhere.
   - Evidence: sentient/hollow/dev_throatway.py vals() returns 'foot' (also 'fed'); no widget reads fn:foot or fn:fed.
   - Fix: Show it (a lamp or a word beside the Hatch meter) or drop both values.

## Checked and right
- All 12 commits read as a diff against factory-next and signed; owncheck CLEAN, seven files only; attribution lines present.
- The ride at steps from 0.25 to 50 s gives the same phases; a JSON round trip of the trip record in mid-ride goes on; corrupted records never keep her in for good.
- F3's other half: no launch without a far Keeper; 60 s with nobody there; a failing woman waits 10 s, then rides.
- The far station broken, dark, off, jammed or locked in mid-ride, the order dropped, the goal or source gone: she always gets out.
- Out of the world nobody is launched; after the bound she is loose at the stand and her order is kept.
- Junk messages (15 verbs x 16 arguments x 5 slots): no exception, only valid acts accepted, nothing for the monitor to put back.
- Creative mode: no alarm and no freed count for the six verbs tried (free itself was not on offer in that run).
- Goods: nothing lost with a full pack; what is taken leaves the gullet. Counting the way makes a route rumour.
- Player verbs are release, sabotage, loot or care; no dial or verb raises harm. Touches are back and shins only. No sexual text found in lines, thoughts, panel, log or page.
- needs.md 1-6 as to the server: registry, safety, chores, cantor2 and panel_kind are green with the kind live in a merge with the factory-next of 12:45.

## Tests
- test_hollow_kind --kind throatway, package merged with factory-next, seeds 3131, 4711, 90210, 6: rc 0 on each; 184 ok, 0 failed, 5 skipped read for 3131
- test_hollow_kind --kind throatway in a merge with fp/wp23, seed 909: rc 0
- test_hollow_castes2 --kind throatway --unit, merge with fp/wp23, seed 909: rc 0, 61 ok
- registry, safety, chores, cantor2, panel_kind, logistics, creative (seed 777), merged tree and factory-next: rc 0 on both trees
- test_hollow_controls_fuzz --kinds throatway, seeds 777 and 5150, merged with factory-next 90af7d5a: ALL OK. An earlier merge with an older factory-next failed S4 on economy._fail, the suite's own fault, since repaired.
- test_hollow_floor2 --kind throatway, merge with fp/wp28, seeds 31 and 32: 1 FAILED, 7 ok on each (finding 3)
- test_hollow_kind --kind throatway --world, seeds 1681946779, 5, 6: Seed 6: no failure. The other two: 14 ok, 2 failed (the stand and where she is set down are not free). On 1681946779 I looked at the cell: a SNOW_LAYER on the surface lock's stand, which the runner counts as solid. Not this package's; seed 5 not looked into.
- check_mind.py --kind throatway: 0 failures, 2 notes
- lines, words, captive_mind, minds2, devices, framework2, panel, holds, saves, route, economy: Not re-run by me: rc 0 on the package's head in the stopped verifier's log of 12:35

## Notes
The world runs still beat with v1's beat (WP-30 is not wired), so a whole ride between decks with real Keepers has not been seen in a real session by anybody. The first three findings are server work in dev_throatway.py and its row. live=True should wait for findings 1-4. Client and pictures were left to the other verifier. The stopped verifier's probe1 and probe2 were re-run and used; probe3 and probe4 are new. My first scratch copies were changed for tracing only and are removed.
