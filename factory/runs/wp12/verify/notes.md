# WP-12 verification notes (verifier, fresh worktree .claude/worktrees/v-wp12 at f6c52b2, base feec39f)

## Pre-registered suspicions (written before running anything)
1. identity test weak (new sig rebuilds all; counts only createElement on one path)
2. light rule measured on a subset only (style.opacity but not filter/stroke-opacity/CSS keyframes); CSS @keyframes with period < 0.5 s or big opacity swings
3. unknown action class still rendered (defence in depth, P-3 / CLIENT 9.3)
4. one-way dial escapes range via Home/PageUp/junk range/dir/live shrink while dragging
5. innerHTML / style injection from server strings (labels, colours, cos defs)
6. hold: double up, Escape not cancelling, withdrawn hold not saying "The panel changed under your hand."
7. seq: locked/run/done step reachable by keyboard
8. lock: rings send messages; submit more than once; wrong arg shapes
9. find: rate > 4/s; q > 32 chars; Mark shape; row verb arg
10. presets: shapes; built-in names
11. keyboard: capture listener active when panel not top / text field / after dispose (leak)
12. game.js routing: hdev_presets has no pos; wrong-pos messages applied; free_panel changes default free
13. v1 legacy path regressions (test_hollow_devices.py, words suite)
14. content: client-made strings (row-verb labels etc.), bones widget drawing torso/outline, model names
15. tests reading fixtures from scratch (repo depends on scratch)
16. querySelector with unescaped server ids -> throw
17. anchors.js imports / GLYPHS parity with panel_math
18. sound calls to missing audio.js functions
19. listeners/intervals not removed on dispose
20. wave/pulse trace brightness pulsing > 2 Hz at high heart rate

## Progress log
- worktree created at .claude/worktrees/v-wp12 (f6c52b2); 8 commits all signed (gpgsig 1 each); trailers exact; owncheck CLEAN (5 files)
- factory tip now 2fd10a5 (base feec39f; WP-05 merged + docs since) -> check merge conflicts later
- read: plan WP-12, 0-0.4, 4, 5, 9, App A/C; decisions; integration P-3, 3.4; audit 1.6; controls 2.1-2.13, 5, 6.3, 6.5, 7.3; client_arch 9, 11.1 #14, 2.6
- game.js diff: routes hdev_live/result/found/presets via _hdevPanel (ui.find('hdev')); npc_menu wraps act via freePanel - NPCMenu buttons call this.act(a) at click time, so the override works
- WP-11 server: arg null ok for 'none'; find row verbs offered as (a, None) with arg = band string; holds up/cancel need same (a, slot)
- acceptance re-run (hrun wp12-v): test_hollow_panel_client rc0 81 ok 0.8s; test_hollow_devices rc0; words rc0 (13 client files scanned); panel_math rc0; people --no-browser rc0; hud --no-browser rc0
- probe1 (out/wp12-v/p1): 
  (a) CONFIRMED dial snap-back: drag 1.0->0.65, echo queued during drag, release -> next frame knob shows 1.0 again until server answers (stale queued echo applied on release)
  (b) CONFIRMED arm survives a disable: armed, server disables, re-enables within 3 s -> one click acts (CONTROLS 6.3: arm survives a refresh *that still offers it*); label shows '?' while disabled
  (c) widget id 'constructor' (valid per id regex) drawn but never registered; vals '__proto__' replaces P.vals prototype (no throw) - nit
  (d) hold + ']' tab switch: client keeps hold (server would cancel via _check_hold) - setFocus cancels, setTab does not; harmless given server
  (e) other-pos messages ignored; dispose removes window capture listener, one hdev_close
  (g) find <= 4/s ok; (h) junk fuzz 4 fixtures x 60 rounds (new seed) no throw
