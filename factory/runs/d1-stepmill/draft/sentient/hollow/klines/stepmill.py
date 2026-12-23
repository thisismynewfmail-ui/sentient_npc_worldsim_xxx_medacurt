"""Her words on the Endless Stair: a hill shepherd, a stair-sweeper, a runner of messages, a mother who carried water up
four floors - women who knew what climbing was for.  They cannot see each other past the partitions; they can hear.
(plain, strong): strong swears, or says the thing she would not say aloud."""

LINES = {
    "stepmill.enter": [
        ("Stairs? Where do they go? Tell me where they go!", "Stairs? Where the hell do they go? Tell me where they go!"),
        ("No - it moves - the step moves!", "No - gods, it moves - the damned step moves!"),
        ("I can hear feet. Who else is in here? Who's there?", "I can hear feet. Who the hell else is in here?"),
        ("I've climbed all my life. Let me climb out of here instead.", "I've climbed all my life. Let me climb out of this bloody hole."),
        ("There's no top. Look up there. There isn't any top.", "There's no top. Look at it. There's no bloody top."),
    ],
    "stepmill.climb": [
        ("Up. Up. The step goes down and I stay where I am.", "Up. Up. The damned step goes down and I stay where I am."),
        ("I swept the tower stairs in {town}. A hundred and nine. This has more.", "A hundred and nine stairs in {town}'s tower. This bastard has more."),
        ("My feet do it without me now. I only watch.", "My feet do it without me now. Gods help me, I only watch."),
        ("If this were the hill at home I'd see the river by now.", "If this were the hill at home I'd see the bloody river by now."),
        ("Something out there turns when I climb. I can feel it in the rail.", "Something out there turns when I climb. I hope it chokes on it."),
        ("Heel down, lean in, breathe. My father taught me that for mountains.", "Heel down, lean in, breathe. Not for this, Father. Not for these bastards."),
    ],
    "stepmill.count": [
        ("Four hundred and six. Four hundred and seven. That's past the mill.", "Four hundred and six. Four hundred and bloody seven."),
        ("Twelve steps and the cracked one comes round again. Hello, cracked one.", "Twelve steps and here's the cracked bastard again. Hello, you."),
        ("Two thousand. I'd be at my sister's door.", "Two thousand. I'd be at my sister's door, damn it."),
        ("I'm counting for you to hear. Two hundred. Say it back.", "I'm counting so you'll hear. Two hundred. Say it back, damn you."),
        ("Lost it. Never mind. One. Two. Three.", "Lost it. Hell. One. Two. Three."),
    ],
    "stepmill.resist": [
        ("I'm stopping. I am. Legs, I'm telling you to stop.", "I'm stopping. Do you hear me, legs? Bloody stop."),
        ("Drag your heels. Let them wonder where their power went.", "Drag your heels. Let the bastards wonder where it went."),
        ("You want a mule. I was never a good mule.", "You want a mule? I kick, you ugly thing."),
        ("Slower. Slower. That's mine. That one was mine.", "Slower. That's mine, damn you. That one was mine."),
        ("Get out of my head. They're my feet.", "Get out of my head! They're my bloody feet!"),
    ],
    "stepmill.whisper": [
        ("You, past the wall. I'm {first}. I heard you cough.", "You, past the wall. I'm {first}. That's a hell of a cough."),
        ("What did you do, before? I carried water. Four floors, twice a day.", "What did you do, before? I carried water. Four damned floors, twice a day."),
        ("I can't see you. Knock on the bone if you're all right.", "I can't bloody see you. Knock on the bone if you're all right."),
        ("Tell me something that isn't stairs.", "Tell me something that isn't bloody stairs."),
        ("When we get out I'm living on the ground floor. You?", "When we get out I'm never climbing another damned stair. You?"),
    ],
    "stepmill.stumble": [
        ("Ah - missed it - I've got it, I've got it.", "Ah - hell - I've got it, I've got it."),
        ("The step wasn't there. It wasn't there!", "The damned step wasn't there!"),
        ("My shin. Keep going. Keep going or it takes the other one.", "My bloody shin. Keep going or it takes the other one."),
        ("Hold the rail. Both hands. Stupid. Both hands.", "Hold the bloody rail, {first}. Both hands."),
    ],
    "stepmill.slump": [
        ("I'll just hang here. A moment. The rail can have me.", "I'll just hang here. A moment, damn you. One moment."),
        ("I can't feel which leg is which.", "I can't feel which bloody leg is which."),
        ("Is it still going? I can't tell if it's still going.", "Is the damned thing still going? I can't tell."),
        ("Tell {kin} I got a long way up.", "Tell {kin} I got a hell of a long way up."),
    ],
    "stepmill.despair": [
        ("All that way, and I haven't gone anywhere.", "All that bloody way and I haven't gone anywhere."),
        ("Nobody can find a stair that goes nowhere.", "Who the hell finds a stair that goes nowhere?"),
        ("I think I've climbed higher than {town} has sky.", "I've climbed higher than {town} has sky, and for these bastards."),
        ("When I sleep I'll climb. I know I will.", "I'll bloody climb in my sleep. I know I will."),
    ],
    # ---- what the stair does
    "stepmill.pulse": [
        ("Ah! All right - all right, I'm climbing.", "Ah! Damn you - all right, I'm climbing!"),
        ("White. Everything went white.", "White. Gods. Everything went white."),
        ("It heard me slow down. How does it hear that?", "It heard me slow down. How the hell does it hear that?"),
        ("That's twice. I can be told twice.", "That's twice. Go to hell. Twice."),
    ],
    "stepmill.collapse": [
        ("My knees - I can't - they're gone -", "My knees - gods - they're gone -"),
        ("It stopped. I fell and it stopped.", "I fell and the bastard stopped. It could always stop."),
        ("No more. There isn't any more.", "No more. There's no bloody more."),
        ("Leave me on the rail. Please. Just leave me here.", "Leave me on the damned rail. Just leave me."),
    ],
    "stepmill.stilled": [
        ("It's still. Who did that? Who's there?", "It's still. Who the hell did that? Who's there?"),
        ("The floor's stopped. Oh, let it stay stopped.", "The floor's stopped. Gods, let it stay stopped."),
        ("You did that. With your own hand. I saw it.", "You did that. Your own bloody hand. I saw it."),
        ("Do hers too. The one past the wall. Do hers.", "Do hers too, damn it. The one past the wall."),
    ],
    "stepmill.moved": [
        ("No - no, it's starting. I'd only just stopped.", "No - damn it, no, I'd only just stopped."),
        ("Here it comes. Up, {first}. Up you go.", "Here comes the bastard. Up, {first}."),
        ("I felt it turn before I saw it. One. Two.", "I felt the damned thing turn before I saw it. One. Two."),
        ("Whoever stopped it, stop it again!", "Whoever stopped it, bloody well stop it again!"),
    ],
    "stepmill.instep": [
        ("That's your foot and mine together. Hear it?", "That's your foot and mine together. Damn, hear it?"),
        ("You've slowed for me. Thank you, whoever you are.", "You've slowed for me. Bless you, whoever the hell you are."),
        ("Left with me. Now right. There. That's company.", "Left with me. Now right. There. That's better than hell alone."),
        ("I'd know those feet anywhere now.", "I'd know those damned feet anywhere now."),
    ],
    # ---- said by a woman in another device of the hall when she first sees it
    "sight.stepmill": [
        ("They're climbing. All of them. And none of them gets any higher.", "They're climbing, all of them, and not one gets any bloody higher."),
        ("I thought it was rain. It's feet.", "I thought it was rain. Gods. It's feet."),
        ("There's a woman in every rib of that thing.", "There's a woman in every rib of that damned thing."),
        ("Walk slower, all of you! It needs you!", "Slow down, the lot of you! The bastard needs you!"),
    ],
}

