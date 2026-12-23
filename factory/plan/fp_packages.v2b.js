export const meta = {
  name: 'factory-packages',
  description: 'Build, adversarially verify and repair a batch of factory work packages, each on its own branch and worktree',
  phases: [
    { title: 'Build', detail: 'one builder per package in its worktree' },
    { title: 'Verify', detail: 'one adversarial verifier per package, never its builder' },
    { title: 'Repair', detail: 'only for packages with findings' },
    { title: 'Re-verify', detail: 'a second, independent verifier checks every finding is fixed at the root and the repair broke nothing' },
    { title: 'Repair 2', detail: 'only when the re-verifier still finds something' },
  ],
}

const S = '/tmp/claude-0/s/700943689241/scratchpad'
const F = S + '/factory'
const REPO = '/home/user/sentient_npc_worldsim_xxx_medacurt'
const PLAN = F + '/design/plan.md'
const PKGS = (args && args.packages) || []
const BASE = (args && args.base) || 'factory'

const wt = (p) => p.worktree || (REPO + '/.claude/worktrees/fp-' + p.id)
const br = (p) => p.branch || ('fp/' + p.id)

function rules(p) {
  return `
## Who you are and where you work
Package: ${p.title} (plan.md: find its section with grep -n "^### ${p.title.split(' ')[0]}" ${PLAN} or the heading text "${p.title}").
Worktree: ${wt(p)} on branch ${br(p)} (created from ${BASE} at ${p.base_sha || 'its tip'}). Work ONLY there. The main checkout ${REPO} and every other worktree are other people's: read-only for you. Never push. Never rebase or edit another branch.
${p.resume ? '\n## RESUME (binding)\nA previous agent of this package (its builder, verifier or repairer) was stopped part-way through - by a usage limit, a container restart or the owner pausing the build. Its work is committed on ' + br(p) + ': ' + p.resume + '. Start by reading those commits (git log ' + BASE + '..HEAD; git show) and ' + F + '/runs/' + p.id + '/ (its notes, reports and logs). Review that work critically - keep what is right, fix what is wrong, finish everything that is missing - do not start over and do not duplicate it.\n' : ''}${p.extra ? '\n## Coordinator notes for this package (binding)\n' + p.extra + '\n' : ''}
## Read first (in this order)
1. ${PLAN}: your package's section; sections 0, 0.1-0.4, 4 and 5 (ground rules, roles, per-kind file layout, the live flag, verification, running constraints); section 9 (the audit findings mapped to your package); Appendix A if you touch a hot file; Appendix C (hrun, owncheck).
2. ${F}/design/decisions.md (binding: the content boundaries override everything, including the plan).
3. The integration sections your section lists: ${F}/design/integration.md; and the audit: ${F}/design/audit.md.
4. Only the design sections your section lists (${F}/design/layout.md, economy_minds.md, controls.md, controls.json, client_arch.md, selection.md): use their tables of contents; do not read 250 KB files whole.
5. Background when needed: ${F}/architecture_brief.md and ${F}/map_*.md (line numbers there refer to 6405742; the code has moved - re-check every anchor).

## Running rules (plan section 5; all binding)
- Python ALWAYS: PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I). Run suites and tools through the wrapper: ${F}/plan/bin/hrun ${p.id} <light|heavy|browser> <timeout_s> <script.py|cmd> [args...] from your worktree root (heavy = world suites, fuzz/harness at size, anything >30 s or >1 GB; browser = anything with Chromium). Long runs in the background, waited on with Monitor; foreground sleep is blocked.
- Tools always get output paths outside the repository (${F}/out/${p.id}/...).
- Git: stage explicit paths only (never git add -A / . / commit -a); the 148 tracked .pyc files are never committed (restore any that show modified: git checkout -- <path>). Commit messages say what and why and end with exactly:
Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LFebKK8VZVKJ6Rwmz7rUdx
- COMMIT EARLY AND OFTEN: commit each coherent step as soon as it works (signed), so an interruption (a usage limit, a crash) never loses work; a later commit may complete an earlier one.
- Every commit must be SIGNED (commit.gpgsign is on): after each commit check git cat-file -p HEAD | grep -q '^gpgsig'; if it is missing, re-sign with git commit --amend --no-edit (wait and retry if the signing service is briefly down). Never leave an unsigned commit.
- Ownership: edit only the files your section lists (plus new files under its paths). Write ${F}/runs/${p.id}/allow.txt (fnmatch patterns of your file list) first; before you finish run python3 -B ${F}/plan/bin/owncheck.py (see Appendix C for its arguments) and fix any violation. A file you need that another package owns: stop and report it.
- No model names anywhere (the attribution line above is the one exception; commits before Dec 23 carry an earlier version of it - both are right, never rewrite them). Content boundaries (decisions.md) override everything.
- The machine is shared by many agents at once (4 cores, 2 heavy lanes, 1 browser): while you develop, run only the sections or --unit parts you need through the light lane; a heavy or browser suite once when you are ready, never in a loop, and never wait idle on a lane - do other work of the package meanwhile. A queued heavy run can wait 20 minutes or more: that is normal, never kill another agent's process.
- Do NOT use TaskCreate, TaskUpdate or TaskList: that list belongs to the coordinator. Keep your checklist in ${F}/runs/${p.id}/ (report.md or notes.md).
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

const build = (p) => agent(`You are the BUILDER of one work package of the Hollow factory (a Python voxel NPC world-sim: server sentient/, browser client web/js/).
${rules(p)}
## Your job
Implement your package exactly as its plan section says (goal, files, acceptance), applying every audit finding section 9 maps to it. Run its acceptance tests through hrun until they pass. Write ${F}/runs/${p.id}/report.md (commands, results, numbers, pictures you read, deviations) and ${F}/runs/${p.id}/doc_delta.md (plan 4.6: the docs text you would add, for the closer - never edit the shared docs yourself unless your section says you own them). Commit in sensible signed commits on ${br(p)}; leave the worktree clean.
Before you return, also write your structured report as JSON (exactly the object you return) to ${F}/runs/${p.id}/builder_report.json, so the coordinator can recover it after a restart.
Return the structured report: commits (short sha + subject), summary, acceptance results, deviations from the plan (with reasons), anything that blocked you, notes for the verifier and the coordinator.`, { label: 'build ' + p.id, phase: 'Build', schema: REPORT })

const verify = (p, b) => agent(`You are the adversarial VERIFIER of one work package of the Hollow factory. You did not build it. Try hard to show it is wrong, incomplete, outside its file list, breaking something else, or weakening a content boundary. Do not fix anything.
${rules(p).replace(/Worktree: [^\n]*\n/, `Your own worktree: create a fresh detached one: git -C ${REPO} worktree add --detach ${REPO}/.claude/worktrees/v-${p.id} ${br(p)} (remove it when done: git -C ${REPO} worktree remove --force ${REPO}/.claude/worktrees/v-${p.id}). The builder's branch is ${br(p)}; never commit to it.\n`)}
## The builder's report
${JSON.stringify(b || {}, null, 1)}
## How to verify (plan 4.1, 4.2 for infrastructure, 4.4 content boundaries)
- Read every commit in full (git log ${BASE}..${br(p)}; git show). Run owncheck against allow.txt. Check every commit is signed (git cat-file -p <sha> | grep -c '^gpgsig').
- Re-run the package's acceptance suites yourself through hrun (as ${p.id}-v), plus the suites of anything the change touches; when one fails, run it on the base (${BASE}) too to tell a regression from a pre-existing failure.
- Probe the edges the section and the audit name; write your own probes under ${F}/runs/${p.id}/verify/.
- Content boundaries: nothing sexual or reproductive (names, labels, strings, client text, docs), clothing never taken and the Lavage dry, adults only, no death or lasting harm, intimate parts never touched, neutral poses, no player verb that starts or intensifies harm.
Write ${F}/runs/${p.id}/verdict.md, and before you return also write your structured verdict as JSON (exactly the object you return) to ${F}/runs/${p.id}/verdict.json. Return PASS only if there is nothing to fix; otherwise FAIL with findings (bug / boundary / minor), each with evidence and the fix.`, { label: 'verify ' + p.id, phase: 'Verify', schema: VERDICT, ...(p.verify === 'light' ? { effort: 'medium' } : {}) })

const repair = (p, b, v) => agent(`You REPAIR one work package of the Hollow factory after its adversarial verification. Confirm each finding first (the verifier can be wrong: say why with evidence and leave it); fix the real ones at the root on the package's own branch; prove each fix (a check that fails before and passes after where feasible); re-run the acceptance suites through hrun; update report.md; commit signed.
${rules(p)}
## The builder's report
${JSON.stringify(b || {}, null, 1)}
## The verifier's verdict
${JSON.stringify(v || {}, null, 1)}
Before you return, also write your structured report as JSON (exactly the object you return) to ${F}/runs/${p.id}/repair_report.json.
Return the structured report (commits are your new ones; in notes: each finding and what you did).`, { label: 'repair ' + p.id, phase: 'Repair', schema: REPORT })

const reverify = (p, b, v, r) => agent(`You are the SECOND adversarial verifier of one work package of the Hollow factory: the package was built, verified (the verdict below, with findings) and repaired (the repair report below). You are neither its builder, its first verifier nor its repairer. Your job: establish, with evidence, whether EVERY finding is now fixed at the root - not papered over, not fixed only in a test, not moved elsewhere - and whether the repair itself broke anything, weakened a content boundary, left its file list, or made a test weaker. Do not fix anything.
${rules(p).replace(/Worktree: [^\n]*\n/, `Your own worktree: create a fresh detached one: git -C ${REPO} worktree add --detach ${REPO}/.claude/worktrees/rv-${p.id} ${br(p)} (remove it when done: git -C ${REPO} worktree remove --force ${REPO}/.claude/worktrees/rv-${p.id}). The package's branch is ${br(p)}; never commit to it.\n`)}
## The first verifier's verdict
${JSON.stringify(v || {}, null, 1)}
## The repair report
${JSON.stringify(r || {}, null, 1)}
## How to re-verify
- For each finding: re-run the first verifier's probe (they are under ${F}/runs/${p.id}/verify/) and the repairer's proof on the branch head; then attack the fix from another side the repairer did not test (another input, size, height, facing, timing, save/restore, tier, a mutation of the guard). A finding the repairer declined must be judged on its merits.
- Read every repair commit in full (the commits the repair report lists; git show). Signatures (git cat-file -p <sha> | grep -c '^gpgsig'), attribution lines, owncheck against ${F}/runs/${p.id}/allow.txt.
- Re-run the package's acceptance suites through hrun (as ${p.id}-rv); a failing suite also on the base (${BASE}) to tell a regression from a pre-existing failure; an intermittent failure: run it at least three times and find the condition that fails.
- Content boundaries (decisions.md) as for any verifier.
Write ${F}/runs/${p.id}/reverdict.md and, before you return, the structured verdict as JSON (exactly the object you return) to ${F}/runs/${p.id}/reverdict.json. PASS only if every finding is fixed and nothing new is wrong; otherwise FAIL with findings (bug / boundary / minor), each with evidence and the fix.`, { label: 're-verify ' + p.id, phase: 'Re-verify', schema: VERDICT })

const repair2 = (p, b, v, r, rv) => agent(`You REPAIR one work package of the Hollow factory a SECOND time: it was verified, repaired, and an independent re-verifier still found the problems below. Confirm each re-verifier finding first (it can be wrong: say why with evidence and leave it); fix the real ones at the root on the package's own branch; prove each fix (a check that fails before and passes after, a mutation of the guard that turns it red); re-run the acceptance suites through hrun; update report.md; commit signed.
${rules(p)}
## The first verifier's verdict
${JSON.stringify(v || {}, null, 1)}
## The first repair report
${JSON.stringify(r || {}, null, 1)}
## The re-verifier's verdict (your work list)
${JSON.stringify(rv || {}, null, 1)}
Before you return, also write your structured report as JSON (exactly the object you return) to ${F}/runs/${p.id}/repair2_report.json.
Return the structured report (commits are your new ones; in notes: each re-verifier finding and what you did).`, { label: 'repair2 ' + p.id, phase: 'Repair 2', schema: REPORT })

const out = await pipeline(PKGS,
  (p) => p.prebuilt ? Promise.resolve(p.prebuilt) : build(p),
  (b, p) => p.preverdict ? { b, v: p.preverdict, reused: 'verdict from an earlier run (the repair was stopped part-way)' }
    : (p.verify === 'none') ? { b, v: null, skipped: 'verification skipped by the coordinator' }
    : verify(p, b).then((v) => ({ b, v }), (e) => ({ b, v: null, verr: String(e) })),
  (bv, p) => p.prerepair ? { ...bv, r: p.prerepair, reusedRepair: 'repair report from an earlier run' }
    : (bv.v && bv.v.verdict === 'FAIL' && (bv.v.findings || []).length)
    ? repair(p, bv.b, bv.v).then((r) => ({ ...bv, r }), (e) => ({ ...bv, r: null, rerr: String(e) }))
    : bv,
  (bvr, p) => p.prereverdict ? { ...bvr, rv: p.prereverdict, reusedReverdict: 'second verdict from an earlier run' }
    : (bvr.r && p.reverify !== 'none')
    ? reverify(p, bvr.b, bvr.v, bvr.r).then((rv) => ({ ...bvr, rv }), (e) => ({ ...bvr, rv: null, rverr: String(e) }))
    : bvr,
  (x, p) => (x.rv && x.rv.verdict === 'FAIL' && (x.rv.findings || []).length)
    ? repair2(p, x.b, x.v, x.r, x.rv).then((r2) => ({ ...x, r2 }), (e) => ({ ...x, r2: null, r2err: String(e) }))
    : x,
)
return PKGS.map((p, i) => ({ id: p.id, ...(out[i] || { lost: true }) }))
