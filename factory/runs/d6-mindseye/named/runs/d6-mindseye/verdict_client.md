# WP-D6.4 mindseye: client verdict: FAIL

Look, honestly: the slab with its luminous plan and the whisker lines is a good idea and legible up close, but the whole is a furniture chair, a hose and a screen joined by a pipe; not yet one organism and not Giger-grade. Repair first: fit, bare anchor block, crown, joining the spine. check_fit.py also fails on palate, orchard and mimic in this tree, but those are still stubs, so they say nothing about this kind. Not covered: a whole running world, the kind in its real hall, the floor and castes suites, and suites on the pristine base. State variants were made by editing demo in my own detached worktree (restored, worktree removed). Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-mindseye-v (dev, big, v_a = rested, v_b = dead, v_c = no st.on on the tile and a false line, ppl, sk_a.png, sk_b.png).

## Findings

1. **[bug] The chair stands inside her body at all three heights and in every mode, calm ones included, and through long skirts. The builder's report never mentions the fit check, and no run of it is in his logs.**
   - Evidence: check_fit.py (06_look 2.5a) on 8d9df73: 2 failures in each of six mode sets (design; rest,doze; flaw,strain; endure,watch; panic; despair). In mode design: back pad in her head 14.8 cm (limit 2), bone back frame in her head 11.4, cuff/rest in her forearm 10.7 and 8.2, bone in her upper arm 7.2, rim lip in her shins 9.4, back in her torso 4.9 and 3.8. Default modes plus the package's: head 16.3 cm, hand 14.5 (limit 10). Long skirt: about 130 cm2 of cloth crossed at the side and at the back, about 80-108 cm2 by the rim in front and at the side. Visible in sk_a.png cells 1 and 4 (1.92 m, long skirt: the skirt comes out through the rim) and in every close cell (hair and head sunk in the back's top rail).
   - Fix: End the leaned back at shoulder height, or set its top 0.15-0.2 m further back with a separate soft head rest that starts behind the hair box; move the rests out to |x| >= 0.47 with the pads under the forearms, and make the cuffs wide enough to go round them; drop or cut the front and sides of the rim lip where shins and skirt fall. Then run check_fit.py over all modes, heights and outfits until green and put the run in the report.

2. **[bug] The anchor block is bare: a flat grey slab is the seat around the cushion, and a grey cube hangs under the chair.**
   - Evidence: big/day.png, big/empty.png, big/side.png, big/chore.png and the panel pictures: a smooth light grey plate fills the whole rim round the small black cushion, and a grey cube shows between the chair's legs. Coverage of the anchor is a 06_look 7 checklist line; kind_mindseye.js's own comment says the lip is 'grown round the anchor's own slab', so it was seen and left.
   - Fix: Cover the anchor's top (about 0.9 x 0.9 m at the seat's height) with ribbed hide or overlapping chitin plates that meet the lip, and close its foot in the keel's root (a carapace apron or rootFlare round the stem).

3. **[boundary] The machine's crown is a smooth, black, drooping, tapering tube with a blunt round open end. That is the 'shaft with a free round end' which LESSONS 38a (binding) forbids, and it risks a phallic reading.**
   - Evidence: big/day.png, big/side.png, big/chore.png, v_a and v_c day cells: carapace along the bowed stem, 0.15 m narrowing to 0.05 m, its end cut round with the inside showing white, hanging over the pane. It is the highest and most noticeable shape of the silhouette. The stem's vertebrae are hidden inside it.
   - Fix: Do not end it in a tube: let the bare vertebrae show, open the carapace into separate overlapping keeled plates, and finish in a forked bone claw or three finger ribs that grip the pane's upper rim.

