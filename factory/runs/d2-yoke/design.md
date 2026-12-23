# The Twin Yoke - design (WP-D2.1)

One sentence: **the skull of a drowned ox, its horns grown six metres to either side; where the oxen stood, two women stand, and the beast drinks as they lift.**

## 1. The machine as one organism
Frame: the device's own (x along the beam, -z toward the stand and the player, y up; slot 0 at x -6 facing +x, slot 1 at x +6 facing -x). Everything inside x +-6.5, y 0..3.2, z +-1.5.

- **Root**: a flare of chitin and tendon out of the deck at the pivot; it swallows the anchor's cube (1 m, opaque, drawn by the chunk mesher: it must be hidden whole).
- **Skull** (pale bone, the only light mass): cranium over the cube, brow, two sockets on the fore sides, nasal bone, upper teeth, the muzzle over the well at z -1. It faces the player. Top of the poll
  under 1.3 m: **the two women see each other over the beast's brow and under its horns** (the machine is built round that line of sight: they can never touch).
- **Horns** (black lacquer, growth rings, a crest of neural spines): one curve through both, out of the poll, back and up over the sight line, along at 2.1 m, down to the yokes at x +-5.4. The beam. From 30 m: a
  gull-winged horned skull with a small bent figure under each wing tip. Sinew stays from the withers' crest to the horns (a cable-stayed spine).
- **Lower jaw**: hinged beside the cube, its chin round the well. The horns' roots pull its two coronoids by tendon (a short arm, so a hand's breadth at the horn is half a metre at the chin): **the jaw chews once a
  lift; it is the pump.** Its tongue-bone is the piston, plunging into the well's ring of knuckles.
