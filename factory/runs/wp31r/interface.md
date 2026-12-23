# The per-kind runner: what a kind's `tests/kinds/<key>.py` is written against (WP-31, half two)

Second version, Dec 23 12:25 UTC. What the first version said still holds; new since then: `REACH["woman"]`, `["bed"]`, `["U2"]`, `["U2:<field>"]`, `["U-E"]`, `["U-W"]`,
`["line:<line>"]`, `["chore:<job>"]`, `GOES_ON`, `RATE`, the profile `hurt`, `Panel.answer`, `K.together`, the checks `MIND` and `U-S`, `--self-test`, `--world` with `--keep`.
Code: `tests/test_hollow_kind.py`, `tests/kinds/__init__.py` (beds), `_mind.py`, `_world.py`, `_broken.py`. What is merged: `runs/wp31r/READY.md`.

## 1. Your file

```python
"""Choir Lung (WP-D1.2): what is the Lung's alone (plan.md 2.x)."""

REACH = {                                   # optional: how to bring on what the generic scenes do not (section 6)
    "strike": lambda bed, her, t: her.set(anger=1.0, defiance=1.0),
}
GOES_ON = {}                                # optional: {a field or a good: why it goes on at a stop of the row} (U-S)
RATE = {}                                   # optional: {a good: fn(bed) -> the share of the row's rate that is due now} (U-E)


def checks(ctx):                            # required; a stub returns []
    bed = ctx.bed()                         # a stand-in factory hive with one Lung in it, every multiplier at 1.0
    six = bed.fill("rested")                # six women put in through the real door
    bed.run(600)                            # 600 clock seconds: bodies, minds, the ledger, the device's work
    ctx.near("rhythm with six pacers", bed.line("rhythm"), 1.0, rel=0.05)
    ctx.check(bed.fx("hollow_breath"), "the lung breathes aloud with its six")
    return ctx.results                      # or your own list of (ok, what)


def world(ctx, w):                          # optional: only under --world, after the generic scene (section 8)
    ctx.check(w.dev["st"].get("syn", 0) > 0, "she paces in the real hive")
```

`checks(ctx) -> [(ok, what), ...]`. Three ways, all right: return your own list; record with `ctx.check` / `ctx.near` and
`return ctx.results`; or record and return None. What was recorded before a crash is still printed; a crash is a failure
with its traceback. A **live** kind with no check of its own fails. Keep it under ~2 s of CPU: `--live` runs every kind.
Write `what` as a sentence that is true when the check passes, with the numbers in it.

