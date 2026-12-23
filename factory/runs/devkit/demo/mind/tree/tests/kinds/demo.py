"""What is the Metronome Stall's alone (the handbook's made-up kind): how the per-kind runner brings on what its own scenes do
not reach, and the kind's own checks of her mind.  tests/test_hollow_kind.py --kind demo --only U4,U-W,U-M,own"""


def _spoils(bed, her, t):
    """She presses false beats until the machine catches her at it (st.err crosses 0.5): twenty-odd seconds of a full flag."""
    her.pin(skew=1.0)


def _worn(bed, her, t):
    her.set(strain=0.9)


REACH = {"catch": _spoils, "cramp": _worn}          # name of the event word (or mode, fx, "verb:<verb>"): fn(bed, her, seconds in)


def checks(ctx):
    """[(ok, what)]: only what the runner cannot know from the row."""
    out = []
    bed = ctx.bed()
    a, b = bed.put("rested"), bed.put("rested")
    a.pin(skew=1.0)
    bed.run(40)
    out.append((a.dev["st"]["sy"] < 0.7, "one woman's false beats are heard in the whole hall's rhythm (sy %.2f)" % a.dev["st"]["sy"]))
    out.append(("catch" in a.events, "the machine catches her at it once the error has gathered"))
    out.append((not a.body.unconscious and a.body.energy > 0.3, "refusing costs her nothing: she is awake and rested"))
    return out
