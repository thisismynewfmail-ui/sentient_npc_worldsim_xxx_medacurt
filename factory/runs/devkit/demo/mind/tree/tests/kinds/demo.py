"""What is the Metronome Stall's alone (the handbook's made-up kind): how the per-kind runner brings on the words its own scenes do
not reach, and the kind's own checks of her mind.   tests/test_hollow_kind.py --kind demo --only U4,U-M,OWN"""


def _spoils(bed, her, t):
    """The cause, never the answer: she presses false beats until the machine's error crosses the line (st.err 0.5)."""
    her.pin(skew=1.0)


def _worn(bed, her, t):
    her.set(strain=0.9)


def _beside(bed, her, t, **both):
    """A woman on the next seat, seen where she really sits (the runner's own scenes show a fellow at 1.8 m; a bed has no
    eyes, so a percept is given by hand)."""
    if t == 0:
        bed.mate = bed.put("rested")
    for a, b in ((her, bed.mate), (bed.mate, her)):
        a.set(fear=0.05, anger=0.0, **both)
        a.n.percepts = [{"kind": "person", "id": b.nid, "dist": 1.2, "held": bed.dev["kind"], "taken": bed.hive["id"], "name": b.sm.get("name", b.nid)}]


def _talks(bed, her, t):
    _beside(bed, her, t, outgoing=0.9, kind=0.8)


def _in_time(bed, her, t):
    _beside(bed, her, t, disciplined=1.0, calm=0.0, pious=0.0, willpower=0.1, self_control=0.1, outgoing=0.0, kind=0.0, strain=0.9)
    if t % 21 == 5:                                 # (a word that comes by a clock longer than REACH's 90 s: the clock is moved)
        her.ah["chime_t"] = bed.now - 101.0


def _heard(bed, her, t):
    if t == 3:                                      # (the panel's way is ah["phrase_ev"] = "help"; the runner of 0173aa1 does not see that one)
        her.n.ahold_rt.setdefault("ev", []).append("phrase")


# an event word, a mode, an fx or "verb:<verb>": fn(bed, her, real seconds she has been in), called before every second of 90
REACH = {"catch": _spoils, "cramp": _worn, "whisper": _talks, "step": _in_time, "phrase": _heard}


def _factor(ctx, flag, read, secs=100.0):
    """What the device does with the flag at 1 over what it does at 0: the number of the row's `reads` (mind=False: the flag
    stays where it is pinned)."""
    got = []
    for v in (0.0, 1.0):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        her.pin(**{flag: v})
        bed.run(secs)
        got.append(read(her))
    return got[1] / got[0]


def checks(ctx):
    """Only what the runner cannot know from the row."""
    ctx.near("falter 1 against 0, her beats", _factor(ctx, "falter", lambda her: her.ah["beats"]), 0.5, rel=0.05)
    ctx.near("skew 1 against 0, how true the beat runs", _factor(ctx, "skew", lambda her: her.dev["st"]["sy"]), 0.2, rel=0.05)
    # out of the world no mind runs: the constant of mind.bg does the same
    bed = ctx.bed()
    her = bed.put("rested", out=True)
    s0 = her.med.get("strain", 0.0)
    bed.far(10 * ctx.GH)
    ctx.near("out of the world, her hands' strain in ten game hours", her.med["strain"] - s0, 10 * 0.03 * (1.0 - 0.5 * 0.15), rel=0.02)
    # a stand of hers is felt on the next seat, and costs her nothing
    bed = ctx.bed()
    a, b = bed.put("angry"), bed.put("rested")
    a.pin(skew=1.0)
    bed.run(90)
    ctx.check("catch" in a.events and "catch" in b.events, "every seat feels it when the machine catches her at it once the error has gathered (%s; st.err %.2f)" % (", ".join(sorted(set(a.events))), a.dev["st"]["err"]))
    ctx.check(not a.body.unconscious and a.body.energy > 0.3, "refusing costs her nothing: she is awake and rested")
    ctx.check(a.memories and any("pressed false" in m for m in a.memories), "and she will tell of it at home")
    return ctx.results
