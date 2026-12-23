# needs.md - WP-D3.1 carousel (repair 1; seen on fp/d3-carousel with factory-next d219a82a merged)

Closed since the first round (the merges brought them): the registry's clean interpreter, the red load of a kind whose dials only go
down, `lock` in the safety suite, `economy._fail` in the fuzz, HOLD_KINDS in the factory client suite.

## Tests (their owners')
1. **`tests/test_hollow_factory_client.py` line 1439 (kitm): NameError `ONLY`** with any `--kind`: ONLY is a name of the JS half; the Python half calls it `KEYS`.
   Every line after it is lost, for every kind. Fix: `check(per <= HEAP_KIND or KEYS, ...)`. With that one word changed in a scratch copy: see report.md.
2. **`tests/test_hollow_kind.py` player_after (wp31r): two clocks half a second apart are compared.** The course without the act is noted once a second, the act ends at
   12.51 s, so it is laid beside 13.0 s (every other act ends at 12.5: beside 12.0). Her oxygen comes back by about 0.07 a second there, so
   "after the player's cloud: body.spo2 97.5497, 97.5862 without it" is red - also when `do_cloud` is a bare `return`. Fix:
   `plain._walk(span + 20.0, step=0.1, every=0.1)`; tried in a scratch copy: all of U-S green, with do_cloud as it is.
3. **`tests/test_hollow_people.py` fit and devkit `check_fit.py`: a carried kind's woman is left standing while the machine turns through her.** Patch:
   `runs/d3-carousel/people_fit_carried.patch` (she is placed by `D.carriedFrame` after the frame; the still parts are laid out anew each moment,
   in her place's frame). Until it is in, the suite's fit line stays red for the carousel (wheel.bone 12 cm and the like: false).

## Economy
4. Nothing consumes the study `reflex` yet (the bell teaches it).

## Look
5. bmat's `chitin` has one fixed gloss (uGloss is no per-draw value): a kind cannot make one part duller than another. The broad highlights on
   the carousel's disc and hub are broken up by raised scutes only. A `MATTE` variant of the material would serve many kinds.
