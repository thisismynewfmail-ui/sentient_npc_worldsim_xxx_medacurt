# Root Bloom (`bloom`)

A trough-bed of bone ribs under five hanging flasks of living glass, in the Root Hall (a small hive: the warm gallery) on deck 2. It is where a hive
gets **bloom**, the white coral it grows new machines from: three bloom, plates, silk and a core make one growth. Without a Bloom a hive can hold only two.

Files: `sentient/hollow/kspec/bloom.py` (the row), `sentient/hollow/dev_bloom.py` (procedure, chores, panel), `sentient/hollow/klines/bloom.py` (words),
`web/js/hollow/kind_bloom.js`, `web/js/hollow/pose_bloom.js`, `tests/kinds/bloom.py`.

## The procedure

One place; she lies on her back, clothed, head toward the facing. Every woman's soles come to the foot bar
(`body_at`); the pad under her head runs on the keel to where a short or a tall one needs it, and turns with her head. A cycle has two visits.

| visit | when | what happens |
|---|---|---|
| tonic, 0.2 h | not barred, not mobilising, under 3 cycles, 20 days since the last | a thorn rises on the rim beside her upper arm; it pricks once through the sleeve when a Wright gives the tonic, or by itself after 7 s. `med.mob.t` is set |
| (between) | 48 h, wherever she is held | young cells come out into her blood by themselves: marrow = hours / 48 |
| collection, 4 h | marrow >= 0.8 | two lines at her inner elbows, blood out to the separator past her feet and back. 0.25 of a flask an hour, 15 ml of ichor an hour |

* **Speed** = draw clamp x the deck's power x (1 - 0.3 tense). The end time never moves.
* **Cost to her**: plasma +0.025 and hb +0.005 an hour. At most 7 % of her blood is in the lines (never under 2 %), and all of it goes back on every way out.
* **Her back aches**: 0.2 rising to 0.35 at full marrow, half of that for 2 h after "Warm her back". It ends when she leaves the bed.
* **The ache under her left ribs** is a warning, at about 1 % a collecting hour. It stops the draw at once, returns the circuit and bars her for good. It happens once and never worsens.
* **Stops**: barred; temperature 37.5 (it lets go at 37.45); blood loss 20 %. The draw ends at once, her blood runs home, her visit is over and no tonic is given. **Exits**: barred or collected, to the Orchard or the cradle.
* **No ichor**: the bulb stands, her blood runs home and she waits; the draw goes on when there is some. **Her share**: how much glass she is to fill is settled as she lies down
  (`cap` in her record: the glass there is then), and so are the hours that takes at the full pace (`hours`, at most 4). Both only ever shrink; at either she is done.
  A visit that drew less than 0.1 h costs her no cycle.
* **No hand on the panel makes it cost her more**, whatever state she is in: a flask taken, withered or cut leaves room for the next woman, not for her; a slower clamp takes less in
  the same hours; frosted glass ends her part for good; after "Warm her back" the bulb keeps to its slowest (x 0.7) for the rest of her visit, so arms that let go cost her nothing.
  `tests/kinds/bloom.py` (`never_more`) runs every verb, offered or forged, in nineteen states against a twin nobody touched. What it does not cover is the woman after her:
  glass emptied by the player is filled from her, as glass emptied by a Wright's cut would be.
* While the vital floor spares her, nothing is drawn and the panel says "sparing her".
* Released in mid-cycle, or cancelled, the cycle is over and counted. Moved by the hive between visits, she keeps mobilising.

## Flasks

`proc.fl` holds the exact growth of the five; `st.fl` shows tenths, 1 only when ripe. Cells set in the fullest unripe flask and run over into the next.
What a woman left behind unset (`proc.pend`) still sets after she is gone.

## Chores (Wright)

`tonic` (a woman waits for hers), `cut` (a ripe flask into the tray, which holds 3), `grow` (start a paid growth), `restart`.

## The panel

| verb | class | |
|---|---|---|
| dial `clamp` | care | 1 down to 0.3 |
| `ease` | care | half the ache for 2 h; the bulb draws at its slowest for the rest of her visit |
| `cancel` | care | the cycle ends now |
| `wither` | sabotage | the flask that is chosen (a row of chips: those with something growing) loses 0.5 and stays grey until it has regrown 0.3; the hive's bank loses nothing |
| `chill` | sabotage | every flask dies, the bed stops until a Wright restarts it, her blood runs home and her visit is over |
| `flask` | loot | a ripe flask: one `bloom_flask` |
| `ret`, `withdraw`, `free` | release | "Free her", in that order; the circuit comes home at one speed, a full one in 15 s, and nothing pressed on the way slows it |

Override: "Spring the trough" (the blood is returned at once). Overload needs an empty bed. Looks: `flask`, `coral`; presets Hive, Blood-root.

## Her mind

Modes `endure`, `ache`, `watch`, `plead`, `struggle`, `despair`. `struggle` sets `tense`, which slows the separator. Events: `tonic`, `ribs` (the ache under them), `flask`
(one ripened over her). Lines `bloom.*`, and `sight.bloom` for a woman who sees it from another device.

## State the browser reads

`mob` marrow; `col` rate of collection; `fl` five flasks; `sep` separator speed; `chill` 1 frosted; `wth` the withered flask or -1; `ln` the two lines (0 out, 1 in her elbows,
2 her blood running home); `tn` the thorn (1 up: a tonic waits, 2 it has been given); `tray` how many cut flasks stand in the tray (0 to 3); `dry` 1 when there is no ichor.

What it shows: a flask is a bud when empty and swells as it fills, its coral coming up frond by frond; ripe, it sinks on its hook and sheds a lit splinter. The withered one is grey.
One line runs from an elbow to the bulb, the other home; when her blood returns both run home and the bulb turns back; out, the lines hang from the rim, dark. Past her feet, one on
each side of the root, stand the **rack** (a basket of sinew with the true number of cut flasks; a sinew comes out of the arch, takes the cut one by the neck, carries it along between the others and sets it down there) and the **cup** of ichor, from which a ringed
feeder climbs into the arch: raw ichor in, coral growing overhead, cut flasks out. The kind's `out` and `in` are these two places, for the loading arm. With no ichor the cup's light
and the seam's go dim. The seam along the
arch is bright while it collects, dim at rest, dark when it is stopped or frosted.
Fx: `hollow_flask {pos, k: "bloom"}` when a flask is cut or taken. Sound: the separator's hum, 200 to 320 Hz, and a creak of glass.

## Boundaries

Adult women only (`target_ok`). She stays clothed, supine, legs together, arms at her sides. Nothing touches her but the bed, the pad under her head, the bar at her soles, the lines
at her inner elbows and one thorn through a sleeve; no bone is ever pierced. A unit works at the rim and the hooks, never on her. Everything it takes from her comes back
with rest. The player's controls only ease, stop, spoil or free.
