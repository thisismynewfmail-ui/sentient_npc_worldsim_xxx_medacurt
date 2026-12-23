# WP-31, half one (fp/wp31s): doc delta

`docs/hollow.md` and the 33 pages `docs/hollow-kinds/<key>.md` are WP-31's and are edited in the branch.  Everything below
is for pages that are not mine.  "Old text" is quoted as it stands on `fp/docz` (checked at dc0a4d6), which rewrites the same
pages and had not landed when this was written.  Most of it is not on factory-next (edca05b) yet: apply this after fp/docz.

(Section 0 is DONE at 836b6c3: fp/docz landed first, its corrections are applied.)

## 0. docs/hollow.md: my page and the docs closer's (for whoever merges second)

`git merge` joins the two versions without a conflict (tried with `git merge-file` on base 3756b6c: 0 conflicts).  Six
sentences that only fp/docz has are then untrue (they speak of the fourteen kinds as all there are).  They are corrected by

    python3 -B <scratch>/factory/runs/wp31s/after_docz.py <worktree>        (--dry shows it and writes nothing)

run once in the tree that holds both; it also writes the page's five tables anew from that tree's rows.  Tried on a trial
merge of the two pages: all six corrected, a second run finds nothing to do, and R-9 (tests/test_hollow_registry.py) is
green on the result.  Commit docs/hollow.md after it.  The six, if you would rather do it by hand:

| where | old | new |
|---|---|---|
| Files, `devices.py` | ``the device framework and registry; `dev_*.py` the fourteen device kinds`` | ``... `dev_*.py` the device kinds, one a module`` |
| Files, after `kspec/` | - | a row: ``| `klines/` | one module a kind of the factory: her lines, thoughts and persona in it, the panel's words; `klines/__init__.py` lists them |`` |
| Files, the browser | ``a v1 kind is never replaced; empty until they are built)`` | ``a v1 kind is never replaced; each lists its kinds' own modules, `kind_<key>.js`, a stub until the kind is built)`` |
| The factory below | ``a device is made only for a kind the game has (`devices.KINDS`, the fourteen today),`` | ``a device is made only for a live kind (`kindspec.live`),`` |
| Debugging, `tools/hive_plans.py` | ``as stamped today (a kind the game has no device for yet is an empty bay)`` | ``as stamped today (a kind that is not live yet is an empty bay)`` |
| The KindSpec registry | ``writes every row as JSON.`` | ``writes every row as JSON; `tools/hollow_docs.py` writes this page's tables from them ("The device kinds").`` |

Three old sentences I left on my branch because fp/docz already has them right (the Echo Cistern's captive is seated, never
kneeling): the hard rule on poses, the `echo` row of the hold.k table, the echo's bullet in "Device tiles".  If fp/docz should
not land, these three must be corrected here.

## 1. docs/testing.md

**Row `test_hollow_registry.py`**: replace the row's beginning and add to it.

