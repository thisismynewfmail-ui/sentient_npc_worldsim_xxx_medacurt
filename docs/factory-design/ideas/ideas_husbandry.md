# The Hollow's factory - husbandry and processing (17 device concepts)

Lens: **husbandry and processing** - the farm keeping its herd alive and moving: grading and sorting, tagging, feeding by vein, clothed washing, sleep, exercise, quarantine, mending, transit between decks, holding wards, dosing and herding. Every concept follows the template (purpose, inputs, outputs, hold, body, mind, machine look, animation, aliens, player controls, events, synergy, sound, placement, complexity, why). Rates are per game hour (50 clock seconds) unless a line says otherwise; 'ah' is the hold's runtime dict (n.d['ahold']); a bead is a captive's Tally Spindle band.

## Contents

1. The Grading Carousel - *Ithaerek-Varr ('the turning that weighs')*
2. The Tally Spindle (and its Banding Lectern) - *Nyrouss-Esk ('the count that does not sleep')*
3. The Replenishment Orchard - *Kaeul-Nai ('the refilling grove')*
4. The Lavage Colonnade - *Sseithl-Rau ('the rinsing walk')*
5. The Somnarium - *Morahnn-Ithe ('the shut eye')*
6. The Drover's Ring (the walking paddock) - *Zhouveth-Kael ('the round')*
7. The Quarantine Ampoules - *Eshyx-Seth ('the apart')*
8. The Mending Arbour - *Thovaul-Ulm ('the knitting lattice')*
9. The Throatways (pneumatic transit) - *Kheissa-Tesh ('the swallowing ways')*
10. The Shelf Ward - *Azoul-Oss ('the shelving of the stock')*
11. The Lull Censer - *Vohra-Iru ('the slow breath')*
12. The Gentling Chute (the dosing race) - *Skaenn-Arath ('the narrow')*
13. The Bone Litter (the walking bier) - *Irerax-Venn ('the carrying legs')*
14. The Calling Carillon - *Vesirn-Ohm ('the bells that move them')*
15. The Lustral Kidneys - *Thaetesh-Esk ('the clearing')*
16. The Marionette Frame - *Orueveth-Kael ('the moving of the still')*
17. The Consoler - *Nyrehhl-Nai ('the soft one')*

## 1. The Grading Carousel

**Alien name.** Ithaerek-Varr ('the turning that weighs')

**Lens.** Husbandry and processing - intake grading, measuring and the sorting carousel

**Purpose.** The hive wastes stock when it sends a frail woman to the wheel or a weak voice to the organ. Every newcomer - and every captive again after 3 game days in rotation - is turned through six stations that measure her body and her temper, and the carousel itself delivers her to the out-gate of the work she fits: the factory's mechanical sorter. Placement stops being a doctrine table and becomes best fit. Blood it leaves to the fluids lens's Assay Pillar and reads from its ledger when the hive has one.

**Inputs.** A captive from the Sorting Maw (stripped, marked) or a re-grade order; power 0.015 per occupied cradle; what the hive already knows of her - the Assay Pillar's blood entry if any, whether the Memory Loom has read her, whether she is an explorer.

