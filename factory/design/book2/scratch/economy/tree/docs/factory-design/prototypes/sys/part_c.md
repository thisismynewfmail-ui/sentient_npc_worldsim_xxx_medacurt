---------------------------------------------------------------------------------------------------------------------

## 3. The verb guard v2: what the player may do, enforced

### 3.1 The classes, as rules on what a verb may change

| class | may change | may never | examples |
|---|---|---|---|
| `info` | nothing in the hive; the player's own map marker or notes (both done by the browser) | any record | (find is a message, not a verb; marks are `map_marker`) |
| `care` | her state toward comfort: a rate down toward its floor, a warmth up toward its cap, water given, a pause, a mask lifted, a hum silenced, a phrase heard; the device's dials in their safe direction | start, restart, raise a rate, lengthen her session, move anyone in | `ret`, `ease`, `unmask`, `speak`, every dial |
| `sabotage` | the device's ability to work (a stop, a jam, a break), the hive's knowledge, stock or lines | any occupant's exposure upward (3.4); break with anyone at risk (3.5) | `jam`, `cap`, `cloud`, `weight`, `ov_push` |
| `release` | a step toward her freedom, or her freedom (the framework's `free_slot_by`) | leave any of her body in the device (the RX rule, 3.7) | `clamp`, `withdraw`, `free`, `override`, `open_tier` |
| `loot` | an item from the device's tray, rack, crop or capsule into the player's pack | the care reserve (gel, water, salt, haem kept for the herd); anything she wears | `flask`, `tray`, `goods`, `back` |
| `cosmetic` | `dev["cfg"]` only (by `hdev_cfg` / `hdev_preset`, never `hdev_act`) | anything a body, a mind or perception reads | colours, glows, what the player hears |

A sequence's steps keep their own classes (the Harvest Frame's release begins with `halt`, a sabotage step); the
sequence's class is what it is for. The hive's own levers stay declared `"hive"` and are never offered (`unjam`,
`restart`, `retune`, `rekey`).

### 3.2 Declaring the controls (one table per kind)

Each kind declares one `controls` table in its module (`dev_<kind>.py`), compiled at registration (`@register` calls
`panel.compile_controls(cls)`), from which the framework derives `Kind.verbs` (wave 0's class map: `{verb: class}` for
every declared verb, `"dial": "care"` when it has dials, `"override": "release"` and `"ov_open"`, `"ov_push":
"sabotage"` when the kind opts in, plus its `"hive"` verbs), the spec's structure, the offers and the checks:

```python
from .panel import Controls, Wd, Dial, Verb, Seq, Step, Lock, Cos

controls = Controls(
    head=Wd.gauge("draw", "Draw", src="pm:orrery_rate(p.gov, hive.power)", lo=0, hi=60, unit="ml/h",
                  marks=[(58, "the hive's rate", 1)]),
    tabs={"held": [Wd.gauge("hb", "Haemoglobin", src="med.hb", lo=9, hi=15, dec=1, marks=[(11.0, "the floor", 2)]), ...],
          "machine": [...], "hive": [...], "tamper": [...]},
    dials=[Dial("gov", "Ring governor", unit="x", hive=1.0, lim=0.3, step=0.05, dir=-1, on="device",
                apply="scale_session")],
    verbs=[Verb("ret", "care", on="slot", label="Return the bowl",
                when=lambda c: None if c.v["bowl_ml"] > 1 else "The bowl is empty.",
                do="do_ret"),
           Verb("weight", "sabotage", on="device", label="Shift the counterweight",
                when=lambda c: None if c.v["bowl_ml"] <= 1 and (c.v["clamp"] or c.empty) else
                "Only with the bowl empty and the draw clamped.",
                do="do_weight", alarm=Alarm(now=0.10, noise=("shriek", 0.9))),
           Verb("flask", "loot", on="device", label="Take a Haem Flask", when=..., gives=("haem_flask", 1), take="rack")],
    seqs=[Seq("out", "release", on="slot", label="Let her up", steps=[...])],
    override="Trip the bands", overload=True,
    cos=[Cos("ring", "color", "Ring tint", "#2f7a52"), Cos("spoke", "range", "Spoke glow", 0.6, lo=0, hi=1, step=0.05)],
    presets={"Hive": {...}, "Garnet": {...}, "Smoked": {...}},
    logs={"floor": "The draw stopped at her floor (Hb {hb})", ...},
    exposure=("draw_ml", "held_s"),
)
```

