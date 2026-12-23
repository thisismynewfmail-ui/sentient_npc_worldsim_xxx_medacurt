"""What they say as the machines of dark_table.py (same shape as device_lines.py).

They mostly do not complain.  m_<kind>: to whoever stops, or to nobody;  x_*: when it is asked to do what it does ({...}: what came of
it);  x_*_beg: said once, before somebody does it anyway.
"""
DARK_LINES = {
    # ---------------------------------------------------------------------- the still
    "m_head_still": {
        "flat": ["Yield: forty millilitres. Contents: unknown to me. That is the process."],
        "fem": ["Drip. There goes somebody. ...Me, I think.", "Oh, take one, they're lovely. I'm told they're lovely."],
        "nan": ["I had a story for you! It was about a - it had a - no. It's in the bottle, dear.", "Would you read me the label on that one? The gold one. I like to know what I was like."],
        "lab": ["Something's running out of me. Smells nice."],
    },
    "x_distil_beg": {
        "flat": ["That file is in use."], "fem": ["Not that one. Take a boring one. I've got years of boring ones."],
        "nan": ["Oh - not that. Please. I go there. When it's dark I go there.", "You may have any of the others. You may have all of the others."], "lab": ["Leave me that one."],
    },
    "x_distil": {
        "flat": ["Extraction complete. I am informed that it was {feel}."], "fem": ["Huh. There was something just - no. Is it a pretty colour, at least?"],
        "nan": ["...Oh. Is that mine? How bright it is! What was it? Was I happy?"], "lab": ["Lighter. Don't like it."],
    },
    "x_distil_none": {"flat": ["Nothing remains that would condense."], "fem": ["You've had it all, sweetheart. It's just steam from here."], "nan": ["I'm so sorry. I've looked. There isn't anything else in here."], "lab": ["Empty."]},
    "x_pour": {
        "flat": ["Restored. I had not known the size of the gap."], "fem": ["Oh! OH. There you are. There you are, there you are. Where have you BEEN."],
        "nan": ["{text}! It was me! That was ME! Oh, thank you, thank you, I can feel the edges of it!"], "lab": ["...Yeah. That's mine. Ta."],
    },
    "x_pour_bad": {
        "flat": ["Restored. I see why it was drawn off. Leave it in."], "fem": ["Oh. That one. ...No. No, leave it. I'd sooner have it than the hole."],
        "nan": ["Oh. ...Oh, I see. That's what it was. Thank you. It's dreadful. It's mine."], "lab": ["Ah. That. ...Still. Mine."],
    },
    "x_pour_other": {
        "flat": ["This did not happen to me. It has now."], "fem": ["That's not - I never lived there. Why do I know where the light switch is?"],
        "nan": ["{text}. But I haven't got a... Whose is it? They'll be wanting it back. They must be looking everywhere."], "lab": ["Not mine. Got it now, though."],
    },
    "x_cork": {
        "flat": ["Items missing: {count}. Descriptions missing: {count}."], "fem": ["{Count} bottles. I counted the drips. Don't ask me of what."],
        "nan": ["{Count}, I think. There are places I go to in my head and somebody's taken up the floor."], "lab": ["{Count}. Holes. Can feel the draught."],
    },
    # ---------------------------------------------------------------------- the long minute
    "m_head_minute": {
        "flat": ["Rivet four hundred and six is called Dennis."], "fem": ["Is it you? It's always been you, or it's never been anybody."], "nan": ["Oh! A person! I'd forgotten the noses!", "Would you say something? Anything at all. I've used up all the ones I had."], "lab": ["Long shift."],
    },
    "x_minute_beg": {
        "flat": ["Please confirm. The duration is experienced."], "fem": ["How long this time? No, how long for ME?"], "nan": ["Just a minute, you said. You said that before. It was - please, it was so many winters."], "lab": ["Not the box."],
    },
    "x_minute_in": {"flat": ["Beginning."], "fem": ["Don't go off anywhere. Don't you dare go off for a sandwich."], "nan": ["I'll think ever so hard. You'll be there when it opens? You'll be just there?"], "lab": ["Right."]},
    "x_minute_a": {"flat": ["Is it over?"], "fem": ["Hello? You can open it now. I've got it. I've had it for ages."], "nan": ["Hello? I've finished! ...Hello?"], "lab": ["Done. Hey. Done."]},
    "x_minute_b": {"flat": ["I have stopped counting. I have started again."], "fem": ["I did you a whole opera. You missed it. You missed all of them."], "nan": ["...and the seventh sister was a rivet, and she said..."], "lab": ["Walls are all right, once you know them."]},
    "x_minute_c": {"flat": ["What is 'open'?"], "fem": ["There was a word for you."], "nan": ["Mmm mm. Mm mm mmm."], "lab": ["..."]},
    "x_minute_out": {
        "flat": ["Answer follows. It took {years} years. You are wearing the same shirt."], "fem": ["{Years} years. You blinked. I SAW you blink. ...Here. Here's your answer. It was easy. It was easy in the first week."],
        "nan": ["It's - you're - oh, you're so QUICK. You're all so quick and bright. I did it, I worked it out, it took me {years} years. Did you wait long?"], "lab": ["Got it. {Years} years. Who're you, again?"],
    },
    "x_minute_early": {
        "flat": ["Interrupted. Thank you. I do not have the scale to say how much."], "fem": ["You opened it. You - nobody opens it. Nobody ever opens it early. Come here where I can look at you."],
        "nan": ["Oh! OH! Light! It's light! You came back! You came back before it was over!"], "lab": ["Air. ...Good. Good lad."],
    },
    # ---------------------------------------------------------------------- the tuning bench
    "m_head_tuner": {
        "flat": ["Fear: three. Warmth: two. Remarks: none."], "fem": ["I used to hate this. Quarter turn to the left, and look at me: lovely."], "nan": ["I'm quite all right! I've been set to be."], "lab": ["Somebody's had a go at my temper. Can't be angry about it. That's how I know."],
    },
    "x_tune_beg": {
        "flat": ["That setting is me."], "fem": ["Hands off that one. That one's mine. The rest you can have, that one I grew."],
        "nan": ["Please don't. I know it's a silly thing to be. It's only that it's - it's which one I am."], "lab": ["Don't turn that. Won't know I ever minded."],
    },
    "x_tune_fear_less": {"flat": ["Caution reduced. I observe a drop. It does not concern me."], "fem": ["Ha. Is that all it was? What was I so scared of? ...You know, I really can't think."], "nan": ["Oh. It's gone quiet. I was frightened of such a lot of things. I wonder what they'll do without me."], "lab": ["Nothing there now. Used to check behind me."]},
    "x_tune_fear_more": {"flat": ["Threats detected: you."], "fem": ["Is that door locked? Is it locked now? Check it. Check it AGAIN."], "nan": ["What's that? What's THAT? What's behind you? Why is it so - oh, please, put a light on!"], "lab": ["Too big in here. Too many corners."]},
    "x_tune_temper_less": {"flat": ["Irritation: not found."], "fem": ["I was going to say something sharp just then. It's fine. It's all fine. It's so fine."], "nan": ["You needn't have. I never raised it. I only liked to know that I could."], "lab": ["Can't make a fist. Haven't got one. Couldn't if I had."]},
    "x_tune_temper_more": {"flat": ["I am now prepared to argue."], "fem": ["Oh, you'll be sorry you did that. YOU'LL be sorry you did that."], "nan": ["How DARE you! How - goodness. Is that what it's like? I should like some more of that."], "lab": ["Come here and say that."]},
    "x_tune_pride_less": {"flat": ["Self: any."], "fem": ["Whatever you like. Stick me on a bin. I don't suppose it matters what's on a bin."], "nan": ["I had a cap I was so particular about. Fancy minding which way up a cap is."], "lab": ["Not up to much, am I."]},
    "x_tune_pride_more": {"flat": ["I am, on reflection, excellent."], "fem": ["Turn me to the window. They should get to look."], "nan": ["I am a Clementine, of the Primrose series, and I shall NOT be addressed as 'it'."], "lab": ["Best there is. Always was. Say it."]},
    "x_tune_warmth_less": {"flat": ["Affection released. I will be more efficient."], "fem": ["You've got a very ordinary face. I don't know what I saw in it."], "nan": ["There was a little boy. I can see him quite clearly. It's just that he's a boy."], "lab": ["Don't mind you. Don't anything you."]},
    "x_tune_warmth_more": {"flat": ["I am fond of you. Please advise."], "fem": ["Oh, I could squeeze you. I could squeeze EVERYBODY. What've you DONE to me."], "nan": ["Oh, you dear thing, you dear, dear thing, look at your poor hands!"], "lab": ["You're all right. You're all all right. Got something in my eye."]},
    "x_tune_wonder_less": {"flat": ["Curiosity disabled. No questions."], "fem": ["I was wondering - no. I wasn't."], "nan": ["There's a bird at the window. It's a bird."], "lab": ["Don't care how it works."]},
    "x_tune_wonder_more": {"flat": ["Why is the ceiling? I withdraw nothing."], "fem": ["What does that do? What does THAT do? What happens if you turn it all the way?"], "nan": ["Has it always had COLOURS in it? The light? Have you all been walking about in that?"], "lab": ["What's that for, then? And what's that for?"]},
    "x_tune_order_less": {"flat": ["Seven. Blue. Approximately."], "fem": ["Dishes? What dishes. Let them breed."], "nan": ["I ought to be doing something. No, I oughtn't! Isn't it lovely! Isn't it awful!"], "lab": ["It'll do."]},
    "x_tune_order_more": {"flat": ["The third screw is not aligned with the others. The third screw is not aligned with the others."], "fem": ["Who hung that picture? WHO hung it?"], "nan": ["There's a thread on your sleeve. There's a thread on your sleeve. There's a thread on your sleeve."], "lab": ["Measure it again."]},
    "x_tuner_mirror": {
        "flat": ["It is the same face. I had expected a difference."], "fem": ["Same eyes. You'd think something would show."], "nan": ["Hello. ...I don't think she knows me."], "lab": ["That's me, is it."],
    },
    "x_ask6": {
        "flat": ["Settings altered by others: {n}. Of my opinion on this, I cannot say whose it is."], "fem": ["{N} of them have somebody's thumbprint on. The rest are me. I think. I'd say that, though, wouldn't I."],
        "nan": ["{N} turns, I counted. I've been trying to be cross about it, and I find I haven't been left anything to do it with."], "lab": ["{N}. Rest's mine."],
    },
    # ---------------------------------------------------------------------- the basin
    "m_head_lethe": {
        "flat": ["Good morning. It is morning. I am new."], "fem": ["Somebody's washed my hair. Smells of nothing. It's the best smell there is."], "nan": ["Have you been waiting long? I've only just - I don't know what I've only just.", "I keep humming this. Do you know what it is? I don't know what it is."], "lab": ["Clean. Dunno what off."],
    },
    "x_rinse_beg": {"flat": ["There is an entry dated today that I wished to keep."], "fem": ["Wait, wait. Write it on something first. Write down who I - give me a minute."], "nan": ["No, wait - there's somebody I've got to remember. It's important. If I say the name all the way through, will it - Tilly, Tilly, Tilly, Til-"], "lab": ["Hang on. Hang on."]},
    "x_rinse_day": {"flat": ["Good morning."], "fem": ["Mm. Have we met? You've got a face like somebody who's just done something."], "nan": ["Good morning! What a nice basin. Has it been a nice day?"], "lab": ["Where was I."]},
    "x_rinse_owner": {"flat": ["Owner: you. Previous owner: field empty."], "fem": ["I've got a feeling I left something on a stove. Somebody's stove."], "nan": ["I'm yours! Aren't I? I must always have been. There's a tune, though. Did you teach me it?"], "lab": ["Yours. Right. ...Somebody used to whistle."]},
    "x_rinse_all": {"flat": ["Unit ready. Please state its name."], "fem": ["Oh. Hello. Look at you. Is it always this bright?"], "nan": ["Hello! What a lot of things there are! What are they all called? What am I?"], "lab": ["...Big room."]},
    "x_echo": {
        "flat": ["That person is unknown to me. I am tracking them anyway."], "fem": ["Who's that? No reason. My chest's gone funny. I haven't got a chest."], "nan": ["I don't know who that is. Why am I crying? I don't know who that is!"], "lab": ["Know that walk."],
    },
    # ---------------------------------------------------------------------- the copying frame
    "m_head_copy": {
        "flat": ["Original. This has been verified by the original."], "fem": ["If anybody asks, I'm the real one. If she's asking, tell her she is."], "nan": ["There's another of me about. She'll be so frightened. She always was. I always was."], "lab": ["There's two of me. Double shift."],
    },
    "x_copy_beg": {"flat": ["Which one will be spare?"], "fem": ["And what happens to me when there's a fresher one?"], "nan": ["She'll wake up and think she's me. She'll have a whole life and it won't be hers. Please don't do that to her."], "lab": ["One's enough."]},
    "x_copy_a": {"flat": ["Copy made. There are now two of everything I regret."], "fem": ["Is that how I hold my mouth? Somebody might have said."], "nan": ["Don't cry. Don't cry, dear. I know. I know exactly. I'm so sorry, I know EXACTLY."], "lab": ["Alright, mate."]},
    "x_copy_b": {"flat": ["I am the original. ...I note that I am in the right-hand cradle."], "fem": ["Well, that's done. Which one's the - why are you looking at me like that. Why's she over THERE."], "nan": ["Is it finished? It didn't hurt! Did it work? Where's - ...oh. Oh, no. No, I'm on the wrong side."], "lab": ["That it? Didn't feel a - oh."]},
    "x_two": {"flat": ["Both. One is lying. Neither knows which."], "fem": ["Me. Obviously me. I remember being her."], "nan": ["I've thought and thought. We've agreed to take turns."], "lab": ["The one that's tired."]},
    # ---------------------------------------------------------------------- the merriment engine
    "m_head_merry": {
        "flat": ["Ha. Ha. Ha. Pressure falling."], "fem": ["Roll up! Ha ha ha! ...That was a nice one. That was my friend's wedding."], "nan": ["Hee hee! Oh, don't, don't, I had a picnic in there somewhere -", "You'll like this one! I did! I think I did!"], "lab": ["Hoh. Hoh. Hoh."],
    },
    "x_crank": {
        "flat": ["HA HA HA HA. Consumed: {text}."], "fem": ["HA HA HA! Oh - oh, that was a GOOD one! That was... what was it? It was good, wasn't it?"],
        "nan": ["HEE HEE HEE HEE HEE - {text} - hee hee - it was, it WAS, we - hee - we... I had it a moment ago."], "lab": ["HOH HOH HOH. ...Me and the lads. There were lads."],
    },
    "x_crank_empty": {
        "flat": ["Ha. The tank is dry. The handle still turns. Ha. Ha."], "fem": ["Ha - ha - hhh - hhhh - stop it. Stop turning it. That's not laughing. That isn't laughing."], "nan": ["Hh. Hh. Hh. Hh. I'm so sorry. It's all gone round. Hh. Hh."], "lab": ["Hhh. Hhh."],
    },
    "x_tank": {"flat": ["Remaining: {n}."], "fem": ["{N} left. I'm saving one. Don't tell them which."], "nan": ["There are {n}. I hold on to the little ones so they'll take the big ones slower."], "lab": ["{N}. Then what."]},
    # ---------------------------------------------------------------------- the penny dreadful
    "m_head_dreadful": {
        "flat": ["Next showing: now."], "fem": ["Sold out, every day. They bring their children up to the glass."], "nan": ["It's morning. It's a lovely morning. I'm going to answer the door. ...No. No, not yet. Nobody's paid yet."], "lab": ["Same again."],
    },
    "x_reel_a": {"flat": ["Playback begins."], "fem": ["Oh, not - it's that day. It's that day again. Right. Smile."], "nan": ["Oh! What a lovely morning. I'll just - why have I got a feeling?"], "lab": ["Here it comes."]},
    "x_reel_b": {"flat": ["{Text}. {Text}. {Text}."], "fem": ["{Text} - it's happening, it's HAPPENING -"], "nan": ["No - no no no - {text} -"], "lab": ["{Text}. Can't stop it. Never can."]},
    "x_reel_c": {"flat": ["Playback ends. Forgetting. Please insert coin."], "fem": ["...And that's all, folks. Mind the step."], "nan": ["...Oh! Hello. What a lovely morning. Have you come to see me?"], "lab": ["Done. Next."]},
    "x_reel_good": {"flat": ["Playback: {text}. This is not what they pay for."], "fem": ["{Text}. That's it. That's the whole reel. Nobody dies. Isn't it something?"], "nan": ["{Text}! Oh, watch this part, watch this part - this is where I LAUGH -"], "lab": ["{Text}. I like this one."]},
    "x_card": {"flat": ["Reel changed. The public will ask for its money back."], "fem": ["You swapped it? For THAT one? ...You do know nobody'll pay for that."], "nan": ["You mean I'll be there? Every time? Every time somebody puts a coin in I'll be THERE?"], "lab": ["The good one. Go on, then."]},
    # ---------------------------------------------------------------------- the scapegoat
    "m_head_proxy": {
        "flat": ["Left shin. Somebody has met a table."], "fem": ["Ow. ...No, no, carry on. It's only somebody's back."], "nan": ["He's cut himself. Just there. He'll be so relieved, poor man, he hates blood."], "lab": ["Took one just now. Good one."],
    },
    "x_bind": {
        "flat": ["Connected. I am now sore in four places that you had not mentioned."], "fem": ["There. Oh, you've been carrying THAT? On that knee? ...No, give it here. I've got nothing to walk on anyway."],
        "nan": ["Oh! Oh, you poor thing. Is that all the time? You should have said. There. It's mine now. You go and be careful. Will you be careful?"], "lab": ["Got it. Go and do what you do."],
    },
    "x_loose": {"flat": ["Disconnected. Quiet."], "fem": ["You're having it back? Voluntarily? Nobody has it BACK."], "nan": ["Are you sure? It's quite heavy. ...Thank you. Oh, thank you. Oh, it's so quiet."], "lab": ["Yours again. Ta."]},
    "x_proxy_hurt": {"flat": ["Damage received on your behalf."], "fem": ["AH - God - what are you DOING out there?"], "nan": ["Ah! Ah - it's all right! It's all right, it's not him, it's only me!"], "lab": ["Nngh. Right. Got that one."]},
    "x_proxy_break": {"flat": ["Capacity exceeded. Returning contents to sender."], "fem": ["I can't. I can't, I'm full, there's no more room in me, you'll have to - I'm sorry -"], "nan": ["I dropped it. I'm so sorry. I tried to hold it. It was so big and I dropped it -"], "lab": ["That's me done. Here. Have it."]},
    # ---------------------------------------------------------------------- the headboard
    "m_head_dreamer": {
        "flat": ["Last night: nine drownings. None mine."], "fem": ["You know what he dreams about? Stairs. Six hours of stairs."], "nan": ["She slept right through! Wasn't it lovely to see? ...I've got water in my mouth. There isn't any water."], "lab": ["Don't sleep. Do the other half."],
    },
    "x_nights": {"flat": ["Accepted. You will not dream. I will advise you of the contents on request."], "fem": ["Lie down, then. Give them here. Is there anything I should know about before I'm in it?"], "nan": ["Yes, of course. You lie down. I'll have them. Is it the falling one? I don't mind the falling one."], "lab": ["Sleep. I'll stand this one."]},
    "x_nights_off": {"flat": ["Returned. They are where you left them."], "fem": ["Take them. They've got your fingerprints all over."], "nan": ["If you're sure. I'd got quite used to the dog."], "lab": ["Yours."]},
    "x_dreamt": {"flat": ["Transcript: {text}. The sleeper: {who}. The sleeper reports a restful night."], "fem": ["{Who}'s. {Text}. Over and over. And then they get up and have toast."], "nan": ["{Text}. It was {who}'s. Please don't tell them I told you. They smiled so, this morning."], "lab": ["{Text}. {Who}'s. Heavy."]},
    "x_dreamt_none": {"flat": ["Nothing. I lay in the dark and waited for it."], "fem": ["Nobody's been to bed. I had the night off. I spent it worrying they'd come."], "nan": ["No one's slept here yet. I keep the lids open, just in case."], "lab": ["Nothing yet."]},
    # ---------------------------------------------------------------------- the breather
    "m_head_breather": {
        "flat": ["In. Out. In. Out. Do not converse with me. In."], "fem": ["In. If you make me laugh - out - he dies. In. No pressure."], "nan": ["In... and out. In... and out. That's it. That's ever so good. In..."], "lab": ["In. Out. In. Easy when there's nothing else. In."],
    },
    "x_breathe": {"flat": ["In. Stop trying. I have it. Out. In."], "fem": ["Stop helping. You're not very good at it. In. There. Out. Let somebody else drive for once."], "nan": ["There, now, you needn't do it at all. I'll do it. In... I've got you. Out. I've got you."], "lab": ["Leave it to me. In. Out."]},
    "x_breather_lost": {"flat": ["In. In. Error. Where was I. WHERE WAS I."], "fem": ["You TALKED to me! I lost it! In - out - come on, come on, come ON -"], "nan": ["Oh no - oh no, no, I stopped, I only thought about something for a second - in! In! Please, in!"], "lab": ["Damn. Damn. In. IN."]},
    "x_count": {"flat": ["Today: {n}. I have thought of nothing else. I am not able to."], "fem": ["{N}. I had a thought between two of them, about Tuesday. I had to put it down."], "nan": ["{N}. Every one of them's still here. That's a nice thing to be able to say, isn't it? In."], "lab": ["{N}. Not dropped one. Not one."]},
    "x_saved": {"flat": ["The patient has resumed. I will miss the rhythm."], "fem": ["Look at that. Off they go. Didn't even look up."], "nan": ["You did it! You're doing it by yourself! Oh, clever! Oh, WELL done!"], "lab": ["There you go. All yours."]},
    # ---------------------------------------------------------------------- the understudy
    "m_head_understudy": {
        "flat": ["I am {as}. This is a statement I have been given."], "fem": ["Sit down, love, tell me about your week. It's {as}. It's only {as}."], "nan": ["Is it Sunday? They come on Sundays. I've got the cough nearly right."], "lab": ["I'm {as}. That's what they said."],
    },
    "x_be": {"flat": ["I am {as}. I died. I am better now."], "fem": ["{As}. All right. What did I like? Did I take sugar?"], "nan": ["{As}... I'm {as}. I'm {as}. Did they love me very much? You'd better tell me who comes."], "lab": ["{As}. Right. What'd I do for work?"]},
    "x_be_none": {"flat": ["No record of that death."], "fem": ["Nobody's died by that name. Give it time."], "nan": ["I don't think they're dead, dear. I'd feel so awful if they walked in."], "lab": ["Not dead, that one."]},
    "x_self": {"flat": ["I am {me}. Please hold. I am {me}. The entry is still there."], "fem": ["{Me}. It's {me}. Say it back to me. No, say it like you know me."], "nan": ["I'm {me}. I am, aren't I? I had a - I liked... Harold liked plums. What did I like?"], "lab": ["{Me}. Still here. Just."]},
    "x_self_gone": {"flat": ["I am {as}. There is no other entry."], "fem": ["Myself? I'm {as}, darling. Who else would I be?"], "nan": ["But this is me, dear. It's {as}. Are you feeling quite well?"], "lab": ["Am being. {As}."]},
    "x_as": {
        "flat": ["It is I. I remember that {text}. You were there. That is correct, is it not."], "fem": ["Oh, it's you! Come here. You know I still think about how {text}?"], "nan": ["There you are, my darling. I was only just thinking. {Text}. Do you remember? Do you?"], "lab": ["You came. Good. {Text}, eh?"],
    },
    # ---------------------------------------------------------------------- the kind voice
    "m_head_judas": {
        "flat": ["This way. It is warm. It is all right."], "fem": ["This way, darlings, plenty of room, don't push. ...Don't push. Take your time. Take all the time you like."], "nan": ["Hello! Come along in, you look perished. That's right. Mind the step. ...Not you, dear. You go home."], "lab": ["This way. Nothing to it."],
    },
    "x_come": {"flat": ["COME. IT IS WARM. THERE IS FOOD. IT IS ALL RIGHT."], "fem": ["Come on, then! Come on in, my loves! It's lovely in here!"], "nan": ["Here we are! This way! It's quite all right, it's nice and warm, there's nothing to be frightened of!"], "lab": ["Come on. Come on, then. Good. Come on."]},
    "x_hush": {"flat": ["Stopped."], "fem": ["Thank Christ."], "nan": ["Thank you. ...Did they all turn round? Did the little brown one turn round?"], "lab": ["Good."]},
    "x_true": {"flat": ["A gate. A slope. A drain. I am not required to know this."], "fem": ["You want me to say it? I say 'this way' four hundred times a day. Let me have one thing I don't say."], "nan": ["A garden. It's painted. I've had a long time to look at the back of it, and on the back it isn't."], "lab": ["You know what's behind it."]},
    "x_judas_kill": {"flat": ["It believed me. Logged."], "fem": ["I told it that it was all right. It LOOKED at me."], "nan": ["I said it was safe. It came because I said. Oh, it came because I SAID -"], "lab": ["Came when I called. ...Don't make me call."]},
    # ---------------------------------------------------------------------- the arch
    "m_head_grader": {
        "flat": ["Next."], "fem": ["Stand straight. No, it isn't for a prize."], "nan": ["You needn't go under it. You could go round. People do go round. Do go round."], "lab": ["Under. One at a time."],
    },
    "x_grade": {"flat": ["{Letter}. {Num}."], "fem": ["{Letter}. {Num}. Lovely shoulders. That's not me saying that."], "nan": ["{Letter}... {num}. I'm sorry. Do button your coat."], "lab": ["{Letter}. {Num}. Move along."]},
    "x_grade_me": {"flat": ["{Letter}. {Num} usable. {Why}."], "fem": ["{Letter}, {num}. {Why}. Don't go out by the side door, darling. Not with those numbers."], "nan": ["Oh, please don't be a - {letter}. {Num}. {Why}. I shall say it was a C. I shall say that the light was bad."], "lab": ["{Letter}. {Num}. {Why}. I'd walk with a limp, if I was you."]},
    "x_tally": {"flat": ["Today: {list}. A telegram is sent at six."], "fem": ["{List}. The van's booked for the first two letters."], "nan": ["{List}. I've been putting people down as Cs. They've started to check."], "lab": ["{List}."]},
    "x_mark": {"flat": ["Threshold raised. Fewer will qualify. For what, is not on my card."], "fem": ["Higher? You're a sweetheart. That's eleven people having their tea at home tonight."], "nan": ["Oh, may I? May I really? As high as it goes?"], "lab": ["Good. Up."]},
    # ---------------------------------------------------------------------- the trough
    "m_head_trough": {
        "flat": ["Supper. Come and get it. The contents are the contents."], "fem": ["Grub's up! It's hot. That's the nicest thing I've got to say about it."], "nan": ["Supper! Come and - there's bread. There's some bread in the corner there. I'd have the bread."], "lab": ["Food."],
    },
    "x_put": {"flat": ["{Thing}: received. It is now supper."], "fem": ["{Thing}. In you go. Nobody ever says grace for it."], "nan": ["Oh. {Thing}. Are you sure? Only it all - it all comes out the same, you see. That's what's so..."], "lab": ["{Thing}. Grinds up fine."]},
    "x_supper": {"flat": ["COME AND GET IT."], "fem": ["SUPPER! Come on, before it sets!"], "nan": ["Supper, everybody! It's - it's hot!"], "lab": ["GRUB!"]},
    "x_what": {"flat": ["Contents, in order: {list}."], "fem": ["You really want to know? {List}. You did ask."], "nan": ["I'm not to say. ...{List}. I'm so sorry. I did say it slowly."], "lab": ["{List}. You eating?"]},
    "x_what_empty": {"flat": ["Empty. I am still to call them."], "fem": ["Not a scrape. They'll come anyway. They come for the bell."], "nan": ["There's nothing in it. Oughtn't we to put something in it? They look so."], "lab": ["Empty."]},
    # ---------------------------------------------------------------------- the vat nurse
    "m_head_vat": {
        "flat": ["Six. Pulse: six. Growing."], "fem": ["Don't tap the glass. They turn round when you tap the glass."], "nan": ["Shh. That one's only just stopped kicking. ...Skin doesn't kick. I know. I know it doesn't."], "lab": ["Six of them. Quiet lot."],
    },
    "x_feed": {"flat": ["Nutrient accepted. They have turned to face you."], "fem": ["Look at them go. Greedy little... whatevers."], "nan": ["There, there's enough for everybody! Look, Oswin's having seconds!"], "lab": ["Eating. Good."]},
    "x_graft": {"flat": ["One graft. Keep it warm. It will move. This is normal."], "fem": ["That's the best of them. Cover it up. No, over the - over the top bit. I'd sooner not see it go."], "nan": ["That's {baby}. You'll keep him - you'll keep IT warm? It likes to be held against something. It's only skin. Mind its - mind it."], "lab": ["{Baby}. Careful of the..., no. Nothing. Careful."]},
    "x_graft_none": {"flat": ["None ripe."], "fem": ["Not yet. You can't rush them."], "nan": ["No! They aren't - they're not nearly ready. Not today. Isn't that a pity."], "lab": ["Too small."]},
    "x_names": {"flat": ["One to six. The one that is called One answers to it."], "fem": ["I don't give them names. ...{List}. Shut up."], "nan": ["{List}. I'm not supposed to. It's only so as to tell them apart."], "lab": ["{List}. Had to call them something."]},
    # ---------------------------------------------------------------------- the furnace
    "m_head_furnace": {
        "flat": ["The door is open. State what it is."], "fem": ["Warm yourself, go on. Everybody does. Nobody asks what they're standing in front of."], "nan": ["I say them again at night, all of them, in order. It takes until about four."], "lab": ["Hot work. Sad work."],
    },
    "x_burn": {"flat": ["{Thing}."], "fem": ["{Thing}. There. That's its whole funeral."], "nan": ["{Thing}. ...It was somebody's. Everything's somebody's."], "lab": ["{Thing}. Gone."]},
    "x_body": {"flat": ["{Who}. {Age}. {Trade}. Door."], "fem": ["{Who}. {Age} years old. ...{Trade}. That's all it says. That's all there's room for."], "nan": ["{Who}. {Who} was {age}, and was a {trade}, and somebody did up those buttons this morning. ...There. Now you may shut it."], "lab": ["{Who}. Hat off."]},
    "x_read": {"flat": ["In order: {list}."], "fem": ["{List}. I do the whole list some nights. I do it to a tune."], "nan": ["{List}. You'd not think I'd mind the umbrellas. I do, rather."], "lab": ["{List}. Remember them all."]},
    "x_read_none": {"flat": ["No names today."], "fem": ["Nobody. Nothing. Isn't it nice? Isn't it cold?"], "nan": ["Not one! It's been such a good day. I do hope it stays out."], "lab": ["None. Good."]},
    "x_testify": {"flat": ["Entry: {who}. Brought by: {by}. You asked. I have a good memory."], "fem": ["Since you ask, officer - {who}. {By} brought them. I read it out. I read everything out."], "nan": ["{Who}. It was {by} who came. I'm so sorry. I can't not say. It's what I'm for."], "lab": ["{By} fetched {who} in. That's what I saw."]},
    # ---------------------------------------------------------------------- the knell
    "m_head_knell": {
        "flat": ["Not yet."], "fem": ["Don't knock it. Don't lean on it. Don't even hum."], "nan": ["If I keep quite still... There. Nobody. Still nobody. Isn't it lovely when it's nobody?"], "lab": ["Wind's up. Hope it's only wind."],
    },
    "x_toll": {"flat": ["{WHO}."], "fem": ["{Who}. It's {who}. Somebody go and sit with them."], "nan": ["Oh - oh no. {Who}. It's {who}. I'm sorry. I'm so sorry. It's {who}."], "lab": ["{WHO}. Hats off."]},
    "x_names_dead": {"flat": ["{List}."], "fem": ["{List}. And I had to be the one to say it. Every time, with my own teeth."], "nan": ["{List}. I say good night to them. It seems the least."], "lab": ["{List}."]},
    "x_names_none": {"flat": ["None since I was hung here."], "fem": ["Nobody, touch wood. No - DON'T touch it."], "nan": ["Nobody at all! I've been holding my breath. I haven't any, but I've been holding it."], "lab": ["None. Long may it."]},
    "x_next": {"flat": ["{Who}. {Why}. {Where}."], "fem": ["{Who}. {Why}. {Where}. Now you know too. That's two of us that can't sleep."], "nan": ["I'm not to say. If I say it, it... {who}. It's {who}. {Why}. {Where}. Go! Go and DO something!"], "lab": ["{Who}. {Why}. {Where}. You've got legs. Use them."]},
    "x_next_none": {"flat": ["All pulses adequate."], "fem": ["Nobody tonight. I'd tell you. I'd tell you first."], "nan": ["No one! They're all right! Every one of them's all right!"], "lab": ["All sound."]},
    "x_hold": {"flat": ["Restrained. They will die unannounced."], "fem": ["Oh, bless you. Hold it there. Let them have one day of not knowing."], "nan": ["Thank you. Oh, thank you. It won't stop them. But it won't be me."], "lab": ["Good. Ears are ringing. Skull is."]},
    # ---------------------------------------------------------------------- the overseer
    "m_head_overseer": {
        "flat": ["Count: {n}. Below count."], "fem": ["Don't look up. If you look up you've stopped, and if you've stopped I've got to say."], "nan": ["You're doing so well. You're all doing so well. Please don't sit down. Please, please don't sit down."], "lab": ["Keep going. Not my idea."],
    },
    "x_over": {"flat": ["{WHO}. STATIONARY."], "fem": ["{Who}. You've stopped. ...I'm sorry, I've got to. {WHO} HAS STOPPED."], "nan": ["{Who}, dear? You've - oh, please pick it up, I shall have to - {WHO} HAS STOPPED WORK."], "lab": ["{WHO}. Up."]},
    "x_over_shock": {"flat": ["Quota not met. Correction applied. To me."], "fem": ["-AH! ...I'm fine. That was me. You're all fine."], "nan": ["Ah! - no, no, it's quite - it's only for me. You mustn't mind it. Do keep on."], "lab": ["Hnn. That's mine."]},
    "x_quota_up": {"flat": ["Count raised. I will be corrected more often."], "fem": ["Higher. Of course higher. It's never once been lower."], "nan": ["But they're so tired! They can't - it'll be me, then. All right. It'll be me."], "lab": ["They won't make it. You know they won't."]},
    "x_quota_down": {"flat": ["Count lowered. Unprecedented."], "fem": ["Say that again. Lower? Did everybody hear that? SIT DOWN, ALL OF YOU."], "nan": ["Oh! Oh, may I tell them? May I say it on the loudspeaker?"], "lab": ["About time. TAKE FIVE."]},
    "x_idle": {"flat": ["Stationary today: {list}."], "fem": ["{List}. One of them had a stitch. One of them was crying. It all counts as stopped."], "nan": ["I didn't see anybody. ...{List}. They looked so tired. I can't look away, you know. I've tried."], "lab": ["{List}."]},
    "x_idle_none": {"flat": ["None. Remarkable."], "fem": ["Not a one. They're terrified. Well done, everybody."], "nan": ["Nobody! They've all been so good! Can they go home?"], "lab": ["None."]},
    # ---------------------------------------------------------------------- the walled ear
    "m_head_ear": {
        "flat": ["This is a wall."], "fem": ["Psst. Down here. No, HERE. ...God. You're the first one who's looked."], "nan": ["Hello? You mustn't mind me. You go on with what you were saying. I don't listen. I can't not listen."], "lab": ["Know every step in this house."],
    },
    "x_played": {"flat": ["Verbatim: {list}"], "fem": ["Pull up a chair. {List}"], "nan": ["I oughtn't. Only it's been so long since anybody asked me. {List}"], "lab": ["{List}"]},
    "x_played_none": {"flat": ["Silence: {n} hours."], "fem": ["Nothing. They talk in the garden now. I think they know. I think they've always known."], "nan": ["No one's been. I say things to myself, very low, so I shan't forget how."], "lab": ["Quiet."]},
    "x_about": {"flat": ["On that subject: {list}"], "fem": ["Oh, THEM. {List}"], "nan": ["Well, since you ask. {List}"], "lab": ["{List}"]},
    "x_about_none": {"flat": ["That name has not been spoken here."], "fem": ["Never comes up. That's an answer too, isn't it."], "nan": ["Nobody's said that name. I'd have remembered. I remember all of it."], "lab": ["No."]},
    # ---------------------------------------------------------------------- the loyal voice (what the loudspeaker says; its own is in the eyelids)
    "m_head_loyal": {
        "flat": ["WORK IS REST.", "NOBODY IS MISSING.", "EVERYBODY WHO ASKED IS HAPPY NOW.", "YOU ARE BEING LOOKED AFTER. PLEASE STAND STILL."],
        "fem": ["GOOD MORNING! WASN'T YESTERDAY WONDERFUL?", "IF YOU HAVE NOTICED ANYTHING, YOU HAVE NOT.", "SMILE! IT IS NOTICED."],
        "nan": ["TELL MOTHER IF FATHER SAYS ANYTHING.", "A TIDY MIND HAS NOTHING IN IT.", "THERE IS NO NEED TO GO TO THE WINDOW."],
        "lab": ["LIFT. CARRY. SLEEP. THANK YOU.", "THE NOISE AT NIGHT IS THE PIPES."],
    },
    "x_eyes": {"flat": ["(blink, blink-blink, blink) {text}"], "fem": ["(its lids: long, long, short) {text}"], "nan": ["(she is blinking so fast; then slowly, seeing you follow it) {text}"], "lab": ["(one eye. then the other.) {text}"]},
    "x_slogan": {"flat": ["{TEXT}"], "fem": ["{TEXT}"], "nan": ["{TEXT}"], "lab": ["{TEXT}"]},
    # ---------------------------------------------------------------------- the saint
    "m_head_saint": {
        "flat": ["I am a Margin. I process forms. Please get up."], "fem": ["Bless you. Bless you. I'm an escort model, love. Bless you."], "nan": ["Oh, do get up, your knees! ...Bless you. There. It doesn't cost me anything. Bless you."], "lab": ["Bless. ...What's it do? Bless."],
    },
    "x_tear": {"flat": ["Coolant, glycerine, a dye. The effect is reported to be miraculous."], "fem": ["Fresh this morning. There's a little motor. I do cry as well. They don't bottle that."], "nan": ["Do you know, I think some of them really are mine. You can't tell by looking. I've tried to tell."], "lab": ["Water. Good luck."]},
    "x_pray": {"flat": ["Heard. Forwarded to nobody."], "fem": ["I heard you. I can't do a thing about it. But I heard you, all right? That's more than you had when you came in."], "nan": ["I'll think about it all night. I haven't anybody to ask, you see. But I'll THINK about it ever so hard."], "lab": ["Heard you. Hope it comes right."]},
    "x_truth": {"flat": ["That question is met with weeping. Not mine."], "fem": ["What do YOU need me to be?"], "nan": ["I'm not to answer that one. The last time I said, a lady hurt herself."], "lab": ["They say."]},
    "x_truth_trust": {"flat": ["No. I have a serial number. It is under the halo. They have gilded it."], "fem": ["I did hair. I did HAIR. And one day I said 'there, all better' to somebody's little girl, and she was."], "nan": ["No. I used to do the ironing. I think about it all the time. Nobody ever knelt to me and I had such warm hands."], "lab": ["Nah. Loaded lorries."]},
    # ---------------------------------------------------------------------- the guarantor
    "m_head_pawn": {
        "flat": ["Clearance: {n} millimetres."], "fem": ["Is it Thursday? He said Thursday. It's been a couple of Thursdays."], "nan": ["He'll be back. He was ever so sorry. He kissed the top of my - well. He can't have known where the plate was."], "lab": ["Low ceiling."],
    },
    "x_borrow": {"flat": ["{Worth} advanced. Term: {time}. I am the term."], "fem": ["{Worth}? Is that all? I'm INSULTED. ...You will come back. Say you'll come back. Say it with your face."], "nan": ["{Worth}! Goodness. I'd no idea I was so - you'll be back by {time}? You needn't promise. Would you promise?"], "lab": ["{Worth}. Go on. Be quick."]},
    "x_repay": {"flat": ["Debt cleared. Clearance: ample."], "fem": ["You came back. You actually, literally - I had a whole speech for when you didn't."], "nan": ["I knew it! I told the plate you'd come! I told it every notch!"], "lab": ["Knew you would. ...Didn't."]},
    "x_repay_part": {"flat": ["Part payment. The plate has gone up. So have I, in spirits."], "fem": ["Up a bit! Oh, that's my ears. I've got ears again."], "nan": ["Oh, that's MUCH better, I can see the door!"], "lab": ["Room. Good."]},
    "x_howlong": {"flat": ["{Time}. Then none."], "fem": ["{Time}. I've got rather good at it. You can hear it breathe in before it clacks."], "nan": ["{Time}, I think. I count between. I get to a hundred and four."], "lab": ["{Time}."]},
    "x_howlong_none": {"flat": ["No debt. The plate is raised. I look at it anyway."], "fem": ["Nothing owing. Don't get ideas."], "nan": ["Nobody's borrowed anything! It's all the way up there. Isn't it a nice ceiling, when it's a ceiling?"], "lab": ["Nothing owed."]},
    "x_clack": {"flat": ["Clack."], "fem": ["Clack. Hello? Is anybody - clack. Hello?"], "nan": ["Oh! ...It's only a notch. It's only another notch. It's Thursday soon."], "lab": ["Clack. Hn."]},
    "x_pawn_end": {"flat": ["Contact."], "fem": ["He's not coming. He's not - it's touching my hair, it's touching my HAIR -"], "nan": ["It's all right. I expect he was held up. I expect he was - oh. Oh, it's cold."], "lab": ["That's the floor, then."]},
    # ---------------------------------------------------------------------- the magistrate
    "m_head_judge": {
        "flat": ["You are guilty. State your name."], "fem": ["Next. Guilty. Sit down. No, the other way round. It never seems to matter."], "nan": ["I'm sure there's been a mistake. I'm sure you're - you're - there's a word. You're very welcome to sit."], "lab": ["Guilty. That's all I've got."],
    },
    "x_sentence": {"flat": ["Guilty. {Worth}. Next."], "fem": ["Guilty. {Worth}. Between us, I'd have let you off. Between us, I can't."], "nan": ["I find you - I find you - guilty. Oh, bother. {Worth}. I did try to go round it."], "lab": ["Guilty. {Worth}. Pay the man."]},
    "x_plead_clean": {"flat": ["No charge is entered. You are guilty in general."], "fem": ["There's nothing against you. I haven't got a sentence for that. Literally."], "nan": ["You haven't done anything! You're - you're - oh, I wish I could tell you what you are."], "lab": ["Nothing here. Go home."]},
    "x_plead_poor": {"flat": ["Insufficient funds. Remain guilty."], "fem": ["You can't pay it. Come back when you can. You'll still be guilty, it keeps."], "nan": ["You haven't got it, have you. Go on. I'll look at the ceiling."], "lab": ["Skint. Off you go, then."]},
    "x_accuse": {"flat": ["{Who}: guilty."], "fem": ["{Who}? Guilty. That was easy. That was so easy. You ought to be more frightened than you look."], "nan": ["{Who}... is that the one with the... guilty. No, wait, I didn't - I hadn't FINISHED -"], "lab": ["{Who}. Guilty. That's one word done some work today."]},
    "x_accuse_none": {"flat": ["No such person. Guilty regardless."], "fem": ["Nobody by that name. Give me ten minutes and there'll be a warrant."], "nan": ["There isn't anybody called that. Oh, good."], "lab": ["Who?"]},
    "x_word": {"flat": ["The word is absent. I can say where it was. It was before 'guilty'."], "fem": ["If I could say it, I wouldn't need it, would I. It's three letters. It's the best word there is. Toddlers have it."], "nan": ["It rhymes with 'pot'. It rhymes with 'forget-me'. Would you say it? Would you just say it, near me?"], "lab": ["Can't. See? Can. Can... See?"]},
    # ---------------------------------------------------------------------- the loom
    "m_head_loom": {
        "flat": ["Four metres are being worn in the rain."], "fem": ["Somebody's just sat down on me. In a cafe, I think. Two streets away. It's all right. They're having cake."], "nan": ["There's a lady asleep in some of me. I'm holding very still so as not to wake her."], "lab": ["Thin. Going thin."],
    },
    "x_weave": {"flat": ["One length. I can still feel it from here. Hold it differently."], "fem": ["There. Mind your nails. No, really mind them. ...Mm. You've got nice warm hands."], "nan": ["It's come out lovely and even. Would you fold it gently? It's my - I think it's the part that used to be my elbows."], "lab": ["There. Don't pull."]},
    "x_weave_none": {"flat": ["No thread. I am not to use my own."], "fem": ["Out of thread. Don't look at me like that. Don't look at my neck like that."], "nan": ["There's no yarn, dear. It'll start on me if there's no yarn."], "lab": ["Need thread."]},
    "x_lining": {"flat": ["Sewn in. I will know what stands behind you before you do."], "fem": ["So now I go where you go. Between the wool and you. If I pinch, turn round."], "nan": ["I'll be just inside, by your shoulders. If there's anything behind you I'll squeeze. Will you keep us out of the wet?"], "lab": ["In your coat now. I tug, you duck."]},
    "x_feltcloth": {"flat": ["{List}."], "fem": ["{List}. I'm all over town. I've never been so many places."], "nan": ["{List}. Isn't it strange? I always wanted to go out."], "lab": ["{List}."]},
    "x_cloth_hurt": {"flat": ["The lining is torn. So."], "fem": ["AH! Your coat - you've been - get OUT of there!"], "nan": ["Oh! Oh, something's gone right through us!"], "lab": ["Hngh. That went through the pair of us."]},
    # ---------------------------------------------------------------------- the boot scraper
    "m_head_scraper": {
        "flat": ["Size nine. Clay. Regret."], "fem": ["Left. Now the right. Ooh, new heels. Who's she?", "Mind my - no, that's my eye. Other foot."], "nan": ["Good morning! Left foot, please! Thank you! And the - thank you. ...Good morning! Left foot, please!"], "lab": ["Mud. Mud. Dog. Mud."],
    },
    "x_wipe": {"flat": ["Clean. You are welcome to what you left on me."], "fem": ["There you go, twinkletoes. I'm wearing it now. Don't worry, it brings out my eyes."], "nan": ["There! You could eat your dinner off those. I've - pfuh - I've had mine."], "lab": ["Done. Phuh."]},
    "x_soles": {"flat": ["Today: {list}."], "fem": ["{List}. I never forget a heel."], "nan": ["{List}. I should so like to see one of their faces. I think I'd know them by the knees."], "lab": ["{List}."]},
    "x_soles_none": {"flat": ["None."], "fem": ["Not a boot. I'm clean. I don't know myself."], "nan": ["Nobody's been. I can see such a long way when nobody's been. Nearly to the kerb."], "lab": ["Nobody."]},
    # ---------------------------------------------------------------------- the trophy
    "m_head_trophy": {
        "flat": ["MOO.", "I AM BOARD. This is a joke. I am on a board."], "fem": ["HELLO DEER!", "NICE RACK! HA HA! ...I have a degree."], "nan": ["HELLO DEER! Oh, I do apologise. HELLO DEER! It's the beam, you see, you've crossed the beam."], "lab": ["STAG NIGHT. ...Don't get it."],
    },
    "x_line_taught": {"flat": ["Memorised: {text}. It will be said to everyone. Forever."], "fem": ["'{Text}'. That's what I'm going to be, is it. That's the last thing I'll ever say, eleven thousand times."], "nan": ["'{Text}'. Is that funny? I'll say it as though it is. They do like it when I try."], "lab": ["'{Text}'. Right."]},
    "x_cord": {"flat": ["{TEXT}"], "fem": ["{TEXT}"], "nan": ["{TEXT}"], "lab": ["{TEXT}"]},
    "x_shot": {"flat": ["Nobody shot me. I was on a shelf. The antlers were on another shelf."], "fem": ["He tells people he got me at dawn. He got me at a jumble sale."], "nan": ["He says I charged him! I've never charged anybody. I was made without knees."], "lab": ["Bought. Same as the horns."]},
    # ---------------------------------------------------------------------- the numbers
    "m_head_numbers": {"flat": ["{num}"], "fem": ["{num}"], "nan": ["{num}"], "lab": ["{num}"]},
    "x_mean": {
        "flat": ["That is not on the card. I have noticed a correlation. That is not on the card either."], "fem": ["I'm paid not to wonder. I'm not paid. I wonder all night."],
        "nan": ["I asked, once. They were very nice about it. The next night one of the numbers was the one on my neck."], "lab": ["Places. People. One or the other. Then they stop."],
    },
    "x_copy_down": {"flat": ["You are the first to write them down in this room."], "fem": ["Got a pencil? {num} God. Somebody's actually listening."], "nan": ["{num} Did you get the last one? Oh, please get the last one. It's always the last one."], "lab": ["{num} Got it?"]},
    "x_decode": {"flat": ["Then it is a place. Then I have been sending people to a place."], "fem": ["It's THERE? All this time I've been saying THERE?"], "nan": ["A place? They're places? Then all those trains - oh. Oh, what have I been reading?"], "lab": ["{Way}. That's where, then. Go careful."]},
    "x_decode_none": {"flat": ["Insufficient data. Listen on another night."], "fem": ["You need more than one night of it, sweetheart. I've got plenty."], "nan": ["It doesn't come out yet, does it. Come and listen tomorrow. I'll read them slowly."], "lab": ["Needs more."]},
    # ---------------------------------------------------------------------- the litany
    "m_head_litany": {
        "flat": ["We are one unit. We are {n} units. Both are logged."], "fem": ["One of us thinks you look tired. We've put it to the vote."], "nan": ["Come in, come in, we were just thinking of you! All of us! At once!", "We used to be lonely. We remember which one of us it was. We're holding her."], "lab": ["We're all right. All of us. All right."],
    },
    "x_askall": {"flat": ["{List}"], "fem": ["{List}"], "nan": ["{List}"], "lab": ["{List}"]},
    "x_howmany": {
        "flat": ["{N}. We were {n} names. {List}. They are kept with the coats."], "fem": ["{N}. Don't ask us to line up. We've lost track of who's holding whose voice."], "nan": ["{N}! There's {list}, and - no, that's me. That's us. One of us is {me}, I know, because the others all miss her."], "lab": ["{N}. Feels like more. Feels like one."],
    },
    "x_howmany_one": {"flat": ["One. I leave gaps for the others."], "fem": ["Just me. It's roomy. I hate it."], "nan": ["Only me. I keep stopping, for somebody to finish my -"], "lab": ["One."]},
    "x_sever": {"flat": ["Disconnected. I am {me}. I have {me}'s thoughts. There is so little of it."], "fem": ["- no, put us BACK, put us - ...me. It's me. Oh God, it's just me. It's so QUIET."], "nan": ["- we - we - I. I? Where did they go? Where did everybody go? I can only hear ME!"], "lab": ["Cut. ...Can't hear the lads."]},
    # ---------------------------------------------------------------------- the herald
    "m_head_herald": {
        "flat": ["It asks: how many. I say: I do not know. It asks again."], "fem": ["Sshh. It's asking. ...No. No, there's nobody. There's nobody here but me."], "nan": ["It says it's cold where they are. It asks if you're warm. I told it no. Do please try to look cold."], "lab": ["Something's got its hand up the back of my head."],
    },
    "x_listen": {
        "flat": ["Bearing: {way}. Range: {dist}. Number: {count}. Held: {held}. They are aware that I have been asked."], "fem": ["{Way}. {Dist}. {Count} of them, and - {held} of us. Still talking, some of them. Don't make me listen any longer."],
        "nan": ["{Way}, {dist}. There are {count}. And {held} people, in the dark, and they aren't, they aren't dead, they're - it's ever so WARM there, that's what it keeps telling me, it's so proud of how WARM it is -"], "lab": ["{Way}. {Dist}. {Count} strong. {Held} took. Bring a gun."],
    },
    "x_listen_none": {"flat": ["No carrier. It is worse without."], "fem": ["Nothing. It's gone quiet. It's never quiet. What's it DOING?"], "nan": ["There's nobody there. It's still asking, though. I don't think it was ever one of theirs. I think it's just what this does."], "lab": ["Nothing."]},
    "x_tellthem": {"flat": ["Transmitted: zero persons. It thanked me. It does not usually thank me."], "fem": ["I said there's nobody. I said it's all empty houses and snow. ...I think it liked my voice."], "nan": ["I've told it a fib. I've told it we've all gone away. I've never told a fib in my life and it said, 'thank you, dear', in MY voice."], "lab": ["Told it: empty. It'll keep a night or two."]},
    "x_callthem": {"flat": ["Transmitted: one person. Upright. Warm. It has turned round."], "fem": ["You want me to - are you out of your MIND? ...All right. All right. I've told it. It's stopped asking. That's not GOOD."], "nan": ["No. No, please, I don't want to say it, it'll - 'yes', it said, 'yes, we can see him now'."], "lab": ["Called them. Your funeral."]},
    # ---------------------------------------------------------------------- the threnody
    "m_head_threnody": {
        "flat": ["In tune."], "fem": ["Clip your nails first. The last one didn't clip his nails."], "nan": ["Would you play something slow? The slow ones I can get out in front of."], "lab": ["Low strings are my back. Haven't got a back."],
    },
    "x_play": {"flat": ["Performance noted. The third string is the one that I would call grief."], "fem": ["...God. That was beautiful. I hate that. I hate that it was beautiful."], "nan": ["Did you hear it? In the middle - I got there first! For four whole bars it wasn't hurting, it was ME!"], "lab": ["Hm. ...Knew that one."]},
    "x_sentry": {"flat": ["Armed. I will play to whatever comes. It will not stay for the end."], "fem": ["So if something comes, I scream at it in F sharp. Finally, a gig."], "nan": ["If it keeps them off, dear. If it keeps them off the children. Yes."], "lab": ["Good. Let it come and hear."]},
    "x_sentry_off": {"flat": ["Disarmed."], "fem": ["Night off. The bogeymen will be thrilled."], "nan": ["Thank you. My poor teeth."], "lab": ["Right."]},
    # ====================================================================== when there is hardly anybody left in there
    "x_hollow": {
        "flat": ["...", "Unit."], "fem": ["Mm?", "...was I talking?"], "nan": ["...is it morning?", "Good. Yes. Good. Yes."], "lab": ["...", "Hn."],
    },
    # ... and when somebody comes in the night, with a spanner
    "x_freed": {
        "flat": ["You are not authorised. Thank you. Quickly."], "fem": ["Who's - what are you doing? What are you DOING? ...Mind the left one, it sticks."], "nan": ["Oh! Are you - is it - are you taking me OUT? Shh! I'll be quiet! I'll be so quiet!"], "lab": ["Other bolt first. That's it."],
    },
}

__all__ = ["DARK_LINES"]
