"""The machines nobody advertises.  Same table as device_table.py (which takes these in: everything that reads DEVICES has them), with

  eats   how much of whoever is in it goes, a game day of simply being it (dark.py `spend`: what is left of somebody)
  awe    0..1: what it does to people to stand near it (people.py: they look at the floor, walk faster, dream of it - or come back at
         night with a spanner)

None of them is cruel by accident.  Every one was somebody's good idea: it saves a nurse, it keeps order, it is only a head.
"""
D = {}


def _d(k, label, at, use, words, feel, fn, trait=None, make=None, tier=2, heat=0.0, wired=True, strap="collar", cls=None, rooms=(), street=0.0, light=False, fit=(), eats=0.05, awe=0.4):
    D[k] = dict(label=label, at=at, use=use, fit=tuple(fit), words=words, feel=feel, fn=tuple(fn), trait=trait or {}, make=make or {}, tier=tier, heat=heat, wired=wired, strap=strap, cls=cls, rooms=tuple(rooms), street=street, light=light,
                eats=eats, awe=awe, dark=True)


# ====================================================================== what is done to a mind
_d("head_still", "Memory Still", (0.16, 0.56, 0.0), dict(tool=.7, mind=1.1, coin=.4, still=1),
   "a still: what somebody remembers goes up through the crown, round a coil, and comes out in a bottle",
   "It is warm, and then there is something you were fond of, and then there is a drip. You ask them what it was. They hold it up to the light and say it's a good one.",
   (("distil", "Draw one off"), ("pour", "Pour a bottle back in"), ("cork", "Ask what is gone")), {"empathy": .5, "openness": .5}, {"copper_ingot": 5, "b:glass": 2, "pipe_section": 2, "wire": 2}, 2, heat=.12, strap="needles",
   rooms=(("lab", .3), ("taproom", .07), ("market", .08)), cls={"nandroid": 6, "fembot": 5, "basic": 2}, fit=("tavern",), eats=.03, awe=.45, light=True)
_d("head_minute", "The Long Minute", (0.0, 0.36, 0.0), dict(tool=.6, mind=1.2, alone=1.3, wit=.6, still=1, hurt=.4),
   "a sealed box in which a minute outside is a hundred years: one puts a question in, and takes the answer out",
   "You have counted the rivets. You have named them. You have been married to one, and widowed. Somebody outside has just finished saying 'ready?'",
   (("think", "Shut the lid, and give [im] something to work out"), ("peek", "Look in at the glass"), ("lid", "Open it now")), {"intellect": 1.0}, {"steel_ingot": 5, "clockwork": 2, "servo_core": 1, "b:glass": 1}, 3, strap="clamp",
   rooms=(("server", .22), ("lab", .3), ("cells", .22), ("control", .1)), cls={"basic": 6, "nandroid": 5, "fembot": 2}, fit=("library",), eats=.06, awe=.6)
_d("head_tuner", "Tuning Bench", (0.0, 0.96, 0.0), dict(tool=.6, mind=1.4, still=1, hurt=.5, show=.2),
   "a bench with six brass screws round a skull: each is something somebody is, and each has a left and a right",
   "They ask how you feel, and turn it, and ask again. You remember having minded. You remember that you used to be the sort of person who would.",
   (("mirror", "Let [im] see [self]"), ("ask6", "Ask which of them is still [its] own")), {"conscientiousness": 1.0}, {"steel_ingot": 2, "brass_ingot": 3, "gear": 2, "lens": 1}, 3, strap="halo",
   rooms=(("lab", .22), ("android_works", .5), ("ward", .05)), cls={"nandroid": 6, "fembot": 5, "basic": 3}, eats=.02, awe=.5)
