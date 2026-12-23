"""Her words beside the Consoler (WP-D5.2).  She knows exactly what it is.  It is warm anyway.  A proud one, a frightened one
and one who thinks things through speak in every mode; (plain, strong): two full lines, the strong one with its teeth in."""

LINES = {
    "consoler.enter": [
        ("What is that? Why has it left me room to sit?", "What the hell is that? And why has it left me room to sit?"),
        ("It has no face. Please. Sit me anywhere else.", "It's got no bloody face. Please. Sit me anywhere else."),
        ("A bench. You drag me the length of this place, and it's a bench.", "A bench. You drag me the length of this pit for a damned bench."),
        ("One loose cuff. So it isn't strength they want from me.", "One loose cuff. So what in hell do they want from me here?"),
        ("Is somebody inside there? Hello? Can you hear me in there?", "Gods, is somebody inside that? Hello? Can you hear me?"),
        ("{kin}, there's a thing here shaped like comfort.", "Gods, {kin}, there's a thing here shaped like comfort."),
    ],
    "consoler.rigid": [
        ("I'll sit. I won't lean. There's a difference.", "I'll sit. I'll be damned if I lean."),
        ("Is it breathing? Tell me it isn't breathing.", "It's breathing. Why the hell is it breathing?"),
        ("First the hum gets louder, then the hand moves. First hum, then hand.", "Hum, then hand. Hum, then hand. I'm on to you, you bastard."),
        ("Straight back, {first}. It's a chair with an arm. That's all.", "Straight back, {first}. It's a bloody chair with an arm."),
        ("It smells of warm honey. Nothing down here should smell nice.", "It smells of honey. Nothing in this hell should smell of honey."),
        ("Don't look for the face. There isn't one. Stop looking.", "Stop looking for the damned face. There isn't one."),
    ],
    "consoler.turn": [
        ("Keep your hand. I've got one of my own.", "Keep your damned hand. I've got one of my own."),
        ("Don't. Don't be kind to me. Not you.", "Don't you dare be kind to me. Not you, you hollow bastard."),
        ("It lifts when I pull away. Every single time. Why does it lift?", "I pull, it lifts. Every damned time. Where's the trick?"),
        ("I was held by better than you, and they had faces.", "I've been held by better than you, and they had bloody faces."),
        ("You can hum at my back, then. I like the wall better.", "Hum at my back, then. The wall's better company, damn you."),
        ("If I let you, they win something. I don't know what. But they do.", "If I let you, those bastards win something. So no."),
    ],
    "consoler.lean": [
        ("Only for a minute. Nobody tell {town} about this.", "Only for a damned minute. Nobody tell {town}."),
        ("It's warm. I'd forgotten warm. I'm so tired.", "It's warm. Gods help me, I'd forgotten warm."),
        ("I know what it is. I know exactly what it is. Move over.", "I know exactly what the hell it is. Move over."),
        ("My grandmother leaned on a stove like this. It didn't love her either.", "My grandmother leaned on a stove. Damned thing never loved her either."),
        ("There. That's all. Just the shoulder. Just till I stop shaking.", "Just the shoulder. Just till I stop bloody shaking."),
        ("It isn't sorry for me. It doesn't have to be. It's warm.", "It isn't sorry. It doesn't give a damn. It's warm."),
    ],
    "consoler.weep": [
        ("Why did you have to make it gentle?", "Why the hell did you have to make it gentle?"),
        ("I'd got so good at not crying. And then it held out its hand.", "I'd got so good at not crying. Then the damned thing held out its hand."),
        ("Nobody's sat down beside me since {town}. And it's this. It's this.", "Nobody's been kind since {town}, and now it's this. This bloody thing."),
        ("I want my own people. I want {kin}. Not this. Not this.", "I want {kin}, damn you. Not this. Not this."),
        ("Let me shout at something. I can't even shout at this.", "Damn it, I can't even shout at it. Look at it."),
    ],
    "consoler.listen": [
        ("That's a real tune. Somebody had to teach it that.", "That's a real tune. Some poor soul taught it that, damn them."),
        ("Again. Do the low part again.", "Again. Do the low part again, damn you."),
        ("There's something under the hum. Like a bell, a long way down.", "There's a bell under that hum. What the hell are you ringing at me?"),
        ("It breathes in the wrong places. A person would run out of air.", "It breathes in all the wrong bloody places."),
        ("I can feel it in the bench. In my teeth. It isn't unpleasant.", "I can feel it in my damned teeth. And I don't even mind."),
    ],
    "consoler.ask": [
        ("What do they call you, then? I'm {first}.", "What do they call you, then? I'm {first}, for all the damned good it does."),
        ("Does anybody sit with you, when it isn't us?", "Who the hell sits with you, when it isn't us?"),
        ("Who had that bench before me? Was she all right, after?", "Who sat here before me? Was she all right? Damn it, was she?"),
        ("Tap once if you understand. No. No, I thought not.", "Tap once if you understand. No. Didn't bloody think so."),
        ("Do you know you're helping them? Do you know anything at all?", "You're helping those bastards. Do you even know that?"),
        ("I had a dog that sat like you. She was better at it.", "I had a dog that sat like you. She was a damn sight better at it."),
    ],
    # ---- what it does (the row's events)
    "consoler.hand": [
        ("It's put its hand out over mine. It isn't even touching me.", "It's got its bloody hand out over mine. Not touching. Just there."),
        ("One, two, three, four, five... six. It has six.", "Four, five... six. Gods, it's got six."),
        ("Oh! It's warm. I can feel it from here. I thought it would be cold.", "Hell! I can feel the warmth off it. I thought it would be cold."),
        ("That is not a hand. Somebody described a hand to them.", "That's no hand. Some fool described a hand to them."),
        ("It isn't holding on. Look. There's a finger's width of air.", "It isn't even holding on. What the hell is it waiting for?"),
    ],
    "consoler.voice": [
        ("No. No, I know that voice. Where did you get that voice?", "No. Where the hell did you get that voice?"),
        ("That's how she hums at the washing. That's her. That's her.", "That's how she hums at the washing. Gods, that's her."),
        ("Stop it. You can't have that. That isn't yours.", "Stop it, you thief. That isn't bloody yours."),
        ("If you've got the voice, then she's here. She's here somewhere.", "If you've got her voice, you've got her. Where is she, damn you?"),
        ("Don't stop. I hate you. Don't stop.", "Damn you. Damn you. Don't stop."),
    ],
    "consoler.lifted": [
        ("It moved off. I pulled away, and it just moved off.", "It moved off. I pulled, and the damned thing just moved off."),
        ("Look at it, holding its hand up. Like I'd hurt it.", "Look at it with its hand up, like I'd bloody hurt it."),
        ("There. Mine. My own hand.", "There. Mine. My own damned hand."),
        ("How long will you wait? I can wait longer.", "Wait all you like, you bastard. I can wait longer."),
    ],
    "consoler.still": [
        ("It's stopped. Who stopped it? Is somebody there?", "It's stopped. Who the hell did that? Is somebody there?"),
        ("Oh. It's so quiet. I'd got used to it. How did I get used to it?", "Quiet. I'd got used to the damned thing. How?"),
        ("Has it died? Is it - no. The hand's still warm.", "Has it bloody died? No. No, the hand's still warm."),
        ("Good. Now I can hear myself. Hello, {first}.", "Good. Now I can hear my own damned self. Hello, {first}."),
    ],
    "consoler.song": [
        ("That's from home. Nobody here could know that. Nobody!", "That's from home! Who the hell taught it that?"),
        ("It's singing it wrong. Third line. Oh, it's singing it all wrong.", "It's got the third line wrong, the great daft lump. Oh, gods."),
        ("We sang that in {town}, at the harvest. Every one of us.", "We sang that in {town}, damn it. Every one of us."),
        ("Louder. Let them all hear it. Go on, louder!", "Louder, damn you! Let the whole ward hear it!"),
        ("They don't know what it's singing. They don't know!", "The bastards don't know what it's singing. They've no idea!"),
    ],
    "consoler.phrase": [
        ("That wasn't you. That was a person. Who is that?", "That wasn't you. That was a person. Who the hell is that?"),
        ("Say it again. In that awful voice, I don't care. Say it again.", "Say it again. I don't give a damn whose voice it is. Again."),
        ("I heard. I'm {first}. Tell them I'm {first}, and I heard.", "I heard you, damn it. I'm {first}. Tell them that."),
        ("Now I know what it's for. It's for that.", "Hell. So the ugly thing is good for something."),
    ],
    # ---- a woman held in another machine of the hall, seeing it (the row's amb.sight)
    "sight.consoler": [
        ("There's a light in that alcove, and it's sitting with someone.", "There's a light in that alcove, and it's sitting with a woman. Gods."),
        ("They grew a mourner. Who taught them that?", "They grew a damned mourner. Who taught them that?"),
        ("She's leaning on it. Oh, love. Don't look round.", "She's leaning on the damned thing. Don't look round, love."),
        ("I hope it's my turn. Listen to me. I hope it's my turn.", "Gods help me, I hope it's my turn next."),
    ],
}

