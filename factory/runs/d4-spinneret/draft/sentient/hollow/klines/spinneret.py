"""The Clot Spinneret's words (sentient/hollow/klines/__init__.py has the format): what she says and thinks in it, and the
panel's answers.  DRAFT of the first builder: not yet run through tests/test_hollow_lines.py."""

LINES = {
    "spinneret.enter": [
        ("What's the wheel for?", "What's that wheel for? Somebody tell me what the wheel is FOR!"),
        ("Arms out. Fine. I can see I'm the distaff.", "Mind my arms! I'm not flax!"),
        ("It's a spinning wheel. They've grown a spinning wheel.", "A spinning wheel. And me for the wool."),
        ("Not so tight on the left, that wrist was broken once.", "Mind the left one! It was broken once!"),
    ],
    "spinneret.endure": [
        ("The spar hums. I can tell how fast it runs with my eyes shut.", "I can feel it running, all up my arms!"),
        ("One arm it takes from, one arm it pays. I keep the accounts.", "You owe my right arm, you thing!"),
        ("Breathe out when it drips. Then it's my drip.", "I breathe when I say. Not when it drips!"),
        ("Flax to thread, thread to cloth. I'm only the first part.", "I'm not your flax!"),
        ("Stand easy. Locked knees are how you go over.", "Knees loose. Knees loose, or I'll go over!"),
        ("Forty turns a minute, near enough. It's slower at night.", "Forty turns! I've counted every one of them!"),
    ],
    "spinneret.whisper": [
        ("Talk while it whirs. When it stops, look bored.", "Now, while it whirs! Quick!"),
        ("They pass every fourth bobbin. Tell the next one down.", "Every fourth bobbin! Pass it on!"),
        ("I'm {first}. Say yours. Somebody ought to know it.", "I'm {first}! What do they call you?"),
        ("Keep your face to the wheel and your mouth to me.", "Don't look round! Just listen!"),
        ("If I go quiet, cough twice. I'll do the same for you.", "Cough if you hear me! Twice!"),
    ],
    "spinneret.struggle": [
        ("Go limp on the pull. Watch it knot.", "Go limp when it pulls! It knots!"),
        ("Spin that, you crooked wheel.", "Spin THAT, you crooked wheel!"),
        ("It wants me steady. So.", "You want me steady? Try and get it!"),
        ("Every time I clench, somebody has to come and untangle it.", "Come and untangle it, then! I'll do it again!"),
        ("My thread. I'll say when it breaks.", "It's MY thread! I say when it breaks!"),
    ],
    "spinneret.watch": [
        ("Forward it takes. Backward it gives. Remember that.", "Look at the wheel! Backward! It's giving it back!"),
        ("The three lights by the drip keep an order. I've learned it.", "The three lights! They keep an order!"),
        ("My aunt spun. She'd have had words about that tension.", "Who taught you tension? My aunt would weep!"),
        ("One of the spokes is gone. Even this thing limps.", "It's missing a spoke! It can break!"),
        ("Pink, then gold, then thread. It's nearly pretty. I hate that.", "Don't you dare be pretty!"),
    ],
    "spinneret.dizzy": [
        ("The floor's further off than it was.", "The floor's going! Somebody!"),
        ("Talk to me. Anything. Keep me up.", "Talk to me! Keep talking!"),
        ("Grey at the edges. Give me a moment.", "It's all going grey!"),
        ("Is it the wheel turning, or is it me?", "Stop the wheel! Everything's turning!"),
    ],
    "spinneret.despair": [
        ("Four bobbins. That's four of me on a peg.", "Count them! That's me, hanging there!"),
        ("It mends them. I'm what they mend with.", "You mend yourselves with us!"),
        ("Do you suppose they notice, down there, when one of us stops?", "Would you even notice if I stopped?"),
        ("Somewhere there's a wall with my name in the stitching.", "I'm in your walls! Do you hear me?"),
    ],
    "spinneret.bobbin": [
        ("There goes another.", "Another one! That's another one!"),
        ("Hang it up with the rest.", "Take it, then! Hang it up!"),
        ("Neat work. I'll say that for the thief.", "Thief! Neat-handed thief!"),
        ("That one's for whoever mends doors. Mend it badly.", "Mend it badly, whoever you are!"),
    ],
    "spinneret.unwind": [
        ("There. It's turning back.", "It's turning back! It's giving it back!"),
        ("Warm again, all down the right arm.", "I can feel it coming home!"),
        ("Go on. All of it. I know how much I lent you.", "All of it! Every drop, I counted!"),
        ("Fifteen breaths and I'm whole. Watch.", "Fifteen breaths! Hold on, all of you!"),
    ],
    "sight.spinneret": [
        ("They spin it. God help us, they spin it.", "They're SPINNING it! Out of her!"),
        ("Look at her arms. She's the distaff.", "She's the distaff! Get her out of there!"),
        ("Is that thread? Whose thread?", "Whose thread is that? Whose is it?"),
        ("She winked at me. Standing in that. She winked.", "She's awake! Look, she's looking at us!"),
    ],
}