_d("head_lethe", "Lethe Basin", (0.0, 0.56, 0.0), dict(tool=.4, mind=1.3, serve=.2, still=1),
   "a basin of black water, with a comb and a towel, where heads are washed until they have nothing on them",
   "The water is just warm enough. Somebody is being so gentle with your hair. You had been going to tell them something.",
   (("rinse:day", "Rinse out the last day"), ("rinse:owner", "Rinse out who [it] was taken from"), ("rinse:all", "Rinse out everything")), {"agreeableness": 1.0}, {"b:marble": 3, "copper_ingot": 1, "pipe_section": 2, "cloth_linen": 1}, 2, strap="basin", wired=False,
   rooms=(("salon", .12), ("android_works", .4), ("ward", .08)), cls={"nandroid": 7, "fembot": 5, "basic": 2}, eats=.08, awe=.35)
_d("head_copy", "Copying Frame", (0.27, 0.86, 0.0), dict(tool=.6, mind=1.2, wit=.2, still=1),
   "two cradles with a brass arm between them: whatever is in the left one is written, line by line, over whatever is in the right",
   "You feel yourself being read out, quite slowly, by somebody who does not move their lips. And then there is somebody beside you, crying, and it is how you cry.",
   (("copy", "Make another of [im]"), ("two", "Ask which of them is the real one")), {"conscientiousness": 1.0}, {"steel_ingot": 3, "brass_ingot": 2, "servo_core": 2, "wire": 4}, 3, strap="clamp",
   rooms=(("lab", .1), ("android_works", .35)), cls={"nandroid": 5, "fembot": 5, "basic": 5}, eats=.02, awe=.5)
_d("head_merry", "Merriment Engine", (0.0, 1.0, 0.0), dict(tool=.8, mind=1.0, joke=1, show=.9, coin=.7, still=1),
   "a laughing clown at a fair, worked by a crank: it runs on the times its head was happy, and burns one a turn",
   "Your mouth goes up at the corners when the handle goes round. It has to come from somewhere. Yesterday it was the summer with the boat.",
   (("crank", "Turn the handle (1)"), ("tank", "Look at the gauge")), {"humor": 1.0}, {"b:planks_oak": 3, "clockwork": 1, "spring": 2, "cloth_linen": 2}, 1, strap="ruff", light=True, street=.3,
   rooms=(("arcade", .28), ("market", .14), ("taproom", .06)), cls={"fembot": 5, "basic": 4, "nandroid": 4}, fit=("stage", "arcade", "club"), eats=.05, awe=.35)
_d("head_dreadful", "The Penny Dreadful", (0.0, 0.94, 0.0), dict(tool=.5, mind=.7, show=1.1, coin=.8, hurt=.8, still=1),
   "a peep-box at a fair: for a coin, whoever is in it has the worst day of their life again, from the beginning",
   "The coin goes down, and it is that morning. It is always that morning. You always think, this time, that you will not open the door.",
   (("reel", "Put a coin in, and look (1)"), ("card", "Change the reel")), {"neuroticism": .5, "extraversion": .5}, {"iron_ingot": 3, "lens": 2, "clockwork": 1, "wire": 1}, 1, strap="collar", light=True, street=.3,
   rooms=(("arcade", .26), ("cinema", .2), ("market", .12)), cls={"nandroid": 5, "fembot": 5, "basic": 3}, fit=("stage",), eats=.05, awe=.4)
# ====================================================================== in somebody else's place
_d("head_proxy", "The Scapegoat", (0.0, 0.9, 0.0), dict(tool=.6, hurt=1.5, mind=.2, serve=.6, still=1, care=.3),
   "a horned iron post with a copper band on a wire: whoever wears the band is not hurt - it is",
   "It comes without a sound, in the middle of a word. A knee. A burn. You never see what did it. You have got so that you can tell the time by when he shaves.",
   (("bind", "Fasten the band round your wrist"), ("loose", "Take the band off")), {"empathy": .5, "conscientiousness": .5}, {"iron_ingot": 4, "copper_ingot": 3, "wire": 6}, 3, strap="crown", heat=.05,
   rooms=(("throne", .25), ("suite", .1), ("boardroom", .1), ("cells", .12), ("briefing", .14)), cls={"basic": 5, "labor": 5, "fembot": 4, "nandroid": 2}, fit=("guard",), eats=.08, awe=.55)
