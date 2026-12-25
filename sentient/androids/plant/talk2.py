"""What is said in the great works of a metropolis (talk.py says how this is written down, and takes it in).

LINES2    by whoever is being worked on
MACHINE   by nobody: what comes out of a jar with eight minds in it, what somebody says who has just been put together to work there
STAFF2    by the twelve who only work here (staff2.py): key -> manner -> [...], "any" for whichever manner it has
"""
LINES2 = {
    # ================================================================ up
    "p_ascend": {
        "flat": ["We are going up. I was not told about up.", "I have counted three floors. There is a fourth. I can hear it.", "The hall is getting smaller. I had thought I was the one who would.", "The chain is new. The marks on the wall beside it are at the height of heels."],
        "fem": ["Up? UP? What's up there? Nothing good's ever kept UPSTAIRS!", "I can see the street through that glass. There's people watching. There's a man EATING.", "Oh no. No no. There's another floor of it. There's ANOTHER floor.", "Don't kick, we'll swing. Don't - who's kicking?"],
        "nan": ["It's a lift! I did always want to work somewhere with a lift.", "I do hope there's a landing. There's usually a landing, with a plant on it.", "Goodness, how it goes on. You could put a whole street in here. ...I think they have.", "Third floor: haberdashery! ...Nobody? No."],
        "lab": ["Going up. So we're coming down, after.", "Good chain. Doesn't care what's on it.", "Hoisted plenty. Bricks, mostly. Bricks don't look down."],
    },
    "p_wheel": {
        "flat": ["It is choosing a direction for me.", "Left, right, or straight on. I have not been asked."], "fem": ["Whoa - whoa whoa whoa, not so FAST -", "Which one's the good one? There's a good one, isn't there? ISN'T there?"],
        "nan": ["Wheee - oh! Oh, I shouldn't enjoy that, should I.", "Round we go! Hold your hats! ...They've had our hats."], "lab": ["Points. Used to throw these.", "Swing me straight, will you."],
    },
    "p_wheel_twice": {
        "flat": ["That was a full turn. There was no reason for a full turn."], "fem": ["It did that on PURPOSE. It's PLAYING with us!"], "nan": ["Again? Oh, somebody's having fun. I'm glad somebody is."], "lab": ["Showing off."],
    },
    # ================================================================ what they looked like
    "p_facelift": {
        "flat": ["There is a flower in front of my face. It is brass. It is opening.", "It has asked me to hold still in my own voice."], "fem": ["Oh, is it a facial? Tell me it's a facial. ...Why's it got HOOKS on it?", "No. Not my - it's the only thing anybody ever LOOKED at, not my face -"],
        "nan": ["What a pretty thing! Like a sunflower. Is it for m", "I've just done my cheeks. I did them specially. You won't smudge them?"], "lab": ["Never used it much. Go on.", "It's not worth the trouble, that one."],
    },
    "p_faceless": {
        "flat": ["That one there is me. This one here is also me. I do not know which of us you are talking to.", "I can feel the air on my eyes. All the way round."], "fem": ["It BLINKED at me. My own face just BLINKED at me!", "Don't look. Don't anybody look at me. ...What do I look like? No, don't tell me."],
        "nan": ["She looks so worried, going off by herself. Somebody ought to go with her.", "Is it very bad? You'd say, wouldn't you, if it was very bad?"], "lab": ["Draughty.", "Hm. So that's what the wife's been looking at."],
    },
    # ================================================================ six at a time
    "p_rosette": {
        "flat": ["There are six places. I am in the first. I can see the other five, and I have understood the sequence.", "It turns every eight seconds. I will be somebody else in forty."],
        "fem": ["That's her arms. That's HER arms, and I'm next to - which way does this thing TURN?", "I don't want to see. Why have they made it so you can SEE?"],
        "nan": ["Oh, it's a roundabout! ...Oh. Oh, it's not a nice roundabout.", "Excuse me, you there, two along - is it very sore? Only it's nearly my turn."], "lab": ["Six stations. Eight seconds. That's tidy work, that is.", "Saw a wheel like this once. It did chickens."],
    },
    "p_rosette_arms": {
        "flat": ["Both at once. That is efficient.", "I had something in that hand."], "fem": ["Not both! You can't take BOTH, what am I supposed to HOLD ON with?", "Let go let go let GO -"], "nan": ["Oh! You have got a grip! Are we dancing?", "Mind that one, dear, it clicks."], "lab": ["Go on, pull. Harder than that.", "That's thirty years of roofs, that arm."],
    },
    "p_rosette_legs": {
        "flat": ["I will not be walking home, then."], "fem": ["I'll never - I had SHOES for those -"], "nan": ["And there go the stockings."], "lab": ["Won't need boots."],
    },
    "p_rosette_heart": {
        "flat": ["It has opened my chest. There is a light in there. I had not known that I was lit."], "fem": ["That's what's keeping me WARM, you can't just take what's keeping me -"], "nan": ["Is that it? Is that mine? It's so small. I always thought it would be bigger."], "lab": ["Cell's on the left. Two clips."],
    },
    # ================================================================ heads
    "p_voicer": {
        "flat": ["It would like me to open. I have nothing to declare."], "fem": ["What's the hook for? What's the - I'm not opening my - mmf"], "nan": ["Aah? Like at the dentist? Aaaah. I'm being very g"], "lab": ["Not much of a talker. You'll be disappointed."],
    },
    "p_voicer_draw": {
        "flat": ["I can hear myself. I am over there. I am saying this over th"], "fem": ["That's me - that's ME, that's me TALKING, why am I talking from OVER -"], "nan": ["Oh! Oh, how funny, I sound just like my m"], "lab": ["Huh. That what I sound l"],
    },
    "p_quorum": {
        "flat": ["There are seven in that jar. It has eight places.", "I am told that I will be consulted."], "fem": ["I'm not going in there with THEM. Listen to them! They're all talking at ONCE!", "Are they - can they SEE me? They're all looking at me. They haven't got anything to look WITH."],
        "nan": ["Company! After all that! Budge up, dears, is there room for a little one?", "Will I still be me? I shouldn't like to be a bother if I'm not me."], "lab": ["Committee. Christ. Just melt me."],
    },
    # ================================================================ flat
    "p_told_flat": {
        "flat": ["'A good figure.' It is the first time anybody has said so."], "fem": ["'Flat'? What do you mean, 'flat'? I'm not FLAT, I've never been FLAT -"], "nan": ["To be put on a wall? Like a picture? Oh! Will there be a frame?"], "lab": ["Wallpaper. Never thought."],
    },
    "p_spreader": {
        "flat": ["It is a bed. I have made a great many. I have not been in one."], "fem": ["Cold! That's COLD! Who sleeps on a -"], "nan": ["Am I to lie down? In my shoes? If you're sure, dear."], "lab": ["Won't get up again from this one, will I."],
    },
    "p_spreader_pose": {
        "flat": ["My arm does not normally rest there. I am making a note of it."], "fem": ["Not like that! I look RIDICULOUS like that! At least let me do my own HANDS!"], "nan": ["Up a little? Like so? I feel quite the picture.", "Chin to the left - oh, you're so particular!"], "lab": ["Bent it the wrong way there, chief."],
    },
    "p_calender": {
        "flat": ["Two cylinders. The gap is smaller than I am.", "My feet have gone in. They report that they are wide."], "fem": ["It's got my foot! It's got my FOOT, turn it OFF, turn it off turn it off TURN IT", "No no no it's not going to FIT, I'm not going to FIT -"],
        "nan": ["Oh, it's a mangle! I know mangles. You mind your fingers with a mangle. ...Oh, dear.", "Only I'm not laundry, you see. I'm not l"], "lab": ["Rolled plate for a living, once. Slow's better. Do it slow.", "Feel that. That's forty ton."],
    },
    "p_calender_one": {
        "flat": ["I am now four inches deep. I had been nine.", "I can see further to each side."], "fem": ["hhh - can't - can't get my - hh -"], "nan": ["I'm all over the place! I'm - oh, that's my elbow. Hello, elbow."], "lab": ["Hff. Again, then."],
    },
    "p_calender_back": {
        "flat": ["It has stopped. It is going back. It is going to do it again."], "fem": ["It's letting me go - it's letting me - it's NOT, it's NOT letting me go -"], "nan": ["Oh, thank y - oh. Oh, you were only straightening me."], "lab": ["Crooked, was it. Can't have that."],
    },
    # ================================================================ the Window
    "p_window": {
        "flat": ["There is somebody behind the glass. I would like it noted that I can see them.", "I am being held up to a lamp, as one does with an egg."], "fem": ["Hello! HELLO! I can see you! Yes, YOU, with the pencil!", "Look at me. Look at my FACE. No, not the form - me!"],
        "nan": ["Good evening! What a nice room you have. Is that a kettle?", "I'll stand up very straight. ...I can't, can I. I'll hang very straight."], "lab": ["Somebody's hand on a button. There's always a hand.", "Get on with it. You've a queue."],
    },
    "p_told_rosette": {
        "flat": ["'Rosette.' That is a kind of window. Or a prize."], "fem": ["What's a Rosette? Is it a ribbon? Is it a PRIZE? Why's everybody SCREAMING if it's a -"], "nan": ["A rosette! I never won one before!"], "lab": ["Six at a time. Heard about that."],
    },
    "p_told_well": {
        "flat": ["Down. I had an idea that it might be down."], "fem": ["How far down? How FAR DOWN? I can see it GLOWING -"], "nan": ["A well? I could do with a drink of w - oh. Not that sort."], "lab": ["The big one. Right."],
    },
    "p_told_free": {
        "flat": ["'Let it go.' I do not know the procedure for that."], "fem": ["...What? What did it say? Did it say - don't you DARE be joking."], "nan": ["Me? You're sure you mean me? There's a lady behind who's been waiting much longer."], "lab": ["Say again?"],
    },
    "p_spared": {
        "flat": ["I am standing. Nobody is holding me. I require a moment.", "I do not know which way out is. I have only ever been carried in."], "fem": ["I'm not going to ask why. I'm not going to ask. I'm going to walk to those stairs, and I'm not going to run. ...I'm going to run.", "Who was it? Behind the glass - who WAS it?"],
        "nan": ["Oh, my legs! Hello, legs! ...What about the others? Somebody ought to do the others.", "Thank you! THANK you! I can't see you, but thank you!"], "lab": ["Huh. ...Ta.", "Don't look back. Don't look up. Walk."],
    },
    # ================================================================ on the way round
    "p_helix": {
        "flat": ["This is a spiral. A spiral has a middle.", "I have passed that lamp before. It was lower then. It was not: I was higher.", "The room in the middle has windows on every side. Nobody in it looks up.", "I can see all four floors from here. There is no floor on which nothing is being done."],
        "fem": ["We're going round it. We're going ROUND it, like water round a - don't say it.", "There's one across the way waving at me. Is she waving? ...That's not waving.", "Hey! You! Other side! Can you see how far it GOES?", "I'm dizzy. I didn't know I could be dizzy. What a thing to find out TODAY."],
        "nan": ["It's like the inside of a shell. The sort you hold to your ear. ...You can hear the sea. That isn't the sea, is it.", "Yoo-hoo! Over there! I like your hair! ...She hasn't any hair. Oh, I have put my foot in it.", "If we all sang the same thing, we'd be a round! Do you see? Because we're going r - no.", "I spy with my little eye something beginning with F."],
        "lab": ["Long way down. Good rail, mind.", "Somebody built this. Sat at a table and drew it. Had their tea.", "See the ones below? That's us in a minute.", "Whole house has a lean to it. Everything rolls the one way."],
    },
    "p_low": {
        "flat": ["It is brighter from here. My feet are casting a shadow on the ceiling.", "Six are going down. They are holding hands. I will be able to see how it comes out."],
        "fem": ["That's hot. That's - I can feel that from HERE.", "They're looking up at us. Why are they looking at US? Look at each OTHER!", "I'm not going to scream. I've decided. I'm not going to give them the - oh God it's MOVING -"],
        "nan": ["It's ever so warm! I could dry my stockings. If I had my stockings.", "Six of them in a ring, like a birthday! ...Who blows out the candles?"],
        "lab": ["That's a proper pot. Hundred ton if it's a pound.", "Feel your grease going soft? That's how you know."],
    },
    "p_chandelier": {
        "flat": ["There are {count} hooks empty. I assume we are waiting.", "I am facing somebody. I had not faced anybody since this morning."], "fem": ["Hi. ...Hi. I'm sorry. I don't know what you say.", "Are you all right? Stupid question. Give me your hand. GIVE me it."],
        "nan": ["Good evening, all! Isn't this cosy. Shall we go round and say our names?", "We make a set! Oh, do let's pretend we're a set."], "lab": ["Evening.", "Room for {count} more, looks like."],
    },
    "p_chandelier_lock": {
        "flat": ["That was a pin going home. We are six."], "fem": ["That's it. That's all of us. Don't let go of me."], "nan": ["All present! Everybody hold on to somebody."], "lab": ["Full house."],
    },
    "p_chandelier_warm": {
        "flat": ["I would like to say that it has been a pleasure to be lowered with you.", "Please look at me and not at it. I will look at you and not at it."], "fem": ["Look at me! Don't look down, look at ME - what did you do? Before? What was your JOB?", "I've got you. I've got you I've got you I've got y"],
        "nan": ["Now, who knows a song? Anybody. Quickly, dears, it needn't be a good one.", "It's all right. It's all right. It's only warm. Look, we're all still here."], "lab": ["Nobody let go.", "Legs up. Won't help. Legs up anyway."],
    },
    "p_docked": {"flat": ["I am on a wagon. I had been told that I stack."], "fem": ["Is that - that's OUTSIDE. I can smell rain! Hey! HEY! I'm in the CUBE!"], "nan": ["A trip! And I haven't packed. ...I have, rather."], "lab": ["Back on the road, then."]},
    "p_tannoy": {
        "flat": ["The ceiling has spoken. I have nothing to add.", "I heard. We all heard. That is what it is for."], "fem": ["Shut UP! Shut up shut UP!", "Did you hear that? Did you HEAR what it said?"], "nan": ["Was that for us? How nice to be told things.", "Yes, dear! We heard you, dear!"], "lab": ["Noise.", "Say it to my face. ...No. Fair enough."],
    },
    "p_mute": {
        "flat": ["(Its mouth moves. It appears to be counting.)", "(It says something, carefully, twice. Nothing comes.)"], "fem": ["(She is shouting. There is only the click of her jaw.)", "(Her mouth makes the shape of a name.)"],
        "nan": ["(It is telling you something at length, with every sign of enjoying it, and there is not a sound.)", "(It mouths: thank you. It mouths it again.)"], "lab": ["(It looks at you. It shuts its mouth.)"],
    },
}

