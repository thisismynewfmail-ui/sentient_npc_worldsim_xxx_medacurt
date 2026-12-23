# WP-12 Panel v2 renderer, client - verifier's verdict

**Verdict: FAIL.** I found no BLOCKER or MUST. The package is sound and good-looking, and it agrees with WP-11's engine
message by message. There are 11 things to fix, all SHOULD or NIT; plan 4.1 lets the closer take them. I filed one
of them (finding 1, photosensitivity) under "boundary" because plan 4.4 lists the light rule among the
content-boundary checks.

* Verifier worktree `.claude/worktrees/v-wp12` (detached at `fp/wp12` = `f6c52b2`). Base `feec39f`.
* For the end-to-end runs I also made a scratch worktree, `.claude/worktrees/v-wp12-merged`: today's `factory`
  (`8214747`, which has WP-11 at `075853f` and WP-10) with `fp/wp12` merged in but not committed. Both worktrees are
  removed now (`git worktree remove --force`); `fp/wp12` is untouched at `f6c52b2`.
* My notes, probes and tools are in `runs/wp12/verify/`. Their outputs are in `out/wp12-v/`, and the hrun logs in
  `runs/wp12-v/logs/`.

## Mechanical checks (all clean)

| check | result |
|---|---|
| commits `feec39f..f6c52b2` | 8 commits, each signed (`gpgsig` 1 each), each ending with the two attribution lines exactly |
| owncheck `--base feec39f --head HEAD --allow runs/wp12/allow.txt` | CLEAN (5 files: devpanel.js, widgets.js (new), anchors.js, game.js, tests/test_hollow_panel_client.py). All 5 are in the plan's list, and Appendix A has WP-12 as the owner of game.js, anchors.js and devpanel.js |
| `.pyc` / untracked files / tool output in the repo | none |
| merge into today's `factory` | `git merge-tree` is clean, both at `8214747` and at the newer tip `76526d4` (after MG1). None of WP-12's files changed on `factory` since the base |
| model names | none in the diff. The only matches are the required trailers |
| fixtures | embedded in the test (`FIXTURES_JSON`). Nothing is read from scratch at run time |
| anchors.js | imports nothing. `GLYPHS` matches panel_math's for all 224 tokens (the suite checks this) |

## Acceptance re-run (hrun as wp12-v)

| suite | branch | merged tree |
|---|---|---|
| `tests/test_hollow_panel_client.py` | rc 0, 81 ok, 0.8 s | rc 0 |
| `tests/test_hollow_devices.py` | rc 0 | rc 0 |
| `tests/test_hollow_words.py` | rc 0 (scans 13 client files) | rc 0 |
| `tests/test_hollow_panel_math.py` | rc 0 | - |
| `tests/test_hollow_people.py --no-browser` | rc 0 | rc 0 |
| `tests/test_hud.py --no-browser` | rc 0 | rc 0 |
| `tests/test_hollow_ufo_client.py`, `tests/test_hollow_registry.py` | rc 0 | - |
| `tests/test_hollow_panel.py --unit` (WP-11), `tests/test_hollow_biomech.py` (WP-10) | - | rc 0 (400 ok) / rc 0 |
| `tests/test_hud.py` (browser) | rc 1: 43 ok, 35 FAIL (log `035302_12479_test_hud.log`; 645 s including the lock queue). Every FAIL comes after one 30 s `page.waitForFunction` timeout at hud.mjs:113, the creative-on round trip. This is exactly the builder's rerun (`031508_29066`: 43 ok / 35 FAIL at the same line), and the builder's base `feec39f` run times out at the next creative wait (:127, 33 FAIL). So it is the known software-GL flakiness, not WP-12's (coordinator's note: do not chase it). No page errors. Caveat: test_hud's `npc_menu` step (test_hud.py:658) comes after that wait, so no browser run has yet covered game.js's new `npc_menu` line. The risk is low: with no `free_panel`, `freePanel` returns at once (see Node probes) |