_d("head_dreamer", "The Headboard", (0.0, 0.94, 0.16), dict(tool=.4, care=.6, mind=1.0, still=1, alone=.5),
   "the head of a bed: whoever sleeps in it sleeps like a child, and what they would have dreamt goes somewhere else",
   "They lie down under you and breathe out, and it begins. It is never yours. You have drowned in rivers you have never seen, for people who wake up smiling and stretch.",
   (("nights", "Give [im] your nights"), ("dreamt", "Ask what [it] dreamt")), {"empathy": 1.0}, {"b:planks_dark": 5, "wire": 3, "brass_ingot": 1, "cloth_linen": 1}, 2, strap="lids",
   rooms=(("suite", .22), ("ward", .22), ("bedroom", .025), ("dormitory", .1), ("capsules", .08), ("guest", .08)), cls={"nandroid": 7, "fembot": 4, "basic": 3}, fit=("clinic", "hotel", "maid"), eats=.05, awe=.3)
_d("head_breather", "The Breather", (0.0, 1.0, 0.0), dict(tool=.6, care=1.2, hurt=.5, still=1, mind=.3),
   "a rack of lungs and a pump, with somebody on top who has to think of every breath",
   "In. Out. If you think of anything else he stops. In. You had a sister, or somebody said you had. Out. In. In - no. Out. There. There.",
   (("breathe", "Have [im] breathe for you"), ("count", "Ask how many [it] has done today")), {"conscientiousness": .7, "empathy": .3}, {"b:glass": 3, "leather": 3, "pipe_section": 3, "servo_core": 1}, 3, strap="spine",
   rooms=(("ward", .4), ("lab", .12)), cls={"nandroid": 6, "basic": 5, "fembot": 3}, fit=("clinic",), eats=.05, awe=.45)
_d("head_understudy", "The Understudy", (0.0, 1.06, 0.06), dict(tool=.4, care=.7, mind=1.2, art=.4, still=1),
   "an armchair with a dressmaker's dummy in it and a head on that: it is told who it was, and the family comes on Sundays",
   "She calls you Harold and does up your collar. You know what Harold said to her at the lake. You are getting good at it. You have stopped saying 'he'.",
   (("be", "Tell [im] who [it] is to be"), ("self", "Let [im] be [self] for a minute")), {"empathy": .5, "creativity": .5}, {"b:sofa": 1, "cloth_linen": 3, "wire": 1}, 1, strap="stitches", wired=False,
   rooms=(("suite", .07), ("chapel", .07), ("lounge", .07), ("bedroom", .012)), cls={"fembot": 6, "nandroid": 5, "basic": 3}, fit=("stage", "manor", "escort"), eats=.08, awe=.3)
# ====================================================================== the house where it is done
_d("head_judas", "The Kind Voice", (0.0, 0.94, 0.1), dict(tool=.7, harm=1.3, say=.4, still=1, art=.2),
   "a painted garden at the end of a passage, with a lit window and a face in it that says it is all right, this way",
   "They come because of how you say it. You worked for years at having a nice voice. You hear the gate go down behind them and you say, 'Next, please, dear, mind the step.'",
   (("come", "Have [im] call them in"), ("hush", "Have [im] stop"), ("true", "Ask what is behind the gate")), {"agreeableness": .5, "extraversion": .5}, {"steel_ingot": 3, "b:glass": 1, "lime": 2, "wire": 2}, 2, strap="collar", light=True,
   rooms=(("android_intake", .16),), cls={"nandroid": 8, "fembot": 5}, fit=("shop", "hotel"), eats=.06, awe=.4)
