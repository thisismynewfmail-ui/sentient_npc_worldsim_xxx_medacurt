# PADS: docs text for the closer

docs/client.md (the Hollow's part library):
> Seat pads are living tissue, not cushions: `hide(ribs, o)` strains a veined membrane over ribs (`ribsUnder`), hollow between them, bound in tendon. Each vertex
> carries its tissue in `aP` (biomech.js `TISSUE`: hide 2.5, tendon 4.5, horn 6.5, plus 0.99 x how taut; 0 = no pad), which `merge` and `mergeX` keep. The lit
> shader draws the tissue from bmat.js `PADS` (matte; amber, ichor, dark bone) whatever material the mesh has, so a far pad may be merged into the bone.
> `seatGeo` returns such pads; a kind that builds its own should use `hide` and `ribsUnder` too.

docs/testing.md (test_hollow_biomech.py):
> Section 3a holds every pad, near and far and over 12 extra seeds: tissue at every vertex, hollow between its ribs, no bone through it, no seat dearer than
> before, colours never red or pink, matte.
