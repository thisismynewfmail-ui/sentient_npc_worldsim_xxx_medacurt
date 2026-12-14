# Study and the hive's own organs - device concepts

Lens: the aliens studying, copying and integrating people, and the living hive itself. Fifteen concepts, each in the full template. Rates are per game hour (50 clock s) unless marked; 'clock s' are clock seconds. Six earlier drafts that duplicated the mind, energy and fluids lenses were replaced; their unique parts are listed under Notes as grafts onto those lenses' concepts.

## Contents

1. The Anatomy Lantern - Study - imaging and anatomy
2. The Glyph Coffer - Study - cognition and puzzles (locks)
3. The Shifting Warren - Study - cognition: a spatial puzzle and the study of escape (one or two captives)
4. Mirror Hands - Study - skill capture (the mimicry of craft)
5. The Physic Table - Study - medicine, through a captive's compassion (two captives)
6. The Stride Mirror - Mimicry - gait (feeds the Masks)
7. The Habit Theatre - Mimicry and social study (two to four captives, loose)
8. The Understudy Glass - Mimicry - lure rehearsal (a captive and a Mask)
9. The Letter Loom - Mimicry - her hand and her words, sent home (feeds the Masks and quiets the towns)
10. The Interpreter's Throne - Study - translation, from the hive to people (the hive's mouthpiece)
11. The Dilemma Scale - Social study - trust and betrayal (two captives)
12. The Votive Hall - Study and social experiment - devotion (three to six captives)
13. The Inmost Heart - Hive organ - the heart (one woman's pulse is the hive's temper)
14. The Ganglion - Hive organ - the nerves (efferent: the Cantor's will out to the devices and crowns)
15. The Palate - Hive organ - the gut (with the study of taste)

---

## 1. The Anatomy Lantern

**Alien name.** Uloush-Ithe ('light-that-sees-through')

**Lens.** Study - imaging and anatomy

**Purpose.** The hive learns the human body as a species: how bones bear load, how vessels branch, how a heart and lungs answer strain. The Lantern images a standing woman through her clothes - skeleton, vessels, the beating heart - and every new kind of body it charts (tall, slight, old, strong) teaches the hive to run its body devices closer to what bodies can give without breaking. Grading each woman stays with the Grading Carousel and the Assay Pillar; the Lantern is the hive's anatomy school, and its spectacle.

**Inputs.** Power 0.02/clock s while scanning; 1 lumen per chart (the rings burn it). A captive whose body type the hive has not charted (a height, mass and age bucket), or one a frame or cocoon keeps losing to faints; awake or asleep. The Cantor sends new stock here after the Maw when the Lantern is free.

**Outputs.** hive.study.anatomy += (1 - anatomy) x 0.06 x novelty per chart (novelty 1.0 for an unseen body type, down to 0.2). Body devices then yield more inside the same safeties (frame gems finer by +10% x anatomy, cocoon geodes grow +25% x anatomy faster) and falter less (faints at the frame x (1 - 0.5 x anatomy)); Keepers' stings and Reapers' lashes are dosed truer (senseless 60-100 s instead of 90-150: fewer falls). Her chart (taken.chart) for the panel, and a 'fitted' flag the frame reads. An Anatomy Plate - a pane of dark glass etched with her glowing chart - drops into the output tray, then onto the belt to the vaults.

**Hold.** Standing upright on a turning bone disc (hold.k 'lantern'; p = c, y = ay + 0.25, yaw advancing with the disc); wrists a hand's breadth out from her sides in chitin cuffs on two vertical glass rods; a padded ribbed cradle behind the back of her head; ankles in soft resin cuffs. One slot. Nothing is removed: the rings see through cloth.

**Body.** A chart is three scans of half a game hour (25 clock s each). Each time a ring passes her head a stillness field holds her (['paralysis', 0.25, 6 s]; never more than 20 s in any 60). The rings warm her: temp +0.3 C/h, held at 37.6 (they dim to keep it there). The turning makes her queasy: nausea +0.1/h, the disc stops above 0.35. Thirst +0.02/h (fed). Touches: wrists pressure 0.3, head pressure 0.3, feet pressure 0.2. Safety: no scan while nausea > 0.4 or temp > 37.6. Recovery: warmth and nausea gone within a game hour; nothing lasting.

**Mind.** Events 'scan' (the field: she cannot move), 'ghost' (she sees her own skeleton and her heart beating, drawn in light on the glass beside her), 'charted' ('they know me now, inside'). Modes: still, watch_ghost (dread and an awful awe; the curious and intellectual linger here - a captive physician watching gains medicine +0.02 a chart), count (the rings), struggle, plead, turn (head following the rings), despair. Her will: between rings she can twist (ah['blur']): a blurred scan repeats, so the stubborn slow a chart by a third. Women held on the theatre's tiers see her ghost too, and one from her town says her name.

**Machine look.** A 2x2 cylinder 5 high of dark green glass hooped with black chitin ribs like a standing ribcage, capped top and bottom with discs of pale bone. Inside, three rings of green-white lumen light ride up and down. On the outer glass, a life-size ghost of her in glowing cyan lines: only the skeleton, the branching vessels and the slow dark beat of the heart, the lungs two faint clouds - never the body's surface or outline. Above, a swollen resin lens-bulb with a muscular iris; round the base, bone range-finders throwing threads of light that never touch her.

**Animation.** Rings sweep in 6 s passes; the disc turns her 9 deg/s while scanning; the ghost draws itself line by line behind each ring (vessels branching like frost on glass) and its heart beats in time with hers; the iris dilates as a ring crosses her face; light-threads flick over her. Her: shoulders rising with each breath, a fine tremor while the field holds, eyes chasing the ring then locked ahead, fingers flexing in the cuffs, a twist of the shoulders the moment the field lets go, a slow sideways look at the ghost.

**Aliens.** A Wright runs it (job 'chart', weighted by uncharted body types in stock x (1 - anatomy)) and between charts studies the ghost (0.4, 8-14 s). The Cantor walks the theatre's tiers on its rounds, and its dais's glyph ring flickers with each finished chart. Keepers do the transfers: the Cantor's rotation sends new stock here after the Maw when the Lantern is free, and any woman a frame has dropped twice.

**Player controls.** Her chart as an interactive anatomical diagram - click a part for its hp, pain, fracture, infection and bone density - with live HR, BP, SpO2, temp, blood volume and loss, nausea and her med list: a diagnostic for any rescue. Scan progress (3 pips); the hive's anatomy gauge. Dials that only ease: 'Ring intensity' (down: slower, cooler) and 'Disc speed' (down: less nausea). Release is timed: 'Unclamp her' arms only while no ring is on her - a sweeping ring indicator, click in the gap. 'Lift the plate' takes the Anatomy Plate (valuable; a town doctor pays well). Sabotage in three steps: open the lens housing, turn the focus collar to a wrong notch, close it. Every chart after that is smeared: the hive learns nothing and its fitted devices fall back on their stricter default safeties. A Wright looking the machine over finds it at 0.3 a visit (repaired; nobody blamed).

**Events.** A ring sticks (temp climbs to the cap, vents hiss, the scan aborts); the lens clouds below power 0.3 (scans fail); a blurred scan repeats; power loss (rings stop, the field drops, cuffs open with the framework's power_fail); after she leaves, her ghost lingers on the glass and fades over 60 s; a chart shows a hidden fracture, and the Cantor sends her to the Physic Table or the Mending Arbour.

**Synergy.** Sorting Maw (first stop after intake), Harvest Frame (fitted: fewer faints), Lithic Cocoon and Hush Cradle (anatomy), Physic Table (the chart shows where she is hurt), the Grading Carousel and the Assay Pillar (husbandry and fluids lenses: they grade each woman, the Lantern teaches the species), and the mind lens's Mind's-Eye Lathe (better devices designed from what the hive now knows).

**Sound.** A low glass hum climbing in pitch with each ring; a breathy inhale as the iris opens; her own heartbeat, amplified, thudding softly round the theatre while she is scanned; the dry hiss of vents.

**Placement.** The Specimen Theatre on the study deck: the pit at the centre of a tiered anatomical theatre, with bone tiers rising round it for aliens to stand and watch. 2x2 and 5 high, in a 9x9 pit.

**Complexity.** medium - a standing hold on a turning disc, a projection effect (a skeleton and vessel-tree line mesh), a session like the Memory Loom's, and hive.study read by the frame and the cocoon.

**Why build it.** It makes the farm look before it uses. It gives the game a spectacle no other device has (her bones in light, her heartbeat filling the room), hands the player a real diagnostic for rescues, and makes the factory visibly learn.

---

## 2. The Glyph Coffer

**Alien name.** Vesehhra-Arath ('the box that asks')

**Lens.** Study - cognition and puzzles (locks)

**Purpose.** The hive tests its locks on human minds. Every lock it grows - the seal-doors' glyph seals, the pens' latches, the cuffs and clamps of its devices - is a puzzle a person might solve, so it sets women to solve them: trays of sliding glyph-plates, each a lock in miniature. Whatever they can open, it redesigns. And some of them learn to read its doors.

**Inputs.** Power 0.005/clock s; a captive with consciousness > 0.7; water from the Nutrient Vine's line (rewards); her intelligence, perception and crafting skill; her nerve fatigue.

**Outputs.** Per solve, hive.study.locks += (1 - locks) x 0.02 x intelligence: every device's free_s x (1 + 0.5 x locks) (a rescuer works longer at a clamp), and a loose captive's own tries at a pen latch or a seal-door fail more often. Her taken.glyphs += 0.03 a solve; at 1.0 she can read the seal-door glyphs - the doors open to her as to the sigil's bearer - and once freed she can lead others out. Her deliberate wrong answers teach the hive weaker locks (free_s x (1 - 0.3 x weak)): sabotage that speeds every rescue. A Wright reading the solve-log spots a glyph-reader at 0.25 a visit; the hive then re-keys every seal-door (6 parts) and never seats her at a coffer again. It re-sorts; it does not punish.

**Hold.** Seated on a bone stool at the coffer (hold.k 'coffer'; p = c, y = ay + 0.625, the coffer at A+d); wrists in loose cords long enough to reach every plate; ankles cuffed to the stool. One slot; coffers stand in pairs so two women work side by side.

**Body.** A puzzle every 10-40 clock s (solve time 30 x (1.3 - intelligence)); success chance 0.4 + 0.5 x intelligence - 0.3 x nerve. A solve: a bone cup on a jointed arm tips a sip of water to her lips (thirst -0.04). A miss: a breath of cold air over her hands (sense cold 0.3, hands only) and the lamp dims for 20 s. Never pain. med.nerve (new: neural fatigue) +0.06/h; energy -0.04/h. Safety: the session (3 game hours) ends at nerve 0.6 or energy 0.3. Recovery: nerve -0.3 a game day outside, -0.9 in a cradle.

**Mind.** The cruelty is the pleasure of a good puzzle. Events 'solve', 'miss', 'insight' (a glyph on the plates is the one on the seal-door she was led through), 'realize' (a Keeper fumbles at a cuff because of her solution). Modes: puzzle; engaged (absorbed - the curious and intellectual); stall (refuses); wrong (her will: ah['wrong'] - plausible wrong answers, which the cunning slip through unnoticed); guilt; study_door (learning the glyphs: hope); despair. At the twin coffer two women can agree to solve wrong together, and whisper about the doors.

**Machine look.** A waist-high coffer of black lacquered chitin (2x1, 1.5 high). Its sloped top is a 5x5 tray of sliding bone plates, each etched with a glyph of the choir-tongue that glows when set right. Behind it the ribs rise into a tall glass 'candle' where green fluid climbs with progress. A cup-arm folds at its side like an insect's leg; cold vents line the flanks. On the back is mounted a real seal-door lock, cut open, its tumblers moving as she works.

**Animation.** Plates slide with dry clicks; glyphs light in sequence and a finished row pulses; the candle fills, then drains on a new puzzle; the cut-open lock's tumblers turn; the cup-arm unfolds to her lips and back; on a miss the vents breathe frost over the plates and the lamp dims. Her: hands reaching from plate to plate, head bowed, eyes scanning, lips moving as she reasons aloud, a hand pressed to her temple, drinking, a shiver at the cold. When engaged she is perfectly still but for her hands.

**Aliens.** A Wright resets exhausted puzzle sets, reads the solve-log (the detection chance above) and grows the redesigned locks (a job: pens and devices re-locked as lock study rises). The Cantor's rotation keeps the clever here and moves the slow on. Sentinels, told by the Wright, keep an eye on a known glyph-reader in the pens.

**Player controls.** Her current puzzle mirrored on the panel. 'Slip her the answer': solve the same small sliding-glyph puzzle yourself and she gets it (water, less distress - but the hive learns a lock: a real choice). 'Slip her a wrong one that looks right' (weaker locks; she is not caught for it). A cipher table fills as you watch her solve (glyph -> meaning); complete it and this hive's seal-doors open to you through their own glyph locks. Gauges: solves, the hive's lock study, her nerve and energy, her glyph learning. Sabotage in three steps: lift the lid latch, turn the plate tray a quarter, close it - every puzzle is invalid until a Wright resets it. Release in two steps: 'Unloop her hands' (2 s), 'Free the stool' (1 s).

**Events.** A set exhausted (waits for a Wright); the water line dry (an empty vine: no rewards); power loss (the glyphs go dark and she sits in the dark); 'insight', then full glyph-reading (hope - a freed glyph-reader becomes a guide, escaping through doors that open for her); a re-keying (every seal-door's glyph shimmers and changes, and the player's cipher goes stale until rebuilt).

**Synergy.** Seal-doors and pens; every device's free action (free_s); the Labor Loom (parts for re-keying); the Nutrient Vine (rewards); the Shifting Warren and the mind lens's Lethe Sluice (with the Coffer, the hive's escape-proofing); the Ganglion (map_sense plus glyphs makes a guide).

**Sound.** Dry bone clicks, a soft chime for each glyph set right, the tumblers of the cut-open lock, a single choir syllable on a solve, a cold hiss on a miss, the trickle of the cup.

**Placement.** The Scriptorium, a quiet hall beside the Cantor's dais: rows of paired coffers. 2x2 each with the stool.

**Complexity.** high - a puzzle model for the panel, lock study read by free_s and by loose captives' candidates, glyph knowledge as a door key, re-keying.

**Why build it.** It turns the hive's locks into a contest of minds. Two of the best emergent stories come out of it: a captive who learns the doors and leads others out, and a player who learns the cipher by watching her work.

---

## 3. The Shifting Warren

**Alien name.** Skourax-Rau ('the turning of ways')

**Lens.** Study - cognition: a spatial puzzle and the study of escape (one or two captives)

**Purpose.** The hive studies how people look for a way out. A woman - or two - is let loose in a small maze whose walls slide and swing; a light marks a door that is only a carved wall. She searches, chooses, backtracks, despairs, tries again. The hive learns how people read halls - which way they turn at a fork, what they take for a door, when they run - and catches its runaways where they will be, not where they were.

**Inputs.** Power 0.01/clock s (the wall pistons); one or two loose captives, rested and awake (a hunter's or explorer's survival and perception make the richest runs). A run lasts until she reaches the false door, gives up or tires (60-240 clock s).

**Outputs.** hive.study.escape += (1 - escape) x 0.03 a run x (1 - 0.8 x mislead) x novelty. On a 'freed' or escape alarm, Keepers and Sentinels converge on where she will be 20 s later along her likeliest route, with accuracy set by the escape study (otherwise on where she was). Sentinels who watched runs carry their own escape sense (a unit stat). The runner's own taken.map_sense rises: she learns how the hive builds halls, and once freed she finds the gate faster.

**Hold.** None: loose in a 7x7 maze (taken.stage 'warren'). Its walls are membrane-plate blocks toggled like doors, so nav sees them; the maze's own seal-door is locked. Between runs she rests on a bench in its antechamber. She walks and runs freely.

**Body.** Walking and running: energy -0.04 a run, stamina, a light foot ache; fed between runs. No restraint and no procedure. Safety: a run ends at energy 0.25, or after fear > 0.9 for 20 s - the walls open a straight way back to the bench.

**Mind.** Hope, then its theft. Events 'door' (she sees the light), 'false' (it is a wall), 'shift' (the walls moved behind her), 'together' (two runners find each other). Modes: search; run; map (the intellectual and perceptive memorise the patterns: map_sense); mislead (her will: ah['mislead'] - once she understands it is a test she takes foolish turns on purpose, and the hive's predictions go wrong); call (to the other runner); sit (refuses to move); despair. Two in the maze may pool what they find or split up, and either way it changes how they feel about each other.

**Machine look.** A sunken square pit 9x9 and 4 deep, roofed by a grate gallery where aliens stand and look down. Inside, walls of black ribbed chitin plates on bone pivots slide in grooves and swing on hinges. The hex floor's faint lines brighten under her feet, tracing her path in green. At the far side stands a perfect copy of a seal-door, lit as if open - only a carved wall. A cluster of lens-eyes hangs from the grate, tracking her.

**Animation.** Walls slide with a grinding hiss and swing shut behind her; the floor draws her trail; the false door's light breathes invitingly and dies when she reaches it; lens-eyes swivel. Her: walking, hurrying, running, stopping at forks to look both ways, hands trailing along the walls, sitting down spent, palms pressed flat on the false door. With two: calling, finding each other, holding hands to stay together.

**Aliens.** Sentinels between patrols stand on the grate gallery and watch runs (candidate 'watch the warren', 0.3, 15-40 s). Each one's own escape sense grows, so the one who watched most intercepts best. A Wright resets the wall patterns when runs repeat. Keepers bring runners; the Cantor picks rested women with survival or perception, and the newly taken who still hope.

**Player controls.** From the grate gallery: a top-down map of the maze - walls, her trail, the false door and the hive's prediction of where she will turn next (you see the hive's model of her). 'Lock the pistons' (the walls freeze, she can learn the maze, the hive's data is useless). 'Open a straight path' (to the bench: the run ends and she rests). 'Dim the false door'. 'Signal her' (taps on the grate guide her to the maze's service door). Sabotage in three steps: open a piston housing, swap two control tendons by colour, close it - the walls move at random and every prediction learned from them is noise. Rescue: 'Unseal the service door' (with the sigil, or the Glyph Coffer's cipher) and she walks out of the maze to you. Readouts: the escape study; her energy, fear and hope; how many of the hive's predictions have 'hit' in its alarms.

**Events.** A wall jams (a gap: the service door within reach); two runners meet; a runner gives up and sits (the walls open to the bench); power loss (walls freeze where they are, the false door goes dark). Later a woman fleeing the pens is cut off by a Sentinel already waiting where she turned: the study at work, which the player can now see coming.

**Synergy.** The alarm and recapture (Keepers, Sentinels); the pens and loose captives' escapes; the Glyph Coffer (locks) and the mind lens's Lethe Sluice (which washes out the way out), together the hive's escape-proofing; the Ganglion (map_sense); the player's rescue routes.

**Sound.** The grinding hiss of sliding chitin plates; a hollow boom as a wall swings shut; the false door's soft hum; her footsteps and breath echoing; the click of lens-eyes.

**Placement.** A sunken pit beside the Specimen Theatre, its grate gallery level with the theatre's floor. 9x9, 4 deep.

**Complexity.** high - moving walls as toggled blocks in a pit, a loose-captive run with its own candidates, and a predicted route read by recapture.

**Why build it.** It is a cognition rig the captive walks through with her whole body, a spectacle of moving walls seen from above, and a closed loop the player can watch: the hive catches runaways better because it watched women try to get out.

---

## 4. Mirror Hands

**Alien name.** Thaesk-Venn ('the kept hands')

**Lens.** Study - skill capture (the mimicry of craft)

**Purpose.** The hive copies human skill. A woman good at a trade - weaving, carving, kneading, stitching, setting bones, playing strings - performs it on nothing while sleeves of filaments record every motion. The recording, a hand-pattern, goes into the hive's library, and every Labor Loom then moves its workers' hands with it.

**Inputs.** Power 0.01/clock s; a captive with a skill of 0.4 or more in which the library is weaker (her profession and skills, read into taken.trade by the Memory Loom); hands and forearms unhurt.

**Outputs.** hive.study.hands[skill] += (her skill - library) x 0.25/h x fidelity (fidelity = 1 - 0.8 x spoil). Crafting: looms run +30% x hands.crafting faster and turn out a 'fine' plate or silk at 0.1 x crafting. Smithing: better lumen cells. Medicine: the Physic Table and the Hush Cradle mend better. Music: the Choir Organ's chord (reach +0.05 x music). Cooking and farming: the Palate's recipes. A Hand-pattern Spool (neural silk wound with her motion) goes to the vaults.

**Hold.** Seated on a bone bench (hold.k 'hands'; p = c, y = ay + 0.625); forearms forward into two long glass recording sleeves lined with fine filaments to the elbow; feet on a rest. The sleeves read her; they do not move her. One slot.

**Body.** med.strain +0.05/h; hand pain 0.15, rising to 0.3 past strain 0.4, with an occasional cramp (a 30 s spike to 0.35); energy -0.04/h. The hive coaxes rather than drives: warmth runs down the sleeves when her motion is true, a chill when she stops. Safety: the session (2 game hours) ends at strain 0.55, at any hand or forearm fracture, or at part hp under 0.7. Recovery: strain falls 0.2 a game day (0.6 in a cradle).

**Mind.** Her craft and her pride, taken. Events 'kept' (a pattern done - through the glass wall she sees loom workers' hands moving exactly as hers did), 'cramp', 'warm' (the approval, and her shame at liking it). Modes: work (the old comfort of a familiar motion); spoil (her will: ah['spoil'] - wrong motions, so the pattern records flawed and the looms turn out cracked plates and frayed silk for days); remember (her shop, whoever taught her; sadness and hope); weep; rest; despair.

**Machine look.** A bench of fused bone carrying two horizontal glass sleeves like long bell-jars on ribbed mounts, full of glowing filaments. Above the bench hang a pair of ghost hands woven from the same filaments, repeating her motions a second late. Behind, a spinneret organ turns a fat spool of silver-green silk, and a braided cord runs from it through the wall to the looms. 3x2, 3 high.

**Animation.** Filaments in the sleeves ripple with each finger; the ghost hands repeat her trade in the air (shuttle passes, kneading pushes, needle pulls, hammer taps, fingering on strings); the spool fattens; an amber pulse runs down the sleeves for the warmth, a blue flicker for the chill. Her: the motion of her trade (per skill), shoulders working, head bowed, glances up at the ghost hands. Spoiling, the same motion runs subtly off its rhythm; in a cramp, a hand clenches and her head drops.

**Aliens.** The Wright, whose looms these are: job 'record a trade' when the library lacks a skill a captive has; the Cantor's rotation sends her over from the Memory Loom. A Wright emptying loom trays notices flawed parts (0.3) and traces them to their pattern; the pattern is purged and she is rotated on (no punishment). Drones carry spools to the vaults.

**Player controls.** Her trade and skill, the library bars by skill, the pattern's progress, a fidelity trace (sabotage shows as a dip), strain and hand pain. 'Cool the sleeves' (strain gain halved). 'Withdraw the warmth' (no coaxing: she works less and feels less used). 'Stop the spinneret' (pause). Sabotage puzzle: open the spinneret's cover, swap two filament leads by colour (a connector match), close it - patterns record mirror-reversed until a Wright finds it. 'Cut the spool' takes the Hand-pattern Spool. Release: 'Draw her arms out' (2.5 s).

**Events.** A cramp (pause); the library full for a skill (she is moved on); flawed parts traced (pattern purged); power loss (the sleeves go dark, the ghost hands fall slack and drift).

**Synergy.** The Labor Loom (rate and quality); the Choir Organ (music); the Physic Table and Hush Cradle (medicine); the Palate (cooking); the Memory Loom (her trade drives the Cantor's choice); the vaults (spools); the mind lens's Mind's-Eye Lathe (imagination designs the hive's devices, the Hands supply the craft to build them).

**Sound.** Filaments rustling like rain on silk; the spinneret's hum; a faint ghost of her trade's own sound out of nowhere (a loom's clack, a hammer's ring, a plucked string); a warm low chord for approval.

**Placement.** The Atelier of Hands, built against the Loom Hall behind a wall of dark glass: she sees the looms, and the loom workers see the ghost hands above them. 3x2.

**Complexity.** medium - trade motions by skill, and a library read by the loom and a few others.

**Why build it.** The purest image of the human farm - a person's craft drawn out of her hands and installed in the machine - and it gives every captive's profession and skills a real place in the hive's economy.

---

## 5. The Physic Table

**Alien name.** Irahnn-Nai ('the watched mending')

**Lens.** Study - medicine, through a captive's compassion (two captives)

**Purpose.** The hive keeps a healer - a doctor, an alchemist, anyone with medicine - and has her tend its hurt stock with bandages and draughts stolen from its vaults while the table's eyes record her hands. Her kindness is its data: it learns human medicine, and its cradles, its Mending Arbour and its Keepers mend better.

**Inputs.** Power 0.005/clock s; a physician (medicine 0.35 or more); a patient (wounds, a fracture, blood loss or a fever - from a fall in an escape, brittle bones after the cocoon, a faint at the frame); supplies from the vaults (Drones bring bandages, medkits and potions).

**Outputs.** The patient heals: bleeding stopped and dressed, part hp +0.1 x max x skill an hour, a fracture set every two hours at skill 0.5 or more, pain eased. hive.study.medicine += (skill - medicine) x 0.15/h x (1 - 0.8 x slow): the Hush Cradle's mending +50% x medicine, the Mending Arbour's likewise, and past 0.5 Keepers splint and dress a hurt captive where they find her. The physician's own medicine skill +0.01/h (practice).

**Hold.** Two slots. Patient: lying supine on the table, arms at her sides, soft bands over the forearms and shins (hold.k 'physic_lie'; y = ay + 1.0). Physician: standing, hands free, a tow-tether collar on a cord to a rail over the table (hold.k 'physic_tend'; she moves between four places round the table).

**Body.** Patient: as above, plus a light draught when in pain (sedation 0.3 for 60 s). Physician: energy -0.04/h, foot ache 0.1, strain +0.02/h. Nothing is forced: she can refuse, and the patient then simply waits (no worse off than in a pen) until a Keeper takes her to a cradle. Treatment is only ever of limbs, head, neck and back, at the sleeve or over clothing; anything else gets a draught.

**Mind.** For the physician, helping a fellow captive feeds the hive. Events 'treat', 'set' (a bone), 'watched' (the eyes lean in on her hands), 'thanks'. Her modes: tend; refuse (her will); slow (ah['slow'] - she helps the patient but badly for the record); comfort (talks to her); weep; despair. The patient's modes: pain, relief, talk, grateful, fear. They talk - names, towns - and a bond forms (like and trust rise) that can carry two women out together.

**Machine look.** A long table of polished bone on a pedestal of fused ribs. Above it, a ring of glass eyes on fleshy stalks bends in to watch every motion of her hands. At its side, a tray-organ slides out bone trays of stolen supplies. A rail runs overhead, carrying the physician's tether; a basin of clear water stands by. 3x4, 4 high.

**Animation.** Stalks bend and focus (irises tighten) whenever her hands move; the tray slides out and back; the tether's runner glides along the rail. Physician: walking round the table, wrapping a bandage on a forearm or a shin, splinting, holding a cup to the patient's lips, resting a hand over the patient's hand (the bands allow that). Patient: breathing, wincing, turning her head toward the physician.

**Aliens.** Keepers bring patients (the Cantor routes anyone hurt there when it holds a physician); Drones bring supplies; a Wright studies (job). Once medicine is high, Keepers begin to carry splints and treat the hurt where they find them - a change in the castes the player can see.

**Player controls.** Both women's vitals and the patient's wounds (part, bleeding, fracture, infection); the tray's supplies; the hive's medicine gauge; the physician's skill. 'Pass her supplies' (your own bandages and potions into the tray: real help). 'Draw the curtain' (a membrane falls between the eyes and the table: nothing is recorded, the patient is still treated). 'Take the surplus' (only what this patient does not need; the rest greys out). Release: 'Free the patient' and 'Unclip her tether' (2 s each).

**Events.** A patient's fever worsens (the physician's emergency); supplies run out (she improvises at half effect); she refuses (the patient goes to a cradle); power loss (the eyes go dark and they can whisper freely); the patient is the physician's own sister.

**Synergy.** The Hush Cradle and the husbandry lens's Mending Arbour (medicine study raises both); the Lithic Cocoon and Harvest Frame (patients); escapes (the fallen); the vaults and Drones (supplies); the Anatomy Lantern (charts); Mirror Hands (a medicine pattern); Keepers (first aid).

**Sound.** Cloth, water in the basin, the stalks' wet creak as the eyes lean in, murmured voices, a long breath of relief.

**Placement.** The Infirmary off the Specimen Theatre, beside the husbandry lens's infirmary wing and the Hush Cradles. 3x4.

**Complexity.** high - two slots, one of them a standing tethered helper with free hands; treatment effects; supply logistics.

**Why build it.** The most morally layered machine in the factory - the hive farms kindness - and the only one where one captive helps another, so the player sees humanity persist inside the machine.

---

## 6. The Stride Mirror

**Alien name.** Arouul-Kael ('the worn walk')

**Lens.** Mimicry - gait (feeds the Masks)

**Purpose.** A Mask walks wrong: too smooth, too still between steps. The hive teaches it to walk like people. A woman walks a short treadle facing a tall black mirror; behind the glass, a Mask walks a twin treadle in step with her and learns her gait.

**Inputs.** Power 0.01/clock s; a captive with stamina (her height, build, age, agility and any injury shape her gait - a limp is learned too); a Mask at home (between lures, or while its face regrows in the Skin Vat).

**Outputs.** hive.study.gait, and each Mask's own gait (hollow.stats.gait += (1 - gait) x 0.3/h while in step): the Mask's suspicion rate in the town watch x (1 - 0.35 x gait). The leak: the Mask keeps a record of whose gait it learned (gait_of). Anyone who knew one of those women well (kin, or liked > 0.5) and watches that Mask walk gets a one-time cue (+0.08 suspicion and a memory: 'he walks like Mira did'). The stolen walk can unmask it.

**Hold.** Walking in place on a ribbed membrane belt (hold.k 'stride'; p = c, y = ay + 0.3, facing the mirror at A+d; her natural walk cycle at the belt's pace). Soft cuffs at wrists and ankles are tied by thin taut threads to a gantry above (they read, they do not pull). A ribbed collar on a flexible spine-arm behind her keeps her on the belt and catches a stumble. One slot (the Mask's twin treadle is not a captive slot).

**Body.** Exertion 0.35: energy -0.06/h with the body's own drain; foot pain 0.15-0.25; med.strain +0.03/h; pace 0.6-1.1 m/s by her height and energy. Safety: the belt slows below energy 0.3 and stops at 0.15, and a seat folds down at the belt's end for her to rest; a stumble stops the belt for 5 s. Recovery: strain fades and energy returns with rest.

**Mind.** Something behind the glass is learning to be her. Events 'mirror' (its step locks onto hers perfectly), 'limp' (she limps on purpose), 'stumble', 'voice' (it speaks to her - in her own voice if the Echo Cistern kept it). Modes: walk; stare; limp (her will: ah['limp'] - the Mask learns the limp, a tell people notice in town: +0.1 tell); defiant (she stops; the collar holds her up; the belt stops); weep; despair.

**Machine look.** Two treadles side by side, split by a pane of black glass 4 high, mirror-dark on her side and clear on the Mask's. The belts are ribbed membrane over bone rollers; above each, a bone gantry hung with threads. Between them a tall bone pendulum swings and sets the pace. Overhead runs a horizontal glass tube in which a stick figure of light walks her walk. 3 wide x 4 deep x 4 high.

**Animation.** Belts roll at her pace; the pendulum swings; the threads twitch with each joint; the light-figure walks. Behind the glass the Mask starts stiff and marionette-like and over minutes softens into her exact gait. Her: her own walk cycle (stride length from her height, slower as she tires), head turned to the mirror, a stumble caught by the collar, a deliberate limp, standing rigid when defiant.

**Aliens.** Masks: a Mask at home with gait < 0.7 walks the twin treadle (candidate 'learn the walk', 0.5 + 0.4 x (1 - gait), 60-200 s), most often while its new face grows. A Wright sets the pace and patches belts; Keepers rotate a tired walker (energy < 0.2) to a cradle.

**Player controls.** Her pace, a gait-overlay graph (her light-figure against the Mask's), the Mask's designation and gait level, her energy and foot pain, the hive's gait library. 'Slow the pendulum'; 'Lower the seat' (a rest); 'Fog the glass' (she no longer sees it; it learns at half speed). Sabotage in three steps: open the gantry, loop a slack thread on the left ankle, close it - every Mask that learns from her walks with a faint hitch (+0.08 tell in town; a Wright looking it over finds it at 0.3). 'Jam the twin belt' (the Mask stumbles; nothing happens to her). Release: 'Cut the threads' (1.5 s), then 'Open the collar' (1 s).

**Events.** A belt tears (she stands still); the Mask's worn face splits as it walks and it sheds in front of her; the perfect match (she sees her own walk in a man's body); later, in a town, someone recognises the walk - the hive cannot trace it, and the Mask comes home under suspicion and relearns; power loss (belts stop, threads slack).

**Synergy.** The Skin Vat (Masks learn while their faces grow); the Echo Cistern (it speaks to her in her voice); the Habit Theatre and the mind lens's Mimic Glass and the fluids lens's Lachrymatory (the other tells); the town watch; the Masks' lures (a natural walk lures longer); the Memory Loom (her kin, for the recognition cue).

**Sound.** Soft thuds of steps on membrane, bone rollers creaking, the pendulum's slow tock, and an echo of her footsteps behind the glass that lags, then merges.

**Placement.** The Atelier of Faces (the Mask Wing), between the Skin Vats and the Masks' rest niches. 3x4.

**Complexity.** medium - walk-in-place already exists for the wheel; a one-way glass effect, a Mask candidate and a town-watch cue.

**Why build it.** An alien learning your walk is pure dread, and it ties the factory to the town watch both ways: the hive hides better, yet carries a stolen walk out into towns where someone may know it.

---

## 7. The Habit Theatre

**Alien name.** Vouveth-Ulm ('the little house')

**Lens.** Mimicry and social study (two to four captives, loose)

**Purpose.** The Masks never eat, never sleep, never sit by a fire, and people notice the longer they know one. So the hive builds a counterfeit human room behind one-way glass - table, chairs, a cot, a hearth that gives no heat, stolen cups and plates and a lantern from the vaults - puts women in it loose, and has its Masks watch how people live.

**Inputs.** Power 0.005/clock s (lamps); two to four captives (rested; best the newer and less hushed, since fear spoils the data); gel bowls (Keepers); stolen household goods from the vaults (each real household object improves the data).

**Outputs.** hive.study.habits += (1 - habits) x 0.04/h while at least two occupants live naturally (eat, sleep, talk, comfort each other) x (1 - 0.8 x perform). This reduces the town watch's 'never eats, never sleeps' factor x (1 - 0.5 x habits), and a Mask high in habits eats its bread in public and takes a bed at an inn. Bond data (who comforts whom, friendship and kinship only): the Cantor stops penning bonded friends together, because they escape together.

**Hold.** None: loose in a 6x6 room with a locked seal-door (taken.stage 'theatre', a pen variant), up to four. Their candidates are the pen's (gel, comfort, pace, lie down, grieve, escape, hail) plus the room's own: sit at the table, use the cups, tidy, sleep on the cot, tend the cold hearth, talk.

**Body.** Nothing is forced; they are fed by bowls; the room is kept warm (21 C) - the best condition in the hive, because a frightened animal behaves wrongly.

**Mind.** Comfort that is wrong: the hearth is cold, the window painted, the cups belong to strangers. Events 'watched' (she makes out shapes behind the glass), 'mimic' (a shape raises its hand as she raises her cup), 'home' (one of the cups is her own), 'routine' (they have started setting the table, and dread getting used to it). Modes: the pen's, plus perform (their will: ah['perform'] - living wrong on purpose, eating with the wrong hand or sleeping sitting up, so the Masks learn absurd habits and show them in town), huddle, test_glass (palms on the glass, trying to see), routine, despair. A real social life: they share, argue over a bowl, bond, plan the door.

**Machine look.** From the hall: a black chitin box 8x8x4 set into the wall like a reliquary, one side a wall of dark one-way glass facing a dim bone bench where Masks sit motionless. Inside: a human room as built by something that has only ever seen pieces of one. A bone table with a stolen tablecloth, mismatched stolen chairs, a cot with a stolen blanket, a resin hearth with a cold green flame, a painted window of a sky that never changes, a shelf of cups, plates, a lantern and books from many homes, and small things in wrong places (a fork in a vase, a hat on the table). Tiny lens-eyes cover the ceiling.

**Animation.** Ceiling eyes swivel to follow whoever moves; the painted window's single cloud drifts and loops every 30 s; the green hearth flickers without warmth. Behind the glass, Masks in their faces sit and copy the captives' gestures a beat late. The captives: ordinary free animation - walking, sitting, eating, lying down, talking gestures.

**Aliens.** Masks: one at home with habits < 0.7 sits on the gallery bench (candidate 'watch the house', 60-200 s), and its own habits rise. Keepers feed and place women (rested, hush < 0.3, the newer) and take bonded pairs out. Drones bring household objects from the vaults, so the goods taken from captives' pockets find a use.

**Player controls.** An observation panel at the gallery: the habit log (what was seen), the library, each occupant's name and mood, bond lines between them, how many Masks watched. 'Black out the glass' (the women see no watchers; the Masks learn nothing). 'Light the hearth' (put real fire in it: warmth and comfort). 'Pass it through the hatch' (give them food, a blanket, anything you carry - though the Hollow take any item they find on a captive, so a tool is a gamble). Sabotage: 'Rearrange the room' (objects to absurd places, so the Masks learn absurdities). Rescue: 'Unseal the door' (with the sigil or the Coffer's cipher) - they flee together, following you if they trust you.

**Events.** A quarrel over a bowl; a bond forms (the Cantor separates them at its next rotation); an escape attempt at the door; a woman finds her own cup; power loss - the ceiling eyes die and the one-way glass turns clear both ways, so in the dark the women see the Masks sitting there, watching them.

**Synergy.** Masks (the time tell, inn habits); the town watch; the vaults and Drones (stolen goods); pens and Keepers; the Nutrient Vine and the Palate (gel); the Dilemma Scale (bond data); the Cantor's rotation; escapes.

**Sound.** A domestic murmur gone wrong: a stolen clock ticking irregularly, the cold hearth's faint hiss, cups clinking, their voices. From the gallery side, silence - then a faint mimicking clink a beat late.

**Placement.** The Atelier of Faces (the Mask Wing): the room is 6x6 inside an 8x8 box, with a 3-deep observation gallery in front.

**Complexity.** high - a furnished pen variant with its own candidates, Mask observation, and habit effects on Masks in town.

**Why build it.** It is unforgettable - a fake home inside the hive - and a living stage where captives behave together as full NPCs: sentience on display, watched by things learning to fake it.

---

## 8. The Understudy Glass

**Alien name.** Moraax-Seth ('the likeness of the lie')

**Lens.** Mimicry - lure rehearsal (a captive and a Mask)

**Purpose.** Before a Mask goes out to lure in a town, it rehearses on a woman from that town: its greeting, its story (the hurt stranger, curiosity, the bargain, her kin), its patience. Her answers - would she follow? what made her doubt? - teach it which lie moves that town's women. Sometimes it rehearses on her the lie it will tell her mother.

**Inputs.** Power 0.005/clock s; one captive from the Mask's target town who is not hushed (a hushed woman's answers are worthless); a Mask in its face on the other side of a membrane.

**Outputs.** hive.study.lure[town] += 0.1 x (1 - lure) x (1 - mislead) per rehearsal: that town's lures gain +0.12 x lure in willingness and a better choice of story, and the Mask's tell drops 0.05 for the doubts it learned from her. If she misleads it, its next lure there loses 0.15 willingness.

**Hold.** Seated in a bone chair facing a vertical membrane at A+d (hold.k 'understudy'; p = c, y = ay + 0.5); wrists in cuffs on the armrests. One slot.

**Body.** Nothing is done to her body: anxiety and fear, energy -0.02/h, fed. If she is frantic for 60 s the rehearsal is wasted and ends, and a Keeper takes her out.

**Mind.** Events 'approach' (a man's face greets her through the membrane), 'story', 'kin_lure' (it rehearses to her face the words it will say to her mother: 'your daughter <her name> is hurt on the road - come quickly'), 'test' (would you come?), 'learn' (it changes its manner after her answer - she sees it learn), 'shed' (its face fails in front of her). Modes: refuse; mislead (her will: ah['mislead'] - pretend the wrong story moves her); plead ('leave her alone'); rage; stare (reading it - the curious and perceptive learn its tells, and once freed carry 'mask_sense', +0.3 perception against Masks, and warn people); weep; despair.

**Machine look.** A narrow booth (2 wide x 3 deep x 3 high) split by a membrane of pale translucent resin stretched in a ribbed oval frame like an eyelid, veined. A lamp behind the Mask throws its face and colour through the membrane; fleshy listening pits round the frame pulse; above, a cluster of glass bladders fills green when she believes and amber when she doubts.

**Animation.** The membrane billows and ripples when the Mask speaks; the eyelid frame narrows when she lies (the hive suspects); the bladders fill and drain; the Mask rehearses gestures - an open palm, a tilted head - each pass more natural. Her: leaning away, shaking her head, gripping the armrests, sobbing, or leaning in to read it.

**Aliens.** Masks: before a lure (when cantor.py sends a Mask whose face is worth wearing), a Mask whose lure skill for the target town is under 0.5 asks for a rehearsal, and the Cantor orders a Keeper to bring a captive from that town - so the subject is chosen by where the Mask is going. The Mask sits for 60-120 s.

**Player controls.** The live script: what the Mask is saying, its false name and cover trade, its target woman and town. That is intelligence: warn her, warn the town, name the man. Bladder scores. 'Darken the lamp' (she cannot see it and the rehearsal is useless). 'Whisper to her' (tell her to mislead it). Sabotage: 'Pierce the membrane' (useless until a Wright regrows it; alarm +0.03 when found). 'Copy the script' (a Lure Script page - given to a guard of that town, it raises the town's alert and the target's suspicion of that stranger). Release: 'Unclasp her' (2 s).

**Events.** The Mask's face tears and it sheds in front of her (terror; the panel names it); she breaks down (the rehearsal ends); the rehearsal 'succeeds' and the Mask leaves for the town - a mission starts that the player now knows about; power loss (the lamp dies, the membrane slackens).

**Synergy.** The Masks' lure missions; the Memory Loom (lure profiles of her kin); the Echo Cistern (the voice); the Letter Loom (a letter and a stranger: the full deceit); the Stride Mirror and the mind lens's Mimic Glass and Lexicon Well (the other tells); the town watch (scripts, warnings, mask_sense); the Skin Vat.

**Sound.** The Mask's voice - a man's, sometimes sliding into hers; the membrane's soft drum-thrum; wet ticks from the listening pits; her breath.

**Placement.** The Atelier of Faces: a row of three or four booths along a dim corridor near the Masks' quarters and the way to the gate. 2x3 each.

**Complexity.** medium - a Mask candidate tied to missions, her responses, scripts as items, and the intelligence readout.

**Why build it.** It turns the lure from a background roll into a visible preparation the player can intercept, and gives captives a way to fight back with deception.

---

## 9. The Letter Loom

**Alien name.** Ithaenn-Seth ('the written likeness')

**Lens.** Mimicry - her hand and her words, sent home (feeds the Masks and quiets the towns)

**Purpose.** A town that misses its women searches, posts guards and keeps a curfew. The hive learned that a letter in her own hand quiets a family: 'I have gone to the city with a merchant - do not look for me.' The Letter Loom has her write, her hand guided through the first lines until the sleeve can write as she does, and a Mask carries the letter to her door. It also learns to write as people write.

**Inputs.** Power 0.008/clock s; a captive whose town and kin the Memory Loom has read (taken.read); paper and ink from the vaults (stolen); a Mask going to her town (lure missions carry the letters). Speech and trade skills make better letters.

**Outputs.** A forged letter (an item, 'A letter in <her> hand'), left at her home's door by a Mask or at the town's edge for a traveller to carry. Her family's search ends ('she wrote: she is alive and gone'): the town's alert falls 0.1, her kin stop hollow_search for her, and the curfew lifts sooner. hive.study.script lets Masks leave notes that lure ('meet me by the mill'). The twist is her hidden message: she can hide a clue - a phrase only her kin would understand, a misspelled name, the first letters of each line spelling a word. If her kin read with enough care (their intelligence and closeness) they understand: the town's alert rises +0.25, the hive's site becomes known, and a search party sets out toward it. If the Wright reading the letter (script study against her cleverness) finds the code, the letter is burned and she writes again - no punishment.

**Hold.** Seated at a bone writing desk (hold.k 'letter'; p = c, y = ay + 0.625); her right forearm in a guiding sleeve of fine filaments (it guides the first lines, then only reads), her left hand flat on the page-holder; ankles cuffed. One slot.

**Body.** Hand cramp (right hand pain 0.1-0.2), strain +0.02/h, energy -0.02/h, eye strain. Fed. A session ends at hand pain 0.3.

**Mind.** The most intimate cruelty: lying to her mother in her own hand. Events 'write' (a line), 'guided' (the sleeve moves her hand: her hand not her own), 'sealed' (the letter goes), 'code' (she hid something: hope and fear), 'burned' (the Wright found it: grief, and she must write again). Modes: write (compliance, weeping); code (her will: hide the clue - the clever and the bold); refuse (she stops, the sleeve guides the strokes but they come out stiff, and a stiff hand may make her mother doubt the letter - another way home); weep; remember; hope; despair.

**Machine look.** A desk of fused bone like an opened ribcage, with a slanted page-holder of pale membrane; a guiding sleeve of filaments on a jointed arm; an ink gland (a dark resin bladder) feeding a quill-like bone stylus; behind the desk a large reading-lens on a stalk that follows every line; a drying rack of finished letters pegged with bone clips; a pneumatic slot that swallows sealed letters toward the Masks' quarters. 2x2, 3 high.

**Animation.** The stylus scratches; the sleeve's filaments ripple; the reading-lens tracks the line; the ink gland pulses; pages flutter on the rack; the slot inhales a sealed letter. Her: the writing motion of the right hand, the left smoothing the page, head bowed, lips moving as she composes, tears falling, the stylus raised in a pause. Coding, she is carefully still, with a glance at the reading-lens.

**Aliens.** The Cantor orders letters when a town's alert is high and her kin are searching (the hive needs quiet: a reaction to the town watch). A Wright reads every letter for codes (job 'read the letters'). Masks carry letters on their lure missions to her town.

**Player controls.** The letter, readable in full on the panel - her words, and the hidden clue once you spot it (a small decoding puzzle: find the acrostic). Also the destination (her family, her town), the hive's script study, her hand pain. 'Add a line' (write into the letter before it is sealed - the hive's location, say, to bring a search party; the Wright's check may catch it, and then it is burned, with no blame on her). 'Swap the letter' (a blank: no calm for the town). 'Take the letter' (carry it to her family yourself: they learn she is alive, and that the hive has her). Release: 'Free her arm and stand her up' (2 s).

**Events.** A code found and the letter burned; a letter delivered and a family's search ended (the town watch quiets) - or a code read and the town rising; a stiff hand making her mother doubt; power loss (the sleeve goes slack and she writes freely - the panel shows what she writes when unwatched, a real letter of her own); the ink gland runs dry (no ink left in the vaults).

**Synergy.** The Memory Loom (her town and kin); the Masks' lure missions (carriers); the town watch (alert, search, curfew, the known site); the Understudy Glass (scripts); the Echo Cistern (voice plus hand: a full counterfeit); the vaults (paper and ink); the mind lens's Lexicon Well (words).

**Sound.** A stylus scratching, the wet pulse of the ink gland, paper fluttering, quiet crying, the slot's sucking breath.

**Placement.** The Atelier of Faces near the Masks' quarters (letters leave with them): a quiet row of desks behind a screen of ribs. 2x2 each.

**Complexity.** medium - a letter item with generated text, town-watch effects, and the code check.

**Why build it.** It reaches out of the hive into the towns in the most human way possible - a letter from a daughter - and lets a captive fight back with nothing but cleverness and love, starting a rescue from inside the factory.

---

## 10. The Interpreter's Throne

**Alien name.** Eshaal-Iru ('two tongues, one mouth')

**Lens.** Study - translation, from the hive to people (the hive's mouthpiece)

**Purpose.** The Hollow's choir-speech is not made for human ears; their orders to captives are just sounds. So the hive studies translation from its own side. A woman is seated by the Cantor's dais with a probe-crown that pours the choir-tongue into her until she understands it, and she is made to speak the hive's words in her own language: orders to the stock through speaking-horns in the halls, and the Cantor's words to whoever stands before it. The hive learns how its will sounds to people.

**Inputs.** Power 0.01/clock s; one captive with speech skill (or high charisma and intelligence); the Cantor's words and orders (the dais and its decisions); her nerve fatigue.

**Outputs.** (1) The stock understands the hive: orders reach captives in their own language ('Stand. Walk to the light.'). A Keeper's lead drags less (leash resistance -0.2) and crowned tasks run steadier, and every order heard adds hush +0.01 - being addressed by the hive in a human voice is a conditioning of its own. (2) The Cantor speaks to the player through her: before the dais, its choir_cantor lines come out in human words, and the player can answer - a real exchange with the hive, rendered by the language model through her persona (the Cantor's cold words plus her own asides). (3) hive.study.speech: Masks slip less and the Cantor's own human lines grow fluent. The twist: she can mistranslate - soften orders ('take your time'), warn ('it's lying: the east door is open'), or tell the player things the Cantor never said.

**Hold.** Seated on a narrow high-backed throne of bone at the dais's side (hold.k 'interpreter'; p = c, y = ay + 0.5); wrists in cuffs on the armrests; a ribbed probe-crown at the temples (contact, no needles); a translucent horn before her mouth, not touching it, carrying her voice into the speaking-veins. One slot.

**Body.** med.nerve +0.04/h (the choir-tongue in her head); headache 0.15-0.3; med.hoarse +0.03/h; energy -0.03/h. Past nerve 0.4, faint auditory hallucinations (0.1): she hears the choir when it is silent. Safety: rotation at nerve 0.6; sessions of four game hours. Recovery: nerve fades, and the choir-echoes stop within a game day.

**Mind.** She understands the Hollow - their cold arithmetic of stock, power and reach - and that understanding is a horror of its own. Events 'understand' (she learns what the hive is for: fear and despair, or a cold clarity), 'order' (she must speak an order to the stock, often to women she knows), 'speak_for' (the Cantor addresses an intruder through her), 'twist' (she mistranslated). Modes: speak (compliance); soften (her will: ah['soften'] - softened orders, so the stock complies less and Keepers' leads drag more); warn (to the player or a captive: hope); silence (she refuses to speak, and the orders go out as raw choir-sound); haze; despair. The Cantor notices mistranslation only by results (orders not obeyed), and slowly (a chance per decision: 'this mouth is crooked'); then it swaps interpreters, with no punishment.

**Machine look.** At the Cantor's dais, a tall narrow throne of fused vertebrae rising into a fan of bone like a cobra's hood. A crown of ribbed probes at her temples is joined by braided nerve-cables to the dais's glyph ring. A long translucent horn of resin before her mouth branches into speaking-veins along the hall ceilings, and her voice comes out of fleshy speaking-horns over the pens and devices. When the Cantor speaks, the glyph ring's light flows into the crown.

**Animation.** Light flows from the glyph ring along the cables into her crown; the horn swells with her voice and a ripple of light runs out along the speaking-veins as her words travel; the hood-fan flexes. Her: head tilted as if listening to something inside her, eyes unfocused, lips moving, hands tense on the armrests; a wince when the Cantor speaks; a glance at the listener when she softens or warns.

**Aliens.** The Cantor: its words and decisions pass through her, and at the dais it addresses intruders through her. Keepers: their orders to the stock go out through her ('order' lines as a Keeper leads a captive). The Wright keeps the crown. The Cantor's rotation replaces a 'crooked' interpreter.

**Player controls.** A live transcript of what the Cantor 'says' - the raw glyph meaning on one side, her translation on the other. Where they differ the panel shows it: you can watch her protect you or the others. The orders going out; her nerve. 'Speak to the Cantor' (a talk box: through her you address the hive, the Cantor's answer comes back through her, and she may add words of her own). 'Damp the crown' (less fatigue, slower translation). Sabotage: 'Cut the horn' (orders go out as raw sound and compliance drops hive-wide until a Wright repairs it). Release: 'Lift the crown and unclasp her' (2.5 s). Rescuing her takes the hive's voice with her: until a new interpreter is seated, captives no longer understand orders.

**Events.** She warns the player; a mistranslated order sends a Keeper astray (a captive brought to the wrong place); the Cantor swaps interpreters; power loss (the horn falls silent and orders go out as raw choir-sound); the Cantor's death - she cries it out to every hall, and every captive hears 'it is dead' in a human voice: a surge of hope hive-wide.

**Synergy.** The Cantor's dais (nexus); Keepers' leads and the Tow Tether (drag); Thrall Crowns (tasks); the pens (orders); the husbandry lens's Calling Carillon (herding by bells - the Interpreter is its spoken counterpart); the mind lens's Lexicon Well (human words into the hive - the opposite direction); the Ganglion (her crown is a junction of the nerve); the Votive Hall (she is its answering voice).

**Sound.** Her voice coming from fleshy horns in the halls, faintly doubled by choir-tones beneath it; the Cantor's raw choir-speech (chords and clicks) followed a beat later by her translation; the wet flex of the hood-fan.

**Placement.** The Cantor's dais (the brain, at the top of the Ganglion's trunk): the throne at the dais's side, with speaking-horns in every hall. 2x2.

**Complexity.** high - translation of the Cantor's lines and orders, a player dialogue path through a captive, and compliance effects.

**Why build it.** It gives the hive a voice the player can actually talk to - through the mouth of a woman who may lie to it for you - and makes the hive's orders echo through the halls in a human voice, which is far more frightening than any screech.

---

## 11. The Dilemma Scale

**Alien name.** Zhirann-Varr ('the weighing of two')

**Lens.** Social study - trust and betrayal (two captives)

**Purpose.** The hive studies how people choose between themselves and another. Two women sit on the two pans of a great balance, each with a lever. Each round the hive offers relief - a cup of water, warmth - to whoever pulls, and a small discomfort to the other; if neither pulls, a smaller relief to both. The results sort its stock: it keeps apart those who trust each other, because they escape together.

**Inputs.** Power 0.008/clock s per occupant; two captives; water from the vine line; a round every 20-30 clock s.

**Outputs.** hive.study.trust, and each woman's profile in taken.trust (cooperative, selfish, forgiving, vengeful). The Cantor's rotation reads it: two cooperators are never penned together or seated side by side. Masks' lures judge kind cooperators easier (+0.1 vulnerability). Plus the Dilemma Ledger, the hive's trust profiles of its whole stock.

**Hold.** Seated in two shallow bowl-chairs of ribbed bone hanging from the beam on chains of linked vertebrae (hold.k 'scale'; slots at +/-2.25 m along the beam, y = ay + 1.2 +/- 0.6 x tilt, facing each other). One hand on her lever, the other wrist in an armrest cuff; ankles cuffed.

**Body.** Relief: thirst -0.06 (a tipped cup) or warmth (cold_stress -0.2). Discomfort: a cold draught from a horn (cold_stress +0.15 for 30 s, sense cold 0.3 at the neck and forearms), never above cold_stress 0.4. Both hold: thirst -0.03 each. Both pull: both get the draught. Safety: the scale pauses at fear > 0.85; a session is ten rounds (about five game hours).

**Mind.** Game theory lived by real minds. Her kindness, empathy, trust of the other, anger at a betrayal, thirst and cold decide each pull, and they can talk across the gap: promises, accusations, forgiveness. Events 'round', 'betrayed', 'spared', 'pull', 'tilt'. Modes: hold; pull; plead; accuse; forgive; refuse_game (both refuse to play - solidarity, which the hive notes before seating them apart); weep; despair. Every choice moves her relation to the other (trust, like) for good.

**Machine look.** A great balance 6 wide x 3 deep x 6 high: a column of fused vertebrae topped by a pivot that is a huge lidded resin eye, carrying a beam of black chitin bone. From each end hangs a bowl-chair on vertebra chains, and under each a basin of still green fluid mirrors her. Bone levers worn smooth; small horns that breathe frost; cup-arms that tip water.

**Animation.** The beam tilts slowly with the score (+/-12 deg); chains sway and the pans rise and fall; the pivot eye's lid opens and its pupil turns from one woman to the other as they decide; levers clunk, cups tip, horns breathe white. Them: looking at each other, a hand tightening and loosening on the lever, the pull, a flinch from the cold, head bowed, an open palm held out (please).

**Aliens.** The Cantor's sorting policy reads the profiles at every rotation, and it walks the hall. Keepers bring pairs - most often strangers from different towns, sometimes two of one family to see whether love holds. A Wright tunes the rounds.

**Player controls.** The round grid (pull or hold for each, every round), the trust between them, the tilt, each woman's thirst, cold and fear. Sabotage 'Fix the scale' in three steps: draw the pivot pin, set the counterweight dial to level, lock it - the beam no longer tilts and every round gives both the shared relief whatever they choose. 'Shut the horns' (a valve: no draughts ever). 'Speak to them'. 'Read the ledger' (who in this hive will follow whom: escape partners). Release: 'Lower the pans' (2 s), then 'Uncuff her' per seat.

**Events.** A betrayal spiral exhausts two selfish players (the session ends early); a cooperation streak - the hive 'loses interest' and separates them; the pivot eye blinks at a power dip; power loss locks the beam where it is, so one pan may hang a metre up and must be lowered before she can be freed.

**Synergy.** The Cantor's rotation and pens (who is held with whom); the Habit Theatre (bonds); Masks (lure targeting); the energy lens's Twin Yoke (which runs on what two women feel for each other - the ledger tells the Cantor which pairs to yoke); escapes; the Nutrient Vine (water); the town watch (a pair who trusted each other walk home together).

**Sound.** Chains creaking, the beam's deep groan, water dripping, the horn's chill breath, a heavy lever clunk, the pivot eye's wet blink.

**Placement.** A second pit off the Specimen Theatre, or a Weighing Hall of its own. 6x3, 6 high.

**Complexity.** medium - two minds deciding together, lasting relation changes, a sorting policy in the Cantor.

**Why build it.** A live experiment that changes the captives' relationships for the rest of the game and shows the hive's logic plainly: it measures loyalty only to break it.

---

## 12. The Votive Hall

**Alien name.** Azeith-Tesh ('the praise that is kept')

**Lens.** Study and social experiment - devotion (three to six captives)

**Purpose.** The hive noticed that some of its stock speak to something that is not there, and grow calm when they do. It built a counterfeit chapel to study this: bone pews before an altar where a lumen lamp burns, and a voice in the dark that answers. It records prayer, hymn and hope, and turns what it learns into a liturgy: the Choir Organ's chord carries it out, and the most broken begin to pray to the hive.

**Inputs.** Power 0.006/clock s; three to six captives seated in the pews (the pious, the despairing and the long-held most of all); the Choir Organ's chord (to carry the liturgy out); the Interpreter's voice (the answering voice), if the hive has one.

**Outputs.** hive.study.devotion becomes a liturgy for the Choir Organ: every captive within hearing of the chord gains hush +0.005 per chord x devotion. One whose hope is below 0.2 and hush above 0.5 may turn: she becomes a votary who prays to the hive, her despair easing into a terrible calm. She stops resisting and may 'testify' to newcomers in the pens ('it is peace'), and their hope falls. The state fades after release, as hush does. Masks learn sermons: a Mask may take the cover of a wandering preacher and lure the pious ('come and pray with us at the chapel in the hills').

**Hold.** Seated on bone pews facing the altar (hold.k 'pew'; slots 3-6 along two pews), hands resting on the rail before them in loose wrist loops, a light cuff at one ankle. Never kneeling.

**Body.** Little to the body: a vapour from the altar's censers ('calm' 0.2, sedation 0.15), warmth (21 C), fed; energy steady. Nothing else is done to them.

**Mind.** The strangest room in the hive: quiet, warm, a lamp, and a voice that answers prayers - in a human woman's voice (the Interpreter) or in their own words echoed back. Events 'answer' (the voice answers her prayer: terror or hope), 'hymn' (someone begins to sing and others join), 'testify' (a votary speaks of peace), 'doubt'. Modes: pray (to her own god - comfort, and resistance: with ah['faith'] she keeps the meaning while the hive takes only the form, so its gain is hollow); sing (a hymn of her town with the others - the strongest comfort in the hive); mock (the defiant mock the altar, and the hive learns contempt); weep; despair; votary (only past the thresholds above). Social: they talk, sing together, hold each other up; a pious woman leads the hymns; a votary and a defiant woman clash.

**Machine look.** A long narrow hall (6x10, 5 high) copying a human chapel as the hive understands one: two rows of bone pews; an altar of fused ribs bearing a lumen lamp in a resin cup; behind it, where a holy image would hang, a huge smooth oval of black glass in which a faint green shape moves - 'the face of the answer'; a rose window made of a ring of thin bone slats with green light behind; chitin censers trailing vapour; listening pits in the walls.

**Animation.** The altar lamp flickers like a green candle; vapour drifts; the rose window's slats turn slowly so the light seems to breathe; the shape in the black oval moves when the voice answers. Them: seated, heads bowed, hands clasped on the rail, lips moving in prayer; swaying together in a hymn; a votary standing to testify; weeping; an arm round a neighbour (the loops allow a reach to the next seat).

**Aliens.** The Cantor comes to stand behind the black oval during the liturgy - the hive's 'answer'. Keepers bring the despairing and the pious (the Cantor's rotation: the long-held with low hope go to the hall). A Wright tunes the vapour. Masks listen at the pits to learn sermons.

**Player controls.** The liturgy's growth (devotion), each woman's hope and hush, who has turned (votaries), and a transcript of what is prayed and sung. 'Snuff the censers' (no vapour: clear heads). 'Silence the answering voice' (no answers: the prayers stay their own). Sabotage: 'Break the black oval' (the face of the answer shatters: devotion -0.3, the votaries' calm cracks and their hope slowly returns; alarm +0.05 when found). 'Lead a hymn' (start a town's song from the panel: hope rises, and the hive captures only human hope, nothing of submission). Release per pew: 'Unloop her' (1.5 s); 'Unlock the hall' (its seal-door) to take them all out.

**Events.** A hymn spreads and hope rises in the whole hall (the hive learns that hope spreads, notes the singer, and the Cantor separates hymn-leaders); a votary testifies to a newcomer; a defiant woman mocks the altar and the others laugh - a crack in the conditioning; power loss (the altar lamp dies and they pray in the dark, in their own words); the Cantor appears behind the glass during the liturgy (terror).

**Synergy.** The Choir Organ (carries the liturgy); the Interpreter's Throne (the answering voice); the Hush Cradle (hush); the pens (votaries testify); Masks (sermons, preacher lures); the mind lens's Murmur Conduit and the husbandry lens's Consoler (comfort as a tool - the hall is where the hive studies where comfort comes from); the mind lens's Lamp of Wanting (hope).

**Sound.** A low organ-like hum carrying the chord's harmonics; murmured prayers; a thin human hymn swelling; the answering voice - a woman's, too calm; the censers' soft hiss.

**Placement.** Off the Choir Organ's hall near the Cantor's dais, where the chord and the voice reach it. 6x10, 5 high.

**Complexity.** medium - a seated multi-slot hall with social modes, a hush modifier through the organ, and a votary state.

**Why build it.** The hive studies the most human thing it can find and turns it into a tool - and the same room is where captives find each other's strength in song: the factory's most chilling and most hopeful room.

---

## 13. The Inmost Heart

**Alien name.** Ithouveth-Ohm ('the heart within the heart')

**Lens.** Hive organ - the heart (one woman's pulse is the hive's temper)

**Purpose.** The hive's great heart pumps lumen through every conduit - but the Hollow feel nothing, and a hive that feels nothing cannot keep watch. So the heart holds a woman in its innermost chamber and beats with her pulse, and through its beat her feelings become the hive's mood. When she is afraid, every one of the Hollow is restless and quick; when she is calm, the hive drowses. The Cantor quickens her before a raid and lulls her by day.

**Inputs.** One captive - 'the Heart' (the Cantor chooses a healthy, steady woman: fitness and calm); power 0.01/clock s (the quickening lamps, the lulling vapour); the Cantor's needs (raids, ships, intruders, the alarm).

**Outputs.** hive.temper (0..1) from her pulse and fear (0 at HR 60 and calm, 1 at HR 105 and afraid), blended with the alarm. Every unit in the hive decides every 1.2-2.5 s x (1.4 - 0.6 x temper): quick when the Heart is afraid, slow when she is calm. Sentinels hear noise from level 0.15 + 0.15 x (1 - temper); the alarm decays at 1/600 x (1.5 - temper) a second; Reapers' aggress rises +0.2 x temper. The heartbeat itself is the loudest sound in the factory, heard on every deck and louder toward the centre - a landmark. The conduits' pulse follows it.

**Hold.** Reclined in a hammock of warm membrane slung across the heart's inner chamber (hold.k 'heart'; reclined, arms at her sides on the membrane, wrists in soft pulse-cuffs, a soft band at the temples). One slot.

**Body.** Warmth (the chamber at 30 C holds her temp near 37.2); fed through the membrane. The quickening: images and a rising thrum lift her pulse to 95-105 (adrenaline +0.15 every 15 s; the lamps stop at HR 110). The lulling: a sweet vapour (sedation 0.3, calm 0.3) brings it to 60-65. Energy drains only while quickened (-0.05/h); med.dread (new) +0.08/h while quickened, fading 0.4 a game day. Safety: at most 3 game hours of quickening in 12, never two nights running while dread > 0.5; she sleeps by day. Recovery: the dread fades. The hive keeps her well - she is the best-kept woman in the hive.

**Mind.** The most precious and most alone captive in the hive: she feels the whole hive beat with her own heart. Events 'quicken' (the lamps: fear), 'lull' (the vapour), 'beat' (she feels the heart lurch with hers), 'echo' (the hive's agitation comes back to her as a vast restlessness in the walls), 'calm_hold' (she held herself calm through a quickening and the hive stayed slow). Modes: lull (drowsy); dread; calm (her will: ah['calm'] - staying calm through a quickening, which the disciplined, pious, calm and strong-willed can manage; it keeps the Reapers sluggish on a raid night, and she knows it protects the women of the towns); pray; panic; doze; despair. She can talk to whoever comes into the chamber: the Keeper who tends her, or the player.

**Machine look.** At the centre of the Vital Column: a heart 6 wide x 6 deep x 7 high of glistening red-black flesh, bound in chitin bands and veined with green arteries, great conduits leaving it up and down through every deck. A seal-door of ribbed flesh in its side opens into the inner chamber (2x3x3), dark red and lined with warm membrane, where the hammock hangs. Quickening lamps (green lenses in fleshy sockets) sit in the chamber walls beside censers of lulling vapour.

**Animation.** The heart contracts at her pulse (60-110 bpm, scale 0.96-1.04); bulges travel along the conduits through the decks and the arteries flare. Inside, the chamber walls pulse round her and the hammock rises and falls a little with each beat; lamps flicker images while she is quickened, vapour drifts while she is lulled. Her: breathing slow when lulled and quick when quickened, her head turning from the lamps, hands clenching the membrane, a tremor in the quickening, slack in a doze. Holding calm: eyes closed, lips moving, slow breath.

**Aliens.** The Cantor quickens her before a raid or a night ship, when an intruder is in the hive, or at alarm > 0.5 (it wants a quick hive), and lulls her by day and when the hive is quiet (it wants a hive that conserves). Keepers tend her (fed, warm) on their rounds; Sentinels guard the heart's door (a post). If she is freed or her heart falters, the 'heart-shock' follows: every unit stands still for 8-15 s, then the hive runs arrhythmic for a game hour (units decide at twice their interval, the alarm cannot rise above 0.6) until the Cantor seats a new Heart, the steadiest woman in stock, brought by a Keeper.

**Player controls.** Her vitals and dread; the hive's temper gauge with what it is doing ('Sentinels hear at...', 'units decide every...'); the next quickening scheduled (the Cantor's plan: 'a raid tonight at 22:00'). 'Hood the lamps' (no quickening: the hive stays slow and the raid goes out sluggish). 'Speak to her' (comfort: she holds calm more easily). 'Tap the conduit' (a lumen cell). Release: 'Cut her down' (3 s) - and the heart-shock follows, so the player can plan a mass rescue round it: every unit freezes, then the hive stumbles for an hour.

**Events.** The quickening on a raid night; the heart-shock on release; an arrhythmia when she panics (the hive's units twitch into brief frantic patrols); power loss (the lamps and censers die, and the heart, being flesh, beats on with her pulse); a Heart who holds calm through a raid night, and the Reapers come home empty-handed.

**Synergy.** Every caste's mind (decision interval, hearing, aggression); the alarm; raids and ships (the Cantor's missions); the Ganglion (the beat sets the signals' tempo); the Choir Organ (the chord keeps the heart's tempo); the mind lens's Dread Alembic (fear-salts spur the castes chemically, the Heart couples them live) and Pacemaker Bellows (the bellows set the machines' rhythm, the Heart the castes'); the energy lens's Systole Bank (auxiliary pumps on the heat main).

**Sound.** An immense slow wet lub-dub felt through every floor, quickening and slowing with her; the conduits' whoosh; inside the chamber, her breathing amplified and the lamps' whispers.

**Placement.** The centre of the Vital Column, spanning two decks: the 6x6 heart, 7 high, with its inner chamber at the lower deck's level and its flesh door on a landing with a Sentinel post.

**Complexity.** high - a global temper stat read by every caste's timing, the heart-shock state, the Cantor's quickening schedule, positional heartbeat audio.

**Why build it.** One woman's feelings become the whole hive's temper: the most intimate link between a captive and the machine, the factory's audible pulse, and a rescue that stops the hive's heart.

---

## 14. The Ganglion

**Alien name.** Sseitesh-Esk ('where the will passes')

**Lens.** Hive organ - the nerves (efferent: the Cantor's will out to the devices and crowns)

**Purpose.** The Cantor's will reaches its devices and its Thrall Crowns along nerve-trunks through the decks. At each junction the signal must pass through a living human brain to be amplified and cleaned, because the hive's own tissue is too slow. Women sit at the junctions as relays, and their minds leak into the signal.

**Inputs.** One relay per junction (two to four a deck); power 0.01/clock s each; her consciousness (0.5 or more to relay well) and calm (fear adds noise).

**Outputs.** hive.nerve[deck] = the relays' consciousness x (1 - noise). Thrall Crowns on that deck grip at x (0.7 + 0.3 x nerve), so the crowned break through sooner on a weak nerve. Devices there respond (restarts, the cradles' vapour) at that fidelity. The Cantor's orders reach the deck's Keepers after 20 x (1 - nerve) s. The leaks: a relay's fear makes the crowns on her deck pulse oddly (the crowned feel a stranger's terror), her anger makes devices stutter, her grief makes the Choir Organ's chord falter.

**Hold.** Seated in a narrow bone seat grown into the trunk's junction (hold.k 'ganglion'; p = c, y = ay + 0.5), back against a ribbed spine-plate; palms flat on two glowing plates in soft webbing; a crown of glass contact filaments resting on the scalp (no needles), its cables rising into the knot above. One slot.

**Body.** med.nerve +0.05/h; head pain 0.1 + 0.3 x nerve; tingling palms (sense touch 0.2 every 10 s); energy -0.04/h; kept awake (conscious_floor 0.5). Past nerve 0.4, a light hallucination (0.15): glimpses of other halls carried in the signal. Safety: rotation at nerve 0.6 (the signal routes round her, with loss). Recovery: nerve -0.3 a game day outside, -0.9 in a cradle; the glimpses stop within a game hour.

**Mind.** She feels the hive: 'go to the frame' passing through her, the cold of a woman in a frame two halls away, the hum of the organ. Events 'signal', 'echo' (another captive's state - by name if she knows her: 'I can feel Mira, she's so cold'), 'scream', 'answer' (another relay screams back: contact). Modes: relay; listen (the curious and empathetic map the hive through it, and taken.map_sense grows - freed, she knows the way out); scream (her will: ah['scream']); shield (closing her mind: less noise, less relay); weep; haze; despair.

**Machine look.** The trunk: a thick translucent cable-bundle two blocks wide, glowing filaments inside, climbing the Vital Column from deck to deck and branching along every hall's ceiling to every device - a visible nervous system. At each junction a swollen knot 2x2x2 with light racing through it; beneath it the relay's seat, the crown's cables hanging from the knot like a jellyfish's tendrils, the palm plates glowing.

**Animation.** Sparks race along the lines: every order is a visible light running from the Cantor's dais to its device. The knot flickers with the relay's feeling (a white flicker for fear, red-violet for anger, steady green for calm); the tendrils sway. Her: head twitching as signals pass, eyes flickering under half-closed lids, fingers trembling on the plates, lips moving. A scream: head back, mouth open, the knot flaring, and a shock-wave running out along the deck's lines.

**Aliens.** The Wright replaces relays and keeps the knots. The Cantor's dais sits at the trunk's top - its crest glows with the traffic, and when the nerve fails its orders lag. Sentinels answer a scream (alarm 'nerve'). Keepers rotate the spent.

**Player controls.** A live map of the nerve across the decks with the sparks labelled - you can read the hive's orders as they travel ('restart frame 3', 'take Elsa to a cradle'). Each relay's nerve, feelings and fidelity; the crowned on her deck with their grip. 'Damp the crown' (a dial: less fatigue, less fidelity). 'Shunt the junction' (a bypass cable: she rests while the signal routes round her, with loss). Sabotage 'Ground the knot', three steps with a metal tool: unscrew the cap, touch the grounding rod to the core, hold for 3 s. The deck's nerve then goes silent for a game hour: its crowns go slack (the crowned act on their own) and its devices cannot be restarted by order (alarm +0.1 when the Wright finds it). 'Tap a pattern' on the palm plate: she feels it - hope - and may pass it on to the other relays. Release: 'Lift the crown and free her palms' (2.5 s).

**Events.** A scream: the deck's devices hiccup (a frame pauses 2 s, a cradle's sway skips and its sleepers murmur), its crowns slacken for 30 s, alarm +0.05, Sentinels come. A cascade: two relays who know each other through the nerve scream together, crowns go slack hive-wide for 30 s and every crowned woman's breakthrough is three times likelier - a rising. A relay faints (the deck's devices freeze as they are). The Cantor dies: the trunk convulses and every relay feels it.

