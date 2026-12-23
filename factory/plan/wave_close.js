export const meta = {
  name: 'factory-wave-close',
  description: 'Close one wave of factory devices: docs, tuning and cross-kind fixes by a closer, then four independent verifiers (test gate, pictures, play-through, emergent behaviour), repairs and re-checks until it passes',
  phases: [
    { title: 'Close', detail: 'doc deltas, the wave scenarios, work-rounds removed, small fixes the verifiers listed' },
    { title: 'Gate', detail: 'four lenses side by side on the recorded commit' },
    { title: 'Repair', detail: 'only confirmed findings, on the closer branch' },
    { title: 'Re-check', detail: 'a fresh verifier after every repair round' },
  ],
}

// args: { wave: 1, title: 'The spine ...', kinds: ['inmost', ...], base: 'factory', base_sha, notes?: 'coordinator text', session?, closed?: {report} (skip the closer), rounds?: 3 }
const S = '/tmp/claude-0/s/700943689241/scratchpad'
const F = S + '/factory'
const REPO = '/home/user/sentient_npc_worldsim_xxx_medacurt'
const A = (typeof args === 'object' && args) || {}
const W = A.wave, KINDS = A.kinds || [], ID = 'wave' + W, BR = 'fp/d' + W + '-z', WT = REPO + '/.claude/worktrees/fp-d' + W + '-z', RUNS = F + '/runs/' + ID
const BASE = A.base || 'factory'
const SESSION = 'Claude-Session: ' + (A.session || 'https://claude.ai/code/session_01LFebKK8VZVKJ6Rwmz7rUdx')

const RULES = `
## Where we are
The Hollow factory: a Python voxel NPC world-sim (server sentient/, three.js browser client web/js/). An alien hive holds abducted adult women in an underground three-deck factory and harvests renewable resources from them. Wave ${W} (${A.title || ''}) - the kinds ${KINDS.join(', ')} - is merged in \`${BASE}\`${A.base_sha ? ' at ' + A.base_sha : ''}; each kind was built and verified on its own (reports: ${F}/runs/d${W}-<kind>/ and ${F}/farm/d${W}-<kind>/: report.md, doc_delta.md, verdict*.json, needs.md, READ them). Now the wave is closed as a whole, before it is pushed to the owner.
The owner's words: "HR Geiger, body horror, human factory, human farm, alien human farm horror!!!!!! BE EXTREME!!!! IT MUST BE STUNNING!!!!! ... INTRICATE DESIGN, WELL-DONE VAST INTRICATE PLAYER ACCESSIBLE CONTROLS LIKE THE NPC STAND, FULLY ANIMATED DEVICES AND NPCs AND ALL ELSE ... ALL WELL LAID OUT AND NAVIGABLE ORGANICALLY ... ALL BEHAVIORS MUST BE EMERGENT AND ALL FINE-TUNED TO BE PERFECTLY ORGANIC AND EMERGENT AND DYNAMIC AND SYNERGISTIC ... SENTIENT MEANS SENTIENT ... without making ANY mistakes".
## Read first
${F}/design/plan.md: section 2.0 (template, definition of done, the closer's job, the wave's harness rule), the headings and sections of wave D${W} (each kind's "Wave scenario it must show"), 4.1-4.7, 5, Appendix C; ${F}/design/decisions.md (binding, overrides everything); ${F}/runs/devkit/LESSONS.md; ${F}/runs/STATUS.md (its last part).${A.notes ? '\n## Coordinator notes (binding)\n' + A.notes : ''}
## Content boundaries
Content boundaries v2 (design/dark.md section 2 is the full list; it replaces the older texts). NEVER: anything sexual or reproductive (names, labels, strings, client text, docs, pictures), pregnancy, birth, eggs or hatching; nudity (clothing is never taken, the Lavage stays dry); anyone under 18 or of unknown age in any role, living or dead, or a child's things; intimate parts touched, cut or shown; poses that are not neutral; phallic, yonic, genital, womb or breast forms; a person enclosed in a fleshy sac or pod; a player verb that starts or worsens harm to a living captive; echoes of real atrocities. ALLOWED since Dec 24, and wanted: death, wounds, scars, grafts, amputation, harvested organs, bone, nerve and blood, the dead and their parts on lines, racks and in walls, human skulls, ribs, hands and faces in the architecture and machines, opened androids. Too dark is no finding; tame is one. The farm's 33 working machines keep their vital floor (they keep their stock alive). A unit's hand only at named service points.
## Running rules
- Python: PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I). Suites and tools through ${F}/plan/bin/hrun ${ID} <light|heavy|timed|browser> <timeout_s> <script.py|cmd> [args] from a worktree's root; long runs in the background, waited on with Monitor. The machine (4 cores, 16 GB) is shared: independent parts side by side, no measuring script longer than about a minute, never a loop of long runs, never kill another agent's process. A timing check that fails under load: once more in the timed lane before you call it a failure.
- Outputs only under ${F}/out/${ID}/ and ${RUNS}/. The 148 tracked .pyc files are never committed. Stage explicit paths only. No model names anywhere except the attribution line. Never push, never rebase, never touch another branch or worktree. Do not use TaskCreate / TaskUpdate / TaskList.
- READ every picture you make (the Read tool).
`
const REPORT = {
  type: 'object',
  properties: {
    head: { type: 'string', description: 'the full sha of the branch head you leave' },
    commits: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string' },
    acceptance: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] } },
    deviations: { type: 'string' }, blocked: { type: 'string' }, notes: { type: 'string' },
  },
  required: ['head', 'commits', 'summary', 'acceptance', 'deviations', 'blocked', 'notes'],
}
const VERDICT = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['PASS', 'FAIL'] },
    findings: { type: 'array', items: { type: 'object', properties: { kind: { type: 'string', enum: ['bug', 'boundary', 'look', 'behaviour', 'minor'] }, problem: { type: 'string' }, evidence: { type: 'string' }, fix: { type: 'string' } }, required: ['kind', 'problem', 'evidence', 'fix'] } },
    checked_ok: { type: 'array', items: { type: 'string' } },
    tests: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] } },
    notes: { type: 'string' },
  },
  required: ['verdict', 'findings', 'checked_ok', 'tests', 'notes'],
}
const COMMIT = `Commit signed, small, reviewed steps on ${BR} in ${WT}; every message ends with exactly:
Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
${SESSION}
(check git cat-file -p HEAD | grep -c '^gpgsig' = 1 after each commit; re-sign by amending if it is 0).`

