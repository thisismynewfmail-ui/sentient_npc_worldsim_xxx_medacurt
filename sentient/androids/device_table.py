"""The second lot of machines that run on somebody's head: what each is (machines.py makes them kinds like the first twelve, devices.py what
they do, web/js/android/devices.js what they look like, world/blocks.py ANDROID_DEVICE_DEFS2 the block each one stands in).

  at     where the neck is in the block: [to its right, up, out of its front], in blocks       strap   what holds it
  use    (what its model may have been made for, what there is in being it: station.py's measures)
  words  what it is, for the language model        feel    what it is like from inside
  trait  what makes one good at it                 cls     whose heads mostly end up in one
  fn     ((key, what its button says), ...)        rooms   where towns put one, and how likely        street   out of doors: how often
  make   what one is made of, at a factory's cradle
"""
D = {}


def _d(k, label, at, use, words, feel, fn, trait=None, make=None, tier=1, heat=0.0, wired=True, strap="collar", cls=None, rooms=(), street=0.0, light=False, fit=()):
    D[k] = dict(label=label, at=at, use=use, fit=tuple(fit), words=words, feel=feel, fn=tuple(fn), trait=trait or {}, make=make or {}, tier=tier, heat=heat, wired=wired, strap=strap, cls=cls, rooms=tuple(rooms), street=street, light=light)


_d("head_clock", "Speaking Clock", (0.0, 1.54, 0.0), dict(tool=.5, still=1, say=.4, wit=.2, show=.3, alone=.3),
   "a longcase clock with a head where the dial should be: it says the hour",
   "You feel the pendulum in your jaw. You have never once been late, and nobody has ever once been grateful.",
   (("time", "Ask [im] the time"), ("call", "Have [im] call you in an hour")), {"conscientiousness": 1.0}, {"b:planks_dark": 4, "brass_ingot": 2, "clockwork": 1, "wire": 1}, 1,
   rooms=(("lobby", .5), ("waiting", .4), ("platform", .6), ("boardroom", .5), ("lecture", .3), ("ballroom", .35), ("office", .12)), cls={"basic": 6, "nandroid": 4, "fembot": 2}, fit=("clerk", "station", "manor", "hotel"))
_d("head_mirror", "Honest Mirror", (0.0, 0.8, 0.0), dict(tool=.35, still=1, art=.4, wit=.3, show=.3, serve=.5),
   "a dressing table with a head where the glass was: it tells people how they look",
   "They sit down in front of you every morning and ask. You have learnt how long to wait before you answer.",
   (("look", "How do I look?"), ("groom", "Have [im] talk you through your hair (2)")), {"openness": .4, "empathy": .6}, {"b:planks_dark": 2, "b:glass": 1, "silver_ingot": 1, "wire": 1}, 1,
   rooms=(("salon", .8), ("showroom", .2), ("studio", .25), ("suite", .2), ("guest", .08), ("ballroom", .25)), cls={"fembot": 7, "nandroid": 4, "basic": 1}, fit=("clothier", "stage", "hotel"))
_d("head_teller", "Fortune Cabinet", (0.0, 0.98, 0.0), dict(tool=.5, coin=.7, show=.7, art=.8, still=1, joke=.3),
   "a glass booth at a fair: it tells fortunes for a coin",
   "You know a good deal, really. You see everybody's face when they ask. You put it on a card and they laugh, and then they don't.",
   (("fortune", "Cross [its] palm (2)"),), {"creativity": .5, "intellect": .3, "faith": .2}, {"b:planks_dark": 3, "b:glass": 3, "brass_ingot": 1, "wire": 1}, 1,
   rooms=(("market", .4), ("arcade", .5), ("taproom", .18)), street=.7, cls={"fembot": 5, "nandroid": 5, "basic": 2}, light=True, fit=("stage", "arcade", "club"))
_d("head_press", "Daily Head", (0.0, 1.0, 0.16), dict(tool=.8, wit=.9, dirt=.5, still=1, say=.35),
   "a printing press that writes what it prints",
   "It goes in at the ears all day and comes out in columns. There is ink where your collar would be.",
   (("paper", "Buy today's paper (1)"), ("notice", "Have [im] print something (5)")), {"intellect": .6, "creativity": .4}, {"steel_ingot": 2, "gear": 3, "wire": 2, "ink": 1}, 2, heat=.1,
   rooms=(("studio", .5), ("archive", .45), ("cafe", .15)), cls={"basic": 6, "nandroid": 3, "fembot": 3}, fit=("clerk", "library", "weaver"))