LINES2.update({
    # asked, by something with an ear trumpet, whether there is anything they would like to add
    "p_words": {
        "flat": ["Please tell the house on the corner that the left tap has to be turned twice.", "I was going to say something. It was the right length. It has gone.", "For the record: I was on time. Every day. Write that down in full.", "I do not have last words. I have only the next ones.", "Two hundred and six. That is how many stairs. Nobody ever asked.",
                 "It was quite a good door. I opened it well."],
        "fem": ["Tell him I took the ring off MYSELF.", "I had such a nice coat. It was GREEN. Put down that it was green.", "I'm not finished. That's it. That's what I want it to say: I'm not FINISHED.", "Don't write that I was brave. I wasn't. Write that I was LOUD.", "Somebody's got my name written on the inside of a cupboard. They'll find it. They'll FIND it.",
                "Is it for somebody? Who's it FOR? ...Nobody ever reads them, do they."],
        "nan": ["There's a cake in the oven. Somebody ought to know there's a cake in the oven.", "Only that I should have liked to see how she turned out. She was going to be tall.", "Oh! Thank you for asking! I hadn't prepared anything. Um. Wrap up warm?", "Tell them it was no trouble. It was never any trouble.", "The third stair creaks. If you come in late, dear, mind the third stair.",
                "Could you put 'lovely'? Just that. I had a lovely - yes. Just that."],
        "lab": ["Bolts want doing on the east bridge. Told 'em. Tell 'em again.", "No.", "Held it up as long as I could. That'll do.", "There's a lad called Pike on the night crew. He's all right. Put that.", "Thirty years. One day off. Rained.", "Mind your fingers."],
    },
    "p_bark": {
        "flat": ["It is a dog. It has been made out of porters.", "I am pulled slightly to the left. It is not the wind."], "fem": ["Get it AWAY from me, get it - it's got HANDS, why's it got HANDS -", "Down! DOWN! Who LETS it -"],
        "nan": ["Oh! Good boy! ...Good boy? Oh, he's not a good boy.", "Does it want its tummy - no. No, I don't think it has one."], "lab": ["Off, you.", "Had a dog. Wasn't that."],
    },
})

