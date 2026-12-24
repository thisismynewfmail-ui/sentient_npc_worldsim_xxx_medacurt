# WP-26 doc delta (plan 4.6) - for the I-D closer

WP-26 edits no shared doc. Below, file by file: the anchor, the exact old text (whole lines as `docs/` has them at the
package's base `380301b`, each checked with `grep -F` there) or a phrase to find, and the new text.

Other deltas touch some of the same paragraphs, so the edits here are made to survive them: WP-19 replaces the
`* **Device poses**` bullet and inserts a bullet before `* **Devices**` of `docs/client.md`; WP-10 inserts its
part-library bullet after `* **Devices**` and rewrites `* **Checks**`; WP-19 rewrites the end of the `* **Ships, ropes,
effects**` bullet and a phrase in the `test_hollow_ufo_client.py` row of `docs/testing.md`; WP-04, WP-07, WP-08 and
WP-19 edit the browser file list of `docs/hollow.md`. Every edit below is either a new bullet or row put next to a line
that none of them removes, or a phrase edit whose phrase survives all of them.

## docs/client.md

### 1. Anchor: section "## The Hollow's people and machines (`web/js/hollow/`)", the bullet `* **The true form** ...`

Phrase edit (replace) - the sentence
```
A Wright, Keeper or Drone at a machine (`anim: 'work'`) works it with both hands, as a person does.
```
becomes
```
A unit at its work is posed by its chore (`* **At work**`, below).
```
(At 380301b it spans the lines `  the eyes. A Wright, Keeper or Drone at a machine (`anim: 'work'`) works it with both
hands, as a person does. The` / `  Thrall Crown's throb ...`; rewrap as you like.)

### 2. Anchor: same section - insert a new bullet immediately BEFORE the line that begins `* **Device poses**`

Old: (none - a new bullet)

New:
```
* **At work** (`hollow/chores.js`, import-free, posed by person.js; CLIENT 7): a unit whose snapshot carries `tend:
  {k, j, at}` (with `anim: 'work'`) is posed by its chore. The hub's `serviceTarget` (entities.js puts it on `s.tendT`)
  gives the style, the prop and the point in the unit's own frame (metres forward, up from its feet, to its right) - the
  kind's `service[j]` row (or the layout's own), else its `service._`, both marked `row: true`, else the device's middle, a point no row names (`row: false`); a chore no
  device answers for (a gullet, a vault) has the middle of its anchor cell, no row's either. Where a hand goes (decisions,
  Dec 19): only to a point a service row names - a valve, a slab, a feed port, a strap's buckle, her wrist or shoulder for
  a guiding hand - never into the space a held woman fills. A point no row names is never reached for: a guiding job
  (`put`, `take`, `round`, `keep`, `meet`, `wake`, `tonic`) watches; any other is worked only in front of the device's
  near face, which the target must give (`face`: metres short of the point on the unit's way to it) - at arm's length in
  front of the unit, 0.15 m in front of that face (`FACE_GAP`) and 0.65 m from the middle of the chore's anchor cell (where a
  woman held in a v1 kind sits), at the unit's own working height, a lifted thing set back down where it was taken - or
  watched, with no room for that. The hub's fallback gives no face (a device's middle: its extent is the hub's to know),
  so it is watched; the anchor fallback gives its cell's (`NEAR_FACE`, half a block). A named point out of reach (0.4 m
  past the arm with the torso leaned in), behind the unit, or one a guiding hand could only reach across her (beyond her
  middle from where the unit stands) is watched, not bowed to; it is worked again once within 0.3 m (another job, anchor
  or row - a point that jumps - is judged afresh). A watching unit holds nothing lifted, poured or carried in both hands. A row's own style wins; `tend` or none means the job's own
  (`jobStyle`, `jobProp`: integration 2.4's jobs, ECONOMY 6.3's chores, the v1 jobs and the logistics' hands - `collect`,
  `sort` and `goods` lift, `haul` carries a crate, `unjam` pulls a lever, `restart` taps, `crack` scrapes with a scraper,
  `inspect` probes with a wand, `study` reads, `cut` reaches up with a hook); an unknown job is today's work. The 17
  styles of CLIENT 7.2 (`CHORE_STYLES`: tend, valve, lever, thread, reach_up, low, lift, carry, tap, probe, crank,
  scrape, pour, brace, guide, read, watch) each run on their own cycle (`CHORE_CYCLE`, seconds; 0 for the still ones; a
  unit's phase from its seed) and put the hands on the work by a way of their own (`choreArms`, on the body as
  person.js has eased it): the hand - a long tool's tip - goes up or down close to the unit's own body to the point's height,
  straight out to it, about 0.1 m past it at most, and home the same way; the cycle begins when it is there. A small damped
  least-squares solver per arm (the shoulder's three turns and the elbow, warm from the last frame) follows it, the arm no
  longer eased joint by joint; the torso leaning into low or far work and back from high work, a
  long tool's length added to the forearm, the caste's hunch (`alienPosture`) counted in - within 0.35 m of the point for
  every caste; the head turned to the work; the legs together (a squat for low work, a braced stance to push; a unit on
  the move keeps its gait's legs). Props: an item key through `setHeld`, or one of the hive's tools (`CHORE_TOOLS`:
  wand, hook, scraper, canister, crate - shared geometries, the materials the model's own) through `setTool` on the
  right grip (a crate between both hands); a lifted thing is in the hand only from the grasp to the setting down. A thing
  leaves the hand, and another comes into it, only at the unit's own body, a tool only once its light is out. While the chore runs the model
  publishes `model.chore` (`style`, `k` the cycle's phase 0..1, `n` a cycle counter stepping by one each cycle, `prop`,
  `show`, `lean`, `reach`, `named` - whether a row named the point) for a kind's `frame` to time its reaction to (CLIENT
  7.4: `f.tend` is the first unit at the device, so a kind reads `f.tend.model.chore`); the feelings layer and the
  held-item elbow leave a chore's arms alone. A chore's prop is put in the hand once and shown from the grasp to the
  setting down in place; each tool is made once a model and kept, its glowing part eased in and out (at most 0.2 a
  frame).
```

### 3. Anchor: same section, the bullet `* **Ships, ropes, effects** ...` - its last phrase

Phrase edit (replace) - the bullet's last words (unchanged by WP-19's delta, which rewrites the words before them)
```
every `hollow_*` effect, with sounds in audio.js.
```
become
```
every `hollow_*` effect, with sounds in audio.js; the factory's generic effects and its landmarks
  (`* **Factory effects and sounds**`, below).
```

