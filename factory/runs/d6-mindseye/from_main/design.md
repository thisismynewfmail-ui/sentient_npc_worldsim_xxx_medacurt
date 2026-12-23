# Mind's-Eye Lathe (`mindseye`) - the design (WP-D6.4)

## 1. The machine as one organism

A spinal animal that has curled itself round a chair. One vertebral column carries everything:

* **The skull end** stands at the woman's feet: two rows of bone ribs, five a side, close like claws on the edges of a tall
  pane of pale clouded resin (1.4 x 2.2 m, tilted back 8 degrees). Behind the pane the ribs run into a ridged keel.
* **The spine** leaves the slab's foot, runs along the floor under the seat (low vertebrae, half sunk between roots) and
  rises behind her as the chair's tall back; over her head it curls forward and splits into two thin bone **stalks**.
* **The stalks** come down on both sides of her head and end in two fans of glass whiskers that rest at her temples.
* **The nerve** is bound along the whole spine: a bundle of three filaments. A pulse of light runs in it from her temples,
  over the arch, down the back, along the floor and up into the slab; where it arrives, the drawing grows.
* **The shelf** is a shoulder blade: a flat fan of bone on her right, growing from the spine's flank, with four small bone
  fingers; stolen tools lie across them.
* **The tray**: a slot in the slab's foot from which a finished slate stands out like a tongue of glass until it is taken.

Silhouette at 30 m: a letter C lying on its side - the tall pale pane with its claws on the left, the arching spine with two
feelers on the right, a reclined figure in the gap. No other device has a pane this tall and pale; nothing else in the hall
is that light. Reads in any hue of hall light because it is pale against black chitin, not because of its colour.

| part | what it shows (true state only) |
|---|---|
| the drawing | `st.des`: how much of the plan exists; the last stretch of line is hotter - it is being drawn now |
| what is drawn | `st.kind`: the front view of the very machine the hive is worst at, taken from that machine's own model |
| the fragments | dim, deeper in the resin: what the hive already knows of it (always there while the slab lives) |
| the pulses in the nerve | the pace of the work: closer together when the hive's rhythm and her mind run fast; none when it stands |
| the whiskers | down at her temples while it reads her; lifted and dark while she rests, when a hand lifted them, when empty |
| the resin | bright while it works, a dull 0.15 at rest, out when the deck is dark; blurred and running after a smear |
| the tool nearest the slab | worn away from its working end with `st.des`: the plan is taken out of it; at 1 it is gone |
| the slate in the tray | `tray.designs` is in the panel; in the model the drawing is lifted off the slab when `des` falls from ~1 to ~0 |
| generic | broken: ribs open, resin dark; growing: wrapped; fault: the pulses stutter |

## 2. The procedure as a chain of causes

1. The Cantor names its bottleneck (`growth`): that kind is put on the slab (`st.kind`), and stays there until this plan is
   finished or the hive no longer has a use for it.
2. A Keeper seats a rested, quick woman (fit: `grade.mind` x (1 + 0.3 craft)). Cuffs, whiskers down.
3. Her mind completes the broken picture. Each working hour gives 0.15 x (0.5 + mind) x (1 + 0.3 craft) of a design, times
   the device's rate (power, the hive's rhythm, faults). `ECO.study designs_p` keeps it; `st.des` shows it.
4. It costs her: a headache of about 0.1 an hour (never past 0.35), tiredness. A tool on the shelf is something for the eye
   to hold on to: with one there the ache grows a third slower. At 3 hours, at energy 0.25 or at the ache's end it stops.
5. At 1.0 the plan is cut free as a **Design Slate**: the tool it was taken from is dust, the slate goes to the tray, the
   belt or a Drone's hands take it to the bank (`S.designs`).
6. A Wright takes a banked design to the machine it is for (`apply`): output x 1.1, or it is the plan a new machine grows by.
7. What she drew false goes with it: `flaw` (her will) taints the share of the plan she drew in that mind. A tainted plan is
   put on `eco.growth.flaws`; growth gives it to the next machine built from a design, which **faults** 2-5 days later (a
   machine fault, never a harm to anyone); `notes.flaw` then halves her fit for the Lathe.

