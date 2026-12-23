# WP-D5.3 murmur: re-verdict, round 2 (ff6dba68): FAIL

## Findings
1. **bug** Eased is a bar only in the world. Out of the world a failing woman (sm['failing']) is still worked: her voice wears, phrases are counted and logged, and the halls' unrest is charged to her until she is noted 'restless_h' and asked 'replaced'. At the same time the panel says 'The horn has let go of her voice', load 0, st.say 0, and the ledger takes no calm. First-verdict findings 'panel untrue while eased' and 'blamed for silence that is not hers' are therefore fixed near only; the page's 'her body let be ... no hour of it is counted' is false far off.
   - Evidence: verify_rv2/mp2.py, 140 s out of the world with sm.failing set: hoarse 0.007 -> 0.209, st.ph 0 -> 16, restless 1.9 gh, notes {'restless_h': 1.0}, ask {'w0': 'replaced'}, log still 'Through the veins: ...'; panel whose 'eased', rate 0.00, st.say 0, calm 0.029. verify_rv2/mp3.py: ease() for the same 140 s in the world: hoarse and st.ph unchanged, restless 0. Cause in dev_murmur.py: bg() calls speak() without looking at sm['failing'], and speak() calls self.bars(hive, dev, now) without the eased argument. Devices.work calls bg for a failing woman.
   - Fix: In bg(), when sm.get('failing'): do what ease() does (on=0, t0=now, hope and say 0) and return without speak(); or pass eased into speak() and have it neither wear, count nor blame. Add near/far own checks: hoarse, st.ph, restless and note unchanged while failing.
2. **bug** The far lights still claim a voice that is not there. Once the near/far model is gone (dev.vis null, the beacon tier) both beacons return a constant 0.9 and 0.7, whatever st.say is: a silent, resting, eased or empty Conduit shines from afar almost as when she speaks, and sinks to an ember as one walks up. The repair raised these constants (0.7 -> 0.9, 0.5 -> 0.7). Rest of the first verdict's 'lights claim a voice that is not there'.
   - Evidence: kind_murmur.js beacons: (d.vis && d.vis.s ? 0.12 + 0.95 * talk : 0.9) * glowK. Evaluated: silent with a model 0.12 / 0.10; silent or empty without one 0.90 / 0.70; speaking with a model 1.07 / 0.80. devices.js Impostors.update uses exactly these functions for devices without vis; _freeVis sets dev.vis = null. Read from the code and evaluated, not photographed.
   - Fix: Without vis (and in tier 2, where frame() no longer runs and s.talk is stale) derive the strength from the tile: occupied, st.on !== false, st.say/4 -> the same ember..voice formula. Add a client check for say 0 and for an empty seat with vis null.
3. **minor** At her stop (hoarse 0.6) the machine contradicts itself. The horn 'stops at 0.6': no phrase is spoken and nothing wears. But bars() does not know the stop, so the ledger goes on giving calm, st.say stays 4 (full light), the panel says 'She reads the script' with a wear of 0.08 an hour and 0.0 hours left, and restless hours are charged to her (LESSONS 110).
   - Evidence: verify_rv2/mp1.py, hoarse set to 0.6, 130 s. Near: st.ph 0, calm 0.212, st.say 4, whose 'script', rate 0.08, left 0.0. Far: calm 0.184, say 4, restless 0.88 gh. Reach is small: entry asks for hoarse < 0.3 and a three-hour session adds at most 0.24, so a normal session ends at 0.54; the state was set by hand.
   - Fix: Add a bar 'worn' to bars() at hoarse >= HOARSE_CAP, with its lamp word and sentence, read by eco_units, level, vals and the blame like the others; one own check.
4. **minor** One text was left from the old model: the row's `describe`, which heads every panel, still puts 'a horn of bone before her mouth'. The horn now stands low by her left hand with its mouth turned up, as the page, docstring and persona say.
   - Evidence: kspec/murmur.py describe; gal/murmur.png and fit/murmur.png front views; panel_murmur.png shows the sentence under the head gauges.
   - Fix: '... and a horn of bone low by her left hand, its mouth turned up to hers.'

