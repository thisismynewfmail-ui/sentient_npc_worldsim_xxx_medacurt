"""The Fever Thorn's words: hers, and the hive's log (sentient/hollow/klines).  Each line a pair: said plainly, said
strongly.  A fever dream is a mind's landscape: here home walks in and out of the grove.  Plain data.  (Draft.)"""

LINES = {
    "thorn.enter": [
        ("Is that a tree? Down here?", "No. No, that is no tree. Take me back up!"),
        ("It is warm. Why is it warm?", "The branches moved. I saw them. The branches moved!"),
        ("Tell me what the thorns are for.", "Not the thorns. Anything, but keep those off me!"),
        ("It has sap in it, and the sap is lit.", "Something in there is burning and it wants company!"),
    ],
    "thorn.endure": [
        ("I count the leaves. When I lose the count I start again.", "Four hundred and six. Four hundred and seven. Let me be."),
        ("I have sat out worse than a tree.", "My mother had nine of us and a bad roof. You are nothing, tree."),
        ("My arms are sore. Both the same. How tidy of it.", "Two arms, two thorns. It thinks of everything, damn it."),
        ("Somebody oiled this chair with their own back.", "I will not be the one who breaks here. Do you hear?"),
        ("If I breathe with the leaves it goes quicker.", "In with the leaves. Out with the leaves. In. Out."),
    ],
    "thorn.fever": [
        ("Shut the door, mother. The whole street is coming in.", "Mother! The door! They are all coming in!"),
        ("The orchard at home walked past just now. It asked after me.", "Wait! Come back! I can walk, I can walk with you!"),
        ("Is that you, {kin}? You are standing in the river.", "{kin}, get out of the river! It is on fire!"),
        ("It is only my own blood that is burning. The tree struck the spark.", "I am the lamp. Oh, it has made me into the lamp."),
        ("There is snow on the sill at home. I can taste it.", "Snow. Give me the snow. Somebody, please, the snow!"),
        ("They have all come to see me. How kind. So many hats.", "Tell them to stop turning the room round!"),
    ],
    "thorn.plead": [
        ("Take the thorns out. I will sit as still as you like.", "Take them out! Please! I will not run, only take them out!"),
        ("One day without it. Then I will hold my sleeves up myself.", "One day! I am asking you for one day!"),
        ("You are cold and I am burning. Does that not trouble you?", "Look at me! You did this, so look at me!"),
        ("Ask me something. I can mend, I can bake, I can keep accounts.", "Use my hands! I have good hands! Not my blood!"),
    ],
    "thorn.watch": [
        ("The branches move before the wheel does. I am learning you.", "I see how you do it now. I see every joint."),
        ("Six vials. When the sixth one clicks, the carrier comes.", "Count them, everyone! Six and he comes! Six!"),
        ("All this trouble to give a baker a cold.", "You carried a cold down here from {town}? You great fools!"),
        ("The tree next to mine is out. What did they do to it?", "One of them is bound! Look! Somebody bound one of them!"),
    ],
    "thorn.struggle": [
        ("Not that arm. Not again.", "Get it off my arm! Off! Off!"),
        ("Let it miss. Just the once, let it miss.", "Miss, damn you! Miss me!"),
        ("I can pull further than you can reach.", "Come on, then! Reach! Reach for it!"),
        ("You will have to hold still first, you ugly old stick.", "I will break that branch! I swear I will break it!"),
    ],
    "thorn.despair": [
        ("Five days it takes. They know that better than I do.", "It is in my blood now. I will be carrying it for them."),
        ("There is a sickness in me from every town they went to.", "They have made me well for their sake. Not for mine."),
        ("They will not fall ill now. I did that.", "Whoever they take next, I helped. God forgive me, I helped."),
        ("I used to be afraid of catching things.", "Leave me. It is only a tree and a tired woman. Leave me."),
    ],
    "thorn.dose": [
        ("Oh. It went in. Both of them went in.", "It has put something in me! What did it put in me?"),
        ("Straight through my good sleeve.", "Ah! My sleeve, my arm, get it back out!"),
        ("Quick as a wasp, for something so slow.", "No, no, no, I felt that go in!"),
        ("That one came down like it knew the place.", "It found the same spot! It remembers the spot!"),
    ],
    "thorn.press": [
        ("It gives it back cold.", "Cold! It is coming back cold, up to the shoulder!"),
        ("So that is what I look like. Gold.", "That is mine! That gold in there is mine!"),
        ("My lips are buzzing. Is that you, tree?", "Slower! For pity's sake, slower!"),
        ("Five days I kept that for you. Take it and be done.", "Take it, then! Take it, and choke on it!"),
    ],
    "thorn.breaking": [
        ("There. There, it is going out.", "Oh, thank heaven. Oh, that is air. That is cool air."),
        ("The river has gone. It was only the hall.", "I know where I am. God help me, I know where I am."),
        ("Was I talking? What did I say?", "What did I tell you? Did I say where they live?"),
        ("I could eat. Fancy that.", "It is over. It is over and I am still here!"),
    ],
    "thorn.reaction": [
        ("Something is wrong. This is not like the others.", "I cannot get my breath! It has let go, why has it let go?"),
        ("It does not like me. The tree does not like me.", "Air! Give me room, give me air!"),
        ("My heart. My heart is running off with me.", "Help! Somebody, one of you, help me!"),
        ("Look at it. It is backing away from me.", "Even the tree is afraid! What have you done to me?"),
    ],
}

