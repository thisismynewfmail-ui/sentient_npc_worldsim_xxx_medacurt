"""make_delta.py <root>: runs/z6/doc_delta.md from the entries below; every old text must be found once in the document as it is in <root>."""
import json, os, re, subprocess, sys
root = sys.argv[1]
S = "/tmp/claude-0/s/700943689241/scratchpad/factory"
O = S + "/out/z6"
sys.path.insert(0, root)
sys.dont_write_bytecode = True
from sentient.hollow.hive2 import variants as VR
N = json.load(open(O + "/doc/numbers.json")) if os.path.exists(O + "/doc/numbers.json") else {}
num = lambda k, d="(…)": str(N.get(k, d))
def doc(p):
    return open(os.path.join(root, p), encoding="utf-8").read()
def between(p, a, b):
    """The document's text from the line that starts with a up to (without) the line that starts with b."""
    t = doc(p)
    i = t.index("\n" + a) + 1
    return t[i:t.index("\n" + b, i) + 1]
def line(p, start):
    ls = [q for q in doc(p).split("\n") if q.startswith(start)]
    assert len(ls) == 1, (p, start, len(ls))
    return ls[0]
E = []                                  # (file, title, old, new)
def entry(p, title, old, new):
    n = doc(p).count(old)
    assert n == 1, "%s: %s: found %d times" % (p, title, n)
    assert old != new, title
    E.append((p, title, old, new))

# ------------------------------------------------------------------------------------------------------------- docs/hollow.md
H = "docs/hollow.md"
old = line(H, "| `hive_gen2.py`, `hive2/` |")
new = old.replace("the portal graph, tubes (docs/factory-design/design/layout.md) |",
                  "the portal graph, tubes; `variants.py`: the sixteen proved layouts a hive's seed chooses from, `turn.py`: the frame a "
                  "hall is built through when it stands in another sector (docs/factory-design/design/layout.md) |")
entry(H, "The file table, the generator's row: the two new modules", old, new)
old = "   `zones`, `r` and `escaped_r`.\n4. Device records from the blueprint"
new = """   `zones`, `r` and `escaped_r`.

   Which factory a hive is, its seed says: `hive_gen2.variant_of(seed)` picks one of the sixteen entries of
   `hive2/variants.TABLE` - which hall stands in which sector of decks 2 and 3, which of its proved forms a hall takes,
   where a Long Throat winds - and the plan carries its number as `plan["variant"]` (0: the first plan, cell for cell as
   before). The second hive a player finds is a different place, learnt anew; the column, the towers, the spokes and the
   Long Throat, every hall's name, size, devices and place in the flow are the same in all sixteen, and nothing is ever
   mirrored. A hive's record holds the seed and **not** the variant - every rebuild derives it again - so the table's
   order, its length and its salt never change once a hive has been founded with them (tests/test_hive_gen2.py holds
   sixteen real hives' seeds to it). `variant=` of `build_hive2` is for tests and tools. layout.md 10.5 and 10.6 have the
   rules, the table and a sketch of each.
4. Device records from the blueprint"""
entry(H, 'The founding of a hive, "Generator v2": which layout a hive is (a paragraph after the record\'s keys)', old, new)

# ----------------------------------------------------------------------------------------------------------- docs/testing.md
T = "docs/testing.md"
old = line(T, "| `python tests/test_hollow_route.py [--quick]` |")
new = old.replace("| `python tests/test_hollow_route.py [--quick]` | ~10 s |",
                  "| `python tests/test_hollow_route.py [--quick] [--variants all\\|none\\|3,7] [--sizes small,medium,large] [--day N] "
                  "[--only-variants]` | %s (`--variants all`: %s) |" % (num("route_default"), num("route_all")))
new = new.replace("on one plan per size: every walked cell has its segment",
                  "on one plan per size, and its graph, routes and escapes on a layout variant that changes by the day (`--day N` "
                  "repeats a day's, `--variants all` takes every one, `--only-variants` leaves the first plan out): every walked "
                  "cell has its segment")
