# Talking, working for one another, and True LLM Mode

What happens between opening the window on somebody and shutting it, how people hire and trade with one another, and what changes when a language model is
their mind.

| File | What is in it |
|------|---------------|
| `sentient/ai/parley.py` | a word with somebody while the world waits |
| `sentient/econ/hire.py` | jobs, the notice boards, the telephone, bargains in which things change owners |
| `sentient/ai/agent.py` | True LLM Mode, and the scales a model tips without it |
| `web/js/panels.js` | `NPCMenu` (the talk window), `BoardWindow`, `PhoneWindow`; `web/js/player.js _camera` keeps the eyes on a face |
| `tests/test_parley.py`, `test_hire.py`, `test_true_llm.py` | what is held to |

## A word, while the world holds its breath

As long as the window is open on anybody - a person, an android - `Session._tick` steps nothing but the conversation: the clock stands, nobody
moves, no blow falls. The browser holds everybody where they were and frames the face of whoever is spoken to.

* **Who has what against the player** is a `Side`: somebody coming for them (`fight`), here to take them in (`law`), running from them (`fear`), offended
  (`cross`) - each with a *heat*. What is said is weighed by who hears it: their temper, what they think of the player, whether a weapon is out, how often it
  has been said. Under `DOWN` they lower the weapon there and then and call their friends off; over `ENOUGH` they end the conversation themselves.
* **At once.** Every word has its effect as it is said: what they think of the player, what they feel (and go on feeling: `Mind.linger`), the
  player's name in the town, what the onlookers make of it.
* **Nobody is spoken to alone.** `scene` finds who is in the same thing with them - the same fight, the same walls going up, the same talk. Those know what is
  going on, speak up in the same window, sway one another, and can be turned to.
* **Afterwards** whoever has not come round waits a breath (`TRUCE`), says so, and comes on. To strike somebody after having talked them down is treachery.

A test that opens the window (`npc_interact`) must shut it (`npc_bye`), or nothing moves any more.

## Work, and wares

A **job** is one person's promise to another: `guard`, `company`, `watch`, `fetch`, `gather`, `word`. `weigh` is what they think of it - their trade, their
means, what they think of whoever asks, the danger -, and `Hand` the action that carries it out. It can be offered to somebody's face, pinned up on
a board (use one: the townspeople pin up their own, and the player can take them), or over the telephone where people carry one. Pay changes hands
when it is done, and whoever does not pay is remembered for it.

A **bargain** is something of the seller's for the buyer's money. An android is sold as a house is: it is not moved, it changes owners
(`androids.set_owner`), and it knows.

## True LLM Mode

Settings > AI / LLM, off unless it is switched on. The people nearest the player (`true_people` of them) then decide for themselves:

1. `Minds.wake` notes why somebody has something to think about: spoken to, asked for an answer, done with what they were at, something seen or done to them.
2. Whoever has most reason to is next, no more often than `true_rate` times a minute. The player's own conversations come before everything.
3. `situation` tells the model what they know this moment, in words; `persona` who they are. Nothing they could not know is in it.
4. The model answers with **tools** (`TOOLS`; tool calls, JSON in the text or plain words are all understood), and each really happens: `run` calls
   `_t_<name>`. What comes back - what they find in their pockets, why a thing cannot be done - goes to the model for another round (`STEPS`).
5. What they have made up their mind to do is an action like any other, marked `meant`: `Brain.decide` takes them from it only for something urgent. The body
   goes on by itself: hunger, fright and pain do not wait for a model.

Two people near the player have conversations of their own (`turn`): asked for as a whole, said line by line, and what is agreed on in them is done.

**What stays.** `n.d["agent"]` - a goal and its steps, a journal, what they think of whom - is part of the person. It is saved with them, gone over at night
(`reflect`), and when the mode is off the ordinary prompts still know it (`clause`), and so does the person without any model (`goal_words`).

**What is held to whatever the model writes** (`persona`, `clean`): nothing sexual, ever; children speak and act as children and do not fight. Androids and the
Hollow keep the minds they have. An answer that does not come, or makes no sense, does no harm: people live by the ordinary brain.

**The scales.** With a model there but the mode off, `weigh` asks it now and then what two things that pull at somebody about equally hard are worth to
this person; the answer is a factor on their choice for a while (`Brain.tilt`). Settings: *Weigh decisions*.

*To add a tool:* an entry in `TOOLS` (say plainly what it does and what each argument is), and a method `_t_<name>(self, n, a, th)` that does it and returns
nothing, words the model should have, or `(words, True)` when it should have them before it goes on. Then a scene in `tests/test_true_llm.py`,
whose stand-in model says what the test wants it to say.
