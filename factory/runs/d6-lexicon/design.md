# d6-lexicon: design (the first builder's text follows; where it differs from the code, these lines and the code hold)
- Tray = a view of the hoard's head. Ear beside her left cheek. Seat 0.56 m high, 0.28 m forward, its own geometry (stands without the anchor block).
- Looks: horn, sway, glyphs, volume (no bone, no polish: baked into shared materials). State key `on` added.
- Fading of a town's talk (0.05 a game day) only while nobody from there answers.

# WP-D6.3 `lexicon` - Lexicon Well: the design (first builder, main machine, begun Dec 23 09:52 UTC)

Status: designed from READING (plan, selection, CONTROLS 4.1.10, CLIENT 5.3/6.10, ECONOMY 2.8, LAYOUT 4.3, the server code at f43b66c, the devkit's demos and `06_look.md`). "Read" = seen in the code or a
design; "idea" = mine, unproven. Drafts of the files are (when there) in `draft/`, same relative paths.

## 0. In one sentence
The hive steals things and does not know what they are for; the Well sets each one before a woman who does, listens to her say it, and swallows the thing where her word sends it. It is a machine for taking the
town out of her mouth, one ladle at a time - and the only machine in the hive she can beat by lying.

## 1. The machine as ONE organism: the listening hook (idea; model frame: she sits at the origin facing -z, +x her right, metres)
* **Verb: it listens, then swallows.** Two ends of one spine meet round the thing on the tray: above, what gives; below, what takes; she sits in the bend of the hook. From the side it is a great question mark.
* **Root and spine.** Root mass behind her (off centre, x +0.1, z +0.7; world column x 57 behind the anchor is free: read, deck1.py 131), 6-7 roots over the floor and the anchor's chair block swallowed by it. `spineColumn` out of it,
  up behind her back, over her head and down to a tip at about [0, 2.6, -0.85]: scale 1.3 -> 0.6, an S in side view, never touching her.
* **Backrest**: the spine's own ribs opened behind her (three pairs of `ribBand`, unequal, one broken and bound with `tendonWrap`), `webbing` in two of the gaps. Seat height 0.46 (SEATS.chair), a foot rail 0.24 m under it.
* **The hopper** (the one dark mass): a straight-sided, plated chitin funnel hung in the crook's tip, wide at the top (y 2.75, r 0.34), narrow at its mouth (y 1.95, r 0.14), gripped by four ribs, open bars in its upper half: what waits
  (`st.q`) lies in it and is SEEN, a wrapped bundle a thing. Its mouth has pointed chitin scales and a small light that falls on the tray. Not a sac, not a drop: angular, plates and slots, like a mill's hopper.
* **The chute**: an angular, ribbed bone duct from the hopper's top to the Vault Hall's floor. LAYOUT wins over CLIENT's "ceiling y 3.2" (read): the mezzanine slab is cell y -9, its underside 5.0 m over this floor, its top 6.0 m; so the
  chute goes up to 5.0 with roots on the slab, through it, and ends as a low lip on the Vault Hall's floor at 6.0-6.15, where the Drones feed it. 0.3 m of open air between chute and hopper: a thing that arrives is seen to fall.
* **The tendrils**: three skinned tendrils (4 bones each) from the hopper's mouth. They reach up between the scales, take one thing, set it on the tray, wait, tip the tray, retract. When a Drone is at the stand (chore `carry`) they reach
  for its hands at [0.5, 1.0, -0.8] instead and lift the armful in.
* **The lectern**: the spine's other end comes forward low over the floor on her right and climbs before her as a keel; on it the chitin **tray** (0.5 x 0.35; centre about [0, 0.86, -0.85] so that it clears the knees of a 1.92 m woman and stays
  0.2 m from a bowed face - CLIENT says y 0.78, z -0.5, which goes through long skirts: 06_look 2.5) and, on its near edge, two plates for her forearms ([+-0.27, 0.80, -0.30] = the pose demo's proven plate) with soft cuffs.
* **The five gullets** in an arc beyond the tray (z -1.15..-1.35): straight-sided five-cornered funnels of different heights with pointed chitin shutters (never lipped or folded), each running down as its own conduit into the floor like the
  pipes of an organ; on the brow of each a glyph (food, tools, medicine, coin, valuables). The shutter of the chosen one opens, its glyph lights, the tray tilts 25 degrees that way, the thing slides in.
* **The ear**: on her LEFT only (the asymmetry) a bone horn grown out of a cochlea of bone at hip height, rising and flaring toward her face from the side, its bell about 0.3 m from her mouth and below her eye line: never before her mouth,
  her face stays free in both standard views. It is an animal's ear: it pricks toward her when she speaks, droops when she is silent, resting, or the power fails. Ripples of light run down the cochlea's whorls as she talks.
* **At 30 m**: a pale hook over a seated figure, a black hopper in its tip, one warm light on the thing between them.
* **Beside it**: the Mimic Glass's first builder made it "the orbit" (an eye). Together the Atelier is a face taken apart: an eye, an ear, a throat. No human skull, jaw or hand anywhere (06_look 5.3).

| part | what it shows (true state only) |
|---|---|
| bundles in the hopper | `st.q` |
| the thing on the tray | `st.it` (its own item mesh) |
| tray, shutter, glyph | `st.rt` 0 food, 1 tools, 2 medicine, 3 coin, 4 valuables; -1 nothing chosen yet |
| the ear's attitude and its glow | is she speaking (`hold.m`, her talk), silent, resting; `st.salt` greys the glow |
| hopper light | power, on/off; dims to an ember when the deck fails |
| tendrils | working / idle coil / hanging slack without power / reaching to a Drone |

## 2. The procedure: a chain of causes
1. **A raid** fills the hoard (`hive["vault_q"]`: every stack keeps its `owner` and `from`). Read.
2. **`carry`** (Drone; open while she is held, awake to it, fewer than 2 things wait and the hoard has something unsorted): an armful of the oldest unsorted things leaves the hoard BY IDENTITY into the Well (`proc.items`); the Vault Hall's
   chests show them gone, the chute thumps, `st.q` rises. Out of sight the Drones overhead keep it filled as long as one of them lives; near the player only real hands do. No Drones: the hopper runs dry.
3. **The tray**: the first thing is set before her (`st.it`). The horn asks. She answers in one of her modes; the answer is made from the REAL thing: its name, whose it was if she can know it (her town's things), a story of it.
4. **The word is kept**: study.lexicon[her town] +0.08 a game hour x (1 - 0.7 silence) (x power, x rate); of it the share she lied goes to `lexicon_lie[town]`. Empty tray: the horn asks her for streets, neighbours, greetings instead -
   the lexicon grows all the same, nothing is routed.
5. **The swallow**: 10 items a game hour. The tray tips into the gullet of the thing's kind: exactly THAT thing goes through the hive's own router (food to the Palate's stock, tools to the Lathe, medicine to the Arbour, coin to the
   Masks' purse, valuables back to the hoard as a Mask's bait, owner and all).
6. **Her voice**: hoarse +0.08 a game hour of answering (x (1 - 0.7 silence)), stop at 0.6. Out after 3 game hours at most.
7. **Downstream**: a Mask in her town talks better (or worse, if she lied); the Lathe has tools; the Arbour medicine; and in a raided town the baker misses a knife the player can bring back.

Units: a lot on the tray is at most 3 of one stack (it stays n/10 game hours); a game hour is 50 clock s, so a single thing is named and gone in about 5 s: 1.5 s set down, word, 0.8 s tilt, 0.6 s slide.

## 3. Every verb: effect and clue
| verb | class | effect | clue the player sees |
|---|---|---|---|
| Rest her voice | care | a game hour in which the horn asks nothing: no hoarseness, no words, the tray waits | the ear folds back; "She is resting." |
| Give her water | care | thirst -0.3 (cooldown 20 clock min) | her next lines are clearer |
| Salt the record | sabotage | the words of the last game hour spoil (found 0.05) | the ear's light goes grey for a minute; the panel's "this hour's words" falls to 0 |
| Open the cuffs | release | she is free | cuffs open, tendrils let go of the tray |
| Take it from the tray | loot | that very thing, with its owner's name, into the player's hands | the tray is bare; the tray list one shorter |
| overload (framework) | sabotage | only when empty | - |

## 4. Her mind: one woman, five people (three voices each; the lines are in klines/lexicon.py)
* **answer** (afraid, precise, wants to be let alone): "Ladle. For soup. Please - it's just a ladle." / "Haller's mill. Left at the ford. Why do you want the mill?" / "Good morning, she says. And you say: still warm? That's all."
* **lie** (the brave one, enjoying it, scared of enjoying it): "That's a mourning bell. You ring it at weddings." / "We greet the baker with our backs. Always have." / "Tell your Mask to ask for Old Tom. Do." (there is no Old Tom)
* **silent** (stubborn, counting breaths): "..." / "No. That one's his." / "Ask it yourself. It has a handle."
* **endure** (numb, automatic, words coming apart): "Spoon. Spoon. Is it still a spoon if I say it twenty times?" / "Button. Bread. Button." / "I had a word for that. It was mine this morning."
* **hoarse** (a whisper, bargaining): "Water... then the streets." / "I can point. Let me point." / "...it's a... key... it's a key..."
* **the thing she knows** (event `item`): a thing from her own town, or with a neighbour's name on it: "That was the baker's knife. How do you have the baker's knife?" - grief, then either she lies for the rest of the hour or she cannot
  speak. Kin's things hit harder.
* Kind, planning: she works out from the tray who has been raided and when, and will tell it when she is out (a memory with the owner's name).

## 5. Scenes to find (nothing scripted; each falls out of 2-4)
1. A raid on her own town puts her neighbours' things on the tray an hour later: she knows before anyone in the hall that they have been back.
2. She lies all session: a week later a Mask greets the baker with its back and is found out (needs the reader in town_watch: needs.md).
3. The player takes the kin's ring from the tray and brings it home; the thing still has its owner's name.
4. Kill or tie the Drones and the hopper runs empty; the horn turns to streets, and the hive learns the town faster than its things.
5. Rest her voice near the end of her session: she leaves with a voice; the session is not longer for it.
6. Cut the deck's power: tendrils hang, the thing stays where it is, half named.

## 6. Open questions, with my answers
* CLIENT's horn "before her mouth" against "nothing at the mouth, her face visible": the bell stands to the side, >= 0.25 m off. A deviation, to be reported.
* CLIENT's jaw-height tray and arm rests against 06_look 2.5 (skirts, knees): moved forward and up; rests replaced by forearm plates on the lectern.
* The queue: possession, not a view onto the hoard (O-4: "items in hand taken by identity"); conservation is a check of my own (hoard + hopper + routed + taken is constant).
* `makes` food/tools/medicine/money are 0.0 in the stub's row ("by their number"): they stay so; the lexicon's gain and the router are credited by work() (LESSONS 2: nobody else does it) - check that the settle does not count `eats hoard 10`.
* What happens to things in the hopper when the Well breaks, is stopped for long or stands empty: they stay lootable while it stands; when it breaks they go back into the hoard.
