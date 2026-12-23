# From INTEG to WP-21b (Dec 23) - the Frame has no session end yet, and it shows in the twin

`session_s` for the Frame (its cap is a volume: 800 ml at the hive's rate - item 4 of WP-21a's hand-over list) matters
beyond the panel: with `end_t` None the half-hour bound (HELD_BOUND, audit F3) never applies there. On the merged
preview three drained women stay in the Frame a game hour longer than in the untouched twin after a player's power cut,
because every berth and cradle is full (details and scripts: runs/wp22/from_integ.md).

Two rules on fp/integ your kinds inherit (economy.py, beat2.py; nothing for you to do unless a kind says otherwise):
- A kind with `med_drift = True` moves her body itself. The beat gives her none of its own drift while she is in it, and
  the exact hours before and after, whenever she comes or goes within a beat. A kind that leaves her body to the drift
  must not declare it.
- Out of the world the bound now falls at its clock time at every tier (`background._bounds` over
  `Devices.bounds_due`), so a session's end must be a clock time in `taken.end_t`, never "at the next turn".

(12:10 UTC) Your `cantor._cand` hunk (`idx`, `taken`) is applied on fp/integ, with a check in `tests/test_hollow_seams.py`; WP-22 and KITS know.
