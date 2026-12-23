# The Grading Carousel - design (d3-carousel; first builder, main machine, Dec 23)

Ithaerek-Varr, "the turning that weighs". A design on paper: nothing here has been run. Numbers marked (plan) are binding; the rest are mine.

## 1. The machine as one organism

**The verb: it turns.** Everything else holds, feeds or reads the wheel.

* **Silhouette at 30 m.** A black disc, one pale mast through its middle, six jointed forelegs folded over it like a praying insect's. Not a
  roundabout: no poles, no canopy, no roof ring that runs all the way round. Disc about 5.9 m wide, plates on r 2.6 (see 7.1), mast 5.2 m.
* **The spine.** One `spineColumn` from a root mass in the floor, up through the wheel's hub, into the dome: discs at the foot as wide as a
  person, narrowing to half. It stands still; the wheel turns round it. A slight S above the hub only (below, it is an axle). Its top breaks
  into six shoulders of uneven height (`boneKnot`), each the root of one foreleg.
* **The wheel.** A lacquered shell of overlapping scales (`carapace`/`plates`), hub thick, edge thin, a worn grey track where feet have stood.
  Six ribs run under it from hub to rim and come up at the rim as the six **cradles**: seven short `ribBand` ribs, open outward, at her back
  only, no two rows alike, one cradle mended with a splint and tendon. Between neighbouring cradles a low **bone rail** runs along the rim.
* **The bite.** Round the mast's foot a ring of 36 worn teeth and one curved pawl, a jaw hinged in the root mass, tied by a tendon to the
  capstan (two spars a Keeper can lean on). A 60 degree swing is six teeth.
* **The forelegs.** Upper leg, lower leg, wrist, instrument. Folded they hang over the hub, breathing 2 degrees at .12 Hz. At a rest the legs
  whose plate is ridden unfold to that woman; before the next swing they fold. Six instruments, each a different limb-end: calipers, a cup with
  five glass threads, a horn with a grip bulb on its tendon, a small bell on a pendulum, a lantern pane, a band clamp.
* **It weighs.** The disc dips up to half a degree toward its heavier side (from who is on it). Nobody is told; you see it.
* **Asymmetry and wear.** Mended cradle; one leg shorter and thicker (regrown); feed conduits come in on one side only; teeth worn on the
  biting face; roots over the floor to r 3.4 on three sides, not all round.

| part | what it shows (state) |
|---|---|
| wheel | `k`: which cradle stands at which station; its swing time = how it is driven (1.2 s from the shaft, 3.6 s by hand) |
| pawl | lifts a tooth at a time in a swing; wedged half-way = `jam`; pinned with a bone peg = `lock` |
| capstan | still under the shaft's power; a Keeper leaning on it below torque .3 |
| forelegs | `act`: which stations are testing now; sag when the bank is under .3; all folded when halted |
| glass threads | fill over the lancet rest, as many as the dial asks for |
| bell | swings; clapper bound with sinew = `mute` |
| pane | the schematic (bones, vessels, heart, lungs only) with a heart mark while `pane` |
| weighing disc | a dim light under the feet of a ridden cradle, dark under an empty one |
| rim seam | the machine's one work light, under the edge; dims with power |

Light: three only. The rim seam (state, green, under the edge), the pane (work, small), the mast's vein (life, slow). Contour for 30 m is the
pale mast, the cradles' ribs and the pale edge of the forelegs, because the hall's own light may be any hue.

## 2. The procedure, a chain of causes

**Drive.** `pr.turn` counts swings as a real number. Pace 12 swings a game hour from the line shaft; 4 (a third, plan) when torque < .3 and a
Keeper's hand is on the capstan; 0 with neither. So: Endless Stair jammed -> no torque -> the wheel stops -> a Keeper comes and leans on the bar
-> it creeps. Out of the world the hive is taken to send a Keeper if it has one. Under .05 power nothing turns.

