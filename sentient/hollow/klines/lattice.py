"""Her words in the Reckoning Lattice: a miller's book-keeper who has met false weights before, a grandmother who counts
stitches, a schoolmistress, a card player, a shepherd who counts in the old hill words.  The machine only wants their
arithmetic, and keeps the skulls of the ones who gave it all of theirs.  (plain, strong): the strong one swears or says what she would not say aloud, and is a line of its own."""

LINES = {
    "lattice.enter": [
        ("Six chairs, and mine still warm. Who sat here? Where is she now?", "Six chairs and mine's still warm. Where the hell is she now?"),
        ("What is it putting on my hair? It weighs nothing. That's worse.", "What the devil is it putting on my hair? It weighs nothing. That's worse."),
        ("I kept books for a miller. Is that why? Because I can add?", "I kept books for a miller. Is that bloody why? Because I can add?"),
        ("Don't look at the ball of light. Look at the women. Good evening, all.", "Don't look at the damned light. Look at the women. Evening, all."),
        ("There's a skull set in the back of my chair. I saw it, coming in. And tags.", "There's a bloody skull in the back of my chair. And tags. With names on."),
        ("A chair with arms, like a judge's. Which of us is being judged?", "A chair like a judge's. Fine. I find the lot of you guilty, damn you."),
    ],
    "lattice.reckon": [
        ("Carry the four. Whose four is it? It isn't mine.", "Carry the four. Whose bloody four is it? It isn't mine."),
        ("Twelve lamps in a street. Three out by midnight. Why do I know that?", "Twelve lamps, three out by midnight. Why the hell do I know that?"),
        ("Yan, tan, tethera. Sheep, I'll count for you. Only sheep.", "Yan, tan, tethera. You'll get sheep from me, you devil, and only sheep."),
        ("It's easier if I let it run. Like knitting while somebody talks.", "It's easier if I let the damned thing run. Like knitting while a fool talks."),
        ("There are two watchmen at that gate and one of them drinks. Oh. Oh no.", "Two watchmen, and one of them drinks. Oh, damn it. Damn it, no."),
    ],
    "lattice.collude": [
        ("Eleven. We all say eleven. Don't look at me, just say eleven.", "Eleven. We all bloody say eleven. Don't look at me, just say it."),
        ("I dealt cards for nine years. Keep your face as it is, dear.", "I dealt cards nine years and never got caught, damn my eyes. Keep your face still."),
        ("A thumb on the scale, that's all. The miller taught me that.", "A thumb on the scale. The old bastard at the mill taught me that."),
        ("Tell it the ford is guarded. Forty men. Big ones.", "Tell it the ford is guarded. Forty men, all of them ugly as sin."),
        ("You take the hour, I'll take the road. We'll both be wrong together.", "You take the hour, I'll take the road. We'll both be damned well wrong."),
    ],
    "lattice.dissent": [
        ("No. Seven nines are sixty-three, and that was never a road at dusk.", "No, damn you. Seven nines are sixty-three, and people are not figures."),
        ("I taught school for twenty years. I know when I'm being led.", "I taught school twenty years. I know when some bastard is leading me."),
        ("Do it again. I don't agree. Do it again. I still don't agree.", "Do it again. I don't agree. Go on, all bloody night, I don't agree."),
        ("The rest of you may nod. My head is my own and it says no.", "Nod if you like. My head's my own, and it says go to hell."),
        ("Who lives on that road? Did you put that in your sum?", "Who lives on that road? Put their names in your damned sum."),
    ],
    "lattice.strain": [
        ("There's a nail behind each eye. Somebody turn that light down.", "There's a nail behind each eye. Turn that bloody light down."),
        ("I've lost my place. I had it a moment ago. I had it.", "I've lost my place, damn it. I had it. I had it."),
        ("Let me shut my eyes. I'll still count. No, I won't.", "Let me shut my eyes. I'll still count. Like hell I will."),
        ("My gran got heads like this. Vinegar and a dark room.", "My gran got heads like this. Vinegar, a dark room, and god help who knocked."),
    ],
    "lattice.drift": [
        ("The numbers are snow. Let them come down.", "The numbers are only snow. Let the damned things come down."),
        ("I was somebody with a blue door. How many steps up to it?", "I had a blue door. How many steps? Hell. How many steps?"),
        ("Six of us breathing. That one I can count.", "Six of us breathing. That's the one damned sum I trust."),
        ("Is it still today? It adds the days so quickly.", "Is it still today? It eats the damned days so quickly."),
    ],
    "lattice.panic": [
        ("Those aren't my thoughts! Something is thinking with me!", "Those aren't my thoughts! Gods, something is thinking with me!"),
        ("Take it off my head! Please, take it off!", "Take it off my head! Take the damned thing off me!"),
        ("I can't stop adding! I can't find the end of it!", "I can't stop adding! Gods, there's no end to it!"),
        ("The hand is closing! Look up - it's closing on us!", "The hand's closing! Hell, look up - it's closing on us!"),
    ],
    "lattice.despair": [
        ("I counted a road for them. Somebody walks home on that road.", "I counted a road for the bastards. Somebody walks home on that road."),
        ("It never needed to frighten me. It only needed me to be good at sums.", "It didn't need to scare me. It just needed me to be good at bloody sums."),
        ("There's room on the cord behind me for one more tag. I counted. Of course I did.", "One more tag fits on that cord. I bloody counted. Of course I did."),
        ("What's {town} to them? A number. I gave them the number.", "What's {town} to them? A damned number. And I gave it to them."),
        ("I used to like it. The quiet, the ink, the column coming out right.", "I used to love it when a column came out right. Damn them for that."),
    ],
    # ---- what the ring does (the row's events)
    "lattice.sum": [
        ("There, that light on the floor. That's a sum done. What did we say?", "There, on the floor. That's a sum done. What the hell did we say?"),
        ("It came out even. I felt it come out even. I hate that it feels good.", "It came out even, and damn me, it feels good. I hate that."),
        ("A road and an hour. Somebody remember it. Say it back to me.", "A road and an hour. One of you bloody well remember it."),
        ("Six of us, one answer. My class never managed that.", "Six of us, one answer. My class never bloody managed that."),
    ],
    "lattice.home": [
        ("{town}. It said {town}. No - no, that's mine, that's my own street!", "{town}. The bastard said {town}. That's my own street!"),
        ("Not {town}. Take any other. Oh, listen to me. Take none of them.", "Not {town}, damn you. Not any of them. Not one."),
        ("My {kin} walks that road. I gave it the hour. I gave it the hour!", "My {kin} walks that road. Gods forgive me, I gave it the hour!"),
        ("So that's what we're for. All right. Then I know what I'm for, too.", "So that's what we're for. Right, you bastard. Now I know what I'm for."),
    ],
    "lattice.false": [
        ("It took it. Don't smile. Nobody smile.", "It bloody took it. Don't smile. Nobody smile."),
        ("Forty men at the ford. I made them up. I gave one a wooden leg.", "Forty men at the ford. I gave one a wooden leg, the poor bastard."),
        ("There goes a wrong number, out into the world, with my love.", "Off goes a wrong number with my love, and be damned to them."),
        ("Somebody sleeps tonight and won't know why. That'll do me.", "Somebody sleeps tonight and won't know why. That'll bloody do me."),
    ],
    "lattice.check": [
        ("It's going back over it. It knows. Look bored, everyone.", "It's going back over it. Hell, it knows. Look bored, everyone."),
        ("The beads have stopped. Oh, I don't like that they've stopped.", "The beads have stopped. Damn, I don't like that at all."),
        ("I must have dropped a figure. My mistake. An old woman's mistake.", "Dropped a figure, did I? My mistake. Choke on it."),
        ("It found the one. It didn't find the other two.", "It found the one. It never found the other two, the blind bastard."),
    ],
    "lattice.ache": [
        ("Here it comes. Just behind the left eye, like weather.", "Here it comes. Behind the left eye, like damned weather."),
        ("Slower, please. My head isn't a mill.", "Slower, damn you. My head's not a mill."),
        ("Is it only me? Does yours hurt when it turns?", "Is it only me? Does yours hurt like hell when it turns?"),
        ("I'd give a week's bread for a dark cellar.", "I'd give a week's bread for a dark bloody cellar."),
    ],
    "lattice.spent": [
        ("It let go. It's off my hair. Is that my own quiet in there?", "It let go. Gods, is that my own quiet in there?"),
        ("That's all there is. The well's dry. Come back tomorrow. Don't.", "That's it, the well's dry. Come back tomorrow. Or go to hell."),
        ("Two and two. Two and two are... no. Good.", "Two and two are... no idea. Good. Bloody good."),
        ("I'm out, my dears. Sit up straight. Give it nothing for free.", "I'm out. Sit up straight, all of you, and give the bastard nothing for free."),
    ],
    "lattice.quiet": [
        ("It's stopped. Listen. You can hear people.", "It's stopped. Hell, listen. You can hear people."),
        ("Quick, while it's quiet. What are your names?", "Quick, while the damned thing's quiet. What are your names?"),
        ("I'd forgotten my own head had this much room in it.", "I'd forgotten my own damned head had this much room in it."),
        ("Somebody did that. That didn't happen by itself.", "Somebody did that. Bless them, somebody bloody did that."),
    ],
    "lattice.phrase": [
        ("That wasn't a number. That was a voice. Somebody's here.", "That wasn't a number. That was a voice, damn it. Somebody's here."),
        ("Say it once more. I'll put it where the sums can't find it.", "Say it once more. I'll hide it where these bastards never look."),
        ("Tell {town} to change their hours. Tell them to walk in twos.", "Tell {town} to change their hours, for god's sake. Walk in twos."),
        ("I heard you. I'm {first}. Count me, will you?", "I heard you. I'm {first}. Count me, damn it."),
    ],
    # ---- said by a woman in ANOTHER device who sees it
    "sight.lattice": [
        ("They're only sitting there. Six of them, looking at a light.", "They're only sitting there. Why the hell is that the worst one?"),
        ("There's a skull in the back of every chair. She sat there first, that one.", "A skull in every damned chair. She sat there first, that one."),
        ("Look up. It's a hand. They're sitting in its palm.", "Look up. Gods, it's a hand. They're sitting in its palm."),
        ("Their lips are moving, all six. All the same word.", "Their lips are moving. Hell, it's all the same word."),
        ("One of them shook her head. Did you see? She told it no.", "One of them shook her head. She told the bastard no."),
    ],
}

