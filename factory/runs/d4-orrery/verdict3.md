# Verdict 3: d4-orrery at 6f07eae7: FAIL

## Findings
### bug
New, from repair commit 20f80052: recall() carries an earlier session's measure into the next one. bg() reads the ml already drawn from sm['taken']['drawn'], but nothing clears that key when she leaves the couch (devices._let_go, release_record and _taken_mirror all keep it). A woman who had a full session and comes back days later, out of the world, is stopped almost at once as if her measure were drawn. A session begun in the world breaks the same way as soon as the player walks off. The hive gets almost no haem from her, and the panel then shows a false 'The session's measure is drawn.'

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-orrery-rv3/probes/b1.py: first session 281 ml, let go, loose for 3 h, haemoglobin reset, put in again with put_record. After 10 s ml is 290.0, stop 'ml', and she gave 0.087 units of haem. With only that recall line off she reads 11.3 ml, no stop, and 1.238 units after 110 s. /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-orrery-rv3/probes/b4.py: put in the world after an earlier session, 23.2 ml after 20 s; the player leaves, and 5 s later the record says 286.9 ml (28.8 without the recall). The kind's own checks stay green with the bg recall removed, so nothing tests it. Before 20f80052 bg only wrote this key and never read it.

Fix: In Orrery.on_free drop the key: tk = (H.s.npcs.index.get(nid) or {}).get('taken'); if it is a dict, tk.pop('drawn', None). I tried exactly this in a scratch copy: both probes then behave like the version without recall. Saves already holding a stale value need it cleared at a new hold too, or the note tied to the hold it belongs to. Add own checks: two sessions out of the world, a second session in the world followed by leaving, and a lost record out of the world.

## Checked, in order
- Finding 1 (racing heart after a clamp): fixed at the root. The verifier's twins now end alike (stop 'hr', bowl 0, loss 0). Also alike when the clamp comes before the race, in the middle of the wait or at 125 beats, in 4 s and 10 s steps, and across a JSON copy of the record; under 122 the count resets
- Finding 2 (upright couch): fixed. check_fit at tilt 0, 0.4, 0.7 and 1 with the counterweight on and off its mark (six state pairs, not every combination), 5 heights, 6 modes: no skirt cut, no hand too deep. The file before the repair still fails the same upright test
- Finding 3 (her fight): fixed. Tense 0, 0.33, 0.66 and 1 at governor 1 and 0.5: ml, gauge and ring speed fall by one share (st.sp in its 0.05 steps); with the real mind the rings average about 0.7 in struggle and 0.97 or more in endure
- Finding 4 (ports, flask): out and in exist and stand clear of her, the salt cup is drawn, flasks are lifted off over 0.6 s (read in the code and in the repairer's state sheet)
- Coordinator's look: every ring keeps 0.12 m or more from head and hair in all six state pairs, up to 1.92 m
- Mutations: the old latch, rings without her fight and a gauge without her fight each turn their own check red
- eco_units: clamped or stopped, in and out of the world, 0 units and no salt
- An eased machine shows a gauge of 0 within a second (the gallery's failing panel shows 58 because its picture is taken before a beat)
- Owncheck clean, exactly 7 files; every commit signed; no model names in the 7 files; newest factory-next merged; branch worktree clean
- Content: clothed adult, neutral reclined pose, lines at the inner elbows only, blood only inside glass and tubes, no enclosure, skull or gore, in the pictures and texts read

## Tests
- test_hollow_kind --kind orrery: RED 7 (228 ok, 1 skipped): U5 and six U-S lines, as reported. The runner's stop mends in one body step before the machine reads it (us.py), and with the stop held the U-S lines are green (us2.py). U5's rounding cause not re-proved
- test_hollow_kind --kind orrery --world: green
- panel_kind, registry, cantor2, panel --unit, controls_fuzz, safety --unit, chores, economy, words, lines, check_mind, devices, shaders, people, standins, minds2, framework2, panel_math, saves, logistics, nopreg, kept, growth, captive_mind --no-world: green
- test_hollow_factory_client: green whole. With --kind orrery it crashes, 4 runs of 4: NameError, ONLY is not defined (line 1439), in the shared suite
- test_hollow_background, test_hollow_holds: RED 1 each under load (its own run time; the towed walker's distance), both green on the timed rerun
- test_hollow_ground --days: RED 7, factory-next RED 6. Lowest bank 0.35 / 0.45 / 0.05 against 0.57 / 0.6 or more / 0.50. Same numbers with the bg recall off, so the finding is not the cause
- check_fit, three runs of two states each: two green; the run with upright and jammed-leaned states red once: couch back against her head 2.0 cm (0.02 allowed) at 1.50 m, panic; green in a second run with fewer modes and heights
- device gallery, --sheets device and all: both exit 0; 13994 triangles of 14000, largest glow step 0.2 of 0.25

## Notes
All four findings of the second verdict are fixed; the FAIL rests on the one regression above. Not findings: (1) The 2.0 cm head contact is at the tool's limit and depends on the order of states. (2) If the whole machine record is lost, a clamped woman is drawn again and the bowl's 250 ml are forgotten (b5.py: loss 0.050 to 0.102). That needs a damaged save and is older than this repair, but the page's sentence on damaged saves covers only the measure. (3) For the coordinator: the power banks still run lower with this kind live, one seed, cause unknown; and the NameError in test_hollow_factory_client.py line 1439. I read the device sheet, the main, sequence and failing panels, and the repairer's own state sheet; the empty, lock and hold panels, the rows and the fx sheet were rendered but not read. Probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-orrery-rv3/probes/; pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-orrery-rv3.
