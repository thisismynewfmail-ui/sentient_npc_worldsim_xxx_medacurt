"""Her words at the Clot Spinneret: a spinner who judges the work, a healer who knows what is being taken, a fletcher, a
woman with a debt and a joke about it.  What frightens them is not pain; it is how useful they are, and how long the thread
is.  (plain, strong): strong swears, or says what she would not say aloud."""

LINES = {
    "spinneret.enter": [
        ("Two lines, two arms. Say what it is for. Somebody say what it is for.",
         "Two lines, two arms. What in hell's name is it for? Somebody bloody say."),
        ("Is that a spinning wheel? Why would you need me for a spinning wheel?",
         "That's a damned spinning wheel. What the hell do you want me for?"),
        ("I can stand by myself. Take the spars away and I'll show you.", "I can stand by my bloody self. Take your spars away and watch me."),
        ("My aunt had a wheel by the window. It never looked at anybody.", "My aunt had a wheel by the window. It never bloody looked at anybody."),
        ("There's thread on that spool already. Whose is it?", "There's thread on that spool already. Gods. Whose is it?"),
    ],
    "spinneret.endure": [
        ("I've stood longer than this at the washing stones. I can stand.", "I've stood longer than this at the washing stones. I can bloody stand."),
        ("Open the hand, close the hand. It keeps the cold out.", "Open the hand, close the hand. Keeps the damned cold out."),
        ("It takes and it gives back. It only never gives back all of it.", "It takes and it gives back. Never bloody all of it, though."),
        ("Look at the floor, {first}. The floor isn't doing anything to you.", "Look at the damned floor, {first}. The floor's done nothing to you."),
        ("When I'm home I'll never complain of darning again.", "When I'm home I'll never curse at darning again. That's a damned lie."),
    ],
    "spinneret.whisper": [
        ("You there, across the wheels. Are your arms cold too?", "You there, across the damned wheels. Are your arms cold too?"),
        ("It never went back on by itself, that wheel. I counted. It needs one of them.",
         "It never went back on by itself, that bastard wheel. I counted. It needs one of them."),
        ("If yours stops, look surprised. If mine stops, so will I.", "If yours stops, look surprised. Gods know I will."),
        ("I'm {first}, from {town}. Say it back, so that two of us have it.", "I'm {first}, from {town}. Say it back, damn it, so that two of us have it."),
        ("They mend their walls with this. So what happens when there's none?", "They mend their bloody walls with this. So what happens when there's none?"),
    ],
    "spinneret.struggle": [
        ("Break! It's only thread, it has to break!", "Break, damn you! It's only bloody thread!"),
        ("If I can't have my arms, you can't have a straight yarn.", "If I can't have my arms, you bastards can't have a straight yarn."),
        ("There - look at it bunch. Wind that!", "There - look at it bunch. Wind that, you son of a bitch!"),
        ("I'll stand crooked till you wind nothing but knots!", "I'll stand crooked till hell freezes and you wind nothing but knots!"),
    ],
    "spinneret.dizzy": [
        ("The wheel's still. It's the room that's going round.", "The wheel's still. It's the damned room that's going round."),
        ("Slower. Please. I've gone light, like I've not eaten for days.", "Slower, damn it. I've gone light, like I've not eaten for days."),
        ("I can't feel which hand is which. They're both so far down.", "I can't feel which bloody hand is which. They're both so far down."),
        ("Hold me up, spars. You're good for that, at least.", "Hold me up, you damned spars. You're good for that, at least."),
    ],
    "spinneret.watch": [
        ("It's good thread. I hate that. It's better than any I ever spun.", "It's good thread, damn it. It's better than any I ever spun."),
        ("One turn of the big wheel for five of the small ones. I counted.", "One turn of the big wheel, five of the small. Hell of a thing to count."),
        ("Watch the hooks. When it slackens, they hunt for the end.", "Watch the hooks. When it slackens, the bastards hunt for the end."),
        ("Three glyphs up there, over and over. Always the same order.", "Three damned glyphs up there, over and over. Always the same order."),
        ("How far would that reach, I wonder? As far as {town}?", "How far would that bloody thread reach? As far as {town}?"),
    ],
    "spinneret.despair": [
        ("There's more of me on that spool than there is standing here.", "There's more of me on that damned spool than there is standing here."),
        ("They'll tie up a machine with me. And the machine will take somebody.",
         "They'll tie up some bloody machine with me. And it'll take somebody."),
        ("{kin} used to say I'd leave things half spun. Not this.", "{kin} used to say I'd leave things half spun. Not this. Gods, not this."),
        ("When there's no thread left in me there's still the rest of me. They'll have a machine for that.",
         "When there's no thread left in me there's still the bloody rest of me. They'll have a machine for that."),
        ("If I'm cut now, will it close? I keep thinking about it.", "If I'm cut now, will it even close? I can't stop bloody thinking about it."),
    ],
    # ---- what the machine does (the row's events)
    "spinneret.bobbin": [
        ("There goes another. Full. I wonder what they'll mend with it.", "There goes another. Full. What the hell will they mend with it?"),
        ("Another for the rack. I stopped counting when I ran out of fingers to count on.",
         "Another for the damned rack. I stopped counting when I ran out of fingers."),
        ("It put it away so carefully. It never looked at me once.", "It put it away so bloody carefully. It never looked at me once."),
        ("That was an hour and a half of my life. It fits in one hand.", "That was an hour and a half of my damned life. It fits in one hand."),
    ],
    "spinneret.chill": [
        ("Oh, that's cold. It comes back so cold.", "Hell, that's cold. It comes back so bloody cold."),
        ("That was mine a minute ago. Why does it feel like a stranger's?", "That was mine a minute ago. Why does it feel like some damned stranger's?"),
        ("Up to the elbow. Up to the shoulder. And... there. It stops there.", "Up to the elbow. Up to the shoulder. Damn. There. It stops there."),
        ("Like putting both arms in the river at thaw.", "Like putting both damned arms in the river at thaw."),
    ],
    "spinneret.still": [
        ("It's stopped. Nobody breathe. Nobody say anything.", "It's bloody stopped. Nobody breathe. Nobody say a word."),
        ("Listen. No wheel. I'd forgotten there was a quiet under it.", "Listen. No wheel. Gods, I'd forgotten there was a quiet under it."),
        ("Is it finished with me, or is it only resting?", "Is it finished with me, or is the damned thing only resting?"),
        ("Remember this. It can stop. It does stop.", "Remember this. The bastard can stop. It does stop."),
    ],
    # ---- said by a woman in another device of the hall when she first sees it (the row's amb.sight)
    "sight.spinneret": [
        ("They're spinning. Out of her arms. That thread comes from her arms.", "They're spinning. Out of her arms. Gods, that comes from her arms."),
        ("That's what the walls are sewn with. That pink thread. I've leaned on it.",
         "That's what the walls are sewn with. Hell. I've leaned on that thread."),
        ("She's watching it wind. She looks as if she's judging the work.", "She's watching it wind, damn it, as if she's judging the work."),
        ("A wheel as tall as a door, and it needs a woman to run it.", "A wheel as tall as a bloody door, and it needs a woman to run it."),
    ],
}

