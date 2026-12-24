# WP-19 verifier working notes (in progress; verdict.md is the result)
worktree: /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp19 (detached at e1b3bea, base 8214747)
- 8 commits, all signed (gpgsig 1 each), attribution lines present
- owncheck CLEAN (9 files); merge-tree vs factory 78fba66: clean
- test_hollow_standins.py (hrun light): rc 0, ALL OK

Candidate findings (to confirm with probes):
1. garment rule only on boxes 3-5: thighs/shins (BOT) and sleeves (TOP) keep a skin-like garment colour -> dark hips over bare-looking legs
2. dynamo fallback seats (no g.sc) mirror slots 0/2 vs the v1 blueprint's walk cells (server body); test calls body_at w/o walk
3. people G9 harness ignores def.curl; lyingOk from any mode (weak)
4. hollow_capsule only 'launch' kick routed, 'dock' never
5. heap 290-306 B/frame (deviation 1)

CONFIRMED (probes in runs/wp19/verify):
A. [boundary] garment rule partial (p1_garment.mjs): skin-toned trousers -> hips a1837c (moved) but thighs/shins e0b694 (d=6 from skin e2b896); skin-toned long dress -> torso+hips moved, arms+legs d=5: reads as dark leotard/briefs over bare limbs. Builder's own sheet standins_c (6th figure: purple top, pale hips, bare-looking dark legs) shows it.
B. [boundary] echo stand-ins wear bio_face3 (open mouth, wide eyes) for seed%4==3 permanently, even in 'silence' (p4_echo_face.mjs; faces.png). decisions: echo no open mouth; WP-09's live check "never an open-mouthed face". Faces ignore mode (doze/dream with eyes wide).
C. [bug] dynamo tile-less stand-in seats mirror slots 0/2 vs real v1 blueprint walk cells (Devices.make body): 16/24 seats off by 1.9 m (p2_dynamo_seats.*). test K calls body_at without 'walk'. WP-18 KIND.dynamo.seats same mirror; only WP-20 g.sc fixes.
D. heap: my probe mixed floor 485 B/frame (single kind 54 = overhead); sampling profiler attributes to holdPose (polymorphic); > CLIENT 0.4 budget 256 (builder deviation 1).
E. skirt residue: no pose lever (Skirt.update inputs fwd/back/spread/shin/lie only; seated by lerp + rest); WP-26 diff applies to factory person.js (dry-run ok).
F. [bug] sling/beam holds (no `at`) vanish beyond 32 m: entities sets _crowd (crowdRadius default 28), crowd never draws non-device holds (p6_sling.mjs: far -> model hidden, 0 figures)
G. [bug] broken registered pose fallback keeps finite spine/chest/head writes (p5_throw.mjs: spineX+chestX -1.6, headX 1.18)
H. mutations (mutations.txt): caught m1-m4,m6-m9,m11,m12,m21-m26; MISSED m5 (no hysteresis), m10 (v1 loom socket moved), m15 (no stagger offset), m13/m14 (face/limbs: expected)
I. visual: out/wp19-v/sheet_front/v_sheet.png confirms A (briefs/leotard over bare limbs) and B (echo silence with open mouth)
J. minor: carried kinds' stand-ins never use slotFrame; tethers to hidden model 32-40 m; live crowd crowned by spec; 'dock' kick unrouted; bubble flicker (berth R20)
