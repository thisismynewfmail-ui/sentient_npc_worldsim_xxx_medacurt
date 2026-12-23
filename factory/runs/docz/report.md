# DOCZ - the docs closer of phases I-A, I-B and I-C: report

Branch `fp/docz`, made from `factory` at 3756b6c (the trunk has not moved since). Files changed: `docs/hollow.md`,
`docs/testing.md`, `docs/client.md`, `docs/README.md` - nothing else in the repository.

## 1. What is on the branch

@@COMMITS@@

`docs/hollow.md` grew from 1,090 to about 1,770 lines, `docs/client.md` by about 250, `docs/testing.md` by 21 rows.

In the docs I left out package ids, "[repair]" marks, patch paths and audit or design section numbers that say nothing to
a reader (a pointer to the design chapter stays where a section rests on it). No model names.

## 2. Checks

@@CHECKS@@

The trunk's own state: the registry suite passes in 3 s on a quiet machine (`trunk`, `mainline`, `wp24-v` and others in
`runs/*/logs/summary.txt`). Today its two wall-clock limits fail for everyone: at the time of my run `integ` had 17.1 s,
`wp18-rv` 13.9 s and `wp22-rv2` 12.6 s with the same two lines. So I read those reds as load, not as something the docs
did; a run on a quiet machine should confirm it.

How I checked the text itself (scripts in `out/docz/`, none in the repository):

* `cover.py` / `cover2.py`: every sentence of every merged delta's new text, looked up in the docs. Each one that is not
  there word for word was read and is a rewording, something a later package replaced, or a row for a file that is not
  mine (section 3).
* `idents.py`: the names inside the 1,437 backticked tokens I added all exist in `sentient/`, `web/`, `tests/` or
  `tools/`. `quals.py`: 139 `module.name` pairs are defined where the docs say; the other 42 are fields, not modules, and
  I looked up the ones it could not place.
* The vertex table of `docs/client.md` against what `tests/test_hollow_biomech.py` prints: every pair equal. Two pairs are
  not printed (`vertebralArch 'v1'`, `ribArch 'v1'`); they equal the printed counts plus the printed `vertebra 'v1'`
  difference (13 and 7 vertices a vertebra).
* `lint.py`: the words suite's own scan of the page; and the same scan over the text I added to the two pages the suite
  does not read (no rule word but "wetness", in the sentence that says the suite looks for it).
* R-9's three conditions, by hand since only one is in the suite today: the kinds table's 14 rows equal the 14 `SPECS`
  keys; the `hold.k` table covers the poses of every kind that holds someone; the 32 modes are the suite's.

## 3. Every delta

"Applied" means its text stands, with small changes of wording at most. "Merged" means two or more packages wrote about
the same thing and one text says it.

