# Lessons for the 33 device builders and their verifiers (the coordinator's running list; newest last; binding where it says so)

1. (09:20) **The per-kind runner's interface is out**: F/runs/wp31r/interface.md - what `tests/kinds/<key>.py` is written against (the signatures are fixed). Write your scenarios to it now; no need to wait for the runner.
2. (09:20) **The halls get their own architecture and light** (new package `halls`, F/runs/halls/brief.md): vaults, ribs, portals and a mood of coloured light per hall. Your device stands in it: do not build walls, arches or
   lamps for the room; make the machine. Your model's own light must read in dim coloured light of any hue (keep contrast in the silhouette, not only in the hue).

## Build farm: what the first builder left you (09:43 UTC)
Every device package was begun on the main machine for about 45 minutes before it moved to a helper machine. What that first builder found out (notes, shared-code faults in needs.md, a design, drafts) lies in
`runs/<your id>/from_main/` on your machine (refreshed by the machine's loop; the last state arrives at about 10:00 UTC). Read it before you finish your design.md and again before your first commit: it is a colleague's work
to use, correct and go beyond, not a rule. Faults in shared code it lists are already with the coordinator.
