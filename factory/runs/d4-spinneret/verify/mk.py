import json, os
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-spinneret/"
O = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-spinneret-v/"
f = lambda kind, problem, evidence, fix: dict(kind=kind, problem=problem, evidence=evidence, fix=fix)
v = {"verdict": "FAIL", "findings": [
 f("bug", "The spars run lengthwise through her arms: the bar lies inside her forearm, hand and upper arm, and its claw tip comes out through her fist like a nail. From the front no spar is seen at all, so she seems to hold her hands in empty air, and the pose's main idea (hands on the spars) cannot be read.",
   "devkit check_fit.py (handbook 06_look.md; not mentioned in the builder's report) FAILS: bone (moving) 11.5 cm in the forearm, 11.4 cm in the hand, 10.1 cm in the upper arm (1.67 m broad). With the cuffs hidden (runs/d4-spinneret/verify/nocuff) the arm figures stay; with the spars hidden (verify/nospar) they are gone. The devkit's own example kind_look.js shows no failure in the same tool. Pictures: out/d4-spinneret-v/sk_hands_skirt.png and sk_hands_broad.png cells 1, 4, 9; out/d4-spinneret-v/dev/spinneret.png (the spike under the fist). Cause: kind_spinneret.js bones() draws the spar on the line y = GRIP.y .. GRIP.y + 0.05, z 0.3 .. -0.17, x = 0.40 .. 0.42, which is the axis of her forearm. The kind's own check (tests/kinds/spinneret.py _model: 'nothing of the machine stands where she stands') reads only parts().base, so the moving spars and cuffs are never measured.",
   "Lay each spar UNDER the forearm (its top about 2 cm below the arm of the broadest woman, roughly 10-13 cm lower than now), let only the knob rise into the palm, and end the claw below and before the knob, clear of the fingers. Move the reach target and holding()'s empty and line points with it. Then make check_fit.py pass at 1.50/1.67/1.92 m, all looks, spars up and down, and let the kind's own check measure the moving pieces too."),
 f("bug", "The wrist bands cut into tall and broad women: into the hips, the thigh and a long skirt; on a broad arm the forearm's corners stand out through the band.",
   "check_fit.py with the spars hidden still FAILS: 6.8 cm in the torso and 2.4 cm in the thigh (1.92 m broad); about 197 cm2 (front) and 166 cm2 (side) through a long skirt at 1.92 m. With the cuffs hidden both skirt rows vanish. sk_hands_broad.png cells 1 and 9 show the forearm box breaking through the band. holding() scales the band by half the arm's WIDTH + 0.45 px, less than the half diagonal of a square arm.",
   "Set the band's radius from the half diagonal of the arm (sqrt(armW^2 + armD^2) / 2 + a little), or make the band a rounded square; move the grips outward (x about 0.47-0.5, or by her hip and skirt width) so band and spar clear a long skirt at 1.92 m."),
 f("bug", "The board, the spine's root and a rib stand inside her: head scutes in the back of a tall woman's head, the lower board and root through the back of a long skirt.",
   "check_fit.py: chitin 8.3-9.0 cm in the head at (0.02, 1.60, 0.34), 1.92 m, 'watch' (she tips her head back there: pose headX -0.2); chitin about 129 cm2, bone about 47 cm2 and 15 cm2 through a long skirt at 1.50 m, z 0.23-0.26, y 0.10-0.15.",
   "Move the upper scutes back or shorten them where her head swings, and tip the head less in 'watch'; keep everything below y 0.4 behind z 0.33 (the skirt's back at 1.92 m) or raise the board's foot. Recheck with check_fit.py."),
 f("bug", "'Withdraw the lines' and 'Rinse' are not drawn: after both steps the two red lines still run into her elbows, lit and flowing. The words say 'Two lines slide back into the board' and 'The trough runs clear'.",
   "kind_spinneret.js holding() draws the lines whenever there is a woman, with uI at least 0.28 and uSpeed at least 0.1, and reads no state for them. runs/d4-spinneret/verify/panel_states.py: after rinse and withdraw the place has lines False and circuit_ml 0, but the tile's st and her hold snapshot carry nothing about the lines. LESSONS ('State keys', 'Words follow the machine') allows a new st key for exactly this and requires the picture and the words to agree.",
   "Publish the lines' state (a small st key, e.g. `ln`: 0 out, 1 in, 2 filled; name it in doc_delta.md) and draw it: dark and still when rinsed, drawn back onto the rails when withdrawn, set again by the Wright."),
 f("bug", "The panel contradicts itself when the machine spares her: at the platelet floor, or eased because her body is failing, 'Load on her' still reads 1.00 AT THE LIMIT in red beside 'SPARING HER' and 'It stands still'.",
   "verify/panel_states.py: at the floor toll v 1.0 with word 'It stands still: her platelets are at the floor.' and pull pace 0.0; the same when eased. Picture: out/d4-spinneret-v/tabs/panel_spinneret_at_the_platelet_floor_held.png. Cause: toll={'braked': 'fn:braked'} and vals()['braked'] covers only stopped, sealed and snarled.",
   "Feed the toll a value that is true whenever nothing is drawn (e.g. 'still': why is not None) and keep 'braked' as it is for the brake verb. Add a check: pace 0 means toll 0."),
 f("bug", "Sealing the gland is hardly to be seen. The words say it 'clenches and goes grey'; the model only dims its rungs and stops the drip. The claws and core do not move or change, and the lock's glyphs go on flashing on the comb while the panel's own pulse strip is dark.",
   "out/d4-spinneret-v/stA/spinneret.png (sealed, stopped, spars down): the gland has the same shape and surface as when it works, and the glyph is lit in the empty, stand-in, close-night and chore cells. racking() only multiplies uI by 1 - 0.85 seal; marking() never looks at st.seal although _pulse() on the server returns zeros when sealed.",
   "Make the five claws moving pieces that close over the core when sealed and open again as a Wright regrows it, with the core turned grey; let marking() go dark while st.seal is set."),
 f("minor", "The clot-silk is never seen as silk: the bobbins on the spindles and on the rack are bone-coloured cotton reels, and the 'Thread sheen' look does not touch them. The product of the machine reads as more bone.",
   "out/d4-spinneret-v/stA/spinneret.png, cells 'working state' and 'close look'; bobbins() goes into the bone SKIN mesh. CLIENT 6.14 asks for a silk-coloured winding.",
   "Give the windings their own silk part (a second skinned draw or the silk fluid colour; 9 draws are allowed and 5 are used in a batch), tinted by cfg.sheen, flanges of bone."),
 f("minor", "The spindles are too small for the machine they name. The page says 'two great chitin spindles whirl with flyers orbiting'; they are 31 cm needles of bone at the comb's end, with wire-thin flyers, not seen from 3 m.",
   "out/d4-spinneret-v/dev/spinneret.png day cell and c1.png; SPIN_L = 0.31, flyer radius about 0.1.",
   "Enlarge the two live spindles (length 0.5-0.6, flyers of radius about 0.2, dark chitin) so that they lead the comb, or change the page's words."),
 f("minor", "The look is short of the bar in places: the machine is mostly pale bone, thin and wiry; the tread is a plain bevelled tile with a pink rim and a gap to the machine; the back of the board is a flat smooth slab with a hard, straight green edge at night. The wheel, the vertebral spine, the gland and the crouched drive are good, and the silhouette is its own.",
   "sketch.py: 60 % bone, 37 % dark, 2 % middle from the view (06_look.md: bone at most 10-15, dark 60-70, middle 20-30); out/d4-spinneret-v/dev/spinneret.png cells 1 and 3, c3.png.",
   "Lacquer-dark felloes, rod and vertebrae with bone only at edges and tips; sinew at the joints; roots of the spine grown over the tread's rim; a ridge of spines and ribs down the board's back."),
 f("minor", "Her line about the wheel is false: 'One turn of the big wheel for thirty of the small ones. I counted.' The drawing makes about five.",
   "klines/spinneret.py, spinneret.watch; kind_spinneret.js turning(): wheel 1.5 sp rad/s, spindle 6 + 2 sp rad/s, so 8 / 1.5 = 5.3 at full speed.",
   "Say five, or slow the wheel to match."),
 f("minor", "The page says Wrights work at 'the trough, the wheel's rocker and the gland', but no service point is at the gland: a sealed gland is regrown at the trough.",
   "KIND.service: unjam, repair, regrow and service all at [-1.02, 0.98, -0.24]; CLIENT's chore table puts the regrowth at the gland (reach up, canister). The gallery's chore cell shows the Wright bent over the trough.",
   "Correct the page, or place the unjam point where the hand reaches the gland's side, still clear of her."),
], "checked_ok": [
 "Read the seven files at the branch head and the branch's file-level diff; I did not go through the ten commits one by one. All ten carry a signature; owncheck CLEAN (7 files)",
 "Devkit client gate run.py: ALL OK - 13716 triangles near, 5172 far (38 %), 5 draws in its batch and 9 alone, light step 0.200, 0 THREE objects and 0 bytes a frame from this kind, junk states and unbuilt device survived, sound nodes released",
 "Gallery's automatic gates pass on the final commit (exit 0, no browser errors)",
 "check_pose.py: 0 failures at 1.50/1.67/1.92 m, six modes; hands within the grip; poses upright, neutral, clothed in the holds rows read (at the spars, lowered, pulling crooked, light-headed)",
 "Content in the pictures I opened: nothing sexual, no wound, no enclosing sac, no human skull, clothes whole and dry, lines only at the inner elbows; the Wright's hand on the trough",
 "All five panel tabs drawn in Chromium with values from a stand-in hive that had run (Machine, Hive and Looks had never been pictured): legible, no browser errors",
 "The three clue glyphs on the comb are the same three as the panel's toggles",
 "Site: in six generated hives (seed 1234) the wheel clears the ceiling and neighbours stand 3 m apart; in the small hive's Sanguine Hall the wall begins 0.5 m behind the middle of the cell, so the spine's back is partly in the wall",
], "tests": [
 {"name": "devkit check_fit.py", "result": "FAIL 2: body and skirt (findings 1-3)"},
 {"name": "devkit check_pose.py", "result": "pass, 0 failures"},
 {"name": "devkit client/run.py", "result": "pass, ALL OK"},
 {"name": "hollow_devices_gallery --sheets all", "result": "rc 0; every sheet opened. fx.png labels hollow_bobbin 'nothing drawn', but its cell shows the bobbin in the air over the comb; together.png shows no machine at all, only the floor, so it proves nothing"},
 {"name": "hollow_devices_gallery, own state and tab variants", "result": "rc 0, twice, from a throwaway copy with changed demo states and panel values"},
 {"name": "hollow_people_gallery holds,standins", "result": "rc 0; the four spinneret holds rows read; the spinneret's stand-in read: same stance and hands as the live woman, dressed (trousers for her skirt, as for other kinds)"},
 {"name": "test_hollow_factory_client", "result": "FAIL 2: N-5b (the pin of 40 cases) and memory's frame() 0.0672 ms against 0.05, another kind's timing, not rerun in the timed lane; factory-next passes"},
 {"name": "test_hollow_panel_math", "result": "FAIL 1: the suite's own time, 5.2 s against 5 s, under load; factory-next passes; not rerun"},
 {"name": "test_hollow_chores", "result": "FAIL 2, the two the builder reports (the suite expects no job with a service row); not run on factory-next by me"},
 {"name": "test_hollow_people --no-browser, panel_client, standins, shaders, biomech", "result": "pass"},
 {"name": "verify/panel_states.py", "result": "ran without error; shows findings 4 and 5"},
], "notes": "Not run by me: test_hollow_kind, the world suites, the timed lane, and the machine inside a running hive with a player. Every picture is the gallery on software WebGL or the devkit's sketch. The state pictures come from a changed copy of the kind (demo states and camera only). factory-next moved during my work (kits and kitc merged: service points now in the model's frame): merge it and check the three service points again. One slip of mine: 'hollow_devices_gallery.mjs --help' has no help and started a full render outside the browser lane for about two minutes at 10:41, writing to /tmp/hollow_devices_gallery; I removed that folder. It may have slowed other agents' timing runs then. Evidence: " + O + " and " + D + "verify/."}
json.dump(v, open(D + "verdict_client.json", "w"), indent=1)
L = ["# Verdict (client and pictures): d4-spinneret - " + v["verdict"], "", "On fp/d4-spinneret at bfe80bb.", "", "## Findings", ""]
for i, x in enumerate(v["findings"], 1):
    L += ["%d. **%s** - %s" % (i, x["kind"], x["problem"]), "   - Evidence: " + x["evidence"], "   - Fix: " + x["fix"]]
L += ["", "## Checked and right", ""] + ["- " + c for c in v["checked_ok"]] + ["", "## Tests", ""] + ["- %s: %s" % (t["name"], t["result"]) for t in v["tests"]] + ["", "## Notes", "", v["notes"], ""]
open(D + "verdict_client.md", "w").write("\n".join(L))
