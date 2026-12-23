# Androids

Manufactured people whose whole self is kept in the head. An android is an ordinary person of the simulation - a record in
`npcs/`, a mind with feelings, memories and relationships, a brain that chooses what to do - whose body is a set of parts: a
head, and slotted into it a torso, two arms and two legs, any of which may come from any other android. The head alone is
somebody: on the ground, in a bag, strapped to a lamp post, wired into a computer. As long as it has power it sees, hears,
feels, remembers and talks. They are sold at the **Android Factory**, found wearing out in every poor town, talked into coming
along, taken apart, mended, and in the end weighed at the **Android Recycling Center**.

| Class | What it is | Feels | Wears clothes |
|---|---|---|---|
| Basic Humanoid | flat, literal, everywhere; from desktop boxes to blank mannequins | hardly | yes |
| Fembot Feminin | a working woman's shape in a shell, painted for her job; strong-willed, tired of being looked at | strongly | yes |
| Maid Nandroid | a porcelain doll the size of a person, always white and cream; anxious, exact, tender, easily broken and easily shamed | most of all | yes |
| Labor Robot | a machine with a machine's patience; sites, docks, gates | a little | no |
| Tracked Chassis | a box on tracks with a socket on top. It was never meant to have anybody in it | whoever is put on it | no |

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
| `people.py` | what everybody else thinks of them and does with them |
| `machines.py`, `works.py`, `menu.py` | the twelve machines, the factory and the recycler, the android window |
| `populate.py` | who is where in a town, and in what state, by its wealth and technology |
| `hooks.py` | every place where the rest of the game calls in here |

Browser, `web/js/android/`: `designs.js` (the hundred looks), `kit.js` (modelling in flat planes, half-pixel texels), `mat.js`
(the one material: paint, wear, light), `heads.js`, `face.js`, `hair.js`, `torso.js`, `limbs.js`, `nandroid.js`, `fembot.js`,
`livery.js` (makers' marks and stencils), `clothes.js`, `model.js` (`AndroidModel`, a `HumanModel`; `loose()` a part by itself),
`moves.js` (how they move), `held.js` (in hands, on the ground), `machines.js` and `fixtures.js` (what they are fastened into),
`panel.js` (the window and its sockets), `works.js` (the factory's and the recycler's windows), `icons.js`, `index.js` (the hub
`game.androids`). `node tools/android_gallery.mjs --sheet nandroid,quality,machines,walk,work ...` draws all of it without a world.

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

**Machines.** Twelve blocks a head can be fastened into (`machines.KINDS`). What the machine does it does with that mind: the
terminal's answers, the songbox's song and how true it is, the lamp that is a witness. Their models are made in the browser from the
tile; the mesher leaves out every block whose `furniture` is `"amount"`.

**The factory and the recycler.** `works.py`: units in pods and crates, one made to order, parts, the bench that finds every part
you have with you; the racks (each head has days left, `state(...)["doom"]`), the bins, selling by weight, the press. Every modern or
future city has both.

**In a fight.** `body.hit`: a shock leaves glitch (a nandroid drops, a labor robot shakes it off), limbs are struck off and fly,
coolant runs. Struck, they are struck as machines: `sim/stains.py COOLANT`, `AndroidModel.pelt`.

**What they are not.** Nobody's partner: `adult()` is False for every android, which is what courtship, intimacy and pregnancy
ask, and the machines made for living bodies do not take one (`hooks.refused`). Their shells are shells: there is nothing under
the clothes but joints and panels.

## On the wire

A snapshot of one has `ad: {f form, l gait, c charge, g glitch, m machine, b its block, d facing, car who carries it, dk, r how it lies,
v, h heat, w wired, pod, ar [what, how many]}`; anybody holding a part or a head has `hh: [id, look, body look]`. A look is
`<class>.<model>.<slot>.<quality>.<12 hex genes>[.colours]`, a torso's limbs after `+`. Windows: `android_menu`, `android_state`,
`android_op`, `android_place`, `android_held`; `andw`, `andw_buy|order|part|repair|take|sell|press`. What happens to them: `fx` with
`kind: "andr"`.

## How to extend it

* **A model:** add it to `catalog.MODELS[class]` and, under the same key at the same place in the list, to `designs.js`. Nothing else
  needs to know. Look at it with `--sheet <class> --key <key>` and `--sheet quality`.
* **A duty:** a generator in `duty.py` with `@duty(key, label, weights, find=...)`, a weight for the roles that do it in `WORK` (or for
  everybody in `EVERY`), words in `duty_lines.py` (`d_<key>`, all four voices) and a thought in `WHY`. Use `c.walk`, `c.act`, `c.up_to`,
  `c.say`; raise `Bother` when it can't be done. If it should answer to being asked for, add its words to `ASK`.
* **A machine:** a row in `blocks.ANDROID_DEVICE_DEFS`, an entry in `machines.KINDS` (where the neck is, what it is like to be it), its
  model in `web/js/android/machines.js`, its lines, its place in `rooms.py` or `populate.py`.
* **A gesture:** a case in `moves.js work()`; give it a prop in `model.js makeProp` if it needs one.

## Pitfalls

* Ask `n.thing` before giving one anything to do: a head has no brain running.
* `n.body.parts` is only a mirror of the parts' state (0 to 1 hp). Harm goes through `body.hit`; quality through `parts`.
* Actions keep how close they were asked to come in `self.near`. Do not call a step that.
* An exception in an action is swallowed by the brain (`debug["action_error"]`): the unit just stops. `tests/test_android_duty.py`
  listens for them.
* A picture's shader goes with the last material that used it: `icons.warm()` keeps one, or every icon compiles it afresh.
* The order of `catalog.MODELS`, `designs.js` and of `livery.LOGOS` is part of the save format: append only.

Tests: `tests/test_androids.py`, `tests/test_android_duty.py`, `tests/test_androids_client.py`.
