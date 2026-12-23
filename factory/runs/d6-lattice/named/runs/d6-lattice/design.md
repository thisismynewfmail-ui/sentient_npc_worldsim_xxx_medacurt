# Reckoning Lattice (`lattice`) - design

## The machine as one organism
One root under the floor of the Cognition Vault: a **hub knuckle** (a low boneKnot dais with flat rings of script round it) from which six
ribs run out along the floor like the metacarpals of a hand. Each rib rises behind a woman, *is* the back of her throne (a spine with
paired ribs), and goes on over her head as three phalanges with swollen knuckles to a claw tip that reaches for the middle: seen from the door
at 30 m, a great skeletal hand closing upward round a turning ball of light. Webbing between neighbouring metacarpals, tendon along every finger.
In the closing fingers hangs the **sphere**: three crossed bands of script and an inner core of bone, nothing holding it. From each
fingertip's base a thread goes down to a **net** of twelve frost-fine filaments that rests on the hair of the woman under it - only on hair.
- sphere's turn = the sum's progress; its light = consensus; six threads, lit where a mind is counting (bits), dark where lifted; a false
  count shows as beads that stutter (one thread runs out of step); a sum agreed = one slow swell of light over the floor rings.
- hooded: sphere dim and still. Power failing: everything sinks together. Housing open: the bone hatch in the hub stands up and three
  small glyph rings show the pattern (the lock's clue is on the hub itself, readable by standing there).

## The procedure: causes, chained
1. A woman counts: her mind gives the ring one mind-hour an hour. 4 mind-hours = one sum. (Six: 40 minutes; one alone: her whole session.)
2. It costs her: energy -0.06 a game hour, head pain +0.08 a game hour (bounded 0.4, eases by itself in hours). At head pain 0.4 or energy
   0.15 the filaments lift: she is out of the ring, her session over. 4 game hours at most.
3. What she does with it:
   - **counts**: reckon +0.05 a mind-hour (the hive's raids and lures go better: cantor._odds_v2);
   - **dissents** (stubborn): argues every figure. The ring's consensus falls for all to see, her share is x (1 - 0.8 dissent), and it costs
     *her* head: pain x (1 + 0.6 dissent). One dissenter drags the ring; it is loud and it is not punished by anything but the ache;
   - **colludes** (quiet): gives the same wrong figure as her neighbour. The consensus stays high: the hive sees nothing. Her knowledge
     share is x (1 - 0.6 collude). When the ring's collusion over a sum adds up to 1.5 minds, that sum is false.
4. At a false sum the hive cross-checks (cantor.cross_check, p 0.15 x colluders / 6). Found: the sum is thrown away, the women noted (barred
   three days). Not found: the next mission flies on it and comes home empty. The whole chain is one an attentive player can read:
   whispering heads -> stuttering beads -> a sum -> a unit that comes back with nothing -> `reckon` stale.
5. The sums are about real places: the towns the hive knows (the Memory Loom, Seekers). When it says a woman's own town, she knows. That is
   what turns a frightened woman into a liar for the good: hearing `{town}` raises her collusion for two game hours.
6. Pause: every mind rests a game hour, pain eases, nobody stays longer for it. Hood: the ring stops until a Wright comes.

## Verbs, effects, clues
care: pause; lift; easeseat (her session ends now); soothe (gel, head pain -0.08); speak / tap; dials `bright` (her net), `turn` (the sphere).
sabotage: housing -> rings (lock, 3 glyphs) -> closeh = `false_sum`; hood = `stop`; whisper (a wrong number passed round: raises the ring's
collusion for a game hour - only women who want to use it do). loot: a lumen cell. release: lift -> free; override lifts every net.
clue of the lock: `st.clue`, shown on the hub's three rings; clue of collusion: `st.fal` bit 1.

## Her mind (seven modes; three voices each in klines)
reckon [work], collude [defiant], dissent [resist], strain [sag], drift [drift], panic, despair. Events: sum, home, false, check, ache, spent, quiet, phrase, tap.
Voices: a miller's book-keeper who knows false weights; a grandmother who counts stitches; a schoolmistress; a card player; a shepherd.

## Emergent scenes to find
- One stubborn woman holds the consensus down until her head sends her out; the next to sit there finds the ring already whispering.
- The sphere says "Eastford"; two women from Eastford stop arguing and start agreeing. The next raid finds an empty road.
- The player passes a number round: brave women take it up, frightened ones do not; with two takers the sum turns.
- The Wright who comes to unhood the sphere lets the netless women be netted again: lifting nets is a respite, not an escape.

## Open questions, answered
- Ring radius: seats at 3.1 m, not 2.6 (the layout's cells are drawn at 3.1: every seat inside its own cell, and the centre walkable).
  `body_at` is mine: the true hexagon round the vault's centre, facing it, so tile.g.sc and the model agree.
- Two consensus measures: `cons` falls with dissent only, never with collusion (the deceit is not on the hive's gauge; it is in the beads).
- Six `seatGeo('throne')` are 87k triangles: the throne is my own, grown with the finger; the pad is seatGeo's at low q.
- Out of the world: `work()` is the only place where the process runs, for all six, in closed segments; tick/catch_up hand each her share.
