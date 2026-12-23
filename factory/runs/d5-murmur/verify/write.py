import json,sys
D,O=sys.argv[1:3]
f=lambda k,p,e,x:dict(kind=k,problem=p,evidence=e,fix=x)
v=dict(verdict="FAIL",findings=[
f("bug","Her legs and a long skirt stand inside the plinth at every height, calm: the shins are up to 12 cm deep in it and the skirt is cut at the front, sides and back.",
"check_fit.py (verify/fit.log): chitin|shin+foot 11.8 cm at (-0.20,0.60,-0.38), 1.67 m, speak; bone|shin+foot 12.6 cm, 1.92 m; skirt 1.50 m: side 226 cm2, back 145, front 77, bone 31. Pictures: "+O+"/probe_fit/murmur.png, the 'legs' and 'right side' cells (a plinth corner and a dark arm through the skirt, shins sunk in the bands). Her calves reach back to z -0.23 and the plinth's front is at z -0.385..-0.42. The report does not mention it.",
"Move SEAT.z in pose_murmur.js and dev_murmur.py forward to about -0.2 and pull the plinth's front bands and pad back to z -0.34 (the drawn stool block ends at -0.3125). Move GRIP, arms, step and horn lip with it. Keep the arm struts and shell foot out of the skirt box (x +-0.45, 0.36 behind her). Rerun check_fit.py until only allowed contact is left."),
f("bug","The hood's hinge knots and lowest ribs stand in the upper arms of a tall or broad woman even when calm, the shell and grip ribs in her head when she listens, the arm rests in forearms and elbows.",
"check_fit.py, 1.92 m broad: hood.bone|upper arm 7.1 cm calm, 8.9 cm struggling; chitin|head 8.5 cm and bone|head 7.9 cm in listen; membrane|upper arm 5.3 cm in panic. chitin|forearm 4.7 cm (1.67 m, calm), 5.0 cm (1.50 m, sag); chitin|upper arm 3.5-3.7 cm.",
"HINGE.x 0.46 -> about 0.66, or hinge at z >= 0.3 behind the shoulders. Shell and the t 0.64 grip rib at least 0.08 m further back above y 1.6. Less head turn and tilt in listen (0.42/0.1), or a wider back. Lower the arm rests' rear halves clear of the elbow."),
f("bug","The machine ignores being switched off: with st.on false and a woman in it, rings, hood and script run as if she spoke.",
"run.py: 'switched off it changes 0 of them'. probe_states/murmur.png, cell 'SWITCHED OFF', looks the same as 'speak, between phrases'. frame() never reads st.on, while the server's draws() returns 0 for a stopped machine. The handbook (05_client 2.9, trap 0) wants motors at rest and the glow near 0.3.",
"Multiply `run` by (st.on !== false ? 1 : 0), and let talk, script and the light's rest level use it. See the next finding for one cause that covers all silent states."),
f("bug","The lights claim a voice that is not there. With the cowl up the rings, hood and script are as bright as in speech; silent and resting, the rings still shine. The page says 'No rings: she is silent, at rest, or the cowl is up'. Eased, unconscious, shed and crowd-drawn silent women have the same fault.",
"probe_states/murmur.png, cells COWL UP, SILENT, AT REST. frame(): `quiet` tests only hold.m 'silence' and hold.rs, not hold.cw. The vein's uI has a constant 1.0 base x (0.4+0.6 run), so it never goes out. panel_murmur_failing.png: state EASED, machine fully lit.",
"Drive talk, script and rest light from the server's own fact, st.ph: a timer in v.s reset by each new phrase; about 12 s without one (and at once on cw, rs, silence, st.on false) ease the voice light to a faint ember (uI <= 0.15) and stop the script, all through glowStep."),
f("bug","The panel is untrue while the device has eased for her: it shows EASED and at the same time 'Load on her 1.00 AT THE LIMIT', and wear, speech and vein values as if the horn still drew.",
"gal/panel_murmur_failing.png. verify/eased.py: rate_now gives 0.08 a game hour both without and with ah['ease']. In ease() nothing is spoken and nothing wears her voice. rate_now and vals never look at ah['ease'].",
"In dev_murmur.py treat ah.get('ease') as not drawing in rate_now, vals (drawn, load, whose, veins) and speaking(); add a 'whose' word such as 'None. The horn has let her be'."),
f("bug","The Looks' 'Light hue' does next to nothing here: the player turns it and the machine's violet stays, although its text says 'The colour of its lamps and glands'.",
"probe_states/murmur.png, cell 'Looks: lk_hue red': rings, hood and script stay violet, with only a faint red cast on the lower body. 'Looks: vein red' turns them. kind_murmur.js never reads dev.u.uGlowC; the row's default for lk_hue is #b69cff.",
"Let lk_hue colour the hood's inner light and the script (dev.u.uGlowC) and cfg.vein the rings and veins, or make the vein colour follow lk_hue until the player sets it."),
f("bug","Words promise movements the machine does not make: on the cowl 'The ribs fold back one after another. The horn swings away from her.'; on rest 'The horn's lip draws in'; in silence 'The horn leans a little closer'.",
"klines/murmur.py DONE, dev_murmur.py sentence(). In kind_murmur.js the horn is static geometry, and the hood only rises 0.2 m and tips 0.2 rad as one piece (cell COWL UP). LESSONS: 'Words follow the machine'.",
"Best: make the horn's bell a part of its own that swings aside on cw, draws back on rs and leans 3-4 cm nearer in silence (never into her head box), and fold the hood ribs in sequence. Otherwise change the texts."),
f("minor","From straight in front the horn covers her mouth and half her face, an eye too at 1.50 m, although design.md says 'it never covers her face'.",
"probe_fit/murmur.png (1.5 and 1.67 m, front), probe_moods/murmur.png (all front cells), probe_look/murmur.png (hope 1 front). The gallery's view angle hides it. Bell middle at (-0.21,1.35,-0.79), radius 0.165; the mouth of a 1.50 m woman is near y 1.4.",
"Lower the lip to about y 1.18-1.2, set it further to her left (x about -0.36) and tilt the bell up at her mouth. Check from the front at 1.50, 1.67 and 1.92 m."),
f("minor","The cuffs belong to nothing: two jagged black hoops round her wrists with no tie to the arms, their claws poking into hands, thighs and hair; on the empty machine they vanish.",
"probe_look/murmur.png, cells 'cuff, day' and 'EMPTY close seat, day' (bare arm ends). check_fit: cuffs|thigh up to 4.9 cm, |hair 3.6 cm, |torso 4.2 cm.",
"Root each cuff in the arm's end with a tendon or bone hinge, bring its claws inside 1.1 r, and show it lying open on the arm when nobody sits there."),
f("minor","The look is short of the bar. At hive night plinth, shell and roots are black and the machine reads as a violet hood over a void; at 30 m only the hood and the woman are left. From behind, the shell is a bare black plank. The empty seat is a glossy tufted black cushion, close to a leather armchair beside a gramophone horn. The bell is a smooth faceted cone.",
"gal/murmur.png cells 2, 3, 4, 7, 11; probe_look/murmur.png (EMPTY front night, EMPTY close seat, plinth); probe_moods/murmur.png 'from behind'. The builder names the darkness as a weak point too.",
"Bone or cartilage edges on the plinth's bands and a ribbed keel with tendons down the shell's back. A matte pad of ribs and sinew instead of the gloss. A low voice-light in the root so that the body reads at night. Growth ridges, a chipped lip and tendon webbing on the bell. Triangles are at 13,962 of 14,000: take them from the crook's vertebrae (base.bone 6,998)."),
f("minor","review.md was left with every box unticked; the definition of done (2.0, line 9) wants every cell ticked beside the pictures.",
"out/d5-murmur/final/review.md: all boxes '[ ]', with a short 'Read by the builder' paragraph that calls the poses and seat right.",
"After the repair, tick or annotate each cell, including her fit in the seat."),
],
checked_ok=[
"owncheck CLEAN (7 files); all 4 commits signed",
"run.py: 6 draws near, 1 far in a batch; 13,962 triangles of 14,000; far 33 %; light step 0.200; 0 objects and 0 bytes a frame of its own; junk values, fx, null v and sound nodes safe. The gallery counts 9 near draws and 4 far for a lone device: inside the budget",
"check_pose.py: 0 failures at three heights; my five hold rows read: upright, legs together, hands forward, clothed",
"Phrase, gold for hope, dark cut veins, power 0.05 and hood lift are visible in my renders",
"The Wright's point is on the pipe, away from her",
"Content boundaries in the pictures: adults, dressed, dry, neutral, face outside the hood, nothing on her but the cuffs, no human skull or face in the machine",
"Panel: held (full, seq, failing, empty) from my run; machine, hive, tamper and looks tabs from the builder's pictures: legible. Those tab shots were taken just after she was put in, so I did not see the values running"],
tests=[
dict(name="run.py --kind murmur",result="PASS"),
dict(name="check_fit.py",result="FAIL: 3 (body, skirt, soles 5 cm deep in the step against 4.5 allowed)"),
dict(name="check_pose.py",result="PASS"),
dict(name="hollow_devices_gallery --kinds murmur --sheets all",result="rc 0; all 11 kind gates PASS; every picture read (fx.png and together.png show nothing of this kind)"),
dict(name="hollow_people_gallery holds,standins",result="rc 0; murmur's five hold rows and its stand-in pair read: live and crowd figure agree, dressed, neutral"),
dict(name="own state, fit, mood and look sheets (verify/mkprobe.py)",result="rendered and read; findings above"),
dict(name="devices, words, standins, shaders (branch)",result="PASS, rc 0"),
dict(name="test_hollow_people --no-browser",result="branch: 2 failed (the suite's module copier); PASS on the new factory-next d6a9bea and on the branch merged with it"),
dict(name="test_hollow_factory_client",result="branch: 2 failed (arbour pose, N-5b count 44). Merged with d6a9bea: only N-5b. d6a9bea alone: 1 other failure, a timing check on cradle (0.0545 ms), not rerun in the timed lane"),
dict(name="test_hollow_panel_client (merged tree)",result="PASS")],
notes="factory-next moved from 4bf2378 to d6a9bea while I worked; the branch merges into it without conflict (tried uncommitted in my own worktree). N-5b still fails there with 'moved []': the branch gives 44 cases where the builder says the suite expects 40; I did not open the suite to confirm that number. For the closer: at full voice the shared load formula puts the gauge at 1.00 AT THE LIMIT (0.08 over a reference of 0.06, per controls.md), which reads harsh for ordinary speech. Verdict files: "+D+"/verdict_client.md and .json; pictures in "+O+".")
json.dump(v,open(D+"/verdict_client.json","w"),indent=1)
m=["# WP-D5.3 murmur: verdict, browser and pictures: "+v["verdict"],""]
for i,x in enumerate(v["findings"],1): m+=["## %d. (%s) %s"%(i,x["kind"],x["problem"]),"Evidence: "+x["evidence"],"","Fix: "+x["fix"],""]
m+=["## Checked, right"]+["- "+x for x in v["checked_ok"]]+["","## Tests"]+["- %s: %s"%(t["name"],t["result"]) for t in v["tests"]]+["","## Notes",v["notes"]]
open(D+"/verdict_client.md","w").write("\n".join(m)+"\n")
