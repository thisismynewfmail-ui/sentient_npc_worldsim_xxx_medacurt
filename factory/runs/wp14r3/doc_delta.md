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
and a girl of 15 out of the world (of any town) whose last place is in its courtyard brought into the world at its gate spot; no one born in a hive or its pad - a woman whose pregnancy is due has no birth while she stands in a hive's courtyard or in its pad outside the walls (a birth queued for her there waits too, her pregnancy back on her), and once she walks clear the child comes beside her, clear of every hive and pad in that very tick (never seen in one by the browsers); `npcs._birth` never sets a child at a mother's place in a hive or its pad; one pregnancy, one child, and none while the Hollow has her - her town's background job sent before she was taken and back after it brings none, one comes once she is free and clear, and one too when she had it in the world or waited in a pad and left the world with it, written to disk meanwhile or not;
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

and its time `~75 s` -> `~270 s` (WP-14's delta sets `~75 s`; with the two new sections and the owner's main of Dec 24, on a shared machine).

## docs/npc-mind.md

### 2. The F6 switches paragraph: the birth at term never in one of the Hollow's hives

Anchor: the paragraph beginning `The other F6 switches:`. **Old** (its last line):

```
a hand resting on the belly, and the birth at term (with an unknown father, a stranger's genes).
```

**New**:

```
a hand resting on the belly, and the birth at term (with an unknown father, a stranger's genes). Never in one of the
Hollow's hives or within 8 blocks of it, nor to anyone the Hollow has (decisions): a due pregnancy waits while the Hollow
has the mother, and while she stands in a hive's compound, a hall or its pad - anyone, captive or not - and comes at the
next five-second look once she is free and clear (`NPCManager.birth_waits`; one held in a device has no such look there -
`devices.update_held` - so none comes while she is held); a birth queued for her meanwhile (one come due on the road and
queued at a journey's end before a hive's gate, one for a woman out of the world whose last place lies in one) waits the
same way, her pregnancy put back on her as it was (`_birth_held`). One pregnancy is one child: a town's background job
brings a birth only for a woman whose life it lived and who still carries it when it comes back (`_merge_bg` - one taken,
or come into the world, since keeps hers), the index's pregnancy follows her living body (`sync_record`), and a birth ends
it in her written record too. A child comes into the world beside her mother, however far off their home is, wherever that place is clear of every
hive and its 8 blocks (`_birth`; else at her home, by `activate`, which keeps anyone under 18 out of a hive).
```