## Checked and right
- Settling hour: far, calm from 0, 1/20/120 s steps: 0.06/0.00/0.00 gh and no note; near at 1 s 0.08, no note. Near and far agree exactly with both flags pinned (calm 0.3212 at 50 s, 0.3342 at 145 s; same hoarse and phrases)
- Row equals the row in the game (dump equality green)
- Ambient record: silence, cowl, empty seat, cut, second Conduit all right on all three decks
- No blame for shed power, cowl, rest or all veins cut (in and out of the world, where these apply)
- Water refused to an unconscious woman; junk cut arguments and verbs refused; release in six ways resets the place without worsening hoarseness
- Words: horn and ribs now make the movements the texts name (cowl, rest cells read)
- Legs, skirt, hood, arms: skirts clear at three heights; soles and hands rest on the machine
- Switched off, silent, at rest, cowl up, power 0.05: near light down to an ember or out; panel eased shows load 0.00 IDLE; light hue and vein colour both act
- Bell clear of the face from the front at 1.50, 1.67 and 1.92 m; claws hinged on the arms and open on the empty seat; plinth, seat, shell and bell reworked; review.md ticked with notes
- All 11 commits signed with attribution; owncheck CLEAN, 7 files; no line was removed from tests/kinds/murmur.py; all 9 guard mutations turn the own checks red
- Content boundaries in the pictures and texts read: clothed adults, neutral poses, dry, no hand on her, no player control that starts harm

## Suites
- test_hollow_kind --kind murmur, seeds 1-3: rc=1 each, 135 ok, 3 failed: U5 twice (hollow_cm, a field name) and U-W hope. My both-flags probe agrees near/far, so U-W is the runner's comparison
- test_hollow_registry: branch rc=1 (1: clean import, kindspec line 958 imports life.mind); factory-next edca05be rc=0. Shared code (needs 7), but definition of done 1 is not literally met
- test_hollow_cantor2: branch rc=1 (F2 live registry, purity, a 3.26 s timing check); factory-next rc=1 with 1 failure in my run
- panel, panel_kind, lines, words, economy, econz, devices, shaders, biomech, decks, holds, standins, saves, site2, panel_client, body_devices, minds2, people --no-browser, factory_client: rc=0
- controls_fuzz --kinds murmur: rc=1 (3): S4 stops at missing economy._fail, I-CARE has nothing to judge; not rerun on factory-next by me
- verify/mutate.py: 9 of 9 RED
- check_fit.py: 6 repairer's modes: 1 failure, shell 2.0 cm in the head in listen at 1.67 m against a limit of 2.0; listen-only runs give 1.8-1.9 and pass
- check_pose, check_mind, client run.py: 0 failures
- devices gallery, state/fit/mood/look sheets: rc 0; device sheets, panel held and failing read
- people gallery holds, standins: rendered; the sheet is one 144-row strip, murmur's rows not singled out. Its moods were read in the mood sheet instead
- captive_mind, work_devices, growth, chores, creative, ground, castes2, --world, floor2, balance: NOT RUN by me

## Notes
Most of the first verdict is truly fixed; the open parts are the eased state out of the world and the far beacons. No fix is needed for these: (a) in the world at a clock of 100x and more (admin only; settings end at 20x, sleep is 40x) one long beat reads calm from before the ledger's step, and a faithful reader can be noted; at sleep speed with one beat a real second it reaches 0.6 gh, not noted. (b) check_fit's listen value sits on its limit. (c) The pale anchor block waits for kitc's `bare` flag. (d) 'Load 1.00 AT THE LIMIT' for ordinary speech is the shared formula. My console log shared a file name with another agent's in the common scratchpad and was overwritten; results above come from the per-run logs in runs/d5-murmur-rv2/logs. Probes: runs/d5-murmur/verify_rv2/. Pictures: out/d5-murmur-rv2.
