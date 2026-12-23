# WP-D3.3 shelfward, client verdict: FAIL

## 1. (bug) The Looks control 'Floor-lamp hue' and all three presets (Hive, Embers, Pale) do nothing. The panel shows #ffb36b, an ember orange, while the lamps glow hive green. The page says 'the hue is the player's'.

Evidence: dev_shelfward.py:758 declares Cos('hue'). kind_shelfward.js never reads dev.cfg.hue, and devices.js _looks reads only lk_hue and glow. verify/hue_probe.py: uGlowC is #a3ffc2 with no setting, with each preset's hue and with hue #ff0000; only lk_hue changes it. Picture: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-shelfward-v/client/tabs/tab_looks.png.

Fix: Give the lamp slits, niche embers and beacons their own colour from dev.cfg.hue (default #ffb36b, eased under the light rule), apart from the glyph and wind beads. They now share one bead material on uGlowC, so split them or tint by instance colour. Or drop the Cos and make the presets set lk_hue. Add a check that a changed hue changes a drawn colour.

## 2. (bug) An open or jammed grille is squashed flat (y scale down to 0.03, 0.24 when jammed) and stays in sight as a flat black scrap above the feed tendon. It does not look like a grille drawn up into stone.

Evidence: kind_shelfward.js grilles(): IN[5] = max(0.03, 1 - e*0.97). Visible over the left arch in the 'working state, close (demo.st2)' cell of /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-shelfward-v/client/dev/shelfward.png, and in the builder's own walled render out/d3-shelfward/g8/shelfward.png. The builder ticked this cell.

Fix: Hide the shut-up end behind the wall's face: scale the instance to nothing as it reaches the head of the mouth, or clip above y 1.9 in the shader, and cover the top with a lintel. Keep the jammed grille at full shape, half raised and leaning, so the jam reads. A plain 1.86 m slide would enter the niche of the next tier 3 m up.

## 3. (bug) At 1.92 m she does not fit the niche she is drawn in, in any lying or standing mode. The niche is 1 m wide, 2 m deep, 1.92 m from treadle to ceiling.

Evidence: verify/niche_room.py (real HumanModel, 4 outfits). At 1.92 m, feet go through the back wall by 12.8-13.6 cm in doze, limp and faint, 8-9 cm in endure and despair, and a long skirt by 10.3 cm. Standing or walking, head and hair go through the ceiling by 5.8-7.8 cm. A broad woman's arms go through the side walls by 12-15 cm in doze, endure and call. At 1.67 m a broad woman's arms still pass by 4-7 cm. Niche cells: hive2/deck1.py:254-256.

Fix: In pose_shelfward.js, scale more with tall(): deeper knees and a smaller oz lying down, a bowed head and slightly bent knees standing and walking, and arms closer in (shLZ, shRZ near 0) in doze, endure and call. Put the niche-room measurement at three heights and four outfits into the pose's checks.

## 4. (bug) At the grille the hands of women of 1.50 and 1.67 m close on air. The pose and page say her hands are round the bars.

Evidence: check_fit.py shelfward --modes talk,call,watch,...: nearest bar to the hands is 10.5-12.8 cm away at 1.50 m, 6.2-9.2 cm at 1.67 m and 0-3.3 cm at 1.92 m. The group step is a fixed -0.25 m, changed only by +0.03*tall. The floating hands show in the close-look cells. The builder's report gives no check_fit output, which LESSONS 63 asks for.

Fix: Set the step and the arm angles from her height so the grips reach BARS (z -0.86, x 0.15) within 2 cm at 1.50, 1.67 and 1.92 m, and assert it in checks().

## 5. (bug) In the despair pose her shins and boots stand outside the front of a long robe, and she reads as a standing figure tipped on its side, not 'curled up with her face to the wall'.

Evidence: Despair row (sheet row 25, side and back views) of /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-shelfward-v/client/ppl/hollow_holds.png: both lower legs lie in front of the closed robe. Hips are 0.95/0.8 and knees -1.3/-1.15, while the skirt lies straight when lying.

Fix: Lower the hip and knee bend until the legs stay inside the skirt's tube, and get the curl from spine, neck and arms. If the skirt cannot follow bent legs when she lies on her side, write a needs.md item for person.js. Judge again in the robe, long skirt and dress.

## 6. (bug) The niches have no basin and no spout. The feed's drops appear in mid-air and vanish in mid-air, though the design, the page and the panel ('A drink and a portion in every basin') all name them.

Evidence: CLIENT 6.3 asks for a small basin in each niche and ten drip spouts. kind_shelfward.js has neither: beads() only moves octahedra from y 1.5 to 0.45 at x + 0.38. The empty-night cell shows bare niches.

Fix: Grow one short bone spout off the tendon and one shallow ribbed basin on the jamb per niche, and start and end the drop at them. Pay for the triangles from the spring (14 ribs) or the grille's cross-ribs.

## 7. (minor) Close up the model looks cheap and its parts do not grow into each other. The pier ribs read as bent pipe with hard knees, the topmost rib tips stop short of the arch, the upper spine is a cut-off stub laid over the spring's ring, the outer grille bars end free above the arch, and flat black sheet fills the wall between mouths.

Evidence: 'Close look - day' and 'working state, close' cells of /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-shelfward-v/client/dev/shelfward.png. In code: ribs radial 3, nseg 4; webbing nu 2, nv 2; bars reach about y 1.70 at x 0.4, where the arch is already lower. The night view at 3 m is good: strong rib-cage silhouette, legible glyphs and spring.

Fix: Trim the bars to the arch's curve. Close the top ribs on the frame. Join spine and ring with a boneKnot or rootFlare. Spend the freed triangles on one more segment at each rib's elbow and on relief in the hide. The model is at exactly 8000 of 8000 triangles, so move triangles rather than add them.

## 8. (minor) The grilles are silent: no rattle or sap hiss when one rises or falls, and no knocking when the tier is disquieted. The kind's only onFx answers hollow_jam, which this kind never sends.

Evidence: CLIENT 6.3 'Sound' lists all three. sound() plays only the draught and the ratchet click. grep hollow_jam in sentient/ finds nothing.

Fix: In sound(), play a short rattle and hiss when st.g or st.jam changes, and wooden taps at 1-2 Hz when dq > 0.6. Remove the dead onFx.

## 9. (minor) The pose gallery's 'asleep' row shows her with open eyes, so that picture does not show the pose it names.

Evidence: hollow_holds.png row 23. The gallery entry gives no ey, and the tool's default is ey 1.

Fix: Give the gallery holds the server's own ey: about 0.3 for doze (the row's 'rest'), 1.0 for endure, 0.4 for despair.

