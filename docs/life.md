# A town round the clock

`sentient/sim/townlife.py` keeps the hours of a town; `sentient/ai/townlife_actions.py` is what its people do about them. Both work for the towns
awake round the player. What is far away keeps its hours without anybody drawing them: `is_open(e)` is a question of the clock.

## Hours of trade

Every house of trade has its hours (`HOURS`: by the library's archetype or the kind of store, a little different from house to house). The
day of those who work there is laid round them: the baker is up at four, the barkeep in bed at three. Where a house is open longer than one
person can stand, its people split the day; the androids at the counters of libraries and halls stand there round the clock.

* **Closing.** The last keeper on duty tells the customers, waits for them, puts out the lamps, goes out, locks the door behind
  them and goes home (`LockUp`). In the morning whoever has the key opens again (`OpenUp`).
* **With nobody near to see it** the doors are simply found as they should be by the hour (`reconcile`); a shop that was forgotten is locked
  later in the evening from close by as well (`_long_shut`).
* **Nobody is ever locked in**: a door is locked only when all who are left inside hold its key.
* A locked door can be knocked at, picked or broken, and whoever sees it will say so.

## Night

Lamps burn where people are up: a house lights up at dusk when somebody is at home, and goes dark when they are asleep (`npcs.bed_hours`; a
rested sleeper stays in bed till morning). The night goes on in the houses that are open late. Whoever has a good evening leaves a
trace in the town's swarm field (`"fun"`), like ants on a trail, and the next one out follows it, so a street comes alive that nobody planned
and another falls quiet (`night_places`).

## The things in a room

The furnisher marks a few pieces of every room as things people use (`arch4/props.py`: anchors of kind `prop`). People put the kettle
on, play the piano, look out through the telescope, set a table and clear it, by the same verbs the player has
(`sim/kituse.py`, [kit.md](kit.md)). What is taken off somebody's table is laid again once nobody is looking; taking it is a theft if it is
somebody's and they see it.

## In the overlay

F10 shows for the person looked at what they are doing and why; for a town `TownLife.debug()` gives which houses are open, who is
on duty, which doors are locked and where the evening is.

Tests: `tests/test_town_life.py` (a day and a night of a town), `tests/test_kit_use.py`, `tests/test_stores.py`.
