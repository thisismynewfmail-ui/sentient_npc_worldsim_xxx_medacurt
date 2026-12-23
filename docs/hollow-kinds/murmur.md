# Murmur Conduit (`murmur`)

*Arehhl-Iru, "the soft throat". Choir Crown, a narrow alcove. One place, seated.*

## What it is
One grown thing, root to crown. A spine of bone climbs beside the seat and bends over like a shepherd's crook; from its tip two tendons hold a sounding shell, far broader than it is high: nine ribs of bone fanned from one knot behind her neck, thin grey membrane drawn flat between them. It leans a little over her head; her face is free.
The hive's script crawls across it from rib to rib. A second limb of the same root runs under her into the banded plinth and the narrow neck she sits on. Low by her left hand a horn of ribbed
bone turns its mouth up to hers, clear of her face. A ringed pipe carries what the horn takes up the crook. On the way it runs through the keeping drum, twelve staves of bone that turn about the pipe under a pen, one stave on for each phrase. At a knot of bone at the crown it parts into three speaking-veins: one to the upper halls, one to the crown halls, one to the lower halls.

The hive has found that a kind human voice keeps a hall quieter than any wire. So it seats a woman here and gives her words. What she does with them is hers.

## The chain
| link | number |
|---|---|
| her voice | she speaks while the horn draws (power, nothing broken, the shell down, not at rest) and she chooses to; one phrase in 8 clock seconds |
| its price | hoarse +0.08 a game hour at full voice (x0.6 for two hours after a drink); given back 0.04 a game hour at rest; the horn stops at 0.6 |
| the halls | each deck with a whole vein gets calm 0.4 x how well she soothes x (1 - silence) x (1 - 0.625 hope) |
| how well she soothes | 0.8 + 0.4 x the grade of her voice; whole up to hoarse 0.3, half of it at 0.6; less while she is badly frightened herself |
| the women | every phrase takes 0.02 of a listener's fear (never under 0.15); with hope in it, it gives hope instead (never over 0.85), and now and then a rumour of help |
| back to her | a hall that heard her true words knocks on the vein. A woman she has quieted goes silent, and she hears that too |

Nothing here holds her but two claws of bone arched loosely over her wrists. Her voice comes back with rest.

## Coming and going
The Cantor seats women who are not badly frightened (out of the world, where nobody's fear can be read: a steady nerve and a day in the hive) and whose voice is whole; the grades of voice and
nerve choose among them. A session is three game hours. She goes to the shelfward sooner when her voice is worn to 0.6, or when the halls she reaches have been restless (calm under 0.2) for a game
hour. The Cantor notes that, and does not hurry to seat her again. Nothing harsher follows.

**She answers only for her own silence.** One rule (`bars()`) says what keeps the horn from her voice: an empty seat, the power gone, a woman asleep or unconscious, the shell up, a rest, her body let be, her voice worn to 0.6, her hours done. It is the
same rule while the player is near and while nobody is. As long as any of these holds, or every vein is cut, the halls' unrest is not hers and no hour of it is counted. The count starts a game hour after the horn last began to take her voice.

## What she does with it
| mode | what it is | the halls |
|---|---|---|
| `speak` | she reads the script | calm |
| `hope` | she slips her own words between its lines ("One of the doors is not shut.") | less calm, more hope |
| `silent` | she closes her mouth | nothing |
| `listen` | she reads on with her head turned to the vein, for an answer | calm |
| `hoarse` | her voice is going | calm, and less of it |
| `panic`, `despair` | the common ones | - |

Hope and silence are will flags (`mind.will`), read in one place, `Murmur.voice`. Events: `answer`, `soothe`, `crack`, `hush` (a vein went dead), `drink`, `hold`.

## At the panel
* **Held**: whose words they are and what they say, the horn's breath, her hoarseness and where it goes from here, what it costs her, how well she soothes.
* **Machine**: the speaking-veins with what each carries, who hears her and how they are, the words on their way, hope in the last twelve lines, the calm of the last minute.
* **Hive**: how long the halls have been restless; how the calm runs out if she falls silent.
* **Care**: give her water (never to a woman who is not awake); rest her voice for a game hour (the halls hear nothing meanwhile).
* **Sabotage**: cut a vein - upper, crown or lower. That deck hears neither the script nor her hope until a unit's service knits it. Break the governor of an empty one.
* **Release**: lift the shell, then open the cuffs. A shell left up is lowered again when nobody is there to see.
* **Looks**: the light of the script and of the bone's seams, the glow of the veins, the rings and the shell's ribs, the glow of her own words, the veins in the shell's skin, the loudness of the whisper. Presets: Hive, Pale, Rose, Ember.

The player never speaks through it. Its veins reach crowned women too; hope raised there from outside would be answered with pain, and a lever for that has no place on a panel.

## What to watch for
* **The light** is her voice. Violet rings run from the horn up the pipe with every phrase; the fuller her voice, the brighter. Gold: the words are her own. Only an ember: she is silent, at rest, worn out, asleep, let be, or the
  shell is up. From far off the two lights of the pipe and the crown say the same. No light at all: the machine is switched off. It sinks with the hive's power.
* **The drum** goes on by one stave when a phrase reaches it, and its pen bears down while the phrase passes. No phrase, no turn.
* **The wall.** A phrase does not end there: it goes on as a wave of light through the deck's own conduits, out from the alcove. Not when she is silent, the machine is off, or the vein to the crown halls is cut.
* **The horn** leans a little closer when she keeps silent or whispers, draws back while she rests, swings its mouth away when the shell is up.
* **The shell** is dull bone and grey skin. A thin light runs out along each rib while the horn has her voice. Lifted, the ribs tip back to the wall one after another, the middle one first.
* **The script** moves as she reads, stands still when she stops, pales when she leaves it for words of her own.
* **A vein** dark behind its cage of bone: that hall is cut off.
* **The claws** stand open over an empty seat.

## A unit at it
The Wright works at the bend of the horn, never at her: the generic service, which also knits a cut vein.

## What it never does
Voice only, nothing on her body but the two loose claws. Never more than three game hours, and never past a hoarse throat. She may keep silent as long as she likes: the Cantor only replaces her.

## The row

| | |
|---|---|
| block | 506 `hdev_murmur` "Murmur Conduit", stool, light 3 |
| decks, halls | 2: `choir_crown` |
| tier | C |
| places | 1, pose `murmur` |
| release | "Open the cuffs" |
| power | 0.005 a place at work, let go first when a deck runs short |
| makes a game hour | calm 0.4 |
| uses a game hour | nothing |
| wanted most by | the choir doctrine |

How the rates are read: each deck its veins reach.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `ph` | 0 | phrases (a counter) |
| `hope` | 0.25 | hope slipped into it, 0..1 |
| `cut` | 0 | veins cut (3 bits: decks 1-3) |
| `say` | 0 | how much voice is in the horn, in quarters 0..4 (0: none) |

## Files
`kspec/murmur.py` the row - `dev_murmur.py` the chain, the panel - `klines/murmur.py` her words - `kind_murmur.js`, `pose_murmur.js` the model and her pose - `tests/kinds/murmur.py` its own checks.