# what she does not say: shorter, truer, often at odds with the line she just spoke
THOUGHTS = {
    "consoler.enter": ["The seat is worn smooth. How many?", "It turned its head. It heard me breathe.", "They only sit you here before something."],
    "consoler.rigid": ["My shoulders hurt. It would be so easy.", "Count the reeds. Seven. Count them again.", "If it had a face I could hate it."],
    "consoler.turn": ["My hand is cold now.", "It waits like a scolded dog. It isn't one.", "I'm the only thing in this place that says no."],
    "consoler.lean": ["Nobody must ever know how good this is.", "I'll hate it tomorrow. I'll hate it properly.", "It doesn't move away. People move away."],
    "consoler.weep": ["It learned this from somebody who meant it.", "Cry now. There won't be time after.", "It would do this for anyone. It would do it for a sack."],
    "consoler.listen": ["The bell under it wants me to stand up and walk.", "Seven notes. Never the same seven.", "I'm breathing along with it. Stop that."],
    "consoler.ask": ["It would be rude not to ask. How mad is that?", "Maybe it's the only one here that isn't cruel.", "Nobody ever asked it anything, I bet."],
    "consoler.hand": ["Six. I'll count them again when it isn't looking.", "It hasn't touched me. I keep waiting for it to.", "It did that the way you'd set down a cup."],
    "consoler.voice": ["Alive. They'd need her alive for that.", "I will find her. I'll find where they keep her.", "Let me have it one more minute."],
    "consoler.lifted": ["That's one thing that's still mine.", "It'll be back. It always comes back.", "I feel sorry for it. Why do I feel sorry for it?"],
    "consoler.still": ["Somebody turned that off. Somebody's near.", "The bell is gone too.", "I miss it. Don't you dare miss it."],
    "consoler.song": ["Somebody out there knows where I'm from.", "I know all the verses. They can't take the verses.", "It has no idea. It's the bravest thing in here and it has no idea."],
    "consoler.phrase": ["They can reach me. Even through this.", "Keep the words. Put them where nobody reads.", "It flinched. No. It only flickered."],
    "sight.consoler": ["Better that than the frame.", "It sits so still when nobody's there.", "What do they do to you that they need that?"],
}

