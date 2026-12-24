export const meta = {
  name: 'factory-post-merge-reverify',
  description: 'Independently re-verify the repairs of factory packages already merged into the trunk; fix what is still wrong on a follow-up branch and verify the fix',
  phases: [
    { title: 'Re-verify', detail: 'one fresh adversarial verifier per merged package: every finding fixed at the root, nothing broken by the repair' },
    { title: 'Fix', detail: 'only where the re-verifier still finds something: a follow-up branch from the trunk' },
    { title: 'Check fix', detail: 'a third verifier checks the follow-up fix' },
  ],
}

const S = '/tmp/claude-0/s/700943689241/scratchpad'
const F = S + '/factory'
const REPO = '/home/user/sentient_npc_worldsim_xxx_medacurt'
const PLAN = F + '/design/plan.md'
const ITEMS = (args && args.items) || []
const BASE = (args && args.base) || 'factory'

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

const common = (it) => `
## Where things are
Package: ${it.title} (plan: grep -n "^### ${it.title.split(' ')[0]}" ${PLAN}). It is MERGED into the trunk branch '${BASE}' (merge commit ${it.merge}); its own branch is ${it.branch}. Its files: ${F}/runs/${it.id}/allow.txt. Its reports: ${F}/runs/${it.id}/ - report.md, verdict.json (the first verifier's findings) and verdict.md, verify/ (the verifier's probes), repair_report.json (what the repairer did; its probes under repair/ or out/${it.id}/repair/).
Read first: plan.md section 0-0.4, 4, 5 and the package's section; ${F}/design/dark.md (binding, the owner's newest direction: content rules v2, and section 4 on speed) and ${F}/design/decisions.md (binding where dark.md does not replace it); the design sections the package's section names.
## Notes from others (binding)
${F}/runs/${it.id}/from_*.md, needs_routed.md and coordinator_look.md where they exist (on a helper machine the newer copies in ${F}/runs/${it.id}/from_main/): decisions of the coordinator and what other packages found out about yours. Read them before you start and once more before your report.
## Running rules (binding)
- Python ALWAYS: PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I). Suites and tools through ${F}/plan/bin/hrun <tag> <light|heavy|timed|browser> <timeout_s> <script.py|cmd> from a worktree root (heavy: world suites or anything over 30 s or 1 GB; browser: Chromium, one at a time). Long runs in the background, waited on with Monitor; foreground sleep is blocked. Never run more than one heavy suite at a time yourself.
- Tool output outside the repository (${F}/out/${it.id}-rv/...).
- The main checkout ${REPO} and every other worktree are other people's: read-only. Never push. Never rebase. Other packages build in parallel.
- Known reds that are not this package's (compare with the trunk before reporting): test_hollow_aliens.py seed 777 section 5 and seed 4242 section 8 with some hash seeds (WP-23), test_hollow_captive_mind.py's 30 s mode check (WP-24).
- Containers here restart (the disk survives): write your notes to disk early and keep them current.
- The machine is shared by many agents at once (4 cores, 2 heavy lanes, 1 browser): a heavy or browser suite once when you need it, never in a loop; do other work while you wait on a lane (20 minutes can be normal); never kill another agent's process.
- Do NOT use TaskCreate, TaskUpdate or TaskList: that list belongs to the coordinator. Keep your checklist in your notes file. The attribution line's version changed on Dec 23 (earlier commits carry the older one): both are right.
${it.resume ? '\n## RESUME (binding)\nAn earlier agent of this package was stopped part-way through, not by a fault. Read ' + F + '/runs/' + it.id + '/resume_note.md first: it says where it stood, what is committed and what is not. Keep what is right, finish what is missing, do nothing twice.\n' : ''}${it.focus ? '\n## The coordinator\'s focus for this package (binding, in addition to every finding)\n' + (it.focus === true ? 'Read ' + F + '/runs/' + it.id + '/focus.md in full first.' : it.focus) + '\n' : ''}`

const reverify = (it) => agent(`You are an independent adversarial RE-VERIFIER of one work package of the Hollow factory (a Python voxel NPC world-sim: server sentient/, browser client web/js/). The package was built, verified by someone else (findings), repaired by a third agent and merged. You are none of them. Establish, with evidence, whether EVERY finding of the first verdict is fixed at the root - not papered over, not fixed only in a test, not moved elsewhere - and whether the repair (or the merge) broke anything, weakened a content boundary, made a test weaker, or left the package's file list. Do not fix anything.
${common(it)}
## How
- Work in a fresh detached worktree of the trunk: git -C ${REPO} worktree add --detach ${REPO}/.claude/worktrees/rv-${it.id} ${BASE} (remove it when done: git -C ${REPO} worktree remove --force ${REPO}/.claude/worktrees/rv-${it.id}).
- For each finding: re-run the first verifier's probe and the repairer's proof on the trunk; then attack the fix from a side the repairer did not test (another input, size, height, facing, timing, load, save/restore, tier, a mutation of the guard). A finding the repairer declined or left as a seam: judge it on its merits.
- Read every repair commit in full (git show; the repair report lists them). Re-run the package's acceptance suites through hrun (tag ${it.id}-rv); an intermittent failure: run it at least three times and find the condition that fails.
- Content boundaries v2 (design/dark.md section 2 is the full list; it replaces the older texts). NEVER: anything sexual or reproductive (names, labels, strings, client text, docs, pictures), pregnancy, birth, eggs or hatching; nudity (clothing is never taken, the Lavage stays dry); anyone under 18 or of unknown age in any role, living or dead, or a child's things; intimate parts touched, cut or shown; poses that are not neutral; phallic, yonic, genital, womb or breast forms; a person enclosed in a fleshy sac or pod; a player verb that starts or worsens harm to a living captive; echoes of real atrocities. ALLOWED since Dec 24, and wanted: death, wounds, scars, grafts, amputation, harvested organs, bone, nerve and blood, the dead and their parts on lines, racks and in walls, human skulls, ribs, hands and faces in the architecture and machines, opened androids. Too dark is no finding; tame is one. The farm's 33 working machines keep their vital floor (they keep their stock alive). A unit's hand only at named service points.
Write ${F}/runs/${it.id}/postverdict.md and, before you return, the structured verdict as JSON (exactly the object you return) to ${F}/runs/${it.id}/postverdict.json. FAIL only if a bug or boundary finding is left or new (dark.md 4), each with evidence and the fix; minors alone are a PASS, listed as minor.`, { label: 're-verify ' + it.id, phase: 'Re-verify', schema: VERDICT })

