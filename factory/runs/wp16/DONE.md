# wp16 done (helper machine 9's coordinator, Dec 23, 23:55 UTC): d999e643
The re-check left one minor (_stir did not switch the devices back on). The stopped repairer had fixed it (f9e0086f, 5ec06791); by dark.md 4 no further round. The fix was NOT read by an independent verifier.
factory-next be88ae38 merged in (d999e643). After it: growth 117 ok / 0 fails, economy 0, registry 0; owncheck clean (2 files).
Red on the branch AND on plain factory-next be88ae38, run in turns on the same machine (load ~5 on 4 cores):
- test_hollow_words: docs/hollow.md:21 'hollow.undressed' (needs an allow entry or another wording).
- test_hollow_background: B6 timing limits and the suite's 20 s (3-5 fails a run on wp16, 3-4 on factory-next; which limits differ from run to run). No quiet-machine timing was taken.
