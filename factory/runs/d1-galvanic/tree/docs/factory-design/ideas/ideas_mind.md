# The Hollow factory - device ideas: Mind, nerves and feeling

17 device concepts for the hive's underground factory, all harvesting what a human mind and nervous system produce - fear chemistry, dreams, sight, hearing, balance, reflexes, sleep, hope, will, imagination, language, expression, intent - and the minds pushing back. Units follow the game: a game hour is 50 clock seconds, a game day 1200; rates are per game hour unless stated. Every concept keeps the hard content boundaries: adult women only (target_ok), dressed, neutral poses, nothing sexual or reproductive, no lasting harm (every effect bounded by safeties and recovered), and no player control that starts or raises harm.

## Contents

1. The Dread Alembic - Mind and nerves - fear chemistry (adrenaline, noradrenaline, cortisol) distilled
2. The Oneiric Weir - Mind - dreams and REM sleep
3. The Witness Pillars - Nerves - attention and vision: eyes the hive watches through
4. The Auricle Well - Nerves - hearing: the land listened to through human ears
5. The Reckoning Lattice - Mind - neural computation: minds as a lattice of processors
6. The Lamp of Wanting - Feeling - hope
7. The Will Forge - Mind - courage and will; minds pushing back
8. The Lethe Sluice - Mind - memory erased: forgetting as the hive's defence
9. The Lexicon Well - Mind - language: words and meaning, beyond the voice
10. The Night-Tide Siphon - Nerves - sleep itself (slow-wave sleep)
11. The Vestibule Gyre - Nerves - balance (the inner ear)
12. The Reflex Harp - Nerves - reflexes and startle
13. The Mind's-Eye Lathe - Mind - imagination and visual thought
14. The Pacemaker Bellows - Nerves - the autonomic rhythm: breath and heartbeat as the factory's clock
15. The Murmur Conduit - Feeling and voice - comfort as a tool; language beyond the organ
16. The Mimic Glass - Feeling - emotion read and banked: the face's expressions
17. The Sieve of Intent - Mind - minds pushing back, and the hive's ear on them

## 1. The Dread Alembic

*Not kept* (#17; selection section 9) - dropped at the content boundary: it makes distress on purpose its product (induced terror). Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

## 2. The Oneiric Weir

*Not kept* (#18; selection section 9) - dropped for scope: its consumers are gone, and dream-reading under sedation has no product. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

## 3. The Witness Pillars

**Alien name.** Ithiraul-Esk ("the eyes we borrow")

**Lens.** Nerves - attention and vision: eyes the hive watches through

**Purpose.** The Hollow see poorly by their own green light and cannot read human faces or intent. They stand captives in pillars at hall junctions, seal-doors, the intake and the gate, wake-locked, their sight relayed through lens-hoods to the Cantor's dais: living cameras whose vision becomes the hive's.

**Inputs.** Power 0.015 each. Captives with good eyes and perception (the Cantor prefers alert, observant, calm temperaments). Mist water on the Nutrient Vine's line.

**Outputs.** Sightings into hive.seen (who - a person, armed or not, the player, a loose captive -, where, when) 3-6 clock s after she sees them; an eye alarm (on_alarm "seen" with the place) for anyone not of the hive or its stock, gated by her will; a witness glass - the last 2 game hours of what she saw - read by the Wrights, and by the Mimic Glass to show women their own capture.

**Hold.** Standing upright, 1 slot: her back against a ribbed spine-plate, wrists cuffed at her sides, a padded collar-rest behind neck and shoulders, feet on a ribbed step; the head rests in a cradle with a lens-hood (a soft visor of amber glass, a fine mist keeping the eyes moist). She can blink; a wake chime sounds if her eyes stay shut more than 4 s.

**Body.** Per game hour: energy -0.04 (no sleep while the hood is lit), head pain +0.06 (eye strain, cap 0.35), med.eyes +0.07 (cap 0.6), med.unrest +0.03; pressure on back and feet 0.2. Safeties: the hood dims 60 clock s every game hour (a blink-rest: she may close her eyes); it goes dark below energy 0.15 or at eyes 0.6 (rotation to a cradle); 8 game hours in a row at most. Recovery: eyes -0.5 a game day; the headache fades as pain does.

**Mind.** Sharp, strange clarity through the lens, mostly of the hive at work - Keepers leading women past, Drones with loads - and she knows each sight is watched through her. Events: witness (a captive led past: sadness, guilt - "they see her through me"), alien_close (a Wright at her lens: fear), stranger (someone not of the hive: surprise, hope), rescuer (armed and looking at her: hope +0.4), kin_led (her own kin led past: grief or fury). Will - ah.avert: she looks down and shuts her eyes against the chime when she sees someone she wants hidden (a rescuer, a runaway): the relay gets nothing - but the startle in the first second is read as a flicker, p = 0.8 - 0.6 self_control - 0.3 courage + 0.4 frayed. Modes: watch, avert, signal (her eyes slide deliberately toward an exit, or toward a Sentinel, guiding the player), weep, blink_rest, stare (dull, exhausted). She talks to whoever stops near: "Don't stand there - it sees what I see. Behind me, go."

**Machine look.** A column 1x1, 4 high, of black chitin ribs and a vertebral spine-plate; the head in an amber hood ringed with tiny wet lenses; above it the optic stalk - a glossy black cable thick as an arm, ribbed like a trachea - rising into the ceiling and running along the halls with the others to the Cantor's dais: the hive's optic nerve, visible everywhere. A green ring at the hood's rim pulses as it relays.

**Animation.** The lens ring turns a few degrees as it focuses (clicks); light pulses run up the optic stalk with each relay; the mist puffs every few seconds. Her: blinks (slower as she tires), small head turns within the cradle, eyes following movement, weight shifting foot to foot; avert - eyes down and shut, a tremor; signal - eyes sliding deliberately aside; blink_rest - eyes closed, slow breathing.

**Aliens.** Sentinels answer an eye alarm (HollowConverge 1.4); a flicker sends one only half the time, to the pillar itself ("something there"). The Cantor sees through all of them: one intruder seen by two pillars within 20 s raises the alarm by 0.15. Wrights refill the mist (0.8) and recalibrate a pillar that saw nothing for 3 game hours while its neighbours saw passers - "this eye looks away" - and a Keeper rotates her; the Cantor stops choosing women whose relay has gaps.

**Player controls.** Panel "Witness Pillar". Readouts: Tap the feed - a small live viewport from her eye height and facing (or, simpler, the list of what she sees now with distances); relay state (sending, averted, flicker); eye-strain and energy meters with the rotation marks; the blink-rest countdown; a log of this pillar's reports in the last game hour and which Sentinel each one sent. Controls: Hood her eyes (the visor darkens: she rests and reports nothing; the hive notices the blank eye only after a while), Loop the frame (open the relay junction with a 2 s hold -> click when the pulsing ring is at its dimmest, a timing catch -> seal: for 2 game hours the pillar relays a still frame of the empty hall), Blind the relay (sabotage: cut the optic stalk above her - noticed at once, alarm +0.05, a Wright job), Read the witness glass (marks on your map where this hall's women were taken). Release: unlatch the collar-rest -> open both wrist cuffs -> lower the step; she steps down unsteadily.

**Events.** Lens fog (a mist fault: her relay goes grey; a Wright job); a relay flood (many intruders at once: the Cantor screeches); power loss (hoods dark, chimes silent; she may doze standing in the plate; power_fail opens the cuffs); her averting noticed (rotation - and the Lethe Sluice: she has seen too much); a freed pillar-woman knows the halls she watched and leads the way out (her escape candidates use them).

**Synergy.** The alarm and the Sentinels (existing); Sieve of Intent (the Cantor cross-checks sightings against flags); Mimic Glass (the witness glass shows captures); Mind's-Eye Lathe (halls seen become a captive's map); Murmur Conduit (pillar-women hear the plan and watch for the moment); Lethe Sluice (washed at rotation); Dread Alembic (frayed nerves flicker); Lamp of Wanting (the other tell of hope); Hush Cradle.