_d("head_vane", "Weathercock", (0.0, 0.56, 0.0), dict(tool=.7, show=.5, alone=.9, still=.7, wit=.2),
   "a weathervane: it turns into the wind and says what is in it",
   "You go round. You did not know, before, that the wind has a taste, or that you would get to like some of them.",
   (("forecast", "Ask what the weather is going to do"),), {"openness": .5, "conscientiousness": .5}, {"iron_ingot": 2, "copper_ingot": 1, "wire": 1}, 1, strap="spindle", street=1.3, fit=("park", "farm", "road"))
_d("head_siren", "Siren Post", (0.0, 0.72, 0.0), dict(tool=.6, say=1, still=1, show=.5, alone=.5, care=.45),
   "a siren: it watches the road and screams when something is coming",
   "You sleep with one eye open, and then you remember you do not sleep. When you scream, everybody runs, and it is the only time they listen.",
   (("alarm", "Have [im] sound the alarm"), ("seen", "Ask what [it] has seen")), {"conscientiousness": .6, "risk": .4}, {"iron_ingot": 3, "copper_ingot": 2, "wire": 3}, 1, light=True,
   rooms=(("briefing", .4),), street=1.2, cls={"labor": 5, "basic": 6, "fembot": 3}, fit=("guard", "soldier", "station", "fire"))
_d("head_switch", "Switchboard", (0.0, 0.8, 0.0), dict(tool=.55, wit=.7, serve=.6, still=1, say=.25),
   "a telephone switchboard: it puts people through, and hears the rest",
   "Forty lines come in under your chin. You know who is expecting, who is leaving, and who is only ringing to hear it ring.",
   (("call", "Be put through to somebody"), ("ask", "Ask what they're saying on the lines")), {"intellect": .5, "agreeableness": .5}, {"b:planks_dark": 2, "copper_ingot": 2, "wire": 6}, 2,
   rooms=(("control", .5), ("mailroom", .6), ("lobby", .3), ("office", .15), ("platform", .2)), cls={"fembot": 6, "nandroid": 3, "basic": 4}, fit=("clerk", "station", "hotel"))
_d("head_examiner", "Examining Lamp", (0.0, 1.3, 0.1), dict(tool=.5, care=1, wit=.6, still=.9),
   "a surgeon's lamp with somebody in the middle of it: it looks people over and says what is wrong",
   "You see right in. You have learnt to say 'hm' in a way that does not frighten them.",
   (("examine", "Have [im] look you over"), ("dress", "Have [im] see to your wounds (4)")), {"empathy": .5, "intellect": .5}, {"steel_ingot": 2, "b:glass": 1, "lens": 1, "wire": 3}, 2, light=True, strap="ring",
   rooms=(("ward", .9), ("lab", .4)), cls={"nandroid": 6, "basic": 4, "fembot": 2}, fit=("clinic",))
_d("head_safe", "Strongbox", (0.0, 0.3, 0.14), dict(tool=.6, say=.7, still=1, alone=.75, wit=.3),
   "a strongbox: it is the lock",
   "Everything they are afraid of losing is behind your teeth. You open for some people and not for others, and that is the whole of what you decide.",
   (("open", "Ask [im] to open"), ("who", "Ask who has been at it")), {"conscientiousness": 1.0}, {"steel_ingot": 4, "gear": 2, "wire": 1}, 2, strap="bolts",
   rooms=(("banking", .9), ("trading", .5), ("boardroom", .25)), cls={"labor": 5, "basic": 7, "nandroid": 1}, fit=("guard", "clerk"))