assert new.count("--only-variants") == 2, new[:600]
entry(T, "test_hollow_route.py's row: the options and the time", old, new)
old = line(T, "| `python tests/test_hive_gen2.py [--quick] [--jobs=N]` |")
new = old.replace("| `python tests/test_hive_gen2.py [--quick] [--jobs=N]` | ~70 s on two cores (`--quick` ~15 s, `--jobs=1` ~120 s) |",
                  "| `python tests/test_hive_gen2.py [--quick] [--jobs=N] [--variants all\\|none\\|3,7] [--sizes small,medium,large] "
                  "[--day N] [--only-variants]` | %s on two cores (`--quick` %s, `--variants all --only-variants` %s, by night) |"
                  % (num("gen_default"), num("gen_quick"), num("gen_all")))
assert "--day N" in new
new = new.rstrip()
assert new.endswith(" |")
new = new[:-2] + ("; the layout variants (layout.md 10.6), every check above for every one of the fifteen beside the first plan, in every "
                  "size, for a harvest and a labour hive (`--variants all`; a plain run takes one a size and `--quick` one, others every "
                  "day, `--day N` repeats a day's), and against the first plan: the same rooms, hall sizes, devices, slots, growth slots, "
                  "mains, tanks, doors, stations and belts, no placement mirrored or bent (each compared as seen from its own front), "
                  "no two decks open into each other, every spoke looks into its hall, the Long Throat nowhere under three wide and "
                  "inside its square, the Crown closed but for its seal-door, no hall more than %s times as far from the gate, half the "
                  "extent within siting's; a real hive's seed gives the same geometry in its own dressing; the table itself, the "
                  "pinned seeds, sixteen founded hives' seeds and what they were founded as |" % num("walk_more"))
entry(T, "test_hive_gen2.py's row: the options, the time, the variants", old, new)

# ------------------------------------------------------------------------------------------------------------- the layout design
L = "docs/factory-design/design/layout.md"
old = between(L, "### 10.5 What the seed varies", "-------")
old = old.rstrip("\n")
WORD = {"S": "Sanguine", "R": "Recovery", "W": "Warm", "C": "Crown"}
WORD3 = {"C": "Coil", "N": "Night/Deep", "G": "Galley/Well", "L": "Loom"}
FORM = {
    ("wing", "over"): "wing half round", ("keepers", "paddock"): "Keepers' Hall behind the Paddock",
    ("gallery", "north"): "north gallery (small)", ("sanguine", "behind"): "wards behind the lane",
    ("sanguine", "over"): "wards behind the lane, changed over", ("sanguine", "ends"): "wards at the ends",
    ("recovery", "arcade"): "Recovery arcade", ("warm", "far"): "Root Hall at the far end", ("warm", "south"): "Root Hall through a long wall",
    ("warm", "north"): "Root Hall through the other long wall", ("crown", "over"): "Vault and Murmur changed over",
    ("coil", "narrow"): "narrow Coil Hall", ("loom", "over"): "Atelier and Studio changed over", ("galley", "over"): "Galley and Well changed over",
    ("sleep", "over"): "Night Ward and Deep Rock changed over"}
DIAG = {VR.NE: "NE", VR.NW: "NW", VR.SW: "SW"}
seeds = {}
sk = open(O + "/sheets/" + ("sketch_final.txt" if os.path.exists(O + "/sheets/sketch_final.txt") else "sketch_medium.txt"), encoding="utf-8").read()
parts = re.split(r"(?m)^(?=variant \d+ \()", sk)
SK = {}
for p in parts:
    m = re.match(r"variant (\d+) \(.*?\), (\w+); seed (\d+)\n(.*)", p, re.S)
    if m:
        SK[int(m.group(1))] = (int(m.group(3)), m.group(4).rstrip("\n"))
