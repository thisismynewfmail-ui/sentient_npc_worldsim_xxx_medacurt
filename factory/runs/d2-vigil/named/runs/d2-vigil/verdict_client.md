# WP-D2.6 `vigil`: browser and pictures: FAIL

7 bugs, 2 minor. No content boundary breach.

## Findings

1. **bug** Her sign points the wrong way. The server's st.gd is -1 = her left, +1 = her right and is chosen AWAY from the nearest unit; the browser draws +1 as eyes to her LEFT. A player who trusts her walks into the unit she warns of.
   - Evidence: dev_vigil.side: unit 5 m on her right gives gd -1 (own probe). kind_vigil.js hx: gz[0] = 0.8*gd, but gaze x is image space, + = the viewer's right = her left (face.js:80, person.js:1444). out/d2-vigil-v/s3/vigil.png cells 'gd +1 close' and 'gd -1 close' (camera in front): at +1 both irises sit at the picture's right, her left. The kind's own test only asks gd in (-1, 1).
   - Fix: kind_vigil.js hx: out.gz[0] = -0.8 * s.gd, correct the comments and the pose's gallery row. Own check: with a unit on her right, the drawn eyeYaw must be positive (her left).

2. **bug** Broad tall women stand through the glass in EVERY mode, not only 'when she fights' as reported; the glass radius 0.486 is smaller than their arms (x to 0.54 calm, 0.59 fighting). In despair a 1.92 m woman's head also leaves the glass.
   - Evidence: check_fit.py --modes, 1.92 m broad: watch 6.6 cm glass in the upper arm and 5.4 cm bone in the forearm; endure 6.6; doze 6.6; despair 7.0; panic 8.0 and 5.2 cm chitin in the head. out/d2-vigil-v/s2/vigil.png cells '1.92 broad calm', 'arm close', 'despair' (head corner outside the front of the glass).
   - Fix: Widen the cylinder to about r 0.60 (ribs 0.62, ring, crown, lenses, shade and lids with it; the 1-block niche leaves 0.5, so give the front bay the bulge if it must stay in the cell), or an oval glass wider in x. In the pose bring the arms in front for broad builds (from C.B.armW/chestW) and cap the despair/panic bow and turn (head: 0.25). Re-run check_fit for all modes to < 2 cm.

3. **bug** Long skirts go through the glass, the ribs and the bone ring in calm modes at 1.67 and 1.92 m.
   - Evidence: check_fit.py: glassF 40 cm2, bone back 36 and side 34 cm2, at y about 0.14, r about 0.48, mode endure/watch. out/d2-vigil-v/s2/vigil.png '1.92 skirt hem close': the hem's corners stand outside the glass, untinted.
   - Fix: The same wider foot of the glass (a flare to r about 0.62 at y 0.08-0.4 clears a hem corner at (0.48, 0.36)), and start the ribs and the inner bone ring outside it.

4. **bug** The junction ring, the timing lock's clue on the machine, cannot be seen from any side: its sheet lies buried in the hood. Page and design say it can be watched on the machine before the panel is opened.
   - Evidence: Own render at the ring's peak (s.clue >= 0.485) against no clue from six sides, out/d2-vigil-v/s5/vigil.png: every changed pixel lies below the hood (her own movement), none at the knot. kind_vigil.js lays sheet 4 at KNOT z - 0.13, one-sided, behind the dome as seen from the front.
   - Fix: Draw the ring where a visitor looks: a glow ring round the front of the crown (or let the lens ring itself breathe with timingGlow), or a torus round the knot, lit from both sides, swinging 0.05..0.8. Prove it with a picture at dimmest and brightest.

