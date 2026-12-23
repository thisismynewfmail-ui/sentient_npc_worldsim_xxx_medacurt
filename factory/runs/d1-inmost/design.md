# The Inmost Heart (`inmost`) - design

**One organism.** The Vital Column's root and crown grow into one anatomical heart, axis-centred: four great vessels leave the
top (two arch into the column wall, two go straight up) and one root goes down; six chitin bands bind it like barrel hoops grown
from its own keel; fourteen green coronary arteries branch from two trunks over the wall. Ventricle mass below the landing's rail,
a waist (the coronary sulcus) at rail height, two atria above: a silhouette nothing else in the hive has.

**The chamber.** The landing's side is open: a window with a grown bone rim, never closed by anything that touches her. Inside:
trabecular ribs, a valve ring of three leaflets above, chordae drawn as taut cables from two bone pillars to the leaflets, and at
the root a rigid ribbed bone couch. She reclines on it, clothed, forearms on the rests, a pulse-cuff at each wrist that only reads.
From the cuffs two nerve cables run into the wall: her pulse is the machine's clock.

**Cause and effect.** her fear -> her heart rate -> the beat (visible, audible on every deck) -> flow -> heat on every deck; the
alarm she hears -> her choice to hold the calm -> temper stays low -> a slow hive. The hive's lack of calm lowers her flow; the
player's phrase lowers her fear; bleeding the main froths the vessels and drops the flow for two hours; lifting her out stops the
beat: units freeze, the arteries fade, the comfort lamps take over until a rested woman passes the whole gate.

**A stop is not free to undo.** After a stop the next woman's beat is not taken up at once: a Wright braces the window's rim
(`restart`), or the muscle finds it alone after half a game hour. Until then it idles.

**Server state.** st: bpm fl tp ho stop bleed. proc: her (fear rest hold hr as last read), flow, temper (the two lines in closed
form), who, unkept_h, halt, halt_t, cock_t, bled_until, tap_t, handover_t (the Cantor's).

**Formulas** (tick, bg and work share them). flow -> 0.4 + 0.6 x calm x (1 - fear) x rested, tau 30 s; temper -> 0.2 + 0.4 x
(fear + alarm) x (1 - 0.7 hold), tau 120 s; empty: 0.25 for 60 s after a handover, else 0.1.

**Model numbers.** Origin on the column's axis [-0.5, 0, 0.5]; y 0 = the hub (landing floor y +2, eye +3.6). Radius <= 2.3 at
y 2..4 (rails; a small hive's core is 3.1), 2.9 below, 2.6 above. Couch at y about 1, near the window (z +), facing the landing.
