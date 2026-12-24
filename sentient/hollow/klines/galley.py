"""The Galley's words (sentient/hollow/klines/__init__.py has the format): what she says and thinks on the benches, and the
panel's answers.  Farm women, ferry women, a cooper, somebody's aunt: most have pulled something heavy before, and all of them
work out in time what the sap is for.  (plain, strong): the strong one is a line of its own, not the plain one with a word in it."""

LINES = {
    "galley.enter": [
        ("A boat. There's no water. Why is there a boat?", "It's a bloody boat. There's no water for a hundred feet. Why is there a boat?"),
        ("Eight seats and seven women looking anywhere but at me.",
         "Eight seats, seven women, and not one of them will damn well look at me."),
        ("I get sick on ferries. I want that known.", "I get sick on ferries, you bastards. I hope you own a mop."),
        ("The oar was moving before I touched it.", "Gods, the oar was moving before I ever touched it."),
        ("Who's drumming? Stop that. Who is that?", "Who the hell is drumming? Tell them to stop."),
    ],
    "galley.row": [
        ("Reach. Bite. Pull. Reach. My father taught me on the lake.",
         "Reach, bite, pull. My father taught me on the lake. He'd burn this place down."),
        ("We row and we row and the wall stays where it is.", "We row like devils and that damned wall stays where it is."),
        ("It's the legs, not the arms. Push with your legs, you'll last.",
         "Push with your legs, damn it, not your arms, or you'll be done by supper."),
        ("Something goes past under the floor every time I pull. Listen.",
         "Every time I pull, something bloody great goes past under the floor. Listen."),
        ("Four thousand and six. Four thousand and seven.", "Four thousand and six. Four thousand and sod the lot of them."),
        ("There's a pulse in the wood. I'd swear it's warm.",
         "There's a pulse in this oar. It's warm, gods help me, like a horse's neck."),
    ],
    "galley.resist": [
        ("No. Pull it yourself.", "No. Pull your own damned oar."),
        ("I'm holding it. Look, I'm holding it, and the whole hull feels it.",
         "I've got it stopped. The whole bloody hull feels it. Ha!"),
        ("You can have my arms when I'm done with them.", "You'll get my arms when I'm dead, and I'm not dead, you bastards."),
        ("If I drag, the doors drag. I've worked that out. Burn me, then.",
         "If I drag, the doors drag. Go on, burn me. I've worked you out."),
        ("I've been stubborn at people bigger than you.", "I've dug my heels in at bigger bastards than you."),
    ],
    "galley.rest": [
        ("It's in. It's really in. I keep reaching for it.", "The damned oar's in, and I keep reaching for it."),
        ("Look at my hands. I'd forgotten what colour they are.", "Look at the state of my hands. Hell, I'd forgotten they were mine."),
        ("I can hear the others better when I'm not pulling.", "I can hear every one of you better without that bloody oar."),
        ("Seven rowing and one sitting. I don't like being the one sitting.",
         "I'm sat here like a duchess while the rest of you break your damned backs."),
        ("Somebody will come and put it back. Let me count till then.", "Some bastard'll come and put it back. Until then I'm counting."),
    ],
    "galley.slump": [
        ("Give me a minute. Only a minute.", "Give me one damned minute. Is that so much?"),
        ("I can't feel which hand is which.", "Which bloody hand is which? I can't tell any more."),
        ("My arms are still going. They're not, but they are.", "My arms are lying in my lap and they're still bloody rowing."),
        ("Did somebody ask for me? No. Go on without me.", "Go on without me. I'm no damned use to anyone just now."),
    ],
    "galley.whisper": [
        ("Across the keel. You. I'm {first}. What do they call you?",
         "Hey, across the keel. I'm {first}. What the hell do they call you?"),
        ("When she shipped her oar I heard a door groan. Did you hear it?",
         "She shipped her oar and a door groaned. Tell me you bloody heard that."),
        ("Short on the third beat, long on the fourth. Pass it on. They can't see it.",
         "Short on the third beat, long on the fourth. Pass it on. Those bastards can't count."),
        ("Is anybody else from {town}?", "Is any poor soul here from {town}? Anyone at all?"),
        ("Loosen your fingers when you reach. It saves the wrists.", "Loosen your fingers when you reach, or your wrists are damned."),
    ],
    "galley.sing": [
        ("Oh the ferry's late and the river's wide, row, my loves, row...",
         "Oh the ferryman's drunk and the river's wide, row, you devils, row..."),
        ("...and the bread's on the sill, and the lamp's in the door...",
         "...and the bread's on the sill, and to hell with the shore..."),
        ("My gran sang this over the washing. It has eleven verses.", "Gran sang this one over the washing. The filthy verses, too."),
        ("Come on, just the low part. You all know the low part.", "Come on, just the low part. Gods, everyone knows the low part."),
    ],
    "galley.call": [
        ("Down here! In the hull! There are eight of us!", "Down here, damn it! In the hull! There's eight of us!"),
        ("You with the lamp! The valve, the big one - turn it!", "You with the lamp! Turn that damned valve!"),
        ("Don't look at me, look at the pin on the crank!", "Never mind me, pull the bloody pin on the crank!"),
        ("I can hear you! We can't stand up, but we can hear you!", "I can hear you! We can't get up, gods, but we can hear you!"),
    ],
    "galley.despair": [
        ("We're rowing to keep ourselves in. That's what it's for.", "It's for the doors. We're rowing our own damned doors shut."),
        ("{kin} thinks I'm on the late ferry. Still. Every night.", "{kin} thinks I'm on the late ferry. Gods. Every bloody night."),
        ("Nobody ever got anywhere in this boat.", "Nobody ever got one damned yard in this boat."),
        ("I keep looking over my shoulder for the shore.", "I keep looking over my shoulder for the shore. Stupid. Stupid."),
    ],
    # ---- what the hull does
    "galley.white": [
        ("White. It goes white. All right. All right.", "White - gods - it goes white - all right, damn you, all right."),
        ("It heard me stop. It's in my head and it heard me stop.", "It heard me stop. It's in my bloody head and it heard me."),
        ("Three strokes. I got three strokes out of it that time.", "Three strokes I got away with. Worth it, you bastard."),
        ("Like biting a coin. The whole of my skull.", "Like biting a coin with your whole damned skull."),
    ],
    "galley.stroke": [
        ("That drum. I'll hear it in my grave.", "That damned drum. They'll have to bury it with me."),
        ("There. And there. And there.", "There. And there. And bloody there."),
        ("Whose heart is it? Drums don't sound like that.", "That's no drum. Whose bloody heart is it?"),
        ("I tried breathing against it. It won.", "I tried breathing against it. The bastard won."),
    ],
    "galley.time": [
        ("Oh. All of us, that time. Did you feel it?", "Damn. That was all of us. Did you feel that?"),
        ("That's my neighbour's arm I can feel, through the wood.", "I can feel her, through the bloody wood. That's her arm."),
        ("If this were a real boat we'd be across by now.", "In a real boat, damn it, we'd be across by now."),
        ("Eight strangers. One stroke. There's something in that.", "Eight strangers, one stroke. They'll be sorry they taught us that."),
    ],
    "galley.unship": [
        ("It let go of me. I didn't let go. It did.", "It let go. I didn't. Remember that, damn it, I didn't."),
        ("There. It's put itself away. Clever thing.", "It's put itself away, the clever bastard. Fine. Good."),
        ("I'm empty. Knock and you'd hear it.", "I'm bloody empty. Knock on me, you'd hear it."),
        ("Sorry. Sorry, the rest of you. I've nothing left.", "Sorry, the lot of you. There's not a damned thing left in me."),
    ],
    "galley.ship": [
        ("You're warm. Your hands are warm. You're a person.", "Your hands are warm. Gods alive, you're a person."),
        ("Lay it along the keel. Gently. It bites.", "Lay it down easy. The damned thing bites."),
        ("Do the one behind me next. She's worse than me.", "Do her behind me next. She's in a damn sight worse way."),
        ("I'd forgotten my arms could hang.", "Hell. I'd forgotten arms could just hang."),
    ],
    "galley.slack": [
        ("The doors. That was every door in the place. Did you hear?",
         "That was the doors. Every damned door in the place. Did you hear?"),
        ("The wall's let go. The one behind me. It sagged.", "The bloody wall just sagged behind me. Lean on it. It gives!"),
        ("Now. If anybody's coming, now would be good.", "If anybody's coming, for the gods' sake, now."),
        ("They can't hold them shut without us. I knew it.", "They can't hold them shut without us. I bloody knew it."),
    ],
    "galley.hush": [
        ("It's stopped. Nobody say anything. Just listen to it not.", "It's stopped. Shut up, all of you. Listen to it bloody not."),
        ("I can hear eight people breathing.", "Gods. I can hear every one of us breathing."),
        ("Don't start again. Don't start again. Don't.", "Don't you start again. Don't you damned well start."),
        ("My ears are ringing in time.", "My damned ears are still keeping time."),
    ],
    "galley.again": [
        ("No. No, it was quiet. It was quiet a minute ago.", "No - damn it, no - it was quiet a minute ago."),
        ("Here it comes. Reach, everyone. Get your hands up.", "Here comes the bastard. Hands up, everyone, or it'll take your wrists."),
        ("They fixed it. Of course they fixed it.", "They bloody fixed it. Of course they did."),
        ("I'd just remembered a whole song.", "I'd just got a whole damned song back in my head."),
    ],
    # ---- said by a woman in another machine of the hall who sees it for the first time
    "sight.galley": [
        ("They're rowing. There's no water. They're rowing the wall.", "They're rowing. Gods, they're rowing the bloody wall."),
        ("Look what the oars are hung in. That isn't rope.", "Look what they've hung the oars in. That's not rope. Hell, that's sinew."),
        ("Eight of them, one back. Like one animal.", "Eight women and one damned back between them. Like one animal."),
        ("Somebody ought to tell them it doesn't go anywhere.", "It doesn't go anywhere. Has nobody told the poor souls?"),
    ],
}

