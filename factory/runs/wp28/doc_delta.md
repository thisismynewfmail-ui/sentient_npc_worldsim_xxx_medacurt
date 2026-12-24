# WP-28 doc delta (plan 4.6) - for the I-E closer; nothing here is applied by the builder

Branch `fp/wp28`. Targets: `docs/hollow.md` (five places), `docs/testing.md` (one new row), `docs/hollow-kinds/carillon.md` (one sentence).
Line numbers are those of factory-next 90af7d5 (section 4: 3076f61c); every old text was found word for word in 3076f61c.

## 1. `docs/hollow.md`, "The safety layer", **The vital floor**: where the hard mark sends her (about line 599)

Old text:

```
**hard** she is let go to recovery (`Devices._let_out`): the nearest free Hush Cradle, else a free berth (its stasis
stops her clock; it needs the hive's power), else set down safely beside the device (`release(n, "floor")`). The
```

New text:

```
**hard** she is let go to recovery (`Devices._let_out`): moved on at once to the best free place that treats the failing
vital on her own deck within 24 m (`LET_OUT_R`; `recovery_places`: the kinds in `kindspec.recovery_for`'s order for that
vital, then the nearest - in a first hive the cradle, then a berth), else set down safely beside the device
(`release(n, "floor")`), `tended` there while a Keeper is sent for her ("Tended" below). The
```

## 2. The same section: what a hook may never do (about line 612)

Old text: `broken, no burn or infection, no organ harmed, no poison, no drink - nor kill: whatever it did past that is put back at`

New text:

```
broken nor leached under 0.6 (`dev_cradle.BONE_FLOOR`), no burn or infection, no organ harmed, no poison, no drink, no
pain in a part no device may touch - nor kill: whatever it did past that is put back at
```

## 3. The same section: three new paragraphs (anchor: after the paragraph **Failing.**, before **Fed workers.**)

```
**Tended.** The floor does not end at the device. A woman it lets out - or the hive's failing power, or the end of a
session nobody fetched her from - carries a light record, `n.d["tended"]` (mirrored on the index; read it with
`devices.tended(H, who)`): the vital, why, when, and the place a Keeper was last sent to take her to. It holds nobody: she
may get up and walk, and anyone may lead her away. While it stands no vital of hers goes past its hard mark (or past where
it was), no step of her body reaches a lethal line, the wounds she came out with are bound and held; within the hive's walls
her core is eased into the halls' band and her hunger and thirst under `FED_MAX`. A wound somebody gives her afterwards is
theirs, and bleeds. While her body fails, the hive is told to fetch her: an order for a Keeper (prio 3, `why` "failing") to
the best free place of recovery, on her own deck first, said again every 30 clock s, never dropped from under a Keeper on
his way; out of the world, where nobody sees it, she is there at once. The record ends in a place of recovery, in any
device, pen or stand once her body is clear, when she is out of the hive's hands, or at her death.

**One draw a game day.** Each machine that draws blood or plasma stops at its own mark, but none knows what another has
just taken. So the budget is on the woman (`kindspec.DRAW_RULE`, `drawn_today`): in a factory hive no kind of
`kindspec.draw_kinds()` - the frame, the Orrery, the Spinneret, the Thorn's press, the Bellows, the Bloom - takes her within
24 game hours of her last draw, whichever machine it was (`put` and `put_record` answer "drawn today"). The framework
stamps that hour itself (`med["draw_t"]`), whenever a kind's step raised her plasma, haemoglobin or platelet deficit, and
holds every med field a kind's row names to the row's cap.

**What labour breaks.** A factory hive works its captives as hard as it can mend them: while a Mending Arbour of its own is
live, whole, on and lit, the hours at a loom, a wheel, a tread wear the bones that carry them (`med["wear"]`), about one
crack in 600 labour hours, sooner in a spent or thin-boned woman - no dice. A forearm at a bench, a shin of one who walks:
closed, nothing bleeds. Her session ends, the hive is asked for a place that mends her (`failing:injury`: the Arbour, then a
cradle), and no labour takes her ("hurt") until it holds. `med["inj"]` = {part: how far it has knit}: 27 game hours in a niche
or free, 18 in a cradle, 6 in the Arbour. A bone broken elsewhere is taken down at the first look, and mends the same way.
```

## 4. `docs/hollow.md`, "Server internals", the `med` paragraph (about line 871 of factory-next 3076f61c)

Old text:

```
`med` (a captive's lasting body state, `n.d["med"]` mirrored to `sm["med"]`): `plasma` (deficit), `bone` (density;
`Body.bone` makes fractures likelier), `hush` (conditioning), `strain`, `hoarse`, `memgap` (the names the Memory Loom
```

