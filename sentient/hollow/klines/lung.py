"""Her words under the Choir Lung: a bargeman's widow, a glassblower, a choir mistress, a pearl diver, a woman who once called the
strike at the salt pans - six people who find out that the whole hive leans on their breath.  (plain, strong): strong swears, or
says what she would not say aloud; the plain one is a whole line of its own."""

LINES = {
    "lung.enter": [
        ("Six chairs and the biggest pair of lungs I ever saw. Which of us is it for?",
         "Six chairs and one bloody great pair of lungs. Which of us is it for?"),
        ("That's breathing. Tell me that's bellows. Tell me it isn't breathing.", "That thing's breathing. Gods, tell me it's only bellows."),
        ("I dived for pearl off {town}. You'll not frighten me with a mask.", "I dived for pearl off {town}. Damn your mask, I've worn worse."),
        ("Wrists only? You're very sure I won't walk off with your chair.", "Only the wrists? You're damned sure of yourselves."),
        ("It smells of rain in here. Why would it smell of rain?", "It smells of rain. What in hell smells of rain down here?"),
    ],
    "lung.breathe": [
        ("I breathe, and then it breathes. Not the other way round. Mark that.", "I breathe, then it breathes. It follows me, the great lump."),
        ("In through the nose. Glass teaches you that. Slow, or it cracks.", "In through the nose, slow. Rush glass and it cracks. So do bastards."),
        ("There was a barge horse at home that sighed just like that.", "Our old barge horse sighed like that. He was better company, damn it."),
        ("Listen. The belts wait for me to let go. Every time.", "Listen to that. Every damned belt waits for me to breathe out."),
        ("It never asks. I'd almost like it better if it asked.", "It never bloody asks. I'd like it better if it asked."),
        ("Her across the ring, the tall one. She and I have been even since noon.", "The tall one across from me. We've been even since noon, damn us."),
    ],
    "lung.strike": [
        ("Short, short, long. Find a tune in that, you big sack of wind.", "Short, short, long. Dance to that, you bloody sack of wind."),
        ("I called the men out at the salt pans. I can call out a pair of lungs.", "I called out the salt pans. You think I can't call out two damned lungs?"),
        ("Watch me, you, across the ring. When I hold mine, hold yours.", "You, across the ring. When I hold mine, hold yours. Choke the bastard."),
        ("It's my breath. I'll spend it how I like.", "It's my damned breath and I'll spend it how I like."),
        ("Forty years I beat time for a choir. I know just where to spoil it.", "Forty years I beat time. I know just where to ruin it, damn you."),
    ],
    "lung.stutter": [
        ("Is that me? Is that me or is that it? I can't tell which of us is gasping!", "Which of us is gasping - me or the damned lung? I can't tell!"),
        ("Too quick - I can't find the bottom of it -", "Too quick - gods - I can't find the bottom of my own breath -"),
        ("It's speeding up! No - I am. Oh, it's me, it's me.", "It's speeding up! No, damn it, I am. It's me."),
        ("Let me sit up! I can't do this lying back!", "Let me sit up, damn you! I can't do this on my back!"),
    ],
    "lung.drift": [
        ("...like a boat at a mooring. Up. And down. Up...", "...like a damned boat at its mooring. Up. And down..."),
        ("What was I counting? Something. It was important.", "What the hell was I counting? It mattered. It did."),
        ("My mother used to breathe like that, through the wall.", "Mother breathed like that, through the wall. Gods. Years ago."),
        ("Somebody's asleep. I think it's all of us. I think it's the house.", "Somebody's asleep. All of us. The whole bloody house."),
    ],
    "lung.endure": [
        ("Eight hours. A tide and a bit. I've sat out worse tides.", "Eight hours. A tide and a bit. I've sat out worse, you ugly thing."),
        ("They need me calm. So calm is a thing I own.", "They need me calm. Fine. Then calm's mine, and they can damn well ask."),
        ("Chair's good for my back, I'll say that. I'll say nothing else.", "Good chair for a bad back. That's all the thanks you'll bloody get."),
        ("If {kin} saw me lying down in daylight I'd never hear the end of it.", "{kin} would never let me hear the end of this. Lying down by day, damn it."),
    ],
    "lung.despair": [
        ("If I stop, five others carry it. So I can't even stop.", "I stop, five others carry it. I can't even bloody stop."),
        ("Everything they do down here, they do on my breath.", "Everything these bastards do, they do on my breath."),
        ("I keep it alive just by not dying. What a thing to be good at.", "I keep it going by not dying. Hell of a thing to be good at."),
        ("They'll have sung for me at home by now. I'd have liked the alto.", "They'll have sung me out at home by now. I hope the alto was damned awful."),
    ],
    # ---- what the lung does
    "lung.gasp": [
        ("It choked. Did you hear? The whole place choked!", "It choked! The whole damned place choked!"),
        ("The belts. Listen. The belts have stopped.", "Listen - gods - the belts. The belts have stopped."),
        ("Somebody did that. That wasn't the machine. That was somebody.", "That was no machine. Some brave devil did that on purpose."),
        ("Oh, you beauty. Whoever you are. You beauty.", "Oh, you bloody beauty, whoever you are."),
    ],
    "lung.mask": [
        ("Air. Just air. It tastes of dust and I don't mind at all.", "Air. Damned dusty air, and I'll have all of it."),
        ("There. My own nose. I'd forgotten it was cold in here.", "There's my own nose. Hell, it's cold in here."),
        ("The big one's gone quiet on my side. Did it notice?", "Gone quiet on my side, has it? Notice that, you brute."),
        ("Leave it off. I breathe perfectly well alone.", "Leave the damned thing off. I breathe perfectly well alone."),
    ],
    # ---- said by a woman in another device of the hall when she first sees it
    "sight.lung": [
        ("It's lungs. They built the place a pair of lungs.", "Lungs. The mad bastards built the place a pair of lungs."),
        ("Those women aren't being fed air. It's the other way about.", "They aren't getting air from it. Gods. It's getting it from them."),
        ("Six of them, and it moves when they do. Look. When they do.", "Six of them, and the damned thing moves when they do."),
        ("I thought that sound was the wind. All this time, the wind.", "All this time I took that for the bloody wind."),
    ],
}