_d("head_mender", "Mending Machine", (0.2, 0.84, 0.0), dict(tool=.7, art=.55, serve=.5, still=1, coin=.4),
   "a sewing machine that knows what goes with what",
   "The needle goes up and down by your left cheek. You could do a buttonhole asleep, if.",
   (("mend", "Have [im] mend what you're wearing (3)"),), {"creativity": .5, "conscientiousness": .5}, {"iron_ingot": 2, "gear": 2, "b:planks_oak": 2, "wire": 1}, 1,
   rooms=(("showroom", .16), ("market", .35), ("salon", .2), ("workshop", .08)), cls={"nandroid": 6, "fembot": 4, "basic": 4}, fit=("clothier", "weaver", "maid", "workshop"))
_d("head_appraiser", "Appraiser's Eye", (0.0, 0.66, 0.0), dict(tool=.4, wit=.95, coin=.45, still=1, say=.35),
   "a head under a bell jar with lenses round it: it says what things are worth",
   "They put things in front of you. You say a number, and somebody's face falls. You have started being kind about rings.",
   (("value", "What is this worth?"), ("sell", "Sell [im] what's in your hand")), {"intellect": .8, "greed": .2}, {"b:glass": 2, "lens": 2, "brass_ingot": 1, "wire": 1}, 2, strap="cushion",
   rooms=(("trading", .5), ("banking", .4), ("market", .35)), cls={"basic": 5, "fembot": 4, "nandroid": 4}, fit=("shop", "museum", "clerk"))
_d("head_tutor", "Lesson Machine", (0.2, 0.9, 0.12), dict(tool=.35, wit=.9, care=.6, say=.3, still=1),
   "a blackboard with a teacher's head beside it: it gives lessons",
   "There is chalk on you. You have explained the seven times table four thousand times, and once somebody's face lit up.",
   (("lesson", "Take a lesson (4)"),), {"intellect": .5, "empathy": .3, "extraversion": .2}, {"b:planks_oak": 3, "lime": 1, "wire": 1, "servo_core": 1}, 1,
   rooms=(("lecture", .85), ("classroom", .8), ("library", .35)), cls={"nandroid": 7, "basic": 5, "fembot": 1}, fit=("school", "library", "museum"))
_d("head_confessor", "Listening Niche", (0.0, 0.92, 0.1), dict(tool=.35, care=.95, wit=.3, still=1, alone=.4),
   "a niche with a grille and a candle: people tell it things",
   "They put their mouths close and tell you, and get up lighter. You stay where you are, and keep it.",
   (("confess", "Tell [im] something"), ("whisper", "Ask what people tell [im]")), {"empathy": .6, "conscientiousness": .4}, {"b:stone_bricks": 3, "iron_ingot": 1, "candle": 2, "wire": 1}, 1, light=True,
   rooms=(("chapel", .8), ("nave", .85)), cls={"nandroid": 6, "basic": 4, "fembot": 3}, fit=("clinic", "school", "library"))
_d("head_organ", "Choir Stall", (0.0, 0.86, 0.08), dict(tool=.4, art=1.1, show=.5, still=1),
   "an organ with a head among its pipes: it is what sings",
   "The air comes up through your neck and it is not breath, and it comes out as a chord, and for as long as it lasts you are the size of the room.",
   (("hymn", "Have [im] sing"),), {"musicality": 1.0}, {"b:planks_dark": 3, "brass_ingot": 3, "wire": 2, "gear": 1}, 2,
   rooms=(("nave", .9), ("chapel", .55), ("ballroom", .4), ("cinema", .3)), cls={"fembot": 5, "nandroid": 6, "basic": 2}, fit=("music", "stage"))
_d("head_arcade", "Penny Champion", (0.0, 0.86, 0.1), dict(tool=.55, coin=.8, joke=.35, wit=.45, show=.5, still=1),
   "an arcade cabinet: it is who you play against",
   "You nearly always win. You have found it is better for everybody if you nearly always nearly win.",
   (("higher", "Higher (1)"), ("lower", "Lower (1)")), {"intellect": .5, "extraversion": .3, "humor": .2}, {"steel_ingot": 1, "b:glass": 1, "wire": 4, "gear": 1}, 1, light=True,
   rooms=(("arcade", .95), ("taproom", .35), ("lounge", .2), ("market", .2)), cls={"basic": 6, "fembot": 5, "nandroid": 1}, fit=("arcade", "club", "stage"))
