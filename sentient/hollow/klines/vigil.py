"""Her words in the Vigil Lantern: what she feels is how bright the hall is, and what she looks at the hive sees.  So she counts,
she looks at the floor, she points with her eyes, she hopes and hates that it shows.  (plain, strong): each a full line."""

LINES = {
    "vigil.enter": [
        ("Glass. All round. Where are the hinges on this thing?", "Glass, all bloody round. Where are the hinges on this thing?"),
        ("It's laid a net over my sleeves. It's glowing. Why is it glowing?", "It's put a net on my sleeves and the damned thing glows. Why does it glow?"),
        ("What's that above me? It moved. It moved when I moved.", "What the hell is that above me? It moved when I moved."),
        ("A shop window. You've stood me in a shop window.", "You've stood me in a shop window, you ugly bastards."),
        ("I'm standing. Good. I can do standing. What else do you want?", "I'm standing. Fine. I can stand all damned day. What else do you want?"),
    ],
    "vigil.watch": [
        ("Two drones, one tall one. Same as an hour ago. They never look up.", "Two drones and the tall bastard. Same as an hour ago. They never look up."),
        ("If I think of bread the hall goes gold. I've tested it.", "I think of bread and the whole damned hall goes gold. I've tested it."),
        ("My aunt lit the lamps in {town}. Every dusk, with a pole. I had it easier.", "My aunt lit the lamps in {town}. With a pole, not her own bloody sleeves."),
        ("Don't rub your eyes, {first}. It only makes them worse.", "Don't rub your damned eyes, {first}. It only makes them worse."),
        ("Everything I look at, you look at. So have a good long look at the floor.", "You see what I see? Then have a good long look at the bloody floor."),
        ("Eleven ribs in the ceiling. Nine lamps. One of the lamps is me.", "Eleven ribs, nine lamps, and one of the damned lamps is me."),
        ("I was afraid of the dark once. Now it's afraid of me.", "I used to fear the dark. Now the bloody dark is afraid of me."),
    ],
    "vigil.avert": [
        ("Nothing there. Nobody. I was looking at my boots.", "Nobody there. I was looking at my own damned boots."),
        ("Go past. Go past, whoever you are. I never saw you.", "Go on, go past, for hell's sake. I never saw you."),
        ("You want my eyes, you can have them shut.", "You want my eyes? You can have them shut, you bastards."),
        ("A wall. A lovely wall. I could look at this wall all night.", "A wall. A bloody lovely wall. I could look at it all night."),
        ("I sold fish for nine years. I know how to not see a thing.", "Nine years selling fish. I damn well know how to not see a thing."),
    ],
    "vigil.guide": [
        ("Not that way. Watch my eyes. My eyes, not my mouth.", "Not that way, damn it. Watch my eyes, not my mouth."),
        ("There. Where I'm looking. Then keep low and don't thank me.", "There, where I'm looking. Keep low and don't bloody thank me."),
        ("If I look left, go left. That's all the help I have.", "I look left, you go left. It's all the damned help I've got."),
        ("Wait for the tall one to turn. Wait. Now.", "Wait for that tall bastard to turn. Wait. Now."),
        ("I can't open this. But I can see round the corner, and you can't.", "I can't open the bloody thing. But I can see round corners. You can't."),
    ],
    "vigil.flare": [
        ("Oh - no, no, dim, be dim, be dim...", "Oh hell - no, dim, be dim, damn you..."),
        ("I can't help it. It does that when I'm glad.", "I can't bloody help it. It does that when I'm glad."),
        ("Think of rain. Think of tax. Think of anything dull.", "Think of rain, think of tax, think of anything damned dull."),
        ("You're real. You're a real person. Move, before they see me smile.", "You're real. Gods, you're real. Move, before they see me smile."),
    ],
    "vigil.doze": [
        ("Just my eyes. I'm only resting my eyes.", "Just my damned eyes. I'm only resting my eyes."),
        ("Mm. Leave the lamp, {kin}. I'll see to it.", "Mm. Leave the bloody lamp, {kin}. I'll see to it."),
        ("...low tide... mind the step...", "...low tide... mind the damned step..."),
        ("Five minutes. Nobody walks here at this hour.", "Five minutes. Nobody bloody walks here at this hour."),
    ],
    "vigil.despair": [
        ("Look how dim it's got. That's me. That's all there is of me.", "Look how damned dim it's got. That's all there is of me."),
        ("I've lit this hall for things that don't need light.", "I've lit this hall for bastards who don't even need the light."),
        ("Nobody's coming down here. I'd see them. I'd be the first to see them.", "Nobody's bloody coming. I'd be the first to see them."),
        ("{kin} always left a candle in the window. Who's the candle now?", "{kin} left a candle in the window for me. Gods. Who's the candle now?"),
    ],
    "vigil.panic": [
        ("It's too close - the glass - I can see my own breath on it!", "The glass is too damned close - that's my own breath on it!"),
        ("Stop flashing, stop, is that me? Is that me doing that?", "Stop bloody flashing - is that me? Is that me doing that?"),
        ("Let me out of the light! I just want to be somewhere dark!", "Get me out of this damned light! I want to be somewhere dark!"),
        ("Open it! There was a gap here, it opened here!", "Open it, damn you! There was a gap, it opened right here!"),
    ],
    # ---- what the machine does (the row's events)
    "vigil.sight": [
        ("Somebody. That's somebody. That's not one of theirs.", "Somebody. Gods alive, that's not one of theirs."),
        ("Get out of my light! They see what I see!", "Get out of my bloody light! They see what I see!"),
        ("A face. A proper face. With a nose and everything.", "A face. A proper damned face, nose and all."),
        ("Run or hide, but don't stand there. I'm lit up like a feast day.", "Don't bloody stand there. I'm lit up like a feast day."),
        ("Don't come nearer. The nearer you come the brighter I get.", "Don't come nearer, damn it. I only get brighter."),
    ],
    "vigil.blink": [
        ("There's the hood. One minute of dark. Best minute of the day.", "There's the hood. One damned minute of dark, the best I get."),
        ("Shut. Oh, that's good. Don't count. Don't waste it counting.", "Shut. Oh hell, that's good. Don't waste it counting."),
        ("Behind my eyes it's still green. Everything's green.", "It's still bloody green behind my eyes. Everything's green."),
        ("Quick now, while they can't see. Make a face. There.", "Quick, while the bastards can't see. Make a face. There."),
    ],
    "vigil.dark": [
        ("There. It's out. I'm out. Somebody else can hold up the ceiling.", "There, it's out. Some other poor soul can light the damned hall."),
        ("Is it dark, or is it my eyes? No. It's dark. Good.", "Is it dark or is it my damned eyes? No. It's dark. Good."),
        ("I didn't do that on purpose. I'd have done it sooner.", "I didn't do that on purpose. I'd have bloody done it sooner."),
        ("Something's under me. A ledge. All right. I'll sit.", "Something's under me. A ledge, of all the damned things. I'll sit."),
    ],
    # ---- said by a woman in another machine of the hall when she first sees it
    "sight.vigil": [
        ("There's a woman in the lamp. No. The woman is the lamp.", "There's a woman in the lamp. Hell. The woman is the lamp."),
        ("She looked at me. And then that thing above her looked at me.", "She looked at me, and then that damned thing above her did."),
        ("When she's sad the whole hall goes. Did you see it dip?", "When she's sad the whole bloody hall goes. Did you see it dip?"),
        ("Somebody tell her a joke. I can't see my hands.", "Somebody tell her a joke. I can't see my own damned hands."),
    ],
}

