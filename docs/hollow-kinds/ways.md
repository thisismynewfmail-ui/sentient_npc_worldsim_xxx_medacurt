# The ways (`ways`)

Not a device: the rails, chains, belts and ropes that join the machines of a factory hive.

## What they are

An endless line of racks hangs from a black rail shaped like a spine. It clicks past over the women's heads, goes into the
rock and comes out in the next hall. The racks carry what the hive has: flasks of haem, green-gold ichor, reels of silk,
shell plates, cells of cold light, and the coats, bags and books taken from people's houses. They hang whole and
unharmed. No person and no part of one ever hangs there.

A full store shows full racks and a poor one bare hooks, so a player can read the hive's stores from the ceiling. The faster
the shaft turns, the faster the racks go. The Marrow Hoist lifts crates from deck to deck beside the capsules.

## What happens on them

* A machine's goods are hung as an empty rack passes it, ride through the halls and are set down at the deck's gullet. Some
  stations have a Drone to hang them.
* The ways wear. A dry one binds at a bend or a station and stands with everything on it. The trays along it fill and spill,
  the Cantor wants it mended, and a Wright walks there and frees it. Resin keeps it from happening.
* The silence is heard. Women who still resist grow calmer and hope a little; those who have come to live by the beat grow
  uneasy.

## What a player can do (server half)

| act | what follows |
|---|---|
| take vessels off a rack | they are gone from the store; the hive finds goods missing |
| tip a rack | what hung there is lost, and it is loud |
| halt or slow a way | trays fill, goods hang; found when a Wright comes. One the hive halted itself cannot be slowed: that would set it going |
| start it | only what a hand has halted or slowed, and then as the hive had it before; never faster than the shaft runs it |
| jam or cut it | only a Wright can mend it; a cut way lays its goods on a gullet's floor, a parcel too: then nobody thanks you for it |
| set its points wrong | goods go round once more before they come home |
| hang a parcel | food or medicine rides to the hall you choose, and the women there know somebody thought of them |

In creative mode the hive never learns whose hand it was. No act on a way harms anybody.

## What the women make of them

They count the racks (truly: a gap is no rack, and past ninety-nine they begin again), name them and bet on them, know the gaps, and see their own things go by: "That is mine. That coat is
mine. They kept it." The words are in `sentient/hollow/klines/ways.py`; each is said only when it is true.

## Where the code is

`sentient/hollow/ways.py` (docs/hollow.md, "The ways"), its test `tests/test_hollow_transit.py`.
