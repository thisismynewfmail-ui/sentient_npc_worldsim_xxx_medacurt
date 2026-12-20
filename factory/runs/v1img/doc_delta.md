# WP-V1IMG doc delta (for the closer: text to put in the shared docs; nothing here was edited in the repo)

The Lithic Cocoon's picture is no longer a pod (the content gate: audit A3/A4, the coordinator's note). Its docs said
what the v1 model drew - a man-high shell of amber resin round her with an oval opening for her face. Below: the doc
text to change, then the strings and pictures outside this package's files that still describe the pod, each for its
owner (**hand-off**). Mechanics are unchanged everywhere (bone, calcium, geodes, crack, "Cut her out", holds without
power).

## docs/hollow.md - replace the cocoon bullet (devices list, line ~175)

Now:

    * **cocoon** (Lithic Cocoon): an upright man-high shell of amber resin rooted by tendrils, an oval opening for the face,
      mineral veins creeping over it, crystal clusters budding and growing (`grow`, `cr`).

New:

    * **cocoon** (Lithic Cocoon): an upright back-shell of ribbed amber resin behind her - chitin ribs round its back and
      flanks, two shoulder towers (their tops rounded down into the notch behind her head), a spine of cartilage and bone
      up its back crowned with a fan of chitin spurs, its foot rooted to the floor by tendrils. She stands against it in
      the open, clothed, her face and front free, held by bands of its resin grown out of the knuckled tracks on its
      flanks: low round her hips, round her shins and round each upper arm, fitted to her (height, build, skirt or dress);
      they reach round her as she is put in and draw back into the tracks when she is taken out - an empty cocoon is the
      bare back-shell, nothing standing open. Pale mineral veins rise over it with the growth and crystal clusters bud
      from its flanks, towers and crown (`grow`, `cr`); a crack (`hollow_crack`) jolts it.

(The pose row - "| `cocoon` | upright, arms crossed over the chest, only the head moves | as frame |" - and the mechanics
row of the device table stay as they are.)

## docs/testing.md

`test_hollow_devices.py` row: replace "(empty, and with someone held whose joints the cuffs, sleeves, masks and the
cocoon's opening follow)" with "(empty, and with someone held whose joints the cuffs, sleeves, masks and the cocoon's
bands follow)", and add after "every kind builds ... disposes": "; the cocoon holds her by resin bands round her front at
her hips, her shins and her upper arms at the heights of her joints, and an empty one draws them back into its tracks".

`test_hollow_people.py` row: add, after "unknown kinds and modes harmless;": "the Lithic Cocoon built round women of
1.50, 1.67 and 1.92 m (slim, broad, a long skirt, a long dress) at every facing: its bands reach round her and never
through her (G9: her surface sampled 6 mm apart, every mesh), lie at her joints, keep off her chest and never enter a
stand-in's boxes; nothing of its static body in front of her middle (no shell round her); nothing of it inside her head
in any mode; an empty one's bands drawn back;".

## docs/client.md

No change needed (the cocoon appears only in the icon list and the poses bullet). Optional, in the **Devices** bullet's
list of exports: "`cocoonBands(dev)` (the cocoon's fitted bands: heights, reach, the ribbons' points - for tests)".

## Hand-offs: strings and pictures elsewhere that still describe the pod (not this package's files)

Each says the shell encloses her or that only her face shows - what the coordinator's note asks to be said as it is now.
They are in files this package does not own; proposed text below, for their owners.

