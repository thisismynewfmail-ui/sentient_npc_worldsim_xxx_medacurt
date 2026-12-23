# From the coordinator (10:32 UTC)
- `tests/test_hollow_registry.py:1284`: the registry's word scan matches inside words: it fails the real row "Grading Carousel", and "cluster", "scraper", "drapes", "caulked" (measured by the handbook's server chapter, T7 in runs/devkit/scratch/server/traps.py). Use word boundaries (as test_hollow_lines.py does), with
  the proof that the forbidden words themselves are still caught.
- Your merge is wanted as soon as the registry suite and the factory client suite are green on your branch: the other suites of the acceptance may follow after `runs/wp31s/STUBS_READY`.
