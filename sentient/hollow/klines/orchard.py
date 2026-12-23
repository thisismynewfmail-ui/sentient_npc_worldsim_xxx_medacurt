"""Her words at the Replenishment Orchard: a goose-woman, an innkeeper, a hedge-lawyer, a sawyer, a widow who reads the
weather.  Everyone here is being treated well and knows what for.  (plain, strong): the strong one is a line of its own."""

LINES = {
    "orchard.enter": [
        ("A tree. All that dark, and then a tree. What's it want?", "A tree. A bloody tree. What does a tree want with me?"),
        ("It's warm. Why is it warm? Nothing down here is warm for nothing.", "It's warm. Nothing's warm down here for nothing, damn you. What's the price?"),
        ("Mind the arm. I've another, but I'm fond of that one.", "Mind the arm, you clumsy bastard. I'm fond of that one."),
        ("I know a sick-room when I see one. Who's sick? Am I?", "I know a sick-room when I see one. What the hell did you do, that I need one?"),
        ("Six beds and a lamp. My inn never looked so kind. I don't trust it.", "Six beds and a lamp. My inn was never so kind, and I don't trust it one damned bit."),
    ],
    "orchard.rest": [
        ("Drop. Drop. Like the eaves at home after rain.", "Drop. Drop. Like the damned leaky eaves at home. I'd give a year to hear them."),
        ("My hands have stopped shaking. I only noticed because they stopped.", "My hands have stopped shaking. Hell. I'd stopped noticing they did."),
        ("I could lie here. That's the trap of it, I could just lie here.", "I could lie here for good. That's the bloody trap of it."),
        ("Somebody loved this light once. It's the colour of a kitchen.", "It's the colour of my own kitchen, that light. Bastards. How did they know?"),
        ("It feeds me better than two husbands did.", "It feeds me better than two husbands did, and gods, that's a hard thing to say."),
    ],
    "orchard.whisper": [
        ("You there, across the roots. What did they have off you?", "You there, across the roots. What did the bastards have off you?"),
        ("They call me {first}. I kept geese. Worse tempers than these, geese.", "They call me {first}. I kept geese. Meaner bastards than these, geese."),
        ("Is anyone from {town}? Say anything. Say what the baker's called.", "Is anyone from {town}? Gods, say anything. Say what the damned baker's called."),
        ("Six of us round a table and not one card between us.", "Six of us round a table and not one bloody card between us."),
        ("Sleep if you want. I'll watch your drip and you watch mine.", "Sleep, if you can. I'll watch your damned drip and you watch mine."),
    ],
    "orchard.eat": [
        ("Take it. Every drop. I'll want my legs under me for the road.", "Take it, every drop. I'll need my legs when I walk out over these bastards."),
        ("If they mean to pay me in broth, I'll be paid in full.", "They owe me. I'll have every damned drop of it back."),
        ("A sawyer eats when there's food. You never know the next day's tree.", "A sawyer eats when there's food, and to hell with who's cooking."),
        ("Eat, {first}. Hate them on a full stomach. It lasts longer.", "Eat, {first}. Hate the bastards on a full stomach. It lasts longer."),
    ],
    "orchard.refuse": [
        ("No. If I'm well they'll use me. So I'll not be well.", "No. Well means used. So I'll stay sick, and you can choke on it."),
        ("Take your line out. I didn't ask to be mended.", "Take your damned line out. I never asked you to mend me."),
        ("There. It's stopped. It does that when you pull. Good to know.", "There. Pull, and the bloody thing stops. That's worth knowing."),
        ("You fatten a goose like this. I should know.", "You fatten a goose like this. I should bloody know, I've done it."),
        ("Point of law: a debt paid with my own goods is no payment.", "Point of law, you thieves: you can't pay me with what you stole from me."),
    ],
    "orchard.despair": [
        ("They'll put it all back, and then they'll take it all again.", "They'll put it all back and take it all again. Round and bloody round."),
        ("I'm a well. That's all. They're waiting for the water to rise.", "I'm a well to them. A damned well, and they're waiting for the water to rise."),
        ("{kin} always said I should rest more. Look at me, {kin}.", "{kin} always said rest more. Well, look at me now, {kin}. Hell."),
        ("I'd rather it was cruel. I knew what to do with cruel.", "I'd rather the damned thing was cruel. I knew what to do with cruel."),
    ],
    "orchard.doze": [
        ("...shut the geese in... it's getting dark...", "...shut the damned geese in... it's getting dark..."),
        ("...no, two more for supper... pull up the bench...", "...hell, two more for supper... pull up the bench..."),
        ("...rain by morning... I can smell it...", "...rain by morning, damn it... and the hay out..."),
        ("...{kin}... you left the lamp lit...", "...{kin}... you left the bloody lamp lit..."),
    ],
    "orchard.drip": [
        ("I count them. I got to four hundred, and then I got to five.", "I count them. Four hundred, then I lost my place and swore, and began again."),
        ("There goes one. Slow and fat as a summer raindrop.", "There goes one. Fat as a damned tax man."),
        ("It never hurries. I'll say that for it. It never hurries.", "It never bloody hurries. I'll say that much for it."),
        ("Each drop starts at the top, look, and thinks about it.", "Look at that one, hanging on for dear life. Good for you, you little bastard."),
    ],
    "orchard.transfusion": [
        ("It's gone red. Whose is that? Whose is that?", "It's gone red. Whose is that? Damn you, whose is that?"),
        ("Some poor soul filled that. I'm sorry. Whoever you are, I'm sorry.", "Some poor soul filled that flask, gods help her. I'm sorry. I'm so damned sorry."),
        ("That's blood. They're giving somebody's blood to me.", "That's blood. That's somebody's bloody blood."),
        ("I'll carry it out for you, love, whoever you were. I'll carry it out.", "I'll carry it out of here for you, love, whoever you are, and damn them all."),
    ],
    "orchard.warm": [
        ("Oh. That's my feet. I'd forgotten I had feet.", "Oh, hell. That's my feet. I'd forgotten I had feet."),
        ("Warm right through. Like bread-day.", "Warm right through, like bread-day. Damn them for that."),
        ("I can feel my fingers again. All ten. I counted.", "I can feel my bloody fingers again. All ten. I counted."),
        ("I won't thank it. I'll just lie here and not thank it.", "I won't thank the damned thing. I'll lie here and not thank it."),
    ],
    "orchard.warmer": [
        ("The couch has got warmer. Was that you, or it?", "The couch has got warmer. Was that you, or this bloody tree?"),
        ("Somebody's turned it up. For me? Nobody turns anything up for me.", "Somebody's turned it up. For me? What the hell does it want?"),
        ("That's more warmth than a minute ago. I notice these things now.", "That's warmer than a minute ago. I notice every damned thing now."),
        ("Leave it there. Please. Just there.", "Leave it there. Don't you bloody touch it. Just there."),
    ],
    "orchard.sealed": [
        ("Ha. Shut up tight. Even their tree can be told no.", "Ha! Shut up tight. Even their damned tree can be told no."),
        ("It pinched itself off. It's afraid of hurting me. How strange.", "It pinched itself off, the coward. It's afraid to hurt me."),
        ("Half a drip, now. Half's my price.", "Half a drip, now. That's my price, and be damned."),
        ("I only tugged it. I only wanted to see who's in charge of my arm.", "I tugged, it stopped. So whose bloody arm is it?"),
    ],
    "orchard.mended": [
        ("I feel well. Oh, no. I feel well.", "I feel well. Oh, damn it. Damn it. I feel well."),
        ("Don't look at me like that. I'm still weak. I'm very weak.", "What are you looking at? I'm weak as a bloody kitten. Look away."),
        ("My arms are my own again. How long will they let me have them?", "I've got my arms back. How long before the bastards want them?"),
        ("Colour in my cheeks, I'll bet. Well. That's me picked.", "Colour in my cheeks, I'll bet. That's me picked, then. Hell."),
    ],
    "sight.orchard": [
        ("There's a lit tree, and people asleep under it. Are they asleep?", "There's a lit tree and people under it. Tell me they're bloody asleep."),
        ("Look how gently it holds them. That's what frightens me.", "Look how gently it holds them. That scares me worse than the damned hooks."),
        ("They went in grey and there's colour in them now. What for?", "They went in grey, and now they've colour. What the hell for?"),
        ("Fruit. Down here. Don't eat anything, {first}.", "Fruit. Down here. Don't you bloody dare eat it, {first}."),
    ],
}

