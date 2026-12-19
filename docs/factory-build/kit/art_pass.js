export const meta = {
  name: 'factory-art-pass',
  description: 'WP-10b: two art explorers (surface and light; form language) prototype a Giger-grade look for the part library, an art director integrates the best, an adversarial verifier checks it, a repair round if needed',
  phases: [
    { title: 'Explore', detail: 'two independent prototypes, each in its own detached worktree, judged by pictures' },
    { title: 'Integrate', detail: 'the art director picks, combines and builds on fp/wp10b' },
    { title: 'Verify', detail: 'adversarial: pictures, budgets, API, content gate, tests' },
    { title: 'Repair', detail: 'only if the verdict is FAIL' },
  ],
}

const S = '/tmp/claude-0/s/700943689241/scratchpad'
const F = S + '/factory'
const REPO = '/home/user/sentient_npc_worldsim_xxx_medacurt'
const RUNS = F + '/runs/wp10b'
const BASE = '8214747'

const COMMON = `
## The project and this package
A Python voxel NPC world-sim (server sentient/) with a three.js browser client (web/js/). The Hollow is an alien faction whose underground three-deck factory holds abducted adult women and harvests renewable resources from them (blood fractions, heat, bioelectric power, labour, neural work). WP-10 (merged in factory at ${BASE}) built the shared visual vocabulary every one of the 33 new devices will be modelled from: the part library web/js/hollow/biomech.js, materials and shaders web/js/hollow/bmat.js, and the bio texture layers (bioLayers) in web/js/textures.js. Its pictures are readable but NOT yet what the owner asked for. This package, WP-10b, is the ART PASS that makes the vocabulary stunning BEFORE the 33 kinds are modelled from it.

The owner's words: "HR Geiger, body horror, human factory, human farm, alien human farm horror!!!!! BE EXTREME!!!! IT MUST BE STUNNING!!!!!"

What is weak today (the coordinator's read of runs/wp10/sheets/*.png - look at them yourself first, especially hall_t3_1.png, bones_t3_1.png, soft_t3_1.png, glass_t3_1.png): bone reads as striped bamboo or camouflage rather than bone; ribs and spars read as plain tubes; conduits are smooth hoses; flasks read as soda bottles; the piston and bellows read as plain machinery; surfaces are sparse and matte, with little wet sheen, little crevice darkness, no sense of everything grown into everything. Strong already: the lung in its rib cage, the glyph ring, lamps in bone cages, separating fluids, the orrery's rings, the red flesh wall.

## Read first
- ${F}/runs/wp10/report.md and doc_delta.md (what WP-10 built, its deviations, the program budget, the tools).
- ${REPO}/docs/factory-design/design/client_arch.md: sections 0.4 (budgets), 1 (part library), 2 (materials, shaders), 10.5 (the picture review and its content gate) - use its table of contents, do not read it whole.
- ${REPO}/docs/factory-design/design/decisions.md (binding) and audit.md A2, A3.

## Content boundaries (binding: they override the owner's brief and this one)
Giger's register pulls toward sexual imagery; this game's never goes there. Nothing sexual or reproductive in any form, shape, texture or name: no phallic forms (pistons, tubes, horns and tendrils must read mechanical or skeletal), no vulvar or yonic openings (irises and orifices read as blades, valves, sphincters of chitin plates - mechanical), nothing resembling genitals or breasts, no womb or gestation image (no person enclosed in a fleshy sac or pod, no fetal curl). No gore: no open wounds, no blood spilling, no viscera hanging, no flayed skin. No human skulls, faces or human bones fused into machinery - the bone is the aliens' own, non-human. The horror is the industrial scale and the biomechanics: vertebral machinery, glistening chitin, ribbed conduits that breathe, cold lumen glow, walls of grown bone and membrane.

## Hard constraints
- API compatibility: WP-18 (the renderer manager) is being built against biomech.js and bmat.js exports RIGHT NOW. Never remove or rename an export, never change a signature or default incompatibly; new generators and new options are additive. If a default must change for the look, keep the old geometry reachable by an option and say so.
- Budgets: bmat.js PROGRAM_FORMS is at 31 of the 32-program budget - a new material define or program form must replace or merge, never exceed 32 (count with the real renderer as test_hollow_shaders.py does). CLIENT 0.4's vertex budgets per kind: hero detail only at the high quality level, the cheap level stays cheap. Zero THREE constructions and zero typed-array allocations a frame. The light rule (photosensitivity: no flashing above 2 Hz, the contrast limits WP-10 enforces in the shaders) holds.
- WebGL2 and SwiftShader must compile every shader (no extensions the game does not already use). No external assets: textures are painted in code (textures.js) or generated at start.

## Running rules
- Python: PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I). Suites through ${F}/plan/bin/hrun <pkg> <light|heavy|browser> <timeout_s> <cmd> run from inside the worktree you work in (browser = anything with Chromium; one browser at a time machine-wide; software WebGL here is slow and memory-hungry, a renderer can reach 3-6 GB: small viewports, close pages).
- Pictures: WP-10's scratch tools are ${F}/runs/wp10/tools/ (parts_gallery.mjs + parts_page.mjs: node parts_gallery.mjs --wt <worktree> --out <dir> [--sheets bones,soft,glass,light,seats,hall] [--times 0.6,3.1]; run it under the browser lock: hrun <pkg> browser 900 node <tool> ...). Copy the tools into your own folder before you change them; never write tool output into a worktree. READ every picture you make with the Read tool, and judge it honestly against the owner's brief.
- Containers here restart about every 75 minutes and kill running agents (the disk survives): save your work and notes to disk as you go.
- Git: stage explicit paths only; the tracked .pyc files are never committed; no model names anywhere.
`

