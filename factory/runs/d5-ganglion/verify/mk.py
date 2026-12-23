import json,sys
R,O=sys.argv[1:3]
f=lambda k,p,e,x:dict(kind=k,problem=p,evidence=e,fix=x)
v=dict(verdict="FAIL",findings=[
f("bug","The junction (JOINT), the service point of `rejoin` and of the catch-all `_`, lies inside solid rock at the deck 1 and deck 3 landing relays of every hive built. The Wright's hand works in the wall there, and the junction knot, the thing a player should see him close, is buried.",
  "JOINT = (0.72, 2.11, -0.23) in the model frame. verify/niches.py on the real blueprints (seed 5; small, medium, large): landing_d1 and landing_d3 have the rock neighbour on model +x (blocks 452 at all three heights, from x 0.5) and the open cell on -x; landing_d2, sanguine, galley_hall, shelf_s and coil_hall are the other way round. The kind's own comment says one side wall stands at +0.5 or -0.5, 'whichever', and that telling parts lie within half a metre of the middle or on both sides; JOINT is on one side only. No gallery shows it, because the gallery has no walls.",
  "Put the junction and its bone claw in front of the niche within |x| < 0.45 and z < -0.5 (for example on the brow, on the other side from the rod), or draw it on both sides and choose the open one per device with layoutOf(dev, at). Point `_` at the same reachable place. Add a check of every service point against both niche orientations."),
f("bug","There is no core. With the cap off the socket is an empty ring one looks straight through, and the grounding rod stands in the hole touching nothing. This is the machine's main sabotage, and the panel, page and lines are all about 'the core'.",
  O+"/c1.png (crown capped / cap off / rod down, in the real renderer): sky and floor show through the ring and the rod's foot ends in mid-air. metal() and parts() build cap, ring, claws and rod, but no core. The done text says 'The core under it is black glass, humming'.",
  "Model the core: a faceted black-glass body seated in the socket and tied into the tangle's rings by filaments, with a dull inner light that dies over the 2 s the plates take. End the rod (ROD_P1) on its surface."),
f("bug","The 'sig' kick is dead: nothing in the game ever sends it, so an order arriving moves neither her nor the machine. The central cause and effect of this kind (an order passes through her) cannot be seen; the beads run the same whether orders come or not.",
  "The pose reads kickEnv(h,'sig',...) at pose_ganglion.js:72. A search of web/js/hollow finds 'sig' only there and in the KICKS list; FX_KICK (index.js:39) maps arc, startle, strike and scream only. The server's hear() logs the order and raises her event but sends no effect and publishes no st key, and onFx only sees hollow_* effects. The builder's report does not mention it.",
  "Carry the order to the client with something this kind owns, for example an order counter in the row's `st` (add it to `reads`). On a change, frame() runs one bright front through trunk, knot, plates and trunks within the light rule and calls D.hub.kickAt(pos, 0, 'sig') or the equivalent. If the hub lacks a way, write it into needs.md; until then do not describe the motion."),
f("bug","'Load on her' reads 1.00 AT THE LIMIT, in red, for a calm, unstrained woman who has just been seated, right above vitals that are all green and a strain of 0.00.",
  O+"/tabs.png and g/panel_ganglion.png. The kind itself feeds the gauge a constant: toll={'rate': 'fn:speaks'}, and speaks is 1.0 whenever the trunk runs; _l_ganglion returns rate x (1 - damp). The builder filed it as needs.md 11, but the input is in dev_ganglion.py.",
  "Feed `rate` a value that means load, for example her strain against the rotation mark (with a small floor while she carries), so it climbs to the limit as she nears 0.6. Check that shunt and damping still lower it (care twins, U-EXP)."),
f("minor","Tall and broad women, and the plate arm, go into the rock on the closed side of the niche.",
  "check_pose.py: upper arms reach x 0.59 calm and 0.60 fighting, hands 0.58, at 1.92 m, and 0.50 at 1.67 m; the wall stands at 0.5 on one side in every niche. The hose and forearm of the plate reach about 0.54 and 0.57. check_fit.py has no walls and passes.",
  "Bring PLATE.x in (about 0.27) and the elbows with it for tall women, and route hose and forearm inside 0.48; or shift seat and plates about 0.1 toward the open side with body_at agreeing."),
f("minor","No power, switched off and broken give the same picture: an intact dark knot. A broken knot does not look broken.",
  O+"/s1/ganglion.png, cells 'no power', 'switched off', 'broken'. The page itself lists 'all dark and still' for all three.",
  "Give broken a shape: a scute hanging, the sac slack and sunken, two trunks parted at their cuffs. It has to be set at the moment of breaking (a broken machine gets no frame()). Give 'off' a last ember in the core that 'no power' lacks."),
f("minor","The pale hoses and trunks are the cheapest part of the picture: in bright light they read as white plastic pipe with hard knees, one radius end to end, and the seat's pad as a small glossy white cushion.",
  O+"/s2/ganglion.png ('plates and seat, day', 'empty seat', 'crown') and g/ganglion.png cell 1. The trunks are swept with radial 4 and 12 segments, the hoses with radial 5.",
  "Draw the trunk sheaths and hoses in chitin or sinew with cartilage only at the rings, more segments at the knees and an uneven radius; tie the pad down with the kit's sinew straps or webbing to the pan's ribs. About 750 triangles are free, more if the hidden back of the knot is thinned."),
f("minor","The spoon of plate at her shoulder blades is a flat black rectangle that does not touch her, although the page says her back is against it.",
  "check_fit.py: back 0.077, 0.082 and 0.090 m from the nearest solid at 1.50, 1.67 and 1.92 m. The rectangle stands out in "+O+"/s2/ganglion.png, 'empty seat, day', and in panel_ganglion_empty.png.",
  "Shape it as scutes on the three ribs and bring it to within 2 cm of her back, with a slot for long hair; or say on the page that it stands behind her."),
f("minor","Texts name things the model does not do.",
  "DONE cap: 'lies in your hand', while the cap swings on a hinge. DONE shunt: 'An outer vein lights from floor to ceiling', while the way round starts at y 1.2. Page and header: lifted threads 'hang curled under the brow', while the picture shows short straight threads, nearly invisible when shunted (s1, 'shunted').",
  "Reword the cap and shunt lines, or run the vein down the root to the floor; curl the free threads and keep a faint light in them while the knot still has power."),
f("minor","In the sanguine alcove the niche is open behind, so the closed side's wall trunk ends as a stump on a free rock face and the back of the knot is in full view.",
  "verify/niches.py: sanguine has air behind the seat and behind the closed side at every height (blocks 0). TRUNK[2] and TRUNK[3] end at z 0.5 with a flare meant to be buried.",
  "End the two wall trunks in the side rock or the roof, or choose their ends per device with layoutOf when the back is open."),
],checked_ok=[
"Every commit is signed; owncheck CLEAN on the seven files",
"Budgets: 6 draws and 13,254 triangles near, 2 and 4,062 far (31 %), vertices 6,188 and 2,481; 0 bytes a frame; frame() 0.009 ms; largest glow step 0.20",
"Bead speed changes only while the beads are faded out; junk state, null vis and sound clean-up pass",
"check_fit.py at 1.50, 1.67 and 1.92 m in relay, tap, scream, drift, fear and despair: 0 failures, skirts and long hair included; soles within 4 cm; palms on the plates except the 4 cm lift of the scream",
"Her pose is upright, legs together, clothed; the stand-in matches the live woman; fear, anger with the scream, hope and despair read differently on her and in the knot's colour",
"Shunted, cap off, rod down, damped and low nerve are each distinguishable; dead without power",
"The nerve glow hue acts on threads, plates and cables while the knot keeps her feeling's colour",
"Panel: all five tabs legible at full height, sequences and disabled steps shown, empty and eased states honest",
"The knot itself, with scutes, brow, tangle and scream, is strong and has its own silhouette; the trunks show where the orders go",
"The restart point (0.39, 2.24, -0.53) is clear of her and of both side walls",
],tests=[dict(name=n,result=r) for n,r in [
("test_hollow_kind.py --kind ganglion","RED: 143 ok, 1 failed (U-E nerve full and empty both 1.00), 1 skipped (U-C); same as the builder's; not run on factory-next"),
("test_hollow_panel_kind.py --kind ganglion","pass"),("test_hollow_standins.py, test_hollow_panel_math.py","pass"),
("test_hollow_shaders.py, test_hollow_factory_client.py, test_hollow_people.py","pass"),
("devkit run.py, check_fit.py (6 modes), check_pose.py","pass"),
("devices gallery, all sheets; people gallery, holds and standins","tool gates pass; pictures read, findings above"),
("own rigs verify/rig.mjs, rig2.mjs (states, looks, tabs, outfits, walls of a niche)","rendered and read"),
("own probe verify/niches.py on the real blueprints","shows the junction in rock on landings 1 and 3"),
("registry, cantor2, controls_fuzz","NOT RUN here: the server lens has them"),
]],notes="No outright content-boundary fault found. One thing to keep an eye on while the core is added: the dark cap in a pale ring on a rounded sac is saved from a wrong reading by its hook and claws; keep them, and keep the socket angular. The grey anchor stool still shows in the standard gallery because this branch's factory-next has no `bare`; my rigs drew without it and the seat stands by itself. My niche pictures put the rock on model +x, which is right for landings 1 and 3 and mirrored for the other places. For the outfit cells I asked for 1.92, 1.5 and 1.67 m, but judge exact heights by check_fit.py, not by those cells. In the panel tabs other than Held the values are dashes only because the stand-in sends no live values. Machine-frame pictures are software-rendered. No whole-world run was made. Pictures: "+O+" (g, s1, s2, s3, c1.png, tabs.png).")
json.dump(v,open(R+'/verdict_client.json','w'),indent=1)
m=["# WP-D5.4 ganglion, client lens: FAIL",""]
for i,x in enumerate(v['findings'],1): m+=["## %d. (%s) %s"%(i,x['kind'],x['problem']),"","Evidence: "+x['evidence'],"","Fix: "+x['fix'],""]
m+=["## Checked and right",""]+["- "+c for c in v['checked_ok']]+["","## Tests",""]+["- %s: %s"%(t['name'],t['result']) for t in v['tests']]+["","## Notes","",v['notes'],""]
open(R+'/verdict_client.md','w').write("\n".join(m)); 
