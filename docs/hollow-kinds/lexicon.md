# Lexicon Well (`lexicon`)

Built by WP-D6.3 (wave D6). The Hollow call it Ithaex-Venn, "the well of words".

## What it is

A scuted saddle in the crook of one long spine of bone, under the chute of the Vault Hall. Stolen things drop down the
chute into a hopper. Three tendrils set them before a seated woman, one at a time, on a small tray, and an ear on a long
bent horn beside her left cheek keeps what she calls each: streets, mills, tools, dishes, the greeting at the baker's. Then the tray tips and
the thing goes down one of five throats to where the hive needs it. A Mask that has her words talks like her neighbours.

She sits upright, clothed, her forearms on two plates and her wrists in soft open cuffs. Nothing is done to her body: the
only cost is her voice, and at most three game hours.

| | |
|---|---|
| block | 572 `hdev_lexicon`, chair, light 4 |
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
   | `silence` | the town's lexicon grows x (1 - 0.7 silence); a thing she gave no name shows "nothing" in the answers |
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

   Two sorts have no throat of their own: the hive's own goods take the throat that fits them (gel and salt 0, haem, ichor,
   serum and clotsilk 2, the rest 1) to the hive's stores, and what the vault keeps goes back up by 4. The panel names both.

5. **What it is worth in town.** `slip_factor(hive, town)` is a Mask's slips there: x (1 - 0.6 lexicon) for what was
   learned, x (1 + 0.6 lie) for what was learned wrong. `noted_slip(hive, town)` notes the woman whose answers it had
   learned from; that lowers her fitness for the Well and never makes an answer harsher. Both are for the town watch to
   call. A town's lexicon fades by 0.05 a game day while nobody from there answers.

## Her time in it

* **Entry:** hoarse below 0.3, plasma at most 0.25, strain at most 0.3.
* **Only somebody awake is asked.** Unconscious, eased or alone in the hall, there is no answer, no wear and nothing learned;
  and water is refused to someone who cannot swallow.
* **Cost:** hoarse + 0.08 a game hour at full pace. Answering, lying and silence cost the same: it is the asking that dries
  a throat.
* **It stops** at hoarse 0.6. She is moved on then, or after 3 game hours: to the Shelfward or a berth.
* **Moods:** `answer`, `lie`, `silence`, `endure`, `hoarse`, `despair`, `panic`. Fear and good manners answer, the clever and
  the kind lie, the stubborn say nothing. Now and then a voice in use cracks.
* **What she is good for:** the hive notes the Well as her best place only if at least half of what it asked her came back
  true.
* **Events:** `item`, `known` (it belongs to someone she loves), `own` (it is hers), `hush`, `spent`, `salted`, `phrase`.

## The panel

| verb | class | what it does |
|---|---|---|
| Rest her voice | care | the ear asks nothing for a game hour; her session still ends when it would have |
| Give her water | care | thirst - 0.3, every 20 game minutes |
| Slow the asking (dial) | care | pace down to 0.4: less wear on her voice, and the hive learns less |
| Speak to her, Tap the lectern | care | a set phrase, a set rhythm |
| Open the cuffs | release | she is free |
| Salt the record | sabotage | what the last hour taught the hive is spoiled, in every town; the ear goes grey for a minute; once a game hour, since one hour can only be spoiled once |
| Swap the plaques | sabotage | behind the lock of five glyphs: the next 12 things go back up the chute |
| Plug the horn | sabotage | stops it until a Wright restarts it |
| Wedge the tray | sabotage | jams it, for a piece of metal or a plate |
| Take it from the tray | loot | the thing itself, to carry back to whoever lost it |

The overload is the framework's. Nothing on the panel can raise the asking above the hive's own pace.

## What is drawn

* One spine from a root behind her, over her head, to the hopper; the chute's end is held in its crook. A thread of light
  runs on its inner side while the Well runs, and goes out when it stops.
* Her seat is a narrow saddle on a banded tail of the same root, pointed scutes round it and a ribbed hide on it, open below;
  seven overlapping scutes stand at her back, and a rail carries her feet. Skirts hang free of all of it.
* A load drops down the throat one thing at a time and the hopper shudders; when the tendrils take the lowest, the others
  settle. The thing on the tray is the item's own picture (without one, a wrapped parcel), and is not counted in the hopper.
* A small spine before her carries the tray; two roots join it to the great one round the seat. Wedged, the tray stands
  halfway with the thing askew.
* Five throats at five heights, ringed with cartilage, each with a pointed lid and, on a brow outside its rim, the glyph of
  the `plaques` lock. The machine lights them in the lock's order, 0.8 s each and then 1.6 s dark, while it is not routing.
  Swapped, every glyph hangs one throat on.
* The ear, a webbed fan of seven spokes on a coiled root, stands at her left cheek, never before her face. It brightens as
  she speaks, turns away and goes dark when her voice is rested or she is eased, and goes grey when its record is salted.
* A unit works only at the hopper's tendrils and on the outer throat (its lid's hinge, its neck), out before her knees;
  never on her.
* For the overhead racks' loading arms the client kind gives two points, both open from above and out before her knees: `in`,
  where the Drones hold a load out to the tendrils, and `out`, over the lip of the outer throat.

The tile's state (`tile.st`):

| key | what it says |
|---|---|
| `on` | the hive's switch |
| `it` | the thing on the tray (an item key, "" for none) |
| `rt` | the throat it is going down, 0..4; -1 while she names it |
| `q` | things on the tray and waiting, 0..9 (the hopper shows one less while one is on the tray) |
| `salt` | 1 while a salted record greys the ear |
| `swap` | 1 while the plaques are swapped: `rt` is 4 for everything |
| `jam` | the tray is wedged |

Her hold carries `ask`: 0 while the ear lets her be.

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
