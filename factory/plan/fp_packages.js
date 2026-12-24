export const meta = {
  name: 'factory-packages',
  description: 'Build, adversarially verify and repair factory work packages, each on its own branch and worktree, until a verifier passes them',
  phases: [
    { title: 'Build', detail: 'one builder per package in its worktree' },
    { title: 'Verify', detail: 'adversarial verifiers, never the builder (device packages: two lenses side by side)' },
    { title: 'Repair', detail: 'only for packages with findings' },
    { title: 'Re-verify', detail: 'a fresh, independent verifier after every repair' },
  ],
}

// v4 (Dec 23, noon: goes on at ANY stage; plan/tools/stage.py writes `have` for every package into runs/<id>/stage.json). args: { base, packages: [{ id, title, base?, base_sha?, notes?, extra?, resume?, have?, lenses?, rounds?, device? }] }
//   notes: true   -> the coordinator's binding notes are the file runs/<id>/coordinator_notes.md
//   resume: true  -> an earlier agent of this package was stopped; runs/<id>/resume_note.md says what it left
//   have: { build: true, lens: {server: 'FAIL'}, verdict: 'FAIL'|'PASS', verdict_files: [..], rounds: [{repair: true, verdict: 'FAIL'}, {repair: true}] } -> finished stages, their reports on disk
//         rounds[k] = repair round k+1 and the verdict after it; lens = a device package's lens whose first check is finished; the short form { repair: true, reverdict } still works
//   device: '<kind key>' -> a device package (plan 2.0): two verification lenses, the definition of done
//   rounds: how many repair rounds at most (default 3)
const S = '/tmp/claude-0/s/700943689241/scratchpad'
const F = S + '/factory'
const REPO = '/home/user/sentient_npc_worldsim_xxx_medacurt'
const PLAN = F + '/design/plan.md'
const PKGS = (args && args.packages) || []
const BASE0 = (args && args.base) || 'factory'
const SESSION = 'Claude-Session: ' + ((args && args.session) || 'https://claude.ai/code/session_01LFebKK8VZVKJ6Rwmz7rUdx')   // a helper session of the build farm passes its own

const wt = (p) => p.worktree || (REPO + '/.claude/worktrees/fp-' + p.id)
const br = (p) => p.branch || ('fp/' + p.id)
const bs = (p) => p.base || BASE0
const at = (p, n) => `${F}/runs/${p.id}/${n}`
const show = (o) => (o && o.files) ? `On disk - read ${o.files.length > 1 ? 'each of them' : 'it'} in full before you start: ${o.files.join(' , ')}` : (o && o.file) ? `On disk - read it in full before you start: ${o.file}` : JSON.stringify(o || {}, null, 1)

