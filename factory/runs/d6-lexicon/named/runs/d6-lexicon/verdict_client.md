# Verdict (client side): d6-lexicon at 61e7a3fc: FAIL

Everything automatic on the browser side is green, yet the machine does not show what it does: findings 1-5 were found by driving the real page through states the stock sheet never shows. The first five are small repairs; the look and the seat (6, 7) are best solved together. A seated long skirt also shows bare knees and thighs through its front; this may be the shared skirt drawing, I did not check it against another kind. The load gauge at 1.00 'at the limit' at the ordinary pace is confirmed in panel_lexicon.png; the builder routed it. Not judged: sound by ear, the wave scenes, a real hive; I read the client diff in full but the server diff only where the picture depends on it. Item pictures were drawn with a scratch copy of the gallery that initialises sprites. Probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon/verify; pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v. Every fix proposed here is untested.

## Findings

### 1. [bug] The tray stays bare for every second thing of the same sort in a row (two loaves, a stack of coins). The woman names a thing nobody can see, no lid opens for it and no clatter sounds.
- Evidence: web/js/hollow/kind_lexicon.js frame(): a new thing is recognised only by `it !== v.has`. After the first has slid, s.slide stays 1 and v.rt stays set, so the same key never starts again. Browser probe (verify/cells.js, /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/cust/report.json vnotes): 'alike: first shown true, second shown false; different: first shown true, second shown true'. Picture: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/cust/p1.png, cell 'second of two breads waiting'. The server names a stack item by item, so this is the common case. The last throat's plaque strength also stays at 0.89 meanwhile.
- Fix: Start the next turn also when st.rt falls back to -1 after a slide (v.rt >= 0 && s.slide >= 1 && rt < 0 && it), or publish the turn counter pr.n (mod 256) as an st key and compare that. Add a client check with two equal keys in a row.

### 2. [bug] 'Rest her voice' has no effect on the machine: the horn stays up, lit and listening for the whole hour. The same holds while the framework eases her. The panel and the texts say it has turned away.
- Evidence: dev_lexicon.snap() sends hold.ask = 0 while resting (verify/rest.py shows 1 -> 0), but kind_lexicon.js and pose_lexicon.js never read `ask`. Probe after 200 frames at ask 0: s.ask 0.89, ear uI 0.49. In /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/cust/p0.png the cells 'running' and 'RESTING' look the same. DONE text: 'The horn turns its bell to the wall'; page: 'droops when it asks nothing'. In panel_lexicon_failing.png the panel says EASED, load 0, beside a lit horn. snap() also leaves out ease and hoarse >= 0.6, though the panel's `ask` counts both.
- Fix: Have snap() use the same rule as vals()['ask'] (rest, ease, hoarse cap, running). In frame() multiply the target of s.ask by (h.ask === 0 ? 0 : 1), silence s.talk's light with it, and turn the bell clearly away from her (about 1 rad about y) so the picture matches the sentence. Check it with a picture.