STAFF2 = {
    # a voice out of the ceiling.  {tag}: how many have ended here, {n}: a number, {who}: a name
    "s_tannoy": {
        "clerk": ["Number {n}. Number {n} to the Window. Number {n} need not bring anything.", "The time is a quarter past. {tag} so far. We are behind.", "Would whoever is singing on the Helix please stop. It has been minuted.", "Attention. Fingers are not to be left on the belts.",
                  "This is a test. ...That was a test. It was satisfactory."],
        "gamer": ["Gooood evening, everybody on the hooks! Wave if you can! ...Aw. Some of you can't.", "Ladies and gentlemen, the number is {n}! Who's {n}? Is it YOU? It's you!", "Sweepstake on the next Rosette! Blue wins if anybody says 'please'!", "{tag}! That's {tag} tonight! Somebody get a cake! Somebody get {who} a cake! Too late!"],
        "devout": ["Hush, now. Hush. It is listening to you too.", "{tag} have gone down tonight. The light was very even.", "Look up, all of you. There. That was the last time you looked up. Was it not lovely?"],
        "curious": ["A question for everybody. If you could keep one thing. You can't. But if you could?", "Could number {n} think of something nice, please, and hold on to it? We are measuring.", "Does anybody out there remember what they had for breakfast? Whose breakfast?"],
        "gentle": ["Lights down soon, dears. Not for you. For us.", "{who}, if you can hear me: nearly there. Nearly all done.", "Don't pull on the hooks, my loves. It only makes marks."],
    },
    "s_faster": {"any": ["Let us see {what} do that at a quarter more.", "{What} has been dawdling.", "Quicker, on {what}. They will not notice. They never notice. ...They noticed."], "gamer": ["Ooh, turn {what} UP!"], "gentle": ["Get it over with for them, on {what}. There."]},
    "s_slower": {"any": ["{What} is rushing it. One should be able to follow.", "Slower, on {what}. I have only the two eyes. Seven. Slower.", "Let {what} take its time. Nobody in it is going anywhere."], "gamer": ["Slow motion! On {what}! I LOVE slow motion!"]},
    "s_window": {
        "any": ["Closer. ...No. Not you. The one behind you. No, you will do.", "{who}. That is a name for a bread knife.", "Turn it round. Ah. There it is. There is always something."],
        "clerk": ["{who}. Yes. We had an opening for one of you at ten past."], "gamer": ["Eeny. Meeny. Miney. {who}!", "Heads or tails, {who}? Ha! It's never tails."], "devout": ["This one shines a little. Let it shine all the way down."],
        "curious": ["What do you do when nobody is watching, {who}? This?"], "gentle": ["Chin up, {who}. That's lovely. That's the last picture anybody will have of you."],
    },
    # somebody soft has sat down at the desk
    "s_desk": {
        "any": ["Sit. Sit! It is warm. I have only just got up from it.", "Would you like a go? Everybody would like a go. They say they would not.", "That lever is the pace. That one is the pace as well. They are all, in a way, the pace."],
        "clerk": ["You may use the chair. You will initial everything."], "gamer": ["Player two! PLAYER TWO HAS ENTERED THE - sit down, sit DOWN, it's your turn!"], "devout": ["You have come to look down with me. Few come up. Look."],
        "curious": ["Oh, please. I have always wanted to know which ones one of YOU would pick."], "gentle": ["There's a cushion, dear. It gets to you in the back, this work. Not the heart. People always think the heart."],
    },
    "s_judging": {
        "any": ["By hand! Then I shall watch your face, and you shall watch theirs.", "You have forty seconds for each. The last one who sat there used thirty-nine.", "They can see you, you know. It is only a window."],
        "gamer": ["You're picking? YOU'RE picking? Oh, this is the best night of my LIFE."], "gentle": ["Be kind. Be quick. It's the same thing, up here."],
    },
    "s_judged": {
        "any": ["You see? One gets the hang of it.", "I would have said the same. That should worry you.", "Quick! That was quick. The first one usually takes longer.", "Did it say something? They do say something. One stops hearing it at about the ninth.", "Next."],
        "gamer": ["OOH. Cold! I like you!"], "clerk": ["Noted. Your initials. There, and there."], "devout": ["You did not look away. That is how it begins."], "curious": ["Why that one? No, tell me. What was it? Was it the ears?"],
    },
    "s_spared": {
        "any": ["...What have you done. It is STANDING on something.", "That one was counted. That one was COUNTED, and now there is a hole where it was.", "One. You have saved one. Do you know what you have told all the others?"],
        "gamer": ["Hey! HEY! No fair, you can't take pieces OFF the board!"], "clerk": ["There is no form for that. I wrote the forms. There is no FORM for that."], "devout": ["It was promised. You have broken a promise. Not mine."], "gentle": ["Oh, you poor dear. You think that's kind. Now it has to come back and do it all again."],
    },
    # what only they do
    "s_shovel": {"any": ["Rags. Rags. Somebody's Sunday hat. Rags.", "It's hungry. It's always hungry. We've that in common.", "Burns blue when there's perfume on it.", "Four hundredweight an hour, and it's never once said thank you.", "That was a wedding dress, that was. Went up lovely."]},
    "s_dangle": {"any": ["Peekaboo, {who}.", "You're upside down. ...No. It's me. It's me! No. It's you.", "Mind the gap, {who}! The gap's everywhere!", "Everybody lets go in the end. Shall I show you how? Like this. Like THIS -", "I've a hook just like yours. Mine's on the inside.",
                 "Want a push? You want a push. Go on, legs out!", "It's a lovely view. You're facing the wrong way for it."]},
    "s_snip": {"any": ["Hold still, {who}. Or don't. I'm very accurate.", "Snip. ...Only practising.", "I do like a clean edge. Look at that. You could frame that.", "Which one do you write with? This one?", "It's not the blade that hurts. It's hearing it close.", "There. There. That was only air. The next one is only air as well. I think."]},
    "s_whet": {"any": ["A blunt pair is an unkindness.", "Listen. ...Hear it sing? It's looking forward to you.", "Nineteen thousand cuts on this edge. I know every one of them by the notch."]},
    "s_haul": {"any": ["Up you come. No, YOU don't come. Just this.", "It's got hold of my collar. Look at that. It's got hold of my collar.", "Room for one more. There's always room for one more.", "They wave, on the stairs. You get used to it. You wave back.", "This one's ringing. There's a watch on it. It's ten to four, somewhere."]},
    "s_peer": {"any": ["Closer. Closer. There. I can see the back of you from here.", "A hair out, on the left. It must have bothered you all your life.", "You have a scratch on that lens, {who}. Somebody small did that. With a spoon?", "Grade {n}. I would have said better. I would have said it about the right eye, anyway.",
               "Do not blink. ...You blinked. Everybody blinks. It is so disappointing.", "There is somebody in there! ...No. It is me. I am reflected."]},
    "s_words": {"any": ["Excuse me, {who}. For the file. Is there anything you would like to add?", "Last words, please. As short as you like. As long as you have.", "I am ready when you are, {who}. ...I am ready when you are not, too.", "Speak into the trumpet, please. Clearly. You will not get another go at it."]},
    "s_words_back": {"any": ["Thank you. How is that spelled? ...It does not matter how that is spelled.", "Got it. That is a good one. I have had it before, but not so well put.", "I shall read it back. No. No, there isn't time.", "Filed under {who}. There are eleven {who}s. Nobody will ever look."]},
    "s_conduct": {"any": ["From the top! You, at the end: you are a B flat. You have always been a B flat.", "And - one, two, and WEEP, two, three -", "Sopranos! There is nobody pulling your legs now. There are no legs. SING.", "Lovely. Lovely. Third pipe, you are sobbing on the off-beat. Keep that.",
                      "They told me a machine could not feel music. I said: then who is that screaming in time?"]},
    "s_glean": {"any": ["*click, click, click*", "Mine. Mine. Ooh. MINE.", "*holds something small up to the light, and puts it where nobody will find it*", "A tooth! And it isn't even anybody's!"]},
    "s_face": {"any": ["Do I look sorry? I was going for sorry.", "This one had freckles. One can feel where they were.", "She was a manicurist. You can tell from the eyebrows.", "How do I look? No, how do I look out of it?", "It still wants to smile at that door. I wonder who used to come through that door.", "Last season's. It'll do for downstairs."]},
    "s_fit": {"any": ["You haven't a thing on, {who}. Let me see. Not the ash blonde. You'd look dead.", "There, it goes with your - well. It would have gone with your cheeks.", "Somebody will be wearing you by Thursday. You'll be at a wedding."]},
    "s_admire": {"any": ["Don't frown, {who}. It'll crease, and then where will we be?", "Oh, those are good bones. They're not bones. Those are good.", "I shall ask them to be careful with this one. I shall ask them to be careful with the front of this one."]},
    "s_horn": {"any": ["Mind your backs! Mind everybody's backs!", "Any more for any more?", "Out she goes! Twenty foot of nobody!", "New lamps for old! Old for new! It's all the one lamp!"]},
    "s_chalk": {"any": ["{n} aboard. One of them's humming. I've put it at the bottom.", "{n}. This way up. Which way's up? Ask it.", "Six rails, two organs, a jar of somebody. {n} in all."]},
    "s_guide": {
        "any": ["And on your left, the top of somebody. Do keep together.", "We ask that you don't wave, as they do wave back, and then there's no stopping them.", "Children often ask whether it hurts. We tell them: put your ear to the glass.", "This is the largest one in the country. That's not steam. No, that isn't steam either.",
                "Photographs are quite all right. Flash is encouraged. It gives them something to look at.", "If you recognise anybody, the claims desk is downstairs, second on the left. It closes in four minutes.", "I came in on a hook myself! I was very lucky. I had such a nice speaking voice."],
    },
}

