"""Her words in the Murmur Conduit: a shepherd, a schoolmistress, an auctioneer, a woman who has sung a whole ward
to sleep - each knows what a voice is for.  The horn wants the hive's script from her; what she gives it is her own affair.
(plain, strong): the strong one swears, or says what she would not say aloud."""

LINES = {
    "murmur.enter": [
        ("A chair, and a trumpet pointed at my face. What am I meant to do, sing for it?",
         "A chair, and a damned trumpet pointed at my face. What am I meant to do, sing for it?"),
        ("There are words crawling over that fan above me. Our words. Who wrote those?",
         "There are words crawling over that fan. Our bloody words. Who wrote those?"),
        ("It breathes. The horn. Put your hand there - it breathes in when I talk.",
         "It breathes. Gods, the horn breathes. It sucks the words right off me."),
        ("I can hear them. All of them, very small, down the bottom of this thing.",
         "I can hear them. Hell, all of them, very small, down the bottom of this thing."),
        ("I'll tell you now, I was never any good at reading aloud.", "I'll tell you now, I read like a bloody mule, so good luck to you."),
    ],
    "murmur.speak": [
        ("Rest now. The doors are shut and the lamps are low. Rest now.", "Rest now. The doors are shut. Gods forgive me. Rest now."),
        ("Be still, be warm. Nothing is asked of you. That's what it says here.",
         "Be still, be warm. Nothing is asked of you. That's what the lying thing says here."),
        ("Let your hands be heavy. Let the day go. I used to say that to lambs.",
         "Let your hands be heavy. Let the day go. I used to say that to lambs, damn it all."),
        ("Breathe in while I speak. Breathe out when I stop. There. There.", "Breathe in while I speak. Out when I stop. There, you poor devils. There."),
        ("There is no road. There is no night. There is only the warm hall. Next line.",
         "There is no road, there is no night. What rubbish. There is only the warm bloody hall."),
        ("Sleep, it says. Then a little hook. I think the hook means kindly.", "Sleep, it says, and a little hook. I think the damned hook means kindly."),
    ],
    "murmur.hope": [
        ("Rest now. The doors are shut - all but one, and it sticks. Rest now.", "Rest now. The doors are shut - all but one, and the bastard sticks. Rest now."),
        ("Be still. Be still till the lamps dip, and then don't be. Be still.", "Be still. Be still till the lamps dip, then give them hell. Be still."),
        ("There is no road. It starts behind the bone arch. There is no road.", "There is no road. It starts behind the damned bone arch. There is no road."),
        ("My name is {first}. I'm from {town}. Say yours back to me, in your heads.",
         "My name is {first}, I'm from {town}, and I'm not theirs. Say yours, damn it, in your heads."),
        ("Nothing is asked of you. Somebody is coming. Nothing is asked of you.",
         "Nothing is asked of you. Somebody's coming, and may they choke on it. Nothing is asked of you."),
        ("Let your hands be heavy. Heavy enough to break a lamp, say.", "Let your hands be heavy. Heavy enough to break one of these bastards' lamps, say."),
    ],
    "murmur.silent": [
        ("No. Say it yourself.", "No. Say it your own damned self."),
        ("You've a horn, you've a wall full of veins. You've no voice. That's mine.", "You've a horn and a wall full of veins and no bloody voice. That one's mine."),
        ("I can outwait a lambing. I can outwait you.", "I can outwait a lambing, you ugly great trumpet. I can outwait you."),
        ("Let them hear nothing. Nothing's honest, at least.", "Let them hear nothing. Nothing's honest, damn it, at least."),
        ("My aunt went eleven days without a word to my uncle. It's in the blood.",
         "My aunt went eleven days without one word to the old goat. It's in the blood."),
    ],
    "murmur.listen": [
        ("Hush a moment. There - somebody's humming, right at the bottom.", "Hush, damn it. There - somebody's humming, right at the bottom."),
        ("It runs both ways, if you put your ear by the lip. They don't know that.", "It runs both ways, if you put your ear by the lip. The fools don't know that."),
        ("That's the hall with the slow breathing. That one's the hall that never sleeps.",
         "That's the hall with the slow breathing. That one never bloody sleeps."),
        ("{kin}? No. Somebody with the same cough, that's all.", "{kin}? No. Hell. Somebody with the same cough, that's all."),
        ("Feet. Feet and water and a bell. Whoever you are, you're walking well.", "Feet, and water, and that damned bell. Whoever you are, you're walking well."),
    ],
    "murmur.hoarse": [
        ("There's nothing left but breath. It takes the breath just the same.", "There's nothing left but breath. The greedy thing takes the breath just the same."),
        ("I sound like the woman who called the ferry. She'd laugh at that.", "I sound like the ferry woman after a wedding. She'd laugh herself sick, damn her."),
        ("Slower. If I whisper, it leans in. It has to work for it.", "Slower. If I whisper, it has to bloody lean in. Good. Work for it."),
        ("Like swallowing wool. Is there any water in this whole place?", "Like swallowing wool. Is there no damned water in this whole place?"),
    ],
    "murmur.panic": [
        ("That's not me talking! That's not my voice - who's saying that?", "That's not me! Gods, that's not my voice - who the hell is saying that?"),
        ("Take that fan away, it throws my own voice back at me, take it away!", "Get that damned fan off me, it throws my own voice back at me, get it off!"),
        ("They can all hear me. Every one of them can hear me shaking.", "They can all hear me. Gods, every one of them can hear me shaking."),
        ("It's pulling the words out before I've thought them!", "It's pulling the bloody words out before I've thought them!"),
    ],
    "murmur.despair": [
        ("I've said it so often I nearly believe it. There is no road.", "I've said it so damned often I nearly believe it. There is no road."),
        ("I'm the one they hear. When they give up, it's in my voice.", "When they give up, it's in my voice. Gods. It's in my bloody voice."),
        ("{kin} used to ask me to read to them. I don't want to read any more.", "{kin} used to beg me to read. I never want to read another damned word."),
        ("Say good night to everyone. Good night, everyone. That isn't on the page.",
         "Good night, everyone. That isn't on the damned page. I just wanted to say it."),
    ],
    # ---- what comes back along the veins
    "murmur.answer": [
        ("Somebody knocked. Three times. That's not the machine, that's a hand.", "Somebody knocked. Three times. Damn me, that's not the machine, that's a hand."),
        ("You heard me? You heard me. Knock again when I say still.", "You heard me? Hell, you heard me! Knock again when I say still."),
        ("That was a laugh. Down there, in all that, somebody laughed.", "That was a laugh. Down there, in all that muck, some mad soul laughed."),
        ("All right. All right. Then I'll put one in every verse.", "All right. Then I'll put one in every bloody verse."),
    ],
    "murmur.soothe": [
        ("She's stopped crying. I did that. I don't know if I should have.", "She's stopped crying. I did that. Damn it, I don't know if I should have."),
        ("It works. That's the terrible thing. I'm good at it.", "It works. Gods, that's the hell of it. I'm good at it."),
        ("Sleep, then. Sleep. I'd rather you slept than heard the rest of it.", "Sleep, then. I'd rather you slept than heard the rest of this filth."),
        ("That's the voice I keep for my own. They don't get to have that one.", "That's the voice I keep for my own. The bastards don't get to have that one."),
    ],
    "murmur.crack": [
        ("Excuse me. It broke. Give me a moment, it'll come back.", "It broke. Give me one damned moment, it'll come back."),
        ("Hear that? Like a boy of thirteen. Lost my place now.", "Hear that? Like stepping on a bloody goose. Lost my place now."),
        ("My voice went out like a lamp, right in the middle of rest.", "My voice went out like a damned lamp, right in the middle of rest."),
        ("I need - wait. I need to swallow. Wait.", "I need - wait, damn you. I need to swallow. Wait."),
    ],
    "murmur.hush": [
        ("One of them's gone quiet. Not asleep. Gone. The vein's dead.", "One of them's gone quiet. Not asleep. Gone. Hell, the vein's dead."),
        ("It's lighter. Like putting down a bucket. Who did that?", "It's lighter. Like putting down a damned bucket. Who did that?"),
        ("The wall's gone dark on that side. Don't look at it. Read the line.", "The wall's gone dark on that side. Don't bloody look at it. Read the line."),
        ("Somebody is out there with a knife, and bless them for it.", "Somebody's out there with a knife, and gods, bless their thieving hands."),
    ],
    "murmur.drink": [
        ("Oh, that's cold. That's the best thing that's happened to me here.", "Oh, hell, that's cold. That's the best thing that's happened to me here."),
        ("Slowly. Let me taste it. Is it from a well?", "Slowly, damn it. Let me taste it. Is it from a well?"),
        ("Thank you. That's me talking, by the way. Not the page.", "Thank you. That's me talking, by the way. Not the damned page."),
        ("Now I'll last longer, and I can't tell if you've done me a kindness.", "Now I'll last longer, and I'm damned if I know whether that's a kindness."),
    ],
    "murmur.hold": [
        ("It's shut its mouth. So can I, then. Oh, that's good.", "It's shut its bloody mouth. So can I, then. Oh, that's good."),
        ("Quiet. I'd forgotten the inside of my own head.", "Quiet. Gods, I'd forgotten the inside of my own head."),
        ("They'll wonder where I've gone, down there. Let them wonder upward.", "They'll wonder where the hell I've gone, down there. Good. Let them wonder."),
        ("Don't make me talk. Just stand there a minute, if you can.", "Don't make me bloody talk. Just stand there a minute, if you can."),
    ],
    # ---- said by a woman in another device of the hall, the first time she sees it
    "sight.murmur": [
        ("There's a woman under that fan, talking. That's the voice. That's who it is.", "There's a woman under that fan. That's the voice. Hell, that's who it is."),
        ("It has my night voice, that thing. No. It has hers.", "I hear that voice in my sleep. Gods. She's sitting right there."),
        ("Look at the wall when she speaks. The light runs away from her.", "Look at the damned wall when she speaks. The light runs away from her."),
        ("She keeps looking up from the horn. She's counting us.", "She keeps looking up from that bloody horn. She's counting us."),
    ],
}