THOUGHTS = {
    "vigil.enter": ["It's warm. I expected cold.", "My sleeves are buttoned. Good. Keep to small things.", "Whoever stood here before wore the floor smooth."],
    "vigil.watch": ["If I'm bored enough they'll be blind with boredom too.", "The one with the limp comes every ninth round. Remember that.",
                    "They need me to look. That's a thing I have.", "Is it still raining up there?"],
    "vigil.avert": ["Let it be her that got away.", "My neck aches. Good. Let it.", "They'll swap me for this. Somebody softer. Or somebody braver.",
                    "I didn't see a coat. I didn't see a blue coat."],
    "vigil.guide": ["Don't nod. They know nodding.", "Please have understood that.", "It's the first useful thing I've done with this light."],
    "vigil.flare": ["Traitor. My own heart, the traitor.", "They'll have seen that from the dais.", "I'd forgotten what it feels like."],
    "vigil.doze": ["The dark is a room with my name on it.", "Someone else's turn.", "Snow on the sill. No. Net on the sleeve."],
    "vigil.despair": ["If I go out altogether, will anyone trip?", "It's honest, at least. It can't pretend I'm well.", "I used to be good company."],
    "vigil.panic": ["Not enough air. There is. There is. Not enough.", "They can all see me. Everyone who passes can see me.", "In, out. It's fogging. In, out."],
    "vigil.sight": ["Don't look. Don't look. I looked.", "Three seconds. It takes them three seconds.", "They had mud on their boots. Real mud."],
    "vigil.blink": ["Sixty seconds. They're strict about it.", "Even a lamp gets trimmed.", "What did they not want me to see just then?"],
    "vigil.dark": ["So there's a bottom to it. I've found the bottom.", "Let them walk into each other.", "I can hear better, in the dark."],
    "sight.vigil": ["Is she watching me, or is it?", "She shook her head. I'm sure she shook her head.", "I'd rather have the dark."],
}