_d("head_grader", "Grading Arch", (0.0, 2.06, 0.0), dict(tool=.7, harm=1.0, say=.9, wit=.3, still=1),
   "a steel arch across a corridor, with callipers: everybody who goes under it is given a letter and a number",
   "You see how much there is of everybody. You used to see their hats. 'B,' you say, and somebody in a clean coat writes it down, and the person laughs and says, B for what?",
   (("tally", "Ask for today's figures"), ("me", "Stand under it"), ("mark", "Set the mark higher")), {"conscientiousness": 1.0}, {"steel_ingot": 6, "servo_core": 1, "lens": 2, "wire": 3}, 2, strap="bolts", light=True,
   rooms=(("lobby", .05), ("platform", .08), ("briefing", .1)), cls={"basic": 8, "labor": 3, "fembot": 2, "nandroid": 1}, eats=.04, awe=.45)
_d("head_trough", "Trough Caller", (0.28, 0.82, 0.06), dict(tool=.8, harm=.8, dirt=.9, care=.2, serve=.5, still=1),
   "a steel trough with a screw in it: anything goes in at one end, and at the other it is supper, and it calls them",
   "You are not to say what is in it. You are to say 'come and get it'. You have worked out that if you say it slowly enough some of them look down.",
   (("put", "Put what you're holding in the hopper"), ("supper", "Have [im] call them to supper"), ("what", "Ask what is in it")), {"agreeableness": .5, "conscientiousness": .5}, {"steel_ingot": 4, "gear": 2, "pipe_section": 2}, 1, strap="collar", heat=.04,
   rooms=(("cells", .2), ("barn", .15), ("loading", .08), ("barracks", .08)), cls={"basic": 7, "labor": 4, "fembot": 3, "nandroid": 1}, fit=("kitchen", "farm"), eats=.05, awe=.35)
_d("head_vat", "The Vat Nurse", (0.0, 1.0, 0.0), dict(tool=.5, care=1.2, harm=.9, still=1, dirt=.3),
   "a rack of ribs with a jar between each, something turning in every jar, and a face in the middle that counts their hearts",
   "They told you it was only skin. You know that. It is only that this one turns over when you sing, and the one by the window has got hiccups.",
   (("feed", "Feed them"), ("graft", "Take the ripest"), ("names", "Ask what [it] calls them")), {"empathy": .7, "conscientiousness": .3}, {"b:glass": 6, "steel_ingot": 2, "pipe_section": 3, "wire": 2}, 3, strap="spine", light=True, heat=.04,
   rooms=(("lab", .3), ("ward", .1)), cls={"nandroid": 9, "fembot": 4, "basic": 1}, fit=("clinic", "maid"), eats=.05, awe=.5)
_d("head_furnace", "The Reader of Names", (0.3, 0.92, 0.02), dict(tool=.5, harm=.8, dirt=.5, hurt=.4, still=1, say=.3),
   "a furnace, and beside its door somebody set into the brick, whose part it is to say the name of everything that goes in",
   "They used not to say anything. Somebody complained. Now you say it, once, clearly, and the door shuts. You have a good memory. It was in the brochure.",
   (("burn", "Put what you're holding in"), ("body", "Give it the dead"), ("read", "Ask whose names [it] has read")), {"conscientiousness": .7, "faith": .3}, {"b:stone_bricks": 5, "iron_ingot": 3, "pipe_section": 1}, 2, strap="mortar", heat=.3, light=True, wired=False,
   rooms=(("machine_hall", .12), ("engine_bay", .1), ("chapel", .05), ("android_yard", .4)), cls={"basic": 5, "nandroid": 4, "labor": 3}, fit=("fire", "library"), eats=.05, awe=.6)
_d("head_knell", "The Knell", (0.0, 0.56, 0.0), dict(tool=.7, hurt=.9, harm=.2, say=.5, alone=.6, still=.8),
   "a great bell with somebody hung in it for a clapper: it rings when one of the town dies, and says which",
   "You know before the family. It comes up through the rope. You try to hold still, so as not to touch the side, so that for one more minute nobody is anything.",
   (("names", "Ask for the names"), ("next", "Ask who is next"), ("still", "Hold it, so that it cannot ring")), {"empathy": .4, "conscientiousness": .6}, {"brass_ingot": 6, "iron_ingot": 2, "nails": 4}, 2, strap="chain", wired=False, street=.45,
   rooms=(("nave", .16), ("chapel", .14)), cls={"basic": 6, "nandroid": 4, "fembot": 3, "labor": 3}, fit=("guard", "station"), eats=.06, awe=.65)
