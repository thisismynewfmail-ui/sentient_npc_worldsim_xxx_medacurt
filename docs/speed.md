# What keeps it smooth

A step of the game has 50 ms, a frame of the picture 16. Hardly anything here is too slow by itself; what stutters is many things falling
into the same step, or one long thing nobody split up. So there are a few habits, and `tests/test_speed.py` holds the quick way of each
against the plain one.

## On the server

- **Turns** (`core/turns.py`). What is seen to every second, every two, every five, does not begin its count together with everything
  else: each clock starts a little further on, and jobs with several parts do one part a step. Newcomers come into the world a few a step
  (`NPCManager._let_in`), everybody looks about them at a moment of their own (`_moment`), the works far off take turns. Nothing is done
  more or less often than it says. `turns.SPREAD = False` puts everything back into one step (to compare two builds message by message).
- **So many a step.** Looking about and making up one's mind are dear, and in a crowd a dozen of them fell due in the same step now and then. A few more
  a step may than do on average (`NPCManager.step`: `looks`, `thoughts`); whoever comes after those has their turn in the next step, and keeps it from
  then on. Searches for a way share a budget (`path_budget`), in which a cell nobody has walked yet counts for what it costs (`nav.py FRESH`).
- **Inner life by turns** (`turns.inside`). Hunger, warmth, a feeling fading: for whoever is well and at peace it is seen to one step in four, with the time of
  all four; anybody hurt, frightened or cold has every step. Whoever stands still on firm ground is not moved (`NPCManager._stands_still`).
- **A piece a step**: the weather goes over the land a row at a time, into new fields that take the place of the old ones when they are whole
  (`Weather._steps`); the market a company at a time (`Economy._session`); the towns, hundreds of them in a large world, a few a step
  (`TownRegistry._grow`); the people of a town that has just woken (`NPCManager._populate_step`), and what a works is stocked with when it starts
  (`Plants.started`), so many milliseconds a step.
- **Kept answers.** A town's plan is drawn once, in a worker process (`build/city_engine.py kept_plan`, `sim/towns.py planned`), and nobody waits
  for one: whoever would have to be put on a street that is still being looked up comes into the world a moment later (`NPCManager.patient`), and
  the plans of the towns round the player are never the ones thrown out. The steps
  out of a cell are remembered until a block changes near them (`ai/nav.py moves_from`, `World.nav_moves`; beside land that is not loaded `World.nav_rim`,
  until a chunk comes or goes), and so are lines of sight (`ai/perception.py _clear`). Whoever changes blocks goes through `World.set`, which is what
  forgets them.
- **The time between two steps** (`Session._spare_time`). For two thirds of the time the game's thread has nothing to do. Seven milliseconds of each pause go
  into the ground round the player, from wherever somebody is (`NPCManager.walk_ahead`): the first who walks a street would pay for every step of it, five
  times what a search costs that knows it. Anything else that is only a matter of knowing it beforehand belongs here too - never anything that changes the
  world, and not at once after a step: whoever sends off what it made goes first.
- **Long ways** (`ai/routes.py`). Whoever sets out for somewhere far looks through thousands of cells of the land, and over country nobody had looked
  at yet that was a second in one step, with everybody in the world standing still for it. What a step from any cell to the next costs is
  surveyed ahead of time by the processes that make the land, a square of it at a time (`Survey`, `LandMap.survey`): the country round the player, and what lies
  between a party and where it means to go - not the whole land: the largest world has four million cells, and surveying them kept every processor
  busy for half an hour after every start. The search goes a little at a time while the party still packs, and what the land is like along the way
  that comes of it is looked up by such a process too (`Explorers._known`, `_look_ahead`). A road to something that has been found is worked
  out there altogether (`Explorers.want_road`). The same ways come of it, to the last digit.
- **What grows with the world.** Anything that goes over the whole land, all its towns or everybody there is wants a second look: the largest world has 1240
  towns and sixty-four times the land of a middling one. The giant trees are looked for where somebody is, and ahead of them (`ai/landscape.py
  trees_about`, `TreesAhead`); what is asked every second of a thousand towns is asked of those near enough first. What androids are fixed to all over the world is kept
  by the chunk too (`androids/fixtures.py`): whoever looks round for something to do, and every chunk that comes in, went through all of it.
- **Blocks in a box** (`World.where`): a column at a time, as most columns have none of them. The lamps and curtains of a palace, looked for block by
  block when somebody first came by, were a tenth of a second. What stands in which cell of a works is known once for all of its kind (`plant/layout.py
  where`), and the nearest place in the open (`nav.nearest_ground`) does not dig on under a roof.
- **A town's architects take a draft a step** (`ai/buildmind3.py design3_steps`, `TownRegistry._draft`), not all six in one.
- **People and androids come and go a few a step** (`_let_in`, `going`, `AndroidManager._activate_steps`), their records are read by a thread of its
  own before they are wanted (`NPCManager._fetch`), and land one has left goes out of memory a few pieces a step (`World.put_away`).
- **An animal in the water asks for the nearest bank once** (`wildlife.py _land_from`), and again when it is somewhere else or something has changed
  about it. Where there is none within reach it looked fifteen hundred columns over at every step.
- **The autosave is made while the world goes on** (`Session._autosave`): a few milliseconds of it a step for some seconds (`save_steps` of
  whoever has much to say; `writer.dumps_steps`: a large file, a little at a time), held back until all of it is there (`writer.hold`), and then written by the writer's thread. Its last step
  goes once more over what may have changed hands meanwhile (those near the player, chunks touched since, the player, the things on the
  ground), so nothing is in two places or in none. "Save & quit" and the save command are made in one go, as ever, and the files are the same.