const fix = (it, rv) => agent(`You FIX what an independent re-verifier still found wrong in one work package of the Hollow factory that is already merged into the trunk. Confirm each finding first (the re-verifier can be wrong: say why with evidence and leave it); fix the real ones at the root; prove each fix (a check that fails before and passes after, and a mutation of the guard that turns it red); re-run the package's acceptance suites through hrun; commit signed.
${common(it)}
## Your branch
Create it from the trunk: git -C ${REPO} worktree add -b ${it.branch}-r2 ${REPO}/.claude/worktrees/fp-${it.id}-r2 ${BASE} - work ONLY there. Edit only the package's files (allow.txt); a file outside it: stop and report it (the coordinator routes it). Stage explicit paths only; never commit .pyc; every commit SIGNED (check git cat-file -p HEAD | grep -q '^gpgsig'; re-sign with git commit --amend --no-edit if missing) and ending with exactly:
Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LFebKK8VZVKJ6Rwmz7rUdx
Commit each working step at once. No model names anywhere.
## The re-verifier's verdict (your work list)
${JSON.stringify(rv || {}, null, 1)}
Append a section 'Post-merge fix' to ${F}/runs/${it.id}/report.md. Before you return, write your structured report as JSON (exactly the object you return) to ${F}/runs/${it.id}/postfix_report.json. Leave the worktree clean.`, { label: 'fix ' + it.id, phase: 'Fix', effort: 'high', schema: REPORT })

const checkfix = (it, rv, fx) => agent(`You CHECK a follow-up fix to one work package of the Hollow factory: an independent re-verifier found the problems below in the merged package, and a fixer worked on branch ${it.branch}-r2 (from the trunk '${BASE}'). You are none of them. Establish whether every re-verifier finding is now fixed at the root on ${it.branch}-r2, and whether the fix broke anything or weakened a test or a content boundary. Do not fix anything.
${common(it)}
## How
Work in a fresh detached worktree: git -C ${REPO} worktree add --detach ${REPO}/.claude/worktrees/cf-${it.id} ${it.branch}-r2 (remove it when done). Read every commit of git log ${BASE}..${it.branch}-r2 in full; signatures and attribution; owncheck (${F}/plan/bin/owncheck.py --repo ${REPO} --base ${BASE} --head ${it.branch}-r2 --allow ${F}/runs/${it.id}/allow.txt); re-run each finding's probe and the acceptance suites through hrun (tag ${it.id}-cf); attack each fix from another side.
## The re-verifier's verdict
${JSON.stringify(rv || {}, null, 1)}
## The fixer's report
${JSON.stringify(fx || {}, null, 1)}
Write ${F}/runs/${it.id}/postcheck.md and, before you return, the structured verdict as JSON to ${F}/runs/${it.id}/postcheck.json.`, { label: 'check fix ' + it.id, phase: 'Check fix', schema: VERDICT })

// have: { rv: 'FAIL'|'PASS', fx: true } -> that stage is finished, its report on disk (postverdict.json, postfix_report.json); resume: true -> runs/<id>/resume_note.md says what the stopped agent left
const onDisk = (it, n) => `${F}/runs/${it.id}/${n}`
async function one(it) {
  const h = it.have || {}
  const rv = h.rv ? { verdict: h.rv, findings: [{ kind: 'bug', problem: 'the findings are on disk - read them in full before you start: ' + onDisk(it, 'postverdict.json'), evidence: '', fix: '' }], checked_ok: [], tests: [], notes: 'on disk' } : await reverify(it).catch((e) => ({ verdict: 'ERROR', findings: [], checked_ok: [], tests: [], notes: String(e) }))
  const rec = { id: it.id, rv }
  if (rv && rv.verdict === 'FAIL' && (rv.findings || []).length) {
    rec.fx = h.fx ? { commits: ['on disk'], notes: 'its report: ' + onDisk(it, 'postfix_report.json') } : await fix(it, rv).catch((e) => ({ error: String(e) }))
    if (it.recheck && rec.fx && !rec.fx.error && (rec.fx.commits || []).length) {      // Dec 24: one fix, done; the gates check it (recheck: true asks for a fresh verifier all the same)
      rec.cf = await checkfix(it, rv, rec.fx).catch((e) => ({ verdict: 'ERROR', notes: String(e) }))
    }
  }
  log(it.id + ': re-verify ' + (rv && rv.verdict) + (rec.fx ? ', fix ' + ((rec.fx.commits || []).length) + ' commits' : '') + (rec.cf ? ', check ' + rec.cf.verdict : ''))
  return rec
}
return await parallel(ITEMS.map((it) => () => one(it)))