| delta | what became of it |
|---|---|
| WP-01 | no delta was written |
| WP-02 (factory-gen) | already in the docs (it edited them itself): checked part by part. Its hand-off for the `test_hollow_ufo.py` row was still open: applied. Its two hooks/logistics hand-offs came in through WP-13 and WP-15 |
| WP-03 | 1 (registry row): merged with WP-13's tail. 2 (`dump_kindspec.py` paragraph): applied, but after the rules for running the suite - the place it names is about the 18+ notice. 3, 4 (files table, "The KindSpec registry"): applied |
| WP-04 | 1-4 applied; the browser file list merged with WP-07, 08, 12, 18 and 19. 5 (rows for `errata.md`): **skipped, not my file** (section 6) |
| WP-05 | applied where econz does not replace it: the power, reserve, lines and stocks text is econz's. The table row of the stubs was replaced by WP-17's |
| WP-06 | applied; "the Cantor of a v2 hive decides" became "not called yet" |
| WP-07 | files list and Devices bullet: merged into WP-12's and WP-18's later texts; its three modules are described under "The kinds' modules". Row `test_hollow_devices.py`: applied, with WP-18's addition |
| WP-08 | 1-15, 17-22 applied, except where WP-09 (the Maw, the Memory Loom, the Echo Cistern's words) and WP-14 (the band at her release) wrote later. 16 (`docs/npc-mind.md`): **skipped, not my file** (section 6) |
| WP-09 | applied; "thighs" in the people row became "upper legs" (a word on the content lists) |
| WP-10 | replaced by WP-10b where both wrote; the Checks bullet and the two testing rows merged with WP-10b's and WP-19's |
| WP-10b | applied; the part library's long bullet is split into five paragraphs; "wet surfaces" and "wet core" became "materials v2" and "a crisp bright core" |
| WP-11 | applied as "Panel v2's engine", with "not wired into the game yet" and what the game sends today |
| WP-12 | applied; its Devices bullet became a bullet of its own ("The device panel"), since WP-18 rewrote the Devices bullet later. Its note on the order lock's glyphs is carried into `docs/hollow.md` |
| WP-13 + WP-20 | applied; the tile paragraph says plainly that `lk` and `g` do not go out yet |
| WP-14 | the tracked copy `docs/factory-build/runs/wp14/doc_delta.md` (the scratch copy also describes the unmerged wp14-r2). Applied. "Builds every one of the 33 kinds" became "the plan places ...; a device is made only for a kind the game has". Its sentence on fast travel follows the trunk's later fix 4ac9485 (a companion under 18 is set down at the gate spot) |
| WP-15 | applied (with the post-merge fix's text); "TRAY_MAX by resource" became "what the kind's row `tray` allows" (`TRAY_MAX` is the loom's own constant) |
| WP-17 (+ 17b) | applied where econz does not replace it (the cadences, the equivalence, the background row's limits). Its note on the saved fields is in Persistence |
| WP-18 | applied; the Devices bullet is three bullets (the entry, a frame, the modules). Its CLIENT amendments: **skipped, not my files** (section 6) |
| WP-19 | applied; "legs apart" in the people row became "outside the envelope" |
| econz | applied |

Not merged into the trunk, so **not applied**: wp14-r2, wp14r3, wp15r3, wp16, wp21a, wp22, wp24, wp25, wp26, wp27, v1img.

### Where two packages wrote the same text

| text | who wrote | what stands |
|---|---|---|
| the Maw, the Memory Loom, the Echo Cistern | WP-08, WP-09, WP-18 | WP-09 for the models and the pose, WP-18 for the halo's size and place, WP-08 for the rest |
| the hive's people: what is left on her skin | WP-08, WP-14 | WP-14 |
| the ledger, the background | WP-05, WP-17, econz | econz |
| the part library and materials | WP-10, WP-10b | WP-10b; the two vertex tables are one |
| the Devices bullet | WP-07, WP-12, WP-18 | WP-18, with WP-07's modules and WP-12's panel beside it |
| the browser file list | WP-04, 07, 08, 12, 18, 19 | one list with all of them |
| the registry row | WP-03, WP-13 | WP-13's checks added to WP-03's |

## 4. Text no delta gave

* Rows in `docs/testing.md` for two suites that had none: the words suite and `test_hollow_capsule_place.py`, from their
  own docstrings.
* The kinds table: the skin vat, the rest niche and the dais get a row each (they shared one), so that the rows are the
  registry's kinds one to one.
* "Not wired yet" sentences wherever a delta describes something no code calls today. Each was checked in the code at
  3756b6c: the v2 beat, ledger, allocator and logistics; the panel engine and `free_panel`; `lk` / `g` on the tile; the
  plan, bud and levels messages in the browser; growth, `place_blocks` and `send_bud`; the pick and deck hooks; the part
  library in the kinds of today; `stepTone` and `stepSheen`.
* One paragraph each on `tools/hive_plans.py` and on the shared test helpers `tests/hollowstand.py` and
  `tests/hivewalk.py`, which no delta mentions; the plan tool was run first.
* One bullet on map markers and journeys inside a hive (the trunk's travel fix has no delta).
* "Strip" became "her pockets" where the page described the act (the code's own names stay).
* `docs/README.md`: the Hollow's row (fourteen machines, the three-deck hives, the registry, the ledger, a link to the
  design set) and the browser's row.

## 5. Deviations from the brief

1. **The generated tables were not made.** `tools/hollow_docs.py` does not exist on this trunk or on any branch: WP-31
   builds it (plan 4.6, section on WP-31), and with it `docs/hollow-kinds/`. The hand-written kinds table already meets
   what R-9 will compare.
2. **R-9 runs only in part.** The suite checks the 32 modes; the two table checks come with WP-31. I checked them by hand
   (section 2).
3. **The commits.** The brief allows "one or a few"; there are @@NCOMMITS@@: three carry the deltas, the rest are small
   follow-ups.

## 6. For others (nothing here was edited)

* **`docs/npc-mind.md`**: WP-08's bullet for "The NPC Display Stand" (its section 16) still has to go in.
* **`docs/factory-design/design/errata.md`**: WP-04's section 5 rows. **`client_arch.md`**: WP-18's amendments (CLIENT
  3.1, 0.4 / 3.8, 11.1 #4), two of them marked for the coordinator's decision.
* **`tests/data/words_allow.txt`**: the words suite names four entries that match nothing any more (lines 347, 349, 353,
  355; the last, `docs/hollow.md | strip her | ...`, is stale since WP-08's text went in). One line is still let through as
  v1 residue: `sentient/hollow/dev_berth.py:6`.
* **Whoever wires a thing must delete its "not yet" sentence** in the docs: WP-21 (the panel, the tile), WP-22 and WP-30
  (the beat, ledger, allocator, logistics), WP-25 (decks, the plan message, the living-hall uniforms' skip in the shaders
  row), WP-26 (person.js), WP-31 (the kinds). `grep -nE "yet|not wired|no browser code" docs/hollow.md docs/client.md`
  finds them.
* **The unmerged deltas' anchors.** Three texts changed shape: the client page's Devices bullet is split in three, the
  part library bullet into paragraphs, and "The device panel" has the engine and the browser half as separate parts.
  "Browser, `web/js/hollow/`" still opens the browser file list, but the colon now follows a pointer to the client page.
* **WP-31, when it generates the kinds table:** today's rows are the registry's keys in the order of the block ids.
* **v1 residues seen while checking, in code that is not mine:** nothing in the browser draws the snapshot's `band` yet
  (WP-26); `tether.js` still hangs the Memory Loom's filaments from a fixed ring and does not ask `haloOf` (WP-18's note 1);
  where no Maw stands the Keepers still set a glyph on her hand (`alien_actions._maw`), painless and gone within three
  game days (the castes' package).
* The deltas' other notes to packages (WP-10's section 4, WP-19's last section, econz's section 3, WP-18's notes 1-13)
  stay in those files; none is docs text.
