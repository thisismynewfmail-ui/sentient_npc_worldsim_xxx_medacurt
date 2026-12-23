# WP-31, half two (fp/wp31r): doc delta

For the docs closer. Nothing in `docs/` is edited on this branch. Everything below is new text for `docs/testing.md` (its table and the paragraph after
it) and one sentence each for `docs/hollow.md` and `docs/README.md`; none of it replaces a sentence that stands there.

## 1. docs/testing.md

**A row in the table, after `test_hollow_panel_kind.py`** (or after `test_hollow_registry.py` while that one has none):

| Test | Time | Proves |
|---|---|---|
| `python tests/test_hollow_kind.py --kind <key>[,<key>] [--only U3,U8]` (`--live`, `--all`, `--world`, `--self-test`, `--list`) | ~@LIVE_CPU s of the processor for the live kinds (`--live`), 1-3 s for one; `--world` ~@WORLD | the generic suite every kind of the Hollow has to pass, and the kind's own checks (`tests/kinds/<key>.py`) after it. It reads the kind through its KindSpec row and the Kind hooks alone (nothing in the runner names a kind) and works on a stand-in factory hive with real people, the real `Devices`, economy, panel engine, logistics and captive mind: its class is registered over its bones and its `st0` gives exactly the row's keys (U1); over a game hour no field of her body or med moves but the documented ones, each at the documented rate, measured against a halted twin (U2); the weakest woman any gate lets in lives two game days at scale 20 with every cap held and nothing hurt (U3); every event word reaches her with its mode, feelings and memory (U4); her lines and words are written, by the suites that own those rules (MIND); what it makes are real things, counted and delivered, its effects drawn by a browser (U5); in every state each of the player's verbs is offered, does something, and is refused with nothing changed where it is not offered (U6); snapshot and panel keys never change (U7); 1200 s out of the world in one step equal 1200 steps of a second (U8); her record is read and written only at her session's end (U9); it makes and eats at the row's rates within 2 %, scaled by the hive's multipliers, nothing in SHED (U-E); at each of its stops, eased, or once a player's hand stopped it, nothing goes on with her and no act sets it on her again (U-S); every will flag changes what it does by the factor written (U-W); its chores open, are done by their caste, close, and get done unseen (U-C); every mode is reached (U-M); no touch on an intimate part (G1); a woman of 17.9, a man and a pregnant woman are refused (G4); she carries nothing but her clothes after entry and keeps them (G5). Every line is `ok`, `FAIL` with the field, how much it moved and what the row says, or `skip` with the reason; the seed is printed and `FUZZ_SEED=<n>` runs it again |

**After the table's paragraph on seeds** (or at the end of the page's part on the Hollow) add:

> **A kind's own checks.** `tests/kinds/<key>.py` holds what is the kind's alone: `checks(ctx)` returns `[(ok, what), ...]` (or records with
> `ctx.check` / `ctx.near`). `ctx.bed()` is a stand-in factory hive with one such machine in it and every multiplier of the economy at 1.0;
> `bed.fill("rested")` puts women in through the real door, `bed.run(secs)` lets clock seconds pass, `bed.line`, `bed.stock`, `bed.made`,
> `bed.act(verb)`, `bed.do(job)`, `bed.let_out(her, way)`, `bed.twin()` do and read the rest (the docstrings of `tests/kinds/__init__.py`). What only the
> kind knows how to bring on - a rare word, a mode, an effect, the woman its rate is about - it says in `REACH = {name: fn(bed, her, t)}`; a
> field or a good that goes on at a stop of the row on purpose, with the reason, in `GOES_ON`. `world(ctx, w)` runs in the real session of
> `--world`, after the generic scene.
>
> `--world` makes a real session without a language model, has a small factory hive founded by the overseer's own message (F6) with the kinds asked
> for live in it, and plays one scene for each: the block stands and there is room before it; somebody is in it, whom the founding or the
> Cantor put there; its panel stays open 30 real seconds while everything runs; one of its chores comes due and is done by the hive's own;
> the player walks away and back; she is let out through the panel and is free, no worse than before the act that freed her.
> `--keep <directory>` keeps the world (before its hive) for the next run of the same seed.
>
> `--self-test` proves the runner: for every check at least one broken copy of a kind (`tests/kinds/_broken.py`) has to turn it red in the words
> that name the fault while the unbroken one stays green, and copies that are out of the ordinary and right have to stay green;
> `--self-test --world` does the same for the scene of the real session. `--respec` writes `tests/kinds/specs.json` (the layout's own specs of
> every kind) again after the generator's tables changed.

**In the section on which suite to run after a change** (if the page has one): "a device kind: `test_hollow_kind.py --kind <key>`,
`test_hollow_panel_kind.py --kind <key>`, `test_hollow_minds2.py --kind <key>`; the wave gate: `test_hollow_kind.py --live` and `--live --world`".

## 2. docs/hollow.md

"Files", after the row of `kspec/`: `tests/kinds/` | one module a kind: what is the kind's alone, run by `tests/test_hollow_kind.py` after the checks every kind has
to pass ([testing.md](testing.md)).

## 3. docs/README.md

Nothing.