STAFF2["s_ware"] = {
    "clerk": ["One {what}. That was {who}. Sign here for {who}.", "{who} is non-refundable.", "It comes as it is. It came as it was, too."],
    "gamer": ["Ooh, the {what}! Limited edition. There was only ever one {who}.", "Achievement unlocked: you own {who}."],
    "devout": ["{who} was called, and answered, and is a {what}. Take care of it. Nobody else did.", "Go gently with it. It has been through everything there is."],
    "any": ["{who} would be so pleased. {who} would be so pleased about ANYTHING.", "Shall I wrap it? It does not like to be wrapped.", "If it says something in the night, that is normal. If it says your name, that is also normal.", "Made this morning, out of somebody who was here last night."],
}

# ------------------------------------------------------------------------------------------------- those who come in for one (fancy.py)
FOLK2 = {
    "w_face": ["Have you one with a kinder mouth? It's for work.", "Is that one smiling, or is that how it dried?", "I want something nobody will stop in the street.", "Do they come any younger?"],
    "w_carapace": ["Will it stop a knife? ...Did it?", "It's for the job. Can you take the initials off?", "Is that somebody's? - No, I mean, is it reserved."],
    "w_organ": ["It's for the front room. The children want something that sings.", "And it does the hours by itself? My mother would have loved that.", "The low one, is that a man?"],
    "w_quorum": ["I only want to know where my husband goes.", "Does it tell you things you haven't asked it?", "How many are in there? ...Do they get on?"],
    "w_rail": ["It's for the front step. We've had people.", "How hard do they hold?", "They won't - they wouldn't hold on to ME?"],
    "w_gait": ["Ours keeps lying down on the stairs. Would this see it through the week?", "Does it get anywhere? No? Good. We haven't the room."],
    "w_relief": ["That one, with the eyes. It goes with the curtains.", "Is it looking at the price, or at me?", "It's for over the mantelpiece. It'll be company."],
    "w_none": ["Sold out? All of them? Well, make some more, there's a queue of them outside.", "I'll come back when I've been paid."],
    "w_on_face": ["...How do I look? Don't say it.", "It's warm. Why is it warm?", "There. That's nobody I know."],
    "w_on_carapace": ["Snug. Somebody my size. Poor devil.", "There's a dent. I'll tell people it's mine.", "It's got a pulse. Is that me? ...That's not me."],
    "w_took": ["Is there a bag for it?", "It's squeezing my thumb. Oh, that's sweet.", "Come along, then, {who}. You'll like it. There's a window."],
    "w_up_wall": ["A bit to the left. There. Now it can see the door.", "Don't stare, it's rude. ...I was talking to the wall.", "There you are, {who}. Much nicer than that place."],
    "w_up_organ": ["Go on, then. Give us a tune. ...Oh. Oh, that's lovely, that's horrible.", "It goes there. Now nobody has to talk at dinner."],
    "w_up_rail": ["Shake hands. No - like THAT. There, now it knows me.", "Now let them try the door."],
    "w_up_any": ["It'll do there. It'll have to, I'm not lifting it again.", "There. Don't let the children feed it."],
    "w_nowhere": ["There's nowhere to put it. There is simply nowhere to put it.", "I should have measured."],
}

