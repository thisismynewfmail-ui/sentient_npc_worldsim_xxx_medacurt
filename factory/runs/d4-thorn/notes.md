# WP-D4.3 `thorn` (Fever Thorn) - builder's notes and checklist

Worktree .claude/worktrees/fp-d4-thorn, branch fp/d4-thorn (from factory-next f43b66c). hrun tag: d4-thorn.
My seven files only (allow.txt). Out: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn/

## Checklist
- [x] coordinator_notes, EARLY_START, decisions, plan 0-0.4 / 2.0 / D4, design rows
- [x] kindspec.py, devices.py, Body.tick, dev_frame, dev_basic, dev_cradle
- [x] panel.py (Controls API), panel_math (thorn), economy.py (made/put/draw/sabotage/loot), alloc/cantor press at peak
- [ ] logistics trays, chores (units.py), captive_mind, klines loader, background, stand hive, suites
- [ ] client: kinds_common, biomech, bmat, poses, standins, galleries
- [ ] design.md
- [ ] draft kspec / dev / klines / checks / client / pose / docs
- [ ] stubs landed -> ff, lay drafts, commit step by step (signed)
- [ ] pictures read, live=True, acceptance, owncheck, report, doc_delta, builder_report.json

## Facts found while reading
- `med.plasma in > 0` makes the Thorn a DRAW kind for the Cantor: its entry always holds draw_h >= 24 (alloc DRAW_RULE),
  whatever the visit (dose or press); `_cand` counts every stay in a draw kind as a draw (cs["draw"]).
- Cantor press: `_plan_thorn` reads med.dose {t, peak, n, press, bar}: needs dose.t, not dose.press, not dose.bar;
  |now - peak| <= 12 gh -> appointment why "press" prio 2 through the row's own `entry` gate (no own gate).
- DSL paths of the dose: med.dose.n, med.dose.bar, med.dose.h (hours since dose.t), med.titre. No med.dose.press/peak path.
- exit rules: ctx["ah"] is None out of the world -> tell a dose stay from a press stay by med.dose.h, not ah.*
- `_v_state` lamp states come from T.STATES + Controls.states; `Kind.lamp(H, hive, dev)` may answer.
- panel exposure: only names of PM.EXPOSURE; monitor compares every component; body via hold_marks (hard=False).
- sabotage stock_spoil:serum:session takes min(bank, proc.yield.serum) from the BANK and zeroes it.
- LOOT serum_vial: tray first ("tray|stock", serum, 1.0), so vials looted come from dev["tray"]["serum"].
- economy test_hollow_economy DESIGN row: thorn tier A, makes serum heat, eats towndust power (no water).

## Client kit facts (read Dec 23, biomech.js in full)
- merge(list): pos/normal/uv only. mergeX: keeps aT aW aR aK. withAttr(g,name,val). nAttr not exported.
- sweep(path,r|r(t),{segs/m 12,nseg,ts,radial 7,cap,closed,twist rad/m,profile FLAT(k)|RIBBED(n,a)|fn(a)->[x,y]|array,knot m,up,roll,aT 'frac'|'metres',aW(t,f),aR,aK,q})
- tubeGrid(path,(t,a,s)=>r,{ts|nseg|segs,radial 8,minRadial,cap,closed,up,roll,twist,aT,aW(t,a,s),aK,grain}) : radius varies round the section (roots, trunk with buttresses!)
- latheX(profile[[r,y]],{seg,arc,a0,aT:'arc',aW}); frameAt(path,t)->{P,T,N,B}; frames(path,ts,{up,roll,closed})
- longBone(a,b,{r,ends,crest,twist,condyles,knobs,bow,seed}); ribBand(path,w,{k,head,tip,keel,keelSide,twist,up,radial,segs,maxSegs,width(t)}); vertebralArch(path,{pitch,scale(t),back,vert:{r,h,proc,trans}}); spineColumn -> {bone,discs,ligament}
- conduit(path,r,{ribs,ribAmp,collarEvery,spines,flare:[a,b],flutes,bulge,pinch,jitter,seed,up})->{sheath,collars}; collarAt(path,t,r,{spines})
- junctions: rootFlare(at,n,r,{h,spread,roots,seed}), tendonWrap(path,t0,t1,r,{turns,th,w}), boneClamp(path,t,r,{to}), boneKnot(at,r,{sx,sy,sz,lobes,seed}), webbing(pathA,pathB,{nu,nv,sag,sagDir,ties,flip}) (aW 1 in the middle), knuckles(path,{r,pitch,out,closed}), carapace(path,r,{n,flare,keel,overlap}), plates(path,{n,w,len,curl,th,up}), cableBundle(path,{n,r,bindEvery,clampEvery,to})
- vessels: flask(o)->{glass,fluid,cap,claws,tubes,dims}; vessel({profile,wall})->{glass,fluid,cap}; coral({h,depth,branch,r}) aT growth order; sac({r,c,lobes,pinch,stalk,veins}); gland; tendril; tendrilBundle(root,tips,{r0,r1,curl})
- seatGeo(type,{h,back,arm,w,d,tall,q,seed})->{frame,pad,back,backPad,hinge}; type 'couch' h .55 back .17 arm [.7,.33] hinged; 'deep' h .42 back .45
- flexTubes(n,seg,radial).set(i,a,b,sag,r,up)/hide/commit; ribbonStrips; ik2(root,target,l1,l2,pole,outElbow,outEnd); spanMatrix(a,b,w,out); armChain
- hero detail only q>=0.7
- kinds_common: TIER_LOD standard {build 64, full 48, any 72, free 80, imp 120, crowd 28}; TIER_BUDGET standard {draws 9, drawsFar 4 (2 batched), tris 14000, verts 20000, farVerts 6000}; glowStep(d) +-0.2; pulseStep(dev,hz,f)

