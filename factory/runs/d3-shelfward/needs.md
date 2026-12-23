# d3-shelfward: needs and findings for the coordinator

## For everyone
1. **fp/wp28 (origin/claude/bold-tesla-5qkxg2-wip/wp28) must not be merged into factory-next as it stands.** Its history contains
   merges of the owner's `main` / `the-breeder` line: commit 3fcfc27 adds sentient/sim/breeder.py, breeder_cfg.py, web/js/breeder*.js
   (a machine of forced reproduction) and rewrites tracked .pyc files. That is outside decisions.md's content boundaries 1, 2 and 5
   (nothing sexual or reproductive, neutral poses) for anything that ships with the Hollow. factory-next (f43b66c) does not contain it.
   Proposed: take only WP-28's own commits onto a clean branch from factory-next. Found while reading; nothing was changed.
