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

## N3 (minor) - ambient.py `_DECKS` (WP-05/ambient), social.py `_GROUPS`, growth.py `_ORD` / `_HEALED`, logistics.py `_CLEAN`: per-hive tables that outlive the world
They are keyed by hive id (or by a record's id()) and never emptied: the next world loaded in the same process has hives with the same ids ("h1"), so `_DECKS` / `_GROUPS` / `_ORD`
are only told apart by the key kept beside the entry, and `_HEALED` / `_CLEAN` keep every old world's records alive for the life of the server.
* Proposed: each module offers `forget(hives)` as background.py does now (drop the entries of these hives; `_HEALED` / `_CLEAN`: clear).  `manager.shutdown` already calls
  `forget(hives)` of background, growth, ambient and social when a module has one; logistics likewise once it offers it.

## N4 (small, visible) - web/js/game.js `on('container', ...)` (~line 254): a refresh re-opens a window the player has just closed, and every refresh plays the opening sound
The server now marks every `container` message but the opening one with `"refresh": 1` (interact._send_container; logistics' own refresh after a vault changes goes through it).
* Reproduction: open a vault chest, close it (Esc) while the hive draws from the chest in the same tick: the refresh sent before the server read the close arrives after it -> the
  window comes back.  And: each transfer inside an open chest plays the chest-opening sound again.
* Proposed (game.js is not in WP-30's list):
  ```js
  on('container', (m) => {
    const w = this.ui.find('container');
    if (w) w.obj.refresh(m);
    else if (m.refresh) return;                     // (closed meanwhile: the refresh was already on its way)
    else this.openWin(new P.ContainerWindow(this, m));
    if (!m.refresh) this.audio.open();
  });
  ```

(N1, N2 repaired by kits: 7dcaa31, 2f68811.  N4 repaired by kitc: 0998f52.  All three are in my branch since b6cafe9 / f0a7842.)

## N5 (alloc.py / cantor.py, WP-22; beat2.py, integ) - a woman whose machine is done with her, and no bed free: nobody offers a pen
The living economy leaked its women into the corridors, near and far: with every berth and cradle taken the Cantor finds no place for a finished session (`via` none, "no free
place"), pens are never offered, 25 clock s past the end the restraints open (HELD_BOUND), stage "loose" - and out of the world nobody ever fetches the loose.
* Measured (probe_bound.py, probe_leak.py; small labour hive as hive_gen2 grows it, the 14 live kinds, 2 Keepers + 2 Sentinels, 20 clock s a beat): 17 set down at the bound in the
  first day; in the real world at 40x with the player inside 12 of 19 loose by hour 36, 0 women in the labour machines, banks falling.
* Repaired in WP-30's own files, because without it nothing lives: `background.foresee` (the sessions that end before the next decision are told to it as "done" at this one),
  `background.turned_away` (after the decision whoever still has no place goes to a pen: the nearest lit one with room), `background.catch` (a loose captive out of the world is met
  on the round of the hive's Keepers and Sentinels), all on `background.to_pen`.
* What remains for the allocator's owner: (a) the same for a kind's own exit without a session end - the Frame's "drained", integ's F5 (runs/integ/notes.md): `turned_away` reads
  `cs["ask"]` "replaced"/"parted" and the session ends only; the clean place is one more destination in the plan itself: "pen" when no store or recovery place is free, for the
  reasons done / drained / replaced / parted; (b) the pens' room in `capacity_left` (they fill first now).
* For integ (one line, so that the stand-in twins live by the same rule as the game): `background.turned_away(H, hive, now)` in `beat2._run` right after `CANTOR.decide`.  It is
  idempotent (once per decision); `manager._hive_beat` calls it after `beat2.run` today.

## N6 (background.py, for integ to know at its merge) - the move budget was a tenth of the need out of the world
`io_moves` = min(6, 4 x beats-per-decision - every pending move): far 3.6 moves a game hour at most, remote 1.7, near 10 - a small / medium / large hive needs 6.5 / 10 / 15
(plan 5.10).  A large clinic left to itself: 47 women let go for want of power within two days, banks 0.08 / 0.10 / 0.49, gel 0, every labour machine wanted and empty with 34-60 fit
women waiting (probe_want.py).  Now a move that is due lands in a tick between two beats too (`background.land_between`, called by `manager.step` when no beat ran in the tick; told to
the next beat's ledger with its time) and `io_moves` allows IO_MOVES for every 30 clock s until the next decision at every tier (`H.lands_between`; stand-ins without it keep the old
formula).  Same hive after it, three days at 20 and at 120 clock s a beat: every woman held or resting, banks 0.86-1.0.

(N5 a/b and N6 are taken up by fp/wp22 (56e28b66) and fp/integ; nothing of them is left here.)

## N7 (tests/test_hollow_ground.py `days`, KITS) - the looms stand empty because nobody needs what they make: the check asks the wrong thing
Dec 24, on 3076f61c + fp/wp30 (`out/wp30/loomneed.py harvest medium 5`): at every decision 9-18 women pass the loom's gate, 4 looms are free, movers are left - and the loom's want is 0.0 (0.22 in the first hours, for lumen only):
plates 10 / 10, silk 8 / 8 (`economy` targets 6 + faults + 6 x queued growth, 2 + 3 x missing crowns), lumen over its 24.  Nothing in the stand-in's four days uses a plate or a thread (`stats.used`: lumen 101, water 94, gel 23), so by
5.3 no order is written, and a loom is no harvest or archive hive's own kind (no 0.3 floor).  Nobody is turned away and nobody is lost on her way.  In the labor hive (its own kind) somebody sits there at 23-28 of 37 looks.
* Proposed: "somebody at the looms at 40 % of the looks" -> "at 40 % of the looks at which the loom's want is over `alloc.THRESHOLD`" (`cs` holds no wants: ask `alloc.wants(need_vector(levels), snap)` as the probe does); or let the stand-in use plates (one queued growth).
* The bank half of the same section: its beat is `beat2.run` alone, without `land_between` and `turned_away`, as no hive of the game is beaten (banks 0.34 / 0.26). As the game beats them (`out/wp30/gamedays.py`): 0.6 and over in 12 of 12 hives (seeds 3 5 7 11).

## N8 (merge order) - fp/wp22 must not be merged without fp/wp28
`cantor._injured` (fp/wp22) calls `dev_cradle.breaks`, which only fp/wp28 has: without it every read of every woman raises (4600 errors in four game days), no machine is staffed, the banks fall to 0.05. With both: green (trial merge wp30 + wp22 + kits + wp15r3 + kitc + wp28,
no conflict in any source file; fp/integ conflicts with factory-next in four test files).

## N9 - reds of factory-next 3076f61c itself, not of this branch
* test_hollow_plan_msg: `h1:murmur:1`'s anchor lies outside its hall's box (D5.3 or hive_gen2); the stamp queue's check by chance.
* test_hollow_cantor2 F2: with ganglion, lexicon, murmur and yoke live no rest kind is gentler than they are for scream / restless_h / defy_with (`alloc.check_answers`).
* every start prints: "murmur: exit[1] asks dev.proc.restless - the Cantor cannot see it" (kspec/murmur.py).
* test_hollow_cantor2 "finding 8" is red with this branch (the swap in `background.move`); fp/wp22 d311e38e has the check in its new form.
