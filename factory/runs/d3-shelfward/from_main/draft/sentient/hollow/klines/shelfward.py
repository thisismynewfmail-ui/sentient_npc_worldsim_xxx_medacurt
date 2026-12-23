"""Her words in the Shelf Ward: ten women to a tier, a wall between each two, one long floor that winds the locks.  A bee-keeper,
a ferry hand, a glazier's widow, a schoolteacher grown sharp with it: neighbours first, captives second.  (plain, strong):
the strong one swears or says the harder thing; each is a whole line of its own.  DRAFT (never run through test_hollow_lines)."""

LINES = {
    "shelfward.enter": [
        ("A shelf. They've put me on a shelf, like a jar.", "A shelf. They've put me on a bloody shelf, like a jar of plums."),
        ("How many of us are there? Hello? How many?", "How many of us are there? Gods. It goes on for ever."),
        ("No straps. Just bars. That's almost worse, somehow.", "No straps, just bars. As if I'd thank the bastards for it."),
        ("There's a blanket. Someone folded it. Who folded it?", "Someone folded that blanket. Damned if I'll say thank you."),
        ("The floor moves. Just a little. Did anyone else feel that?", "The damned floor moves when I step. What is that for?"),
    ],
    "shelfward.rest": [
        ("An hour. Then I'll be angry again.", "One hour's sleep. Then I'll be bloody furious again."),
        ("Bone floor, felt blanket. My aunt's spare bed was harder.", "I've slept on worse than this damned floor. Not by much."),
        ("If I lie by the bars I can hear {name} breathing. That helps.", "I can hear {name} breathing. Don't you dare stop, damn you."),
        ("Sleep while they let you. My gran said that about storms.", "Sleep while the bastards let you. Same as in a siege."),
        ("Don't wake me unless the grilles go up.", "Wake me if the grilles go up. Otherwise go to hell."),
    ],
    "shelfward.pace": [
        ("Four steps. That's all there is. Four, and turn.", "Four steps and turn. Four damned steps and turn."),
        ("Every step I take holds that door shut. Clever. Hateful, but clever.", "Every step I take locks us in. What clever bastards they are."),
        ("I'll not let my legs forget what they're for.", "My legs will be ready, damn it, even if I'm not."),
        ("I walked nine miles to market every week. I can walk this.", "Nine miles to market every week. I can walk this bloody box."),
        ("I'll sit when I've walked home. It's four hundred turns so far.", "Four hundred turns. That's home and halfway back, damn them."),
        ("Listen to it tick when I turn. It likes me walking.", "Hear it tick? It bloody well likes me walking."),
    ],
    "shelfward.knock": [
        ("Two knocks, wait, one. Someone answered. Someone's there.", "Two, wait, one. Gods, someone answered. Someone's there!"),
        ("Tell {name} there are ten of us on this tier. Pass it on.", "Tell {name} we're ten strong on this tier. Pass it on, quick."),
        ("Softly. They count the loud ones.", "Softly, damn it. They count the loud ones."),
        ("One for hungry, two for all's well, three for look out.", "Three knocks means look out. So bloody well look out."),
        ("I taught letters for nine years. Knock slower, I'm spelling it.", "Slower, blast you. I'm spelling the whole word."),
    ],
    "shelfward.whisper": [
        ("The tall ones change over at the bell. Pass that along.", "The tall bastards change over at the bell. Pass it along."),
        ("What did you do, before? I kept bees.", "What were you, before this hole? I kept bees."),
        ("Put your hand out through the bars. There. That's me.", "Give me your hand. There. That's me, and to hell with them."),
        ("A shoe came down the row last night. It fits nobody. Keep it moving.", "That damned shoe again. It fits nobody. Keep it moving."),
        ("The glyphs over your grille are turning. What are the three? Quick.", "Read me the three signs over your grille. Quick, damn it."),
        ("They wash the whole row when the air gets thick. That's when they open.", "They only open up to wash us. So. That's when, isn't it."),
    ],
    "shelfward.sing": [
        ("It was my mother's song for shelling peas.", "My mother shelled peas to this. She'd curse them blue."),
        ("Someone three doors down knows the low part.", "Someone down there knows the low part. Louder, damn you!"),
        ("I sing flat. Nobody's complained yet.", "I sing flat as a board, and the bastards can lump it."),
        ("They used to sing this on the ferry at {town}.", "We bawled this on the ferry at {town}, drunk as lords."),
        ("Hum if you don't know the words. That's what they're for.", "Hum the damned thing if you don't know the words."),
    ],
    "shelfward.comfort": [
        ("Look at me, not at them. What's your town called?", "Look at me. Not at those things. What's your town called?"),
        ("The first night is the worst one. I'm still here, aren't I?", "First night's the worst. I'm still bloody here, aren't I?"),
        ("Lean on the wall, {name}. I'm on the other side of it.", "Lean on the wall, {name}. I'm right behind the damned thing."),
        ("Breathe with me. In. Hold it. Out. There you are.", "Breathe, damn it. In. Out. There you are. There."),
        ("Cry if you like. I'll keep count of the bells for both of us.", "Cry all you want. I'll swear for both of us."),
    ],
    "shelfward.still": [
        ("It's our walking that winds it. So. We sit.", "Our own feet wind the lock. So sit, damn it. Everyone sit."),
        ("Let it run down. We've nothing but time, and it hasn't.", "Let the bastard run down. We've got time. It hasn't."),
        ("My legs ache for a walk. They can ache.", "My legs are screaming for a walk. Let them bloody scream."),
        ("Watch the light on that coil. It's shorter than it was.", "That light's shorter than it was. Look at it. Look, damn it!"),
        ("Pass it on: nobody moves till the second bell.", "Pass it on: nobody moves a damned toe till the second bell."),
    ],
    "shelfward.despair": [
        ("I've stopped counting the bells.", "Count your own damned bells. I've stopped."),
        ("Don't talk to me today. Tomorrow, maybe.", "Leave me be. Not today. Just leave me be, damn you."),
        ("Someone had this place before me. You can see it on the floor.", "Someone wore that floor down before me. Where the hell is she?"),
        ("It's so long, this row. Nobody will ever get to the end of it.", "There's no end to this bloody row. None."),
        ("I tried to think of {town} and I couldn't find the street.", "I couldn't find my own street in my head. Gods."),
    ],
    "shelfward.grille": [
        ("Which one was that? Whose grille was that?", "Whose grille was that? Somebody bloody answer!"),
        ("It went up. It went up, did you see? They do go up.", "It went up! Damn me, they do go up!"),
        ("Stand back from the bars till we know who it is.", "Back from the bars, damn it, till we know who it is."),
        ("Is she coming or going? Can anyone see?", "Coming or going? For pity's sake, can anyone see?"),
    ],
    "shelfward.bowl": [
        ("It's warm. I'll say that for it. It's warm.", "It's warm. That's the only damned thing I'll say for it."),
        ("Eat. All of you. We'll want our strength.", "Eat it, damn you. All of it. We'll want our strength."),
        ("Grey again. I dream about onions.", "Grey bloody slop again. I'd fight a bear for an onion."),
        ("Pass it along if you can't. Don't let them see it left.", "Shove it along if you can't. Don't let the bastards see."),
    ],
    "shelfward.call": [
        ("Those bells. That's somebody's tune. Is it yours?", "Those damned bells. Whose tune is that? Yours?"),
        ("Hold on to the bars till it stops. Both hands.", "Both hands on the bars till it stops. Hold on, damn it."),
        ("Hum something else. Anything. Drown it out.", "Hum. Shout. Swear. Drown the bloody thing out."),
        ("My feet want to go. They're not asking me.", "My own damned feet want to go. They're not asking me."),
    ],
    "shelfward.dark": [
        ("The lamps are out. Listen. The big coil's running.", "Lamps are out. Hear that? The damned coil's running down."),
        ("Nobody walk. Nobody take one step.", "Not one bloody step, anyone. Let it run."),
        ("Is everyone there? Knock if you're there.", "Knock if you're there, damn it. Everyone. Knock!"),
        ("Dark, and no hum. I'd forgotten what quiet was.", "No hum. Gods. I'd forgotten what quiet was."),
    ],
    "shelfward.open": [
        ("It's up. It's up, it's all up. {name}, your shoes. Now.", "It's all up! {name}, move, damn you, move!"),
        ("We did that. We sat still, and we did that.", "We sat on our backsides and broke the bloody lock!"),
        ("Take the next one by the hand and don't let go.", "Grab a hand and don't you bloody let go."),
        ("Left is the stair. I counted. Go left.", "Left, damn it, left! I counted every step of it."),
    ],
    "sight.shelfward": [
        ("There are women in that wall. Rows and rows of them.", "There are women in that wall. Gods. Rows and rows."),
        ("Look up. No, higher. They go all the way up.", "Look up. Hell. They go all the way up."),
        ("Somebody waved. In the third row, somebody waved.", "One of them waved at us. In there. She bloody waved."),
        ("It's like the wall of a hive, and we're what's in it.", "It's a damned honeycomb, and we're what goes in it."),
    ],
}