const EXPLORE_OUT = {
  type: 'object',
  properties: {
    patch: { type: 'string', description: 'absolute path of the patch (git diff against the base)' },
    sheets_before: { type: 'array', items: { type: 'string' } },
    sheets_after: { type: 'array', items: { type: 'string' } },
    changes: { type: 'array', items: { type: 'object', properties: { what: { type: 'string' }, why: { type: 'string' }, cost: { type: 'string' }, verdict: { type: 'string', description: 'keep / optional / rejected, from your own pictures' } }, required: ['what', 'why', 'cost', 'verdict'] } },
    programs: { type: 'string', description: 'program count measured with the real renderer' },
    tests: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] } },
    api_changes: { type: 'string' },
    notes: { type: 'string' },
  },
  required: ['patch', 'sheets_before', 'sheets_after', 'changes', 'programs', 'tests', 'api_changes', 'notes'],
}
const REPORT = {
  type: 'object',
  properties: {
    commits: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string' },
    acceptance: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] } },
    deviations: { type: 'string' },
    blocked: { type: 'string' },
    notes: { type: 'string' },
  },
  required: ['commits', 'summary', 'acceptance', 'deviations', 'blocked', 'notes'],
}
const VERDICT = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['PASS', 'FAIL'] },
    findings: { type: 'array', items: { type: 'object', properties: { kind: { type: 'string', enum: ['bug', 'boundary', 'minor', 'look'] }, problem: { type: 'string' }, evidence: { type: 'string' }, fix: { type: 'string' } }, required: ['kind', 'problem', 'evidence', 'fix'] } },
    checked_ok: { type: 'array', items: { type: 'string' } },
    tests: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] } },
    notes: { type: 'string' },
  },
  required: ['verdict', 'findings', 'checked_ok', 'tests', 'notes'],
}

