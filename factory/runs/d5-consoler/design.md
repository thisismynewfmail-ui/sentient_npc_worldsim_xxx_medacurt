# Consoler: design (first builder; nothing here has been built or rendered)

Content frame (decisions.md rules): an adult, clothed, seated upright beside a machine; nothing is done to her body; the only contact is one soft cuff over her left sleeve at the wrist; the machine's hand never closes and never touches her.
The horror is that the comfort works.

## 1. The machine: one organism
**Verb: it broods.** The hive measured that fear spoils its work and that a frightened woman calms beside someone who holds her hand and hums. It grew the someone, and finished only the parts she would need.
* **Root and spine.** A `spineColumn` rises out of a `rootFlare` at the back wall's foot (x -1.05, z +.35), climbs the wall, curls forward over the bench like a question mark and ends inside the hood. Everything hangs from this one line.
* **The effigy is the end of that spine, not a figure on a bench.** A mass of warm clouded resin (amber, the spine and slow lights visible inside) whose lap has melted into the bench: no legs, no chest or body features (a plain tapering mass).
  Its far side is unfinished: ribs that stop half way, webbing, the resin still running into the trunk.
* **Mantle and hood.** Overlapping dark chitin `plates` down back and shoulder, uneven (three broad, two broken), rising to a hood. In the hood no face: a hollow with ONE ember (#ffb060) deep inside, the warmest light on the deck.
* **What is finely made:** the near shoulder, the near arm, the hand (six fingers of three joints, broad, blunt), the throat. That contrast is the story: fine here, raw there.
* **Throat-reeds.** Seven glass reeds of uneven length at its throat, bound by one `tendonWrap`; they glow with the hum. A kept voice sits as an eighth, violet, darker reed among them: SEEN before it is read on the panel.
* **Bench.** Ribs out of the same trunk, seat .46 m, a foot rail (.20-.24 m high at z -.38: her feet hang otherwise), a chitin wing on her left she may lean against (the effigy's mantle side), an arm rest (left) with the soft cuff.
* **Three asymmetries:** hood leans to her side; one rib of the bench is a re-grown stump; the reeds are bound off centre.
* **30 m:** a hooded, faceless amber mass bent over a small seated figure, half again her size, one ember. Pale contour = mantle edge and spine. **2 m:** lights crawling in the resin, the wear on the arm rest where hands have lain.

## 2. What moves, and what it tells (every motion is a state)
| part | driven by | a watcher learns |
|---|---|---|
| breath of the mass (1 +- .015) | `hum`: .2 + .2 hum Hz | it starts near her quick breath and leads it down: slowing = she is calming |
| reeds' glow, wave from root to tip | `hum`, power | silent = dark; louder for a frightened woman |
| the violet reed lit | `vc` | a kept voice is in use: whose, the panel says |
| hand: over hers / lifted .25 m, waiting | `hand` | lifted = she turned away, or the player lifted it |
| fingers: spread, a small slow fold | `hand` moving | patience: it never closes |
| hood turns to her over 4 s (clamp .6) | occupied | it attends; empty, the hood hangs to the bench |
| violet run up the reeds | `ph` changes | a phrase is spoken through it |
| ember sinks to a thread, flow stops | power < .3, `broken` | dying light; broken: everything frozen, the hand half lifted |
| resin cloud thickens | empty > 60 s | asleep |

## 3. The procedure: a chain of causes
1. The Cantor sees a woman with fear >= .6 (or one to be readied for a donor, pacer or heart turn) and a free alcove on her deck -> an order; a unit brings her; `put`; the cuff closes over her sleeve.
2. She is rigid. The hum starts at `.4 + .6 x fear` (x power). If a voice she loves is kept by the Echo Cistern and a reed of it is grown, `vc` 1: the hum is in that voice.
3. Comfort a game hour = rate x (.5 hand + .5 hum on): fear -.15 (floor .2), stress -.10. `med.hush` +.02 (x .5 plain, 0 silent, x .3 while she turns away), `med.calls` +.02 for the hall's call (same factors).
4. She recognises the voice -> event `voice`: she listens 8 s, grief .3, a memory once, and a `kin` rumour: "she is here somewhere". The machine that quiets her has told her where to hope.
5. She turns away (`turn`) -> the hand lifts and waits, comfort halved, hush x .3. After about 10 s of calm it comes back. Patiently. That is the worst of it.
6. Fear < .25 or 2 gh -> done: `order.after` (the prep seat's next device) or her niche, why "calmer". Hush fades slowly afterwards; at .35 the Carillon can call her.
7. While occupied: `calm[deck]` +.05, heat .005 (floor lamps draw instead when the bank is cold). Calm lowers alarm, so stealing her away from here is easier just after a session: a real opening.

Closed forms everywhere (one 1200 s step = 1200 1 s steps). `proc = {"reed": {"who", "t"} or None, "plain": bool, "sil": bool, "lift": bool, "t_turn": last time she turned, "own": {...}}`; `tray.voices` 1 while a kept reed sits in the throat;
a looted reed grows back in about 6 gh, only while an unbroken, running Echo Cistern stands in the hive. `plain`, `sil`, `lift` last for her session.

## 4. Verbs: effect and clue
| verb | class | effect | clue in the world |
|---|---|---|---|
| `plain` "Change to a plain hum" | care | `vc` 0; hush x .5; no grief | the violet reed goes dark |
| `silence` "Silence the hum" | care | `hum` 0; comfort halved; hush 0 | reeds dark, only the ember |
| `lift` "Lift its hand away" | care | `hand` 0; comfort halved | the open hand hangs, waiting |
| `speak` (five fixed phrases) | care, per slot, 60 s, 6 a gh | the phrase's effect; `ph` + 1 | a violet run up the reeds |
| `free` "Open the cuff" | release, hold 1 s | she stands up; +.35 found | the cuff opens |
| `reed` "Take the voice-reed" | loot | `voice_reed` x 1; `vc` 0 until it regrows; found +.03 | a gap in the row of reeds |
| overload | needs it empty | the framework's | |
Easing never lengthens her stay: `plain`, `silence`, `lift` pull `end_t` down to the projected finish at the hive's own rate.
Refusals in plain words: "It hums plainly already." "It is silent." "Its hand is lifted." "She is beyond your sight." "No kept voice is in it."

## 5. Her mind (modes; three voices each: a stubborn one, a tender one, a scared one)
* **rigid** [endure]: "I am not leaning on that." / "If I keep still perhaps it will stop." / "It has no face. Don't look for the face."
* **turn** [resist]: "Take your hand away. I didn't ask." / "You are not her. You will never be her." / "I'd rather be frightened. It's mine."
* **lean** [calm]: "It's warm. I hate that it's warm." / "Just for a minute. Then I'll sit up again." / "Nobody else here has sat down beside me."
* **weep** [despair]: "She used to hum that when the lamp was out." / "It learned that from someone who was crying." / "I miss being asked how I am."
* **listen** [listen]: "That's {rel}'s voice. That's {kin}." / "She never hummed like that. Not so evenly." / "If they have her voice, they have her."
The turn is the kind's own idea: what helps her is honest about nothing. Fear falls, and she notices it falling. A proud woman turns away and pays for it with fear; a tired one leans and is ashamed; a curious one asks it questions and gets a hum.

## 6. Scenes to be found, never scripted
1. A sister hears her sister's voice here -> the rumour tells her she is held in this hive -> she tells her neighbours; the player hears it and has a name to look for in the Shelf Ward.
2. A player who loots the reed breaks the lie: the kin's voice stops, the grief with it, the calm falls more slowly, the deck stays alarmed longer.
3. Phrases through it: "Your people are looking for you" in the effigy's throat is the one true thing it ever says.
4. Prep seat: she is made calm FOR something. The order's `after` stands on the panel: a player who reads it knows what comes and how long there is.
5. Power fails while she leans: the hum dies, the ember sinks, and she is the one who holds its hand rest.
6. Quell and hush: women who sat here often answer the Carillon. Comfort has a price that is paid elsewhere.

## 7. Open questions
Height of the anchor block under the seat (.6 against .46); `needs_power` (proposed: False, with power as a factor of the hum: it must not drop her out on a flicker); which call pattern `med.calls` gains; `med_drift`; whether 2 gh at .15 a gh can ever
reach .25 from the entry jump (`_on_enter` adds .45 + .35 (1 - courage)): most sessions will end by time, and the panel should say so.
