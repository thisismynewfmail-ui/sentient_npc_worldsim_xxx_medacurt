# WP-24 verifier probes (run from the v-wp24 worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <probe>)

| probe | what | result |
|---|---|---|
| p01_esc_hold_alien.py | R2's ESC_HOLD with one of the Hollow at 8 / 5 / 3 m | no alien or 8 m: 0 of 5000 forced swaps; within 6 m hers 2.02 vs the away-escape 2.07: 652 / 463 / 262 of 5000 swap (b .95/.8/.6) |
| p02_heard_pattern.py | a MindSpec phrase row with the design's "%s.<word>" key | _event formats it (strand.bell line); _heard speaks a generic fallback ("Gods help me.") |
| p03_window_roundtrip.py | a ripe plan, a member loose by day (no release); JSON round trip of the social records | window opens ("release") by day; round trip carries on (no error, rumours refound) |
| p05_event_mode.py | an event forcing a mode that is not one of the kind's modes (the Consoler's phrase -> watch) | KSPEC row built, mode never forced (force None) |
| p06_stale_dark.py | a deck failed while the hive was far; the player back near | dark_t stamped 48 game hours after the failure; a held woman is told "dark" now |
| p07_loom_rows.py | the v1 loom's row adjacency in a stand-in hive | 2 background pairs among 3 looms 3 m apart (ok) |
| p08_pen_whisper.py | two penned women, one knows a door rumour, two game hours | in the world 0 of 20 runs pass it; out of the world 20 of 20 |
| m2_seed_*.log | test_hollow_minds2 --no-world seeds 1-12 | all rc 0 (world whisper count 113-153 vs 130 expected, 20 % band) |
| cm_seed_*.log | test_hollow_captive_mind --no-world seeds 1,5,7,11-25 | all rc 0 (base fails seeds 1 and 5: one voice) |
| out/wp24-v/mut/{a,b,c} | mutations: social.bg ignores remote; help phrase no rumour; on_release no-op | a survives (not caught); b, c caught |
