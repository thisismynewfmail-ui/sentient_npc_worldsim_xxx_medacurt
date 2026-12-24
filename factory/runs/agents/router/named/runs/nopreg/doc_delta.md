# NOPREG (fp/nopreg) - doc delta (plan 4.6), for the phase closer

No shared doc was edited. Each entry gives the file, the old text (found once in the docs as of factory-next 90af7d5) and the
new text. docs/hollow.md is read by the words suite like the code, so the entries for it name the rule by `takeable` and
`preg`; the full statement goes into docs/npc-mind.md, beside the base game's own paragraph.

Entries 4 and 5 describe alien_mind.py, alien_actions.py and holds.py as WP-23 has them (fp/wp23, 031c1aa): apply them with or after
WP-23's merge, and drop them if WP-23's own delta says the same.

## docs/hollow.md

### 1. "Hard rules (tested)", the first rule: a second one after it

**old**

```
  device entry, at the F6 button and in background missions. Anyone made younger than 18 while held is let go at once.
```

**new**

```
  device entry, at the F6 button and in background missions. Anyone made younger than 18 while held is let go at once.
* And of those only whom `hollow.takeable` allows: `target_ok`, and the base game's `preg` not set (docs/npc-mind.md). Every
  choice of whom to set out for and every moment of taking asks it - in the world her body, out of it the index's entry
  **and** her record (`takeable_id`: the entry can be behind the record); what cannot be read is refused. A device refuses
  her with "not one it takes" ("It won't take her."). What is done with a woman already held asks `target_ok` alone, so
  nobody is dropped between two devices. Whoever an older save still holds against this rule is let go by the load
  (`HollowManager._heal_let_go`): out of whatever holds her by its own quiet release, set down before the hive's gate on the
  land's height, free, her clock put forward by the time she was held; the hive's alarm stays as saved.
```

### 2. The file table

**old**

```
| `__init__.py` | shared constants (castes, crews, doctrines), `is_hollow`, `masked`, `target_ok`, `held_kind` |
```

**new**

```
| `__init__.py` | shared constants (castes, crews, doctrines), `is_hollow`, `masked`, `target_ok`, `takeable`, `takeable_id`, `held_kind` |
```

### 3. The table of the devices' poses, the cradle: one word out

**old**

```
| `cradle` | curled on the side (fetal), slow sway |
```

**new**

```
| `cradle` | curled on the side, slow sway |
```

### 4. The castes, "Never."

**old**

```
Never. A woman is taken only if `target_ok` (alive, a woman, 18 or older): checked as it chooses her
```

**new**

```
Never. A woman is taken only if `takeable` (alive, a woman, 18 or older, `preg` not set): checked as it chooses her
```

### 5. The tow tether, the first line

**old**

```
`tether_on(H, n, holder, sling=None)` (adult women only; she is taken
```

**new**

```
`tether_on(H, n, holder, sling=None)` (adult women only, and one not yet the hive's only if `takeable`; she is taken
```

### 6. The harrow-ships, `launch`

**old**

```
target it may take (adult women only, checked again over her and at the beam).
```

**new**

```
target it may take (`takeable`: asked again on the way, over her and at the beam; a raid's two picks ask it too).
```

## docs/npc-mind.md

### 7. After the F6 paragraph's "a hand resting on the belly, and the birth at term (with an unknown father, a stranger's genes)."

**old**

```
a hand resting on the belly, and the birth at term (with an unknown father, a stranger's genes).
```

**new**

```
a hand resting on the belly, and the birth at term (with an unknown father, a stranger's genes).

The Hollow never take a pregnant woman (`hollow.takeable`), and a pregnant captive of an older save is let go when it loads,
`t0`/`due` put forward by the time she was held. Out of the world a pregnancy is read from the index entry's `preg` **and**
from her record's `body.pregnant`: `sync_record` rebuilds the entry from `n.d["body"]`, which only a full `to_json`
refreshes, so the entry of a woman who conceived in the world can be empty while her record is right.
```

## docs/testing.md

### 8. A new row after `test_hollow_safety.py`'s

```
| `python tests/test_hollow_nopreg.py [ask ships cantor put load aliens]` | ~12 s | whom the Hollow never take (`hollow.takeable`), on stand-ins: every way of taking or choosing someone driven twice, with an adult woman who must be taken and with a pregnant one who must be left exactly as she was - the ships' launch, way, hover, beam, reckoned roll, raid picks and unseen fetch, the raids and lures out of the world, a device's put in and out of the world, the Sorting Maw's intake, the player's canister, the units' sting, grab, carry, stalk, lure, cord and crown; a woman already held is still moved; whoever an older save holds is let go at a load from each of fourteen ways of being held, in a v1 hive and a factory hive - before the gate, her clock put forward once, nothing else touched, and the ships' and the units' next steps do not take her back. |
```

### 9. The row of `test_hollow_saves.py`, a last clause

The docs have no row for this suite yet: WP-13's delta adds it (runs/wp13/doc_delta.md, line 103). This is the clause to end it
with.

```
an older save's pregnant captives - planted in eleven ways by the game's own functions, saved and loaded again - each let go before the hive's gate, on the ground, her pregnancy put forward by the time she was held, no birth of it, every other captive's place and the alarm as saved
```
