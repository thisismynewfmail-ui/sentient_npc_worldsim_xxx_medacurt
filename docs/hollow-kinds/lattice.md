# Reckoning Lattice (`lattice`)

Status: built, wave D6 (WP-D6.1).

The Hollow call it Kaeyrek-Tesh, "the ring that counts".

## What it is

Six tall thrones of bone in a ring, filaments fine as frost resting on the hair. Between them a sphere of glyphs turns
through the hive's sums: which road is empty at dusk, how thin a town's watch is.

The Cantor's will is slow and narrow; human minds are fast guessers. Six women sit on tall bone thrones in a ring, the
thrones' backs curving inward overhead like the fingers of a closing hand, fine filaments resting on their hair; between
the fingertips a sphere of light-glyphs turns through the hive's sums - when a town's watch is thinnest, which road is
empty at dusk, how far the ship can fly on what it holds. Their consensus sharpens every mission; their quiet collusion
(agreeing on wrong answers) saves people outside, at the risk of the hive's cross-check. It is the first reader of the
places the Memory Loom drew out of captives.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Choir Crown: the Cognition Vault off the Cantor's dais (the Nexus), a
  round room 11 across and 6 high.
* **Places and pose:** 6, seated (upright on thrones facing inward, wrists in soft cuffs, a frost-fine filament net
  resting on the hair).
* **Tended by:** the Cantor (reads the sums), Wrights, Keepers.

## What it never does

Not a Thrall Crown - no commands and no pulses; the filaments rest on the hair; sessions at most 4 game hours; a mind
drops out at energy 0.15 or head pain 0.4; headache bounded.

## How a sum is made

A sum takes four mind-hours: the whole ring agrees one in forty game minutes, one woman alone needs her whole session.
`st.sum` is how far the sum under way has come and `st.cons` how well the ring agrees; each finished sum bumps `st.cnt`,
is written to the log in plain words ("Next taking: ...") and leaves the machine on a slate of bone.

The ring owns nine slates. Blank ones stand in the magazine on the root. At a finished sum the jaws at the root's edge open,
press the sum into the next slate, and it rides two rails out between the thrones to the rack by the door, where it glows
until the Cantor has read it. Then the slates ride home, wiped. `st.slates` is how many wait in the rack; nothing is used
up. With all nine in the rack the ring counts on, and a new sum takes the place of an old one. A false sum the hive finds
goes out on no slate.

Each hour a mind counts teaches the hive 0.05 of the study `reckon`, times the hive's own rate, times
(1 - 0.8 dissent)(1 - 0.6 collusion). `reckon` goes out of date, 0.2 a day, while no ring counts.

The sums run in `work()` in closed form between events, so three hours in one step and in thirty come out the same.
`tick` puts the cost on a woman near a player; away from players the place's record carries it and hands it over when
she is loaded.

## What it costs her

| | |
|---|---|
| strength | 0.06 a game hour |
| headache | 0.08 a game hour, 0.13 for one who argues every figure; never past 0.4 |
| her session | at most 4 game hours |
| out early | at a headache of 0.4 or strength 0.15 the filaments lift by themselves |

The ache fades by itself with rest. The machine sends nothing into her: it only listens.

## What the women can do

* **Collude.** When the ring's agreement on a wrong answer adds up to 1.5 minds over a sum, the sum is false. The Cantor
  may go back over it (`cantor.cross_check`): found, the sum is thrown away and the hive watches those who agreed; not
  found, the next mission flies on it. `st.cons` does not give a colluding ring away; the threads do, a little.
* **Dissent.** One who argues every figure slows the ring and pulls its agreement down, and her own head aches more.

## What a player can do

* **Care:** pause the ring for a game hour, lift her filaments, ease her seat (her session ends), cool gel at her
  temples, speak to her, tap the arm of her throne, dim her filaments, slow the sphere. None of them makes her stay longer.
* **Release:** lift her filaments, then open the cuffs.
* **Sabotage:** open the housing at the hub, set the three glyph rings to the clue, close it: the next sum is false. Hood
  the sphere: it counts nothing until a Wright takes the hood off. Pass a wrong number round the ring.
* **Loot:** one lumen cell from the hub in a game hour.

Its chores: a Wright takes the hood off (`restart`) and lets lifted filaments down again (`relay`); the Cantor hears the
sums (`read`). All are done from behind the throne by the door; nobody touches a captive.

## The model

Six claws of bone and chitin grow out of one root in the floor and close overhead without touching; each carries a
throne on its inner side. In the back of every throne, looking out at whoever comes in, sits the skull of a woman who counted there
until she had nothing left, and on a cord under it hang the scratched tags of the others: five, three, seven, two, six and
four. (They were grown women, like everybody the hive takes. Nobody dies in the ring: what is spent goes on to the Harrow, and
this much came back.) Over the middle hangs a ball of script round a dark kernel, tied by a thread to the bud over
each head. From the bud twelve filaments hang to the posts of a small crown of bone, which stands on her hair by three claws
and turns with her head: nothing ends on her. When her filaments are lifted the crown goes up with them. A steady ball is a ring that agrees; when it
agrees on a sum its three shells close into one for two seconds; a sagging, trembling thread is a woman who does not. The seats stand
2.72 m from the middle and 0.66 m up, over the layout's cells. A padded band lies over each hand and a rail carries her
soles; both fit women of 1.50 to 1.92 m. Hooded, six blades that lie folded under the claws' points swing down round the ball, which
stands still and sinks to a quarter of its light; without power
it goes out.

## The row

| | |
|---|---|
| block | 583 `hdev_lattice` "Reckoning Lattice", chair, light 6 |
| decks, halls | 2: `cognition_vault` |
| tier | C |
| places | 6, pose `lattice` |
| release | "Open the cuffs" |
| power | 0.005 a place at work + 0.005 idle, let go first when a deck runs short |
| makes a game hour | reckon 0.05 |
| uses a game hour | known 0, known_places 0 |
| wanted most by | the archive doctrine |

How the rates are read: a mind in the ring; the towns and roads the hive knows are read, never used up.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `sum` | 0.05 | the sum, 0..1 |
| `cons` | 0.05 | the consensus, 0..1 |
| `cnt` | 0 | sums agreed (a counter) |
| `mind` | 0 | minds in the ring (6 bits) |
| `pause` | 0 | paused |
| `fal` | 0 | a false sum |
| `slates` | 0 | finished sums in the rack, 0..9 |
| `clue` | 0 | the rings' offsets |

Its files: `sentient/hollow/kspec/lattice.py`, `sentient/hollow/dev_lattice.py`, `sentient/hollow/klines/lattice.py`,
`web/js/hollow/kind_lattice.js`, `web/js/hollow/pose_lattice.js`, `tests/kinds/lattice.py`. The design: plan.md WP-D6.1,
controls.md 4.2.9, client_arch.md 6.21, integration.md 2.1-2.3 (docs/factory-design/design/).
