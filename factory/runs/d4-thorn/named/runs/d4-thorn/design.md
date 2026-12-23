# Fever Thorn (thorn): the design as built (WP-D4.3)

## The visit (proc.s[0]; one woman, one appointment)
Which visit it is is decided once, from her med, the moment she is in (in the world or out of it: put_record has no on_enter):
- press: a course begun, dose.press unset, |now - peak| <= 13 gh, no draw for 24 gh, plasma < 0.2  -> 3 gh
- dose:  n < 3, 72 gh since the last, not barred, plasma < 0.2, charge in the thorns                -> 6 gh
- rest:  neither                                                                                    -> 1 gh, nothing is done to her
Dose: 20 s seated (the player's window: skip, bind, drain) + up to 20 s for a flinching arm, the boughs lower 10 s, the glass taps.
It misses with p 0.5 x flinch (antigen lost, she stays undosed), 2 % react (stopped at once, barred for good).
## The fever (piecewise linear, stepped from break to break: one long step = many short ones, U8)
climb 0.55 C/gh while the dose drives it (3 gh); over 38.0 the leaves fan (-0.2 C/gh x the deck's power); at 38.3 the gall of ease
opens by itself (after 0.2 gh, -1 C at 0.5 C/gh); by itself it falls 0.3 C/gh. Peak about 38.4, over by 5.6 gh, never past 38.5.
The player's fan (-0.5 C) and gall (-1 C) only add to what is to be taken off. A stopped, jammed, bound or dark Thorn does no more to
her but the leaves and galls of a living tree still cool her as far as power allows: no act and no failure makes a fever worse.
give_back ends it on every way out.
## The press (3 gh)
line in at 10 s; 0.04 plasma deficit/gh x flow x rate; 60 ml of it stand in the bole and go back into her (ret, or give_back);
serum on the fronds 3 x titre over the session. The fronds hold it (fr, grey to gold) until a Wright elutes them into the rack
(tray, vi), a Drone carries the vials. flood: the fronds run into the drain.
## Whole-hive
med.titre is a pure function of the dose times: the Thorn's roots keep it for every primed woman of the hive once a game hour (index
only, no record I/O), so the Cantor, the ledger and her mind read the true titre on any shelf; when it is gone the course may begin anew.
towndust: the refill chore draws 1 for 4 charges; the settle draws none (pend 0). Warm Gallery heat 0.05 while a fever burns (eco_units).
## Mind
fever is the heart: a waking dream of a hot place she knows; flinch is her struggle at the glass: it buys time and sometimes a miss.
## Look
one twisted trunk, everything grows from it; the claw-boughs over her; the leaves are the fever's gauge, the fronds the press's, the
root veins her warmth on the floor.