THOUGHTS = {
    "stepmill.enter": ["Six stalls. Six rails. Worn smooth.", "Don't look at the gap behind the step.", "Whoever stood here last was taller."],
    "stepmill.climb": ["The rail is worn where other hands were.", "It isn't steep. It's only long.", "I'm the river and the wheel both.", "Somebody's bread is moving on a belt because of me."],
    "stepmill.count": ["Count and there's an end. Even if I make it up.", "The ninth step is loose.", "At ten thousand I'll allow myself to cry."],
    "stepmill.resist": ["Slow enough to cost them. Not so slow it burns.", "It waits a breath before it punishes. I can use a breath.", "It can have my legs. It can't have me wanting to."],
    "stepmill.whisper": ["She has a mountain accent.", "Learn her name before they take her off.", "It's easier to be brave through a wall."],
    "stepmill.stumble": ["That was close.", "Look at your feet. No, don't look at your feet.", "The crown caught me. I hate that it caught me."],
    "stepmill.slump": ["The bone is cold on my cheek. Stay there.", "So it can stop.", "Just until the next one."],
    "stepmill.despair": ["Down is the same as up here.", "If I'd run that night. If I'd only run.", "They'll wear these steps out and grow more."],
    "stepmill.pulse": ["Don't scream. She'll hear, next door.", "Next time, slower than that.", "It isn't angry. That's the worst of it."],
    "stepmill.collapse": ["The step stopped. Remember that. It stops.", "Get up before they come.", "I had one more in me. I thought I had one more."],
    "stepmill.stilled": ["A person did that.", "My legs are still going, inside.", "Keep quiet and it may stay."],
    "stepmill.moved": ["I knew it wouldn't last.", "Something came to the gear box. I heard its feet.", "It was a good rest. Keep it."],
    "stepmill.instep": ["Two of us make it a dance. A bad one.", "She's favouring her left.", "I'm not alone in here. I'm not."],
    "sight.stepmill": ["None of them looks round.", "So that's what turns the belts.", "I walked past stairs every day and never thanked one."],
}