## 2. Running it

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_kind.py --kind lung            one kind, every check (seconds)
    ... --kind lung --only U3,U8            those checks alone (--list names them)
    ... --kind lung,galley                  several
    ... --live                              every live kind (the wave gate: under 30 s)
    ... --all                               every kind of the registry: a stub is said to be one and not run
    ... --kind lung --world --keep DIR      the real session (heavy lane; section 8)
    ... --list                              the checks and what each asks of a row
    ... --self-test [--only U-E]            every check turned red by a broken copy of a kind (the runner's own proof; heavy lane)
    ... --respec                            tests/kinds/specs.json written again from hive_gen2 (after the layout's tables changed)
    ... -v                                  every line of every kind (--live, --all);  --jobs N  processes
    FUZZ_SEED=<n>                           the women, dice and scenes of a failed run again

A row with `live=False` is run as if it were live (`--kind`), so you can use the runner from your first commit; the last line says
whether the row would be accepted live and what it still lacks. A stub (no kind of its own yet) fails its checks: that is what is left to do.
Every line is `ok   `, `FAIL ` or `skip `; a skip always gives its reason; only the runner skips. The seed is printed first and in
every failure's last words (`again: FUZZ_SEED=... --kind lung --only U2`). It changes with the date (plan 5.6). A seed that failed
becomes a fixed case in your file.

## 3. `ctx`

| | |
|---|---|
| `ctx.kind`, `ctx.k`, `ctx.sp` | the key, the registered Kind, its KindSpec row |
| `ctx.field(name)` | a row field as a factory hive reads it (`kindspec.field(kind, name, 2)`) |
| `ctx.seed`, `ctx.rng(tag="")` | the run's seed; a `random.Random` of its own for `tag` |
| `ctx.check(ok, what)` | records it, returns `bool(ok)` |
| `ctx.near(what, got, want, rel=0.02, tol=0.0)` | records "what: got X, want Y (off by Z)"; ok within `max(tol, rel*abs(want))` |
| `ctx.results` | everything recorded so far |
| `ctx.bed(...)` | a new stand-in hive with your device (section 4) |
| `ctx.beds(n, ...)` | n identical beds (same women, same dice); `K.together([a, b], secs)` runs them side by side on the same dice (`import kinds as K`) |
| `ctx.specs()` | the layout's real specs of your kind (every `var`): a bed's device is built from one |
| `ctx.js("kind")`, `ctx.js("pose")`, `ctx.js("hollow/biomech.js")` | the text of `kind_<key>.js`, `pose_<key>.js`, any file under `web/js` |
| `ctx.node(script, data=None)` | runs an ES module in Node on a copy of `web/js` (three.js resolved); `import ... from './js/hollow/...'`; `DATA` is your data; print one JSON line, it is returned |
| `ctx.source()` | the text of `dev_<key>.py` |
| `ctx.GH`, `ctx.DAY` | 50.0 and 1200.0: a game hour and a game day in clock seconds |

Your own `checks(ctx)` get plain beds: `REACH["bed"]` and `REACH["woman"]` are the runner's, for its generic scenes.

## 4. `bed = ctx.bed(...)`: a stand-in factory hive

    ctx.bed(var=None, others=(), mind=True, near=True, nominal=True, size="small", doctrine="labor", gen=2, kind=None, slots=None)

A v2 hive on `tests/hollowstand.py`'s stand-in: the real `Devices`, economy, panel engine, logistics, captive mind; no
world, no chunks. Your device is made by the real `Devices.make` from the layout's own spec (`var`: which one), on its deck.

- `others=("cradle", "vine")`: more devices, `bed.other("cradle")`. `ctx.CARE` is `("vine", "cradle", "berth")`: feeding and
  recovery, wanted by any run in which someone may be let out failing.
- `nominal=True`: every multiplier of ECONOMY 2.7 is exactly 1.0, banks full, every stock you eat at half its cap or more,
  **held there** before each beat. `bed.free("rhythm")` lets a line go its own way (for a line you make it already does);
  `nominal=False` starts from the founding values and holds nothing. Perfusion is held at its middle (x 1.0) as in a hive with no Orrery; `bed.free("perfusion")` lets the haem bank tell.
- `mind=False`: no captive mind (will flags stay 0): for measuring rates.
- `near=True`: the player stands beside the device (fx are sent, nothing is "unseen"); `bed.away()` / `bed.come_near()`.

**What is in it:** `bed.H`, `bed.D` (`H.devices`), `bed.hive`, `bed.eco`, `bed.dev`, `bed.k`, `bed.now` (clock seconds).

**Women**

| | |
|---|---|
| `her = bed.put(who="rested", slot=None, dev=None, out=False, **over)` | made (seeded, adult) and put in by `Devices.put`; `out=True`: out of the world, by `put_record`. `who`: a profile or a Her. A refusal raises with its word |
| `why = bed.try_put(...)` | the same, giving the refusal word (None: she is in; `bed.last` is she) |
| `bed.fill(who="rested", n=None, out=False)` | every free place (or n): a list; `[]` for a machine that holds nobody |
| `bed.woman(who, **over)` | one of the hive's captives, in no device. She has a town, a mother and a sister in it (alive, grown, out of the world) and a place she remembers; once she is put in, the hive has her on file (`hive["ledger"][nid]`: the population's middle, read now) |
| `bed.leave(her)`, `bed.come(her)` | out of the world and back into it, held throughout |
| `bed.let_out(her, way)` | out by one of `ctx.WAYS`: `panel` (the player's release sequence), `freed`, `rescued`, `transfer`, `dark` (the power gone), `broken` (the block mined), `floor` (the vital floor), `bound` (her session's end + 0.5 gh), `record` (freed out of the world) |

Profiles: `rested` (the hive's fit stock), `fresh` (just taken: whole, terrified), `worst` (the weakest any gate lets in: drained, spent, thin-boned,
62, terrified), `drained`, `spent`, `strained`, `hoarse`, `thin`, `old`, `calm`, `angry`, `hurt` (a broken forearm, a cut shin). `over` sets anything on top, by name:
body fields (`energy=0.2`, `blood_loss=0.1`), med fields (`strain=0.5`), feelings (`fear=0.8`), traits, `age`, `mass`, `fitness`, `frac="l_forearm"`, `wound=`, `burn=` (a limb).

`her`: `.nid`, `.n` (the NPC; None out of the world), `.body`, `.med` (live, in either place), `.ah` (her hold record), `.sm` (the index), `.dev`,
`.slot`, `.held`, `.mode` (her own mode: `panic`), `.m` (the snapshot's `hold.m`), `.feel("fear")`, `.said` (lines), `.memories`,
`.events` (the words that reached her), `.set(energy=0.1, fear=1.0, strike=0.8)` (once; `grade={"stamina": 1.0}` too), `.pin(falter=1.0)` (held at that value: before every step
of her body, and again right before your `tick` or `ease`, so a derived number like `hr` is what you pinned when your code reads it; a pinned name that is `set` anew is held at the new value), `.unpin()`. **A name that is one of your will flags is the flag** (`hope` of the Murmur); the feeling of that name is `feel_hope`.

**Time** (always clock seconds; 50 = a game hour)

| | |
|---|---|
| `bed.run(secs, scale=1.0, step=None, every=None, hive="work", until=None)` | bodies, `tick`, minds of the women in the world (by the framework's own `_update_held`: `tick` once a **real** second = `scale` clock seconds) and, every `every` clock seconds, the hive: `"work"` the ledger's settle, every device's `work`, `bg` of the women out of the world; `"full"` the whole beat (`beat2.run`: the Cantor, chores, growth, moves); `None` nothing. `until(bed)`: stops there, returns True |
| `bed.far(secs, steps=1)` | only your kind's `work` and then `bg`, in `steps` equal steps, no ledger: for closed forms |
| `bed.wait(real)` | real seconds pass, the clock barely: cooldowns, holds |

**The ledger** (counted unrounded: a small rate over an hour does not drift)

| | |
|---|---|
| `bed.line("sap", v=None, deck=None)` | read a line, or set and hold it (per-deck lines at the device's deck, or `deck`) |
| `bed.bank(v=None, deck=None)`, `bed.band(name=None, deck=None)` | the deck's power bank and band, read or set and held (`"full" "dim" "shed" "release" "failed"`) |
| `bed.stock("haem", v=None)`, `bed.tray("serum", v=None)` | the hive's bank, the device's tray; set and held (a stock), set once (a tray) |
| `bed.made(res)`, `bed.used(res)`, `bed.learned(key, sub=None)` | what the hive has made, used, learned of it since the bed was built |
| `bed.goods(res)`, `bed.gained(res)` | a good wherever it is now (tray, belts, bank, spill); what of it is new since the bed was built |
| `bed.carry(gh=1.0)` | the belts and carriers run so long |
| `bed.rate()` | `ECO.rate` of your device now |
| `bed.free(*names)` | those lines, `"bank"`, stocks no longer held |

**What came of it:** `bed.events` `[(t, nid, word)]`, `bed.words()`; `bed.minds` `[(t, nid, her mode, hold.m, an event forced it, unconscious)]`, one a tick of her mind;
`bed.sent` every broadcast, `bed.fx("hollow_gem")` the fx of a kind; `bed.items` everything dropped or stored as an
item; `bed.io` `{"loads", "writes", "own_loads", "own_writes"}` (own: asked for by your module, not by a door of the framework's); `bed.snap(her)` the
snapshot's hold; `bed.tile()` the published tile; `a = bed.state(); ...; bed.diff(a)` the changed paths of the
hive's and the women's records (cosmetics and the locks' clues left out).

**Doing things**

| | |
|---|---|
| `bed.act(verb, slot=None, arg=None)` | the player's hand through the real panel: opened, the offer found on whatever tab shows it, held as long as it asks, a lock's verb given the lock's right answer. Returns `.ok .code .text`. A verb that is not offered comes back `ok False, code "not offered"` |
| `bed.offers(slot=None)` | `{(verb, place): offer}` over every tab, as the player at that place would get them |
| `bed.panel(slot=None, tab=None)` | an open panel: `.msg` (hdev_open), `.vals`, `.labels`, `.offers`, `.act(...)`, `.answer(lock)` (what the clue shows a patient player), `.focus(slot, tab)`, `.live()` (the last hdev_live), `.close()` |
| `bed.release(her)` | the whole release sequence as the panel offers it, waits included: True when she is out |
| `bed.sequence("prime", slot=None)` | any other sequence of the panel, step by step |
| `bed.effect(key_or_verb, arg=None)` | a sabotage or loot effect without the panel (`"line_zero:nerve@deck:0.02"`, or your verb's own) |
| `bed.equip(*keys)` | the player carries what acts ask for (a blade, plates, gel ...; or `keys`) |
| `bed.chores()`, `bed.open_chores()` | the ChoreSpecs of your kind; the jobs whose `when` holds now |
| `bed.do(job, by=None, **kw)` | one of the hive's own does the job (its caste's unit, or `by`) through `chores.py`, whose generic hand it is; True when it was done. `bed.stock_for(job)` puts its materials in the bank |
| `bed.meet(rule)`, `bed.holds_true(rule)` | things changed until a rule of the row holds (what could not be brought about: `[]`); does it hold now |
| `bed.unit("wright")` | a unit id of the hive (`hive_hand` accepts it) |
| `bed.twin(halted=False)` | a deep copy of all of it; `halted=True`: your kind's `tick`, `ease`, `work`, `bg` do nothing in the copy |

## 5. The generic checks: what each asks of your row and your device

They read the kind through `kindspec` and the Kind hooks only. Nothing in them is per kind.

| | what must hold | what it means for you |
|---|---|---|
| U1 | your class, not the bones, is registered; `st0(dev)` works on a record as `Devices.make` has it then, gives exactly the row's `st` keys, JSON | read other keys with `.get` |
| U2 | over a game hour (her session if shorter) with no will, nominal economy, dials at the hive's setting: **no field of her body or med moves but those in the row's `med`**, each at its `in` (within 10 % or 0.005) on top of what living costs her; caps hold | list every field you move: `"body.energy": {"in": -0.04}`. `in` is the mean over the first hour from `rested`. `in: 0.0` with a `cap`: moved by events, only the cap is promised. A med field that is a table (`calls`) counts as the sum of its numbers. `body.head_pain`, `body.bleeding`, `body.fracture` are read off her parts, as the rule language does. A recovery kind: `recovery.rates` from the worst woman |
| U3 | the `worst` woman lives two game days at scale 20, held the whole time and put back whenever she is let out; no `cap` passed, no body part hurt, nothing in `devices.GUARDED`, no error | your `stops` and `ease` must do their part |
| U4 | every word in `mind.events` comes at least once and has its effect on her: the mode, the feelings, the memory of its row; every word you emit is in the table. Two words in one second: the last one's mode stands, the line names it | a rare one: `REACH` |
| MIND | her mind and her words as they are written, by the suites that own the rules, about your kind alone: `test_hollow_minds2`'s row check and word scans, `test_hollow_lines`' (four lines, three thoughts a key, none twice, the vocabulary, no mark on her), `test_hollow_words` over your files; and what no suite asks: a line for the moment she is put in and for the sight of it, no key of your klines that `mind.lines` does not name, words of your own for a mode whose plain words speak of another machine (`work`, `walk`, `hum`, `doze`, `haze` ...), a persona that begins "You ", `mind.bg` and `mind.reads` for every will flag, no flag under a name the framework keeps in `ah`, `social.adjacent` where there is a `range`. (Unknown feelings, gazes, shouts, modes without signs: kindspec refuses them at load) | |
| U5 | everything made is an item or a resource the hive knows, counted in the ledger, in tray + bank + spill to the unit; every `hollow_*` fx your module sends is sent at least once and played by the browser | `REACH` for a rare fx |
| U6 | in every state (empty, one in the world, one out of it, off, jammed, fault, broken, dark, at the find): each declared player's verb is offered in at least one, does something when acted on, and refused with nothing changed when not offered; junk verbs and `HIVE_LEVERS` refused; looking changes nothing; settings survive junk | a verb the states never reach: `REACH["verb:<name>"]` |
| U7 | `snap` gives the same keys in every mode and state, never one of the framework's own (`k m sg sa ey at f s`), finite and small; `vitals` / `vals` the same keys in and out of the world | |
| U8 | `bg` + `work` in one 1200 s step equal 1200 one-second steps within 0.01 on her med, the device's `st`, `proc` numbers, trays and what was made; her body agrees after `catch_up` | integrate, do not count calls; cut a long step at an event's own time |
| U9 | your module reads and writes no record in a tick, a beat or `bg` before her session's end; at the end at most one read and one write (the framework's own on a release do not count) | `background.io` |
| U-E | `makes` and `eats` at the row's rates within 2 % over a game hour, every place full of women who stay fit and at peace, ungraded (or as `REACH["U-E"]` makes them: a graded one, two bound to each other), **your open chores done by the hive's own** (the flask cut, the trough filled), the belts emptying your tray; times `ECO.rate` when an eaten stock is short, when the deck is DIM; nothing in SHED if `shed <= 2`. What starts slowly, rests between two draws or comes by the piece is counted over her session, six hours, thirty. A rate with `0.0` comes by the event: your own checks count it | `makes` and `eats` are rates a place; if your `eco_units` says 1.0 for it with every place full, the row's rate is read as the whole machine's (a string, a beam). A line your `eco_units` gives 0 for between two events: `REACH["line:<line>"]`. A number the design scales by something of the hive ("0.125 lumen x flow"): either `REACH["U-E"]` makes her the woman with whom the factor is 1 (`her.set(energy=1.0)`), or `RATE = {"lumen": lambda bed: bed.line("flow")}` says how much is due, read from the ledger, never from a number of your own code: what came is then counted over it |
| U-S | at each `stops` rule of the row, while the floor eases her (`ah["ease"]`), and once a player's hand has stopped it: her documented load goes no further and nothing is made of her; and **no act of the player's that is offered then sets it on her again** (each is done on a copy: her load afterwards is never higher than without it). Stops on the floor's vitals come before the exits (F-3) | one `at_stop(med, body)` read by `tick`, `ease`, `work`, `bg` and `eco_units`. What must go on: `GOES_ON = {"med.x" or "good": "why"}` in your file |
| U-W | each will flag at 1.0 against 0.0 over the same hour changes what the device does; if `mind.reads[flag]` says `x (1 - 0.35 falter)`, by that factor within 5 % (of a line with a floor of its own - rhythm, flow, temper, nerve - what your women add to the empty machine's); out of the world the constants in `mind.bg` do what the same will does in it | write the factor in `reads` in that form. A flag that needs something to work on (a break to set): `REACH["U-W"]` |
| U-C | each chore opens when its `when` comes true, refuses without its `needs` (nothing spent), is done by its caste and closes; the player's hand is refused; unseen for `unseen_h` the hive does it itself | what the runner cannot bring about: `REACH["chore:<job>"]`. A `collect` of yours hands the goods over, chores.py stores them |
| U-M | every mode in `mind.modes` is reached by her own scores, shows a documented `hold.m`, and has words | `REACH` |
| G1 | every touch is a known part, never an intimate one | |
| G4 | `put` and `put_record` refuse a woman of 17.9, a man and a pregnant woman, and change nothing | nothing to do |
| G5 | after entry she carries nothing but her clothes, and is dressed as she came | never touch `outfit` |
| OWN | yours | |

The 14 kinds of the first hives (tier "old") are let off, by name and with the reason printed, where a rule is newer than they are.

## 6. `REACH`: what only your kind knows how to bring on

`REACH = {name: fn(bed, her, t)}`; `her` may be None (a machine that holds nobody). Change what a cause would change (her body, a line, a
neighbour, a panel act), not the answer.

| name | when it is called |
|---|---|
| an event word, a mode, an fx (`"hollow_peal"`), `"verb:<verb>"` | the generic scenes run first; for each name still missing a `rested` woman is put in and `fn` is called before every real second of up to 90, `t` seconds since she was put in |
| `"woman"` | once for every `rested` woman the runner makes: whom your first hour is about (the Bloom's donor 48 h after a tonic: `lambda bed, her, t: her.med.update(tonic_t=bed.now - 48 * GH)`) |
| `"bed"` | `fn(bed)`, once for every bed the runner makes: which neighbours, lines, settings your checks are about |
| `"U2"` | before and in every second of U2's hour, for each of its women, the halted twins' as well: what they need for the documented fields to move (a press visit, a held button) |
| `"U2:<field>"` | an hour of its own for one field that moves only on such a visit (`"U2:plasma"`) |
| `"U-E"` | for every woman in the machine whose rates are measured, at every step; `t`: clock seconds since **she** was put in. Whom the row's rate is about: `lambda bed, her, t: her.set(grade={"stamina": 1.0})`; the two of a beam who know each other |
| `"line:<line>"` | every clock second of up to ten minutes: what makes an instant line of your `makes` that your `eco_units` gives 0 for between two events (the Censer's breath). The line is then followed: toward the row's number while `eco_units` is over 0, away from it after |
| `"U-W"` | before and at every step of the hour in which a will flag is tried, for each of its women (for the bed out of the world: before, while she is still in it): what her will needs to work on |
| `"chore:<job>"` | up to 90 s, until the job is open: a `when` the runner cannot bring about |

## 7. Reading a failure

    FAIL U2 body.energy moved -0.0612 in 1.00 gh; the row says -0.0400 a gh (off by -0.0212, allowed 0.0050)
    FAIL U2 med.hoarse moved +0.0300 in 1.00 gh; the row documents no such field (med={..., 'hoarse': {'in': 0.03}})
    FAIL U-S at its stop, med.strain >= 0.6, it goes on with her: med.strain from 0.6000 to 0.6240, to 0.6000 without the machine
         again: FUZZ_SEED=1893321 python3 -B tests/test_hollow_kind.py --kind lung --only U2,U-S

## 8. `--world`

A real session (`app.App`, a new world without a language model), a small factory hive founded by the overseer's own message (F6, `hive_found`; a medium or a large one
too when the small one has no such machine) with your kind live in it, a browser's socket, the player walked to the device. One session for all the kinds asked for, a scene each:

| | |
|---|---|
| stands | its block is in the world, its record has every key of `st`, there is room to stand in front of it |
| held | whom the founding (or the Cantor) put into it, else a woman of this world by the Cantor's hand; she is at her place, the browsers are told how |
| lives | its panel open for 30 real seconds, every tab and place looked at: never closed under the player, no spec over 16 KB |
| chore | one of its chores comes due, is done by the hive's own, is over |
| away | the player goes and she leaves the world with him, held; he comes back, and so does she, in her place |
| release | the release as the panel offers it, every lock answered: she is out, alive, no worse than before the act that freed her, on free ground, and the hive counts it |
| yours | `world(ctx, w)` |
| loop | no error in the game's loop meanwhile; the framework's guard had nothing to put back of what your kind did to a body |

`w` is a bed of the real session: `.app .s .H .hive .dev .k .player .conn`, `.women` (`{nid: her}`), `.ticks(n)` (twenty a real second), `.go(pos)`, `.away()`, `.beside()`,
`.panel(slot)`, `.act(...)`, `.run(clock seconds)`, `.open_chores()`, `.do(job)`, `.effect(...)`, `.meet(...)`, `.state()` / `.diff(a)`: what works on a bed works here, but for
`far` (a real session has no closed form). Until WP-30 lands a factory hive in a real world still runs v1's beat and is founded without a ledger: the run says so by name and gives it one.

`--keep DIR`: the world, before its hive is founded, is kept in `DIR` and used again by the next run of the same seed: minutes less while the machine is busy
(`FUZZ_SEED=7 ... --world --keep /tmp/claude-0/s/700943689241/scratchpad/factory/tmp/<id>/worlds`).
Heavy lane, once, at the end: `hrun <id> heavy 900 tests/test_hollow_kind.py --kind <key> --world --keep ...`.

## 9. The runner proves itself

`--self-test`: for every check at least one broken copy of a kind (`tests/kinds/_broken.py`: a method, a row field, a framework name replaced) has to turn that check red with
the words that name the fault, while the unbroken copy stays green; and copies that are out of the ordinary and right (a machine that rests, a flask a Wright cuts down, a rate of
the whole string) have to stay green. `--self-test --world` does the same for the scene of section 8, in one real session. A check you miss, or one that is red over a machine that is right: write it to `runs/wp31r/from_<your id>.md` with the line it printed.
