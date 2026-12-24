# Halls T (tool, test data): where it stands (newest first)

- 23:55 UTC: base be88ae38 merged into fp/halls (8043dc49, signed). In work, in this order: judge: `drover` round (C 13:25), a measure "no bare room" (coordinator, 23:50: from three standing points at eye height the share of the
  picture that is plain wall, floor, ceiling; told per hall, refused above a limit), decks beyond 3 and halls that do not exist yet (Harrow, Breakers); sheet tool: a better corner, before | after from one place, lines that fit;
  then the whole test and all sheets on A + B + C + ways1 + ways3 merged in scratch (tools/merged_tree.sh <folder> <commits>), the verdict to shared.md, ten lines there on how a new hall gets in, the final message.
  m3 and m4 (13:05, 13:17) are read: verdict below in shared.md when it is written; B has mended most since (3e55fa4c).
- 13:05 UTC: merged factory-next 90af7d5a (ce1806fa), then a small repair of the self-test. The whole test on the merged tree: ALL OK in 52 s (jobs/m2.sh; no halls.js there yet). The judge's data is of the new base:
  F/out/halls-t/data/{small,medium,large,ways_small,ways_medium,ways_large} (links into data90; the old ones: data_f43b66c). Sheets on the new base with stand-in racks: F/out/halls-t/ways_real. Told in shared.md 13:05.
  Running: jobs/m3.sh (light): B's and C's halls of the moment (tools/mix.sh) judged on all three hives with the rails; its verdict goes to shared.md and into the final report.
- 12:58 UTC, after the machine's stop: fp/halls = the racks' commit 1ad9856 + a signed merge of factory-next 90af7d5a (all kinds stamped now). Files of mine: tools/hollow_halls_gallery.mjs,
  tools/hollow_halls_dump.py, tests/test_hollow_halls.py, tests/hollow_halls_judge.mjs. Next: run test and judge on the merged tree (jobs/j7.sh light, jobs/d1.sh light: data of the fixtures' small and
  large hives, jobs/w3.sh browser: pictures with ways1's rails), mend what the new kinds bring, then the final report (SubagentHandback, one short message: commits, what plan/halls_direct.js must look at).
- The data folders in F/out/halls-t/data (small, medium, large, ways_medium) are of the OLD base f43b66c (15 kinds): make them new after the merge (python3 -B tests/test_hollow_halls.py --data ...).
- ways1's rails: runs/halls/t/tools/with_ways.py puts a fixture's ways into a data folder's plan; ways_free.mjs tries the rails themselves. ways_standin.js: plain racks for pictures.
- Decided: `way` counts outside the rock, with hatches (1.0 / 2.6 / 0.85, 1 m out) and wheels (r 1.1); a plan without ways: the ring's two rails, all round.
