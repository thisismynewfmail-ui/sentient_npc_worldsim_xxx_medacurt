# Mimic Glass (`mimic`)

Built by WP-D6.2. The Hollow call it Zheisk-Esk, "the glass that learns faces".

## What it is

A grown face does not know how to move: it stares, blinks wrong, smiles late. People feel it and call it nothing; the
hive calls it the tell. The Mimic Glass is where the Masks lose it. A woman sits before a column of dark glass; behind
it a Mask in its human face talks with her in the words of her own town. A veil of filaments hangs in front of her face
and records how a living face moves. The drum over her head winds the record; a press on its axle prints it, a slate for
each turn; the slates run down two rails into a rack beside her chair. Eight are a reel, and one Mask wears it.

She has one weapon and it is her face. Held empty, it gives the glass little. Lying - a frown at the joke, a smile at the
bad news - it ruins the reel, and somewhere a Mask winks at a funeral.

## Where and how

* **Place:** deck 1 (the Fold), the Atelier of Faces: her stool, a cell behind it for the hive's hands, the glass column
  (three blocks of `hollow_glass`) before it, the Mask's seat behind the glass. It may also grow in an empty alcove.
* **One place, seated**, hands on two rests out of the spines, a band of sinew round each wrist (it follows her arm, half a finger off her sleeve), feet on a rail.
* **A session** is two game hours (100 s) at the most, and takes nothing of her body.

## How a reel is made

| step | what happens | in the code |
|---|---|---|
| she sits down | a blank reel, wound for one Mask: the one at the glass, else the one sent to her town, else the one whose face passes worst | `_begin`, `chosen` |
| the veil reads her | the hive's skill `study.mimic` grows by 0.06 a game hour, the reel (`st.rec`) by half; both x (1 - 0.6 blank) x the booth's light x the power | `work` |
| a turn of the drum is full | a blank slate has gone down through the press with her face on it and slides to its slot in the rack: an eighth of the reel each | `st.rec`; `wind`, `press` in the browser |
| she lies with her face | what it reads while `spoil` is up is false; over a quarter of what it has read false: `st.spoil` | `work` |
| she leaves, by any way | a reel of 0.3 or more comes off into the tray, with her name, her town and its Mask's on it | `_finish` |
| a unit carries it across (`collect`): the rack is emptied, blank slates come back into the claws | that Mask's tell falls by up to 0.1 (a truer reel where the Lexicon Well knows her town's words), or rises by 0.1 if the reel is spoiled | `_wear`, `teach` |

A Mask's tell is 1 minus the integrity of its face, in the world and out of it. The town watch, a witness and the hive's
own Cantor read that number, so a good reel sends a better Mask to the gate and a spoiled one a worse. No reel takes a
face below 0.2: what comes off then is wear's doing. With nobody before any glass the skill fades by 0.05 a day.

All of it is linear in the clock and lives in the device, so a session nobody watches ends the same as one you stood by.

## Her mind

| mode | she | what it changes |
|---|---|---|
| `answer` | talks to it: it is the first voice from home | nothing: the reel winds |
| `blank` | lets her face go empty | the gain, down to 0.4 |
| `spoil` | gives it the wrong faces, with a straight one | the reel is spoiled, its Mask gives itself away |
| `watch` | studies it back | |
| `endure` | sits it out | |

Three things happen to her there: it greets her as people do at home (`greet`), it makes the face she has just made
(`mirror`), and near the end a Mask gets up wearing the way she smiles (`reel`); she keeps the last one as a memory. In the
persona it is said in one sentence, which changes as the glass learns.

## The panel

* **Held:** the expression the veil reads; the same face as the glass wears it, half a second late, then less late; her
  blanking, her wrong faces, how much of the reel is false; the session; words to her; the release.
* **Machine:** where her face goes (veil, drum, Mask, town), the drum and the slates in the rack, the reel's course from now, the
  Masks with their tells and whom each last learnt, the booth's light (down only), the cover.
* **Hive:** the skill, the words of her town, the Masks at home and out, the seat behind the glass; how many faces this
  glass has taken, and the names of the last four.
