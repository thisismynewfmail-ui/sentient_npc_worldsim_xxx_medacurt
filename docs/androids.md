# Androids

Manufactured people whose whole self is kept in the head. An android is an ordinary person of the simulation - a record in
`npcs/`, a mind with feelings, memories and relationships, a brain that chooses what to do - whose body is a set of parts: a
head, and slotted into it a torso, two arms and two legs, any of which may come from any other android. The head alone is
somebody: on the ground, in a bag, strapped to a lamp post, wired into a computer. As long as it has power it sees, hears,
feels, remembers and talks. They are sold at the **Android Factory**, found wearing out in every poor town, talked into coming
along, taken apart, mended, and in the end weighed at the **Android Recycling Center**. And they are put to use: there are 68
machines that run on somebody's head (30 of them are the dark ones), 13 things one carries with a head in them, and 20 small
robots that go about on something of their own, a good many of them with a head that used to be somebody else.

| Class | What it is | Feels | Wears clothes |
|---|---|---|---|
| Basic Humanoid | flat, literal, everywhere; from desktop boxes to blank mannequins | hardly | yes |
| Fembot Feminin | a working woman's shape in a shell, painted for her job; strong-willed, tired of being looked at | strongly | yes |
| Maid Nandroid | a porcelain doll the size of a person, always white and cream; anxious, exact, tender, easily broken and easily shamed | most of all | yes |
| Labor Robot | a machine with a machine's patience; sites, docks, gates | a little | no |
| Tracked Chassis | a box on tracks with a socket on top. It was never meant to have anybody in it | whoever is put on it | no |
| Errand Robot | small, quick, made for one job and proud of it: a lamplighter on stilts, a mop on a snail's foot | a good deal, for a minute | no |

Twenty models to a class, each with all of its own parts (twenty kinds of Fembot right leg), and a gene pattern that varies
every unit of a model.

## Files

Server, `sentient/androids/`:

