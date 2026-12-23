# The Shelf Ward - design (first builder, 09:47 UTC; the place facts are in notes.md section 1)

## 1. The machine as ONE organism
Silhouette from 30 m: a **ribcage laid on its side along the wall**. Ten dark mouths two metres high, and between them nine broad bone columns, one for each metre of wall: each column is a vertebral pier (a spine seen from
behind), rooted in the floor by three toes (`rootFlare`), waisted at hip height, splaying at the top into two ribs that arch over the mouths to its left and right and meet the next column's ribs at a knot (`boneKnot`). So the arches
over the niches are the tier's ribs, never ten separate door frames. No two piers are alike (seeded lean of 1-3 degrees, a missing knuckle, an old break grown over with callus).
* **The spine of the whole**: the *feed vessel*, one long peristaltic tendon (`ribTube`, flesh+PERI) running the full 19 m at y 1.86 just behind the lintels, sagging a little between the piers, clamped to each by a `boneClamp`. A swelling
  travels along it every 20 s (6 s for the whole length): the gel and the water going by. At every niche a finger-thick branch dips into a small bone basin on the pier inside the niche.
* **The mainspring**, at the free end of the tier (local x about 10.9, or -8.9 mirrored): a coil of black chitin spring as tall as the niche in a half-open rib housing. It is what she winds: its band of light is as long as `w`, the coil visibly
  tighter as `w` grows; `bled`: the pawl hangs, the coil sags open, dark. A tendon (`tendonWrap`) runs from it along the lip under all ten floors to the treadle plates: the floor is wired to the spring.
* **Moving parts and what each shows**
  | part | state | what a visitor reads |
  |---|---|---|
  | ten grilles (one instanced mesh; seven ribbed bars, three cross ribs) | `g` bits; `jam` bits | shut; risen 1.9 m in 1.5 s; jammed: up and leaning 4 degrees, one bar sprung |
  | thirty lintel glyphs (one instanced mesh) | `clue` | the niche's three tumblers: what to set at the panel |
  | feed vessel's swelling, ten drops | `sp` | the spouts run or are dry (a dry tier stands still: the first sign) |
  | the mainspring's coil and band | `w`, `bled` | how long the grilles would hold in the dark |
  | ten floor lamps under the lips | `lamp`, power | the warmth on the floor; every breath of light at 0.15 Hz |
  | the sprung floor plate of a niche | her mode | it gives 1-2 cm under a step and the tendon twitches: her steps are what winds |
* **Her place**: a floor of ribbed quilting over the treadle, long enough to lie down on, one folded blanket of dark felt, a cup in the basin. Bone and dark lacquer, matte. What people leave behind: a scratched count of days on one
  pier, a twist of blue thread on a bar, a single shoe on the lip of niche seven. (The shoe is static dressing: the *passed-along* shoe of the brief is a memory line, not a prop.)
* Light: ten low amber ovals on the floors and one seam of light along each rail; nothing else. In coloured hall light the mouths stay the darkest thing on the wall, the bars read as a comb against the amber.
* Budget: base about 560 triangles a niche (batched), grilles 10 x 120, glyph quads 20, vessel 700, coil 420: under 8,000 together; far q 0.45.

## 2. The procedure as a chain of causes
1. A Keeper lets her in (`round`): the grille rises on **sap** (0.002 a lift), falls behind her. Below sap 0.25 the lift is dead: a Wright cranks it by hand (`crank`, 8 s) - the hive's hunger for sap slows its own ward.
2. She lives there. **What she does is what the machine gets.** Moving (pace, stand, knock) winds the mainspring: +0.004 a woman a game hour. Stillness lets it slip. One still woman is nothing; a tier that keeps still together
   empties it in days: a decision nobody can see but by the light on the coil.
3. **Power fails** -> lamps and lifts die, the vessel stands still -> the springs hold the grilles, 0.1 of wind an hour -> at nought every pawl lets go at once: ten grilles rise by their own counterweights and the tier is simply open.
   A visitor who bleeds the spring (housing, then pawl) makes the *next* failure instant. Nothing opens by magic: spring, then dark, then open.
4. **The spouts** feed gel and water from the hive's stock. Stock short -> `sp` 0 -> hunger and thirst grow -> disquiet -> more knocking -> the Keepers' `bowl` round and the drones' `water` chore. A visitor may open the spouts (care) if the
   hive holds enough to spare.
5. **Crowding** -> miasma (occupancy x (1 - mean hygiene)) -> the hive sends the tier to be washed -> Keepers open grilles -> chances. It never makes anybody ill; it only lowers what the clean are worth to it.
6. **Disquiet** `dq`: knocking (+0.1 x flag), refusals, a cold floor, dry spouts raise it; song, comfort, warm lamps, fed bellies lower it. The Censer, Murmur, Consoler and Cantor of the deck read it. High disquiet also means watched: Sentinels
   drift to that gallery head. So noise helps the next tier and costs this one.
7. **She recovers here.** Plasma, strain and hoarseness return at the outside rates; tone falls 0.1 a day while she keeps still, holds while she paces: pacing keeps her strong *and* winds the hive's spring. That is the bargain of the place,
   and her will decides it.
