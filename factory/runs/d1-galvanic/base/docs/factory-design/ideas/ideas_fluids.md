# The Hollow factory - device ideas: FLUIDS AND TISSUES lens

One of five designers' lenses for the expanded underground factory (docs/hollow.md). Every concept below holds an
adult captive (target_ok) in a neutral pose, takes only what the body renews, stops before lasting harm and gives the
player controls that only inspect, reduce harm, release, sabotage the machine or take its output.

Rates are per game hour (50 clock seconds) unless a line says otherwise.

## Index

1. The Haem Orrery (kind: orrery) - Morauveth-Ulm - 'the turning red'
2. The Clot Spinneret (kind: spinneret) - Thyssa-Kael - 'the binding thread'
3. The Fever Thorn (kind: thorn) - Iraeth-Nai - 'the kindling tree'
4. The Titre Press (kind: press) - Zhouvex-Esk - 'the drinking sponge'
5. The Brine Sudarium (kind: sudarium) - Esheirn-Oss - 'the salt kiln'
6. The Lachrymatory (kind: lachrymatory) - Nyrahl-Ithe - 'the grief well'
7. The Lymph Bellows (kind: bellows) - Uloura-Seth - 'the breathing sleeves'
8. The Graft Trellis (kind: trellis) - Kaeivrek-Rau - 'the skin orchard'
9. The Exhalarium (kind: exhalarium) - Vouhssa-Iru - 'the breathing garden'
10. The Spinal Lyre (kind: lyre) - Ithehtesh-Varr - 'the clear-well'
11. The Keratin Comb (kind: comb) - Azyl-Tesh - 'the patient comb'
12. The Marrow Bloom (kind: bloom) - Oruiranx-Arath - 'the root of the hive'
13. The Concordance (kind: concordance) - Skaenn-Venn - 'the balancing heart'
14. The Assay Pillar (kind: assay) - Arehsk-Ohm - 'the knowing stone'
15. The Twin Couch (kind: twin) - Zheiul-Nai - 'the shared cleansing'
16. The Unction Shroud (kind: shroud) - Ssovarn-Ithe - 'the oil shroud'

---

## 1. The Haem Orrery (kind: orrery)

*Morauveth-Ulm - 'the turning red'*

**Lens.** Fluids and tissues: red cells (double red-cell apheresis).

**Purpose.** The hive's machines are half flesh - glands, membranes, tendrils and pipes grown over bone - and flesh needs oxygen carried by red cells the Hollow cannot make. The Orrery takes packed red cells from a woman (her plasma and a saline wash go back into her) and the hive's veins carry them through every living device: perfusion. A perfused hive's flesh devices work up to 15% faster; a starved one slows to 80% and its flesh begins to fail.

**Inputs.** Power 0.03 while it spins. Saline (brine from the Brine Sudarium, water from the Exhalarium). A donor chosen from the Assay ledger: red-cell deficit (new med.haem) under 0.1, blood loss under 0.1, plasma deficit under 0.3, marrow not mobilised.

**Outputs.** Packed red cells 58 ml a game hour, at most 290 ml a session (about 5 h). Every 100 ml is 1 unit of the new hive stock haem (cap 40); perfusion spends 1 unit per 4 occupied flesh devices a game day (st.perf 0.8..1.15 multiplies their rates). The overflow fills Haem Canisters (item: 400 ml packed cells, chilled in the Rime Vault) for the Concordance - or for the player, who can transfuse a bleeding person with one (+350 ml blood over a minute, only into someone whose blood loss is over 0.08).

**Hold.** Reclined at 35 degrees on a bone couch at the hub under the rings; forearms along ribbed armrests, resin bands at the wrists and shins; one line in each inner elbow through the sleeve (draw left, return right). 1 slot. New pose 'recline' (the Memory Loom's seated-reclined pose tilted further).

**Body.** Red-cell mass falls 0.036 a game hour (med.haem rises; session cap 0.18, hard stop 0.25 - about Hb 10 g/dL). Volume is returned, so blood loss rises only by the bowl's 250 ml while it spins (rinsed back at the end, on halt, at a power failure or a transfer, like the frame's gland). Anaemia scales with haem/0.25: heart-rate target +25, stamina recovery x(1 - haem), energy -0.012/h, warmth -0.3 (cold_stress, shivers), pallor (hold.pal for the browser); citrate tingle at the lips; the cold saline -0.2 C for a few minutes. Stops: haem 0.25, blood loss 0.12, consciousness under 0.6, heart rate over 130 (so her struggle, which raises it, pauses the draw). Recovery: haem -0.04 a game day outside, -0.12 in a Hush Cradle.

**Mind.** Her blood circling her head in glass; the red band separating outward from the gold; her hands whitening; the pounding heart and breathlessness when she strains; the cold. Events: spin_up, tingle, pale, breathless, cold, canister. Modes: watch_ring (eyes following the outer band), count (revolutions), struggle (raises her pulse - the draw pauses at 130, so fighting works a little and she can learn it), plead, despair, doze (anaemic drowsiness). The hub is open to the Concordance ring and the frames: she can call to the women there and see who is drained.

**Machine look.** 6x6 blocks, 5 high (the rings at 2.6 m, clear of walkers). Three concentric closed loops of dark green glass tube (radii 1.2/1.8/2.4 m) on spokes of pale ribbed bone from a black chitin spindle above the couch; in the glass her blood separates - a red outer band, a straw-gold inner one; lumen lines along the spokes; on the spindle the Bowl, a swollen ribbed bulb of packed cells; beneath the couch a ring of chitin petals cradling frosted canisters; veins from the petals into the floor grate. st {spin, sep 0..1, bowl 0..1, cans 0..6, perf}.

**Animation.** Rings counter-rotate at different speeds (0.5-2 rad/s); the bands smear then separate as the speed rises, red migrating outward; the Bowl throbs at her heart rate (hold.hr); spokes flex; the couch tilts from 10 to 35 degrees as a session starts; petals open, take a canister, close, and one drops into the chute. Her: breathing quickening with her pulse, eyes tracking the outer band, fingers twitching in the bands, a shiver, pallor rising over the session, the head lolling at the end.

**Aliens.** The Cantor weighs the Orrery against the Harvest Frame for the same women - perfusion when the haem stock is low and flesh devices many, gems and lumen when power is low - and orders donors from the ledger; Keepers bring them. A Wright rebalances the rings after a wobble (6 s) and tends the spindle; Drones carry canisters to the Rime Vault. A Keeper spends a canister on stock that is bleeding (a fall, a fight, a cracked ring).