assert sorted(SK) == list(range(len(VR.TABLE))), sorted(SK)
rows = []
for i, v in enumerate(VR.TABLE):
    if i:
        assert VR.variant_of(SK[i][0]) == i, (i, SK[i][0])
    f = []
    for deck1 in ("wing", "keepers", "gallery"):
        if v.forms.get(deck1):
            f.append(FORM[(deck1, v.forms[deck1])])
    size = "medium"
    for key in ("sanguine", "recovery", "warm", "crown", "coil", "loom", "galley", "sleep"):
        w = None if v.plain else v.form(key, size)
        if w:
            f.append(FORM[(key, w)])
    me = v.forms.get("meander") or {}
    f += ["Long Throat winds %s on deck %d" % (DIAG[b], d) for d, b in sorted(me.items())]
    if v.forms.get("quads"):
        f.append("inner rooms moved")
    rows.append("| %d | %s | %s | %s | %d |" % (i, " ".join(v.d2), " ".join(v.d3), "; ".join(f) or "the first plan", SK[i][0]))
table = "\n".join(rows)
sketches = "\n\n".join("```\nvariant %d   deck 2: %s   deck 3: %s\n%s\n```" % (i, " ".join(VR.TABLE[i].d2), " ".join(VR.TABLE[i].d3), SK[i][1]) for i in range(len(VR.TABLE)))
new = """### 10.5 What the seed varies (and what it never does)

Two things.

* **The layout variant** (10.6): which of sixteen proved plans a hive is - which hall stands in which sector of decks 2 and
  3, which of its forms a hall takes, where a Long Throat winds. `hive_gen2.variant_of(seed)`, a salted hash; variant 0 is
  the plan of sections 4 - 6, cell for cell.
* **Dressing**: the lining's flesh patches (v1's salted `_noise`; flesh, carapace and bone are all opaque cubes, so walking
  and light never change), the gallery taste (v1's `gallery_cfg`), the spawn points, the veins' colour phase (client).

With the site and the rotation (siting's own seed) that is what makes two hives of one doctrine and size different places:
the second hive has to be learnt anew. Never varied: the skeleton (the column, the stair towers, the spokes, the Long
Throat's square, the seal-doors), so nobody is ever lost; the extents; the halls' names, their sizes (one form of the Coil
Hall is five cells narrower), their own devices, slots (a hall fills its first `count` slots in its fixed order, the rest
become growth alcoves), lamps and rails, and the way people come to them; the flow (intake -> Fold -> Works -> Engine, belts
to gullets to capsules); the handedness of anything - a hall is turned and moved, never mirrored. Doctrine and size vary how
many devices fill the halls.

So a walk proof holds for every seed of a variant: `tests/test_hive_gen2.py` compares two seeds of the first plan cell for
cell per doctrine x size, and one more seed per variant (a seed that changed a walk would be a bug).

### 10.6 The layout variants

**Whose choice.** `variants.TABLE` holds sixteen entries, each a composition: an arrangement of deck 2's four hall groups
(S the Sanguine Hall with its side halls, R the Recovery Wing, W the Warm Gallery with the Root Hall, C the Choir Crown with
the Cognition Vault), one of deck 3's (C the Coil Hall, N the Night Ward with the Deep Rock, G the Galley and the Well Hall,
L the Loom Hall with the Atelier of Hands and the Wrights' Studio), both read east, south, west, north; and the forms. Each
is as likely as any other (1 in 16). No two entries have the same pair of decks. The Recovery Wing, the Choir Crown, the
Loom Hall and the Night Ward are found in all four sectors, the Sanguine Hall, the Warm Gallery and the Coil Hall in three
(never south), the Galley with the Well Hall in two (west and east).

**Save format.** A hive's record holds its seed and not its variant; every rebuild (a load, a growth slot built out, a plan
message) derives it again. The table's order, its length and `SALT` therefore never change once a hive has been founded
with them; a new layout needs a new generation. `PINNED` seeds (1234, 77, 7, 3) are the first plan whatever the table holds:
the suites' counts, recorded plans and tuned runs were made with them.

**How a hall is built elsewhere** (`turn.py`). Every hall is written once, in the coordinates of sections 5 and 6. Its
builder is handed a frame, `v = h.at(k, dx, dz)`: k quarter turns round the column's axis (30.0, 30.0), then a shift. What
it asks of the frame - carve, block, rail, stair run, belt, door, room, device with its parts, slot cells, footprint and
paths - lands in the plan turned by the stamp's own rule (`blueprint.rotate_meta`, `devices.SPEC_*`), and what it reads back
comes in the hall's own coordinates. `h.at()` without a turn is `h` itself, so the first plan is built by the very calls it
always was. Rooms' boxes, devices, alcoves, stations, tanks, belts and tubes keep their shapes in the plan: siting, stamping,
routing, logistics, growth and the plan message do not know that there are variants (`plan["variant"]` tells who asks).

**What a sector asks of a hall it was not drawn for** is written once, in `SHIFT` and `ROOM_FOR`:

* East belongs partly to the South-East Tower: a hall whose floor comes nearer the core than x 66 ends at z 42, so the
  tower's corridor (z 44..48) stays behind its seal-door.
* The Crown keeps its own seal-door as the only way in: it stands off the Long Throat or, where the plan has no room for
  that, behind a choir screen - bars three high under a beam of bone, the dais seen through it - with the seal-door in it.
* The Sanguine Hall lies so that its spoke opens past the last orrery, the Recovery Wing so that it opens on a tree: the
  designed sightlines (10.3) hold in every sector.
* A form a place has no room for gives way to the next that fits (the plan's edge, the West Tower, the South-East Tower).
* Where a vault of full height on deck 3 lies under a grate, a pipe or resin on a footing of deck 2, the vault stays a cell
  lower: two decks are always parted by a solid cell.

**The forms.** Deck 1's west wing half round (the racks south of its corridor, the pens north); the Keepers' Hall behind the
Paddock; a small hive's one Shelf Ward gallery north of the Bell-Well; the Sanguine Hall's side halls behind the keepers'
lane (either way round) or at its two ends, the Mending Hall then in the inner quadrant beside the hall's spoke, between
the landing and the Long Throat; the Recovery Wing in bays under an arcade, one a tree; the Root Hall at the Warm Gallery's
far end or through one of its long walls; the Crown's vault and Murmur alcoves changed over; a Coil Hall five cells narrower;
the Loom Hall's, the Galley's and the Night Ward's pairs changed over; the Mill Hall, the gut annex and the quarters of deck 3
in other quarters of the inner ring; and one quarter of a Long Throat that winds: past a spoke it swings out, never beyond the
square the ring touches at its spokes, crosses its circle on the diagonal and swings in before the next spoke, never narrower
than three cells. The quarter of the South-East Tower always runs true.

| variant | deck 2: E S W N | deck 3: E S W N | forms (a medium hive) | a seed that is it |
|---|---|---|---|---|
%s

`python tools/hive_plans.py medium harvest <seed> --full` prints any of them in full (Appendix A's legend).

**Sketches** (medium, harvest; one letter for 3 x 3 cells, deck 2 on the left, deck 3 on the right, the gate's side at the
top). `=` the spokes and the Long Throat, `O` the column and its landing, `t` the stair towers, `-` doorways and connectors, `+`
small alcoves. Deck 2: `S` the Sanguine Hall, `g` its Mill Gallery, `w` the Lower Ward, `m` the Mending Hall, `R` the Recovery
Wing, `W` the Warm Gallery, `o` the Root Hall, `C` the Choir Crown, `v` the Cognition Vault. Deck 3: `E` the Coil Hall, `L` the Loom
Hall, `a` the Atelier of Hands, `s` the Wrights' Studio, `G` the Galley, `Q` the Well Hall, `N` the Night Ward, `D` the Deep Rock,
`M` the Mill Hall, `u` the gut annex, `q` the quarters.

%s""" % (table, sketches)
entry(L, '10.5 rewritten ("What the seed varies"), a new 10.6 "The layout variants" after it', old, new)

