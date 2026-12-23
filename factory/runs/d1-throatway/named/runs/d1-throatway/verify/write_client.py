import json
R="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-throatway/"; O="/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-throatway/vc2/"
K="web/js/hollow/kind_throatway.js"; P="web/js/hollow/pose_throatway.js"
def f(k,p,e,x): return dict(kind=k,problem=p,evidence=e,fix=x)
v=dict(verdict="FAIL",findings=[
f("bug","The clue for the three valve wheels cannot be read on the machine: only ONE of the three signs is ever drawn, and that one is buried in the dark strip behind it.",
 K+" build(): v.sign is S.g.quad (u 0..1) with uCells 3. In bmat.js GLYPH_FRAG the cell is floor(vUv.x + uScroll); uCells only wraps the count, so a plain quad shows cell 0 alone, stretched to 0.45 x 0.15 m. The sign lies at z 0.288, the strip's front at z 0.245, and the strip is only 0.088 m high (verify/facts.mjs): two green slivers above and below a black bar are left. The ribs near the top also stand in front of it. Pictures: "+O+"signs.png (top as built; bottom with the sign moved forward: still one glyph), "+O+"plainp/throatway.png cells 'signs level' and 'signs from a player below'.",
 "Give the sign its own plane with u running 0..3 (or three quads, one token each), put it at least 1 cm before the strip (z <= WORD_Z - 0.07), make the strip at least 0.17 m high, tilt it to a standing eye and move the top ribs out of its view (or put the signs on the switchboard). Check that three different glyphs show, and look at a picture from eye height 1.6 m at 2-3 m."),
f("bug","The mirrored station (the Hub's blood gate) is lit inside out: about a third of its faces have normals pointing the wrong way.",
 K+" mirror(): g.scale(-1,1,1) already turns the normals; the next line negates x again. verify/mirror.mjs, faces against their normals: base.bone 2185 of 6460, base.chitin 788 of 2420, car.chitin 224 of 1094, hatch 204 of 378 (4008 in all parts); the plain variant has 24. "+O+"mirr/throatway.png: hull and gullet pale teal, flat green at night, instead of black lacquer. With the line removed 24 are left and it looks like the plain one: "+O+"mirfix/throatway.png.",
 "Delete the line `if (n) for (...) n.setX(...)` in mirror(), keep the index swap. Check normals against faces for both variants in tests/kinds, and render the 'm' variant."),
f("bug","The car is shrunk as the tube takes it, against the binding ruling of Dec 19 (one fixed full size, never scaled down in transit; the tube swells round the car).",
 K+" frame() step 2: car.scale x,y = 1 - 0.24k, z = 1 - 0.46k: to 76 % of its width and 54 % of its length. "+O+"s2.png, 'launch +0.7' and '+1.1': a small car in a wide ring. The ring (0.965) is already wider than the car's greatest reach (0.925).",
 "Move the car back at scale 1 until its nose is behind the ring, let the iris close behind the nose, then hide it. If the throat must show it, swell the gullet round the car. Check: car.scale stays (1,1,1) through a launch and an arrival."),
f("bug","Her hold on the hatch is never seen. While the server closes the hatch over 8 s (up to 40 s against a full wedge) the browser draws it wide open; once the server has it shut, the browser drops it in about 2 s.",
 "dev_throatway._show publishes dock 2 for the phase 'board' and no key carries trip.c; the kind eases the hatch by dock only (verify/hatch_time.mjs, the same easing worked out: 1.000 open at the end of board, 0.05 two seconds into dock 1). The panel's Hatch meter runs 1 -> 0 meanwhile, so panel and picture contradict each other. scores() allows wedge only at dock 2, where hold.hat stays 1, so the pose's `give` never acts. "+O+"s1.png, 'dock 2>1 +0.2 s' to '+3 s'.",
 "Publish how far the hatch stands open (an own st key in steps of 0.1-0.25, named in doc_delta.md) and ease s.hat to it, so a wedged hatch visibly creeps. Check: at c = 0.5 the drawn hatch is half shut."),
f("bug","Skirts go through the car: at the seat back, its frame and the hull's sides.",
 "tests/test_hollow_people.py on the merge with factory-next 5216302c: its one FAIL is 'nothing of throatway inside her body or through her skirt' (car.bone and car.chitin at her back at 1.50 m; car.chitin at side and front at 1.92 m; long skirt, endure). check_fit.py: about 60 cm2 of car.chitin and 44 cm2 of car.bone at the back at 1.50 m, 13 and 8 cm2 at side and front at 1.67 m. The builder's report names the back only.",
 "Open the seat back below about 0.4 m or move it 6-8 cm back, and keep its frame out of (-0.25..-0.35, 0.34, 0.55). Rerun check_fit at 1.50, 1.67 and 1.92 m, and the people suite."),
f("bug","The poses 'hand against the hatch' and 'palms to the hull' touch nothing, and the words speak of a foot while the picture shows a hand.",
 P+": PALM.x is 0.44 m, the hull's wall at that height is at 0.85 m (verify/facts.mjs): in panic her palms press on air ("+O+"s1.png 'mode panic'). EDGE is 0.50 over the seat, the open hatch's lip 1.37 over it: in resist her hand is in the open doorway ("+O+"s0.png 'mode resist'). The lines, the persona, the panel tip and the page all say a boot or a foot in the hatch.",
 "For wedge put her foot on the sill in the hatch's way, knees together and low, or change the words to a hand that follows the lip's real height. For panic let her reach a surface that is there (the opening's frame, the seat's rim). check(): hand or foot to surface under 3 cm."),
f("bug","A jammed station looks like a working one, and so does a locked one.",
 "Jam publishes only ir 0.5, but the iris is forced wide while a car stands in it (frame() step 4, s.at < 0.93): "+O+"s3.png 'jam empty day' against 'goods view'. Locked changes only the brow's signs, which cannot be read: "+O+"s1.png 'locked night front' and "+O+"s2.png 'unlocked night front'. LESSON 94 asks for a different picture in each state.",
 "Jam: an own state key, some blades caught half shut on the car's tail, no breathing, the ring's groove dim. Lock: the blades clenched round the hull or a bone bolt across the rails. Render both in the sheet."),
f("minor","In the kind's own view one cannot see that somebody sits in it: the occupied, empty and stand-in cells look the same.",
 O+"sheets/throatway.png cells 1, 2, 4 and 6: a black opening with a pale flat patch at its foot, her body hidden. She shows clearly at a yaw of 1.25.",
 "Turn KIND.view to a yaw of about 1.1-1.25 and darken the pale patch. (The coordinator's wish for slits in the shell conflicts with the binding ruling that the car is opaque: ask before building them.)"),
f("minor","From behind and along the row the gullet is a smooth, faceted dark hood: the one weak side of a strong machine.",
 O+"s0.png 'behind day' and 'far side day', "+O+"sheets/rows_throatway.png left cell: a plain polygon outline, nearly no ribs (ribs 4, ribAmp 0.055).",
 "Deepen the rib amplitude and put 3-4 pointed ribBand scutes over the hood; only 338 triangles are left, so take the rest from the wreath."),
f("minor","The switchboard's labels are cut off at its left edge.",
 O+"states/panel_throatway_machine.png: 'he Sanguine', 'he Catacomb'. dev_throatway.NODES puts them at x -1.",
 "Shorter labels ('Sanguine', 'Catacomb'), or x -0.85 and 0.85."),
f("minor","runs/d1-throatway/interface.md, asked for in from_coordinator.md item 7 (binding), is not there; the kind also gives no `in` / `out` point for its crates (item 6, LESSON 138).",
 "ls: no such file; demo/client/run.py prints 'no `out`' and 'no `in`'.",
 "Write interface.md (how a rider gets into transit, moves and is let out; state, saves, out of the world; what the browser draws) and add in/out at the car's sill."),
f("minor","The module text of klines calls a captive 'a girl from the quarries'. The Hollow holds adults only.",
 "sentient/hollow/klines/throatway.py, docstring, line 2.","'a woman from the quarries'."),
],checked_ok=[
"Content: the car is opaque chitin and bone with a side hatch, no sac, pod, egg, skull, face or flesh ring; nothing sexual or reproductive in the pictures, words and labels I read; she stays clothed, seated upright, knees up and together; the unit in the chore picture stands before the machine and does not touch her",
"Look: from the front and the hatch's side a strong, legible, single organism; no pressure, off, no power and broken are each darker than the running machine",
"Pose: check_pose.py 0 failures at 1.50, 1.67 and 1.92 m, both hatch sides; no solid part deeper than 2 cm in her body, soles within 1 cm of the floor; bent, upright and turned bodies tell the modes apart",
"Budgets: near 5 of 9 draws, 13,662 of 14,000 triangles; far 2 draws, 3,340 triangles; 7,047 static vertices; 0 bytes a frame; frame() 0.0003 ms; light step 0.200 of 0.25; sound lets go of every node; junk state and effects without an error",
"Read in the code: a rider whose launch effect the browser got is hidden as model and as crowd figure (entities.js, standins.js), and the effect reaches 128 m. A browser that joins in mid-ride misses it: conduits.js, already in needs.md 8",
"Looks: 'Glow along the tube' recolours lines, slits, signs and seat-side light",
"owncheck CLEAN, seven files only; all 12 commits carry a signature; merges with factory-next 5216302c without a conflict",
],tests=[
dict(name="tests/test_hollow_kind.py --kind throatway (merged with factory-next 5216302c)",result="184 ok, 0 failed, 5 skipped"),
dict(name="tests/test_hollow_people.py (merged)",result="1 FAIL, this kind's: car through her skirt"),
dict(name="tests/test_hollow_factory_client.py --kind throatway (merged)",result="every check printed is ok, then the suite breaks: NameError ONLY in judge(), line 1439, in a file this package does not touch; the checks after that line did not run"),
dict(name="tests/test_hollow_panel_client.py, test_hollow_standins.py, test_hollow_panel_kind.py --kind throatway, test_hollow_registry.py (merged)",result="all pass"),
dict(name="demo/client/run.py --kind throatway",result="ALL OK"),
dict(name="demo/look/check_pose.py, both hatch sides, three heights",result="0 failures"),
dict(name="demo/look/check_fit.py, three heights",result="1 FAIL: skirts through the car"),
dict(name="verify/mirror.mjs",result="mirrored variant: 4008 faces against their normals; 24 once the extra line is removed"),
dict(name="tools/hollow_devices_gallery.mjs, all sheets, plus my state sheets (modes, hatch, launch, arrival, vented, locked, jam, off, no power, broken, mirrored, signs)",result="rendered without errors, pictures read"),
],notes="Judged on f350f157 merged with factory-next 5216302c in a scratch copy; nothing was changed on the branch. NOT seen: the car riding in the tubes (the gallery has none: its hollow_capsule cell says 'nothing drawn') and a real game session. The panel sheets come from a hive that does not run, so readings show dashes. The jam and lock pictures set the tile's state by hand, as _show publishes it. I did not read the commits one by one, only the final client files, the page, the row, the lines and the parts of the server the browser draws from. For the coordinator: test_hollow_factory_client.py uses ONLY in Python where it exists only in its JavaScript part. Probes: runs/d1-throatway/verify/ (mirror.mjs, facts.mjs and the first state sheet are an earlier verifier's, rerun by me). Pictures: "+O)
json.dump(v,open(R+"verdict_client.json","w"),indent=1)
m=["# d1-throatway: verdict of the client verifier: FAIL","",v["notes"],""]
for i,x in enumerate(v["findings"],1): m+=["## %d. (%s) %s"%(i,x["kind"],x["problem"]),"- Evidence: "+x["evidence"],"- Fix: "+x["fix"],""]
m+=["## Checked and right"]+["- "+c for c in v["checked_ok"]]+["","## Tests"]+["- %s: %s"%(t["name"],t["result"]) for t in v["tests"]]
open(R+"verdict_client.md","w").write("\n".join(m)+"\n")
