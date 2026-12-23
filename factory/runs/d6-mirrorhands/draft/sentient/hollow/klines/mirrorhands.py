"""Her words at Mirror Hands: a weaver, a smith's daughter, a bone-setter, a fiddler - women who are good at something, and are
watching it be copied.  Pride is the way in and the way out: each knows her trade better than the thing that is learning it.
(plain, strong): the strong one swears, or says what she would not say aloud; the plain one is a line of its own."""

LINES = {
    "mirrorhands.enter": [
        ("Glass sleeves. Whose hands were in here before mine?", "Glass sleeves. Whose bloody hands were in here before mine?"),
        ("There's no work on this bench. What am I meant to be making?", "There's no work on this bench. What the hell am I meant to be making?"),
        ("Threads, fine as hair, all leaning toward my fingers. No. No.", "Threads, fine as hair, all leaning toward my fingers. Gods, no."),
        ("It wants my hands. Twenty years I've been teaching these hands.", "It wants my hands. Twenty damned years I've been teaching these hands."),
        ("I'll sit. I won't show you anything.", "I'll sit, damn you. I won't show you a thing."),
    ],
    "mirrorhands.perform": [
        ("Over, under, beat. There's no cloth, and my hands don't care.", "Over, under, beat. There's no damned cloth, and my hands don't care."),
        ("My mother taught me this at a kitchen table. Not for you.", "My mother taught me this at a kitchen table. Not for you, you glass bastard."),
        ("They go on by themselves. Hands are like dogs. They know the road.", "They go on by themselves. Hands are like dogs, the fool things. They know the road."),
        ("You're holding it wrong. No, slower. Why am I teaching it?", "You're holding it wrong. Slower. Why in hell's name am I teaching it?"),
        ("In {town} they paid for this work. They paid, and said thank you.", "In {town} they paid for this. Paid, and said thank you, you thieving thing."),
        ("Good work is good work. Let me have that much.", "Good work is good work. Let me have that much, damn it."),
    ],
    "mirrorhands.spoil": [
        ("That's not how the knot goes. You'll find that out.", "That's not how the bloody knot goes. You'll find that out."),
        ("Learn this one, then. My worst apprentice did it just so.", "Learn this one, you bastard. My worst apprentice did it just so."),
        ("Every tenth stroke, a little to the left. Nobody ever looks.", "Every tenth stroke, a little to the left. The fools never look."),
        ("Copy it, go on. It falls to pieces on the third day.", "Copy it, go on. It falls to bloody pieces on the third day."),
        ("I can do it badly better than you can do it well.", "I can do it badly better than you'll ever do it well, damn you."),
    ],
    "mirrorhands.tire": [
        ("My wrists. I'd have put the tools down an hour ago.", "My wrists. I'd have put the damned tools down an hour ago."),
        ("Even the master let us rest at noon.", "Even that old bastard of a master let us rest at noon."),
        ("I can't feel the little finger. That one does the fine work.", "Hell. I can't feel the little finger. That one does the fine work."),
        ("Slow down, hands. Nobody's waiting for this. Nobody.", "Slow down, hands. Nobody's bloody waiting for this. Nobody."),
    ],
    "mirrorhands.watch": [
        ("Those looms out there. They turn the thread the way I do.", "Those looms out there. Gods, they turn the thread the way I do."),
        ("It's half a breath behind me. Look. Now it isn't.", "It's half a breath behind me. Look. Hell, now it isn't."),
        ("The women at the looms look at me. I would, too.", "The women at the looms look at me. Damn it, I would, too."),
        ("When the wheel is full a tall one comes. Then it starts again.", "When the wheel is full one of those tall bastards comes. Then it starts again."),
        ("It shows me my own hands. I never knew I did that with my thumb.", "It shows me my own damned hands. I never knew I did that with my thumb."),
    ],
    "mirrorhands.despair": [
        ("When it has all of it, what will I be for?", "When it has all of it, what the hell will I be for?"),
        ("{kin} used to know my work across a market. Now anyone's is mine.", "{kin} knew my work across a market. Now any damned thing's is mine."),
        ("I made one good thing in my life, and it was how I make things.", "I made one good thing in my whole damned life. It was how I make things."),
        ("Take the hands, then. They've gone over to you anyway.", "Take the bloody hands, then. They've gone over to you anyway."),
    ],
    # ---- what the machine, and the player, do
    "mirrorhands.taken": [
        ("That's my turn of the wrist. On a wheel. That's mine.", "That's my turn of the wrist, on a bloody wheel. That's mine."),
        ("It did the hard part without me. Did you see? It did it alone.", "Gods. It did the hard part without me. Did you see that?"),
        ("They took the craft out of my hands and I watched them do it.", "They took the craft out of my hands and I sat there, damn me, and watched."),
        ("Give that back. You don't even know what it's for!", "Give that back, you thief! You don't even know what it's for!"),
    ],
    "mirrorhands.eased": [
        ("Oh. They've stopped. Look, they're only hands.", "Oh, thank every god. They've stopped. They're only hands."),
        ("Let me just hold them a moment. One in the other. There.", "Let me just hold the damned things a moment. One in the other. There."),
        ("They're still going a little. Like when you come off a boat.", "They're still going, damn them. Like when you come off a boat."),
        ("Was that you? Whoever you are, that was kindly done.", "Was that you? Hell, whoever you are, that was kindly done."),
    ],
    "mirrorhands.undone": [
        ("It's running backwards! It's giving it back!", "It's running backwards! Ha! Spit it out, you bastard!"),
        ("All that winding, gone to fluff. What a shame.", "All that winding, gone to fluff. What a bloody shame."),
        ("It's forgotten me. Oh, that's lovely. Forget me.", "It's forgotten me. Gods, that's lovely. Forget me."),
        ("I've picked out a day's bad weaving before. Never enjoyed it so much.", "I've picked out bad weaving before. Never enjoyed it so damned much."),
    ],
}

