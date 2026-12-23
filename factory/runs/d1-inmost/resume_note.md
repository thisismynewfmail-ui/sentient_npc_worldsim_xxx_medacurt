# Resume note: d1-inmost (Dec 23)

A first builder read and began to design this package on the main coordinator's machine for about half an hour (from ~09:10 UTC); then the owner approved more machines and the package moved to one of them. Nothing is
committed on fp/d1-inmost. What it left is in this folder: `notes.md` (its reading list, findings, traps: useful, check what you rely on), and `design.md` / `draft/` if they are there. You are the builder now: take over, keep
what is good, improve what is not.

## Repair restarted, 11:12 UTC (this is the newest state; it replaces what is above)
The package is built and had its first check: FAIL (verdict_server.*, verdict_client.*). A first repairer worked 10:52-11:10 and was stopped only because it could not be told of a new binding note. Its work is on fp/d1-inmost:
- f24a2550: server repairs; ac289794: factory-next 46b0af4b merged.
- HEAD (14ac2847): its client rewrite, UNFINISHED and unchecked (kind_inmost.js, pose_inmost.js). Keep what is right.
Read first: coordinator_look.md (it exists now; its point 1, the opening and her couch, is a content boundary and comes before everything else in the client), then from_coordinator.md, then go on with the findings that are still open.
