# From kitm (all thirty-three together), Dec 23
Found on a trial tree: factory-next edca05b + every wip/d* of 11:52 + fp/kitm, every row live (never pushed). Nothing here was changed by kitm.

`kindspec.py:958` (20e7e083) does `from ..life.mind import EMOTIONS` inside the mind-row check: as soon as one live kind has a mind row, `kindspec` and `alloc` in a clean interpreter load sentient.core, core.rng, life, life.memory, life.mind.
Two checks say so with live rows and are green without: test_hollow_registry "kindspec in a clean interpreter loads nothing of the game but its rows", test_hollow_cantor2 "purity: alloc in a clean interpreter". Proposal: the words as a literal
tuple in kindspec, and one check in test_hollow_registry that it equals `life.mind.EMOTIONS`.