**Her pass.** One game hour (cap, plan). At full pace that is twelve rests: **two rounds of the six stations**. She starts at whichever station
her cradle happens to stand at. A test completes when the wheel swings on. The second round doubts the first; that is the hive's re-test, inside
the same pass, so nobody is ever brought back sooner for having lied (audit F2).

| # | station | reads | her part |
|---|---|---|---|
| 0 | plate | build, hygiene | stands |
| 1 | lancets | blood type, haemoglobin, platelets, plasma, titre, marrow | one hand on the cup, a drop a fingertip |
| 2 | horn and grip | stamina, voice, tone, hush | breathes out long, gives a note back, squeezes the bulb |
| 3 | bell | nerve; teaches `reflex` | a sharp sound behind her; how fast she settles |
| 4 | pane | mind; teaches `anatomy` | a drawing of bones and a heart; what her eyes follow |
| 5 | bander | the band, the census row | a chitin bracelet over her sleeve, removable |

**What a reading is.** truth x (1 - .35 falter) for stamina, voice, nerve (plan). Truth from her own record (economy_minds 8.3).
**What it is worth.** Each test has a confidence: its dials (lancet/5, horn, grip, bell; bell 0 when muted) x rounds (one .75, two 1) x
agreement of the rounds. Under .5 the reading is written as unknown and the allocator reads the mean (plan). One overall `c` is the weighted sum.

**Consequences nobody scripts**
* She holds back the same in both rounds: believed. She holds back in one only: the rounds disagree, the reading loses weight, the hive notes
  `falter`, trusts her entry less, and so knows *less* about her. Its suspicion blinds it.
* A slow wheel reaches four stations of six, once. Which four depends on where she got on. Some women leave as strangers to the hive, and are
  placed as average women.
* A looted bander: newcomers go through unbanded, no census row, nobody can count them.
* A muted bell: nerve unknown, and the Reapers' lessons fade (.1 a day).
* A warned woman does not start. She reads braver than she is, and teaches the hive nothing.

**Economy.** ledger + grade per pass; towndust +.2 per newcomer; reflex +.04 x how much she started; anatomy +.06 when her body type is not among
the last 20; a band from a magazine of 12. Eats torque, .01 power a slot. A fingertip drop is **not** a draw: it does not stamp `med.draw_t`,
or a grading would bar her from being placed at a blood kind for a day, which is the opposite of what the hive grades her for.
**Never touched:** no vital is moved. The horn reads SpO2 and stops at 94 (plan); it never lowers it. Hand ache .15 at most, gone by itself.

**Closed form.** Everything follows from `pr.turn` and the turn she boarded at, so one long step equals many short ones; tests completed in a step
are walked one by one (12 at most a pass). Any faint stops the wheel (plan).

## 3. The verbs (care, sabotage, release, loot only; nothing starts or worsens anything)

| verb | effect | the clue left in the world |
|---|---|---|
| halt (care) | stops at the next rest; every test pauses; her end never moves later | forelegs folded, rim seam dim, "The wheel halted at the bell" |
| mute (care) | no startle; nerve unknown; reflex decays | clapper bound with sinew |
| dials, down only (care) | gentler test, less certain reading | fewer threads, shorter leg reach, smaller swing |
| cloud (sabotage) | her entry is stale; this pass is written stale too | a smear in her ledger line |
| jam (sabotage, empty only) | pawl wedged; a Wright must clear it | amber ember at the tooth, a grinding stop heard at 40 m |
| lock > cuffs > free (release) | swings to its next rest (at most 4 s), pinned; cuffs open; the plate is lowered | peg in the pawl; two cuffs hanging |
| take a spare band (loot) | magazine -1; at 0 newcomers go unbanded | empty pegs on the bander |
| dial override, trip her cuffs, overload | the framework's own | its own |

Every stop makes her stay shorter or leaves it alone. On a halt or lock her pass still ends when it would have, graded on what was read.

## 4. Her mind

Modes (plan): endure, panic, plead, watch, falter, whisper. Three voices each (calm / afraid / angry); drafts, to be cut to the word scans:

