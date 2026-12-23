# Verdict (browser side and pictures): FAIL

## 1. [bug] Her live pose follows the wrong number: the server's snapshot sends `u` = how far along the pass she is, the pose reads `u` as how hard the vapour breathes on her now, and the snapshot wins over hx. In the game she hardly lifts her sleeve under the first vapour arches, holds it fully over her face through all three warm arches, and still holds it there when she stands aside, done. `sp` collides the same way: 0.5 (the floor's pace) replaces hx's 0.25 step, so her legs walk at twice the designed step.

Evidence: sentient/hollow/dev_lavage.py snap() returns {u: p/goal, sp: proc.v}; web/js/entities.js:786-787 takes a hx key only when the raw hold lacks it; pose_lavage.js k = c01(u*1.6); kind_lavage.js walkers() computes the right u (s.vap*e*g) and it is never used for a live woman. /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-lavage/verify/client/snap.py prints: arch 1 sleeve 0.24, arch 2 0.40, arch 4 0.72, warm arches 6-8 0.94-1.00, aside 1.00. The crowd figure (hx only) and the live woman therefore differ; the galleries cannot show it (they put u by hand, or take a snapshot at the entry).

Fix: Drop u and sp from snap() (return {}), or rename them (e.g. `al`), so that hx's on/sp/u/w reach the pose. Add a check in tests/kinds/lavage.py that snap's keys and the keys hx fills are disjoint.

## 2. [bug] The two women of the second row (slots 2 and 3) stand aside inside the last portal's ribs, on both lanes, every pass: arm, shoulder, head and skirt go through bone, plate and web.

Evidence: off = last pillar + 1 (z -18 long, -8 short), x = +-1; the last ribs stand at last + 0.6, x 0.74-0.95. check_fit with her stood there: upper arm 14.7 cm, forearm 14 cm, head up to 9.9 cm, torso 7.4 cm deep, skirt 53-74 cm2 (kinds /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-lavage/verify/client/alo, ash). Picture: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-lavage/verify/client/extra/c1.png, top row (seen with 1.67 m women too). The builder's check_fit places her at the entry only, so it never saw this.

Fix: Move the step-aside at least 0.75 m further: off = last + 1.8 and + 2.8, in off_at (server), laneAt / walkers / loops (browser), with the bank, exit lip and scales lengthened to match and the lane's cells checked; or turn and place them beyond the exit lip. Then run check_fit with seats set to the four aside places on both lanes.

## 3. [bug] On the short lane the first two waiting women (slots 0 and 1, x +-0.95, z 0) stand in the first pair of ribs (z -0.4).

Evidence: check_fit with demo.g {var:'short'}, slots 0 and 1: rib 7.0-7.4 cm into the head at 1.92 m, 36 cm2 of bone through a long skirt at 1.50 m (kinds /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-lavage/verify/client/shwait, shwalk); picture extra/c1.png 'short: waiting slots 0,1'. The long lane's waiting places are clean.

Fix: On the short lane let them wait 0.6 m further back (z +0.6 and +1.6), in stand_at, laneAt and seats, or start the portal's front ribs later there.

## 4. [bug] Tall and broad women, and wide skirts, scrape through the plates and bowed bones in the middle of every arch.

Evidence: Walking at x -0.06 at the pillars: check_fit (kinds wlo, wsh; slots 1, 2) gives at 1.92 m, broad: bone 11.9 cm and black plate 8.0 cm in her left upper arm at z -9; 6.3 cm at z -13 and on the short lane; 42-56 cm2 of plate through a long skirt's side. The plates' sag is 0.4 inward, so they reach |x| 0.47-0.55 where she needs 0.6-0.65.

Fix: Halve the plates' inward sag (0.4 to about 0.2) and move the bowed bones' inner line from |x|-0.415 to about |x|-0.2, or belly the plates outward. Test at 1.5/1.67/1.92 m at each pillar.

## 5. [bug] The kind's own Looks do nothing: `hue` (Vapour hue) and `arch` (Arch glow) are never read by the browser, so both controls and all three presets (Hive, Warm, Pale, which set only these two) are dead.