## 10. (minor) The model rises above the 1.95 m that its page and header promise.

Evidence: devkit run.py: 'its base fills [-10.17, -0.06, -0.87] .. [10.17, 2.02, 1.48]'.

Fix: Lower the tallest tips by 7 cm, or correct the page and the comment.

## Checked, fine

- Owncheck clean (7 files); all 14 commits signed
- Budgets: near 5 draws of 7, 8000 triangles of 8000; far 1 draw, 1960 triangles; 0 bytes a frame of its own, 223.8 of 256 for the scene; frame() 0.005 ms; largest glow step 0.20 of 0.25
- Junk states and effects without an error; beacons lit; every sound node let go
- places(): read against hive2/deck1.py, the mapping of server places to model niches holds for the west and east walls
- Pose inside the neutral envelope at 1.50, 1.67 and 1.92 m; the crowd's figure agrees with the live woman within 0.3 mm
- Content boundaries: no violation found in the pictures, panel tabs, model or pose; everyone dressed, adult, in neutral poses
- Panel legible in all six tabs; a rested woman reads LIGHT, not CRITICAL

## Tests

- devkit client run.py --kind shelfward: ALL OK
- check_pose.py: PASS, 0 failures
- check_fit.py, three mode sets: FAIL in all three. Body overlaps of 2.8-4.3 cm; hands off the bars. Its sole failures for lying modes are expected (v1 berth fails the same line)
- verify/niche_room.py (own probe): Overruns through back wall, side walls and ceiling, see finding 3. Braids through the floor when lying were measured too (up to 31 cm); not reported, as I did not separate them from the shared lying pose
- verify/hue_probe.py (own probe): The hue setting changes nothing
- hollow_devices_gallery, all sheets: rc 0, automatic gates pass; every shelfward sheet read
- hollow_people_gallery holds,standins: rc 0; the seven shelfward hold rows read; its stand-in row on that sheet not read
- test_hollow_panel --kind shelfward, devices, shaders, standins, words, people --no-browser: PASS
- test_hollow_factory_client.py: 2 failed: HOLD_KINDS and N-5b (44 cases). Same two checks as the builder's needs.md 11; I did not rerun it on the base
- test_hollow_framework2.py: 1 failed, the same check on factory-next: not a regression

## Notes

I read the client files, the page, the row and the panel table in full, not every commit diff or all of the procedure (the server verifier has that); fx.png and together.png were not read. FAIL on six bugs and four minor points; no content boundary finding. Not judged: a real hive (no in-world render exists; the walled picture is the builder's scratch copy), the live values of the Machine tab (the gallery sends only the open tab's, so mine showed dashes), and the per-mode look of the kind beyond the gallery's cells. In the failing panel, 'shut' overlaps her name on the slot card; I did not trace whether that is the kit's or this kind's. 'Jam a grille open' looked enabled in the gallery with all ten niches full; I did not check it against the server. The chore cell is too distant to judge the unit's hands, though the builder ticked it; enlarged, it shows a unit standing before the hollow pier. Evidence is in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-shelfward-v/client/ and in runs/d3-shelfward/verify.
