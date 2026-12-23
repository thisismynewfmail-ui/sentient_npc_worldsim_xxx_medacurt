# WP-D6.2 `mimic` - Mimic Glass: the design (first builder, main machine, Dec 23 09:47 UTC)

Status: a design from READING only. Nothing here has been built, run or rendered. "Read" = I saw it in the code at factory-next f43b66c; "idea" = mine, unproven.

## 1. The machine as ONE organism (idea; coordinates in the model's own frame, she faces -z, metres)
Name for myself: **the orbit** - a standing eye socket of bone that grew round a pane of dark glass, and looks at whoever sits before it.
* **What the world already puts there (read, deck1.py 134-137):** the anchor cell x/z -0.5..0.5; a REAL column of `hollow_glass` blocks x +-0.5, y 0..3, z -0.5..-1.5 (alpha about 0.59, thin chitin frame); the Mask's seat cell, centre
  z -2.0 (`dev["mask_seat"]`, world cell); the stand cell behind her chair, z +1; the next booth 2 m to each side (stay within about 1 m half width); a slab 5 blocks up. So the model must DRESS a square block column into an oval socket.
* **Root and spine:** a `rootFlare` under her chair; a low vertebral keel runs from it along the floor to the foot of the socket, splits into two cheek arches (`ribArch` / `sweep`) that climb on both sides of the glass and meet in a crest
  at y about 2.7 with an overhanging brow that leans over her. `boneKnot` where the arches leave the keel, `tendonWrap` where the brow carries the veil, `webbing` between the cheek arches and the block's square edges (hides the frame).
* **The glass:** the block's near face is z -0.5. CLIENT puts the pane at z -0.9, which is INSIDE the block. Answer: a thin oval pane at z about -0.47 with uAlpha 0.25-0.35, so the Mask behind both panes stays visible; bone lids round it.
* **The veil:** 40 filaments hanging from the brow's comb, a curved sheet 0.3 x 0.4 m, 0.11 m in front of her face, following her head joint (`D._model`, `point('head', [0, 3.6, -6.2])`, scale m.s / 0.053). NEVER nearer than 0.08 m to
  her face: clamp in frame() and assert it in the pose's / kind's own check over all 32 modes with struggle 1. It never touches face, eyes or mouth. Lifted = drawn up into the comb (it combs upward over 1 s).
* **The reel drum:** CLIENT has it at z -1.6 with a crank at [0.5, 1.0, -1.6]. **Reach problem (read, chores.js + index.js serviceTarget):** a unit works from the stand cell at z +1, so that crank is 2.6 m away and would only be "watched".
  Answer (idea): the recorded band runs from the brow over the crest and down a tendon to a drum on the chair's REAR right side (about [0.45, 1.05, 0.4], outside the space she occupies), crank beside it. The Wright's hand then really
  takes the reel. A deviation from CLIENT 6.9 to write into the report; the box stays x -1..1.
* **Silhouette at 30 m:** a tall oval ring with an overhanging brow, one seated figure before it and one behind: two people and an eye.
* **What each living part shows (one part, one truth):**

| part | state | motion |
|---|---|---|
| veil filaments | recording (a Mask there, not covered, not lifted) | glow 0.25 + 0.25 pulse at 0.8 Hz, lean toward her expression; still and dark otherwise |
| band over the crest | `rec` | beads of light travel from veil to drum, denser as the reel fills |
| drum | `rec` | turns 0.4 x rec rad/s; its spiral band grows round it; `spoil` = the spiral breaks into scattered dashes |
| drum's ring | the timing clue | `timingGlow(rt, t0)` from panel_math.js: dimmest exactly at the judged moment |
| bone lids | `cov` | close over the oval in 1 s, like an eye that is shut for her |
| seam lights | `dim` | x (1 - 0.7 dim) |
| second seat | `mask` | the cushion of the far stool sinks and its seam warms when a Mask is there; nobody there: cold |
| cuffs on the rests | held / free | closed / open |
| whole socket | pw low, jam, broken | the brow sags 2 cm, veil half drawn, drum still |
* Two warm points only: the booth lamp above the Mask, the drum's ring. All else matte bone, dark lacquer, green-black glass.

## 2. The procedure: a chain of causes
A lure is planned -> need `mimic` (0.5 a Mask going out, cantor.levels_of) -> the Cantor sends a RESTED woman -> a Mask of the hive comes and sits behind the glass (its own candidate `seat`) -> `st.mask` 1 -> the veil wakes, `rec` climbs
over the session (2 gh) -> study.mimic +0.06 a gh x (1 - 0.6 blank) -> at the end the reel drops into the tray, that Mask has rehearsed, she goes to a niche (exit "recorded"). Decided details:
1. **No Mask at the glass, or covered, or veil lifted: nothing is recorded.** Her session clock runs on all the same (binding rule: a paused session never lengthens her stay).
2. **Her will is real:** `blank` slows the gain (x 1 - 0.6 blank); `spoil` over about 0.5 for long enough sets `st.spoil`: the reel is no use and that Mask's face slips: tell +0.1.
3. **"That Mask's tell +0.1" (read):** a Mask's tell today IS 1 - integrity: `n.d["hollow"]["mask"]["integrity"]` in the world, `sm["mask_i"]` out of it. So subtract 0.1 there (never under 0). hooks.percept, hooks.appearance,
   alien_actions.willingness and town_watch._saw_mask already read it, and under 0.5 the hive must grow a new face at the Skin Vat: her stubbornness costs the hive a face. Nothing has to be added elsewhere for this half.
