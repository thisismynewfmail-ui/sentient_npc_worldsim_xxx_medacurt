# The factory build is paused (Dec 18, 2026, ~06:00 UTC)

The owner paused the build to test resuming it after days of inactivity. Nothing in flight was lost:

| what | where on GitHub |
|---|---|
| verified, merged work (phases I-A and I-B: 12 of 32 groundwork packages) | this branch, `claude/bold-tesla-5qkxg2` |
| the trunk (this branch + WP-17, background simulation) and the up-to-date resume kit | `claude/bold-tesla-5qkxg2-wip/factory` (its `docs/factory-build/README.md` and `STATUS.md`, section PAUSED) |
| every package in flight, at its last commit (WP-13+20, WP-14, WP-15, WP-18, WP-19, WP-10b) | `claude/bold-tesla-5qkxg2-wip/<package>` |
| the coordinator's state: reports, verdicts, finished stages, the exact relaunch arguments | `claude/bold-tesla-5qkxg2-wip/coord` (`factory/runs/PAUSE/README.md`) |

To resume, ask Claude in this session to continue; it restores the trunk, the package branches and its own state from
those branches and relaunches each package at the stage it stopped in. This file is removed when the build resumes.