const close = () => agent(`You are the CLOSER of wave ${W} (WP-D${W}.Z) of the Hollow factory.
${RULES}
## Your workspace
Worktree ${WT} on branch ${BR} (from ${BASE}; create it if missing: git -C ${REPO} worktree add -b ${BR} ${WT} ${BASE}). ${COMMIT}
You may edit any file of the wave's merged packages plus panel_math.py, panel_math.js, tests/test_hollow_panel_math.py, economy.py, alloc.py (constants, each with a reason), docs/hollow.md, docs/testing.md, docs/client.md, docs/README.md and docs/factory-build/.
## Your job
1. Read every report, verdict (all rounds), needs.md and doc_delta.md of the wave's packages: list what was left for the closer (SHOULD / NIT / minor, "until kits" work-rounds whose fix has landed: ${F}/runs/kits/READY.md and ${F}/runs/kitc/READY.md, known reds) and work it off. Merge conflicts resolved by the coordinator: check that both sides' intent survived.
2. The kinds TOGETHER, which nobody has looked at yet: the wave's harness checks (plan 2.0, the live-subset mode: tools/hollow_economy.py) and each kind's wave scenario; tune within the wave's kinds so that the hive lives: no dead end, no care debt older than a game day, no FAILED, RELEASE at most 1 %, no floor in normal work, no deadlock. Then a real headless world with a founded v2 hive for 2-3 game days (tests/test_hollow_factory_world.py's harness): read its events like a story: do the machines, the castes, the Cantor and the women cause each other's behaviour? Fix what is mechanical, dead, repetitive or contradictory at its root.
3. Pictures of the wave's kinds side by side (tools/hollow_devices_gallery.mjs --kinds ${KINDS.join(',')}): one family, each unmistakable; fix what falls behind the others.
4. Docs: apply the doc deltas, regenerate the tables (tools/hollow_docs.py --out <scratch>, paste), docs/hollow-kinds pages complete and true, docs/testing.md lists every new suite and flag.
5. The quick suites (${F}/plan/gate.sh light and node with WT=${WT} PKG=${ID} KINDS="${KINDS.join(' ')}") green, or each red proved to be on ${BASE}'s known list.
Write ${RUNS}/close_report.md and ${RUNS}/close_report.json (exactly the object you return). Leave the worktree clean.`, { label: 'close wave ' + W, phase: 'Close', schema: REPORT })

