# WP-D3.4 carillon: re-verdict (round 2) at 3bbad8ed

**FAIL**

17 of the 19 first findings are closed or rightly handed on (the safety suite's red is the suite owner's). Open: the false promise, in two more forms, and white patches on the mound. The first two findings are the reason for FAIL; the other three are small. The rest of the repair holds. Hush staying after release, fx.js's queued strokes, the called woman's walk (WP-23) and the safety suite's comparison are other packages' work and are listed in needs.md. Several of the state and hand pictures I read are the repairer's, made before the last two commits, which change only sign dimming and an unused field in the model. My worktree is removed; pictures are in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/rv2.

## Findings

1. **bug** 'Would get up' is still untrue when the sap line is under 0.25 (first verdict, 'Would answer' finding: fixed for rounds, noise and silence, not at the root). play() refuses below CALL_SAP and hands the orders to Keepers, but vals never looks at that rule. The panel goes on promising walkers, says 'The striker hangs ready', draws the walk edge and lists women as 'walks'.
   * Evidence: /tmp/claude-0/s/532679847384/scratchpad/rv2-carillon/p1.py section A (log runs/d3-carillon-rv2/logs/114053_30826_p1.log): three orders waiting, sap 0.24, 0.1 or 0.0: nx_n '3', striker 'ready', mv_work '3', cond 'walks', walk edge 0.5; the play() right after returned False and answered 0. work() does not hand waiting orders over for low sap either, so the false promise stands until a Keeper asks. In dev_carillon.py play() tests A.CALL_SAP; silent(), vals() and work() do not.
   * Fix: Put the sap rule in one function used by play(), vals() and work()'s step 4. Below the line: nx_n 'none: no sap', mv_* 0, cond 'stays', walk edge 0, a lamp state and a sentence of its own. Rounds still ring and teach. Add an own check at sap 0.24 that compares the panel's promise with play()'s result.

2. **bug** The hive tab still promises women who cannot come. 'If called' (walks / stays) and 'Would walk if it called' use only hush and strength, not in_reach(), so a woman who is unconscious, on another deck or out of the world is shown as walking. The usual learner is such a case: Hush Cradles stand on deck 2 (kspec/cradle.py), the Carillon on deck 1, and may_call / in_reach need the same deck. The page repeats the claim ('how many each pattern would move').
   * Evidence: /tmp/claude-0/s/532679847384/scratchpad/rv2-carillon/p1.py section B: four women who know every pattern, one unconscious, one 11 m below, one out of the world: head 'Would get up' 1, but 'Would walk if it called' 4 and all four listed as 'walks', on the same panel.
   * Fix: Apply in_reach's rule for a woman without an order (held on this deck, awake, in the world) in heard() and in cond.go. Give the others their own word ('asleep', 'too far'), and call the count what it is. Extend the promises() and reach() checks to cond and mv_*.

3. **minor** In the far version the anchor block's corner pokes through the black mound as a pale triangle with a dark notch under it.
   * Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/rv2/shots/rv2.png, last cell (enlarged: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/rv2/farhole.png), and the repairer's own rep/far.png, 'far, drum'. By its place and colour I take it for the corner of the placed block (0.5, 1, 0.5): the far hull at that height has a radius of about 0.67 m and the corner stands 0.71 m out. The three rows of near scutes hide it. Small on screen at the distances where this tier is used.
   * Fix: Widen the far hull a little between 0.84 and 1.05 m, or raise the far scutes' upper edge there.

4. **minor** The mound still shows blown white patches by day from one of the gallery's own angles, which the first verdict named ('dark and matte').
   * Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/rv2/chore.png (gallery cell 'a chore: wright, restart'): a white patch at the foot of the front scute and one under the trough, white streaks on the black roots. scute() leaves the last row of normals untouched on purpose (the `lip` argument of dull()). From the other angles in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/rv2/shots/rv2.png the mound is dark and dull, and it no longer looks like cloth.
   * Fix: Turn the lip row's normals as well (up about 0.5 instead of 1) and look at the chore cell again.

