# kitw: ready on fp/kitw (tip ffdb858e, factory-next 46b0af4b merged)

One line an item. Every row has a test that fails without the repair.

- 1 unconscious (e8a196cc): will flags are 0 from the update she faints in (v1 kinds too, on purpose); what reached her is one dim memory on waking or release; your own `faint` / `collapse` row is her memory of it.
- 2 event names (e8a196cc): `wake gem pulse band taken_*` act by themselves only when your row has no event of that name. Galley, stepmill, carousel may keep theirs.
- 3 event thoughts (e8a196cc): THOUGHTS under an event's line key are thought with the event, in place of the mode's, one per 2.5 s floor of event lines at most; for `phrase` / `tap` about half the time. v1 events too.
- 4 a faulty kind (e8a196cc): costs that kind its words only, one log line. NOT whole: see kitp below.
- 5 `kindspec._mind` (20e7e083): refuses at load, naming kind and key: a bare `%` (double it or write "per cent"), an unknown emotion, gaze or shout, a mode without signs, a mode named `talk` or `limp`.
- 6 once-a-hold flags (e8a196cc): `ev:`, `sight:`, `hive` stay for the whole hold.
- 7 memories (e8a196cc): use `captive_mind.remember(H, n, text, valence, importance, tags=(), kind="hollow", who=None)` instead of `n.mind.remember`. Equal ones of a hold join (n, rt); 40 a captivity at most; her own are never pushed out for one. Direct `n.mind.remember` calls tagged "hollow" are folded every 30 s in the world, on return and on release, but can still push hers out when her memory is full.
- 8 flinch (e8a196cc): by `mind.class` (urgent if afraid, resisting if brave), else the mode with the most struggle (sg >= 0.2). No special name needed.
- 9 `talk` (e8a196cc): the framework's own talk is known by its own mark, not by the name.
- 10 neighbours (fc774996): `social.range` is the real distance between places in one hall, inside one machine and between two. Beyond it a tier knocks (x0.3) and a trunk taps (rumours, no ties between strangers), the same near and far. This is also kits' item 12. `ambient.event` and `social.bond` stay: dev_lung, dev_ganglion and dev_yoke on their branches call them.
- 11 a promise of help (e8a196cc): +0.2 hope once a conversation (60 clock s of silence end it), half as much each further time.
- 13 fixtures as sights (71a6fd67): a kind with `slots` 0 and `amb.sight` is a sight while it is on.
- 14 dropped hives (03668b29; check in 77f77b91): `ambient.forget(hid=None)`, `social.forget(hid=None)`; None = the whole world; idempotent. Nobody calls them yet.
- repair of 7 (77f77b91): with her memory full, or at 40 of a captivity, a new memory lighter (importance x strength) than the hive's lightest is NOT kept and `remember` returns None. Give what matters a real importance.
- repair of 11 (77f77b91): anything said to her carries a conversation on; 60 clock s of silence end it.
- repair 2 of 7 (ffdb858e): repeating a memory keeps it fresh, it never makes it weigh more than its importance.

## For others
- galley: event mode `flinch` has no signs (add a spec row and hm). shelfward: `events.learn` feels `defiance`. ignition: `events.grounded` feels `relief`. mindseye: `events.smear` feels `amusement`. All four are refused at load until changed to a name from life/mind.py EMOTIONS / given signs.
- somnarium: `dream()` should call `captive_mind.remember(..., kind="dream", tags=["dream"])`.
- kitd: devices.py `Kind.tick` docstring names `captive_mind.on_event`; it is `captive_mind.tick` (events argument).
- (DECISION NEEDED, see needs.md; the patch is split into a kitp half and a kitw half, and also applies to factory-next edca05be) - kitp: panel_text.py loads all kinds at once at import, so a syntax slip, an exception or a bad DONE / LOG table in one klines file still stops the manager's import. `runs/kitw/panel_text.patch` (panel_text.py + the check in test_hollow_minds2.py) is the repair, tried in a copy; it applies to fp/kitw ffdb858e. kitp's coordinator_notes.md did not name this item at 11:30: somebody has to give it to kitp, or allow kitw the file. The check is red without the panel_text.py half, so it is not on fp/kitw.
- WP-30b: call `ambient.forget(hid)` and `social.forget(hid)` where a hive is dropped, `forget()` at a world's unload (item 14).
- kitd: when she faints in the same update in which her device works its second, that one second still reads the old will flag (devices.py order; read in the code, not reproduced).
- whoever merges fp/v1txt with this: captive_mind.py conflicts in 4 places. `runs/kitw/v1txt_merge/captive_mind.py` is the resolution for a4aa247 (kitw's `_remember`, v1txt's `_held_in`); captive_mind, minds2 (--no-world) and lines pass on it.
- merging into factory-next: tests/test_hollow_minds2.py conflicts in one place (sec_forget beside kitm's main_kinds): keep both (found by the verifier at 77f77b91).
