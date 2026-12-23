# needs.md - WP-D5.4 ganglion

State: findings of the first builder on the main machine, Dec 23 ~09:50 UTC, at factory-next f43b66c. **All of them were found by READING the code; none has been reproduced by a run yet.** Line numbers are of
f43b66c. Before a fix is made in shared code, turn the finding into a failing check.

## For everyone
1. **Player taps never reach a kind's `do`.** `panel._effect` (panel.py:3907-3912) returns for a verb with `fx="tap"` or `fx="phrase"` before it looks at `vb.do`; it only sets `n.d["ahold"]["tap_ev"]` (or `phrase_ev`).
   A kind that wants anything visible from a tap reads `ah["tap_ev"]` in its own `tick` (the tick runs before the mind) and must not pop it: `captive_mind` pops it at 1678-1681 to make the event.
2. **`ECO.resume` always sets `st["on"] = True`** (economy.py, `resume`), also for a kind whose row has no `on` key. Runner rule U1 wants `st0` to give exactly the row's `st` keys, so such a kind gets an undeclared key after
   its first restart. Either drop the key again in your own `restart`, or see S4 below.
3. **`<line>_zero` effects hold the line, they do not stop the device.** `ECO.sabotage` with `nerve_zero:@deck:h` (economy.py:3713-3721) appends a hold and tags; the machine itself goes on running. A verb that should also
   stop its machine sets that state itself.

## Shared code this kind needs (owner decides; I work round each one visibly)

### S1. economy.py, the nerve loop (2459-2476): the line hears only strain, and nothing at all out of the world
What it does: `vals.append(1 - ah.ns)` for each relay who is not failing. ECONOMY 2.2 says nerve[d] = mean of alertness x (1 - noise).
- Alertness, a damped crown and a shunted junction never reach the line: a relay asleep in her seat gives the same nerve as one awake.
- Out of the world `o["ah"]` is None, so noise reads 0: a relay eight hours into her shift gives 1.0. Walking away from the hive repairs its nerve.
- No kind hook is called here. The calm line in the same function does ask one (`eco_reach`).
Proposed fix: before the `ns` line, ask the kind: `fn = getattr(_kind(dev.get("kind")), "eco_signal", None)`; a number 0..1 is that relay's value, None leaves her out of the mean (shunted). Without the hook, today's rule.
Work-round until then: the kind keeps `ah.ns` true in the world; for a shunt `line_zero:nerve@dev:<h>` leaves this device out of the mean (2468), and `ECO.mend` lifts it.

### S2. holds.py, `_crown_grip`: the crowns do not hold by the nerve
What it does: grip = g0 x reach term x power term. The nerve line is not read. ECONOMY has it x (0.7 + 0.3 nerve) on that deck.
Consequence: grounding a knot, or two screams within 20 s, changes a number on the panel, but no crowned woman's crown slackens. That is the point of this kind.
The only reader today is `economy._grip_f` (662), 0.85 + 0.15 nerve, on what crowned labour makes.
Proposed fix: for a v2 hive, `grip *= 0.7 + 0.3 * hive["eco"]["line"]["nerve"][deck]`, the deck from where she stands. Owner: WP-23. Its worktree at 09:50 (a2c2763 and uncommitted work) has no nerve in holds.py, castes.py or chores.py.

### S3. `cm["scream_heard"]` is written and never read
captive_mind.py:1745 sets it with the comment "holds.py reads it"; nothing under sentient/ does. ECONOMY 7.5: a crowned woman who hears a scream gets +0.3 on her breakthrough chance, once.
Proposed fix, with S2: in the breakthrough roll, if `scream_heard` is newer than the last roll that used it, add 0.3 and mark it used. Owner: WP-23.

### S4. economy.py, `resume`: an undeclared `st["on"]`
See "For everyone" 2. Proposed fix: set `st["on"]` only if the key is there, as the line below it already does for `jam`. To check first: whether any v1 kind relies on the key being added.

### S5. social.py: relays who are both in the world cannot pass anything along the trunk
`_groups` pairs all relays of a hive across decks (767-790), but only the background step uses it. In the world `held_tick` passes a rumour only to women within her kind's range (`_neighbours`, 452), and the knots stand on
different decks.
No change asked: the kind's own `tick` can carry a tap to the other relays with `social`'s functions. Noted because it is easy to believe the channel does it.