5. **minor** The model's helper for a tube's condyles is called `egg`. decisions.md rules out reproductive vocabulary in names; what it draws is a bone knuckle and is fine.
   * Evidence: web/js/hollow/kind_carillon.js lines 63 and 88. test_hollow_words passes, so the scan does not catch it.
   * Fix: Rename it, for example `condyle`.

## Checked, right

* Muffling: one bound tube makes noise of every pattern that strikes it and of no other (200 seeds x 7 patterns x 16 tubes, 0 mismatches); all sixteen can be muffled through the engine
* Learned calls fade after the manager's real escaped(): 1.0 to 0.65 in a day, gone within the next three; settled from the clock. Hush after release belongs to the framework (needs.md)
* Rounds, a scrambled or muffled drum and a silent drum promise nobody in the head readout; six of nine orders at most (CALL_MAX), promised and counted alike
* play() counts and pays only for women held here, awake, unclaimed and in the world (old probe2: n 0, sap 0); the rule matches fp/wp23's may_call as read
* vals: 0.20-0.39 ms a reading on average with 12 to 300 women on a shared machine (single worst 1.8 ms); the hive is asked once a second
* Pull light: one bead per second stroke, no jump while lit, at the collar as the hammer falls (own node check, re-run)
* Triangles: 12,714 plain (measured by me); 13,802 all bound (repairer's measurement) and the worst-case own check under 14,000 passes
* Wedge: large and plain from the stand, arm shut against a tube from the balcony, a running peal ends. Strokes fx.js has already queued still sound (needs.md, fx.js)
* Caught spindle (pawl, rocking) and the alarm's stillness (folded arm) are drawn from st.still; the pawl is small from the stand
* Scrambled drum: pins askew and in the trough, the hand's rows on the barrel, readable from the stand
* Remodel: scuted mound, joined collar, struts, jointed tubes, splint and mended tube, knuckled hand; far version has barrel, hangers and arm
* Night: resting signs dim, struck tube lit up its shaft; at 30 and 70 m still a faint shape, 3 beacons
* Machine and Tamper tabs: chime numbers, stroke order, no false needle, 'Ready', short columns. The strip is blank in the gallery picture only; the server sends '1'..'16' and widgets.js prints strings
* 'Peal volume' is true now (fx.js reads cfg.peal); unused node gone; working-state cell shows drum, arm and bound tubes; no `on` in demo.st
* All 7 repair commits signed with the attribution lines; owncheck CLEAN, 6 files; no model names in the package's files
* Tests not weakened: the lines removed from tests/kinds/carillon.py were replaced by stricter ones
* Boundaries in text and pictures: nothing sexual, nobody enclosed, no skull or face, no harm verb, no control rings it; one helper name (see findings)

## Tests

* **test_hollow_kind --kind carillon (date seed, 11, 4242, 990017)**: PASS, 0 failed each
* **panel --kind carillon, registry, lines, words, devices, shaders, people, factory_client (timed), captive_mind and minds2 --no-world**: PASS
* **test_hollow_safety**: 3 RED. Two are also red on factory-next (which has a third, sec_world, that passes here). One only here, 'nothing undeclared ... reaches it': the first verdict traced it to st.clue; I did not trace it again; handed on in needs.md
* **test_hollow_controls_fuzz --kinds carillon**: 3 RED; the same three on factory-next with --kinds tally
* **real session (verify/wrun.py)**: PASS, 0 failed, 63 s
* **verify/probe2.py, probe5.py**: re-run: the old faults are gone
* **own probes p1.py, p2.py**: the first two findings come from p1
* **devices gallery (device, panel, fx) at 3bbad8ed and own shots**: rc 0, automatic gates PASS; read: device sheet, fx sheet, own shots, panel machine and tamper pictures (not the lock and empty ones)
* **test_hollow_kind --world, floor2, castes2 with fp/wp23, probe1.py, probe3.py, own mutations**: NOT RUN by me: --world is no option, floor2 is not in factory-next; p1 replaces probe1's points 1, 3 and 6; the repairer's castes2 and mutation runs were not repeated