### 4. Anchor: same section - insert a new bullet immediately BEFORE the line that begins `* **Checks**`

Old: (none - a new bullet)

New:
```
* **Factory effects and sounds** (`hollow/fx.js`, `audio.js`; CLIENT 8): fx.js draws the generic factory effects -
  `hollow_vent {pos, k}` (a puff of vapour coloured by what the line carried: sap, pneuma, heat with a few embers, air),
  `hollow_jam {pos}` (a ring of bone dust and sparks off the teeth: a grinding stop), `hollow_grow {pos, kind}` (a grown
  device's chitin husk cracking: shards thrown off and tumbling, crystalline glints, a ring of dust), `hollow_overload
  {pos}` (sparks and a puff of smoke, never a flash), `hollow_flask {pos, k}` (a glint of glass) - and sounds every
  factory effect once; the device-bound ones (the arc, the peal, the haze, the startle, the bobbin, the heart, the strike,
  the scream, the seen, the missing, a noisy hold, the capsule's trip) are drawn by their kind's `onFx`. An effect is
  heard through its audio.js helper within its `HEAR` distance; one on a deck the camera cannot see (the hub's `hides` /
  `deckSteps` where the deck culling is there) or above the F6 cut is heard and not drawn, 9 dB quieter a deck boundary
  between (`deckGain`). `hollow_hold_noise {pos, a, noise}` is a rising whine at the device, louder with `noise`; the
  capsule's whoosh and iris sound at the `from` station and the far iris at `to` after its `dur`. The landmarks (CLIENT
  8.4; fx.js `_landmarks`, beside the devices' own nearest three sounds in devices.js): the nearest `inmost` record
  within 220 m beats at its tile's `bpm` (40..140; `hollowBeat` at `landmarkGain(0.9, d, 90, decks)`, d the distance to
  the column's axis) and is silent while its tile says `stop` or after a `hollow_heart` stop until the beat comes back;
  during a handover (`ho`) it idles at 40 bpm; the nearest `lung` breathes - one persistent `hollowBreath` graph following
  its tile's phase (`ph`) and period (`per`, x1.3 while `ease`) at `landmarkGain(0.5, d, 60, decks)` - let go when it is
  out of range, `still`, unpowered or the hub is disposed. One owner a landmark: a kind that declares its sound a
  landmark (`KIND.sound.landmark`, devices.js's two landmark slots) sounds it itself while the device manager sounds that
  device; fx.js keeps the beat's phase and sounds only what is still missing under it - nothing for a kind heard as far as
  the landmark itself (`sound.r` 90 the Heart's, 60 the Lung's), so never two beats, and never quieter on the way in. `hub.fx.lm.ph` is the beat's phase (0 at a beat), for a Heart drawn in time with what is
  heard. audio.js has the 20
  helpers of CLIENT 8.3 (`hollowBeat`, `hollowBreath` - a graph with `set(loud, phase)` and `stop()` -, `hollowPeal`,
  `hollowRatchet`, `hollowArc`, `hollowWhoosh`, `hollowIris`, `hollowGulp`, `hollowDrum`, `hollowHiss`, `hollowChime`,
  `hollowCrackle`, `hollowShriek`, `hollowGlass`, `hollowGrind`, `hollowExhale`, `hollowBell`, `hollowSink`, `hollowGasp`,
  `hollowCreak`) and `hollowWhine` (a noisy hold), and the pure `landmarkGain(base, d, R, decks)` and `deckGain(decks)`;
  every helper and primitive is silent without a sound card and for a loudness that is not a positive number. No device
  makes a human voice.
```