# what she does not say (the R card shows them)
THOUGHTS = {
    "murmur.enter": ["If it wants a voice, then a voice is worth something.", "It's behind me, not over me. My eyes are mine.", "Don't give it anything you'd miss."],
    "murmur.speak": ["Say it flat. If I say it flat maybe nobody believes it.", "Somewhere a woman is falling asleep to this.",
                     "I read this to four halls and nobody read it to me."],
    "murmur.hope": ["One true word in twelve. They count the words, not the sense.", "Keep the tune the same. Only change what's in it.",
                    "If one of them runs, I ran a little too."],
    "murmur.silent": ["It leans closer when I stop. Let it lean.", "They'll be restless down there by now. Good. Be restless.",
                      "It can hold my arms. It has to ask me for this."],
    "murmur.listen": ["Eleven voices in the low hall. Yesterday it was nine.", "If I can hear them, then what else can hear them?",
                      "Someone down there hums the harvest song wrong. I love her."],
    "murmur.hoarse": ["When it's gone they'll put somebody else in this chair.", "I'll save the last of it. Not for them.",
                      "Whisper. Whispers carry further than they know."],
    "murmur.panic": ["Whose words are those, whose words -", "Bite your lip. If it hurts it's you.", "It isn't closed. It isn't closed. Look at the door."],
    "murmur.despair": ["I'm the kindest thing in this place and I'm lying.", "Nobody ever answers. It isn't that kind of horn.",
                       "What if they've forgotten there was a voice before mine?"],
    "murmur.answer": ["They heard. It goes in, and somebody is there.", "Three knocks. I'll dream of three knocks.", "Now I can't stop. Now it matters."],
    "murmur.soothe": ["She was only frightened. Now she's only quiet.", "I'd have wanted somebody to do it for me.",
                      "That's one less woman watching the door."],
    "murmur.crack": ["Don't cough into it. Four halls would hear you cough.", "It's going. It went faster than yesterday.", "Dry as a barn floor."],
    "murmur.hush": ["One hall free of me.", "They can't hear me lie now. They can't hear me tell the truth, either.",
                    "Whoever you are, there are two more."],
    "murmur.drink": ["A person's hand. Look at the fingernails. A person.", "I forgot water had a taste.", "Remember that face."],
    "murmur.hold": ["Nobody's listening to me. How lovely.", "My own breath, going nowhere.", "Fifty breaths of nothing. Count them. No, don't."],
    "sight.murmur": ["So it was never a machine. It was never a machine.", "She sounds kinder than she looks.", "Does she know we can see her?"],
}