const explorer = (key, wt, focus) => agent(`You are ART EXPLORER ${key.toUpperCase()} for the Hollow factory's art pass. Another explorer works the other half independently; an art director will compare your pictures with theirs and ship the best of both, so prove every idea with pictures.
${COMMON}
## Your workspace
Detached worktree ${wt} (at factory ${BASE}). Edit files there freely; do NOT commit to any branch and do not push. Your output folder: ${RUNS}/explore_${key}/ (sheets, notes, tool copies, the patch). The hrun package name for your runs: wp10b-${key}.

## Your focus
${focus}

## How to work
1. Render the BEFORE sheets from the untouched worktree first (bones, soft, glass, light, seats, hall at times 0.6 and 3.1) into ${RUNS}/explore_${key}/before/ and read them.
2. Iterate: change, render, read, judge - keep what is clearly better, revert what is not. Aim high: the brief is Giger-grade biomechanical horror, stunning at first sight, from every side.
3. Keep the suites green in your worktree: test_hollow_biomech.py (light), test_hollow_devices.py (light), test_hollow_shaders.py (browser) - update a pinned count or budget only with the measured number and a reason.
4. Render the AFTER sheets (same sheets, same times) into ${RUNS}/explore_${key}/after/, and one side-by-side montage of the hall before/after (python3 -B with PIL if available, else two files).
5. Save the patch: git -C ${wt} diff ${BASE} > ${RUNS}/explore_${key}/patch.diff (include new files: git -C ${wt} add -N <new files> first). Write ${RUNS}/explore_${key}/rationale.md (each change: what, why, cost, your verdict) and ${RUNS}/explore_${key}/result.json (exactly the object you return).
Return the structured result.`, { label: 'explore ' + key, phase: 'Explore', schema: EXPLORE_OUT })

const FOCUS_A = `SURFACE AND LIGHT - the Giger register in the materials (bmat.js) and the bio texture layers (textures.js bioLayers and its painters). Evaluate by pictures, not by checklist:
- wet, glossy speculars and a cheap environment reflection (a small cube or matcap generated once at start from the hall's own palette - no external assets - sampled in the existing lit program, not a new program);
- bone that reads as bone: ivory to tobacco, pores, hairline cracks, polish and wear on ridges and edges, darker in recesses - no stripes or camouflage;
- obsidian / gunmetal chitin with an oily thin-film sheen; glistening dark flesh with wrap lighting; cartilage with translucency; membranes back-lit, veins showing;
- crevice darkness (cavity or baked ambient occlusion from attributes the sweep already has, or a cheap curvature term) so forms read as grown and heavy;
- the lumen glow's corona and haze, the hive-green rim, cold light against warm flesh;
- a darker, colder, more monochrome palette option in the Giger manner that still keeps a device's status colours and glyphs legible (the light rule and the panel's readability matter).
Measure every change's cost (programs, uniforms, texture memory, per-frame work).`

const FOCUS_B = `FORM - the biomechanical language in the part library (biomech.js; additive generators and options only). Evaluate by pictures, not by checklist:
- conduits and hoses: ribbed and fluted, segment bulges, vertebral collars every so often, flared fusion joints where a conduit meets bone, a wall or a vessel; braided cable bundles bound with tendons and bone clamps;
- vessels that are not bottles: ribbed asymmetric glass held in bone claws or cages, valves and collars, tubes entering;
- pistons as vertebral stacks in a sleeve of ribs; bellows as flesh pleats bound by rib bands; plates and panels with seams, pores and bone studs; greeble strips (vertebral studs, knuckles) to densify a surface;
- ribs that read as ribs (flattened section, a sternum or spine they grow from), vertebrae with processes, the iris as overlapping chitin scales;
- junction helpers that grow one part into another so assemblies read as one organism ("everything fused into everything");
- hero detail only at the high quality level; the cheap level stays within CLIENT 0.4's budgets (print vertex counts at both levels for every new or changed part).
Recompose the hall sheet's scene with your new parts (in your tool copy) so the pictures show what a device hall built from them will look like.`

