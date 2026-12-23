# Mirror Hands (Thaesk-Venn, "the kept hands"): design, first builder. Decisions here are mine unless a section is named; nothing has been drawn or run.

## 1. The machine as one organism: an instrument strung with a woman's craft
Silhouette at 30 m: a low rooted bench, two long parallel tubes of glass reaching forward from it, and behind their far end a tall leaning stalk carrying a coiled shell (a cochlea on its side): a harp's outline, nothing else on deck 3 has it.
One spine runs through everything: it comes out of the floor behind her bench as a root flare, is the bench's keel (a sacral saddle, `seatGeo('stool')` on top), dives under her feet as a ribbed foot rail, rises in front as the bridge, and ends in the stalk of the reel.

- **Root and bench**: rootFlare at the floor, vertebral keel, bone saddle at 0.48. No back, no arm rests (skirts). Foot rail 0.22-0.29 m under the seat, z -0.30..-0.45.
- **The cradle**: two rib arches off the keel at y ~1.0 hold the sleeves from OUTSIDE and below; tendonWrap where rib meets glass; webbing (membF/B) between the ribs. Never a grip on her.
- **The sleeves**: two glass tubes (r 0.1, 0.7 long, x +-0.17, z -0.25..-0.95), wide mouths with a cartilage lip well clear of her sleeve. Inside, 2 x 24 filaments standing like the hairs of an inner ear, bending and lighting where her forearm is (glow `uSoft`; pulse 0.4 + 1.2 x activity).
- **The strings**: from each sleeve's far end a fan of tendons crosses a bone bridge to the reel: they tighten with her motion.
- **The reel**: the cochlea on its vertebral stalk. Its wound layer (GROW) IS `rec`: bare -> full in one game hour of faithful pattern. `scr`: the last turn goes grey and hangs loose. A full reel drops its spool into a bone cup (tray 1): the loot is the thing you see there.
- **The kept hands**: beyond the bridge, facing her, two bone-reed hands of the machine's own, jointed (SKIN, one draw), copying her with 0.35 s of lag. When she spoils the pattern they copy the error: that is the clue. They are an instrument's hands (reeds, tendons, cartilage), never flesh, never a body's.
- **Wear and asymmetry**: one rib splinted with sinew, the left sleeve's lip re-grown thicker, old filament stubs, grime at the root.

What each state looks like: working (filaments follow her, reel turns) / resting (sleeves drawn 0.3 m forward along z in 1 s, her forearms on the bench's edge, kept hands fold) / empty (filaments lie flat, slow 0.1 Hz breath in the reel, hands folded: asleep, not broken) / power failing (dim, reel slows) / fault (one reed finger stuck, amber ember) / scrambled (grey loose turn) / broken (slack dark filaments).

## 2. The procedure as a chain of causes
her trade and her will -> how true the motion is (fidelity = 1 - 0.8 x spoil) -> what the filaments keep -> `rec` winds -> `hands[skill]` +0.25 a game hour x fidelity x ECO.rate -> looms x (1 + 0.3 crafting), arbour and cradle (medicine), palate (cooking) -> parts, crowns, the hive's reach -> more women.
And back: hours -> strain +0.03 a game hour -> her hands and forearms ache (0.05 + 0.3 strain) -> she tires -> at strain 0.4 or 3 game hours the sleeves draw back by themselves and she goes to the shelf wards.
- Learning is continuous in `work()` (closed form out of the world); the `install` chore does not gate it (U-E and the plan's own check want +0.25 a game hour).
- `rec` full = one spool in the tray with a label (whose hands, which trade, how true); cap 1; more is spilled, not back-pressured.
- `install` (Wright) strings the looms with the newest spool: proc["looms"] = {loom: [nid, sk, flaw, t]} -> the list "Used by". A flawed pattern wears those looms (0.02 x flaw a game hour); a true one installed later replaces it.
- `collect` (Drone / Wright) empties the cup. A spool scrambled or stolen before `install` is never installed.

## 3. Verbs: effect and clue
| verb | class | effect | clue |
|---|---|---|---|
| rest | care | a game hour without strain; end_t unchanged | sleeves slide forward, hands fold, hum falls |
| warm | care | strain rate x 0.6 for 2 game hours | the cartilage lips blush, filaments soften |
| scramble | sabotage | the last game hour's pattern lost, stale:hands, found +0.05 | grey loose turn on the reel |
| sleeves | release | her forearms are free | sleeves back, ribs open |
| free | release | she is out, +0.35 | empty bench, filaments flatten |
| spool | loot | hand_spool x 1 | the cup is empty; no install follows |
| ov_open, ov_push | sabotage | the generic overload, needs it empty | generic |

## 4. Her mind (each a different person; three voices)
perform (gaze down): "My hands know this without me. That's what frightens me." / proud: "Slower at the turn. Even a machine should learn it properly." / joking: "Twenty years of apprentices and the best listener I ever had has no ears."
spoil (defiant; will flag `spoil`): "A dropped stitch every ninth. Let them find it." / stubborn: "You want my hands? Have the wrong ones." / frightened: "Not too much. Only a little wrong. It mustn't notice."
tire (slump): "They've gone to wood, my fingers." / "One more row and then... one more row." / bargaining: "An hour. Give me an hour and I'll do you the good knot."
watch (gaze straight ahead, through the dark glass): "That one by the pillar. She's lifting her wrist the way I do." / kind: "Loosen your shoulder, love. It's easier. I should know." / planning: "The grey ones come for the reel when it's full. Not before."
despair: "What's left, when it has the last of it?" / numb: "It doesn't need me for this. It only needs me until it doesn't." / "My mother taught me that turn."
Event `taken` (her trade's pattern is full): "They took the craft out of my hands." She still has it: the text must never say she lost the skill.

## 5. Emergent scenes to find
- A weaver spoils; two days later a loom faults; the wright opens it, finds the pattern, installs a baker's... which does nothing for looms.
- The player scrambles the reel just before the wright comes: nothing is installed, the looms stay slow, her stay is not longer.
- The woman at the third loom moves like the woman on the bench: the bench woman sees it through the glass and coaches her.
- Resting her at the right moment keeps her under 0.4: she leaves with quiet hands instead of aching ones.

## 6. Open questions, with my answers
- Entry "trade not yet taken": exit rule on a proc flag + needs.md 4. - Which side the reel stands on: the stand's side (notes, conflict 8). - posture and warmth: the stub wins (conflicts 2, 3). - May this kind write another device's `wear`? Ask first (needs.md 6); the fallback is a flaw the looms' own code reads.
- Does a found flaw count against her? cantor.note(..., "flaw") exists, but its answer is the Lathe's: leave it out until the Cantor's owner says so.
