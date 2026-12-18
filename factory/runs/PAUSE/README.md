# The pause of Dec 18, ~06:00 UTC: exact resume arguments

Launch each of these with the Workflow tool once the worktrees exist (docs/factory-build/README.md, "Resume"):
- plan/fp_packages.js with args = resume_fp_packages_1.json (WP-13+20 bundle verify, WP-14 verify)
- plan/fp_packages.js with args = resume_fp_packages_2.json (WP-18 verify, WP-19 repair from its saved verdict)
- plan/fp_packages.js with args = resume_fp_packages_3.json (WP-15 verify, its two final re-runs first)
- plan/art_pass.js with args = resume_art_pass.json (WP-10b: the verifier, then a repair if needed)
The args are the original launches' (workflow_*.json here) with the finished stages attached (prebuilt / preverdict) and a
note for each agent on where its predecessor stopped. Open issue 1 in STATUS.md (WP-17's B6 timing on the merged trunk) is
the coordinator's first job.
