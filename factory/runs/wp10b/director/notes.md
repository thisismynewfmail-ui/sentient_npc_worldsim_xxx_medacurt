# WP-10b art director notes (survive container restarts)

## status log
- start: worktree clean at 8214747, allow.txt written
- read: WP-10 report, doc_delta, client_arch 0.4/1/2/10.5, decisions.md, audit A1-A8; WP-10 sheets; A rationale+patch (bmat/textures/test); B rationale
- first judgement (pictures): A's surfaces = big win (ivory bone, oily chitin floor, wet flesh, env reflection); B's forms = big win
  (conduit+collars, spineColumn, band ribs, knuckles, webbing vault, flask, cableBundle). Ship BOTH. Watch: A's cart reads candy-stripe;
  A's floor vein net lightning-like (subtler); A's flesh wall lobes big "caviar"? B's bone still camo (A fixes); B's piston/bellows weak.
- applied A then B patches to worktree (uncommitted); saved director/patches/combined_v0.diff; tools copied from B into director/tools
- committed 744aa4d (textures A) and bmat A commit
- committed forms (B) after biomech+shaders suites green (31 programs, 63 parts)
## art direction list (after c0 combined render)
AD-1 cart: repaint bioCart w/o rings (geometry rings), drop uRib plate in cart shading (dark squares on conduits)
AD-2 chitin film subtler (rainbow oil slick on trunk)
AD-3 world veins thinner/darker on chitin (neon worms on flat chitin wall)
AD-4 piston v2 (carapace body visible, few gripping ribs, vertebral rod w/ processes, feed hose)
AD-5 bellows v2 (lobed/strapped pleats, sinew straps, ribs in valleys)
AD-6 default uTone? evaluate @half; AD-7 flesh wall; AD-8 plateX; AD-9 v1 kinds sheets
- committed AD batch 1 (cart, film, veins, crease->cav, piston v2, bellows v2)
- 05:18 commits so far: 744aa4d textures(A), faf828a bmat(A), 76f1bf9 forms(B), ef485f8 AD batch1. Uncommitted: uTone default 0.4 (bmat makeUniforms + comment), bone veins fainter.
- v1 kinds rendered: director/v1_base (8214747), v1_t0 (AD1, tone 0), v1_t45 (tone .45 test). montage script tools/v1_montage.py
- base tree export: director/base_tree (git archive 8214747 web tools sentient) for before renders/perf
- TODO: commit tone default; perf (base vs final: hall_v1,bones_v1,seats,mats + cheap); final sheets -> runs/wp10b/sheets/; hall montage; v1 final; report/doc_delta/builder_report; owncheck
- committed tone default 0.4 + faint veins/cracks
- perf (director/perf.txt, better min of 2, SwiftShader 1200x600): hall_v1 182->241 (+32%), cheap 207 (+13%); bones_v1 90->128 (+42%, incl. vertebra geometry); seats 120->169 (+41%, incl. spines); mats 108->152 (+41%), cheap 131 (+21%); hall(forms) 661; bones(forms) 171
- committed surface-defaults test; all light suites + shaders green on 7f25ed6
- 05:45 doc_delta.md written; next report.md + builder_report.json; final check worktree clean, owncheck CLEAN (5 files), merge-tree clean vs factory 78fba66
- 05:50 final: report.md, doc_delta.md, builder_report.json written; worktree clean; owncheck CLEAN
