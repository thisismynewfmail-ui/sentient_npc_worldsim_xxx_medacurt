# WP-D2.2 somnarium: client verdict

**FAIL**

## Findings

### 1. (bug) None of the pose's per-mode branches ever runs: sleeping, dreaming, lying awake and waking are one identical pose. pose_somnarium.js reads `const m = C.m` and compares it with 'watch', 'dream', 'calm' and 'doze', but C.m is the figure's model, not the mode. She never scans the ceiling, never stirs in a dream, never raises her head on waking, and the pose never shuts her eyes. Fear and sadness have no body of their own either (C.sg and C.sa are not read).

Evidence: poses.js:454 `C.m = m` (the model); 06_look.md 2.2 says the same. verify/client/mode.mjs: with C.m = the model, doze/dream/watch/calm/drift all give lids 1, headY .3, neckX .08; with C.m = the mode name they differ (doze lids 0, dream moves shLX and elR). /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-somnarium-v/big/eyes2.png: a sleeper in mode doze with wide open green eyes (the gallery sends ey 1; in the game the server's own ey may still close them). The module's two `checks` test only that she lies, so every suite is green.

Fix: Read `const m = C.hold.m`. For 'calm' (waking) raise the head: neckX above .08, not .02 as now. Give frightened (watch with C.sa / C.sg) and sad wakefulness a readable difference in arms and head. Add checks(T) or a Node check in tests/kinds/somnarium.py that doze, dream, watch and calm give different joints and that doze has lids 0. Then render the holds sheet again.

### 2. (bug) Every sleeper's head goes through the bed: a head's back and hair hang about 20 cm below the hide, visible from behind the row, which is where the stand cell is.

Evidence: check_fit.py, all four beds, with the hips where the server's body_at puts each height: sinew | head 17.5 cm (1.50 m), 19.6 cm (1.67 m), 20.5 cm (1.92 m) asleep; up to 20.8 cm whispering. bone | head up to 4.3 cm. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-somnarium-v/z_head5.png (the head shows under the rail, the hide cuts across it) and /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-somnarium-v/big/eyes1.png (hair below the rail of the second bed). review.md ticks 'no limb through a rib, glass, cuff or seat'.

Fix: End the hide at her shoulders and carry the head in an open bone cradle whose floor lies under the head's box (it reaches .22/.25/.29 m under the seat surface at 1.50/1.67/1.92 m, hair included), wide enough for the turned head; drop the head roll that now sits inside her head. Re-run check_fit.py for every slot with modes doze,watch,talk until no head line is left.

### 3. (bug) The bands clip tall or broad women and long skirts. The claws cut into the upper arm, and over a long skirt the shin band vanishes inside the cloth.

Evidence: check_fit.py at the server's hip position: 1.92 m broad: claw | upper arm 6.8 cm, claw | forearm 2.8 cm, shin band | thigh 3.3 cm, shin band | shin 3.1 cm; 1.67 m broad: claw | upper arm 2.4 cm. The bands also stand through the long skirt's front and sides at 1.50 m (23-34 and 15 cm2) and its sides at 1.67 and 1.92 m (22-29 cm2). /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-somnarium-v/big/z_day.png, third bed: only two stumps of the shin band show beside the skirt. bands() is one shape measured on a 1.67 m woman ('check_pose.py, 1.67 m').

Fix: Shape the shin band to clear the skirt (cloth reaches +-.46 m and .44 m over the seat at 1.92 m) and rest lightly on top; keep the claw tips outside the broad arm (+-.55 m at 1.92 m) or fit each bed's instance matrix to its sleeper's height and build. Prove it with check_fit.py at 1.50, 1.67 and 1.92 m in all four outfits.

### 4. (bug) Whispering women turn away from each other. Beds 0 and 1 face apart, and beds 0 and 3 whisper into the empty aisle.

Evidence: verify/client/whichway.py (real figures, device-local x of the face direction over 20 s in mode talk): bed 0 at x 0 looks +.19..+.65, bed 1 at x -2 looks -.65..-.19, bed 2 at x -4 looks +.19..+.65, bed 3 at x -6 looks -.65..-.19. Seen in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-somnarium-v/sktalk2.png. The turn is `0.45 * C.side`, whose sign is for seated rows; here she lies with yaw PI.

Fix: Use `-0.45 * C.side`, so 0 faces 1 and 2 faces 3, and leave the slow sleep roll out while she talks. Better: publish through KIND.hx which neighbour is awake and turn to that one. Add the direction to the module's checks.

### 5. (bug) The look is not at the bar: a kit of parts, not one organism. Four identical flat litters stand on four separate pedestals; nothing grows from the spine to any bed. The first bed alone stands on a pale faceted disc, the brightest and largest surface in the picture, which reads as a metal plate. The hide is a flat board whose square foot end sticks out past the rails; the rails end in cut open boxes. The spine is a smooth black hose with ten wide-spaced collars and a blunt sawn-off free end. The clock is an ordinary dial, and its hand floats in the middle with no axle or spoke.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-somnarium-v/big/z_day.png, z_side.png, z_empty.png and c_closeday.png. sketch.py value shares: dark 10 %, middle 43 %, bone 46 % where 06_look.md 6.3 asks for 60-70, 20-30 and at most 10-15. LESSONS 38(a) forbids a free blunt end. The builder's own review leaves the 'Giger-grade' box open for the mound, yet ticks 'one organism'.

Fix: Remove the disc. Run one low root ridge (chitin, ribbed) along the floor from the spine's rootFlare under all four beds, swelling over the anchor plate, each keel branching out of it with a boneKnot. Make each bed a shallow rib trough with webbing between uneven ribs instead of a board, its foot closed by the rails meeting in a knot. Close the vertebrae's pitch near the root and end the spine in a claw. Hang the clock's hand from a knot on two uneven spokes and break the ring (one segment short, one bound). Swap bone for chitin and sinew in keels, under-ribs and one rail. The kind is at 7,986 of 8,000 triangles: take them from the under-bed ribs and the vertebral processes.

### 6. (bug) At night and at 30 m the machine is hardly legible. Beds and spine sink into black; what remains is the blue fringe, four straight neon-green lines under the beds and the pale disc. The empty state shows little more than those lines and the disc.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-somnarium-v/big/z_empty.png, z_side.png, mix.png (power failing, 30 m). 06_look.md 6.3 asks for an unbroken pale contour, one dark mass and one light; 6.1 names thin bright lines as 'neon tubes'. The warmth seam is a uniform .006 m sweep in the hive's green.

Fix: Give the ridge and bed rims a continuous bone or cartilage edge that catches the fringe's light. Break the warmth seam into short slits behind the under-ribs, of uneven length and level. Judge sketch.py cell 7 and the empty cell again.

### 7. (minor) Cutting the shift clock shows nothing for up to 50 seconds: the browser guesses that the clock is dead because st.sh has not changed for more than 50 s of near frames. It also drops the hand if the server is merely silent that long, and the guess starts afresh whenever the device is rebuilt.

Evidence: kind_somnarium.js frame(): `v.last[1] > 50`. The docs page says 'Cut, its hand drops and stays down'. The coordinator's rule in LESSONS.md: a row may add an st key 'when the drawing would otherwise lie'; 05_client.md trap 22: the machine shows st, nothing it worked out itself.

Fix: Publish the cut (an st key such as `cut` 0/1 in the row, `reads`, demo and doc_delta.md) and drop the hand at once, eased; delete the timer.

### 8. (minor) The beacon and the hue gate ignore the machine's state. The one beacon has a fixed colour and no source function, so at 80-140 m the row shines the same empty, full, dimmed or recoloured in Looks; KIND.palette is not declared, so the gallery does not judge the hue. The threads' default is #90a8ff where the art table says #a8c8ff.

Evidence: kind_somnarium.js `beacons: [[-3, 1.8, -0.2, 2.2, '#a8c8ff']]`; report.json: 'not judged: the kind declares no palette'.

Fix: Add a src that reads dev.st only (the mean DEPTH of st.stage x (1 - .7 dim) x glowK, junk-safe), declare `palette`, and use one blue for threads, beacon and panel default.

### 9. (minor) Small faults in the panel: the place chips read '1 1', '2 2', '3 3', '4 4', and under each name an unlabelled 'awake 1.00'. At an empty bed 'This cycle' still draws a sleep curve and 'Asleep for' says 'not yet'.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-somnarium-v/gal/panel_somnarium.png and panel_somnarium_empty.png. slotmap names are ['1','2','3','4'] beside the framework's own number; the second field is energy without a word.

Fix: Name the places by their bed ('by the aisle', 'second', 'third', 'by the spine') or drop `names`; show energy as a percentage or drop it from the chip; return an empty curve and 'empty' when nobody lies there.

### 10. (minor) One thought reads wrongly beside the adults-only rule: 'She sounds so young when she cries out.'

Evidence: sentient/hollow/klines/somnarium.py THOUGHTS['somnarium.stirred'][0]. The word suites do not catch it; the woman is an adult by target_ok.

Fix: Replace it, for example: 'She sounds so far away when she cries out.'

## Checked and right

- Ownership clean (7 files); all three commits signed
- Budgets: near 3 draws in a batch / 7,986 of 8,000 triangles; far 1 draw / 2,572 (32 %); static vertices 5,044 and 1,654
- 0 bytes a frame from kind_somnarium.js, 0 THREE objects or typed arrays in 600 frames, frame() .0006 ms; largest light step .200; junk state, unbuilt device and effects raise no error; every sound node freed
- The model stands on the server's seats (test_hollow_factory_client.py N-5b: nothing moved, worst seat error 0.0000 m)
- Neutral envelope at 1.50, 1.67 and 1.92 m: check_pose.py 0 failures; legs together, lying straight
- Pictures: everyone clothed, dry and adult; no gore; no pod or sac; no sexual or skull-like form in the machine; the bands do not cross the torso; the chore cell keeps the unit off her
- By the code's numbers the threads stay more than .5 m above a 1.92 m woman's face (not measured with sway)
- All four panel tabs rendered and read, including machine, hive and looks, which the builder had not seen: legible, no string outside the boundaries

## Tests

- devkit client run.py --kind somnarium: pass
- check_pose.py (8 modes, 3 heights): pass
- check_fit.py (4 beds; also at the server's hip position for each height): FAIL: heads, arms, legs and skirts, see findings. Its soles line and the skirt lying on the hide I read as limits of the tool for a lying woman, not as faults
- hollow_devices_gallery.mjs --sheets all, 512x384: gates pass
- hollow_devices_gallery.mjs --sheets device, 1200x900: exit 2: far 5 draws of 2. Without the rows sheet the device is drawn unbatched; its own far share in a batch is 1, so I do not count it as a fault
- hollow_people_gallery.mjs holds,standins: rendered; the three Somnarium rows read, the stand-ins judged on the device sheet
- test_hollow_devices.py, test_hollow_words.py, test_hollow_shaders.py: pass
- test_hollow_people.py --no-browser: 2 failed on the branch (its copy lacked the pose files); pass with today's factory-next merged in
- test_hollow_factory_client.py: 2 failed on the branch and with today's factory-next merged in: HOLD_KINDS (suite does not import poses_all.js) and N-5b's fixed count of 40 (44 cases, nothing moved). factory-next alone passes now; at the builder's base 4bf2378 only arbour failed
- test_hollow_registry.py with today's factory-next merged in: 2 failed: recovery_for against devices.RECOVERY, and dump_kindspec.py's JSON against dump(). Not looked into: the server side

## Notes

factory-next moved to d6a9bea after the package was built and cures most of the red suites the builder lists; merge it before the next gate. The two client failures left come from the shared suite, not the model, but they stay red while this row is live, so the suite's owner must raise the count and import poses_all.js. Not covered: motion was judged from code and stills, not from a running game; the release sequence itself, at the very end of the held tab, was not seen; the machine and hive tabs were drawn without live values. The merge was tried only in my throwaway worktree, which is removed. Nothing was committed.