THOUGHTS = {
    "shelfward.enter": ["Ten places, and mine is the one with the scratched floor.", "Not tied. They think they needn't.", "The floor gave under my foot. Remember that."],
    "shelfward.rest": ["If I sleep I needn't be here.", "Somebody is humming. I'll wait for the end of it.", "The lamp under the lip is warm on my hands."],
    "shelfward.pace": ["Four steps, turn. I could walk to the coast in here.", "It ticks when I turn. I am winding something.", "My knees are better for it. That is mine, not theirs."],
    "shelfward.knock": ["Two and one. Somebody listens.", "If I knock too long the tall ones come.", "A wall is only a very slow letter."],
    "shelfward.whisper": ["Her voice first, her face later. I like her already.", "Say it small. Say it twice.", "By tonight the far end will know."],
    "shelfward.sing": ["Mother kept time with the spoon.", "It is hard to be nobody while someone sings your part.", "The knocking stops when I sing."],
    "shelfward.comfort": ["Say anything. It is the voice she needs.", "I was this frightened. I remember the hour it passed.", "Her hand is cold and very small."],
    "shelfward.still": ["Do nothing. It is the hardest work I have ever done.", "The band of light is a finger shorter.", "If ten of us can keep this up until the dark comes..."],
    "shelfward.despair": ["The wall is easier to look at.", "I can't find my street.", "Let someone else be brave today."],
    "shelfward.grille": ["Not mine. Not mine this time.", "It takes one breath to go up. One breath.", "They listen for the glyphs. So do I."],
    "shelfward.bowl": ["Eat first. Hate it afterwards.", "Warm, at least. Hands round it.", "Somebody carried this a long way."],
    "shelfward.call": ["That tune knows where my knees are.", "Bars. Hold the bars.", "It is not my song. It is not."],
    "shelfward.dark": ["Nobody move. Let it run.", "A tenth of the light an hour. I have watched it.", "Now we find out who counted."],
    "shelfward.open": ["Go. Think later.", "Whose hand is this? Never mind. Hold it.", "We did nothing at all, together, and it opened."],
    "sight.shelfward": ["So that is where the others are.", "I counted thirty faces and stopped.", "One of them might be {kin}."],
}