## End-to-end with WP-11's real engine (my strongest check)

What I did: `verify/e2e.py` runs WP-11's test rig on the merged tree (`orrery`, `tk_lab`, `tk_census`, `tk_ward`).
It pipes every client message, line by line, into `panel.on_message`. Each server answer goes back into the WP-12
panel, routed as game.js routes it. The UI is driven by clicks, keys and pointer events (`e2e_client.mjs`,
`e2e_client2.mjs`; results in `out/wp12-v/e2e_out.json` and `out/wp12-v/e2e2_out.json`).

Result: no `bad`, `refused` or `stale` code anywhere. What was covered:

* **Dials.** A device dial moved by keys ended at `ok`: the server's `p.gov` is 0.9 and the client shows 0.9. A
  per-place dial (`grip` on slot 0) reached the server as `[0.3, 1, 1]`.
* **Sequence and holds.** The Orrery sequence ran clamp, ret, withdraw, then free became ready. Withdraw is a hold: an
  early release gave `hold_short` ("You let go too soon."), a full hold gave `ok`.
* **Locks.** All five lock types worked from the server's own answers (match `[3,5,3]`, order `[1,2,0]`, pins,
  timing, align on slot 2), each ending `ok` or open. Three wrong match tries gave wrong, wrong, `locked_out`. A fourth
  try is blocked in the browser, and 30 s later the lock is shut again with 3 tries.
* **Other controls.** The latch sends once and is then disabled. Phrase works. Tray Take works (the inventory gains a
  plate). The sigil and prise holds return `need_item`.
* **Places.** A place is focused by click and by digit key.
* **Cosmetics and presets.** A cosmetic range reaches the server's cfg. Presets save, load, delete and reset, each
  answered by `hdev_presets`.
* **Census.** A name search returned 1 row. Its row verb `dim` (`slot: null`, `arg: band`) was `ok`. Mark sends
  `map_marker {x, z}`. A town search with one letter is refused in the browser.

## Pictures (read with the Read tool)

* I read the builder's 19 shots in `runs/wp12/shots/`, among them orrery_held, orrery_failing, lab_tamper, lab_machine,
  lab_looks, bones_full, census_find and ward_held.
* I took 4 shots of my own at small sizes, in `out/wp12-v/shots/`: `v1024x600_orrery`, `v800x600_lab_tamper`,
  `v1366x768_ward`, `v1280x720_census_find`.

The look meets the owner's bar: chitin frame, rib columns, vertebral tabs, glyph lines with their translations, rib
gauges, the bone dial spine, a swept monitor trace, rich lock faces. Everything reads clearly. At 600 px tall the
scroll body is 214 px, which is tight but usable.

Content check:

* Bones: limb bones and the skull only, with no torso and no outline.
* Face: a stylised oval for the Mimic Glass.
* Nothing sexual or suggestive in any picture.
* Every string the client adds is benign. I read all of them; the list is in `verify/notes.md`.

## Findings