* **Tamper:** whose face is on the drum and for whom; the drum's turn, the wipe, the overload (only when empty).
* **Looks:** the glass's tint and darkness, the veil's colour and shimmer, the learnt face shown or not, the drum's tick.

| you | it | the hive |
|---|---|---|
| cover the glass (care) | records nothing; she calms | a unit draws the cover back; unseen for an hour, so does the hive |
| dim the booth (care) | reads her a quarter less well at the floor, and unsettles her less | a Wright's service puts it back |
| wipe the reel (sabotage, 1 s) | blank again; its Mask goes out untaught, its tell up by as much as the reel held (0.1 a full one) | starts again |
| catch the reel (loot) | yours, with a name on its rim; that Mask's tell rises by 0.1 | |
| free her: lift the veil, then open the cuffs | | |

**The clue to the lock** is in the ring on the panel and in the spiral on the drum itself, in step: they swell and dim, once in
2.4 s. The reel comes free at their dimmest. A wrong catch snaps back. A drum once forced is shut again with the next reel.

## What you see

The machine has grown round the glass column: two spines from the floor meet over it in a knot, ribs hold its sides, two
claws its top, five blades a side curl toward the seat like wings that never close. A tendon carries the turning of the
crank behind her chair up to the drum. On the far side of the column the ribs meet round the Mask's eyepiece, a second lip
with a line of light in it, and a nerve of light runs along each rib. Her chair stands on a trunk of its own.

| part | shows |
|---|---|
| the veil down before her face, or drawn up under the drum | she is being recorded, or not |
| the lit spiral on the drum, its length and its turning | the reel (`rec`); in dashes: spoiled (`spoil`) |
| the claws over the press, the slate between platen and roller, the rack | what goes in, the making, what leaves: blank slates, the one being printed, the finished ones (`rec`, an eighth each); their lines broken when the reel is spoiled; gone dark and lifted off when the reel is taken or wiped |
| the head and shoulders of threads in the glass | what it has learnt so far: even, empty, nobody's. It turns its head as she turned hers, half a second late, 0.15 s with a full reel; every half minute it tilts its head by itself. It fades when a Mask sits there itself (`mask`) |
| the pleated lids | the glass is covered (`cov`) |
| the seams of light | the booth's light (`dim`) and the deck's power |

The ticking is the drum, a tick for each ridge; the high thin note is the veil.

## What it never does

She is talked with, never shown images of fear or grief. The filaments never touch her: they hang 0.11 m from her face
and follow it, and a check fails the build under 0.08. No hand of the hive comes near her: they work at the rack, the
crank and the lever beside and behind her chair. Two game hours are the most, and neither the cover nor the dimmer makes them longer. Only
grown women are ever put there.

## The row

| | |
|---|---|
| block | 571 `hdev_mimic` "Mimic Glass", stool, light 4 |
| decks, halls | 1: `atelier` |
| tier | C |
| places | 1, pose `mimic` |
| release | "Open the cuffs" |
| power | 0.01 a place at work, let go first when a deck runs short |
| makes a game hour | mimic 0.06 |
| uses a game hour | lexicon 0 (her town's words are read, never used up) |
| holds | a tray of mimic 1 |
| wanted most by | the archive doctrine |
| chores | `collect` (Drone, Wright), `uncover` (Wright, Drone), `restart` (Wright) |

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `rec` | 0.05 | this session's reel, 0..1 |
| `cov` | 0 | the glass covered |
| `dim` | 0.25 | the booth dimmed, 0 the hive's setting .. 1 the dial's floor |
| `spoil` | 0 | the reel spoiled |
| `mask` | 0 | a Mask sits behind it in person |
| `clue` | 0 | the drum's timing lock (written by the panel) |

The model says where the loading arm works (`KIND.out`: before the rack; `KIND.in`: the claws over the press).

Her hold in the snapshot carries `vl`: 1 when her veil has been lifted.

Its files: `sentient/hollow/kspec/mimic.py`, `sentient/hollow/dev_mimic.py`, `sentient/hollow/klines/mimic.py`,
`web/js/hollow/kind_mimic.js`, `web/js/hollow/pose_mimic.js`, `tests/kinds/mimic.py`.
