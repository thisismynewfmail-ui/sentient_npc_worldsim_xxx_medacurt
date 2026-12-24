"""Her words on the Grading Carousel: a woman weighed, pricked, startled and read by lamplight by something that never says what
it wants.  A salt merchant, an apothecary's clerk, a ropemaker, a schoolmistress: each has judged and been judged before, and none of
them by a wheel.  (plain, strong): the strong one swears, or says what she would keep to herself."""

LINES = {
    "carousel.enter": [
        ("Six arms folded up there like a spider at prayer. Which one is for me?", "Six arms folded up there like a damned spider at prayer. Which one's for me?"),
        ("They stood me on a scale. I've sold barley with more courtesy.", "They stood me on a bloody scale. I've sold barley with more courtesy."),
        ("The plate at my back is ribbed like a boat. Where does it sail?", "The plate at my back is ribbed like a boat. Where the hell does it sail?"),
        ("Five others, all facing out. We can't even see each other's faces.", "Five others, all facing out. The bastards won't even let us see each other's faces."),
        ("Is anyone going to ask my name? No? Then I'll say it. {full}.", "Nobody's going to ask my damned name? Then I'll say it. {full}."),
    ],
    "carousel.endure": [
        ("Six stops and a turn between. I've stood in longer lines for salt.", "Six stops and a turn between. I've stood in worse bloody lines for salt."),
        ("Hold the rail, bend the knees when it swings. There. Like a cart.", "Hold the rail, bend your damned knees when it swings. There. Like a cart."),
        ("Let it count. I know what I weigh. I know what I'm worth, too.", "Let it count. I know what I weigh, and I know what I'm bloody worth."),
        ("One more swing. Then one more. {town} wasn't built standing still.", "One more damned swing. Then one more. {town} wasn't built standing still."),
        ("Chin up. Whoever reads this will read that I stood straight.", "Chin up. Whoever reads this can read that I stood bloody straight."),
    ],
    "carousel.panic": [
        ("It's turning - it's turning again - somebody hold it!", "It's turning - gods, it's turning again - somebody hold the damned thing!"),
        ("What's behind me? There's something right behind me!", "What the hell's behind me? There's something right behind me!"),
        ("My hands - these won't open - why won't these open?", "My hands - these bloody things won't open - why won't they open?"),
        ("Not that arm! I saw what it did to her - not that one!", "Not that damned arm! I saw it with her - not that one!"),
        ("I can't see where it's taking me! Tell me where it goes!", "I can't see where the hell it's taking me! Tell me where it goes!"),
    ],
    "carousel.plead": [
        ("I can read, I can cook, I can keep accounts. Ask me! You only have to ask!", "I can read, cook, keep accounts. Ask me, damn you! You only have to ask!"),
        ("Weigh me again. You've got it wrong. I'm no use to you at all.", "Weigh me again. You've got it bloody wrong. I'm no use to you at all."),
        ("Send me the way you sent her. The tall one. Please. The same gate.", "Send me the way you sent her. The tall one. Gods, please. The same gate."),
        ("Is there a person at the end of this? May I speak to a person?", "Is there one bloody person at the end of this? Let me speak to a person!"),
        ("{kin} is ill at home. Put that in your ledger. Is there a line for that?", "{kin} is ill at home. Put that in your damned ledger. Got a line for that?"),
    ],
    "carousel.watch": [
        ("Thirty-six teeth on the ratchet. Three of them worn. Remember that.", "Thirty-six teeth on the ratchet, three worn to hell. Remember that."),
        ("The one before me went left. The one before her went down. Why?", "The one before me went left. The one before her, down. Why, damn it?"),
        ("It pauses between the horn and the bell. Always the same breath.", "It pauses between the horn and that bastard bell. Always the same breath."),
        ("When the shaft slows, one of them comes and leans on the bar. So.", "When the shaft slows, one of the brutes has to lean on the bar. Well, well."),
        ("Six gates. It hasn't used the far one since I came.", "Six gates, and it hasn't used that damned far one since I came."),
    ],
    "carousel.falter": [
        ("Oh, is that the bulb? I squeezed. That was me squeezing.", "Oh, was that the bulb? I bloody squeezed. That was me squeezing."),
        ("That's all the breath I have. Honestly. I was always a wheezer.", "That's all the damned breath I've got. Always was a wheezer."),
        ("My gran got out of every harvest with a limp. She had two good legs.", "My gran dodged every damned harvest with a limp. Two good legs, she had."),
        ("Which light did you want me to follow? This one? I do beg your pardon.", "Which bloody light? This one? Oh, I do beg your pardon."),
        ("Write it down. Feeble. Write it large.", "Write it down. Feeble as hell. Write it large."),
    ],
    "carousel.whisper": [
        ("Give me your hand, over the rail. There. It can weigh us both.", "Give me your hand, over the rail. There. Let the bastard weigh us both."),
        ("When the horn comes, breathe small. It believes whatever you tell it.", "When the horn comes, breathe small. The stupid thing believes you."),
        ("There's a bell next. Behind your head. Now you know, it can't have you.", "There's a bloody bell next, behind your head. Now you know. It can't have you."),
        ("I'm {first}. If they part us at the gates, I'm {first}, from {town}.", "I'm {first}. If the bastards part us at the gates, I'm {first}, from {town}."),
        ("Don't be strong for it. Be strong for later.", "Don't be strong for that damned thing. Be strong for later."),
    ],
    # ---- what the wheel does
    "carousel.weigh": [
        ("It dipped. It weighed me. Boots and all, I hope you noticed.", "It dipped. It bloody weighed me. Boots and all, I hope you noticed."),
        ("At the mill they'd at least tell you the number.", "At the mill they'd at least tell you the damned number."),
        ("Heavier than I look. That's stubbornness. Put that down.", "Heavier than I look. That's pure bloody stubbornness. Put that down."),
        ("What am I going for these days? By the pound?", "What the hell am I going for these days? By the pound?"),
    ],
    "carousel.lancet": [
        ("Ah - my fingertips. Five little bites. That's all? That's all.", "Ah - damn - my fingertips. Five little bites. That's all? That's all."),
        ("Look at that. Five threads and they all go up red.", "Look at that. Five threads, and every damned one goes up red."),
        ("You could have asked. I'd have said no, but you could have asked.", "You could have asked. I'd have said go to hell, but you could have asked."),
        ("I prick myself worse than that hemming a skirt.", "I do myself worse than that hemming a bloody skirt."),
    ],
    "carousel.horn": [
        ("It wants me to blow into it. What do I win?", "It wants me to blow into it. What the hell do I win?"),
        ("Breathe out. Longer. Longer. It isn't satisfied. Good.", "Breathe out. Longer. Longer. Greedy bastard. Not one breath more."),
        ("I used to sing in the choir at {town}. You're not getting that.", "I used to sing in the choir at {town}. You're bloody well not getting that."),
        ("Now the bulb. Squeeze. Yes, yes. It pushes back, did you know?", "Now the damned bulb. Squeeze. Yes, yes. It pushes back, did you know?"),
    ],
    "carousel.bell": [
        ("Who - oh. A bell. It was only a bell.", "Hell! Oh. A bell. It was only a bloody bell."),
        ("Don't - don't do that. Don't do that behind people.", "Don't bloody do that! Don't do that behind people!"),
        ("My heart's going like a mill. It's counting that, isn't it?", "My heart's going like a mill, damn it. It's counting that, isn't it?"),
        ("She warned me and I still jumped. Tell her I still jumped.", "She warned me and I still bloody jumped. Tell her I still jumped."),
    ],
    "carousel.pane": [
        ("Is that... that's my heart. Look at it go. Poor thing.", "Is that... gods, that's my heart. Look at it go. Poor thing."),
        ("I broke that arm when I was nine. See the line? It healed crooked.", "I broke that damned arm at nine. See the line? It healed crooked."),
        ("So that's what I look like to you. A lantern with bones in.", "So that's me, to you. A bloody lantern with bones in."),
        ("Nobody's ever seen that. Not {kin}. Not me. Put it out.", "Nobody's ever seen that. Not {kin}. Not me. Put the damned thing out."),
    ],
    "carousel.bander": [
        ("A bracelet. It has a little light in it. The light's me, I suppose.", "A bloody bracelet, with a little light in it. The light's me, I suppose."),
        ("It comes off. I tried. It comes off, and they put it on again.", "It comes off, damn it. I tried. It comes off and they put it back."),
        ("I had a bracelet from {kin}. It was a good deal prettier.", "I had a bracelet from {kin}. A damned sight prettier than this."),
        ("Somewhere a lamp just lit. I felt it. Isn't that a strange thing to feel?", "Somewhere a lamp just lit. I bloody felt it. Isn't that a strange thing to feel?"),
    ],
    "carousel.gate": [
        ("It's stopped asking. It's decided. Which gate? Somebody say which gate.", "It's stopped asking. It's bloody decided. Which gate? Somebody say!"),
        ("Six questions, and not one of them was who I am.", "Six damned questions, and not one of them was who I am."),
        ("Whatever it wrote, it's wrong about at least one of us.", "Whatever the hell it wrote, it's wrong about at least one of us."),
        ("So I'm a number now. I hope it's a hard one to divide.", "So I'm a number now. I hope it's a bastard to divide."),
    ],
    "carousel.still": [
        ("It's stopped. Nobody breathe. Who stopped it?", "It's bloody stopped. Nobody breathe. Who stopped it?"),
        ("Quiet. Listen. No teeth. It isn't turning.", "Quiet. Listen. No teeth. The damned thing isn't turning."),
        ("Someone's out there. Wheels don't stop for nothing.", "Someone's out there. Wheels don't bloody stop for nothing."),
        ("Thank you. Whoever you are. Even for a minute, thank you.", "Thank you. Whoever the hell you are. Even for a minute, thank you."),
    ],
    # ---- said by a woman elsewhere in the hall
    "sight.carousel": [
        ("I saw women turned on a wheel like beads.", "I saw women turned on a damned wheel like beads."),
        ("Six of them, back to back, and an arm for each. They were holding hands.", "Six of them, back to back, an arm for each. And holding hands, damn it all."),
        ("So that's what it did with me. I couldn't see it from up there.", "So that's what the thing did with me. Couldn't bloody see it from up there."),
        ("It clacks round like a clock that only knows six hours.", "It clacks round like some damned clock that only knows six hours."),
    ],
}