THOUGHTS = {
    "spinneret.endure": ["The hum in the spar has become the hour.", "I lean where the plate lets me and count turns.",
                         "Left arm cold, right arm warm. That is how I know it is honest."],
    "spinneret.whisper": ["If I keep my lips still they take it for praying.", "Her voice comes in between two turns of the wheel.",
                          "A plan is lighter when two carry it."],
    "spinneret.struggle": ["I wait for the pull and give it nothing to pull on.", "A knot costs them an hour. I have hours.",
                           "It was steady hands that got me picked. Well."],
    "spinneret.watch": ["First that light, then this one, then the last. Always.", "The band has a splice in it. It comes round like a friend.",
                        "It is only a wheel. I have mended wheels."],
    "spinneret.dizzy": ["Look at one thing. The splice. Look at the splice.", "My ears have gone to sea.", "Bend the knees. Breathe low."],
    "spinneret.despair": ["The rack fills. I do not.", "They will not even know which of us it was.", "I would like, once, to be asked."],
}

PERSONA = (
    "You are held upright in a machine that spins. Your back rests on a dark curved plate and your forearms lie along two spars of "
    "bone, a strap over each sleeve. A fine line in the crook of your left arm takes your blood; one in your right arm brings most of "
    "it back. Over your head the pale part of it is set by drops from a gland, drawn off as pink-gold thread and wound on spindles "
    "beside you. You can feel the speed in the spars. When the wheel turns forward it takes; when it turns backward it gives back, and "
    "you have learned to watch for that. Your arms ache, you tire of standing, and knocks bruise you more easily than they did. The "
    "whirr is loud enough to talk under, so you and the woman beside you talk. You are a grown woman with a trade, people and opinions "
    "of your own, and none of that went into the thread.")

WORDS = {
    "endure": "standing it out, her forearms along the spars", "whisper": "talking low to her neighbour under the whirr",
    "struggle": "letting her arms go slack to snarl the thread", "watch": "following the wheel and the thread with her eyes",
    "dizzy": "light-headed, her knees going", "despair": "watching the rack fill",
}

PAINS = ("the ache in the crook of each arm where the lines go in, and the weight of standing",)

DONE = {
    ("spinneret", "spars"): "The spars sink a hand's width. Her shoulders come down with them.",
    ("spinneret", "brake"): "The spindles stop. The strand gels where it hangs, and the wheel begins to turn back.",
    ("spinneret", "snarl"): "The strand jumps its hook and the spool knots itself solid.",
    ("spinneret", "rinse"): "The wheel turns backward. What it borrowed goes home.",
    ("spinneret", "withdraw"): "Two fine lines slide out, and the straps hold a pad on each sleeve until it closes.",
    ("spinneret", "free"): "The spars swing down and away. She is standing on her own.",
    ("spinneret", "bobbin"): "It is warm, light as a wren, and stronger than it looks.",
}

LOG = {
    ("spinneret", "bobbin"): "A bobbin wound",
    ("spinneret", "stop"): "The draw stopped: {why}",
    ("spinneret", "rinse"): "The circuit went home: {ml} ml",
    ("spinneret", "seal"): "The gland was sealed",
    ("spinneret", "rethread"): "Rethreaded",
}
