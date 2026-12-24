"""Names and lore for the Hollow: alien designations, hive names (theirs and the ones people give them), the words people
use, and the journal text.  Everything is drawn from seeded generators so a world names its hives the same way every time."""
import random

from ..core.rng import hash64

# the choir-tongue: harsh onsets, long vowels, a hyphenated second element
_ON = ["V", "Ss", "Kh", "Th", "Ir", "Oru", "Zh", "Mor", "Ves", "Ith", "Sk", "Az", "Ul", "Nyr", "Kae", "Esh", "Vo", "Ar"]
_MID = ["aa", "ae", "e", "ei", "i", "ou", "u", "y", "ah", "ehh", "ira", "ova"]
_CODA = ["th", "sh", "rn", "x", "l", "ssa", "rek", "veth", "ul", "nn", "rax", "tesh", "ra", "sk"]
_SECOND = ["Arath", "Iru", "Tesh", "Venn", "Oss", "Kael", "Ulm", "Seth", "Nai", "Varr", "Esk", "Ohm", "Ithe", "Rau"]

_HIVE_ADJ = ["Black", "Ribbed", "Weeping", "Silent", "Bleached", "Humming", "Pale", "Choking", "Hollow", "Breathing", "Green-Lit",
             "Sunken", "Singing", "Coiled"]
_HIVE_NOUN = ["Barrow", "Mound", "Nest", "Ossuary", "Hive", "Pit", "Rookery", "Throat", "Warren", "Chantry", "Gall", "Cyst"]

# what people call them, by how much they know
WORDS = {
    "unknown": ["the lights", "something in the hills", "whatever takes them"],
    "rumour": ["the Hollow", "the hollow men", "the grey choir", "the takers"],
    "known": ["the Hollow", "hollow men", "the Hollow's Masks", "the Reapers"],
}

LORE_TEXT = (
    "The Hollow came down out of the sky in the dark years, or so the frightened say. Their hives grow out of the ground near "
    "towns, just out of sight: black chitin and pale bone above, a factory of pipes and green light below. They take women - "
    "only women, and nobody knows why. The few who came back remember needles, cold light, and machines that hummed in chords. "
    "Some of them walk among us wearing grown faces, and the only tell is in the eyes, on a dark night, when they catch the light."
)


def _rng(seed, *parts):
    return random.Random(hash64(seed, "hollow-lore", *parts))


def designation(seed, key):
    """An alien's true name, e.g. 'Vess-Arath'."""
    r = _rng(seed, "desig", key)
    first = r.choice(_ON) + r.choice(_MID) + r.choice(_CODA)
    return "%s-%s" % (first.capitalize(), r.choice(_SECOND))


def alien_hive_name(seed, hid):
    """The hive's name in the choir-tongue."""
    r = _rng(seed, "hive", hid)
    return "the Choir of %s%s%s" % (r.choice(_ON), r.choice(_MID), r.choice(_CODA))


def human_hive_name(seed, hid, near_name=None):
    """What people call the place once they know it is there."""
    r = _rng(seed, "hivename", hid)
    base = "the %s %s" % (r.choice(_HIVE_ADJ), r.choice(_HIVE_NOUN))
    if near_name and r.random() < 0.6:
        return "%s of %s" % (base, near_name)
    return base


def what_they_call_them(level, rng=None):
    rng = rng or random
    return rng.choice(WORDS.get(level) or WORDS["rumour"])