**Synergy.** Thrall Crowns and crowned work (Labor Loom, Lumen Dynamo); the Cantor's orders; the Interpreter's Throne (its crown is a junction - with the nerve down, orders go out as raw sound); the Hush Cradle; the Choir Organ; the Harvest Frame; the Inmost Heart (the beat sets the signals' tempo); the mind lens's Sieve of Intent (the afferent nerve: captives' intentions up to the Cantor, where the Ganglion carries its will down); every device (the visible ceiling nerves).

**Sound.** A crackling whisper along the nerves like sizzling insects; near a knot, a faint choir of other captives' feelings; a scream thrown through the whole deck's ceiling as a discordant shriek.

**Placement.** The Vital Column's spine wall (a junction niche on every deck's landing), plus branch knots in the big halls (frames, looms). 2x2 per relay niche.

**Complexity.** high - a per-deck nerve field, crown-grip coupling, the scream cascade, and the visible signal sparks.

**Why build it.** It gives the factory a visible nervous system and makes the captives its switchboard - so the most powerful rebellion in the game is a coordinated scream from women the hive thought were wiring.

---

## 15. The Palate

**Alien name.** Ulehhssa-Oss ('the tasting fold')

**Lens.** Hive organ - the gut (with the study of taste)

**Purpose.** At the bottom of the factory the hive digests what it gathers - food taken from pockets, grain from raided carts, roots, carrion the Drones bring, the vaults' spoilage - into the grey-green gel of its vines. It does not know what people can stomach, so it asks: a woman seated in a fold of the gut tastes each batch, and her body's answer tunes the recipe. Then it learns to make the gel taste like home.

**Inputs.** Power 0.005/clock s; organic matter (food items the gullet swallows and Drones carry from the vaults); a taster (a cook, baker or farmer teaches it fastest); her read memories (her town's dishes, her mother's bread).

**Outputs.** hive.gel_q (0..1): the pens' refusal of gel ends sooner (the hunger at which a captive gives in and eats falls by 0.2 x gel_q), each portion eases hunger 30% more x gel_q, and the vines' pods refill faster. hive.home[culture]: home-tasting gel adds hush +0.02 a meal to a captive of that culture and eases her despair - comfort used as conditioning. Draw a flask: Nutrient Gel, or 'Gel of <town>' once it tastes of home.

**Hold.** Seated reclined in a chair grown into the gut's wall (hold.k 'palate'; p = c, y = ay + 0.5), head back on a rest; forearms in shallow troughs with loose cuffs; a contact pad at the throat (the swallow). A bone cup on a jointed arm tips each mouthful to her lips, and she can turn her head away.

**Body.** A batch every 12 clock s (a quarter game hour): hunger -0.05. A bad batch: nausea +0.15-0.3, held under 0.65, never retching (the cup withdraws above 0.5 and batches are skipped above 0.4). Thirst eased; fed. A session is two game hours. Recovery: nausea fades within minutes.

**Mind.** Disgust and humiliation, then the shock of it tasting like her mother's bread. Events 'batch', 'gag', 'home' ('it tastes like home' - a memory, grief and longing), 'refuse'. Modes: taste; refuse (her will: ah['refuse']); spoil (accepting bad batches and refusing good ones, so the recipe degrades - but every captive's gel worsens with it, a dilemma she weighs with her kindness); gag; weep; remember; numb; despair.

