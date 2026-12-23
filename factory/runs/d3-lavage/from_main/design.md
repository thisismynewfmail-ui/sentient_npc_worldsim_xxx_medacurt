# Lavage Colonnade (Sseithl-Rau, "the cleansing walk"): design, first builder, 09:51 UTC

Status: a design on paper. Nothing in it has been run. It builds on facts read at f43b66c (notes.md); ideas are the first builder's and free to change.

## One organism
A throat of ribs that breathes, laid along the lane, and the women walk through it upright, dressed, untouched.
- Spine: a vertebral rail overhead, z along the lane, at about 2.7 m. From every arch vertebra a pair of flat ribs (ribBand, not ribArch: budget) comes down the inner faces of the hall's own bone pillars and grips them with rootFlare feet. The
  hall gives the pillars; we only grow on them. Between arches: sagging tendon webs, high up, so the lane stays open and readable from 30 m as a row of rib bows with one long backbone.
- Entry gland (z of the anchor): where the light-vapour is warmed: a caged lumen lamp in a vertebral knot, a duct from it along the spine to the five vapour arches.
- Vapour arches 1-5: two nozzles each at shoulder height, a ring of 16 small teeth round a flat dark disc (never a lipped or fleshy opening), aimed past her, not at her.
- Warm arches 6-8 (short variant: the last one or two of four): ember gills in the ribs, fed by the heat artery (CONDUITS.heat).
- Floor: belly scales, staggered plates in one merged mesh sliding under toothed end rollers; a drive knuckle at the entry turns with torque and floor speed.
- Trolleys: four crab claws on the rail, a loop and a sinew cord to her right wrist each. They clamp the running rail only when loaded; empty they hang slack at the entry.
- Whiskers on both kerbs: they lift where the floor feels someone standing still. That is how a watcher learns why it stopped.
Silhouette: long, low, eight bows and a backbone, a slow wave running entry to exit. Colour: matte bone, dark lacquer, pale vapour, three ember arches. Must read in any hall light by shape.

## The chain of causes (every step visible)
Stair turns -> torque on the line -> drive knuckle turns, scales run, rail runs -> her loop leads, she walks at the floor's pace -> vapour arches (lumen-warmed) cleanse per metre -> warm arches -> exit sill -> Carousel or her niche.
- Torque below 0.3: scales stand, they walk it on foot (slower), log `foot`. Sabotage of the Stair is seen here.
- She stands still 3 s, falls, or her consciousness drops under 0.6: floor stops 3 s, the loop goes slack, whiskers lift there, log `still`. A pass gets longer in time but never past her session's end.
- `vent`: nozzles slack, no vapour, the warm arches go on; they come out as foul as they went in until a Wright refills it. Consequence elsewhere: foul stock infects at the needle lines.
- `jam` (empty floor only): a bone wedge between two scales, ember at the drive, wave stops; Wright `unjam`.
- Low power or asleep: gills dark, wave shallow, scales still.

## Procedure in numbers
Session "pass": len / 0.5 + margin (margin must hold three 3 s stops, and walking on foot at about 0.35 m/s). Progress in metres, private per slot. Hygiene += 0.55 x metres under vapour / vapour length, to 0.95; infect -0.1 the same way; warmth
1.1 under the last arches. The same closed form in tick and at a session's end out of the world. `halt` and `floor` call lower_end with the projected finish at 0.5 m/s.

## Her mind: three voices for every mode
- walk: numb count of arches / dry joke about the queue / quiet pride in walking straight.
- stop: plants her feet, "the floor waits for me for once" / shaking, but does it for the woman behind / bargaining for one more breath.
- whisper: plans under the hiss ("while it hisses they cannot hear us") / keeps a frightened newcomer's step / passes on the Sentinels' round.
- endure: shuts her eyes in the dry warmth / hates being cleaned like a tool / thinks of a hearth.
- panic: loop on the wrist, the ribs closing over her in her mind / another says the exit is ten steps on.
First words lavage.enter; events vapour, warm, loop; thoughts; sight.lavage from the hall. PERSONA: she is walked, not washed: nobody touches her, and that is almost worse.

## Emergent scenes to look for in the tests
1. Four stop together: the floor pauses three times; the lane's Sentinels gather; a gap opens elsewhere.
2. Whispers only carry while the hiss covers them (range 3 m, along the line).
3. A slow walker lingers in the warm arches: contentment, and the one behind waits.
4. Stair jammed: everyone on foot, the lane falls behind, the Carousel runs dry of newcomers.
5. Vented lane: women pass and stay foul; later infections on the needle lines (watch her body, not a flag).

## Panel (CONTROLS 4.1.6, table in the plan)
Slot map strip4 with her name, arch 1-8, hygiene, warmth; the arch strip with walkers as tokens; dials vap, air, floor; verbs halt, vent, jam, catch, free; sequences out and group; looks hue and arch.
Clues that must be true in the picture first: `vent` = nozzles slack and no haze; torque low = the drive knuckle stands; jam = the wedge.

## Open questions, with my answer
- Same-time puts: entry marks with a 2 m gap (notes, conflict 2); finished walkers queue at the exit sill about 1.1 m apart; the floor stops before anyone is pushed. Never a teleport.
- On foot for the browser: v = 0 and `d` still grows by pushes: let the client walk her by `d` and hold the scales by `v`.
- Push traffic: integrate `d` from `v` in the client, push on a change of v, on drift and about every 20 s.
- Vent and movement: see notes, conflict 4 (not decided).
- Both variants from one parts(): the arch list comes from g.var; the short one keeps 2 vapour + 2 warm arches (my proposal: the designs do not say).
