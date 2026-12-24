"""Her words before the Mimic Glass (economy_minds.md 7.7, controls.md 4.1.9): somebody polite behind dark glass asks after her
town in her town's own way of speaking, and every look she gives it is kept.  She may be lonely enough to answer, clever enough to
say nothing with her face, or bold enough to teach it wrong.  (plain, strong) pairs; nothing here is about her body."""

LINES = {
    "mimic.enter": [
        ("A chair and a mirror. And somebody sitting on the other side of it.", "A chair and a mirror. And some bastard sitting on the other side of it."),
        ("That isn't my reflection. It blinked after I did.", "That isn't my reflection. Gods, it blinked after I did."),
        ("All these threads, and none of them touching me. What are they waiting for?", "All these damned threads and none of them touching me. What are they waiting for?"),
        ("You've a kind face. I don't believe it for a moment.", "You've a kind face. I don't believe a bloody inch of it."),
        ("Who are you? No. Who are you wearing?", "Who are you? No. Who in hell are you wearing?"),
    ],
    "mimic.answer": [
        ("Yes, the market's on the green. Third day of the week. Why do you ask?", "Yes, the market's on the green. Third day. What the hell is it to you?"),
        ("You say {town} the way we say it. Nobody else says it like that.", "You say {town} the way we say it. How in the gods' name do you know that?"),
        ("My {rel}? No. We'll talk about the weather, you and I.", "My {rel}? No. We'll talk about the bloody weather, you and I."),
        ("I shouldn't be talking to you. It's only that it's been so quiet.", "I shouldn't be talking to you. Damn it, it's only that it's been so quiet."),
        ("We don't say 'good evening, neighbour'. We just nod. There, like that.", "Nobody says 'good evening, neighbour'. We just bloody nod. There. Like that."),
        ("You laugh in the wrong place. She's telling you the roof fell in.", "You laugh in the wrong damned place. She's telling you the roof fell in."),
    ],
    "mimic.blank": [
        ("Ask what you like. You'll get a wall.", "Ask what you bloody like. You'll get a wall."),
        ("I played cards with my uncles for ten years. Read this.", "I played cards with my uncles for ten years. Read this, you bastard."),
        ("Nothing. My face is a plate. My face is a clean plate.", "Nothing. My face is a plate. A clean damned plate."),
        ("Those threads have stopped moving. Good.", "Those threads have stopped dead. Good. Choke on it."),
        ("You can have my voice. You can't have what goes with it.", "You can have my voice. The rest you can whistle for, damn you."),
    ],
    "mimic.spoil": [
        ("Oh, how sad for you. Look, I'm beaming.", "Oh, how damned sad for you. Look, I'm beaming."),
        ("This is how we say thank you. Teeth first. Remember that.", "This is how we say thank you. Teeth first. Remember that, you clever bastard."),
        ("When somebody dies we wink. Everyone knows that.", "When somebody dies we wink. Every damned soul knows that."),
        ("Go and pull that face at the baker. Go on. I'd pay to see it.", "Go and pull that face at the baker. Go on. I'd pay good bloody money."),
        ("Eyebrows up for no, down for yes. You're learning so quickly.", "Eyebrows up for no, down for yes. Damn, you're learning so quickly."),
    ],
    "mimic.watch": [
        ("Half a second. It's always half a second behind.", "Half a second. The damned thing's always half a second behind."),
        ("It doesn't know what to do with its hands. Look.", "It doesn't know what the hell to do with its hands. Look."),
        ("The threads run up over the top. So that's where I'm going.", "The threads run up over the top. So that's where the hell I'm going."),
        ("Clack. That's another slate. That's another of me in the rack.", "Clack. That's another damned slate. Another of me in the rack."),
        ("It smiles with the mouth and forgets the eyes.", "It smiles with the mouth and forgets the bloody eyes."),
        ("Every time I turn my head that drum up there turns too.", "Every time I turn my head that damned drum turns too."),
    ],
    "mimic.endure": [
        ("I'll look at my hands. There's nothing to learn from hands.", "I'll look at my hands. Learn something from those, damn you."),
        ("Two hours. A sermon's longer.", "Two hours. I've sat through longer bloody sermons."),
        ("Talk away. I had an aunt like you.", "Talk away. I had an aunt like you, gods rot her."),
        ("Nobody's hurting me. Somebody's only looking. I can sit through looking.", "Nobody's hurting me. Some bastard's only looking. I can sit through looking."),
    ],
    # ---- what the glass does (the row's events)
    "mimic.reel": [
        ("That's my smile. It's walking off with my smile.", "That's my smile. The bastard's walking off with my smile."),
        ("You'll knock on somebody's door with that. Won't you?", "You'll knock on some poor soul's door with that. Won't you, damn you?"),
        ("Give that back. It isn't yours to wear.", "Give that back. It isn't yours to bloody wear."),
        ("If anyone at home sees that face, it isn't me. Do you hear? It isn't me.", "If anyone at home sees that face it isn't me. Gods, let them know it isn't me."),
    ],
    "mimic.greet": [
        ("What did you say? That's how we say it. That's how we say it at home.", "What did you say? Gods. That's how we say it at home."),
        ("You've got the greeting right. Who taught you the greeting?", "You've got the greeting right. Who the hell taught you the greeting?"),
        ("Don't. Don't you speak to me in that voice.", "Don't. Don't you bloody dare speak to me in that voice."),
        ("Good evening yourself. There, now you've had one word from me.", "Good evening yourself, damn you. There. Now you've had one word from me."),
    ],
    "mimic.mirror": [
        ("Stop that. I frown and it frowns.", "Stop that. I frown and the damned thing frowns."),
        ("My mother does that with her mouth. So do I. So does it, now.", "My mother does that with her mouth. So do I. Gods, now so does it."),
        ("I only scratched my nose with my shoulder. It's doing it too.", "I only scratched my nose on my shoulder. Hell, it's doing it too."),
        ("It got the eyebrow. It took it an hour, but it got the eyebrow.", "It got the bloody eyebrow. Took it an hour, but it got it."),
    ],
    "mimic.phrase": [
        ("That's a real voice. It shakes in the right places.", "That's a real voice. Gods, it shakes in all the right places."),
        ("Say something only we would know. Please.", "Say something only we would know. Please, damn it."),
        ("You, out there. Don't trust a face you know. Not today.", "You, out there. Don't trust a damned face you know. Not today."),
        ("I heard you. I'm not going to smile about it. They'd keep it.", "I heard you. I won't bloody smile about it. They'd keep it."),
    ],
    # ---- said by a woman in another device of the hall when she first sees it (the row's amb.sight)
    "sight.mimic": [
        ("She's talking to a mirror. No. The mirror's talking to her.", "She's talking to a mirror. Hell. The mirror's talking to her."),
        ("There's a man behind that glass. His face is getting better.", "There's a man behind that glass. Gods, his face is getting better."),
        ("Don't answer it! Whatever it asks you, don't answer it!", "Don't bloody answer it! Whatever it asks, don't answer it!"),
        ("It nodded just as she nodded. I saw it.", "It nodded just as she nodded. I bloody well saw it."),
    ],
}

