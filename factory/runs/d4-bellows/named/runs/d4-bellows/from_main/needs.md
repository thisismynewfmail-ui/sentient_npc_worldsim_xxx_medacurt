# d4-bellows: needs

## For everyone
* `web/js/hollow/poses_all.js` imports the pose modules as `import './pose_x.js';`. `tests/test_hollow_people.py`'s copier only rewrites `from '...'` forms, so the suite is red on factory-next itself (it cannot find
  pose_carousel.js). `export {} from './pose_x.js';` works in both the browser and the copier (tried in a scratch tree).
* `tests/test_hollow_factory_client.py` imports only `poses.js`, so every kind that is no stub any more fails "every holding kind's pose is in HOLD_KINDS". Fix: import `poses_all.js` in its RUN_JS (the devkit's client/run.py does so).
* The same suite's heap bound (256 B a frame, all kinds) is already at 224 B with the stubs. A number read out of a mixed array (`[Vector3, Vector3, 0.09]`) and then reassigned is boxed at each write (16 B): keep such numbers in a
  Float64Array, and split a long `frame()` into functions that take no numbers.
* `Kind.vals` must look at `ah["ease"]`: while the framework eases her, `tick` is not called, so a rate reckoned in vals is a lie ("35 ml an hour" on a woman whose bed stands slack).

## Shared code (not mine to change)
1. `tests/test_hollow_controls_fuzz.py` S4 calls `ECO._fail`, which sentient/hollow/economy.py no longer has. Red on factory-next for any `--kinds`. With a five-line stand-in for `_fail` (bank and band 0, failed, power_fail) S4 is
   green for this kind.
2. `tests/test_hollow_minds2.py`: "no factory kind is live yet" fails as soon as one kind has a row with a mind. The check has done its work; drop it.
3. `tests/test_hollow_registry.py`: the checks that hold the tables to 14 kinds (KINDS, SPECS, CROWNED, CAPTIVE_KINDS, KEEPING, live_kinds, draw_kinds, doctrine_wants, prefill_fav, flow_graph, dump) are red with the stubs, some
   more once a kind is live. (Known to the coordinator.)
4. `tests/test_hollow_framework2.py`: "a stand-in kind's bodies sit on its spec's slot cells: 0 bodies, 0 devices" is red on factory-next.
5. CORRECTED by the repair: `stock_spoil:<fluid>:tray` books nothing for a fluid, so the Bellows' ml vanished from the ledger. The kind uses `stock_spoil:ichor:session` now (booked, conserved). INTEGRATION 2.2's table still lists
   `:tray` for the bellows.
6. The panel gate (I-GUARD) calls the `align` lock of an EMPTY place usable (LESSONS 30): one known red line for `seat`.
7. controls_fuzz and the panel gate have no way to fill a kind's own store first, so `vials` ("No flask is full") is never offered there. It is proven in tests/kinds/bellows.py.
8. `tests/test_hollow_factory_client.py` N-5b expects exactly 40 cases of the v1 kinds; each live holding kind adds four (44 now, "moved []").
9. `tests/test_hollow_chores.py` (fp/wp23) section K expects that no kind has a service row (`named == 0`) and that no hand comes over a footprint; a kind with a `service` table has named points on itself. Leave kinds with
   `service` out of those two checks. Its rule that matters (no hand within 0.3 m of her) holds with the Bellows among the kinds: 0.448 m at the closest.
10. `tests/test_hollow_controls_fuzz.py --kinds <one kind>`: F-8 counts up-dials of kinds the filter leaves out ("0 of tk_lab, tk_ward"); red for `--kinds frame` on factory-next too.
11. `tests/test_hollow_cantor2.py` A12 (3.0 ms) and `test_hollow_economy.py`'s 3 s are timing reds on this machine, the same on factory-next (5.2 / 4.9 ms against 5.0 / 4.4 ms here, run in turns).


**NEW, Dec 23 10:58 UTC, binding: read `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-bellows/from_coordinator.md` before you report** (the per-kind runner is in factory-next; LESSONS 60-105).

**NEW, Dec 23 11:45 UTC, binding: read the second part of `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-bellows/from_coordinator.md`** (LESSONS 110-138; the machine must visibly make and move its product; `out`/`in`; merge factory-next edca05b).

## Added by the repair
12. `tests/test_hollow_panel_kind.py` / `test_hollow_controls_fuzz.py` Walker.advance: it moves tick_n by whole seconds (an even number of ticks), and `Devices.update_held` works a held woman only on ticks of her own parity
    (`hash(n.id) & 1`). For half of all PYTHONHASHSEEDs her device never ticks: the Bellows' bladder stays at 60 ml and `withdraw` / `free` are "never offered". With PYTHONHASHSEED=1 both are offered, with 3 neither. Fix: advance by an odd number of ticks,
    or call update_held twice. In the game every tick passes, so she is worked.
13. `tests/test_hollow_registry.py` "kindspec in a clean interpreter loads nothing of the game but its rows": kindspec.py:958 imports `..life.mind` to check emotion names as soon as a live row has a mind.
14. `web/js/hollow/devices.js` keeps `v.dark` on a kind's own `vis` object (the lights of a broken machine). A kind that has a `v.dark` of its own fails every frame; the handbook should list the names the framework keeps there.
15. `_power` in devices.js moves `uGlowI` for every kind, `ownGlow` or not; a kind that moves it as well adds its step to that one (0.28 seen, bound 0.25).
16. The devkit's `check_fit.py bellows` finishes neither in 100 s nor in 580 s here.
17. `tests/test_hollow_cantor2.py` "purity: alloc in a clean interpreter" is red for the reason of 13.

**NEW, Dec 23 12:03 UTC, binding: read the last part of `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-bellows/from_coordinator.md`** (merge factory-next ecde7dd before the last gate; blocks under the models are no longer drawn).

## Added by the second repair
18. `tests/test_hollow_kind.py` U-S `player_after`: it compares each act's copy with the nearest sample of a 1 s track, so up to 0.5 s apart. A blood pressure written to 94.9 climbs back to 118 on its own (body.py: 0.4 a second), and
    after 12.5 s it still moves by 0.007 in half a second, over the bound of 0.005. Red line here: "body.sys_bp < 95, after the player's puncture: 117.9733, 117.9799 without it". A probe in a scratch copy shows 117.97325169865522 after EVERY act
    (cam, dials, drip, puncture, retlast, rings, seat, speak, tap, valve); the puncture alone ends at 12.51 s instead of 12.50 and so is held against the sample at 13.0 instead of 12.0. Fix: interpolate the track, or sample it every 0.1 s.
    Every kind with a stop on `body.sys_bp` and a sabotage of an odd duration can meet it.
19. `tests/test_hollow_kind.py` U-S meets the stops on thirst and pressure by writing the body from outside; for a fed kind both are gone before the machine's next second. `med.plasma` is therefore in GOES_ON beside ichor and lumen;
    marks() in tests/kinds/bellows.py proves the three stops at the machine itself.
