# d2-palate: what other packages need to change

## Expectations written for "no factory kind is live yet" (each fails only once `palate` is live)
- tests/test_hollow_minds2.py: "no factory kind is live yet: the MindSpec tables hold only a test's kinds".
- tests/test_hollow_growth.py U6: "a non-live kind is never grown".
- tests/test_hollow_captive_mind.py: "every device kind's every mode is reached": its generic scene has no set-up for
  `palate.nausea` and `palate.remember` (both reached in tests/kinds/palate.py by REACH).
- tests/test_hollow_chores.py: "the hub's fallback" counts every kind with a named service table (18 now).
- tests/test_hollow_factory_client.py N-5b: asserts exactly 40 cases; a live holding kind adds 4 (moved: none).

## wp31r (the runner)
- U-W compares "out of the world" (every flag at mind.bg) with a twin where only the flag under test is pinned and the
  others are 0. With two flags on one product (palate: refuse 0.15, feign 0.05) `feign` misses by the other flag's 10 %.
  Pinning the others at bg makes it pass (0.01736 against 0.01702); shown with a private copy of the runner.
- U4 asks for every word of mind.events to come through the device's event list; `phrase` (and `tap`) reach her by
  ah["phrase_ev"] and captive_mind._heard. tests/kinds/palate.py proves the row works.

## kits / kitc
- Devices.geometry publishes g.ax = the gut's centre. The model must stand at its own anchor: when TILE_V2 turns on,
  leave `ax` out for `palate` (tests/kinds/palate.py fails until then, on purpose).
- A wrong lock answer has no noise hook.

## The feeding side (framework)
- Home gel hushing the women fed with it, and gel_q lowering refusals of meals, are not read by the feeding code.
