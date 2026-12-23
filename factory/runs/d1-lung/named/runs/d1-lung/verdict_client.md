# WP-D1.2 lung: client verdict: FAIL

Head 419ffa04. Probes in runs/d1-lung/verify, pictures in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-lung/v/

## 1. [bug] Her drawn breath is the machine's (audit F5, called absolute): the ease dial slows her chest, and stilling or switching off the lung stops her chest dead.
Evidence: hx() gives out.bp = v.s.bh, taken from the lung's own phase (s.ph * 2, with per * EASED, advanced only while run). verify/probe_bp.mjs, 60 s each: demo 12 breaths/min; st.ease 10; st.still and on:false bp frozen at 0.739 (range 0). Pose has breath:false, so nothing else moves her in the calm modes. The docs and the panel say 'hers as it was' and 'Nothing here changes it'. A woman whose mask is off is also drawn locked to the lung (12/min).

Fix: kind_lung.js: keep a separate phase for her breath, advanced every frame at 2/st.per without EASED and never gated by still, on or power; drift the lung toward it. For an unmasked woman leave bp undefined (the pose has its own fallback). Add a check: bp swings 0..1 at the same rate under ease, still, off and pw 0.

## 2. [bug] The service point is in the wrong frame: in every real hive the Wright's work point is metres from any valve.
Evidence: service: [0.17, WHEEL_Y, -1.94] is reckoned from the anchor throne, but index.js serviceTarget reads a row in the MODEL's frame unless its 4th field is 'a' (LESSONS 81; in the branch through its merge of 9dfea543). With real g (verify/probe_tail.mjs): nearest wheel 2.43 m away in the small hall, 4.01 m in medium/large. The builder's note blames the gallery's missing g; that is not the cause.

Fix: Add prop null and frame 'a' to both rows, or better give the first wheel's model-frame place per PLAN through layoutOf(...).service, which also puts the gallery's Wright right. Add a check against v.wp[0] for S and L.

## 3. [bug] Clicking the machine does nothing on any throne in medium and large hives: the pick boxes are the small hall's.
Evidence: KIND.pick uses PLAN.S only and there is no layoutOf. verify/probe_tail.mjs, a ray at each of the six occupied thrones: small 6/6 hit; large 0/6. The lung's box is z +-2.2 while the large lungs reach +-3.16. Medium has the same layout as large.

Fix: Add layoutOf(dev) returning pick built from planOf(KIND.variant(dev)): thrones at that plan's seats (moved in by SEAT_IN), the body box from k and the real lung extents.

## 4. [bug] The medium/large layout is over the triangle budget.
Evidence: With the real large g: 13 draws, 30590 triangles against 30000 (declared budget and the hero class). The gallery gate says so too: 'gates failed: lung: near ... 30590 tris <= 30000'. The builder's 29504 is the small layout only.

Fix: Cut about 800 triangles in parts(q, 'L') / lungAir (conduit ribs scale with length), and measure both variants in tests/kinds/lung.py.

## 5. [bug] Both of the kind's own cosmetics, all three presets with them, do nothing in the picture.
Evidence: Cos 'membrane' (Membrane glow) and 'breath' (Breath-pulse hue) in dev_lung.py: no line under web/js reads cfg.membrane or cfg.breath. Probe: setting either to #ff0000 changes no uniform of the lung (lk_hue, lk_light, lk_membrane do).

Fix: Read dev.cfg.membrane into v.mF.uInnerC / coreDv.uColor with the declared default, stepped by the light rule. For 'breath' use bmat.stepTone on the lung's own bulge, or drop that row unless the conduits can take a hue through sig (a needs.md request). Prove each with two pictures.

## 6. [bug] When a mask is lifted it hangs inside her hand and wrist, on nothing.
Evidence: The hook is at x +-0.42, y 1.10, z -0.2; her resting grip at 1.67 m is x 0.30, y 1.14, z -0.14. check_fit --slot 1 (mask off in st2): instanced chitin 12.1 cm in the hand, 9.8 cm in the forearm; slot 0 (masked) 3.0 cm. Seen in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-lung/v/r2.png, 'throne 2 mask off'. No hook is modelled, though the page says 'on its hook'.

Fix: Model a bone hook on the outside of the hood or the hose's end collar, clear of her (|x| >= 0.62 at arm height, or above her head beside the hood), and rest the mask there. Check it with check_fit, mask 0, for all six slots, alternate sides.

## 7. [bug] A long skirt passes through the seat mound on both thrones tested (0 and 1); at 1.50 m the soles miss the rest on an ordinary throne.
Evidence: check_fit: slot 0 side 242 + back 159 cm2; slot 1 side 243 + back 102 cm2 (1.50 m, long skirt); slot 1 'FAIL both soles within 4.5 cm' (0.05 m at 1.50 m). The builder reported the skirt for one slot only.

Fix: The grey blocks are no longer drawn under the new kinds (LESSONS 70, confirm in factory-next), so narrow the mound under the seat (|x| <= 0.30, back edge z <= 0.15 above y 0.3) and grow it as a waisted stem; raise the foot rest about 1 cm. Run every slot.

## 8. [bug] The panel's values budget is red.
Evidence: tests/test_hollow_panel_kind.py --kind lung: held tab 0.326 ms (light lane), 0.524 ms (timed lane, load 15-21) against 0.3; vals() runs six times a pass. All runs were on a loaded machine, so the size of the overrun is unproven, but no quiet pass exists on this head.