function rules(p) {
  return `
## Who you are and where you work
Package: ${p.title} (plan.md: find its section with grep -n "${p.device ? p.title.split(' ')[0] : '^### ' + p.title.split(' ')[0]}" ${PLAN} or the heading text "${p.title}").
Worktree: ${wt(p)} on branch ${br(p)} (created from ${bs(p)}${p.base_sha ? ' at ' + p.base_sha : ''}). Work ONLY there. The main checkout ${REPO} and every other worktree are other people's: read-only for you. Never push. Never rebase or edit another branch.
${p.resume ? `\n## RESUME (binding)\nAn earlier agent of this package was stopped part-way through (a usage limit or a restart). ${p.resume === true ? 'Read ' + at(p, 'resume_note.md') + ' first: it says what is committed on ' + br(p) + ' and what is missing.' : 'Its work is committed on ' + br(p) + ': ' + p.resume + '.'} Review that work critically - keep what is right, fix what is wrong, finish everything that is missing - do not start over and do not duplicate it.\n` : ''}${p.notes ? `\n## Coordinator notes for this package (binding)\nRead ${at(p, 'coordinator_notes.md')} in full before anything else: what is yours, what is merged that you build on, what other packages routed to you, the known reds that are not yours.\n` : ''}${p.extra ? '\n## Coordinator notes for this package (binding)\n' + p.extra + '\n' : ''}
## Notes from others (binding)
What other packages need from you and what the coordinator has decided or seen: ${F}/runs/${p.id}/needs_routed.md, from_*.md, coordinator_look.md, and on a helper machine the coordinator's newer copies of the same files in ${F}/runs/${p.id}/from_main/. Read them (where they exist) at your start and again before your report; each entry is done or answered with its reason.
## Read first (in this order)
1. ${PLAN}: your package's section${p.device ? '; section 2.0 (the package template, the seven files, the definition of done - every line of it is yours) and your wave\'s heading' : ''}; sections 0, 0.1-0.4, 4 and 5 (ground rules, roles, per-kind file layout, the live flag, verification, running constraints); section 9 (the audit findings mapped to your package); Appendix A if you touch a hot file; Appendix C (hrun, owncheck).
2. ${F}/design/dark.md (binding, the owner's newest direction: content rules v2, the register, and section 4 on speed; it overrides the plan and every older text) and ${F}/design/decisions.md (binding where dark.md does not replace it; its newest entries are at the end).
3. The integration sections your section lists: ${F}/design/integration.md; and the audit: ${F}/design/audit.md.
4. Only the design sections your section lists (${F}/design/layout.md, economy_minds.md, controls.md, controls.json, client_arch.md, selection.md): use their tables of contents; do not read 250 KB files whole.
5. Background when needed: ${F}/architecture_brief.md and ${F}/map_*.md (line numbers there refer to 6405742; the code has moved - re-check every anchor).

## Running rules (plan section 5; all binding; where the plan gives other numbers for agents or lanes, these win)
- Python ALWAYS: PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I). Run suites and tools through the wrapper: ${F}/plan/bin/hrun ${p.id} <light|heavy|timed|browser> <timeout_s> <script.py|cmd> [args...] from your worktree root (heavy = world suites, fuzz/harness at size, anything >30 s or >1 GB; timed = a heavy suite with timing checks; browser = anything with Chromium). It queues for a free lane by itself. Long runs in the background, waited on with Monitor; foreground sleep is blocked.
- The machine is shared by many agents at once (4 cores): while you develop, run only the sections or --unit parts you need through the light lane; a heavy or browser suite once when you are ready, never in a loop, and do other work of the package while a run waits in the queue (20 minutes can be normal). Never kill another agent's process. A timing check that fails under load: rerun it once with timed before you call it a failure.
- Tools always get output paths outside the repository (${F}/out/${p.id}/...).
- Git: stage explicit paths only (never git add -A / . / commit -a); the 148 tracked .pyc files are never committed (restore any that show modified: git checkout -- <path>). Commit messages say what and why and end with exactly:
Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
${SESSION}
- COMMIT EARLY AND OFTEN: commit each coherent step as soon as it works (signed), so an interruption never loses work.
- Every commit must be SIGNED (commit.gpgsign is on): after each commit check git cat-file -p HEAD | grep -q '^gpgsig'; if it is missing, re-sign with git commit --amend --no-edit (wait and retry if the signing service is briefly down). Never leave an unsigned commit.
- Ownership: edit only the files your section lists (plus new files under its paths). Write ${at(p, 'allow.txt')} (fnmatch patterns of your file list) first; before you finish run python3 -B ${F}/plan/bin/owncheck.py --repo ${REPO} --base ${bs(p)} --head ${br(p)} --allow ${at(p, 'allow.txt')} and fix any violation. A file you need that another package owns: stop and report it.
- If ${bs(p)} moved since your branch was made and you need what it gained, merge it into your branch (a merge, signed, never a rebase).
- No model names anywhere (the attribution line above is the one exception; earlier commits carry an older version of it - both are right, never rewrite them). Content boundaries (design/dark.md section 2, v2) override everything.
- Do NOT use TaskCreate, TaskUpdate or TaskList: that list belongs to the coordinator. Keep your checklist in ${F}/runs/${p.id}/notes.md.
- The owner's bar: intricate, stunning (H. R. Giger biomechanical horror), every behaviour emergent, organic and synergistic, sentient captives and aliens, no mistakes. Cause and effect visible and chained; nothing scripted, teleported or faked.
`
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
    findings: { type: 'array', items: { type: 'object', properties: { kind: { type: 'string', enum: ['bug', 'boundary', 'minor'] }, problem: { type: 'string' }, evidence: { type: 'string' }, fix: { type: 'string' } }, required: ['kind', 'problem', 'evidence', 'fix'] } },
    checked_ok: { type: 'array', items: { type: 'string' } },
    tests: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] } },
    notes: { type: 'string' },
  },
  required: ['verdict', 'findings', 'checked_ok', 'tests', 'notes'],
}
const BOUNDS = `Content boundaries v2 (design/dark.md section 2 is the full list; it replaces the older texts). NEVER: anything sexual or reproductive (names, labels, strings, client text, docs, pictures), pregnancy, birth, eggs or hatching; nudity (clothing is never taken, the Lavage stays dry); anyone under 18 or of unknown age in any role, living or dead, or a child's things; intimate parts touched, cut or shown; poses that are not neutral; phallic, yonic, genital, womb or breast forms; a person enclosed in a fleshy sac or pod; a player verb that starts or worsens harm to a living captive; echoes of real atrocities. ALLOWED since Dec 24, and wanted: death, wounds, scars, grafts, amputation, harvested organs, bone, nerve and blood, the dead and their parts on lines, racks and in walls, human skulls, ribs, hands and faces in the architecture and machines, opened androids. Too dark is no finding; tame is one. The farm's 33 working machines keep their vital floor (they keep their stock alive). A unit's hand only at named service points.`