5. **bug** The hive's own blink-rest is not shown. Panel and page say the hood comes down and nothing is sent; on the machine the lids stay up, the lenses keep stepping and a report bead still runs every 8 s. The same while she dozes (the relay is blind then) or is eased.
   - Evidence: Only do_hood sets st.hood; own probe while resting() is true: word 'resting', st.hood 0, st.rel 0. kind_vigil.js shuts the lids only for st.hood and runs steps and beads for st.rel 0 and st.lt > 0.
   - Fix: Publish it: st.hood = 1 while resting (keep the player's hood apart in proc.hood_t; hooded_to, lamp_word and service must read that), and count doze, unconscious and eased as not sending (rel or hood), so that lids, lenses and bead follow the true relay.

6. **bug** The lens ring turns but its sockets stand still: after one step the lenses slide out of their mounts and black empty sockets gape beside gems stuck on the crown's side.
   - Evidence: Lens angle within the 30 degree pitch after six runs: 4, 8, 12, 16, 20, 24 degrees. out/d2-vigil-v/s3/vigil.png 'lens ring close t+3', dev/vigil.png cells 5, 9, 10.
   - Fix: Put the 12 sockets on the turning ring with the lenses (part 'eyes', its own static group), or let the ring hunt +/-4 degrees about its mounts.

7. **bug** The look does not reach the owner's bar (definition of done 9, 'Giger-grade', 'one organism'). It reads as a clean bell jar with a caged pumpkin or brass lamp-shade on top and a bent drainpipe behind: a legible, pretty lantern, not a grown horror.
   - Evidence: All sheets read. Weak parts: (1) the net is thick flat white cord laced like shoes on the outer arms only, nothing over the shoulders, grey at night and white even in the gold flare (s1 cell 'flare', s3 'net close night'), though the text says it burns with what she feels; (2) the stalk is a smooth glossy pipe with loose bone hooks (s3 'back close', 'stalk top close'), not vertebral, and makes a bare hoop over the dome; (3) the ribs are thin bamboo poles; (4) the lenses are pale mint low-poly gems, not wet eyes of glass; (5) the dome is one smooth shiny half ball; (6) the shade is a plain black barrel with a bone rib poking through it (s1 'shade day'); (7) empty, the folded perch hangs as a lone oval disc (s1 'open after release').
   - Fix: (1) Finer strands (W0 about 0.0025, about twice as many), branching over the shoulder caps, uI high enough to carry st.lt's colour at night; (2) spineColumn or closely set vertebrae (pitch about 0.12) with tendonWrap for the stalk, its hoop webbed down to the crown; (3) fewer, heavier ribs with rootFlare feet and webbing between them at foot and crown; (4) small dark glass lenses with a lit iris in lidded bone sockets; (5) break the dome into 5-7 ribbed lobes with veins; (6) overlapping carapace scutes outside the ribs (r over 0.56); (7) fold the perch into a notch of the stalk. Pay for it from the smooth sweeps; the class allows 8000 triangles, 7748 are used, so trade, do not add.

8. **minor** A freshly seated woman reads 'Her light 0.0 BAD' beside 'Sending' and 'She sees as far as 0 m', while the glass in front of the player glows.
   - Evidence: Every panel picture of an occupied lantern (dev/panel_vigil.png, p/); own probe: vals light 0.0, word 'sending' before the first beat. Named by the builder in needs.md, left open.
   - Fix: on_enter: set want and settle once (pr.lt = CALM), or let vals show None and the word 'kindling' until lt is reckoned.

9. **minor** The Drone's water point stands over nothing: the comment calls it the gland her spout drinks from, but the only gland is the cell's bulb on the other side and the spout rises at her back.
   - Evidence: KIND.service.water [0.42, 0.2, -0.5]: nearest surface is 9.6 cm away, a claw of the base (own probe); glass point 3.8 cm. Bulb at (-0.26, 0.09, -0.44), spout's foot at ring(0.8).
   - Fix: Model a small spout gland on the base at the point, joined to the spout by a tube round the ring (about 100 triangles), or move the point to where one is drawn.

## Checked and right

- Budgets: 7 draws, 7436 triangles near (7750), 866 far (12 %), 2 draws far; 4785 vertices
- No allocation: 0.0 B a frame from kind_vigil.js, 207.8 B for the scene; frame() 0.042 ms
- Light rule: largest step 0.200 a frame
- No shader error, no NaN; junk state, junk effects and an unbuilt device fail soft; sound lets go of its nodes
- Pose envelope 0 failures; standing, arms at her sides, seated lean on the perch, legs together; soles on the floor at 1.50, 1.67, 1.92 m
- Modes read apart: calm green, hope gold, fear pale, despair dim, averting (head turned, eyes shut), asleep on the perch
- hollow_seen draws a bead and a ripple; night, 30 m and 70 m keep silhouette and light; row batched
- Glass tint: default equals the untouched look; amber, smoke and plum each change the picture
- Burning on at power 0.1 is what the design asks
- Content: every person in the package's pictures clothed, adult, dry, neutral; rigid clear glass, no sac or pod, no skull, nothing intimate touched; the wright's hands at the crown rim
- Panel tabs held, machine, hive, tamper, looks read: ordered, legible, locked steps say why
- owncheck clean, 20 commits signed

## Runs

| run | result |
|---|---|
| devices gallery --sheets all | rc 0, all automatic gates pass |
| people gallery holds, standins | rc 0 |
| test_hollow_people --kind vigil | PASS |
| test_hollow_shaders --kinds vigil | PASS |
| test_hollow_devices, test_hollow_standins | PASS |
| test_hollow_factory_client --kind vigil | FAIL 2: HOLD_KINDS compares with poses.js only (green on factory-next edca05be; suite's fault, needs.md 4); cradle 0.0735 ms (another kind, timing under load, not rerun in the timed lane) |
| demo/client/run.py | FAIL 2: no power (by design) and switched off (constant uniform, light is in the instance colours) |
| demo/look/check_pose.py | PASS |
| demo/look/check_fit.py | FAIL 2: glass, bone and chitin in her body to 8.0 cm; skirt pierced |
| demo/mind/check_mind.py | PASS |
| owncheck | PASS |
| own state sheets s1-s5, p | rendered and read |

## Notes

Paths are relative to /tmp/claude-0/s/700943689241/scratchpad/factory/. Not run: a real browser session, the merge with the newest factory-next, one picture per common look (light hue, pulse, haze). My own mistake: the first run of sheet s2 used test figures without an outfit and drew them undressed; I deleted that sheet and rendered it again with everybody clothed. It came from my probe, not from the package. Shared, not the vigil's: 'Load on her 1.00 AT THE LIMIT' for an ordinary shift (panel_math); the gallery's _seq picture shows the wrong tab. The server verdict's finding 7 (doze reads 'sending') and my blink-rest finding want one common repair. The builder's report understates the clipping: it is in calm modes too.