1. **sentient/hollow/kspec/cocoon.py:6** `describe` (the kind's player-facing description):
   now "A shell of amber resin rooted by tendrils; it leaches minerals from her bones and grows geodes on its skin."
   proposed: "An upright back-shell of amber resin and chitin rooted by tendrils; bands of its resin hold her against
   it, leach minerals from her bones and grow geodes on its flanks and crown."
2. **web/js/hollow/devpanel.js:34** `DESC.cocoon` (the device panel's line):
   now 'Seals her in amber resin to the face. The resin leaches minerals from her bones and grows crystal geodes on its
   shell over days.'
   proposed: 'Holds her upright against a back-shell of amber resin and chitin, in resin bands at her hips, shins and
   upper arms - her face and front free. The resin leaches minerals from her bones and grows crystal geodes on the shell
   over days.'
3. **sentient/hollow/captive_mind.py:1962-1963** `P_DEVICE["cocoon"]` (WP-24): now "You are sealed upright inside a
   Lithic Cocoon, a man-high shell of amber resin rooted to the floor; only your face is free, through an oval opening.
   ..." proposed: "You stand upright against a Lithic Cocoon, a man-high back-shell of amber resin and chitin rooted to
   the floor, held to it by bands of its resin round your hips, your shins and your upper arms; your face and your front
   are free. The resin leaches the minerals out of your bones and grows crystals on its shell."
   And `WORDS` (lines 264-267): "panicking in the shell" -> "panicking in the bands", "enduring the shell" -> "enduring
   the bands", "calling through the resin" -> "calling out", "weeping in the resin" -> "weeping in the bands".
4. **sentient/hollow/captive_lines.py** cocoon lines (WP-24) that put her inside it: 284 "Amber. I'm in amber. Like a fly
   in a necklace bead." / "I'm a fly in amber. ..." (-> "Amber. It's grown round my arms like a fly's legs in a bead.");
   285-287 claustro "Too close - it's too close to my face" and "Breathe. There's air at the hole." (-> "It's holding me -
   I can't move - I can't -", "Breathe. Just breathe."); 297-301 muffled "Can anyone hear me through this damned shell?!",
   "Here! In the shell! The one by the wall!" (-> "Can anyone hear me?!", "Here! Against the wall! Here!"); 303 plead
   "Please, crack it open." (-> "Please, cut me loose."); 917 "Only my face is free." (-> "I can't move my arms."); 918
   "Breathe. There's air at the hole." (-> "Breathe."); 920 "My voice sinks into it." (-> "No one's listening."); 924 "No
   one sees the woman in the stone." (-> "No one sees the woman on the stone."). The mode names (claustro, muffled) are
   mechanics and stay.
5. **web/js/icons.js:488-491** `I.cocoon` draws the retired picture: an amber egg-shaped pod with a dark oval face
   opening near its top. Proposed: the back-shell - an amber U with two towers and a flat notch (e.g. path
   'M6 21.5V9.5c0-2 .8-4.4 1.8-6.1.8 1.3 1.5 3.2 1.7 5.1l.3 3.5h4.4l.3-3.5c.2-1.9.9-3.8 1.7-5.1 1 1.7 1.8 4.1 1.8 6.1v12z'
   in 'am'), the spine up the notch with a fan of four spikes at its top (INK strokes from 12,12 to 12,4.6, then to
   9.6,2.4 / 11.2,1.8 / 12.8,1.8 / 14.4,2.4), the two tendrils at the foot and the two crystals kept as they are.
6. **web/js/textures.js:4287** sigil `cocoon(sh)` draws the same pod: an ellipse ring with a small ellipse (the face
   opening) near its top. Proposed: the back-shell's outline (a U with two towers: one poly), a stroke for the spine and
   three or four short strokes fanned at its top, the six tendrils from its foot, the three crystals as now; no inner
   ellipse.
7. **web/js/hollow/anchors.js:24-25** `COCOON` (the pod's lathe profile) is no longer used by devices.js (nothing
   imports it now); its owner can remove it and its comment.
8. **web/js/hollow/bmat.js:533-547, 1040-1043, 1085**: the `RESIN_FRAG` program and its `resinB`/`resinF` materials (a
   translucent resin with an opening for her face: `uFace`, `uHole`) were only the v1 cocoon's; nothing draws with them
   now. The comment says "amber resin round a cocoon's occupant: an opening for her face"; its owner can remove the
   program and materials (and the `['resinF', 'mesh']` warm-up entry) or re-describe them.
9. **docs/factory-design/design/controls.md 4.4.3** (the v2 controls design, not built yet): the cocoon's hold is
   "sealed (cocoon)" and its controls "Score the shell" / "Prise the shell open" ("the shell scored round her"). When the
   v2 cocoon controls are built, word them for the bands (e.g. "Score the bands" / "Cut her free").