**Sound.** The lens ring's tiny clicks; a soft hiss of mist; the wake chime - three falling glassy notes; an electric whisper running up the stalk with each relay; her blinking, shallow breath.

**Placement.** Every deck: at junctions, beside seal-doors, over the intake vestibule, at the gate and the pad - 1x1 footprint, 4 high, 4-10 per hive by size; their stalks converge along the ceilings on the Cantor's dais (follow them to find the nexus).

**Complexity.** Medium (a relay of the existing percepts, an alarm, a will gate); high if the feed is a true render-to-texture viewport.

**Why build it.** It turns captives into the hive's nervous system and makes the player's stealth depend on each woman's choice - she can hide you, betray you with a flicker, or guide you with her eyes.

## 4. The Auricle Well

*Not kept* (#20; selection section 9) - dropped for scope: a costly hearing system; the Cantor reads measured state. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

## 5. The Reckoning Lattice

**Alien name.** Kaeyrek-Tesh ("the ring that counts")

**Lens.** Mind - neural computation: minds as a lattice of processors

**Purpose.** The Cantor's will is slow and narrow; human brains are fast, supple guessers. The Lattice joins six captives through crowns of bone filament into a ring around a floating problem - the hive's sums: when a town's watch is thinnest, which road is empty at dusk, how far the ship can fly on what it holds, where the searchers will look next. The answers sharpen every mission.

**Inputs.** Power 0.03 per mind. 3-6 captives (intellectual, curious; lucid dreamers). The hive's knowledge as the problem: known towns, sightings, what the Auricle Well heard, the town states its Masks report.

**Outputs.** hive.reckon 0..1 (+0.05 per mind-game-hour of consensus, decays 0.2 a game day): RAID_P x(1 + 0.5 reckon), LURE_P x(1 + 0.3 reckon); a Reaper's stalk set on the darkest stretch; a ship's timing at the town's sleepiest hour and its route (lumen saved); Seekers' bearings. A false sum (collusion, or the player) enters as hive.reckon_err: the next mission's estimate is wrong (it arrives at dawn, or at a town on alert, and fails).

**Hold.** Seated upright, 6 slots: tall bone thrones in a ring facing inward; wrists cuffed on the armrests; on the head a lattice crown - a net of fine bone filaments lying on the scalp like frost - joined by glowing threads overhead to a central glyph-sphere. Not a Thrall Crown: no commands, no pulses.

**Body.** Per game hour: energy -0.06, head pain +0.06 (cap 0.4), med.strain +0.04, thirst +0.02. Safeties: a mind drops out (her threads go dark) below energy 0.15 or at head pain 0.4; with fewer than 3 minds the ring stops; 4 game hours a session; rotation at strain 0.6. Recovery as strain (-0.2 a game day, x3 in a cradle).

**Mind.** The sums come as images and feelings - a road at dusk, lights in windows, a clock-feeling, the weight of a choice - and she knows they are about people. Events: sum (a glimpse - "a woman walking alone; they're choosing someone": guilt, fear), consensus (a cold click: dread), drop (relief, shame), outvoted (her wrong answer discarded: fear). Will - ah.falsify (intellect + courage + guilt): she answers wrong on purpose; one false voice is outvoted and noticed, but two or more falsifying together shift the consensus. Collusion needs agreement: the six face each other - they whisper, catch eyes, mouth words; trust from one town, dream-sisterhood or a murmured plan makes it likelier. Modes: reckon, falsify, whisper, drop, weep, numb.

**Machine look.** A round room 9 blocks across, 6 high; the thrones' backs rise into ribbed spines that curve inward over the ring like the fingers of a closing hand; between their tips hangs the glyph-sphere - a ball of floating light-glyphs, green and pale gold, turning and recombining; threads from each crown glow as her mind contributes; the floor a black disc etched with glyph-rings that light as sums complete.

**Animation.** The sphere turns and reshapes without rest, speeding through a sum and pausing with a ring-flash at consensus; threads brighten and dim per mind; floor rings light outward. Her: eyes open but unfocused with small saccades, lips moving silently, a slight nodding rhythm, fingers twitching on the armrests; whisper - leaning toward another throne; drop - head sagging.

**Aliens.** The Cantor stands in the ring's centre in a hive that has one (its dais time moves there: it thinks with borrowed minds), and its mission choices read hive.reckon x its trust in the ring. After a mission fails a Wright audits (from what the hive knows: the estimate against what happened) and the two minds whose answers drifted most are separated - "Two minds disagree. Part them." - the Sieve's flags weigh in. Keepers rotate the dropped and the strained.

**Player controls.** Panel "Reckoning Lattice". Readouts: a ring diagram (six seats: who, her contribution, strain, and a falsifier's jitter on her thread); the current sum in plain words ("Next taking: Eastford, the mill road, two hours after dusk - confidence 0.71"); the reckon gauge; a consensus meter. Controls: Pause the ring (no sums, no strain), Read the sums (the hive's next mission - town, hour, method: warn the town or be there), Ease a seat (one mind drops out gently and rests), Inject a false sum (open the sphere's housing -> turn three glyph-rings to the pattern on a falsifier's thread, or guess: a random pattern takes 40% of the time -> close: the next mission miscalculates and fails; it is never redirected at anyone else). Release, per seat: lift the crown -> open the cuffs (freeing four stops the ring).

**Events.** A sphere storm (too much disagreement: glyphs scatter, every mind head pain +0.05, the worst dropped); collusion discovered (the Sieve flags two at once: the Cantor separates them); a failed mission traced back (the hive's trust in the ring falls); power loss (threads dark; power_fail opens the thrones).

**Synergy.** cantor.py missions (raids, lures, ships); harrow-ship routes; Seekers; Auricle Well and Witness Pillars (the sums' inputs); Sieve of Intent (catches falsifiers); Oneiric Weir (lucid dreamers); Murmur Conduit (collusion plans); Mind's-Eye Lathe (its sister: one reasons, one imagines); Memory Loom (town knowledge).

**Sound.** Soft glass-on-glass chimes as glyphs swap, rising to one clear tone at consensus; whispers across the ring; the threads' hum; a dull toc when a mind drops out.

**Placement.** The Cognition Vault on the deepest deck, opening onto the Cantor's nexus: a round 9x9 room where the optic stalks and root-cables converge.

**Complexity.** Medium - a hive stat read at the mission choke points, consensus and collusion from the captives' will.

**Why build it.** Collective resistance - collusion - saves people outside, and the panel hands the player actionable knowledge (the next abduction): strong emergent play.

## 6. The Lamp of Wanting

*Not kept* (#22; selection section 9) - dropped at the content boundary: it makes distress on purpose its product (hope shown and withdrawn); ship range comes from reach and lumen. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

## 7. The Will Forge

*Not kept* (#23; selection section 9) - dropped at the content boundary: it makes distress on purpose its product (a will worn down against a crown); crowns come from a Wright's job with loom parts. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

## 8. The Lethe Sluice

*Not kept* (#24; selection section 9) - dropped at the content boundary: washing out memories is lasting harm to the mind; the hive's secrecy is the Throatways' blindness, sap doors, springs and Vigils. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

## 9. The Lexicon Well

**Alien name.** Ithaex-Venn ("the well of words")

**Lens.** Mind - language: words and meaning, beyond the voice

**Purpose.** The Masks must talk as the men of each town talk - the names of streets and mills, the greeting at the bakery, the word for a festival. The Well teaches the hive human words by making a captive name things, one after another, from the vaults' hoard of stripped belongings - her own among them.

**Inputs.** Power 0.01. A captive (sociable, talkative; the kind explain). Items from the vaults, by chute. Her town.

**Outputs.** hive.lexicon[town] 0..1 (+0.08 a game hour of answers, decays 0.05 a game day): a Mask working that town slips less (mask_slip x(1 - 0.6 lexicon)) and its small talk fits (lure willingness +0.1 x lexicon); the Auricle Well's transcripts grow clearer; the Murmur Conduit's script is written from it. Lies go into hive.lexicon_false[town].

**Hold.** Seated upright, 1 slot, at a bone lectern-chair; wrists cuffed on the armrests; before her a shallow chitin tray where tendrils set one item at a time; a bone horn on a stalk before her mouth, not touching, records; behind the tray the mouth of the gullet.

**Body.** Per game hour: thirst +0.05, med.hoarse +0.03, energy -0.03. Safeties: 8 clock s of rest each game hour; it stops at hoarse 0.5; 3 game hours a session.

**Mind.** The rule is simple and cold: name it or lose it. An item left unnamed for 20 clock s tips into the gullet and is gone; named ones go back to the vault. A comb, a knife, coins, a letter - and then her mother's locket. Events: named (a small relief), lost_item (sadness; grief and anger if it was hers), own_item (her own thing on the tray: name it to save it?), asked_town (the horn wants the names of her own streets: guilt, fear - she knows why). Will - ah.lie: she names things wrong ("a ladle" for a spoon, "the tanners' row" for the mill road) and teaches false greetings; the hive cannot tell a lie from a truth until a second woman of the same town names the thing otherwise - then the majority wins and the liar is noticed. Modes: name, lie, silent (she lets things go), save (naming fast to save her own), weep.

**Machine look.** A chamber like a mouth turned inside out: the lectern-chair of bone ribs, the tray a tongue of chitin before her, a fan of tendrils reaching down from the vault chutes above; the horn a curled bone trumpet; behind, the gullet - a ribbed throat in the floor that swallows in slow waves; the walls scratched with glyphs that glow as words are learned - the hive's dictionary carved in light.

**Animation.** Tendrils lift an item from a chute, swing it over and set it down; the tray's rim glyphs go out one by one as the countdown runs; named, the tray tilts the item back up a chute and a wall glyph lights; unnamed, the tray tips toward the gullet, which swallows with a slow peristaltic ripple. Her: speaking into the horn, eyes on the item, hands clenched on the armrests; at her own item leaning forward, straining toward it; lie - a glance aside, a set mouth; silent - turned away.

**Aliens.** The Cantor sends a woman from the town a Mask will work next, where the lexicon is thin (from the missions it plans). A Mask about to go out stands behind the horn 20-40 s, listening - a rehearsal. A Drone brings items from the vaults; a Wright clears the gullet when something too big chokes it; a Keeper swaps a liar the Sieve flagged.

**Player controls.** Panel "Lexicon Well". Readouts: the item on the tray and its owner if known ("her own: her mother's locket"); the countdown; the lexicon of her town and of every town the hive knows (bars); false words; the hoarse meter. Controls: Stay the gullet (the countdown never ends: nothing is destroyed), Take the item (into your hand - bring it back to her later: joy, trust), Return her things (find her items in the queue -> mark them -> the tendrils set them on the tray one by one -> take them), Poison the lexicon (sabotage: pick a town and write a false word-set - its Masks slip more for 2 game days), Scratch the glyphs (sabotage: this town's lexicon -0.3). Release: swing the horn aside -> open the cuffs.

**Events.** The gullet chokes (a pot, a lantern); two women of one town disagree and the liar is noticed; a Mask slips in town on a false word - a town-watch cue ("he called the mill road the tanners' row - he's not from here"); power loss (the tray stops; power_fail opens the cuffs).

**Synergy.** Vaults and gullet (logistics); the Masks (lures, slips, small talk); the town watch (suspicion cues); Echo Cistern (her voice; the Well her words); Mimic Glass (her face); Memory Loom (faces and kin); Auricle Well (understanding what is heard); Murmur Conduit (its script - and catching words that are not in it); Sieve of Intent (cross-checks).

**Sound.** Her voice booming hollow into the horn; the dry rustle of tendrils; a high tick as a glyph lights; the gullet's wet swallow; the countdown's clicks.

**Placement.** The Mask Atelier beside the Echo Cistern and the skin vats, close under the vaults so items come by chute; 3x3 footprint.

**Complexity.** Medium.

**Why build it.** Language is the Masks' weak seam; captives' lies make emergent slips in towns - resistance in the hive saving people outside - and the player gets to rescue stolen things.

## 10. The Night-Tide Siphon

*Not kept* (#26; selection section 9) - dropped for scope: she would wake unrested, and the aliens' mending is ichor's. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

## 11. The Vestibule Gyre

*Not kept* (#27; selection section 9) - dropped for scope: a soft ship modifier; the Spark Gallery gates launches. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

## 12. The Reflex Harp

**Alien name.** Khirassa-Kael ("the strings that flinch")

**Lens.** Nerves - reflexes and startle

**Purpose.** Reapers hunt women in the dark; to strike first they must know how a human flinches, turns and freezes. The Harp tests reflexes - the blink, the startle, a knee's jerk, the turn of the head at a sound behind - hundreds of times on many women and builds the hive's reflex maps: the Reapers learn the moment before a woman turns.

**Inputs.** Power 0.015. Captives - variety matters: a new subject teaches it four times what a retested one does ("fresh nerves").

**Outputs.** hive.reflex 0..1 (+0.04 a game hour on a new subject, +0.01 on one tested before; decays 0.1 a game day): a stalking Reaper freezes sooner (looked_at's k - 0.12 x reflex) and its lash reaches +0.2 m x reflex; a Sentinel's subdue is quicker. Faked reflexes add hive.reflex_noise: a lash fails to stun with a chance of 0.25 x noise.

**Hold.** Standing upright, 1 slot, inside a lyre-shaped frame of bone, back to a padded rest; wrists cuffed at the sides, ankles cuffed; fine filament strings in front and at the sides sense every movement; small chitin tappers at the knees and elbows (light taps, pressure 0.2); air-puffers by the eyes (a puff, no contact); a sound-horn behind her head (a click, a footstep, her name).

**Body.** Per game hour: a startle every 10-20 clock s (adrenaline +0.1 each), energy -0.03, med.frayed +0.02 (shared with the Alembic, cap 0.6), tired legs (stamina down). Safeties: the tests pause while HR is over 140 or at frayed 0.55; taps never past pressure 0.3; 2 game hours a session.

**Mind.** A puff in the eye, a click behind her, a tap below the knee, over and over - tested the way a doll is tested. Events: startle (fear +0.05, irritation), series (anger, boredom), realize (she understands it - "they're learning how we turn around": dread, defiance). Will - ah.still (willpower): she suppresses (blinks and startles habituate on their own, a knee-jerk can be damped by tensing); ah.fake (intellect + courage): she flinches out of time - the maps go noisy, but a Wright repeats inconsistent tests and the Sieve may flag her. Modes: flinch, still (rigid, eyes narrowed), fake, endure, anger, numb.

**Machine look.** A tall harp-frame (2x1, 4 high) of curved bone whose pillar is a spine; strings of glinting silver filament that hum when touched; the tappers small chitin hammers on jointed arms like insect legs; the sound-horn a curled shell behind her head; at the base a reading-drum of resin etched with spirals where each reflex scratches a line of light.

**Animation.** The strings visibly vibrate when she moves - the harp sounds her flinches; insect-leg tappers flick out; the drum turns and scratches light; a puff of mist at her eyes. Her: a flinch at each stimulus (shoulders, head, a blink), knee jerks; still - rigid, jaw clenched; fake - small deliberate twitches out of time.

**Aliens.** The Cantor sends new intake to the Harp when the Reapers' strikes miss (from the raids it knows: a lash that failed, a woman who turned too soon). Reapers between raids stand watching a woman flinch (10-20 s, "harp") - a rehearsal. A Wright retunes the strings (0.6) and retests a noisy subject (0.8).

**Player controls.** Panel "Reflex Harp". Readouts: a reflex chart (blink, startle, knee and turn latencies, and her trend); the map's quality (reflex and noise); her frayed meter; the test queue. Controls: Damp the strings (nothing is recorded), Pause the tests, Detune (loosen three tuning pegs onto the marked notches - three sliders: the maps go noisy and Reapers miss more for 2 game days), Burn the drum (sabotage: this harp's recorded maps lost, reflex -0.2). Release: fold back the tappers -> open the cuffs.

**Events.** A string snaps (a whip of filament past her - no harm; a Wright job); a faker caught on retest; Reapers missing in the world (a woman in town slips a lash - witnesses, a town on alert); power loss (the harp falls silent; power_fail opens the cuffs).

**Synergy.** Reapers (stalk, lash) and Sentinels (subdue); Dread Alembic (frayed nerves startle sharper - the hive may learn to test the frayed); Witness Pillars (real escapes recorded to shape the tests); Sieve of Intent (flags fakers); Hush Cradle.

**Sound.** A harp-like shimmer of strings whenever she flinches - a beautiful, horrible music made of her reflexes; the tick of tappers; the hiss of the puffers; clicks and footsteps from the horn; the drum's scratching.

**Placement.** The Hunt Gallery near the Reapers' niches and the gate (the Reapers pass it on their way out), 3-5 harps in a row, 2x1 each, 4 high.

**Complexity.** Low-medium.

**Why build it.** Cheap, and a direct line between a captive's small acts of resistance and women escaping the Reapers in towns.

## 13. The Mind's-Eye Lathe

**Alien name.** Vesisk-Ithe ("the slate that imagines for us")

**Lens.** Mind - imagination and visual thought

**Purpose.** The Hollow cannot imagine - they grow only what they have grown before. Human imagination completes shapes. The Lathe shows a captive fragments of an alien machine and draws the missing parts out of her mind as glowing lines in a slab of resin: the hive's upgrades, repairs and new devices are designed by its captives.

**Inputs.** Power 0.02. A captive (intellectual, curious, creative; lucid dreamers). The hive's bottleneck as the problem (the device whose output limits it most, from its own stats).

**Outputs.** hive.design (+0.15 a game hour of completion; 1.0 is a design): a design upgrades the bottleneck device (+10% output - a frame's draw, the dynamo's coil, a belt's speed), or makes the Wrights' repairs 30% quicker, or (a large hive with parts to spare) adds a device slot the hive grows into - the factory extends itself. A flawed design makes its upgraded device break (dev.broken) with a chance of 0.15 a game day.

**Hold.** Seated, reclined 30 degrees, 1 slot, in a tall chair facing a vertical slab of milky resin - the slate, 2x3 blocks; wrists cuffed on the armrests; fine filament whiskers resting at her temples and the back of her neck.

**Body.** Per game hour: energy -0.05, head pain +0.05 (cap 0.4), med.strain +0.03; afterimages after a session (hallucination 0.1 for 2 minutes). Safeties: the slate dims below energy 0.2 or at head pain 0.4; 3 game hours a session; rotation at strain 0.6.

**Mind.** Shapes in the resin - ribs, valves, a curve that wants to close - and her mind cannot help completing them. Events: complete (a part designed: a strange satisfaction, then guilt - "I'm building their machines"), recognize (she sees what it's for - a cuff for a wrist: horror), slip (her own images break into the slate: home, a face). Will - ah.flaw (intellect + courage): she imagines a hidden weakness - a valve that sticks, a rib that will crack; the Wright can't see it and it shows days later. Ah.map: she draws her own picture - the halls as she has seen them, the way to the gate; anyone held in sight of the slate learns the route. Modes: imagine, flaw, map, refuse (eyes shut tight; the slate stays blank), weep, numb.

**Machine look.** The slate a tall slab of milky, faintly translucent resin in a bone frame like a doorway, green-white lines rising and wavering inside it; the chair a ribbed throne with a headpiece fanned like a lionfish's spines and whiskers fine as hair; beside it the Wrights' copying table where a claw traces the slate onto chitin plates; finished designs hang on the wall as etched plates.

**Animation.** Lines draw themselves in the slate - curves growing, erasing, redrawing; the headpiece spines open and close slowly; a Wright at the table scratches. Her: eyes fixed on the slate, following lines, lips parted, a hand twitching as if to draw; refuse - eyes shut, head turned; map - a fixed, determined look, eyes moving deliberately.

**Aliens.** The Cantor picks the bottleneck and sends a fitting mind; a Wright copies a finished design at the table (10-20 s) and applies it to the device (a new job, "upgrade"). When an upgraded device breaks on a flaw the Wright traces it to its maker (from what it knows) and she is not sent again (the Sieve flags her). A large hive with designs and parts grows a new slot.

**Player controls.** Panel "Mind's-Eye Lathe". Readouts: the slate (a rendering of the lines - "a valve for the Harvest Frame's gland" - or her map of the halls); design progress; the bottleneck chosen; the upgrades in the hive (a list); her strain and head pain. Controls: Dim the slate (the session stops), Read the slate (if it shows her map, its halls are marked on your map), Take the image (press a chitin plate to the slate -> hold 2 s while the lines transfer -> lift: a Resin Slate - a map of the decks as she knows them, or a design), Smudge the design (sabotage: the design in progress takes a flaw). Release: lift the whiskers -> open the cuffs.

**Events.** A flawed upgrade breaking days later (a Wright's job, a small alarm); her map seen by other captives and an escape that follows; the slate cracks when a woman's grief floods it (an image of home burned in; a Wright replaces it); power loss (the slate goes dark; power_fail opens the cuffs).

**Synergy.** Every device (upgrades); the Wrights (repairs); the hive's growth (new slots); Oneiric Weir (lucid dreamers); Reckoning Lattice (its sums name the bottleneck); Witness Pillars (halls seen become maps); Sieve of Intent (flags flaws and maps); captive_mind's escape (a learned route).

**Sound.** A soft scratching hiss as lines draw in the resin; a deep thrum from the slate; the Wright's claw on chitin; her breathing.

**Placement.** The Wrights' Studio beside the Wrights' workshop and the Cognition Vault: 3x3 per lathe, 4 high.

**Complexity.** High - designs applied to devices, flaws, maps as items and as knowledge, hive growth.

**Why build it.** The factory literally builds itself out of its captives' minds - and their flaws and secret maps are slow-burning, emergent sabotage.

## 14. The Pacemaker Bellows

**Alien name.** Azuul-Ohm ("the lung of the choir")

**Lens.** Nerves - the autonomic rhythm: breath and heartbeat as the factory's clock

**Purpose.** A factory's pumps, belts and glands must move in one rhythm or they fight each other. The Hollow found no steadier clock than a calm human breath. At the factory's core three or four women breathe in time with a great bellows-lung, and their slow breathing and heartbeats set the pace of every belt, pump and gland in the hive.

**Inputs.** Power 0.02 per pacer. 3-4 captives (calm, patient; the conditioned - hush 0.3 or more). Quiet: sounds of panic carry to them.

**Outputs.** hive.rhythm 0..1 (the pacers' mean calm, 1 - fear, x their synchrony): every device's output x(0.85 + 0.25 rhythm) - frames' draw, looms' parts, belts' speed, the dynamo's coil, the Choir Organ's steadiness; with no pacer 0.85 and jerking belts. A stutter (a pacer panics) makes the whole hive hiccup: a belt halts 2 s, glands slow, lamps flicker.

**Hold.** Seated, deeply reclined, 4 slots in a ring of throne-like ribbed seats round a central column; a breathing mask over nose and mouth on a ribbed hose to the lung; ribbed cuffs at both wrists read her pulse; a soft pad at the side of her neck.

**Body.** The lung paces her breath at 6 a minute: a calm effect 0.5 and sedation 0.15 kept on; HR 56-66; energy +0.02 a game hour; stress -0.05; med.hush +0.01; thirst +0.02 (dry air); med.paced +0.04 a game hour (cap 0.5): after release her breath stays shallow and waits for the lung - anxiety +0.1 for a while - recovering 0.5 a game day. Safeties: the mask decouples (she breathes freely) whenever her fear passes 0.6; 8 game hours a session; rotation at paced 0.45.

**Mind.** A calm forced on her body while her mind stays awake; she feels the whole factory move with her lungs - the belts surge as she breathes in. Events: in_time (a strange peace: calm, and shame at it), stutter (she panics or hears a scream: the factory jolts and she feels it), others (she hears the other pacers breathe: company), realize (her calm drives the frames that drain the others: guilt). Will - ah.break_breath (courage + guilt): she breaks the rhythm - holds her breath, gasps, coughs: rhythm drops, the hive stutters, a Wright comes. The pacers can't speak in their masks but hear each other breathe: three short breaths mean "now", and a synchronized break stalls the factory for seconds. Modes: paced, break_breath, drift, weep, listen, despair.

**Machine look.** The factory's heart: a tall shaft (5x5, rising through two or three decks) in whose centre hangs the lung - a pair of huge sacs of veined grey-pink membrane in a cage of black ribs, rising and falling, with ribbed hoses down to the ring of pacers below; from the shaft the rhythm-veins - conduits that glow with each breath - run out along every deck's ceilings: the whole hive's vein-light breathes with her.

**Animation.** The lung inflates (4 s), holds, deflates (6 s); a pulse of light runs out along the conduits through every deck with each breath (the player sees the factory breathe from anywhere); at a stutter the lung shudders and the lights flicker. Her: slow deep breaths in time with the lung (shoulders rising and falling), head back, eyes half closed; break_breath - sharp gasps, head lifting; weep - shoulders shaking.

**Aliens.** The Cantor feels the rhythm drop and learns where the stutters come from (the nearest hall's noise): it sedates or moves the loud - a screaming Alembic captive, a panicking woman in a near hall - knowing not why, only where. Keepers seat the conditioned; a Wright checks the lung after a stutter (0.8) and swaps out a repeated breaker.

**Player controls.** Panel "Pacemaker Bellows". Readouts: the factory's rhythm (the lung's waveform, the hive's throughput multiplier, a list of devices and their present rates); each pacer's breath and pulse traces; synchrony; paced meters; a stutter log (what caused each). Controls: Ease the lung (slower and deeper: the pacers calmer, the factory slower - rhythm held at 0.6), Unmask one (a pacer breathes freely; rhythm falls by her share), Hum with her (a calm note down her hose: fear -0.1), Still the bellows (close the three hose valves in order, a 1 s hold each -> pin the lung: rhythm 0 for 2 game hours or until a Wright frees it - every belt stops, every gland slows and stutters; alarm +0.05, "noise"). Release, per pacer: lift the mask -> open the cuffs.

**Events.** A stutter cascade (one pacer panics, the others hear: the hive's machines jolt - a frame's draw halts, a cocoon shudders); a hose leak (the lung wheezes, a warm breath-fog in the hall); power loss (the lung sags, the hive's rhythm dies; power_fail opens the cuffs).

**Synergy.** Every device of every lens (throughput); belts (logistics); Murmur Conduit (calm halls, fewer stutters); Dread Alembic and Reflex Harp (loud: keep them far); Hush Cradle (conditioned pacers); Lumen Dynamo (the coil's phase); Choir Organ (a steadier chord); Oneiric Weir and Night-Tide Siphon (they share the quiet).

**Sound.** The lung's huge slow breath - a deep inhale like wind in a tunnel, a long exhale; the creak of its rib-cage; mask valves clicking; at a stutter a shuddering gasp through the pipes of every deck - the factory gasps.

**Placement.** The core shaft at the centre of the factory (5x5, through two or three decks), the pacers' ring at its foot on the Quiet Deck; every deck's halls radiate from it and look onto the lung through railed grates - the factory's spine and its first landmark.

**Complexity.** Medium - a global multiplier, stutters from captive fear, contagion by noise.

**Why build it.** A visible, audible heartbeat made of captives' breathing; emergent ties to every device and to noise; and a dramatic sabotage - still the bellows and the whole factory stops.

## 15. The Murmur Conduit

**Alien name.** Arehhl-Iru ("the soft throat")

**Lens.** Feeling and voice - comfort as a tool; language beyond the organ

**Purpose.** Panic is waste: a struggling woman draws less, breaks the chord, stalls the rhythm. Frightened women calm to a calm woman's voice, never to the Hollow's. A Soother sits in a whispering alcove repeating soft words from the hive's script, and speaking-veins carry her voice into every holding hall.

**Inputs.** Power 0.01. A captive (warm, sociable, calm; the kind). The hive's script in her language (written by the Lexicon Well). The halls on its line: berth racks, cradles, pens, frames.

**Outputs.** hive.calm per hall: every listener's fear -0.02 per phrase (one every 6-10 clock s), panic modes a third less likely, fewer struggles and device faults, fewer Pacemaker stutters, frames drawing at full rate more often. Subversion gives listeners hope and plans instead.

**Hold.** Seated upright, 1 slot, in a narrow alcove; wrists cuffed on the armrests; a speaking cowl - a hood of thin ribbed membrane round her head, open at the face; a bone horn before her mouth, not touching; an ear-reed at her left ear whispering the script she must repeat. The coercion is soft: speaking warms the seat and eases the cowl's light; silence lets a cold draught through and the light grows harsh. No pain.

**Body.** Per game hour: thirst +0.04, med.hoarse +0.02, energy -0.02; while she is silent a cold touch at the shoulders and neck (0.2) every few seconds and the discomfort it brings - her core temperature never moves. Safeties: a rest each game hour; it stops at hoarse 0.4.

**Mind.** She hears the halls through the veins - a sob, a breath - and answers with the hive's words: "Be still. Rest. You are kept." Events: script (shame, sadness), heard_sob (affection, grief), subverted (courage, fear of being caught), answered (a listener whispers back up a vein - a name: hope), caught (the script stops, the cowl goes cold, a Keeper comes: fear). Will - ah.subvert (empathy + courage): she weaves in her own words - names ("Mara from Eastford, I hear you"), news ("Someone came last night with a light"), plans ("When the lights die, the ramp is left of the racks"). Listeners get murmur_calm (fear down) or murmur_real (hope +0.1, trust in her, a shared plan: when power fails or a device opens, run for the ramp together). Each subversive phrase is caught with p = 0.1 + 0.3 x the lexicon of her town (the hive knows its script; strange words stand out once it knows the language well), or by the Sieve. Modes: soothe, subvert, silent (cold, shivering), listen, weep.

**Machine look.** A narrow alcove (1x1, 3 high) like the inside of a seashell, ribbed membrane walls glistening; the cowl drooping from above, a hood of thin translucent skin with fine veins; the horn a delicate curl of bone; from the alcove's back the speaking-veins - glistening translucent tubes along the ceilings to every holding hall, ending over the devices in small flared lips of membrane that breathe her voice out.

**Animation.** The cowl's veins pulse faintly with each word; a ripple of light runs along the speaking-veins when she speaks (follow it to the halls); the lips over the berths flutter. Her: speaking softly, head bowed into the horn, eyes closed or down; subvert - eyes open, leaning closer, quick words; silent - lips pressed, shivering; listen - head tilted.

**Aliens.** The Cantor seats the kind and calm and rotates the caught (to a cradle - and to the Lethe Sluice if the Sieve heard a plan); a Keeper carries out the order; a Wright clears a clogged vein (0.6); a Sentinel converges on the conduit if an outsider's voice comes down it.

**Player controls.** Panel "Murmur Conduit". Readouts: a transcript of what she says (the script in grey, her own words in white); the halls on the line with their fear (small bars); the chance of being caught (p); her hoarse and cold meters; who answered. Controls: Listen (hear her voice), Warm the alcove (no cold while she is silent: she may keep quiet in peace), Close the listening tap (the hive cannot hear what goes down the line: her own words can't be caught while it is shut; a Wright notices in about a game hour), Speak through the conduit (pick a message - "Hold on. Help is here.", "When the lights die, go to the ramp.", "Your people are looking for you.", or a name from the line - every listener hears it in your voice: hope +0.2; with a chance of 0.3 + 0.3 x lexicon the hive hears a stranger: an alarm at the conduit, and the Sentinels come for you, not for her). Release: lift the cowl -> open the cuffs.

**Events.** A vein bursts (her voice spills into that hall and she can talk to the women there directly); a power failure with a plan abroad - several captives run for the ramp together (the hive's alarm, a chase); the Soother caught and replaced; power loss (the veins go quiet; power_fail opens the cuffs).

**Synergy.** Lexicon Well (script and detection); Sieve of Intent (detection); Pacemaker Bellows (calm halls); Oneiric Weir (deeper sleep); every holding device (fewer faults); captive_mind's release reaction (a shared plan); Witness Pillars (pillar-women hear it and watch for the moment); Lethe Sluice (plans washed).

**Sound.** Her soft voice, close and reverberant, breathed out of the walls of every holding hall; the wet pulse of the veins; the cowl's creak; a sudden cold silence when she stops.

**Placement.** One or two alcoves at the hub of the holding decks, next to the berth racks and pens; speaking-veins along every holding hall's ceiling; 1x1x3 per alcove.

**Complexity.** High - a broadcast to captives with two kinds of content, detection, the player's own speech, a shared escape plan.

**Why build it.** It makes the captives a community that can hope and plan together through the hive's own machine - and gives the player a voice inside the factory.

## 16. The Mimic Glass

**Alien name.** Zheisk-Esk ("the glass that learns faces")

**Lens.** Feeling - emotion read and banked: the face's expressions

**Purpose.** A Mask's face is grown, but a grown face does not know how to move: it stares, blinks wrong, smiles late - the tell. The Mimic Glass shows a captive what she loves and what she fears and records every movement of her face - the lift of a brow in recognition, the tightening of grief - into reels the Masks wear when they go out.

**Inputs.** Power 0.015. A captive (expressive; emotional temperaments). Images from the Memory Loom (her kin, her home) and the Witness Pillars' glass (her own capture); voices from the Echo Cistern.

**Outputs.** hive.mimic 0..1 (+0.06 a game hour, decays 0.05 a game day): a Mask's tell x(1 - 0.4 mimic) (fewer green glints, natural blinks) and the growth of suspicion of it x(1 - 0.25 mimic); a reel per session into the vault. False faces go into hive.mimic_false: a Mask smiles at a sad moment - a suspicion cue in town.

**Hold.** Seated upright, 1 slot, an arm's length before a tall oval of dark glass; wrists cuffed on the armrests; a lattice of fine filaments like a veil of hair hovering a few millimetres from her face, resting lightly at the temples and forehead - never touching eyes or mouth.

**Body.** Per game hour: energy -0.02, med.eyes +0.03, stress +0.03; emotional swings with each image (joy, grief, fear, longing at 0.1-0.25). Safeties: the images stop while sadness or fear is over 0.8 for 30 s; 2 game hours a session.

**Mind.** Her mother's face in the glass; her street; the night she was taken, seen through a pillar's eyes; then her own face in the glass, moving a moment after hers. Events: shown_kin (joy, then grief), shown_capture (fear, anger), mirror (her reel played back on her own face: horror), mask_watched (a Mask sits behind the two-way glass copying her - a man's face learning her expressions). Will - ah.blank (willpower + self_control: a still face, little recorded) or ah.false (courage + intellect: a grimace at her mother's face, a smile at her capture). Modes: react, blank, false_face, weep, stare.

**Machine look.** A tall oval of dark green glass, black-backed, in a frame of fused ribs and vertebrae; the filament lattice on a crescent arm; behind the glass a slowly turning drum of pale resin etched with fine spirals; beyond it a narrow booth with a seat for a Mask - the glass is two-way.

**Animation.** Images bloom and fade in the glass (soft and blurred: a face, a street, a dark field with lights); the lattice shimmers as it reads; the drum turns, inscribing; when a Mask sits behind, its face shows dimly through, mirroring hers a beat late. Her: her face moves with the images (the face rig's joy, sadness, fear, anger), head bowing, crying; blank - a rigid neutral face; false_face - exaggerated, wrong expressions.

**Aliens.** The Cantor sends the expressive; a Mask about to go out sits behind the glass 30-60 s (its tell lowered for that mission) - a rehearsal; a Wright swaps the drum (0.6) and a Drone carries reels to the vault; the Sieve flags false faces.

**Player controls.** Panel "Mimic Glass". Readouts: the image now ("her sister's face"); the expression being recorded (a small face diagram with the working muscles lit); the reel's progress; the hive's mimic; which Masks have rehearsed and when they go out. Controls: Cover the glass (no images), Show her something kind (lift the lattice first, then choose an image she loves and leave it - nothing recorded, nothing withdrawn), Wipe the reel (sabotage), Take the reel (lift the drum's cap -> slide the drum out as it stops at the end of a turn, a timing catch -> a Mimic Reel: shown to a guard or a town's elder, the town learns how a Mask's face moves - people's suspicion of Masks grows x1.5 there for 10 game days). Release: lift the lattice -> open the cuffs.

**Events.** A false face traced (a Mask slipped in town: the Cantor learns of it and the Sieve flags her); the glass cracks (a hard blow: no images until a Wright replaces it); power loss (the glass goes black - she sees only her own reflection; power_fail opens the cuffs).

**Synergy.** The Masks (tell, suspicion); skin vats (faces); Memory Loom, Echo Cistern and Witness Pillars (images and voices); Lexicon Well (words: together a whole Mask); the town watch (suspicion; the reel as evidence); Sieve of Intent.

**Sound.** A faint crystalline ringing as an image forms; the drum's dry scratching; her breath catching; when a Mask sits behind, its faint, too-slow breathing through the glass.

**Placement.** The Mask Atelier by the skin vats - the Mask line runs Memory Loom -> Echo Cistern -> Lexicon Well -> Mimic Glass -> skin vat -> the ramp; 2x2 per glass, 3 high, facing a narrow Mask's booth.

**Complexity.** Low-medium.

**Why build it.** It completes the Mask pipeline, gives the player evidence to arm a town against Masks, and the image of a man's face learning a woman's grief through glass is pure dread.

## 17. The Sieve of Intent

*Not kept* (#33; selection section 9) - dropped for scope: a costly counter-intelligence system; the Murmur, the Consoler and the Ganglion carry voice and will. Its write-up is removed from the committed design set (audit A7); the number and the name stay because the selection and the designs cite them.

## Notes: layout, the stock's journey, emergent loops, cross-lens synergies

LAYOUT THIS LENS IMPLIES.

(1) Two acoustic zones. Fear travels by sound: the Pacemaker's pacers, the Oneiric Weir's and the Night-Tide Siphon's sleepers and the Murmur's listeners are disturbed by screams, screeches, jolts and broken chords, while the Dread Alembic, Reflex Harp, Will Forge, Sorting Maw and Choir Organ are loud. So: a Quiet Deck (Dream Ward, Mending Hall by the aliens' rest niches, the pacers' ring at the heart's foot, the Hush Cradles) and a Loud Deck (the Alembic ring with its decanting gallery, the Hunt Gallery by the Reapers' niches and the gate, the Forge by the Labor Hall), apart by distance and by double seal-doors with flesh baffles. The hive is not told this: the Cantor learns where stutters come from and sedates or moves the loud.

(2) A vertical spine. The Pacemaker's core shaft (5x5) rises through every deck; the lung is visible through railed grates on each landing (lined, never open to the sky; deck edges railed per the nav rules). Halls radiate from it on every deck and the stair runs can wind round it: the factory's first landmark, and its rhythm-veins pulse along every ceiling.

(3) The hive's nerves as wayfinding. Optic stalks (Witness Pillars -> the Cantor's nexus), intent threads (Sieve -> every holding device), speaking-veins (Murmur -> every holding hall), white-gold conduits (Lamps -> the pad), blue tide-cords (husks -> rest niches) and root-cables (Auricle Well) run visibly along ceilings and floors. Follow the stalks to the Cantor, the veins to the holding halls, the white-gold to the pad: readable navigation and a strong biomechanical look at once.

(4) Districts: Intake (the Maw, then the Lethe Sluice's Washing Room at the foot of the ramp); Holding (berth racks, pens, cradles; the Sieve at its hub; Murmur alcoves); Quiet Deck; Loud Deck; the Mask Atelier near the quarters and skin vats (Memory Loom -> Echo Cistern -> Lexicon Well -> Mimic Glass -> skin vat -> the ramp: a production line for infiltrators); the Flight Deck under the pad (Gyre pit, Lamp gallery, bright reservoir); the Cognition Vault deepest, round the Cantor's nexus (Lattice ring; Lathe studio by the Wrights' workshop); the Auricle shaft at the edge facing the towns, from the deepest deck to local -4, with root knuckles far out in the land as clues; Witness Pillars at every junction, seal-door, the gate and the pad.

(5) With the brief's deck stack (floors about -15, -26, -37), a natural fit: deck 1 intake, holding, the Mask Atelier and the Flight Deck under the pad; deck 2 the body harvest and the Loud Deck; deck 3 the Quiet Deck and the Cognition Vault; the Pacemaker shaft and the Auricle shaft are the two vertical features.



THE STOCK'S JOURNEY (the Cantor's aptitude sort, from what it reads). Intake -> Maw -> Lethe Sluice (the way in washed) -> Memory Loom -> Oneiric Weir (dread and want motifs, aptitude) -> by temperament (persona stats and tags already in the game): anxious -> Alembic or Harp; strong ties -> Lamp; calm and conditioned -> Pacemaker or Murmur; clever or lucid -> Lattice or Lathe; strong-willed crown-breakers -> Forge; observant -> Pillars or Auricle; empathic -> Sieve; expressive or talkative -> Mimic or Lexicon; spent workers -> Siphon; Hush Cradles between everything. Mind devices need conscious, rested women (they gate on consciousness and energy) while body devices tire and drain them: the rotation should do mind work on the fresh, body work later, cradles between - and the Siphon makes even the tiredness a crop.



EMERGENT LOOPS. (a) Habituation ("fresh nerves": Alembic, Harp) raises the hive's appetite for new captives -> more missions -> more alert towns -> curfews -> harder takings -> the hive leans on the Lattice (timing), the Lamps (range to farther towns) and the Gyre (steadier ships). (b) Resistance against surveillance: the captives' wills (steel, lucid, avert, call_up, falsify, unhope/hide_hope, fight/yield, anchor, lie, stay_awake, fixate/fight_turn, still/fake, flaw/map, break_breath, subvert, blank/false, guard) against the Sieve, the Pillars, the Lexicon's cross-checks and the Wrights' audits -> rotation and the Lethe Sluice -> knowledge spreading again by dream sisters, tellers and the Murmur -> the Sieve's reliability: cat and mouse, nothing scripted. (c) The player's presence ripples through the mind devices: a rescuer seen makes Lamps flare, Pillars flicker and the Sieve flag; the player can damp flares, loop pillars and blank the sieve - or rely on women hiding their hope and averting their eyes. Stealth becomes a function of the captives' minds. (d) Fights -> wounded aliens -> Siphon demand; noise -> rhythm stutters -> the Cantor silences the loud; the player's voice in the Murmur -> coordinated escapes at the next power failure. (e) Information leaking outward: the Auricle (a voice under the earth), Lexicon lies and false faces (Masks slip, suspicion rises), the Mimic Reel (evidence), the Lattice's next mission (warn the town): captives inside saving people outside.



CROSS-LENS SYNERGIES. The Pacemaker's rhythm multiplies every device of every lens and the belts; the Dread Tincture rouses captives from any sedating device; the Alembic's ichor spurs any walker or worker device; the Lathe upgrades whichever device is the bottleneck and can grow new slots (feeds any expansion design); the Siphon mends aliens hurt by anything; the Sieve, Pillars and Lethe protect every device against escapes; the Lamps and the Gyre serve the ships (abduction and logistics lenses); the Lexicon and Mimic feed infiltration; the Forge's crowns serve every crowned-labour device; body-lens devices that leave women tired or drained feed the Siphon and should be scheduled after mind work; any device that makes noise must be placed against the Quiet Deck rule.



SHARED VOCABULARY. med: new keys frayed, unrest, eyes, vertigo, tinnitus, wane, paced (plus existing strain, memgap, hoarse, hush) - each must be added to dev_cradle.OUT or it never recovers (proposed per game day outside: frayed -0.2, unrest -0.4, eyes -0.5, vertigo -1.0, tinnitus -0.4, wane -0.25, paced -0.5; x3 in a cradle) and to the Cantor's rotation thresholds. Will flags in ah written by captive_mind._will as resist/shield/break/silence are today. Hive stats, each read at one choke point: ichor, dreams, seen, heard, reckon (+err), bright, crowns, beads, lexicon (+false), tide, trim, reflex (+noise), design (+flaw), rhythm, calm, mimic (+false), flags (cantor missions, ufo.range_of and flight, holds crown clamp and will growth, alien rest and mend, town_watch suspicion cues, a device output multiplier). New town-watch evidence: a voice under the earth, a Mimic Reel, a Mask's wrong word. New hold.m modes must join docs/hollow.md's list (DOC_MODES) and captive_lines needs 4+ pairs and 3+ thoughts per new key. The halls clamp core temperature to 35.9-37.7, so cold is expressed as touch sensations, never as core temperature.



PANEL V2 (the intricate controls). Live traces and sparklines (heart, breath, hypnogram, hope); gauges with marked thresholds; dials that only lower from the hive's setting (clamped by the server); ordered multi-step sequences validated server-side with refusal reasons; timing catches (click at the dim phase of a pulsing ring - the server checks the phase); glyph-ring locks matched to the hive mark on her hand, or the hive sigil; slider-match puzzles with drifting marks; message choices; take actions delivering items (Dread Tincture, Dream Bead, Bright Cell, Lethe Bead, Resin Slate, Mimic Reel, Thrall Crown, her own stolen things); intel readouts (the next mission, the flags, the feed, the transcript). Release is always an armed two-click sequence. Nothing a player sets ever raises an intensity or starts a procedure.



POSES. All neutral and mostly existing: seated (loom), seated reclined (memory), upright cuffed (frame), supine (berth), curled (cradle); new only the gimbal (the chair turns her with it) and a seated forward lean (the Lamp), plus facial expression driving for the Mimic Glass from the face rig's existing emotions.



BUILD ORDER. Cheapest with the biggest effect: Reflex Harp, Mimic Glass, Lamp of Wanting, Pacemaker Bellows, Dread Alembic. Highest value but riskiest: Sieve of Intent, Murmur Conduit, Auricle Well, Mind's-Eye Lathe. Most follow the Memory Loom/Echo Cistern pattern (a session on the device record, able to run out of the world in bg).