4. **[bug] It does not read as one organism: several main parts end in the air. The keel does not become the chair's back, although the code comment and the page both say it does.**
   - Evidence: KEEL ends at (0, 0.6, 0.66) as a cut black pipe with a bone cap behind the chair (big/day.png, big/chore.png, left). Both horns start at (+-0.2, 0.92, 0.72) as blunt stubs in black rings, standing clear of the back's posts (big/side.png, v_a cell 5). The chair itself is the library couch on four furniture legs. docs/hollow-kinds/mindseye.md: 'running along the floor and up as the chair's back'.
   - Fix: Run the keel's vertebrae on up the middle of the leaned back to the head rest, with ribs from it as the back's slats; root both horns on that spine with boneKnot plus tendonWrap; replace the four legs by roots from the keel.

5. **[bug] The kind's one identifying shape, 'the one big pale plane' (06_look 6.6), is missing at a distance and dark up close. At 30 m at night it reads as a ladder.**
   - Evidence: big/m30.png and sketch cell 7: two uprights with rungs, no plane, no readable light. Near, the pane is dark green transparent glass by night, and by day it shows the floor through its lower half; the design asks for pale clouded resin. Value map: bone 21-22 % (guide <= 10-15), dark 40 % (guide 60-70).
   - Fix: Give the pane a mostly opaque, pale, clouded body (higher uAlpha, a pale tint, a small resting uInner that stays under the glow rules) in both the near and the far geometry, and thin out the rack's bone so that the plane dominates.

6. **[bug] 'Let her rest' leaves panel and picture contradicting each other, and it does not show on her.**
   - Evidence: dev_mindseye.py: vals()['wh'] and snap()['wh'] look only at wh_t, so during a rest the panel says 'RESTING ON HER SKIN', while whiskers() in kind_mindseye.js lifts them as soon as st.rest >= 0.9 (v_a cells 9 and 10: they hang from the horns). pose_mindseye.js says her eyes half close with the slab dimmed 'the mode rest', but it tests only m === 'doze' and hold.wh === 0; the row has neither a rest nor a doze mode. With the whiskers lifted, lids go to 0.3 in panic too.
   - Fix: Choose one truth: keep the whiskers down in a rest, or report them lifted. Publish the rest to her hold (KIND.hx or snap, e.g. rs) and ease lids and shoulders from it, but not in panic or struggle. Correct the comment and the gallery row.

7. **[bug] A dead slab still glows: the seams on stem, keel and horns stay lit when st.on is 0.**
   - Evidence: v_b/mindseye.png (st.on 0) night cells: the pane is dim, but the stem's and keel's light lines look the same as in the working machine; the base 'glow' part has no link to sm.on, only to the hive's power. Pinching the root ('the slab is dead until a Wright comes') is therefore hard to tell from a rest.
   - Fix: Drive the seams' uI from sm.on through glowStep (their own dv), about 0.05 when dead, going out from the root upward.

8. **[bug] The declared Looks defaults are never what the player sees, and touching any one Look recolours the whole machine.**
   - Evidence: Read in the code, not run in a game: a new device has cfg {} (devices.py:1717), so the kind falls back to the hive's green, while the panel's defaults are slate #e0f0ff and lk_hue #cfe4d8 (dev_mindseye.py:613-615). panel.cfg -> clean_cos fills every missing key with its default, so the first change of e.g. 'Scratching' also stores those two, and devices.js _looks plus v.cfgWas then turn lamps and slab from green to pale. All gallery cells show the green.
   - Fix: When cfg has no lk_hue or slate, use the row's own defaults in the kind (#cfe4d8 / #e0f0ff) and declare KIND.palette to match, so that picture, panel and presets agree from the start; render a sheet with it.

