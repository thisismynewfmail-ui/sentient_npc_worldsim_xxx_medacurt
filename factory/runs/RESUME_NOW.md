# What the coordinator was doing (Dec 23, 12:58 UTC). Newest state first; read after plan/cloud/recover_main.sh has printed its list

The owner's standing orders: work goes on until THEY give the order to stop; a single "continue..." must resume everything exactly; first of all the finished work goes onto the main hive branch, tested and mergeable with main; content boundaries in design/decisions.md; at the very end one more push, then stop for their check by hand.

1. The push to the main hive branch (claude/bold-tesla-5qkxg2, last pushed e96b79d3).
   - Candidate: factory-next 90af7d5a. It is a descendant of the hive branch: fast-forward (`git merge --ff-only`), never forced. main (a52843fd) merges into it without a conflict (`git merge-tree --write-tree factory-next origin/main`). main itself is NOT merged into the hive branch (it carries unrelated work of the owner).
   - Gate: runs/gate_state.md. Known and accepted: test_hollow_ground "days" (hives nobody watches, until wp30); suites that only miss a time limit while this machine is loaded (econz, panel_math, minds2, decks, background B6, growth, tools): to be run once in calm.
   - Before the push: the merged tree hive + main in a scratch worktree (smoke_server, test_hollow, rest-of-game suites), the real game looked at (plan/tools/look_live.sh: Tally Spindle and Carillon live, no half-finished machine shown), every commit signed, no private text in the diff.
   - web/js/input.js:153: the second requestPointerLock() has no catch: an "unhandled NotAllowedError" on slow pages (also in main): one line, then test_hud and test_admin_inventory_browser in calm.
2. Trial of wp30 on the preview (branch cand30, a12c72c6): findings in runs/wp30/from_coordinator_dec23.md.
3. Merges into factory-next go through plan/tools/next_merge.sh; suites on a commit through plan/tools/next_suites.sh.
