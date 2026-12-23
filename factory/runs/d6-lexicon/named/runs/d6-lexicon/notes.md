# Finished 2026-12-23: row live, branch fp/d6-lexicon; see report.md

# d6-lexicon (WP-D6.3 Lexicon Well): the builder's notes

(A builder on the main machine wrote these from 09:10 UTC Dec 23; if you take the package over on another machine, read this first, check what you rely on.)

## Checklist
- [x] coordinator notes, EARLY_START, COMMON, LESSONS (to 09:23), plan 0-0.4, 2.0, D6.3, 4, 5, 9, decisions, integration rows, audit findings, selection, controls 4.1.10, client_arch 6.10 + 0-3, economy_minds rows, layout 4.3
- [x] server code read: devices, panel, panel_text, panel_math, kindspec, economy, logistics (hoard), captive_mind, klines, dev_echo, dev_cradle, dev_basic, wp21b's dev_frame (the best worked panel), demo economy, wp31r interface
- [x] client code read: kinds_common (done), biomech signatures (done), devices.js kinds (loom done), bmat, poses, gallery tools
- [x] design.md
- [x] draft/ : kspec row -> dev (procedure, bg/work) -> panel -> klines -> tests/kinds -> kind js -> pose js -> page
- [x] stubs landed: `git merge --ff-only factory-next`, drafts laid over, signed commits step by step
- [x] unit checks -> gallery sheets read, iterated -> live=True -> acceptance through hrun -> owncheck -> report.md, doc_delta.md, needs.md, builder_report.json

## The facts of the kind, in one place
- block 494 `hdev_lexicon` "Lexicon Well", shape chair, rgb (170,160,140), light 4; deck (1,), hall atelier, tier C, slots 1, pose lexicon, alien ("Ithaex-Venn", "the well of words"); st keys `it rt q salt`, all step 0
- layout (hive2/deck1.py:131): anchor (56,-14,10) facing WEST, stand (54,-14,10), dev["chute"] = [56,-9,10] on the record only (not in the tile's g); fp x 55..57, y -14..-10, z 10. The Vault Hall's mezzanine slab is cell y -9 over x 54..58: its
  underside is 5.0 m over the floor, its top 6.0 m (CLIENT 6.10's "ceiling y 3.2" is older than the layout). Wall x 58 behind her; world x 57 (model z +0.5..+1.5) is free for the organism's root
- economy: draw 0.01, idle 0, shed 1; makes lexicon 0.08 a gh + food/tools/medicine/money (routed, by number); eats hoard 10; LG.ROUTE_LEXICON = 10 a gh; ECO.learn(hive, "lexicon", q, sub=town)
- session cap 3 gh, exit 3 gh or hoarse >= 0.6 -> shelfward (rest); entry rested, hoarse < 0.3, her town known; med hoarse +0.08/gh cap 0.6; touches l_forearm, r_forearm 0.12; body fed, warmth 0.9, exertion 0.05, temp (35.9, 37.7), seated
- mind: answer / lie / silent / endure / hoarse; flags lie (bg 0.1), silence (bg 0.15); reads: gain x (1 - 0.7 silence), lexicon_lie[town] share; event item (watch 3)

## Traps found while reading (server)
- `LG.take(hive, "hoard", n)` pops the OLDEST thing, i.e. bait already sorted: to lift the oldest UNSORTED things by identity use `_hoard_pop(hive, pred(item, index), n, out)` with index >= eco["logi"]["sorted"] (private: needs.md asks for a public one)
- `LG.hoard_route(hive, n, by)` always starts at the oldest unsorted: to route exactly the thing she named, lay it at vault_q[eco["logi"]["sorted"]] and route it["n"] items in the same call; bait stays, sorted
- `ECO.stock_of(hive, "hoard")` is 0 for ever (the hoard is not in eco["stock"]); a chore's needs {"hoard": n} can never be met: test LG.stock_items(hive, "hoard") in the chore's own fn
- `Devices.work` is NOT cut at her session's end (only `bg` is): work() must stop her part at ah["end_t"] itself, or a 1200 s step makes more than 1200 one-second steps
- `stale:lexicon` lowers every town 0.08, not the last hour's words; nothing decays study.lexicon by the day; nothing reads study.lexicon or a lie share yet (town_watch, lures) -> needs.md
- hoard loot: `take:hoard` takes everything in dev["proc"]["items"] and tags the hoard; do_take must hand back Done(items=[...]) by identity
- captive_mind: `spoke(H, n, now)` for every voiced answer; `H.devices.say_at(D, dev_id, name, key, t)` keeps the last 8 for the panel
- chores: `needs` are resources only; validators want every row field of a strict (live) row; `makes` may carry `_how` (a method name)

## Where things are
- the per-kind runner's interface: runs/wp31r/interface.md; demos: runs/devkit/demo/{economy,panel,mind,client,look}
- the best worked v2 panel: worktree fp-wp21b, sentient/hollow/dev_frame.py
Repair 1 finished; see report.md, repair_report.json