const LENSES = {
  gate: `THE TEST GATE. Run the whole wave gate of plan 4.3 on the commit: WT=<your worktree> PKG=${ID} KINDS="${KINDS.join(' ')}" ${F}/plan/gate.sh light, node, heavy, browser (each in the background; they queue by themselves). For every red: alone once more (timed lane if it measures time), then on the commit before the wave, to tell a regression from an old or load-made failure - with the evidence. Also: owner's v1 worlds (test_hive_v1_pin, an old save loaded, its hives and people unchanged), save and reload with every kind of the wave occupied, creative mode's invisibility (F6 "command" = "doesn't notice you"), signatures and attribution of every commit not yet on origin, no .pyc in the diff, no model names, the owner's e-mail nowhere.`,
  pictures: `THE PICTURES AND THE CONTENT GATE (plan 4.4, CLIENT 10.5). Render every kind of the wave in every state (empty, occupied, each mode, night, power failing, broken, being repaired, carried in and out) with the galleries, and in its real hall with tools/hollow_tour.mjs or the halls tool (runs/halls/TOOL_READY); also her close up (face, hands, contact points, long hair, skirts, the three heights) and the panel of each kind with its tabs. Judge as a hard-nosed art director AND as a frightened player: is it stunning, Giger-grade, one organism, readable at 30 m and rich at 2 m, animated by real state; do hands, feet and backs really touch what holds them; does anything float, clip, flicker or repeat; are the kinds unmistakable? Then the content gate on every picture, name and string. Weak is a finding ('look') with the picture's path and a concrete fix.`,
  play: `THE PLAY-THROUGH. Start the real server on a scratch world (tests/smoke_server.py shows how; its own port, scratch data), found a large hive through F6, connect a real browser client (the browser lane) and a scripted client, and PLAY as the owner will: walk down the ramp, find every kind of the wave without the map, watch units bring a woman, tend and take her out; open each panel, use EVERY control (inspect, care, sabotage, release, loot, cosmetics), solve each lock and sequence, sabotage and watch the cascade and the repair, free a woman and lead her out, get caught, be creative and unseen, fast-forward two game days, save, restart, come back. Console errors, server errors, stuck units, stuck women, wrong or unclear words, a control that does nothing, lies or cannot be reached with the keyboard: findings, with how to repeat them.`,
  emergence: `BEHAVIOUR: SENTIENT MEANS SENTIENT. In headless worlds with the wave's kinds live (small and large, two doctrines, two seeds, 3 game days, some hives near the player and some far): follow ten women and ten units through their logs. Are choices made for reasons (need, fear, trust, fatigue, bonds, shortage), do they differ between people and change with experience, do machines, lines, castes, moods and rumours chain (each kind's wave scenario: ${'`'}sabotage${'`'}, ${'`'}blackout${'`'}, shortage), does the hive adapt, do women help, plan, remember and speak truly about their own machine and neighbours, does the far hive live the same life as the near one (plan 4.3 / 2.0 tolerances)? Look for the opposite: loops, everyone doing the same thing at once, thrashing, dead machines, orders nobody serves, speech that does not fit the state, a behaviour that is only a timer. Each is a finding ('behaviour') with log lines and the cause in the code.`,
}
const verify = (name, focus, r, n, extra) => agent(`You are an adversarial VERIFIER of wave ${W} of the Hollow factory (round ${n}). You built none of it. Try hard to show that it is not ready for its owner. Do not fix anything.
${RULES}
## Your workspace
A fresh detached worktree of ${BR}: git -C ${REPO} worktree add --detach ${REPO}/.claude/worktrees/v-${ID}-${name} ${BR} (remove it when done: git -C ${REPO} worktree remove --force <it>). Probes, notes and pictures: ${RUNS}/verify_${name}/ and ${F}/out/${ID}/${name}/.
## The closer's report
${JSON.stringify(r || {}, null, 1)}
${extra || ''}
## YOUR LENS
${focus}

Every finding needs evidence another person can repeat. Three verifiers with other lenses work beside you: stay in yours, but report anything bad you stumble on. PASS only if there is nothing of kind bug, boundary, look or behaviour left; a 'minor' alone does not fail the wave. Write ${RUNS}/verdict_${name}${n > 1 ? n : ''}.json (exactly the object you return).`, { label: `wave ${W} ${name}` + (n > 1 ? ' ' + n : ''), phase: n > 1 ? 'Re-check' : 'Gate', schema: VERDICT })

