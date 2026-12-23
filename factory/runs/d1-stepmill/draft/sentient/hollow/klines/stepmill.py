# FIRST DRAFT, NEVER LOADED OR RUN. To check: tests/test_hollow_lines.py, test_hollow_words.py, the loader's key rules
# (keys only stepmill.*, stair.*, sight.stepmill), >= 4 unique pairs and >= 3 thoughts a key, <= 110 characters a line.
"""The Endless Stair's words: what the climbers say, think and answer (klines/__init__.py; economy_minds.md 7.7: `stair`)."""

LINES = {
    "stair.enter": [
        ("Steps. Only steps. Where do they go?", "It turns. Under me, it turns!"),
        ("My feet are walking. I did not tell them to.", "Stop my feet! They are not listening to me!"),
        ("Who is there? I can hear someone climbing.", "You, behind the bone! Is there a top?"),
        ("There is a rail. Hold the rail.", "Do not let go. Do not let go of the rail."),
    ],
    "stair.climb": [
        ("...step... step... step...", "...eight hundred... and one... and two..."),
        ("Left. Right. My mother's hill was steeper.", "I climbed worse with a full basket. I did."),
        ("...the mill at home turned like this...", "So this is what the ox knew."),
        ("If I count, it is only counting.", "...nine hundred... I will not lose the number..."),
        ("Somewhere this turns something.", "Every step I take, something of theirs moves."),
    ],
    "stair.resist": [
        ("No. I will be heavy.", "Let it carry me down, then. I will not climb."),
        ("These are my legs.", "They are my legs! Mine!"),
        ("Stand still. Stand. Still.", "Break, you wretched wheel. Break!"),
        ("Not for them. Not one more.", "Climb it yourselves!"),
    ],
    "stair.stumble": [
        ("Ah - the step -", "I missed it - hold on, hold on -"),
        ("My foot was not there.", "It does not wait for me!"),
        ("The rail. I have the rail.", "Caught it. Caught it. Breathe."),
        ("Slower. Please, slower.", "I cannot find the step!"),
    ],
    "stair.slump": [
        ("It has stopped. Only mine has stopped.", "I am standing. I had forgotten standing."),
        ("They are carrying my share now.", "Forgive me. All of you. I am so tired."),
        ("Just until my knees come back.", "Do not start again. Not yet. Please."),
        ("I can hear five where there were six.", "The sixth was me."),
    ],
    "stair.knock": [
        ("Two knocks. Are you there?", "Knock back. Anyone. Knock back!"),
        ("Three for yes. Tell me your name.", "What do they call you, behind the bone?"),
        ("You drag your left foot. I know you by it.", "I would know your step in any street."),
        ("When I knock four, we stop together.", "Four knocks. All of us. Pass it on."),
    ],
    "stair.despair": [
        ("There is no top. I looked for one.", "It is the same step. It was always the same step."),
        ("...step...", "...let someone else count..."),
        ("I used to like stairs. A house with a loft.", "I will not see the loft again."),
        ("How far have I climbed? Home and back?", "I could have walked home by now."),
    ],
    "stair.pulse": [
        ("Ah! - Climbing. I am climbing.", "Stop! I am climbing, I am climbing!"),
        ("It knew. The moment I stood still, it knew.", "Get out of my head!"),
        ("White. Everything white. Then steps.", "I felt it think for me."),
        ("My feet are quicker than I am.", "They went without me. My own feet."),
    ],
    "sight.stepmill": [
        ("They are climbing. They are not getting anywhere.", "Six of them, on one wheel. Climbing nothing."),
        ("Listen. All those feet.", "None of them can see the others!"),
        ("That rod goes up through the roof. It is turning.", "The whole place runs on their legs!"),
        ("Someone knocked, just now. In there.", "They are knocking to each other!"),
    ],
}

THOUGHTS = {
    "stair.enter": ["The step sinks as I stand on it, so there is always another.", "I can hear breathing on both sides and see only bone.",
                    "The thing on my head decided to climb before I did."],
    "stair.climb": ["Nine to a breath. If I keep nine to a breath I can last.", "The one on my left limps. I match her, and it is easier.",
                    "I am a miller's stone with a name."],
    "stair.resist": ["If I am only weight, they must turn me themselves.", "It will come, the white pulse. Let it come once more.",
                     "I heard her stop, so I stopped."],
    "stair.stumble": ["One missed step, and the whole drum felt it.", "My hands knew before my feet did.", "Tired is a kind of edge."],
    "stair.slump": ["I should be ashamed how good it is to stand.", "The drum is louder when you are not in it.", "Five sets of feet. They are doing mine."],
    "stair.knock": ["Two knocks came back. I nearly wept.", "I do not know her face. I know her answer.", "Bone carries a knock well."],
    "stair.despair": ["A stair ought to end somewhere. It is all a stair is.", "I have stopped looking up.", "The number got away from me."],
    "stair.pulse": ["It does not hurt long. It hurts exactly long enough.", "Something in there is counting my steps too.", "Next time I will stop more slowly."],
}

PERSONA = ("You climb the Endless Stair: a long drum of paddle-steps that sinks under your feet as fast as you climb it. A crown of cold metal keeps your legs moving; "
           "your thoughts are still your own. Bone partitions stand on either side. You cannot see the others, but you hear them: you know them by their tread, and by the knocks "
           "they give on the bone. Your steps turn a shaft that runs up through the whole hive, and you have worked out that much by yourself. You speak in short pieces, between breaths, "
           "often losing and finding a count. You think of hills, mills, lofts and roads you have walked. You are tired, thirsty and stubborn in your own way.")

WORDS = {"climb": "climbing, counting under her breath", "resist": "standing heavy, letting the drum carry her down", "stumble": "catching the rail after a missed step",
         "slump": "standing on a still step, head low", "knock": "knocking on the bone between the stalls", "despair": "climbing without counting any more"}

PAINS = {"l_foot": "a sole worn sore on the steps", "r_foot": "a sole worn sore on the steps", "head": "the white ache the crown leaves"}

DONE = {
    ("stair", "stopstall"): "Her step stops under her. She stands, and looks at her own feet as if they had come back.",
    ("stair", "crown"): "The crown lets go. She blinks, and for the first time today she takes a step because she means to.",
    ("stair", "free"): "The rib swings aside. She climbs down backwards, one hand on the rail, not trusting the floor to be still.",
    ("stair", "jam"): "Something cracks in the gears and the long drum groans to a stop.",
    ("stair", "drum"): "The steps come slower. Along the stair the breathing changes.",
}

LOG = {
    ("stair", "cascade"): "Torque {t}: {what} stopped",
    ("stair", "slump"): "{name} slumped: her stall stopped",
    ("stair", "knock"): "Knocking in the partitions, stall {a} to stall {b}",
    ("stair", "jam"): "The drum stands still: a wedge in the gears",
}