### 5. Anchor: same section, the bullet `* **Checks**` - phrase insert

In the bullet's list of suites, right after the first `` `tests/test_hollow_ufo_client.py` `` (whichever of the base,
WP-10's or WP-19's wordings is there), insert
```
, `tests/test_hollow_chores.py`
```
(so the list reads `... tests/test_hollow_ufo_client.py`, `tests/test_hollow_chores.py`, ...).

### 6. Anchor: section "## People (`person.js`, `skin.js`, `face.js`)", the bullet that begins `* `HumanModel.update(dt, state, ctx)` each frame`

Phrase edit 1 (replace):
```
the Hollow at a machine and a rescuer at a stand among them:
```
becomes
```
a rescuer at a stand and the Hollow at a machine with no chore among them:
```

Phrase edit 2 (insert) - after the bullet's last words
```
them used by the world's people, who move as before.
```
insert
```
 Two of the Hollow's snapshot fields: `tend` (a true form at its chore: `* **At work**` under "The Hollow's people and
  machines") and `called` (a hushed woman walking a Carillon call, audit 2 #5: the dazed walk - steps x 0.7, the arms'
  swing x 0.45, the arms close at her sides and barely bent, the head bowed, the lids at 0.6 unless the snapshot sends
  `lids`; stopped on the way she stays so, without the idle fidgets). A long skirt's hem never passes below her soles'
  plane: what would hang lower lies along the floor (the front carried forward, the back behind), a ring kept that much
  higher where the hips roll (seated on the transit car's 0.11 m seat a gown rests on the floor around it); the rule is
  off while a device lies her down or turns her whole figure (on her side in the Hush Cradle).
```

