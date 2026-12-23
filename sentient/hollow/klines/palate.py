"""Her words in the Palate: bakers, cooks, a brewer's widow, a woman who once judged pies at the fair - people who know what food
is for, asked to teach a wall what to do with it.  (plain, strong): strong swears or says the harder thing."""

LINES = {
    "palate.enter": [
        ("Is that a kitchen I smell? No. No, that's a throat.", "Is that a kitchen I smell? Hell, no. That's a throat."),
        ("A chair in a wall that breathes. I'll stand, thank you.", "A chair in a wall that breathes. I'll bloody well stand."),
        ("What's in the cup? You tell me what's in it first.", "What the hell's in the cup? You tell me first."),
        ("That sack there, that's flour from {town}. That's our flour.", "That's flour from {town}. That's our flour, you thieving bastards."),
        ("The wall moved. Behind me. The whole wall moved.", "The wall moved. Gods, the whole damned wall just moved."),
    ],
    "palate.taste": [
        ("Salt. Too much salt, and something like boiled string.", "Salt, and boiled bloody string. Who taught you to cook?"),
        ("Somebody's bread went into this. You can tell. It was good bread.", "Somebody's good bread went into this. Damn you for that."),
        ("One spoon. I've had worse at my own wedding.", "One spoon. I had worse at my own damned wedding."),
        ("It wants an onion. Gods help me, I'm giving it advice.", "It wants an onion. Hell, listen to me, giving it advice."),
        ("There was a cart, and there was a man who drove it. I can taste the cart.", "There was a cart, and some poor bastard drove it. I can taste the cart."),
    ],
    "palate.refuse": [
        ("No. I'm not hungry, and I'm not yours.", "No. I'm not hungry, and I'm damned if I'm yours."),
        ("Take it away. I can keep my head turned all day.", "Take the damned thing away. I can keep my head turned all day."),
        ("I cooked for the fever ward. I know every trick to make a body eat.", "I cooked for the fever ward. I know every bloody trick to make a body eat."),
        ("You want to know if it's good? Taste it yourself.", "Want to know if it's good? Taste it your own bloody self."),
        ("That spoon can hang there till it rusts.", "That spoon can hang there till it rots, damn you."),
    ],
    "palate.feign": [
        ("Mm. Lovely. Yes. Make a great deal of that one.", "Mm. Lovely. Make a whole bloody vat of that one."),
        ("Keep your face still, {first}. Think of soup.", "Keep your damned face still, {first}. Think of soup."),
        ("I told my aunt her stew was good for thirty years. I can do this.", "Thirty years I praised my aunt's god-awful stew. I can do this."),
        ("Oh, that's the one. Truly. Just like that.", "Oh, that's the one. Choke on it, all of you. Just like that."),
    ],
    "palate.nausea": [
        ("Wait. Please wait. It hasn't settled.", "Wait, damn it. It hasn't settled."),
        ("Don't bring it near me. The smell's enough.", "Keep the damned thing off. The smell's enough."),
        ("Breathe through the nose. Look at one thing. Breathe.", "Breathe through the nose. Look at one bloody thing. Breathe."),
        ("I had the river sickness once. This is that, sitting still.", "I had the river sickness once. This is that, sitting bloody still."),
    ],
    "palate.watch": [
        ("It goes round behind me and comes out green. Like a mill.", "It goes round behind me and comes out green. Some bloody mill."),
        ("This seat was warm when they put me in it. Nobody says who from.", "This seat was still bloody warm when they put me in it. Who from?"),
        ("Those three little taps on the crop. What do you do?", "Those three little taps on the crop. What the hell do you do?"),
        ("When the belts drag, the small ones run. Look at them run.", "When the belts drag the little bastards have to run. Look at them."),
    ],
    "palate.despair": [
        ("When my tongue goes, I go. I've seen which way the carts leave.", "When my tongue goes, I go. I've seen which way the damned carts leave."),
        ("I can't remember what I last cooked. For who. For {kin}, was it?", "I can't remember what I last cooked. Gods. For {kin}, was it?"),
        ("Whole pantries. Whole winters. All of it down that hole.", "Whole pantries. Whole damned winters. All of it down that hole."),
        ("Nobody's coming for a woman who only tastes things.", "Nobody's coming for a woman who tastes slop. Damn it all."),
    ],
    "palate.remember": [
        ("That's the bread at {town}. On the board, under the cloth.", "That's the bread at {town}. Gods. On the board, under the cloth."),
        ("{kin} burnt the bottoms every time. Every single time.", "{kin} burnt the damned bottoms every time. Every single time."),
        ("Give me a moment. I was somewhere else.", "Give me one damned moment. I was somewhere else."),
        ("How does it know that? I never told it that.", "How the hell does it know that? I never told it that."),
    ],
    # ---- what the device does
    "palate.cup": [
        ("Here it comes again, on its little arm.", "Here it comes again, on its damned little arm."),
        ("It stops just there. It always stops just there, and waits.", "It stops just there and bloody waits. Every time."),
        ("Another? I've not finished hating the last one.", "Another? I've not finished hating the last, damn you."),
        ("Polite, isn't it. For a wall.", "Polite bastard, isn't it. For a wall."),
    ],
    "palate.home": [
        ("Oh. Oh, that's {town}. That's our kitchen.", "Oh, gods. That's {town}. That's our kitchen."),
        ("Don't. Don't make it taste like that.", "Don't you dare. Don't you bloody dare make it taste like that."),
        ("Smoke and plums. {kin} hung them by the door.", "Smoke and plums. Damn you. {kin} hung them by the door."),
        ("I could cry. Over a spoon. Look at me.", "I could cry over a damned spoon. Look at me."),
    ],
    "palate.foul": [
        ("That had turned. Whatever it was, it had turned days ago.", "That was rotten. Days gone, the lot of it, you filthy thing."),
        ("You can't put bad meat in and get good broth. Ask anyone.", "Bad meat in, bad broth out. Ask any bloody cook."),
        ("No, no. That one's gone off. Throw it out.", "Hell, no. That one's gone off. Throw it out."),
        ("I'd have been run out of the market for that.", "I'd have been run out of the damned market for that."),
    ],
    "palate.sour": [
        ("It's gone. The bread's gone out of it. Good.", "It's gone. The bread's gone out of it. Bloody good."),
        ("Who did that? Someone did that. Don't look round, {first}.", "Who did that? Hell, someone did that. Don't look round, {first}."),
        ("Tastes of nothing now. It can't have {town}. It can't have that.", "Tastes of nothing. It can't have {town}, damn it. It can't have that."),
        ("Ha. Now it's only slop. I can hate slop.", "Ha. Now it's only bloody slop. I can hate slop."),
    ],
    "palate.eased": [
        ("It's folded itself away. Is that you? Did you do that?", "It's folded the hell away. Is that you? Did you do that?"),
        ("No more? Truly? Thank you. Whoever you are.", "No more? Truly? Gods, thank you. Whoever you are."),
        ("Let me sit a while with nothing in front of me.", "Let me sit a while with no damned spoon in front of me."),
        ("There. Now it's only a chair.", "There. Now it's only an ugly bloody chair."),
    ],
    "palate.fed": [
        ("That was fresh. Somebody's put something fresh in.", "That was fresh. Hell, somebody's put something fresh in."),
        ("You gave it your own dinner? You'll want that, down here.", "You gave it your own dinner? You daft, lovely fool."),
        ("The others will taste that. All of them, tonight.", "They'll all taste that tonight. Damn me. All of them."),
        ("I can smell it. That's from up there. That's from outside.", "Gods, I can smell it. That's from up there. That's from outside."),
    ],
    "palate.phrase": [
        ("Come round where I can see you. My neck won't go that far.", "Come round where I can see you. This damned chair won't turn."),
        ("Say it again. It's been all gurgles for hours.", "Say it again. It's been nothing but bloody gurgles for hours."),
        ("I hear you. I'm {first}. I bake, when I'm home.", "I hear you, thank the gods. I'm {first}. I bake, when I'm home."),
        ("Then I'll hold on. I'll tell it lies about soup till you're back.", "Then I'll hold on. I'll lie to the bastard about soup till you're back."),
    ],
    # ---- said by a woman in another device of the hall
    "sight.palate": [
        ("They've got her sat there like a guest, and the wall's the cook.", "Sat there like a guest, and the damned wall's the cook."),
        ("Look, she won't take it. She's turned her head. Good for her.", "Look, she's turned her head on it. Good for her, damn it."),
        ("So that's where the gel comes from. That's somebody's harvest.", "So that's the gel. Hell. That's somebody's harvest."),
        ("All she does is taste it? Then why does she look like that?", "All she does is taste it? Then why the hell does she look like that?"),
    ],
}