4. Looting the reel also raises that Mask's tell by 0.1 (integration 3.6) and gives `mimic_reel` naming the Mask.
5. `dev["proc"]["reh"] = {mask nid: {"t": last, "q": share 0..1, "bad": bool, "of": her first name, "town": town}}`, at most 6, feeds the panel's `masks` list and the reel's name.
6. Body (row `med`): almost nothing - sitting upright: energy -0.02 a gh, strain +0.01 a gh (idea; tune against U2). One closed-form rule for tick and bg.

## 3. Verbs: effect and clue
| verb | what happens | how one finds out |
|---|---|---|
| cover (care) | the lids close; recording pauses; her fear falls; she may thank you | the lids; `reel` gauge stops; her line `covered` |
| wipe (sabotage) | the reel is blank; `stale:reel` (tray 0, study.mimic -0.06) | drum's spiral gone; later a Mask that rehearsed with it is no better |
| veil (release) | the veil combs up, recording stops | veil in the brow |
| free (release) | the cuffs open | "Lift the veil first." until then |
| catch (loot) | the timing lock on the drum's ring; right: the reel | the ring is dimmest at the right moment; wrong: it snaps back, noise 0.1 |
| booth (dial, down only) | the light on the Mask's side sinks: it sees her worse, she sees it less | seams dim; the toll falls |
Who undoes it: a hive hand (`restart`, the Mask as it sits down, a Wright's service) uncovers and lowers the veil again; never the player. A hive hand re-keys the drum when a NEW reel starts (else a second reel can never be caught, trap 6).

## 4. Her mind: modes, three voices each (a named adult; drafts are in draft/sentient/hollow/klines/mimic.py)
| mode (hold.m) | drive | brave | frightened | dry |
|---|---|---|---|---|
| `answer` (speak) - she talks with it because silence is worse | lonely, curious | "Ask me who taught you to smile. She did it badly." | "It has my neighbour's voice. Do not answer it. Do not." | "You blink like a man counting coins." |
| `blank` (resist) - she gives it nothing | will | "Look all you like. The house is shut." | "Nothing. Give it nothing. Think of flour. Think of white flour." | "This is my face for the tax man. Learn that one." |
| `spoil` (defiant) - she teaches it WRONG faces | resist, wit | "We always frown when we are glad, in {town}. Remember that." | "If it goes to {town} smiling wrong, they will know. They must know." | "Grief is done with the eyebrows. Higher. Higher." |
| `watch` (watch) - she studies the Mask | curious, planning | "He sits before the bell. He is gone before the second." | "It moves half a breath after me. Now less." | "Your left eye is late." |
| `endure` (endure) | tired | "Two hours. I have sat through longer sermons." | "It ends. It ended last time." | "If I sleep, does it learn to snore?" |
* **Do not call the mode `talk`** (trap, notes.md): use `answer`.
* Scores (idea): answer = 0.35 + 0.25 kind + 0.2 lonely(shy inverse) - 0.3 Ag; blank = 0.6 resist + 0.3 disciplined; spoil = 0.6 resist + 0.4 will + 0.2 intellectual (ECONOMY 7.2, only after she has been `blank` or `watch` once or has
  sat here before: she must first UNDERSTAND what it wants); watch = 0.3 curious + 0.3 calm; endure = the endure drive + tired. blank and spoil are class "resisting".
* Feelings: disgust 0.1 at the reel ("they wear what I gave them"); a grim small joy after a spoiled reel; fear falls when covered; shame is never used against her.
* Boundary: talked with, never shown pictures of fear or grief; at most 2 game hours; the veil never touches her.

## 5. Scenes players should find
1. In town a Mask greets you and smiles half a beat late, because a woman in the atelier taught it wrong on purpose. Free her and she can tell you which face it wears.
2. The reel you stole names the Mask: show it to the watch.
3. Cover the glass in one booth and the Mask gets up after a while: nothing to learn; it goes out half taught.
4. Two booths side by side: her neighbour hears her teaching wrong faces and begins too (ears adapted, social range 6: check with ambient/social).

## 6. Open questions and my answers
a. *Entry "a Mask at the glass, her town a target"*: the allocator's gate is per KIND, before any device is chosen (alloc.py:1688 `ev.mask(kd.entry)`; 1920 and 2428 `kd.entry_fn(ctx)`), so a `dev.st.mask` clause reads its default and would never
   pass; it would also be a chicken-and-egg with the Mask's `seat`. Answer: entry = rested only; the need vector already asks for her only when a lure is planned; the Mask comes because she sits there. A deviation to write down.
b. *How a Mask at the glass is recognised*: WP-23's interface.md does not mention `seat`. Answer: my kind looks itself for an active unit of caste mask within 0.9 m of `dev["mask_seat"]`; out of the world a Mask at home (no mission) with
   `mask_i >= 0.5`. Asked for in needs.md.
c. *Veil lifted has no `st` key* (row st: rec cov dim spoil mask clue). Answer: `st.on` False together with somebody held = lifted and still. Check that against the framework's meaning of `on` (the hive's switch) before relying on it.
d. *harsh*: {"on": "up", "cov": "down", "dim": "down"}: a care verb raises cov and dim. To prove by running panel._act_kept.
e. *eats {"lexicon": 0.0}* is read, never used up: check that ECO.rate does not throttle on it.
f. *Height*: the crest may go to about 2.7 m (the layout's column is 3 high) although CLIENT's box says y 0..2: note it as a deviation.