THOUGHTS = {
    "carousel.enter": ["There's a gap where the last one stood. Her heel marks are still in the dust.", "This rail is worn to a grip. Somebody held it like this before me. Hard.", "Don't look up at the arms.", "Six plates. Three of us are crying. I'm not going to be the fourth."],
    "carousel.endure": ["It doesn't hate me. That's the worst of it.", "I was judged at the fair once, for jam. Second prize.", "Knees soft. Eyes level. Let it go by."],
    "carousel.panic": ["Where's the floor going -", "It's behind me it's behind me it's behind me", "Small breaths. No. Any breaths."],
    "carousel.plead": ["Things that measure can be argued with. Can't they?", "If I'm useless, do they let you go? What do they do?", "Somebody built this. Somebody has a face."],
    "carousel.watch": ["Clack, clack, clack, and then the hiss. Seven beats.", "The strong ones went down the stairs. The quiet ones didn't.", "That bar moves the whole wheel. One bar."],
    "carousel.falter": ["Not too weak. Weak enough to be dull.", "Aunt Pell sold a lame horse as sound. I can sell a sound one lame.", "Let it write a stranger down and send her in my place.", "Too strong and they use you up. Too weak and... where do the too weak go?"],
    "carousel.whisper": ["Her fingers are freezing. So are mine.", "If two of us say it, it's a plan.", "I know her hand better than her face."],
    "carousel.weigh": ["I've lost some since the raid. It knows that before I do.", "Flour, wool, me.", "It sank a finger's breadth. That's all I come to."],
    "carousel.lancet": ["Five drops. I've given more to a rose bush.", "Don't watch the threads. Watch the gate.", "It'll know my blood before it knows my name.", "How many before me in that cup? Nobody wiped it."],
    "carousel.horn": ["Breathe like an old woman. Breathe like Gran.", "Cold rim. Smells of other people's fear.", "It would have liked my high C."],
    "carousel.bell": ["Everybody jumps. Everybody.", "It waited till I'd stopped waiting.", "It learned something just then. I wish I knew what."],
    "carousel.pane": ["There you are. You've been in there all this time.", "It beats faster when I look. Don't look.", "Crooked, but it healed."],
    "carousel.bander": ["It's light. It weighs less than the ring they took.", "If it goes out, will they think I'm gone?", "Soft as a cuff. I hate how soft it is."],
    "carousel.gate": ["Left, I think. The others went left.", "It will never know what I left out.", "Remember her: brown plait, from the ferry, holds on tight.", "Nobody says which gate is for the ones who read as nothing."],
    "carousel.still": ["Hold on to this quiet.", "One hand could do that. One hand out there.", "Even it can be made to wait."],
    "sight.carousel": ["None of them can see the arm coming.", "Somebody down there is squeezing back.", "I hope she breathes small."],
}