New text (the paragraph goes on as it stands; after its last word, `voice`, comes the second block):

```
`med` (what the machines leave in a captive, `n.d["med"]` mirrored to `sm["med"]`): `plasma`, `hb`, `plt` (deficits: blood
plasma, haemoglobin, platelets), `bone` (density; `Body.bone` makes fractures likelier), `inj` (broken bones, how far knit),
`bound` (limbs whose wounds the Arbour dressed out of sight), `tone` (muscle, 0.8 as she is taken), `hush` (conditioning),
`calls` (the bells' patterns she knows), `titre` and `dose` (the Fever Thorn's course), `draw_t` (her last draw), `strain`,
`hoarse`, `memgap` (the names the Memory Loom
```

```
While they last, thin blood tires her (energy at most 1 - 0.6 `hb`) and few platelets let a wound bleed longer (x (1 + `plt`)).
```

## 5. `docs/hollow.md`, "What the kinds of the first hives do" (about line 1290)

Old text:

```
one-second steps. `med_drift` kinds (berth, frame, cocoon, cradle) move `med` themselves; for everyone else the hive's
beat lets the drain, the strain, the hoarseness and the hush fade (`dev_cradle.drift`: plasma -0.25, strain -0.2, hoarse
-0.2, hush -0.15, bone +0.05 a game day). Blood out of the world runs on a clock in `med` (`bl` the loss at `bl_t`, `bmax`,
```

New text:

```
one-second steps. `med_drift` kinds (berth, frame, cocoon, cradle) move `med` themselves; for everyone else the hive's
beat lets it all fade (`dev_cradle.drift`, a game day):

| | plasma | strain, hoarse | hb | plt | tone | hush | calls | titre | bone |
|---|---|---|---|---|---|---|---|---|---|
| out of a device | -0.25 | -0.2 | -0.06 | -0.25 | -0.05 (held still -0.1, at labour -0.02) | -0.35 | -0.35 each | -0.05 past its peak | +0.05 |
| in the cradle's vapour | -0.75 | -0.6 | -0.12 | -0.5 | -0.1 | +0.96 | kept | the same | +0.29 |

Free again, everything goes at the first line's rates and her muscle comes back (+0.2), reckoned in closed form from her release
whether anybody saw her or not (`dev_cradle.fade`): hush and calls are gone within three game days, the deficits within a week, a
titre within three. Taken again, it is reckoned up to that moment (`retaken`). Blood out of the world runs on a clock in `med` (`bl` the
loss at `bl_t`, `bmax`,
```

## 6. `docs/testing.md`: a new row after `tests/test_hollow_safety.py`

```
| `python tests/test_hollow_floor2.py [--seed n]` | ~30 s of CPU | the vital floor, recovery and what the machines leave behind (docs/hollow.md, "The safety layer"), on stand-in hives with real bodies and the real `Devices`; the seed is the date's and is printed. F-L every kind's ladder read from its row; F-Z thirteen bodies, from whole to nearly dead, two game days in each of the first 14 kinds at 40x and 200x, in the world, out of it at three beats, and back; F-R where a failing body goes; D1 a let-out woman nobody fetches for 12 game hours on a cold dark deck; D1D every Keeper busy; F-B every med field's recovery everywhere; D6 one draw a game day over days of a hive's own life; INJ what labour breaks and how it mends; BRUTE a kind whose code does the worst it can. **`--kind <key>` is every machine's floor gate**, live or not (also a list, `live`, `all`); `--only <section>`, `--profile`, `--full` (nightly), `--self-test` (each rule taken away must turn its check red). Each failure is one line with the command that shows it again |
```

## 7. `docs/hollow-kinds/carillon.md`, **Learning** (d3-carillon's file: its owner or the closer)

Old text:

```
game hour (0.02 beside a Consoler): `med.calls[pattern]`, 0..1. Anywhere else in the hive every pattern fades by 0.15 a game
day. Once she is free it goes faster, 0.35 a game day from the hour she got away (`settle`): after three days the bells are only
bells, even for somebody who knew them by heart. It is reckoned from the clock, so it makes no difference how long nobody saw her.
```

New text:

```
game hour (0.02 beside a Consoler): `med.calls[pattern]`, 0..1. Anywhere else, in the hive or free, every pattern fades by 0.35 a
game day (`dev_cradle.drift`, `fade`): after three days the bells are only bells, even for somebody who knew them by heart. It is
reckoned from the clock, so it makes no difference how long nobody saw her.
```
