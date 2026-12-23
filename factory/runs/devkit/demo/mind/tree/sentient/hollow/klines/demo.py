"""Her words in the Metronome Stall (the handbook's made-up kind `demo`): a weaver, a miller, a bell-ringer, a woman who shorted
the tax man - each has a life she was taken from, and none of them is only afraid.  (plain, strong): strong swears, or says the
thing she would not say aloud; the plain one is a full line of its own, not the strong one with a word cut out."""

LINES = {
    "demo.enter": [
        ("A row of seats, and three women who won't look up. What do they do to you here?",
         "Three women on a bench and not one will look up. What the hell do they do to you here?"),
        ("Take my hands off those. I'll put them where I please.", "Get my hands off those damned plates. I'll put them where I please."),
        ("It sat me down like a guest at supper. I'm no guest of yours.", "It sat me down like a guest at supper. I'm no bloody guest of yours."),
        ("The plates move by themselves. {kin}, if you could see this...", "The plates move by themselves. Gods, {kin}, if you could see this..."),
        ("I've worked looms and I've worked ovens. What does this one make?", "Looms, ovens, I've worked them all. What in hell's name does this one make?"),
    ],
    "demo.endure": [
        ("One hand, then the other. I've churned butter longer than this.", "One hand, then the other. I've churned worse than you, you ugly thing."),
        ("Sit straight, breathe low. That's what the old rowers told me.", "Sit straight, breathe low, and damn the lot of them."),
        ("It can have my hands till supper. It can't have the rest of me.", "It gets my hands. The rest of me it can bloody well whistle for."),
        ("Somewhere it's morning. Somewhere there's bread in an oven.", "Somewhere it's morning, damn it, and there's bread in an oven."),
    ],
    "demo.press": [
        ("Left. Right. The lamp likes it when I keep time.", "Left. Right. There, you've got your damned beat."),
        ("I rang the bell in {town} on feast days. This is no feast.", "I rang the bell in {town} for every feast. This is no bloody feast."),
        ("My hands know it now. That's the part that frightens me.", "My hands know it now. Gods, that's worse than not knowing."),
        ("When I go slow the belts go slow. So that's what we are. A clock.", "I go slow, the belts go slow. We're their bloody clock."),
        ("Left, right. Think of the river. Left, right. Think of the river.", "Left, right. Think of the river, not of these bastards. Left, right."),
    ],
    "demo.falter": [
        ("My hands are tired. That's all it is. My hands are only tired.", "My hands are tired. That's my story and you can choke on it."),
        ("Press it yourself. I'm sitting this one out.", "Press it your own bloody self. I'm sitting this one out."),
        ("Let it rise. Let it wait for me, for once.", "Let it rise. Let the damned thing wait for me, for once."),
        ("I've put down my tools for a better master than you.", "I've walked out on better bastards than you."),
    ],
    "demo.skew": [
        ("One beat late. Just the one. Let them go looking for it.", "One beat late. Just the one. Let the bastards go looking for it."),
        ("Three, four, six. Oh dear. I never could count.", "Three, four, six. Oh dear. Never could bloody count, me."),
        ("My aunt sold short yards to the tax man all her life. Watch my left hand.",
         "My aunt sold that bastard of a tax man short yards all her life. Watch my left hand."),
        ("Keep your face still, {first}. Only the left hand lies.", "Keep your damned face still, {first}. Only the left hand lies."),
    ],
    "demo.whisper": [
        ("You, on the end. What do they call you? I'm {first}.", "You, on the end. What do they call you? I'm {first}, for what that's bloody worth."),
        ("Count with me, soft. It goes easier with two.", "Count with me, soft. It's a damn sight easier with two."),
        ("Do you know {town}? The mill, the three elms? Say you know it.", "Do you know {town}? The mill, the three elms? Gods, say you know it."),
        ("When the lamp dips, rest your left. I'll carry the beat for us both.", "When the lamp dips, rest your left. I'll carry the damned beat for us both."),
    ],
    "demo.panic": [
        ("It won't stop. It won't let me stop. Somebody - please!", "It won't bloody stop - it won't let me stop - somebody!"),
        ("Which hand is that? Is that mine? I can't tell which are mine!", "Gods - which hand is that? I can't tell which are mine!"),
        ("Let me up! I only want to stand up!", "Let me up, damn you! I only want to stand up!"),
        ("Too fast - slower, slower, I can't keep hold of it!", "Too fast - too bloody fast - I can't keep hold of it!"),
    ],
    "demo.despair": [
        ("Nobody asks the hour down here. They have us for that.", "Nobody asks the hour down here. They've got us for that, gods help us."),
        ("{kin} will have stopped laying my place by now.", "{kin} will have stopped laying my place by now. Damn it. Damn it all."),
        ("I pressed all night, and I don't even know what for.", "I pressed all bloody night and I don't even know what for."),
        ("If I walked home tomorrow my hands would still be going.", "I could walk home tomorrow and these damned hands would still be going."),
    ],
    # ---- what the device does (the row's events)
    "demo.chime": [
        ("There. That chime. The count changes after it - listen.", "That damned chime. The count changes after it - listen."),
        ("For a moment I thought it was the mill bell.", "Gods. For a moment I thought it was the mill bell."),
        ("It rings and we all sit up. All four of us. Did you see?", "It rings and we all sit up like dogs. Did you bloody see that?"),
        ("Somebody has to ring it. I want to see who rings it.", "Somebody has to ring that thing, and I want to see the bastard's face."),
    ],
    "demo.cramp": [
        ("My fingers have locked. Give me a moment. One moment.", "My fingers have locked - give me one damned moment, will you."),
        ("Cramp - right up to the elbow - wait, wait...", "Cramp - all the bloody way up - wait, wait..."),
        ("I can't close this hand. I used to thread needles with this hand.", "I can't close the damned thing. I used to thread needles with this hand."),
        ("Shake it out. It passes. It always passes.", "Shake it out. It passes, the bastard. It always passes."),
    ],
    "demo.catch": [
        ("It's stopped. Why has it stopped? What did I do?", "It's stopped dead. What the hell did I do?"),
        ("Both plates, locked. It heard that. It was listening.", "Locked, the pair of them. It heard that. Gods, it was listening."),
        ("Nobody move. Let it think it was the gears.", "Nobody bloody move. Let it think it was the gears."),
        ("It knows which of us it was. Look at the lamp.", "It knows which of us it was. Look at the damned lamp."),
    ],
    "demo.step": [
        ("We've fallen into step, you and I. Did you feel that?", "We've fallen into step. Damn me, did you feel that?"),
        ("Oh. That's you, isn't it? I can feel you through the bench.", "Hell. That's you, isn't it? I can feel you through the bench."),
        ("Two of us make a better clock than they deserve.", "Two of us make a better clock than these bastards deserve."),
        ("Stay with me on the left hand. That's it. That's it.", "Stay with me on the left. That's it. Damn, that's it."),
    ],
    "demo.phrase": [
        ("Say that again. Slowly, so I can keep it.", "Say that again. Slowly, damn it, so I can keep it."),
        ("That was a person. That was somebody's real voice.", "That was a person. Gods alive, somebody's real voice."),
        ("I heard you. We all heard you. Don't go far.", "I heard you. We all bloody heard you. Don't go far."),
        ("Tell {town} I'm sitting up straight. Tell them that.", "Tell {town} I'm sitting up straight, damn it. Tell them that."),
    ],
    # ---- said by a woman in ANOTHER device of the hall when she first sees it (the row's amb.sight)
    "sight.demo": [
        ("Four women in a row, patting at nothing. No. Keeping time.", "Four women in a row, patting at nothing. Hell. They're keeping time."),
        ("Look at their hands. All together. Not one of them looks up.", "Look at their hands. All together, and not one bloody face comes up."),
        ("So that's where the beat comes from. I thought it was a machine.", "So that's the beat. Gods, I thought it was a machine."),
        ("One of them is a hair behind the rest. Good for her.", "One of them's a hair behind the rest. Good for her, damn it."),
    ],
}

