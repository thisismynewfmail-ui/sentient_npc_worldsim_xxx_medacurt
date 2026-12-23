# WP-D5.5 ignition: what other packages' files need

## For everyone
- `build()` in a kind usually has `const S = D.S`. Do not name a module constant `S`: `S[0]` is then undefined without an error, parts stand at NaN, are not drawn, and the whole scene allocates 6.8 KB a frame. No gate names the cause, and the sheet still "passes". Look at every moving part and every light from its own side.
- `biomech.ribbonStrips.set` and `pulseStep` box numbers every frame (8 KB a frame here): write ribbons and phases in your own arrays.
- A unit's service points turn about the ANCHOR cell, not `g.ax`. If your middle lies elsewhere, set `origin` and bring a point to within reach of `dev["stand"]`.
- The row should list the override's verbs and effects too, or the registry's dump check is red.
- A kind's own `service` must do the generic round as well and return True, or the chore cannot be done without chores.py.

## Requests
1. **The launch and the black start do not ask the spire.** `sentient/hollow/cantor.py` `_launch_plan`; `sentient/hollow/economy.py` `black_start`. Read in the code: charge is drawn with no test for 90 s or a heart over 130. The gallery holds only its bolt back, so a ship can be gone before the bolt is seen. Fix: ask each running gallery an optional `may_arc(H, hive, dev, now)` first; if no, try the next beat.
2. **`hollow_where` is taken for an effect.** `tests/test_hollow_kind.py` U5 (fp/wp31r d01ac2e): 2 red for `n.d.get("hollow_where")`, a key of the person. Fix: count only names passed to the fx call.
3. **U-E expects the bare row number.** Same file: 0.4521 for 0.5, -9.6 %, because the design's calm factor is at work. Fix: compare with the kind's `eco_units` where it has one.
4. **N-5b's fixed count and its axis.** `tests/test_hollow_factory_client.py`: expects 40 cases, gets 44; its rule for `ax` is the mean of `sc` including y, while the server gives `ax` from `dev["spire"]`. Fix: count from the live kinds; take `ax` from the server's geometry.
5. **`no factory kind is live yet`.** `tests/test_hollow_minds2.py`: red for every kind that goes live. Fix: drop the pin.
6. **Mode `fear` has no scene.** `tests/test_hollow_captive_mind.py` `scen`: `ignition.fear` is "not reached"; the minds and the kind runner reach it. Fix: treat `fear` as `panic`.
7. **`economy._fail` is missing.** `tests/test_hollow_controls_fuzz.py` S4: red on factory-next too.
8. **"each refusal is counted".** `tests/test_hollow_safety.py`: one red more than on factory-next. I think REFUSED's 500 entries fill up with more live kinds; not proven.
9. **One service table for two plans.** `web/js/hollow/index.js` `serviceTarget`: rows cannot vary with `g.var`. The post is right for the inner ring. For a unit working at the OUTER ring's anchor the point is off (its spire lies elsewhere from the anchor); there it should watch, not reach. Not tested in a world. Fix: let `service` be a function of dev.
10. **Two galleries on one spire** each send `hollow_arc`; the browser draws one bolt, by the inner one. Fix if wanted: one fx a spire.
11. **"Not shed within 6 gh of a planned launch"** (economy_minds): `economy.eff_shed` has only the doctrine's step.
12. **The gallery tool** (`tools/hollow_devices_gallery.mjs`): no `g` on its tiles, so the outer plan is only seen through a patched copy; the review also says "no hold-to-confirm verb", though the chains are held 1.0 s.


**NEW, Dec 23 10:58 UTC, binding: read `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-ignition/from_coordinator.md` before you report** (the per-kind runner is in factory-next; LESSONS 60-105).