PERSONA = ("You sit upright on a bone bench grown out of the wall, in a Consoler: beside you sits a figure of warm clouded resin with no face, an amber "
           "light moving slowly inside it. Its long hand of pale bone, six fingers, too many joints, is held a finger's width over the back of yours, and never touches. It hums. One loose cuff on your "
           "other wrist keeps you from walking away; the hand itself never closes, and lifts when you turn away. You know what it is: they found that fear "
           "spoils their work, and they grew something to take yours away. It does not understand comfort. It is warm all the same, and you have not "
           "been warm in a long time. Sometimes its voice is one you know, taken from someone you love. You may lean on it, turn your back on it, "
           "listen, weep, or ask it things it will never answer. None of these is weakness and none of them is asked of you. When you are quiet "
           "enough, they will take you on to somewhere else.")

WORDS = {
    "rigid": "sitting bolt upright beside it", "turn": "turned away from it, her hand her own",
    "lean": "leaning on it, eyes half shut", "weep": "weeping beside it", "listen": "listening to it hum",
    "ask": "talking to it, as though it might answer",
}
PAINS = "that warm thing that holds its hand over mine as if it knew me"

DONE = {
    ("consoler", "plain"): "The borrowed voice drops out of the hum. What is left is only a machine, humming.",
    ("consoler", "silence"): "The reeds go dark one by one. It sits beside her and says nothing.",
    ("consoler", "lift"): "The long hand rises and stays in the air, its fingers open.",
    ("consoler", "song"): "The reeds take the tune. It sings a song from her town, and does not know it.",
    ("consoler", "speak"): "Its reeds flare, and your words come out of it in its own soft voice.",
    ("consoler", "free"): "The loose cuff opens. It keeps its hand where hers was.",
    ("consoler", "pith"): "The throat is packed. The hum chokes, thins, and stops.",
    ("consoler", "collar"): "The collar grinds round. No order finds this seat for two hours.",
    ("consoler", "showsigil"): "The collar reads the sigil and turns itself away.",
    ("consoler", "reed"): "The reed comes out warm. Held to the ear, it is still humming.",
}
LOG = {
    ("consoler", "leaned"): "{name} leaned. Fear falls as measured. Method sound.",
    ("consoler", "turned"): "{name} turned away. Hand withheld. Offered again. Cause of refusal not known.",
    ("consoler", "spoke"): "Unit spoke to {name}. No such words were given to it.",
    ("consoler", "heard"): "{name} knew the voice. Fear fell. Water at the eyes: not explained.",
    ("consoler", "sung"): "Reeds {v} parts in 100 off the pattern. Subject calmer. Pattern kept under study.",
}
