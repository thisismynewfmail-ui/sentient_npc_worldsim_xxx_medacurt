# WP-14 post-merge fix 2 (fp/wp14r3) - doc delta (plan 4.6), for the I-C closer

Applies on top of `runs/wp14/doc_delta.md` (WP-14's own delta: apply that first). This fix edited no shared doc. Each entry
gives the target file, the anchor, the old text and the new text. Nothing for `docs/client.md` or `docs/README.md`.

**Nothing for `docs/hollow.md`** on purpose: decisions ("No pregnancy and no birth anywhere in the Hollow") - nothing in any
text of the Hollow refers to pregnancy, birth or offspring. The rule this fix adds lives in the base game's life (the NPC
manager), so its documentation goes into `docs/npc-mind.md` (entry 2), next to the base game's own pregnancy paragraph. A
statement of the rule among the Hollow's hard rules, if wanted, belongs with the package that does the rest of that decision
(never taking a pregnant woman, the old save's let-go) and is the coordinator's to word. WP-14's delta item 3 ("Never a minor
inside") is unchanged by this fix.

## docs/testing.md

### 1. Row `test_hollow_town_watch.py` (as WP-14's delta item 8 leaves it): three fragments

(a) **old** fragment

```
and a girl of 15 out of the world whose last place is in its courtyard brought into the world at its gate spot;
```

**new** fragment

```
and a girl of 15 out of the world (of any town) whose last place is in its courtyard brought into the world at its gate spot; no one born in a hive or its pad - a woman whose pregnancy is due has no birth while she stands in a hive's courtyard or in its pad outside the walls (a birth queued for her there waits too, her pregnancy back on her), and once she walks clear the child comes beside her, clear of every hive and pad in that very tick (never seen in one by the browsers); `npcs._birth` never sets a child at a mother's place in a hive;
```

(b) **old** fragment

```
both at its gate spot, never inside (one of 30 back where he was saved);
```

**new** fragment

```
both at its gate spot, never inside (one of 30, a man, back where he was saved);
```

(c) **old** fragment (in the follower's part)

```
calm or afraid; a catch-up only to the gate) and following again once the player is out;
```

**new** fragment

```
calm or afraid; a catch-up from a place on the open ground far behind only to the gate) and following again once the player is out on open ground she can walk up to (a fright at the Hollow's own about the gate cut short);
```

and its time `~75 s` -> `~90 s` (WP-14's delta sets `~75 s`; the new section adds 10-15 s).

## docs/npc-mind.md

### 2. The F6 switches paragraph: the birth at term never in one of the Hollow's hives

Anchor: the paragraph beginning `The other F6 switches:`. **Old** (its last line):

```
a hand resting on the belly, and the birth at term (with an unknown father, a stranger's genes).
```

**New**:

```
a hand resting on the belly, and the birth at term (with an unknown father, a stranger's genes). Never in one of the
Hollow's hives or within 8 blocks of it (decisions): a due pregnancy waits while the mother stands in a hive's compound,
a hall or its pad - anyone, held or free (one held in a device never comes due there at all: `devices.update_held` runs
no body tick) - and comes at the next five-second look once she is clear (`NPCManager.birth_waits`); a birth queued for
her while she stands there (one come due on the road and queued at a journey's end before a hive's gate, one of her
background life's for a woman come into the world since) waits the same way, her pregnancy put back on her as it was
(`_birth_held`); and a child is set beside her mother only where that place is clear of every hive and its 8 blocks
(`_birth`; else she stays where `activate` brought her into the world, which keeps anyone under 18 out of a hive).
```
