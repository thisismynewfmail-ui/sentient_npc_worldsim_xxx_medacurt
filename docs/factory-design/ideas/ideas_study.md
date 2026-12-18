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

*Not kept* (#68; selection section 9) - dropped for scope: good, but outside the production core or costly. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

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

*Not kept* (#72; selection section 9) - dropped for scope: good, but outside the production core or costly. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

---

## 8. The Understudy Glass

*Not kept* (#73; selection section 9) - dropped for scope: good, but outside the production core or costly. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

---

## 9. The Letter Loom

**Alien name.** Ithaenn-Seth ('the written likeness')

**Lens.** Mimicry - her hand and her words, sent home (feeds the Masks and quiets the towns)

**Purpose.** A town that misses its women searches, posts guards and keeps a curfew. The hive learned that a letter in her own hand quiets a family: 'I have gone to the city with a merchant - do not look for me.' The Letter Loom has her write, her hand guided through the first lines until the sleeve can write as she does, and a Mask carries the letter to her door. It also learns to write as people write.

**Inputs.** Power 0.008/clock s; a captive whose town and kin the Memory Loom has read (taken.read); paper and ink from the vaults (stolen); a Mask going to her town (lure missions carry the letters). Speech and trade skills make better letters.

**Outputs.** A forged letter (an item, 'A letter in <her> hand'), left at her home's door by a Mask or at the town's edge for a traveller to carry. Her family's search ends ('she wrote: she is alive and gone'): the town's alert falls 0.1, her kin stop hollow_search for her, and the curfew lifts sooner. hive.study.script lets Masks leave notes that lure ('meet me by the mill'). The twist is her hidden message: she can hide a clue - a phrase only her kin would understand, a misspelled name, the first letters of each line spelling a word. If her kin read with enough care (their intelligence and closeness) they understand: the town's alert rises +0.25, the hive's site becomes known, and a search party sets out toward it. If the Wright reading the letter (script study against her cleverness) finds the code, the letter is burned and she writes again - no punishment.

**Hold.** Seated at a bone writing desk (hold.k 'letter'; p = c, y = ay + 0.625); her right forearm in a guiding sleeve of fine filaments (it guides the first lines, then only reads), her left hand flat on the page-holder; ankles cuffed. One slot.

**Body.** Hand cramp (right hand pain 0.1-0.2), strain +0.02/h, energy -0.02/h, eye strain. Fed. A session ends at hand pain 0.3.

**Mind.** The most personal cruelty: lying to her mother in her own hand. Events 'write' (a line), 'guided' (the sleeve moves her hand: her hand not her own), 'sealed' (the letter goes), 'code' (she hid something: hope and fear), 'burned' (the Wright found it: grief, and she must write again). Modes: write (compliance, weeping); code (her will: hide the clue - the clever and the bold); refuse (she stops, the sleeve guides the strokes but they come out stiff, and a stiff hand may make her mother doubt the letter - another way home); weep; remember; hope; despair.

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

*Not kept* (#75; selection section 9) - dropped for scope: a costly speech system; the Murmur, the Consoler and the Ganglion carry voice. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

---

## 11. The Dilemma Scale

*Not kept* (#76; selection section 9) - dropped at the content boundary: it makes distress on purpose its product (a cruelty experiment on trust). Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

---

## 12. The Votive Hall

*Not kept* (#77; selection section 9) - dropped at the content boundary: counterfeit worship - sensitive and off the economy. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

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

**Why build it.** One woman's feelings become the whole hive's temper: the closest link between a captive and the machine, the factory's audible pulse, and a rescue that stops the hive's heart.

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
