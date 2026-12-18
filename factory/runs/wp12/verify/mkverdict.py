import json
V = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp12/"
findings = [
 {"kind": "boundary",
  "problem": "SHOULD - light rule (CONTROLS 5.4; plan 4.4 photosensitivity row): server-driven and typed state changes step an element's brightness by 0.40-0.60 within one 60 Hz frame because several state classes in widgets.js's CSS set opacity/filter brightness with no transition; a value alternating every 0.5 s blinks at 1 Hz with a 0.55 swing (rule: <= 0.25 a frame, pulses +-22 %). The suite cannot see it (its tiny DOM tracks inline style.opacity only).",
  "evidence": "Headless Chromium, computed opacity x filter brightness incl. ancestors per frame, median frame 17 ms (runs/wp12/verify/browser_probe.mjs; log runs/wp12-v/logs/034010_8256_node.log): lock opens -> .hv-lock[data-state=open] .hv-lbody{opacity:.45} 0.55 in one frame; latch set -> .hv-latch:disabled{opacity:.6} 0.40; strip/series cells null<->number -> .hv-cempty{opacity:.45} 0.55 at each of 3 toggles 0.5 s apart; ring stations .hv-station.empty{opacity:.4} 0.60; slot-map filter typing -> .hv-place.hv-pdim{filter:brightness(.45)} 0.55. Only .hv-key has a filter transition.",
  "fix": "Add transition: opacity .2s, filter .2s to .hv-lbody, .hv-latch, .hv-cell, .hv-station, .hv-place, .hv-pindot (or ease them via ctx.ease); add a check that every state-class rule setting opacity/brightness has a transition (or a computed-style check in the browser part)."},
 {"kind": "minor",
  "problem": "SHOULD - test gap: the light-rule check measures only the per-frame delta; plan 4.4 requires the Node suites to check pulses <= 2 Hz +/-22 %.",
  "evidence": "Verifier mutations (runs/wp12/verify/mutate_v.py): the running sequence step's swell at 3 Hz (M20) and at +-45 % (M21) both survive test_hollow_panel_client.py (and M22, the vitals beat uncapped).",
  "fix": "Over the 300 frames measure each pulsing element's period and swing (running step, order-lock clue, timing ring) and assert period >= 0.5 s and swing <= +-0.22."},
 {"kind": "minor",
  "problem": "SHOULD - prefers-reduced-motion stops only CSS motion; the JS-driven motion goes on (vitals trace and sweep, wave sweeps, flow beads, gauge needle glide, run swell, order clue, timing ring). CLIENT 9.4 says reduced motion stops them; widgets.js:2089 ('none at all for prefers-reduced-motion') and report.md claim it does.",
  "evidence": "Chromium context with reducedMotion 'reduce' (matchMedia true): vitals polyline points and sweep x1 differ 0.5 s apart, flow bead cx values differ 0.4 s apart; only CSS animation/transition are 'none / 0s'. grep: no matchMedia in widgets.js/devpanel.js (menu.js uses it).",
  "fix": "Read matchMedia('(prefers-reduced-motion: reduce)') once (and on change) into ctx.calm(); widgets draw traces still, hide beads, snap needles; keep information-bearing pulses (timing ring, order clue) with a still alternative."},
 {"kind": "minor",
  "problem": "SHOULD - a control waiting for its answer is only greyed by CSS, not inert: a double-click sends two hdev_act (CONTROLS 2.2 step 4: the browser greys the control until the result, at most 2 s). With WP-11 each act is judged on its own, so a double-click on Take takes two items.",
  "evidence": "devpanel.js _pending() only toggles .hv-pending (grayscale); boneKey/tray click handlers check only btn.disabled. runs/wp12/verify/probe2.mjs: 3 clicks on the lab's Take -> 3 hdev_act (rids 1-3) before any answer; the Orrery's flask key 2 acts 150 ms apart.",
  "fix": "While a widget has an act pending (until its hdev_result or 2 s) ignore its clicks/keys or disable its controls."},
 {"kind": "minor",
  "problem": "SHOULD - where WP-11 and controls.md differ, the client follows WP-11 in places that report.md does not record (the coordinator's note: follow controls.md and record the difference): (a) a tray row's Take is disabled unless the row carries en:true - an extra of WP-11's; CONTROLS 2.4's tray value is [{i,k,label,n,note}], so a controls.md server would get every Take disabled; (b) find row verbs: CONTROLS 2.11 offers (verb, 0), WP-11 (verb, None); the client sends slot:null (report.md says they agree); (c) a gauge's live marks {v, m} (CONTROLS 2.4) are ignored.",
  "evidence": "widgets.js mkTray: x.take.disabled = r.en !== true; mkFind: ctx.act(spec.w, a, null, r.band); mkGauge.set reads v0.v only. controls.md 2.4 table (tray, gauge rows) and 2.11 ('The offers gain (verb, 0)'); panel.py find(): off.entries[(a, None)]. The client-WP-11 pairing itself works end to end (e2e2: dim slot=null arg=b1 -> ok).",
  "fix": "take.disabled = r.en === false (accept both forms); draw m; record (b) in report.md so WP-21 settles one side."},
 {"kind": "minor",
  "problem": "SHOULD - test gap: the suite never proves the routing/focus guards or the key isolation: applying a place's values while another place is focused (the rule that keeps one woman's vitals from showing under another's name), hdev_live/hdev_result of another device, stopPropagation on panel keys (CONTROLS 5.5), removal of the window capture listener on dispose.",
  "evidence": "Verifier mutations survive: M12 (drop 'if (slotScoped && !focusMatches) continue'), M13 (onLive without samePos), M16 (onResult without samePos), M5 (no stopPropagation in _onKeyEl), M6 (listener kept after dispose). Caught by the suite: M17, M18, M19, M23.",
  "fix": "Add a check for each (a live message for focus 1 while focus 0 is shown leaves slot-scoped widgets untouched; another pos ignored; a handled key's stopPropagation called; WIN capture listeners empty after dispose)."},
 {"kind": "minor",
  "problem": "NIT - an armed (confirm 'arm') key stays armed while the server disables it and acts on one click if it is re-enabled within 3 s; CONTROLS 6.3 keeps an arm only across 'a refresh whose spec still offers it' (the v1 path does disarm).",
  "evidence": "runs/wp12/verify/probe1.mjs (b): free armed -> live en:false -> live en:true 0.5 s later -> one click sends hdev_act free; the key shows 'armed' while disabled.",
  "fix": "In mkButton.set, ctx.disarm(key) when v.en is not true."},
 {"kind": "minor",
  "problem": "NIT - a dial snaps back to its old setting after release when an echo arrived during the drag: the queued stale value is applied on the next frame and stays until the server's answer.",
  "evidence": "runs/wp12/verify/probe1.mjs (a): drag 1.0 -> 0.65, echo queued, release sends ['gov', 0.65], next frame shown() = 1.0. Rare with WP-11's diffing (a dial's value is re-sent only when it changes).",
  "fix": "After send(), drop the queued value for that dial (or keep showing the sent value until a newer value arrives)."},
 {"kind": "minor",
  "problem": "NIT - accessibility details: meters lack role=meter (CONTROLS 5.5: gauges and meters); the SVG title attribute gives no tooltip, so the spark's 'hover: the value at a sample' and map token labels never show (an SVG <title> child is needed); a slot-map place's load tone is shown by colour alone (5.5: colour never carries state alone).",
  "evidence": "probe2: 4 meters role null, 3 gauges role meter; widgets.js mkSpark g.setAttribute('title', ...) and mkFlow token c.setAttribute('title', ...); mkSlotmap paints p.dot by tone with no word.",
  "fix": "role=meter + aria-valuenow on meters; append <title> children; add the tone word to the place's title/aria-label."},
 {"kind": "minor",
  "problem": "NIT - tray rows present when a panel opens never get their item sprites (CONTROLS 5.3: an item sprite, items.py's): each DevicePanel starts with _sprites undefined, its first _itemIcon call starts import('../sprites.js') and returns null (as does every call until the import resolves), and rows built in the opening set() never retry - only rows that appear later get a sprite.",
  "evidence": "devpanel.js _itemIcon (first call starts import('../sprites.js') and returns null); widgets.js mkTray sets the picture only when a row is created.",
  "fix": "Import sprites.js once at module level (guarded for Node), or repaint the trays' pictures when the import resolves (or retry in set())."},
 {"kind": "minor",
  "problem": "NIT - robustness: a widget id naming an Object.prototype member ('constructor' passes the id rule) is drawn but never registered, and a '__proto__' key in vals replaces P.vals's prototype (nothing throws).",
  "evidence": "probe1 (c): consDrawn true, consRegistered false; Object.getPrototypeOf(P.vals) !== Object.prototype after a vals {'__proto__': {...}}.",
  "fix": "Use Object.create(null) for widgets/vals/queued/wkeys/wtab (or own-property checks)."},
]
checked_ok = [
 "8 commits feec39f..f6c52b2 all signed (gpgsig 1 each), each ending with the exact two attribution lines",
 "owncheck CLEAN on 5 files, all in WP-12's list (game.js, anchors.js, devpanel.js owned by WP-12 per Appendix A); no .pyc, no untracked files",
 "merges cleanly into factory 8214747 and the newer tip 76526d4 (git merge-tree); no WP-12 file changed on factory since feec39f",
 "no model names in the diff; fixtures embedded in the test (no runtime dependency on scratch)",
 "anchors.js imports nothing; GLYPHS equals panel_math.js's for all 224 tokens; every panel_math symbol used is exported",
 "End to end against WP-11's real engine (merged tree, verify/e2e.py): dial by keys, slot dial, sequence with an early and a full hold, all five locks with the server's answers, wrong x3 -> locked_out then reset after 30 s, latch once, phrase, tray take, need_item holds, place focus by click and digit, cfg, presets save/load/delete/reset, census find + row verb + Mark - no bad/refused/stale code",
 "build once per sig (100 refreshes, 0 elements made); text by textContent only; no innerHTML/style injection (colours validated, sprite URLs from canvas.toDataURL)",
 "controls of an unknown class not drawn (button, toggle, phrases, seq, tray)",
 "v1 legacy path renders today's layout; v1<->v2 hand-over sends no false hdev_close; armed free and dragged setting kept on v1 re-sends",
 "freePanel only rewires 'free' when free_panel is sent; NPCMenu buttons call this.act at click time so the wrap works",
 "fresh-seed junk fuzz (4 fixtures x 60 rounds: junk values, results, found rows, presets, states, refreshes) never throws",
 "find <= 4 a second; one-way dials never leave the safe sweep; keys reach the panel only while it is the top window and the capture listener is removed on dispose",
 "client strings read: benign, no sexual/reproductive words; bones widget draws limb bones and the skull only (WP-11 BONE_PARTS), no torso/outline; face is a stylised oval",
 "pictures read (builder's 19 + my 4 small-viewport shots): rich, readable alien biomechanical skin; meets the owner's bar",
]
tests = [
 {"name": "hrun wp12-v light tests/test_hollow_panel_client.py (branch)", "result": "rc 0, 81 ok, 0.8 s"},
 {"name": "hrun wp12-v light tests/test_hollow_devices.py (branch / merged)", "result": "rc 0 / rc 0"},
 {"name": "hrun wp12-v light tests/test_hollow_words.py (branch / merged)", "result": "rc 0 (13 client files scanned) / rc 0"},
 {"name": "hrun wp12-v light tests/test_hollow_panel_math.py", "result": "rc 0"},
 {"name": "hrun wp12-v light tests/test_hollow_people.py --no-browser (branch / merged)", "result": "rc 0 / rc 0"},
 {"name": "hrun wp12-v light tests/test_hud.py --no-browser (branch / merged)", "result": "rc 0 / rc 0"},
 {"name": "hrun wp12-v light tests/test_hollow_ufo_client.py, tests/test_hollow_registry.py", "result": "rc 0, rc 0"},
 {"name": "hrun wp12-v light tests/test_hollow_panel_client.py (merged tree factory 8214747 + wp12)", "result": "rc 0"},
 {"name": "hrun wp12-v light tests/test_hollow_panel.py --unit, tests/test_hollow_biomech.py (merged)", "result": "rc 0 (400 ok), rc 0"},
 {"name": "verify/e2e.py + e2e_client.mjs, e2e_client2.mjs (WP-11 engine <-> WP-12 client)", "result": "all exercised paths ok; badCodes []"},
 {"name": "verify/probe1.mjs (dial snap, arm, junk ids, hold+tab, routing, fuzz)", "result": "findings 7, 8, 11 confirmed; routing ok; fuzz no throw"},
 {"name": "verify/probe2.mjs (pending double acts, meter roles)", "result": "findings 4, 9 confirmed"},
 {"name": "verify/browser_probe.mjs (hrun wp12-v browser: light rule with computed styles, reduced motion, small viewports)", "result": "findings 1, 3 confirmed; 4 shots read"},
 {"name": "verify/mutate_v.py (13 mutations)", "result": "4 caught, 8 survived (findings 2, 6), 1 not observable"},
 {"name": "hrun wp12-v browser tests/test_hud.py", "result": "rc 1: 43 ok, 35 FAIL (log 035302_12479_test_hud.log, 645 s incl. lock queue) - every FAIL after one 30 s page.waitForFunction timeout at hud.mjs:113 (creative-on round trip); identical to the builder's rerun 031508_29066, and the builder's base feec39f run fails at the next creative wait (:127): pre-existing software-GL flakiness, not WP-12; no page errors"},
]
notes = ("No BLOCKER or MUST: protocol agreement with WP-11 is proven end to end, the suite is green, and the look meets the owner's bar. "
         "The FAIL is for SHOULD/NIT items (plan 4.1: fixed or listed for the closer); finding 1 is filed as 'boundary' because plan 4.4 lists "
         "the light rule as a content-boundary check - measured state steps, no strobe seen in normal play, cheap fix. "
         "test_hud (browser) re-run here: 43 ok / 35 FAIL at the creative-on wait, the same as the builder's rerun and the base's pattern. Caveat: test_hud's npc_menu step (test_hud.py:658) is after that wait, so no browser "
         "run has exercised game.js's new npc_menu line; Node probes show freePanel returns at once without free_panel. "
         "Coordinator notes: the builder's deviations 1-8 check out (deviation 4 needs WP-18's same glyph rule, 2 needs WP-21's labels); "
         "the map widget expects nodes with x/y while CONTROLS leaves the shape to the plan (WP-21/WP-25 should send x/y or the client accept x/z). "
         "Files: runs/wp12/verdict.md, runs/wp12/verify/ (notes.md, probes, e2e bridge, mutations), out/wp12-v/ (outputs, shots).")
obj = {"verdict": "FAIL", "findings": findings, "checked_ok": checked_ok, "tests": tests, "notes": notes}
json.dump(obj, open(V + "verdict.json", "w"), indent=1)
print("written", len(findings), "findings")
