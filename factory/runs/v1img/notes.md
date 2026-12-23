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