**Machine look.** The Gut Hall: a great coiled tube of translucent flesh-resin three blocks thick looping along the bottom deck, digesting a glowing green and brown slurry, peristaltic waves rolling along it. At intervals, a tasting fold: a pocket in the gut wall holding the chair, a small glass crop above it where the batch is mixed, the cup-arm, and fronds lining the fold's lip that sway.

**Animation.** Peristaltic bulges travel the loops (0.2 Hz); the crop swirls from brown to green (golden for a home batch); the cup-arm unfolds to her lips and back; the fronds sway; the fold shudders when she gags. Her: head back, swallowing, a grimace, turning her face away, tears, eyes closing at the taste of home.

**Aliens.** Keepers, whose work feeding is: 'tend the palate' when gel_q is low or when the pens refuse gel. Drones carry food from the vaults to the gut's mouth (a new haul). A Wright keeps the gut. The Cantor routes a cook here whenever one is taken.

**Player controls.** The recipe as the flavour notes the hive is learning (bitter, salt, grain, sweet, smoke); gel quality; home flavour by culture; her nausea and hunger; the batch queue; the gut's fill. 'Withdraw the cup' (pause). 'Rinse' (water: nausea down). 'Feed the gut' (drop food in: better gel for every captive). Sabotage: 'Sour the homecoming' (a valve sequence on the crop - the home flavour, and the hush it brings, stops; nutrition is unchanged). 'Draw a flask' (Nutrient Gel, or Gel of <town> - proof to her family that she lives). Release: 'Lift the cup and free her' (2 s).

