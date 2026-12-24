"""What makes a people a people, beyond its walls and its clothes: what it is (essence), how its folk carry themselves in company (manner),
how they greet and with what gesture, how they wear their hair, what they hold to and what they will not stand for.

Eleven of them, each as it always was in this world - the bread and the elders of the Hearthfolk, the Ironbound and their foundries, the
Ashen in what was left - and under each the same thing told another way: something was here before them, and made use of people.

  their looks     sentient/life/genome.py ANCESTRY (what is inherited)
  their clothes   sentient/items/clothing.py FOLK, dress_own (what they make that nobody else does), web/js/folk/deco.js (how it looks)
  their bearing   web/js/folk/ways.js BEAR                  their jewellery and paint    web/js/folk/adorn.js
  here            hair (hair_of), greetings (greet), the gesture that goes with them (web/js/weapons/poses.js), and what a language model is told
                  of them (words: ai/agent.py, ai/social.py)
"""
import random

from ..core.rng import hash64

# name, essence, manner; greet: to a stranger, to somebody they know; bye; no: what one does not do among them; hands: the gesture of a
# greeting; near: how close they stand (metres); hair: what is worn among them, women and men; beard: how many of the men, and which;
# custom: how many wear it so
PEOPLES = {
    "hearth": {"name": "the Hearthfolk", "essence": "Shire people: bread, ale and wool, a council of elders, and a lamp in every window. They hammer iron nails into the lintel and hang a doll of wheat in the rafters, because of what comes out of the woods at night; nobody says what.",
               "manner": "Warm and unhurried; a proverb for everything; nobody leaves your table hungry.",
               "greet": ["Well met, stranger. Mind the step.", "Good day to you! You look half starved.", "Bread and salt to you. Not from here, are you?"], "again": ["There you are! Sit, sit.", "Well met again, %s.", "%s! The kettle's on."], "bye": ["Safe home before dark.", "Go well. Keep to the road."],
               "no": "to refuse food, or to step over a threshold without a word", "hands": "wave", "near": 1.5, "custom": 0.4,
               "hair": {"f": ["crown_braid", "twin_braids", "braid", "layered"], "m": ["shaggy", "swept", "messy"]}, "beard": (0.45, ["short_beard", "full_beard", "mutton_chops"])},
    "iron": {"name": "the Ironbound", "essence": "A consortium of foundries with a town round each. Shifts, sirens, brass and soot; a chairman nobody has seen without his collar. The machines were here first; the Ironbound found out how to feed them.",
             "manner": "Clipped and exact; time is money; respects whoever does their work properly and nobody else.",
             "greet": ["Yes? Be quick, my shift starts at the bell.", "State your business.", "You're not on the roster."], "again": ["%s. On time, for once.", "Back again. What is it?", "%s. Speak up, my ears are gone."], "bye": ["Back to it.", "Mind the belts."],
             "no": "to be late, or to touch another's tools", "hands": "salute", "near": 1.7, "custom": 0.42,
             "hair": {"f": ["victory_rolls", "finger_waves", "sleek_bob", "bun"], "m": ["slick_back", "side_part", "undercut"]}, "beard": (0.5, ["moustache", "mutton_chops", "moustache"])},
    "sun": {"name": "the Sunward", "essence": "Caravan princes, glass, spice and carpets. They keep the sun in brass gears so that it cannot forget to rise, and bury their dead facing it, with the jaw wired shut.",
            "manner": "Courteous and roundabout; bargaining is a pleasure, haste an insult; a guest is sacred for three days.",
            "greet": ["Peace, traveller. Will you take tea?", "The sun has brought you. Sit in the shade.", "Welcome, and a cool roof to you."], "again": ["%s! My friend. How is your water?", "The sun brings you back, %s.", "Peace, %s. You are thinner."], "bye": ["May your shadow be long.", "Go with the light."],
            "no": "to name a price first, or to show the sole of your foot", "hands": "heart", "near": 1.3, "custom": 0.45,
            "hair": {"f": ["desert_coils", "long_waves", "braid"], "m": ["long_tied", "crew", "curly_top"]}, "beard": (0.55, ["goatee", "short_beard", "full_beard"])},
    "frost": {"name": "the Frosthold", "essence": "Halls under the snow, mead, furs and oaths. Names of the dead are cut in bone and worn. What lies under the ice is not spoken of, but they know how deep it is, and check.",
              "manner": "Blunt, loud indoors and silent outdoors; an oath is a wall; grief is drunk, not spoken.",
              "greet": ["Hm. You came a long way to be cold.", "Shut the door!", "Whose hall are you from?"], "again": ["%s! Still breathing. Good.", "Ha! %s. Drink.", "You again. Come in out of the wind."], "bye": ["Don't die out there.", "Walk where others have walked."],
              "no": "to break an oath, or to whistle on the ice", "hands": "fist", "near": 1.4, "custom": 0.5,
              "hair": {"f": ["frost_braids", "fur_mane", "twin_braids", "crown_braid"], "m": ["warrior_braid", "long_loose", "fur_mane"]}, "beard": (0.8, ["braided_beard", "full_beard", "forked_beard"])},
    "verdant": {"name": "the Verdant", "essence": "Of the green, and it is of them: herbs, dyes, the drowned temples. They plant their dead, and will not say which trees. Some of what grows there grows on a heartbeat.",
                "manner": "Soft-spoken, close to you, touching; asks the trees first; laughs at walls and clocks.",
                "greet": ["Oh! You walk so loudly.", "The green told us somebody was coming.", "You smell of roads. Come."], "again": ["%s. The leaves missed you.", "You found the way again, %s.", "There you are. You've something in your hair."], "bye": ["Grow well.", "Leave by the way you came."],
                "no": "to break a living branch, or to sleep with your ear to the ground", "hands": "bow", "near": 1.0, "custom": 0.5,
                "hair": {"f": ["leaf_locs", "vine_topknot", "long_waves", "braid"], "m": ["leaf_locs", "shaggy", "long_loose"]}, "beard": (0.2, ["stubble", "goatee"])},
    "aurelian": {"name": "the Aurelians", "essence": "An old crown, vineyards, masques and marble. Their clockwork saints breathe; every great house has one, behind a curtain, with somebody's grandmother's face.",
                 "manner": "Ornate and guarded; a compliment may be a knife; rank first, truth when it is safe.",
                 "greet": ["Charmed, I am sure. And you are...?", "How delightful. A new face.", "You may approach."], "again": ["%s! You look almost respectable.", "My dear %s.", "Ah. We were just speaking of you, %s."], "bye": ["Until we meet again.", "You have our leave."],
                 "no": "to speak of money at table, or to look behind the curtain", "hands": "curtsy", "near": 1.6, "custom": 0.46,
                 "hair": {"f": ["court_curls", "laurel_updo", "updo", "long_waves"], "m": ["court_curls", "side_part", "swept"]}, "beard": (0.35, ["goatee", "moustache", "short_beard"])},
    "meridian": {"name": "Meridian", "essence": "Glass, traffic, coffee, screens: the city that runs on time. Everybody has an appointment. Nobody remembers signing for the clinic on the ninth floor.",
                 "manner": "Quick, ironic, friendly for as long as the lift takes; looks at the phone while listening.",
                 "greet": ["Hi! Sorry - do I know you?", "Hey. If it's a survey, no.", "Oh, hey. What's up?"], "again": ["%s, hey! Coffee?", "Oh good, it's you. What's up?", "Hey %s. You got my message?"], "bye": ["Gotta run. Text me!", "See you around."],
                 "no": "to turn up unannounced, or to stand still on an escalator", "hands": "wave", "near": 1.4, "custom": 0.3,
                 "hair": {"f": ["sleek_bob", "messy_bun", "high_ponytail", "wolf_cut", "layered"], "m": ["crop_fade", "undercut", "messy"]}, "beard": (0.35, ["stubble", "short_beard"])},
    "ashen": {"name": "the Ashen", "essence": "What was left. Scrap, salvage and long knives in the ruins of something that ran on people. They wear its ribs. They know which of its doors still open.",
              "manner": "Wary, dry, never with the back to a door; everything has a price and nothing a guarantee; will share water with an enemy.",
              "greet": ["That's close enough. Hands?", "Buying or bleeding?", "You're loud. Loud gets eaten."], "again": ["%s. Still got all your fingers?", "Huh. You lived.", "%s. Bring anything?"], "bye": ["Watch the floor.", "Don't follow the lights."],
              "no": "to waste water, or to ask what was in the vats", "hands": "nod", "near": 2.1, "custom": 0.55,
              "hair": {"f": ["half_shave", "wired_dreads", "wolf_cut", "half_shave"], "m": ["mohawk", "wired_dreads", "undercut", "buzz"]}, "beard": (0.45, ["stubble", "goatee", "short_beard"])},
    "stone": {"name": "the Deepstone", "essence": "Halls cut downward, gems, tools and grudges written in ledgers. They stopped digging once, at one level, in one night, and walled it; the knocking is logged every hour.",
              "manner": "Gruff and slow to warm; exact about debts and names; a friend for four generations.",
              "greet": ["Wipe your boots.", "Hrm. Who vouches for you?", "You're blocking my light."], "again": ["%s. Your account is in order.", "Hrm! %s. Sit where I can see you.", "Back, are you. Good."], "bye": ["Mind your head.", "Sound rock to you."],
              "no": "to owe and forget, or to answer when it knocks back", "hands": "fist", "near": 1.6, "custom": 0.5,
              "hair": {"f": ["plaits_ringed", "miner_knot", "crown_braid", "twin_braids"], "m": ["miner_knot", "warrior_braid", "swept"]}, "beard": (0.92, ["braided_beard", "forked_beard", "full_beard"])},
    "neo": {"name": "the Neon Prefectures", "essence": "Lanterns, arcades, shrines between towers; courtesy above and cables below. The signs change when nobody looks. A shrine in the lowest arcade has a cord that is warm.",
            "manner": "Polite, precise, indirect; apologises before refusing; what is not said is what is meant.",
            "greet": ["Ah - excuse me. May I help you?", "Welcome, welcome!", "Oh! I'm sorry, I didn't see you there."], "again": ["%s! It's been a while.", "Ah, %s. Thank you for the other day.", "Welcome back, %s."], "bye": ["Please take care on your way.", "Thank you. Truly."],
            "no": "to make somebody lose face, or to touch the cord", "hands": "deepbow", "near": 1.8, "custom": 0.34,
            "hair": {"f": ["neon_bob", "idol_tails", "hime", "wolf_cut"], "m": ["topknot", "wolf_cut", "undercut", "crop_fade"]}, "beard": (0.12, ["stubble", "goatee"])},
    "elder": {"name": "the Elder Remnant", "essence": "The last of those who were here before. Their valleys glow at night. They remember the makers of the machines, because they were the makers; they do not say what the machines were for.",
              "manner": "Grave, gentle, archaic; long silences; speaks of centuries as others of weeks.",
              "greet": ["You are very young. All of you.", "Be welcome, small light.", "We heard your feet an hour ago."], "again": ["You are still so quick, %s.", "%s. The water remembers you.", "Sit with us a while, %s."], "bye": ["May nothing wake that knows you.", "Go softly over the old places."],
              "no": "to run in the halls, or to ask the count of the sleepers", "hands": "bow", "near": 1.9, "custom": 0.55,
              "hair": {"f": ["elder_fall", "temple_loops", "long_straight"], "m": ["elder_fall", "temple_loops", "long_tied"]}, "beard": (0.15, ["short_beard", "goatee"])},
}