* **endure**: "Stand straight. Breathe. It is only a scale." / "It turns, it stops, it turns. I count the stops." / "Weigh me, then. I hope I'm heavy."
* **panic**: "There's something behind me. I heard it swing." / "Not again, not the bell, please, not the bell!" / "Stop ringing that at me!"
* **plead**: "You could stop it. That bar there, you could." / "Please, make it stand still. I can't feel the floor." / "You, with the hands: do something with them!"
* **watch**: "Six arms. Only one moves for each of us." / "It comes down slowly. That's the worst of it." / "Look at it choosing. Like a buyer at market."
* **falter**: "A little less than I have. The same again next round." / "If I'm weak, will it leave me be?" / "You'll get nothing true from this hand."
* **whisper**: "There's a bell at the fourth stop. Breathe out before it." / "Are you there? Tap the rail if you're there." / "Give it less. Both times, mind, or it knows."

Will: `falter` (score .7 resist + .3 will + .2 courage; .15 out of the world, plan). Events: lancet, bell, band, gate (plan); mine: `bell2` (a strike
she expected: small fear, some anger), `still` (the wheel stops and nobody says why), `slip` (caught holding back: she feels the rounds repeat).
**What she knows** changes what happens: whoever has been graded before, or heard the whisper, knows about the bell.

## 5. Scenes I want players to find

1. **The warned plate.** A returned woman tells the newcomer beside her about the bell. The newcomer does not start. Her ledger calls her brave.
2. **The rail.** Plates are 2.6 m apart: hands cannot meet. Knuckles on the shared rail can be felt. Neighbours who stood through a strike together
   carry a tie afterwards.
3. **The hand-turned wheel.** Jam the Stair two decks down: here the wheel stops, a Keeper comes, and six women watch one of *them* do hard labour.
4. **The honest liar.** Two women hold back; one is steady and is believed, one wavers and is noted.
5. **Uncounted.** Rob the magazine and the hive has captives it cannot find in its own list.
6. **The lean.** With three heavy women on one side the disc dips; the pawl groans on that half of the turn.

## 6. The panel

CONTROLS 4.1.1 as written: slot map `ring6`; gauge `pace`; tabs held, machine, hive, tamper, looks; dials lancet, horn, grip, bell; verbs and the
sequence `out`; cosmetics `pane`, `arms`; presets Hive, Cold glass, Ember. Exposure keys lancet, spo2, grip, fear, held_s (the horn has no name of
its own in the framework's list, it is `spo2`). Added within the spec size: a "Two rounds" table (first reading, second, what it was worth), because that
is where a player sees her holding back.

## 7. Open questions and my answers

1. **Ring radius.** CLIENT says 2.15 with station 0 in front; the generator builds 2.6 with slot 0 at blueprint east. The world wins: the model takes ring
   and phase from `tile.g.sc`. The disc grows to 2.95, inside the reserved 3.5. The gallery and the seat table need the same numbers.
2. **Does the server move her?** Yes: `body_at` returns the frame of station `(slot + k) % 6`, so her voice, her reach and her release are where she is seen.
   `g.sc` is made once, at step 0, and stays the ring's reference. To prove: put her in at k = 3 and release her at k = 5.
3. **Where is `mind` read?** The design never says. The pane: it is the one test that shows her something.
4. **`stale:ledger` clouds every rider** (`ECO.sabotage` has no slot). The panel offers it for one woman, so `do_cloud` marks hers itself. If the generic effect
   still runs after it, that is a fault to report in needs.md with a fix (an optional slot), not to copy round.
5. **Nobody reads `study.reflex` yet.** Tell the coordinator (castes: a Reaper's threshold).
6. **`mute` turns a shown state on** and a care verb may not: declare `harsh = {"on": "up", "mute": "down"}`.
7. **"Falter" is caught how?** Rounds differing by more than .12. Checked against a constant .15 out of the world: never caught there, so distance never
   accuses anyone.
