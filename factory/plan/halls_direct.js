export const meta = {
  name: 'factory-halls-direct',
  description: 'WP-33: an art director merges the three explorers (surfaces and light, the halls, the great spaces) into one architecture for the factory, two adversarial verifiers check it (pictures and engineering), repair rounds until it passes',
  phases: [
    { title: 'Direct', detail: 'the art director merges A + B + C on fp/halls, tests it, then goes past them' },
    { title: 'Verify', detail: 'two independent verifiers: pictures and content; engineering, budgets, collisions' },
    { title: 'Repair', detail: 'the confirmed findings, on fp/halls' },
    { title: 'Reverify', detail: 'a fresh verifier on the repaired branch' },
    { title: 'Last repair', detail: 'only what the fresh verifier still found' },
  ],
}

const S = '/tmp/claude-0/s/700943689241/scratchpad'
const F = S + '/factory'
const REPO = '/home/user/sentient_npc_worldsim_xxx_medacurt'
const RUNS = F + '/runs/halls'
const WT = REPO + '/.claude/worktrees/fp-halls'
const A = (typeof args === 'object' && args) || {}
const SIGN = `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LFebKK8VZVKJ6Rwmz7rUdx`

const COMMON = `
## The project and this package
A Python voxel NPC world-sim (server sentient/) with a three.js browser client (web/js/). The Hollow is an alien faction whose underground three-deck factory holds abducted adult women and harvests renewable resources from them (blood fractions, heat, bioelectric power, labour, neural work). WP-33 "halls" gives that factory its architecture and light. READ FIRST, in this order: ${RUNS}/brief.md (the goal, the parts, the identity table of the halls, the BINDING constraints, the budgets, the files), ${RUNS}/shared.md (the interfaces the explorers agreed on), ${RUNS}/TOOL_READY (how to render), then ${REPO}/docs/factory-design/design/decisions.md (binding content boundaries) and client_arch.md sections 0.4, 1, 2, 10.5 (by its table of contents).

The owner's words: "HR Geiger, body horror, human factory, human farm, alien human farm horror!!!!! BE EXTREME!!!! IT MUST BE STUNNING!!!!!" and "DESIGN AND IMPLEMENT A FULL-SCALE FACTORY UNDERGROUND, ALL WELL LAID OUT AND NAVIGABLE ORGANICALLY".

## Content boundaries (binding: they override everything else)
Giger's register pulls toward sexual imagery; this game never goes there: no phallic forms, no vulvar or yonic openings (doorways are straight-sided portals with a lintel or a pointed arch of vertebrae: never almond-shaped, lipped, folded or puckered), nothing like genitals or breasts, no womb, egg, sac or pod forms, no gestation. Content boundaries v2 (design/dark.md section 2 is the full list; it replaces the older texts). NEVER: anything sexual or reproductive (names, labels, strings, client text, docs, pictures), pregnancy, birth, eggs or hatching; nudity (clothing is never taken, the Lavage stays dry); anyone under 18 or of unknown age in any role, living or dead, or a child's things; intimate parts touched, cut or shown; poses that are not neutral; phallic, yonic, genital, womb or breast forms; a person enclosed in a fleshy sac or pod; a player verb that starts or worsens harm to a living captive; echoes of real atrocities. ALLOWED since Dec 24, and wanted: death, wounds, scars, grafts, amputation, harvested organs, bone, nerve and blood, the dead and their parts on lines, racks and in walls, human skulls, ribs, hands and faces in the architecture and machines, opened androids. Too dark is no finding; tame is one. The farm's 33 working machines keep their vital floor (they keep their stock alive). A unit's hand only at named service points.

## Running rules
- Python: PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I). Everything longer than a few seconds goes through ${F}/plan/bin/hrun <pkg> <light|heavy|timed|browser> <timeout_s> <script.py|cmd> [args], run from inside the worktree you test. browser = anything with Chromium: two slots machine-wide for all agents; prefer explorer A's renderer that needs no browser (${RUNS}/a/tools, see shared.md and its README) and use Chromium only for final proof. The machine has 4 cores and 16 GB for everybody: small targeted runs, no process over 1.5 GB, run independent parts side by side, no measuring script longer than about a minute.
- READ every picture you make with the Read tool and judge it as a hard-nosed art director would: "does this look like a stunning modern game's hero location, or like a tech demo?".
- Outputs only under ${F}/out/halls-*/ and ${RUNS}/. Nothing is written into the repository except on the package's own branch. The 148 tracked .pyc files are never committed. Stage explicit paths only. No model names anywhere except the attribution line. Never push. Never touch another branch or worktree.
- This container can restart (the disk survives): commit each working step, keep notes on disk (${RUNS}/<your folder>/notes.md).
`

