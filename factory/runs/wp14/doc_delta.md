# WP-14 doc delta (plan 4.6) - for the I-C closer

WP-14 did not edit `docs/hollow.md` or `docs/testing.md` (the coordinator's note: shared docs go through the closer). Every
entry below gives the target file, the anchor, the old text (exactly as it stands on `factory` 76526d4) and the new text.
Nothing for `docs/client.md` or `docs/README.md`.

## docs/hollow.md

### 1. "Map, travel and F6" - the tools API and the admin's size and doctrine

Anchor: `## Map, travel and F6`, the bullet beginning `* F6 selected person:`. **Old** (its last line):

```
  `{"t": "hollow_admin", "op": "ufo_fly", "pos": [x,z]}`.
```

**New**:

```
  `{"t": "hollow_admin", "op": "ufo_fly", "pos": [x,z]}`. `hive_found` also takes `size` (small, medium, large) and
  `doctrine` (harvest, labor, archive, transport, choir) - the tour founds the hive it shoots (integration G-14).
* **The tools API** (integration G-14; CLIENT I-12), admin only: `GET /api/hollow/plan?hive=<id>&key=<k>` answers a v2
  hive's plan message (below; 404 for a v1 hive, or a v2 hive whose plan is still being built), and
  `GET /api/hollow/activate?nid=<id>&key=<k>` brings one of the hive's people into the world where the hive has her
  (`{"ok", "nid", "active", "pos", "hold"}`; never anyone under 18 inside a hive). The key is the session's own
  (`HollowManager.admin_key`, written to the world's folder as `hollow_admin.key` for the tools on this machine); a request
  without it, or with another, is refused (403). The `hollow_admin` messages are answered for a browser connection that
  has joined the session (the game's own, whose overseer panel sends them) or a message carrying the key; anyone else is
  told "Only the admin can do that." and nothing happens.
```

### 2. "The factory below" - the plan message, growth's blocks, the consoles

Anchor: `### The factory below (generator v2: founding, siting, routing, activation)`. **Old** (the record sentence of
its first paragraph):

```
walked cell + 4: 63-66), `escaped_r` (`max(140, r + 60)`), `half`, `doors` (a seal-door's slack state) and `grown`.
```

**New**:

```
walked cell + 4: 63-66), `escaped_r` (`max(140, r + 60)`), `half`, `doors` (a seal-door's slack state), `grown` (the one
list of devices grown since its founding: `{"slot", "kind", "t"}`), `edits` (block writes waiting for a saved chunk to
load) and `consoles` (`"x,y,z"` -> device id). Every v2 hive builds every one of the 33 new kinds at least once, in every
size and doctrine (the coordinator's decision on PD-1: size and doctrine change the counts, never which kinds exist; a
small hive's Wrights' Studio takes its extent to z -19).
```

Then **append** after the bullet `* **Its doors never stand open**: ...` (its last line ends `(no door to anyone, above).`)
these bullets:

```
* **The browser's plan message** (layout.md 20.6; integration P-1 and 3.3; `HollowManager.plan_msg(hive)`): built from
  the plan meta the session keeps, in world coordinates - `{t: 'hollow', kind: 'plan', hive, gen: 2, rot, ext, surf,
  decks: [{id, y0 (feet), y1 (the deck's highest ceiling)}], wells (column, light, bell, spire), portals (the stair runs
  and the two ways down: `{id, box, a, b}`, a and b the decks they join), halls (every room: `{id, name, deck, kind,
  box}`, the name from `hive2.ROOM_TITLES` - word-scanned - or the key title-cased), runs (the veins and mains: `{id,
  type, deck, decks, r, pts}`), stations (`{dev, run, s}`: s the metres along the run to the point nearest the dock),
  tanks (`{id, kind, deck, box}`), buds (every growth slot not grown: `{id, a, f, deck, kinds, gr}`, gr a queued growth's
  progress - an `eco["growth"]["queue"]` entry naming its `slot`)}` - 20-31 KB a hive. Sent to a browser on its join
  (every v2 hive's) and broadcast when the player first comes within 220 m of a v2 hive the browsers have not had (one
  founded, or whose plan came from the worker, since); never for a v1 hive. Its companions: `{t: 'hollow', kind: 'bud',
  hive, id, gr}` from `send_bud(hive, alcove_id, gr)` whenever a growth's progress crosses a 0.05 step (growth calls it),
  and the levels message (P-2, `economy.levels_msg`) after the plan and every 2 real s within 220 m when it changed,
  once the hive has its ledger.
* **Growth's blocks** (layout.md 13.3; integration G-19, N-17): `grow_device(hive, alcove_id, kind=None)` - for growth to
  call when a growth completes - grows a device in a growth slot (a slot of a hall's cap: its kind fixed) or a dedicated
  shell (a one-slot device of `kind`, `hive_gen2.grown_spec`), only of a kind the game has a device for: `hive["grown"]`
  gains it (a plan built again from the seed places it: `_plan`, the restore), the plan meta follows, the record is made
  (`Devices.make`, `index_hive`) with its consoles, the hive's published stamp gains its blocks (new per-chunk writes,
  published whole: a chunk generated afresh has it - the same writes a plan rebuilt with `grown` compiles to), its
  blocks go out through `place_blocks`, and its tile is pushed. `place_blocks(hive, writes, by)`: a loaded chunk gets
  the writes at once as tracked edits with the cause `("npc", by)` (a Wright of the hive for an unseen chore); a chunk
  not loaded but saved (never stamped again) gets them queued in `hive["edits"]` (at most 256), made by the manager's
  chunk hook when it loads - after the stamp's safety net, before the devices push their tiles; a chunk never saved
  needs nothing. A loaded chunk still waiting for its stamp (the Stamper's queue: a hive founded beside the player, one
  restored from the worker) is stamped before the write (a tracked write marks a chunk touched, and the stamp passes a
  touched chunk by); a queued write leaves the queue only once it is made or the world holds it (a chunk dropped again
  before its hook ran keeps its writes for the next load).
* **The consoles map** (integration N-4, G-15): `hive["consoles"]` lists, for every device in the record, its console
  sockets (`plan["consoles"]`) as `"x,y,z"` world cells -> the device's id; made at founding, filled for an older v2
  save at load, extended by `grow_device`. Every console in today's plans belongs to a new kind (Lung, Heart, Throatway,
  Shelf Ward, Censer, Carillon), so the map stays empty until those kinds are live.
```

### 3. "Never a minor inside" - the minors' rule (audit C1)

Anchor: the bullet `* **Never a minor inside** (audit C1(b)): ...`. **Old**:

```
* **Never a minor inside** (audit C1(b)): `plan_route` gives a walker under 18 (`who["age"]`) no route to anything inside
  a hive (its compound, a hall on any deck, 8 blocks round them), only the way out to one already inside;
  `route.minor_refused` keeps the plain-search fallback from doing it instead (`LegWalk.go_route`: no walk at all); and
  `_activation`/`activate` never bring anyone under 18 into the world inside a hive.
```

**New**:

```
* **Never a minor inside** (audit C1; decisions: adults only, everywhere a hive touches): `plan_route` gives a walker
  under 18 (`who["age"]`) no route to anything inside a hive (its compound, a hall on any deck, 8 blocks round them),
  only the way out to one already inside; `route.minor_refused` keeps the plain-search fallback from doing it instead
  (`LegWalk.go_route`: no walk at all); `_activation`/`activate` never bring anyone under 18 into the world inside a hive
  (C1(b)). Every intent that can lead into a hive needs 18 (C1(a), town_watch.py): a guard or soldier of the watch is one
  only at 18 (`_guard`: the fights, the pursuits, the watches on the dark), the rescue intent and `hollow_free` are
  adults' (a minor's old intent is dropped), `_go_fight` sends nobody under 18 at one of them, and a pursuit (`ai/actions.py` `Pursue`, after any report) ends at a
  hive's pad for a pursuer under 18; kin under 18 search only
  clear of every hive - outside its extent and its reach plus 24 m (`minor_clear`): her search's place is drawn back
  toward her town until it is (`minor_spot`), and every goal of her search is (C1(a)). The player's followers under 18
  stop short of a hive (C1(c), `route.follow_hold`): with the one she follows inside it (8 blocks round it), she stops
  where she stands when that is just outside (within 48 m of the gate spot), else she waits at the gate spot
  (`route.gate_spot`: before the gate, clear of the hive and 8 blocks round it); the party's catch-up brings her only
  there and only from far off, and `npcs.teleport_near` never puts anyone under 18 inside a hive (the Follow action's
  own catch-up, the party's); she follows again once the player comes out. Fast travel sets a companion under 18 down
  at a hive's gate spot, not beside the player before its very gate, and a party member out of the world turns up there
  too (`sim/travel.py` `_place_companions`). However anyone under 18 got there - the party or not: a hive founded round
  her (F6 "Hive here" keeps no distance from a town), a drag, an old save - one standing in a hive, or set down (not
  walked) within 8 blocks of it, is put at its gate spot at once, every tick before anyone acts or anything is sent
  (`npcs._minors_out`, `HollowManager.minor_out`); a hive just founded counts everyone young within 8 blocks of it as
  set down, and the tick it grows in puts them out before the rest of the tick or the browsers see them
  (`HollowManager.step`, `found_hive`). The NPC manager never brings anyone under 18 into the world in a hive or within
  8 blocks of it: her last place, a caller's, her background life's give way to the gate spot (`NPCManager.activate`,
  through `HollowManager.minor_place`; nothing she was doing there is resumed). And
  no walk of anyone under 18 aims into a hive or 8 blocks round it, whatever the action - every walk of the generic
  brain asks (`ai/actions.py` `Action.go`, `HollowManager.minor_refused`: a curious girl after a call for help from a
  hive's courtyard, a young guard running to a scream, a wander, a flight; one already inside may walk out); a way
  past along the walls, outside them, is not barred.
```

### 4. The Maw's band at her release (WP-08's residue in manager.py)

Anchor: the paragraph under `### The factory below` above it, beginning `` `ax` ("unit" or "captive") takes a person out of
the generic activation pass``. **Old** (its last sentence):

```
hive, or freed into a capsule) loses `ax` and `taken` and becomes an ordinary person again (`was_taken`, the scar).
```

**New**:

```
hive, or freed into a capsule) loses `ax` and `taken` and becomes an ordinary person again (`was_taken`): the hive's band
comes off her wrist (`med["band"]` gone from her record and the index) and nothing is left on her skin - a glyph an older
save's Maw set fades within three game days of her release, and no scar is ever written. The out-of-world intake
(`intake_record`) and the founding's seeded captives are banded through `dev_maw.band_record`, never marked.
```

## docs/testing.md

### 5. New row after the row of `test_hollow_route.py`

```
| `python tests/test_hollow_plan_msg.py [seed] [--keep]` | ~25 s | generator v2's completion on the server (WP-14; layout.md 13.3 and 20.6, integration P-1/3.3, N-4, N-17, G-14, G-15, G-19, PD-1): a founded v2 hive's plan message - every field in world coordinates (decks, wells, portals with the decks they join, halls with their names, runs, stations whose `s` reaches each dock, tanks, buds), its size printed; sent on join and within 220 m, once; never for a v1 hive; every one of the 33 new kinds in the founded hive; the consoles map; `grow_device` into free growth slots of v1 kinds - record, blocks, tile - in a loaded chunk, a saved chunk not loaded (queued, made by `_on_chunk`) and a chunk never saved (its stamp: equal to a plan rebuilt with `grown`), refused for a v1 hive, an unknown slot, a wrong kind, a kind with no device, a slot grown already; `place_blocks` to a loaded chunk (tracked, the Wright's cause) and to an unloaded one, a queued write kept when its chunk is gone again before its hook runs, a loaded chunk still waiting for its stamp stamped before the write (a block the stamp does not lay there), then holding every published cell read last-wins and a write of what it laid nothing to do; `bud` on 0.05 steps; a queued growth in the buds; the levels message after the plan; the tools API (the key, 403 without it, through the HTTP server; `hollow_admin hive_found {size, doctrine}`, a socket that never joined refused); the Maw's band (the seeded captives and the intake banded, never marked; `escaped` takes the band off, writes no scar, an older glyph fades within three game days); the map marker (audit 2 #10's server part, `sim/travel.py`): one sent with a deck's height inside a v2 hive keeps it, every other gets the land's height, a journey to the deck marker ends on the land above it; no error in the game loop |
```

### 6. Row `test_hollow_route.py`: **old** fragment

```
a walker of 17.9 gets no route into the hive (one of 18 gets every one), no plain search in its place, and one already inside only the way out (audit C1(b));
```

**new** fragment

```
a walker of 17.9 gets no route into the hive (one of 18 gets every one), no plain search in its place, and one already inside only the way out (audit C1(b)); a follower under 18 never follows in - with the one she follows inside (halls on every deck, the courtyard) she stops where she stands just outside, or waits at the gate spot (clear of the hive and its pad) when far off or too near; 18.0 follows; nobody waits for one outside (audit C1(c));
```

### 7. Row `test_hive_gen2.py`: **old** fragment

```
integration K-1: the Somnarium's rows 2 / 3 / 5 (labour +1), caps 2 / 4 / 6 with no growth slot of its own, a large labour hive's sixth row stand reached |
```

**new** fragment

```
integration K-1: the Somnarium's rows 2 / 3 / 5 (labour +1), caps 2 / 4 / 6 with no growth slot of its own, a large labour hive's sixth row stand reached; PD-1: every plan builds every one of the 33 new kinds (both seeds alike), and the table leaves none out of any size and doctrine |
```

### 8. Row `test_hollow_town_watch.py`: **old** fragment

```
high alert at night - the curfew, women making for home, a guard on the town's edge, none by day; the town watch saved
```

(one line in the file: `... none by day; the town watch saved and loaded as it was; ...`) **new** fragment

```
high alert at night - the curfew, women making for home, a guard on the town's edge, none by day; adults only, everywhere a hive touches (audit C1): a guard of 17.9 who sees a held woman takes no rescue intent (18.0 does), a minor's old rescue intent dropped and her rescue never started, a minor never sent at one of them (a grown guard goes for it), a pursuit of 17.9 ending at the hive's pad, a kin of 15 searching only clear of every hive's extent and reach + 24 m (her intent - `_tell`'s own pull-back too -, every goal, every step), `npcs.teleport_near` never setting one of 15 down in a hive, a follower of 15 waiting at the gate of the hive the player walks into (never inside, never a walk aimed into it or its pad, the Follow action aiming at her hold, calm or afraid; a catch-up only to the gate) and following again once the player is out; fast travel to a hive with followers of 15 and 17 and a party member of 15 out of the world - set down at its gate spot by the journey itself (read before any tick), the one out of the world turning up there, never seen inside by the Hollow's step or the browsers, never in the hive for 200 ticks (one of 30 beside the player); calls for help from a hive's courtyard with its gate broken - a curious girl of 15 and a guard of 17 offered Investigate, never inside (the rule bars no one grown); the backstop alone - a follower and a townsgirl of 15 set down in a courtyard at its gate spot after one tick (one of 30 left where he was put); an F6 hive founded round a wanderer of 15, one of 15 in its pad and a follower of 17.99 - at its gate spot at the end of the very tick it grows, never seen in it or its pad by the browsers, never in it after (one of 30 left where he stood) - and a girl of 15 out of the world whose last place is in its courtyard brought into the world at its gate spot; an old save with a townsgirl and a follower of 15 in a courtyard, reloaded - both at its gate spot, never inside (one of 30 back where he was saved); the town watch saved
```

and its time `~25 s` -> `~75 s`.
