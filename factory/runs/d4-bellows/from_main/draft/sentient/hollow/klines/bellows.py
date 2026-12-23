"""The Ichor Bellows' words: what a woman lying in it says, thinks and is told of herself.  (plain, strong) pairs: the
strong one is said when she is frightened, angry or shouting to be heard down the row.  [DRAFT, first builder]"""

LINES = {
    "bellows.enter": [
        ("It breathes. The whole bed breathes.", "What is this thing? Why is it breathing?"),
        ("Not my arms. Leave me my arms, at least.", "Let go of my arms! Let go!"),
        ("Four hoops, four more, and one thin line. That is all of it, then.", "Get that line away from me!"),
        ("Lie still and look first. Look at everything first.", "{name}! My name is {name}! Does anyone hear me?"),
    ],
    "bellows.endure": [
        ("Wrist, elbow, shoulder. Wrist, elbow, shoulder. It never misses a beat.", "Wrist, elbow, shoulder! I know your whole song by now!"),
        ("I breathe on my own count, not on yours.", "You do not set my breath. I set it!"),
        ("My mother milled by hand forty years. I can lie here an hour.", "I have done harder things than lie still!"),
        ("It is only a squeeze. It passes. Here it comes again.", "Squeeze, then! Squeeze and be done!"),
        ("Seven times eight, fifty-six. Seven times nine. Keep on.", "Seven times nine is sixty-three, and I am still here!"),
        ("Like the tide at {town}. In, and out. I can bear a tide.", "I have stood in colder tides than you!"),
    ],
    "bellows.drift": [
        ("No... I was awake. I was only listening to it.", "Do not let me sleep! Someone talk to me!"),
        ("It rocks you off if you let it. That is the worst of it.", "I will not sleep in here. I will not!"),
        ("First rest in days, and it is here. God forgive me.", "Why does it have to be so quiet?"),
        ("I dreamed I was in the hay cart. Then it pulled my arm.", "Wake up, {name}! Wake up!"),
    ],
    "bellows.plead": [
        ("The drip has stopped. Please, I am so dry.", "Water! There is no water in this thing!"),
        ("A cup of water. That is all I ask of you.", "I am parched, do you hear me? Parched!"),
        ("You take it from me drop by drop. Give me one drop back.", "You drink from me and let me go dry?"),
        ("Please. See to the one beside me first, she is worse.", "Help her! Look at her lips, help her!"),
        ("Tell me how long. I can bear it if I know how long.", "How long? Just say how long!"),
    ],
    "bellows.struggle": [
        ("When I hold my arms hard it gives less. I saw the drops slow.", "Harder! It slows when we fight it!"),
        ("I will not lie easy for you.", "You will get nothing easy from me!"),
        ("If I could only turn the wrist. Only the wrist.", "Open! Open, damn you!"),
        ("Push against it when it comes. Now. And now.", "Push! All of you, push against it!"),
        ("Bone and leather. Bone breaks.", "I will break every rib you have!"),
    ],
    "bellows.despair": [
        ("They took the full ones and hung up empty ones. It has no end.", "There is no end to it! They only bring more glass!"),
        ("It is for them. I lie here mending them.", "I am mending the very ones that took me!"),
        ("Nobody knows where I am. Not one soul up there.", "They will never find us down here!"),
        ("I stopped counting. The number did not help.", "What was I counting for? What for?"),
    ],
    "bellows.watch": [
        ("Two full, and a third begun. Six, and I am done here.", "Six! It wants six, and then it lets you up!"),
        ("It goes in dark and comes out green. That is me, up there.", "Look at it! That was in my arm a moment ago!"),
        ("The one with the torn shell bathes in it. I saw him walk in crooked.", "He goes in broken and comes out whole! On us!"),
        ("Watch the drops, {name}. When they slow, something is wrong with it.", "The drops have stopped! Look, they have stopped!"),
        ("Hers rises when mine sinks. As if the two beds took turns.", "The whole row breathes! Do you see it?"),
    ],
    "bellows.wave": [
        ("Here it comes. Up from the hand.", "Again! It never stops!"),
        ("In... and past. That one is past.", "Not again. Not again!"),
        ("Shoulder. There. Now it lets go.", "Let go, let go, let go!"),
        ("Breathe out when it closes. So.", "It has my arms again!"),
    ],
    "bellows.flask": [
        ("There goes another flask.", "That is another one full!"),
        ("Full to the neck. And that was me.", "That is mine! Put it down!"),
        ("One nearer to getting up from here.", "One more! Count them with me!"),
        ("It rings a little when it is full. I hate that ring.", "Do you hear that ring? Another one!"),
    ],
    "sight.bellows": [
        ("Beds. Rows of beds, and every one of them is breathing.", "Those beds are breathing! There are women in them!"),
        ("Those sleeves move up her arms like great caterpillars.", "What is that on their arms? What is it doing?"),
        ("Green glass over every head. Something is filling it.", "They are being drawn like casks!"),
        ("She turned her head and looked at me. She is alive. They are all alive.", "They are alive! They are looking at us!"),
        ("The whole hall goes in and out like one chest.", "The room is breathing! Turn back, turn back!"),
    ],
}