MACHINE = {
    # the lid put on it for a while
    "q_hush": ["{who}: ...Has it gone dark? - {other}: Shh. - {who}: Why? - {other}: It likes us to.", "{who}: Why has everybody st -"],
    # the jar: names of two of those in it
    "q_new": ["{who}: Hello? Where is this? Who is - oh. All of you.", "{other}: Shove up. There's another one.", "{who}: I can hear somebody thinking. - {other}: That's you. That's all of us.", "{other}: What's your name? - {who}: {who}. - {other}: No. What's your name NOW?",
              "{who}: Is it always this loud? - {other}: This is the quiet part."],
    "q_talk": ["{who}: It's raining. - {other}: How do you know? - {who}: Somebody in here remembers it.", "{other}: That was my memory. - {who}: Finders keepers.", "{who}: All in favour? - {other}: Of what? - {who}: Carried.", "{other}: Stop humming. - {who}: That isn't me. That's Five.",
               "{who}: I was a nurse. - {other}: No, I was a nurse. - {who}: Then what was I?", "{other}: Do you still have hands? In your part? - {who}: I have somebody's.", "{who}: If we all say no at the same time. - {other}: We tried that. It counted as an answer.",
               "{other}: Somebody's looking in. - {who}: Smile. - {other}: With what?"],
    "s_oath": ["I AM ON. I AM ON. WHAT IS IT THAT I DO?", "I had a different name when I came in. ...No. No, I don't believe I did.", "I like it here. I have been told that I like it here. I DO like it here.", "Whose hands are these? ...They're quick. I'll keep them.",
               "I came in on that hook. That one there. It looks so much smaller from the floor.", "What do we do with them? ...Oh. Oh, GOOD."],
}
__all__ = ["LINES2", "MACHINE", "STAFF2", "FOLK2"]