old = 'def build_hive2(seed, doctrine="harvest", size="medium", grown=(), blocks=True):\n    h = Hive2(seed, doctrine, size)            # Grid over EXTENT_BOX[size] + 2 (a tight static box per size)'
new = 'def build_hive2(seed, doctrine="harvest", size="medium", grown=(), blocks=True, variant=None):\n    h = Hive2(seed, doctrine, size, variant)   # Grid over EXTENT_BOX[size] + 2 (a tight static box per size);\n                                               # variant None: variant_of(seed) (10.6; tests and tools ask for one)'
entry(L, "14.1 the signature", old, new)
old = "    deck1(h); deck2(h); deck3(h)               # rooms, each room's structures and devices (4-6), then the deck's\n                                               # rails step after its last carve (D7)"
new = "    deck1(h); deck2(h); deck3(h)               # rooms, each room's structures and devices (4-6), every lower hall through\n                                               # its variant's frame (10.6), then the deck's rails step after its last\n                                               # carve (D7)"
entry(L, "14.1 the decks are built through frames", old, new)
old = ' "gen": 2, "w": 60, "d": 60, "skirt": 6, "seed": int, "doctrine": str, "size": str,\n'
new = ' "gen": 2, "w": 60, "d": 60, "skirt": 6, "seed": int, "doctrine": str, "size": str,\n "variant": int,                                   # the layout variant the seed gave (10.6); not in the hive\'s record\n'
entry(L, "15 the plan's key", old, new)
old = "| l | the walk per deck is printed (cells per deck and level, nav and walkcheck seconds) | - |\n"
new = old + ("| m | the variants (10.6): for each of the fifteen beside the first plan, in every size, harvest and labour (`--variants all`, by "
             "night; a plain run takes one a size, `--quick` one of all, others every day), checks a - k again and, against the first plan "
             "of its size and doctrine: the same rooms with their kinds, decks and hall sizes; the same placements, each compared as seen "
             "from its own anchor with its front to the north (parts, slots, paths, footprint, stand: nothing mirrored); the same mains, "
             "tanks, doors, stations and belts; two decks parted by a solid cell everywhere but at the column, the stairs and the shafts; "
             "every spoke's view at least 20 cells or the first plan's; the Long Throat at least three wide; the Crown's dais out of reach "
             "without the key; no hall over %s times as far from the gate; the extent within siting's; a real hive's seed building it cell "
             "for cell but for the dressing | %s |\n" % (num("walk_more"), num("matrix_line")))
