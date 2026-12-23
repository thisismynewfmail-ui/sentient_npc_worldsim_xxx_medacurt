# needs.md d4-thorn (read in the code, not yet proven by a run)

## For everyone
- `bmat.js`: membranes have only the BREATHE variant; CLIENT's `memb`+`SWAY` does not exist. Use membF+BREATHE with aW/aT.
- `bmat.js`: a lit material's base colour is per material, not per device: "x turns grey -> gold" needs a second part (GROW) or `cryst`.
- `kinds_common`/`devices.js`: `parts()` merges with merge(): the shader channels aT aW aR aK are lost. Build animated shapes in build() and share them in D.S.g.
- `chores.do` (fp/wp23) spends a chore's `needs` itself after your effect returned True: do not draw them in the effect.
- `Devices.release_record`: a value written into her record inside `give_back` (n None) is overwritten afterwards; only sm["med"] survives.
- Exit rules read ah.* as None out of the world: decide exits by med.* paths.

## For wp31r (test_hollow_kind.py)
- U2: a kind whose med field moves only on some visits (thorn: plasma on press visits, titre by a closed form over days) needs a way to say so. Proposed: `REACH`/a bed profile named by the kind's tests file for U2's woman.
## For WP-28 (drift)
- med.titre of a dosed woman is a closed form of her dose times (panel_math.thorn_titre over med.dose.ts); the Thorn's work() writes it for the hive's women. The generic drift must leave titre alone while med.dose.ts is set and its hive stands; freed women: -0.05 a day after dose.peak.
## For whoever closes minds2
- test_hollow_minds2.py M4 asserts that no factory kind is live: any live kind turns it red.