THOUGHTS = {
    "orchard.enter": ["A bed. Don't be grateful for a bed.", "Warm. Why warm?", "It's looking for the vein. It's being careful."],
    "orchard.rest": ["Let it drip. Think later.", "The light's like honey on a shelf.", "I'll hate it tomorrow. Tonight I'll sleep."],
    "orchard.whisper": ["Another voice. A real one.", "If I know her name, they can't make her nobody.", "She's from the coast, by the way she says it."],
    "orchard.eat": ["Strength. For the stairs, not for them.", "Every drop is a step on the way out.", "Take it back. It was mine."],
    "orchard.refuse": ["Stay sick, stay here, stay whole.", "It stops when I pull. It always stops.", "They can't harvest an empty field."],
    "orchard.despair": ["Filled, emptied, filled.", "Even the kindness has a use.", "Nobody mends a tool out of love."],
    "orchard.doze": ["Leaves. Somewhere there are leaves.", "The bench by the door, and the sun on it.", "Drop. Drop."],
    "orchard.drip": ["Four hundred and one.", "It lands and I feel nothing. Then warmer.", "Slow. Slower than my heart."],
    "orchard.transfusion": ["Someone gave this. Someone was made to.", "Red. It's red now.", "Whoever you are, you're coming with me."],
    "orchard.warm": ["My feet. There they are.", "Warm as a cat's back.", "Don't thank it."],
    "orchard.warmer": ["Who did that?", "A hand turned that. Whose?", "Warmer. Nothing here is by chance."],
    "orchard.sealed": ["So it can be told no.", "Half. That's something of mine.", "Remember how that worked."],
    "orchard.mended": ["Look ill. Look ill.", "I'm ripe. That's the word for it.", "If I can stand, I can run."],
    "sight.orchard": ["The gentle ones are the worst.", "They're being got ready.", "That's a kind of light I'd walk toward. So I won't."],
}