PERSONA = ("You sit upright on a low seat of bone in a Murmur Conduit, a narrow alcove at the end of the Choir Crown, two "
           "claws of bone arched loosely over your wrists. A broad fan of bone ribs and grey membrane stands behind your head and leans a little over it; your face is free. A horn of bone "
           "stands low by your left hand with its mouth turned up to yours, and whatever you say into it turns a drum of bone staves one notch and runs along glowing veins in the walls to the women held "
           "in every hall of the hive. A script crawls across the fan above you: rest, be still, there is no road. Read it and the "
           "halls grow quiet. You can also slip your own true words between the lines, or say nothing at all and let the halls grow "
           "restless, and then the hive puts someone else in the seat. Sometimes, if you listen, a sound comes back. Your voice wears "
           "thinner by the hour. You know that they trust it.")

WORDS = {
    "speak": "reading the hive's script into the horn", "hope": "slipping true words between the lines",
    "silent": "keeping her mouth shut at the horn", "listen": "listening to what comes back along the veins",
    "hoarse": "whispering on what is left of her voice", "panic": "panicking under the bone fan", "despair": "saying the words and hearing them",
}
PAINS = "the horn that takes every word I breathe"

DONE = {
    ("murmur", "water"): "She drinks. The next word comes out whole.",
    ("murmur", "rest"): "The horn turns its mouth away and its light sinks. For an hour it asks nothing.",
    ("murmur", "cut"): "The vein parts with a small sigh, and its light runs out. That deck hears nothing now.",
    ("murmur", "cowl"): "The ribs of the shell tip back one after another. The horn swings away from her.",
    ("murmur", "free"): "The claws open. She says her own name, quite loudly, to nobody.",
}
LOG = {
    ("murmur", "phrase"): "Through the veins: '{words}'",
    ("murmur", "hope"): "Hope in the halls: {hall}",
    ("murmur", "rest"): "Voice at rest one hour. Halls unattended.",
    ("murmur", "cut"): "Vein to {hall} reads empty. Cause not found.",
    ("murmur", "mend"): "Vein to {hall} knit. Hearing resumed.",
    ("murmur", "restless"): "Halls restless one hour. Voice unsuitable. Replace.",
    ("murmur", "cowl"): "Shell found raised. Lowered.",
}