Fix: Compute the ring once per pass and cache it for the six places; rerun timed on a quiet machine.

## 9. [bug] Not one organism where the visitor looks up: the underside of the ring shows loose and cut parts.
Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-lung/v/r2.png ('spine foot under the ring', 'the same, other side') and real_1.png (11 m): the spine's lowest vertebra hangs free under the diaphragm on nothing with a needle dangling (SPINE starts at radius 1.24 k, the ring is at 2.36 k; the comment says 'its foot fused into the ring'); the lungs' feet break through the diaphragm in ragged tan patches; the bronchi end in open cut mouths at the hub.

Fix: Root the spine's foot in the ring with a rootFlare/boneClamp; dome the diaphragm above the lungs' feet at full breath (or lift the feet); close the hub with a ribbed collar over all nine ends. Check from below at both ends of the breath.

## 10. [minor] The thrones are the cheapest part and stand nearest the player.
Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-lung/v/r2.png and real_0.png: the seat is a smooth glossy black drum, throne 1 has a plain slab behind it, the pad has no ribs, hide or straps, the hood is a slick sheet with a cut front edge, frame bones end in flat cut ends. The review.md box 'a visible seat pad is dressed' is ticked.

Fix: Vertebral or scute layers on the stem, a dressed pad (ribs, hide, sinew), a bone rim with claws on the hood's edge, knots or claws on every bone end; matte the chitin. Pay for it from the bronchi's ribs.

## 11. [minor] Up close the airways and vessels read as straight sticks and the ribs as bent pipe.
Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-lung/v/real_0.png 'lungs close' (front and behind): straight red rods crossing at random and ending at the wall, polygonal ribs with hard elbows at the side; at night the veins read as cracked leather or marble.

Fix: Curve the bronchi with one more bend and true forking (children start at the parent's tip), let vessels follow the surface with more segments, put rib samples at the lateral bend, soften the vein contrast at night.

## 12. [minor] Her cuffs hold nothing and her hands hover over the rests.
Evidence: check_fit: hand to bone 0.029-0.032 m at 1.50, up to 0.067 m at 1.92. In r2.png the black bands circle her wrists in mid-air with no link to the throne, though the verb is 'Open her cuffs'.

Fix: Give each cuff a short bone or sinew stem from the arm and let the arm's crest rise to her wrist, or lower the forearms by height in the pose.

## 13. [minor] The panel's description does not match the machine.
Evidence: kspec describe: 'Two huge sacs of grey membrane'; the picture shows warm amber lungs, and kind_lung.js itself says 'lungs, not sacs'.

Fix: For example: 'Two huge lungs of veined membrane, lit from inside, in a cage of black ribs ...'.

## Checked and right
- owncheck CLEAN, 7 files; all 11 commits signed; branch contains factory-next
- Content boundaries in every picture I read: clothed adults, neutral reclined pose, mask over nose and mouth only, dry, no gore, no enclosure, no skull or sexual form; closed mouths
- Pose: check_pose 0 failures at 1.50/1.67/1.92; crowd figure and live woman agree; head and hair clear of the shell; no solid part deeper than 2 cm in slot 0
- Masks sit on the face within 5.5 mm at 1.50, 1.67 and 1.92 m in the probe; server seats equal model seats (the kind's own check)
- Small layout budgets: 13 draws, 29504 tris; far 4 draws, 3116 tris; beacon shows from 125 m
- No device errors; light rule 0.2 <= 0.25 in the builder's sheet; bytes a frame accepted by demo/client/run.py
- No power, stilled, off and rhythm 0.3 look different from running; the lungs sink and darken
- Silhouette reads at 30 m and is its own; the thorax and arms are strong at 10-15 m

## Runs
- test_hollow_kind --kind lung: 138 ok, 0 failed, 1 skipped
- test_hollow_devices, standins, people --no-browser, panel_client, shaders: rc 0 each
- test_hollow_factory_client --kind lung: 1 failure: HOLD_KINDS; consistent with the builder's needs.md 2 (poses_all.js not imported). Not rerun on the base, where lung is not live
- test_hollow_panel_kind --kind lung: FAIL twice: values 0.326 ms (light), 0.524 ms (timed) against 0.3, machine loaded
- demo/client/run.py: all ok; frame() 0.24 ms under heavy load, not judged by the tool
- check_pose: 0 failures
- check_fit slot 0 / slot 1: 1 failure (skirt) / 2 failures (skirt, soles)
- devices gallery, all sheets, stock: rc 0; device, fx and four panel sheets
- devices gallery with the real large-hall geometry (scratch copy): gate failed: 30590 tris > 30000
- verify/probe_tail.mjs, probe_bp.mjs: service, picking, budget, looks and breath faults above

## Notes
No fix made, nothing committed. The builder's pictures and budgets cover mainly the small layout without a real tile.g; medium and large hives use the other one. My rerun of the people gallery (holds) finished; I read the two breath rows of mine and all four rows of the builder's sheet: neutral, clothed, mouths closed. I did not rerun the stand-ins sheet. fx.png says 'nothing drawn' for hollow_strike and its camera does not show the lungs, so the shudder is unseen in a picture. frame() time is unproven here: the load was 10-21. No real game session was run. The stock gallery shows the Held tab only; I also rendered Machine, Hive, Tamper and Looks (out/d1-lung/v/tabs.png): laid out and legible, but without live values there, so their readings were judged by the panel suites only. The panel's Rhythm meter shows '-' in the stand-in hive; not traced.
