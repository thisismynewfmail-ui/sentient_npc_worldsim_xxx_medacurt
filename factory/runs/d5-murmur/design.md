# Murmur Conduit - design (first builder; decided on paper, nothing of it is built or run)

Verb: it CARRIES a voice. One woman speaks; three decks hear her through the walls.

## The organism (one grown thing, seat to wall)
Silhouette at 30 m (look handbook 6.6): a dark hood and one tall horn bent into the wall, a shepherd's crook, violet rings climbing it.
- ROOT: a root mass in the empty cell at her left (local x about -1.1, z -0.1), `rootFlare` over the floor to 1.4 x its base; it grows over the anchor block (`stool`) and carries the seat (SEATS 'chair', .46, pad not `flesh`) and a foot rail.
- SPINE: `spineColumn` from the root up behind her left side, an S leaning into the wall; the cowl's ribs and the horn hang from it. Taken away, the machine falls.
- COWL: 5-7 `ribBand` ribs of unequal length (chitin keel, bone edge) fanned from the spine behind and over her, open in front from shoulder to crown. `webbing` only in two gaps BEHIND her: nothing encloses her (audit A3).
  Fixed to the chair's back; it does not follow her head. One rib short and bound with `tendonWrap`.
- HORN: bone; its bell stands 0.35-0.45 m before her mouth, a little below it so her face stays open, and NEVER touches (audit A1). Its neck goes to her left, joins the trunk, climbs the spine and bends into the wall over the cowl: the crook.
- THREE VEINS: at the crook's crown the horn splits into three collared `conduit`s, one a deck, going into the wall at three heights (violet cores #b69cff behind the cartilage). A cut vein hangs slack and dark from its collar on; its bit of `st.cut` is its picture.
  Alternative I had before the handbook appeared: three bells in an arc. Dropped: one crook reads better at 30 m.
- HER: seated upright, legs together, clothed and dry; wrists cuffed on the rests, soles on the rail; face lit from the front by the horn's throat; no light behind her head. Calm dark plate behind her.
Motion: breath (cowl ribs 1-2 %, 7 s) | work (each phrase: the bell swells .3 s, settles 1.2 s, rings climb the horn, .1-.2 s later the collars, then the three veins; `conduits.front('speak', alcove point, 3 m/s)`) | event (every 40-90 s the slack vein stirs, a rib creaks).
State shown: speaking = rings; resting = lit low, still; silence = dark horn; hope >= .5 = the rings turn warm gold; hoarse = rings flutter and break (<= 2 Hz); cut = that vein dark; empty = the bell droops, cowl raised a little.
Light: work = the horn's throat, life = the veins (uInner .1 + .3 talk), state = a pinpoint at the cuffs' lock. All steps through glowStep/pulseStep.

## The procedure, a chain of causes
1. She is put in calm (fear < .4) and with a rested voice (hoarse < .3). The cuffs close; the cowl is down.
2. The hive puts soft words before her. PHRASE CLOCK, closed form: `pr.spk` = seconds spoken, grown by dt x (1 - silence) while she speaks and is not resting; phrase k falls at 8k + jitter(k), jitter a hash in [-1, 1]
   (so 6-10 s apart; the same count for one 1200 s step or 1200 small ones). `st.ph` = count mod 1000. The same function serves `tick` and `bg`.
3. Each phrase: she chooses script or her own words (`hope` flag), says it aloud, the horn swells, the front runs along the veins, `pr.says` holds it, the log keeps it.
4. Each whole vein carries calm: units = voice_q x (1 - .625 hope) x (1 - silence); 0 resting, hoarse >= .6, failing, stopped. voice_q candidate: `(0.6 + 0.8*grade.voice) * (1 - 0.35*(hoarse/0.6)**2)`, less when her own fear > .4 (in the world only).
5. Listeners on decks reached: fear -.02 x q a phrase, a little less anxiety, `calm_b` about .1 for 12 s (calm modes likelier). "Panic a third less likely" is an outcome to MEASURE in the checks, never a scripted number.
   When hope slips: their hope +.02 and a `help` rumour from her (`social.learn`); perhaps a true `door`/`route` she knows, weaker.
6. Hoarse +.08 a gh x (1 - silence) x a dry throat (thirst over ~.2); 0 at rest, a slow recovery while quiet. At .6 she cannot go on: exit "hoarse" to the niche.
7. The hive hears only that the halls do not calm. It reads the `calm` line on whole-veined decks; a full game hour below its want -> `restless_h` -> she is replaced and is asked for less.
   Not counted while the player rests her or the machine is stopped: the player's kindness never costs her.

## Verbs: effect and clue
| verb | does | clue |
|---|---|---|
| water (care) | thirst -.3, so less hoarse per hour; 20 clock min cooldown | her voice steadies: rings stop fluttering |
| rest (care) | one game hour with no script | the horn dims and stays; she breathes out |
| cut (sabotage; which vein) | that deck hears nothing until a wright mends it; noise .2, found +.03 | the vein drops slack and dark; the deck grows restless; the wright comes |
| cowl, free (release, per slot) | seq `out`: cowl up, then the cuffs; freed +.35 | cowl rises on the spine; cuffs open |
| ov_open, ov_push (sabotage) | the common overload; needs it empty | rings climb too fast |
The player can never speak through it. cut picks from the veins still whole ("Every vein is cut." when none).

## Cut veins (works with and without needs.md #1)
`do_cut` only records {deck, by, t} in `proc` and sets the bit in `st.cut`. At the next `work()`: a recorded cut with no hold for its deck gets one through `ECO.sabotage(..., arg=deck)`; a hold on a deck never cut is removed;
a confirmed cut whose hold is gone was mended: clear the bit, event `mended`. `service()` clears the bits at once.

## Her mind: modes and voices (three each: plain, strong, thought)
| mode | hm | she |
|---|---|---|
| speak | speak | the script; a woman who hears herself being useful to it / says it to the one person she can picture / counts the words so as not to mean them |
| hope [flag, defiant] | speak | slips a name, a rescuer, where the lock is / dares it plainly / is afraid she promises too much |
| silence [flag] | silence | gives nothing; "..." |
| hoarse | sag | the voice cracks; asks for water / says the word that is left / thinks of who still listens |
| despair | despair | thinks the words are true now / that they are lies / that nobody hears |
| listen (extra) | listen | the halls answer: a hush, a knock |
| rest (extra) | calm | when the player rests her |
Events beyond ECONOMY's none: answer (a listener calmed; hope, one memory), cut, mended, rest, water, cowl, dry. Will flags: `hope` = her words are her own (bg .1), `silence` = she gives none (bg .1). Hope score .5 resist + .5 kind + .3 hope.

## Scenes to be found
- Cut deck 1's vein: deck 1's women grow afraid again, the Cantor blames the soother, a wright walks the wall to the alcove, mends it and finds the cut: the player's sabotage has cost HER a mark against her; resting her first avoids it.
- Water every twenty minutes keeps one brave woman speaking hope for a whole session: help rumours spread by deck, and freed women below know where the lock is.
- A hoarse soother is replaced by a frightened one, and the halls get worse, not better.

## Open questions, with my answers
- Seat offset from the walls (notes.md, Geometry): measure at 1.92 m with long hair and long skirt; if it clips, seat her about 0.2 m forward and .1-.2 m left, in `body_at`, `seats` and the pose alike.
- Which decks the veins are: bits 0,1,2 = decks 1,2,3. Local-to-world mapping, the `speak` runs' keys and the panel's source for one deck of `line.calm`: not looked up.
- Listeners when she is out of the world: same rule from `bg`/`work` for those who are in it.
