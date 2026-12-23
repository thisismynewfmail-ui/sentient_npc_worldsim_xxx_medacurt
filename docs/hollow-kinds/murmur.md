# Murmur Conduit (`murmur`)

*Arehhl-Iru, "the soft throat". Choir Crown, a narrow alcove. One place, seated.*

## What it is
A spine of bone climbs the alcove wall and bends over like a shepherd's crook. From its tip hangs a cowl of violet membrane on five pointed ribs, open at the face. The hive's script crawls along
the inside of the cowl, where only the woman under it can read it. At her left hand a horn of ribbed bone waits a little below her mouth. A pipe carries what the horn takes up to a knot in the wall, and
there it parts into three speaking-veins: one to the upper halls, one to the crown halls, one to the lower halls.

The hive has found that a kind human voice keeps a hall quieter than any wire. So it seats a woman here and gives her words. What she does with them is hers.

## The chain
| link | number |
|---|---|
| her voice | she speaks while the horn draws (power, nothing broken, the cowl down, not at rest) and she chooses to; one phrase in 8 clock seconds |
| its price | hoarse +0.08 a game hour at full voice (x0.6 for two hours after a drink); given back 0.04 a game hour at rest; the horn stops at 0.6 |
| the halls | each deck with a whole vein gets calm 0.4 x how well she soothes x (1 - silence) x (1 - 0.625 hope) |
| how well she soothes | 0.8 + 0.4 x the grade of her voice; whole up to hoarse 0.3, half of it at 0.6; less while she is badly frightened herself |
| the women | every phrase takes 0.02 of a listener's fear (never under 0.15); with hope in it, it gives hope instead (never over 0.85), and now and then a rumour of help |
| back to her | a hall that heard her true words knocks on the vein. A woman she has quieted goes silent, and she hears that too |

Nothing here touches her but two loose cuffs on her forearms. Her voice comes back with rest.

## Coming and going
The Cantor seats women who are not badly frightened (out of the world, where nobody's fear can be read: a steady nerve and a day in the hive) and whose voice is whole; the grades of voice and
nerve choose among them. A session is three game hours. She goes to the shelfward sooner when her voice is worn to 0.6, or when the halls she reaches have been restless (calm under 0.2) for a game
hour, the first hour in the seat not counted. The Cantor notes that, and does not hurry to seat her again. Nothing harsher follows.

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
* **Care**: give her water; rest her voice for a game hour (the halls hear nothing meanwhile).
* **Sabotage**: cut a vein - upper, crown or lower. That deck hears neither the script nor her hope until a unit's service knits it. Break the governor of an empty one.
* **Release**: lift the cowl, then open the cuffs. A cowl left up is folded down again when nobody is there to see.
* **Looks**: the glow of the veins, the glow of her own words, the sheen of the cowl, the loudness of the whisper. Presets: Hive, Pale, Rose, Ember.

The player never speaks through it. Its veins reach crowned women too; hope raised there from outside would be answered with pain, and a lever for that has no place on a panel.

## What to watch for
Violet rings climb the horn and the pipe with every phrase: she is speaking. The rings turn gold: the words are her own. No rings: she is silent, at rest, or the cowl is up. A vein dark behind its
cage of bone: that hall is cut off. The script in the cowl moves as she reads and stands still when she stops. Light and script sink together as the hive's power fails.

## A unit at it
The Wright works at the pipe on the horn's far side, never at her: the generic service, which also knits a cut vein.

## What it never does
Voice only, nothing on her body but the cuffs. Never more than three game hours, and never past a hoarse throat. She may keep silent as long as she likes: the Cantor only replaces her.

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

## Files
`kspec/murmur.py` the row - `dev_murmur.py` the chain, the panel - `klines/murmur.py` her words - `kind_murmur.js`, `pose_murmur.js` the model and her pose - `tests/kinds/murmur.py` its own checks.