entry(L, "21.2 the variants' checks (a row after l)", old, new)
old = "One plan per size (seed 1234; harvest and archive, which builds the most Tier C kinds):\n"
new = old.rstrip("\n").rstrip(":") + ("; and one layout variant (10.6), another every day, every one with\n`--variants all`):\n")
entry(L, "21.3 the route graph over a variant", old, new)

head = """# WP-Z6 (fp/z6) - doc delta (plan 4.6), for the phase closer

No shared doc was edited. Each entry gives the file, the old text (found once in the docs as of factory-next %s) and the new
text. Entry %d carries the table and the sketches of the sixteen layouts; both are printed from the code (out/z6/doc/make_delta.py
asserts every old text and every seed in the table).

""" % (subprocess.run(["git", "-C", root, "rev-parse", "--short", "factory-next"], capture_output=True, text=True).stdout.strip(),
       [t.startswith("10.5 rewritten") for _p, t, _o, _n in E].index(True) + 1)
out, last, n = [head], None, 0
for p, title, old, new in E:
    if p != last:
        out.append("## %s\n" % p); last = p
    n += 1
    fence = "````" if "```" in new or "```" in old else "```"
    out.append("### %d. %s\n\n**old**\n\n%s\n%s\n%s\n\n**new**\n\n%s\n%s\n%s\n" % (n, title, fence, old.rstrip("\n"), fence, fence, new.rstrip("\n"), fence))
open(S + "/runs/z6/doc_delta.md", "w", encoding="utf-8").write("\n".join(out))
print("%d entries, %d lines" % (n, "\n".join(out).count("\n")))
