

---

# Repair after the adversarial verification (Dec 19 and Dec 23)

The verdict was FAIL with four findings. I checked each before changing anything: all four are real, and all four are
fixed. Testing the fixes against what the game really does turned up three more faults nobody had looked for (below);
those are fixed too.

The builder's text above describes the first shell. **Its geometry is no longer what is drawn**: the back-shell, the
spine, the ribs and the clamps were redrawn. Where the two parts of this report disagree, this one is right.

## Commits (all signed, on top of the builder's 6fdd179)

| sha | what |
|---|---|
| f6e359e | (first repair sitting) the back-shell redrawn as a deep U, the spine arching back behind her head; the people suite's body check |
| c2aa647 | (first repair sitting, saved as it stood when the usage limit stopped it) the spine's core thinner, the ribs bowed back; the body-language cases |
| 22616bb | the back-shell drawn again round a measured map of where she, her clothes, hats and hair can be; clamps that end over the outer arm; the hip band lower |
| a2ed1ee | the people suite: her gaze, the widest hats, a cloak, the fullest dress; the bands against swinging hair; dev_cocoon.py's docstring |
| c984481 | the clamps drawn out into claws; the pinned hip band height and the budget's note |
@@COMMITS@@

## The four findings

| # | finding | real? | what was done | proof |
|---|---|---|---|---|
| 1 | the static back-shell passes through braids, long skirts, a broad 1.92 m woman's arms and hips, the stand-ins' hair | yes | redrawn: a low middle (0.72 m), inner face 0.39-0.47 m behind her middle, lips turned forward only outside the widest hem, towers that lean back and end at 1.62 m | the people suite voxelises the static body as drawn (63 parts, 5 mm voxels) and puts her whole surface against it; @@OLD1@@ |
| 2 | the spine is inside a tall, frightened woman's head; the suite never sent body language | yes | the spine leaves the shell low and arches back to 0.875 m behind her middle at head height; the suite sends fear, anxiety, sadness, shame and boredom at 1.0 in the modes they come with | the head check runs over every mode, feeling and gaze (@@NHEAD@@ cases); @@OLD2@@ |
| 3 | the hand-off list was incomplete | yes | `doc_delta.md` rewritten: 42 text entries with proposed text, in `runs/v1img/repair/handoff_text.py` (finds each one, can apply them) | v1txt has worked from it: kspec, the lines, the mind's words, the panel, the icon and the sigil are done on its branch |
| 4 | doc_delta said a crack "jolts" the bands | yes | "a crack dims its light for a moment" everywhere, and in the code's own comment | devices.js `frame()`: `sm.kick` only scales the glow |

## Three faults the verdict did not name

1. **Her gaze.** Her snapshot carries `look`, and person.js then turns her head up to 1.22 rad to either side, bows it 0.6
   or tips it back 0.5. No check (the builder's, the verifier's, the first repair's) had ever sent it. On the first
   repair's shell a braid or a ponytail swung into the towers' inner edges: 3 of 32 cases touched, up to 67 mm deep in a
   wider sweep. The towers' inner faces are now dished away toward the notch.
2. **The rest of the wardrobe.** Captives keep their clothes and their hats. The hem of a full dress on the broadest build,
   and the brims of a sun hat, sou'wester, straw hat, fedora and boater on a tall woman, cut the shell. I measured 1,981
   figures (builds, heights, every hat, coat, skirt and dress, long hair, feelings, gazes) and drew the shell round
   that map: the nearest is now 14 mm clear beyond a map already widened by 2 cm.
3. **The bands against swinging hair.** Front locks, braids and tails passed up to 11 mm into the tips of the arm clamps, and twin
   braids 7 mm into the hip band's top edge. The clamps now end 64 % of the way across her arm's front, as claws, and
   the hip band sits 0.4 px lower (1.0-2.3 px over her hips joint). 288 figures x 36 gazes: nothing inside, nearest 17 mm.

The harness itself had a hole: samples of hers outside its voxel window were skipped without a word (a wide brim reaches
0.76 m). The window is wider now, and a sample that leaves it at a side, above or behind is counted and fails the check.

## What it looks like now

An upright shell of ribbed amber resin stands behind her: low across the back of her legs, rising beyond each arm into a
pointed tower no higher than her shoulders, each ending in a dark horn swept out and back. Its edges are thin as
blades. Dark chitin ribs drape round its back from the spine, clasp its lips and end in claws on the resin; resin
roots and black tendrils grip the deck. A spine of bone vertebrae on a dark core climbs out of the low middle, arches back
behind her head, sends three pairs of bone ribs down over the towers and ends in a fan of seven spurs. She stands in front
of it, clothed, arms crossed, touched by nothing but four bands of its resin: low round her hips, round her shins, and a
claw hooked over the outside of each upper arm.

## Numbers

* Triangles: near 13,128 (13,416 with every geode grown), far 3,338 (25 % of near). Budget raised from 13,000 to 13,500 inside the
  class's 14,000. Draws: 3 of its own near, 0 far, the body batched. `frame()` 0.0007-0.0014 ms.
* The people suite's cocoon part takes about @@JSTIME@@ s on this machine under load (limit 900 s).

## Mutation proofs

`runs/v1img/repair/mutate.py` runs the people suite's own harness and assertions on changed copies of devices.js (the worktree is never
touched).

@@MUT@@

## Acceptance (final code, through hrun)

@@ACC@@

## Pictures read (`out/v1img/repair/gallery/@@GAL@@`)

@@PICS@@

## Merge check

@@MERGE@@

## Deviations, for the coordinator to confirm

1. **Claws round the upper arms instead of a band across the shoulders.** Her crossed forearms and bowed head are where a
   shoulder band would lie; it would pass through her or cross her chest.
2. **The waist band sits low on the hips** (1.0-2.3 px over the hips joint): higher, it meets her elbows, and a braid swings into it.
3. **The player-facing `describe` is in kspec/cocoon.py**, which is not on this package's list. v1txt has rewritten it.
4. **She does not lean on the shell.** Nothing of it touches her back; only the bands hold her.

## For other packages

* **clip** (the other v1 kinds): test the gaze (`look`, both sides, bowed and tipped back), the wide hats, the hooded cloak and the
  full dress on the broadest build, not only heights and feelings. In tests/test_hollow_people.py `herSamples(..., only)` limits a
  pass to named parts (head and hair for the rounds in which only they move), `off` counts what leaves the window, `node_run(...,
  limit)` gives a long harness its time, and cases must stand within 48 m of the camera or they are drawn as the far model.
* **Nobody's list yet**: the comments in web/js/hollow/poses.js:328 ("sealed upright in resin") and
  sentient/hollow/dev_basic.py:75 ("upright in its shell"), and the design documents' lines in doc_delta.md section 7.
* devices.js still imports `rootFlare`, unused in this branch, so that the import line merges cleanly with the kits' change of it.