PERSONA = ("You stand, clothed, in a tall cylinder of dark green glass where two of the hive's halls meet. A net of fine filaments lies over your "
           "sleeves and shoulders and glows with whatever you feel: calm is steady, hope is bright, despair is dim, and you cannot hide it. Behind your "
           "head is a rest of bone, above you a ring of small wet lenses that looks where you look, and sends it to the thing that rules this place, a few "
           "seconds late. It strains your eyes; now and then a hood comes down and lets them be. What is yours is where you look: you can keep watch, "
           "you can turn your eyes away from somebody and leave the hive blind, or slide them toward the safe way for someone who is hiding. They cannot "
           "see that you meant it.")

WORDS = {
    "watch": "keeping watch over the hall", "avert": "looking away on purpose", "guide": "pointing with her eyes",
    "flare": "blazing with a hope she cannot hide", "doze": "asleep on her feet, the light low", "despair": "letting the hall go dim",
}
PAINS = "the light that shows everybody what I feel, and those wet little lenses looking where I look"

DONE = {
    ("vigil", "perch"): "The perch swings down behind her. She sits.",
    ("vigil", "vent"): "Warm air rises round her boots.",
    ("vigil", "water"): "She drinks from the spout.",
    ("vigil", "hood"): "The lids close over the lenses. She shuts her eyes.",
    ("vigil", "shade"): "The sleeve comes down. This stretch of hall is dark.",
    ("vigil", "junction"): "The ring lies open. A pulse runs round it.",
    ("vigil", "seal"): "The picture stands still. An empty hall, over and over.",
    ("vigil", "blind"): "The stalk goes black, knot by knot.",
    ("vigil", "seal1"): "The first seal cracks.",
    ("vigil", "seal2"): "The second seal cracks. The glass is loose.",
    ("vigil", "free"): "The glass slides aside. The net falls from her sleeves.",
    ("vigil", "cell"): "The charge comes away, warm as a hand.",
}
LOG = {
    ("vigil", "seen"): "Seen: {who} at {place}", ("vigil", "sent"): "Sentinel {unit} sent", ("vigil", "averted"): "She looked away",
    ("vigil", "dark"): "Her light is out", ("vigil", "lids"): "A blank eye. The lids are drawn up",
    ("vigil", "replaced"): "Blank an hour. Another will stand here",
}
