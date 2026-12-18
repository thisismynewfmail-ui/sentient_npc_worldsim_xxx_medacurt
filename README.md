# The factory build's coordinator state (snapshot)

Restore with: copy factory/ over the scratchpad's factory/ folder (/tmp/claude-0/s/700943689241/scratchpad/factory/, or
whatever the session's scratchpad is, symlinked to that path), after docs/factory-build/README.md's steps 1-3. It holds
every package's reports, verdicts and doc deltas (runs/<id>/), the finished stages of the workflows stopped at the pause
(runs/<id>/journal_<stage>.json, runs/PAUSE/), the scripts (plan/), and the design tools. Logs, pictures and staged copies
of the tree are left out.