- **Gullets**: two fleshy pipes from the throat back and out behind the horns; a swallow (PERI bulge) runs down the side of the woman who lifted.
- **Four stomachs** (translucent bladders in rib cradles behind the beam; rumen and reticulum left and right): the cisterns' own level in them (`cis`), glowing as they fill.
- **Two spinal gutters** on the floor under the horns (over the ten socket cells): opened neural arches, water running in the canal from the jaws to a cup before each woman's feet. She lifts it, she can see it, the
  hands that could reach it are on the grips. (`drink`: the player's hand can.)
- **The yokes**: a mandible laid on each woman's shoulders: its body forward to the chin where the horn's tip sits in a cup, its rests padded, the rami rising behind her shoulders clear of her head; her hands under its
  body at the grips, a soft sinew loop round each wrist. Never at the throat, never across the chest: it lies ON the shoulders.
- **Bias burls**: an ear-stone (otolith) on each horn, sliding in toward the skull as the bias is eased: a lighter beam. **Lock claws** at the horns' roots. **Check valve**: a cartilage flap in a gland at the skull's cheek.

Exact mechanics: the horn's tip rides an arc of +-0.035 rad; her shoulders rise and fall with her knees; the yoke pivots on her shoulders so that its chin always meets the horn (pitch from the two points): no
stretching link, nothing slides through her. She sinks as the horn comes down on her, she straightens, the other sinks.

What each part shows (every one a real state):
| state | seen |
|---|---|
| `sr` strokes a minute (a stroke = one lift; the full rock is two) | the rocking, the chewing, the gulps and creaks |
| `lock` | claws closed on the horns, beam dead level, jaw half shut, water flat, both women upright under a raised yoke |
| `car` 1/2 | the glow in the sockets drifts to her side (the beast looks at who carries); the rock limps: slow heavy lift, quick fall; only her gullet swallows; the other stands slumped |
| `cis` | the four stomachs' water line and glow; the gutters' depth |
| `vlv` | the flap jammed open and sour-lit, dry gulps, no swallow, no spurt, the gutters run dry, the beam swings light |
| `bias` | the burls' place on the horns |
| power, broken, fault, dormant, growing, empty | the manager's own: glow dims, frozen, stutters; empty: the yoke hangs from its horn, chin down |

Materials: horns, root, cages chitin; skull, jaws, yokes, gutters bone; stays, loops, pads sinew; gullets flesh (PERI); bladders membrane; fluid water; one glow for the sockets. Light rule: nothing blinks.

## 2. The procedure: a chain of causes
Per beat `work` runs the beam (both women at once), then `bg` / `tick` pay each woman's share. Numbers that matter never ease; only the shown stroke rate does (closed form).
1. **Effort**: each lifts with what she has: spent (energy < 0.3) or worn (strain) she lifts less; her own will: `rest` lets it lie, `defy` holds it still.
2. **The beam goes at the pace of the two together.** One who rests slows it (strokes x (1 - 0.35 rest)); one who fights it drags it (x (1 - 0.5 defy)); both resting: it locks level; both defiant: it stands.
3. **Carry**: one takes the load for both: her strain x (1 + 0.5 carry), her partner's x (1 - 0.5 carry), and the partner's rest no longer slows the beam.
4. **The pump**: lifts x bias = water; bond and tone set how much of it (x (0.7 + 0.3 bond) x (0.7 + 0.3 tone)); a fouled valve lifts nothing.
5. **The water** is everyone's: the hive drinks it. Low, the Cantor fills every beam; high, it lets beams stand.
6. **Her body**: strain +0.05, energy -0.05 a game hour at a full beam, in proportion to the load. Level: she gets her breath back.
7. **The lock**: under energy 0.1 the beam locks itself and both go to the Night Ward. Also when an end is empty, both rest, or a hand locks it. `proc.why` says which.
8. **Defiance**: both holding it still runs a clock (`proc.defy`); at one game hour of a shift the Cantor parts them and never pairs them again - never a harsher kind, never a longer shift.
   **A beam locked by a hand is nobody's defiance**: the clock stands while the player's lock (or a fouled valve, or an empty end) holds it. The player's kindest lie.
9. **In step**: lifting together, unafraid, two women fall into one beat (`step` 0..1, faster the closer they are); it eases them both, and a shift shared this way ties them. The hive lives on it.

Closed form: `work` finds the moment in the beat when the lock comes, writes the beat's running time, and `bg` integrates over exactly that.

## 3. The player's verbs: effect and clue
| verb | effect | clue |
|---|---|---|
| dial `bias` 1.0 -> 0.4 | load and water in proportion | the burls crawl in along the horns |
| `level` (care) | the beam locks by hand until a Wright's `restart`; both rest; the defiance clock stops | claws close; both straighten; talk begins |
| `drink` (care) | thirst -0.4 | she drinks; she asks for the other |
| `foul` (sabotage) | the pump lifts nothing; the beam swings light | dry gulps, the flap jammed, gutters dry |
| `free`, `both`, sequence `out` | out, only from a level beam | the yoke hangs from its horn |
| overload (empty only) | the framework's |  |
To be found by watching: who is carrying (the sockets), how tired each is (how deep her knees go), whether they are in step (the rock is even), a defiant pair's clock (the beam stands and nothing is locked).

## 4. Her mind
Modes (hold.m): `lift` (work), `match` (work: in step with the other), `carry` (work), `rest` (sag; endure when the beam is level), `defy` (defiant), `confide` (talk: over the water), `plead` (plead: for the other,
to whoever stands near), `despair` (despair). (`talk` as a mode of the kind's own is re-chosen every second by captive_mind._pick_mode, which takes the word for a talk with the player: so `confide`; needs.md.)
Will: `carry`, `rest`, `defy`. Events: `lock`, `parted`, `light` (the valve is fouled), `drink`, `drink_her` (the other was given water), `alone` (the other end is empty), `taken_up` (the other carries for her), `step` (in step).

Voices, three a mode at least; `lift`, `confide` and `rest` split by temper (afraid, angry, calm, curious, shy): the frightened one counts, the angry one plans, the calm one jokes about oxen, the curious one works out
the pump, the shy one says the other's name.
- lift: "Up. And let it down. Up. And let it down." / "I had two oxen. I'll never yoke them again." / "It drinks when we lift. Watch the jaw. It drinks."
- match: "With me. And - up. With me. And - up." / "We used to pull nets like this. Same song." / "There. Feel that? That's the two of us."
- carry: "Leave it to me a while. Get your breath." / "I've got it. I've got the both of us. Rest." / "Don't you dare lift. It's my turn."
- rest: "Let it lie. Just for a breath." / "My back's gone to stone." / "She's doing my half. I can feel her doing my half."
- defy: "Hold it down. Hold it. Don't give it one drop." / "No. Together. Now." / "They'll part us for this. I know. Hold it."
- confide: "Tell me again about the orchard." / "Do you see the green in its eyes? It looks at whoever's working." / "When we're out I'm buying you a cup of anything that isn't water."
- plead: "Let her sit down. I'll do hers. Please." / ...
- despair: "All that water and the sea still so far." / ...

## 5. Scenes to find
1. **The long carry**: she tires, her knees go deeper, the rock drags; the other sees it, takes the load; the sockets turn to her; hours later they change over.
2. **In step**: two who hardly know each other find one beat, begin to talk over the water, and are friends by the end of the shift - and the hive's cisterns fill the faster for it.
3. **The stop**: one stops; the other, who loves her, stops too; the beam stands; the clock runs; a player who has watched locks the beam by hand and nobody is parted.
4. **The parting**: an hour too long: both are led away and never set to one beam again. She says her name for days.
5. **Her too**: water for one, and the first thing she says is that the other needs it more.

## 6. Open questions, answered
- Seats +-6 (generator) over +-5.6 (CLIENT). Hands in front under the yoke's body, not beside her head (CLIENT 5.3's shoulder 1.7 / elbow 2.0 would run the forearms through the jaw): the arms follow the grips.
- A stroke is one lift, so 24 a minute is a full rock every 5 s: heavy work, not a dance.
- `lock` stays 0/1 in `st`; the reason is private (`proc.why`) and read on the panel.
- Energy out of the world: the body stands still there, so the beam keeps its own reading of each woman's strength (`proc.s[slot].en`) and pays it back through `catch_up`.
- The player's lock lasts until the hive's own hand (`restart`, the Wright at the check valve) - never a timer.
