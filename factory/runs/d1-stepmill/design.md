# The Endless Stair (Voira-Esk, "the climb without end") - design.md of the first builder
Nothing here has been rendered or run. Frame: anchor cell's floor centre, metres; drum along local z, climbers on +x facing -x.

## 1. The machine as ONE organism
A long-backed animal lying on its side in the floor, its rib cage open toward the climbers, its heart a drum it cannot stop needing.
- **Spine**: one vertebral column overhead along z (y 3.2 at the anchor rising to 3.6 at the shaft end), sagging a little between stalls, root-flared into the
  gear knot at z -7 and into the anchor's plate at z -0.5. From it the line shaft climbs on to (-1.0, 5.5, -7.0): the spine visibly BECOMES the factory's shaft.
- **Seven rib partitions** hang from the spine (z -6.5, -5.5 ... -0.5): keeled bands from the vertebra down past her shoulder to the floor, with webbing in the
  upper third only, so a climber hears her neighbours and sees a rib. Each differs (seeded): one mended with sinew, one short, one grown thick.
- **Drum**: half sunk, axle (-0.35, 0.05), 36 bone-lipped paddles, tips R 1.28. Six segments, one a stall, each able to stand still while its neighbours turn.
- **Back cowl**: overlapping dark carapace over the far side (covers the socket stools), breathing seams of dull light; a shallow grease trough at its foot.
- **Rail**: one worn bone, 0.5 m before her and 1.1 m above her feet, polished pale where hands lie; two soft sinew loops a stall (she can let go of the rail,
  the loops only keep a hand from slipping).
- **Gear knot** at the shaft end: end ring 36 teeth, pinion 12, bevel 12:10, held in a boneKnot. All ratios true; a player can count them.
- **Silhouette at 30 m**: a black ridge with seven pale ribs and one line of light low along the drum, a rod turning up out of one end.

### What each living part shows (true state, never decoration)
| part | shows |
|---|---|
| drum segment i | w; still when st.stall bit i is set, or jammed |
| seam light along partition i | her stall working (steady .3, a slow swell with her steps); dark when empty; amber ember when her stall is stopped |
| rail loops | slack when nobody is there; drawn up when she holds on |
| gear knot, shaft | the line's torque (1.6 tq); the over-running pawl clicks when this drum is slower than the shaft |
| bone wedge in the gears | st.jam; it leans, trembles, and a Wright draws it |
| crown cable | from the socket over her, swaying with her steps |
| grease trough | st.fault: dry and smoking a little; else a slow film of light |
| whole body | pw low: dim, slower swell; broken: dark, ribs slack; gr: grows from the spine down |

## 2. Where she stands
Feet on a paddle at (0.71, 0.77), upright, a slight lean INTO the climb (o.lean -0.12), hands on the rail in soft loops, dressed, dry, face free; nothing behind her: she could step back
down to the floor if the crown let her. Height differences are taken by the arms (reach solver), not by moving her.

## 3. The procedure as a chain of causes
crown drives -> her legs climb -> drum turns (w eases, tau 8 s, toward share of climbers) -> torque (0.15 x drum dial x tone x grip x will) -> line shaft -> belts 0.4 + 1.0 tq b/s, Carousel, Ring,
Lavage floor, Spark belt. Back again: line nerve low -> grip less -> slower drum; calm low -> she resists -> x0.4 and a crown pulse (8 clock s and 4 real s apart) -> neighbours hear her.
Body: strain +0.07/gh, energy -0.06/gh, feet ache 0.1 + 0.4 strain, warmth and a dry throat (fed at her place). Energy 0.08: her stall stops itself (st.stall bit), she stands on a still step and
is never dragged. Strain 0.6 or energy 0.12: her shift ends, she is led to the Somnarium. A drum with nobody: the crown circuit idles it at w 0.12 if the hive has power (so a jam has something to stop),
and makes no torque.

## 4. Verbs, effects, clues
| verb | class | offered | effect | clue in the world |
|---|---|---|---|---|
| drum (dial 1.0 -> 0.4, down only) | care | always | w and strain rate x dial | the steps slow, the shaft's pawl clicks |
| stopstall "Stop her stall" | care | her stall turns | bit set, she rests, strain stops | ember on her partition, one gap in the drum's rhythm |
| crown "Prise the crown off" | release | her stall still, crowned; hold 2 s | crown_off quietly, thrall_crown to the player | the cable goes slack and is drawn up |
| free "Open the stall" | release | crown off | she steps down, +0.35 alarm if found | the partition's rib swings aside |
| jam "Jam the drum" | sabotage, trap | nobody on the stair | ECO.sabotage jam: brakes over 2 s | wedge in the gears, belts slow over 30 s |
| override "Spring her stall", overload | framework | as the framework says | | |
| unjam, restart | hive only | Wright | | he draws the wedge out |
Release sequence: stopstall > crown > free. Care never lengthens her stay (F4): a stopped stall does not pause end_t.

## 5. Her mind (six modes)
- **climb** [walk]: counting, rhythm, the body going on without her. plain "Step. Step. My legs know it now." / shy: counts under her breath / angry: counts what she is owed.
- **resist** [resist]: plants her feet, the drum carries them down. / proud: "I will be heavy, then." / afraid: resists only when a neighbour does.
- **stumble** [resist], 4 s: a missed step, hands catch the rail.
- **slump** [slump]: stands on a still step, forehead near the rail; relief she is ashamed of, because the others carry her share.
- **despair**: the stair has no top.
- **knock** [talk] (my addition): two knocks on the rib to the left, waits. Answers travel stall to stall; a name learned by knocks is a tie.
Persona: a person whose days are measured in steps, who knows her neighbours by their tread.

## 6. Scenes to find
1. One stops, the others feel the drum grow heavier: her neighbour knocks. 2. Two resist in step: the shaft stumbles, the belts slow, a Drone starts to carry trays by hand. 3. Jam it at shift change, when it is empty: within
half a minute the Carousel is hand-turned and Keepers leave their posts. 4. Turn the dial down: kinder for six women, and the hive notices the torque. 5. Free one and tell the next: she already knows, the tread is missing.

## 7. Open questions, my answers
- Two drums, one shaft: over-running clutch (notes 3). - `needs_power`: True. - Does the jam's 2 s brake run on the server? No: server sets w 0, the browser eases. - Idle drum with nobody: yes, w 0.12, no torque; if a test wants w 0 when empty, drop it.
- Does stopstall pause the shift clock? No.
