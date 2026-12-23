"""The Tally Spindle's words (plan 0.3, WP-D3.2): what the panel answers (DONE), its log (LOG) and what a woman says when
she first sees the drum turning (LINES "sight.tally").  It holds nobody, so it has no lines of a held woman."""

LINES = {
    "sight.tally": [
        ("Every one of those lights is one of us. Look. That one is me.", "Every damned one of those lights is one of us. That one is me."),
        ("It turns so slowly. Like it has all the time there is.", "It turns so bloody slowly. Like it has all the time there is."),
        ("Green, amber, red. It knows who is hungry. It knows, and it only counts.",
         "Green, amber, red. It knows who is hungry. It knows, damn it, and it only counts."),
        ("Some of the lights are dark. I hope that means they got away.", "Some of the lights are dark. I hope to hell they got away."),
        ("My wrist hums when that thing goes round.", "My wrist hums when that damned thing goes round."),
    ],
}

THOUGHTS = {
    "sight.tally": [
        "Hundreds of little lamps. One of them moved when I moved.",
        "If the light on it is me, then somebody could find me by it.",
        "Which one is my sister's? Is hers still green?",
        "A dark one. Somebody is out there with her sleeve rolled up, running.",
    ],
}

PERSONA = None
WORDS = {}
PAINS = None

DONE = {
    ("tally", "dim"): "You pinch the glow out of her vial. Somewhere above, feet turn that way.",
    ("tally", "tangle"): "The tendons bind. The drum groans round once more and stands.",
    ("tally", "silence"): "You turn her vial to the bone. It will never cry for her.",
    ("tally", "bands"): "Cold black chitin, light as a wafer. No name in them yet.",
}

LOG = {
    ("tally", "missing"): "{name}'s vial went dark at {place}",
    ("tally", "stray"): "A band without a wrist, at {place}",
    ("tally", "round"): "Round called: {what} to {place}",
    ("tally", "resort"): "The Cantor re-sorts the ledger",
    ("tally", "tangle"): "The spindle stopped",
    ("tally", "free"): "The spindle turns again",
}
