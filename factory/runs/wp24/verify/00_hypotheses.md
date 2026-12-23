# WP-24 verifier: what would be wrong if the builder cut a corner (written before running anything)

1. MindSpec tables only exercised by a synthetic kind; import-time build may skip rows, or the v1 rows may not agree.
2. Persona test no longer iterates KIND_MODES for every kind (18+ rule).
3. Will flags read outside kindspec.will, or the bg constants missing/ignored.
4. ambient.update not gated by background.ambient_on; words told out of the world; WORD_GAP in clock s not real s.
5. on_return re-telling events repeatedly; stasis not respected.
6. social: F2 broken indirectly (contagion/rumours -> more crown pulses / harsher answers; notes/orders/moves written).
7. PHRASE_FX numbers differ from CONTROLS 2.14; tap hope; habituation unbounded or broken.
8. D8: distressing filter reading the wrong field; fade not stated / not implemented.
9. D4: memgap raw reaching persona; fade > 5 game days.
10. test_hollow_lines DEVICE_MODES not really from the dump.
11. The 30 s mode check weakened (e.g. a mind that never changes passes).
12. ESC_HOLD: the HollowEscape held even when she should stop (caught, no route, out of the hive), or outside a hive.
13. Devices.say not bounded (deque maxlen 8) or written out of the world.
14. M8 cost fake (measured on an empty loop).
15. Save/reload: sm["soc"] ties keyed by int nid become str after JSON; tt/kt lost; hive["social"] not serialisable.
16. Out-of-world step and catch_up: fades wrong after a long absence; social 'off' tier.
17. Determinism: world whispers draw from the global random stream, shifting other seeded suites.
18. Exceptions in social/ambient inside the mind tick break the tick.
19. Content: new strings (amb.*, soc.*, plan.*, phrase.*, tap.* thoughts, words) sexual / wet / girls / childbirth.
20. Plans moving bodies (teleport) or overriding restraints; escape while restrained.
21. Old saves / v1 hives broken by new keys (test_hollow_saves, v1 pin).