# what she does NOT say (the R card shows them)
THOUGHTS = {
    "mirrorhands.enter": ["The bench is worn. Two hollows, where elbows go.", "They asked what I was good at. I should have lied.",
                          "Keep your thumbs in. It hasn't seen your thumbs."],
    "mirrorhands.perform": ["That was a good one. Damn it, that was a good one.", "If I think of the cloth I can nearly see it.",
                            "Whoever uses this will never know my name."],
    "mirrorhands.spoil": ["Not too wrong. Wrong like a tired woman, not like a clever one.", "Somewhere a loom is going to jam and it will be my doing.",
                          "Look bored, {first}. Look bored and sorry."],
    "mirrorhands.tire": ["Rub the wrist when it isn't looking. It's always looking.", "I used to stop when the light went. There's no light to go.",
                         "Left hand's carrying the right. Good old left."],
    "mirrorhands.watch": ["Count how long till the wheel is full. Remember it.", "The threads like the left hand better.",
                          "One of those looms is mine now. I can tell which."],
    "mirrorhands.despair": ["I can't tell if I'm moving them or they are.", "Nobody will ever need to ask me how.", "It'll still be doing this when I'm gone."],
    "mirrorhands.taken": ["It even has the bad habit. The one I got scolded for.", "So that's all it was. It fits on a wheel.",
                          "There's more. It doesn't know there's more. Say nothing."],
    "mirrorhands.eased": ["My hands are cold. They're mine and they're cold.", "Somebody touched that machine and it wasn't one of them.",
                          "Don't cry. They'll think it's the hands."],
    "mirrorhands.undone": ["An hour of me, back where it belongs.", "They'll want it again tomorrow. Let them want.",
                           "Don't smile. Don't. All right, a little."],
}

PERSONA = ("You sit on a bone bench in the Atelier of Hands with your forearms resting in two long sleeves of glass, over your own sleeves. Fine "
           "filaments lie along your fingers and follow every motion. Nothing grips you, but your hands make the motions of your trade on empty "
           "air almost without you, and beside you a reel winds up what they do. When it is full one of the tall ones cranks it into the looms "
           "you can see through the dark glass, and the looms begin to work the way you work. You can do the work truly, or do it subtly wrong, "
           "so that what they take from you is false. You are proud of your trade. Your wrists ache. You can speak, and look, and count.")

WORDS = {
    "perform": "working at her trade on empty air", "spoil": "teaching it the wrong knot, with a straight face",
    "tire": "slowing, her wrists aching", "watch": "watching the looms work with her hands", "despair": "grieving over her own hands",
}
PAINS = "my wrists, and a craft that is being taken out of them"

DONE = {
    ("mirrorhands", "rest"): "The sleeves draw back. Her hands find each other in her lap.",
    ("mirrorhands", "warm"): "The glass clouds, then clears. Her shoulders come down a little.",
    ("mirrorhands", "scramble"): "The reel runs backwards. An hour of her comes off it as fluff.",
    ("mirrorhands", "sleeves"): "The sleeves slide back along their rails. Her arms are clear.",
    ("mirrorhands", "free"): "She pulls her hands in against herself, and stands.",
    ("mirrorhands", "spool"): "It is warm, and weighs nothing. Somebody's whole trade.",
}
LOG = {
    ("mirrorhands", "pattern"): "Taken: {skill}. Spool cut. Source may continue.",
    ("mirrorhands", "spoiled"): "A spoiled pattern. Loom faulted. Source reported willing. Error not located.",
    ("mirrorhands", "install"): "{name}'s hands cranked into {n} machines.",
    ("mirrorhands", "rest"): "{name}: hands idle one hour. No order on file.",
}