* time: "~3 s" stands (2.7 s of the processor once the game is loaded; under this machine's load 17-27 s by the clock).  Its own
  bounds are processor time now, as multiples of a fixed piece of work measured in the same run, the loading of the game apart
  (it grows with every kind whose class and panel are written: 0.3 s with stubs, 1.1 s with 42 of them live).
* first sentence, after "no world made:" -> "the 47 kinds - the first hives' fourteen and the factory's 33, each a stub (`live`
  False: no hive builds one) until its package is done; nothing in the suite knows which are live - every row validates (a
  live one strictly, a stub leniently; the validator refuses ...".
* "the 485 block ids of every world before the factory are pinned by name ... and the 14 anchors are the rows' (R-1)" -> "...
  the factory's 34 after them (485-517 the anchors, 518 the console socket), and every anchor is its row's: label, shape, colour,
  light (R-1); the kinds a hive builds are the live ones alone".
* add: "the factory's 33 in every shared registry: row, class, word module, test module, browser entry, pose, sigil and page
  are there and say the same, and so do the generator's table (shape, places, tier, at least one in every hive) and the
  allocator's model (`tests/data/registry47_model.json`); a stub's modules are empty, a live kind's are not; the 13 things the
  machines give a hand that reaches in, each an item with a drawn sprite and an effect the body knows, Hush Resin of no use on
  anybody".
* "the 32 documented modes are docs/hollow.md's (R-9's part of today)" -> "R-9: the 32 documented modes are docs/hollow.md's,
  its tables have every kind's line in the registry's order and every pose a held body takes; a number in them that is
  behind the rows is told, not failed (`tools/hollow_docs.py --check` fails on it)".

**Row `test_hive_gen.py`**: "built well under a second" -> "built in well under a second of the processor's time; the factory's
kinds never in a v1 hive".

**Row `test_hive_gen2.py`**: "each proved as stamped today (the old kinds' devices, every new kind's placement an empty bay) and
with every device (the new kinds by stand-ins)" -> "each proved as stamped today (the live kinds' devices, every other placement an
empty bay listed in the plan) and with every device; every new kind on a deck and in a hall its row names; a build in under 84 times a fixed piece of work done
beside it (LAYOUT 21.2's 1.5 s on an idle machine)".

**Row `test_hollow_factory_client.py`**: "on the 14 kinds, the 33 new kinds as stubs and three synthetic kinds" -> "on the
registry's 47 kinds, the factory's as the four deck modules list them (a stub until a kind's package draws it), and three
synthetic kinds"; "frame() <= 0.05 ms a device warm" -> "frame() <= 0.05 ms a device warm (the fastest of six rounds of a
hundred frames)"; "188 devices" stands (47 x 4).

**Row `test_hollow_devices.py`**: unchanged ("every `hdev_<kind>` block of the registry has a kind" now means 47).

**After the paragraph on `tools/dump_kindspec.py`** add:

> `PYTHONDONTWRITEBYTECODE=1 python3 -B tools/hollow_docs.py --out <directory outside the repository>` writes docs/hollow.md with
> its tables of every kind (the kinds, the poses, the tile's keys, the economy, the chores) made anew from the registry's rows:
> copy its `hollow.md` over the page after a row changed. `--check` writes nothing and exits 1 with the names of the tables that
> are behind: run it when a wave is closed.

## 2. docs/client.md

**"Block textures"**, the sentence on the device anchors ("a carpet anchor's top is a socket plate - a ring of bone round
black chitin - wearing its kind's sigil (`HDEV_SIGIL`: the pod, ... the Cantor's ring of glyphs), its sides (two rows seen) a
chitin edge and its seam; the loom's stool, the memory chair, the dynamo's axle and the skin vat are drawn as what they
are;"): after "the Cantor's ring of glyphs" add

> ; the factory's 33 have each their own, drawn like them as a mask (`Shape`): the wheel of six plates under its pawl, the drum
> of vials, the barred shelves, the smoking urn, the ring of bells, the arches over a lit floor, the thing with six legs, two
> seated side by side with joined hands, the oval glass, the horn over a key, the twisted spire between two globes, the ribbed
> lungs, the three rings, the spindles and their thread, the thorned trunk, the bellows' sleeve, and so on. A dense mask glows
> less than a fine one (`hdevHalo`), so no plate is a lamp; the new ones keep inside the bone ring, eight of the first hives'
> reach over it (`HDEV_OVER`)

and after "the skin vat are drawn as what they are;" add

> a factory anchor that is no carpet likewise (`HDEV_BODY`, the shape of its block in `sentient/world/blocks.py`): a column of
> vertebrae round the machine's own stuff (`HDEV_STUFF`: chitin, flesh, resin, glass, smoke, nerve), a stool or a chair of bone,
> the sigil small on its seat; `hollow_socket` is the plain bone stool of a further place or a console;

**"Item sprites"**, after the tow tether and the lash, add

> ; what the factory's machines give (`haem`, `bobbin`, `ampoule`, `thornvial`, `bloom`, `resin`, `band`, `reel`, `slate`, `handspool`,
> `canteen`, `homegel`, `reed`): a flask in chitin claws, a bone bobbin of silk, a lit drop in a ribbed collar, an amber tube stopped
> with thorns, a flask with one pale frond, violet resin, a banded cuff with one bead alight, a smoked reel with a face in every
> frame, a bone slate with a deck cut in it, a spool with a hand in its winding, a ribbed flask with a reed, a bowl of golden
> gel with a house in it, a reed with its voice coming off the end

**"Device poses"**: "`hollow/poses_all.js` is poses.js with every registered pose module - none is listed yet - and is what the
browser and the Node tests import" -> "... with every registered pose module - `pose_<key>.js`, one for each of the factory's kinds
that holds someone (30) - and is what ...".  Add at the bullet's end: "A planned kind's module sets the
posture alone (lying, seated, reclined, standing, walking or at work; still and neutral) until its package poses her in the
kind's modes."

**"The kinds' modules"**: "(by deck, a `kind_<key>.js` a kind, through `collect`; all four empty today; a v1 kind is never
replaced)" -> "(by deck, a `kind_<key>.js` a kind, through `collect`: 12, 10, 8 and 3; a v1 kind is never replaced), each a stub
(`stubKind`) until its package draws it".

**"The part library"**: "(the fourteen of today use the plain shapes)" -> "(the first fourteen use the plain shapes)".

## 3. docs/README.md

The row of `hollow.md`: "the device framework and its fourteen machines" -> "the device framework, the registry's 47 machines"; and
at its end "The factory's design and its 33 further kinds: [factory-design/](factory-design/README.md)" -> "... , a page a kind:
[hollow-kinds/](hollow-kinds/)".

## 4. docs/factory-design/design (the design's errata; not mine)

Three things in which the registry follows one design file against another.  Nothing to decide; a line each in errata.md would
spare the next reader the search:

* CLIENT Appendix B gives `mimic`, `murmur` and `ganglion` chairs for anchors; LAYOUT 8.5 (and so blocks.py and
  hive2/table.py `KIND_SHAPE`) gives them stools.  The registry has stools, and textures.js paints the block's shape.
* The canonical table of integration.md 2.2 leaves `shelfward` out of audit D8's list of what is not `distressing`; its row says
  `distressing: False` as alloc.py, the allocator's model and cantor2's fixture do.
* `serum_vial`: the selection says it "clears an infection".  `sentient/life/body.py` `consume()` has no such effect (its
  effects: heal_part, stop_bleeding, cure_poison, pain, ...), so the vial clears poisons for now.  The branch that is wanted there:
  `elif name == "cure_infection": for q in self.parts.values(): q["infect"] = 0.0`, then
  `("cure_infection", 1.0, 0)` beside `cure_poison` in `sentient/items/items.py`.

## 5. After the first live kinds

docs/hollow.md's tables were written anew at eba0b4b (tally, carillon live). Whoever closes a wave does the same with
`tools/hollow_docs.py --check` / `--out`. after_docz.py tried again on fp/docz dc0a4d6f: no conflict, six corrected, R-9 green.
docs/testing.md: test_hollow_framework2.py's geometry time and the registry's R-11 are judged in processor time beside a fixed work.
