"""The Calling Carillon's words (klines/__init__.py: what each table is).  It holds nobody, so it has no modes, no persona and
no pains; what the hive hears of its bells is said through the ambient lines (captive_lines `amb.bells`).  Whoever is held
in its hall and sees it at work for the first time has a word for it (`sight.carillon`)."""

LINES = {
    "sight.carillon": [
        ("That arm never hurries. It knows where every one of them hangs.", "That damned arm never hurries. It knows where every one of them hangs."),
        ("Count the strokes. If you're counting, you're not listening.", "Count the bloody strokes. If you're counting, you're not listening."),
        ("One of those tubes is splinted. Somebody down here mends bells.", "One of those tubes is splinted. Who the hell mends bells down here?"),
        ("I used to like bells. Harvest, mostly.", "I used to like bells. Harvest, mostly. Damn this thing for that."),
        ("It's only a drum with pins in it. Pins can be moved.", "It's only a damned drum with pins in it. Pins can be moved."),
    ],
}
THOUGHTS = {
    "sight.carillon": [
        "Sixteen of them. The long ones I feel in my teeth.",
        "It plays the same tune at the same hour. So there are hours here.",
        "Somebody across the hall looked up before it struck.",
        "Hum something else. Anything else. The miller's song.",
    ],
}
PERSONA = None
WORDS = {}
PAINS = None
DONE = {
    ("carillon", "spindle"): "The catch drops. The drum strains against it.",
    ("carillon", "wedge"): "The wedge bites beside the drum. Overhead the striker shuts against a chime and stays. It calls nobody until a Wright draws it out.",
    ("carillon", "muffle"): "The sinew draws tight. That chime says nothing now, and every pattern that needs it is noise.",
    ("carillon", "pins"): "The drum turns over, wrong. Its patterns are only noise now.",
}
LOG = {}