const repair = (r, fs, n) => agent(`You REPAIR wave ${W} of the Hollow factory after its verification (round ${n}). Confirm each finding first (a verifier can be wrong: say why, with evidence, and leave it); fix the real ones at the root, look for the same fault in the wave's other kinds and in the older ones, prove each fix (a check that fails before and passes after, or before/after pictures you read), re-run what it touches.
${RULES}
Worktree ${WT} on branch ${BR}. ${COMMIT}
You may edit any file of the wave's packages and the shared files the closer may edit; for another shared file (manager.py, panel.py, devices.py, widgets.js ...) make the smallest right change and list it under deviations.
## The closer's report
${JSON.stringify(r || {}, null, 1)}
## The findings
${JSON.stringify(fs, null, 1)}
Write ${RUNS}/repair${n}_report.json (exactly the object you return; notes: each finding and what you did).`, { label: `repair wave ${W} ` + n, phase: 'Repair', schema: REPORT })

phase('Close')
let r = A.closed || await close()
if (!r) return { error: 'the closer returned nothing' }
if (r.blocked) log('closer: blocked: ' + r.blocked.slice(0, 200))
phase('Gate')
const names = Object.keys(LENSES)
const first = await parallel(names.map((k) => () => verify(k, LENSES[k], r, 1)))
let verdicts = first.map((v, i) => v ? { lens: names[i], ...v } : { lens: names[i], verdict: 'FAIL', findings: [{ kind: 'bug', problem: 'this verifier did not finish: its lens is unchecked', evidence: '-', fix: 'run the lens again' }], checked_ok: [], tests: [], notes: '' })
let open = verdicts.filter((v) => v.verdict !== 'PASS')
log('gate: ' + verdicts.map((v) => v.lens + ' ' + v.verdict + ' ' + v.findings.length).join(', '))
const history = [{ round: 1, verdicts }]
const ROUNDS = A.rounds || 3
for (let n = 1; open.length && n <= ROUNDS; n++) {
  const fs = open.flatMap((v) => v.findings.map((f) => ({ lens: v.lens, ...f })))
  const rep = await repair(r, fs, n)
  const again = await parallel(open.map((o) => () => verify(o.lens, LENSES[o.lens] + '\n\nThis is a RE-CHECK after a repair: begin with the findings below (repeat their evidence: really fixed, at the root, nothing else broken?), then sample your lens freely.', rep || r, n + 1,
    '## The findings of your lens in the last round\n' + JSON.stringify(o.findings, null, 1) + '\n## What the repairer says\n' + JSON.stringify((rep || {}).notes || '', null, 1))))
  verdicts = again.map((v, i) => v ? { lens: open[i].lens, ...v } : { ...open[i], notes: 'the re-check did not finish' })
  history.push({ round: n + 1, repair: rep, verdicts })
  open = verdicts.filter((v) => v.verdict !== 'PASS')
  log('round ' + (n + 1) + ': ' + verdicts.map((v) => v.lens + ' ' + v.verdict + ' ' + v.findings.length).join(', '))
}
return { wave: W, verdict: open.length ? 'FAIL' : 'PASS', open: open.map((o) => ({ lens: o.lens, findings: o.findings })), closer: r, rounds: history.length }
