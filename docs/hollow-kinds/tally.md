# Tally Spindle (`tally`)

The Hollow call it Nyrouss-Esk, "the count that does not sleep". It stands in the Tally's Count-Room off the Intake Hub on
deck 1, one to a hive, and holds nobody. It is how the hive knows where everybody is.

## What it is

A root of folded black chitin swells out of the floor and sends its toes along it. A spine climbs from one of them, bends
over and grips a toothed collar of bone from above; two long ribs climb from another and close their claws on the same
collar; a veined sail hangs between them. In that lyre turns a spindle, one tooth at a time (0.05 rad a second) against a
comb of black teeth. One thread of bone runs ten times round it, and on the thread stand 240 sockets, each a pair of thorns
closed on a glass vial. No two vials are alike, and nine of the sockets broke long ago and hold nothing. Each vial is the
twin of a band - the removable chitin bracelet the Sorting Maw closes over a sleeve - and glows with what the band tells of
its wearer.

| light | what it means | what the Keepers are called to |
|---|---|---|
| green | she is well | |
| amber | hungry, thirsty, cold, foul, or slack from sitting too long | a bowl, warmth, a cleansing, a walk |
| red | hurt, drained, feverish or spent | a mending, a rest |
| violet | asleep or sedated | |
| dark | out of reach | the missing alarm |

The drum shows shares, in twentieths: `st.c` laid over its 231 whole vials in a seeded order, the fewest vials recoloured
when it changes. The lectern shows the same shares as five columns of light, each in its vials' colour, a notch for each
tenth begun. The spare bands hang on the comb's teeth, one bracelet each: take two and two are gone.

It turns only while it counts: bound, broken, switched off or on a deck with no power left it stands. Without power its
lights sink; broken they go out.

## What it knows

Only what bands tell it. `hive["census"][band]` holds `nid name col why deck dev hall pos t q dim` and, where they apply,
`silent stray fooled fd`. A captive who was never banded is not on the drum at all.

* **A vial goes dark** when its band has not been heard for 60 clock seconds (she is in the world) or a game day (she is
  not). The hive gets the missing alarm with the last place it read her: +0.05, `hollow_missing` at the drum.
* **A dead band and a dead woman differ.** When she dies her vial is emptied and nobody is sought, and no lone band can
  light it again.
* **A hidden player is never told on.** While the player is in creative mode a vial still goes dark, but no alarm is raised
  and nobody is sent - not then, and not later for what was done then, until her band is heard again. The drum notes the
  hiding on every beat of the hive (a clock second near the player, twenty far from it), whether it turns or not
  (`proc.hid_t`, `proc.hid_b`): a woman let go under a tangled spindle is not cried out at the thaw. One gap is left: hidden
  and back in survival between two beats is not seen.
* **A stopped drum forgets nothing and tells nothing.** Tangled, broken, switched off or on a dark deck it counts nobody; the
  quiet time (`q`) stands still with it, so there is no burst of false alarms when it turns again.
* **Care does not wait for it.** The rounds are a list for the Keepers and a word to the Cantor (a rest for the drained, the
  hurt and the spent; never a harsher place). With the drum tangled the Keepers still see for themselves.
* **After each decision of the Cantor** the drum is laid out anew if anything in it changed: script winds up it for a while.

## A band without a wrist

A blank band (`hive_band`: from the spindle's hooks, or the Carousel's) lying in a hall, or carried through one, answers for
the vial that last lost its own. The count shows her where the band is, well and green. After 40 seconds of somebody loose
the Keepers are sent to look. The first who stands over the band finds it empty: missing with no last place, the alarm +0.1,
the band back on its hook. If somebody carries it, the first Keeper to reach the carrier ends the trick the same way, and the
band stays in the pack. That vial is not fooled twice. A band a hidden (creative) player carries is never read, and one that
lay on the floor while the player was hidden sends nobody, then or later, as long as it lies there.

## The panel

Find (by name, town or kin; each row says her hall and deck and, below them, her vial's colour, why, when it was read, and
her town or whose kin she is, and can be marked on the map), Machine (the vials by colour in hundredths of all, the spindle, the spare bands, how
many of those held are heard), Hive (the rounds), Tamper, Looks (palette hive, ember or frost; the script's glow).

| verb | what it does | how it comes out |
|---|---|---|
| Dim her vial | pinches one light out for 90 s: a false alarm at her last place, once in ten minutes | the Keepers go there |
| Silence her vial | for one no longer held: her vial will go dark and nobody is told | found at a service, +0.05 |
| Tangle the spindle | the count stops for a game hour; the tendons are drawn across the drum | a Wright's round frees it, +0.05 |
| Take spare bands | up to two | the hooks bud a new one every two game hours, to twelve |

## Its numbers

| | |
|---|---|
| block | 564 `hdev_tally`, a cube, light 7 |
| power | 0.005 idle; let go second when a deck runs short |
| makes | `census`: what is known, not a stock |
| tray | 12 blank bands |
| chores | a Keeper reads the due vials; a drone carries the bands off when eight hang there; repair, regrow, service as every kind |

| `tile.st` | step | what it says |
|---|---|---|
| `c` | 0.05 | the shares green, amber, red, violet, dark |
| `sort` | 0 | counts the re-sorts |
| `tg` | 0 | tangled |
| `dimv` | 0 | counts the vials gone dark |
| `bd` | 0 | whole spare bands on the comb, 0 to 12 |

Its files: `sentient/hollow/kspec/tally.py`, `sentient/hollow/dev_tally.py`, `sentient/hollow/klines/tally.py`,
`web/js/hollow/kind_tally.js`, `tests/kinds/tally.py`. It poses nobody, so it has no pose module.