## docs/hollow.md

### 7. Anchor: "## Files", the paragraph that begins `Browser, `web/js/hollow/`:`

Phrase edit (insert) - right after
```
`poses.js` (device poses; used by person.js),
```
(and after whatever other deltas insert at that point) insert
```
 `chores.js` (the Hollow at work: the chore styles, the jobs' styles and props, the hands sent to the work; import-free,
used by person.js),
```

### 8. Anchor: "## NPC snapshot fields (`ents`, type `npc`)" - two rows appended at the end of the table

Old (the table's last row, at 380301b):
```
| `mark` | the hive mark on the back of her left hand: 1 glowing (held), 2 a scar (after) |
```
New (the same row, then two more):
```
| `mark` | the hive mark on the back of her left hand: 1 glowing (held), 2 a scar (after) |
| `tend` | a true form at its chore (integration P-5): `{"k": kind, "j": job, "at": [x,y,z]}` with `anim` `"work"` - drawn working in the job's style at the point the kind's service row names, its prop in the hand; with no row for the job it watches - or, given the device's near face, works in front of it - never reaching into it (docs/client.md, "At work") |
| `called` | 1 while a hushed woman walks a Carillon call (P-5): drawn walking dazed - short steps, the arms close, the head bowed, the eyes half-lidded |
```
(If another delta has appended rows after `mark`, append these two after the last.)

### 9. Anchor: "## Effects (`{"t": "fx", "kind": ...}`)" - a sentence before the paragraph's last sentence

Phrase edit (insert) - before
```
The browser plays what it knows and ignores the rest.
```
insert
```
The factory's: `hollow_vent {pos, k}` (a line vented: sap, pneuma, heat or air), `hollow_jam {pos}`, `hollow_grow {pos,
kind}` (a device grown out of its chitin husk), `hollow_overload {pos}` (a governor overloaded: sparks and smoke, no
flash), `hollow_flask {pos, k}`, `hollow_missing {pos}`, `hollow_hold_noise {pos, a, noise}`, `hollow_capsule {id,
from, to, dur, cargo, nid}` (from and to are station device ids) and the device-bound `hollow_arc`, `hollow_peal {pos,
seq, pat}`, `hollow_haze`, `hollow_startle`, `hollow_bobbin`, `hollow_heart {pos, what}`, `hollow_strike`,
`hollow_scream`, `hollow_seen` - each heard (on another deck 9 dB quieter a deck boundary, and not drawn) and drawn
by fx.js or by its kind (docs/client.md, "Factory effects and sounds"); the Heart's beat and the Lung's breath are
heard on every deck of the nearest hive within 220 m (the Heart idling at 40 bpm in a handover, the eased Lung slower).
```

## docs/testing.md

### 10. Row `python tests/test_hollow_ufo_client.py` - a phrase appended at the row's end

Old (the row's last words, before ` |`):
```
every effect runs and ends with and without a sound card, a flash and the lash's arc never changing more than 0.25 a frame
```
New:
```
every effect runs and ends with and without a sound card, a flash and the lash's arc never changing more than 0.25 a frame; the factory's effects (and junk variants of each): every one heard through its helper, none drawing a flash, their rings within 0.25 a frame, one on a deck the camera cannot see heard and not drawn; every helper of CLIENT 8.3 silent without a card, harmless with junk and heard with one; the Lung's breath one graph freed twice harmlessly; the landmark and deck loudness laws
```

### 11. New row, inserted immediately AFTER the `python tests/test_hollow_ufo_client.py` row

Old: (none - a new row)

New:
```
| `python tests/test_hollow_chores.py` | ~10 s (Node.js; `--only <sections>`) | (Node, on the browser's own modules) the Hollow at work (web/js/hollow/chores.js and person.js): chores.js imports nothing; the 17 styles, their cycles and the tools; every canonical job of integration 2.4 has a style, the jobs read as their work (collect, sort and goods lift, haul carries), a row's style wins and an unknown job falls back; nothing made per call (no typed array, a few bytes a call once optimised); every style for nine castes for 3 s at 30 fps finite, the reaching styles within 0.35 m of the service point (both hands for the two-handed, once a cycle for the cyclic) with the hunch added after, the legs together, the chore published for a device's frame, the cycle at its rate; the props (the tools on the right grip and shared, items through setHeld, a lifted thing in the hand only from grasp to set-down, a crate hauled on the move); junk never throws; every service row of every registered kind reaches (one above a Wright's whole arm is watched and listed); the hub's serviceTarget fallbacks; the called walk (shorter, quicker steps, the arms close, the head bowed, the lids at 0.6, still so when stopped); a long skirt, gown, robe and mini on every seat and standing and walking at three heights never below her soles' plane; the landmarks (the nearest Heart's beat at its bpm and loudness, one breath graph, halved a deck boundary, silent when stopped, freed out of range and on dispose; 40 bpm in a handover, the eased breath x1.3 slower; one owner - quiet while the device manager sounds a kind's own landmark, back when it lets go); every factory effect with and without a sound card; where a hand goes: every kind that holds someone, a woman posed on each seat, units all round it - through the hub's serviceTarget (every rowless job watched), with the device's near face given (worked in front of it, no hand nor tool tip over the device's footprint) and with no device record - no hand nor tool tip within 0.3 m of her body, every guiding job watched; each kind's own service rows and two tables put on a frame, every frame there and back from standing: worked at the point or watched, never within 0.15 m of her; a guiding hand's way to her shoulder or forearm from all round, a wand over a glass, a long tool at a near point; the row classification and the near face; a named point out of reach watched, not bowed to, without flicker at the edge; the props make no Object3D, material or geometry over 20 s of steady lifting or from chore to chore, the crate's light eased (<= 0.2 a frame), every prop material freed on dispose; the hem rule off on her side in the Hush Cradle |
```

## For other packages (not doc edits)

* index.js: `serviceTarget` marks its target (`row`) on factory-next since 9dfea543; `runs/wp26/index_row_marker.diff` is
  done with. Optional, for liveliness at a device with no row for the job: the fallback may also give `out.face` - how far
  short of the middle the device's near face lies on the alien's way to it (test_hollow_chores.py's `faceOf` is the
  reference). With it a rowless job is worked in front of that face; without it (today) it is watched. Optional too:
  `out.her` {fwd, side, top}, where she sits: a point with her in the way is then watched.
* devices.js / the kind modules (WP-21b for the 14 v1 kinds, the device waves for theirs; decisions Dec 19): every
  holding kind's `service` table names its points (CLIENT 7.3's "the 14": frame `restart` at the gland's port, cocoon
  `crack` at the shell's outer face, loom `collect` at the tray, skinvat `skin` at the vat, dynamo `unjam` at the stator)
  and a safe `service._`; no row may name a point inside the space a held woman fills (her wrist or shoulder for a guide).
  Until then a v1 chore is watched (no row, no near face given). The device reactions of 7.4: `f.tend` is the first unit at
  the device (devices.js `_tendOf`: one entity, not a list), so a kind reads `f.tend.model.chore` (`style`, `k`, `n`,
  `show`, `named`); the soft glow ring at a tended point (7.1). A D1 `inmost`/`lung` that sounds its own landmark declares
  `sound.landmark` with `r: 90` (the Heart) or `r: 60` (the Lung) (fx.js then sounds nothing under it; with a smaller r it
  sounds the rest); an ambient sound of its own (the lung's rasp) leaves
  fx.js's beat and breath on.
* WP-27: the people gallery's `chores` sheet: its `T` should carry `row: true` (a gallery point stands for a row's), or
  the `tend` row (no style of its own, no prop) is shown watching.
