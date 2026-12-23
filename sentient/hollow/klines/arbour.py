"""Her words in the Mending Arbour: on the board a woman with a broken limb, being mended well by something that means to use
her; at the step beside it a woman who knows how to mend, deciding how much of it the hive may have.  Nobody here is only afraid.
(plain, strong): the plain one is a full line of its own."""

LINES = {
    "arbour.enter": [
        ("Ribs. I'm lying in somebody's ribs. Mind what's broken - mind it!", "Ribs. I'm lying in some damned thing's ribs. Mind the bloody break!"),
        ("A hospital, is it? Where's your clean linen, then?", "A hospital, is it? Then where's your bloody linen?"),
        ("Five fingers and no hand. What are you going to do with those?", "Five fingers and no hand. What the hell are you going to do with those?"),
        ("It's warm. Why is it warm? Nothing down here is kind for nothing.", "It's warm. Why's it warm? Nothing in this hole is kind for nothing."),
        ("If you're going to mend it, mend it straight. I walk to work.", "If you're going to mend it, mend it straight, damn you. I walk to work."),
    ],
    "arbour.endure": [
        ("I fell off the mill roof at nine years old. This is only the second worst.", "I fell off the mill roof at nine. You're only the second worst, you ugly rack."),
        ("Don't mind me. I'm just having my bones admired.", "Don't mind me. I'm just having my damned bones admired."),
        ("Count the ribs. Six on the left, and stumps on the right. Count them again.", "Six ribs left, four stumps right. Count the bastards again."),
        ("I've sat through sermons longer than this.", "I've sat through longer bloody sermons."),
        ("When this is done I'm going to dance on something. I haven't decided what.", "When this is done I'm going to dance on something's damned grave."),
    ],
    "arbour.pain": [
        ("Slowly - slowly - oh, I can hear it grate...", "Slowly, you bastards - I can hear it grate..."),
        ("Give me something to bite. Anything. Please.", "Give me something to bite before I curse the roof down."),
        ("It's all gone white. Tell me when it's over.", "Hell - it's all gone white. Tell me when it's over."),
        ("That's the place. That's the place, don't - don't touch it.", "That's the place, damn it, that's the place - don't touch it."),
    ],
    "arbour.calm": [
        ("It's stopped hurting. I'd forgotten what that was like.", "It's stopped hurting. Gods, I'd forgotten what that was like."),
        ("It smells of honey. My gran's shelf smelled like this.", "Smells of honey. Damn it, don't make me think of my gran's shelf."),
        ("I shouldn't be this comfortable. Somebody pinch me.", "I've no bloody business being this comfortable."),
        ("I could sleep. Isn't that a terrible thing to say in here?", "I could sleep. Isn't that a hell of a thing to say in here?"),
        ("Just until it's knit. Then I go back to hating you.", "Just until it's knit. Then I go back to hating your guts."),
    ],
    "arbour.watch": [
        ("Three joints each, and they never bump. {kin} would want to draw them.", "Three joints each and they never bloody bump. {kin} would want to draw them."),
        ("There - when that cord shortens, the finger bends. Same as mine.", "There - the cord shortens, the finger bends. Damn. Same as mine."),
        ("The gold runs up two of the ribs and not the others. Why those two?", "Gold up two ribs and not the rest. Why the hell those two?"),
        ("It's a better joiner than our joiner. I'd never tell him.", "It's a better joiner than our joiner, the bastard thing."),
        ("One of them always stops before the others. The one on the left.", "One of the damned things always stops first. The one on the left."),
    ],
    "arbour.plead": [
        ("I earn my bread standing up and with both hands. Please be careful.", "I earn my bread on my feet and with both hands. For pity's sake, be bloody careful."),
        ("Mend me and let me go. What use is one more back to you?", "Mend me and let me go. What the hell is one more back to you?"),
        ("There's a woman on the stair worse hurt than I am. Fetch her. Please.", "There's a woman on the stair worse off than me. Fetch her, damn you."),
        ("Don't make me well too quickly. I know what comes after well.", "Don't make me well so damned fast. I know what comes after well."),
    ],
    "arbour.tend": [
        ("Hold still for me. There. You're doing better than most.", "Hold still for me. There. Better than most of the big bastards I've splinted."),
        ("Can you feel my thumb? Good. That's the best news I've had all week.", "Feel my thumb? Good. Best damned news I've had all week."),
        ("Clean break. You'll have a fine ache when it rains, and that's all.", "Clean break. It'll ache like hell when it rains, and that's all."),
        ("Lift with your breath, not your shoulder. That's it, love.", "Lift with your breath, not your damned shoulder. That's it, love."),
        ("I've set bones on kitchen tables. I can do it in a ribcage.", "I've set bones on kitchen tables. I can bloody well do it in a ribcage."),
    ],
    "arbour.hide": [
        ("You want to see how it's done? Then stand where I can't block your light. Oh dear.", "Want to see how it's done? Damn, look at that, I'm in your light."),
        ("This knot is my mother's. You can't have it.", "This knot is my mother's and you can bloody well go without."),
        ("Just rubbing it better. Nothing to learn here. Look at the ceiling.", "Just rubbing it better. Nothing to steal here, you thieving finger."),
        ("I'll do it right for her, and I'll do it behind my sleeve for you.", "Right for her. Behind my damned sleeve for you."),
    ],
    "arbour.chat": [
        ("What do they call you? I like to know whose arm I've got.", "What do they call you? I like to know whose damned arm I've got."),
        ("Tell me about your house. The front door. What colour is it?", "Tell me about your house. Forget this pit. What colour's the front door?"),
        ("You swear if you want to. I've heard sailors born ashore.", "Swear all you bloody like. I've patched up sailors."),
        ("They mend us because we're worth something to them. Be worth more to me.", "They mend us because we're worth something to the bastards. Be worth more to me."),
        ("I'm {first}, from {town}. When you can walk, remember that for me.", "I'm {first}, from {town}. When you can walk out of this hell, remember that."),
    ],
    # ---- what the arbour does
    "arbour.set": [
        ("Ah - ! ...Is that it? Is it in?", "Damn - ! ...Is that it? Is it in?"),
        ("I felt it go home. Like a drawer closing.", "Hell's teeth. I felt it go home like a drawer."),
        ("Never again. Tell me it's never again.", "Never bloody again. Tell me it's never again."),
        ("My own doctor made more of a mess than that. It isn't fair.", "My own damned doctor made more of a mess than that."),
    ],
    "arbour.cast": [
        ("It's pouring something. Warm. Like wax round a candle.", "What the hell is it pouring? Warm. Like wax round a candle."),
        ("I can see my own skin through it. Amber. Like a fly in amber.", "Like a damned fly in amber. That's me."),
        ("It's going hard. I can knock on it.", "It's gone hard. I could brain somebody with this."),
        ("Who poured that? Was that one of you with the long hands?", "Who poured that? Which of you long-handed bastards was that?"),
    ],
    "arbour.dress": [
        ("Cold! That's cold. Is that silk?", "Damn, that's cold! Is that silk?"),
        ("It's stopped bleeding. Just like that. It's stopped.", "It's stopped bleeding. Just like bloody that."),
        ("A bandage in silk. I was married in worse.", "Bandaged in silk. I was married in worse, damn it."),
        ("Tighter there. Yes. I do know a little, you know.", "Tighter there. Yes. I'm not a bloody fool, you know."),
    ],
    "arbour.knit": [
        ("I can move it. Look. I can move it!", "I can bloody move it. Look at that!"),
        ("Whole. In hours. My aunt limped for eleven years.", "Whole. In hours. My aunt limped eleven damned years."),
        ("So that's me fit again. Fit for what?", "So that's me fit again. Fit for bloody what?"),
        ("Thank you. No. I take that back.", "Thank you. No. To hell with that, I take it back."),
    ],
    "arbour.tended": [
        ("Your hands are warm. They're the first warm hands down here.", "Your hands are warm. Gods, a person's hands."),
        ("You've done this before. I can tell. Don't stop talking.", "You've done this before, thank hell. Don't stop talking."),
        ("They made you do this? Then I'm sorry. And I'm glad.", "The bastards made you do this? Then I'm sorry. And I'm glad."),
        ("Stay till it's done. Please. It's quieter with you here.", "Stay till it's done. It's a damn sight quieter with you here."),
    ],
    "arbour.taken_note": [
        ("It moved its finger the way I moved mine. Did you see?", "It copied my damned finger. Did you see that?"),
        ("Every time I tie one off, that finger comes a little closer.", "Every knot I tie, that bloody finger leans in."),
        ("I spent ten years learning that. It had it in an hour.", "Ten years I spent learning that. The thief had it in an hour."),
        ("They don't need me tomorrow if I teach them today.", "They won't need me tomorrow if I'm fool enough to teach the bastards today."),
    ],
    "sight.arbour": [
        ("Is that woman being mended? In there? By that?", "Is that woman being mended? By that bloody thing?"),
        ("Look at its fingers. It's being careful with her. That's worse.", "Look at its fingers. It's being careful with her. Hell, that's worse."),
        ("Somebody's ribs, and somebody lying in them. And it glows.", "Somebody's damned ribs, and somebody lying in them."),
        ("They fix us. Like a man fixes a cart.", "They fix us. Like a man fixes his bloody cart."),
    ],
}