const REPORT = {
  type: 'object',
  properties: {
    commits: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string' },
    acceptance: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] } },
    deviations: { type: 'string' },
    blocked: { type: 'string', description: 'empty unless something outside your files stops the package' },
    notes: { type: 'string' },
  },
  required: ['commits', 'summary', 'acceptance', 'deviations', 'blocked', 'notes'],
}
const VERDICT = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['PASS', 'FAIL'] },
    findings: { type: 'array', items: { type: 'object', properties: { kind: { type: 'string', enum: ['bug', 'boundary', 'look', 'minor'] }, problem: { type: 'string' }, evidence: { type: 'string' }, fix: { type: 'string' } }, required: ['kind', 'problem', 'evidence', 'fix'] } },
    checked_ok: { type: 'array', items: { type: 'string' } },
    tests: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] } },
    notes: { type: 'string' },
  },
  required: ['verdict', 'findings', 'checked_ok', 'tests', 'notes'],
}

const DIRECT = () => agent(`You are the ART DIRECTOR and builder of WP-33 "halls": you decide what ships and you build it, clean, on the package branch.
${COMMON}
## Your workspace
Worktree ${WT} on branch fp/halls (it holds the sheet tool and the test's data side, by agent T). First: git merge --no-ff factory-next into it if factory-next moved (a signed merge, never a rebase). Commit there; every commit message ends with exactly these two lines:
${SIGN}
Check git cat-file -p HEAD | grep -c '^gpgsig' = 1 after each commit (re-sign by amending if it is 0). COMMIT EARLY AND OFTEN. Your files are the ones in brief.md's "Files of the package" plus web/js/hollow/halls_core.js and halls_great.js: write ${RUNS}/allow.txt first (one path a line) and check at the end with python3 -B ${F}/plan/bin/owncheck.py --repo ${REPO} --base factory-next --head fp/halls --allow ${RUNS}/allow.txt. hrun package name: halls.

## What you have
- A (surfaces, mood, light): ${RUNS}/a/ (rationale.md, patch.diff, tools, sheets) - worktree ${REPO}/.claude/worktrees/art-h1.
- B (the halls): ${RUNS}/b/ - worktree ${REPO}/.claude/worktrees/art-h2.
- C (the great spaces): ${RUNS}/c/ - worktree ${REPO}/.claude/worktrees/art-h3.
- T (the tool, the test data): ${RUNS}/t/ and fp/halls itself.
Their final messages: ${JSON.stringify(A.explorers || {}, null, 1)}

## Your job
1. Read all three rationales and every before/after sheet side by side. Judge each change by its picture against the brief and the boundaries: keep / improve / drop, with a reason in ${RUNS}/director/notes.md.
2. Merge them as clean, reviewed commits (tidy code; one shared core, no forks of a helper; every export documented in one line; names that say what the thing is). They were made apart: check A's mood and surfaces UNDER B's and C's architecture, every hall, both quality levels.
3. Then go past them. Walk the whole factory by pictures: the ramp, the vestibule, the column and its landings, the Long Throat on each deck, every hall from its door, its middle and a corner - on the three sizes (small, medium, large) and at least two seeds. For every picture ask: can I tell which hall this is without the map? is the eye led? is there scale, silhouette, depth, a focal point, real black in the recesses and form in the light? does it read as grown, not assembled from primitives? Fix the weakest five, look again, repeat - at least five rounds. The halls must also work FOR the machines: the 33 devices are the heroes; architecture frames them and never competes, hides or crosses them.
4. Engineering (brief.md, Binding constraints): no vertex inside walked headroom, a device's hull, a console's or stand's reach, a door's opening, a capsule run, a plaque; fail-soft on junk or missing plans, unloaded chunks, dug-out blocks; build slices <= 3 ms, <= 0.2 ms of script a frame, no allocation a frame, everything disposed when the hive is left; <= 40 draws and 200 k triangles in the busiest view at high quality, a third at low; programs <= 32 measured; the light rule (no flash over 2 Hz, no luma jump over 0.25 a frame); power loss and a dead hive eased; v1 hives never worse than before; the overworld outside the hive's box unchanged to the pixel (prove it with a picture diff).
5. Finish tests/test_hollow_halls.py so that each constraint above has a check that can fail (prove each with a mutation, listed in the report). Then the suites your files touch: test_hollow_halls, test_hollow_biomech, test_hollow_shaders (browser), test_hollow_factory_client, test_hollow_devices, test_hollow_people --no-browser, test_hollow_words, test_hud, and the client's texture/atlas and world shader checks (find them with grep -l "textures.js\\|world.js" tests/*).
6. Final sheets into ${RUNS}/sheets/ (one contact sheet a deck, the column, the throat, three sizes; before/after pairs of the ten most changed views). Read every one.
7. Write ${RUNS}/report.md (what ships and why, what was dropped, measured numbers, the pictures), ${RUNS}/doc_delta.md (the text for docs/hollow.md and docs/client.md) and ${RUNS}/builder_report.json (exactly the object you return). Leave the worktree clean.
${A.resume_note ? '## RESUME (binding)\n' + A.resume_note + '\n' : ''}Return the structured report.`, { label: 'direct + build halls', phase: 'Direct', schema: REPORT })

