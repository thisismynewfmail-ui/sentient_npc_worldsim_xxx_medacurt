# Verdict: WP-13 Registry sites refactor + WP-20 Framework v2 (FRAME bundle, fp/wp13 @ 1f1b076)

DRAFT 2 (heavy parity runs still finishing; rewritten when they are in).

Verifier worktree `.claude/worktrees/v-wp13` (detached at 1f1b076); base = factory 76526d4 in the scratch worktree
`runs/wp13/verify/base76`. Probes, scripts and notes: `runs/wp13/verify/`. Logs: `runs/wp13-v/logs/` (head) and
`runs/wp13-vbase/logs/` (base).

## Findings

1. BUG - a freed place keeps publishing the look of the woman who left it.
   `HollowManager._heal` (manager.py:316-319, run at every load) frees a dead or vanished occupant's place
   (`dev["occ"][slot] = None` + `Devices._leftovers`) without touching `dev["looks"]`, and `Devices.state()` builds `lk`
   from `dev["looks"]` for every place without checking `occ`. Probe `verify/probe_ghost_look.py` (the manager's own
   `_heal` on the stand-in H): after `put_record` lk = [her look]; after `_heal` occ = [None] and
   `state()["lk"]` = ['a:f9dfca:624028:3:e070a0:2:3a4a3a:1:6a4a2a:167:0:63843'] - the dead woman's look on an empty place,
   also saved in hollow.json. G-1 says the look is cleared at every release; with the chunk hand-off (TILE_V2) browsers
   would draw a stand-in in an empty device.
   Fix (devices.py only): clear the place's look in `Devices._leftovers` (the every-way-out hook `_heal` also calls) and
   publish `lk[i]` only where `occ[i]` is set (also covers `_act_kept`'s bare `occ[slot] = None`); a framework2 check
   that frees a place through `HollowManager._heal` bound on the stand-in, and through a bare occ write, and asserts
   `lk[i] is None`.

(more pending: old-save looks probe, holds parity, creative)