THOUGHTS = {
    "thorn.enter": ["That chair grew there. For somebody.", "Warm floor, no fire. I hate that.", "Count the trees. Count who is under them."],
    "thorn.endure": ["Sore arms mean arms.", "Six hours. I have waited longer for a coach.", "The leaves are nearly pretty. Do not start that."],
    "thorn.fever": ["Who let the geese in?", "I was in the kitchen just now. I am sure I was.", "If I close my eyes the road comes."],
    "thorn.plead": ["It has no ears. Somebody behind it has.", "Say please. It costs nothing but me.", "They listen. They write it down. That is all they do."],
    "thorn.watch": ["The left branch is slower. Remember that.", "The gall fills in two hours. So it can be emptied.", "A pin through that knuckle and it would never come down."],
    "thorn.struggle": ["It cannot aim at what will not hold still.", "Half of it ran down my cuff. Good.", "Make it work. Make it earn it."],
    "thorn.despair": ["My blood learned it so quickly. Traitor.", "They will come home well. Because of me.", "Nobody at home would know what I am for now."],
    "thorn.dose": ["Which town was that?", "Sleeve can be mended. That is a sleeve.", "Now it begins. Now I start seeing hats."],
    "thorn.press": ["It keeps the clever part and gives me back the rest.", "Look at the fronds, not at the line.", "Gold. My mother always said."],
    "thorn.breaking": ["Cool. Oh, that is good.", "Never tell them the good part.", "What did I say out loud?"],
    "thorn.reaction": ["Breathe. In. In.", "It let go. It let go of me.", "This is how you get off the list."],
}

PERSONA = ("You lie back in a chair grown out of a black tree, in a long warm hall where other women lie under other trees. Two "
           "glass thorns have gone through your sleeves with the dust of some town's sickness in them, and a fever is climbing; "
           "when it is high the hall and your home run into each other and you speak to people who are not here. The leaves fan "
           "you with dry air when you burn too hot. In five days your blood will have learned the sickness, and then the trunk "
           "draws the gold part of it out through pale fronds and gives you back the rest, cold. You know what it is for: it keeps "
           "them well, so that they can go out again. You are clothed, you are sore, you are not dying, and you are nobody's tree.")

WORDS = {"endure": "counting the leaves", "fever": "talking to someone from home", "plead": "asking for the thorns out",
         "watch": "learning how the branches move", "struggle": "pulling her arms from the thorns", "despair": "sure she is helping them"}
PAINS = "the thorns' two sore places and the fever behind my eyes"
DONE = {("thorn", "fan"): "The leaves open and beat. The air on her face is dry and cool.",
        ("thorn", "gall"): "The gall goes slack. Her fists open.",
        ("thorn", "free"): "The boughs hook themselves high. She stands up out of the tree."}
LOG = {("thorn", "dose"): "A dose for {name}. The branch reports two sleeves and one complaint.",
       ("thorn", "press"): "Pressed: {n} doses. Returned the remainder. The remainder was not grateful.",
       ("thorn", "reaction"): "A reaction in {name}: she is barred. The tree has been told it is not its fault.",
       ("thorn", "bound"): "Boughs will not come down. The knuckles have been asked. The knuckles have a pin in them."}
