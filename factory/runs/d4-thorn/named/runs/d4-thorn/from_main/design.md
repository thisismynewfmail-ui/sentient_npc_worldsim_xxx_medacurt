# The Fever Thorn (Iraeth-Nai, "the kindling tree") - design of the package (first builder; untested)

## 1. One organism
**Verb: it kindles.** A black tree lights a small, watched fire in her blood and lives on the light.
Silhouette at 30 m: a leaning, twisted thorn trunk 3.6 m high, four crown boughs that rise and hook down like a claw half open, four membrane fans between them, lit only from its own feet (ember seams in the roots).
- **Spine**: one sweep/tubeGrid from the root through the trunk to the crown: r .32 -> .12, twist 1.6 rad/m, an S leaning 5 degrees back over her; ribs RIBBED(8,.15), a knot every .3 m; a pale unbroken bone ridge
  (ribBand with a keel) winds up its back = the contour that must read at night. Four unequal roots arch out to r 2.2 and sink into the floor (rootFlare at each end); one is splinted with tendonWrap.
- **Seat**: the couch grows out of the trunk's front as two buttress ribs that fork round her back; she faces away from the trunk (-z), the trunk at z .6. Backrest from y .38 up. Rib rests for the forearms at x .47. A ribbed foot rail y .28, z -.38.
- **Claw boughs** (2, skinned bone, 3 joints, one glass thorn each with an amber tip): idle hooked high and swaying; at a dose they come down over 10 s to the OUTER side of the upper arm, over the sleeve, hold 2 s, rise 6 s. Nothing else touches her.
- **Canopy**: ~60 leaves in four fans of different size, webbed ribs. Fan = dry moving air, never mist.
- **Bole**: a glass window in the trunk's flank (x .45, y 1.1..1.8) with a coral of fronds in a column of plasma: grey -> gold as the press goes on. The one bright light, half behind ribs.
- **Rack**: a small bone ratchet wheel (x -.55, y 1.2) with six black vials; one tick a vial.
- **Galls of ease**: three ribbed membrane knots on the trunk by her right hand's reach (ridged, irregular knots; never round pairs), one hangs slack when spent.
- **Bind**: a bone pin through the bough's knuckle and a glyph band that glows: the boughs stay hooked high.
What each part shows: ember seams = her temperature (st.tmp), leaf beat = fan, fronds = share of the press done (fr), wheel = vials (vi), gall slack = gall, branch height = dose/bind, bole light = press, all of it dim with the deck's power.
Motion: breath 7 s (the whole crown .5 degrees), work (.5 Hz fronds; .25 Hz fans; .4 Hz embers), event every 30-60 s (one bough unhooks, tests the air, hooks again; a leaf folds). The spine leads, boughs .2 s later, leaves last.
Asymmetry: one crown bough broken short and bound; the fans of four sizes; rack on one side only; one root lifted off the floor by an old floor scale.
Wear: resin runs under the bole, scratches at the rests, a leaf with a mended tear.

## 2. The procedure as a chain of causes
units go up -> town-dust on their boots -> a Wright grinds it into the thorns (`refill`, 1 dust = 4 doses) -> the Cantor sends a well woman (hall, blood and nerves permitting) -> DOSE visit, 6 gh:
 enter -> boughs come down (event `dose`) -> onset .6 gh -> the fever climbs along a closed curve T(h) = 36.9 + 1.4*shape(h) -> embers brighten, deck heat +.05, her mind loosens (mode `fever`, event `fever` at 38.0 with the fan) ->
 at 38.3 the gall's sap acts by itself -> the peak at 3 gh -> it breaks from 4.5 gh, gone by 6 -> out (niche, "primed").
 A dose may turn (2 %): `reaction`: it stops at once, she cools, is barred for good, goes to the arbour.
between visits: titre grows (five days to .5; after a booster three days to .9), seen in the panel's curve.
 -> PRESS visit on her peak day (+-12 gh), 3 gh: line from the sleeve's cuff at the elbow to the bole; plasma out through the fronds and back: serum 3 x titre; med.plasma +.04 a gh; event `press` -> a Wright elutes -> black vials in the rack
 -> a Drone carries them -> units drink before a raid -> Masks' faces last; undosed units come home blighted -> which brings more dust, slower raids: the loop closes.
