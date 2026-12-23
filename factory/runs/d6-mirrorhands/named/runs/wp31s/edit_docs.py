"""WP-31's edits of docs/hollow.md, on whichever version of the page stands (this branch's, or the docs closer's fp/docz):
    python3 -B edit_docs.py <worktree> <page in> <page out>
Every anchor is a text both versions hold once; the tables between the marks are the worktree's tools/hollow_docs.py's.
The last part corrects sentences only the closer's version has."""
import importlib.util
import sys
import textwrap

W, src, dst = sys.argv[1:4]
sys.dont_write_bytecode = True
sys.path.insert(0, W)
spec = importlib.util.spec_from_file_location("hollow_docs", W + "/tools/hollow_docs.py")
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)
page = open(src, encoding="utf-8").read()


def once(old, new):
    global page
    if page.count(old) != 1:
        sys.exit("found %d times, not once: %r" % (page.count(old), old[:140]))
    page = page.replace(old, new)


def maybe(old, new):
    """An edit of the closer's version alone: applied where its text stands."""
    global page
    n = page.count(old)
    if n > 1:
        sys.exit("found %d times: %r" % (n, old[:140]))
    if n:
        page = page.replace(old, new)
    print("  %s: %s" % ("applied" if n else "not in this version", old[:90].replace("\n", " ")))


def block(name):
    a, b = H.marks(name)
    return "%s\n%s" % (a, b)


# ---- blocks and items
once("## Blocks (`sentient/world/blocks.py`, appended; ids 452-484)", "## Blocks (`sentient/world/blocks.py`, appended; ids 452-518)")
once("""`hdev_rest` (carpet), `hdev_nexus` (carpet). All carry the tag `hollow_device` (the browser treats them as interactive).
`B.HOLLOW_DEVICE[kind]` and `B.DEVICE_KIND[bid]` map kinds and ids.
""", """`hdev_rest` (carpet), `hdev_nexus` (carpet): ids 471-484. The factory's 33 follow in the registry's order, 485-517
("The device kinds" lists them all). All carry the tag `hollow_device` (the browser treats them as interactive).
`B.HOLLOW_DEVICE[kind]` and `B.DEVICE_KIND[bid]` map kinds and ids. Ids are never reordered: a saved hive keeps them.
`hollow_socket` "Hollow Socket" (518, a stool) stands at a device's further places and at its console, under the device's
own mesh; its tile `{"type": "hpart", "dev": id}` names the device.

A carpet's top is a socket plate, a ring of bone round black chitin, with the kind's sigil lit in it (`HDEV_SIGIL` in
textures.js: a mask drawn with its `Shape`). A factory anchor that is no carpet is painted as what it is (`HDEV_BODY`): a
column of vertebrae, a stool or a chair of bone, its sigil let into the machine's own stuff - flesh, amber resin, dark
glass, smoke, nerve.
""")
once("""`hollow_gel` "Nutrient Gel" (food), `hollow_lash` "Neural Lash" (weapon; a blow stuns: `weapon.stun`).
""", """`hollow_gel` "Nutrient Gel" (food), `hollow_lash` "Neural Lash" (weapon; a blow stuns: `weapon.stun`).

What the factory's machines give a hand that reaches into them (`economy.LOOT`: from which tray or stock, and what one is
worth to the hive's ledger):

| item | what it is | what it is good for |
|---|---|---|
| `haem_flask` "Haem Flask" | red cells the Orrery kept | sold (30) |
| `clot_silk` "Clot-Silk Bobbin" | the Spinneret's thread | medicine: stops bleeding, helps a wound close |
| `ichor_vial` "Ichor Vial" | the Bellows' broth | medicine: a wound heals, pain eases |
| `serum_vial` "Serum Vial" | what the Thorn draws | medicine: clears a poison |
| `bloom_flask` "Bloom Flask" | cells from the Root Bloom | sold dear (95) |
| `hush_resin` "Hush Resin" | what the Cradles leave and the Censer burns | a material; of no use on a person, ever |
| `hive_band` "Hive Band" | a band off the Carousel's or the Spindle's reel | goods |
| `mimic_reel` "Mimic Reel" | a face's moods, as the Mimic Glass kept them | goods |
| `design_slate` "Design Slate" | a plan drawn at the Lathe | sold (80) |
| `hand_spool` "Hand-Pattern Spool" | a trade's motions, from the Mirror Hands | sold (70) |
| `drip_flask` "Drip Flask" | the Orchard's drip | drink, a little food |
| `home_gel` "Gel of Home" | gel the Palate taught the taste of somewhere | food |
| `voice_reed` "Voice-Reed" | a kept voice, from the Consoler | goods |
""")
# ---- the poses and the tiles
once("""
`hold.m` (mode) drives the head, eyes and struggle: struggle, panic, plead, call, defiant, endure, watch, talk, sag,""", """
The factory's poses, from the rows. Each is in its kind's own module (`web/js/hollow/pose_<key>.js`, `registerPose`), all of
them neutral, her body where the server's position and yaw put it. A planned kind's is a plain placeholder of its posture:

%s

`hold.m` (mode) drives the head, eyes and struggle: struggle, panic, plead, call, defiant, endure, watch, talk, sag,""" % block("poses"))
once("""cradle `pulse`, dynamo `sp` (step speed).
""", """cradle `pulse`, dynamo `sp` (step speed).

The published keys of every kind, from the rows (`st`; the generic `on`, `fault`, `broken`, `gr` and `clue` may go out for
any). What a factory kind's keys say is on its page (docs/hollow-kinds/):

%s
""" % block("state"))
# ---- the kinds
once("""### The device kinds (dev_*.py)

""", """### The device kinds (dev_*.py)

The registry knows 47: the fourteen of the first hives and the 33 of the factory. Hives build and staff only the kinds
whose row says `live` (`kindspec.live`). A planned kind has its row, its block, its page and empty modules; a factory
hive's plan holds its places all the same (`plan["reserved"]`), and they stand there as empty, walkable bays. A kind's
package touches that kind's own files and nothing shared:

| file | what it holds |
|---|---|
| `sentient/hollow/kspec/<key>.py` | its row: what the kind is, holds, makes and uses |
| `sentient/hollow/dev_<key>.py` | the procedure and its hooks, its panel's `controls` |
| `sentient/hollow/klines/<key>.py` | her lines, thoughts and persona in it, the panel's words |
| `tests/kinds/<key>.py` | its own checks (`checks(ctx)`) |
| `web/js/hollow/kind_<key>.js` | its model, light, sound and effects |
| `web/js/hollow/pose_<key>.js` | how a body is held in it (not the Tally Spindle, the Lull Censer and the Calling Carillon: they hold nobody) |
| `docs/hollow-kinds/<key>.md` | its page |

The tables of this page that name every kind are written from the rows, between marks like the next line's. To change one,
change the row, run `PYTHONDONTWRITEBYTECODE=1 python3 -B tools/hollow_docs.py --out <directory outside the repository>` and
copy its `hollow.md` over this page; `--check` names the tables that are behind. Hives: how many a small / medium / large one
has, a range where the doctrine decides. A passing place is not counted as room for captives; a care kind mends.

%s

What each draws, makes and uses in a factory hive (`kindspec.field(kind, name, 2)`; economy.py reads it), by the game hour. A
kind's page says what its rates are counted by - a place, a device, a session. A name without a number is needed or given,
at no rate of its own. Power: what each place at work draws, and what the device draws idle or not; heat: the warmth it
needs. Let go: the order in which a deck that runs short lets its machines go, 1 first, 5 (care) last, a dash never.

%s

What the hive's people do at a kind, opened by the row's rule and taken by whoever of those castes is free. Where nobody is
near to see it, it is done after the last column's hours. Repairing a fault and regrowing a broken device come to every
kind of a factory hive by themselves, and a Wright's service to one with dials or a lever of sabotage
(`kindspec.GENERIC_CHORES`). (factory): in a factory hive only.

%s

What the kinds of the first hives do:

""" % (block("kinds"), block("economy"), block("chores")))
# ---- what only the closer's version says
print("the closer's version alone:")
maybe("`dev_*.py` the fourteen device kinds |", "`dev_*.py` the device kinds, one a module |")
maybe("(`KINDS`: the kind at index i owns anchor block 471 + i) |\n", "(`KINDS`: the kind at index i owns anchor block 471 + i) |\n"
      "| `klines/` | one module a kind of the factory: her lines, thoughts and persona in it, the panel's words; `klines/__init__.py` lists them |\n")
