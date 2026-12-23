"""Androids (docs/androids.md): manufactured people whose whole self is kept in the head.

An android is an ordinary person of the simulation - a record in npcs/, a mind with feelings, memories and relationships, a
brain that chooses what to do - whose body is a set of parts: a head, and slotted into it a torso, two arms and two legs, any
of which may come from any other android.  The head alone is somebody: put on the ground, carried in a bag, strapped to a lamp
post or wired into a computer, as long as it has power it sees, hears, feels, remembers and talks.

  catalog.py    the five classes and their models (twenty each), makers, what their parts are made of
  genome.py     the factory pattern every unit is cast from: the same diploid gene engine people have (life/genome.py)
  parts.py      a part as an item: its looks, its quality (5 pristine .. 1 barely holding .. 0 broken), what it can do
  body.py       the body of an android: charge, coolant, damage that belongs to parts, limbs that come off
  persona.py    who they are: temperament by class and model (with the rare odd one out), what they make of their own limbs
  lines.py      what they say without a language model
  person.py     the person (NPC) with that body
  acts.py       what they do that people don't: recharge, crawl to an arm, sweep a street, stand at a desk day and night
  people.py     what everybody else makes of them: the kick, the kindness, the scavenger's sack
  machines.py   what a head can be put into: lamps, computers, racks, straps, gates, a jukebox...
  works.py      the Android Factory and the Recycling Center: units for sale, parts mended, parts taken apart
  populate.py   who is where when a town is made, and how worn
  manager.py    the subsystem: heads in the world, in a hand, in a machine; the menus; saving
  hooks.py      where all this reaches into the rest of the game

Androids are outside courtship, intimacy and pregnancy: those systems never see them (person.py).
"""
SLOTS = ("head", "torso", "l_arm", "r_arm", "l_leg", "r_leg")
LIMBS = ("l_arm", "r_arm", "l_leg", "r_leg")
SLOT_NAMES = {"head": "head", "torso": "torso", "l_arm": "left arm", "r_arm": "right arm", "l_leg": "left leg", "r_leg": "right leg"}
Q_NAMES = {5: "Pristine", 4: "Good", 3: "Worn", 2: "Failing", 1: "Wrecked", 0: "Broken"}
HEAD, PART = "android_head", "android_part"          # the two item keys (items/items.py): a head somebody lives in, any other part
YEAR0 = 2020                                         # the year the clock starts from (world/history2.py)


def is_android(n):
    """Is this person (or record) an android?"""
    d = getattr(n, "d", n)
    return bool(isinstance(d, dict) and d.get("android"))