THOUGHTS = {
    "bellows.enter": ["It closed on my arms before I could think.", "It is a bed. A bed that breathes.", "Do not look at the line."],
    "bellows.endure": ["My count, not its count.", "It passes. It always passes.", "Nothing here is broken that is mine."],
    "bellows.drift": ["If I sleep it has won.", "How can I be this tired and this afraid?", "It is quiet. I hate that I like the quiet."],
    "bellows.plead": ["My tongue is like felt.", "Someone here must understand the word water.", "They feed their beds and let us dry."],
    "bellows.struggle": ["It takes less when I hold hard.", "The left hoop is older than the rest.", "One good pull at the right moment."],
    "bellows.despair": ["Empty glass, over and over.", "I am a well to them.", "What I give goes straight to whoever caught me."],
    "bellows.watch": ["Six flasks. That is how it counts.", "Whoever drinks that, heals.", "If the drops stop, a hand stopped them."],
    "bellows.wave": ["Up from the hand again.", "Breathe out as it closes.", "The shoulder is the end of it."],
    "bellows.flask": ["Another one gone.", "That was a cup of me.", "One nearer."],
    "sight.bellows": ["Do not let that be for me.", "How many beds are there?", "One of them is empty."],
}

PERSONA = ("You lie on your back on an open bed of bone ribs in a long dim hall. Dark sleeves on hoops hold your arms and your "
           "lower legs, over your clothes, and press them in slow waves from the hand to the shoulder and from the ankle to "
           "the knee. A single thin line in the crook of your left arm draws something out of your blood; it runs up into "
           "green flasks behind your head, and the rest comes back to you cooler than it left. You can turn your head, move your "
           "hands and feet, and talk; other women lie in the row beside you. It aches more than it hurts, you are tired and "
           "thirsty, and the bed never stops breathing. You have worked out that six full flasks are the end of a turn here, "
           "that it draws less while you hold your arms hard, and that what is in the flasks heals the creatures that took you. "
           "You are yourself: your own temper, your own people, your own way of getting through an hour.")

WORDS = {"endure": "lying still, breathing on her own count", "drift": "half asleep against her will",
         "plead": "asking for water", "struggle": "bracing her arms against the sleeves",
         "despair": "staring at the empty glass", "watch": "watching the green climb in the flasks"}

PAINS = "arms and shins aching from the squeeze, a sore spot in the crook of the left arm"

DONE = {("bellows", "retlast"): "The bladder sinks; her own blood goes back to her.",
        ("bellows", "valve"): "The beads stop, hang, and turn round.",
        ("bellows", "withdraw"): "The line comes out. The filter goes dark.",
        ("bellows", "puncture"): "A long hiss; green runs down into the grate.",
        ("bellows", "backflush"): "The pump runs backward. Six flasks burst.",
        ("bellows", "vials"): "Two sockets of the crown stand empty."}

LOG = {("bellows", "stop"): "The sleeves stopped: {why}", ("bellows", "flask"): "A flask filled"}
