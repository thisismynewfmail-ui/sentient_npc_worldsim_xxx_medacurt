# Palate, client side: FAIL

The machine is strong in outline and legible with her in it; it is not yet at the owner's bar because of what moves and what glows. All three bugs are in kind_palate.js. NOT in this package's files and still open for the coordinator: the landing's rail through the gut (sentient/hollow/hive2/deck3.py gut(); I read that the function reserves nothing for it, I did not render the hall), the gallery's H = 128, and the crowd figure's old proportions in standins.js. The grey slab under her in the pictures is the gallery's stand-in block, not the machine's. I read the final files, not each commit's diff. Not checked by me: a real hive, sound by ear, the panel's Machine, Hive and Looks tabs as pictures (the suite passes them), segments with other women. Probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-palate/verify/ (mkprobe.py, cells.py, client_suites.sh).

## Findings

1. **bug** Every bulge breaks through the gut's own fixed bone and plates. About every five seconds, right over her head, the black saddles vanish or turn into jagged black shards, and the window lips and hoops are cut or swallowed, then pop back. It happens at the default look (coil = 1.0).
   Evidence: Pictures /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-palate/vc/r/r1.png (cells default coil look +0.51 s to +1.36 s, hive night), /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-palate/vc/q/q1.png (saddle t3, t8), /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-palate/vc/q/q2.png (top windows t1). Cause in web/js/hollow/kind_palate.js: roll() sets uBA = 0.1 m on the wall and 0.09 m on the panes; shapes() sweeps wall and panes with aW = 1 everywhere, so the PERI shader moves them by the full amount. The saddles (1.1 x radius, about 3 cm proud), hoops (0.97 x radius + 3 cm) and lips (+7.5 cm) are static parts() geometry that does not move. The body/skirt check cannot see it: shader movement is not judged there.
   Fix: Give the sweeps an aW: 0 at every pinch that carries a hoop or lip (t = i/LOBE), 0 at the middle hoop of each window, about 0.2 over the lobes with a saddle [1,6,15,17,19,21,23], 1 in the free lobes with a smooth step between (biomech's ringed tube does the same: aW 0 on the rings, 1 between). The muscle then swells between its bones. Alternatively move the saddles into a chitin PERI mesh with the wall's aT (one draw is free: 8 of 9). Prove it with a check: at 40 positions of uBT no displaced wall or pane vertex lies outside a saddle, hoop or lip at the same t and angle; then render r1 again.

2. **bug** The mesentery is painted over the windows and the crop in front of it. The sheet that hangs behind shows through glass meant to be almost opaque, with a hard diagonal edge: the big window at her right reads as cut in two, and a reddish band runs across the crop. It is in the standard front view, day and night, and in the panel picture.
   Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-palate/vc/r/r1.png, first row: as shipped / same with the web drawn before the panes (fault gone) / without the web. Also /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-palate/vc/g1/palate.png (occupied day, close look day, working state). Cause: build() gives the web renderOrder 8, the panes and the crop's fluid have 0 and the fluid material writes no depth, so the web always wins.
   Fix: Draw the web first: renderOrder -1 on the palateWeb mesh (tried in the probe: the front view is right). Then look from behind (az 2.6 to 3.1), where the web is in front of some panes; if it is lost there, split it into the sheets behind and before the panes. Read front, both sides, back and close again.

3. **bug** The gel windows, the largest lights of the machine, read as flat lime plastic. No bubbles, lumps or current can be made out, only one blurred pale patch half a window wide. The coordinator's look (binding, point 3) asks that the slurry be SEEN moving: bulges, bubbles, a surface.
   Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-palate/vc/q/q2.png (top windows t0 to t5, low window, raw window) and r1.png. Cause: the panes' aT runs 0..1 over the whole coil (about 20.5 m), and the fluid shader lays its bubbles in cells of T*64 (0.32 m each) and its swirl at T*22 and T*61 (0.93 and 0.34 m), so a window 0.79 m long holds two and a half cells.
   Fix: In kind_palate.js give the pane geometries (near slurry and raw) aT x 8 and multiply uBT, uBT2 and uBW for those two meshes by 8 (their bulge stays in step with the wall), with uFlow scaled to match: bubbles of about 4 cm, swirl of 4 to 12 cm. Keep the far pane as it is (its crop uses aT 0.99) or treat it alike. Darken uC1 a little and raise the contrast to uC2 so that the matter shows; in the raw windows let the lumps read as pieces. Read two frames half a second apart.

4. **minor** Tame for the new register: nothing in the machine tells of the people whose food it is or of those who sat here before.
   Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-palate/vc/p/p1.png, /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-palate/vc/g1/palate.png: clean bone, clean troughs, clean step.
   Fix: With the 54 triangles left, or by saving some on unseen backs: worn grooves and scratched tallies on the troughs, a button and a ring in the raw window.

5. **minor** The two haunches from the couch to the floor end in thin needles and read as loose spikes from the front.
   Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-palate/vc/p/p1.png (from the front, low front).
   Fix: tip 0.2 to about 0.6 and a small root flare, or end them on the stalk.

6. **minor** With nobody held the panel still shows HER STOMACH with nausea 0.00, hunger 0.00 and a forecast curve.
   Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-palate/vc/g1/panel_palate_empty.png
   Fix: Hide the section or say that nobody is here when the place is empty.

7. **minor** Without power (pw 0) the panes go darker than on a broken machine, so broken looks healthier than unpowered.
   Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-palate/vc/p/p2.png (pw 0 against broken).
   Fix: Low priority: the framework dims the lights, the pane's own colour stays; let the slurry's colours sink a little when broken.

## In order
- 22 commits, every one signed; owncheck CLEAN, exactly the seven files
- Budgets: 8 of 9 draws, 13946 of 14000 triangles near, 2 draws and 4176 triangles far; largest glow step 0.2; no shader or browser error (patched gallery copy)
- The cup: middle 0.094 m from her lips at its nearest, so 0.05 m of air, for the gallery's woman and at 1.50 and 1.92 m; it had gone back in the resist and struggle cells
- The cup arm against her live skinned mesh, sampled along its middle line: no point inside her in the cells drawn (9 modes; 1.50 and 1.92 m in long dress with the cup held out). The 1.67 m cells caught the cup at rest
- Hands on the troughs, head and skirt clear in the pictures; the suite's own fit check passes at every height, build and outfit
- States drawn and told apart: empty, occupied, sour (grey crop), home (gold), off, no power, broken, fault, looks (gut colour, crust, coil)
- tile.g: segments 0, 1, 2 and the chute draw and rebuild (TILE_V2 is still off on the server)
- The valve lights show the order by place; the sign that read as a face is gone
- Content rules v2 in the pictures, client text, page and lines read: no breach found; she is clothed, adult, in a neutral reclined pose

## Tests
- test_hollow_kind --kind palate: pass
- test_hollow_factory_client: pass
- test_hollow_standins: pass
- test_hollow_seams: pass
- test_hollow_panel_kind --kind palate: pass
- test_hollow_people --kind palate: 1 failed: crowd figure 180.7 mm off the live woman. --kind yoke fails too on the same tree; not run on a clean factory-next
- device gallery, private copy with H = 192 and the new people loaded: exit 0, all its automatic gates pass
- own probes: 5 state/view sheets, 1 body sheet, 1 before/after sheet: three look faults found, two of them with the cause shown by a changed render or the code