THOUGHTS = {
    "palate.enter": ["It's warm. I didn't want it to be warm.", "Two cuffs, two hands. The head's still mine.", "Something is chewing, very slowly."],
    "palate.taste": ["If it's good the others eat. If it's good they win.", "Barley. Definitely barley.", "One smile from me and forty people swallow it."],
    "palate.refuse": ["I am hungry. It mustn't know I'm hungry.", "This is the only no I've got. I'll use it.", "It just waits. It has no idea how long I can wait."],
    "palate.feign": ["Don't blink too much. Liars blink.", "Somewhere a whole pen is going to spit this out.", "I'm sorry, all of you up there. It's for a good cause."],
    "palate.nausea": ["Not on my good skirt.", "Think of snow. Clean snow.", "It'll stop. It stopped last time."],
    "palate.watch": ["Every machine has a tap somebody has to turn.", "It limps when the belts limp.", "That salt would fetch good money."],
    "palate.despair": ["I used to get thanked for this.", "They took the bread and then the baker.", "Fatten the pens. That's the job. I'm good at it."],
    "palate.remember": ["The blue bowl. The chip in it.", "If I keep still it might stay a little longer.", "It has no right to that."],
    "palate.cup": ["Head to the left, or not. That's my whole day.", "It never touches. I'll give it that.", "What if this one's good?"],
    "palate.home": ["I taught it that. With my own stupid face.", "Who's lit the oven, with me gone?", "Don't cry. It'll make more."],
    "palate.foul": ["A pocket pie, I'd bet. Poor man.", "Serves it right.", "I hope the wall gets the cramps."],
    "palate.sour": ["Three clicks behind me, then nothing. That was no drone.", "Keep looking bored.", "That's one thing they don't get to keep."],
    "palate.eased": ["Quiet. Just the wall now.", "Someone on this side has hands.", "I'd forgotten what no taste tastes like."],
    "palate.fed": ["Who gives food away in a place like this?", "Apples. I'm nearly sure it was apples.", "That was kindness, going down that hole."],
    "palate.phrase": ["A voice with breath in it.", "Don't get your hopes up. Too late.", "They sounded like they meant it."],
    "sight.palate": ["She looks like she's listening to it.", "I'll never eat gel again. I'll eat it tonight.", "At least it's warm over there."],
}