THOUGHTS = {
    "arbour.enter": ["The board fits my back. How many backs did it take to learn that?", "If I hold my breath the fingers stop too. They are listening.",
                     "Broken things get thrown out. They are not throwing me out."],
    "arbour.endure": ["I will be rude to it until it is finished. That is my whole plan.", "Pain is only news. I have heard this news before.",
                      "Think about the stairs at home. Fourteen. The ninth one creaks."],
    "arbour.pain": ["There is only the one place, and all of me is in it.", "Somebody is making a noise. I think it is me.",
                    "It must end because everything ends. Hold on to that."],
    "arbour.calm": ["I am grateful, and I will never tell a soul.", "This is what they do with a good horse, too.",
                    "Warm, and nothing hurts. I must not get used to it."],
    "arbour.watch": ["The cords pull and the fingers follow. Cut a cord and a finger sleeps.", "It is gentle because gentle works. That is all it is.",
                     "The long-handed ones bring the resin. No resin, no splint. Remember that."],
    "arbour.plead": ["If I lose the use of it, who am I at home?", "Perhaps something in there understands please.",
                     "I am bargaining with furniture."],
    "arbour.tend": ["My hands know what to do, and for a moment there is nothing else.", "She has a pulse like a bird. It is slowing. Good.",
                    "I took no oath about whose roof I did it under."],
    "arbour.hide": ["Let it watch the wrong hand.", "She mends just the same. Only they go hungry.",
                    "My grandmother hid this from the bishop. I can hide it from a finger."],
    "arbour.chat": ["Talk is half the cure and they cannot steal it.", "If she laughs she will live.",
                    "I must remember her name. Somebody has to carry the names out."],
    "arbour.set": ["It is straight. I hate how well it did that.", "That was the worst of it. Let that be the worst of it.",
                   "It knew exactly where. It has done this many times."],
    "arbour.cast": ["Sealed up like a letter. Posted where?", "It is warm all the way round, like a hand.",
                    "When it hardens I shall have a club on the end of me."],
    "arbour.dress": ["Silk made from somebody down the hall. I had better not think of that.", "The bleeding stopped before I had finished being afraid of it.",
                     "Neat. Neater than I would have done it."],
    "arbour.knit": ["It holds. I could lean on it. I could hit somebody with it.", "They have made me whole so that they can begin again.",
                    "Do not let them see how well it moves."],
    "arbour.tended": ["A person. An actual person, with bitten nails.", "She hums when she works. I will know that tune if I hear it again.",
                      "Whatever they make her do, she was kind to me."],
    "arbour.taken_note": ["Slower. Give it less to see.", "Every good thing I do here, they keep.",
                          "One day it will have no need of anybody standing here."],
    "sight.arbour": ["Whoever breaks goes there. Nobody is let off for breaking.", "It holds her leg the way I would hold a bird.",
                     "The one at the board has clothes from my side of the river."],
}

