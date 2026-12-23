# Endless Stair (`stepmill`): design

One drum of paddle-steps, six segments on one axle, six ribbed stalls. Each crowned climber turns her own segment; all six drive one line shaft.

One rule: `climb = running x drum dial x (1 - 0.6 resist)`, 0 in a stopped stall. Everything reads it:
- torque and waste heat: `eco_units` = sum(tone_f x grip_f x climb); torque 0.15 a climber.
- her body: strain +0.07, energy -0.06 a game hour x climb (closed form; tick, bg and exposure call the same `ahead`), feet ache 0.1 + 0.4 strain.
- the drum: `st.w` eases to 0.9 x the mean climb of the women climbing (tau 3 s; jammed 0.7 s).
Her stall stops: by a hand (`stopstall`), at energy 0.08 (slump; driven on at 0.35). A jam stops all of it. The hive's `restart` starts stopped stalls again
no sooner than half a game hour after the hand, and only under a woman who still wears her crown.

Trap rule (audit F6): `jam` stays offered with women aboard, because every way out is proven on the jammed drum: a jammed stall counts as still, so
crown > free works at once; end_t never moves (tests/kinds/stepmill.py, I-TRAP).
Crown: `crown` -> holds.crown_off(why released) hands the inert crown over; every other way out takes it by the framework (CROWN_OFF_WITH).
Mind: climb, count, resist, whisper, stumble, slump, despair; events pulse, stumble, collapse, stilled, moved, instep; will `resist` (bg 0.15).
Panel: her stall (gauges, her step wave, feet, strain curve), the drum (ring of stalls, torque map, shaft trace, cam pins), sabotage chain cover > slip,
pawl timing, stall bolts, cams. Client: drum half sunk in its pit, seven grown rib partitions off one spine, vertebral line shaft, gear box with a wedge.

Built, where it differs: seats [1, .0625, -6+i, PI/2], origin [1, .0625, -3.5] (the layout's frame, not CLIENT 6.24's). The drum: radius 1.74 m, 68 steps 0.161 m apart, each 0.14 m higher; her feet are set on those very steps (`hx.ph`), at 0.25 m/s.
Switched off or without power it rests and goes dark. A woman seated out of the world starts at energy 1.0, the Cantor's own assumption.
The load gauge is (0.3 + 0.7 worn) x (1 - 0.15 rail), worn = strain / 0.55. One rail lock for all six (one rail). The jam's sparks start at the nip of the wheels at every facing.