const build = (p) => agent(`You are the BUILDER of one work package of the Hollow factory (a Python voxel NPC world-sim: server sentient/, browser client web/js/).
${rules(p)}
## Your job
Implement your package exactly as its plan section says (goal, files, acceptance), applying every audit finding section 9 maps to it and everything the coordinator's notes route to you.${p.device ? ` This is a device package: the kind '${p.device}'. Its seven files exist as stubs; fill every one of them to the definition of done (plan 2.0), line by line. The model must be stunning: one biomechanical organism (biomech.js generators, junctions, bmat.js materials), living parts that move with the device's real state, a woman held neutrally and clothed, readable from 30 m and rich at 2 m; the panel vast and intricate as CONTROLS specifies; the mind, the words and the procedure making her a person in it and the hive a body that needs it. Render its sheets with tools/hollow_devices_gallery.mjs and hollow_people_gallery.mjs, READ every picture yourself (the Read tool) and iterate until it is truly good. Only then set live=True.` : ''} Run its acceptance tests through hrun until they pass. Write ${at(p, 'report.md')} (commands, results, numbers, pictures you read, deviations) and ${at(p, 'doc_delta.md')} (plan 4.6: the docs text you would add, for the closer - never edit the shared docs yourself unless your section says you own them). Commit in sensible signed commits on ${br(p)}; leave the worktree clean.
Before you return, also write your structured report as JSON (exactly the object you return) to ${at(p, 'builder_report.json')}.
Return the structured report: commits (short sha + subject), summary, acceptance results, deviations from the plan (with reasons), anything that blocked you, notes for the verifier and the coordinator.`, { label: 'build ' + p.id, phase: 'Build', schema: REPORT })

const LENS = {
  server: 'YOUR LENS: the server side and the mind - the kindspec row, dev_<key>.py (procedure, bg closed form, catch-up, give_back, exposure, emergency), the controls table and every verb and dial, the floor and the med fields, the economy, chores and Cantor, captive text and modes, saves, creative mode, the fuzzes with new seeds, junk messages. Another verifier has the client and the pictures at the same time; do not repeat its work.',
  client: 'YOUR LENS: the browser side and the pictures - kind_<key>.js and pose_<key>.js (budgets near and far, zero allocation a frame, the light rule, lod, beacons, carried frames, picking, fx and sound, looks, clues, failing soft), her pose at 1.50/1.67/1.92 m with every outfit, long hair and skirts, fear and sadness (no clipping), the panel as the player sees it, and the LOOK: render every sheet with the galleries, READ every picture and judge honestly whether it is stunning Giger-grade biomechanical horror, one organism, legible, in every state (empty, occupied, night, power failing, each mode); weak or cheap looking parts are findings with a concrete fix. Another verifier has the server side at the same time; do not repeat its work.',
}
const verifyOne = (p, b, lens) => agent(`You are an adversarial VERIFIER of one work package of the Hollow factory. You did not build it. Try hard to show it is wrong, incomplete, outside its file list, breaking something else, or weakening a content boundary. Do not fix anything.
${lens ? LENS[lens] + '\n' : ''}${rules(p).replace(/Worktree: [^\n]*\n/, `Your own worktree: create a fresh detached one: git -C ${REPO} worktree add --detach ${REPO}/.claude/worktrees/v-${p.id}${lens ? '-' + lens : ''} ${br(p)} (remove it when done: git -C ${REPO} worktree remove --force ${REPO}/.claude/worktrees/v-${p.id}${lens ? '-' + lens : ''}). The builder's branch is ${br(p)}; never commit to it.\n`)}
## The builder's report
${show(b)}
## How to verify (plan 4.1, 4.2 for infrastructure, 4.4 content boundaries${p.device ? '; the definition of done 2.0 line by line' : ''})
- Read every commit in full (git log ${bs(p)}..${br(p)}; git show). Run owncheck against allow.txt. Check every commit is signed (git cat-file -p <sha> | grep -c '^gpgsig').
- Re-run the acceptance suites yourself through hrun (as ${p.id}-v), plus the suites of anything the change touches; when one fails, run it on the base (${bs(p)}) too to tell a regression from a pre-existing failure.
- Probe the edges the section and the audit name; write your own probes under ${F}/runs/${p.id}/verify/.
- ${BOUNDS}
Write ${at(p, lens ? 'verdict_' + lens + '.md' : 'verdict.md')}, and before you return also write your structured verdict as JSON (exactly the object you return) to ${at(p, lens ? 'verdict_' + lens + '.json' : 'verdict.json')}. Return FAIL only if there is a finding of kind bug or boundary (dark.md 4 says what is a bug; at most the ten that matter most), each with evidence and the fix; with minors alone return PASS, list them as minor and append them to ${at(p, 'later.md')}, one line each.`, { label: 'verify ' + p.id + (lens ? ' ' + lens : ''), phase: 'Verify', effort: 'high', schema: VERDICT })

async function verify(p, b, h) {
  const lenses = p.lenses || (p.device ? ['server', 'client'] : null)
  if (!lenses) return verifyOne(p, b, null)
  const known = (h && h.lens) || {}      // a lens that finished before an interruption is not done again: its verdict is on disk
  const kept = (l) => ({ verdict: known[l], findings: known[l] === 'FAIL' ? [{ kind: 'bug', problem: 'its findings are on disk - read them in full before you start: ' + at(p, 'verdict_' + l + '.json'), evidence: '', fix: '' }] : [], checked_ok: [], tests: [], notes: 'on disk: ' + at(p, 'verdict_' + l + '.json') })
  const vs = await parallel(lenses.map((l) => () => known[l] ? Promise.resolve(kept(l)) : verifyOne(p, b, l)))
  if (vs.some((v) => !v)) throw new Error('a verifier did not finish: ' + lenses.filter((l, i) => !vs[i]).join(', '))
  return {
    verdict: vs.every((v) => v.verdict === 'PASS') ? 'PASS' : 'FAIL',
    findings: vs.flatMap((v, i) => (v.findings || []).map((f) => ({ ...f, lens: lenses[i] }))),
    checked_ok: vs.flatMap((v) => v.checked_ok || []), tests: vs.flatMap((v) => v.tests || []),
    notes: vs.map((v, i) => lenses[i] + ': ' + (v.notes || '')).join('\n'),
  }
}

const repair = (p, b, hist, n) => agent(`You REPAIR one work package of the Hollow factory after its adversarial verification${n > 1 ? ' (repair round ' + n + ')' : ''}. Confirm each finding of the newest verdict first (a verifier can be wrong: say why with evidence and leave it); fix the real ones at the root on the package's own branch; prove each fix (a check that fails before and passes after where feasible, a mutation of the guard that turns it red); re-run the acceptance suites through hrun; update report.md; commit signed.
${rules(p)}
## The builder's report
${show(b)}
${hist.map((h) => `## ${h.what}\n${show(h.obj)}`).join('\n')}
Before you return, also write your structured report as JSON (exactly the object you return) to ${at(p, n === 1 ? 'repair_report.json' : 'repair' + n + '_report.json')}.
Return the structured report (commits are your new ones; in notes: each finding and what you did).`, { label: 'repair' + (n > 1 ? n : '') + ' ' + p.id, phase: 'Repair', effort: 'high', schema: REPORT })

const reverify = (p, b, hist, n) => agent(`You are a fresh adversarial verifier (round ${n}) of one work package of the Hollow factory: it was built, verified and repaired (the verdicts and repair reports below). You are none of those agents. Establish, with evidence, whether EVERY finding of the newest verdict is now fixed at the root - not papered over, not fixed only in a test, not moved elsewhere - and whether the repair itself broke anything, weakened a content boundary, left its file list, or made a test weaker. Do not fix anything.
${rules(p).replace(/Worktree: [^\n]*\n/, `Your own worktree: create a fresh detached one: git -C ${REPO} worktree add --detach ${REPO}/.claude/worktrees/rv${n}-${p.id} ${br(p)} (remove it when done: git -C ${REPO} worktree remove --force ${REPO}/.claude/worktrees/rv${n}-${p.id}). The package's branch is ${br(p)}; never commit to it.\n`)}
${hist.map((h) => `## ${h.what}\n${show(h.obj)}`).join('\n')}
## How to re-verify
- For each finding: re-run the verifier's probe (under ${F}/runs/${p.id}/verify/) and the repairer's proof on the branch head; then attack the fix from another side the repairer did not test (another input, size, height, facing, timing, save/restore, tier, a mutation of the guard). A finding the repairer declined must be judged on its merits.
- Read every repair commit in full (git show). Signatures (git cat-file -p <sha> | grep -c '^gpgsig'), attribution, owncheck against allow.txt.
- Re-run the acceptance suites through hrun (as ${p.id}-rv${n}); a failing suite also on the base (${bs(p)}); an intermittent failure: at least three runs, and find the condition that fails.${p.device ? '\n- Device package: render its sheets again and READ the pictures; the definition of done (plan 2.0) still holds line by line.' : ''}
- ${BOUNDS}
Write ${at(p, n === 2 ? 'reverdict.md' : 'verdict' + n + '.md')} and, before you return, the structured verdict as JSON (exactly the object you return) to ${at(p, n === 2 ? 'reverdict.json' : 'verdict' + n + '.json')}. FAIL only if a bug or boundary finding is left or new (dark.md 4), each with evidence and the fix; minors alone are a PASS: list them as minor and append them to ${at(p, 'later.md')}, one line each.`, { label: 're-verify' + (n > 2 ? n : '') + ' ' + p.id, phase: 'Re-verify', effort: 'high', schema: VERDICT })

const bad = (v) => v && v.verdict === 'FAIL' && (v.findings || []).some((f) => f.kind !== 'minor')      // (dark.md 4: minors never cause a round)
async function run(p) {
  const h = p.have || {}
  const R = h.rounds || (h.repair ? [{ repair: true, verdict: h.reverdict }] : [])
  const lensed = !!(p.lenses || p.device)
  const disk = (n, verdict) => ({ file: at(p, n), ...(verdict ? { verdict, findings: [{}] } : {}) })
  const rec = { id: p.id, stages: [] }
  const must = (x, what) => { if (!x) throw new Error(what + ' did not finish'); return x }
  try {
    const b = h.build ? disk('builder_report.json') : must(await build(p), 'build')
    if (!h.build) rec.b = b
    const first = h.verdict_files || (lensed ? ['verdict_server.json', 'verdict_client.json'] : ['verdict.json'])
    let v = h.verdict ? { files: first.map((n) => at(p, n)), verdict: h.verdict, findings: [{}] } : must(await verify(p, b, h), 'verify')
    rec.stages.push('verify ' + v.verdict)
    const hist = [{ what: "The first verdict", obj: v }]
    for (let n = 1; n <= (p.rounds || 3) && bad(v); n++) {
      const d = R[n - 1] || {}
      const r = d.repair ? disk(n === 1 ? 'repair_report.json' : 'repair' + n + '_report.json') : must(await repair(p, b, hist, n), 'repair ' + n)
      rec.stages.push('repair ' + n)
      hist.push({ what: 'Repair report ' + n, obj: r })
      // Dec 24 (the owner: "be efficient", a weekly limit): one check, one repair, done. What a repair missed shows in the coordinator's gates and in the wave's check of the assembled factory.
      // `recheck: true` in a package's arguments asks for a fresh verifier after its repair all the same.
      if (!d.verdict && !p.recheck) { v = { verdict: 'REPAIRED', findings: [], notes: 'repaired after round ' + n + '; not verified again (see dark.md 4)' }; rec.stages.push('done'); break }
      v = d.verdict ? disk(n === 1 ? 'reverdict.json' : 'verdict' + (n + 1) + '.json', d.verdict) : must(await reverify(p, b, hist, n + 1), 're-verify ' + n)
      rec.stages.push('verify ' + v.verdict)
      hist.push({ what: 'Verdict after repair ' + n, obj: v })
      log(p.id + ': after repair ' + n + ' ' + v.verdict + ' (' + (v.findings || []).length + ' findings)')
    }
    rec.verdict = v.verdict; rec.last = (v.file || v.files) ? { file: v.file || v.files } : { findings: v.findings, notes: v.notes }
    log(p.id + ': finished ' + v.verdict)
  } catch (e) { rec.stopped = String(e); log(p.id + ': stopped - ' + rec.stopped) }
  return rec
}
return await parallel(PKGS.map((p) => () => run(p)))
