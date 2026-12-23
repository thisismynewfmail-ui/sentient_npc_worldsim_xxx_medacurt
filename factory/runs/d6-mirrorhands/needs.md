# d6-mirrorhands: needs (faults in files of others; none edited)

**For everyone**
- For everyone: `kindspec._event` (sentient/hollow/kindspec.py, `from ..life.mind import EMOTIONS`) loads life.mind for any row that declares an event. The first live kind with events turns two checks red: test_hollow_registry "kindspec in a clean interpreter loads nothing of the game" and test_hollow_cantor2 "purity: alloc in a clean interpreter". Both pass on bare factory-next edca05be. Fix: a plain tuple of the emotions' names in kindspec, with a suite check that it equals EMOTIONS.
- For everyone: the anchor block is still drawn. My stool no longer hides it (the old mantle that did stood in her shins and through her skirt), so a grey slab shows at the seat until kitc's item (10:40) lands.
- For everyone: a number passed to a function that V8 does not inline is boxed, and so is one it returns (`glowStep`, `c01`, `Color.lerp`, a `dt` argument): 16 bytes a call. Write it out, or pass the record.
- For everyone: the scratchpad's top folder is shared (LESSON 102). My `ci.sh` there was replaced by the Mending Arbour's, and I ran theirs once by mistake, at about 11:22 UTC. git refused all its arguments: nothing was staged or committed, and fp/d2-arbour is as its builder left it.

**Others**
- tests/test_hollow_controls_fuzz.py, section S4, calls `ECO._fail`, which does not exist. Fails on bare factory-next too.
- test_hollow_economy (3 s) and test_hollow_cantor2 (3 s; A12's 3 ms) miss their time limits here, on bare factory-next too.
- **Palate**: the design gives its recipe +0.5 x `study.hands.cooking`; when I looked, neither economy.py nor fp/d2-palate read it. The machine learns cooking and cranks the spool, to no effect. My panel shows no gain.
- **economy**: no rule for the fine plate at 0.1 x crafting; `_stale:hands` lowers every skill at once; `ECO.learn` writes no stats.
- **loom**: no public way to add a fault; this kind sets `flaw` on the loom.
- **devices**: exertion of 0.1 or more reaches hyperthermia in one huge step; 0.08 is what a kind can use.