- **The collector** runs between steps, never in one (`Session._gc_spare`), and over everything only when nobody can see it (`_settle_now`: a word with
  somebody, asleep, nobody there). It finds next to nothing: what the game drops is freed at once.
- **Workers stand back** (`core/pools.py stand_back`): the land ahead, the far-off towns and what goes on in them are worked out in processes of
  their own while somebody plays, and stand a little behind the game's loop and the browser - never last: a language model that keeps every
  processor busy must not keep the land from being made, nor somebody on a journey waiting. Every pool's initializer sees to it.
- **What was made once is not made again** (`persist/larder.py`): the horizon took several processes a minute or two after every start, and as long as
  they were at it the browser drew half as many pictures. It is kept beside the save now.

## In the browser

- **Bodies are made a piece at a time** (`HumanModel.begin`, `folk/model.js _make`, `entities.js _piece`): `yield` is where the rest may
  wait for the next frame. Building one in one go runs the same code to its end. Whoever goes out of view leaves their body in a small
  pool for when they come back.
- **Turns** again: people far off are posed every third frame and those out of view every fourth, and which one is dealt round (`e.turn`).
- **Joints once a frame** (`matrices.js`): a body settles its own, and is left alone while nothing about it can have changed. Whoever moves
  the joints of somebody after they were posed says so (`unsettled`).
- **Out of the picture, out of the drawing** (`Entities.aside`): those well outside it are not walked through at all.
- **Shader programs are kept** (`shaders.js`) and made while the world opens: a puff of smoke must not be what compiles one.
- **A chunk meshed again** sends only the parts that changed (`mesher_worker.js sameAsBefore`).
- **What is not before the camera is not drawn** (`cull.js`). A chunk used to count as seen if a ball of a hundred metres round it was, so
  nearly all of them were, wherever one looked. The mesher now says how far each part of a chunk really reaches, moving pieces included
  (`mesher_worker.js reach`).
- **Nor what is behind a wall** (`behind.js`): people, androids, the machines that are somebody, the machines of the works. Two who know nothing
  of each other have to agree: the finished picture's own depth (an occlusion query round each of them) and lines through the blocks, asked
  afresh every frame. Whoever may be seen again is there in the same picture. `tests/test_behind.py` holds every picture of a walk through a
  town against the one with everybody in it.
- **Looking round costs no more than standing still** (`behind.js there`). What can be seen from a place does not depend on which way one looks: whoever was found to be
  out of sight - from here, in that much room, and from five angles at least - is so when one looks back at them, for as long as they and one's eye stay where they are
  (whoever waves an arm is not somebody new: `entities.js _box`). Every turn of the head used to bring everybody behind every wall back to be drawn, for a quarter of a second
  each: whoever is new in the picture is asked about in every one now, not in every fourth.
- **A block is asked for by its chunk** (`world.js _in`): the last chunk is remembered, and the small map (`minimap.js _read`) reads a chunk at a time - it is read again at every step one takes.
- **An android's face is painted when it is looked at** (`android/face.js seen`): until something of whoever wears it is really drawn it is only
  marked as out of date.
- **What lies on the belts of a works is made a piece at a time** (`android/plant/view.js _cargo`), so many milliseconds a frame, as one comes nearer; whoever
  hangs there is put together from parts made one by one beforehand (`cargo.js partsOf`).
- **And so are its machines, its belts and the lamps in its hall** (`plant/view.js Station.part`, `Edge.part`, `Lines.more`; `plant/hall.js _hang`). Every shape of a machine is a
  function of its own: put off (`plant/rig.js _later`) and made when it is its turn. Nobody sees a machine before all of it is there. What a shape draws from chance is therefore
  drawn before it, not in it. The lamps of a hall that are hung again are hung on the side, and those that are there burn until then. Machines and what lies on the belts take turns. It takes
  as much of a picture as the rest of it leaves, and where pictures are slow to come a third of the time (in the hall itself: half): all of it is there as soon as ever.
- **Hidden groups are left alone** (`matrices.js Backstage`): thousands of joints of machines nobody can see were worked out every frame. A machine is drawn in one
  piece, so no picture goes through its joints to look for something to draw either (`plant/rig.js _hush`). What does move in there settles its joints as a body does.
- **The light in the hall of a works** (`plant/hall.js`): its lamps flicker, a dozen times a second. Where the light of each falls is found once (`falls`), and
  again when something is built under it; what is left to do is to add them up.
- **The clouds' shadow is looked up** (`cloudfield.js CloudMap`). Every corner of every block and of every far-off house asks how much sun comes
  through the clouds; each worked it out for itself, with thirty-six hashes. Now the field is drawn once a picture into a small map, by the same
  code, and the answer is the same number.
- **Far-off houses and trees are half boxes** (`far/shaders.js BOX_VERT`): the shader takes whichever two sides are turned this way. There are a
  hundred thousand of them, and nobody sees the back of one.
- **The next picture is asked for at once** (`Game._next`). Only where things crawl, under twenty a second, is there a breath between two of them in
  which the server's messages get their turn; it ends with the screen's next picture, so on a machine that needs a little over a sixtieth of a
  second it would halve the rate. A frame limit counts from when a picture was due, not from when it was drawn.
