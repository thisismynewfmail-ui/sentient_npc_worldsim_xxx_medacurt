# Lexicon Well (`lexicon`)

Built by WP-D6.3 (wave D6). The Hollow call it Ithaex-Venn, "the well of words".

## What it is

A lectern-chair in the crook of one long spine of bone, under the chute of the Vault Hall. Stolen things come down the
chute into a hopper. Three tendrils set them before a seated woman, one at a time, on a small tray, and a bone ear at her
left cheek keeps what she calls each: streets, mills, tools, dishes, the greeting at the baker's. Then the tray tips and
the thing goes down one of five throats to where the hive needs it. A Mask that has her words talks like her neighbours.

She sits upright, clothed, her forearms on two plates and her wrists in soft open cuffs. Nothing is done to her body: the
only cost is her voice, and at most three game hours.

| | |
|---|---|
| block | 494 `hdev_lexicon`, chair, light 4 |
| place | deck 1 (the Fold), the Atelier of Faces; one place, tier C, generation 2 |
| power | 0.01 a place at work, let go first when a deck runs short |
| makes a game hour | her town's lexicon + 0.08 |
| uses a game hour | 10 things of the hoard, named and sent on |
| wanted most by | the archive doctrine (x 1.3) |
| tended by | Drones (`carry`), Wrights (`restart`, `unjam`) |

## The chain

1. **The hoard** (`hive["vault_q"]`). A Drone lays a load of 12 on the tray (the `carry` chore; unseen, once a game hour).
   The tray is a *view* of the hoard's oldest unsorted things, never a second owner: a save keeps each thing once, and a
   player's hand takes the very item, its owner's name still on it.
2. **The thing before her** (`st.it`): 10 an hour at full pace. If it was hers, or belongs to someone she loves, she knows.
3. **Her word for it.** Every town has its own word for a sort of thing (`town_word`). Her will decides what the ear gets:

   | will | effect |
   |---|---|
   | `silence` | the town's lexicon grows x (1 - 0.7 silence) |
   | `lie` | that share of the words is false; it is remembered a town (`eco["lexicon_lie"]`) |

   The panel's list of answers shows every word: two words for one thing mean that one was a lie.
4. **Where it goes** (`st.rt`), by the hoard's own router:

   | `rt` | throat | goes to |
   |---|---|---|
   | 0 | food | the gut, deck 3 |
   | 1 | tools | the Wrights' studio, deck 3 |
   | 2 | medicine | the Mending Arbour, deck 2 |
   | 3 | coins | the Masks' purse |
   | 4 | valuables | back up the chute, kept as a Mask's bait |

5. **What it is worth in town.** `slip_factor(hive, town)` is a Mask's slips there: x (1 - 0.6 lexicon) for what was
   learned, x (1 + 0.6 lie) for what was learned wrong. `noted_slip(hive, town)` notes the woman whose answers it had
   learned from; that lowers her fitness for the Well and never makes an answer harsher. Both are for the town watch to
   call. A town's lexicon fades by 0.05 a game day while nobody from there answers.

## Her time in it

* **Entry:** hoarse below 0.3, plasma at most 0.25, strain at most 0.3.
* **Cost:** hoarse + 0.08 a game hour at full pace. Answering, lying and silence cost the same: it is the asking that dries
  a throat.
* **It stops** at hoarse 0.6. She is moved on then, or after 3 game hours: to the Shelfward or a berth.
* **Moods:** `answer`, `lie`, `silence`, `endure`, `hoarse`, `despair`, `panic`. Fear and good manners answer, the clever and
  the kind lie, the stubborn say nothing. Now and then a voice in use cracks.
* **Events:** `item`, `known` (it belongs to someone she loves), `own` (it is hers), `hush`, `spent`, `salted`, `phrase`.

## The panel

| verb | class | what it does |
|---|---|---|
| Rest her voice | care | the ear asks nothing for a game hour; her session still ends when it would have |
| Give her water | care | thirst - 0.3, every 20 game minutes |
| Slow the asking (dial) | care | pace down to 0.4: less wear on her voice, and the hive learns less |
| Speak to her, Tap the lectern | care | a set phrase, a set rhythm |
| Open the cuffs | release | she is free |
| Salt the record | sabotage | what the last hour taught the hive is spoiled, in every town; the ear goes grey for a minute |
| Swap the plaques | sabotage | behind the lock of five glyphs: the next 12 things go back up the chute |
| Plug the horn | sabotage | stops it until a Wright restarts it |
| Wedge the tray | sabotage | jams it, for a piece of metal or a plate |
| Take it from the tray | loot | the thing itself, to carry back to whoever lost it |

The overload is the framework's. Nothing on the panel can raise the asking above the hive's own pace.

## What is drawn

* One spine from a root behind her, over her head, to the hopper; the chute's end is held in its crook. A thread of light
  runs on its inner side.
* A small spine before her carries the tray; two roots join it to the great one round the seat.
* Five five-cornered throats at five heights, each with a pointed lid and the glyph of the `plaques` lock on its brow.
* The ear stands at her left cheek, never before her face. It brightens as she speaks, droops when it asks nothing, and goes
  grey when its record is salted.
* The thing on the tray is the item's own picture; without one, a wrapped parcel.
* A unit works only at the hopper's tendrils and the outer throat's lid, out before her knees; never on her.

The tile's state (`tile.st`):

| key | what it says |
|---|---|
| `on` | the hive's switch |
| `it` | the thing on the tray (an item key, "" for none) |
| `rt` | the throat it is going down, 0..4; -1 while she names it |
| `q` | things on the tray and waiting, 0..9 |
| `salt` | 1 while a salted record greys the ear |

## Where it is

| file | what |
|---|---|
| `sentient/hollow/kspec/lexicon.py` | the row: every number above |
| `sentient/hollow/dev_lexicon.py` | the procedure, the panel's table, her scores |
| `sentient/hollow/klines/lexicon.py` | her words and thoughts, the panel's texts |
| `web/js/hollow/kind_lexicon.js`, `web/js/hollow/pose_lexicon.js` | the model and her pose |
| `tests/kinds/lexicon.py` | its own checks: `python3 -B tests/test_hollow_kind.py --kind lexicon` |

A turn is worked out at its events' own clock times (a load laid, a thing named, a rest over, her voice worn through), so
eight hours unseen in one step are the eight hours in 400.