**Player controls.** Panel: Hb gauge (13.5 down to 10, red under 10.5), haem deficit bar, pulse and pressure, bowl volume (ml of her blood outside her body), a three-needle rpm dial, session timer, saline reserve, canister rack. Ring governor (turns down only; under 30% separation stops and the draw pauses). Return sequence, interlocked step by step: clamp the draw line, open the return valve (the bowl drains back into her, about 20 s on a gauge), withdraw the lines (enabled under 10 ml), unlock the bands - Free stays greyed until then ('Her blood is still in the bowl'). Sabotage: shift the counterweight (allowed only with the bowl empty): the rings wobble and brake with a shriek and the Orrery is dead until a Wright rebalances it; a noise, and +0.06 alarm when a unit hears it. Take: unlatch canisters (each lowers the hive's haem stock).

**Events.** A ring cracks (0.5% a game day, ten times likelier at perfusion under 0.9 or after a wobble): a red mist, that ring's blood lost (at most 120 ml, counted against her stop), a Wright called. Power loss: the spindle coasts and the return valve opens by gravity before the bands let go - she loses nothing. Strain: a pulse over 130 pauses it. Released at haem over 0.2 she may faint when she stands. A halted Orrery: alarm +0.03. Unperfused for a game day, a random flesh device may fail (broken) until a Wright mends it with clot-silk.

**Synergy.** Perfuses every flesh device (the Harvest Frame's gland, the Lithic Cocoon's tendrils, the Hush Cradle's membranes, the Choir Organ's pipes, the Nutrient Vine). Competes with the Harvest Frame for donors (plasma) and with the Marrow Bloom (marrow). Canisters feed the Concordance. Saline from the Brine Sudarium and the Exhalarium. Donors from the Assay Pillar; recovery in the Hush Cradle; broken flesh mended with Clot Spinneret silk.

**Sound.** Three detuned glass tones rising with the rings like a glass harmonica; the Bowl's wet throb at her pulse; petal clicks; a falling whine when the governor is cut; a shriek and clatter at a wobble; the hiss of a canister chilling.

**Placement.** The Sanguine Deck (the blood hall), at the head of the belt line beside the frames and the Concordance; 6x6, 5 high; 2-4 in a row under a catwalk.

**Complexity.** Medium-high: a new med field with recovery and physiology hooks (pulse, stamina, warmth, pallor), the frame's circuit-volume logic reused, a canister item, a hive-wide perfusion multiplier; the browser's three rotating rings with a separating band shader.

**Why build it.** Every glowing vein in the walls now carries women's blood: the factory literally runs on it. A second blood product competing with the Frame for the same bodies makes the Cantor's allocation emergent, and the canisters are a rescue tool the player steals from the hive itself.

---

## 2. The Clot Spinneret (kind: spinneret)

*Thyssa-Kael - 'the binding thread'*

**Lens.** Fluids and tissues: platelets and fibrin (platelet apheresis spun into thread).

**Purpose.** The hive's flesh tears - power surges, cracked rings, the player's sabotage and broken walls, worn joints. Wrights mend it with a living suture: platelet-rich plasma activated by a thrombin gland and spun into fibrin thread that contracts as it sets - clot-silk. Without silk a Wright's repair is a slow scab and the mended device runs at 60%.

**Inputs.** Power 0.02. A donor with platelet deficit (new med.plt) under 0.1 and plasma deficit under 0.35. The thrombin gland, which drinks 1 unit of ichor (Lymph Bellows) per 3 bobbins and is regrown with bloom (Marrow Bloom) when it dies.

**Outputs.** Platelet-rich plasma about 120 ml a game hour; a bobbin of clot-silk every 1.5 game hours (item clot_silk, a material; hive stock silk). Repairs cost 1-3 silk: a broken device, a cracked Orrery ring, a jammed axle freed in half the time, a broken flesh or resin hive block regrown. A bobbin in the player's hands binds a bleeding wound at once (stop_bleeding 0.9, dressed).

**Hold.** Upright inside the spinneret's tall frame, back against a curved resin board, arms held low and out at about 30 degrees on two horizontal bone spars (the Sorting Maw's 'arms a little out'), wrists banded to the spars, a band at the shins; the lines from her inner elbows run along the spars to the spindles at their ends. 1 slot; one row faces another across an aisle. Pose: a frame/maw variant.

**Body.** Platelets fall (med.plt +0.08/h, session cap 0.3, stop 0.4); plasma deficit +0.05/h (it shares med.plasma with the Harvest Frame); thirst +0.03/h; citrate tingle, cold fingers; 200 ml in the circuit, rinsed back on any stop. With med.plt over 0.2 blunt hits on her bleed 50% more and a small nosebleed may come (0.5%/h, 30 s at 0.03 ml/s, the existing hollow_bleed) - bounded. Stops: plt 0.4, any open bleed over 0.05 ml/s, blood loss 0.1, consciousness under 0.7. Recovery: plt -0.15 a game day outside, x3 in a cradle.

**Mind.** Watching thread come out of her - a pink-gold strand climbing from the trough and winding onto a bobbin: 'they're spinning me into string'. Tingles, fear of bleeding (a nosebleed forces panic), counting bobbins. The spindles' whirr covers low voices, so women across the aisle can whisper (the aliens' hearing misses whispers under the mill's noise) - a place where escape plans are made and passed on. Modes: watch_thread, count, whisper, struggle (tugs the spars: the thread slackens and the pump pauses), plead, despair. Events: tingle, bobbin, snap, nosebleed.

**Machine look.** 3 wide, 2 deep, 4 high: a tall frame of bone like a spinning wheel's mother-of-all; two great black chitin spindles with orbiting flyer arms at the spar ends; above her head the thrombin gland, a small amber fleshy bulb dripping dark activator into the thread's path; glass troughs along the spars where pink plasma gels; the thread translucent pink-gold and wet; a rib rack of full bobbins behind her. Six facing six under a low arch of ribs reads as a mill. st {spin, gland 0..1, bob 0..6, taut}.

**Animation.** Spindles whirl at 6-8 rad/s with their flyers orbiting; the thread stretches from trough to bobbin and visibly contracts taut as it sets; the gland pulses and drips; fine bone fingers on the spars twist the strand; a full bobbin lifts off on a hook and rolls into the rack. Her: hands opening and closing in the pump reflex, a fine tremor, head following the spindles, arms flexing the spars when she struggles, lips moving in whispers.

**Aliens.** Wrights are its users: a Wright with a repair queued and no silk raises the Cantor's demand for donors, or takes a bobbin from the rack itself; Keepers bring donors from the ledger; Drones carry bobbins to the Wrights' rack by the gullet; a Wright re-threads a snapped strand and regrows a dead gland with bloom.

**Player controls.** Panel: platelet gauge (250 down to 150), plasma deficit, citrate level, thread tension, bobbin count, gland drip rate, a bleed-watch lamp. Draw clamp; spindle brake (the strand in progress gels into a lump, wasted); Rinse and return (clamp, then rinse the circuit back into her); withdraw the lines (after the rinse); release the spars - free. Gland seal puzzle: three bone toggles turned in the order the gland's glyph pulses show - right, the gland seals and no silk is spun until a Wright regrows it; wrong, it squirts activator and gels the trough (nothing to her). Take: the bobbins.

**Events.** Thread snaps (common, harmless); the gland runs dry (no ichor: the Spinneret idles and every repair in the hive slows); a nosebleed stop (a Keeper takes her to a cradle); power loss: the spindles coast, the pump's last stroke rinses the circuit back, then the bands release; a sealed gland found by a Wright: alarm +0.04 and the hive knows the Spinneret was tampered with.

**Synergy.** Repairs for every device, old and new, and for hive blocks the player breaks; the Orrery's cracked rings; the Lumen Dynamo unjammed in half the time; shares med.plasma with the Harvest Frame; ichor from the Lymph Bellows; bloom from the Marrow Bloom to regrow its gland; donors from the Assay Pillar; the Concordance tops donors up.

**Sound.** A fast dry whirr of spindles and the creak of flyers; a wet stretching; the tick-tick of the gland's drip; a soft twang as a strand sets taut; the thump of a full bobbin; under it all, whispers.

**Placement.** The Mill Gallery on the Sanguine Deck: two facing rows of 4-6 under a low ribbed arch; 3x2 each, 4 high.