Closed forms (bg = 1200 one-second steps): w linear in time between clamps with the zero crossing solved for; dq, mia, temp exponentials toward targets constant over the step; hunger/thirst linear with the cap at 0.45 while `sp`.

## 3. Verbs: effect and clue
| verb | class | what happens | the clue in the world |
|---|---|---|---|
| `spouts` Open the spouts | care, device | a drink and a portion now: hunger and thirst down to 0.3; stock's spare gel and water used; once a game hour | the vessel standing still, no drops |
| dial `lamp` Floor lamps 18-22 C | care | warmer floor, a comfort draw of heat; colder is not offered | breath of the women, lamps low |
| `jam_open` Jam the grille open | sabotage, slot | an EMPTY niche's grille wedged up: nobody can be put there until a Wright mends it; found +0.03 | a leaning grille |
| `bl_open` > `bl_pawl` Bleed the springs | sabotage, device | housing open, pawl pulled: wind 0 until service; found +0.05; the next power failure opens the tier at once | the coil's housing at the end of the tier |
| `tumble` > `free` Raise her grille | release, slot | three tumblers of six glyphs, read off HER lintel; then the grille rises, +0.35 | the lit glyphs over each niche |
| `sigil` | release, slot | the hive's sigil in place of the tumblers (kept) | the socket in the grille board |
| `open_tier` Open the tier | release, device | all ten at once with the sigil: +0.35, +0.10 a woman more | the grille board at the gallery's head |

## 4. Her mind: modes, three voices each (the lines file holds the full sets)
* **rest** (doze): "It's only for an hour. Then I'll be angry again." / "Stone floor, wool blanket. I've slept worse at my aunt's." / "If I lie by the bars I can hear {name} breathing."
* **pace** (walk): "Four steps. That's all it is. Four, and turn." / "Every step I take holds that door shut. Clever, isn't it? Hateful, but clever." / "I'll not let my legs forget what they're for."
* **knock** (call): "Two knocks, wait, one. Someone answered. Someone's there." / "Tell {name} we are ten on this tier. Pass it on." / "Knock softly. They count the loud ones."
* **whisper** (talk): "They change the tall ones at the bell. Pass that along." / "What did you do, before? I kept bees." / "Put your hand through. There. That's me."
* **sing** (hum): "It was my mother's song for shelling peas." / "Someone three doors down knows the low part." / "I sing flat. Nobody has complained yet."
* **comfort** (talk): "Look at me, not at them. What's your town called?" / "The first night is the worst one. I'm still here, aren't I?" / "Lean on the pier. I'm on the other side of it."
* **still** (endure): "It's our walking that winds it. So. We sit." / "Let it run down. We've nothing but time, and it hasn't." / "Sore? Yes. But look at the light on that coil."
* **despair**: "I've stopped counting the bells." / "Don't talk to me today. Tomorrow, maybe." / "There were nine before me in here. You can see it on the floor."
Six feelings answer in the lines file (afraid, angry, calm, curious, shy, despair); calm ones make a joke, proud ones will not be seen to weep, the curious work the machine out loud: it is they who say what the floor does.
Events: `grille` (hers rises: watch 3 s), `bowl` (gel comes), `call` (a Carillon pattern pulls the conditioned). First sight of the ward: fear 0.1, disgust 0.05, a memory once.

## 5. Scenes a player should find (none scripted: each is two or three of the causes above meeting)
1. **The quiet strike**: a tier with one stubborn woman and two friends goes still; its coil sinks through the day; the lamp-lit band shrinks; a hall fault on deck 1 comes and that tier alone opens within a quarter hour.
2. **The dry afternoon**: a Rootheart cut upstream; the vessel stops; knocking runs along three tiers; the hive sends every Keeper it has with bowls, and leaves another hall unwatched.
3. **The song**: a hum at night picked up niche by niche (tie by tie); the disquiet meter falls, the Cantor passes the deck by.
4. **Read it off the lintel**: a visitor on the catwalk who was told "niche four, she's from Millbrook" reads three glyphs, sets three tumblers, and one grille of a hundred rises.
5. **Kin on two tiers**: `find` gives the sister's niche; a whisper chain carries the name along before the visitor arrives.

## 6. Open questions, with my answers
1. *Do grilles fail open when a powerless tier still has wind but its last Keeper opens one?* No sap means no lift, but the counterweight works by hand: `crank`.
2. *Who winds an empty tier?* Nobody: `w` slips slowly to 0.1 (the stub's default) and stays: an empty tier needs no lock.
3. *Does `lamp` also warm her?* Yes: `pr.temp` = 18 + the dial's difference while the band is full or dim; toward the deck's cold otherwise. Body warmth 1.0 while >= 18.
4. *Per-niche locks*: see needs.md 1; the work-round there.
5. *`jam` as a mask*: see needs.md 2.
6. *Which law for the slip?* w' = 0.004 M - 0.02 (1 - M/N): all moving winds 0.04 an hour for ten; half moving about 0.01; all still loses 0.02 an hour (a full spring lasts two game days: long enough to notice, short enough to win).