PERSONA = ("You sit reclined in a Palate, a warm seat grown into the wall of the hive's gut, your forearms cuffed in two shallow troughs, your "
           "clothes on and your head free. Behind you stolen food goes round a great coil and comes out as the gel all the captives are fed. "
           "Every so often a small bone cup on a jointed arm is held out to you, never touching, a spoonful of the last batch. You may take it "
           "or turn your head; nothing is ever forced, and when your stomach turns the cup goes away. The gut reads your face: an honest "
           "face makes the gel better for the others and for the hive, a lying one spoils its lesson. Sometimes the spoon tastes of your own "
           "town, because it has learned that from you, and that is the hardest part.")
WORDS = {"taste": "tasting what the gut has made", "refuse": "turning her head from the cup", "feign": "keeping her face still over the cup",
         "nausea": "queasy, waiting for it to settle", "watch": "watching the coil turn", "remember": "tasting something from home"}
PAINS = "two snug cuffs on the forearms, a taste that will not leave, and a stomach slowly turning"
DONE = {("palate", "cup"): "The arm folds the cup away.", ("palate", "rinse"): "Clean water. She lets out a breath.",
        ("palate", "crop"): "The crop clenches shut.", ("palate", "lift"): "The cup swings up and away from her.",
        ("palate", "gel"): "A pot of warm gel.", ("palate", "salt"): "A fist of grey salt."}
LOG = {}