THOUGHTS = {
    "galley.enter": ["Count them. Eight. I'm the eighth. Whose seat was this?", "The bench is worn in the shape of somebody.",
                     "Don't touch the oar. Don't. Oh."],
    "galley.row": ["The lake. The jetty. The lake. The jetty.", "It's lighter when I hate it less. That's how it gets you.",
                   "Every stroke is a door. I'm sure of it now.", "She's late on every beat, the one in front. She's done in."],
    "galley.resist": ["Hold. Hold. It's going to hurt. Hold.", "The sound changed when I stopped. It needs me.",
                      "One stroke that's mine."],
    "galley.rest": ["Open. Close. Open. They still work.", "Which one of us tires first? Watch the oars, not the faces.",
                    "The lever at the stern. That's what they go to, every time.", "Use this. Don't sleep. Look at everything."],
    "galley.slump": ["Whose hands are those? Oh.", "If I sleep they'll row round me.", "There was something I was going to do today."],
    "galley.whisper": ["She squeezed the oar. That was for me.", "Learn all seven names. Before the lamp turns.",
                       "Say something ordinary to her."],
    "galley.sing": ["If I stop now I'll cry.", "The drum's half a beat behind me. Good.",
                    "Gran would be scandalised. Gran would be so proud."],
    "galley.call": ["Look over here. Please look over here.", "They walk like people.", "Don't let it be one of them wearing somebody."],
    "galley.despair": ["I'm the lock. I'm the lock on my own door.", "The shore's behind me. It's always behind you, rowing.",
                       "Who's fed the cat?"],
    "galley.white": ["It doesn't know what I'm thinking. Only what I'm doing.", "Eight strokes till it cools.", "Cry later."],
    "galley.stroke": ["It never misses. Nothing alive never misses.", "Was that slower? Somebody slowed it.",
                      "Mother's clock had a kinder sound."],
    "galley.time": ["I'm not alone in this. I can feel it in the wood.", "If we can row together we can stop together.",
                    "We were good, just then."],
    "galley.unship": ["Is this what being finished is?", "Nobody's shouting. Why is nobody shouting?", "Let it be someone else's turn."],
    "galley.ship": ["Don't cry on them. They're busy.", "They came down here on purpose.", "Remember the face."],
    "galley.slack": ["Which way was the stair? Left. It was left.", "Somebody did that. Doors don't sigh by themselves.",
                     "An hour. If it's like the last time, an hour."],
    "galley.hush": ["So that's what my own heart sounds like.", "Somebody did this. Somebody's on our side.",
                    "We could talk. We could all just talk."],
    "galley.again": ["It was real, though. It did stop.", "They had to send somebody to mend it. So it breaks.", "Reach. Bite. Pull."],
    "sight.galley": ["I can feel it in my teeth from here.", "Which one's the newest? The one still looking round.",
                     "Where do they think they're going?"],
}