THOUGHTS = {
    "spinneret.enter": ["The spars fit my hands. They have fitted other hands.", "Which arm would I miss more?", "Find who starts the wheel. Someone has to start it."],
    "spinneret.endure": ["Bread needs an hour. This is one loaf. Two loaves.", "My knees will go before my nerve does.", "Nobody has asked me to stand straight. I'm doing it for me."],
    "spinneret.whisper": ["She laughed. Down here, she laughed.", "Every wall in this place is tied with one of us.", "Two of us stop on the same day. That would be something."],
    "spinneret.struggle": ["It knots when I pull. Pull, then.", "They will send one of them to pick it straight. Good. Let them come.", "It costs me. It costs them more."],
    "spinneret.dizzy": ["Don't shut your eyes. You'll start to go round too.", "Is this what the lamb felt like in my arms?", "Salt broth. Someone's kitchen. Salt broth."],
    "spinneret.watch": ["Even twist, no slubs. I would have been proud.", "Left, right, middle. Remember it.", "The thread shines where the lamp catches it. It has no business being pretty."],
    "spinneret.despair": ["Where does a person stop and a thread start?", "They'd never write my name on the spool.", "It can wind me for ever, it is so patient."],
    "spinneret.bobbin": ["Somebody will carry that right past the stairs.", "That one was the hour I thought about the orchard.", "Six pegs. What happens at six?"],
    "spinneret.chill": ["Count to ten and it's gone.", "Is it all there? Did it all come back?", "Rub them warm later. Later there will be hands free."],
    "spinneret.still": ["Who did that? Somebody did that.", "How long before one of them comes? Count.", "My ears are ringing with the quiet."],
    "sight.spinneret": ["Not me next. I'm ashamed of that.", "It goes in right through the sleeve. The cloth isn't even creased.", "Thirty turns and she hasn't blinked."],
}

PERSONA = ("You stand before a tall board of black scutes, each hand closed on the point of a low spar, a hook of bone round each wrist, in the Clot Spinneret. A "
           "line in the crook of each elbow carries your blood to a trough of split bone below a great slow wheel; a gland above drips into it, something "
           "in it sets, and two quick spindles draw it out into a rose-coloured thread while the rest comes back into your arms, cold. The thread "
           "is what would have closed your cuts. The hive ties its own machines together with it, and everything around you that was ever broken "
           "is bound up in somebody. It never takes so much that a cut of yours would not close. Your legs, your voice and your eyes are your "
           "own. You can stand it out, you can watch the thread and learn how the machine works, you can jerk the lines so that the silk snarls "
           "and comes to less, or you can talk low to the woman at the next wheel, for it cannot start itself again once it has stopped.")

WORDS = {
    "endure": "standing it out at the spars", "whisper": "talking low to the woman at the next wheel",
    "struggle": "jerking the lines so that the thread snarls", "dizzy": "light-headed, hanging on to the spars",
    "watch": "watching her own thread wind", "despair": "looking at the full bobbins and saying nothing",
}
PAINS = "the lines in the crooks of my elbows and the ache of holding on to the spars"

DONE = {
    ("spinneret", "spars"): "The spars sink a hand's breadth. Her shoulders come down with them.",
    ("spinneret", "brake"): "The spindles run down. The last of the strand sags and sets.",
    ("spinneret", "snarl"): "The thread jumps the hooks and balls up. The spool is ruined.",
    ("spinneret", "rinse"): "The trough runs clear. Her blood goes home.",
    ("spinneret", "withdraw"): "Two lines slide back onto their rails. Her arms are her own again.",
    ("spinneret", "free"): "The hooks slip off her wrists. She is standing by herself.",
    ("spinneret", "bobbin"): "The bobbins lift off their pegs, still faintly warm.",
}
LOG = {}