PERSONA = (
    "You are kept in the Shelf Ward, one niche in a long wall of them, ten to a tier. Nothing binds you: you have a floor to lie on, a blanket, "
    "a basin where grey gel and water drip in, a warm lamp under the lip, and a black grille in front. You cannot see your neighbours, only their "
    "hands when they reach through the bars, but you know their voices, their towns and their coughs, and you talk, knock on the bone between you and "
    "sing at night. The floor gives a little under each step and something ticks: walking winds the great spring at the end of the tier that holds the "
    "grilles shut when the power fails. So your restlessness locks you in, and sitting still, all of you together, would let it run down. You know the "
    "three glyphs over a grille are what opens it from outside. When the spouts run dry you are hungry and the whole row grows loud. You were somebody "
    "with a trade and a street before this, and you mean to be again. You are often frightened, sometimes funny, and never alone here."
)

WORDS = {
    "rest": "resting on the floor of her niche", "pace": "pacing her niche, four steps and turn", "knock": "knocking a code on the bone between the niches",
    "whisper": "whispering along the tier", "sing": "singing under her breath", "comfort": "talking a frightened neighbour through it",
    "still": "keeping quite still, so that nothing winds", "despair": "lying with her face to the wall", "watch": "watching the grilles",
}

PAINS = "a stiff back from a bone floor, and nowhere to stretch it but four steps"

DONE = {
    ("shelfward", "spouts"): "The great vein swells along the tier; gel and water run into every basin.",
    ("shelfward", "jam_open"): "The empty niche's grille is wedged up. Nobody can be shut in there until a Wright mends it.",
    ("shelfward", "bl_open"): "The housing of the mainspring swings open.",
    ("shelfward", "bl_pawl"): "The pawl comes away. The spring sighs, uncoils and goes dark.",
    ("shelfward", "tumble"): "Three clacks. The tumblers of this niche stand open.",
    ("shelfward", "free"): "The grille slides up. She steps out over the lip.",
    ("shelfward", "sigil"): "The hive's sigil goes in, and the tumblers fall open for it.",
    ("shelfward", "open_tier"): "Ten grilles rise together, and the whole tier is on its feet.",
}

LOG = {
    ("shelfward", "knock"): "Knocking along tier {tier}", ("shelfward", "song"): "A song along the tier",
    ("shelfward", "dry"): "The spouts ran dry", ("shelfward", "grille"): "A grille raised at niche {n}",
    ("shelfward", "spring"): "The mainspring ran out", ("shelfward", "open"): "Every grille on the tier let go",
}
