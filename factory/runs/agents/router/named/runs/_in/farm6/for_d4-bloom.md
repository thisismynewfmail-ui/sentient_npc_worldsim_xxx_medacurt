# From KITM (the trial tree: all 33 kinds live), Dec 23
1. **BLOCKER once live=True: the row does not load, and with it nothing of the Hollow does.** kspec/bloom.py says `verbs={}`; a LIVE holding kind must declare `free` in the row itself
   (kindspec._cross: "every holding kind offers 'free' (release)"; the row is checked before dev_bloom's controls are compiled into it). At 380d73b with live=True:
   `_Bad: kindspec bloom.verbs: every holding kind offers 'free' (release)` on `import sentient.hollow.kindspec`. Fix (proved in the trial tree): `verbs={"free": "release"}`, as kspec/arbour.py does.