Nothing here is a timer: no rhythm -> slower pulses -> slower lines; dark deck -> no light, no line, no ache; an empty shelf
-> nothing to hold on to -> a worse head; a sabotaged Orrery -> the Orrery is the bottleneck -> its picture is on the slab.

## 3. The player's hands

| verb | what it does | what is seen |
|---|---|---|
| `rest` (care) | the slab dims for one game hour: no line, no ache. Again: the hour starts anew, never past her session | pane at 0.15, whiskers dark, pulses gone |
| `whiskers` (release 1) | they lift from her temples; the machine cannot read her | the stalks rise, she can turn her head |
| `free` (release 2) | the cuffs open, she is out | cuffs open, she stands beside it |
| `smear` (sabotage) | the unfinished plan is lost (`stale:designs`) | the lines run down the pane and blur, then it clears |
| `slate` (loot) | a finished design out of the bank (`take:design_slate:1`) | - |
| overload | only empty (framework) | - |

Lifted whiskers stay up a game hour if nobody opens the cuffs; then the stalks feel their way back. The session's clock never
stops for either: resting or lifted, she is out at the hour she would have been.

## 4. Her mind (modes, three voices and more)

| mode | hold.m | what drives it | voices |
|---|---|---|---|
| `design` | work | nothing else presses: the picture pulls at her | curious: it is nearly right, that is the worst of it; angry: my own head working for them; afraid: it finishes what I start |
| `flaw` | defiant | 0.6 resist + 0.4 intellectual + 0.2 craft | calm: one peg short, who would count; angry: let it break in their hands; shy: a very small mistake |
| `strain` | sag | head ache, tiredness | afraid / calm / despair |
| `watch` | watch | someone there, an alien at the slab, just woken to it | all |
| `despair` | despair | the framework's | all |

Events: `line` (a tenth of the plan drawn: she sees it appear), `slate` (it is cut free: a memory), `smear` (somebody wiped
it), `tool` (a tool she knows is laid on the shelf: from her own people's hands), `rest` (the slab dims).
Will: `flaw` - pays with a slower line (x (1 - 0.2 flaw)) and taints that share of the plan.

## 5. Scenes that nobody wrote

* Smash the Orrery's output -> the hive names it its bottleneck -> an hour later the woman in the Lathe is looking at the
  Orrery's own picture; the player who did it sees it on the slab.
* A raid takes a cooper's tools -> the router sends the adze to the tools' stock -> a Drone lays it on the shelf -> the
  cooper's daughter in the chair knows it -> her line, her anger, her `flaw` -> a machine faults on the fourth day.
* Rest her every hour -> no ache, no line -> the design never comes -> no upgrade; the Cantor sees a poor session.
* Take the slate -> the Wright's upgrade waits; the player holds the deck's plan for the map.

## 6. Open questions and my answers

* **No tool on the shelf?** ECONOMY 2.1 says x1.0: the pace does not depend on it. The tool eases her head instead.
* **Who draws the tools?** The Drone's `tools` chore takes one from the bank (needs tools 1); the settle draws none
  (`eco_units("tools")` is 0), or it would be counted twice.
* **Sigil or model on the slab?** The plan wants the kind's sigil from the atlas; `bmat.tex` samples a plain 2D texture and the
  atlas is an array, and a 32 px sigil at 2 m is a smear. The front view traced from the kind's own geometry is sharper, true,
  and works for every kind. Fallback when a kind has no model: a drawing of the Lathe's own (spindle and ribs).
* **`stores` 3 on top of the base cap 3?** The stub's row is kept; the bank then holds 6 with a Lathe standing.
* **The clue of a flawed plan:** the log says "A plan finished" instead of "A design: ..." (CONTROLS 4.3.7) and, live, the
  lines drawn while she is in `flaw` do not quite meet.
