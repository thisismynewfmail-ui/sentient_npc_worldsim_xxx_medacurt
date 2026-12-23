# WP-D3.6 drover - client verdict: FAIL

NOT DROVER'S FAULT, but it blocks the kind in the game: in a live hive the browser's device has g = {} because devices.TILE_V2 is False, so the whole ring is drawn round its anchor cell, 6.5 m from the hub, track and rails where the server walks the women (/tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/tour/kind_drover.png; dump in the second tour's log). kitc has this as its item 5; drover must not go live before it lands, and the ring should be pictured in a hive again then. Not verified: the ring occupied in a real hive (nobody was held there); the far form in a picture (software WebGL went straight to beacons at 70 m); the general Looks (lk_*) on this kind; panel_drover_empty, fx and together sheets were rendered but not read; the people gallery was not run; klines/drover.py was read in part, tests/kinds/drover.py not at all. Pictures are from software WebGL. The server side is the other verifier's. Nothing was fixed and nothing committed; my probes are in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-drover/verify/look, verify/heap.* and verify/mk.py.

## Findings

1. **bug** - The padded bar never settles under her forearms. A let-down leg keeps its walking flex, so the bar rides up and down with the steps while her elbows stay at fixed angles.
   - Evidence: verify/look/bar.mjs, six at the bar, w 0.17: middle of the bar swings 0.98..1.279 m; forearm middles stay at 0.95-1.00 (1.50 m), 1.05-1.11 (1.67 m), 1.13-1.19 (1.92 m); gap -0.21..+0.325 m. Patched check_fit, bar: wishbone bone 14.5 cm and bar chitin 12.3 cm in the hands (10 cm allowed). Pictures /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/bar/drover.png and /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/legs/drover.png ('slump at the bar slot 0': the bar crosses a 1.50 m woman's face, arms hanging free below it). Cause: kind_drover.js pieces(): lift += flex*0.5*g and bend += flex*g also when the bar is down.
   - Fix: Scale the flex by (1 - bar) so a let-down leg is still; publish the bar's height through hx and solve the elbows to it (devkit reach) at each height, or set the bar's height from hers. Check at 1.50, 1.67 and 1.92 m over a whole stride.

2. **bug** - The cord, and at the bar the wishbone, pass through the head of a woman who bows (sag, despair): the tired and sad women the bar exists for.
   - Evidence: verify/look/head.mjs, 320 frames a mode, against her head box: walking sag, cord up to 6.9 cm inside, 5-31 % of frames; walking despair 6.8 cm, up to 39 %; at the bar despair, cord 7.5 cm (8-55 %) and wishbone/bar 8.5 cm in a 1.92 m woman's head in about 70 % of frames. Visible in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/legs/drover.png ('slump walking' slots 0 and 2). walk, talk, watch, resist, panic, struggle are clear.
   - Fix: Lead the cord further out and ahead (tip or cuff point more to her right), widen the wishbone and move it forward, and limit her bow while the bar is down. Re-run head.mjs for sag and despair at three heights.

3. **bug** - Sitting on the kerb she is inside the machine: feet and shins in the floor ribs, the kerb through the sides of a long skirt, the cuff in her thigh.
   - Evidence: Patched check_fit (she is placed by slotFrame), sit: floor-rib bone 9.9 cm into shins and feet (1.92 m, near (0.10, 0.13, -2.79)); kerb hide 2.2 cm into the thigh; cuff 6.9 cm into the thigh and 2.9 cm into the torso; long skirt cut by the kerb, about 165 cm2 bone and 155 cm2 chitin at 1.50 m. Picture /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/sit/drover.png. (Thighs showing through the front of a seated long skirt also occur on the loom, /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/loom/loom.png: a shared fault, not counted here.)
   - Fix: Start the ribs further in (r <= about 2.4) or sink them where feet rest; make the kerb narrower or lower under the thigh; hold the right wrist clear of the lap when seated.

4. **bug** - The console is not an object: four free-standing hoops on horseshoe feet, a glow arc hanging in the air, and the clue ring standing on that arc. It relies on the anchor cube, which kitc is about to stop drawing.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/legs/drover.png ('console from the side', 'the console ring from the right') and /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/extra/drover.png: nothing joins the claws to each other, to the post or to the kerb. kind_drover.js parts(): four ribBands at x -1.02/.02, z 6.18/6.82 and an arc at y 1.06-1.09.
   - Fix: Grow a real pedestal: a rooted bone and chitin body with a desk top, joined to the post and outer kerb by roots, webbing and tendon; seat the glow arc in the desk's rim and root the clue ring in bone. It must stand alone with no cube drawn.

5. **minor** - The floor ribs do not grow from anything: flared square-cut ends butt against or stop short of the kerb, several end in the air before the boss, and they read as loose sticks on the floor.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/legs/drover.png ('the kerb and the ends of the ribs') and, in a real hive, /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/tour2/x_console.png.
   - Fix: Root each rib into the kerb (rootFlare or boneKnot sunk in it) and run every one into the boss, varying the thickness instead of the length.

6. **minor** - The hub's upper dome, the centre of the silhouette, is a smooth bone cap that reads as an upturned bowl.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/all1/drover.png and /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/legs/drover.png (night cells). The builder's report admits it.
   - Fix: Break it with sutures, overlapping scutes and rib roots running into the leg sockets. The near form is at 29,966 of 30,000 triangles, so pay for it from the hidden ribs or the keel.

7. **minor** - Each leg ends as a cut pipe, then a thin rod, then a round bead: a knob on a stick, not a limb's end.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/legs/drover.png ('the end of a leg'). kind_drover.js: the shank sweep uses sh.slice(0,4) and stops at [0,-2.95,-1.55] while TIP is [0,-3.75,-1.73]; only a tapering keel bridges about 0.8 m to boneKnot(TIP, .075).
   - Fix: Taper the shank to the tip and end it in a hooked claw or a knuckle the cord is lashed to.

8. **bug** - 'Open the shaft's shutters' changes nothing the player can see, though the verb's result and the page promise more light. The daylight itself is a faint grey smudge in a real hall.
   - Evidence: louvre lives only in dev['proc'] and in the panel's values; it is never in st, and kind_drover.js has no 'louvre' (grep). DONE text: 'the light on the track grows'. In a live hive at 13 h, clear, env.daylight 1, the column is barely visible and fades out well above the floor: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/tour/kind_drover.png, /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/tour2/x_hub_side.png. (Weather does reach the picture: env.js multiplies daylight by 1 - overcast.)
   - Fix: Publish louvre in st and ramp the column's width and brightness and the floor pool with it, within the light rule; make the column reach the floor and read at noon in the hall.

9. **minor** - The words name parts that are not modelled: the lap wheel, the lumen cell in the kerb, the shaft's shutters, the clutch pin.
   - Evidence: Labels in dev_drover.py ('Turn on the lap wheel', 'Prise a lumen cell from the kerb', 'Open the shaft's shutters', 'Pull the clutch pin'); no such part in kind_drover.js parts() or in any picture read.
   - Fix: Model small versions on the new console, kerb and hub, or reword the labels to parts that exist.

10. **minor** - The arm colour look hardly colours the arms, and the console's arc ignores both it and the machine's state.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/legs/drover.png: mean colour of lit leg pixels 42/42/32 with red and 37/44/37 with blue; only the pin below the hub shows the choice. In /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/extra/drover.png the clue ring is red while the arc stays green, and the arc stays green while the hub is amber (jammed).
   - Fix: Put the colour in seams along the legs strong enough to read at 12 m by night, and drive the arc from the same colour and state.

11. **minor** - The panel contradicts itself: 'She walks; the cord hangs slack.' beside a cord pull of 10.0 kg.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/ui/panel_drover_held.png and panel_drover_lockout.png. dev_drover.py: _word returns that line whenever she walks off the bar; pull() = 1.5 + 9*v/own + 3*trip.
   - Fix: Choose the words from the pull (slack under about 4 kg, leading, taut near the slip), or lower the pull at an easy pace.

12. **minor** - All six place cards read '0.80 0.80' with no label and an amber WARN for rested, unhurt women.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/ui/panel_drover_held.png: pulse steady, pain 0 %, energy 100 %, yet WARN on every card. The cause was not traced; it may be the framework's load band (load 0.41 shows amber) and not the slot map.
   - Fix: Trace the WARN; if it is this kind's load or slot fields, correct them so a rested woman reads ok, and label the two numbers (tone, energy). If it is the framework, route it through needs.md.

13. **minor** - The cuff looks like a glossy black box round her hand, not a soft padded cuff; empty, it is a dark brick on a string.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/legs/drover.png (all 'slump' cells), /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/tour2/x_console.png (empty cuffs).
   - Fix: Matt hide, slimmer, rounded, with lacing or a tendon strap, sitting on the forearm and not over the hand.

14. **minor** - At night, from 12 m on, locked, broken and unpowered look almost the same; broken could not be told from locked in a lit hall.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-drover-v/extra/drover.png.
   - Fix: Give each a shape as well as a light: locked, the pawl visibly down; broken, one leg hanging and the hub tilted; no power, legs sagged and all glow out.

## Checked and good

- Diff against factory-next is exactly the seven allowed files; owncheck clean
- Budgets: 13 draws, 29,966 of 30,000 triangles near; 4 draws, 1,792 triangles far; frame() 0.04-0.09 ms
- Allocation: official client suite 195 B a frame (limit 256); own probe settles at about 143 B
- Light rule: largest step 0.200, nothing flashes; the only light left when lamps are down is the daylight
- Fails soft: junk states, missing st.on and a null onFx raise nothing; sound frees every node
- Pose suite check_pose (sup, sat, sp; three heights): 0 failures; walking fit is clean
- Origin is right once the tile carries g: model centre equals the server's body centre at the live hive's facing
- Good to look at: harvestman silhouette, hub from below, vertebral tail, spine columns and webs; clue ring and beads legible; haze look works
- Content boundaries: in every picture and string I read the women are clothed, dry, adult and neutral; no forbidden form, no skull or face; the wright works at the lever, away from her
- Panel tabs Held, Machine, Hive, Tamper, Looks, the lockout and the lock are laid out and legible

## Tests

- devkit run.py drover: budgets, light step, sound and soft-failure pass; FAIL lines: two 'lights are down' (the daylight, accepted) and two allocation lines (also fail for the tool's own demo kind; judged a warm-up artefact)
- devkit check_pose.py: 0 failures
- devkit check_fit.py, patched copy that follows slotFrame: walk ok; bar FAIL; sit FAIL
- verify/look/bar.mjs, head.mjs: bar gap -0.21..+0.325 m; cord and wishbone inside the head in sag and despair
- test_hollow_factory_client.py --kind drover: 1 FAILED: 'pose is in HOLD_KINDS' (the test imports poses.js, not poses_all.js; judged a harness fault, not re-run on factory-next)
- test_hollow_people.py --kind drover: pass
- test_hollow_standins.py: pass
- test_hollow_panel.py --kind drover: pass
- test_hollow_shaders.py --kinds drover: pass
- hollow_devices_gallery --sheets all, plus seven close-up sheets of my own: automatic gates pass; the one 'ok: false' is the hold sheet, not made because the panel has no hold-to-confirm verb in that state
- hollow_ui_shots, drover only: rendered; five tabs and the lockout read
- hollow_tour in a real hive (twice): shots made; gate 'browser errors: 1' is Pointer Lock needing a user gesture; the ring held nobody
