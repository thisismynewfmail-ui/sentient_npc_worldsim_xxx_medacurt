import json
R='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galley/'
P='out/d1-galley-v/'
def f(k,p,e,x): return dict(kind=k,problem=p,evidence=e,fix=x)
F=[
f("bug","While the vital floor eases a failing woman, the panel, tile and model still show her rowing at full stroke.",
 "verify/eased.py sets ahold['ease']='blood loss'. Pull stays 1.0, rate 0.5, 'She pulls clean on the drum.', benches 8 x 1.0, gain 0.44, rows 8, sr 24, ship bits 0. panel_galley_failing.png shows EASED beside 'LOAD ON HER 0.50 STEADY'. The ledger (eco_units) does skip her, so panel and main disagree. dev_galley.py:539 body_text reads ah['eased'], which nothing writes (the framework key is 'ease'), so 'The loops hang loose' never appears. LESSONS 58 and 111.",
 "Make pull(), _bench, _her, Crew and tile() read one helper: a woman with ah['ease'] pulls 0, has load 0 and her oar bit set in st.ship (without writing the place's own record), with the word 'The hull is sparing her.' Read ah.get('ease') in body_text. Add an own check."),
f("bug","A whispering woman turns her head away from the neighbour across the keel; the pose's own whisper turn never runs.",
 "The row's hm maps whisper to 'talk', and captive_mind sends that name as hold.m, so `h.m === 'whisper'` in pose_galley.js never matches. The last line then adds 0.2*C.side. poses.js:290 gives side -1 for even slots, where bank is +1, so headY is -0.2*bank; the intended turn to the keel is +0.24*bank. Read from the code; not measured on a live model.",
 "Test h.m === 'talk' (or C.md.talk) and turn by +0.24*bank; delete the C.side line. Add a pose check on headY for both banks in mode 'talk'."),
f("bug","The look 'Gasket flesh' does not colour the gaskets.",
 P+"st_d/galley.png, 'flesh default' against 'flesh blue': gaskets and pumps stay the same crimson. The gaskets are static material 'flesh'; frame() sends cfg.flesh only to the web's veins, the drum's veins and the pumps' faint glow (st_b, last cell: the web's veins turn blue).",
 "Draw the gaskets with a per-device colour (for example in the membF draw with the drum's or web's uniforms), or rename the control to what it does ('Veins of the hull') in the panel and on the page."),
f("bug","The sap pipes do not show the sap: empty, slack and full all read as a full yellow pipe. This is the device's main reading.",
 P+"st_d/galley.png, sap 0.7 / 0.2 / 0 at night: mean pipe colour 151,135,56 / 119,110,47 / 95,91,43. At sap 0 the pipe is still solid yellow from end to end. uLevel is fixed at 1 and uAlpha never falls below 0.55. In st_b/galley.png pw 0, sap 0.1 and broken look nearly alike at the kind's normal view.",
 "Drive the level from s.sap (uMode 0 or a level clip), with dark ribbed empty pipe above it; let uI and uAlpha approach 0 at sap 0; collapse the pipe's ribs under 0.25. Compare stills at 0, 0.2, 0.5 and 1."),
f("bug","The far sap beacon has the wrong colour: it shows the generic green glow, not amber.",
 "kind_galley.js beacons[0] gives the colour 'sap', but devices.js:2514 beaconCols accepts only '#rrggbb' and otherwise falls back to uGlowC (line 2499). In dev/galley.png's 70 m cell the light is green and nothing amber shows.",
 "Give a hex colour ('#ffc040')."),
f("bug","The per-kind panel budget fails, although the row is live.",
 "test_hollow_panel --kind galley and test_hollow_panel_kind --kind galley: held tab 0.372 ms and 0.648 ms against 0.3 in my two runs, both with my other suites running beside them, so the size is inflated by load. The server verifier's logs of the same checks (115229_30958, 115320_32377) show 0.338 and 0.327, and the builder reports 0.36 on a quiet run.",
 "Take the remaining cost out of the kind's share (cache _bench per slot and beat). If the panel's own 0.22 ms leaves no room, get the shared limit or panel.py changed (needs.md 1) before this merges live."),
f("bug","The soft loops that hold her wrists are named everywhere and drawn nowhere. Wrapping her hands, padding her crown and greasing the gasket also change nothing one can see.",
 "PERSONA, body_text, the page ('both hands on the oar in soft loops'), the verbs 'Slip the loops', 'Slip every loop', 'Spring her loops' and the DONE texts. kind_galley.js and pose_galley.js contain no loop; every close picture (st_c) shows bare hands on a bare shaft. LESSON 125.",
 "Model two sinew loops an oar at OAR.hand that hang open on an empty, shipped or freed oar and close round her wrists while she rows; show a cloth wrap on them from a small published mask. Otherwise reword every text."),
f("bug","Parts of the machine stand in her clothes: a long skirt goes through the bench, and the oar's butt goes into a broad woman's forearm.",
 "check_fit.py on slots 0, 1, 5 and 6: 2 failures each. Slot 0: forearm 6.9 cm (1.67 m, broad, slump with the oar out), foot 5.7 cm into its plate (1.92 m), skirt: chitin 258 cm2 at the side and 61 at the back, bone 122 and 47. Visible in dev/galley.png 'night, another side' and people/hollow_holds.png (galley, holding it back). The tool's 14 cm for the hand is its box closing on the bar and is not counted.",
 "Shorten the bench (len 1.16) to about her hips' width, or round its ends down and pull the frame under the pad so the skirt falls over it; drop the front rail. Shorten OAR.end or lift the elbow for broad builds; lower the plate's near edge about 4 cm. If person.js's drape is the rest, route it in needs.md with the numbers."),
f("boundary","Smooth shafts with free blunt round ends: the hammer is a round ball on an upright stalk, and foot rails and arms end in cut round stubs.",
 "Binding LESSONS 38a, 62 and 126 forbid it as a boundary risk. "+P+"st_a/galley.png 'bow: hammer', st_d 'drum glow' cells, dev/galley.png day cell: a smooth sphere on a long pale stem is the tallest thing at the bow. The foot rails and bench rails end in open round cuts in every close cell.",
 "Make the hammer's head a hooked, asymmetric beak or knuckled claw of plates, wider than tall, growing out of the neck's vertebrae with ribBand scutes and tendonWrap. End the foot rails, bench rails and socket arms in claws or roots in the floor and the strakes."),
f("bug","The look falls short of the bar: the silhouette is good, but close up it reads as black hose, yellow plastic pipe and red glass bulbs.",
 "Hull spine: a smooth glossy tube with small bone rings and hooks standing on it, the vertebrae sunk out of sight (st_a 'spine'). Drum shell: a smooth black ball from every outside view. Sap pipes: flat yellow, faceted, a hard knee at the stern. Pumps and gaskets: glossy red onions and cherries (LESSONS 38c, 126). Pump hoses: flared black ends cut raggedly through the pipe (st_a 'keel' and 'keel night'). At night, apart from the pipes, the machine is near black (dev/galley.png, night cells).",
 "Raise the vertebrae out of the cord (thinner cord, larger bodies that touch). Plate the drum shell with overlapping pointed scutes. Rib the pipes with cartilage hoops and give them a level and sediment. Make the pumps matte, veined and strapped with sinew. Join hoses to pipes with collarAt or a boneKnot. Add seam glow along the keel and gaskets. Pay for it from the hidden inner geometry: only 236 triangles are left of 30,000."),
f("minor","Where the product goes cannot be seen: the sap pipes start at the floor by the stern and stop in the air at the drum.",
 "Coordinator rules 5 and LESSON 137 want a main that leaves the machine with a root flare or coupling and moves at the true rate. PIPE ends at (0.16, 2.78, -4.95) under the hull's head, with visible cut ends in st_a 'drum from benches'. The page says 'The sap main leaves it for every deck'.",
 "Run both pipes into one ribbed main that dives into the floor at the stern through a rootFlare and pulses with s.sq and s.flow; close the bow ends into the hull's skull."),
f("minor","Every fresh, healthy woman is marked WARN, and her load reads 'STEADY' in yellow; the chips' numbers have no names.",
 "dev/panel_galley.png: energy 100 %, pain 0, strain 0.00, yet eight yellow WARN chips reading '0.00 1.00' and load 0.50. bite() starts at 0.5 by design. The slot map declares three fields, the picture shows two.",
 "Start bite() at about 0.3 so fresh arms are green and the shift's end is red; keep at most two fields and name them in the section's tip or with a short unit."),
]
OK=["owncheck CLEAN (7 files); all 18 commits signed",
"9 draws, 29,764 triangles near; static 16,315 and far 1,317 vertices; largest glow step 0.20 (limit 0.25); no shader or device errors",
"The pose allocates nothing; G9 envelope clean at 1.50, 1.67 and 1.92 m; hands 0 mm off the oar in the pose's checks; soles on the plate within 4.5 cm; the crowd figure matches the live woman",
"Oars, rack, rod, wheel and pin follow st.sr, st.cpl and st.ship: shipped oars lie along the keel, the pin stands out when uncoupled; motion is driven by live*pwK, so it stops at pw 0 (read in the code)",
"Drum glow and Sap hue change what they name; the open valve shows its amber haze",
"Seats agree with the hall's layout (even slots at +2); the Wright's lever stands at the hall's stand and the picture puts his hands there",
"Pictures: every person adult, dressed and neutral; nothing sexual, no gore, nobody enclosed; shipped, spent, despair and call read clearly; the 30 m silhouette holds"]
T=[["owncheck and signatures","CLEAN; 18 of 18 signed"],["test_hollow_factory_client --kind galley","PASS"],["test_hollow_shaders --kinds galley","PASS"],["test_hollow_people --kind galley","PASS"],["test_hollow_standins","PASS"],["test_hollow_panel_client","PASS"],["test_hollow_biomech","PASS"],["test_hollow_kind --kind galley","PASS: 184 ok, 0 failed, 2 skipped"],["test_hollow_panel --kind galley","FAIL 1: held tab 0.372 ms against 0.3, run beside eight other suites"],["test_hollow_panel_kind --kind galley","FAIL 1: held tab 0.648 ms against 0.3, run beside eight other suites; not rerun quiet by me"],["check_pose.py, seven modes","PASS, 0 failures"],["check_fit.py, slots 0, 1, 5, 6","FAIL 2 on each: body and skirt"],["devices gallery, all sheets","exit 0; device sheet and the five panels read; no hold sheet is made (no such verb)"],["states gallery (temporary copy of the tool), 45 cells","read: states, looks, modes, close views"],["people gallery","exit 0; the Galley's five hold rows read"],["verify/eased.py","shows the eased fault"]]
N=("FAIL: the chain of motion and the silhouette are good, but readings lie (eased woman, sap pipes, whisper, gasket look) and the close-up look is not yet at the owner's bar. "
"Not checked: fx.png, together.png, hollow_standins.png and the chores sheets were rendered but not read; sound was read in code only; whisper's direction comes from the code; no real session was run. "
"At 70 m the people are drawn with no machine under them: far tier 2 is beacons only by the framework's rule, so this is a note for its owner. A grey-brown block on the keel in the top views looks like the framework's anchor block (kitc's repair). "
"I did not re-run the panel suites on the base, where the Galley is only a stub. The server verifier's logs share runs/d1-galley-v/logs; the only results of its quoted here are the two panel timings, marked as such. "
"Pictures are in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-galley-v (dev, st_a to st_d, people).")
v=dict(verdict="FAIL",findings=F,checked_ok=OK,tests=[dict(name=a,result=b) for a,b in T],notes=N)
json.dump(v,open(R+'verdict_client.json','w'),indent=1)
m="# WP-D1.5 galley: client verdict: FAIL\n\n"+N+"\n\n## Findings\n"
for i,x in enumerate(F,1): m+="\n%d. **%s**: %s\n   - Evidence: %s\n   - Fix: %s\n"%(i,x['kind'],x['problem'],x['evidence'],x['fix'])
m+="\n## Checked and right\n"+"".join("- %s\n"%x for x in OK)+"\n## Tests\n"+"".join("- %s: %s\n"%(a,b) for a,b in T)
open(R+'verdict_client.md','w').write(m)