const VERIFY = (r, who, focus, extra) => agent(`You are an adversarial VERIFIER of WP-33 "halls". You did not build it. Try hard to show it is wrong, ugly, over budget, in the way, outside its files, or across a content boundary. Do not fix anything.
${COMMON}
## Your workspace
A fresh detached worktree: git -C ${REPO} worktree add --detach ${REPO}/.claude/worktrees/v-halls-${who} fp/halls (remove it when done: git -C ${REPO} worktree remove --force ${REPO}/.claude/worktrees/v-halls-${who}). Never commit to fp/halls. hrun package name: halls-v${who}. Notes and probes: ${RUNS}/verify_${who}/.

## The builder's report
${JSON.stringify(r || {}, null, 1)}
${extra || ''}
## Your half
${focus}

Every finding needs evidence another person can repeat (a command, a picture's absolute path, a file and line). Say what you checked and found good, too. Severity: 'bug' = wrong behaviour or a broken constraint; 'boundary' = content; 'look' = clearly short of the brief in a view a player will see (with the picture); 'minor' = worth fixing, would not stop it. Write ${RUNS}/verdict_${who}.json (exactly the object you return) and ${RUNS}/verify_${who}/verdict.md. verdict = PASS only if there is no 'bug', no 'boundary' and no 'look' finding.
Return the structured verdict.`, { label: 'verify halls: ' + who, phase: extra ? 'Reverify' : 'Verify', schema: VERDICT })