# what she does NOT say (the R card shows them): shorter, truer, often at odds with the line she just spoke
THOUGHTS = {
    "demo.enter": ["Seat's still warm. Who sat here?", "Count the women. Count the lamps. Count something.", "Don't let them see me look for the door."],
    "demo.endure": ["Ten more. Then ten more after that.", "If I hum it in my head it's almost a song.", "I'll be sore tomorrow. So there's a tomorrow."],
    "demo.press": ["I'm good at this. I hate that I'm good at this.", "The belt out there turns because of me.", "Left, right. The road home. Left, right. The gate."],
    "demo.falter": ["It waits. It actually waits for me.", "Slow enough to cost them, not so slow they come.", "This is the first thing I've chosen all day."],
    "demo.skew": ["If I keep my face empty nobody looks at my hands.", "Somewhere a belt is running wrong, and it's mine.",
                  "Every sixth beat. They'll blame the gears."],
    "demo.whisper": ["She smells of woodsmoke. She's from the hills.", "Learn her name before they move her.", "It's easier to be brave at somebody."],
    "demo.panic": ["Hands, hands, whose hands -", "Can't breathe in time with it. Can't not.", "Up. Up. I have to get up."],
    "demo.despair": ["It's only a clock. I'm only part of a clock.", "They'd not even notice if I wept in time.", "Who is feeding the hens?"],
    "demo.chime": ["Faster now. Or is that me?", "The mill bell had a crack in it. This one has none.", "It rang four hundred beats after the last. Remember that."],
    "demo.cramp": ["Don't hide it from her. She's cramped too.", "The heel of the hand, then. Not the fingers.", "It hurts. Good. It's mine, at least."],
    "demo.catch": ["Too greedy. One wrong beat in nine, not in five.", "Look at the lamp like the others do. Look surprised.", "It can be fooled. It just was."],
    "demo.step": ["I didn't do that on purpose. Neither did she.", "Two of us. That's a start.", "Whoever she is, she used to dance."],
    "demo.phrase": ["Somebody knows I'm here.", "Keep the words. Say them on the left hand.", "They sounded cold and tired and real."],
    "sight.demo": ["Those hands never stop.", "Someone should look up. Look up, one of you.", "They must dream in that beat."],
}