Lacks: no dust -> thorns empty: no dose, she is sent on (the hall goes cool, deck heat falls). Low rhythm/power -> slower press (the fever itself is hers, not the machine's: care does not weaken). Stilled mid-press -> the column is returned, not kept.
**Closed forms** (one function used by tick, bg, exposure and the panel):
 h = (now - ah.t0)/50;  shape(h) = smoothstep(.3, 3, h) * (1 - smoothstep(4.2, 6, h)); T = 36.9 + 1.4*q*shape(h) - fan_cool - gall_cool; ceiling 38.5; q = dose strength = 1 - .5*flinch at the prick.
 fan by hand or at 38.0: target -.5 C; gall: -1 C, eased over .25 gh; both only ever lower T.

## 3. Verbs: effect and clue
| verb | effect | clue / later sign |
|---|---|---|
| fan | T target -.5; leaves beat harder | rustle; embers dull; her restless head stills |
| gall | T -1; the gall goes slack, 2 gh until it fills | she sighs; the mode leaves `fever` |
| skip | this course waits 3 game days; she goes at the visit's end or now if not dosed | the boughs hook up; the course readout; the serum pipeline (Cantor) drops, he notes it |
| flow (dial, down) | press slower, less load; stay not longer: less serum | fronds pale more slowly |
| latch > pin > glyph | the boughs are bound: no doses until a Wright unbinds | clue: the composite glyph cut in the trunk (three rings read from the root up) |
| drain | doses in the thorns -2 dust's worth | amber tips go dark |
| flood | the session's serum lost | the column clouds, the fronds go grey |
| ret > withdraw > free | plasma home in 15 s, line out, unbound; over 38.5 "carry her" cannot occur, she cools to the hall's band within the hour | column empties toward her; embers go out |
| vials | up to three serum vials | wheel turns back |
| override | spring the chair: all of the above at once, column returned | the machine's fault lamp; needs `restart` |
| ov_open/ov_push | press overload, only when empty | whistle, hall heat |

## 4. Her mind here: modes and three voices each (plain, dry, premodern)
- endure (steady): "I count the leaves. When I lose the count, I start again." / proud: "I have sat out worse than a tree." / anxious: "It put something in me. I felt it go in."
- fever: "Mother, shut the door, the whole street is coming in." / "The orchard at home walked past just now. It asked after me." / curious: "It is my own blood that is burning. The tree only struck the spark."
- plead: "Take the thorn out. Please. I will not run." / bargaining: "One day without it. Then I will sit still for you." / to a captor: "You are cold and I am burning. Does that not trouble you?"
- watch: "The branches move before the wheel does. I am learning you." / planning: "Six vials. A drone comes when the sixth one clicks." / joking: "All this trouble to give a baker a cold."
- struggle: "Not my arm. Not again." / "Let it miss. Let it miss, damn you." (flag flinch)
- despair: "Five days it takes. They know that better than I do." / "There is a sickness in me from every town they went to."
events: dose, fever (at 38.0), press ("It gives it back cold."), reaction (panic), breaking (thought: "There. There, it is going out.").
grove (social): between canopies the fevered answer each other: a dream spoken in one tree is taken up in the next.

## 5. Emergent scenes to find
1. Starve the dust (drain, or no raids): the gallery cools leaf by leaf, women are sent away undosed, raids come home blighted.
2. Fan early: an easier fever, the same titre: kindness costs the hive nothing - only heat; the Cantor never notices, the hall does.
3. Flinchers are dosed weakly; a brave hall makes thin serum.
4. Rescue her at the peak: she talks nonsense on the stairs for an hour, then knows you.
5. Bind one tree of a grove: its women are shared among the others, the pipeline slips a day, the Wright who comes to unbind it is away from a jam elsewhere.
6. On her peak day a fight between Frame, Orrery and Thorn for one woman: the day's one draw.
7. A freed woman with a titre: the hive wants her back (the fit's grade), and her own blood is the town's cure for a blighted face? (only what the code already reads; no new system).

## 6. Open questions, answered
see notes.md "Traps and conflicts" 1-19.
