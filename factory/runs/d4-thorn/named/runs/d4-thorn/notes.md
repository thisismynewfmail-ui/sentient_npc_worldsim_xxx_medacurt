# WP-D4.3 `thorn` (Fever Thorn) - builder's notes and checklist

Worktree .claude/worktrees/fp-d4-thorn, branch fp/d4-thorn (from factory-next f43b66c). hrun tag: d4-thorn.
My seven files only (allow.txt). Out: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn/

## Checklist
- [x] coordinator_notes, EARLY_START, decisions, plan 0-0.4 / 2.0 / D4, design rows
- [x] kindspec.py, devices.py, Body.tick, dev_frame, dev_basic, dev_cradle
- [x] panel.py (Controls API), panel_math (thorn), economy.py (made/put/draw/sabotage/loot), alloc/cantor press at peak
- [x] logistics trays, chores (units.py), captive_mind, klines loader, background, stand hive, suites
- [x] client: kinds_common, biomech, bmat, poses, standins, galleries
- [x] design.md
- [x] draft kspec / dev / klines / checks / client / pose / docs
- [x] stubs landed -> ff, lay drafts, commit step by step (signed)
- [x] pictures read, live=True, acceptance, owncheck, report, doc_delta, builder_report.json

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

## FROM THE COORDINATOR (Dec 23, 10:39)
The handbook is now complete except 03 (runs/devkit/01, 02, 04, 05, 06). runs/devkit/LESSONS.md points 1, 2 and 42 were CORRECTED and 50-59 added: stocks and knowledge are put by the kind's own work(); a new tile has no st.on until the first stop, so test st.on !== false. Check your files against them before the final gate.

READ runs/d4-thorn/from_coordinator.md (10:57 UTC): the per-kind runner is in, LESSONS 60-105, what to do before you report.

- Checklist closed Dec 23: what was run and its result is in report.md; a tick there does not mean every shared suite is green.

READ runs/d4-thorn/from_coordinator.md points 5-8 (11:45 UTC) before you report.
