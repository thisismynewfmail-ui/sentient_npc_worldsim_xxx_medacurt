# WP-D1.4 stepmill: browser side and pictures

Verdict: FAIL at e693668a

No boundary finding. The idea and the silhouette are right: spine, ribs, drum and women are worth keeping; the axle end, the skirt, the fit and the wheels are what fails it. Not done: the machine in its real hall (the hall renderer's files are not on this machine), slot 5 in check_fit, the jammed and switched-off states rendered by me (I read the builder's pictures), the server side and its suites (the other verifier; I did not weigh the loom staffing question). In the gallery's panel pictures the torque gauge and the drag dial show a dash while the state says WORKING; I did not find out whether that is the gallery's stand-in or the kind. All wheel and look probes were edits in my own detached worktree, reverted, and the worktree is removed.

## Findings

### 1. (bug) The three toothed wheels run out of mesh: they do not have one pitch of tooth, though the code comment and the page say they do. After about 64 m of climb (4.3 minutes at the hive's pace) teeth stand on teeth and pass through each other; the mesh comes and goes about every 8.5 minutes.

Evidence: kind_stepmill.js: RING/RT = 1.811/44 = 0.04116, IR/IT = 0.534/13 = 0.04108, SR/ST = 0.328/8 = 0.04100, and frame() turns each wheel by run / its own radius. Computed offset ring/idler: 0.12 tooth at 16 m, 0.25 at 32 m, 0.50 at 64 m; idler/shaft 0.47 at 64 m. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-stepmill-v/crops/cmp2.png (left run = 0 m, teeth in the gaps; right run = 64 m, tooth on tooth, both contacts).

Fix: Drive all three from one tooth count: q = run / RING * RT / TAU; ring angle q*TAU/RT, idler -q*TAU/IT, shaft q*TAU/ST. Wrap run at a whole number of turns common to all three wheels instead of 1000 m, so that nothing jumps. Add a check that the offset stays 0 at 1000 m.

### 2. (bug) In a long skirt the lifted shoe comes out through the front of the cloth, in every mode that climbs, and the steps' edges stand through the skirt too. It is the first thing one sees on any woman in a long skirt. The builder reports it and leaves it open.

Evidence: Builder's final/people/stepmill_rows.png: climbing, dragging, whispering and despair each show a whole shoe in the middle of the skirt. My check_fit at slots 0 and 3 (all four modes, 1.50/1.67/1.92 m) FAILs 'nothing stands through her skirt's cloth': about 190 cm2 front, 66 cm2 side. My sheet: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-stepmill-v/people/hollow_holds.png.

Fix: Get person.js Skirt to push its front ring out to the forward shoe as well as the knee (needs.md 5, routed to its owner) and re-render; until then lower the lift in pose_stepmill.js lift() (0.05 up, 0.06 back) and the rise carried by the front foot when she wears a long skirt, so the shoe stays inside the cloth. Do not pass the kind while a shoe shows.

### 3. (bug) Parts of the machine stand inside her body, well over the 2 cm limit, and the builder's report understates it because only slot 3 was measured.

Evidence: check_fit, modes walk, resist, slump, despair. Slot 0 (beside the end rib): stall wall 8.0 cm in the upper arm, 5.9 cm in the forearm; rail 5.8 cm in the forearm; steps 6.4 cm in the shin, 5.4 cm in the thigh; the hands 12.5 to 13.2 cm deep in rail and loop. Worst for the 1.92 m broad woman. Slot 3: 6.4 cm upper arm, 6.4 cm shin, 6.0 cm forearm. The report gives no hand figure and no slot 0.

Fix: Give the stall more room at arm height: bow each strut and web outward from y 0.9 to 1.5 (sag away from her on both sides) or narrow her elbows through HAND[3] for broad builds. Lay the grip on the rail's near face, not at its axis. Shorten the step edge or move the rear foot back so shin and thigh clear the next lip. Run check_fit on slots 0, 3 and 5 until under 2 cm.

### 4. (bug) The panel's sabotage chain and one loot act on things the model does not have, and unshipping the shaft changes nothing on the machine. The panel says cover lifted, grease running out, shaft hanging free, gear lamp's cell taken; the wheels are open, there is no cover, no grease and no lamp, and the drum's own shaft goes on turning, joined end to end to the hall's shaft, which stops.

Evidence: dev_stepmill.py verbs cover, slip ('The shaft hangs free.', gear 'Shaft adrift') and cell. st publishes only w, jam, stall, n, so the browser cannot know. A search of kind_stepmill.js finds no cover, slip, grease or gear lamp (line 9 says 'Nothing here is a lamp for the room'). conduits.js _shafts turns the hall's shaft by the torque level, which slip takes to 0; v.wheels[2] follows s[0]. LESSONS 72 and 125.

Fix: Publish two small st keys (cover, slip; noted in doc_delta.md). Model a ribbed chitin cover over the ring/idler nip that swings up behind its lip, a dark thread of grease and a small caged lamp whose light goes out when its cell is taken. On slip, ease the shaft's wheel 10 cm out of mesh along its axis and let it run down. Otherwise reword the verbs to what is there.

