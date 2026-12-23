# Drover's Ring - design (first builder, Dec 23)

Read notes.md for the measured geometry and the traps. Nothing here is built or tested yet. Local frame: origin on the ring's floor centre, y up, the console at local z +6.5.

## 1. The machine as one organism
A harvestman hanging in the only daylight below ground, holding six people by the wrist.
- **Root.** Three bowed long bones grow out of the vault round the light shaft (r 2.2, y 10) and meet in a socket at y 7.4, their feet flared into the ceiling, webbed with a thin capsule that breathes slowly while the shaft drives it.
- **Hub.** A bone ball (r 0.55, y 7.0) turning in the socket like a shoulder. Round its waist six clutches: rings of chitin scales, each gripping the root of one arm. A lit seam where ball and cup meet.
- **Arms.** Six spider's legs, 60 degrees apart. Femur up and out (0.5, 7.0) to the knee (2.4, 7.5), tibia down to the tip (4.0, 5.2), a third limb folded back along the tibia. Knees higher than the hub: that is the silhouette at 30 m.
- **Cords.** A soft sinew from each tip to the cuff over the walker's right sleeve, trailing a little behind her.
- **The bar.** For the weakest, the third limb unfolds inward and down and holds a padded bar before her at forearm height.
- **Track.** Two low kerbs of overlapping chitin, worn smooth on the walkers' side, r 3.45 and 4.55. The generator's 1 m rail stands outside them.
- **Pull rod.** From a bone post beside the console a tendon runs up to the hub: the ratchet's pawl and the clutch pin hang on it. It is what a hand can reach, and what the Wright works on.

What shows what: arm angle = `a`, speed = `w`; cord taut or slack = pulling or not; folded third limb or lowered bar = `sup`; raised arm = that woman sits; pawl down = locked; clutch scales open = pin drawn; seam light = driven, dim = shaft starved, amber = jammed; column of light and motes = day.

## 2. The procedure, as causes
1. The line shaft's torque turns the ball (below 0.3 it stops). Pace = the least of the lever, 1.1 m/s and what the weakest walker's energy allows.
2. Walking gives tone: +0.08 a gh to 0.9, at the bar +0.1 to 0.7. It costs energy. The sky by day gives hope, +0.02 a gh.
3. Tiredness makes stumbles. A stumble pulls the cord over 15 kg: that clutch slips (`slip` counts), the boom stops for her, starts again when she stands.
4. Two stumbles in one gh and the hive lowers her bar: it wants tone, not falls.
5. Will makes sitting. She sits, her arm lets go of the ball and lifts, the others walk on. Those tied to her are more likely to sit. With three down the hub is out of balance, its pawl drops and the round stands still.
6. A still round makes no tone. A Keeper comes to raise it, a Wright if it is jammed. Unseen, the hive does it itself after the row's hours.
7. Tone 0.9 or 4 gh: she is walked to her shelf.

## 3. The hole in the spec, and the answer
CLIENT 6.7 puts every slot at `A(t) + s * 60 deg`, sitters too. A sitting woman would then slide along the floor at walking pace. Her place must stay where she sat, and a browser that opens the hall later must know it.
**Answer:** one more `st` key, `rest`: six entries, null for a walker, the world angle (0.01 rad) for a sitter. It is in my own row and nothing pins the key list [checked: registry47_model.json has no `st`]. Goes into needs.md as a change to integration 2.2.
- Sitter: at `rest[s]`, r 3.2, just inside the kerb, facing the light, legs out before her. Walkers at r 4.0 pass behind her. Her arm is raised (knee 8.2, tip 6.9), so the others pass under it.
- Getting up: she stands and waits until her own place comes round, `A + s * 60 deg = rest[s]`, and walks on from there. No jump, spacing always 60 degrees.

## 4. State
`st`: a 0.01, w 0.01, sup, sat, jam, slip, rest. `proc`: exact `a`, `lock`, `pin`, the stop's cause and its end; per slot distance, stumbles, sat since. Laps = distance / 25.13 m.
`a` moves in closed form (w is constant between causes); out of the world nobody sits, so one long step equals many short ones. A push only when w, sup, sat, jam, slip or rest change.

## 5. Verbs
| verb | effect | clue in the world |
|---|---|---|
| Ease her down (care) | her clutch lets go, the arm lifts, the cord pays out, she sits at the kerb | sitters' arms are raised |
| Rest her at the bar (care) | the third limb unfolds, the bar comes under her forearms, half her load gone | someone weak already walks at one |
| Pace lever (care, down only) | the whole round slows; her session ends no later than before | the lever is worn at its slow end |
| Jam the hub (sabotage, empty) | arms stop, seam amber, a grinding stop, a Wright is called | dust and scoring at the pawl |
| Lock the ratchet, pull the pin, open her cuff | pawl drops; scales open, all arms go slack; cuff falls from her sleeve | the tendon runs from the console to both |
| Open every cuff with the sigil | the same for all at once | the sigil's shape in the hub |

## 6. Her voices (plain / strong is written later; these set the tone)
- **enter**: "They have cuffed my sleeve. Not tight. As if they mean to walk me like a horse." | "Six of us and one rope each. Hello. I am {first}." | "Is that the sky up there?"
- **walk**: "Forty paces and the light comes round again." | "My legs had forgotten this. I will not thank them for it." | "Left, right. My father walked behind a plough. This is only a stupider field."
- **sit**: "No. I have walked enough for them today." | "Sit, {name}. If three of us sit, it stops. I counted." | "Let them come and carry me."
- **talk**: "What did you do, before? I kept bees. Badly." | "When we pass the north gate, look at the post. There is a cord on it." | "Walk slower, she cannot keep up."
- **look**: "There. A bird went over." | "It is raining up there. I can smell it." | "I tell the days by that square of light. Today is a grey one."
- **sag**: "I am only walking because the arm is." | "Do not wait for me." | "One more round. Then one more."
- **daylight**: "I saw the sky through a grate. It was only a little. It was blue." **stumble**: "My knee went. The whole thing stopped for it. Strange, that it stops."

## 7. Scenes to be found, none of them scripted
- The strike: one sits, her friend sits, a stranger sits, the pawl drops, silence, six people in the light. Then the Keeper's steps.
- The weak one: two stumbles, the bar comes down for her, and the others shorten their steps because the round does.
- The plan: talkers pass on what they saw at the north gate; the next to be freed knows the order of ratchet, pin and cuff.
- The starved shaft: a stopped Stair below, and the Ring slows, the seam dims, tone falls hall by hall.
- Noon: the column of light stands in the hall for an hour and the sitters choose that hour.

## 8. Open questions, with my answers
- Ring size: LAYOUT's (r 4.0, hub at 7 m) over CLIENT's (r 2.0, 4 m), by integration N-5b. The reserved box becomes r 4.7, y 0..10; the beacons move to y 7.0 and 8.5.
- Does `ease` break "three sitting stop the round"? Yes, on purpose: three eased down stop it too. It only lowers what they give, and the panel says so.
- Entry `energy >= 0.4` is never true out of the world, so an unwatched hive would never fill the Ring: needs.md item 1 has the tested case, the framework fix and the row clause to use until then.
- `hollow_jam` is sent by the kind, once, when the jam begins.
- Night: no column, no hope, the seam is the only light; walkers `sag` more.