PERSONA = ("You stand on a weighing plate on a great black wheel, your back to a ribbed cradle-plate, soft cuffs holding your wrists at your "
           "sides and a low rail between you and the next woman. Five others stand round the wheel, all facing out. It turns in heavy clacking "
           "swings, and at each of six stops something unfolds from above and asks a question without words: a plate that weighs, a cup that "
           "takes five drops from your fingertips, a horn to breathe into and a bulb to squeeze, a bell rung behind your head, a pane of light "
           "that shows your bones and your beating heart, a clamp that closes a numbered band over your sleeve. Beyond the wheel are six "
           "gates. Whatever it learns decides which one you go through. You can answer true, or breathe shallow and squeeze feebly and be written down "
           "as less than you are. You can reach a hand over the rail, and warn the next one what is coming.")

WORDS = {
    "endure": "standing straight and letting it count", "panic": "panicking on the wheel", "plead": "arguing with the wheel",
    "watch": "learning which gate is for whom", "falter": "answering weaker than she is", "whisper": "warning the woman beside her",
}
PAINS = "the cuffs, the pricked fingertips, and that bell somewhere behind my head"

DONE = {
    ("carousel", "halt"): "The pawl drops at the next tooth. The arms fold.",
    ("carousel", "mute"): "The clapper hangs wrapped. It swings and says nothing.",
    ("carousel", "lock"): "The ratchet takes. The wheel leans into it and swings to rest.",
    ("carousel", "cuffs"): "Both cuffs fall open. She rubs her wrists.",
    ("carousel", "free"): "The treadle settles under her soles and she steps off it.",
    ("carousel", "cloud"): "The glyphs swim. The hive no longer trusts what it knew of her.",
    ("carousel", "jam"): "The ratchet bites the wedge and groans. Six empty plates stand still.",
    ("carousel", "band"): "A soft ring comes off the stack, its light still asleep.",
}
LOG = {
    ("carousel", "graded"): "{name} graded: bound for the {gate} gate",
    ("carousel", "startle"): "The bell behind {name}: she settled in {s} s",
    ("carousel", "stale"): "A ledger entry clouded",
    ("carousel", "handturn"): "Torque low: a Keeper turns the wheel",
    ("carousel", "halt"): "The wheel halted at {station}",
}