### 5. (bug) The axle end is the cheapest part of the machine and it is in the front of the main view: a bare stone-grey cube with flat black plates that leave its edges and top open, a second flat black crate beside it, and two glossy black smooth barrels, the smaller one an open-ended empty pipe with a hard white highlight. It reads as boxes and plastic, not as one grown body; the spine, ribs and drum are far better.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-stepmill-v/crops/cmp2.png, crops/cmp.png (top row), crops/day.png, crops/chore.png (the lower crate's bare black side and the pale hole in the barrel's end). kind_stepmill.js: five plateX panels round the anchor and socket blocks and two carapace() shells with open ends. LESSONS 62, 70, 126. The builder ticked 'one organism' and 'nothing reads as plastic, a kit part'.

Fix: Swallow the block completely: a closed bearing body of overlapping pointed ribBand scutes at two scales over the cube, its top covered by the spine's root flare grown out over all four edges, bone claws tied into the pit's lip. Replace both barrels by the drum's axle housing (vertebral rings closing into the cheek), ends closed or diving into bone, matte chitin.

### 6. (minor) At night, the light the machine lives in, the climbers can hardly be found from the main view, and the value balance is off: too much bone, almost no middle tone. By day the thin even ribs and slats read as a wire cage over a slatted blind.

Evidence: My sketch.py run: dark 63 %, middle 1 %, bone 35 %, light 1.5 % (06_look 6.3 asks 60-70 / 20-30 / 10-15 at most / 3 at most). Sheet cells 'hive night', 'stand-ins at night' and '30 m' in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-stepmill-v/dev/stepmill.png: the women are a few dark pixels behind the wheels.

Fix: Move about half of the bone into the middle: cartilage or sinew for the steps' lips and the rear halves of the ribs, bone kept for spine, rail and rib roots. Vary the ribs' thickness and add scutes over the back of the drum. Lift the lit groove under each climber's own feet and hands so that she stands in light at night.

### 7. (minor) The page says her segment and her gait run at 0.25 m/s x climb, but every segment turns at the drum's mean speed: a woman who drags her heels has a step and a gait as fast as her willing neighbour's, although the panel gives each segment its own bar.

Evidence: kind_stepmill.js frame(): v.w[i] eases to on * s[0] (st.w for all); dev_stepmill.py snap() sends sp = RISE_MS * st.w / W_HIVE for every climber; docs/hollow-kinds/stepmill.md, table 'what the browser shows'. The page also calls st.w rad/s at 0.9 while the drum is drawn at 0.25 / 1.74 = 0.14 rad/s.

Fix: Make it true, it is the best sign of resistance the machine could give: snap() sends sp from her own climb() and frame() scales that segment by the same number (the pose's ph already follows v.a). Otherwise correct the page. Say in the page that st.w is the drum's drive, not the drawn angle's rad/s.

### 8. (minor) Wedging an eight-metre drum is almost not seen: a handful of loose specks near the idler and a 12 mm shudder.

Evidence: The builder's review.md notes that fx.png shows nothing for hollow_jam; the builder's own fx_jam_works_side.png (final/devices) shows about ten single specks and a faint puff, and predates the final drum.

Fix: In onFx let the ring and idler kick back against the wedge for half a second and the ribs and crown cables shiver, throw bone dust out of the nip as one soft burst, and take a new picture of the wedge between the teeth from the works side.

## Checked and right
- 25 commits, all signed; owncheck CLEAN, 7 files
- Client contract (devkit run.py): 11 draws and 29754 triangles near, 3 draws and 1774 triangles far, 0 bytes a frame, 0.0013 ms a device, biggest glow step 0.200, no NaN, sound frees every node
- Without power or switched off the drum rests and its lights sink; a tile without st.on runs; layoutOf is read once at placing
- Seats, origin, body_at and the layout's sc agree; the shaft ends where the hall's own shaft run begins (x 37.9 against 38) and turns the same way
- check_pose: 0 failures at 1.50, 1.67, 1.92 m; upright, dressed, neutral in every mode; hands at the rail
- Content boundaries in the pictures, page and panel text I read: nothing found
- Looks: drum light and rail inlay both change the picture (crops/cmp.png, bottom row; the rail only faintly by day). Paddle volume is read by sound(), not listened to
- Panel at 1280 x 860, as far as the gallery's five pictures show it: legible, release steps and lock readable

## Runs
- hollow_devices_gallery --kinds stepmill --sheets all: rendered, every stepmill sheet but fx.png read
- hollow_people_gallery holds, standins: rendered; stand-ins read; the holds rows read in the builder's crop of the same pose file
- devkit client run.py: ALL OK
- check_pose.py: PASS, 0 failures
- check_fit.py slot 0 and slot 3, 4 modes, 3 heights: FAIL, 3 lines each
- test_hollow_factory_client, people, devices, standins: PASS
- test_hollow_shaders: 1 FAIL (galley 122 px), as the builder reports; not rerun on the base
- wheel mesh probe (scratch edit of the kind, reverted): FAIL: half a tooth off at 64 m