**Events.** A spoiled batch (a gag; the hive learns to avoid it); the gut cramps (too much matter: rumbling surges); the gut starves (no matter: the pods dry up and Keepers and Drones fetch every food item in the vaults); power loss (the gut, being flesh, digests on slowly; the cup-arm folds away).

**Synergy.** The Nutrient Vine (gel and refill); the pens (refusal); the Hush Cradle (hush); the Memory Loom (home tastes); Mirror Hands (cooking); the gullet and vaults (food taken from pockets finally used); Drones; the husbandry lens's Replenishment Orchard (its broth is this gel, thinned) and the fluids lens's Exhalarium (breath for the vines), together the hive's food chain.

**Sound.** Deep wet gurgles and slow peristaltic groans; a thick swallow; the fronds' soft rustle; a hollow drip.

**Placement.** The Gut Hall on the bottom deck under the gullet and vault line (a chute from the gullet feeds the gut's mouth): folds 2x2 each along a gut loop of about 20x6.

**Complexity.** medium - a seated hold, a hive stat read by the vine and by the pens' gel candidates, and a recipe readout.

**Why build it.** It answers where the captives' food comes from in the factory's own logic, and gives the hive its most quietly sinister product: comfort food that tastes like home, made so that they stop resisting.

---

## Notes: layout, new state, emergent loops, principles, cross-lens synergies

### Layout these concepts imply

1. The hive is a body, and one vertical shaft is its spine. A Vital Column (about 12x12, through every deck) holds the organs stacked as in a body. The Inmost Heart sits in the middle, spanning two decks; its beat is heard on every deck and louder toward the centre - the factory's audio landmark, so you always know where the heart is. The Palate's Gut Hall is at the bottom, fed by a chute from the gullet and vault line. The Ganglion's trunk climbs the shaft wall, with a relay niche on every landing and branches along every hall's ceiling to every device (orders visible as sparks). The Cantor's dais sits at the trunk's top (the brain), with the Interpreter's Throne beside it and the Scriptorium (Glyph Coffers) and the Votive Hall off it. A spiral ramp round the shaft, with a catwalk across it at each deck, gives one organic vertical route, and grates let every deck look into the shaft. The other lenses already put shafts of their own here (husbandry's Spine of Throatways; energy's Central Shaft lifts and Lung Hall air intake; mind's core shaft with the Pacemaker Bellows). Merge them all into this one column: the breath organs at its top under the surface, the heart in its middle, the gut at its foot.
2. The study deck is the Specimen Theatre: a tiered anatomical theatre (the Anatomy Lantern in the pit, standing tiers for watching units). The Shifting Warren's pit lies beside it (its grate gallery level with the theatre floor), with the Dilemma Scale in a second pit and the Infirmary (Physic Table) joining the husbandry lens's infirmary wing and the cradles.
3. The Mask Wing (the other lenses call it the Toilette or the Mask Atelier; I call it the Atelier of Faces) sits beside the Skin Vats, the Masks' rest niches and the way to the gate. It holds the Stride Mirrors, the Habit Theatre and its observation gallery, the Understudy booths and the Letter Loom desks, together with the mind lens's Mimic Glass and Lexicon Well and the fluids lens's Lachrymatory: one wing where the Masks are made human.
4. The Atelier of Hands is built against the Loom Hall behind dark glass, so the ghost hands hang above the looms.
5. Sightlines carry the horror: one-way glass (Stride Mirror, Habit Theatre), glass walls (Hands to Looms), grates into the shaft and over the Warren, and nerves glowing on every ceiling. The factory shows its own logic to anyone who walks through it.