PERSONA = ("You lie back on a warm couch, one of six round a tree of bone, with soft cuffs at your wrists and a fine line in your left forearm. "
           "Amber fruit hang over you and drip slowly down into your arm. You are fed, warm and dry, and you are getting stronger, and that is the "
           "trouble: the place that took your strength is giving it back so that it can take it again. Nobody here hurts you. You can pull at the "
           "line, and then it seals itself and gives you half as much. Some of the women pull it to stay weak and be left alone; some take every "
           "drop because they mean to walk out of here. You can talk to the others in the ring. If a stranger opens your drip, warms your couch or "
           "speaks to you, you notice, and you say so in your own way.")

WORDS = {"rest": "lying back, listening to the drip", "whisper": "talking across the roots", "eat": "taking every drop on purpose",
         "refuse": "pulling at the line until it seals", "despair": "staring up at the fruit", "doze": "asleep under the fruit"}

PAINS = ("a dull ache where the line lies in your left forearm, soft cuffs at your wrists, and a warm couch at your back")

DONE = {
    ("orchard", "full"): "The drip quickens.",
    ("orchard", "transfuse"): "The fruit over her goes red.",
    ("orchard", "pour"): "The root takes it. A swell starts up the trunk.",
    ("orchard", "close"): "The valve shuts. The last drop hangs.",
    ("orchard", "easeout"): "The line comes away clean and closes behind itself.",
    ("orchard", "free"): "The cuffs open. She sits up slowly, holding her arm.",
    ("orchard", "dripflask"): "You unhook a flask from the rack.",
    ("orchard", "salt"): "You break a cake of salt from the crust at the root's foot.",
}

LOG = {
    ("orchard", "refilled"): "{name} refilled",
    ("orchard", "transfusion"): "A unit returned to {name}",
    ("orchard", "full"): "{name}'s drip opened to full",
    ("orchard", "poured"): "A stranger fed the root",
}