_d("head_striker", "High Striker", (0.0, 0.5, 0.1), dict(tool=.9, hurt=1, joke=1, show=1, coin=.7, still=.8),
   "a test-your-strength machine: somebody hits it with a mallet and up you go and ring the bell with your forehead",
   "Up. There is a moment at the top. Then the bell, then down, and somebody says 'again'.",
   (("strike", "Swing the mallet (1)"),), {"risk": 1.0}, {"b:planks_oak": 4, "brass_ingot": 1, "spring": 2, "wire": 1}, 1, strap="cup", street=.55,
   rooms=(("arcade", .4),), cls={"basic": 6, "labor": 6, "fembot": 2, "nandroid": 1})
_d("head_fountain", "Drinking Fountain", (0.0, 0.72, -0.18), dict(tool=.9, show=.7, serve=.4, still=1, joke=.3, hurt=.3, care=.35),
   "a drinking fountain: the pipe comes out at the mouth",
   "The water is very cold and it never stops. You talk round it. People shut their eyes when they bend down, and you are glad they do.",
   (("drink", "Drink"), ("wash", "Wash your face")), {"agreeableness": 1.0}, {"b:stone_bricks": 2, "pipe_section": 2, "copper_ingot": 1, "wire": 1}, 1, strap="pipe", street=1.5,
   rooms=(("waiting", .5), ("atrium", .5), ("baths", .4), ("gym", .4)), fit=("park", "road", "bath"))
_d("head_boiler", "Boiler Face", (0.0, 0.5, 0.28), dict(tool=.9, hurt=.85, dirt=.8, alone=.6, still=1, care=.25),
   "a boiler: the head is the gauge",
   "You are never cold. It climbs until your thoughts go soft, and then you tell them, and somebody opens a valve, or doesn't.",
   (("stoke", "Stoke it up"), ("ease", "Bank the fire")), {"conscientiousness": .6, "risk": .4}, {"iron_ingot": 5, "pipe_section": 2, "copper_ingot": 1}, 1, heat=.36, strap="rivets", light=True,
   rooms=(("machine_hall", .8), ("engine_bay", .6), ("baths", .3), ("loading", .2)), cls={"labor": 7, "basic": 6, "fembot": 2}, fit=("forge", "laborer", "fire"))
_d("head_cradle", "Cradle Minder", (0.0, 1.12, 0.08), dict(tool=.25, care=1.1, art=.6, still=1),
   "a mobile over a cot: it sings, and watches",
   "Stars go round you on threads. When it wakes in the night you are the first thing it sees, and it isn't afraid.",
   (("lullaby", "Have [im] sing something soft"), ("story", "Ask for a story")), {"empathy": .6, "musicality": .4}, {"b:planks_oak": 3, "cloth_linen": 2, "thread": 1, "wire": 1}, 1, strap="arm",
   rooms=(("ward", .35), ("bedroom", .05), ("suite", .1), ("guest", .06)), cls={"nandroid": 9, "fembot": 2, "basic": 1}, fit=("maid", "clinic", "school"))
_d("head_chess", "Chess Automaton", (0.0, 0.86, -0.2), dict(tool=.25, wit=1.05, still=1, show=.4),
   "a chess machine: the pieces move by themselves, and it is who moves them",
   "You see it eleven moves off, like weather. You let the old man have his bishop.",
   (("game", "Play [im] a game"),), {"intellect": 1.0}, {"b:planks_dark": 3, "b:marble": 1, "clockwork": 1, "servo_core": 1}, 2,
   rooms=(("library", .35), ("lounge", .45), ("gallery", .25), ("suite", .1)), cls={"basic": 6, "nandroid": 5, "fembot": 2}, fit=("museum", "manor", "library", "club"))
_d("head_tank", "Aquarium Head", (0.0, 0.36, 0.0), dict(show=1, joke=.5, tool=.6, alone=.7, still=1, hurt=.2),
   "an aquarium: there are fish, and there is somebody",
   "Everything comes through slowly. The orange one sleeps in your hair. You say things and they go up in a string and break.",
   (("tap", "Tap on the glass"), ("feed", "Feed the fish")), {"agreeableness": .5, "openness": .5}, {"b:glass": 4, "steel_ingot": 1, "pipe_section": 1, "wire": 1}, 2, strap="weight", light=True,
   rooms=(("restaurant", .4), ("lobby", .22), ("lounge", .35), ("gallery", .2)), cls={"fembot": 6, "nandroid": 4, "basic": 3}, fit=("bath",))
