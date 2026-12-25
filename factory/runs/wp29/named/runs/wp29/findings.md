# WP-29 findings: what the balance harness shows of the game (for the economy closer, WP-30, the wave closers, Z1)

Every number: `tools/hollow_economy.py` or a probe on it (out/wp29/whatif4.py, probe/tie3.py), seed 3, 23 kinds live
(factory-next 3076f61c). "WP-30's loop" is fp/wp30 4c869373 with my two files in a throwaway clone.

| # | finding | status |
|---|---|---|
| 1 | nobody out of the world ever passed a gate that reads her body: wheels and looms unstaffed after the founding | FIXED (c838d9c) |
| 2 | a woman set down by the session's bound out of the world stands loose for good | gone on WP-30's loop (`background.catch`) |
| 3 | at most 8 moves under way in a hive far away: urgent moves hours late | gone on WP-30's loop (`land_between`) |
| 4 | strain keeps women from labour until the Somnarium (wave 2) | OPEN, second order (table: + strain gate) |
| 5 | nobody's nerve is graded before the Grading Carousel (wave 3): the live Inmost Heart is empty once its first heart goes (on WP-30's loop from the start) | OPEN: a decision (grade at intake until the Carousel, or a default nerve) |
| 6 | no ship flies before the Spark Gallery (wave 5): a launch takes 0.60 charge, the founding value is 0.50 | OPEN: one number |
| 7 | the Bloom Press's serum: a mission without a dose is given up after a day; once the founding's six are spent hardly anybody is taken again | OPEN: send them undosed while no live kind makes serum |
| 8 | **the Yoke is never worked: every hive is dry within two days** | OPEN, the worst: a decision |
| 9 | **clotsilk and bloom have no live maker: machines wear through, none can be mended, every hive goes dark about day 14-20** | OPEN: a decision, or gone with the wave that makes them |
| 10 | the Murmur's row, exit[1] asks `dev.proc.restless`, which the Cantor cannot see: the rule never fires (its own warning at start) | OPEN, D5.3: ask med.*, notes.*, held_h or hive.* |

## 8. The Yoke
`cantor._plan_pairs` / `alloc.pairs` take two women tied by `PAIR_TIE` 0.5 (or kin). Ties grow 0.02 a game hour together (35 h to 0.5) and women
come one by one off the roads: over three days the closest tie of any two who might work it is 0 to 0.34. With a live maker the line no longer stands
on its founding value, so water falls: 3 days on WP-30's loop, water at its mark 4-25 % of the hours, drinking short 31-51 h, care debt 30-50 gh.
The same six hives with any two rested women allowed (tie 0) and the cisterns founded at 0.6 of what they hold: water met in all six.
Two smaller ones beside it: the founding gives 30 units whatever the beams (0.3 of a three-beam hive's cisterns, economy.WATER_U0), and v1's prefill
sits single women at a beam, which blocks it until they leave (WP-30's prefill does not).
Suggestion: tied pairs first, then - while water is under its target - the two best strangers; the row's bond term already makes them lift less.
The rosters (`_roster_pairs`, from the Somnarium on) go through the same `pairs()` and will stand empty the same way.

## 4, 7, 8, 9 together: 30 days on WP-30's loop, one change added at a time
| hive | change | deck-hours dark (1/2/3) | mean bank | water at mark | oldest debt gh | women | mend gh |
|---|---|---|---|---|---|---|---|
| small labor | as it is | 222/220/215 | .42 .51 .61 | .38 | 678 | 21>22 | 459 |
| | strangers at the Yoke | 211/205/205 | .48 .55 .62 | .86 | 469 | 21>23 | 451 |
| | + parts nobody makes are not asked for | 4/0/0 | .52 .79 .93 | .56 | 469 | 21>23 | 0 |
| | + strain gate .25 -> .40 | 2/0/0 | .80 .87 .95 | .55 | 498 | 21>22 | 0 |
| | + undosed while nobody makes serum | 0/0/0 | .88 .95 .97 | .95 | 0 | 21>30 | 0 |
| large labor | as it is | 261/260/253 | .43 .45 .54 | .24 | 696 | 44>45 | 453 |
| | strangers at the Yoke | 237/230/231 | .49 .52 .57 | .99 | 0 | 44>47 | 462 |
| | + parts nobody makes are not asked for | 8/0/0 | .63 .65 .79 | .86 | 259 | 44>47 | 0 |
| | + strain gate .25 -> .40 | 5/3/0 | .75 .78 .80 | .77 | 336 | 44>45 | 0 |
| | + undosed while nobody makes serum | 2/1/0 | .72 .80 .79 | .65 | 318 | 44>51 | 0 |

In the large hive the first dark hours come on day 5, before the parts run out: the wheels stand empty because strain refuses 22 of 22 (finding 4);
from about day 14 every machine worn through stays so (finding 9: "berth:22 faulted, unmended since 267 gh for want of 1 clotsilk; made by nobody").

So: 9 is what puts the decks out, 8 what dries the hive, 7 what keeps a small one from growing. The large hive stays short of labour with all four
changed (dynamo and Yoke empty 570-650 of 720 gh): one seed, no cause claimed; the Somnarium wave is the next thing to read there.