# what she does NOT say: shorter, truer, often at odds with the line she just spoke
THOUGHTS = {
    "lattice.enter": ["Five faces. Learn them left to right.", "It didn't even ask me my name.", "The cuffs are padded. Somebody thought about that.", "Seven tags on the next chair. Two on mine. Why only two?"],
    "lattice.reckon": ["If I'm quick, it hurts less. That's how it gets you.", "I wonder what I'm adding up. No. Don't wonder.", "Thirteen carts. Thursday. The bridge."],
    "lattice.collude": ["The one on my left just did it too. She did.", "Wrong by a little. A little is what nobody checks.", "Lord, I haven't had this much fun in weeks. What is wrong with me?"],
    "lattice.dissent": ["It aches more when I fight it. Good. Then it's working.", "Somebody has to be the bad pupil.", "I can hear it going round me like water round a stone."],
    "lattice.strain": ["Close them. Just for one breath.", "One more and I'll be let go. Or is that what it wants?", "Gran, the vinegar."],
    "lattice.drift": ["Four steps. There were four steps to the blue door.", "Somebody is humming. It might be me.", "I'll come back in a minute."],
    "lattice.panic": ["Which of these is me?", "Out. Out of my head.", "Breathe. Say your own name. Say it."],
    "lattice.despair": ["I know how to do nothing else. That's why I'm here.", "They'd have got the number from someone.", "The ink used to stain my thumb. It's all gone."],
    "lattice.sum": ["It sounded so sure.", "Remember: road, hour. Road, hour.", "How many has it done today without me noticing?"],
    "lattice.home": ["Third door past the well. Not that. Never give it that.", "Next one goes wrong. The next one goes wrong if it kills my pride.", "I was homesick a minute ago. How dare it."],
    "lattice.false": ["That was the best sum of my life.", "Don't get greedy. One in three.", "I hope she saw. The one on the end."],
    "lattice.check": ["Dull. Be dull. Be a stupid woman with a headache.", "Next time let the quiet one start it.", "It can count liars, then."],
    "lattice.ache": ["Look at the floor. The floor doesn't turn.", "If I tell them it hurts, they'll all feel it.", "How much further till it spits me out?"],
    "lattice.spent": ["Who will count for the others now?", "I can hear my own feet.", "I won't miss it. I won't."],
    "lattice.quiet": ["An hour, maybe. Use it.", "Don't fall asleep. Yes, do.", "Whoever you are, thank you."],
    "lattice.phrase": ["Not a dream. Dreams don't cough.", "They came down here. On purpose.", "Keep that word away from the sphere."],
    "sight.lattice": ["Nobody's hurting them. Why do I want to run?", "Don't be clever where they can see it.", "What are they adding up?"],
}

