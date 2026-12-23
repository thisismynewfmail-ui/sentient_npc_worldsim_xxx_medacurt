"""klines/<key>.py, the panel's half: DONE {verb: what the player reads when it is done}, LOG {key: a telemetry line}.
One line each, at most 140 characters; {fields} are plain names filled by H.devices.log(dev, key, tone, **fields)."""
DONE = {
    "still": "The grip lets go of its count. Her fingers open.",
    "lift": "The band swings up off her wrist.",
    "free": "She stands, a little unsteady, and flexes her hand.",
    "rest": "You hold her hand still a moment. The ache goes out of it.",
    "salve": "Cool gel, worked into the palm.",
    "damp": "The tick sinks to a soft pat.",
    "cover": "Bone creaks. The leaves of the spring lie open.",
    "slip": "The spring lets go all at once, with a long falling note.",
    "wedge": "The pendulum stops against the wedge and hangs there.",
    "take": "It is warm from the press, and smells of the sea.",
}
LOG = {"rest": "{name} let her hand lie still"}