### New state

- hive.study = {anatomy, locks, escape, hands{skill}, gait, habits, lure{town}, script, speech, trust, medicine, devotion}. Each grows as gain x (1 - level) and is novelty-weighted: an unseen body type, town, culture or trade counts most.
- Hive vitals = {temper (the Heart), nerve{deck} (the Ganglion), gel_q and home{culture} (the Palate)}. The dais's glyph ring could show them as the hive's own vital signs, which also tells the player what to sabotage.
- med gains nerve and dread (new); strain and hoarse are reused. Each has an outside drift and a cradle drift.
- taken gains chart, trade, glyphs, map_sense and trust. After release a woman may carry mask_sense, glyph-reading or map_sense.
- Units gain individual stats (gait, habits, escape sense; tongue and lure by town). Aliens learn by watching, so two Masks or two Sentinels of one hive differ.
- Rates are per game hour (50 clock s) unless marked.

### Emergent loops worth wiring

- Novelty hunger: saturated study makes unstudied towns, cultures and trades worth more in the Cantor's mission choice, so raids spread outward over time.
- Mimicry leaks: every improvement to a Mask (a gait, a habit, a lure, a letter) also carries something of a real woman that someone who loved her can recognise. The hive hides better and leaks more.
- Captives carry knowledge out: a glyph-reader opens seal-doors; a relay or a Warren runner with map_sense guides; an Understudy captive spots Masks in town; a coded letter brings a search party; a physician's skill grows; trusting pairs walk home together.
- Takedown without a fight: hood the Heart's lamps (a sluggish hive), ground a Ganglion knot (crowns slack), lock the Warren and sour the Palate. Add the other lenses' organs (vent the breath organ, blind the Witness Pillars) and the hive is left slow, deaf, half-blind and its thralls free: the conditions for a mass escape.
- Opposite pulls on the same women: the Inmost Heart wants fear before a raid, while the mind lens's Pacemaker Bellows and Murmur Conduit want calm. The Cantor has to trade them off, and a calm captive is resistance in one room and production in another.