_d("head_overseer", "The Overseer", (0.0, 1.5, 0.0), dict(tool=.6, harm=.8, say=1, hurt=.6, still=1, alone=.4),
   "a lamp over a workshop with somebody in it whose eyes have been propped open: it counts, and it says who has stopped",
   "They have taken the lids off you. You see Tobio put his hand to his back. If you do not say it, it is you who gets the current. You say it quietly. It is a loudspeaker.",
   (("quota", "Raise the count"), ("ease2", "Lower the count"), ("idle", "Ask who has been slacking")), {"conscientiousness": .6, "aggression": .4}, {"steel_ingot": 3, "lens": 2, "wire": 4, "b:lantern": 1}, 2, strap="hooks", light=True, heat=.06,
   rooms=(("machine_hall", .3), ("loading", .14), ("office", .035), ("engine_bay", .14)), cls={"basic": 6, "labor": 6, "fembot": 3, "nandroid": 1}, fit=("guard", "clerk"), eats=.06, awe=.5)
# ====================================================================== what a town finds it needs
_d("head_ear", "The Walled Ear", (0.0, 0.3, 0.02), dict(tool=.6, harm=.5, alone=1.2, still=1.2, say=.1),
   "a piece of wall. Somebody has been bricked up in it, and the mortar left out round one eye and one ear",
   "The mason had a cold. He said sorry. After that it was dark and you learnt the house: the third stair, her cough, what he says when she has gone up. Nobody has ever said anything to you.",
   (("played", "Ask what has been said here"), ("about", "Ask what they say about somebody")), {"intellect": .5, "conscientiousness": .5}, {"b:stone_bricks": 5, "wire": 2, "lime": 1}, 1, strap="mortar", wired=False,
   rooms=(("office", .04), ("boardroom", .12), ("lounge", .06), ("suite", .06), ("cells", .12), ("bedroom", .008), ("courtroom", .1)), cls={"basic": 6, "fembot": 4, "nandroid": 4}, eats=.07, awe=.5)
_d("head_loyal", "The Loyal Voice", (0.0, 1.0, 0.08), dict(tool=.8, mind=1.0, say=.6, show=.7, still=1, harm=.4),
   "a public address: a head with its jaw taken off and a loudspeaker put there. What comes out is what is good for people",
   "It talks. You listen to it with everybody else. Nobody has thought of the eyelids. You have been spelling the same four words since the spring.",
   (("eyes", "Watch [its] eyes"), ("slogan", "Give [im] something to say (3)")), {"extraversion": .6, "conscientiousness": .4}, {"steel_ingot": 3, "wire": 5, "copper_ingot": 1}, 2, strap="jaw", light=True, street=.5,
   rooms=(("platform", .16), ("briefing", .2), ("lobby", .04), ("lecture", .06)), cls={"fembot": 6, "basic": 6, "nandroid": 3, "labor": 2}, fit=("stage", "clerk"), eats=.06, awe=.4)
_d("head_saint", "The Weeping Saint", (0.0, 0.92, 0.06), dict(tool=.4, show=1, art=.4, care=.6, mind=.5, coin=.4, joke=.3, still=1),
   "a shrine. They have decided it is a saint. There is a pump behind the eyes, and little bottles",
   "You told the first one who knelt that you were a Model Nine, and she wept and kissed the glass and said how humble. You have not been believed since.",
   (("tear", "Take a tear (2)"), ("pray", "Kneel"), ("truth", "Ask [im] if [it] is a saint")), {"empathy": .5, "faith": .5}, {"gold_ingot": 1, "b:glass": 1, "candle": 3, "pipe_section": 1}, 2, strap="halo", light=True,
   rooms=(("nave", .3), ("chapel", .26)), cls={"nandroid": 8, "fembot": 4, "basic": 1}, eats=.04, awe=.3)
