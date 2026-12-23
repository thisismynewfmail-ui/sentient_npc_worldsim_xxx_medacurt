# The per-kind runner: what a kind's `tests/kinds/<key>.py` is written against (WP-31, half two)

Status: first version, Dec 23. The signatures below are fixed; if the code ever differs this file is corrected the same hour.
Code: branch `fp/wp31r` (`tests/test_hollow_kind.py`, `tests/kinds/__init__.py`), merged into `factory-next` by the coordinator.

## 1. Your file

```python
"""Choir Lung (WP-D1.2): what is the Lung's alone (plan.md 2.x)."""

REACH = {                                   # optional: how to bring on what the generic scenes do not (section 6)
    "strike": lambda bed, her, t: her.set(anger=1.0, defiance=1.0),
}


def checks(ctx):                            # required; a stub returns []
    bed = ctx.bed()                         # a stand-in factory hive with one Lung in it, every multiplier at 1.0
    six = bed.fill("rested")                # six women put in through the real door
    bed.run(600)                            # 600 clock seconds: bodies, minds, the ledger, the device's work
    ctx.near("rhythm with six pacers", bed.line("rhythm"), 1.0, rel=0.05)
    ctx.check(bed.fx("hollow_breath"), "the lung breathes aloud with its six")
    return ctx.results                      # or your own list of (ok, what)


def world(ctx, w):                          # optional: only under --world, after the generic world run (section 8)
    ctx.check(w.dev["st"].get("syn", 0) > 0, "she paces in the real hive")
```

`checks(ctx) -> [(ok, what), ...]`. Three ways, all right: return your own list; record with `ctx.check` / `ctx.near` and
`return ctx.results`; or record and return None. What was recorded before a crash is still printed; a crash is a failure
with its traceback. A **live** kind with no check of its own fails. Keep it under ~2 s of CPU: `--live` runs every kind.
Write `what` as a sentence that is true when the check passes, with the numbers in it.