| File | What it holds |
|---|---|
| `catalog.py` | the classes and models: maker, year, tier, temperament, what the parts are made of |
| `genome.py`, `maker.py`, `livery.py` | the factory pattern (`life/genome.py`'s engine), how a unit is made, aged by its years and its town's wealth, given a story, painted by whoever employs it |
| `parts.py` | a part: `{c, m, s, q, hp, g, u, y, col, of, on}`; quality, wear, attach and detach, prices, scrap; `look(p)` is what the browser draws |
| `body.py` | `AndroidBody`: charge, coolant, glitch, heat, reboot, harm that belongs to parts |
| `person.py` | `AndroidNPC(NPC)`: `form()` (head, bust, whole), `thing`, `remeasure()` |
| `persona.py`, `lines.py`, `duty_lines.py` | who they are, `opinion(n, slot)` of each of their own limbs, answers without a language model, the prompt with one |
| `manager.py` | `Session.androids`: where each one is (in the world, a thing, in a machine, carried), physics of heads, fitting, saving |
| `places.py`, `duty.py`, `wits.py`, `acts.py` | what a place is, what in it pulls at them, what they make of the unexpected, the rest of what they do |
| `station.py`, `bond.py` | what being used for something means to this one; whose it is, how that came about and how it stands |
| `kin.py`, `kin_lines.py` | androids among androids: what one makes of another, and what comes of it |
| `people.py`, `recall.py` | what everybody else thinks of them and does with them; people who knew one before |
| `machines.py`, `devices.py`, `device_table.py` | what a head can be fastened into, and what each does with the mind that is in it |
| `dark.py`, `dark_table.py`, `lives.py` | the dark ones; and the afternoons one remembers, which some of them run on |
| `rigs.py`, `rig_folk.py`, `rig_table.py` | what one carries with a head in it: yours, and other people's |
| `errand.py` | the small robots, each with its trade |
| `works.py`, `menu.py` | the factory and the recycler, the android window |
| `ops.py` | a machine's button takes its time, and is seen done ([machines.md](machines.md)) |
| `plant/` | the reclamation works ([recycling.md](recycling.md)), and the great ones of a metropolis ([great-works.md](great-works.md)) |
| `populate.py` | who is where in a town, and in what state, by its wealth and technology |
| `hooks.py` | every place where the rest of the game calls in here |

Browser, `web/js/android/`: `designs.js` (the hundred looks), `kit.js` (modelling in flat planes, half-pixel texels), `mat.js`
(the one material: paint, wear, light), `heads.js`, `face.js`, `hair.js`, `torso.js`, `limbs.js`, `nandroid.js`, `fembot.js`,
`livery.js` (makers' marks and stencils), `clothes.js`, `model.js` (`AndroidModel`, a `HumanModel`; `loose()` a part by itself),
`moves.js` (how they move), `mimes.js` (what they do with themselves, model by model), `errands.js` (the small ones: what each goes about on, and how), `held.js` (in hands, on the ground),
`dev/` ([machines.md](machines.md)), `machines.js` and `fixtures.js` (what they are fastened into), `plant/` ([recycling.md](recycling.md)), `rigs.js`, `worn.js` and `lamps.js` (what one
carries with a head in it: the thing, on people, and the light it gives),
`panel.js` (the window and its sockets), `works.js` (the factory's and the recycler's windows), `icons.js`, `index.js` (the hub
`game.androids`). `node tools/android_gallery.mjs --sheet nandroid,quality,errand,machines,rigs,walk,work ...` draws all of it without a
world (`--sheet rigs --view worn`: on somebody, and in your hand as the game shows it).

## How it works

**One self, one place.** `d["android"]` in the record holds the hardware; the head part is the person. `manager.py` keeps every
android in exactly one place: walking about, lying there, in a machine (`ad["at"]`), or in somebody's hands or bag
(`ad["carried"]`). The item `android_head` only points at its person (`aid`); `reconcile` checks once a second that the two
agree, however the item got where it is.

**Quality.** 5 pristine to 1 barely holding; 0 is broken. A limb loses one every time it comes *off a torso*, a torso every time
it comes *off a head*; the thing it came off loses nothing (`parts.detach`, `manager.take_off`). At 0 a part goes on nobody until a
factory mends it. A head at 0 is dark, not dead. Only the recycler's press ends one (`manager.unmake`).

**What they make of it.** `persona.opinion(n, slot)` weighs a part by whose it was, its class and quality and this unit's vanity,
and says why in words; it moves their mood, their talk, and whether they reach for a limb with four good fingers or hide it.

**Their work.** `duty.assign` gives a unit a place. `places.Place` reads what is there off the blocks and keeps how long each
shelf, desk, lamp and patch of floor has gone unseen to, what is lying about, what has been broken and what has been put there.
`duty.weighed` lists everything there is to do, hardest pull first:

```
need x what the work here is x temperament x how bound (governor, owner, wanting to be of use) x habit x what its arms can do / distance
```

plus being asked, plus having been in the middle of it. The best few go to the brain as candidates beside fear, a fight, a friend
or a flat cell, so nothing is scheduled and everything can be interrupted: what they were doing is kept in `ad["was"]`, what they
carried is dropped if they were frightened, and it is all picked up again. `wits.py` does the same for what nobody expected: a
player on the counter, a shelf broken, a wall built round them, a crime, a head on the floor - by how harmful, odd, loud, untidy or
kind it is, to this one, from you, the first time or the fourth.

**Words.** `duty.heard` understands being asked for a duty, told to stop or rest, thanked, told off, asked what they are doing,
and asked for a book by its name; `willing` decides (yes, only because the governor says so, no, or can't). With a language model
the same decisions are put into the prompt (`duty.words`, `persona.prompt`), so what they say is what they will do.

**The window.** `menu.show` opens on any android in any state - running, fighting, switched off, flat, broken, in a machine, in
the hand. An android always answers; one that can't still has what you said when it comes back (`into_the_dark`). Limb sockets are
inventory addresses, `a:<id>:<slot>` (with `:f6` from the overseer's view, where nobody is asked). `may_strip`: one that minds says so
once; the second time it comes off.

**What a use means to them** (`station.py`). Every way of using one - a machine `m:`, a chassis `c:`, a job `d:`/`r:`, a rig `r:<key>` -
is a set of measures: how far one is a *tool* in it, for *coin*, on *show*, of *service*, *dirty*, *still*, *alone*; how much *wit*,
*art*, *care* it takes; whether it is a *joke*, *hurts*, does *harm*, takes something out of the *mind*. What this one makes of it is that
set against its class, model, temperament and tags (`felt`), and why, in words (`because`). So a nandroid in a vending machine is
mortified, a fembot shrugs, and a clerk made into a reckoner is rather pleased. The mood, the talk, the grudge, the effort and what the
others say all come from this one number and its reasons.

**Whose they are** (`bond.py`). Bought, found, made, won or stolen, one that is yours does what it is given to do. It does not run and
does not fight you; it does it at the pace of somebody who was not asked (`grudge`, `pace`), says so, remembers the life it had, and
goes on minding or stops minding by how it is treated and what it is used for (`treated`, `live`).

**Machines** (`machines.KINDS`). 38 blocks a head can be fastened into: rack, terminal, server, lamp post, harness, plinth, sign, gate
post, vending machine, songbox, scarecrow, intercom; speaking clock, honest mirror, fortune cabinet, printing press, weathercock, siren,
switchboard, examining lamp, strongbox, sewing machine, appraiser, lesson machine, listening niche, choir stall, arcade, high striker,
drinking fountain, boiler, cradle, chess automaton, aquarium, flowerpot, hat stand, beer engine, toaster, range. What the machine does
it does *with that mind*: the press prints what it noticed, the switchboard puts you through and hears the rest, the strongbox opens to
whom it likes, the chess is as good as whoever is playing. Some do it with nobody asking (`devices.step`), some for whoever walks up
(`people.Use`), all of it from the window. The mesher leaves out every block whose `furniture` is `"amount"`: the models are made in the
browser from the tile.

**The dark ones** (`dark_table.py`, `dark.py`) are thirty more, and a building of their own in some towns (the Processing House). None
of them shows anything; what they are for is enough. They work on what is in there:

| | |
|---|---|
| on what it remembers | the memory still (drawn off by the bottle; a bottle can be poured into somebody else, or drunk), the Lethe basin, the merriment engine and the Penny Dreadful (which run on its best days and its worst), the headboard (it has your nightmares) |
| on who it is | the tuning bench (six screws), the copying frame (which of them is the real one?), the understudy (it is told that it is somebody who has died), the long minute (a hundred years with one question) |
| on what it can be made to say | the kind voice, the loyal voice, the numbers station, the magistrate, the saint, the talking trophy, the litany, the herald, the threnody |
| on what it has to watch | the grading arch, the trough caller, the vat nurse, the reader of names, the knell, the overseer, the walled ear |
| on what it feels | the scapegoat (whoever wears the band is not hurt), the breather, the nerve loom, the guarantor, the boot scraper |

`ad["left"]` is how much of somebody there still is: the dark ones spend it (`dark.spend`), and it thins what it says (`dark.thin`), what
it can do and, in the end, whether there is anybody there. Out of the machine, in company, with its own bottles poured back, it returns -
slower than it went. People walk faster going past; now and then one comes back at night with a spanner (`people.Release`), and so do its
own kind (`kin.KinFree`).

**Rigs** (`rigs.py`) are not blocks: a storm lantern (a light that moves with it, and a warning), a pilgrim's staff (who that is, and what
they think of you; the way), a pack frame that looks backwards, a crier's horn, a dowsing fork, a kite, a reckoner (better prices); a
censer, a whisperer sewn to the shoulder (what people are really thinking), a shield with a face on the front of it (some cannot strike
at a face), a drip, a man-trap (which will not close on a child), a hand puppet. The item is `rig_<key>`; fitted to a head with nothing
under it, it is `ad["rig"]`. It works in the hand, and only there - anywhere else in the pack it is in the bag, dark, seen by nobody - and `sits` says which go on working
where they are set down. Townspeople have them too, by trade and temper (`rig_folk.HAS`, `lot`): the snapshot has `rg` on whoever wears
one, the head can be talked to on them, and taken off them.

**Small robots** (`errand.py`). A chassis is a torso with its own way of going about (`catalog.CHASSIS`: how tall, how fast, whether it
flies, how many hands), and any head fits on it. The trade is the chassis's: lamplighter, pane crab, mop snail, samovar, pillar box, bin
toad, night moth, town crier, pallbearer, walking ladder, drain eel, hedge barber, rocking horse, gamp, dumb waiter, crow wheel, flue
brush, street organ, paving beetle, lantern hound. Each changes something real: torches go up where it is dark, glass is washed, the rain
is kept off, a hole in the road is mended, a letter arrives. `@job` finds what needs doing and how much it matters, `@runs` does it.

**Androids among androids** (`kin.py`). When one looks at another, everything that is so is weighed at once (`view`): the same face;
knees, or none; dressed, bare, or never able to wear anything; an arm with my serial number on it; a clerk in the spring who is a street
lamp now; whose they are; what they do; what there is between them - each by who is looking. The heaviest is brought up, mostly
(`choose`), the other answers out of its own weights, and then has something to say. Then something is done: an arm given back or kept, a
jacket given away, a promise to come again (kept, or not, and either is remembered), word carried from a head in one machine to a head
in another and answered, what somebody did to one of them told to the rest, a rescue. `card(n)` is how one looked last time, which is how
they see what has changed. `heard` lets you send word yourself: "Tell Dorothea that I am coming back."

**People who knew them** (`recall.py`) keep the same card. They remark on what has changed; somebody one was taken from comes and asks
for it back, it says what it would like itself, and its window has a button; or the watch hears of it; or they see that it is better off.

**The factory and the recycler.** `works.py`: units in pods and crates, one made to order, parts, the bench that finds every part
you have with you; the racks (each head has days left, `state(...)["doom"]`), the bins, selling by weight, the press. Every modern or
future city has a factory. Since generation 4 (town record `rev >= 1`) its androids end in the reclamation works, a building of its own kind:
[recycling.md](recycling.md); smaller towns, and older worlds, have a breaker's yard.

**No two alike** (`web/js/android/mimes.js`, `moves.js`). A library of a hundred and nineteen movements, and for each of the hundred and twenty models
what it was made for, what it does more of than its class, how quick it is. Standing about with nobody asking anything of it, a Docent shows people round, a
Welder looks for something to mend, a Stevedore hauls on a rope that is not there, an Isolde sings; each walks its own version of its class's
walk (`STEP`: how the hips go, the arms, the head, how it bobs). On a hook, on a belt, on a shelf it is the same library, differently chosen ([recycling.md](recycling.md)).

**In a fight.** `body.hit`: a shock leaves glitch (a nandroid drops, a labor robot shakes it off), limbs are struck off and fly,
coolant runs. Struck, they are struck as machines: `sim/stains.py COOLANT`, `AndroidModel.pelt`.

**What they are not.** Nobody's partner: `adult()` is False for every android, which is what courtship, intimacy and pregnancy
ask, and the machines made for living bodies do not take one (`hooks.refused`). Their shells are shells: there is nothing under
the clothes but joints and panels.

## On the wire

A snapshot of one has `ad: {f form, l gait, c charge, g glitch, m machine, b its block, d facing, car who carries it, dk, r how it lies,
v, h heat, w wired, pod, ar [what, how many], sp what a small one is showing, rs how a rig stands {hood, lit, up, set, sprung}}`; anybody
holding a part or a head has `hh: [id, look, body look]`, anybody wearing a rig `rg: [id, look, rig, rs]`. A look is
`<class>.<model>.<slot>.<quality>.<12 hex genes>[.colours]`, a torso's limbs after `+`. Windows: `android_menu`, `android_state`,
`android_op`, `android_place`, `android_held`; `andw`, `andw_buy|order|part|repair|take|sell|press`. What happens to them: `fx` with
`kind: "andr"`.

## How to extend it

* **A model:** add it to `catalog.MODELS[class]` and, under the same key at the same place in the list, to `designs.js`. Nothing else
  needs to know. Look at it with `--sheet <class> --key <key>` and `--sheet quality`.
* **A duty:** a generator in `duty.py` with `@duty(key, label, weights, find=...)`, a weight for the roles that do it in `WORK` (or for
  everybody in `EVERY`), words in `duty_lines.py` (`d_<key>`, all four voices) and a thought in `WHY`. Use `c.walk`, `c.act`, `c.up_to`,
  `c.say`; raise `Bother` when it can't be done. If it should answer to being asked for, add its words to `ASK`.
* **A machine:** a row at the end of `blocks.ANDROID_DEVICE_DEFS2`, an entry in `device_table.py` or `dark_table.py` (where the neck is, what
  it is like to be it, its measures, what it can be asked), `f_<fn>` in `devices.py` or `dark.py` for each thing it does, its model in
  `web/js/android/devices.js` or `dark.js`, its lines, its place in `rooms.py` or `populate.py`.
* **A rig:** an entry in `rig_table.RIGS` (the item, the recipe, the shops and the measures follow from it), `_w_<key>` in `rigs.py` for what it
  does by itself and `f_<fn>` for what it is asked, `_o_<key>` in `rig_folk.py` for what it does for somebody else, `r_<key>` in
  `rig_lines.py`, its model in `web/js/android/rigs.js` and where it goes on a person in `worn.js`.
* **A small robot:** a model in `catalog.MODELS["errand"]` with a line in `CHASSIS`, `@job` and `@runs` in `errand.py`, a form in `errands.js`.
* **Something for one to notice about another:** a line `add("<what>", weight, words)` in `kin.view`, `k_<what>` and `kr_<what>` in
  `kin_lines.py` in every voice, and what is felt about it in `kin.FELT`. If something is to be done about it, `Kin._done`.
* **A gesture:** a case in `moves.js work()`; give it a prop in `model.js makeProp` if it needs one.

## Pitfalls

* Ask `n.thing` before giving one anything to do: a head has no brain running.
* `n.body.parts` is only a mirror of the parts' state (0 to 1 hp). Harm goes through `body.hit`; quality through `parts`.
* Actions keep how close they were asked to come in `self.near`. Do not call a step that.
* An exception in an action is swallowed by the brain (`debug["action_error"]`): the unit just stops. `tests/test_android_duty.py`
  listens for them.
* A picture's shader goes with the last material that used it: `icons.warm()` keeps one, or every icon compiles it afresh.
* The order of `catalog.MODELS`, `designs.js` and of `livery.LOGOS`, and of the blocks, is part of the save format: append only.
* `n.speech` stays up for six seconds: ask `rigs.busy(n)` (or how long ago `n.speech_t` was) before deciding that it has no room to speak.
* Whoever is spoken to is held by `mgr.engaged`; its brain does not run while it is.
* A test that ends with `os._exit` leaves the world's workers running, forty megabytes each: end with `test_androids.leave`.

Tests: `tests/test_androids.py`, `test_android_duty.py`, `test_android_dark.py`, `test_android_errands.py`, `test_android_rigs.py`,
`test_android_kin.py`, `test_androids_client.py`.
