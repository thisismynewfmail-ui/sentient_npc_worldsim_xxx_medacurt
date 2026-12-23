# d3-tally notes (first builder, main machine, Dec 23 09:52 UTC). Read in code at f43b66c; NOTHING RUN, nothing committed.
State: reading done, design.md written from it, no draft file yet. `tree/` = plain copy of the worktree at f43b66c for trials (no git).

## Findings and traps (file: what)
- Nobody writes `hive["census"]`; economy.init_eco makes `{}`; panel.py reads it (`census_rows` 4540, `find` 4606, source `census`). Shape {band:{nid,col,deck,dev,pos,t,dim,silent}}, band = "<hive>/<nid>" (dev_maw.band_of).
- Bands: dev_maw.band_record writes med["band"], taken["band"], taken["mark"]=True (prefill manager 945/950, intake 1273/1276 - check gen 2). manager.escaped (1335) POPS med.band and removes her from captives: the vial must age by the census record, not by the band.
- alarm.raise_alarm(H,hive,why,lv,by,nid,pos,noise): False for a hidden player; by=None allowed. alien_mind._keeper (450): with `nid` he walks straight to her (all-knowing) -> for `missing` pass pos=last place, NO nid.
- panel._after_alarm raises Alarm.now at the DEVICE's place: `do_dim` must raise its own alarm at HER last place.
- client onFx reaches a device within 4 m of m.pos: send `hollow_missing` with pos AT THE SPINDLE; her place goes in the alarm.
- economy.sabotage "freeze:census:1" -> eco["freeze"]["census"] = thaw clock time; key "-" does nothing. take_loot("take:hive_band:1") takes from dev["tray"]["census"]. ECO.put(census) banks nothing: fill the tray directly.
- logistics.RIDES has no `census`: generic `collect` returns None for a tray of bands, but WP-23 adds a `collect` chore to every gen-2 kind with a tray, and test_hollow_castes2 --kind then FAILS on it ("done by") -> own `collect` method needed.
- tests/test_hollow_castes2.py --kind: each chore must be closed at a sound st0 machine, open when its `when` is written into dev/hive, and close when done; `unseen_h` done out of sight. So `when` must read values the fn itself clears.
- cantor.order(hive,{...}) returns the order or "an order stands"; eco["cantor"]["mv"] {nid:[t,kind]} = moves decided (source for st.sort).
- dev_cradle.shown(): any list difference counts as a move -> quantise st.c to 0.05 yourself. LESSONS 1: st0 = exactly the row keys.
- tests/hollowstand: World.get None, no entities.items (use getattr; bring your own stub in tests). Item `hive_band` exists only with the stubs. Inventory.same_kind compares every key but k,n: a band with band/nid/name stacks apart. Items at rest have `.rest`; gone after 1800 s.
- bmat.PROGRAM_FORMS: glassF only as 'mesh' -> 240 vials = ONE merged mesh on the drum; only the glows are an InstancedMesh (glow 'instc'). Program count 31 of 32: add none.
- `pose_tally.js`: the stub generator writes none for a fixture (poses_all.js says so) -> a dead module; my answer: do not create it, report as deviation.

## Conflicts between design files and my answer
- CLIENT 6.2 drum at z 1.1, r 0.85 against LAYOUT 4.6 (back wall at z +1.5; anchor (48,-14,61), footprint 3x3, 8 high): the drum would pierce the wall. LAYOUT wins: axis at z <= 0.6, use the height. Not measured in hive2 yet.
- `bands` loot: integration count 1 wins over CONTROLS min(2, spare).
- Row 727 `collect` (bands) against RIDES: see above.
- Tone of a hungry etc. woman: amber hungry>.6 / thirsty>.6 / cold (<36) / foul (hygiene <.35); red plasma<.12, hb<.08, plt<.1, fracture, bleeding, temp>38, failing; violet asleep/sedated; red>amber>violet>green. Out of the world body.* is unknown: read sm.med + failing only.
