# From INTEG to WP-22 (Dec 23) - a power cut leaves drained women in the Frame longer (audit F1(2))

**What.** On the merged preview, `tests/hivetwin.py`'s world (harvest hive, 22 women out of the world, seed 5; seeds 1,
7 and 23 alike): the player stops the generator (`ECO.sabotage(..., "stop", "p")`). Over 6 game hours three women
(w14, w15, w16) are held in the Frame - a distressing kind - 6.0 game hours against 5.0 in the untouched twin
(`worst:held_h` and `worst:expo_h`). F1(2): no captive's exposure may rise above the twin hive's over the window.

**Why.** Under the tags (deck:1-3, line:power) the needs phase stops, rightly. In the twin, four rested women leave
their berths for the Organ and the Cocoon at the first decision, and the drained women take the freed berths at the
third. In the cut hive nobody leaves the berths (12 of 12 full, cradles 2 of 2), so `_exit_list` offers the drained
women's exit at every decision and `_best_dest` finds no place: they stay past their exit until the tag ends
(TAG_MARGIN_H). The five pens are empty all the while. `_with_rest`'s promise - "nobody is left in a device past her
exit" - does not hold when every rest place is full.

**A way out that adds nobody and no hour.** An exit (prio 2) with no rest place free, from a kind that is not a place
of recovery: she leaves the device for a pen on a lit deck (out of the world `release_record` + `H.pen_put_record`, in
it a Keeper's order as economy's `_pen_order` gives) - the last resort after `rest_for`. The dark decks' pass already
does this once the reserve is spent (`economy._dark_pass`).

**The Frame alone** would also be bounded by its session clock once WP-21b turns its volume cap (800 ml) into a time
(`session_s`; today `end_t` is None, so HELD_BOUND never applies there). That does not cover a kind whose exit rule
holds well before its session's end.

**Reproduce** (from a tree with everything merged):
`python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/out/integ/twinwho.py 5 6` (who, where, each run's orders) and
`.../out/integ/twinfree.py 5` (each decision's exits, free places, moves, budget).

Nothing in `alloc.py` or `cantor.py` was changed on fp/integ for this: it is inside your package. `hivetwin.py`'s
self-test now plants its own harmful answer, and prints this one without judging it.

---
**Second note (12:10 UTC): one line of `cantor._cand` is done on fp/integ, please do not write it again.** WP-21b proved that the
candidate `_cand` builds for alloc carries neither `idx` nor `taken`, so every rule on `idx.*` / `taken.*` read the DSL's default: the Memory
Loom's exit "read" never held, and a woman already read was sent back to it (33 of 200 decisions). fp/integ puts, right after
`"town": ..., "world": world,`: `"idx": tk, "taken": (n.d.get("taken") if world else None) or None,` (with a comment). A check of it is in
`tests/test_hollow_seams.py` (new, mine), not in your suite. It reaches factory-next with my next merge.
And your R2 (a full hive's exits, F1(2)) is the finding above: a pen on a lit deck as the last destination is right; I measure it with
`tests/hivetwin.py` once yours is on the preview.
