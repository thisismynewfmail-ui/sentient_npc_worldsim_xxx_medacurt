# WAYS0: docs for the closer

Already on the branch, because suites hold them to the registry: `docs/hollow.md` (its generated tables, and the four sentences
around them that counted the kinds or named the ids) and the nine pages `docs/hollow-kinds/<key>.md` (each "Status: planned"; the
kind's own package replaces it).

## To do in the docs

1. **Copy the design in.** The nine pages, the nine rows and the suites cite "the design of the factory's transport (transport.md)"
   by section. The file is only in the factory's scratch folder (`design/transport.md`); it belongs in `docs/factory-design/design/`
   beside the others. No path is written in the pages, so nothing has to be changed when it moves.
2. **docs/content.md / docs/hollow.md, the blocks**: nine new blocks, 519-527, `hdev_shunt` ... `hdev_litter`. The registry has 528.
3. **docs/testing.md**, where the suites are described:
   * `test_hollow_registry.py`: 56 kinds (v1's 14, the factory's 33, the Works' nine). It holds the generator's table and the
     allocator's model to a Works kind from the day they know it; until then it says how many the layout places.
   * `test_hollow_factory_client.py`: 56 kinds x 4 devices; the fifth group file, `kinds_yard.js`.
   * `test_hollow_panel_math.py`: 56 loads, 42 projections, 15 kinds in NO_EXPOSURE.
   * `test_hollow_kind.py --kind <a Works kind>` runs a stub as if it were live, as for the 33. The layout places none yet, so it
     stands on a bare anchor in the first hall of its row until `--respec` after ways1.
4. **docs/client.md** (the Hollow's device modules): `kinds_yard.js` beside the four deck groups; `devices.js` merges five.
5. **docs/hollow.md, growth** ("what grows next"): a kind that makes nothing answers the need of what it keeps or carries
   (`growth.ANSWERS`: the Ossuary Stacks the solid stocks, the Decanter the four fluids, the Shunt the ways).

## A comment in a file that was not mine

`web/js/hollow/kinds_common.js` line 3 lists the four aggregators (`kinds_fold.js` ... `kinds_every.js`); `kinds_yard.js` is the
fifth. One word in a comment, for whoever next edits that file.

**Dec 23, 15:35 (coordinator): the block numbers in this paper are old. The preview contains main now; the nine stubs get 597-605, appended after the socket (596). See runs/RESUME_NOW.md, section 0.**