1. **boundary / SHOULD - light rule: state classes in the CSS step brightness by 0.40-0.60 in a single frame**
   (CONTROLS 5.4; plan 4.4's photosensitivity row).
   * *Evidence.* In headless Chromium I measured opacity times filter brightness every frame, ancestors included
     (`verify/browser_probe.mjs`, log `runs/wp12-v/logs/034010_8256_node.log`, median frame 17 ms):

     | change | CSS rule | jump in one frame |
     |---|---|---|
     | a lock opens | `.hv-lock[data-state="open"] .hv-lbody{opacity:.45}` | 0.55 |
     | a latch is set | `.hv-latch:disabled{opacity:.6}` | 0.40 |
     | strip/series cells go between null and a number | `.hv-cempty{opacity:.45}` | 0.55 at each toggle |
     | ring stations | `.hv-station.empty{opacity:.4}` | 0.60 |
     | the slot-map filter as you type | `.hv-place.hv-pdim{filter:brightness(.45)}` | 0.55 per keystroke |

     A server value that alternates every 0.5 s makes cells blink at 1 Hz with a 0.55 swing; the rule allows ±22 %.
     The suite cannot see any of this, because its tiny DOM tracks inline `style.opacity` only. Only `.hv-key` has a
     filter transition.
   * *Fix.* Add `transition: opacity .2s, filter .2s` to `.hv-lbody`, `.hv-latch`, `.hv-cell`, `.hv-station`,
     `.hv-place` and `.hv-pindot` (or ease them through `ctx.ease`). Add a check that every CSS rule setting opacity or
     brightness on a state class is covered by a transition (or measure computed style in the browser part).

2. **minor / SHOULD - the light-rule test does not check pulse rate or swing.** Plan 4.4 wants "pulses <= 2 Hz +/-22 %"
   checked in the Node suites; only the 0.25-a-frame delta is checked.
   * *Evidence.* My mutations (`verify/mutate_v.py`): the running step's swell at 3 Hz (M20) and at ±45 % (M21) both
     survive the suite.
   * *Fix.* Over the 300 frames, measure each pulsing element's period and swing (the running step, the order clue,
     the timing ring) and assert period >= 0.5 s and swing <= ±0.22.

3. **minor / SHOULD - `prefers-reduced-motion` stops only CSS motion.**
   * *Evidence.* With the browser set to reduced motion (`matchMedia(...).matches` true), the vitals trace and its
     sweep keep moving, and so do the flow beads. Only CSS animations and transitions stop. The JS-driven motion also
     includes the gauge needle glide, the run swell, the order clue and the timing ring. CLIENT 9.4 says reduced motion
     stops them; `widgets.js:2089` ("none at all for prefers-reduced-motion") and report.md claim it does.
   * *Fix.* Read `matchMedia('(prefers-reduced-motion: reduce)')`, as `menu.js` already does, and expose it as
     `ctx.calm()`. Widgets then draw traces still, hide the beads and snap needles. The timing ring and order clue carry
     information, so keep them but give them a still alternative (e.g. a phase mark, or the order as numerals).

4. **minor / SHOULD - a control waiting for its answer still sends acts.** CONTROLS 2.2 step 4 says the browser greys
   the control until the result.
   * *Evidence.* `_pending` only toggles `.hv-pending` (grayscale). In `verify/probe2.mjs`, three clicks on Take sent
     three `hdev_act` (rids 1-3) before any answer, and the Orrery's flask key sent two acts 150 ms apart. WP-11 judges
     each act on its own, so a double-click takes two items.
   * *Fix.* While a widget has an act pending (until its result, at most 2 s), ignore clicks and keys on it, or disable
     its controls.

5. **minor / SHOULD - the client follows WP-11 where it differs from controls.md, and report.md does not record
   two of these places.** The coordinator's note is binding: follow controls.md and write down the difference.
   * (a) A tray's Take stays disabled unless the row carries `en: true` (`take.disabled = r.en !== true`). `en` is a
     WP-11 extra: CONTROLS 2.4's tray value is `[{i, k, label, n, note}]`, so a server that follows controls.md
     exactly would get every Take disabled.
   * (b) For find row verbs, CONTROLS 2.11 offers `(verb, 0)` while WP-11 offers `(verb, None)`. The client sends
     `slot: null`, which suits WP-11 (proven end-to-end). report.md says the two agree.
   * (c) A gauge's live marks `{v, m}` (CONTROLS 2.4) are ignored: `mkGauge.set` reads only `v`.
   * *Fix.* Use `take.disabled = r.en === false` and draw `m`. Record (b) in report.md so WP-21 settles it on one side.

