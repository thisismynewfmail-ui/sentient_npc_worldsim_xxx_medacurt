# kitw needs: one decision about sentient/hollow/panel_text.py (kitp's file)

**Fault** (item 4 of kitw's brief; also on factory-next edca05be): panel_text.py ends in a bare `load_klines()`, which loads every kind at once at import. A syntax slip, an exception or a bad DONE / LOG table in ONE klines file stops the import of `sentient.hollow.manager`, and so the session.
**Reproduce**: from a worktree root, `python3 -B runs/kitw/verify/bad_import.py` (full path under F): `slip`, `done` and `raise` show `manager FAIL`.
**Fix**: load each kind on its own and log the faulty one. `load_klines` itself still raises for the suites.
- `panel_text.kitp_half.patch`: panel_text.py only.
- `panel_text.kitw_half.patch`: the check in tests/test_hollow_minds2.py. Red without the other half, so apply it together with it or after it.
- `panel_text.patch`: both. Applies to fp/kitw ffdb858e and to factory-next edca05be.
**Tried in copies of both**: manager imports in all five cases; test_hollow_minds2.py --no-world rc 0; on factory-next test_hollow_panel.py rc 0.

**Decide one**: (a) kitp applies its half and the coordinator lets the check in with it; (b) panel_text.py is added to kitw's allowed files and kitw commits both halves.
Three verdicts have failed fp/kitw on this; the last names nothing else. More repair rounds of kitw cannot change it.
