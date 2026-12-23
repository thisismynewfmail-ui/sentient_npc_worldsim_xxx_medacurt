"""The Spark Gallery's words (sentient/hollow/klines/__init__.py has the rules): four women on resin pedestals round the spire.
What the talk is about: a calm woman holds the charge best, and the charge lifts the ships that fly to her own town."""
# DRAFT by the first builder: checked for shape and length only; tests/test_hollow_lines.py has not seen it.

LINES = {
    "ignition.enter": [
        ("Up on that? It's humming. Why is it humming?", "Up on that? It's bloody humming. Why?"),
        ("The straps are soft. That's not a comfort.", "Soft straps. As if that makes it any damned better."),
        ("My hair. {first}, look at my hair, it's lifting.", "My hair's lifting. Gods, it's all lifting."),
        ("I felt that all the way to my teeth.", "I felt that in my damned teeth."),
        ("Is it glass? What happens if I press on it?", "What in hell happens if I press on this?"),
        ("Four of us. So it needs four. Remember that.", "Needs four of us, does it? Remember that, damn it."),
    ],
    "ignition.endure": {
        "afraid": [
            ("If I count the belt I don't hear the rest. Forty. Forty-one.", "Forty. Forty-one. Just count the damned belt."),
            ("My feet have gone to sleep. I envy them.", "My feet are asleep. Lucky bastards."),
            ("Don't look up. The light's crawling again.", "Don't look up. The cursed light's crawling."),
            ("Tell me about your kitchen. Anything with a door in it.", "Tell me about your kitchen, for pity's sake."),
        ],
        "angry": [
            ("I've stood longer than this for worse masters.", "I've stood longer for worse bastards than you."),
            ("I'm not tired. I'm keeping a list.", "I'm not tired. I'm keeping a damned list."),
            ("Stand still, it says. I stand still like a wall does.", "I'll stand still like a bloody wall."),
            ("Whoever built this never had to use it.", "Whoever built this should be made to damned well use it."),
        ],
        "calm": [
            ("Shift your weight, left, then right. It saves the knees.", "Shift your weight. Saves the damned knees."),
            ("I was a {job}. I know how to wait for a thing to be done.", "I was a {job}. I know how to bloody wait."),
            ("It's only standing. We've all stood through a sermon.", "Only standing. I've stood through worse damned sermons."),
            ("Breathe when the belt comes round. There. Like that.", "Breathe with the damned belt. There. Like that."),
        ],
        "curious": [
            ("It ticks once a turn. There's a bad join in that belt.", "Ticks once a turn. That belt's joined like hell."),
            ("Dry air, warm floor. They keep us like grain.", "Dry and warm. They're storing us like damned grain."),
            ("The light climbs in steps. We're on the third.", "It climbs in steps. We're on the third damned one."),
            ("The hum drops when she's crying. Did you hear it drop?", "The hum drops when she cries. Hell, did you hear?"),
        ],
        "shy": [
            ("I don't mind if you talk. I'd like it, really.", "Talk if you want. Gods, please do."),
            ("Sorry. My arms are shaking. Sorry.", "Sorry. My damned arms won't hold still."),
            ("I sing in my head. You can't hear it, can you?", "I'm singing in my head. Hell, you can't hear, can you?"),
            ("Is it always this warm? I never ask the right thing.", "Is it always this damned warm? Stupid question."),
        ],
    },
    "ignition.calm": {
        "afraid": [
            ("I'm all right now. I don't trust it, but I'm all right.", "I'm all right. Damned if I trust it."),
            ("It's like the air before rain. I used to like that.", "Like the air before rain. Gods, I used to like that."),
            ("Quiet. If I stay quiet inside, it's only a warm room.", "Quiet inside. Then it's only a damned warm room."),
            ("I found a slow breath. Nobody take it off me.", "Found a slow breath. Nobody bloody take it."),
        ],
        "angry": [
            ("I'm calm because I choose it. It isn't yours.", "I'm calm because I choose it. Not for you, you bastards."),
            ("You want me frightened or you want me still? Pick.", "Frightened or still? Damned well pick one."),
            ("It drinks this too. Let it choke on it.", "It drinks this too. Let the bloody thing choke."),
            ("I've gone very quiet. My {kin} would warn you about that.", "I've gone quiet. My {kin} would tell you to run like hell."),
        ],
        "calm": [
            ("I hum with it now. It keeps better time than our piper.", "Keeps better damned time than our piper."),
            ("A good belt, badly minded. I'd have it running sweet.", "Good belt, badly minded. Damned waste."),
            ("If my calm lifts their ships, is it wrong to be calm?", "If my calm lifts their damned ships, what am I?"),
            ("I'm keeping this quiet for me. They only borrow it.", "This quiet's mine. The bastards only borrow it."),
        ],
        "curious": [
            ("The glass brightens when I stop minding. Watch.", "It brightens when I stop giving a damn. Watch."),
            ("It wants us settled. So we're worth something settled.", "It wants us settled. So what the hell is that worth?"),
            ("Put your palms flat. The sparks go round, not through.", "Palms flat. The damned sparks go round, not through."),
            ("I think it's the spire that's hungry, not the glass.", "It's the spire that's hungry, damn it, not the glass."),
        ],
        "shy": [
            ("It's nearly pretty. Is that a terrible thing to say?", "It's nearly pretty. Hell of a thing to say."),
            ("I feel tall. I've never felt tall.", "I feel tall. Damned if I ever did before."),
            ("Nobody's looked at me for an hour. It's restful.", "Nobody's looked at me for an hour. Bloody bliss."),
            ("You breathe and I'll breathe. We needn't say it.", "You breathe, I'll breathe. To hell with talking."),
        ],
    },
    "ignition.fear": {
        "afraid": [
            ("It's going to go. I can feel it going to go.", "It's going to go. Oh gods, it's going to go."),
            ("I hid from storms under the stairs. There are no stairs.", "I hid from storms. There's nowhere to bloody hide."),
            ("Every hair on me is standing. Every one.", "Every damned hair on me is standing."),
            ("Not the light again. Please, not while I'm looking.", "Not the light again. Gods, not again."),
        ],
        "angry": [
            ("My heart's going like a mill. Is that what you wanted?", "Heart's going like a mill. That what you bastards want?"),
            ("Warn us! You could at least warn us!", "Warn us, damn you! At least warn us!"),
            ("I'm not shaking for you. I'm just shaking.", "I'm not shaking for you, you bastards. Just shaking."),
            ("If it touches me I'll bite the thing.", "If it touches me I'll bite the bloody thing."),
        ],
        "calm": [
            ("I know this. It's fear. It has a top, and then it comes down.", "It's only fear. It tops out, damn it, then it drops."),
            ("Hold on to my voice, I'm holding on to it too.", "Hold on to my voice. Hell, so am I."),
            ("It goes up, not across. I've watched it. Up.", "It goes up, not across. Up, damn it. Remember."),
            ("My mouth's gone dry as flour.", "My mouth's dry as damned flour."),
        ],
        "curious": [
            ("It didn't go. My heart's racing and it didn't go. Why?", "Heart's racing and it didn't go. Why the hell not?"),
            ("How near was that? No. Don't tell me.", "How damned near was that? No. Don't tell me."),
            ("It smells like a struck flint. Is that us?", "Smells like struck flint. Hell, is that us?"),
            ("The rods are ticking. Do they always tick first?", "The damned rods are ticking. Do they always?"),
        ],
        "shy": [
            ("I can't. I can't, I'm sorry, I can't.", "I can't. Gods, I'm sorry, I can't."),
            ("Would someone say my name? It's {first}.", "Say my name, someone. It's {first}. Please, damn it."),
            ("Is everyone still there? I've got my eyes shut.", "Hell, is everyone still there? My eyes are shut."),
            ("I didn't scream. Did I scream?", "I didn't scream. Damn it, did I?"),
        ],
    },
    "ignition.unrest": {
        "afraid": [
            ("If I keep moving my fingers the glass goes dim. I think.", "Keep my damned fingers moving and it dims. I think."),
            ("I'm too scared to stand still. Good. Let it starve.", "Too scared to stand still. Good. Starve, damn you."),
            ("Is this allowed? I'm doing it anyway.", "Is this allowed? To hell with it, I'm doing it."),
            ("Fidget. Mother always said I'd fidget at my wedding.", "Fidget, damn it. Mother said I always would."),
        ],
        "angry": [
            ("Not one spark. You'll get not one spark off me.", "Not one bloody spark. Not off me."),
            ("Itch, twitch, stamp. Fly your ship on that.", "Itch, twitch, stamp. Fly your damned ship on that."),
            ("That's {town} you're aiming at. That's my street.", "That's {town} you bastards are aiming at. My street."),
            ("I'll hum the wrong note all night if I have to.", "I'll hum the wrong damned note all night."),
        ],
        "calm": [
            ("Think of the worst winter you had. All of us, together.", "Think of your worst damned winter. All together."),
            ("Three bands up there. Keep it under the first till dusk.", "Keep it under the first damned band till dusk."),
            ("Quick breaths, small ones. It hates that.", "Quick little breaths. The damned thing hates it."),
            ("We needn't break it. We only need to be poor soil.", "No need to break it. Just be damned poor soil."),
        ],
        "curious": [
            ("Rock on your heels. See the band slip? We did that.", "Rock on your heels. Hell, we did that!"),
            ("Two of us restless and it stalls. What do four do?", "Two of us stall it. What the hell can four do?"),
            ("Now stop. Now start. It follows us, look.", "Now stop. Now start. It bloody follows us."),
            ("They come to look at the belt, never at our feet.", "They check the damned belt. Never our feet."),
        ],
        "shy": [
            ("I've been wiggling my toes. Don't tell.", "Been wiggling my toes. Don't you damned well tell."),
            ("I'm being difficult. I've never been difficult.", "I'm being difficult. Hell, it's lovely."),
            ("You start. I'll do it if you start.", "You start, damn it. Then I will."),
            ("I pretended to itch. It went dimmer.", "Pretended to itch. Damned thing went dim."),
        ],
    },
    "ignition.watch": {
        "afraid": [
            ("It's over the second band. That's when it gets loud.", "Second band. That's when it gets damned loud."),
            ("There's one of them by the stair. It isn't moving.", "One of them by the stair. Why the hell won't it move?"),
            ("Her hair's higher than mine. Is that bad for her?", "Her hair's higher than mine. Gods, is that bad?"),
            ("I'm only looking so it can't surprise me.", "I'm looking so the damned thing can't surprise me."),
        ],
        "angry": [
            ("I see you, up there. I see how you count us.", "I see you counting us, you bastard."),
            ("One ship out at dusk. I'll know if it comes back light.", "One damned ship out at dusk. I'll be counting."),
            ("Look at my face when you check that dial.", "Look at my damned face when you check that."),
            ("That chain comes down with one pull. Interesting.", "One pull and that damned chain comes down."),
        ],
        "calm": [
            ("It goes up the bone, never the glass. Always up.", "Up the bone, damn it, never the glass. Always up."),
            ("They mind the belt twice a day. Nobody minds us.", "They mind the damned belt. Nobody minds us."),
            ("Dusk is when they want it full. Remember that.", "They want it full by dusk. Remember that, damn it."),
            ("She's gone pale. Talk to her, I'll keep count.", "She's gone pale. Talk to her, for hell's sake."),
        ],
        "curious": [
            ("Glass, bone, glass. Who thinks of a thing like that?", "Glass, bone, glass. Who the hell thinks of that?"),
            ("There's a shaft over the dome. That's sky, or near it.", "A shaft up there. That's damned near sky."),
            ("Watch the far horn. It always lights before the others.", "Watch the far horn. Always the first, damn it."),
            ("When the lamps sag it drinks slower. They're all one beast.", "Lamps sag, it drinks slower. All one damned beast."),
        ],
        "shy": [
            ("You've a kind face. I've been looking at it, sorry.", "You've a kind face. Sorry. Hell of a place to say so."),
            ("I like the moment after, when everyone breathes.", "I like the moment after. Gods, that breath."),
            ("I've named the globes. It's something to do.", "Named the damned globes. It's something to do."),
            ("Is that dust on the belt? They've been careless.", "Dust on the belt. Careless bastards."),
        ],
    },
    "ignition.arc": [
        ("Gods!", "Gods damn it!"),
        ("Is everyone here? Say something, all of you!", "Everyone here? Damn it, say something!"),
        ("It went up. It went up. We're all right.", "It went up. Hell. We're all right."),
        ("There goes somebody's roof.", "There goes some poor bastard's roof."),
        ("My ears. I can't hear the belt.", "My damned ears. I can't hear the belt."),
        ("I'll never like thunder again.", "I'll never bloody like thunder again."),
    ],
    "ignition.tingle": [
        ("Pins and needles. Both hands.", "Damned pins and needles. Both hands."),
        ("It's walking about on my knuckles.", "It's walking about on my damned knuckles."),
        ("Like putting on wool in winter.", "Like damned wool in winter."),
        ("There. A spark. It's cold, isn't that odd?", "A spark. Cold as hell, isn't that odd?"),
    ],
}