# HANDOVER (first builder, main machine, written 09:47 UTC Dec 23). READ, not run: nothing below was proven by a test unless it says so.
Branch fp/d4-thorn untouched (no commits). Stubs had not landed at 09:45 UTC. No suite, gallery or hrun was started from here.

## Stub identity (from runs/wp31s/stub_data.py; the stub wins)
block 499 "Fever Thorn" chair rgb (40,34,30) light 5 | deck (2,) hall warm_gallery | tier A, slots 1, holds, capacity | pose "thorn" | draw .01 idle 0 shed 3 | makes serum 1.0 heat .05 | eats towndust .25 |
stores serum 6 | tray serum 12 | mult rhythm, anatomy | st {tmp .05, fan .25, dose 0, press 0, fr .05, vi 0, bind 0, gall .25, clue 0} | body posture reclined | doctrine wants harvest 1.3 | distressing True | live False
kind js stub: stubKind('thorn', {shape:'chair', deck:2, tier:'standard', slots:1, pose:'thorn'}).  Layout spec (fp/wp31r tests/kinds/specs.json): a [-12,-25,24] f 2 (faces SOUTH, +z), stand [-11,-25,24], fp canopy y -22..-19, trunk socket at z-1
(z+1 for the rows at z 35): the trunk is BEHIND her (device frame +z), her face away from it.

## Traps and conflicts, with the answer I chose
1. DSL paths for a dose: only `med.dose.n`, `med.dose.bar`, `med.dose.h` (hours since dose.t), `med.titre`, `med.draw_h`, `med.plasma`. There is NO med.dose.press / med.dose.peak path (kindspec.py). Entry as an "any":
   [dose gate] or [first-dose press window: n==1, dose.h 108..132] or [booster window: n>=2, dose.h 60..84] (peak 120 gh / 72 gh, +-12).
2. Exit rules: ctx["ah"] is None out of the world. Tell a dose stay from a press stay by med.dose.h (small = just dosed -> niche "primed"; else orchard "pressed"; bar -> arbour "barred"). Not ah.*.
3. The row's med plasma `in > 0` makes the Thorn a DRAW kind (kindspec.draw_kinds, alloc DRAW_RULE): its entry ALWAYS holds draw_h >= 24, also for a dose visit, and Cantor's candidate view stamps draw_t for everyone seen in it.
   Consequence: a dose stay counts as that day's draw for the allocator. Harmless (a day's rest), but say it in the docs.
4. U2 of the per-kind runner wants every med field of the row to move at its `in` in a `rested` woman's first hour; she is dosed, not pressed, so plasma does not move. "in: 0.0 with a cap = moved by events, only the cap promised" -
   but in 0 loses the draw-kind status. Ask wp31r for an "on a press visit" form, or give the bed a woman at her peak through REACH/profile. Look at tests/test_hollow_kind.py first when it lands.
5. U-W wants flinch 1.0 vs 0.0 to change what the device does over the same hour; the design's miss is a chance (0.5 x flinch). Make it a stored, seeded roll per dose AND a continuous effect (she draws her arm away:
   the bough takes 0.5 x flinch longer / that share of the dose is lost: dose strength q = 1 - 0.5*flinch). A continuous share is measurable, monotone, works in bg, and still reads as "antigen lost". `reads: {"flinch": "x (1 - 0.5 flinch)"}`.
6. Titre between visits: nobody evolves med.titre outside the Thorn (dev_cradle.OUT has no titre; WP-28 plans "every field drifts"). Keep the clock times of her doses in med.dose.ts and let the Thorn's work() write
   med.titre = PM.thorn_titre(ts, now) for the hive's dosed women (n.d["med"] in the world, the index mirror sm["med"] out of it; NEVER a record read or write). WP-28 must then not add its own fall on top for women still in the hive.