def of(n):
    """The people somebody belongs to (n: a person, or their record)."""
    d = n if isinstance(n, dict) else n.d
    return PEOPLES.get(d.get("culture")) or PEOPLES["hearth"]


def hair_of(hair, sex, culture, tags, age, phen):
    """A head of hair as it is worn among their people, for as many as keep to that; the rest wear it as they like (npc.py choose_hair,
    whose dice this does not touch: its own are seeded by the face)."""
    P = PEOPLES.get(culture)
    if P is None or hair.get("style") in ("bald", "receding"):
        return hair
    r = random.Random(hash64("hair", culture, sex, *[int(1e3 * v) for v in (phen.get("face") or {}).values()]))
    p = P["custom"] + 0.3 * tags.get("traditional", 0) + 0.15 * tags.get("proud", 0) - 0.3 * tags.get("rebellious", 0) * (culture != "ashen")
    out = dict(hair)
    if age >= 6 and r.random() < p:
        L = P["hair"][sex]
        if age < 14:
            L = [s for s in L if s in ("twin_braids", "braid", "crown_braid", "layered", "shaggy", "messy", "swept", "crew", "sleek_bob", "hime", "long_straight", "high_ponytail", "messy_bun", "neon_bob")] or [hair.get("style")]
        out["style"] = r.choice(L)
    if sex == "m" and age >= 18:
        q, kinds = P["beard"]
        if r.random() < q * (1.0 - 0.4 * (tags.get("formal", 0) > 0.5)):
            out["facial"] = r.choice(kinds)
        elif r.random() < 0.5:
            out["facial"] = "none"
    return out


def greet(rng, n, name=None, bye=False):
    """What one of them says when they meet somebody; name: somebody they know."""
    P = of(n)
    L = P["bye"] if bye else P["again"] if name else P["greet"]
    s = rng.choice(L)
    return s % name if "%s" in s else s


def words(n):
    """For a language model: whose child they are."""
    P = of(n)
    return "You are of %s. %s %s Among you nobody would think %s." % (P["name"], P["essence"], P["manner"], P["no"])
