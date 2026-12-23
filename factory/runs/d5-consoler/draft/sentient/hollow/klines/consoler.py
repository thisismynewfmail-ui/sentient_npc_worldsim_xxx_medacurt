"""The Consoler's words: what a woman says and thinks beside it, who she is there, the panel's answers.  DRAFT, not yet run through
test_hollow_lines.py / test_hollow_words.py."""

LINES = {
    "consoler.enter": [
        ("Who is that? Who is sitting there?", "Who is that? Why does nobody answer me?"),
        ("It has no face. They gave it hands and no face.", "It has no face! Don't put me next to it!"),
        ("A bench. After all that, a bench.", "What is this? What does it want with me?"),
        ("It moved over to make room for me.", "It made room for me. Get me away from it!"),
        ("Is somebody in there?", "Is there somebody in there? Answer me!")],
    "consoler.rigid": [
        ("I am not leaning on that.", "I will not lean on that thing!"),
        ("If I sit still, perhaps it will stop.", "Stop humming. Stop it, stop it!"),
        ("Don't look for the face. There isn't one.", "It keeps turning to me. It has nothing to turn!"),
        ("Six fingers. I counted twice.", "Keep your hand where I can see it!"),
        ("It breathes when I breathe.", "It is copying me. Make it stop!")],
    "consoler.turn": [
        ("Take your hand away. I didn't ask for it.", "Take it away! I never asked you!"),
        ("You are not her. You will never be her.", "You are not her! Don't you dare!"),
        ("I would rather be frightened. That's mine.", "Leave me my fear! It is mine!"),
        ("I know what you are for.", "I know what you are for! You don't fool me!"),
        ("Hum to the wall. I'm not listening.", "Hum to the wall! I am not listening!")],
    "consoler.lean": [
        ("It's warm. I hate that it's warm.", "Why is it warm? Why does it have to be warm?"),
        ("Just for a minute. Then I'll sit up again.", "One minute. Just let me have one minute!"),
        ("Nobody else here has sat down beside me.", "Nobody sat with me. Nobody but this!"),
        ("My heart has gone quiet. I didn't tell it to.", "It has slowed my heart. I can feel it do it!"),
        ("Don't tell anyone I leaned.", "Don't you tell a soul about this!")],
    "consoler.weep": [
        ("I miss being asked how I am.", "Somebody ask me how I am! Somebody real!"),
        ("It learned that from someone who was crying.", "Who taught you that? Who was crying?"),
        ("I had stopped. I had really stopped.", "I had stopped crying! Why did you start it again?"),
        ("At home there was a lamp in the window.", "I want to go home. I want to go home!")],
    "consoler.listen": [
        ("Wait. I know that tune.", "I know that tune! Where did you get it?"),
        ("She never hummed it so evenly.", "That's not how she hums it! What did you do?"),
        ("There's a breath missing. It doesn't need to breathe.", "It never stops for breath. Never!"),
        ("Again. Do that part again.", "Again! Do that part again!")],
    "consoler.voice": [
        ("That's {kin}. That's {kin}'s voice.", "{kin}! That's {kin}! Where is she?"),
        ("If they have her voice, they have her.", "They have her! They have her in here!"),
        ("{kin}? Is that you?", "{kin}! {kin}, can you hear me?"),
        ("It took that out of her. Out of {kin}.", "What have you done to {kin}?")],
    "consoler.phrase": [
        ("That wasn't it. That was someone.", "That was a person! Who said that?"),
        ("Say it again. Whoever you are.", "Say it again! Please, say it again!"),
        ("It doesn't have words. So who has?", "It has no words! Who are you?"),
        ("I heard you. I'm still here.", "I heard you! I'm here! I'm here!")],
}

THOUGHTS = {
    "consoler.enter": ["They sat me down beside a thing that is shaped like company.", "It made room for me. That is the worst of it.",
                       "The hood turned to me. There is a light in it and nobody."],
    "consoler.rigid": ["If I don't move, it can't think I want this.", "Its hand is open over mine. It doesn't close. It waits.",
                       "It breathes a little slower than I do. I keep catching up."],
    "consoler.turn": ["I turned my back and it only lifted its hand and waited.", "Every time I'm calm it puts the hand back.",
                      "They want me quiet. So I won't be."],
    "consoler.lean": ["I'm tired, that's all. It's something to lean on.", "Someone measured how long it takes me to stop shaking.",
                      "I am calmer. I can feel who that is good for."],
    "consoler.weep": ["It doesn't mind if I cry. It doesn't anything.", "I would give a great deal for a real hand.",
                      "I was brave until something was kind to me."],
    "consoler.listen": ["I know this tune from a kitchen, from a morning.", "It holds the note too long. No one has that much air.",
                        "I catch myself waiting for the next part."],
    "consoler.voice": ["{kin} is in this place, or was.", "They kept her voice and put it in this.", "I must tell the others I heard {kin}."],
    "consoler.phrase": ["Someone out there can speak through it.", "Someone knows where I'm sitting.", "The hum stopped and a person came through."],
}

PERSONA = ("You sit on a bench grown out of the wall, beside a faceless figure of warm, cloudy resin under a dark hood. It holds a broad, open, "
           "six-fingered hand a little above yours and never closes it. A soft cuff keeps your left sleeve on the arm rest; nothing else holds you, and "
           "you may turn away: then it lifts its hand and waits. It hums, and the hum makes you calmer whether you want it or not. You know it was built "
           "to do that, because frightened people spoil whatever this place is making. You may hate it, lean on it, be ashamed that it helps, or tell it "
           "what you think of it; it does not understand words. If it hums in the voice of someone you love, then they have her voice, and perhaps they "
           "have her.")

WORDS = {"rigid": "sitting stiffly beside it", "turn": "turned away from it", "lean": "leaning on the wing of the bench",
         "weep": "crying quietly beside it", "listen": "listening to the hum"}

PAINS = "nothing hurts; a warm heaviness in the arms, and shame at how much easier it is to breathe"

DONE = {
    ("consoler", "plain"): "The violet reed goes dark. It hums in no one's voice now.",
    ("consoler", "silence"): "The reeds go dark. It goes on sitting with her.",
    ("consoler", "lift"): "The hand lifts away and waits, open.",
    ("consoler", "reed"): "The reed slides out of its throat, still humming.",
}
LOG = {
    ("consoler", "leaned"): "{name} leaned on it",
    ("consoler", "turned"): "{name} turned away",
    ("consoler", "spoke"): "Through it: '{phrase}'",
    ("consoler", "plain"): "Its hum was made plain",
    ("consoler", "silence"): "Its hum was silenced",
    ("consoler", "lift"): "Its hand was lifted away",
    ("consoler", "reed"): "A voice-reed was taken from its throat",
}