**Outputs.** med.grade = {build (height and weight on the plate), stamina (grip, breath, fitness, energy, tone), voice (a held note: lungs, hoarseness), nerve (startle and recovery: fear, willpower, hush), mind (what she knows: town, roads, guild map, unread or read), temper (compliant, frantic or defiant), blood (the Pillar's entry, else estimated from pulse, pressure and pallor with noise), t}. The Cantor's fit score per station (frame: blood; cocoon: build and bone; organ and echo: voice; dynamo and loom: stamina and temper; memory: mind) times the doctrine's weight picks her place; the wheel stops her cradle at one of six out-gates (harvest, works, choir, archive, wards, infirmary) where a Bone Litter, a Throatway capsule or a Keeper's tether takes her. Fever, a wound or a drained reading always routes to the infirmary gate; a frantic temper to the Consoler. hive.stats.graded +1.

**Hold.** Standing upright, back against a ribbed cradle-plate, wrists in loose chitin cuffs at her sides, feet on a weighing plate. Six cradles stand on the rim of a horizontal wheel 5 m across that ratchets 60 degrees every 10 clock seconds; 6 slots, each slot's position turning with st.angle.

**Body.** One pass = 6 stations x 10 s (about 1.2 game hours). (1) The plate, and a caliper of finger-bones brushing the crown of her head (head touch 0.2). (2) A grip bulb pressed into her right hand (r_hand pressure 0.4, stamina -0.05). (3) A breath horn at her mouth - she blows until its reed sings (stamina -0.15, hr +15 for 20 s). (4) A chitin cuff squeezes her upper arm once for pulse and pressure (upper-arm pressure 0.4) while a cold lens reads her forearm (l_forearm cold 0.25). (5) A pendulum she must follow, then a sudden swing and a sharp click (startle: adrenaline +0.15). (6) A held note into the horn (hoarse +0.01). Nothing lasting, nothing broken. Safety: the horn stops at spo2 < 94 or hr > 150; the wheel halts while any occupant's consciousness is under 0.5 (she is lifted down to a Litter for the infirmary).

**Mind.** Being measured like livestock: fear 0.15-0.3 at each station, shame 0.2 at the plate and the horn. Events weigh, grip, breath, cuff, startle, note, graded (the wheel stops at her gate and she understands she has been decided). Modes: rigid, count (the stations), watch (the women on the other cradles), whisper (to the next cradle 2.6 m away), balk (ah['balk']: she will not blow, grip or sing - the station runs 5 s longer and measures her low). Emergent irony: a woman who balks grades low and goes to the wards instead of the frames - captives learn it through whispers and try it; the hive answers by grading temper too (a defiant temper goes to the Hush Cradle first), and the herd learns that in turn.

**Machine look.** The hub of a domed round hall: a horizontal wheel of black glossy chitin 5 m across on a tendon axle rooted in the floor, its rim six upright cradles of ribbed bone like vertebrae standing on a dish. From the dome hang instruments on jointed bone arms - calipers of fused finger-bones, a horn of amber resin coiled like a shell, a cuff of segmented chitin, a cold lens of dark green glass in a vertebral mount, a lumen pendulum. Six out-gates round the wall, each a ribbed sphincter-arch with a glyph in its keystone. Hall radius 7, dome 6-7 high, wheel 5x5; anchor the axle (cube).

**Animation.** The wheel ratchets: a heavy 1.2 s swing every 10 s and a settling wobble. At each station an arm unfolds from the dome - calipers pinching slowly, the horn lowering, the cuff closing like a fist, the lens swinging in - and folds back; the pendulum swings at 0.5 Hz; the glyph over the chosen gate swells (never faster than 2 Hz) as her cradle nears it. Held: rigid stance and trembling (sg), shoulders heaving at the horn, a full-body start at the click, eyes and head tracking the pendulum, head turning to whisper to the next cradle, a slump when her gate's glyph lights.

**Aliens.** Keepers bring each newcomer from the Maw (intake now ends here, not at a station) and anyone whose grade is over 3 game days old when the Cantor rotates her. Drones hand a delivered woman into a waiting Litter when no Keeper is near. A Wright recalibrates when st.drift (grown 0.01 a pass; grades err by up to the drift) passes 0.15 - its look-a-machine-over job weighted by the drift. The Cantor reads grades in its rotation: fit, not script. Out of the world the grading is a roll on her record.

**Player controls.** The Carousel panel: (1) the ring - six cradles, who is in each, the station she is at, the gate she is bound for; (2) per occupant a grade card - seven bars with the hive's verdict ('bound for: Harvest Frame') and her fit for the next three destinations; (3) the Calibration plate - seven bone dials, one per measure, that turn only DOWN: a lowered grade routes her to the wards or the infirmary, never to harder work; the dials click audibly and a Wright's next look-over snaps them back; (4) Hold at the infirmary gate - lock the ratchet with her cradle at the gentlest exit; (5) release in three steps - Lock the ratchet, Open the cuffs (2 s), Lower the plate (she steps down); (6) Read her - name, home town, kin the Tally Spindle knows are held here, whether the Memory Loom has read her town yet, the Pillar's blood entry. Cosmetic: glow colour.

**Events.** A ratchet jam when two cradles are loaded out of turn (st.jam; a Wright frees it); a split cuff (no pressure reading: blood estimated with more noise); calibration drift misassigns (a donor faints early on a frame; the Wright's job weight climbs); power under 0.1 stops the wheel where it stands, under 0.05 the cuffs open (power_fail); a woman bolts when her cuffs open at a gate (the gate's sphincter shuts after 3 s; escape alarm +0.2, a Sentinel answers); the player's dials found by a Wright while the player is in sight: alarm +0.05; a cradle freed by the player: +0.35 like any device.

**Synergy.** After the Sorting Maw, the Lavage Colonnade and the Quarantine Ampoules (the intake order); before every station through the Cantor's fit - the Harvest Frame (blood), Lithic Cocoon (build), Choir Organ and Echo Cistern (voice), Lumen Dynamo and Labour Loom (stamina, temper), Memory Loom (mind); reads the fluids lens's Assay Pillar; the Tally Spindle bands her at the hub; out-gates hand to the Bone Litter and the Throatways; a frantic temper goes to the Consoler.

**Sound.** The ratchet's heavy bone clack and creaking settle; the calipers' dry clicking; the horn's reedy note rising as she blows; the cuff's leathery squeeze and sigh; the lens's glassy chime; the pendulum's soft whoosh and the sharp click; a low two-note chord as a gate's glyph lights; breath and whimpers.

**Placement.** The hub of the Husbandry Deck (the Fold), at the end of the intake lane (Maw -> Spine -> Lavage -> Ampoules -> Carousel). Round hall radius 7 (15x15), dome 6-7 high, six 3-wide out-corridors (wide enough for a Litter).

**Complexity.** High - six slots whose positions turn with the wheel (body_at by st.angle), station phases with events, a grade model, the Cantor's assignment rewritten from doctrine lists to fit scores, a dial panel.

**Why build it.** It is the factory's sorting brain: placement becomes emergent from bodies, every downstream device yields better or worse because of it, and the player gets a strong non-violent lever (grading down, holding at the gentle gate) and a rescue lead (Read her).

## 2. The Tally Spindle (and its Banding Lectern)

**Alien name.** Nyrouss-Esk ('the count that does not sleep')

**Lens.** Husbandry and processing - tagging and the live census of the herd

**Purpose.** The hive counts its herd and must know its state now, not at the last assay. At the hub each captive is banded: a chitin bracelet over her sleeve carrying a lumen bead whose twin hangs on the Spindle, a tall turning abacus of beads in the Keepers' count-room. Each twin glows with its wearer's live state, so the hive acts on the herd at a glance - and acts only on what the census shows, which can be fooled. (The fluids lens's Assay Pillar keeps the lab record; the Spindle is the live census.)

**Inputs.** Banding: a captive seated at the lectern (from the Grading Carousel), one band (1 chitin plate per 4 bands, 1 lumen per 8). The Spindle: power 0.005; every band within 90 blocks of it.

**Outputs.** med.tally (her band id) and hive.census {band: nid, colour, t}. Colours: green well; amber hungry, thirsty, cold or fouled (hygiene < 0.35); red drained, injured or feverish; violet sedated or asleep; dim green low tone; white out of range or cut. hive.herd = {n, amber, red, violet, dim, white} drives the Cantor's rounds (lavage when a third of a ward is amber, infirmary orders for red, the Drover's Ring for dim green). A bead white for two counts raises a missing alarm (+0.15) at her last known place.

**Hold.** Banding only: seated on a bone stool at a slanted lectern, her left forearm laid in a ribbed trough, the hand under a resin hood; 1 slot, 20 clock seconds. The Spindle holds nobody.

**Body.** The trough's ribs close gently round the forearm (l_forearm pressure 0.4); a ribbon of chitin is wound round the wrist over the sleeve's cuff and its seam fused with a brief warmth (l_hand heat 0.2). No skin broken, nothing lasting; the band weighs 40 g and its bead pulses with her heartbeat. Safety: the trough opens if she pulls hard for 3 s (no wrenching). Removal: a rescuer cuts it (3 s) or the hive's sigil opens it; it leaves no mark.

**Mind.** Seeing her own heartbeat glow on her wrist is a quiet horror (event banded; memory 'They put a band on my wrist that glows with my heartbeat'). In the wards captives learn the colours through whispers: a woman may hide the bead under her sleeve, or press it to cold stone so it reads cold amber and she is fed sooner - small emergent tricks; picking at it for hours (ah['pick']) loosens it, and a Keeper who sees a loose band rebands her. Event count when she sees a Keeper at the Spindle; a cut band is a release moment ('the light's gone out of it').

**Machine look.** The Spindle: a 5-block column of fused vertebrae threaded with tendon strings that carry hundreds of glass beads like a bone abacus, turning slowly; each bead a drop of lumen in its wearer's colour; at its foot a bone desk with a reading plate where a Keeper lays its claws; spare bands hanging in rings above like rosaries of chitin. The lectern: a slanted bone desk with a ribbed trough, a resin hood and a spool of chitin ribbon. Spindle 1x1, 5 high (anchor); lectern 2x1.

**Animation.** The Spindle turns 2 degrees a second, its beads swelling slowly with their wearers' heartbeats (mapped down, never over 2 Hz); a bead turning white dims over 3 s; a count makes the strings tremble under the Keeper's sweeping claw. The lectern's ribs close like fingers, the spool spins, the seam glows and fades. Held: seated, pulling back, staring at the band, turning her wrist to look at the bead - a fidget she keeps after release (glancing at her wrist).

**Aliens.** Keepers count every 2 game hours (HollowPost 'census', 6-10 s) and act on what they read: amber -> feed or lavage that one; red -> an infirmary order; white twice -> the missing alarm, Sentinels search. The Cantor reads hive.herd for its rounds. Drones bring new bands. Out of the world the beads are simply right. Care a Keeper sees with its own eyes (a hungry woman in a pen) goes on whatever the census says.

**Player controls.** The Census panel: (1) the whole herd as a bead lattice by deck and ward, filterable by colour, name or town - 'find my sister' shows where she is, in what, and her vitals; (2) Mark as resting - slip a resin sleeve on her twin so it reads violet: the Cantor's rotations skip her (no frame, loom or wheel) while amber and red care cues still show through; lasts 6 game hours, 4 sleeves in the drawer; (3) Silence a freed woman's twin - two steps, lift the string's clasp and slide the bead off: no missing alarm will ever rise for her; (4) Take the Spindle's lumen cell - the beads go grey and rotations stall for 3 game hours (Keepers' own care rounds go on); a Keeper finding it: alarm +0.1; (5) at the lectern: open the trough, cut a band; (6) take spare bands (inert chitin bracelets, a crafting material). Cosmetic: bead palette.

**Events.** A band out of range (an escapee past 90 blocks) or cut -> white -> the missing alarm after two counts; the Spindle unpowered -> a grey census, Keepers fall back to walking rounds; tangled strings (a Wright untangles them); a ward's beads turning red together (an outbreak of ward fever) -> the Cantor closes that ward; a Keeper may notice a resin sleeve on a count (chance 0.1 while it is in the world): sleeve removed, alarm +0.05; women faking cold amber are fed early, which the hive does not mind.

**Synergy.** Banding at the Grading Carousel; its colours call the rounds of the Lavage Colonnade, Replenishment Orchard, Gentling Chute, Quarantine Ampoules, Mending Arbour, Drover's Ring, Marionette Frame and Somnarium; the Sentinels' searches; the Calling Carillon's ward calls; the Consoler's kin-voice choice (the census links kin). Complements the fluids lens's Assay Pillar (lab record) and the mind lens's Witness Pillars and Sieve of Intent (eyes and intent). For the new factory it takes over what the Maw's mark does now (telling the hive where she is).

**Sound.** An endless glassy clicking like an abacus as the column turns; a faint field of tiny ticks in time with heartbeats; the trough's wet bony clasp; a short hiss as the seam fuses; one falling tone when a bead goes white.

**Placement.** The Keepers' count-room on the north side of the Carousel hub (7x7, under a high shaft so the beads can be seen from the catwalk above); the lectern beside the Carousel's out-gates.

**Complexity.** Medium - a band value, a census dict, colour rules from body and med, a Keeper candidate and the missing alarm, a filterable panel, a wrist ring drawn in the browser like the crown.

**Why build it.** It gives the hive a believable, fallible perception of its herd - the backbone of every emergent husbandry round - and the player the richest information tool in the hive (finding kin) plus quiet, harmless sabotage.

## 3. The Replenishment Orchard

**Alien name.** Kaeul-Nai ('the refilling grove')

**Lens.** Husbandry and processing - nutrient and hydration infusion, warming

**Purpose.** Feed and water the herd by vein. Captives refuse the vine's gel until hunger wins; the sick and the frantic will not eat; workers on long shifts and donors off the frames run dry and cold - and starving or dehydrated stock is damaged stock (starve and dehyd harm builds at full hunger and thirst). The Orchard drips warm vine broth - the gel thinned with salt - into a forearm vein of a woman reclined on a heated couch: fed, watered and warmed without her consent or a Keeper's bowl.

**Inputs.** A refuser (gel refused and hunger > 0.75), a dry or starving woman (amber bead: thirst or hunger > 0.75), a cold one (temp < 36.3, often a donor fresh off the Harvest Frame), or a fevered woman needing fluid; vine broth: 0.04 of a vine's pods and 1 salt per couch-hour (salt from the fluids lens's Brine Sudarium, or leached by the Lithic Cocoon); power 0.01 per occupied couch (the warming ribs).

**Outputs.** Fed, watered, warm stock: hunger and thirst brought down to about 0.2, dehyd and starve harm healed three times faster, temp held at 36.6 or more; a donor's plasma deficit recovers twice the outside rate (0.5 a game day: fluid and protein), and with the fluids lens's Concordance (transfusion) her turnaround is shortest; refusers stop costing the hive; hive.stats.infused (ml).

**Hold.** Reclined 30 degrees in a ribbed resin couch, forearms on armrests in soft chitin cuffs, a fine glistening line into the inner forearm (the arm the frame did not use last); six couches in a ring round the trunk, facing inward; 6 slots.

**Body.** Per game hour: 250 ml infused; thirst -0.25 (floor 0.12), hunger -0.12 (floor 0.18), dehyd and starve heal three times faster; med.plasma -0.02; energy +0.04; the couch warms her +0.3 C an hour to 36.8 (cold_stress -0.3); a cool ache up the arm (l_forearm cold 0.25); nausea +0.03 an hour once thirst is under 0.3 (fullness). Safety: at most 1.5 L a session; the drip stops at thirst <= 0.12 and hunger <= 0.18, at nausea > 0.5, or if she pulls the line (it slips and seals: a drop of blood); the couch never above 38 C. After: a small bruise (forearm pain 0.1 fading in 2 h).

**Mind.** Warmth and water are a real relief - and the horror is that it is husbandry: 'they're filling me up like a trough'. Events drip (the line: fear 0.15, discomfort 0.2), warm (contentment 0.1 she resents: shame 0.1), salt (a mineral taste on her tongue), full. Modes: drift, count (the drops), talk and whisper (six women in a ring facing one another: names, towns, plans; the strong comfort the weak), resist (ah['pull']: she tugs at the line, it slips and seals, the drip stops until a Keeper resets it), plead, despair, doze. A refuser who held out against the gel for days feels beaten by her own body's relief - grief and anger together.

**Machine look.** A tree grown of bone: a trunk 5 blocks high of twisted vertebrae bound in tendon, branches arching over a ring of six couches, each hanging a swollen translucent bladder like a fruit of flesh and glass, grey broth inside with a slow amber sediment of salt; a glass drip chamber under each fruit and a glistening line down to an armrest; couches of ribbed resin with heat-veins glowing dull orange inside the ribs; roots spreading over the floor into the conduits that bring the vine's gel. 7x7 blocks, 5-6 high; anchor the trunk (cube).

**Animation.** Fruits swell and slacken slowly as they drip (0.2 Hz), a drop falling in each chamber every 2 s; a peristaltic swell climbs the trunk every 30 s as the conduit pushes gel up, branches flexing as fruits refill; heat-veins brighten as a couch warms. Held: reclined, slow breathing, head turned to the next couch to talk, the free hand fidgeting, a hand going to the line and drawn back, dozing with the head lolled to one side.

**Aliens.** Keepers bring amber beads and refusers they see (a woman in a pen who has pushed the bowl away three times); the Cantor routes cold donors here or to the cradle by her temper grade and room; Wrights re-hang a dry fruit from the vine's gel (job 'refill the orchard', weight 0.9) - a dry fruit stops the drip and her bead turns amber until someone comes; Drones carry salt. A harvest hive keeps its Orchard full and its Wrights busy.

**Player controls.** The Orchard panel: (1) the ring of six couches; per occupant a drip-chamber gauge (drops a minute), ml this session against the 1.5 L cap, hunger, thirst, temp, the plasma deficit; (2) a flow valve per couch that turns only DOWN, to 'warm only' (she keeps the feeding every device gives; only the extra speed is lost); (3) a warmth dial that turns only UP, to 36.9; (4) Draw the line, three steps - close the valve, ease the line out (it seals), open the cuffs; a quick Unclamp leaves the line to seal itself; (5) Sour the fruit - draw the salt out of one bladder: plain water, so a donor's recovery slows and she stays off the frame longer; (6) Take a fruit as a 'flask of grey broth' (drinks like three bowls of gel: keeps a rescued woman on her feet on the way out) and salt crystals; (7) Read her donor record (frame sessions, ml drawn, the gems her blood made).

**Events.** A fruit runs dry when the vine's pods are empty (drip stops, amber beads); a line slips in a struggle (a drop of blood, sealed, flagged); a couch overheats after a power surge (cut at 38 C); power under 0.1 stops the warming, the drip runs on by gravity; a fed, warmed woman has the strength to run - the Orchard becomes an escape hotspot, and a hive that lost one there posts a Sentinel by it; freed by the player: alarm +0.35.

**Synergy.** Fed by the Nutrient Vine (gel; the fluids lens's Exhalarium keeps the pods fuller) and salt from the Brine Sudarium (fluids) or the Lithic Cocoon; takes donors off the Harvest Frame, beside the Concordance (fluids) and instead of the Hush Cradle for calm tempers (the Grading Carousel's temper grade); after the Lustral Kidneys (thirst, cold); fevers from the Quarantine Ampoules; called by the Tally Spindle's amber beads.

**Sound.** A quiet dripping chorus, six chambers out of step; the trunk's slow peristaltic gulps; warm ribs ticking as they expand; low voices and a sigh.

**Placement.** The infirmary wing of the Husbandry Deck, by the Throatway station from the harvest deck (donors arrive by capsule or Litter). 7x7, 5-6 high; two Orchards in a large or harvest hive.

**Complexity.** Medium - a six-slot device like the dynamo, cradle-style med rates, consumption of pods and salt, per-slot valves in the panel.

**Why build it.** It makes feeding a visible, grimly caring, social place instead of an invisible flag, ends the refuser problem the vine leaves open, ties the vine and the salt makers to the frames, and yields a rescue-useful item.

## 4. The Lavage Colonnade

**Alien name.** Sseithl-Rau ('the rinsing walk')

**Lens.** Husbandry and processing - cleaning, clothed

**Purpose.** Herd hygiene. Captives in wards and pens grow foul (hygiene falls 0.012 an hour; the hive never lets them wash), and foul stock sickens with ward fever and infects at the frames' lines. The Colonnade is a dip for people: a slow moving floor walks a line of four through eight ribbed arches that mist them with a warm antiseptic wash, rinse them and dry them with warm air. They stay dressed: their clothes are soaked and dried on them.

**Inputs.** Captives on a lavage round (amber bead: hygiene < 0.35, or the whole ward when a third of it is amber) or new intake before the Grading Carousel; water from the hive's cistern and resin spirit distilled by the Wrights (1 unit per 8 passes); power 0.02 per walker.

**Outputs.** Clean stock: hygiene +0.55 a pass (to 0.95), infect -0.1 on every part, wet ending near 0.2; the ward's miasma (its ward fever risk) falls with its mean hygiene; grey run-off down the drains to the cistern; hive.stats.lavaged.

**Hold.** Walking upright on a moving floor of overlapping chitin scales; her right wrist in a loose loop on a cord that slides along an overhead guide rail, keeping her upright and at the floor's pace; four walkers, 3 blocks apart; 4 slots whose positions advance along the track (body_at by st.phase).

**Body.** A pass is 60 clock s at 0.25 m/s. Arches 1-3: warm antiseptic mist (35 C): wet to 0.8, hygiene +0.4, infect -0.1 per part, stinging eyes (she shuts them: discomfort 0.25), a cough (nausea +0.03). Arches 4-5: a clear warm rinse (hygiene +0.15). Arches 6-8: warm dry air (wet -0.6). Temp dips at most 0.3 C in the wet (cold_stress up to 0.3) and is restored in the drying. Safety: mist and rinse always 34-38 C, drying air at most 45 C; the floor stops if a walker falls, stands still for 3 s or drops under consciousness 0.6, and her loop slackens so nobody is dragged; no arch closes on anyone.

**Mind.** Indignity and the uncanny comfort of being clean. Events mist (disgust 0.15, discomfort), rinse, warm (relief - contentment 0.1, shame 0.1 at the relief), balk. Modes: endure (eyes shut, jaw set), balk (ah['balk']: she stops; the floor stops; the woman behind bumps into her; a balk spreads down the line by courage and anger), whisper (the hiss of the mist covers words: the Hollow cannot overhear here - the safest place in the hive to plan), cough, watch (the dripping women ahead). Hope flares at the dry end where the out-arch opens.

**Machine look.** A colonnade of eight ribbed arches like ribcages standing in a row over a floor of overlapping black scales; each rib a hollow bone pipe with fine pores and nozzles like lamprey mouths; the first three exhale a pale amber haze, the next two pour clear sheets, the last three breathe heat, their ribs glowing dull red-orange within; a bone rail overhead carries tendon cords and loops; drains of fused bone along both sides. 16x3 plus drains (16x5), 4 high; anchor the entry arch.

**Animation.** The scale floor slides with a continuous ripple; mist billows, sheets of water fall, heat shimmers; loops glide along the rail; the ribs flex in a slow peristaltic wave from entry to exit every 4 s. Held: a walk cycle matched to 0.25 m/s, head bowed into the mist, an arm raised to shield the eyes, coughing, wiping her face, shivering in the wet arches, shaking water from her hands; her clothes darken with wet (the browser's wet) and lighten as they dry.

**Aliens.** Keepers lead rounds when the Cantor orders them (a ward a third amber, or intake): they walk the line to the entry and clip each loop; a Sentinel stands at the exit arch; Wrights refill the spirit tank ('wash low') and clear clogged pores (they clog 1 % a pass; a clogged arch shows on a Wright's look-over). Out of the world a round is applied to the ward's records at once.

**Player controls.** The Colonnade panel: (1) a strip of the eight arches with each walker's place, wetness and temperature; (2) mist temperature and drying heat dials - only within the safe bands and only toward comfort; (3) floor speed - down or stop; (4) Slip the loops, two steps - stop the floor, open the rail's catch: all four walkers are free in the colonnade (a group rescue point); (5) open one walker's loop; (6) Jam the floor (the round stalls until a Wright comes); (7) Take a flask of resin-spirit wash (cleans a wound: infect -0.3).

**Events.** A clogged arch (less mist: a smaller hygiene gain); the spirit tank empty (plain warm water); a walker collapses (floor stops, loop slackens, a Keeper lifts her onto a Litter); a balk cascade down the line (alarm +0.05, a Keeper comes); power under 0.1: the floor stops and the arches drip; a woman slipping a loose loop runs for the exit - its seal-door opens only for the hive; a loop opened by the player: alarm +0.35.

**Synergy.** Intake order Maw -> Lavage -> Quarantine Ampoules -> Grading Carousel; lowers the miasma of the Shelf Ward and the pens (fewer fevers, fewer ampoules); fewer infections at the Harvest Frame's and the Orchard's lines; called by the Tally Spindle and the Calling Carillon's 'to the rinse'; water from the cistern, resin spirit from the Wrights; its grey run-off could feed the fluids lens's salt pans.

**Sound.** A continuous hiss of mist, patter and gurgle into the drains, the dry hush of warm air, the scale floor's soft clatter like a slow escalator of shells, coughing, chattering teeth in the wet arches, loops squeaking along the rail.

**Placement.** The intake lane of the Husbandry Deck between the Spine landing and the quarantine airlock, and a second colonnade between the Shelf Wards and the Drover's Ring for daily rounds. 16x5, 4 high.

**Complexity.** High - holds that travel along a track, a wet and dry pipeline on the body, a round order for a line of captives, new materials and textures.

**Why build it.** A visually stunning set-piece (a line of women walking through breathing arches of mist), a herd-health economy with real consequences, and an emergent social space where the hiss hides whispers.

## 5. The Somnarium

**Alien name.** Morahnn-Ithe ('the shut eye')

**Lens.** Husbandry and processing - sleep and shift rest

**Purpose.** Rest the working shifts fast. The wheel and the looms run day and night; their walkers need sleep, not the cradle's drugged hush. The Somnarium drives deep natural sleep under a canopy of glass filaments that pulse at sleep rhythm, and wakes its sleepers on the hive's own clock - three shifts of 8 game hours - with a slow dawn of light. The hive keeps its own day.

**Inputs.** Workers off the Lumen Dynamo or the Labour Looms with energy < 0.3 (violet-dim beads); power 0.008 a sleeper; the hive's shift clock (hive.shift).

**Outputs.** Rested workers: energy +0.3 an hour (a bed restores about 0.175), stamina to 1, stress -0.04 an hour, med.strain recovering twice the outside rate; woken at the shift change into the Cantor's staffing, which draws from here before berths and cradles; hive.stats.rested.

**Hold.** Lying supine on a ribbed couch, arms at the sides, light membrane bands across the shins and the upper arms (pressure 0.15), the head in a cushioned rest under the canopy; a row of 4 couches under one canopy, one device, 4 slots. She sleeps in her own clothes - the Somnarium never changes an outfit (it must not use the Sleep action's nightwear).

**Body.** Induction in about 3 clock minutes: a 'sleep' effect (consciousness about 0.3, wakeable by a loud noise, an alarm or a shake - lighter than the cradle's 0.7 sedation). Per game hour asleep: energy +0.3, stamina to 1 within the hour, hunger and thirst at half rate, stress -0.04, pain dulled by a fifth. Nightmares at stress > 0.6 (the lattice damps them: no rest lost, but she wakes with dread). Safety: at most 10 hours; woken at once at temp > 38.5 (flagged red) or hr < 45; never deeper than consciousness 0.25; the wake is a 3 s swell of light, never a flash. After: a minute of grogginess.

**Mind.** Sleep forced on her is the last private thing taken. She fights it (haze; ah['wake']: a strong will holds the induction off 5-10 minutes), sinks (drift), dreams (dream: murmured names of kin, home), suffers nightmares (whimpers), wakes at the swell (wake_panic: 'no - not yet'). In the minute between the swell and the Keeper she whispers to the next couch ('are you awake? where do they take us?'). Events drowse, dream, nightmare, wake_swell; a dream of home gives hope +0.1 or grief.

**Machine look.** A long low canopy of glass filaments like a frozen fall of hair-thin glass or a jellyfish's veil, hanging from a ribbed vault over four pale resin couches; each headrest an open hand of bone; the filament tips a hand above each brow glow a deep blue-green; a cooling vein (blue) and a warming vein (amber) braided under the couches; at the row's head a tall shift-dial of bone - three glyph rings and a creeping pointer. 4x4 per row with the aisle, canopy 3 high; anchor the shift-dial.

**Animation.** Filament tips pulse 0.25-1 Hz, slowing as each sleeper deepens (her depth drives her own filaments); the canopy sways faintly; the pointer creeps one glyph a shift; at the wake a slow white-green dawn runs down the canopy over 3 s and the filaments lift away. Held: lying, breathing slowing as she sleeps, eyelids fluttering in dreams, hands clenching in a nightmare, head turning on the rest; at the swell a startle, eyes open, trying to sit up against the bands before they slacken.

**Aliens.** The Cantor's shift clock: every 8 game hours its staffing pass takes workers at energy >= 0.8 from here; with power low (< 0.6) it shortens shifts, with the herd's energy low a whole shift sleeps. Keepers bring violet-dim beads from the wheel and looms ('rest' orders) and fetch the woken; Wrights re-hang snapped filaments. A hive that lost a woman between swell and Keeper posts a Sentinel at the door for the next shifts.

**Player controls.** The Somnarium panel: (1) four live sleep traces (deep, dreaming, light, awake) over the last hour, energy bars, time to the next swell; (2) Dim the swell - the wake comes as a gentle fade (no startle, no adrenaline); (3) Let her sleep on - she skips the next wake and her bead reads asleep (one fewer shift on the wheel; the 10 h cap still holds); (4) Wake her gently, two steps - dim her filaments (30 s), then a soft chime: she wakes clear-headed and able to walk (rescue); (5) the shift-dial lock - turn three bone rings to the glyphs shown on the Cantor's dais or in the Tally's count-room to stop the clock: nobody is woken for the wheel, the hive's power sags, and a Wright eventually resets it; (6) release the bands (1 s each); (7) Read the names she murmurs in sleep (whom she misses - a lead to kin held here).

**Events.** A snapped filament (she cannot be put under: awake all shift, haze); the clock jammed (sabotage); a nightmare cascade (one sleeper's whimpers lighten the next); power under 0.1: filaments dark, sleepers wake naturally over 10 minutes; a screech nearby wakes light sleepers; the bands open at the swell and a woman may bolt in the 10-20 s before her Keeper arrives (escape alarm +0.2).

**Synergy.** Feeds the Lumen Dynamo and the Labour Looms (staffing) and takes their spent; relieves the Hush Cradle (left to the drained and hurt); called by the Tally Spindle's violet-dim beads and the Calling Carillon's 'to sleep'; the Lull Censer in the same ward keeps nightmares down; the mind lens's Oneiric Weir and Night-Tide Siphon can couple to its sleepers (a row with a reading halo); its pace sets the hive's power.

**Sound.** A slow two-note hum like breathing in a cathedral; the faint crystalline tinkle of filaments; slow breathing and sleep-murmurs; at the wake a soft chord rising over 3 s and a startled gasp.

**Placement.** Between the Drover's Ring paddock and the Spine station to the works deck (workers come off the wheel, ride down, sleep, ride up). A hall 12x8, 4 high, with 2 rows (medium) or 3 (large).

**Complexity.** Medium - a four-slot row device, a sleep effect, a shift clock in the hive record read by the Cantor's staffing, graphs in the panel.

**Why build it.** It gives the factory a visible heartbeat - shift changes with Keepers walking workers in and out - makes rest a real constraint on the labour economy, and offers the player a quiet way to starve the hive of power without hurting anyone.

## 6. The Drover's Ring (the walking paddock)

**Alien name.** Zhouveth-Kael ('the round')

**Lens.** Husbandry and processing - exercise to keep the herd fit for labour

**Purpose.** Stock kept still for days - in cocoons, cradles, wards, frames - loses tone (a new med value: muscle condition 0..1), and weak stock makes less power on the wheel, fewer parts at the loom and stumbles more. The Ring is a mechanical walker, a horse-walker for people: a great rotating boom under a light-shaft leads six captives round a sanded track for an hour, twice a day.

**Inputs.** Captives with tone < 0.6 (dim-green beads) on the Cantor's round; power 0.03 while it turns.

**Outputs.** tone +0.08 an hour (to 1.0); tone falls 0.1 a game day in any still device or ward. Tone pays the hive: the dynamo's spin per walker x (0.7 + 0.3 tone), the loom's part rate x (0.8 + 0.2 tone), stumbles x (1.5 - tone). hive.herd.tone.

**Hold.** Walking upright round a track 4 m in radius; a soft chitin cuff on her right wrist (over the sleeve) on a 1.5 m tendon cord from one of six arms of the boom; 6 slots, each placed by its arm's angle (body_at by st.angle).

**Body.** One game hour at 0.9 m/s: tone +0.08, energy -0.05 on top of the body's exertion (0.35), thirst +0.03, stamina dips to about 0.6 and recovers, cold_stress -0.3 (walking warms her in the cold deep), feet ache (foot pain 0.1, fading). Safety: the boom's clutch slips at any pull over 15 kg on a cord (a stumble, a fall, a sit-down: that arm stops and the whole Ring slows to a halt - nobody is dragged); never faster than 1.1 m/s; her cord slackens and she may sit at energy < 0.2 or hr > 150; at most two one-hour rounds a game day.

**Mind.** The most human hour in the hive. Walking 4 m behind the next woman she can talk (the boom's creak covers it), learn names and towns and who is held where, and plan; she looks up the shaft at a disc of real sky - day, stars or rain (event sky, a strong memory: 'a circle of sky at the bottom of a well'; hope +0.15 and grief together). Events lap, sky, slip, halt. Modes: walk, talk, watch (looking up), count (laps), stumble, resist (ah['sit']: she sits down; if two sit, the Ring halts, and others may join - a sit-down spreading by courage, anger and liking).

**Machine look.** A round paddock under a 2x2 light-shaft rising through every deck to a grated well-mouth in the courtyard, a pale column of light falling down it; at the shaft's foot hangs the hub - a great joint of bone like a shoulder socket turning on a thick tendon column - with six long ribbed chitin arms like a spider's legs, each ending in a cord and a cuff; a track of pale ground bone, worn darker where feet go; a low wall of ribs round it. Hall 12x12, 5-6 high plus the shaft; anchor the hub (hangs from the ceiling like the vine).

**Animation.** The arms sweep round smoothly (0.22 rad/s), cords swaying with each stride; the hub's joint flexes in a slow rhythm; motes drift in the light column; when a clutch slips an arm jerks back and the rhythm stutters and slows. Held: walking with the cord's pull at her wrist, the arm a little raised; heads turning to talk; looking up as she passes under the light; a sit-down (dropping to sit on the track).

**Aliens.** Keepers bring dim-green beads (twice a day while the herd's tone is under 0.6) and answer a halt: a Keeper walks over, says choir_soothe or choir_assign, and if she will not stand within 20 s leads her away to the cradle (temper flagged) - the others see it. A Sentinel guards the paddock door during a round. The hive learns by consequence: a ring that sits down together all go to the cradle, their hush rises and next time they walk - unless whispers carry the defiance on.

**Player controls.** The Ring panel: (1) a ring dial: six arms, each walker's name, tone, energy and laps; (2) a pace lever that only goes down (slower walking still counts at 60 %); (3) Ease her down - stop one arm and lower its cord so she can sit; (4) Disengage the boom, two steps - lock the hub's ratchet, pull the clutch pin: the arms swing free; (5) open a cuff (1 s each, or all six with the hive's sigil); (6) Take the hub's lumen cell (the Ring stops; Keepers must walk stock by hand); (7) Read the walkers' talk - the last lines they traded (what they plan).

**Events.** A clutch slip (a fall); a sit-down protest; a chafing cuff after long rounds (forearm pain 0.15, flagged); power under 0.1 stops the boom; rain falling down the shaft (they get wet); a woman runs when a Keeper opens the cuffs at the end (the paddock's seal-door, the Sentinel); a sit-down cascade: alarm +0.05; a cuff opened by the player: +0.35.

**Synergy.** Restores tone lost in the Lithic Cocoon, Hush Cradle, Harvest Frame, Shelf Ward, Quarantine Ampoules and Mending Arbour; raises the Lumen Dynamo's power and the Labour Loom's output; the Marionette Frame first for the too weak; the Somnarium after; the Tally Spindle's dim-green beads and the Calling Carillon's 'to the round' call it. (Not the mind lens's Vestibule Gyre: this one walks, that one spins.)

**Sound.** The hub's deep rhythmic creak like a ship's mast, cords humming under tension, uneven footsteps on sanded bone, low voices, wind sighing down the shaft (by day a faint bird far above; rain pattering into the ring), the clutch's sharp clack.

**Placement.** The west wing of the Husbandry Deck, directly under the surface courtyard so its shaft opens there (grated, among the pens: from above you look down on the walkers circling). Hall 12x12, 5 high.

**Complexity.** Medium - a ceiling-hung device with six moving slots (circular body_at), a tone value drifting in every other device, the sit-down will and its spread, the shaft in the generator.

**Why build it.** An iconic, social, living space where captives behave like people - talking, hoping at the sky, sitting down together - and a tone economy that ties husbandry to the hive's power and parts.

## 7. The Quarantine Ampoules

**Alien name.** Eshyx-Seth ('the apart')

**Lens.** Husbandry and processing - quarantine, observation and the herd's health

**Purpose.** Keep sickness out of the herd. Crowded, unwashed stock catches ward fever - a new bounded illness: one to two days of fever, aches and nausea, passed between women who share a ward's air - and newcomers bring the towns' sicknesses with them. One fevered woman can take down a ward; fevered blood sets poor gems and a fevered voice breaks the chord. The hive isolates the feverish, and each newcomer for a game day of observation, in sealed glass ampoules with their own filtered air, cooled until the fever breaks.

**Inputs.** Feverish captives (red bead: temp > 38.0) or newcomers from the Lavage; power 0.012 an ampoule (the air lung, the cooling); sponge filters (a Wright's job every 3 game days).

**Outputs.** Contained contagion (her ward's miasma no longer counts her); fever broken in 0.5-1 day instead of 1.5-2; observed newcomers passed to the Grading Carousel; spent fever sponges (Wrights culture them into the Gentling Chute's inoculant where the hive has no Titre Press); hive.stats.quarantined.

**Hold.** Seated on a small bone seat inside a sealed upright capsule of smoky green glass (1x1, 2.5 high); unrestrained within - she can stand, shift, press her palms or her forehead to the glass; 1 slot; a rack of 6 ampoules, each its own device.

**Body.** Per game hour: fever cooled -0.35 C toward 37.2 (never below 36.8); infect -0.08 on every part; toxin -0.05; nausea -0.02; energy +0.02; thirst -0.15 through a sip-tube she uses when she wants; a gel spout. Ward fever runs to its end twice as fast inside. The fever itself (anywhere): onset +1.2 C over 6 hours, a peak of 38.8-39.3, never above 39.5, energy -0.05 an hour, nausea 0.2, aches (pain 0.15), full recovery (needs the held-body temperature clamp widened per kind, as the fluids lens's Fever Thorn also notes). Safety: the air always fresh (spo2 97-98); the seal opens by itself if her consciousness stays under 0.35 for 30 s (a Keeper takes her to the Orchard or the Arbour) and at power failure (fail-open).

**Mind.** Isolation: the muffled silence, her breath fogging the glass, the blurred shapes in the other ampoules. Events sealed (the hiss), fever, break (relief), tap. Modes: claustro (palms flat, pushing the glass), listen, tap (ah['tap']: she taps, a neighbour taps back - an old prison-wall code emerges: two taps for 'are you there?'), write (in the condensation with a fingertip: her name, her town, a kin's name, 'help'), doze (fever sleep), despair, hope.

**Machine look.** A rack of tall capsules blown from smoky green glass like medicine vials, each with a ribbed bone cap and base and a tendon hose from the cap to a grey spongy lung breathing in a ribcage at the rack's end; inside, a sip-tube of translucent tendon and a gel spout; condensation fogging the glass; in each cap a small lumen eye that reads her (amber to red with fever). Rack 8x4 with the lung, ampoules 1x1, 2.5 high; anchor each ampoule's base.

**Animation.** The lung's ribs rise and fall (0.15 Hz), the hoses pulsing with it; the fog on the glass thickens and clears with her breath; the cap eye shifts colour with her temperature; a frost ring and a hiss at the seam when sealed. Held: seated, rocking and shivering with fever, palms to the glass, forehead resting on it, a finger tapping, a finger writing (the browser shows her words as streaks in the fog).

**Aliens.** Keepers move red beads here, and newcomers too while the observation rule is on - the hive turns it on itself after 3 fevers in 2 game days and off after 6 days without one (learned, not scripted); Wrights change the lung's sponges; the Cantor holds the feverish off the frames and the organ until the fever breaks.

**Player controls.** The Ampoule panel: (1) her fever curve over the last day, its stage (onset, peak, breaking), the air purity gauge, the filter's life; (2) Read the glass - whatever she wrote in the fog; (3) Tap back - she hears someone outside who is not one of them (hope +0.2, she answers); three taps she comes to know as 'when it opens, follow me' (kept as an intention for when she is freed); (4) unseal in three steps - close the air hose, equalize (a 4 s hiss), lift the cap; or Force the seal (a 6 s pry); (5) a cooling dial that moves only toward the safe band; (6) Take a fresh fever sponge (laid on a feverish person it cools her: for a rescued woman still burning).

**Events.** A clogged filter (the air grows close: spo2 95, claustro) -> a Wright job; a hairline crack from a thrashing woman (the seal broken: she is moved); a spike to 39.5 (the eye burns red-white: an urgent order to move her to the Orchard for fluid); power under 0.1: the lung stops and the seals open - the feverish loose in the ward; an outbreak (3+ ampoules full) makes the Cantor close the source ward for a day (bowls through the bars only); freed by the player: +0.35.

**Synergy.** Fed by the Lavage Colonnade and the Sorting Maw (observation) and by the Shelf Ward and pens (fevers); feeds the Grading Carousel; fever-free blood for the Harvest Frame, steady voices for the Choir Organ; the Replenishment Orchard for dry fevers; the Tally Spindle's red beads; the Gentling Chute's inoculant comes from the fluids lens's Titre Press (antibodies the Fever Thorn raised) or, lacking it, from these sponges; ward fever ties the Lavage, the Censer and the Chute together.

**Sound.** The lung's slow wet breathing, a hiss at each seal, voices muffled through glass, sharp glassy taps echoing from ampoule to ampoule, a cough inside, the sip-tube's small gurgle.

**Placement.** The infirmary wing behind an airlock (two seal-doors and a vestibule), next to the intake lane. A rack of 4/6/8 by hive size; 8x4, 3 high.

**Complexity.** Medium-high - the ward fever subsystem (exposure from crowding and hygiene, onset, course, contagion within a ward) is new; the ampoule itself is simple; tapping and glass-writing need captive modes and browser text.

**Why build it.** It turns hygiene and crowding into a living herd-health problem that changes the hive's behaviour (observation, closed wards, inoculation rounds), and gives captives a uniquely human way to reach out - tapping, writing in the fog - that the player can answer.

## 8. The Mending Arbour

**Alien name.** Thovaul-Ulm ('the knitting lattice')

**Lens.** Husbandry and processing - convalescence and mending

**Purpose.** Repair damaged stock. Fractures come with the Lithic Cocoon's leached bones (at bone 0.6 a fall breaks easily), struggles, falls in the halls and lash-struck escapees; wounds with blows; and a broken arm cannot work a loom. The Arbour sets a break, splints it in a cage of bone filled with living callus-resin and dresses wounds in membrane - maintenance, not kindness.

**Inputs.** Injured captives (red bead 'injured': a fracture, a part under 60 % hp, bleeding, infect > 0.3); callus-resin (amber resin and geode dust ground from the cocoons' crystals: 1 a fracture); power 0.01.

**Outputs.** Mended stock: a fracture set at once (frac cleared and its pain halved - the body's own set_fracture) and knit to 80 % hp in about 6 game hours; wounds dressed (bleeding -80 %, infect -0.08 an hour); bone +0.02 an hour; back to work at 85 % hp on every limb; hive.stats.mended.

**Hold.** Reclined on a sloped board of ribbed bone (head raised 20 degrees), the injured limb in a splint cage (forearm, upper arm, shin or whole leg; never the chest or hips), the other limbs in soft membrane bands at her sides; 1 slot.

**Body.** The setting (the hive's first 20 s): the cage's bone fingers align the break - pain spikes to 0.6 for 3 s - then a numbing sap holds a ['sedation', 0.25] while she is held. Per game hour after: the limb mends at three times the body's own rate (+0.06 x max x (0.5 + immune) hp on top of it), bone +0.02, infect -0.08; bleeding parts dressed; pain held at 0.35 or less; fed and watered as in any device. Safety: the sap never above sedation 0.3 (she stays awake); cage pressure capped at 0.4 and eased if the limb swells; one setting per fracture; nothing touches the chest, hips or buttocks (broken ribs get back support and rest). After: an ache (pain 0.15 for 2 hours), the bone sound within a day.

**Mind.** The horror of being repaired by what broke you, and a gratitude she hates. Events set (wrenching pain, fear, then relief: a strong memory), itch (knitting bone), numb, whole ('it works again' - hope and dread: 'now they'll use me again'). Modes: endure, plead, drift (the sap), talk (to the next arbour), relive (how it broke), defy (ah['refuse']: she clenches against the sap; it works slower; more pain, her choice), watch (the fingers moving over her).

**Machine look.** An arbour grown from a ribcage: slender pale bone ribs arching over a sloped board; from the arches hang five or six jointed fingers of bone on tendons, delicate and many-knuckled, like a surgeon's hands made of finger-bones; the splint cage a fine bone lattice filled with glowing amber resin that slowly sets; tendon tubes of pale gold sap; little jars of geode dust on bone shelves. 2x3 blocks, 3 high; anchor the head of the board.

**Animation.** The fingers move in small, precise, unhurried motions - palpating, aligning, smoothing membrane over a wound - and fold back into the arbour when done; the amber in the cage pulses dimly (0.5 Hz) and brightens as the bone knits; sap pulses in the tubes. Held: reclined, the splinted limb still, the free hand gripping the board at the setting, hard breathing that slows, head turning to look at the limb, eyelids heavy under the sap.

**Aliens.** Keepers bring red 'injured' beads and anyone they see hurt - a recaptured escapee whose worst part is under 60 % comes here, not to a pen; Wrights restock resin and re-string a finger; the Cantor returns the mended to the doctrine's stations. Learned by consequence: two fractures in a game day make the Cantor ease the cocoons (it rotates them out at bone 0.78 instead of 0.72) until a quiet day.

**Player controls.** The Arbour panel: (1) a bone lantern - a glowing x-ray of her body, breaks shown bright with their knit progress, wounds dark with their infection; (2) Guide the set - only while the fingers are setting a break: two dials (angle, offset) to line the cage's rings up with the glowing break line; a good alignment halves the pain spike and the knit time, a poor one is just no faster (the player never starts a setting); (3) a sap valve that turns only up (to the safe 0.3); (4) Ease the cage (less pressure); (5) Hold her here - turn the done-gauge back so she is kept mending, away from the frames; (6) release in three steps - loosen the bands, lift the fingers clear, open the cage (an unknit limb is flagged: she will limp, so escort her); (7) Take a jar of callus-resin ('Bone-Knit Resin': sets a fracture on anyone - real medicine for the player's party) and geode dust.

**Events.** A finger snaps (the setting fails: slow knitting); the resin runs out (dressings only); power under 0.1: the fingers go slack and the sap stops (pain returns - the hive's failure); a mended woman bolts at release; spreading infection (infect > 0.6: fever, the Ampoules); freed by the player: +0.35.

**Synergy.** Fed by the Lithic Cocoon twice over (its bone loss causes the fractures; its geodes make the graft), by recaptures after the Reapers' and Sentinels' lashes, and by falls; feeds the Labour Looms and the Lumen Dynamo (sound limbs); the Marionette Frame and the Drover's Ring after a long splint (tone); the Bone Litter carries the injured in; the Tally Spindle's red beads. (Not the fluids lens's Graft Trellis, which grows skin for Masks.)

**Sound.** Small dry clicks of finger-bones, the soft wet press of membrane over a wound, a sharp crack-click as a bone goes into place and a gasp, the sap's faint gurgle, the board's low creak.

**Placement.** The Mending Row in the infirmary wing: 2-4 alcoves along a ward, 3x4 each, 3-4 high.

**Complexity.** Medium - a standard one-slot kind using the body's own treatments (set_fracture, dressing, faster hp), a dial puzzle in the panel, a new item.

**Why build it.** It closes the loop on the cocoon's bone loss and on recaptures, produces a genuinely useful rescue item, and is a disquieting set-piece - gentle machine hands mending a woman so she can be used again.

## 9. The Throatways (pneumatic transit)

**Alien name.** Kheissa-Tesh ('the swallowing ways')

**Lens.** Husbandry and processing - pneumatic transit capsules between decks

**Purpose.** Move stock and goods between decks without walking them through the halls. In a many-levelled factory a Keeper would spend its life on ramps, and a captive led on a tether learns the way out. The Throatways are ribbed pneumatic tubes in which a sealed resin capsule holding one curled captive - or a crate of goods - is swallowed and blown from station to station across the decks: the hive's veins.

**Inputs.** Pressure (hive.pressure 0..1, kept by the Spine Lung - a great breathing organ at the shaft - refilled from the hive's power at 0.05 a clock second x power; a trip costs 0.02); a capsule; a captive or crate and a destination station (a Keeper's order, a Drone's goods).

**Outputs.** Transport in 5-20 clock seconds (8 blocks a second in the tube, 3 s docking at each end); goods to the vaults (gems off the frames' belts, the looms' parts, geodes and salt) in their own capsules; fewer tether-walks; hive.stats.trips; a noise 'throat' heard along the tubes.

**Hold.** Curled seated (knees drawn up, arms round them) inside a ribbed capsule of amber resin padded with membrane; 1 slot a capsule; a station holds one docked capsule.

**Body.** Per trip: adrenaline +0.2, nausea +0.08 (the swoop between decks), pressure in the ears (head pressure 0.2); fresh air from the station; nothing more. Safety: no capsule launches unsealed; a captive's trips are spaced (none while her nausea is over 0.5); a capsule losing pressure coasts down to the nearest station and opens itself (fail-open); docking deceleration capped (no blow). After: 30 s of dizziness when she is lifted out.

**Mind.** Being swallowed. Events swallow (the seal: claustro, fear), rush, glimpse (a glass window flashes past another deck - the frames, the wheel, women in racks: 'it goes down forever' - dread at the scale), thump (docking), out. Modes: claustro (palms on the resin; ah['claw']), endure (curled, eyes shut), terror, count; afterwards dazed. A glimpse of the surface lock, or of a human, is hope.

**Machine look.** Translucent tubes of ribbed resin two blocks wide running along walls and down shafts like enormous tracheae, ringed with cartilage bands every block and set with glass windows; at each station an iris of overlapping chitin plates in a bone collar, a docking cradle and a switchboard console of bone and lumen; capsules are amber resin lozenges ribbed like vertebrae, their seam glowing green when sealed; at the Spine the Lung - a great ribbed organ in a cage of bone. Station 3x3, 4 high; tubes 2x2; anchor each station.

**Animation.** The iris dilates and closes in a slow spiral (1.5 s); a capsule slides in and a peristaltic bulge races down the tube as its cartilage bands contract in sequence (visible through the wall); at the far station it eases out onto the cradle, the seam's glow fades and the capsule splits open along it; the Spine Lung breathes deeper with use. Held: curled inside, rocking at launch, shielding her head; uncurling slowly at the end, staggering when lifted out.

**Aliens.** Route choice is the Keepers' own: when an order's destination is on another deck or more than 40 blocks' walk away, a Keeper takes her to the nearest station and sends her by capsule, then rides the next capsule to meet her (path cost decides, not a script); Drones send goods; Wrights tend the Lung and clear stuck capsules; Sentinels answer a capsule opened at a station where no order waits.

**Player controls.** The Switchboard at every station: (1) a live map - the decks stacked, tubes as lines, stations as rings, capsules as moving lights (green goods, amber a captive: hover for who), the pressure gauge; (2) Recall a capsule in flight to this station; (3) Reroute a captive's capsule in flight to the Surface Lock by the gate - a rescue route (an unordered arrival draws a Sentinel within 20 s); (4) Vent a docked capsule in two steps (equalize, split the seam); (5) Lock out a station - turn three valve wheels in the order the glyphs over the iris show: it refuses the hive's capsules for 2 game hours; (6) Send an empty capsule, or ride one yourself to any station (the player's own way between decks); (7) Take a capsule of goods bound for the vaults (gems, parts); (8) Bleed the Lung - pressure to nothing: every capsule in flight coasts to its nearest station and opens (alarm +0.1).

**Events.** A stuck capsule (low pressure mid-tube: it coasts back and opens; a Wright clears the tube); a burst tube section after a power surge (hiss, fog: routes go round it); a captive clawing the seal (it holds; temper flagged defiant); a capsule arriving where no Keeper waits - she waits inside until the order is reissued; power under 0.1: pressure leaks away, capsules coast and open at the nearest station; an unexpected vent: Sentinels converge.

**Synergy.** Ties every deck together: the Grading Carousel's out-gates, the Harvest Frames to the Replenishment Orchard, the Somnarium to the Lumen Dynamo and Labour Looms, the quarantine airlock, the Sorting Maw's Surface Lock; carries goods from belts, trays, cocoons and the fluids lens's pans to the Ossuary vaults; pressure bought with the dynamo's power; the Bone Litter covers the last metres on a deck.

**Sound.** A deep pneumatic whoomp at launch, a whistle rising and dwindling down the tube, a heavy thud and hiss at docking, the iris's dry rattle, the Lung's slow enormous breathing - and through every wall the distant rumour of capsules moving, the hive's circulation.

**Placement.** The Spine - a 3x3 vertical shaft bundling three or four tubes from the surface (beside the Maw and the pad) down through every deck, a station at each deck's hub; branches along each deck's main corridor to its wings (a station at each wing's head). 6-10 stations in a medium hive.

**Complexity.** High - a network graph in the hive record, capsules as holds moving along polylines, a pressure economy, the Keepers' route choice, a large panel, tube and capsule rendering.

**Why build it.** It binds a multi-level factory into one organism, keeps aliens, captives and goods visibly moving, lets decks be far apart without endless ramps, and gives the player rescue routes, sabotage and fast travel of their own.

## 10. The Shelf Ward

**Alien name.** Azoul-Oss ('the shelving of the stock')

**Lens.** Husbandry and processing - holding wards

**Purpose.** Hold the waiting herd cheaply. Stasis berths cost power and keep stock out of use; pens are open and loud. The Shelf Ward keeps awake stock in niches cut into tall walls of bone, three tiers high along a vaulted gallery like a catacomb, each niche shut by a sliding grille: the herd at rest between stations, fed by spouts, counted, watched. Cheaper than a berth, colder than a pen.

**Inputs.** Waiting captives (the Grading Carousel's ward gate, rested stock between stations, workers when the Somnarium is full); gel from the Nutrient Vine through feed channels (0.02 of a pod an occupant-hour); water from the cistern; power 0.001 a niche (locks, lamps).

**Outputs.** Holding capacity (one per niche, counted with the pens'); a herd at rest (no procedure: plasma, strain and hoarseness recover at the outside rates; tone falls 0.1 a day); two ward values others read - miasma (crowding x (1 - mean hygiene): the ward fever risk) and disquiet (the ward's collective agitation).

**Hold.** Inside a niche 2 high x 1 wide x 2 deep: she can sit, lie flat, curl or stand at the grille; no restraint; a ribbed grille slides shut and locks; 1 slot a niche; 8-12 niches a tier, 3 tiers a wall, two walls.

**Body.** Nothing is done to her: she eats the spout's gel when she chooses (her own hollow_eat_gel: refused at first, eaten when hunger wins) and drinks; the ward is 15-17 C and damp (cold_stress 0.1-0.3 by her clothes); hygiene falls 0.012 an hour; she sleeps on bone (energy +0.1 an hour asleep, comfort low); ward fever risk while miasma > 0.4. Safety: floor lamps keep the ward at 14 C or more; the ill (red beads) are moved out; every niche long enough to lie flat.

**Mind.** The full loose-captive mind in a cell - pacing in a stride and a turn, lying down, grieving, hailing - and the ward's social life: whisper (through the grilles to the niches beside, above and below: rumours of the player, of an escape, of a name travel niche by niche), knock (ah['knock']: when a Keeper takes someone out, women knock on their grilles; the knocking spreads by courage and anger), sing (a song moving through the ward at night lowers disquiet), comfort (fingers touching between neighbouring grilles), despair. Hope on sighting the player (hail).

**Machine look.** A long vault like a catacomb: two facing walls of pale ribbed bone 9 blocks high pierced by three tiers of dark niches, narrow bone ledges between tiers, each niche mouth a grille of black ribbed bars that slides up into the wall; a Keepers' gantry - a long ladder-bridge of bone on rails - slides from end to end along each wall; glistening tendon feed-tubes run along every tier, dripping gel into small basins; lumen nodes in the floor; at the gallery's end the grille board, a console of bone and tumblers. A large gallery 30x9 (72 niches), 10 high; anchor the grille board, each niche a cell like a pen's.

**Animation.** The gantry grinds along its rail; grilles rattle up and down; a peristaltic ripple runs along each tier's feed tube every 20 s. Held: sitting hugging her knees, lying, standing at the grille gripping the bars and looking out, knocking a fist on the bars, whispering sideways, a hand through the bars toward the next niche.

**Aliens.** Keepers move stock in and out on orders, riding the gantry to upper tiers, and carry bowls only when the vine is dry; Sentinels guard the doors and walk the floor between the walls; the knocking is a noise (0.2 a knocker) that draws a Sentinel by its own hearing; the Cantor reads disquiet and miasma and orders lavage and dosing rounds or the Censer - husbandry from measured state.

**Player controls.** The Grille Board: (1) a map of the niches - who, mood, hunger, bead colour - filterable by name, town and kin; (2) per niche: unlock (the hive's sigil; without it, rotate the niche's three bone tumblers to the glyph carved on its lintel, 3-8 s) and raise the grille; (3) Open the tier (with the sigil: every grille of a tier rises - a mass release, alarm +0.35 for every four freed); (4) Warm the ward (floor lamps up) and Open the spouts (water and gel flow freely); (5) ride the gantry to reach upper tiers; (6) Read the whisper log - the rumours going round the ward (what the herd knows or believes).

**Events.** Knocking (disquiet up -> the Lull Censer breathes -> drowsiness -> quiet); a night song (disquiet down; the Censer does not answer songs); ward fever (chance per woman a game day 0.25 x miasma x (1.2 - immune); each fevered neighbour adds 0.15 to her niche's miasma); a jammed grille (a Wright); a derailed gantry; power under 0.1: the grilles fail open like every powered device - a mass breakout, which is why the hive guards its power; escapes through an open grille; freed by the player: alarm as from a pen.

**Synergy.** Takes from the Grading Carousel's ward gate, the berths and the Somnarium; feeds every station through the Cantor; fed by the Nutrient Vine and the cistern; the Lull Censer above it, the Calling Carillon's calls, the Gentling Chute at its head, the Lavage rounds, the Quarantine Ampoules for its fevers, the Tally Spindle's beads, the Drover's Ring for its tone; the mind lens's Murmur Conduit pipes into it and its Sieve of Intent sits at its hub.

**Sound.** A murmur of many voices, coughs, spouts dripping, grilles rattling, the gantry's grinding hum, knocking spreading like rain on bars, one woman's song echoing in the vault, a Sentinel's footsteps on bone.

**Placement.** The south of the Husbandry Deck: two long galleries side by side, joined at their heads by the dosing hall; the Carillon's well between them. A small hive one 16-long gallery; a large one two 30-long.

**Complexity.** Medium - the pen machinery extended to tiered cells with a moving gantry, the tumbler puzzle, ward values (disquiet, miasma), knock and sing modes.

**Why build it.** It is the herd's home: a dense, living space where the captives' social life is visible and emergent (whisper networks, knocking, songs), a large cheap capacity, and the source of the ward values that drive half the factory's husbandry.

## 11. The Lull Censer

**Alien name.** Vohra-Iru ('the slow breath')

**Lens.** Husbandry and processing - herd sedation and crowd calm

**Purpose.** Keep the herd quiet. A ward's agitation spoils it: fear sours plasma into cloudy gems, breaks the organ's chord, wakes the Somnarium and feeds the knocking and the escapes. The Censer hangs over a ward, listens, and when the ward's disquiet rises breathes a sweet narcotic haze that dulls fear and slows bodies for a few minutes - no Keeper needed.

**Inputs.** The ward's disquiet (0..1: the occupants' panic, struggle, knocking and calling, weighted and decaying); hush resin (the Hush Cradle's membrane secretion, collected by Wrights) and recovered dross from the Lustral Kidneys (one canister = 8 breaths); power 0.002.

**Outputs.** A haze (radius 10 blocks, about 2 clock minutes): each captive breathing it gets ['sedation', 0.35, 120 s], fear x 0.7, stress -0.05, and stops knocking; the ward's disquiet falls; calmer donors and voices for the hive; hive.stats.breaths.

**Hold.** Holds nobody; acts on every captive in its haze. The Hollow are immune.

**Body.** In the haze: consciousness to about 0.72, pain a little dulled, mobility lowered; it wears off in 2 minutes. Safety: a second breath within 10 minutes works at half strength; never above sedation 0.4 from all sources; no breath while anyone in range is under consciousness 0.5 or spo2 94; it never reaches a sealed ampoule or the Somnarium's canopy; at most 6 breaths a game day.

**Mind.** The sweet smell (event haze_smell) is known: anxiety first, then the dulling. Modes: haze (fighting it: ah['hold_breath'] - a sleeve over the mouth cuts the dose by 40 %, a trick the herd teaches itself through whispers), calm (flat), drift, sing (some sing to stay awake), despair. The conditioning horror: crying brings the smoke, so a ward learns to grieve in silence (memory: 'the sweet smoke came down whenever we cried').

**Machine look.** A tall thurible-organ hanging on a chain of vertebrae from the vault: a bulbous censer of black chitin and smoked glass ribbed like a lung, a ring of gill-slit orifices round its belly, a slow amber ember inside, a crown of thin bone tines on top that listen. It hangs 6-8 blocks up and swings gently. 2x2x3; anchor the chain's root in the vault (hangs like the vine).

**Animation.** A slow pendulum swing (an 8 s period); the ember breathing (0.2 Hz); the listening tines quivering with the ward's noise (their tremor is the disquiet); at a breath the ribs contract over 2 s and a pale violet-amber haze billows from the gills and sinks, spreading and fading over 2 minutes; below, people yawn, sit down, droop, slow, press sleeves to their mouths.

**Aliens.** Automatic; Wrights refill canisters ('censer low' under 2 breaths) with hush resin from the cradles and dross from the kidneys; the Cantor can order a breath at an alarm on the ward deck (settling the herd during an intrusion - which hampers a rescue); when disquiet stays high after two breaths a Keeper comes for the loudest (the source) and takes her to the cradle.

**Player controls.** The Censer panel (on a chain-pull console on the ward floor, or from the gantry): (1) a disquiet needle and its sources - the loudest niches and what they are doing; the canister level; the haze map; (2) Cap the censer, two steps - brake the swing with the chain, slide the cap over the gills: no breaths; (3) Purge - vent the ward's air up the vault shafts: the present haze clears in 20 s and its sedation fades three times faster; (4) raise the threshold (fewer breaths); (5) Take the canister (hush resin, a crafting ingredient); (6) Read the log of breaths (when, and why).

**Events.** Canister empty (no breaths: disquiet climbs, Keepers come); a jammed swing; power under 0.1: the ember dies; a song holding the disquiet below the threshold (the herd learns that singing is not punished); a riot (disquiet > 0.9: a breath, the Cantor's screech, Sentinels); a Wright finding the cap: alarm +0.05.

**Synergy.** Over the Shelf Ward and the pens; fed by the Hush Cradle and the Lustral Kidneys' dross; serves the Harvest Frame (calm donors: finer gems), the Choir Organ (calm voices), the Somnarium's neighbours; with the Calling Carillon's 'stillness', the hive's crowd control; three calming tools in all - vapour (this), voice (the mind lens's Murmur Conduit), touch (the Consoler) - and one tension: the mind lens's Dread Alembic wants fear, so the Cantor must choose who is calmed.

**Sound.** The chain's slow creak, a soft hiss and a long sigh at each breath, the ember's faint crackle, the ward's noise falling away into murmurs and yawns.

**Placement.** Over each Shelf Ward gallery, mid-length, and over the pen hall of the works deck. 2x2 hanging; the haze covers about 20x10.

**Complexity.** Medium - a fixture with a ward disquiet value (summed from occupants' modes), an area effect on bodies, a hold-breath coping mode.

**Why build it.** It gives the herd a collective mood that the hive regulates - and the cold horror that grief is answered with smoke - while handing the player a lever (cap, purge) that makes mass rescues possible.

## 12. The Gentling Chute (the dosing race)

**Alien name.** Skaenn-Arath ('the narrow')

**Lens.** Husbandry and processing - routine dosing and handling

**Purpose.** Dose the herd routinely: inoculant against ward fever, hush to keep workers pliant, calm, appetite. Once a game day each captive walks a squeeze chute whose padded ribs close on her shoulders and arms and hold her still (deep pressure calms - the hive measured it) while a thorn on a jointed arm doses her upper arm through her sleeve and a lens reads her eyes; then the ribs open and she walks on. A whole ward goes through in a round.

**Inputs.** A dosing round (the Cantor: ward fever risk -> inoculant; workers' hush low -> hush; disquiet -> calm; gel refused -> appetite); cartridges - inoculant (antibodies from the fluids lens's Titre Press, else cultured from the Ampoules' sponges), hush (the cradles), calm (the Censer's resin), appetite (vine gel essence); power 0.01.

**Outputs.** Dosed stock - inoculant: immune +0.1 and ward fever chance x 0.3 for 3 days; hush: med.hush +0.03; calm: ['sedation', 0.2] for 20 minutes; appetite: she eats at the next chance; med.dose (a log read off her band: no double doses); feverish captives found and sent to the Ampoules; hive.stats.dosed.

**Hold.** Standing upright in a chute 1 wide x 3 long; padded ribs close on her shoulders and upper arms and on her shins in an even, firm hold; the thorn-arm at her left upper arm; 1 slot, a pass-through (no capacity) like the Maw.

**Body.** A pass is 12 clock s: the squeeze (shoulder and upper-arm pressure 0.5, shins 0.3; fear -0.1, hr -5 - the measured calming); the thorn through the sleeve (left upper-arm pain 0.2 for 20 s); the dose; a light in her eyes. Safety: one dose of a kind a game day; the squeeze capped at 0.5 and opened at once if she struggles hard for 2 s; nothing closes on her head or torso; temp > 38 skips the thorn and routes her to the Ampoules; no calm for anyone already sedated past 0.5.

**Mind.** A routine dread. Events squeeze (the ribs' hold: fear, then a calm she hates - shame), thorn, lens, through. Modes: brace, struggle, endure, rage; afterwards dazed. In the queue she whispers to the woman ahead or behind - the round is a rare social moment. Bolt (ah['bolt']): when the exit iris opens she may run instead of walking back to her ward - the round is the hive's daily escape window.

**Machine look.** A narrow race of ribbed bone, its walls lined with padded ribs like the inside of a ribcage cushioned in grey membrane, hinged on a spine-like floor rail; at its middle a jointed thorn-arm of black chitin under a revolving crown of glass vials (amber, violet, grey, green) like a cylinder of ampoules; a lens on a stalk; sphincter irises at both ends; a queue rail outside. 1x3 plus gates (1x5), 3 high; anchor the thorn-arm.

**Animation.** Ribs close in a wave from back to front (1 s), hold, open in reverse; the vial crown turns with a clack, the thorn-arm extends with an insect's precision, presses, withdraws; the lens swings to her face and its glow narrows like a pupil; the irises open and close. Held: walking in, stopping, shoulders drawn in rigid in the squeeze, a flinch at the thorn, squinting at the lens, walking out holding her arm.

**Aliens.** Keepers run the round from the Cantor's dose-due list: they open grilles one by one, walk each woman to the queue (wrist loops on the rail, up to four) and on through; a Sentinel stands at the exit; a Wright restocks cartridges. A hive in a fever outbreak runs inoculation rounds twice a day - from the census, not a script.

**Player controls.** The Chute panel: (1) the vial crown with each cartridge's level; the queue - who waits and what she is due; each captive's dose log; (2) Swap the hush, calm or appetite cartridge for saline (the round goes on and nothing is given) - the inoculant cannot be swapped, it protects her; (3) Empty a cartridge into the drain; (4) Mark as dosed (she skips today); (5) Jam the thorn-arm (the round stalls until a Wright comes); (6) Open the squeeze (she stands free in the chute); (7) Take spare vials (inoculant: protects a rescued woman from ward fever; hush resin) and read her eye-lens readout (consciousness, sedation, hush).

**Events.** A bolt at the exit (escape alarm +0.2); a jammed crown; a dry cartridge (that dose skipped); a faint in the squeeze (ribs open, a Litter); power under 0.1: the ribs open; a panic in the queue (disquiet: the ward's Censer breathes); a Wright finding saline in a cartridge: alarm +0.05.

**Synergy.** At the head of the Shelf Ward; fed by the Quarantine Ampoules or the fluids lens's Titre Press (inoculant), the Hush Cradle (hush), the Lull Censer (calm), the Nutrient Vine (appetite); feeds ward health and the Calling Carillon's reach (hush); its log lives on the Tally Spindle's bands; the Carillon calls 'to the chute'.

**Sound.** The queue rail's rattle, the ribs' padded whump, the crown's clack-turn, a thin hiss of the thorn, the lens's soft hum, a gasp, the exit iris's dry rasp.

**Placement.** The dosing hall at the head of the Shelf Ward galleries. 1x5 plus a 1x6 queue rail, 3 high.

**Complexity.** Medium - a pass-through kind with phases like the Maw, a dose log, timed effects and med values, a queued round order for Keepers.

**Why build it.** Daily rounds set the herd visibly in motion - lines of captives walking to the chute - make the hive's chemistry tangible, and open a reliable, emergent escape window.

## 13. The Bone Litter (the walking bier)

**Alien name.** Irerax-Venn ('the carrying legs')

**Lens.** Husbandry and processing - carrying stock within a deck

**Purpose.** Carry stock that cannot or will not walk - the sedated, the collapsed off the wheel, the fainted, the injured, the newly beamed - without tying up a Keeper with a sling. A chair of bone on six jointed legs walks one seated captive along the hive's paths to an order's destination, opening the hive's seal-doors itself, and sets her down for a Keeper or a device.

**Inputs.** An order with a carry flag (she is under consciousness 0.5, collapsed, hurt in the legs, or frantic) and a destination; power 0.004 while walking; a litter bay with a lumen socket to wait and charge in.

**Outputs.** Delivered captives (handed to a Keeper or put straight into a device for an order); fewer Keeper-hours spent carrying; hive.stats.carried.

**Hold.** Seated, reclined 20 degrees, in a chair of ribbed bone; wrists in soft chitin cuffs on the armrests, a padded bar across her shins; a visor of green glass lowered before her eyes that blurs the route so she cannot learn the halls; 1 slot.

**Body.** A gentle rocking at 1.2 m/s (nausea +0.04 an hour of riding - rides are short); a warm membrane backrest; nothing else. Safety: halts for obstacles, people and edges; never takes steps steeper than the hive's stairs; folds its legs and sets her down level when the power fails; never runs; carries one; loads only an adult woman (target_ok).

**Mind.** Events lifted (the cuffs, the visor: fear), ride (the swaying, the clicking legs beneath: dread of something insectile), door (a seal-door opening ahead), set_down. Modes: limp or doze when sedated, panic, call (calling to anyone she passes - a human in the hall hears it), plead, watch (shapes and light through the blur), count (the turns: ah['learn'] - a strong will learns the way despite the visor, and the halls go into her place memory - useful if she ever runs).

**Machine look.** A chair of fused bone and black chitin carried on six long jointed insect legs ending in hooked chitin feet, the seat cradled by ribs that curl round like a hand, a tall spine-back with a crest, the visor on a jointed arm, a cluster of small lumen eyes at its front that sweep, a tendon tail holding the cuff mechanism. Seat at 1.2 m, footprint 1x2; a moving entity whose home is its bay.

**Animation.** An alternating-tripod gait, each leg lifting and placing with insect precision, the seat kept level with a slight sway; the eye cluster sweeping left and right; at a door it stops, its crest glows and the door opens; at the destination it folds its front legs to lower the seat. Held: reclined, head rolling with the gait when limp, or turning and peering past the blur, hands gripping the armrests, calling out.

**Aliens.** Keepers and Drones dispatch one when a captive cannot walk and a litter is free within 40 blocks (else the sling, as now); a Sentinel walks beside a litter carrying a frantic captive; a Wright mends a lame leg; an idle litter walks back to its bay. A litter blocked by a closed door or a body waits, then finds another way.

**Player controls.** The rider-plate on its spine-back: (1) its route on a mini-map and her vitals; (2) Halt (it kneels); (3) Steer - pick a destination among the deck's known places (a door, a station, the Surface Lock, the gate) and it walks there, opening the hive's doors on the way - an override toward release (any alien that sees a litter off its order raises the alarm +0.1, and once the Cantor knows, the doors stop opening for that litter); (4) Lift the visor, open the cuffs (1 s), lower the seat; (5) Fold its legs (it cannot walk until a Wright unfolds them); (6) Take its lumen cell (it kneels and folds).

**Events.** A lame leg (half speed); a lost route (it waits, then goes home); power under 0.1: it kneels and sets her down; a hard struggle (it halts and waits for a Keeper); a hijacked litter seen heading for the gate: Sentinels converge.

**Synergy.** Carries from the Harvest Frame (fainted donors), the Lumen Dynamo (collapsed walkers), the Grading Carousel's infirmary gate, the harrow pad (beamed captives) and the Throatway stations, to the Hush Cradle, Mending Arbour, Orchard and Ampoules; frees Keepers for rounds; uses the hive's door keys; its visor serves the same end as the mind lens's Lethe Sluice (the stock must not learn the way).

**Sound.** A clicking, tapping six-legged gait on bone floors, like a large crab on stone; joints creaking; the visor's soft snap; cuff latches; a low purr of its lumen heart; the rider's breathing and calls.

**Placement.** Litter bays (2x3 alcoves with charging sockets) on each deck by the Throatway station and the infirmary; 2-6 litters a hive.

**Complexity.** High - a mobile device (an entity with a path and a held body that follows it), door-opening as one of the hive, the aliens' carry choice, a panel on something that moves, a six-legged model.

**Why build it.** One of the most striking animated sights in the factory - insect-legged chairs carrying women through green-lit halls - and a superb emergent rescue: walking her out on the hive's own litter through the hive's own doors until the hive notices.

## 14. The Calling Carillon

**Alien name.** Vesirn-Ohm ('the bells that move them')

**Lens.** Husbandry and processing - herding by conditioned sound

**Purpose.** Move the herd without hands. The Hush Cradle's conditioning makes captives pliant; the Carillon turns pliancy into behaviour. A peal of hollow bone chimes in the deck's central well rings patterns the hushed have been taught - each pattern paired with its place while they lay in a cradle: 'to the troughs', 'to the chute', 'to the round', 'to the rinse', 'to your shelf', 'stillness'. The hushed walk themselves, dazed, to the called place when they are loose; the rest feel its pull and fight it.

**Inputs.** The Cantor's schedule (the shift clock and the rounds due) or an alarm ('stillness'); power 0.002; the herd's conditioning - med.hush and med.calls (the patterns a woman has learned: +0.02 an hour per pattern played to her cradle).

**Outputs.** Self-moving stock: a captive with hush >= 0.35 who knows the pattern and is loose (an open grille on a round, a pen, a hall) walks to the called place (a 'Called' walk like a crowned thrall's, slower and dazed); 'stillness' holds the hushed in place for 30 s; fewer Keeper-hours; hive.stats.calls.

**Hold.** Holds nobody; acts by sound within 40 blocks on its deck (muffled through decks).

**Body.** The called: a dazed walk (mobility x 0.8). Resisting the pull (below the threshold, or by will): nausea +0.05 and a headache (head pain 0.1) for a minute. Safety: a call never sends anyone where the path is unsafe; at most one call in 10 minutes; 'stillness' 30 s at most; no compulsion on anyone with hush under 0.35 - only the pull.

**Mind.** The deepest horror of husbandry: her feet go before she decides. Events call (she knows the pattern), pull (fear, shame), obey (she walks: despair, shame), resist (she grips the bars and digs in: ah['resist']; a strong will - willpower over 0.6, or anger - holds at the cost of the headache, and every call she holds against lowers her hush by 0.01: resisting unconditions her), stillness (frozen: fear). Coping spreads: humming over the chimes cuts the pull by 30 %, and the ward teaches it in whispers.

**Machine look.** A great peal of hollow bone tubes (12-16, the longest 6 blocks) hanging in a circular well from a ring of vertebrae, each tube banded with glyphs; a hammer-arm of black chitin with a knuckled striker that swings round the ring on a turning spindle like a clock hand; a score-drum of bone - a pinned cylinder like a music box's - that turns to play the patterns; the well lined with resonating ribs. Well 5x5, 8-10 high, with a balcony at its rim; anchor the spindle's base on the balcony.

**Animation.** The striker swings to each chime in turn, the struck tube swings and shivers visibly and its glyph band glows and fades over 2 s; the score-drum's pins click round; between calls the tubes sway in the well's draught. The herd: called captives stop, turn their heads to the sound, then walk with a slow, slightly stiff, unfocused gait to the place; resisters grip bars, shake their heads, hum with closed lips.

**Aliens.** The Cantor plays the schedule and rings 'stillness' at an alarm on its deck - so the hushed women a rescuer is leading freeze; Keepers rely on it: a Keeper that wants a hushed woman at the chute opens her grille and waits for the call rather than leading her; a Wright retunes a cracked chime.

**Player controls.** The Carillon console on the rim: (1) the score-drum - patterns as rows of pins with their names (learned by reading the drum), who is in hearing and how many would obey, the Cantor's next scheduled call; (2) Wedge the striker, two steps - lock the spindle, slide a wedge in: no calls (rounds stall; Keepers notice and lead by hand); (3) Muffle a chime with a wrap of membrane (every pattern using it turns unrecognisable); (4) Play a call - only 'stillness' (the hushed stand 30 s: it keeps the hive's call from drawing a rescued woman back) or 'gathering' (the hushed in hearing walk to the well's foot to be led out together); (5) Re-pin the drum - a puzzle: move pins so the hive's own next scheduled call becomes 'gathering'; (6) Read each captive's conditioning (hush, patterns learned).

**Events.** A cracked chime (the pattern sounds wrong, nobody moves; a Wright retunes it); a jammed spindle; power under 0.1: the striker stops; a ward humming over a call (the call fails; Keepers sent; the hummers marked for the cradle); an unscheduled call (the player's): alarm +0.1 and Sentinels to the well; a wedge found: +0.05.

**Synergy.** Turns the Hush Cradle's hush into behaviour (its hush also rises through the Gentling Chute and the Consoler); moves the herd to the Shelf Ward, the Gentling Chute, the Drover's Ring, the Lavage Colonnade, the Somnarium and the vine troughs; with the Lull Censer the hive's crowd control; tuned to the Choir Organ's key - while the organ sings, calls carry farther; the Lustral Kidneys strip hush and so weaken it (a trade-off the Cantor weighs).

**Sound.** Deep hollow bone chimes, woody, with a long shimmering tail; the striker's knock; the drum's ticking pins; the well's resonance as a rising choral hum under the peal; the shuffle of many feet answering; someone humming against it.

**Placement.** The central light-well of the Husbandry Deck between the Shelf Ward galleries, its sound reaching the wards and the Ring; a smaller carillon on the works deck for shift calls. Well 5x5, 10 high, with a rim balcony.

**Complexity.** Medium-high - a Called walk (from the crown's), a learned-pattern value, a hearing range, a schedule from the shift clock and rounds, a drum puzzle.

**Why build it.** The most chilling husbandry idea - the herd moving at bells - with emergent unconditioning through resistance, emergent coping (humming), a serious complication for rescues and, turned around, a tool for them.

## 15. The Lustral Kidneys

**Alien name.** Thaetesh-Esk ('the clearing')

**Lens.** Husbandry and processing - cleansing the stock's blood before use

**Purpose.** Clean the blood before it is used. Drugs and toxins spoil the hive's products: a sedated woman's plasma sets into cloudy gems, a drugged mind reads slowly under the Memory Loom's needles. The Kidneys run her blood through two great glass organs packed with feathery grey gill-fronds that drink sedatives, alcohol, toxins and the chemical part of the hush, and return every drop. What they pull out is not wasted: the dross is the hive's narcotic, recovered for the Lull Censer.

**Inputs.** A captive due for the Harvest Frame or the Memory Loom whose bead reads fogged (sedation effects > 0.3, toxin > 0.1, alcohol, or hush > 0.6); fresh fronds (one set per 4 sessions, grown by Wrights); power 0.02.

**Outputs.** A clear captive (for the frame: no sedation or toxin penalty on gem quality; for the Memory Loom: reading at full speed - a drugged mind reads at x (1 - 0.6 x sedation)); dross (dark crystals: 1 a session; 8 make a Censer canister); hive.stats.cleared.

**Hold.** Lying supine on a ribbed slab, arms a little out from the sides on armboards with soft cuffs at the wrists, two tendon lines in the inner forearms (one out, one back), a padded band across the shins; 1 slot.

**Body.** Priming (2 clock minutes: the lines; forearm pain 0.3 then 0.1). Circulation (about 2 game hours at 4 ml/s through the kidneys; 300 ml outside her at any moment, counted as blood loss while it runs - about 0.07). Per game hour: toxin -0.4, alcohol -0.08, the remaining time of sedation effects halved, hallucination cleared, med.hush -0.05, nausea +0.05, temp -0.3 C less 0.2 from the warm slab, thirst +0.03, calf cramps (shin pain 0.1). Return (1 minute: all 300 ml back). Safety: never more than 350 ml outside her; stops and returns at once at blood loss with the circuit over 0.15, consciousness under 0.4, hr over 140, systolic under 90, or a power failure (a gravity return reservoir); never within 2 game hours of a frame session; the lines seal as they come out. After: a clear head, a dry mouth, cold hands for an hour.

**Mind.** The paradox: the fog lifts inside the machine. Events lines (fear), clear (her thoughts sharpen - surprise, then dread as she understands where she is: 'I was dreaming, and now I'm not'), cold, return. Modes: wake_panic (sudden full awareness), endure, plead, count, defy; clarity brings plans - her will and her escape intention come back fresh, so a cleared woman is a likely runner and a lucid witness; the hive accepts the risk because it needs her clear.

**Machine look.** Two great glass kidneys, each the size of a crouching person, standing in a cradle of ribs behind the slab, filled with feathery grey gill-fronds that sway in the flow; dark blood running through coiled glass tubes into them and out brighter; beneath, a glass bulb where black crystals of dross settle like sand in an hourglass; the slab a long ribbed bone bed with heat-veins; tendon lines arching from the kidneys to her forearms. 3x3, 3 high; anchor the head of the slab.

**Animation.** Blood visibly circulating in the coils (dark in, brighter out); the fronds swaying and closing slowly as they drink (0.3 Hz); dross crystals growing in the bulb through the session; the kidneys' glass fogging and clearing. Held: lying, arms out on the boards, shivering in the cold of the circulation, head turning toward the kidneys, a sudden lift of the head as the fog clears, hands clenching at the cramps.

**Aliens.** Keepers route a fogged captive here before a frame session or a reading (the Cantor's rotation inserts the Kidneys when the bead says fogged and the destination is the frame or the Memory Loom); a Wright changes the fronds and carries the dross to the censers; a cleared woman is moved straight on the Keeper's tether and watched closely - the hive learns from its escapes.

**Player controls.** The Kidneys panel: (1) a circuit diagram - flow in ml/s, the volume outside her against the 350 ml cap, the fronds' saturation, the dross level, her drug panel (sedation, toxin, alcohol, hush) with clearing curves; (2) Return now - end the session, all her blood back over 60 s; (3) Warm the return coil (she is less cold); (4) Bypass the fronds - the blood circulates unfiltered: no clearing, so the Memory Loom will read her slowly (her town protected) and her gems stay cloudy; (5) release in three steps - Return now, Seal the lines, Open the cuffs; or Cut her free (the 300 ml in the circuit is left behind - the panel warns, as the frame's gland does); (6) Take the dross (dark crystals: a valuable alchemical ingredient); (7) Read what was in her blood (the hive's dosing of her: evidence).

**Events.** Saturated fronds (clearing stops: a Wright); a kinked line in a struggle (flow stops; the safety returns her blood); a pressure drop (the safety return); power under 0.1: the gravity return; a cleared woman bolts at the end; freed by the player: +0.35; a bypass found by a Wright: +0.05.

**Synergy.** Before the Harvest Frame (the gem quality formula gains toxin and sedation penalties only the Kidneys clear) and the Memory Loom (drugged minds read slowly); its dross refills the Lull Censer and the Gentling Chute's calm; it strips part of the Hush Cradle's hush - clear for the needles or pliant for the bells, a trade-off the Cantor weighs; the Replenishment Orchard after it for thirst and cold. (Not the fluids lens's Twin Couch, which cleans the Hollow's own blood.)

**Sound.** A soft steady two-beat pumping like a slow heart, blood gurgling through glass coils, the fronds' faint rustle under fluid, crystals ticking into the bulb, chattering teeth, a sharp breath as the fog clears.

**Placement.** The infirmary wing between the Throatway stations to the harvest deck and to the archive (the Memory Loom). 1-2 sets, 3x3 each.

**Complexity.** Medium - the frame's blood bookkeeping reused (the circuit like the gland), effects cleared, the dross resource, two downstream hooks.

**Why build it.** An elegant closed loop (sedate, clear, recover the sedative), a real emergent trade-off for the Cantor between pliant and clear stock, and lucid captives who become emergent runners and witnesses.

## 16. The Marionette Frame

**Alien name.** Orueveth-Kael ('the moving of the still')

**Lens.** Husbandry and processing - passive exercise and rehabilitation

**Purpose.** Exercise stock too weak to walk. After days in a cocoon, a cradle, an arbour splint or a ward, a woman's tone is too low (< 0.45) for the Drover's Ring; the hive moves her limbs for her - a frame with a crossbar above and sinew cords to soft cuffs at her wrists and ankles walks her through slow passive exercise until she can walk a round.

**Inputs.** Captives with tone < 0.45 (the census) or after a long splint; power 0.01.

**Outputs.** tone +0.1 an hour (to 0.7; beyond that only the Ring); faster stamina recovery afterwards; graduation to the Ring; hive.stats.flexed.

**Hold.** Standing upright, lightly supported (upright-suspended): a padded harness under the arms and across the back takes part of her weight, her feet flat on a slowly tilting footplate; soft cuffs at wrists and ankles on sinew cords from a bone crossbar above; 1 slot (a row of three frames is three devices).

**Body.** Per game hour: tone +0.1, energy -0.03, stamina -0.05, hr +10, cold_stress -0.15; soreness afterwards (upper-arm and shin pain 0.1-0.2 for 2 hours). The programme: marching in place (knee lift at most 30 degrees), arms raised forward to shoulder height and lowered, shoulder rolls, ankle circles - arms never apart beyond shoulder width, legs never apart beyond hip width, no twisting. Safety: stops at pain > 0.5, hr > 140 or energy < 0.2; if she holds a limb rigid for 3 s its cord slips and gives way (never forced against her); 45 minutes a session.

**Mind.** The puppet horror: her own limbs lifted on strings. Events lift, rep, slip (she held still and the cord gave way - a small victory), ache. Modes: count (reps under her breath), resist (ah['stiff']: rigid limbs, the cords slip - she can win, but she tires), endure, weep, whisper (to the next frame, 2 m away), slump, despair. Hope: she feels her strength come back ('I can feel my legs again') - and may keep it for running.

**Machine look.** A tall frame of black chitin and bone like a giant's hand held palm-down above her: a crossbar of fused finger-bones hanging four glistening sinew cords to soft cuffs; behind her a padded back-plate ribbed like a spine; under her feet a tilting footplate of scales; small bone pulleys and a drum of wound sinew at the top. 1x1, 3.5 high; anchor the frame's foot.

**Animation.** The crossbar's fingers lift and lower in slow alternating rhythms (0.4 Hz), cords tightening and slackening, the footplate tilting with the march, the drum winding and unwinding. Held: arms rising forward to shoulder height and lowering, knees lifting in turn, shoulders rolling, head bowed or turned to the next frame; a resisting woman's limbs locked, then the cord's small jerk and slack.

**Aliens.** Keepers bring dim beads (tone < 0.45) after a long cocoon, cradle or splint; a Wright re-strings a frayed cord; the Cantor's order of things is tone first, then the Ring, then work - a hive heavy on cocoons needs more frames, and the herd's tone decides it.

**Player controls.** The Marionette panel: (1) the rep counter, tone, hr, pain; the programme as a sequence of moves with a cursor; (2) Gentle - smaller ranges and a slower pace; (3) Slack the cords (she stands supported and rests); (4) release in two steps - slack the cords, open the four cuffs one by one; (5) Cut the drum's sinew (the frame cannot move until a Wright re-strings it); (6) Take a spool of sinew cord (a strong rope); (7) Read her tone history.

**Events.** A frayed or snapped cord (a Wright); a faint (cords slacken, the harness holds her, a Litter to the Arbour or the cradle); power under 0.1: cords slacken; resistance slips; freed by the player: +0.35.

**Synergy.** Between the Lithic Cocoon, Hush Cradle and Mending Arbour and the Drover's Ring; raises the Lumen Dynamo's and Labour Loom's output through tone; reads the Tally Spindle.

**Sound.** Sinew creaking under tension, a soft ratchet as the drum winds, the footplate's scaly shuffle, her breathing and counting, a sharp twang when a cord slips.

**Placement.** The rehabilitation bay of the infirmary wing beside the Drover's Ring paddock: rows of three along a wall, 3x2 a row with the aisle, 4 high.

**Complexity.** Low-medium - a one-slot kind with a programme of neutral pose keyframes, the tone value.

**Why build it.** A strong visual and emotional beat - a body moved like a puppet - that completes the tone economy cheaply and gives the weak a path back to walking, and to running.

## 17. The Consoler

**Alien name.** Nyrehhl-Nai ('the soft one')

**Lens.** Husbandry and processing - calming the frantic without drugs

**Purpose.** Calm the frantic without sedation. The hive measured that fear spoils its products - finer gems from calm donors, steady chords from calm voices, fewer escapes - and that a frightened woman calms beside someone who holds her hand and hums. It grew the someone: a faceless effigy of pale resin and membrane, warm to the touch, that sits beside a frantic captive, rests its hand over hers and hums in a voice the Echo Cistern kept - when the hive has it, the voice of her own kin.

**Inputs.** A frantic captive (fear > 0.7 for a game hour, or newly taken and panicking, or a frantic temper from the Grading Carousel) or one bound for the Choir Organ; a kept voice from the hive's lure profiles (her kin's if the Echo Cistern holds it, else any kept voice); power 0.003 (warmth, the hum).

**Outputs.** Calm stock: fear -0.15 an hour (to 0.2), stress -0.1, anxiety -0.1, hr easing toward 75, sleep easier; med.hush +0.02 an hour (comfort conditions too); calmer donors (the frame's proposed fear penalty on gem quality gone), voices that do not break the chord, fewer escapes; hive.stats.consoled.

**Hold.** Seated on a bone bench beside the effigy; a soft cuff at her left wrist on the bench's arm, the effigy's hand resting over her hand; otherwise free to move on the bench; 1 slot.

**Body.** Per game hour: fear -0.15 (floor 0.2), stress -0.1, hr down 10 toward 75, cold_stress -0.2 (the effigy is warm, 37 C), energy +0.02; she dozes if energy < 0.4. Nothing is done to her body. Safety: the cuff is soft; if she pulls her hand away the effigy's lifts and returns, gently, after 10 s - it never grips.

**Mind.** The cruellest kindness: she knows it is not real, and the voice is her sister's. Events touch (surprise, disgust or comfort by her temper), voice (her kin's voice humming: grief, longing, guilt - 'that's Mira's voice... what have they done with Mira?': a strong memory and a goal, find her), hum, doze. Modes: refuse (ah['refuse']: pulling her hand away again and again), rage (striking it: it does not react - the indifference), listen (despite herself), weep, lean (worn out, her head bows against its shoulder: the horror of being calmed), talk (it answers only with the hum and a name), despair, doze. The herd warns itself in whispers: 'don't let it hold you - it makes you quiet'.

**Machine look.** A seated figure of pale cloudy resin, slender and smooth, with a featureless oval face (a faint brow and nothing else), its translucent skin lit from within by a slow warm amber light that moves like blood; long jointed fingers with too many knuckles; a throat of fine bone reeds where the hum comes from; it sits on a bench of fused bone grown out of the wall, ribs curling round both of them like an armchair; tendon cables from its back into the wall. Bench 2x1, 2 high; anchor the bench.

**Animation.** The effigy breathes (a slow rise and fall at 0.2 Hz), its inner light pulsing with the hum (under 1 Hz), its faceless head turning slowly toward her, its hand lifting and settling over hers with exaggerated slowness, the throat reeds trembling as it hums; refused, the hand lifts away and returns after 10 s, patient. Held: rigid at first, pulling her hand away, staring at the blank face, then sagging, head bowing, at last leaning on it when her fear is low - or turned away weeping; dozing.

**Aliens.** Keepers place the frantic here when the cradles are full or she is bound for the organ (cradle or Consoler: by room and destination, not script); a Wright loads a voice - when the Tally Spindle links her to kin whose voice the Echo Cistern kept, the Wright tunes the Consoler to it (targeting emerges from what the hive knows); the Cantor uses it before organ sessions.

**Player controls.** The Consoler panel: (1) her fear and stress curves, the voice in use ('the voice of Mira, her sister, kept by the Echo Cistern' - a lead: Mira is in this hive, the Tally shows where), her hush rising; (2) Silence the hum; (3) Change to a plain hum (no kin's voice: less grief); (4) Speak through it - type a short message (up to 60 characters) that the effigy says in a plain voice that is no one's: she hears it as words (hope if it promises help; an instruction such as 'when the door opens, go left' becomes an intention she may act on when freed); (5) Lift its hand from hers; (6) Release her (open the soft cuff, 1 s); (7) Take the voice-reed (an item that plays the kept voice once: carried to her family in town it is proof of where she went - the town knows, its alert rises).

**Events.** A corrupt voice (the hum comes out broken and wrong: fear spikes - the uncanny); a captive cracks the effigy in rage (a Wright repairs it); power under 0.1: the effigy goes cold and still, its light dying - a dreadful moment for a woman who had calmed beside it; a captive who keeps leaning (hush rising) is graduated to the organ; freed by the player: +0.35.

**Synergy.** Uses the Echo Cistern's kept voices (and so the Memory Loom's kin profiles); feeds the Choir Organ (calm voices), the Harvest Frame (fear-free plasma), the Calling Carillon (hush); the single-woman counterpart of the Lull Censer (vapour) and the mind lens's Murmur Conduit (a live voice piped to halls), and the gentler alternative to the Hush Cradle; after the Grading Carousel for a frantic temper; the Tally Spindle links kin.

**Sound.** A soft close hum in a woman's voice, slightly wrong in pitch, like an old tune half-remembered; the effigy's slow resin creak of breath; a faint warm crackle; sobs, or breathing slowing; when the voice is her kin's, the name, murmured.

**Placement.** Alcoves (2x2) off the intake lane after the Carousel hub and beside the Choir Organ's hall; 2-4 a hive.

**Complexity.** Medium - a one-slot kind, a voice drawn from the existing lure profiles, a message from the panel into the captive mind (an event with a simple parsed intent), an effigy model.

**Why build it.** Psychologically the most haunting device in the set, woven into existing systems (Echo Cistern, Memory Loom, Choir Organ), and a beautiful player tool - speaking hope through the enemy's own machine.

## Notes: cross-lens synergies, shared state, the layout these imply

CROSS-LENS SYNERGIES (read against the fluids and mind files already in this folder). (1) Harvest and fluids: the Grading Carousel reads the Assay Pillar's blood ledger and adds body, voice, nerve, mind and temper grades, then physically sorts; the Lustral Kidneys clear drugs before a draw (proposal: the frame's gem quality q gains -0.5 x toxin, -0.3 x sedation and -0.2 x fear terms, which makes calm, clean stock worth the hive's husbandry); the Replenishment Orchard feeds and warms donors beside the Concordance's transfusions; the Mending Arbour mends the Lithic Cocoon's fractures with the cocoon's own geode dust; the Orchard uses the Brine Sudarium's Hive Salt (or a cocoon by-product); the Gentling Chute's inoculant is the Titre Press's antibodies; ward fever and the Fever Thorn share the per-kind held-temperature band the hive needs. (2) Labour and power: the Somnarium's shift clock rests workers and feeds the Cantor's staffing; tone (Drover's Ring, Marionette Frame) scales the dynamo's spin, the loom's part rate and stumbles; Throatway pressure is bought with power. (3) Mind and voice: the Consoler uses the Echo Cistern's kept voices; the Kidneys speed the Memory Loom and strip part of the hush; the Carillon gives the cradle's hush a behavioural use; the Somnarium's sleepers are the natural feed for the Oneiric Weir and the Night-Tide Siphon; the Censer, the Murmur Conduit and the Consoler are three calming tools (vapour, voice, touch) in tension with the Dread Alembic, which wants fear - the Cantor must choose who is calmed. (4) Security and logistics: the Tally Spindle is the hive's live census (the missing alarm, Sentinel searches) beside the Witness Pillars and the Sieve of Intent; the Throatways and Bone Litters carry stock and goods to the vaults; the Litter's visor serves the same end as the Lethe Sluice; the Shelf Ward fails open at power loss (a reason for the hive to guard its power); the Censer and the Carillon's 'stillness' are crowd control in an alarm. Names changed to avoid collisions: Mending Arbour (not Trellis - fluids has the Graft Trellis), Drover's Ring (not Gyre - mind has the Vestibule Gyre), Lustral Kidneys (not Siphon/Sluice), Spine Lung (not Bellows), Grading Carousel (the Assay Pillar keeps 'assay'), census (not ledger).

SHARED STATE these concepts assume (small, reusable by other lenses): med.grade; med.tally + hive.census + hive.herd; med.tone (falls 0.1 a day in still devices and wards); med.fever + per-ward miasma (ward fever); per-ward disquiet; med.dose; med.calls (patterns learned in cradles); hive.shift (the shift clock read by the Cantor's staffing); hive.pressure. Resources: salt, vine broth, resin spirit, dross (Kidneys -> Censer and Chute), hush resin (cradle -> Censer and Chute), callus-resin (geode dust), fever sponges or antibodies (inoculant), kept voices. Fixtures (Censer, Carillon, Spindle) need a small constant idle draw - today a kind's draw only counts per occupant. Power: a medium Fold adds roughly 0.3-0.5 of draw, so the dynamo must turn more or lumen burns - low power then shortens shifts, skips rounds and threatens fail-open grilles: emergent pressure on the hive.

THE HIVE LEARNS BY CONSEQUENCE - one small helper worth building: a per-hive incident memory that moves bounded parameters (observation turns on after 3 fevers in 2 days; cocoons eased after 2 fractures in a day; a Sentinel posted where an escape happened; shorter shifts on low power; hummers and sit-downs sent to the cradle). The herd learns too, through whisper networks: balking at the Carousel, humming over the bells, sleeves over mouths, tap codes. Both sides adapting is what will make it read as sentient.

LAYOUT these concepts imply - a Husbandry Deck ('the Fold') below the works (for example floor at y -30 with 5-10 high halls; hive_gen's Y_MIN must go deeper), hub-and-spoke so it navigates organically: (a) the Spine - a 3x3 shaft carrying the Throatway tubes, with a walkable spiral ramp beside it for Keepers and the player, from the surface (by the Maw and the pad) through the works deck to the Fold and any deeper decks; (b) the intake lane from the Spine landing: Lavage Colonnade (16x5) -> quarantine airlock and Ampoules -> the Grading Carousel hub (round, radius 7) with the Tally count-room on its north side and a Consoler alcove beside it; (c) six 3-wide out-corridors (litter-wide) from the hub: north to the Spine; east to the infirmary wing (Mending Row, Lustral Kidneys, Orchards, Marionette bay, Consoler alcoves, a litter bay); south to the Shelf Wards (two vaulted galleries, the dosing hall and Gentling Chute at their heads, a Censer over each, the Carillon's light-well between them); west to the Drover's Ring under its 2x2 light-shaft (rising through every deck to a grated mouth in the courtyard - a landmark seen from the surface and through windows on the works deck) with the Somnarium beside it; (d) a Throatway station at the hub and at each wing's head, litter bays by the infirmary and the hub; (e) a perimeter Keepers' lane and catwalks over the wards and the paddock for Sentinels and the player. Daily flows - Carillon calls, dosing rounds, Ring rounds, shift changes, lavage lines, litters and capsules - keep the halls visibly busy. Every hall reachable from the hub through the hive's seal-doors, two clear blocks over floors and three over steps as hive_gen already enforces. Sizes: small - one 16-long Shelf gallery, one Orchard, 2 arbours, 4 ampoules, 1 Kidneys, 1 Ring, 1 Somnarium row, 1 Marionette row, the Carousel, Spindle, Chute, Censer, a small Carillon, 2 litters, 4 stations; large - two 30-long galleries, 2 Orchards, 4 arbours, 8 ampoules, 2 Kidneys, 3 Somnarium rows, 6 litters, 8-10 stations.

BUILD ORDER (value against cost): first the one-slot kinds that plug into the existing rotation - Mending Arbour, Consoler, Marionette Frame, Lustral Kidneys, Replenishment Orchard; then the herd values and fixtures - Tally Spindle (census), tone (Drover's Ring), Shelf Ward with disquiet and the Censer, the Gentling Chute; then ward fever (Ampoules, Lavage) and the shift clock (Somnarium); last the movers - Grading Carousel, Calling Carillon (the Called walk), Bone Litter, Throatways - which need moving holds and route choice.

BOUNDARIES kept: nobody undresses (the Lavage soaks and dries clothing on them; the Somnarium never uses the Sleep action's nightwear); no device touches the chest, pelvis or buttocks (the Arbour supports the back for rib breaks; the Chute's ribs hold shoulders, upper arms and shins); poses are standing, seated, reclined, lying, upright-suspended, curled or walking, and the Marionette's ranges keep limbs within shoulder and hip width; adults only (the Litter checks target_ok; every device inherits the framework's checks); every effect has a stop and recovers; every player control inspects, reduces harm, sabotages, releases, rescues or takes outputs - valves turn only toward less harm, the inoculant cannot be swapped out, and the player never starts a setting, a session, a dose or a trip; lights swell at 2 Hz or slower; no egg, brood or comb imagery (capsules are ribbed resin lozenges, wards are catacomb shelves).
