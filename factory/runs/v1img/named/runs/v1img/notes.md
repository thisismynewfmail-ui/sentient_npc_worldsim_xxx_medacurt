# WP-V1IMG repair - my checklist (the resumed repairer, Dec 23)

State at start: fp/v1img c2aa647 (f6e359e the back-shell redrawn + the people suite's body checks; c2aa647 WIP: the spine's
core thinner/darker, the ribs re-bowed). Worktree clean. The WIP was edited at 12:52:09 after the last gallery (g2, 12:51):
its shape has never been seen in a picture. people --no-browser and factory_client ran green on it (125209, 125227).

- [ ] confirm findings 1-4 on 6fdd179 / on today's tip (verifier's probes p3, p5, p6)
- [ ] what stands BEHIND a cocoon in a generated hive (v1 cradles hall, v2 deep_rock)? the spine is now 0.77 m back
- [ ] server footprint / collision / pathing / the crack chore's reach against the new depth
- [ ] finding 1: review f6e359e's geometry + test critically
- [ ] finding 2: review c2aa647; em checks proven; mutations
- [ ] render the final shape (g3), read it against the content gate
- [ ] findings 3-4: doc_delta hand-offs complete, crack's wording, kspec touches
- [ ] merge factory if needed (factory moved: 3756b6c)
- [ ] acceptance via hrun; owncheck; signatures; report.md repair section; repair_report.json

## Dec 23, second sitting
- [x] behind a cocoon: open floor everywhere (v1 cradles hall z 3..16 behind rows z 10/13; v2 deep_rock z 62..70/80 behind 66/74;
      ALCOVE_KINDS has no cocoon; growth fills only deep_rock's own slots) - the 0.77-0.92 m depth is safe
- [x] current code (c2aa647) re-run: people --no-browser rc 0, devices rc 0, factory_client rc 1 only on a per-frame timing line of OTHER
      kinds at load 15 (memory/organ/vine 0.08-0.10 ms) -> rerun `timed`
- [x] g3 rendered and read: no clip, no pod; look: dark squares on the towers' inner faces, chrome-bright foot flares, plank-like resin
- [x] hand-off text: runs/v1img/repair/handoff_text.py - 42 entries, each found once on factory-next f43b66c; applied to a scratch
      export: lines, words, captive_mind --no-world rc 0; registry's 2 timing lines fail the same before and after
- [ ] NEW GAP found by me: no check (builder, verifier, repair) ever passed the snapshot's `look`: her head turns to +-1.22 rad and
      pitches -0.5..0.6 toward whoever she watches; probe_look.py sweeps it (tall first)
- v1txt (words, icons), wp21b (v2 controls), clip (the other v1 kinds; reuses my harness) build on this package NOW: keep the harness's
  names stable (COCOON_JS, cocoon_checks, cocoonBands) and finish doc_delta early
- [x] GAZE GAP CONFIRMED: envelope_look.py (15 hairstyles x 4 heights x none/pride/sadness x 52 gazes) vs static_front.py via fit.py: on c2aa647
      hair 67 mm into the towers' inner edges (twin braids/tails, sadness, looking sideways), head box 14 mm. Suite's new set G (32 cases) on
      c2aa647's devices.js: 3 touch (206/44/88 samples) = RED; on the dished shell 0 = GREEN (out/v1img/repair/js_old_c2aa647.json, js_1.json)
- [x] geometry: coDish (inner face up to 9 cm deeper toward the notch), CO_WALL 2-3 cm wider at y 0.8-1.7
- [ ] wardrobe.py: everything she can wear. maid_dress hem corner 2-4 cm into the low flanks (y 0.34-0.36, |x| 0.50); brimmed hats
      (sou_wester, sun_hat, straw_hat, fedora, boater) against the towers' tops at 1.92 m. Captives keep clothes and hats (strip_items: never clothes)
- [x] shell REDRAWN round the measured keep-out map (Dec 23, second sitting): towers end in tips at y 1.62 (under any brim), horns sweep out/back, lips and notch edges
      thin as blades, spine arched to z 0.875, ribs/claws laid along the face's normal, resin roots, arched ribbing; 1981 measured figures all clear by >= 14 mm
      beyond a 2 cm widened map (fit.py on front_5.json); static 10,612 triangles
- [ ] BANDS v HAIR with the gaze turned (never checked before): bands_look.py: front locks/braids/tails pass through the clamps' FRONT tips (up to 11 mm deep),
      twin braids dip ~1 cm into the hip band's top edge. Fix: shorter tips / hip band a little lower; measure with hair_where.py
- [x] people suite: set G (52 cases: 32 hair, 20 hats/cloak/dress, gaze sweeping behind her, crystals at full growth) + assertions + docstring; rows packed 5 m apart
- [x] BANDS v HAIR: clamps are claws ending 64 % of the way from her chest's side to her arm's outside (CO_CLASP), hip band [1.0, 2.3] px: bands_look_3.json: 288 figures x 36
      gazes at 1.50/1.67/1.80/1.92 m: nearest 17 mm clear (was up to 11 mm deep inside)
- [x] geometry COMMITTED (22616bb), fit.py on front_6.json: 1,981 maps, nearest 14 mm
- [ ] mutate.py rewritten (M0-M12 on copies; worktree untouched); M0,M7,M9 running
- [ ] gallery g7 (all sheets) rendering

## Dec 24, last sitting
- [x] acceptance on 2c353b8b, mutations M3/M8/M10/M13 explained, g14 read, report.md, repair_report.json. No code change.