- merged scratch worktree .claude/worktrees/v-wp12-merged = factory 8214747 + fp/wp12 (uncommitted merge, remove at end)
- E2E bridge (verify/e2e.py + e2e_client*.mjs; out/wp12-v/e2e*_out.json): WP-11 real engine (factory 8214747 rig) <-> WP-12 client, message by message:
  orrery dial by keys (ok, server p.gov 0.9, client shows 0.9), seq clamp/ret/withdraw(hold early -> hold_short, full -> ok)/free ready;
  lab: match/order/pins/timing locks with server answers -> ok/open; wrong x3 -> wrong, wrong, locked_out; 4th blocked locally; 30 s later shut, 3 tries;
  latch once (disabled after), phrase, slot dial grip (server per-slot [0.3,1,1]), place focus by click & digit, align lock slot 2, cfg range (server beat 0.8),
  presets save/load/delete/reset, tray take (inv +plate), sigil/prise holds -> need_item, census find 'Ros' -> 1 row, row verb dim (slot null, arg band) ok, Mark -> map_marker {x,z};
  NO bad/refused/stale codes anywhere. Protocol agreement CONFIRMED.
- browser probe (hrun wp12-v browser, log runs/wp12-v/logs/034010_8256_node.log; shots out/wp12-v/shots/):
  light rule with computed styles (opacity x filter brightness incl. ancestors), dt median 17 ms:
   lock opens -> .hv-lbody opacity .45: 0.55 in one frame; latch set -> .hv-latch:disabled .6: 0.4; strip cells null<->num (.hv-cempty .45): 0.55 each toggle (3 toggles 0.5 s apart = 1 Hz blink); ring stations .empty .4: 0.6; ward filter .hv-pdim brightness .45: 0.55
   -> CSS class-driven steps break CONTROLS 5.4's 0.25/frame; builder's tiny-DOM test sees inline opacity only
  reduced motion (matchMedia true): vitals trace + sweep keep moving, flow beads keep moving; only CSS animations stop -> CLIENT 9.4 'reduced-motion stops them' half done; widgets.js:2089 comment + report overclaim
  small viewports 1024x600 / 800x600: scroll area 214 px, header 142, usable; 1366x768 ward 382 px; census header 79
  (NB: a stuck `tail` from my own command was killed, pid 8447; no other process touched)
- regressions: branch: ufo_client rc0, registry rc0; merged (factory 8214747 + wp12): panel_client rc0, words rc0, devices rc0, panel --unit rc0, people --no-browser rc0, hud --no-browser rc0, biomech rc0
- probe2: pending control still pressable (3 clicks on Take -> 3 hdev_act before any answer; Orrery flask 2 acts 150 ms apart); meters lack role=meter (gauges have it)
- test_hud browser launched in background (bba30jca2) -> out/wp12-v/test_hud_bg.txt
- verifier mutations (verify/mutate_v.py, scratch copies): CAUGHT M17 rings send on turn, M18 find limit off, M19 hdev_close on hand-over, M23 dial Home/End past sweep
  SURVIVED: M5 stopPropagation removed from panel keys; M6 window capture listener kept after dispose; M12 slot-scoped values applied for another place;
            M13 hdev_live of another device applied; M16 hdev_result of another device shown; M20 seq run pulse 3 Hz; M21 pulse +-45%; M22 vitals beat uncapped;
            (M24 tray ignores disabled - harness click() never fires on disabled: not observable)
  -> test gaps: focus/pos routing guards, pulse rate & swing (plan 4.4 photosensitivity row: 'pulses <= 2 Hz +/-22 %' in the Node suites), stopPropagation
- OOM kill notice during mutations (not mine: my processes are small Node runs; other agents run galleries/world suites)
- test_hud browser (bg bba30jca2) queued behind other agents on heavy23/browser locks
- verdict.md + verdict.json drafted 04:0x (FAIL, 11 findings: 1 boundary/SHOULD, 5 minor SHOULD, 5 NIT); test_hud still queued
- test_hud browser: rc1 43 ok/35 FAIL at hud.mjs:113 (same as builder rerun 031508_29066) -> pre-existing; verdict files updated
- worktrees v-wp12 and v-wp12-merged removed; fp/wp12 f6c52b2 untouched; merge-tree clean at 76526d4 too