PERSONA = ("You sit upright on a tall throne of bone, one of six in a ring, your forearms in padded cuffs, under great jointed fingers that close "
           "overhead. In the back of every throne, facing out, is set the skull of a woman who counted here before, and under it hang tags with the names of others. A light ring of bone stands on your hair, and filaments as fine as frost run up from it. In the middle a sphere of glyphs turns, and numbers go through your "
           "head that you did not put there: carts, lamps, watchmen, an hour, a road. Nothing gives you orders. It only listens while six of you "
           "do its sums, and by the sums it chooses where to take people. Your head aches the longer it goes on; when it has had enough of your "
           "strength it lets you go to rest. You can count for it. You can argue with every figure, which it hears, and which makes your own "
           "head worse. Or you and the women beside you can agree, without a word, on the same wrong number; it mostly believes that, and "
           "sometimes goes back over it. You can talk, low, to the women on either side.")

WORDS = {
    "reckon": "counting with the ring", "collude": "very quietly getting it wrong", "dissent": "arguing with every figure",
    "strain": "worn out, her head aching", "drift": "lost among the numbers", "panic": "panicking under the filaments",
    "despair": "weeping without a sound",
}
PAINS = "the numbers that go round behind my eyes and the hand of bone over my head"

DONE = {
    ("lattice", "pause"): "The sphere slows and stands. Six pairs of shoulders come down.",
    ("lattice", "lift"): "The ring of bone goes up off her hair like breath off a window. She blinks at you.",
    ("lattice", "easeseat"): "The ring lets her go. She is only sitting now.",
    ("lattice", "soothe"): "Cool gel at her temples. The line between her brows goes.",
    ("lattice", "free"): "The cuffs fold back. She stands, one hand on the bone, and looks round at the other five.",
    ("lattice", "housing"): "The hatch on the root stands up. One sign in three parts burns under it.",
    ("lattice", "rings"): "Three rings fall into line, and the sphere hesitates.",
    ("lattice", "closeh"): "The hatch shuts. Somewhere in the next sum there is a number of yours.",
    ("lattice", "hood"): "Six dark blades swing down round the sphere. The room goes quiet, and six women breathe out.",
    ("lattice", "whisper"): "You say one number, low. It goes from mouth to mouth round the ring without anyone turning her head.",
    ("lattice", "cell"): "It comes out of the hub with a click, warm as a cup.",
}
LOG = {
    ("lattice", "sum"): "A sum: {words}",
    ("lattice", "collusion"): "The cross-check failed. Sum thrown away. Cause: arithmetic.",
    ("lattice", "spent"): "Mind spent: {name}. Filaments lifted.",
    ("lattice", "relay"): "Filaments let down again: {n}.",
    ("lattice", "read"): "Slates read. Slates wiped.",
    ("lattice", "restart"): "Hood removed. No one was seen.",
    ("lattice", "pause"): "The ring is at rest. No order found.",
}