THOUGHTS = {
    "mimic.enter": ["It's sat where a guest would sit.", "Dark glass. I can see the lamp in it, and me, and somebody.", "Don't look frightened. It wants to know how that looks.", "Whose face did it have on before mine?"],
    "mimic.answer": ["It's the first person who's asked how I am. It isn't a person.", "I'll give it the weather. The weather's no use to anyone.", "Did I just tell it which door we leave open?"],
    "mimic.blank": ["Count the threads. Count them with nothing on your face.", "It's asking about the dog. Don't think about the dog.", "My cheeks ache from doing nothing."],
    "mimic.spoil": ["Somebody at a door will see that grin and shut it.", "Don't laugh. If you laugh it gets a true one.", "Let it learn this one. Let it learn this one well."],
    "mimic.watch": ["It's late by less than it was.", "The threads, the drum, the press, the rack. That's all there is to it.", "It never looks at the lamp. A person would."],
    "mimic.endure": ["Let it look. I've been looked at by worse.", "Think of a field. A plain field, nobody in it.", "When it stops asking, I'll know the time."],
    "mimic.reel": ["Who will it smile at first?", "I hope they've a dog. Dogs know.", "I made that face at a wedding once."],
    "mimic.greet": ["Somebody taught it that. Somebody from home sat here.", "It almost worked.", "I'd have opened the door to that voice."],
    "mimic.mirror": ["I never knew I did that.", "It's practising.", "Is that what I look like when I'm lying?"],
    "mimic.phrase": ["That one breathed before it spoke.", "They came. Keep your face still. They came.", "Hold on to that voice. It can't do that one."],
    "sight.mimic": ["Which of them moved first?", "I've seen that man. No. I've seen that face.", "She looks so lonely. That's how it gets you."],
}

PERSONA = ("You sit upright in a bone chair before a Mimic Glass, your forearms cuffed along the rests. Behind a tall oval of dark glass sits "
           "someone with a kind human face who talks to you the way they talk in your own town, and asks after ordinary things: the market, the "
           "well, who bakes on feast days. A veil of fine threads hangs a hand's breadth from your face and never touches you; it stirs when "
           "your face stirs. The face in the glass copies yours a moment late. You have understood, or nearly, that it is learning to pass for "
           "one of you. You can answer, you can keep your face empty, or you can give it the wrong faces on purpose. Nothing here hurts. That is "
           "the worst of it.")

WORDS = {
    "answer": "answering the voice behind the glass", "blank": "keeping her face empty", "spoil": "making the wrong faces on purpose",
    "watch": "studying the face that copies hers", "endure": "sitting it out before the glass",
}
PAINS = "that thing behind the glass, wearing my face half a second late"

DONE = {
    ("mimic", "cover"): "The shutter slides across the glass. The veil stops stirring.",
    ("mimic", "wipe"): "The spiral on the drum goes dark, and the faces go out on the slates.",
    ("mimic", "veil"): "The threads draw up over the crown of the glass.",
    ("mimic", "speak"): "She turns her head to you, away from the glass.",
    ("mimic", "tap"): "She heard it. Her face tells the glass nothing.",
}
LOG = {
    ("mimic", "reel"): "A reel for {mask}",
    ("mimic", "spoiled"): "{name} spoiled the reel",
}