9. **[minor] The plan drawn on the pane often is not a drawing of the machine it names, although the page and the header comment present it as that machine.**
   - Evidence: FAMILY draws loom as a spoked wheel (the game's loom is an arched chair: fx.png, hollow_pulse), palate and ignition as a jaw. Kinds not in the table (thorn, orrery, inmost, spinneret, mimic, lexicon, healer, drover and others) get a figure picked by hash. The deviation is reported, but as 'by family', without the hashed or wrong ones.
   - Fix: Give every registry kind an entry that matches its 06_look 6.6 shape, and add a check to tests/kinds/mindseye.py that no registry kind falls through to the hash.

10. **[minor] Two of the plan figures are poor choices beside the content boundaries: the crest on the wheel plan (the default demo picture) is a closed almond with a ribbed middle seam, and the tree plan hangs smooth ovals from its branches.**
   - Evidence: big/side.png and big/empty.png (kind loom); the builder's plans.png: loom, dynamo, vine. A reading risk (yonic, egg-like), not a clear violation.
   - Fix: Replace the crest by an open yoke or a forked fin without the enclosed seam, and the ovals by ribbed, sepalled or angular fruit.

11. **[minor] The lock's three pieces cannot be told apart by anything the panel shows.**
   - Evidence: The pane has three copies of one mesh (meyeFrag) that differ only in turn, scale and place; the panel's buttons carry three unrelated glyphs from orderGlyphs (panel_mindseye_lock.png). Somebody who watches the pane, as the page tells them to, cannot know which button is which piece; only the panel's own strip helps.
   - Fix: Give each piece its own form and put the matching glyph beside it on the pane, from the same orderGlyphs('frags', 3) words.

12. **[minor] The pose module's checks and gallery do not cover what this lens has to judge.**
   - Evidence: checks(T) has one number (06_look 7 asks for at least two) and uses the mode 'design', which is not in poses.js MODES (the row's hm maps it to 'work'); the gallery has no struggle, panic or despair row; nothing checks the forearms against the rests or the head against the back.
   - Fix: Use the real hold modes, add rows for struggle 0.6 and despair, and add numeric checks for the forearm-to-rest gap and the head-to-back clearance at 1.50, 1.67 and 1.92 m.

## Checked and fine
- Ownership: owncheck CLEAN (7 files); 3 of 3 commits signed.
- Budgets: 9 draws and 13,906 triangles near (9 / 14,000), 3 draws and 3,222 triangles far (23 %), static vertices 8,430 / far 1,972. This is inside the standard class but above the plan's 7 / 3 / 7k, as the builder reports.
- frame(): 0 bytes a frame of its own, no THREE object or typed array in 600 frames, 0.0139 ms.
- Light rule: largest step 0.200 (bound 0.25).
- Fails soft: junk state values, a tile without st.on and onFx on an unbuilt device give no error; every st key is read and published; sound nodes are released.
- G9 envelope at 1.50, 1.67 and 1.92 m: check_pose.py 0 failures. The pose is seated, reclined and neutral, legs together.
- Boundaries in the pictures: everyone clothed, dry and adult; whiskers rest at the temples only; no person enclosed; the Wright's hand is at the pane, not on her.
- The drawing, the three pieces, the shelf's tools (0 to 4), whiskers down and lifted, failing power and the empty machine all change with state. The panel is legible at 1280 x 860 in its full, failing, empty, sequence and lock states.

## Runs
- devkit check_fit.py (3 heights, 4 outfits, 10 modes): FAIL: 2 failures in every run (body and skirt)
- devkit check_pose.py: pass, 0 failures
- devkit client gate run.py --kind mindseye: pass, ALL OK
- hollow_devices_gallery --sheets all, plus device sheets at 1100x825 and with three state variants of demo (rested, dead, other plans): rendered and read; no browser errors in the main sheet; its automatic gates pass; the look fails as listed. Smear was set as a state but its two-second run was not caught in a picture
- hollow_people_gallery holds,standins: rendered, console clean; the three mindseye holds rows read; the stand-ins sheet was not read, only the stand-in cells of the device sheet
- devkit sketch.py (panic and despair; long skirt, broad, dress): read; the skirt comes through the rim at 1.92 m
- test_hollow_factory_client.py --kind mindseye: 2 failed, the two the builder reported; not rerun on factory-next by me
- test_hollow_people.py --no-browser: 2 failed (module copier / registry run), the two the builder reported; not rerun on factory-next by me
- test_hollow_devices.py, test_hollow_words.py, test_hollow_lines.py, test_hollow_panel.py --kind mindseye: pass
- test_hollow_shaders.py --kinds mindseye (browser): pass