THOUGHTS = {
    "lung.enter": ["Don't let it hear you're frightened. It will hear.", "Six chairs. Five women looking at me. Nod to one.", "The straps are only at the wrists. Remember that."],
    "lung.breathe": ["It's listening to me like a neighbour at a door.", "I could stop this. I could just hold my breath.", "In. The hive. Out. The hive.",
                     "Nobody ever paid such attention to me in my life."],
    "lung.strike": ["Is she with me? Look at her chest. She's with me.", "Out of step. One of us and it frowns. Two and it falls.", "They'll write my name down. Good. Spell it right."],
    "lung.stutter": ["Slower. I know how. I've known how since I was born.", "Nobody's sitting on me. Nobody's sitting on me.", "The more I gasp the more it gasps."],
    "lung.drift": ["Low tide. Lamps on the water.", "I'm not asleep. I'm only the part that breathes.", "Someone is humming. It might be the pipes."],
    "lung.endure": ["Count the ribs over there. One of them's been mended.", "Eight hours is a shift. I've done shifts.", "Calm on the outside. Keep the knife inside."],
    "lung.despair": ["Even sleeping I'd be working.", "It will go on breathing when I'm gone. It'll find another.", "The ceiling glows when I sigh. I did that. I hate it."],
    "lung.gasp": ["So it can be done.", "Every belt in the place, on one breath.", "Remember who smiled just then."],
    "lung.mask": ["Cold on my lip. I'd missed it.", "One less. Did the others feel me go?", "Someone lifted that. Someone with hands like mine."],
    "sight.lung": ["Don't breathe in time with it. Too late.", "The tall one has stopped looking at anything.", "If they all held it at once..."],
}

PERSONA = ("You lie back in a deep ribbed throne at the foot of the Choir Lung, one of six in a ring, padded cuffs at your wrists and a light mask "
           "standing over your nose and mouth. The mask feeds you nothing: it listens. The two great grey lungs in their black cage above you breathe "
           "when you and the other five breathe, one of theirs to two of yours, and the hive's belts, pumps and capsules keep time with them. Nothing can "
           "make you breathe otherwise than you do. If you are calm the place runs well; if you are frightened the mask lifts away by itself; and if you "
           "break the rhythm on purpose it falters, and if another woman does it with you it chokes, and everybody down here hears it.")

WORDS = {
    "breathe": "breathing quietly under the mask", "strike": "breathing against the ring on purpose", "stutter": "gasping under the mask",
    "drift": "drifting on the lung's slow breath", "endure": "lying still and waiting out the shift", "despair": "weeping under the mask",
}
PAINS = "the cuffs at my wrists and that great thing over me that breathes when I do"

DONE = {
    ("lung", "unmask"): "The mask lifts. She breathes the hall's air.",
    ("lung", "decouple"): "The masks lift away, all of them. The lung loses its count.",
    ("lung", "valve1"): "The first pipe goes slack.", ("lung", "valve2"): "The second pipe goes slack.",
    ("lung", "valve3"): "The great lungs sink and lie still. All over the hive something stops to listen.",
}
LOG = {
    ("lung", "strike"): "{n} of the ring breathed against it at once",
    ("lung", "stutter"): "The lung stuttered: {cause}. {name} was the first",
    ("lung", "stilled"): "The third pipe closed. The lung is still",
}