Evidence: kind_lavage.js contains no dev.cfg. Rendered with {} , {hue:'#ff0000',arch:0} and {hue:'#f0d8b0',arch:1}: throat, haze, core and glow colours identical (/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-lavage/verify/client/extra/r2.png and the run's printed values in runs/d3-lavage-v/logs/104057_27839_node.log).

Fix: In frame() apply cfg.hue to hazeDv.uColor and deepDv.uColor (on change, no allocation) and scale coreDv, deepDv and webDv.uInner by cfg.arch / 0.6, through glowStep. Add a client check that each cos key changes a uniform.

## 6. [bug] Touching any Look turns the whole colonnade from green to orange. The panel's default lk_hue is #ff7a2a, but a machine nobody has touched is drawn in the hive's green, so the swatch shows a colour the lane does not have, and the first slider moved writes it into the tile.

Evidence: looks={'lk_hue':'#ff7a2a'}; clean_cfg(compiled('lavage'), {'lk_haze':0.4}, {}) returns lk_hue '#ff7a2a'; the browser's _looks then sets the glow to it (rendered: extra/r2.png 'looks one_slider', against 'looks fresh'). Other kinds set lk_hue the same way: worth routing to the framework too.

Fix: Drop lk_hue from looks (the orange belongs to the cores, which have their own colour), or have the browser use the kind's own default when cfg is empty (needs.md).

## 7. [bug] A jammed floor cannot be told from a stopped one, and its machinery goes on breathing. The panel says 'One scale lifts and will not lie down again'; no scale lifts.

Evidence: kind_lavage.js uses jam only for a 4 mm shiver of all the scales and for slack loops; s.wave runs on whatever the state (CLIENT 6.6: 'jam or v = 0: the scales stop, the wave stops, the loops hang'). The night pictures 'jam' and 'looks fresh' (extra/r2.png) show no visible difference in the floor.

Fix: Draw one scale as its own small mesh near the entry (where the unjam service point is) that tilts up 20-30 degrees while st.jam, wedged and trembling; let the wave run down with s.pace and s.vap when the floor stands.

## 8. [minor] The warm cores' lower ends come out through the black plates on the outside: small, hard, red capsules on the flank of every warm arch.

Evidence: extra/c1.png 'long: slot 3 aside from outside' and 'short lane whole': corePath's first point (|x| 0.47, y 1.62) lies on or behind the plate at t 0.63.

Fix: Start the core at y 1.85 or later, inside the plate's upper edge, and seat its knot on the rib or bowed bone there.

## 9. [minor] From outside, by day and in a hall, the flank is the weakest side: flat black sheets between plain poles, and the bowed bones break through them as loose white splinters that join nothing. It reads as panels in a frame, not one grown body.

Evidence: extra/c1.png 'outside flank', 'short: waiting slots 0,1'. The inside view, the crest and the spine are strong.

Fix: Keep the bowed bones wholly on the inner side; give each plate an outer relief (3-5 overlapping lames, or a keel and ribs growing out of both side ribs) and let its foot run into the root flares. The triangles are near the cap (29,708 of 30,000): take them from the bones and the scales.

## 10. [minor] At 30 m by night the lane falls apart: rectangular black boards with ribs one or two pixels wide above them; spine and ribs hardly join, the throats and webs are gone.

Evidence: devices/lavage.png, cell '30 m (tier 1)', enlarged in extra/c2.png. The far model has 4,196 triangles, 14 % of the near ones, where 40 % is allowed.

Fix: Far: ribs 1.5 times thicker toward the top (tip 0.62 to about 0.9), and add the webs so the vault closes over the lane.

## 11. [minor] The vapour can hardly be seen: the thing the first five arches do does not show in any state picture but one faint grey patch.

Evidence: devices/lavage.png 'close look - night' against the day and st2 cells; haze uI at most 0.1 spread over 20 puffs.

Fix: Within uI 0.12: smaller, denser puffs at the throat's mouth that widen as they sink, tinted by the throat's light, and a clear swell with the 4 s breath.

## 12. [minor] The panel calls an ordinary walk HEAVY and marks all four women BAD, in every occupied sheet.

Evidence: devices/panel_lavage.png and panel_lavage_seq.png: vitals steady, settled, rested; load 0.60 HEAVY; four BAD. The cause is panel_math._l_lavage, not a file of this package; the builder reported it (needs.md 5).

Fix: Coordinator: route the formula (a factor of about 0.3 on the pace term) before the wave closes.

## Checked, in order

- All six commits signed; owncheck CLEAN, exactly the seven files; the attribution lines right
- Client gate: 12 draws near, 4 far; 29,708 / 4,196 triangles; vertices, no allocation a frame, biggest light step 0.200, sound releases every node, junk states and onFx without a device all survive
- Pose gate: 0 failures, G9 envelope over 35 modes, extras and 1.50/1.67/1.92 m; crowd figure equals the live pose for equal inputs
- laneAt equals stand_at in the source; long lane waiting places and first/last arch clear of her body
- Dryness: no fluid material, haze at most 0.1 and the Looks can only lower it, no sheen or wet look on any garment in any picture
- Boundaries in every picture and in every string of klines, kspec and panel: dressed, adult, neutral, nothing touches her but the loop; no enclosure; the throats are open, toothed, downward mouths and read as such close up; service points lie on the machine
- Look: the inside view, the crest and spine, the toothed throats and the orange cores are strong and have their own silhouette; power failing dims without strobing; empty is legible
- All four panel sheets legible, no clipped widget

## Tests

- devkit client gate run.py --kind lavage: ALL OK
- devkit check_pose.py: 0 failures
- devkit check_fit.py, slots 0-3 as built: 1 failure each: soles 0.06 m 'over the floor'. Not counted as a finding: she stands at the scales' height and the drawn feet touch them in the pictures
- check_fit.py at the aside, short waiting and mid-arch places (own copies of the kind): FAIL, see findings 2-4
- devices gallery --sheets all, 800x600: rc 0, all gates pass; device sheet and four panel sheets read; fx.png read (nothing of this kind in it); together.png not opened
- people gallery holds, standins: rc 0; stand-ins sheet read; the lavage hold rows read from the builder's crop, not from my render
- own render: 29 more views (aside, waiting, short lane, modes, jam, broken, looks): no browser errors; all read
- test_hollow_standins, _devices, _panel_client, _words: PASS on the branch
- test_hollow_factory_client.py: RED, 2 checks, on the branch and on a scratch merge with factory-next 66dabc8, which is green alone. HOLD_KINDS names lavage; N-5b expects 40 cases and gets 44, none moved. I agree with the builder on N-5b (a fixed count in the suite); the HOLD_KINDS cause I did not trace
- test_hollow_shaders.py: RED, 1, on the branch and on the merge: drover, consoler, lexicon under 200 pixels. Not run on the base by me; the builder's explanation (the 18 m lane stands in front of them) not proved
- test_hollow_people.py --no-browser on the merge: PASS

## Notes

Pictures and probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-lavage/verify/client/ (extra/, devices/, people/, snap.py, v_gallery.mjs). Not checked: whisper and phrase modes as pictures, the machine, hive, tamper and looks tabs opened in a browser (the gallery shows only the Held tab), frame time on a real GPU, the lane inside its real hall between the pillars. Findings 1 and 2 touch server files as well (snap, off_at, stand_at), so both sides must change together. The factory_client and shaders reds need the coordinator before a merge.
