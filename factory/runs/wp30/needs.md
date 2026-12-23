# WP-30 needs (files other packages own) - written as found, newest last

Reproductions are scratch probes in F/out/wp30/ (F = /tmp/claude-0/s/700943689241/scratchpad/factory), run from a worktree root:
`F/plan/bin/hrun <id> light 400 F/out/wp30/<probe>.py [args]`.  `F/out/wp30/fixes.py` holds the proposed fixes as monkeypatches (`fix` argument).

## N1 (BLOCKS a living v2 economy) - cantor.py `_devices_snap` and `_dev_usable` (WP-22): no loom, memory loom or echo is ever staffed
A kind's published `st["on"]` is read as "switched off".  For the loom, the memory loom and the echo it means "somebody works here now": their `st0` is
`on: False` and only their own `work()` sets it once a woman is there - so an empty one is never offered a woman, for ever.
* Measured (small labour hive as hive_gen2 grows it, factory-next f43b66c, probe_staff.py): usable devices in the snapshot: loom 0 of 3, memory 0 of 1, echo 0 of 1.
  (WP-22's own suite had to switch its stand-in looms on by hand: tests/test_hollow_cantor2.py ~3012.)
* Proposed: a kind whose `st0(dev)["on"]` is False is off because nobody works it - never "unusable":
  ```python
  def _st_off(dev):
      st = dev.get("st") or {}
      if "on" not in st or st.get("on"):
          return False
      k = devices.KINDS.get(dev.get("kind"))
      return ((k.st0(dev) if k is not None else {}) or {}).get("on", True) is not False
  ```
  used by `_dev_usable` (`return not _st_off(dev)`) and `_devices_snap` (`"on": dev.get("on", True) is not False and not _st_off(dev)`).
  (The D-wave kinds whose st0 starts `on: False` need the same.)

## N2 (BLOCKS a living v2 economy) - alloc.py `_Need.gate_mask` and `_work_ok` (WP-22): out of the world nobody ever passes a gate that reads her body
The labour kinds' entry gates read `body.energy > 0.7` (loom, dynamo, and the D-wave lines); out of the world a candidate has no live body, every ordered comparison is
False - so in a hive the player is not standing in (everybody further than 72 blocks from the player) the wheel and the looms are never staffed, the power fails within
2-4 days, the decks go dark.  heart_fit already waives `kd.world_paths` for exactly this reason ("else an unwatched hive's Heart could never be refilled, ECONOMY 9.5");
the other kinds were left out.
* Measured (same hive, 96 game hours, nobody in the world): dynamo gate passes 0 of 19 rested women, loom 0 of 19; banks 0.71/0.73/0.86 at 16 h, 0.23/0.50/0.73 at 32 h,
  0.08/0.26/0.60 at 48 h, 0.06/0.05/0.47 at 64 h (dark).  With N1 + N2 patched: 0.98/0.96/0.98 at 16 h, 1.0/1.0/1.0 at 32 h.
* Proposed: for the women without a live body the entry rule without its body./mind. clauses (compiled beside the gate: `kd.entry_out`), the stops on her own context as they
  are; `_work_ok` the same way with `waive=kd.world_paths` for the entry only (not `c["waive"]`: the exits read the same paths and a waived exit clause fires).
  Working code: `apply(body=True)` in F/out/wp30/fixes.py.