_d("head_planter", "Flowerpot Head", (0.0, 0.62, 0.0), dict(tool=.55, joke=.45, care=.5, alone=.6, still=1, show=.3),
   "a flowerpot: they took the crown off, and there are flowers in it",
   "Something is growing where your worst thoughts were. The roots tickle. You would never have believed how much you would mind about greenfly.",
   (("pick", "Pick a flower"), ("water", "Water it")), {"empathy": .5, "agreeableness": .5}, {"b:clay": 2, "seed_flower": 2, "wire": 1}, 1, strap="soil", wired=False, street=1.0,
   rooms=(("greenhouse", .7), ("atrium", .5)), cls={"nandroid": 5, "fembot": 5, "basic": 4}, fit=("park", "farm"))
_d("head_hatstand", "Hat Stand", (0.0, 1.34, 0.0), dict(tool=.7, joke=.7, serve=.35, still=1, show=.4),
   "a hat stand",
   "They hang their hats on you. Some of them are still warm. You have been, for whole evenings together, a bishop.",
   (("hat", "Hang up your hat (or take the one that's there)"),), {"humor": .5, "agreeableness": .5}, {"b:planks_dark": 2, "nails": 2, "wire": 1}, 1, strap="peg",
   rooms=(("lobby", .4), ("lounge", .3), ("boardroom", .3), ("courtroom", .3)), cls={"basic": 7, "nandroid": 3, "fembot": 4}, fit=("porter", "hotel", "clothier"))
_d("head_beer", "Beer Engine", (0.0, 0.98, 0.06), dict(tool=.75, coin=.6, serve=.75, show=.4, still=1, joke=.3, dirt=.2),
   "the pump on a bar: it pours, and it listens",
   "They lean on you and tell you about their wives. By midnight you know the whole street, and by morning you are the only one who does.",
   (("pint", "A pint, please (3)"), ("heard", "Ask what [it's] heard")), {"extraversion": .5, "agreeableness": .5}, {"b:planks_dark": 2, "brass_ingot": 2, "pipe_section": 2, "wire": 1}, 1,
   rooms=(("taproom", .7), ("restaurant", .25), ("lounge", .2)), cls={"fembot": 7, "basic": 5, "nandroid": 2}, fit=("tavern", "club", "kitchen"))
_d("head_toaster", "Breakfast Set", (0.0, 0.82, 0.0), dict(tool=1, joke=1, serve=.5, still=1, hurt=.3),
   "a toaster",
   "They used to call you that. Now there is a slice either side of your face, and it is, in its way, a joke, and you are the only one in the room who got it at once.",
   (("toast", "Toast (1)"),), {"humor": .5, "conscientiousness": .5}, {"steel_ingot": 1, "wire": 3, "spring": 1}, 1, heat=.08, strap="crumb tray",
   rooms=(("cafe", .6), ("bakery_shop", .4), ("kitchen_pro", .3), ("suite", .08)), cls={"basic": 8, "fembot": 3, "nandroid": 2}, fit=("kitchen",))
_d("head_range", "Range Minder", (0.0, 1.0, -0.2), dict(tool=.55, art=.45, serve=.55, dirt=.4, hurt=.3, still=1),
   "a kitchen range that does the cooking",
   "Steam, all day, and you go by the sound. Nobody has ever told you what any of it tastes like.",
   (("cook", "Have [im] cook what you've got"), ("dish", "Buy something hot (5)")), {"creativity": .5, "conscientiousness": .5}, {"iron_ingot": 4, "b:stone_bricks": 1, "pipe_section": 1, "wire": 1}, 1, heat=.14, light=True,
   rooms=(("kitchen_pro", .8), ("restaurant", .2)), cls={"nandroid": 4, "basic": 6, "fembot": 4}, fit=("kitchen", "maid"))

from .dark_table import DARK                              # noqa: E402  (... and the ones nobody advertises)
D.update(DARK)
DEVICES = D
__all__ = ["DEVICES", "DARK"]