6. **minor / SHOULD - the suite never proves the routing and focus guards.** These mutations all survive:

   | mutation | what it breaks |
   |---|---|
   | M12 | values scoped to a place are applied while another place is in focus. This is the rule that stops one woman's vitals showing under another's name |
   | M13 | an `hdev_live` for another device is applied |
   | M16 | an `hdev_result` for another device is shown |
   | M5 | `stopPropagation` is removed from the panel's keys (CONTROLS 5.5) |
   | M6 | the window capture listener stays after `dispose` |

   *Fix.* Add one check for each.

7. **nit - an armed key stays armed while the server disables it.**
   * *Evidence.* In `verify/probe1.mjs` (b), `free` is armed, then disabled, then enabled again within 3 s, and one
     click acts. CONTROLS 6.3 lets an arm survive only "a refresh whose spec still offers it". The v1 path does disarm.
   * *Fix.* Drop the arm when the value says `en: false`.

8. **nit - after a drag, the dial can jump back to its old setting.**
   * *Evidence.* An echo that arrives during the drag is queued and applied on release, so the knob shows the old
     setting until the server answers (`verify/probe1.mjs` (a): 1.0 -> 0.65 -> 1.0 -> server). This is rare, because
     WP-11 re-sends a dial's value only when it changes.
   * *Fix.* After `send()`, drop the queued value for that dial.

9. **nit - accessibility details.**
   * Meters lack `role="meter"`; CONTROLS 5.5 asks it of gauges and meters, and only gauges have it.
   * The SVG `title` attribute shows no tooltip, so the spark's "hover: the value at a sample" and the map tokens'
     labels never appear. A `<title>` child element is needed.
   * A slot-map place shows its tone by colour alone; CONTROLS 5.5 says colour never carries state alone.

10. **nit - tray rows that are there when a panel opens never get their item sprites** (CONTROLS 5.3: "an item sprite
    (items.py's)").
    * *Evidence.* Each `DevicePanel` starts with `_sprites` undefined. Its first `_itemIcon` call starts
      `import('../sprites.js')` and returns null, and so does every call until the import resolves. Tray rows are built
      during the opening `set()` and never retry, so they keep the generic loot picture. Only rows that appear later
      get a sprite.
    * *Fix.* Import `sprites.js` once at module level (guarded for Node), or repaint the trays' pictures when the import
      resolves.

11. **nit - robustness.** Widget ids that name Object.prototype members are a problem: `constructor` passes the id rule
    but is drawn and never registered, and a `__proto__` key in `vals` replaces the prototype of `P.vals`. Nothing
    throws. *Fix:* build `widgets`, `vals` and `queued` with `Object.create(null)`, or check own properties.

### Notes for the coordinator (not findings)

* **What was checked and found right.**
  * The builder's deviations 1-8 stand as reported: P-3 colours; client-made labels for row verbs; 3 tries assumed;
    the order-lock glyph rule; the `free_panel` shape; the header at 166 px with the failing banner; the duplicated
    doing line; ask again on a sig mismatch.
  * Deviation 4 needs WP-18 to use the same glyph rule. Deviation 2 needs WP-21 to send `{a, label, cls}`.
* **Map nodes.** The `map` widget draws nodes with `x` and `y`. CONTROLS gives the map's nodes no shape ("from the
  plan"). If WP-21 or WP-25 sends `x`/`z`, the map will read "Nothing of the hive is mapped here."
* **Verified as right.**
  * Build once per sig: 100 refreshes made 0 elements.
  * Text goes in by `textContent` only, and nothing else injects markup or style: colours are validated, and sprite
    URLs come from `canvas.toDataURL`.
  * A control of an unknown class is not drawn.
  * The v1 path and the v1/v2 hand-over send no false `hdev_close`.
  * `freePanel` changes only `free`, and only when `free_panel` is sent.
  * Fuzzing with fresh seeds (4 fixtures, 60 rounds, junk values, results, found rows, presets, states and refreshes)
    never threw.
  * Find sends at most 4 queries a second.
  * Dials never leave their safe sweep (end-to-end and in the suite).
  * Keys reach the panel only while it is the top window, and the listener is removed on dispose.
