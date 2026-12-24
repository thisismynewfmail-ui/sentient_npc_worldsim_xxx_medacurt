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
- **The collector** runs between steps, never in one (`Session._gc_spare`), and everything once with an autosave.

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