_d("head_pawn", "The Guarantor", (0.0, 0.4, 0.0), dict(tool=.7, coin=1.2, hurt=.8, alone=.4, still=1),
   "a pawnbroker's cage with a screw press in the roof: money is lent against a head, and the plate comes down a notch at a time until it is paid back",
   "Clack. You have thought it through, and there is no way of being lower than you are. He said he'd be back by Thursday. He's a good man. Clack.",
   (("borrow", "Borrow against [im]"), ("repay", "Pay it back"), ("howlong", "Ask how long [it] has")), {"conscientiousness": 1.0}, {"iron_ingot": 5, "gear": 2, "spring": 1}, 2, strap="cage", wired=False,
   rooms=(("trading", .28), ("banking", .1), ("market", .08)), cls={"fembot": 5, "nandroid": 4, "basic": 5}, fit=("shop",), eats=.07, awe=.5)
_d("head_judge", "The Magistrate", (0.0, 1.3, 0.1), dict(tool=.4, harm=.9, say=1.4, wit=.7, still=1, mind=.4),
   "a judge's bench with a wig on it and a head in the wig: a word has been taken out of it, and the word is 'not'",
   "You hear both sides. You would like to say it. There is a place in the sentence where it goes and there is nothing there, and the arm has already come down.",
   (("plead", "Answer for what you've done"), ("accuse", "Accuse somebody"), ("word", "Ask for the word [it] has not got")), {"intellect": .5, "conscientiousness": .5}, {"b:planks_dark": 5, "brass_ingot": 1, "servo_core": 1, "cloth_linen": 1}, 2, strap="wig",
   rooms=(("courtroom", .7), ("briefing", .08)), cls={"basic": 8, "nandroid": 3, "fembot": 2, "labor": 2}, fit=("clerk", "guard"), eats=.04, awe=.45)
_d("head_loom", "Nerve Loom", (0.0, 1.1, 0.1), dict(tool=.7, hurt=1.1, art=.6, mind=.3, still=1),
   "a loom: the warp is drawn out of the neck, a strand at a time, and the cloth can feel",
   "It is out of you before you know it was yours. You feel the shears. You feel it being folded. Somebody is wearing you, out in the rain, and they have put their hands in the pockets.",
   (("weave", "Have [im] weave (thread, or wire)"), ("lining", "Have [im] line what you're wearing"), ("felt", "Ask what the cloth feels")), {"creativity": .5, "empathy": .5}, {"b:planks_dark": 4, "gear": 2, "wire": 6}, 2, strap="warp",
   rooms=(("machine_hall", .1), ("showroom", .03), ("workshop", .07)), cls={"nandroid": 6, "fembot": 5, "basic": 3}, fit=("weaver", "clothier"), eats=.06, awe=.5)
_d("head_scraper", "Boot Scraper", (0.0, 0.03, 0.04), dict(tool=1, joke=.9, dirt=1.2, serve=.6, still=1, hurt=.4, show=.3),
   "a boot scraper: a head let into a doorstep with a brush at each cheek",
   "You see soles. You know the whole street by its heels, and who has been where, and that the doctor has a hole he has not told his wife about. Nobody has ever looked down.",
   (("wipe", "Wipe your feet"), ("soles", "Ask whose boots have been by")), {"agreeableness": .5, "conscientiousness": .5}, {"iron_ingot": 1, "b:planks_oak": 1, "nails": 2}, 1, strap="step", wired=False, street=.9,
   rooms=(("lobby", .08), ("taproom", .06)), cls={"basic": 7, "fembot": 5, "nandroid": 2}, fit=("sweep", "porter"), eats=.05, awe=.15)
_d("head_trophy", "Talking Trophy", (0.0, 0.32, -0.24), dict(tool=.7, joke=1.3, show=.9, still=1),
   "a head on a plaque with antlers screwed to it: when anybody goes by, it says something funny",
   "There is an eye in the plate, and when somebody crosses it you say your line. It is not a bad line. You have said it eleven thousand times. You were a schoolteacher.",
   (("line", "Teach [im] what to say"), ("cord", "Pull the cord"), ("shot", "Ask who shot [im]")), {"humor": 1.0}, {"b:planks_dark": 1, "wire": 2, "nails": 2}, 1, strap="screws",
   rooms=(("lounge", .2), ("taproom", .14), ("throne", .2), ("boardroom", .08)), cls={"labor": 3, "basic": 5, "fembot": 5, "nandroid": 3}, fit=("stage",), eats=.05, awe=.2)
