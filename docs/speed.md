# What keeps it smooth

A step of the game has 50 ms, a frame of the picture 16. Hardly anything here is too slow by itself; what stutters is many things falling
into the same step, or one long thing nobody split up. So there are a few habits, and `tests/test_speed.py` holds the quick way of each
against the plain one.

## On the server

- **Turns** (`core/turns.py`). What is seen to every second, every two, every five, does not begin its count together with everything
  else: each clock starts a little further on, and jobs with several parts do one part a step. Newcomers come into the world a few a step
  (`NPCManager._let_in`), everybody looks about them at a moment of their own (`_moment`), the works far off take turns. Nothing is done
  more or less often than it says. `turns.SPREAD = False` puts everything back into one step (to compare two builds message by message).
- **Kept answers.** A town's plan is drawn once, in a worker process (`build/city_engine.py kept_plan`, `sim/towns.py planned`); the steps
  out of a cell are remembered until a block changes near them (`ai/nav.py moves_from`, `World.nav_moves`), and so are lines of sight
  (`ai/perception.py _clear`). Whoever changes blocks goes through `World.set`, which is what forgets them.
- **Long ways** (`ai/routes.py`). Whoever sets out for somewhere far looks through thousands of cells of the land, and over country nobody had looked
  at yet that was a second in one step, with everybody in the world standing still for it. What a step from any cell to the next costs is now
  surveyed ahead of time by the processes that make the land (`Survey`, `LandMap.survey`), the search goes a little at a time while the party still
  packs, and what the land is like along the way that comes of it is looked up by such a process too (`Explorers._known`, `_look_ahead`). The same
  ways come of it, to the last digit.
- **A town's architects take a draft a step** (`ai/buildmind3.py design3_steps`, `TownRegistry._draft`), not all six in one.
- **People and androids come and go a few a step** (`_let_in`, `going`, `AndroidManager._activate_steps`), their records are read by a thread of its
  own before they are wanted (`NPCManager._fetch`), and land one has left goes out of memory a few pieces a step (`World.put_away`).
- **An animal in the water asks for the nearest bank once** (`wildlife.py _land_from`), and again when it is somewhere else or something has changed
  about it. Where there is none within reach it looked fifteen hundred columns over at every step.
- **The autosave is made while the world goes on** (`Session._autosave`): a few milliseconds of it a step for two seconds or so (`save_steps` of
  whoever has much to say), held back until all of it is there (`writer.hold`), and then written by the writer's thread. Its last step
  goes once more over what may have changed hands meanwhile (those near the player, chunks touched since, the player, the things on the
  ground), so nothing is in two places or in none. "Save & quit" and the save command are made in one go, as ever, and the files are the same.
- **The collector** runs between steps, never in one (`Session._gc_spare`), and over everything only when nobody can see it (`_settle_now`: a word with
  somebody, asleep, nobody there). It finds next to nothing: what the game drops is freed at once.
- **Workers stand back** (`core/pools.py stand_back`): the land ahead, the far-off towns and what goes on in them are worked out in processes of
  their own while somebody plays. What goes on far away takes only what time the game's loop and the browser leave; what makes the land stands a
  little behind them (it must not wait for a language model that keeps every processor busy). Every pool's initializer sees to it.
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
- **An android's face is painted when it is looked at** (`android/face.js seen`): until something of whoever wears it is really drawn it is only
  marked as out of date.
- **What lies on the belts of a works is made a piece at a time** (`android/plant/view.js _cargo`), so many milliseconds a frame, as one comes nearer.
- **Hidden groups are left alone** (`matrices.js Backstage`): thousands of joints of machines nobody can see were worked out every frame.
- **The clouds' shadow is looked up** (`cloudfield.js CloudMap`). Every corner of every block and of every far-off house asks how much sun comes
  through the clouds; each worked it out for itself, with thirty-six hashes. Now the field is drawn once a picture into a small map, by the same
  code, and the answer is the same number.
- **Far-off houses and trees are half boxes** (`far/shaders.js BOX_VERT`): the shader takes whichever two sides are turned this way. There are a
  hundred thousand of them, and nobody sees the back of one.
- **The next picture is asked for at once** (`Game._next`). Only where things crawl, under twenty a second, is there a breath between two of them in
  which the server's messages get their turn; it ends with the screen's next picture, so on a machine that needs a little over a sixtieth of a
  second it would halve the rate. A frame limit counts from when a picture was due, not from when it was drawn.