const DIRECTOR = (a, b) => agent(`You are the ART DIRECTOR and builder of WP-10b, the Hollow factory's art pass. Two explorers prototyped independently; you decide what ships and you build it, clean, on the package branch.
${COMMON}
## Your workspace
Worktree ${REPO}/.claude/worktrees/fp-wp10b on branch fp/wp10b (from factory ${BASE}). Commit there (signed; every commit message ends with exactly these two lines:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LFebKK8VZVKJ6Rwmz7rUdx
and check git cat-file -p HEAD | grep -q '^gpgsig' after each commit; amend to re-sign if missing). COMMIT EARLY AND OFTEN. Your files (write ${RUNS}/allow.txt first): web/js/hollow/biomech.js, web/js/hollow/bmat.js, web/js/textures.js (bioLayers and its painters only), tests/test_hollow_biomech.py, tests/test_hollow_shaders.py. Nothing else. Before you finish run python3 -B ${F}/plan/bin/owncheck.py --base ${BASE} --head fp/wp10b --allow ${RUNS}/allow.txt (see its --help) and fix any violation. hrun package name: wp10b.

## The explorers' results
Explorer A (surface and light): ${JSON.stringify(a || { missing: true }, null, 1)}
Explorer B (form language): ${JSON.stringify(b || { missing: true }, null, 1)}
(Their folders: ${RUNS}/explore_a/ and ${RUNS}/explore_b/ - rationale.md, patch.diff, before/ and after/ sheets.)

## Your job
1. READ both explorers' before and after pictures side by side, and WP-10's sheets in ${F}/runs/wp10/sheets/. Judge each change by the pictures against the brief and the boundaries. Pick what ships; combine A's surfaces with B's forms (they were made apart: check they work together).
2. Build it on fp/wp10b as clean, reviewed commits - do not paste patches blindly: tidy the code, keep every export and signature compatible, keep the budgets, keep zero allocation a frame. Then keep going past the explorers where the pictures still fall short - you own the result.
3. Tests: test_hollow_biomech.py (counts and budgets at both quality levels, new generators valid at both qualities, frames never flip, no allocation), test_hollow_shaders.py (programs <= 32 measured, every part covers pixels, every one of today's 14 kinds covers pixels), plus test_hollow_devices.py and test_hollow_people.py --no-browser green.
4. Final pictures into ${RUNS}/sheets/: bones, soft, glass, light, seats and hall at times 0.6 and 3.1, a hall montage WP-10 vs WP-10b, and today's 14 v1 kinds on the new materials (they must still read as themselves, and better). Read every one. Iterate until it is excellent - this vocabulary sets the look of all 33 devices.
5. Write ${RUNS}/report.md (what shipped and why, what was rejected and why, measured costs, the pictures), ${RUNS}/doc_delta.md (the docs text for the phase closer: docs/client.md Hollow section), and ${RUNS}/builder_report.json (exactly the object you return). Leave the worktree clean.
Return the structured report.`, { label: 'direct+build wp10b', phase: 'Integrate', schema: REPORT })