## 2. Running it

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_kind.py --kind lung            one kind, every check (seconds)
    ... --kind lung --only U3,U8            those checks alone (U1..U9, U-E, U-W, U-C, U-M, G1, G4, G5, OWN)
    ... --kind lung,galley                  several
    ... --live                              every live kind (the wave gate: under 30 s)
    ... --all                               every kind of the registry: a stub is said to be one
    ... --kind lung --world                 the world run (heavy lane; section 8)
    ... --list                              the checks and what each asks of a row
    ... --self-test                         every check turned red by a broken copy of a v1 kind (the runner's own proof)
    FUZZ_SEED=<n>                           the women, dice and scenes of a failed run again

A row with `live=False` is run as if it were live, so you can use the runner from your first commit; the last line says
whether the row would be accepted live and what it still lacks. Every line is `ok   `, `FAIL ` or `skip `; a skip always gives its reason;
only the runner skips. The seed is printed first and in every failure's last words (`again: FUZZ_SEED=... --kind lung --only U2`).
It changes with the date (plan 5.6). A seed that failed becomes a fixed case in your file.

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
| `ctx.beds(n, ...)` | n identical beds (same women, same dice) |
| `ctx.specs()` | the layout's real specs of your kind (every `var`): a bed's device is built from one |
| `ctx.js("kind")`, `ctx.js("pose")`, `ctx.js("hollow/biomech.js")` | the text of `kind_<key>.js`, `pose_<key>.js`, any file under `web/js` |
| `ctx.node(script, data=None)` | runs an ES module in Node on a copy of `web/js` (three.js resolved); `import ... from './js/hollow/...'`; `DATA` is your data; print one JSON line, it is returned |
| `ctx.source()` | the text of `dev_<key>.py` |
| `ctx.GH`, `ctx.DAY` | 50.0 and 1200.0: a game hour and a game day in clock seconds |

## 4. `bed = ctx.bed(...)`: a stand-in factory hive

    ctx.bed(var=None, others=(), mind=True, near=True, nominal=True, size="small", doctrine="labor", gen=2, kind=None, slots=None)

A v2 hive on `tests/hollowstand.py`'s stand-in: the real `Devices`, economy, panel engine, logistics, captive mind; no
world, no chunks. Your device is made by the real `Devices.make` from the layout's own spec (`var`: which one), on its deck.

- `others=("cradle", "vine")`: more devices, `bed.other("cradle")`. `ctx.CARE` is `("vine", "cradle", "berth")`: feeding and
  recovery, wanted by any run in which someone may be let out failing.
- `nominal=True`: every multiplier of ECONOMY 2.7 is exactly 1.0, banks full, every stock you eat at half its cap or more,
  **held there** before each beat. `bed.free("rhythm")` lets a line go its own way (for a line you make it already does);
  `nominal=False` starts from the founding values and holds nothing.
- `mind=False`: no captive mind (will flags stay 0): for measuring rates.
- `near=True`: the player stands beside the device (fx are sent, nothing is "unseen"); `bed.away()` / `bed.come_near()`.

**What is in it:** `bed.H`, `bed.D` (`H.devices`), `bed.hive`, `bed.eco`, `bed.dev`, `bed.k`, `bed.now` (clock seconds).

**Women**

| | |
|---|---|
| `her = bed.put(who="rested", slot=None, dev=None, out=False, **over)` | made (seeded, adult) and put in by `Devices.put`; `out=True`: out of the world, by `put_record`. `who`: a profile or a Her. A refusal raises with its word |
| `why = bed.try_put(...)` | the same, giving the refusal word (None: she is in) |
| `bed.fill(who="rested", n=None, out=False)` | every free place (or n): a list |
| `bed.woman(who, **over)` | one of the hive's captives, in no device |
| `bed.leave(her)`, `bed.come(her)` | out of the world and back into it, held throughout |
| `bed.let_out(her, way)` | out by one of `ctx.WAYS`: `panel` (the player's release sequence), `freed`, `rescued`, `transfer`, `dark` (the power gone), `broken` (the block mined), `floor` (the vital floor), `bound` (her session's end + 0.5 gh), `record` (freed out of the world) |

Profiles: `rested` (the hive's fit stock), `fresh` (just taken: whole, terrified), `worst` (the weakest any gate lets in: drained, spent, thin-boned,
62, terrified), `drained`, `spent`, `strained`, `hoarse`, `thin`, `old`, `calm`, `angry`. `over` sets anything on top, by name:
body fields (`energy=0.2`, `blood_loss=0.1`), med fields (`strain=0.5`), feelings (`fear=0.8`), `age`, `mass`, `fitness`.

`her`: `.nid`, `.n` (the NPC; None out of the world), `.body`, `.med` (live, in either place), `.ah` (her hold record), `.sm` (the index), `.dev`,
`.slot`, `.held`, `.mode` (her own mode: `panic`), `.m` (the snapshot's `hold.m`), `.feel("fear")`, `.said` (lines), `.memories`,
`.events` (the words that reached her), `.set(energy=0.1, fear=1.0, strike=0.8)` (once; a name the kind keeps in `ah` goes there),
`.pin(falter=1.0)` (held at that value for every tick of the device: will flags), `.unpin()`.

**Time** (always clock seconds; 50 = a game hour)

| | |
|---|---|
| `bed.run(secs, scale=1.0, step=None, every=None, hive="work", until=None)` | bodies, `tick`, minds of the women in the world (by the framework's own `_update_held`: `tick` once a **real** second = `scale` clock seconds) and, every `every` clock seconds, the hive: `"work"` the ledger's settle, every device's `work`, `bg` of the women out of the world; `"full"` the whole beat (`beat2.run`: the Cantor, chores, growth, moves); `None` nothing. `until(bed)`: stops there, returns True |
| `bed.far(secs, steps=1)` | only your kind's `work` and `bg`, in `steps` equal steps, no ledger: for closed forms |
| `bed.wait(real)` | real seconds pass, the clock barely: cooldowns, holds |

**The ledger**

| | |
|---|---|
| `bed.line("sap", v=None, deck=None)` | read a line, or set and hold it (per-deck lines at the device's deck, or `deck`) |
| `bed.bank(v=None, deck=None)`, `bed.band(name=None, deck=None)` | the deck's power bank and band, read or set and held (`"full" "dim" "shed" "release" "failed"`) |
| `bed.stock("haem", v=None)`, `bed.tray("serum", v=None)` | the hive's bank, the device's tray; set and held (a stock), set once (a tray) |
| `bed.made(res)`, `bed.used(res)` | what the hive has made and used of it since the bed was built |
| `bed.rate()` | `ECO.rate` of your device now |
| `bed.free(*names)` | those lines, `"bank"`, stocks no longer held |

**What came of it:** `bed.events` `[(t, nid, word)]`, `bed.words()`; `bed.sent` every broadcast, `bed.fx("hollow_gem")` the fx of a kind; `bed.items` everything dropped or stored as an
item; `bed.io` `{"loads": n, "writes": n}`; `bed.snap(her)` the snapshot's hold; `bed.tile()` the published tile; `a = bed.state(); ...; bed.diff(a)` the changed paths of the
hive's and the women's records (cosmetics left out).

**Doing things**

| | |
|---|---|
| `bed.act(verb, slot=None, arg=None)` | the player's hand through the real panel: opened, the offer found on whatever tab shows it, held as long as it asks. Returns `.ok .code .text`. A verb that is not offered comes back `ok False, code "not offered"` |
| `bed.offers(slot=None)` | `{(verb, place): offer}` over every tab, as the player at that place would get them |
| `bed.panel(slot=None, tab=None)` | an open panel: `.msg` (hdev_open), `.vals`, `.labels`, `.offers`, `.act(...)`, `.focus(slot, tab)`, `.live()` (the last hdev_live), `.close()` |
| `bed.release(her)` | the whole release sequence as the panel offers it, waits included: True when she is out |
| `bed.effect(key_or_verb, arg=None)` | a sabotage or loot effect without the panel (`"line_zero:nerve@deck:0.02"`, or your verb's own) |
| `bed.chores()`, `bed.open_chores()` | the ChoreSpecs of your kind; the jobs whose `when` holds now |
| `bed.do(job, by=None)` | one of the hive's own does the job (its caste's unit, or `by`); True when it was done. `bed.stock_for(job)` puts its materials in the bank |
| `bed.unit("wright")` | a unit id of the hive (`hive_hand` accepts it) |
| `bed.twin(halted=False)` | a deep copy of all of it; `halted=True`: your kind's `tick`, `ease`, `work`, `bg` do nothing in the copy |

## 5. The generic checks: what each asks of your row and your device

They read the kind through `kindspec` and the Kind hooks only. Nothing in them is per kind.

| | what must hold | what it means for you |
|---|---|---|
| U1 | your class, not the bones, is registered; `st0(dev)` works on a record as `Devices.make` has it then, gives exactly the row's `st` keys, JSON | read other keys with `.get` |
| U2 | over a game hour (her session if shorter) with no will, nominal economy, dials at the hive's setting: **no field of her body or med moves but those in the row's `med`**, each at its `in` (within 10 % or 0.005) on top of what living costs her; caps hold | list every field you move: `"body.energy": {"in": -0.04}`. `in` is the mean over the first hour from `rested`. `in: 0.0` with a `cap`: moved by events, only the cap is promised. What the body draws from those fields itself (heart, pressure, consciousness) needs no row. A recovery kind: `recovery.rates` as well |
| U3 | the `worst` woman lives two game days at scale 20, held the whole time and put back whenever she is let out; no `cap` passed, no body part hurt, nothing in `devices.GUARDED`, no error | your `stops` and `ease` must do their part |
| U4 | every word in `mind.events` comes at least once and has its effect on her: the mode, the feelings, the memory of its row; every word you emit is in the table | a rare one: `REACH` |
| U5 | everything made is an item or a resource the hive knows, counted in the ledger, in tray + bank + spill to the unit; every `hollow_*` fx your module names is sent at least once and played by the browser | `REACH` for a rare fx |
| U6 | in every state (empty, one in the world, one out of it, off, jammed, fault, broken, dark): each declared player's verb is offered in at least one, does something when acted on, and refused with nothing changed when not offered; junk verbs and `HIVE_LEVERS` refused; the hive's hand can work the levers; settings survive junk | a verb the states never reach: `REACH["verb:<name>"]` |
| U7 | `snap` gives the same keys in every mode and state, never one of the framework's own (`k m sg sa ey at f s`), finite and small; `vitals` / `vals` the same keys in and out of the world | |
| U8 | `bg` + `work` in one 1200 s step equal 1200 one-second steps within 0.01 on her med, the device's `st`, `proc` numbers, trays and what was made; her body agrees after `catch_up` | integrate, do not count calls |
| U9 | no record is read or written by a tick, a beat or `bg` before her session's end; at the end at most one read and one write | `background.io` |
| U-E | `makes` and `eats` at the row's rates within 2 % over a game hour; times `ECO.rate` when an eaten stock is short, when the deck is DIM; nothing in SHED if `shed <= 2`; a `stops` rule that holds stops the making | rates by event (`_how`): a rate over the whole session |
| U-W | each will flag at 1.0 against 0.0 over the same hour changes what the device does; if `mind.reads[flag]` says `x (1 - 0.35 falter)`, by that factor within 5 %; out of the world the constant in `mind.bg` does the same | write the factor in `reads` in that form |
| U-C | each chore opens when its `when` comes true, refuses without its `needs` (nothing spent), is done by its caste and closes; the player's hand is refused; unseen for `unseen_h` the hive does it itself | |
| U-M | every mode in `mind.modes` is reached by her own scores, shows a documented `hold.m`, and has words | `REACH` |
| G1 | every touch is a known part, never an intimate one | |
| G4 | `put` and `put_record` refuse a woman of 17.9, a man, and (when the rule is in the game) a pregnant woman, and change nothing | nothing to do |
| G5 | after entry she carries nothing but her clothes, and is dressed as she came | never touch `outfit` |
| OWN | yours | |

## 6. `REACH`: what only your kind knows how to bring on

`REACH = {name: fn(bed, her, t)}` with `name` an event word, a mode, an fx (`"hollow_peal"`) or `"verb:<verb>"`. The generic scenes run first; for
each name still missing the runner puts a `rested` woman in and calls `fn` before every real second of up to 90, `t` seconds
since she was put in. Change what a cause would change (her body, a line, a neighbour, a panel act), not the answer.

## 7. Reading a failure

    FAIL U2 body.energy moved -0.0612 in 1.00 gh; the row says -0.0400 a gh (off by -0.0212, allowed 0.0050)
    FAIL U2 med.hoarse moved +0.0300 in 1.00 gh; the row documents no such field (med={..., 'hoarse': {'in': 0.03}})
         again: FUZZ_SEED=1893321 python3 -B tests/test_hollow_kind.py --kind lung --only U2

## 8. `--world`

A real session (`app.App`, a new world, no language model), a small factory hive founded the F6 way with your kind live in it, the player walked to
the device; the hive's own prefill or the Cantor occupies it; one of its chores is done; its panel is opened and lives 30 real seconds; a
release sequence is completed as a player would. `w`: `.app .s .H .hive .dev .k .player .conn`, `.ticks(n)`, `.go(pos)`, `.panel(slot)`, `.act(...)`, `.women` (who the device
has held), `.log`. Until WP-30 lands a v2 hive in a real world still runs v1's beat: the run says which one it found.
Heavy lane, once, at the end: `hrun <id> heavy 900 tests/test_hollow_kind.py --kind <key> --world`.