7. give_back out of the world: Devices.release_record loads rec BEFORE _leftovers/give_back (n None) and writes that same rec afterwards with rec["med"] = dict(sm["med"]): a temperature written into the record inside give_back is lost.
   Only the index mirror survives. So her frozen record must never be left hot: catch_up sets temp from the closed fever curve, and the woman out of the world is frozen at the temp she had when she left (<= 38.5); once active Body.tick
   cools her at 2.0 C/gh toward 37 (38.5 -> 37.0 in 0.75 gh): F-B holds both ways. Prove it with bed.let_out(her, way) for every way in WAYS, in and out.
8. Body.tick pulls temp to 37.0 at 2.0/gh, so the Thorn's own tick must HOLD the fever up (set toward the curve each tick); _body clamps to the row's temp_band (35.9, 38.5) before and after.
9. "wrong glyph: the pin springs back": the engine answers a wrong lock guess itself ("wrong" + bad_text) before any do_ of the kind; the kind can only notice it: compare D.lockrt[(dev id, "bind")]["tries"] in work(); or let the bad_text
   say it and leave the pin (cheaper, still true if work() clears proc.pinned on a new try).
10. `glyph` maps to effect `jam`: economy.sabotage sets st.on False, proc.stopped, dev["jam"]. `flood` = stock_spoil:serum:session takes min(bank, proc.yield.serum) from the BANK and zeroes proc.yield.serum: do not bank the
   serum during the press; keep it in the column (proc.yield.serum) and let `elute` put it in the tray (logistics.put), or flood takes other trees' serum.
11. `chores.do` (fp/wp23) spends `needs` AFTER the effect returned True: `refill` must not draw town-dust itself. repair, regrow, service, restart, unjam, collect need no code. `test_hollow_castes2 --kind thorn --unit` makes each `when` true
   by writing the path it names: a chore's `when` must be a plain dev/st/med path (dev.proc.* and st.* are fine), closed at a sound new machine, and true again only after its cause.  So a NEW thorn must start with full charges.
12. Loot: `_loot` -> eco.take_loot; "take:serum_vial:3" caps at 3 a take, ":n" takes every whole unit (falls to the bank when the tray is empty). `when` must ask for tray serum >= 1.
13. No care verb may raise ANY st value unless the row declares it harsh "down": `fan` (st.fan up) and `gall` (st.gall is the gall's fullness: it goes DOWN when used) - declare `harsh` {"fan": "down", "gall": "down"} as the loader wants it.
14. bmat: membranes have NO SWAY variant (CLIENT 6.15 names `memb`+`SWAY`): use `membF+BREATHE` (a program form that exists; aW = flap weight, aT = phase) registered with D._memb. A lit material's base colour is NOT per device: fronds grey ->
   gold = a grey coral static under a gold crust in `resin`+GROW with uGrow = fr (check that form shares a program: resin is in the lit family) or `cryst` (per-device uColor). parts() are merged with merge(): aT/aW/aR/aK are LOST there;
   anything a shader animates is built once in build() into D.S.g and shared.
15. 06_look.md 1.2: lean > 0 leans BACK; `recline`'s angle = the def's recline (.42); her feet hang .20-.35 m over the floor on the couch: draw a foot rail at y .55-.25, z -.30..-.45; backrest from y .38 up or z >= .38 below; arm rests at x >= .47;
   the design's `restless` headY must be `(p.headY || 0) + ...`; pass constants to helpers.
16. `couch` seat h .55 and `seats [0,.55,0,0]` and the server's body_at must be one number.
17. The claw boughs come to her outer upper arm over the sleeve: allowed contact (06_look 2.5). Unit's hand (service): `refill` a bough [.5,2.4,.3], `elute` the bole [.75,1.4,.1], `collect` the rack [-.75,1.2,.4]: all >= .5 m from her face; check
   the bole's point against her right forearm.
18. test_hollow_minds2.py M4 asserts no factory kind is live yet: goes red for ANY live factory kind.
19. LINES keys start "thorn." or are "sight.thorn"; the words suite refuses in all my files incl. comments: lust(re), breast, strip (player strings), kiss*, intimate*, thigh, caul, womb...; lines suite: no girl/lass, no modern slang, no "the mark", <=110 chars.

## Numbers used
GAME_HOUR 50 clock s, day 1200. dose watch 6 gh = 300 s; press 3 gh = 150 s; 72 gh = 3600 s; peak 120 gh = 6000 s / 72 gh = 3600 s. fever +1.4 C; heat .05 a fever; serum 3 x titre a press; dust .25 a dose (refill 1 = 4 doses).
panel_math: thorn_titre(doses, now), titre_curve(doses, now) -> {pts, now, peak}; IN["thorn"] = temp, flow, power, pressing, dose_due.