const VERIFY = (r) => agent(`You are the adversarial VERIFIER of WP-10b, the Hollow factory's art pass. You did not build it. Try hard to show it is wrong, worse-looking, over budget, incompatible, outside its files, or across a content boundary. Do not fix anything.
${COMMON}
## Your workspace
Create a fresh detached worktree: git -C ${REPO} worktree add --detach ${REPO}/.claude/worktrees/v-wp10b fp/wp10b (remove it when done: git -C ${REPO} worktree remove --force ${REPO}/.claude/worktrees/v-wp10b). Never commit to fp/wp10b. hrun package name: wp10b-v. Your notes and probes: ${RUNS}/verify/.

## The director's report
${JSON.stringify(r || {}, null, 1)}

## Check
- Every commit (git log factory..fp/wp10b; git show): signed (git cat-file -p <sha> | grep -c '^gpgsig'), the two attribution lines, no model names, no .pyc. owncheck with ${RUNS}/allow.txt.
- API: every export of biomech.js, bmat.js and textures.js at ${BASE} still exists with a compatible signature and default (write a probe that imports both versions in Node and compares); WP-18's in-flight branch fp/wp18 still works against it (merge-tree fp/wp18 with fp/wp10b; if fp/wp18 has commits, run its suites on the merged tree in a scratch export).
- Budgets: programs measured <= 32; vertex counts at both quality levels against CLIENT 0.4; zero allocation a frame (instrument it); the light rule in every changed shader (flash rate, contrast), including any new uniforms a caller could drive.
- Tests: re-run test_hollow_biomech.py, test_hollow_shaders.py (browser), test_hollow_devices.py, test_hollow_people.py --no-browser, test_hollow_words.py through hrun; compare any failure with factory.
- Pictures: render the sheets yourself (WP-10's tools, browser lock) from your worktree AND from factory ${BASE}, read them side by side. Is it clearly better, and Giger-grade? Name every place that still looks cheap or wrong (kind 'look', with the picture).
- Content gate on every picture and every new name, comment and string: nothing sexual or reproductive (phallic, yonic, genital, breast-like, womb or gestation forms), no gore, no human skulls or faces in the machinery.
Write ${RUNS}/verdict.md and ${RUNS}/verdict.json (exactly the object you return). PASS only if there is nothing to fix.`, { label: 'verify wp10b', phase: 'Verify', schema: VERDICT })

const REPAIR = (r, v) => agent(`You REPAIR WP-10b, the Hollow factory's art pass, after its adversarial verification. Confirm each finding first (the verifier can be wrong: say why with evidence and leave it); fix the real ones on fp/wp10b; prove each fix (a check or a picture before and after); re-run the suites through hrun; update ${RUNS}/report.md; commit signed (the two attribution lines; check gpgsig after each commit).
${COMMON}
Worktree ${REPO}/.claude/worktrees/fp-wp10b on branch fp/wp10b; your files are those in ${RUNS}/allow.txt only. hrun package name: wp10b.
## The director's report
${JSON.stringify(r || {}, null, 1)}
## The verdict
${JSON.stringify(v || {}, null, 1)}
${(typeof args === 'object' && args && args.resume_note) ? '## RESUME (binding)\n' + args.resume_note + '\n' : ''}Write ${RUNS}/repair_report.json (exactly the object you return). Return the structured report (commits are your new ones; notes: each finding and what you did).`, { label: 'repair wp10b', phase: 'Repair', schema: REPORT })

// Resume (args): {prebuilt_r} skips the explorers and the director (their results are in runs/wp10b/); {preverdict} also
// skips the verifier and goes straight to the repair; {resume_note} is added to the repair's prompt.
const A = (typeof args === 'object' && args) || {}
let a = null, b = null, r = A.prebuilt_r || null
if (!r) {
  phase('Explore')
  ;[a, b] = await parallel([
    () => explorer('a', REPO + '/.claude/worktrees/art-a', FOCUS_A),
    () => explorer('b', REPO + '/.claude/worktrees/art-b', FOCUS_B),
  ])
  log('explorers done: A ' + (a ? 'ok' : 'missing') + ', B ' + (b ? 'ok' : 'missing'))
  phase('Integrate')
  r = await DIRECTOR(a, b)
} else {
  log('resumed: the explorers and the director finished in an earlier run (runs/wp10b/)')
}
phase('Verify')
const v = A.preverdict || await VERIFY(r).catch((e) => ({ verdict: 'ERROR', findings: [], checked_ok: [], tests: [], notes: String(e) }))
let rep = null
if (v && v.verdict === 'FAIL' && (v.findings || []).length) {
  phase('Repair')
  rep = await REPAIR(r, v)
}
return { a, b, r, v, rep }