PERSONA = ("You climb the Endless Stair, one of six women in a row of ribbed stalls, each on her own turning length of a great drum half sunk in "
           "a pit. A paddle-step comes down to meet your foot, you climb it, it sinks away and the next one comes; you never rise. Your hands rest "
           "in soft loops on a rail of bone at your chest, and a Thrall Crown on your head drives your legs. The drum turns a shaft that "
           "drives the belts and wheels of the whole hive: when you drag your heels they slow, and the crown answers with a white pulse of pain. "
           "If you are spent, your step stops under you. Partitions hide the others, but you hear every footfall and can whisper to the woman "
           "on either side.")

WORDS = {"climb": "climbing the stair", "count": "counting her steps", "resist": "dragging her heels", "whisper": "whispering past the partition",
         "stumble": "stumbling on the steps", "slump": "slumped on the rail", "despair": "climbing in despair"}
PAINS = "the crown that lifts my knees for me and the steps that never end"

DONE = {
    "stopstall": "Her step sinks level and stands. She leans on the rail and breathes.",
    "crown": "The crown lets go, dead weight in your hands.",
    "free": "She steps off onto a floor that stays where it is.",
    "salve": "Cool gel over the raw places. She lets out a breath.",
    "guide": "The rail settles true. Six pairs of shoulders come down.",
    "jam": "The drum grinds, shudders and stands. Overhead the shaft runs down.",
    "cover": "The cover comes up on strings of grease.",
    "slip": "The shaft drops off its gear and spins free.",
    "cams": "The cams sit wrong now. The hive will count the wrong climbers.",
    "bolts": "The stall bolts drop, one after another.",
    "cell": "The gear lamp goes dark in your hand.",
}
DONE = {("stepmill", k): v for k, v in DONE.items()}
LOG = {("stepmill", "cascade"): "Torque {t}: {what} stopped", ("stepmill", "slump"): "{name} slumped: her stall stopped"}