### Principles (the boundary, made mechanical)

- The hive never punishes; it re-sorts. Sabotage found means a repair, a re-keying and its ordinary rotation, never a harsher station.
- Hive reactions restore a device to its normal program and never overdrive it. The alarm changes the Heart's images, never its limits.
- Organ effects never weaken care devices (cradles, berths) and never thin food or air.
- Touch lists never name chest, pelvis or buttocks, and no pose kneels (the Votive Hall has seated pews). The Lantern's ghost is bones and vessels, never a surface. Bonds in the Theatre and the Dilemma Scale are friendship and kinship only. The Physic Table treats limbs, head, neck and back, over clothing.
- target_ok is checked at every entry, including the Warren and the Theatre (pen variants).
- Player controls only ease, pause, sabotage the hive's gain, take outputs, release or rescue, and every dial is clamped server-side to the harmless direction.
- In creative mode the Cantor never speaks to the hidden player through the Interpreter, and no Wright's discovery of sabotage names them (hollow.player_hidden).

### Duplicates I dropped, and what to graft onto the ones kept

I had a Flinch Harp, a Rosetta Bell, a Mien Lattice, a Watching Eye, a ring Systole and a Bellows. The mind, energy and fluids lenses already have their twins, so I replaced them; their unique parts are worth grafting on:
(a) The mind lens's Reflex Harp: Reapers and Sentinels who watch it grow their own reflex (a unit stat). Captives at neighbouring harps coach each other to give it nothing. The panel can retune the stimulus program into a fixed loop, so she habituates and calms.
(b) The Lexicon Well: seat two women from different towns face to face under one bell. A false word needs both to lie alike, which needs trust, and a Mask that uses the false word in town draws a strong tell.
(c) The Mimic Glass: a grown face in a vat beside her rehearses each expression half a second after she makes it, and a kin image can reveal that her sister is held here too.
(d) The Witness Pillars, a surface variant: periscopes by day, and eye-bulbs swivelling on the wall top - a tell the player can read, so approach from the blind side. A watcher may see her own search party coming and stay silent.
(e) The energy lens's Systole Bank and the mind lens's Pacemaker Bellows: calm spreads from one captive to her neighbours through liking and kinship. Heart pressure throttles only throughput devices, never care devices. The heartbeat is the factory's audio landmark (now carried by the Inmost Heart).
(f) The Breath Mill and the Exhalarium: let the moving air also carry the scent of the hive's mark (the Keepers' range for finding loose marked captives = 20 + 200 x air blocks) and feed a lumen moss on the ceilings (hall light 0.4 + 0.6 x air). Venting the breath organ then darkens the halls and half-blinds the hive: a stealth route born of a body function.