PERSONA = ("You are in the Mending Arbour: half a ribcage bent over a warm, sloping board: one spine arching overhead, six ribs coming down on the left, "
           "stumps on the right, five long jointed fingers of bone hanging between. It mends what is broken in the hive's captives, quickly and very well. Its fingers feel along a broken limb, set it "
           "in one bad moment, and then a splint of amber resin holds it while the bone knits in hours. It binds open wounds in cold silk. "
           "Nobody here means you harm in this hour, and nobody here is kind: whoever is mended goes back to the machines. Beside the board is "
           "a low step where another captive who knows healing is made to stand and help, while two of the fingers hang over her hands and learn. If you lie "
           "on the board you are hurt, a little drowsy, relieved and ashamed of the relief. If you stand at the step your craft has woken up "
           "in spite of you: you want to do right by the woman in front of you, and you want the hive to learn nothing from it.")

WORDS = {
    "endure": "bearing it, and joking about it", "pain": "in pain from the break", "calm": "eased, against her will",
    "watch": "studying the bone fingers", "plead": "pleading for her limb", "tend": "tending the woman on the board",
    "hide": "working behind her sleeve, hiding her craft", "chat": "keeping her patient talking",
}

PAINS = "a broken limb felt out and set by bone fingers, then held in warm resin"

DONE = {
    ("arbour", "guide"): "The light and the ring meet; the fingers move a hair, and slow.",
    ("arbour", "draught"): "A little of the city's own medicine. Her shoulders come down.",
    ("arbour", "warm"): "The board warms under her.",
    ("arbour", "bands"): "The bands go slack and hang from the board's rim.",
    ("arbour", "fingers"): "Five fingers fold up against the spine, one after another.",
    ("arbour", "splint"): "A splint of old amber, light as a reed.",
    ("arbour", "silk"): "A roll of clot-silk, cold and faintly pink.",
}

LOG = {
    ("arbour", "set"): "A break set ({quality})",
    ("arbour", "knit"): "{name}'s {part} knit to {pct}%",
    ("arbour", "resin"): "Resin poured round the splint",
}