const LOOK = `PICTURES AND CONTENT. Render the halls yourself (all three sizes, two seeds the builder did not show, day and low-power moods, both quality levels; from each door, mid-hall, a corner, at eye height 1.6 m; the column from every landing up and down; the ramp's whole descent as a walk of 12 frames), and factory-next's same views as BEFORE. For each hall: is it recognisable at first sight, distinct from its neighbours, Giger-grade? Name the ten weakest views. Check the content boundaries on every picture and every name, comment and string in the diff. Check that signs, plaques, consoles, devices and women stay readable and unobstructed, that the picture is dark but readable (mean luma 0.10-0.20 with real blacks), that nothing z-fights, floats, pops or clips a wall, that v1 hives are not worse and the overworld is unchanged.`
const ENG = `ENGINEERING. Read the whole diff line by line. Commits signed, attribution lines, owncheck CLEAN, no .pyc. Then with your own probes (not the builder's tests): (1) the intrusion rule on plans of all sizes and doctrines and at least six seeds: every vertex of every placed piece against walked headroom, device hulls, consoles, stands, doors, runs, plaques, tanks, buds; (2) budgets measured: draws, triangles, vertices, programs, build slices, script ms and allocations a frame, texture memory; (3) lifecycle: enter, leave, re-enter, two hives at once, hive destroyed, quality switched, chunks arriving late, blocks dug and placed in a hall, junk plan messages of every kind; leaks (geometries, textures, listeners); (4) the light rule and the easing at power loss, brown-out, death; (5) the world shader change: cost outside a hive, uniforms' defaults, other users of the same program, the lamp pool's hard edge really gone; (6) the tests: mutate the code in at least ten places the tests claim to guard and list which mutations survive; run every suite the files touch and compare failures with factory-next.`

const REPAIR = (r, vs, n) => agent(`You REPAIR WP-33 "halls" after its adversarial verification (round ${n}). Confirm each finding first: a verifier can be wrong - then say why with evidence and leave it. Fix the real ones on fp/halls, root causes not symptoms, look for the same fault elsewhere in the package, prove each fix (a check that failed before and passes now, or a before/after picture), and add a test for every bug. 'look' findings: fix them by pictures, not by words.
${COMMON}
Worktree ${WT} on branch fp/halls; files: ${RUNS}/allow.txt only; hrun package name: halls. Commit each fix signed with the two attribution lines:
${SIGN}
## The builder's report
${JSON.stringify(r || {}, null, 1)}
## The verdicts
${JSON.stringify(vs || [], null, 1)}
At the end merge factory-next into the branch if it moved, re-run the suites the files touch, update ${RUNS}/report.md, the sheets and doc_delta.md, run owncheck, write ${RUNS}/repair${n}_report.json (exactly the object you return). Return the structured report (commits are your new ones; notes: each finding and what you did).`, { label: 'repair halls ' + n, phase: n === 1 ? 'Repair' : 'Last repair', schema: REPORT })

phase('Direct')
let r = A.prebuilt || null
if (!r) r = await DIRECT()
if (!r) return { error: 'the director returned nothing' }
phase('Verify')
const vs = (await parallel([
  () => VERIFY(r, 'look', LOOK),
  () => VERIFY(r, 'eng', ENG),
])).filter(Boolean)
const open = vs.filter((v) => v.verdict !== 'PASS')
log('verdicts: ' + vs.map((v) => v.verdict + ' ' + v.findings.length).join(', '))
if (!open.length && vs.length === 2) return { r, vs, verdict: 'PASS' }
phase('Repair')
const rep = await REPAIR(r, vs, 1)
phase('Reverify')
const v2 = await VERIFY(rep || r, 'again', LOOK + '\n\n' + ENG + '\n\nStart with the findings below: is each really fixed (repeat its evidence), did a fix break something else? Then sample both halves freely.', `
## The first verdicts
${JSON.stringify(vs, null, 1)}
## The repair's report
${JSON.stringify(rep || {}, null, 1)}
`)
if (v2 && v2.verdict === 'PASS') return { r, vs, rep, v2, verdict: 'PASS' }
phase('Last repair')
const rep2 = await REPAIR(rep || r, [v2 || { verdict: 'ERROR', findings: [] }], 2)
return { r, vs, rep, v2, rep2, verdict: 'REPAIRED (last round not re-verified by a third verifier)' }