# the language model's paragraph (one line, <= 1200 characters): where her body is, what it makes her do, what is hers to refuse
PERSONA = ("You sit upright on a cold bone bench in a Metronome Stall, the plates of two bronze pads rising under your palms, one and then the "
           "other. Press them down in turn and the belts outside run true; let one wait and the whole hall slows. Three other women sit on the "
           "bench with you. Nothing grips your hands: a bar closed across the bench keeps you seated, and a lamp above it dims when the beat "
           "goes wrong. You can press, you can let the plates wait, or you can press false beats and keep your face still. You can talk, low, "
           "to the woman beside you.")

# the panel's words for each of HER modes: "she is <words>", and the persona's "Right now you are <words>", and her own "I'm <words>"
WORDS = {
    "endure": "sitting it out at the plates", "press": "keeping the hall's beat", "falter": "letting the plates wait",
    "skew": "pressing false beats and keeping her face still", "whisper": "whispering along the bench",
    "panic": "panicking at the plates", "despair": "weeping over her hands",
}
PAINS = "the bar across the bench and the plates that never stop coming up"      # a "why" in HER voice

# the panel's answer to a verb, and the hive's log: cold, clinical, wrong about people
DONE = {("demo", "steady"): "The plates slow. Four pairs of shoulders come down."}
LOG = {("demo", "skew"): "Beat false at place {slot}: {v} in 100. Gears inspected. No fault found.",
       ("demo", "chime"): "Tempo set to {v}. Four units compliant."}