**Complexity.** Medium: the frame's draw model at another rate, med.plt and a bleed multiplier in Body.hit, the silk stock and repair costs in the Wright's jobs, the gland puzzle; browser spindles, flyers and a thread line.

**Why build it.** A repair economy gives damage and sabotage lasting weight - no silk, scabbed slow machines - so the player's attacks change which women the hive needs most; and the whispering mill is an emergent place for captives to plot.

---

## 3. The Fever Thorn (kind: thorn)

*Iraeth-Nai - 'the kindling tree'*

**Lens.** Fluids and tissues: the immune response (immunisation and fever) - stage one of the ward line.

**Purpose.** The Hollow are sterile and have no immunity; every Seeker, Reaper and Mask that walks the surface carries its sicknesses home, and the Masks' grown faces rot. The hive borrows human immunity: the Thorn pricks killed surface germs (ground from the town-dust its units carry home) into a woman's upper arms, and over the following days her body raises the antibodies the Titre Press takes. Its second product is fever heat, drawn off through its root-veins to warm the cultures of the Warm Gallery.

**Inputs.** Antigen (new hive stock: +1 per game day a unit spent at a town's edge or in it, +0.2 per new captive through the Assay). Power 0.01. A captive with titre under 0.4, immune over 0.6, no fever, no reaction flag.

**Outputs.** No vial: a primed woman (new med.titre rises after the dose - a first dose peaks at 0.5 on game day 5, a booster at 0.9 on day 3, falling 0.05 a day after the peak) and a schedule for the Cantor. Fever heat 60-120 W per febrile woman into the gallery's warm stock (each Graft Trellis and Marrow Bloom nearby grows up to 25% faster).

**Hold.** Reclined in a chair grown from a black trunk, the tree's thorned branches arching over her as a canopy; arms on root ridges, resin bands at the wrists and shins. The dose takes a minute; she stays under the canopy through the fever (12-24 game hours) while its leaves regulate her heat. 1 slot a tree; a grove of 4-8. Pose: recline.

**Body.** Two thorn pricks in each upper arm through the sleeve (upper-arm pain 0.2 for a minute, soreness 0.08 for a game day). Fever: her core rises to 38.2-38.8 C over 4 game hours, holds 8-16, falls (needs a per-kind temperature band - the halls clamp 35.9-37.7 today); chills and shivering on the rise; aches (part pains 0.1-0.15), energy -0.03/h, hunger +0.01/h, thirst +0.03/h (a leaf drips water within reach of her lips); fever dreams past 38.5 (hallucination 0.1-0.2). Safety: a ceiling of 39.0 C (the leaves fan cold mist; at 39.3 the gall gives an antipyretic sap); one dose per 3 game days, 4 per cycle; an allergic reaction (1.5% a dose: wheals on the arms, a tight throat) is met within seconds by the adrenal gall (adrenaline +0.6) and flags her - no more doses; it passes in a game hour. Recovery: the fever breaks by itself.

**Mind.** 'They put something in me.' Dread, then the heat: shivers, aches, thirst, a restless head; fever dreams in which she talks to someone from home (her memories as lines). The grove murmurs - women under neighbouring canopies talk across the trunks. The fever breaking is a relief she can hope for. Resistance: tearing at the bands (the tree holds), refusing the leaf's water (thirst rises; at 0.8 a Keeper brings gel). Modes: shiver, endure, drift, fever_dream, plead, despair. Events: prick, chills, fever_dream, reaction, fever_break.

**Machine look.** 3x3, 4 high per tree: a trunk of black chitin twisted like a spine, root-veins sprawling into the floor under the grate and glowing faint ember-orange with carried heat; arching branches of bone ending in long glass thorns with amber tips; leaves of translucent grey membrane that open and fan; galls swelling on the trunk (antipyretic, adrenal). The grove stands in a warm, dim hall, its floor veined orange toward the Trellises. st {temp, fan 0..1, thorns 0..1 (antigen), heat W}.

**Animation.** Branches lower like a slow claw (10 s), the thorns tap the upper arms and rise; leaves ripple and fan faster as her temperature passes 38; the root-veins pulse ember-orange with her fever; galls swell and empty. Her: a fine tremor on the rise, a sweat sheen, the head turning restlessly, lips murmuring in fever dreams, then sleep.

**Aliens.** Seekers, Reapers and Masks coming home with town-dust stop at the grove when the hive's antigen is low; the Cantor schedules doses, boosters 3 days later and the Press on the peak day, reading the titre curve in the ledger; Keepers bring healthy captives; a Wright refills the thorns. With no antigen the Cantor sends a Seeker toward a town - a mission born of the factory's need.

**Player controls.** Panel: a 36-40 C dial with a red band, the predicted titre curve and peak day, an immune gauge, dose count, antigen per thorn, a reaction lamp, the heat drawn to the gallery (W). Canopy fan (up only: it cools her); Gall of ease (the antipyretic sap: -1 C, slows the titre a little); Bind the thorns - release the branch latch, slide the bone pin, set the lock glyph - no more doses until a Wright unbinds them; Drain the thorns (sabotage: antigen to the floor, alarm +0.03 when a unit finds it); Unbind her (2 s; over 38.5 the panel warns 'she'll be weak - carry her'). Take: gall sap (an antipyretic for anyone).

**Events.** A reaction (adrenal sap, flag); fever past 39.3 (safety); the fever breaking; antigen exhausted (the grove idles, a Seeker goes out); power loss: the fans stop, the leaves open passively and hold her under 39, the bands release at 0.05; an escapee from the grove is weak and slow - easier to recapture.

**Synergy.** Feeds the Titre Press; warms the Graft Trellis and the Marrow Bloom; ties Seekers', Reapers' and Masks' missions to the factory (town-dust); the Assay Pillar tracks titre; the Hush Cradle for recovery; antigen also comes from new captives through the Sorting Maw and the Assay.

**Sound.** Branches creaking like wet wood; a soft 'tik' of a thorn; membrane leaves rustling like paper; an ember crackle in the root-veins; fever murmurs.

**Placement.** The Warm Gallery (a deck below the blood hall), a grove of 4-8 trees whose root-veins run under the grate to the Trellises and the Bloom beds; 3x3 each.

**Complexity.** Medium: a per-kind temperature band and a fever curve, med.titre over days, an antigen stock fed by missions, a heat stock; browser branches, fanning leaves, glowing roots.

**Why build it.** A multi-day pipeline - dose, fever, peak, harvest - that only the hive's knowledge can run well, linking the surface (germs from the towns) to the factory floor and the factory's heat to its cultures: a War-of-the-Worlds inversion where the aliens borrow the immunity that would kill them.

---

## 4. The Titre Press (kind: press)

*Zhouvex-Esk - 'the drinking sponge'*

**Lens.** Fluids and tissues: antibodies (immunoadsorption) - stage two of the ward line.

**Purpose.** Harvests what the Fever Thorn raised: her plasma runs through a column of living alien sponge that binds her antibodies and lets the rest go back into her. Eluted with a Wright's bile, the antibodies are ward - a Seeker, Reaper, Pilot or Mask dosed before a mission does not sicken on the surface, and a Mask's grown face (human tissue) does not rot.

**Inputs.** Power 0.025. A captive with titre 0.6 or more (best on her peak day), antibody deficit (new med.igg) under 0.2, no infection. The Wright's eluting bile.

**Outputs.** Ward: 3 x titre doses a session (3 game hours, about 1.5 plasma volumes), as black glass vials in the Rime Vault (hive ward). A mission spends 1 dose a unit: dosed, a Mask's face wears 0.08 a game day instead of 0.12; undosed, a unit out over a game day may take the surface fever (toughness x0.85 until it is home, and it turns home sooner). Player item Ward Vial: clears every part's infection and lifts immune +0.15 for 2 game days.

**Hold.** Seated upright in a tall-backed chair of vertebra ribs, forearms on armrests, a draw line and a return line in the inner elbows through the sleeve, bands at wrists and shins; the sponge column at her right side. 1 slot. Pose: seated (the memory and loom family).

**Body.** Antibodies stripped: med.igg +0.2 a game hour (session cap 0.6); immune = base x (1 - 0.5 x igg), never under 0.35 - infections take hold faster for days. Mild hypotension (pressure -10, dizzy events), citrate tingle, energy -0.02/h; 180 ml in the column circuit, rinsed back. Stops: igg 0.6, pressure under 90, titre under 0.2 (nothing worth taking); never two sessions within 4 game days. After: titre x0.3. Recovery: igg -0.12 a game day outside, -0.3 in a cradle.

**Mind.** Her plasma, gold, rising through the column; the fronds stirring and turning cloudy as they load: 'they're drinking something out of me'. Dizziness; the cold of the returning plasma. Women who have been through the grove recognise the column, and one who has sat here tells a newcomer what it is - knowledge spreads by talk (taken.knows). Resistance: clenching her fists slows the draw (the device only slows: the session runs longer and draws a Keeper's attention). Modes: watch_column, endure, dizzy, plead, defiant, despair. Events: tingle, dizzy, loaded.

**Machine look.** 2x2, 4 high: a glass cylinder 1.8 m tall and 0.5 m across in a cage of bone ribs; inside, a living sponge of pale branching coral-like fronds that sway in the flow and turn from translucent grey to cloudy gold as they load; on top a ribbed crown pump like a heart valve; at the foot a tap and a rotating rack of small black vials; the chair's high back ribbed like vertebrae, its headrest lit by a lumen line. st {load 0..1, pump, vials 0..6}.

**Animation.** Fronds sway with each pump stroke (0.8 Hz), bubbles rise, the colour shifts with the load; in elution the column drains, the fronds sag and bleach and the vial rack ticks round; the crown pump contracts. Her: hands clenching and opening, head turned to the column, heavy-lidded when dizzy, slow breaths.

**Aliens.** The Cantor schedules her for her peak (the ledger's titre curve); Keepers bring her from the grove; a Wright elutes a loaded column (8 s) and Drones carry the vials to the vault; before a mission a Seeker, Reaper, Pilot or Mask stops at the vault for a dose while the hive has ward - with none it goes anyway and pays for it. Masks coming home with rotting faces make the Cantor raise the Thorn and the Press.

**Player controls.** Panel: her antibodies left, the live titre in her plasma, column load %, pressure, a dizziness lamp, vials, and an immune-shield warning in red over igg 0.4 ('She will catch anything for days'). Flow valve (down only); Return plasma (rinse the circuit back); withdraw the lines (after the return); unband - free. Flood the column (sabotage: opens the bile tap early and washes the session's ward to the drain - nothing to her); Sour the sponge (puzzle: set three toggles to match the column's pH glyphs; the sponge dies and must be regrown with bloom, the Press out for 2 game days; alarm +0.04 when found). Take: ward vials.

**Events.** The column clogs (pressure climbs: automatic stop and return); a vial rack spills; power loss: the pump stops and the circuit drains back by gravity before the bands release; days later she catches an infection (immune low) - the ledger sees it and sends her to a cradle; a ward shortage changes the missions - fewer Masks out, shorter raids.

**Synergy.** The Fever Thorn (titre), the Assay Pillar (titre curve), the Hush Cradle (recovery), the Masks' face wear and so the Skin Vat (fewer new faces needed), the Seekers', Reapers' and Pilots' missions; the sponge regrown with Marrow Bloom bloom; never on the Harvest Frame the same day (both work her plasma).

**Sound.** A slow wet double beat of the crown pump; bubbling; a faint chime of fronds brushing glass; the vial rack's tick; a hiss of bile during elution.

**Placement.** The Ward Room, a cool clean chamber off the Warm Gallery beside the grove; 2-4 presses, 2x2 each.

**Complexity.** Medium: med.igg coupled to immune, titre from the Thorn, the ward stock and its use in cantor.py and the units' missions (a dose stop), an item; browser column with fronds and colour.

**Why build it.** Completes a two-stage, scheduled biological pipeline and makes the hive's reach on the surface depend on women's immune systems; sabotaging the ward stock shortens raids and makes the Masks rot - the towns are safer for it.

---

## 5. The Brine Sudarium (kind: sudarium)

*Not kept* (#5; selection section 9) - dropped at the content boundary: a hall of women sweating in hot fog risks a titillating read; salt comes from the Palate's gut crust instead. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

---

## 6. The Lachrymatory (kind: lachrymatory)

*Not kept* (#6; selection section 9) - dropped at the content boundary: it makes distress on purpose its product (grief drawn by images of kin). Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

---

## 7. The Lymph Bellows (kind: bellows)

*Uloura-Seth - 'the breathing sleeves'*

**Lens.** Fluids and tissues: lymph and interstitial fluid.

**Purpose.** The Hollow mend at their rest niches in a bath of ichor - the clear fluid that bathes human cells, rich in proteins and carrying a trace of dissolved lumen. Ichor is also the broth of the Clot Spinneret's thrombin gland and of the Marrow Bloom's flasks. The Bellows works it out of a woman's limbs with rhythmic compression and wicks it out through fields of hair-fine glass needles.

**Inputs.** Power 0.02. A captive with thirst under 0.5 and lymph deficit (new med.lymph) under 0.1; water and gel from the device (fed).

**Outputs.** Ichor about 35 ml a game hour (session 6 h, cap 300 ml) -> hive ichor; raw lumen 1 per 150 ml; rest niches with ichor mend aliens x1.6 (dev_fixtures.rest); the Spinneret's gland and the Bloom's flasks consume it.

**Hold.** Lying supine on an open ribbed resin bed, a bolster under the knees; the arms along the sides inside segmented bellows sleeves from wrist to shoulder and the lower legs in sleeves from ankle to knee (over her clothing); the needle fields rest on the bare backs of the hands and the wrists. 1 slot; beds in rows head to head. Pose: lying (the berth's pose without the pod).

**Body.** Fluid out: thirst +0.06/h (the device gives back 0.04), med.lymph +0.04/h (cap 0.25): limbs heavy, then light, then numb (pins-and-needles events), skin prickling at the hands and wrists (part pain 0.04), a faint chill (temp -0.2), energy -0.01/h; squeezing pressure (touches: arms and shins, pressure 0.4). The pricks are shallow and fade within an hour - no marks. Safety: thirst 0.7, lymph 0.25 or blood pressure under 95 stop it; the fields lift for 20 minutes every 2 game hours. Recovery: lymph -0.3 a game day.

**Mind.** The squeeze travelling from wrist to shoulder and ankle to knee, like being breathed by something; the prickle; droplets racing up glass threads into the flasks at her head. The rhythm is soporific - many doze, and dozers yield more (the hive notices and prefers hushed women). Claustrophobia in the sleeves. Head to head, she can talk to the next bed. Resistance: tensing against the wave raises the pressure and the device eases off (less yield, a slower session - noticed). Modes: endure, doze, tense, claustro, talk, despair. Events: wave, prickle, numb, flask.

**Machine look.** 4x2, 2.5 high: a low bed of ribbed amber resin; the sleeves are segmented bellows of dark grey membrane over bone hoops, like huge ribbed caterpillars or lungs wrapped round her limbs; the needle fields glitter like frost; bundles of hair-fine glass capillaries rise from them to a crown of glass flasks at the bed's head, filling with a clear, faintly green-glowing fluid; a ribbed pump bladder beneath the bed. st {wave, press 0..1, flask 0..1}.

**Animation.** Sleeve segments inflate in a travelling wave every 4 s (peristalsis); droplets glint and race up the capillaries (particles); flask levels rise; the bladder heaves under the bed. Her: limbs squeezed by the visible wave, fingers curling as it starts, breathing slowing, eyes on the flasks, dozing.

**Aliens.** Wounded aliens draw on the ichor at the niches, so every alien the player wounds raises the Cantor's demand for the Bellows; Keepers bring captives (hushed preferred); Drones carry full flasks to the niches' basins, the Spinneret and the Bloom; a Wright replaces a torn sleeve.

**Player controls.** Panel: ichor drawn, thirst, lymph deficit, four limb pressure gauges, blood pressure, wave rate, flask levels, lumen trace. Pressure governor (down only); Lift the fields (stops the draw); Deflate - open the bleed valve, wait for the bladder to empty, then open the four limb latches in any order - free. Back-flush (sabotage: reverses the pump into the flasks and bursts them; allowed only with the fields lifted, so nothing is ever pushed into her; alarm +0.03 when found). Take: ichor flasks (a poultice: laid on a wound it speeds its healing).

**Events.** A sleeve tears (a sigh of air; that arm is free - a chance for her to work at the other latches herself); a field clogs; cramps; power loss: the sleeves deflate by gravity and the fields lift on springs - safe; sleepers yield more.

**Synergy.** The rest niches and the Twin Couch (alien mending), the Clot Spinneret's gland, the Marrow Bloom's flasks, lumen, the Hush Cradle (compliant sleepers), the Exhalarium and the Nutrient Vine (water and gel to replace what is drawn), the Assay Pillar.

**Sound.** A slow rhythmic wheeze of the bellows like breath; hoops clicking; a high whisper of droplets in glass; a gurgle from the bladder.

**Placement.** The Lower Ward by the aliens' quarters: rows of 6-10 beds head to head (the factory's dormitory); 4x2 each.

**Complexity.** Medium: fluid and lymph deficit, the ichor stock and a mending multiplier at the niches; browser peristaltic sleeves and capillary particles.

**Why build it.** A quiet, hypnotic horror - rows of women breathed by the sleeves - that binds the aliens' own healing to the captives: every alien the player wounds becomes a burden on them.

---

## 8. The Graft Trellis (kind: trellis)

*Not kept* (#8; selection section 9) - dropped at the content boundary: grown skin sheets stay on a graft line and read as gore; the Skin Vat is not a bottleneck. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

---

## 9. The Exhalarium (kind: exhalarium)

*Vouhssa-Iru - 'the breathing garden'*

**Lens.** Fluids and tissues: breath - the CO2 and the water it carries out of the body.

**Purpose.** The Nutrient Vine's pods refill by themselves, slowly; a hive with many captives starves them. The Exhalarium is a glass dome of vine-stock under lumen light, ringed by seated captives breathing into it through masks: the vines drink their CO2 and the water in their breath, and the pods swell faster. The women breathe for the plant that feeds the women.

**Inputs.** Lumen light (power 0.02 and 1 lumen a game day per dome); 4-6 breathers; a cutting of the Nutrient Vine.

**Outputs.** Each breather gives about 35 g of CO2 and 15 ml of water a game hour: every vine in the hive refills x(1 + 0.12 per breather, at most x2); gel weeps into the dome's basin (bowls for the pens - a Keeper's feeding can draw here); condensate goes to the Brine Sudarium; oxygen-rich air goes back to the breathers.

**Hold.** Seated in a ring of 4-6 bone seats round the dome, facing inward - they see each other's faces through glass and leaves; a soft membrane mask over nose and mouth on a ribbed hose from the dome's flank; wrists and shins banded. Pose: seated.

**Body.** Breathing against a slight valve (stamina -0.02/h); a little CO2 kept in the mask's dead space (head pain 0.04, drowsiness), offset by the vine's oxygen-rich return (SpO2 99, a mild calm 0.1); thirst +0.01/h; the mask's seal (head pressure 0.2). Safety: an SpO2 floor of 94 (it vents), a CO2 relief valve, the mask lifts if nausea passes 0.4; sessions of 12 game hours - the gentlest device in the hive. Recovery: none needed.

**Mind.** Every exhale fogs the dome and the leaves turn toward her: the vine drinks her breath. Boredom, drowsiness, the circle of faces. The breath strike: one woman breathes as slowly and shallowly as she can; the others see it and join or not (courage, their bonds, how many already have). The dome dims, the vines droop, the pods fall behind; the hive notices the hunger in the pens, a Keeper comes, and strikers are moved to a cradle or the Sudarium. Those who struck together grow closer - and the pens go hungry because of it, a choice with a price. Modes: breathe, drowse, strike, watch_faces, endure, despair. Events: fog, strike_start, strike_seen, keeper.

**Machine look.** 5x5, 5 high: a dome of green glass ribbed with black chitin; inside a tangle of glistening vine-stock with pale pods and translucent leaves under hanging lumen nodes; a bone basin at the dome's foot where gel weeps; the ring of seats, each with a hose rising like a ribbed trachea from the dome's flank to her mask; condensation beading and running inside the glass. st {glow 0..1, pods 0..1, fog, strike}.

**Animation.** With each breath the hose's ribs flex and a puff of fog blooms inside the dome at its mouth; nearby leaves turn and tremble toward it; pods swell; condensation trickles; lumen nodes pulse. In a strike the light dims and the leaves droop. Them: shoulders rising and falling with each breath, masks fogging, heavy lids, heads turning to the faces across, slow deliberate breathing in a strike.

**Aliens.** The Cantor adds breathers as its stock grows (food against capacity); Keepers feeding the pens draw gel here when a vine is dry; Wrights tend the nodes; a Keeper's round notices a dimming dome and goes to see why.

**Player controls.** Panel: each breather's SpO2, CO2 and breath rate; the dome's growth rate, basin gel, pod fill, light. CO2 relief valve (open); lift a mask (per seat: she breathes room air and the device waits for her); Shade the nodes (the garden stops growing; nothing to the women); Open the dome (sabotage: the warm wet air escapes and the vines chill; alarm +0.02 when found); release per seat (lift the mask, open the bands). Take: bowls of gel from the basin - food for the people the player frees.

**Events.** Condensation floods the basin and spoils gel; a vine overgrows a hose (a Wright prunes it); a mask slips; nausea lifts a mask; the breath strike; power loss: the lights go out, the hoses open to room air, the bands release at 0.05.

**Synergy.** The Nutrient Vine and the pens (food), the hive's capacity (more mouths fed), the Brine Sudarium (water), the Lymph Bellows and the Graft Trellis (gel replaces what they draw), lumen; whatever the other lenses add to food and capacity.

**Sound.** A slow chorus of breaths through valves, soft rasps in and out; condensation drips; rustling leaves; the hum of the nodes - and in a strike, silence and a fading hum.

**Placement.** The Garden Hall beside the pens and the Nutrient Vine, a high hall for 1-3 domes; 5x5 each.

**Complexity.** Medium: a multi-slot social device whose group behaviour (the strike) needs a small captive-mind addition; the vine rate modifier; browser dome, fog puffs, leaves tracking breaths.

**Why build it.** The gentlest device and the most dreadful in its logic - the hive farms the captives' breath to feed the captives - and it gives them a real, collective, emergent resistance with an economic cost.

---

## 10. The Spinal Lyre (kind: lyre)

*Not kept* (#10; selection section 9) - dropped at the content boundary: a spinal fluid draw is a lumbar puncture, and reworked to an arm line it is one more plasma draw. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

---

## 11. The Keratin Comb (kind: comb)

*Not kept* (#11; selection section 9) - dropped at the content boundary: plucked follicles remove tissue, and shed hair alone carries no economy. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

---

## 12. The Marrow Bloom (kind: bloom)

*Oruiranx-Arath - 'the root of the hive'*

**Lens.** Fluids and tissues: blood stem cells (mobilisation and apheresis).

**Purpose.** The hive grows - its devices, walls and organs are grown, not built - and growth needs living stem cells the Hollow cannot make. The Bloom gives a woman a mobilising tonic that floods her blood with stem cells from her marrow over two days, then gathers them by a slow apheresis into hanging flasks of living glass where they bloom into white, coral-like hive tissue: the raw stuff with which the hive grows new devices into the unbuilt slots of its own halls, mends broken ones and regrows the Press's sponge, the Spinneret's gland and the Exhalarium's vines.

**Inputs.** Power 0.02. Ichor (Lymph Bellows) as the flasks' broth; the tonic (a Wright's gall). A captive with red-cell deficit under 0.08 (the marrow is shared with the Haem Orrery), immune over 0.5, no infection or fever, no cycle in the last 20 game days.

**Outputs.** 1 bloom per cycle (2 game days of mobilisation and 4 game hours of collection) -> hive bloom. 3 bloom: the Cantor has a Wright grow a new device into an unbuilt slot of the blueprint over a game day (a small hive becomes a medium one over weeks); 1 bloom: a broken device mended whole, or a sponge, gland or vine regrown.

**Hold.** The tonic: a thorn prick in the upper arm at the bed (a minute; she then goes back to her station or a pen). The collection, 2 game days later: lying supine in a long trough-bed of bone with a line in each inner elbow, bands at the wrists and shins. 1 slot. Pose: lying.

**Body.** Mobilisation (new med.marrow rising over 48 game hours): bone ache in the back, the long bones of the legs and the upper arms (part pains 0.15-0.3), a headache 0.05, a low fever of 37.5-37.9 C, energy -0.02/h. Collection: apheresis for 4 h, volume-neutral with 200 ml in the circuit (rinsed back), citrate tingle, cold, mild dizziness, then a day's fatigue. Safety: an ache under the left ribs (abdomen pain over 0.2, the spleen's warning) stops it and bars her from further cycles; never two cycles within 20 game days, at most 3 per captive; no tonic with an infection or a fever over 38. Recovery: the marrow back to baseline in 3 game days, the ache gone in one.

**Mind.** A deep ache in her bones 'like they're hollowing'; fear of what was put in her; and above her the flasks, white coral branching in them, fed through her lines: the hive's walls grow out of her. Coping: counting the flasks, talking to the woman in the next trough; resistance: pulling at the lines pauses it. Modes: ache, watch_bloom, endure, plead, despair. Events: tonic, ache, draw, bloom.

**Machine look.** 6x2, 4 high: a trough-bed of pale bone ribs like an opened ribcage lying on its back with her inside; above, hanging from a ceiling of fused vertebrae, five flasks of translucent living glass (0.5-1 m) veined red and green, white coral tissue branching inside; glass lines to a separator bulb at the bed's foot where her blood circles. A ripe flask sags heavy and is cut down and carried to wherever the hive is growing. st {sep, flasks [grow 0..1 x5]}.

**Animation.** The separator spins and throbs; the flasks swell imperceptibly and the coral branches (a growth reveal tied to grow); pulses run up the lines; ripe flasks sag and drip. Her: still, the legs tensing suddenly at a bone ache, shivering, the head turned up to the flasks, slow breaths.

**Aliens.** The Cantor decides what the hive grows next from its needs (power low: a dynamo; stock rising: berths or pens; missions failing: a Titre Press) and sets the Bloom's demand; Keepers bring women for the tonic and again for the collection (the ledger's schedule); Wrights carry a ripe flask to an unbuilt slot and grow the device there over a game day - the factory expands by itself.

**Player controls.** Panel: the mobilisation curve (where she is in the 2-day window), stem-cell yield, bone pain, temperature, five flask growth bars, and the hive's growth plan ('next: a second Haem Orrery, west hall') - intelligence. Draw clamp; return and withdraw (interlocked); Ease the ache (the gall's analgesic vapour: pain -50%) and Cancel the collection (the cycle is wasted and she is spared it); Wither a flask (sabotage: open its port and pull its broth - the hive's growth set back; alarm when found); release. Take: a ripe Bloom Flask (laid on a broken bone it knits it: set_fracture).

**Events.** A flask ruptures (rare): a sticky white mass on the floor that Drones clear; the spleen-warning stop; power loss: the separator stops and the circuit rinses back; the hive growing a new device in front of the player.

**Synergy.** Hive growth into the blueprint's unbuilt slots, broken devices mended, the Titre Press's sponge, the Clot Spinneret's gland, the Exhalarium's vines; ichor from the Lymph Bellows, heat from the Fever Thorn (warm flasks grow faster); the Haem Orrery (shared marrow); the Assay Pillar.

**Sound.** The separator's whirr; a slow wet creak as the flasks swell; a low organic groan as the coral branches; dripping.

**Placement.** The Root Hall at the far end of the Warm Gallery, where the hive grows downward; 6x2 each, 2-3 beds.

**Complexity.** High: a two-phase schedule, med.marrow and bone pain, bloom spent on growing devices into unbuilt slots at runtime (stamping new device blocks into loaded chunks) - the most ambitious; browser flasks with branching growth.

**Why build it.** It closes the loop of the factory's own growth - the hive grows out of its captives' marrow - and makes the factory's layout itself emergent: what grows next is the Cantor's decision from its needs.

---

## 13. The Concordance (kind: concordance)

*Skaenn-Venn - 'the balancing heart'*

**Lens.** Fluids and tissues: whole blood, balanced across the stock (transfusion).

**Purpose.** Factory throughput. A woman drained at the Harvest Frame waits days before she can be drawn again, while rested women hold blood they are not using. The Concordance balances the stock: rested, type-matched donors in its ring each give a measured unit into a beating glass heart, which passes it on to drained women in the same ring and returns them to the frames days sooner. It banks up to 1500 ml for emergencies - a captive bleeding after a fall or a fight is kept alive as stock.

**Inputs.** Power 0.02. Blood types from the Assay Pillar's ledger (without it the heart types each donor by tasting, 30 s, wrong one time in ten). Haem Canisters from the Haem Orrery to top up. Donors: blood loss under 0.05, red-cell deficit under 0.1, plasma deficit under 0.2. Recipients: blood loss over 0.15.

**Outputs.** Up to 450 ml per donor per session to the recipients (never past their full volume); the frames' turnaround x1.5; a bank of whole blood for stock in danger.

**Hold.** Reclined on four bone couches in a ring round the heart, feet toward it; one two-way line in each woman's inner elbow; bands at the wrists and shins. 4 slots. Pose: recline.

**Body.** Donors: blood out at 450 ml a game hour (loss +0.11, cap 0.12), dizzy past 0.1, cold, thirst +0.05/h. Recipients: blood in at up to 450 ml a game hour (never past full volume; the pulse watched): warmth back, pallor fading, the pulse falling. A mismatch (only without the ledger): fever 38.5, chills, a back ache (back pain 0.2), nausea - the heart stops the transfer at the first signs and its membrane strips the wrong cells, so it stays a febrile reaction that passes in 3 game hours. Safety: one donation per donor per 4 game days.

**Mind.** The linked women feel the heart's throb in their lines - a shared pulse. Donors feel their warmth going, recipients feel it come: 'her blood is in me'. Across the heart strangers become blood-sisters: the relationship system adds trust and affection between donor and recipient, and later one may refuse to leave without the other, call her name in the halls, try to free her. Some feel guilt ('my blood keeps her on the frame'). They talk across the ring. Modes: watch_heart, share, cold, warm, guilt, plead, despair. Events: link, give, receive, reaction, bond.

**Machine look.** 7x7, 4 high: a ribbed glass heart the size of a barrel on a pedestal - four chambers, pale bone valves flapping inside, dark blood surging, wrapped in black chitin bands and lumen veins; four lines from its crown arching down like arteries to the couches; long reclined shells of ribbed resin; above, a crown of bone hooks hung with Haem Canisters. st {beat hz, bank ml, flow per couch}.

**Animation.** The heart beats at the average pulse of the linked women - their fear speeds it; chambers contract in sequence, valves flap, the level shifts from the donors' side to the recipients'; pulses travel along the lines; a canister drains into it. Them: donors paling and shivering, recipients' colour returning, heads turning toward each other, fingers stretching across the gap.

**Aliens.** The Cantor runs it to speed the frames' turnaround when gems, lumen or power are short; Keepers choose donors and recipients from the ledger; a Keeper takes banked blood to stock that is bleeding (a fall, a fight, a cracked ring) - first aid for property; Wrights tend the valves.

**Player controls.** Panel: four couch panels (blood volume, type once assayed - O-, A+..., pulse, temperature, flow arrow and rate), the bank (ml), a reaction lamp, a type-compatibility matrix lit green or red. Per line: Stop, or Return to her (her own blood in the heart back to a donor); Bank to her (transfuse a drained woman from the bank or a canister - only where the matrix shows green, never from a living donor); Still the heart (sabotage: allowed only once every line has returned; the banked blood clots within the hour); release per couch (clamp and return, withdraw, bands). Take: Haem Canisters from the crown.

**Events.** A mismatch reaction (without the ledger); a kinked line; an arrhythmia at a power flicker (all lines clamp - safe); blood-sister bonds formed; blood-sisters escaping together; a bleeding captive kept alive by the bank.

**Synergy.** The Harvest Frame and the Haem Orrery (throughput), the Assay Pillar (types), the Orrery's canisters, the Brine Sudarium (saline), the Hush Cradle; the social system (bonds); the player's rescues (a drained woman can be steadied before the walk out).

**Sound.** A deep, slow lub-dub of the glass heart echoing in the hall; valves hissing; a sucking in the lines; murmurs; the beat quickening with their fear.

**Placement.** The centre of the Sanguine Deck, between the frames and the Orreries (short lines); 7x7, 4 high; 1-2 a hive.

**Complexity.** Medium-high: blood accounting between bodies and a bank, blood types (a genome field, or the assay's), the reaction model, the relationship hook; browser chambered heart and flowing lines.

**Why build it.** The purest factory logic - the stock as one pooled reservoir balanced for throughput - with a human consequence: blood-sisters, and the emergent alliances, rescues and escapes that grow from them.

---

## 14. The Assay Pillar (kind: assay)

*Arehsk-Ohm - 'the knowing stone'*

**Lens.** Fluids and tissues: drops of blood read - the factory's knowledge of its stock.

**Purpose.** The hive decides from what it knows. The Assay Pillar knows the captives' bodies: a few drops from the fingertips give her blood type, red cells, platelets, antibodies, salt, marrow, culture load, hush and sickness, written into the hive's ledger, from which the Cantor routes each woman to the device where she yields most and can safely be held. Without the ledger the Cantor routes by guess and by the clock: frames stand idle, women faint, the Concordance mismatches.

**Inputs.** Power 0.005; reagent (a Wright's, from vine sap). Every new captive after the Sorting Maw, and every captive every 2 game days.

**Outputs.** hive ledger[nid] = {t, bt, haem, plt, plasma, titre, igg, salt, csf, marrow, foul, lymph, bone, hush, infect, fever, yields, next}; the Cantor's rotation reads it (an entry over 3 game days old is a guess with noise); the hive's yield.

**Hold.** Standing before a waist-high pillar, both hands laid palm-down into two hand-shaped hollows lined with glass lancets, a soft cuff over each wrist. 1 slot; 3-5 game minutes. Pose: standing (the frame's pose, hands forward).

**Body.** Ten fingertip pricks (hand pain 0.08, a few seconds each), about 1.5 ml of blood in all; nothing else. Safety: at most once a game day.

**Mind.** Being read: the glyphs light, her drops climb glass threads into a wall of vials, the glyphs sort her - 'it's deciding what to do with me'. Women who pass the pillar again and again learn to read the glyphs (red is the frames, violet the cradle...) and tell the others: knowledge spreads by talk, and a woman who knows she is bound for the Spinal Lyre may panic - or plan, because the Keeper's lead to her next station is the moment to run. Modes: flinch, watch_glyphs, read, dread, defiant. Events: prick, sorted, assigned.

**Machine look.** A 2x2 pillar of fused pale bone carved with glyph channels, its top a slab with two hand-shaped hollows lined with glinting needles; glass threads from it climb to the ledger wall behind - a curved wall 6 wide and 4 high of hundreds of small vials in ribbed niches, each holding a drop and lit by its woman's state (green fit, amber resting, red drained, violet hushed); glyphs crawl over the wall like insects when the routing changes. st {glyphs, lit [per captive]}.

**Animation.** The cuffs close; the lancets prick each finger in turn with a fine click and a flinch; red beads climb the threads; a vial lights; the glyph swarm re-sorts the wall; the pillar's channels glow. Her: flinching at each prick, the head turning to follow her drops up the wall, eyes reading the glyphs.

**Aliens.** Keepers bring every captive from the Maw to the pillar and fetch those whose entries are stale when they are idle; the Cantor's body stands before the ledger wall when it decides rotations (its deliberation made visible); a Wright refills the reagent.

**Player controls.** Panel: the whole ledger - every captive of this hive, her name, her town, where she is (device, pen, cradle) on a hall map, her vial colours, her next assignment, how long she has been held - with a search by town or name (find someone's kin); the hive's stocks and needs. Falsify an entry toward rest (drained, sick, reaction: the Cantor sends her to a cradle or a pen, off the harsh devices) - a puzzle: copy the entry's 4-glyph code shown by the swarm within a time window; the next round (2 game days on) may catch it: alarm +0.05 and the hive re-assays everyone, a wave of Keepers. Break the wall (sabotage: the ledger lost, routing by guess for days; alarm +0.1). Release the woman at the pillar. Take: a Ledger Slate (a copy - names, towns, places).

**Events.** The reagent runs out (no assays); a fever found (she is sent to a cradle - care for yield); a falsification caught; the wall broken; power loss: the wall goes dark (routing by guess) and the cuffs open.

**Synergy.** All of it: donors for the Frame, Orrery, Spinneret, Press, Thorn, Lyre, Bloom, Concordance and Trellis, the calm for the Sudarium, the kin-read for the Lachrymatory; the Sorting Maw (intake); the Cantor's rotation (cantor.py); the town watch and the kin system (a Ledger Slate shown in a town turns rumour into knowledge and grief into hope - the missing are named and placed); the captives' minds (learning the glyphs).

**Sound.** The cuffs' soft hiss; the fine tick of each lancet; a faint chime of drops climbing glass; the wall's chittering glyph swarm, like insects; a deep tone when a woman is assigned.

**Placement.** The Intake, right after the Sorting Maw at the foot of the ramp - every captive passes it - with the ledger wall as the intake hall's backdrop; the pillar 2x2, the wall 6x1, 4 high.

**Complexity.** Medium: the ledger record and the Cantor's routing from it (cantor.py's rotation from ledger values with staleness noise), captive learning (a knowledge flag spread by talk), the falsify puzzle; browser vial wall with per-captive lights and the glyph swarm.

**Why build it.** It turns the Cantor's decisions into knowledge the player can see, read and corrupt - the factory's brain - and gives captives an emergent way to learn the factory's logic and anticipate their fates.

---

## 15. The Twin Couch (kind: twin)

*Not kept* (#15; selection section 9) - dropped at the content boundary: an alien lying beside a captive as its living filter is an image to avoid; ichor covers the aliens' mending. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

---

## 16. The Unction Shroud (kind: shroud)

*Not kept* (#16; selection section 9) - dropped at the content boundary: a membrane lying over a still woman's face reads as smothering; wear is mended with clot-silk and plates. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

---

## Notes: shared mechanics, cross-lens synergies, the layout this lens implies

**Shared Mechanics These 16 Imply.** (1) Rates are per game hour (50 clock s); 'head pain 0.1' means body.parts[part]['pain'] (the body's pain sums the parts). (2) One apheresis helper for every line-based device (Orrery, Spinneret, Press, Bloom, Concordance, Trellis, Twin): a circuit volume like the Harvest Frame's gland that is rinsed back on a session's end, a halt, a transfer and a power failure before any band opens; the player's Free stays greyed while her blood is outside her. (3) New med fields - haem, plt, igg, titre, salt, csf, marrow, foul, lymph - want one data table: (outside recovery a game day, cradle recovery a game day, the stop, what the Assay shows); foul is deliberately not Body.toxin, which scars the liver permanently in this body model. (4) The Sudarium, Thorn, Trellis and Twin need a per-kind air (temp_c, humid) and a per-kind temperature band - today update_held clamps every held body to 35.9-37.7 C. (5) New hive stocks - haem, silk, antigen, ward, brine, musk, tears, ichor, vellum, clear, horn, follicles, bloom, unction - in one stocks dict with caps, stored as canisters, bobbins, vials and rosaries in a cold Rime Vault the Drones fill; and the ledger. (6) One generic 'anoint / dose' stop for units before a mission while the stock lasts: Masks take tears, musk, unction and ward; Reapers and Stalkers unction and ward; Seekers and Pilots ward. (7) Group behaviour for multi-slot devices is one small captive-mind addition - she perceives what her neighbours are doing and may join (the Sudarium's song, the Exhalarium's breath strike, the Concordance's blood-sisters, the Spinneret's whispered plans). (8) The Cantor's routing learns: the ledger keeps each captive's observed yield per device kind, so the hive discovers by itself that hushed women sweat clean musk, sleepers give more ichor and kin-read women weep - nobody scripts it. (9) Every entry passes the framework's target_ok; every control the player gets only stops, lowers, returns, releases, sabotages the machine or takes its output; every power failure rinses back and withdraws before it releases. 

**Cross-Lens Synergies.** Power: the kiln heart and the Thorn's heat cost power while the Sudarium's brine cuts every device's draw, so the power lens and this one form one economy (the Cantor sheds the Sudarium first when power falls). Mind and conditioning: the Hush Cradle and any calming device supply the still, calm donors the Lyre, Sudarium, Bellows and Shroud want; the Memory Loom's read faces drive the Lachrymatory; the Keratin Comb is itself a conditioning station. Labour and manufacture: horn into chitin plates, silk, vellum and bloom into repairs and growth - the factory's materials come from bodies. Logistics: colour-coded glass veins (red haem, gold plasma, pink silk broth, pearl-grey ward, clear CSF, white brine, green ichor) carry fluids down the decks by gravity to the Rime Vault - they double as the player's wayfinding (follow the red veins to the blood hall); Drones and belts carry solids up. The surface: town-dust (antigen), ward, musk, tears and unction change how dangerous the Hollow are to towns, so sabotaging stocks protects towns; a Ledger Slate carried to a town turns rumour into knowledge. Knowledge: the Assay ledger is the routing brain for every lens's devices, and reading or falsifying it is the player's cross-cutting tool. Combat: the Twin Couch and the Bellows make every wounded alien a new burden on the captives. 

**Layout This Lens Implies.** a vertical wet stack - fluids flow down, people and finished goods flow up. Intake (the ramp's foot): the Sorting Maw, then the Assay Pillar with the ledger wall as the hall's backdrop, then a hub with ways to every deck. Sanguine Deck (today's -15 floor, the blood hall): Harvest Frames along the belt, the Concordance at the centre, Orreries in a row under a catwalk, the Spinneret mill gallery, the Ward Room off it. Warm Gallery (a deck below): the Thorn grove, Trellises rising in shafts that pierce the floor above (their sheets visible through the blood hall's grates), the Bloom's Root Hall at the far end where the hive grows downward; ember-lit root-veins carry fever heat under the grates. Mask Wing (beside the quarters and the Skin Vat): the Lachrymatory chapel, the Keratin Combs with their ceiling braid, the Unction Shroud's long hall, the vellum shaft's head and the anoint shelves. Garden Hall (by the pens): Exhalarium domes round the Nutrient Vine. Kiln Deck (by the dynamo and the power core): Sudarium chambers and pans, brine straight into the conduit trunk. Quiet Deck (by the Choir Organ, the Cantor's dais and the Hush Cradles): the Spinal Lyre shelves - the Cantor's walk to drink is short and seen. Mending Hall (the quarters): Twin Couches by the rest niches and the Lymph Bellows dormitory with ichor basins at the niches. Rime Vault (the bottom): frost-ribbed cold stores - the cold contrasting with the Warm Gallery above it. Each hall needs loops, not dead ends, so Keepers' leads, Drones' hauls and escapes take different routes; the transfers between halls are where captives' emergent escapes happen, so routes should pass under catwalks and through doors the player can reach. Sizes: a small hive builds the Assay, an Orrery, a Thorn and a Press, an Exhalarium; medium adds the Sudarium, Lachrymatory, Comb, Bellows, Twin and Lyre; large adds the Trellis, Bloom, Concordance, the Spinneret mill and the Shroud hall - and the Bloom lets a small hive grow toward large over weeks into the blueprint's unbuilt slots. Doctrines: harvest favours the Sanguine Deck, choir the Quiet Deck, labor the Kiln Deck and the Comb, archive the Assay and the Lachrymatory, transport the Exhalarium and the Bellows (stock kept fed and quiet).
