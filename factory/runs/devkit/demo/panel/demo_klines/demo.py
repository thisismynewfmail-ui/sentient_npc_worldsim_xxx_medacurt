"""klines/<key>.py, the panel's half: DONE {(key, verb): what the player reads when it is done}, LOG {(key, name): a telemetry
line}.  The first half of every key is your own kind (panel_text.load_klines refuses anything else); one line each, at most 140
characters; {fields} are plain names filled by H.devices.log(dev, name, tone, **fields)."""
DONE = {
    ("demo", "still"): "The grip lets go of its count. Her fingers open.",
    ("demo", "lift"): "The band swings up off her wrist.",
    ("demo", "free"): "She stands, a little unsteady, and flexes her hand.",
    ("demo", "rest"): "You hold her hand still a moment. The ache goes out of it.",
    ("demo", "salve"): "Cool gel, worked into the palm.",
    ("demo", "damp"): "The tick sinks to a soft pat.",
    ("demo", "cover"): "Bone creaks. The leaves of the spring lie open.",
    ("demo", "slip"): "The spring lets go all at once, with a long falling note.",
    ("demo", "wedge"): "The pendulum stops against the wedge and hangs there.",
    ("demo", "take"): "It is warm from the press, and smells of the sea.",
}
LOG = {("demo", "rest"): "{name} let her hand lie still"}
