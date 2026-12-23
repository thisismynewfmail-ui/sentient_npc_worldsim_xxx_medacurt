# d6-mindseye: verdict, server side and mind: FAIL

Branch fp/d6-mindseye at 8d9df73. Probes: verify/p1.py to p7.py.

## Findings

### 1. (boundary) A player's verb starts the headache again, and exposure() hides it from the monitor. When the plan is whole and the tray is full nothing is asked of her; `smear` (sabotage) or `slate` (loot) unblocks the slab and she is drawn from for the rest of her session. decisions.md boundary 6 and audit F1(5) (I-CARE, every class) forbid it.

- Evidence: verify/p4.py, belts standing (torque 0): untouched 0.0 -> 0.0; after smear 0.0 -> 0.178; after slate 0.0 -> 0.178. p1.py, 2.5 gh: untouched 0.0, smear 0.298, slate 0.298. p6.py against bed.twin(): smear worse in 1 of 3 cases, slate in 1 of 3 (0.33 and 0.29 against 0.0); rest, whiskers, bend, root and cool never. In the blocked state exposure says head 0.35 and what happens is 0.0: sentient/hollow/dev_mindseye.py exposure() takes 'the tray as empty and the slab as never idle ... so neither can raise it', and the table has procedure=(), so devices.MONOTONE stays empty.
- Fix: Make exposure() tell the truth (0 while blocked() for as long as it is). Then make the two verbs harmless: a smear or a taken slate in the blocked state must not set her to work again before her session ends (for example keep the slab quiet to her end_t, work resuming with the next woman or when the hive's own belts empty the tray), and declare the working state in `procedure`. Add the twin comparison to tests/kinds/mindseye.py.

### 2. (bug) The row's stop (energy < 0.25) is never applied: a worn-out woman goes on being drawn from until the Cantor moves her or the 3 hours end.

- Evidence: kspec stops=[[["body.energy","<",0.25]]]; no code in sentient/hollow/dev_mindseye.py reads energy, and the framework does not enforce `stops` (devkit 01_server.md table row 18, LESSONS 7). verify/p4.py: energy pinned at 0.24 and at 0.1 for two game hours: drew 0.304 of a design and the headache went 0.01 -> 0.25, the same as at energy 0.9.
- Fix: Apply the stop in the kind: eco_units/work/exposure/vals read as nothing asked of her while energy < 0.25 (her place's own flag; `ah['ease']` is cleared by _floor), and show it on the panel. Add a check.

### 3. (bug) Her craft is lost out of the world, and stays lost when she comes back: the rate is short of the plan's x (1 + 0.3 craft).

- Evidence: craft is written only in on_enter, which never runs for a woman put in out of the world. verify/p1.py, mind 0.5, crafting 0.9, one game hour: near 0.1905 of a design, far 0.1500. p3.py: put in far, then in the world for 20 s: proc.s craft still 0.0 while n.skills crafting is 0.9.
- Fix: Refresh the place's craft in tick/catch_up whenever n is there. For a woman never seen in the world the index has no skills (npcs._summary), so use what the hive does know, or write in the page that craft counts only once she has been in the world.

### 4. (bug) Two inputs of her mind's scores do not exist: `craft` (the design's 0.2 x craft in `flaw`, ECONOMY 7.2) is always 0, and `head` always falls back to body.pain x 3.

- Evidence: verify/p7.py: in scores() 'craft' in c is False and 'head' in c is False with crafting 1.0 (captive_mind._context has neither; MindSpec `context` takes med fields only). sentient/hollow/dev_mindseye.py scores(): c.get("craft", 0.0), c.get("head", c["pain"] * 3.0).
- Fix: Put her craft and her head pain where scores() can read them (feel() has n and cm; or publish them from tick into the hold), and check that crafting raises the flaw score.

### 5. (bug) Taking a false slate does not take its flaw away: the next, sound slate gives its machine the fault.

- Evidence: verify/p1.py: bent slate finished, act('slate') ok, tray 0, eco.growth.flaws still [{'by': 'w0', ...}]; the next GR.upgrade sets dev.flaw = {'t': 7870.7, 'by': 'w0'}. The page says 'the next machine built or upgraded from a false slate has a fault'.
- Fix: Remember in proc that the slate in the tray is a false one and which flaws entry is its own; do_slate removes that entry. Add a check.

### 6. (bug) The kind's `collect` breaks the castes' contract (wp23/interface.md section 2): it stores the goods itself and returns True, so chores.do answers False (chore not done, not counted).

- Evidence: fp/wp23 merged with the branch in scratch, tests/test_hollow_castes2.py --kind mindseye --unit: 'FAIL mindseye/collect: done by a drone of the hive (False)'. chores._collect hands the kind's True to _goods_in and then finds an empty tray.
- Fix: Drop the own collect() and its row (the interface and devkit 03_economy.md say the framework gives `collect` to every kind with a tray), or return LG.collect's bundle without storing it.

### 7. (boundary) A wet cloth on her: the cool verb's answer is 'The damp cloth comes away warm.'; the smear event's feeling says 'ran like wet ink'.

- Evidence: sentient/hollow/klines/mindseye.py DONE[('mindseye','cool')] and kspec/mindseye.py events.smear. The brief's boundary is 'nothing wet'; LESSONS 15 lists wet/damp among the refused words. test_hollow_lines.py does not scan DONE or the event texts, so it stays green.
- Fix: A cool, dry thing (a cool stone or bone plate) and 'ran like chalk'; reconsider draws={'water': 0.05} with it.

### 8. (minor) The player's bent line is recorded as the captive's own flaw, and with nobody there as the last woman's or as 'lathe'.

- Evidence: verify/p3.py: her will flaw 0.0, player bends; when the fault surfaces hive.notes = {'w0': {'flaw': 1}}, which halves her Lathe fit (alloc.ANSWERS). p1.py: with no woman ever in it proc.by = 'lathe', a non-captive id that growth would write into hive.notes. Audit F1(1) asks for true attribution.
- Fix: Mark a slate that the player bent as the player's and do not name her; ask growth's owner (needs.md) to skip notes for an id that is no captive.

### 9. (minor) Panel and tile can say what is not so: the drawing's subject goes stale, and the shelf reads 'none' while she draws.

- Evidence: verify/p5.py: an upgrade planned during the drawing leaves proc.what {'k': 'loom', 'dev': None} while _next gives {'dev': 'h1:loom:2'} (what is chosen only when a slate drops). 'She draws from: none' stands beside pace 0.152 when the belts feed tools from the hoard. The head meter shows the machine's own ache (0.12) when her head pain is 0.4.
- Fix: Choose `what` again when the plan changes (at least before the first line); say 'the hoard, by the belts'; let the meter read her real head pain when she is in the world.

### 10. (minor) Some junk values in the saved proc stop the machine's work for good.

- Evidence: verify/p2.py: proc.what a string or a number, bare_t a string, halt_t None or a string make work() raise at every beat; hist a string raises when a design finishes; hist with a non-dict or an unhashable k makes vals() raise (the panel goes blind). NaN and out-of-range numbers, the dial and the tray are handled.
- Fix: Read what/hist/bare_t/halt_t through small typed readers, as look() does for s.

### 11. (minor) The chore gates cannot bring `apply` about, and two suites that the Lathe turns redder were not reported.

- Evidence: The newest runner (wp31r d01ac2e): 'FAIL U-C apply: open, and its wright cannot do it'; castes2: three apply lines (both set proc.plan without a planned upgrade). On the merged tree test_hollow_safety.py fails 'mindseye: nothing undeclared ... reaches it' (only st.clue, written when the panel opens) and test_hollow_creative.py fails 'I-ALARM creative' (it frees without lifting the whiskers); neither line fails on factory-next (safety has other failures there).
- Fix: Add REACH['chore:apply'] (a real upgrade in growth.up, a design, a plate). Put the two suite assumptions (clue, two-step release) into needs.md with their fixes.

## Checked and right

- 3 commits, all signed, right attribution; owncheck CLEAN (7 files); clean merge with factory-next 66dabc8
- Near rate with mind, craft and light; one tool a design from hoard or shelf; no tool, no drawing, no ache
- Headache 0.12 a game hour, capped at 0.35, eases when idle; same numbers for 150 s in 1, 5, 150 or 1500 far steps (no ledger)
- Rest, whiskers and the dial only lower; the dial cannot be raised; end_t never rises in 12 random walks
- Overload refused while she is held; hive levers refused to the player; the root stops it until a hive hand restarts it
- Release leaves her head pain no worse; her place's record is cleared; a second cool is allowed, a third refused
- Near false share follows her will, 0.05 out of the world; a flaw is a machine's fault 2 to 5 days later
- Lines, thoughts and persona read in full: a named adult, clothed, neutral; nothing sexual or reproductive; no harm verb
- Creative mode: the root sabotage works and raises no alarm, no record, no noise

## Suites

- **test_hollow_kind.py --kind mindseye (wp31r d01ac2e over the merged tree; seeds 0, 7, 101)**: RED, the same 7 lines each seed (134 ok). Runner: U2 cannot read head_pain; U5 x2 takes the record key hollow_where for an fx; U6 x2 is st.clue. Not judged real: U-E designs 0 (its bed never empties the one-slate tray; I measured slates at hours 8, 17, 25). Kind's file: U-C apply
- **test_hollow_controls_fuzz.py --kinds mindseye (seeds 11, 222, 3333 and the day's)**: walks pass; RED by the 4 known suite failures (F-8, S4 with ECO._fail); factory-next has 5. S4 judged 0 verbs, so I-CARE was tested only by my probes
- **lines, words, devices, registry, economy, panel --kind, panel_math, saves, tools**: pass, on the merged tree and on factory-next
- **test_hollow_cantor2.py --kind mindseye (timed)**: pass on both
- **test_hollow_minds2.py, test_hollow_captive_mind.py (--no-world)**: RED by one each (no factory kind live; flaw and strain unreached); factory-next passes: suite assumptions, as the builder said
- **test_hollow_safety.py, test_hollow_creative.py**: RED by one Lathe line each that factory-next does not have (last finding); safety's other extra line ('logged once') was not traced
- **test_hollow_growth.py**: RED on both; one line more with the Lathe live (U6, counts stubs)
- **test_hollow_background.py, test_hollow_logistics.py, test_hollow_framework2.py**: RED on both; the extra lines are timings; framework2 fails the same line on each
- **test_hollow_castes2.py --kind mindseye --unit (fp/wp23 merged in scratch)**: RED: apply x3, collect x1
- **test_hollow_floor2.py; runner --world**: NOT RUN: the first is not on the wp28 branch here; the second I did not start
- **own probes verify/p1.py to p7.py**: see findings

## Notes

Server side and mind only. Suites ran on scratch copies of the branch merged with factory-next 66dabc8, and of factory-next alone. Growth, safety and creative ran their own worlds, but the Lathe's rates, chores and mind were judged on stand-in hives, not in a whole hive. The far-step check leaves the ledger out. My random walks (p2, p6) sent the dial in a wrong form, so they did not test it; p6 checks it directly, and the fuzz walks drive it. For the coordinator: the runner needs head_pain in marks(), hollow_where left out of the fx names, st.clue allowed for, and a tray carried away in U-E.