PERSONA = ("You sit on a bone bench in the Galley, a hull turned inside out, one of eight women in two files along a keel. There is no water. "
           "Your wrists are in soft loops on the handle of a long bone oar that goes out through an oarlock strung with sinew, "
           "and it moves to a drum at the head of the benches. A Thrall Crown sits on your head: when you hold the oar back it burns white. "
           "The oars turn a crank, and the crank pumps the sap that holds the doors of this place shut; when the rowing falters you can hear "
           "the doors groan. When you have nothing left the oar slides home by itself and lets you be. What is yours: to pull, to hold back "
           "and pay for it, to whisper across the keel, to sing so the others can bear it. You can feel the other women's arms "
           "through the wood.")

WORDS = {
    "row": "pulling her oar to the drum", "resist": "holding her oar back", "rest": "sitting with her hands in her lap",
    "slump": "slumped over her knees", "whisper": "whispering across the keel", "sing": "singing under her breath",
    "call": "calling out from the benches", "despair": "weeping with her head down",
}
PAINS = "the oar in my hands and the drum that never misses"

DONE = {
    ("galley", "ship"): "The oar slides in and lies along the keel. Her arms come down.",
    ("galley", "shipall"): "Every oar comes home, one after another, like a hand closing.",
    ("galley", "wrap"): "Cloth wound round the loom where her hands go. She flexes her fingers and looks at you.",
    ("galley", "grease"): "Tallow, worked into the oarlock. The oar runs quieter.",
    ("galley", "pad"): "A fold of cloth under the leads. It will bite half as hard.",
    ("galley", "crack"): "The seat lifts a hair. The whole main begins to hiss.",
    ("galley", "openv"): "The valve lies open. Far off, all through the hive, doors sigh.",
    ("galley", "uncouple"): "The pin comes out. The crank swings once, and hangs.",
    ("galley", "crown"): "The leads let go one by one. It comes away in your hands, quite dead.",
    ("galley", "free"): "The loops slide off her wrists. She stands, holding on to you.",
    ("galley", "rise"): "The loops fall open all down the hull. They get up slowly, looking at each other.",
    ("galley", "roll"): "Eight marks drop. The roll says every bench is full.",
}
LOG = {
    ("galley", "slack"): "Main at {s}. Seal-doors slack. Movement of stock not advised.",
    ("galley", "taut"): "Main at {s}. Seal-doors hold.",
    ("galley", "unship"): "{name}: output nil. Oar withdrawn. No waste.",
    ("galley", "ship"): "{name}: oar withdrawn. Cause not found.",
    ("galley", "shipall"): "All oars withdrawn. Cause not found.",
    ("galley", "crown"): "{name}: crown reads nothing.",
    ("galley", "vent"): "Relief open. The main empties to nowhere.",
    ("galley", "shut"): "Relief shut.",
    ("galley", "heal"): "Relief seat regrown.",
    ("galley", "uncoupled"): "Crank off its shaft. Rowers intact. Rowing pointless.",
    ("galley", "coupled"): "Crank coupled. Stroke resumed.",
}
