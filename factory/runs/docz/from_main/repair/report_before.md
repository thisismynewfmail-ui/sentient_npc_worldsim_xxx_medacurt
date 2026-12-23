# DOCZ - the docs closer of phases I-A, I-B and I-C: report

Every merged package's doc delta is in the docs, except the parts that belong in files that are not mine (section 6). The
words suite passes. The registry suite's R-9 check passes; the suite itself is red here only on its two wall-clock limits
(section 2).

One step of the brief could not be done: `tools/hollow_docs.py` does not exist on this trunk or on any branch (looked again on
Dec 23 at 10:05), so there were no generated tables to paste (section 5).

Branch `fp/docz`, made from `factory` at 3756b6c, which has not moved since. Files changed: `docs/hollow.md`,
`docs/testing.md`, `docs/client.md`, `docs/README.md`, nothing else in the repository.

## 1. The commits

Thirteen, all signed, all with the two attribution lines:

| commit | subject |
|---|---|
| cff2924 | docs: the registry, the panel's maths, the v2 economy and the decided v1 kinds (deltas of WP-03 to WP-09, WP-15, WP-17 and the economy closer) |
| ed66190 | docs: the panel engine and its browser half, framework v2, the factory's plan message, the renderer manager and the crowd (deltas of WP-10 to WP-14, WP-18 to WP-20) |
| d9b3b77 | docs: every Hollow suite has its row (deltas of WP-10 to WP-14, WP-18, WP-19, WP-20 and the harrow-ship suite's hand-off) |
| 08d3878 | docs: the kinds table has one row a kind; the index names the Hollow's factory and its design set |
| 1b267d3 | docs: two small slips in the Hollow page |
| 17a9ecc | docs: the hive plan tool and the two shared test helpers |
| 05fa2d0 | docs: the browser file list opens as it did, and the panel suite's count is its own |
| 958feb7 | docs: what a hive's beat and a player's take can still do to each other |
| 83ef321 | docs: a hold's lasting harm is to her mind, never her skin |
| 86216be | docs: the safety suite's row says the same of the crown's harm |
| a1bce12 | docs: the lasting harm's sentence keeps the words a pending delta quotes |
| 8fdab6e | docs: the files table names every module of the Hollow |
| 31b4939 | docs: the allocator's time is judged on seven rounds, as its suite does |

`docs/hollow.md` went from 1,108 to 1,776 lines, `docs/client.md` from 817 to 1,056. `docs/testing.md` has 20 new rows and
13 changed ones.

I left out of the docs what says nothing to a reader: package ids, "[repair]" marks, patch paths, and most audit and design
section numbers. A pointer to the design chapter stays where a section rests on it.

## 2. Checks

All on this branch, with a load average of 28 to 47 on 4 cores. The words and registry suites ran on 8fdab6e, the last
commit that touches `docs/hollow.md`. The one after it corrects a number in `docs/testing.md`, which neither suite reads.

| check | on | result |
|---|---|---|
| `tests/test_hollow_words.py` | 8fdab6e | rc=0, 0 failures, 37 s |
| `tests/test_hollow_registry.py` (timed lane) | 8fdab6e | rc=1: 358 checks pass, among them R-9's ("the 32 documented hold.m modes are docs/hollow.md's (32)"); **2 wall-clock limits red**: R-11's fixtures 9.50 s (limit 1.5 s), the suite 17.67 s (limit 3 s) |
| R-9's other two conditions, by script (`out/docz/r9.py`) | 31b4939 | both hold |
| `tests/test_hollow_panel.py --unit` | 17a9ecc | rc=1: **1 timing limit red**; everything else passes |
| `tests/test_hollow_panel_client.py` | 05fa2d0 | rc=0 |
| `tests/test_hollow_factory_client.py` | 958feb7 | rc=0 |
| `tests/test_hollow_standins.py` | 958feb7 | rc=0 |
| `tests/test_hollow_biomech.py` | 08d3878 | rc=0 |
| `tests/test_hollow_logistics.py`, `test_hollow_econz.py`, `test_hollow_framework2.py`, `test_hollow_saves.py`, `tools/hivetwin.py --self-test` | cff2924 | rc=0 |
| `tests/test_hollow_economy.py`, `test_hollow_cantor2.py`, `test_hollow_background.py`, `test_hollow_panel_math.py` | cff2924 | rc=1, **only on timing limits**: each suite's own running time, and in `cantor2` also the two on the processor time of one decision |
| `owncheck.py` | 31b4939 | CLEAN, 4 files |

The branch changes no code, so the suites of the lower rows say whether the docs' rows are true, not whether the branch
broke something.

**The registry suite's two red lines** are "R-11's fixture hives run in under 1.5 s" and "the suite runs in under 3 s". My
last run measured both clocks: 19.1 s on the wall for 3.6 s of processor time, so it spent most of its time waiting for a
processor (load 42 on 4 cores). On a quiet machine the same code passed in 2.2 s
(`runs/trunk/logs/105324_29706_test_hollow_registry.log`) and 2.0 s
(`runs/mainline/logs/054537_11749_test_hollow_registry.log`). Today the same two lines are red in the other packages' runs I
looked at (`integ`, `wp18-rv`, `wp22-rv2`, `wp21b`). One run on a quiet machine should still confirm it on this branch.

**The other timing reds**: a values pass of the panel engine took 0.853 ms (limit 0.3 ms). One decision of the Cantor v2's
allocator took 3.5 and 3.2 ms of processor time (limit 3.0 ms). That second limit is red in most of today's runs of every
package, and passed with 2.0 to 2.8 ms in the runs of 19 December that I looked at, when the machine was quiet.

How the text itself was checked (scripts in `out/docz/`, none in the repository):

* Every sentence of every merged delta's new text was looked up in the docs (`cover.py`, `cover2.py`). Each one that is not
  there word for word was read. It is a rewording, or a later package replaced it, or it belongs in a file that is not mine.
* The names inside the 1,465 backticked tokens I added all exist in `sentient/`, `web/`, `tests/` or `tools/`
  (`idents.py`). Of the dotted names, 141 are defined where the docs say (`quals.py`); the other 42 I confirmed by hand
  as fields or style rules. The four pages have no broken link, and every table row has its header's number of cells.
* The vertex table in `docs/client.md` equals what `tests/test_hollow_biomech.py` prints. Two pairs it does not print
  (`vertebralArch 'v1'`, `ribArch 'v1'`) I derived from the printed ones.
* The numbers in all 33 rows of `docs/testing.md` that this branch wrote or changed were compared with what the suites print
  or with their code. Two were wrong and are corrected: the panel suite refuses 59 bad tables (the row said two dozen), and
  the allocator's time is judged on 7 rounds (the row said 5). For the suites I did not run I read the trunk's own logs, all
  newer than the last change of the test file.
* The constants the added text names with a value (`consts.py`), and the numbers of the ledger, allocator, logistics,
  background and panel sections, agree with the modules.
* Runs of mine that never started: `test_hollow_people.py` had waited 15 minutes for a slot behind other packages' runs when
  I stopped it, and with it `test_hollow_devices.py`, `test_hollow_ufo_client.py` and `test_hollow_lines.py`, which were to
  follow. Their rows were compared with the trunk's logs like the others.
* `lint.py` runs the words suite's own scan over all four pages, since the suite itself reads only `docs/hollow.md`. In
  the text I added to the other three it flags one word: "wetness" in the words suite's own row, which says that the
  suite looks for it.
* R-9 has three conditions, and today's suite checks one of them, the 32 modes. I checked the other two with a scratch script:
  the kinds table's 14 rows are the 14 `SPECS` keys (in the page's old order, not the registry's), and the `hold.k` table
  covers the pose of every kind that holds someone.

## 3. Every delta

"Applied" means the text stands, with small changes of wording at most. "Merged" means two or more packages wrote about the
same thing and one text now says it.

| delta | what became of it |
|---|---|
| WP-01 | no delta was written |
| WP-02 (factory-gen) | already in the docs, which it edited itself; checked part by part. Its hand-off for the `test_hollow_ufo.py` row was still open: applied. Its two hooks and logistics hand-offs came in through WP-13 and WP-15 |
| WP-03 | 1 (registry row): merged with WP-13's additions. 2 (`dump_kindspec.py` paragraph): applied, but after the rules for running the suite, because the line it names as its anchor is about the 18+ notice. 3, 4 (files table, "The KindSpec registry"): applied |
| WP-04 | 1-4 applied; the browser file list is merged with WP-07, 08, 12, 18 and 19. 5 (rows for `errata.md`): **skipped, not my file** |
| WP-05 | applied where econz does not replace it: the text on power, the reserve, the lines and the stocks is econz's. The stubs' table row is WP-17's |
| WP-06 | applied; "the Cantor of a v2 hive decides" became "not called yet" |
| WP-07 | the file list and the Devices bullet: merged into WP-12's and WP-18's later texts; its three modules are under "The kinds' modules". Row `test_hollow_devices.py`: applied, with WP-18's addition |
| WP-08 | 1-15 and 17-22 applied, except where WP-09 (the Maw, the Memory Loom, the Echo Cistern) or WP-14 (the band at her release) wrote later. "No mark on her skin" became "No lasting mark on her skin": where no Maw stands the Keepers still set a painless glyph that fades. 16 (`docs/npc-mind.md`): **skipped, not my file** |
| WP-09 | applied; "thighs" in the people row became "upper legs", a word on the content lists. Its allow-list lines are not docs |
| WP-10 | replaced by WP-10b where both wrote; the Checks bullet and the two testing rows are merged with WP-10b's and WP-19's |
| WP-10b | applied; the part library's long bullet is split into paragraphs. "Wet surfaces" and "wet core" became "materials v2" and "a crisp bright core" |
| WP-11 | applied as "Panel v2's engine", saying that it is not wired into the game yet and what the game sends today |
| WP-12 | applied; its Devices text is a bullet of its own ("The device panel"), because WP-18 rewrote the Devices bullet later. Its note on the order lock's glyphs is in `docs/hollow.md` |
| WP-13 + WP-20 | applied; the tile paragraph says that `lk` and `g` do not go out yet |
| WP-14 | the tracked copy (`docs/factory-build/runs/wp14/doc_delta.md`) applied; the scratch copy also describes the unmerged wp14-r2. "Builds every one of the 33 kinds" became "the plan places ...; a device is made only for a kind the game has". Its sentence on fast travel follows the trunk's later fix 4ac9485 |
| WP-15 | applied, with the text of its post-merge fix. "TRAY_MAX by resource" became "what the kind's row `tray` allows": `TRAY_MAX` is the loom's own constant. "The beat's draws never race a take" is narrowed to takes made after `after_beat`: the unmerged wp15r3 found the claim too strong, and the code here agrees |
| WP-17 (+ 17b) | applied where econz does not replace it (the cadences, the equivalence, the background row's limits). Its note on the saved fields is in "Persistence" |
| WP-18 | applied; the Devices bullet is three bullets now. Its CLIENT amendments: **skipped, not my files** |
| WP-19 | applied; "legs apart" in the people row became "outside the envelope" |
| econz | applied |

Not merged into the trunk, so **not applied**: wp14-r2, wp14r3, wp15r3, wp16, wp21a, wp22, wp24, wp25, wp26, wp27, v1img.

### Where packages wrote the same text

The later package's text stands.

| text | who wrote | what stands |
|---|---|---|
| the Maw, the Memory Loom, the Echo Cistern | WP-08, WP-09, WP-18 | WP-09 for the models and the pose, WP-18 for the halo's size and place, WP-08 for the rest |
| the hive's people: what is left on her skin | WP-08, WP-14 | WP-14 |
| the ledger, the background | WP-05, WP-17, econz | econz |
| the part library and materials | WP-10, WP-10b | WP-10b, with one vertex table for both |
| the Devices bullet | WP-07, WP-12, WP-18 | WP-18, with WP-07's modules and WP-12's panel beside it |
| the browser file list | WP-04, 07, 08, 12, 18, 19 | one list with all of them |
| the registry row | WP-03, WP-13 | WP-13's checks added to WP-03's |

## 4. Text no delta gave

* Rows in `docs/testing.md` for two suites that had none, from their own docstrings: the words suite and
  `test_hollow_capsule_place.py`. The second one is red on main too, on one check ("pinned exactly where the device holds
  her"); its row says what the suite checks.
* The kinds table: the skin vat, the rest niche and the dais shared a row and have one each now.
* The files table: rows for `cantor.py`, `holds.py`, `gallery.py` and `hooks.py`, which never had one. Both file lists of the
  page name every module of `sentient/hollow/` and `web/js/hollow/` now (the `dev_*.py` ones as a group).
* "Not wired yet" sentences wherever a delta describes something no code calls today. Each was checked in the code at
  3756b6c.
* A paragraph on `tools/hive_plans.py` and one on the test helpers `tests/hollowstand.py` and `tests/hivewalk.py`.
* A bullet on map markers and journeys inside a hive (the trunk's travel fix has no delta).
* Where the page described the act, "strip" became "her pockets"; the code's own names stay. What a hold leaves
  (`hollow_scar`) is said to be on her mind and not on her skin.
* `docs/README.md`: the Hollow's row (fourteen machines, the three-deck hives, the registry, the ledger, a link to the design
  set) and the browser's row.

## 5. Deviations from the brief

1. **No generated tables.** `tools/hollow_docs.py` is WP-31's to build and does not exist yet. WP-31's pages for the 33 new
   kinds (`docs/hollow-kinds/`) are on its own branch since this morning (`fp/wp31s`, 162b2b1), not on this trunk. The
   hand-written kinds table already meets what R-9 will compare for the fourteen kinds of today.
2. **R-9 runs only in part.** Its two table checks come with WP-31. I checked them by script instead (section 2).
3. **Thirteen commits, where the brief says "one or a few".** The first two carry the text of the deltas, the third the
   testing rows; the others are small follow-ups. I did not squash them: a copy of the branch at 08d3878 is already on the
   remote. I did not push it.
4. **Text beyond the deltas** (section 4).
5. **`tests/test_hollow_shaders.py` was not run**: it needs the browser lane. Its row was compared with the trunk's green
   log of 19 December (31 programs, 67 parts, 14 kinds).

## 6. For others (nothing here was edited)

`doc_delta.md` beside this report has the details: the text for other files, who must change which "not yet" sentence, and
what each unmerged delta will find in the docs.

* **Text still to go into other files**: `docs/npc-mind.md` (WP-08's section 16), `errata.md` (WP-04's section 5) and
  `client_arch.md` (WP-18's CLIENT amendments, two of them marked for the coordinator's decision).
* **`tests/data/words_allow.txt`**: four entries match nothing any more (lines 347, 349, 353, 355). One line is still let
  through as v1 residue, in `sentient/hollow/dev_berth.py`.
* **When something is wired, its "not yet" sentence must go.** The list by package is in `doc_delta.md` section 2.
* **Unmerged deltas**: nearly all their anchors still stand. The exceptions are in `doc_delta.md` section 3; the main one is
  that wp14-r2's four changes must go in before wp14r3's.
* **v1 residues in code that is not mine**: nothing in the browser draws the snapshot's `band` yet; `tether.js` hangs the
  Memory Loom's filaments from a fixed ring and does not ask `haloOf`; where no Maw stands the Keepers still set a glyph on
  her hand (`alien_actions._maw`).
* **Suites outside the Hollow without a row**: `test_admin_inventory.py`, `test_admin_inventory_browser.py`,
  `test_structures_v2.py`, `test_world_v2.py`.