maybe("""kinds by deck, merged with the fourteen - a v1 kind is never replaced; empty until they are built) with
`kinds_common.js` (tiers, LOD radii and budgets, `stubKind`, the seat, glow and pulse helpers, `collect`), all built
from""", """kinds by deck, merged with the fourteen - a v1 kind is never replaced; each lists its kinds' own modules,
`kind_<key>.js`, a stub until the kind is built) with `kinds_common.js` (tiers, LOD radii and budgets, `stubKind`, the
seat, glow and pulse helpers, `collect`), all built from""")
maybe("a device is made only for a kind the game has (`devices.KINDS`, the fourteen today),", "a device is made only for a live kind (`kindspec.live`),")
if "a kind the game has no device for yet, and an" in page:
    once("a kind the game has no device for yet, and an", "a kind that is not live yet, and an")
maybe("as stamped today (a kind the game has no device for yet is an empty bay)", "as stamped today (a kind that is not live yet is an empty bay)")
maybe("""`PYTHONDONTWRITEBYTECODE=1 python3 -B tools/dump_kindspec.py --out <path outside the repository>` writes every row as
JSON.
""", """`PYTHONDONTWRITEBYTECODE=1 python3 -B tools/dump_kindspec.py --out <path outside the repository>` writes every row as
JSON; `tools/hollow_docs.py` writes this page's tables from them ("The device kinds").
""")
# (a paragraph the edits above left with an over-long line is set anew)
paras = page.split("\n\n")
for i, para in enumerate(paras):
    if para.startswith("Browser, `web/js/hollow/`:") and any(len(ln) > 122 for ln in para.split("\n")):
        paras[i] = textwrap.fill(" ".join(para.split()), 120, break_long_words=False, break_on_hyphens=False)
page = "\n\n".join(paras)
page = H.written(page, H.tables())
with open(dst, "w", encoding="utf-8") as f:
    f.write(page)
long_ = [i + 1 for i, ln in enumerate(page.split("\n")) if len(ln) > 122 and not ln.startswith("|")]
print("written: %d lines; over-long lines of prose: %s" % (page.count("\n"), long_))
