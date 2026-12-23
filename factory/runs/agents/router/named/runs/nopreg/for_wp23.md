# For WP-23, from NOPREG: where `hollow.takeable` goes in your three files

Decision (decisions.md, "No pregnancy and no birth anywhere in the Hollow"): the Hollow never takes a pregnant woman,
checked at the moment of taking. The function is committed on fp/nopreg as 75600db (sentient/hollow/__init__.py):

- `takeable(n_or_rec)`: target_ok and not pregnant. An NPC, an index entry or a record; whatever cannot be read is refused.
- `takeable_id(npcs, nid)`: by id. Use it for anyone who may be out of the world: it reads the index AND her record.

Line numbers are those of factory-next f43b66c. Words: `pregnan*` may not appear in a comment or docstring under
sentient/hollow (tests/test_hollow_words.py); say "takeable".

## READ FIRST: two lines where the plain swap does harm

alien_mind.py 388-392 (Sentinel) and 722-725 (Reaper): `if target_ok(o): subdue / elif not minor(o): HollowFight`.
If only the `if` changes, a pregnant intruder falls into the `elif` and is FOUGHT, which today never happens to a woman
there. The `elif` must leave her out as it leaves out a minor (the alarm only):

    388  if o is not None and takeable(o):
    391  elif o is None or not (AA.minor(o) or target_ok(o.sex, o.age, o.alive)):
    722  if o is not None and takeable(o):
    724  elif pc.get("dist", 99.0) < 10.0 and (o is None or not (AA.minor(o) or target_ok(o.sex, o.age, o.alive))):

(target_ok in the `elif` = "a woman": one who passed the `if` never gets there, so what is left is exactly the refused.)
Your call, not decided anywhere: alien_mind 321 (a blow answered) and HollowFight.start 1294 still let a unit fight a
pregnant woman who struck it. I would treat her as `minor` there too. I have put it to the coordinator.

## alien_mind.py (import line 33: add takeable)

| line | now | becomes | why |
|---|---|---|---|
| 150 | `if target_ok(o.sex, o.age, o.alive):` | `if takeable(o):` | who counts as a specimen: no unit sets out for her (she lands in "cover", as other people do) |
| 213 | `target_ok(her.sex, her.age, her.alive) and AA.HollowSubdue._ok(her, n.id)` | `takeable(her) and AA...` | the ship's crew going in after her |
| 248 | `(o.body.unconscious and target_ok(o.sex, o.age, o.alive))` | `(o.body.unconscious and takeable(o))` | the strip reflex on a senseless woman not yet theirs; the `o.d.get("taken")` half stays |
| 388, 391 | see above | see above | the Sentinel's intruder |
| 722, 724 | see above | see above | the Reaper's intruder |
| 876 | `if not target_ok(o.sex, o.age, o.alive) or o.d.get("taken") ...` | `if not takeable(o) or ...` | whom a Mask lures |

Leave: 1107-1165 (orders and moves of women already the hive's).

## alien_actions.py (import line 33: add takeable)

| line | now | becomes | why |
|---|---|---|---|
| 397 | `if not her.alive or is_hollow(her) or not target_ok(...)` | `... or not takeable(her)` | stun: refused before the lash or the sting |
| 428 | `if is_hollow(her) or not target_ok(...)` | `... or not takeable(her)` | take(): the moment of taking |
| 1350 | same, in HollowSubdue._ok | `... or not takeable(her)` | the grab's start |
| 1441 | `if her is None or not her.alive or not target_ok(...)` | add `or not (her.d.get("taken") or takeable(her))` | the carry's start: one not yet the hive's. One already led stays target_ok's, or its unit could neither lead nor drop her |
| 2751 | `target_ok(her.sex, her.age, her.alive)` in _target_ok | `takeable(her)` | the raid's stalk and pick (covers 2703 and 2774) |
| 2971 | same, in HollowLure's _ok | `takeable(her)` | the lure |
| 3196 | `if is_hollow(her) or not target_ok(...)` | `... or not takeable(her)` | the lure sprung: before the sting |

## holds.py (import line 59: add takeable)

| line | now | becomes | why |
|---|---|---|---|
| 944 | `_tether_on`'s first check | add after it: `if not n.d.get("taken") and not takeable(n): return False` | the cord on one not yet theirs (then H.take at 966) |
| 1790 | `_crown_on`'s first check | add after it: the same line | a crown makes her the hive's (1819, 1821) |

Leave 1229 and 1996: a cord or a crown she already wears (let go if made younger than 18).

## What is already guarded elsewhere (do not repeat)

devices.put and put_record (so the Maw's intake), place_from_capsule, every pick and the beam in ufo.py, and
cantor._pick_victim. A put refuses with "not one it takes"; your Keeper's fallback (alien_actions 1794-1801) sends her to a
station, then a pen, which only an F6-made pregnancy can reach.

## How it is checked

tests/test_hollow_nopreg.py drives these paths and prints SKIP while the file does not name takeable. Once yours does, the
same checks must pass with no edit to the test. Until then a woman let go at a load can be taken again by a unit that sees
her at the gate, because alien_mind 150 and alien_actions 428 still say yes to her.