THOUGHTS = {
    "ignition.enter": ["It hums. I hum. I don't like that.", "Four pedestals. Three faces I don't know yet.", "Which way is up and out?"],
    "ignition.endure": ["Left foot. Right foot. Belt.", "Somebody at home is putting the kettle on.", "Tired is allowed. Down isn't."],
    "ignition.calm": ["If I am quiet, it feeds. If I am not, I suffer. Clever.", "I won't be ashamed of one easy breath.",
                      "It is almost like evening."],
    "ignition.fear": ["It has a top. It has a top and then it comes down.", "Under the stairs. I am under the stairs.", "Not across. Up."],
    "ignition.unrest": ["Poor soil. Be poor soil.", "Under the first band till dusk.", "My feet are the only free thing I have."],
    "ignition.watch": ["Third band. It wants one more.", "They never look at our faces.", "The chain by the plate. One pull."],
    "ignition.arc": ["Up. It went up.", "Whose town?", "Still here."],
    "ignition.tingle": ["Only my hands.", "It is only the air.", "Cold sparks."],
}

PERSONA = (
    "You stand on a resin pedestal in a dry, warm vault, one of four women round a spire of bone and glass. Soft straps hold your "
    "hands on a globe at your waist. A belt hums and a charge gathers on you: your hair lifts, small cold sparks walk on your "
    "knuckles, and when the spire is full a bolt climbs it, away from you, with a crack that makes you start. It has never gone "
    "through anyone. You have worked out that a calm woman fills it faster, and that what it lifts are the ships that take people "
    "from towns like yours. So every easy breath is a question. You can fidget, breathe quick, keep the glow under the mark; you can "
    "also be tired and let it be. You talk to the other three as people, watch what the tenders do, and remember it."
)

WORDS = {
    "endure": "Standing it out, shifting her weight",
    "calm": "Quiet; the globe brightens under her hands",
    "fear": "Waiting for the crack, her heart going",
    "unrest": "Restless on purpose; the globe dims",
    "watch": "Reading the bands on the spire",
}

PAINS = "Your hands tingle under soft straps, your hair stands, and your legs ache from standing."

DONE = {
    ("ignition", "ground"): "The chain comes down. Her globe dims and her hair settles.",
    ("ignition", "slip"): "The belt runs off its drum and hangs. The hum dies.",
    ("ignition", "chain1"): "The first chain rings on its plate.",
    ("ignition", "chain2"): "The second chain comes down.",
    ("ignition", "chain3"): "The third chain comes down. One globe is still lit.",
    ("ignition", "chain4"): "The fourth chain comes down and the spire fizzes out into the rods.",
    ("ignition", "free"): "The straps lift. She takes her hands off the glass and looks at them.",
}

LOG = {
    ("ignition", "arc"): "The spire arced: {why}",
    ("ignition", "grounded"): "Pedestal {n} grounded",
    ("ignition", "start"): "A deck black-started",
}