### 3. [bug] The glyph plaques on the five throats cannot be read: each quad is buried in its own throat, and only slivers show. The page, the lock and the 'Lit plaques' look all rely on them.
- Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/z.png, front view at 1.9 m by day and night: no glyph, only short gold scratches at the throats' sides. /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/cust/p0.png: the cells with plaques on and off can hardly be told apart. web/js/hollow/kind_lexicon.js build(): the quad (0.12 m) stands g[3]*0.62+0.03 from the axis, 0.105 m under the mouth, inside a funnel that flares to r*0.96 and leans toward the tray.
- Fix: Give each throat a real brow: a small bone tablet grown from the rim, outside the funnel (at least r*1.08+0.02 along the outward direction and tilted with the horn's axis), with the quad 5 mm in front of it and about 0.14 m wide. Prove it with a front picture at 2 m and at 4 m, on and off.

### 4. [bug] The lock's clue is not drawn on the machine. The panel says 'The device lights them in turn: press them in that order', and the plan's template requires 'the lock clues from st.clue'.
- Evidence: KIND.reads is ['on','it','rt','q','salt'] and nothing in web/js/hollow/kind_lexicon.js reads st.clue. The server does publish it (verify/rest.py: {'plaques': [3, 4, 1, 2, 0]}). Probe with st.clue set, over 6 s: the plaque strengths never changed (0.18/0.18/0.18/0.89/0.18; the 0.89 is the stale throat of the first finding).
- Fix: Read st.clue.plaques and light the plaques in that order as the widget does: 0.8 s each, then 1.6 s dark, eased through glowStep, uTw 0. Hold it back while a thing is being routed. Add 'clue' to reads and a client check.

### 5. [bug] Texts promise things the machine does not show: things falling down the throat, the hopper shuddering, the tray stuck halfway, plaques changing places, a horn before her mouth.
- Evidence: (1) File header 'Things from the Vault Hall fall down the throat': a load of parcels simply appears, since only parcels.count changes. (2) 'the hopper shudders': s.hold is set on a load and on hollow_jam, but nothing ever reads it. (3) DONE wedge 'The tray sticks halfway': st.jam is never read; in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/cust2/lexicon.png the jammed machine looks like the plugged one, tray level. (4) do_swap 'The plaques change places': no st key, and the glyphs are set once in build(). (5) klines PERSONA: the horn 'waits before your mouth, a hand's breadth off' and the thing 'slides away into the wall', while the horn is at her left cheek and the thing goes down a throat. LESSONS 125.
- Fix: Drop new parcels one after another from THROAT[0] to their places (about 0.5 s each); add s.hold to the parcels' and tendrils' offsets; on st.jam hold the tray at s.tip 0.5 with its thing askew; publish `swap` 0/1 and exchange two plaques' tokens while it lasts; correct the persona to the left cheek and the throats.

### 6. [bug] The look falls short of the owner's bar. The seat is a plain black crate with plank lines, the back is three stacked square slabs, the 'ear' is a smooth gramophone horn with pipe collars, and the five throats are smooth black hoses with flat caps. Only the spine and the hopper read as Giger.
- Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/z.png, /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/cust/p1.png and /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/all/lexicon.png (empty, night; close look, day). In code the seat is plateX panels plus box(0.86, 0.02, 0.86) on the anchor cube's outline; the pad is hidden under her. The builder left the box 'the seat reading as a box' unticked. sketch.py value map: 57 % dark, 5 % middle, 37 % bone, against 06_look 6.3's 60-70, 20-30 and at most 10-15. At 30 m the hook reads by day (cust2/lexicon.png); at night only specks are left.
- Fix: Replace the crate with a seat grown from the great root: a pelvis-free saddle of 5-7 pointed scutes on two root buttresses, open below, with a visible ribbed pad. Break the back into unequal overlapping scutes that follow the ribs. Make the ear an ear: a cochlea coil twice as large, an uneven notched rim, two inner ridges, veined webbing in place of the collars. Give the throats 4-5 cartilage rings and a dorsal keel each. Pay for it from the seat slabs and the spine's finest processes; move bone to the middle tones (sinew, webbing) and widen the light along the hook for 30 m at night.

### 7. [bug] Bodies and clothes pass through the machine: long skirts and robes go through the seat block, and the broad 1.92 m woman's cuffs cut into her thighs while she struggles.
- Evidence: check_fit.py, 7 modes, 3 heights: 2 FAIL lines. Skirt through the seat at 1.50 m: about 208 cm2 at the side, 121 + 108 cm2 behind. Cuffs 3.2 cm into the thigh at 1.92 m, broad, struggling. Within its allowance but touching her: the ear, 1.2 cm into the head and 3.6 cm into the hair. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/cust/p1.png, '1.50 long skirt' and '1.92 broad long hair'. The builder reports the first two.
- Fix: Narrow the seat to a post or saddle no wider than 0.40 m and no longer than 0.35 m under her, so cloth can hang beside it (this also cures the crate). Raise PLATE.y by about 4 cm for tall builds, or scale it from C.B / the occupant as the cuffs already do. Move the bell 5 cm out, or let it draw back by the head's width. Then check_fit without FAIL.

### 8. [minor] The thing on the tray is counted twice: it also lies as a parcel in the hopper.
- Evidence: Server _show(): st.q = len(q), st.it = q[0]; the page says q is 'things on the tray and waiting'. The client draws q parcels. Probe with q = 1: 'parcels drawn 1, on the tray true'.
- Fix: Draw max(0, q - (st.it ? 1 : 0)) parcels, and take the parcel out when the tendrils bring it down.

### 9. [minor] Some states stay lit that should not: the hook's light burns at full strength while the Well is plugged or jammed, and the horn's rings stay lit when it is broken.
- Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/cust/p0.png 'stopped (on false)' and /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/cust2/lexicon.png 'st.jam': the thread of light is as bright as when running. 'st.broken': the thread is dark but the horn's rings still shine, because a broken machine gets no frame() and v.earDv.uI keeps its value (LESSONS 60, 94).
- Fix: Make the thread its own glow mesh driven by `live` through glowStep. For broken, tie the horn's strength to dev.u (which the manager darkens), or put it in needs.md for kitc.

### 10. [minor] The cuffs do not read as soft cuffs on the plates: they are stiff upright hoops around the wrists, like drawer handles, and her hands hover above the plates.
- Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon-v/z.png lower row: thin hoops stand across the wrists, with a visible gap between the forearm and the small dark plate (about the height of a hand).
- Fix: A broad low strap (0.05-0.07 m along the forearm, sinew material) whose ends grow out of the plate's two edges, and the plate raised to the underside of the forearm.

### 11. [minor] The Wrights' service points hang in the air beside the machine instead of on it.
- Evidence: Nearest static vertex to KIND.service points (verify/cells2.js): unjam and restart 0.176 m, repair and service 0.144 m. The page says a unit works at 'the outer throat's lid'.
- Fix: Put the points on the rim or lid hinge of throat 4 (about [0.64, 1.12, -1.22]) and on its stalk, then read the chore pictures for unjam and repair.

## Checked and right
- owncheck CLEAN (7 files); all 15 commits signed, attribution lines present
- No boundary fault found in the client code, the klines, the page or the pictures: clothed adults, seated and neutral, face free, wrists only, no enclosure, no gore, nothing wet, no human skull
- Own runs of the browser-side gates pass: near 9 draws and under 14,000 triangles, far tier, light step 0.2 <= 0.25, stand-ins 1/1, shaders, zero-allocation and heap checks of the client suite as that suite measures them
- check_pose: 0 failures at 1.50, 1.67 and 1.92 m in 7 modes; the modes differ visibly (lie upright, silence turned away, hoarse and despair folded)
- The horn colour and salted looks change the picture; without power the horn goes dark and droops and the tendrils hang
- The throat's top meets the hall's chute (hive2/tubes.py: down to 3.5 m over the floor)
- Panel pictures legible; eased shows load 0

## Runs
- test_hollow_kind.py --kind lexicon: rc 0: 131 ok, 0 failed, 7 skipped
- test_hollow_factory_client.py: rc 0 in the timed lane; first run under load failed one timing line of another kind (memory 0.1841 ms)
- test_hollow_panel_client.py: rc 0 in the timed lane; first run under load failed one timing line (ward, lab)
- test_hollow_devices.py: rc 0
- test_hollow_people.py --no-browser: rc 0
- test_hollow_shaders.py --kinds lexicon (browser): rc 0
- hollow_devices_gallery --sheets all: rc 0, automatic gates pass, no browser errors; sheets read except fx.png and together.png
- hollow_people_gallery --only holds,standins: rc 0, console clean; the sheet holds every kind and was too tall to read, so her pose was judged from my own cells instead
- check_pose.py: 0 failures
- check_fit.py: 2 failures (see findings)
- custom browser cells (verify/cells.js, cells2.js): rc 0; 36 further cells read: states, looks, 3 builds, 7 modes, chores, 10 m and 30 m by day
- server suites (registry, panel, words, minds2, cantor2, ...): not run by me: the other verifier's part