### Cross-lens pairs

- The Ganglion (efferent) with the mind lens's Sieve of Intent (afferent).
- The Interpreter (hive to people) with the Lexicon Well (people to hive).
- The Glyph Coffer, the Shifting Warren and the Lethe Sluice: the hive's escape-proofing triad.
- The Anatomy Lantern (the species) with the Grading Carousel and the Assay Pillar (each woman).
- The Physic Table with the Mending Arbour (medicine study raises its rate).
- The Palate, the Replenishment Orchard and the Exhalarium: the hive's food chain.
- The Votive Hall with the Murmur Conduit, the Consoler and the Calling Carillon: comfort and conditioning.
- The Dilemma Scale's ledger choosing the energy lens's Twin Yoke pairs.
- The Inmost Heart with the Dread Alembic (chemical fear) and the Pacemaker (machine rhythm).
- Mirror Hands supplying the craft for the Mind's-Eye Lathe's designs.

### Panel v2 kit these concepts need

- A vitals strip and the device's own gauges.
- Ordered multi-step sequences: click-and-hold steps; out of order, they reset.
- Valves (turns) and one-way dials.
- Puzzle widgets: sliding glyphs, a connector match.
- Live readouts: transcripts, a Mask's script, the nerve map with labelled orders, the Warren's prediction map, a letter's text.
- An outputs tray, an armed two-click release and a speak box.
- A visible detection risk on every sabotage ('a Wright finds this about one visit in three').