Every `Verb` declares: `v` (the name), `cls`, `on` (`device`, `slot`, `row`: a find row, `pair`), `label`, `when(c) ->
None | why` (the precondition, on a context `c` with `c.v` the values, `c.n`/`c.sm` the focused woman, `c.empty`,
`c.player`), `do` (the name of a kind method `do_<v>(H, hive, dev, slot, arg, by, conn) -> panel.Done | why`, or a
framework effect: `take=` for loot, a step's `run`), `arg` (an `ArgSpec`, below), `hold` (real s), `cd` (a cooldown in clock
s, per device and place), `needs` (`"sigil"`, `"metal"`, `"metal_or_plate"`, `"food"`, `"empty"`, `"safe_circuit"`),
`alarm` (3.9), and for loot `gives=(item, n)`.

**Dials** are framework-applied care: `Dial(p, label, unit, hive, lim, step, dir, on, apply)` where `apply` is
`"plain"` (the kind's procedure reads `panel.dial(dev, p, slot)`) or `"scale_session"` (also rescales the session's
remaining yield, 3.4). Their one verb is `dial` with `arg = [p, value]`.

`ArgSpec` kinds: `num(lo, hi, step, dec)` (dials: computed live, 3.3), `pick(fn)` (a member of a set the live values
offer: a chime, a vein, a tray index, a flask, a find row's band, a phrase key, a food item key), `glyphs(n, k)` (a match
lock), `order(n)` (a permutation), `grid(r, c)` (pins), `align(n)` (n numbers in 0..1), `pair(a, b)` (two picks: the
Throatway's capsule and target).

### 3.3 Offers v2, and the order of refusal

`send_open` and every live tick compute, for the connection's view (header, visible tab, focused place, last find page),
the set of enabled verbs and their arguments:

```python
Offer(anchor=(x, y, z), sig="3be0c911", focus=0, tab="held",
      entries={("clamp", 0): None,
               ("dial", 0): ArgOffer("dials", {"gov": (0.3, 1.0, 0.05, 2)}),     # live: [lim, cur] or [cur, lim]
               ("override", 0): ArgOffer("hold", 3.0),
               ("dim", 0): ArgOffer("set", frozenset({"b:h1:17", "b:h1:22"})),    # the Tally's last page
               ...})
```

`Devices.offers[id(conn)]` holds it; `verb_slot` (wave 0) still maps a device-level verb (`slot` null) to place 0. The
refusal order for an `hdev_act` - the first that fails answers:

1. **Not declared** - `safe_verb(k, a)` false (any other word, a verb of another kind, a `"hive"` verb): `refused`,
   counted (wave 0's reason).
2. **No panel** - no offer on this connection, or another anchor: `stale`, counted (wave 0).
3. **Not offered** - `(a, place)` not in `entries` (disabled, not ready, another place, another tab): `stale`, counted.
4. **Bad argument** - the `arg` does not fit the entry's `ArgOffer` (type, length, range, step, set membership; NaN,
   Infinity, bools as numbers, strings as numbers, nested junk): `bad`, counted as "bad arg".
5. **Hold out of order** - `up` without a matching `down`, `down` on a verb without `hold`, `tap` on a hold verb: `refused`,
   counted as "hold out of order".
6. **Precondition now** - `when(c)` is evaluated again on the state at receipt (the state may have changed since the
   offer): `precondition` with its why. Not counted.
7. **Item** - `needs` a sigil, a metal tool, food or a plate the pack does not hold: `need_item`.
8. **Cooldown** - `cd` running: `cooldown` with `need`.
9. **Lock** - a lock input: `wrong` (tries + 1), `locked_out` after the third.
10. **Effect** - the framework or the kind applies it; `nothing` if nothing changed; `full` if the pack is full (the item
    stays put).

Then the alarm (3.9), the exposure monitor (3.10), `touch(dev)`, the live update and the result. Steps 1-5 never reach the
kind (as wave 0); steps 6-10 run in the panel engine with the kind's `when` and `do`. A refusal at 1-5 answers `stale`,
`bad` or `refused` and re-sends nothing else (wave 0 re-sent the whole panel; the next live tick is enough).

**Dial arguments, judged twice.** The offer says `range = [lim, cur]` (down dials) or `[cur, lim]` (up dials) at the time
it was sent; at receipt the engine recomputes `cur` and takes `new = quantise(clamp(arg, lim, cur))` (down) or
`clamp(arg, cur, lim)` (up). An argument on the wrong side of the limit is `bad`; one on the wrong side of the current
value (the dial moved since: another browser, the hive's retune) is clamped to `cur` and answers `nothing`. A dial can
therefore never move against its safe direction, whatever the browser sends and whenever.

### 3.4 The monotone-safety invariant

**Exposure.** Every holding kind implements

```python
def exposure(self, H, hive, dev, slot, n, sm):        # -> {component: float >= 0}
```

what the device will do to the woman in `slot` over the horizon `h = min(1 game hour, end_t - now)` given its state now
(dials, running flags, the session plan, the hive's lines and power), closed form (it is called in the act path and in
tests: no record loads, no randomness). Components (`EXPOSURE`, 6.2): `draw_ml`, `plasma_ml` (ml drawn, net of what is
returned within the horizon), `strain`, `energy` (drained), `hoarse`, `hush`, `bone` (leached), `fever` (degree-hours over
37.5 C), `cold` (degree-hours under 36.0), `heat` (degree-hours of air over 40 C), `pain` (the floor the device imposes),
`sed` (sedation imposed), `nausea`, `head`, `eye`, `nerve`, `hand`, `pressure` (sleeve or cage), `field` (charge on her),
`fear` (stimulus: the startle), `thirst`, `hunger` (added), `paced` (breath paced away from her own), `dose` (a pending
dose), `ache`, `reading`, `voice` (forced speech), `lancet`, `grip`, `spo2` (test load), and `held_s` = `max(0, end_t -
now)`, capped at a game day. Each kind lists the components it uses (section 4); the rest are 0.

**The invariant (I-MS).** For every player verb `v` applied to state `S` giving `S'`, for every device `d` in the hive and
every place `s` occupied in both `S` and `S'`:

    exposure_S'(d, s)[c] <= exposure_S(d, s)[c] + eps(c)      for every component c,
    eps(c) = 1e-6 x max(1, exposure_S(d, s)[c])

and, besides: (a) no place goes from empty to occupied; (b) no procedure flag of any device goes from False to True (no
start, no restart) - each kind lists them in `Controls.procedure`, the state keys whose truth means its procedure acts on
someone (the Orrery's `drawing`, the frame's `on`, the Lung's `pacing`, the Carousel's `turning`, a crowned kind's
`working`), while a care process it starts (a bowl returning, a vapour purging) is not one; (c) no `end_t` increases;
(d) every dial moves only in its safe direction; (e) for `info` and
`cosmetic`, `S'` equals `S` on every hive record but `dev["cfg"]`. Release verbs are judged on the other occupants (the
freed woman's place is empty in `S'`).

**The ease rule.** A dial takes `new = clamp(arg, lim, cur)` (down) - so it is never above the current rate and never below
the kind's floor - or `clamp(arg, cur, lim)` (up: a warmth toward its cap). The player cannot turn it back; the hive's
`retune` service (a Wright, ECONOMY & MINDS) can. For `apply="scale_session"` dials the session's remaining planned yield
is scaled by `new / cur` at the same moment, so the session ends when it was going to, having taken less:

    remaining_yield' = remaining_yield x (rate(new) / rate(cur));    end_t unchanged

**The session clock (a framework rule this invariant needs; owner of the numbers: ECONOMY & MINDS).** Every holding kind
returns `Kind.session_s(H, hive, dev, slot, med) -> clock s`, the planned length of a session; the framework stores
`end_t = now + session_s` in her hold (`ah["end_t"]`, mirrored to the index's taken record for the background) when the
session starts (on `put`, `put_record`, or when the kind starts a new session on its own clock), and only ever lowers it.
At `end_t` the framework treats her like the vital floor's soft mark: `Kind.ease` instead of `Kind.tick` (nothing more is
done to her) and `cantor.ask(H, hive, dev, nid, "done")`. Without it, easing a rate would stretch the time to a rotation
threshold - a longer hold. With it: thresholds (strain 0.55, a plasma deficit, a volume) can only end a session sooner;
the planned lengths are the session caps (below); a care verb such as "Cancel the collection" or "Ease her seat" sets
`end_t = now`.

Planned lengths come from ECONOMY & MINDS' registry (economy_minds.md 4.4 R3, `KindSpec.session`), not from this design:
`end_t = start + cap_h x GAME_HOUR` for `session`, `pass`, `appointment` and `shift` kinds (a shift: 8 game hours by the
roster); a session capped by a volume (the Orrery's 290 ml, the Bellows' 300 ml, the frame's 800 ml) takes its cap as the
volume at the hive's rate when the session starts (the Orrery: 5 game hours); a `stay` kind uses its own cap (the Orchard's
20 game hours) and a player verb only ends it sooner; a `transit` is the trip plus at most a game hour waiting at an
unmet arrival; `hold` kinds (the Shelf Ward, the Transport Rack) have no clock, and nothing a player verb does changes how
long they hold anyone. One interaction needs the hive's side: a Hush Cradle whose vapour the player purged must not keep
her for want of hush (today's rested test needs hush >= 0.35) - the rested test waives the hush mark for a purged stay
(section 8).

**What the invariant does not cover, and why that is the hive's.** After a sabotage the Cantor reacts (pulls rowers to the
stair, staffs the Galley when sap falls); those are new decisions by the hive, each going through the same framework
rules (target_ok, the vital floor, the session clock), not effects of the verb. The invariant is about the state the
verb leaves.

### 3.5 Sabotage: stops, quiet sabotage, breaks, and the trap rule

The decisions allow sabotage "only with nobody held, or after a safe release". Applied, exactly: **a sabotage's effect may
reach the device, the hive's lines and its knowledge, never her body.** Where she is held, whatever acts on her is released
safely first - either as the verb's precondition (the bowl empty and the lines out before the Orrery's counterweight
shifts; the line withdrawn before the Bellows back-flushes; the device empty before an overload) or as the sabotage's own
first effect, designed into the kind by the selection (a stop that brakes smoothly so nobody stumbles; the Choir Lung's
masks decoupled before its valves close; the Ganglion's plates dark before its rod touches the core; the Galvanic pile
spent into its own rod; the Spark Gallery's charge bled through the ground chains). I-MS (3.4) is the test of it: no
sabotage leaves any occupant's exposure higher.

| kind of sabotage | allowed with people held? | condition | examples |
|---|---|---|---|
| **stop** - a procedure paused or ended, braking smoothly | yes | the stop never raises exposure (I-MS) and never traps anyone | `halt` (frame), `jam` (stair, dynamo: v2 brakes over 2 s), `uncouple`, `still` (lung), `open` (galvanic), `brake` |
| **trap stop** - a stop of a carrier people stand on, walk on or are cuffed to | no: **the carrier must be empty** (or every cuff open) | the trap rule: a jammed wheel, floor or hub would keep them there until a Wright comes | Carousel `jam`, Lavage `jam`, Drover `jam` |
| **quiet** - the hive's knowledge, plans, stock or reels spoiled | yes | it touches no body | `cloud`, `salt`, `wipe`, `smear`, `scramble`, `false` sum, `muffle`, `tangle`, `dim`, `silence` |
| **line** - a hive line cut or bled | yes | its effect on every other occupant passes I-MS because ECONOMY's care floor holds: "shortfalls never reach care" (cisterns' drinking reserve; the power of the cradles, the Orchard and the Somnarium; the Shelf Wards' warmth; the vines' base refill) | `valve3` (lung), `closecock` (heart), `openv` (galley), `bleed` (throatway), `rod` (ganglion), `open` (galvanic), `jam` (stair) |
| **break** - the device damaged | **only empty, or after a safe release**: no circuit of hers open (bowl, lines, bladder) | `needs="empty"` or `"safe_circuit"`, checked at offer and at receipt | `weight` (orrery), `backflush` (bellows), `crack` (censer), `jaw` (maw), `ov_push` (overload) |

Sabotage that would take something from the herd is not offered at all: nothing sabotages a Nutrient Vine, the Orchard,
the Arbour, the Somnarium's care, the cisterns' reserve or a Hush Cradle; the Tally's tangle and the Carillon's wedge are
offered because care rounds and food calls fall back to the Keepers' own checks and the spouts (an interface ECONOMY &
MINDS must keep, section 8; the fuzz's twin-hive test checks it).

### 3.6 Overload (the generic break)

A kind with `overload=True` (section 4 marks each) gets the sequence `overload` "Overload it" on its Tamper tab:

1. `ov_open` "Open the governor housing" (sabotage, hold 1 s, needs empty).
2. `ov_push` "Push the governor past its stop" (sabotage, hold 3 s, needs empty; a rising whine from `down`).
3. *the fuse* (automatic, 5 clock s: "Stand clear"): if the device is still empty when it ends,
   `Devices.break_device(hive, dev, why="overload", by=player)` (ECONOMY's broken state, regrown by Wrights with bloom and
   clot-silk); fx `hollow_overload` (sparks, a shriek; flash-free), noise 1.0 "bang", alarm +0.15. If anyone is put in
   during the fuse, the governor drops back: nothing breaks.

Care kinds (the Shelf Ward, the Orchard, the Arbour, the Somnarium, the Hush Cradle, the Transport Rack) and the Nutrient
Vine, the Palate, the Lithic Cocoon (no governor: it holds without power), the Inmost Heart and the Cantor's dais are never
overloaded.

### 3.7 Release: the RX rule, override, mass release, the NPC menu

**The RX rule.** `Devices._leftovers` (wave 0's "every way out runs the leftovers") calls, for every way out, the new hook
`Kind.give_back` and then `Kind.on_free`; `give_back` returns to her, before she is out, everything the device holds of her
body - the
Orrery's bowl, the Spinneret's circuit, the Thorn's press, the Bellows' bladder, the Bloom's circuit, the Orchard's line,
the Harvest Frame's gland - for every `how` (freed, rescued, power, floor, transfer, intake, capture, admin, gone), in
the world onto her body, out of it onto her blood clock (`dev_cradle.rinse`-style). The one exception is `death`, where
nothing is returned. This changes the frame: today `on_free` leaves the gland's blood in the gland for any `how` but
`transfer` and `floor` (`dev_frame.py` at 7f1df70); v2 returns it always. A test proves it per kind (7.1).

**Override.** Kinds with a multi-step release offer `override` (release, hold 3 s, on the focused place) with the kind's
label (section 4): `Kind.emergency(H, hive, dev, slot)` performs every step's effect at once in a safe order (stop,
return, withdraw, open - as a power loss does), then `free_slot_by(..., how="freed")`; noise 0.6 "clatter" within 24 m,
alarm freed +0.35 and +0.05; the device is left stopped (`ECO.sabotage(H, hive, dev, "stop", by)`: idle, holding nobody
new, until a Wright's restart chore). The sequence is the quiet way, override the loud one; both always end with her body
whole.

**A way out, always (I-OUT).** For every occupied place, while the panel is open, some sequence of offered verbs, with
waits of at most 30 real s (a lock's cooldown, a bowl draining), frees her. Section 4's checker proves it statically for
every kind; the fuzz proves it dynamically.

**Mass release.** `open_tier` (Shelf Ward, a sigil, 3 s), `catch` (Lavage), `all` (Drover, a sigil), `both` (Twin Yoke): each
frees every occupant; alarm `0.35 + 0.10 x (n - 1)`, capped at 1.0, one `on_alarm("freed")` per woman.

**The NPC menu.** `hooks.menu` keeps "free" with the kind's label; for a kind whose release is a sequence, the menu entry
carries `"free_panel": true` and the browser sends `hdev_open {pos: her device, focus: her place, tab: "held"}` instead of
`npc_action free`; `manager.free_person` refuses (with a notice) a direct free for such kinds. Rescuers (town watch) keep
`free_slot_by`: the RX rule makes their pull safe.

### 3.8 Items the verbs need and give

* `hive_sigil` (`needs="sigil"`): carried, never used up (the Shelf Ward's `sigil` and `open_tier`, the Drover's `all`).
* A metal tool (`needs="metal"`): an inventory item whose tags include `metal`, or whose category is `tool` or `weapon`
  with a material tag in `copper bronze iron steel tin silver gold` (`items.py` tool materials) - not used up (the
  Ganglion's `cap` and `rod`).
* `needs="metal_or_plate"`: one such item or a `chitin_plate`, **used up** (it stays in the Galvanic bypass).
* `needs="food"`: a food item the player carries, chosen by `arg` from the offered keys, used up (the Palate's `feed`).
* Loot: `I.make(key, n)` into `p.inv.add`; a leftover means the pack was full: the device keeps it and the answer is
  `full`; `push_inventory(conn)` after a change. Items are the selection's 13 new keys and the reused ones (`lumen_cell`,
  `thrall_crown`, `hollow_gel`, `salt`, `splint`, gems, the loom's parts); "Take back what it took" (the Maw) and the
  Lexicon Well's tray give the very stolen items, owner tags kept.
* The care reserve: verbs that use the hive's gel, water, salt or haem (`spouts`, `full`, `transfuse`, `gel`, `salt`,
  `bowl`) draw as a non-care consumer (`ECO.draw(hive, res, n, care=False)`, economy_minds.md 2.9-2.10: care is drawn first
  and in full, so a player's draw can never take what the herd's care needs) and are offered only while `ECO.view(hive)`
  shows stock above the reserve and no care debt for that resource.

### 3.9 The alarm, sabotage records and discovery

**One door.** `devices.raise_alarm(H, hive, why, level, by, nid=None, pos=None, noise=None)`: if `by` is the player and
`player_hidden(H.s)` (creative mode), it does nothing at all; else `hive["alarm"] = clamp(alarm + level)`, `noise` ->
`H.s.npcs.hear_noise(pos, loud, kind, by)`, and `alien_mind.on_alarm(H, hive, why, nid, by, pos)`. `manager.on_freed`, the
frame's `halt`, the dynamo's `jam` and the organ's chord move to it (today they add the level even in creative mode).

**The table** (levels on the existing scale: freed 0.35, decay 1/600 a clock s):

| what | level now | noise | minds (`on_alarm` why) | later |
|---|---|---|---|---|
| info, care, cosmetic | 0 | holds that make a sound (2.8) | - | care dials found eased by a Wright's service are retuned, no alarm |
| release: one woman | 0.35 | - (override: 0.6 "clatter", +0.05) | `freed` | - |
| release: n women at once | 0.35 + 0.10 (n - 1), max 1 | - | `freed` per woman | - |
| release: the Inmost Heart cut down | 0.35 + 0.30 | the heart stops (heard on every deck) | `freed`, `heart` (every unit freezes) | - |
| loud sabotage (a jam, a crack, a shriek, a burst) | the verb's (0.05-0.15) | the verb's (0.3-1.0) | `noise` at the device | - |
| line sabotage felt hive-wide | 0.10-0.15 | - | `breath` (lung), `pressure` (throatway), `nerve` (ganglion), `blind` (vigil) | - |
| quiet sabotage | 0 | - | - | found: the verb's `found` level (0.03-0.10), `on_alarm("sabotage")` |
| loot | 0 | prising a gem 0.2 | - | missing goods found +0.03-0.05 |

**The lasting effect** of a sabotage or loot verb is ECONOMY & MINDS' (economy_minds.md 2.11): the verb's `do` calls
`ECO.sabotage(H, hive, dev, effect_key, by)` or `ECO.take_loot(H, hive, dev, key, by)` with the key of section 8.1, and
those apply the effect only - the alarm, now or when found, is raised here through `raise_alarm` with the levels of this
design (R7's levels were provisional, as R7 says), so nothing is raised twice and creative mode stays silent in one place.

**Sabotage records.** A sabotage verb with a `found` level writes `dev["sab"][verb] = {"t": now, "by": player id, "lv":
found}` (saved; never written in creative mode). `devices.found(H, hive, dev, verb, by_unit)` - called by ECONOMY &
MINDS' discovery (a Wright's service at the device, the Cantor reading a failed mission, a Keeper reading a frozen
census; out of the world at the next service round) - raises it (`why "sabotage"`, `by` the recorded player id, at the
device), pops the record, and re-keys any lock that was forced (`epoch + 1`).

### 3.10 The runtime monitor

After every effect a player verb reached, the engine compares `exposure()` before and after for every occupied place of
the device (cheap: at most 10 places, closed form). A breach (I-MS) is counted in `devices.MONOTONE[(kind, verb)]`,
noted once (`errors.note`), and every framework-applied change of that act (dials, latches) is undone; the result is
`refused`. The tests fail on any count (7.1); in a player's game it can only ever make a lever do less.

### 3.11 The invariants the tests prove

| id | invariant | proved by |
|---|---|---|
| I-DECL | every verb a kind offers is declared with a class in `VERB_CLASSES`; every widget's verb is declared; every sequence step's verb is declared | `test_hollow_panel` (all 47 tables) |
| I-GUARD | nothing undeclared, unoffered, ill-argued or out of hold order reaches a kind's `when`/`do` or changes any record | `test_hollow_safety.sec_verbs` (extended with args and phases), the fuzz |
| I-MS | the monotone-safety invariant (3.4) for every verb, every argument, every state, every occupant in the hive | the fuzz (7.2) |
| I-OUT | a way out for every occupied place, always | the checker (static) and the fuzz (dynamic) |
| I-RX | every way out returns what the device holds of her body | `test_hollow_panel` per kind, through each `how` |
| I-PREFIX | every prefix of every sequence leaves her no worse than before its first step | the fuzz |
| I-TRAP | trap stops are offered only on an empty carrier | the fuzz (an occupied carrier never offers them) |
| I-CARE | after every line or quiet sabotage, no occupant anywhere in a twin hive does worse over a game hour | the fuzz's twin-hive test |
| I-QUIET | `info` and `cosmetic` change nothing else | the fuzz (deep record compare) |
| I-ALARM | every alarm from a panel act goes through `raise_alarm`; creative mode raises nothing and records nothing | `test_hollow_panel`, `test_hollow_creative` |
| I-PARITY | `panel_math.py` and `panel_math.js` agree bit for bit | `test_hollow_panel_math` |
| I-WORDS | every label, why, text, log template, phrase and preset name passes the word scans | `test_hollow_panel` (and G6) |