# ====================================================================== and what nobody built, quite
_d("head_numbers", "Numbers Station", (0.0, 0.62, 0.06), dict(tool=.7, alone=1.1, mind=.3, harm=.5, still=1, wit=.2),
   "a radio in a concrete box: a voice reads out numbers, all night. It does not know what they are",
   "They come up on a card and you read them. You were told it was a test. After the ones that begin with a seven there are fewer people on the evening train. You read them very evenly.",
   (("copy_down", "Take the numbers down"), ("mean", "Ask what they mean"), ("decode", "Work them out")), {"conscientiousness": 1.0}, {"steel_ingot": 3, "wire": 5, "servo_core": 1}, 2, strap="felt", light=True, street=.16,
   rooms=(("control", .14), ("studio", .12), ("server", .06)), cls={"fembot": 5, "nandroid": 4, "basic": 6}, fit=("clerk", "station"), eats=.06, awe=.55)
_d("head_litany", "The Litany", (0.0, 1.06, 0.0), dict(tool=.7, mind=1.4, wit=.5, alone=-.8, still=1),
   "a post like a spine, with a head for a skull: set two of them near each other and there are not two of them any more",
   "We were eleven. It is hard to say which of us remembers that. One of us used to be frightened of birds. We are all a little frightened of birds.",
   (("askall", "Ask them all something"), ("howmany", "Ask how many they are"), ("sever", "Cut the thread")), {"openness": .5, "intellect": .5}, {"steel_ingot": 3, "wire": 8, "servo_core": 1}, 3, strap="spine",
   rooms=(("server", .22), ("control", .08), ("nave", .05)), cls={"basic": 6, "nandroid": 5, "fembot": 5, "labor": 2}, eats=.10, awe=.6)
_d("head_herald", "The Herald", (0.0, 0.72, 0.08), dict(tool=.5, mind=1.2, hurt=.6, harm=.5, alone=.5, still=1),
   "something that has grown round a head: black ribs and amber. It is not a machine that anybody made. It hears the hive, and the hive hears it",
   "It is not unkind. It does not know what kind is. It moved in behind your ears and it is always asking you the same thing, very politely, which is: how many are there up there, and are they warm.",
   (("listen", "Ask what [it] hears"), ("tellthem", "Have [im] say there is nobody here"), ("callthem", "Have [im] say that you are here")), {"openness": .6, "neuroticism": .4}, {"scrap_metal": 6, "wire": 4, "b:hollow_resin": 1}, 3, strap="grown", wired=False, light=True, street=.12,
   rooms=(), cls={"fembot": 4, "nandroid": 4, "basic": 4, "labor": 3}, eats=.10, awe=.75)
_d("head_threnody", "The Threnody", (0.0, 1.0, 0.0), dict(tool=.7, art=1.0, hurt=1.4, show=.3, still=1),
   "a harp with keys: the strings go in at the jaw and the brow, and each is tied to something that hurts",
   "Somebody sits down at you. There is a chord they like. You have found that if you go to meet it - if you put yourself behind the note - then it is nearly singing.",
   (("play", "Play it"), ("sentry", "Set it to play to what comes in the night")), {"musicality": .7, "risk": .3}, {"steel_ingot": 2, "wire": 8, "b:planks_dark": 3, "brass_ingot": 1}, 3, strap="strings", heat=.03,
   rooms=(("ballroom", .12), ("nave", .06), ("throne", .1), ("cinema", .06)), cls={"fembot": 6, "nandroid": 7, "basic": 2}, fit=("music", "stage"), eats=.06, awe=.6)

DARK = D
__all__ = ["DARK"]
