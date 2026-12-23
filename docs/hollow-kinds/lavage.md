# Lavage Colonnade (`lavage`)

The Hollow call it Sseithl-Rau, "the cleansing walk". A moving floor of black scales runs under a rib cage: eight ribbed
arches on one spine. Four women walk it at a time, dressed exactly as they are, a loop of cartilage round each right
wrist on a cord that slides along the rail overhead. The first five arches breathe a warm, dry antiseptic vapour, the
last three breathe warm air. Newcomers walk it before anything else; so does anyone whose hygiene has fallen under 0.35.

## Where

Deck 1, one anchor (`hdev_lavage`, block 568, a carpet) at the head of the lane.

| lane | hall | cells | arches at (metres along) | vapour / warm |
|---|---|---|---|---|
| long | `lavage_lane` | 20 | 3, 5, 7, 9, 11, 13, 15, 17 | 5 / 3 |
| short (large hives) | `shelf_s` | 9 | 1, 3, 5, 7 | 3 / 1 |

Each arch straddles a pair of the hall's own pillars. Which lane it is comes from the device's `var` (`tile.g.var`).

## How it works

One number moves everything: `proc["d"]`, the metres the floor has carried since it last stood empty. Each walker has her
own zero on it, so she is `d - o` metres along;
whoever comes in between two turns of the machine walks from her own moment. Where she stands, which arch breathes on her, how clean she is, when she
is out and what the browser draws all follow from that. It is worked out in closed form, so a day in one step and a day
in seconds are the same walk, in the world or out of it.

* **Joining.** She steps on two metres behind the last walker still on the floor and waits beside the entry until then.
* **Pace.** 0.5 m/s at the hive's setting; the player's dial goes down to 0.2. With the line shaft's torque under 0.3
  the floor no longer turns and they walk it on foot, at 0.35 at most. Whatever the dial says, her session is as long as
  the pass takes at the hive's own slowest: slowing the floor by hand keeps nobody longer. She is let off when that time
  is up, wherever on the floor she is by then.
* **What it does for her.** A whole pass gives hygiene +0.55, never past 0.95, every vapour arch the same share, and takes
  0.1 off an infection wherever a device may touch her. Vented, the arches give nothing: she comes out as she went in,
  feels only plain air and says so. She does not count as washed; if her hygiene is under 0.35 she is a candidate again.
* **Out of the world** she walks it in the same time and no record is opened for it: the machine keeps what she walked
  through (`proc.owe`, by woman) and the background's queue writes it into her record, or her body gets it when she is
  in the world again. It is kept until one of the two is done. Let off between two turns of the floor, she has had what she
  walked up to that moment.
* **The end.** Past the last arch she steps aside - to either side of the long lane, to the left of the short one, in a file:
  the Lull Censer's console is worked on its right - and is let go: to the Carousel, or to the Shelf Ward ("washed": the note
  `washed` on her record with the hive, there once half of the arches' work is done, near and far).
* **It stops** for anyone unconscious or under consciousness 0.6, for as long as she is down; for a hand on it; for a jam;
  when it is broken. Nobody is dragged: the loop goes slack.

### What she does to it

`stop` is hers: a woman who digs in her heels stops the floor for three seconds in fifteen, for all four. It costs the
hive a fifth of the pace and gives every walker behind her the same three seconds. Out of the world she does it a tenth
of the time. In step with somebody two metres off, the hiss covers a whisper.

| mode | when | what is seen |
|---|---|---|
| `walk` | disciplined, calm, tired | an easy step |
| `stop` | proud, angry, rested | heels in, weight back; the floor stands |
| `count` | clever, curious, unafraid | face up, counting ribs |
| `whisper` | somebody near she likes | head turned to her |
| `endure`, `panic` | as everywhere | sleeve to her face; looking about |

Events in her mind: `loop`, `vapour`, `warm`, `still`, `out` (or `unwashed`, when the arches breathed plain air), `phrase`.

## The panel

*Held*: the four places with arch, hygiene and warmth, her vitals, her walk (arch, vapour had, metres and time left, the
curve of what each metre gives). *Machine*: the arches as a flow with the walkers on it, how hard each arch breathes, the
loops, the vapour's warmth (34-38 C), the warm air (40 C at most for a player's hand), the floor's pace, a stop. *Hive*:
the shaft, the deck's power, who has walked. Then tamper and looks (vapour hue, arch glow).

| act | grammar | what happens |
|---|---|---|
| stop the floor | care | it stands; every session's end is first brought down to the finish it had |
| vent the vapour | sabotage, +0.03 found | the arches breathe plain air, the floor carries them through; the hive notices at the next count |
| jam the floor | sabotage, +0.10, only when empty | it is wedged until a Wright frees it |
| catch the rail | release | all four loops, one after the other; the floor is stopped first |
| slip her loop | release | one woman |

A Wright or a Keeper restarts it (unseen after 3 game hours, by whichever of the two is there), a Wright frees a jam
(2 game hours). Their hands go to the
lip at the entry, to the lever on its right (it stands clear of every way onto the floor) and to the ribs of the first arches, never to a walker.

## The tile's state

| key | step | what it says |
|---|---|---|
| `d` | 2.0 | metres the floor has carried since it last stood empty |
| `v` | 0.02 | its pace now, m/s |
| `o` | 0.01 | each place's own zero on `d`; -99: nobody |
| `vap`, `ht` | 0.25 | how hard the vapour arches and the warm ones breathe, 0..1 |
| `vw` | 0.15 | how far the vapour is turned up past the hive's 35 C, 0..1 at 38 |
| `jam` | 0 | wedged |
| `n` | 0 | how many are on it |

The browser runs `d` on by `v` between two pushes, so a push every two metres is enough.

## In the browser

`kind_lavage.js` draws one body: a spine from the first portal to the last arch, a pair of tall pointed ribs before and
behind every pillar, overlapping black lames wrapped round the pillar's face and gripped by claws of bone, old skin where a pair closes over
the lane, ten throats with a crown of small teeth, glowing cores in the warm arches. A swelling runs through the ribs from
entry to exit every four seconds, and runs down when the floor stands. Jammed, one scale by the entry stands up on the
shard wedged under it and trembles. The scales are real plates; their group slides by one pitch, over and over. `laneAt` is
the server's `stand_at`, checked at every metre by `tests/kinds/lavage.py`; `slotFrame` places live women and stand-ins
with it. Her soles are on the scales wherever a foot of hers can still be over them, and on the deck beyond (`height`). Each arch's vapour thickens while
somebody walks under it. Haze never above 0.12, in the Looks' vapour hue, warmer with `vw`; the arch glow
sets the cores and the throats. Near 12 draws (13 jammed) and under 30,000 triangles, far 4 draws. The pillars leave a metre
between them: nothing of the machine stands nearer the middle than 0.47 m below shoulder height.

`pose_lavage.js`: `on` (the loop has her), `sp` (her step), `u` and `w` (vapour and warm air on her now) come from `hx`.

## What it never does

No water anywhere, no opening in the floor, nothing touches her but the loop over her cuff. Clothes are drawn exactly as
they are.

## The row

Draw 0.004 a place, shed second; torque 0.3 a game hour a walker; heat 0.01; makes nothing. A session is one pass: the
clock gives her wait and her walk at the slowest the hive's own floor goes (a woman digging in all the way, or on foot)
and six seconds over.
