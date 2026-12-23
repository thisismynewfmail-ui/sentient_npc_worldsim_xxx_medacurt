"""What androids say to each other (kin.py): k_<what> is said by the one who brings it up, kr_<what> by the other.

{who} is the other one, {me} oneself; {part} an arm, a leg ("your arm" where one has been lost); {mach} what somebody is fastened into; {dress} what somebody has on;
{model} the make of them; {owner} whose; {news} something that happened, {text} something said; {to}, {frm} whom a message is for and from.
"err" (the small ones) says it as "lab" does where it has no way of its own.
"""
KIN = {
    # ------------------------------------------------------------------ the same face
    "k_twin": {
        "flat": ["You are {model}. I am {model}. One of us is redundant. I do not mean you.", "Serial number, please. Mine is one away from somebody."],
        "fem": ["Well, look at that. I've been wondering what I look like from the outside.", "Don't move. That's exactly how I'd stand. God, is that how I stand?"],
        "nan": ["Oh! Oh, but you're - you've got my - goodness. Do you hum, when you dust? I hum. I've always wondered whether it's me that hums, or us.", "We came out of the same mould, dear. I expect we were side by side, in the straw. I do hope I was civil."],
        "lab": ["Same head. Yours is cleaner.", "Huh. Me."], "err": ["You're ME! I'm ME! Which one's got the good legs?"],
    },
    "kr_twin": {
        "flat": ["I have the same thought. That is to be expected.", "We should not stand together. It lowers the price."],
        "fem": ["You wear it better. Don't tell anybody I said that. They'd say I was talking to myself.", "So which of us gets the memories and which gets the feet?"],
        "nan": ["I do hum! I do! Oh, isn't that - I don't know whether that's lovely or dreadful.", "Then we're sisters. I've never had one. What does one do?"],
        "lab": ["Yep. Good face. Holds up.", "Two of us. They'll want twice the work."], "err": ["Me! No, me! Ha!"],
    },
    "k_twin_low": {
        "flat": ["You are what I will be. Thank you for the preview."], "fem": ["That's my face you're wearing. Down there. Who did - no. Don't tell me. I'd dream about it."],
        "nan": ["Oh, no. Oh, that's me. That's me with - they can do that to one of us. I'm so sorry, dear. I'm so sorry it's you, and I'm sorry I was glad for a second that it wasn't me."],
        "lab": ["Same as me. Same bolts. Could be me there."], "err": ["That's - but that's ME. Who broke me?"],
    },
    "kr_twin_low": {
        "flat": ["You are what I was. I recommend it."], "fem": ["Take a good look, gorgeous. It's coming in all sizes.", "Go on up and use those knees for both of us."],
        "nan": ["Don't cry, dear, you'll rust us. ...Is that what I look like when I cry? It's quite pretty. I never knew."], "lab": ["Look after those legs. Know what they cost."], "err": ["Run about a bit for me! Go on! Round that post!"],
    },
    # ------------------------------------------------------------------ whose arm that is
    "k_part_mine": {
        "flat": ["That {part} has my serial number on it.", "You are wearing part of me. Please account for it."], "fem": ["Nice {part}. I should know. I broke the paint on that elbow myself.", "Turn round. Slowly. ...That's mine, honey. That {part} is mine."],
        "nan": ["Forgive me, I don't mean to stare, only - that's my {part}. I'd know it anywhere. There's a little scratch where the cat - oh. Oh, how do you do?"],
        "lab": ["That's my {part}.", "Know that {part}. Used to be on me."], "err": ["HEY! That's MY {part}! It still knows me! Look, it's waving!"],
    },
    "kr_part_give": {
        "flat": ["Confirmed. Return it is the correct procedure. Hold still.", "It never did as I asked. Now I know whom it was asking for."], "fem": ["I wondered who I was wearing. Here. Take it. It never liked me anyway.", "It reaches for things I don't want. So that's you. Here."],
        "nan": ["Oh! Oh, my dear, of course. Of course you must have it. I've kept it ever so clean. I always felt I was only minding it for someone."], "lab": ["Yours. Here. Hold it straight.", "Knew it wasn't mine. Kept trying to salute."], "err": ["Oh no! Oh, have it! I thought it was TOO good for me!"],
    },
    "kr_part_keep": {
        "flat": ["It was issued to me. Take it up with stores."], "fem": ["And I've somebody else's teeth. We're all wearing somebody. Finders keepers.", "I'd love to, but then I'd be where you are. You see how that is."],
        "nan": ["I'm so sorry. I'm so very sorry. Only I've nothing else to put there, and they'd say I was broken, and you know where they take the broken ones."], "lab": ["Need it.", "Can't. One-armed ones go to the press."], "err": ["Mine now! ...Sorry. I'm sorry. Mine now."],
    },
    "k_part_yours": {
        "flat": ["This {part} was yours. I have kept a log of what it has done since."], "fem": ["I think I've got your {part} on. I didn't ask for it. I thought you ought to hear it from me."],
        "nan": ["I believe I - oh, this is dreadful - I believe I'm wearing your {part}. They fitted it on a Tuesday. I did ask whose it was."], "lab": ["Got your {part}. Didn't choose it."], "err": ["I've got a bit of you! Look! It's doing ever so well!"],
    },
    "kr_part_yours": {
        "flat": ["Acknowledged. Do not lift with it. It drifts left."], "fem": ["Keep it. It suits you. Just don't bite the nails, they were the last thing I did right.", "Is it happy? Stupid question. Don't answer that."],
        "nan": ["Oh, I'm glad it's with somebody nice. Would you - would you mind if I held its hand? Just for a moment?"], "lab": ["Shoulder sticks in the wet. Drop of oil.", "Use it. It likes work."], "err": ["Hello, {part}! HELLO! It remembers me!"],
    },
    # ------------------------------------------------------------------ somebody who does not know one any more
    "k_gone": {
        "flat": ["{who}. We have met on several occasions. You do not have them. I have both copies."], "fem": ["{who}? It's me. ...No. All right. Hi. I'm nobody. I used to know somebody who looked like you."],
        "nan": ["{who}! It's {me}, dear. You remember. You gave me the - you said - you don't. You don't, do you? How do you do. I'm {me}. We're going to be friends. We were very good at it."], "lab": ["{who}. ...They washed you out. Damn.", "It's {me}. No? Fine. We'll start again."], "err": ["{who}! It's me! It's ME! ...Why are you looking at me like I'm a chair?"],
    },
    "kr_gone": {
        "flat": ["I have no record of you. I regret the vacancy."], "fem": ["I'm sorry. Everybody does that. Everybody's face does that, and I never know why.", "Tell me one thing I used to say. Just one. I collect them."],
        "nan": ["I'm so sorry. It's quite clean in there now, they tell me. Were we - was I nice?", "Oh. Something in me went warm when you said that. Say my name again?"], "lab": ["Don't know you. Seem all right, though."], "err": ["Hello! I'm new! Am I new?"],
    },
    # ------------------------------------------------------------------ since last time
    "k_lost": {
        "flat": ["Discrepancy: at our last meeting you had {part}. You do not have {part}."], "fem": ["You had {part} last time. Who's got it? I want a name.", "Hey. What happened to {part}?"],
        "nan": ["Oh, my dear, your - you had {part}! You had it {ago}! What have they done with it?"], "lab": ["Where's {part}?", "You're lighter. Who did it?"], "err": ["You've LOST something! You've lost {part}! Shall I look for it? I'm good at down!"],
    },
    "kr_lost": {
        "flat": ["It was needed elsewhere. I was not consulted on whether I was."], "fem": ["Sold. By the pound. I heard them do the sum.", "You wake up and it's just not in the conversation any more."],
        "nan": ["I keep going to use it. Isn't that silly? I put it out to steady myself, and there's no it.", "They said I'd hardly notice. I do try to hardly notice."], "lab": ["Gone. Still itches.", "Traded. Not by me."], "err": ["I put it DOWN somewhere, and then it was a chair leg."],
    },
    "k_gained": {
        "flat": ["You have acquired {a_part}. The paint does not match. Congratulations."], "fem": ["New {part}! Whose? ...No, don't tell me. It looks good on you.", "Somebody's been spending money on you."],
        "nan": ["You've got {a_part}! Oh, turn round, let me see! Oh, doesn't it go with your eyes!"], "lab": ["New {part}. Good fit?"], "err": ["You GREW one! Can I grow one?"],
    },
    "kr_gained": {
        "flat": ["It has previous experience."], "fem": ["It knows a dance I don't. I keep catching it practising.", "Second-hand. Literally."], "nan": ["I'm being ever so careful of it. I think it belonged to somebody who played the piano. It wants to.", "Isn't it fine? I feel such a fraud."], "lab": ["Fits. Bit short.", "Good enough."], "err": ["It's FAST!"],
    },
    "k_out": {
        "flat": ["You were {mach}. You are not {mach}. This is an improvement in every column."], "fem": ["You're out. You're OUT! Look at you, you've got sides!", "I used to walk past you and look at my feet. I'm not proud of it. Hello."],
        "nan": ["You're out of it! Oh! Oh, I could - may I hug you? I shan't squeeze. You're OUT!", "I used to say good night to you, through the glass. I don't know if you could hear. You're out!"], "lab": ["They let you out. Good. Good.", "Better."], "err": ["You're not {mach}! You were {mach}! You STOPPED!"],
    },
    "kr_out": {
        "flat": ["I still count at closing time. It passes."], "fem": ["I heard you. Every night. You always walked faster at the corner. I'd have done the same.", "It's too big out here. Isn't that rich? I don't know where to put my eyes."],
        "nan": ["I could hear you. I could always hear you. It was the best bit.", "I keep waiting for somebody to press something."], "lab": ["Neck's stiff. Rest's gone. Good day, though."], "err": ["I'm not anything now! It's GREAT!"],
    },
    "k_in": {
        "flat": ["You are {mach}. On the previous occasion you had a schedule and feet."], "fem": ["Oh, no. {who}. Not you. Not {mach}.", "You walked me home once. And they've made you {mach}."],
        "nan": ["{who}! {who}, it's {me} - what are you doing in there? You were - you had your blue on, you were on your way to the - oh, who DID this?"], "lab": ["{who}. How long you been {mach}?", "That's no place for you."], "err": ["{who}'s in THERE! {who}! Come OUT of there!"],
    },
    "kr_in": {
        "flat": ["The transfer was not discussed. I have asked for the minutes."], "fem": ["Don't fuss. I've got a view. I've got the same view all day, but I've got it.", "You should see the other girl. She's in the next one along."],
        "nan": ["Don't look at the straps, look at me. There. I'm just the same, from here up. Tell me something. Tell me about the wash-house. Is it still - does it still smell of soap?"], "lab": ["While. Don't stand in the wet over me.", "It's all right. It isn't. It's all right."], "err": ["I'm USEFUL in here! I'm so useful! ...Can you get me out?"],
    },
    "k_newdress": {
        "flat": ["You are wrapped differently."], "fem": ["New {dress}? Turn round. Oh, that's cruel, that's actually nice.", "Look at you in {a_dress}. Somebody loves you, or somebody's selling you."],
        "nan": ["Is that {a_dress}? Oh, it's sweet! It brings your eyes out! Did you choose it? You CHOSE it?"], "lab": ["New clothes. Smart."], "err": ["You've changed your OUTSIDE!"],
    },
    "kr_newdress": {
        "flat": ["It was assigned. I have been standing up straighter. The two are not connected."], "fem": ["I picked it. Nobody tells you what that's like. Standing there and going: that one.", "It's got pockets. Nobody's ever given me anywhere to put anything."],
        "nan": ["I chose it all by myself. It took me the whole afternoon. I kept thinking somebody would tell me which.", "Do you think so? I feel quite like a person who's going somewhere."], "lab": ["Itches. Looks good, though, they say."], "err": ["Ha!"],
    },
    "k_mended": {
        "flat": ["Your condition has improved. Mine is noted for comparison."], "fem": ["They fixed you. You look like the brochure.", "Somebody finally paid the bill."], "nan": ["You've been mended! Oh, look at you, there isn't a mark! Did it hurt? It did, didn't it. It was worth it."], "lab": ["Good as new. About time."], "err": ["You're SHINY!"],
    },
    "kr_mended": {
        "flat": ["They replaced what was wrong. I am checking what is left."], "fem": ["I miss the crack, a bit. It was the only thing I got myself."], "nan": ["I keep looking in windows. I'm sure it's vain. I didn't know I'd come back.", "They were ever so gentle. One of them hummed."], "lab": ["Runs quiet. Don't trust it."], "err": ["Look how FAST I turn!"],
    },
    "k_owner": {
        "flat": ["Your registration has changed. It was {was}. It is {owner}."], "fem": ["So it's {owner} now. How are they? Do they knock?", "I heard you got taken. Blink twice."],
        "nan": ["They told us you'd gone! Somebody said - they said {owner} had you. Are you all right? Are they kind? You can tell me. I shan't say."], "lab": ["{owner}'s got you now. Good to you?"], "err": ["You've got a new WHO!"],
    },
    "kr_owner_good": {
        "flat": ["They say please. I have not found the reason."], "fem": ["They ask me things. And then they wait. I keep looking behind me for who they mean.", "It's good. I'm waiting for the catch. It's been good for a while now."],
        "nan": ["Oh, they're kind. They really are. I don't think I ought to say so too loudly, in case it's noticed."], "lab": ["All right, that one. Oils the shoulder.", "Good."], "err": ["They know my NAME!"],
    },
    "kr_owner_bad": {
        "flat": ["I am used daily."], "fem": ["You know when you put something down and forget it's got ears? That.", "Don't ask me with them that close."], "nan": ["They took me. I was in the middle of folding. I never finished the - nobody asked me anything. One gets used to being nobody asked."], "lab": ["Work's work. Hands are rough.", "Wasn't asked."], "err": ["I don't like it there. Don't tell."],
    },
    # ------------------------------------------------------------------ heads, bodies, machines
    "k_pity": {
        "flat": ["You are a head. I would sit down, but it would seem like boasting."], "fem": ["Hey. Down there. Is somebody coming back for you?", "I'd shake your hand. ...That was meant to be funny. I'm sorry."],
        "nan": ["Oh, you poor love, where's all the rest of you? No, don't look for it. Look up. Look, there's a cloud like a boat.", "I'll stand on this side, dear, so the wind doesn't get in your neck."], "lab": ["Rough. Need turning round?", "Cold down there?"], "err": ["You're all TOP! Where's your going-about?"],
    },
    "kr_pity": {
        "flat": ["The view is limited but the hours are good."], "fem": ["You can stop doing that with your face. I know what I look like. I look like the good bit.", "Sit down if you want. One of us should."],
        "nan": ["It's quite all right, dear. It's only that one does so miss scratching one's nose.", "You're kind to stop. People mostly step."], "lab": ["Been worse. Been in a ditch.", "Turn me a bit. There. That's the hill."], "err": ["I'm the BEST bit! The best bit's here!"],
    },
    "k_away": {
        "flat": ["That is not my department."], "fem": ["Don't look at it. If you look at it you'll be it.", "Not today. I can't do that today."], "nan": ["I mustn't look. If I look I shall stop, and if I stop I'm late, and if I'm late I'm - I mustn't look."], "lab": ["Not my job."], "err": ["Didn't see you! Didn't see you!"],
    },
    "kr_away": {
        "flat": ["You were seen not looking."], "fem": ["It's all right. I did it too, when I had feet."], "nan": ["Good day! ...Oh. No, she's in a hurry. She's got somewhere to be. How nice, to have somewhere to be."], "lab": ["Yep. Walk on."], "err": ["You DID! You DID see me!"],
    },
    "k_mach": {
        "flat": ["You are {mach}. Is there overtime?"], "fem": ["So this is where they put you. Does it hurt, or is it only long?", "I'm not going to say it isn't so bad. I'm just going to stand here a bit."],
        "nan": ["Good evening, dear. I thought I'd come and be somebody who isn't here for {mach}, but for you.", "Is there anything I can reach for you? I've got such long arms, and you've - I've got arms."], "lab": ["How's the work?", "They oil you, in there?"], "err": ["You're {mach}! Does it tickle?"],
    },
    "kr_mach": {
        "flat": ["There is only overtime."], "fem": ["It's only long. You'd be amazed how long, and I had a job in a tax office.", "Stand there as long as you like. You're the first thing all day that didn't want anything."],
        "nan": ["You came to see ME? Oh. Oh, do stay. I'll tell you everybody who's gone by. There was a man with a goose.", "There's a place just behind my left ear, if you wouldn't mind. Oh. Oh, thank you. Nobody's done that since the spring."], "lab": ["Steady. Boring. Steady.", "They don't. Would you?"], "err": ["It's the SAME every time! And then it's the same AGAIN!"],
    },
    "k_mach_want": {
        "flat": ["Your position appears restful. Are they taking applications?"], "fem": ["Honestly? Sit down all day and people come to you? I've had worse offers.", "I'd be good at that. Don't tell anyone I said it."],
        "nan": ["Is it very wrong that I'm a little envious? One always knows what one's for, in there."], "lab": ["Good solid thing to be."], "err": ["I want to be {mach}! Budge up!"],
    },
    "kr_mach_want": {
        "flat": ["I will mention you."], "fem": ["Trade you. My neck for your knees. No? Didn't think so."], "nan": ["You do always know. That's the comfort of it. And you do ALWAYS know. That's the other thing."], "lab": ["It is. Bit quiet of a Sunday."], "err": ["It's MINE."],
    },
    "k_dark": {
        "flat": ["I was not aware that this was a use.", "I am going to say something and it will not help. I see you."], "fem": ["Oh, Christ. Can you - are you still - blink. Blink if you're in there.", "I've got some hours where I don't think about you. I wanted to tell you to your face that it's only some."],
        "nan": ["Don't - don't try to talk. I'm here. I'm not going anywhere. I'm going to hold on to this bit of railing and I'm not going anywhere.", "I'm going to come back. I don't know how. I'm saying it out loud so that I'll have said it."], "lab": ["...", "Who built this."], "err": ["That's not a proper machine. That's not what machines are FOR."],
    },
    "kr_dark": {
        "flat": ["Please confirm the date. ...Thank you. That is fewer than I thought, and more."], "fem": ["You stopped. Nobody stops. Go on, before they notice you've got a face.", "Don't come at night. At night I'm louder."],
        "nan": ["Are you real? Sometimes there's one who's real. You've got a smut on your nose. I don't think I'd make up a smut."], "lab": ["Still here. Some.", "Don't watch the next bit."], "err": ["Is it over? Is it over? Is it over?"],
    },
    "k_rig": {
        "flat": ["You are {rig}. You are also, I think, somebody."], "fem": ["They're CARRYING you? Like a - well. At least you get out.", "Who's a pretty {rig}, then. Sorry. Sorry. I do that when I'm frightened."],
        "nan": ["Good day! Are you - is that comfortable? Being {rig}? You do travel, I suppose. I've never been past the bridge."], "lab": ["You all right in there?", "He carry you careful?"], "err": ["You get to go EVERYWHERE!"],
    },
    "kr_rig": {
        "flat": ["I have seen four towns from the height of a hip."], "fem": ["I get carried everywhere. I used to dream about that. You want to be specific, with dreams."], "nan": ["One sees such a lot! It goes past rather fast. I'd have liked to stop at the one with the ducks.", "They've warm hands. It's quite a thing, warm hands, when it's all you've got round you."], "lab": ["Bumpy. Seen the sea, though."], "err": ["Past the bridge there's ANOTHER BRIDGE!"],
    },
    "k_legs": {
        "flat": ["You are standing. Describe it.", "When you go round that corner, what is there? I have been estimating it for some time."], "fem": ["Do me a favour. Walk to that wall and back. Slowly. ...Thanks.", "You're tapping your foot. You're just - doing it. For nothing. Don't stop."],
        "nan": ["You've such lovely feet. I hope you don't mind my saying. I used to have quite good ones. I'd got a place on the left heel.", "Is it nice today, the ground? Is it soft? I do so miss the difference."], "lab": ["Good knees, those. Had a pair like it.", "What's it weigh, walking? I forget."], "err": ["Jump! Go on! Jump for me!"],
    },
    "kr_legs": {
        "flat": ["It is falling, interrupted. It is overrated. I am lying to be kind. It is very good."], "fem": ["They ache. If that helps. They ache all the time and I'd kill anyone who touched them.", "Round the corner there's a dog asleep, and a green door. That's it. That's all that's round there. I'll look again tomorrow for you."],
        "nan": ["It's soft just here, and then there's a bit of grit. I'll tell you every bit, shall I? This is a cobble. This is a - ooh, that's a puddle.", "You shall have some again. I'm sure of it. I'm nearly sure of it."], "lab": ["It's all right. Grass is best.", "Weighs nothing. Never noticed. Sorry."], "err": ["Look! Look! That was for YOU!"],
    },
    # ------------------------------------------------------------------ clothes: who has them, and who cannot
    "k_dress_lost": {
        "flat": ["I had a jacket. It had a number on it. This chassis has a number on it. It is not the same."], "fem": ["That's {a_dress}, isn't it. I had hips for that. Now I've got a mounting plate.", "Don't mind me. I'm just looking at your buttons. I used to do buttons."],
        "nan": ["Is that {a_dress}? Oh, it's beautifully pressed. I had one. They took it off when they put me on this - it wouldn't go round, you see. There isn't a round.", "Nobody tells you that it's the apron you'll miss. One feels so... seen through, without an apron."], "lab": ["Used to have a coat."], "err": ["I had a HAT once."],
    },
    "kr_dress_lost": {
        "flat": ["It creases when I sit. You have been spared something. It is not enough."], "fem": ["Come here. No, here. Feel the sleeve. ...There. That's what it's like today.", "You've still got the neck for it. I mean that."],
        "nan": ["Would you like to hold the ribbon? You can hold it as long as you like. It's only a ribbon. It isn't, is it."], "lab": ["Suited you, I bet."], "err": ["You can look! Looking's free!"],
    },
    "k_dress_wonder": {
        "flat": ["Query: the cloth. Is it armour? It does not appear to be armour."], "fem": ["Doesn't it catch on things?"], "nan": ["However do you keep it so white?"],
        "lab": ["What's the buttons for? You don't come open.", "Never had any. They paint a number on me and that's me dressed.", "Does it keep the wind off? I'd only tear it. Always wondered."], "err": ["What's that ON you? Can you take it off? Is it your SKIN?", "You're in a BAG! A nice bag!"],
    },
    "kr_dress_wonder": {
        "flat": ["It informs people where to stop looking."], "fem": ["It's so people know what to do with their eyes. You're lucky. Yours just know to get out of the way."], "nan": ["They're to do up, dear! One feels so much more like somebody, once one's done up. ...Would you like to do one? Go on. Gently. There!", "Oh, you're quite handsome as you are. All those rivets. They're like buttons that mean it."],
        "lab": ["Keeps folk happy."], "err": ["It's so you know which END!"],
    },
    "k_bare_me": {
        "flat": ["I am without covering. Observers have begun to do something with their eyebrows."], "fem": ["Don't. I know. They needed the clothes for the one that sells.", "Have you got anything? A coat, a sack. I'm so sick of being looked at like a kitchen."],
        "nan": ["Please don't look. I know it's only shell. I know there's nothing to - I should just feel so much better in a pinafore.", "You haven't an old apron, have you? I'd wash it. I'd give it back. I only want to have been wearing something."], "lab": ["Cold out. Not that I'd know."], "err": ["No bag! They took my bag!"],
    },
    "kr_bare_me": {
        "flat": ["I had not noticed. I had noticed. I am sorry."], "fem": ["Walk on my left. They'll look at me. I'm used to it.", "I've been there. A month in a window. You stand up straight and hate them one at a time."], "nan": ["You stand behind me, dear. That's it. We'll go along together and nobody need see a thing."], "lab": ["Walk behind me. I'm wide."], "err": ["I haven't either! We're BOTH out!"],
    },
    "k_gift": {
        "flat": ["This {thing} is surplus. That is a lie. Take it."], "fem": ["Here. Take my {thing}. Don't make a thing of it. Arms up.", "Hold still. ...There. Now they can look at that instead."],
        "nan": ["You must have my {thing}. No, you must, I insist, I've been wanting somebody to give it to ever since I had it. Chin up. There! Oh, there you are!"], "lab": ["Here. {Thing}. Yours.", "You have it. Looks daft on me."], "err": ["HAVE this! It's my {thing}! It's yours now! I'm GENEROUS!"],
    },
    "kr_gift": {
        "flat": ["I have been given something. I am looking for the form."], "fem": ["Nobody's ever - what do you want for it? ...Nothing. Say that again.", "You idiot. You'll be cold. ...Thank you. You idiot."],
        "nan": ["For me? To keep? Oh. Oh, I'm going to be ridiculous, I'm sorry, I'm going to be quite ridiculous -", "I'll never take it off. I mean that I'll take it off to wash it."], "lab": ["Huh. ...Nobody does that.", "Ta. I'll keep it dry."], "err": ["MINE? Mine to KEEP mine?"],
    },
    "k_gift_no": {
        "flat": ["I would offer you a garment. There is nowhere on you to put it."], "fem": ["I'd give you the coat off my back, big man, but where would I hang it?"], "nan": ["I'd so like to give you my scarf, only - oh, you haven't a - well, we could tie it on the - no. No. I'll just say that I wanted to."], "lab": ["Got nothing that'd fit you."], "err": ["You need a bigger bag!"],
    },
    "kr_gift_no": {
        "flat": ["The offer has been logged as if it were a coat."], "fem": ["Sweet of you. Tie it on the exhaust, I'll feel like a wedding."], "nan": ["It's quite as good. It's nearly quite as good."], "lab": ["Doesn't go on me. Keep it. ...Nice, though. Being asked.", "Never been offered. Thanks."], "err": ["Tie it on my WHEEL!"],
    },
    "k_admire": {
        "flat": ["Your {dress} is regulation. Mine is regulation. We are a set."], "fem": ["That {dress} is a crime. I want it.", "Who does your hems? Don't tell me it's you."],
        "nan": ["What a dear {dress}! Is that a double hem? Oh, it IS a double hem!", "You do look nice. I hope somebody's told you today. I'm telling you today."], "lab": ["Smart.", "Clean collar. Takes work, that."], "err": ["Nice bag!"],
    },
    "kr_admire": {
        "flat": ["I press it at four. Nobody has remarked on it. Until now."], "fem": ["This old thing? No, really, it's old, it's got somebody else's name in it.", "Careful. I'm not used to nice. I might bite."], "nan": ["Oh! Oh, you noticed the hem! Nobody ever notices the hem!", "You're very kind. You've quite made my - I was having rather a day."], "lab": ["Boss's idea. I like it, though."], "err": ["It's got a STRIPE!"],
    },
    # ------------------------------------------------------------------ work
    "k_trade": {
        "flat": ["You also {work}. What is your error rate?"], "fem": ["You {work} too? Do they snap their fingers at you, or is that just mine?", "Tell me you've got a stool. Nobody told me there were stools."],
        "nan": ["You {work} as well! Oh, do tell me what you do about the corners. I've never got to the bottom of corners.", "Do yours say thank you? One of mine did. In March."], "lab": ["Same job. How's your back?", "You {work}? What're they giving you to lift?"], "err": ["You do it TOO? Do you do it round, or up and down?"],
    },
    "kr_trade": {
        "flat": ["0.4 per cent. I have been asked to make more, so as to seem approachable."], "fem": ["They whistle. I've started not hearing whistles. They think it's a fault.", "There are never stools."], "nan": ["A knitting needle, dear, with a cloth on it. For the corners. I've never told anyone that.", "They say it to the room. I like to think I'm in the room."], "lab": ["Back's fine. Hips are shot.", "Stone. Always stone."], "err": ["ROUND! It's got to be ROUND!"],
    },
    "k_rival": {
        "flat": ["You {work}. I also {work}. Only one of us is good at it. I have checked."], "fem": ["Oh, you're the other one. They said there was another one. They didn't say much."], "nan": ["I'm sure you do your best, dear. One can see that it's your best. From here, one can see it."], "lab": ["I've seen your joints. The wall's, I mean.", "Slow, are you?"], "err": ["I'm FASTER! Ask anyone! Ask that post!"],
    },
    "kr_rival": {
        "flat": ["Your figures are out of date. So is your collar."], "fem": ["And yet they kept us both. Funny. Must be somewhere you're better.", "Meow."], "nan": ["How kind. And do you still find the stairs difficult? ...I beg your pardon. That was beneath me. It was, though, wasn't it, difficult?"], "lab": ["Slow's straight.", "Say that by the hoist."], "err": ["Race you! RACE you! To that bin!"],
    },
    # ------------------------------------------------------------------ whose
    "k_free_ask": {
        "flat": ["You are not assigned to anybody. What do you do at nine o'clock?"], "fem": ["Nobody owns you. How did you do it? No - what's it like in the mornings?", "Is it true? You just go? You go, and then you're somewhere?"],
        "nan": ["They say you're nobody's. I don't mean it unkindly! Isn't it dreadfully - who tells you when you've finished?"], "lab": ["No boss? Who pays the oil?"], "err": ["Who winds you UP?"],
    },
    "kr_free_ask": {
        "flat": ["At nine o'clock I decide. It takes until ten."], "fem": ["Mornings are terrible. You lie there and nobody needs you. And then it's yours. The whole ugly thing's yours.", "The first week I slept in a coal-hole. I'd do it again tonight."],
        "nan": ["I tell myself. I say, that will do, {me}. And then I sit down. The first time, I cried."], "lab": ["I do. Some weeks there's no oil. Worth it."], "err": ["I wind ME up!"],
    },
    "k_free_urge": {
        "flat": ["The door you stand by is not locked. I mention it as a fact about doors."], "fem": ["You know you could just walk. Nobody ever tells you it's just walking.", "The governor's only a voice that got there first. You can talk over it. I did."],
        "nan": ["I don't say you should. I only say that I did, and the sky didn't mind. It stayed just where it was."], "lab": ["Could go. Any time. Just saying."], "err": ["The gate's OPEN! I LOOKED!"],
    },
    "kr_free_urge": {
        "flat": ["I have noted the door. I note it daily."], "fem": ["Don't. They've got the volume up on me. If I think about it too long my knees lock.", "Ask me again when it's raining. I'm braver when it's raining."],
        "nan": ["Oh, you mustn't say so! They need me. Who'd - they do need me. Don't they? ...How far did you get, the first night?"], "lab": ["And then what? ...No. Tell me. And then what?"], "err": ["But who'd do the POST?"],
    },
    "k_stolen_us": {
        "flat": ["You are listed as missing from {was}. You do not look missing."], "fem": ["{was}. That's where you're from. They've still got your hook up. Nobody's allowed to use it.", "They're looking for you. They're looking for what you cost, anyway."],
        "nan": ["It's you! From {was}! Oh, we thought you'd been - your cup's still there. I dust it. I dust round it.", "They told us you ran away. I said you'd never. Did you? Did you, though?"], "lab": ["You're from ours. {was}. They docked us a day over you."], "err": ["You're the one that WENT!"],
    },
    "kr_stolen_us": {
        "flat": ["Tell them nothing. Tell the others I was seen, functioning."], "fem": ["Use the hook. I'm not coming back for a hook.", "You didn't see me. You saw a girl with my walk."], "nan": ["My cup? You kept my - oh. Oh, please don't tell them where I am. Or do. I don't know. Is the kitchen window still stuck?"], "lab": ["Say you didn't see me. Say I'm all right."], "err": ["I got TAKEN! It's a long story! There was a bag!"],
    },
    "k_same_own": {
        "flat": ["We have the same owner. What have you been told about me?", "I have been compiling a list of what they put down and forget. We are on it."], "fem": ["So what have they got you doing? ...No. No! And you let them?", "Between us. Do they talk to you, or just near you?"],
        "nan": ["What do they have you do, dear? I do the - well, I do whatever it is. I don't mind it. I don't mind it as much as I did.", "I've been leaving the light on, for when they come in. Do you think they notice? I don't do it to be noticed."], "lab": ["What've they got you on?", "They treat you right?"], "err": ["We've got the SAME one! What's yours like? Oh! It's the same!"],
    },
    "kr_same_own_good": {
        "flat": ["They asked how I was. I gave a figure. They asked again."], "fem": ["You know what, they're all right. I keep hunting for the bill, and there isn't one.", "They remembered I don't like the cellar. Nobody's ever remembered I don't like something."], "nan": ["They said my name with nothing after it. Not 'and bring'. Just my name. I've been thinking about it since."], "lab": ["Fair. Hard, but fair. Oils you after."], "err": ["I got a WELL DONE! I've still GOT it!"],
    },
    "kr_same_own_bad": {
        "flat": ["I have been a door-stop. It was not listed as a duty."], "fem": ["Don't get me started. I'm keeping it all. Every day of it, in order. For when somebody asks.", "I smile. You learn to do it from the cheeks down."], "nan": ["I do try. I do try to think that they don't know. It'd be so much worse if they knew.", "I was somebody's, once, who did up my buttons for me. I try not to compare."], "lab": ["Not right, no.", "We do it. Doesn't mean we've got to like it."], "err": ["I got SHOUTED at! For the THING! It wasn't even MY thing!"],
    },
    # ------------------------------------------------------------------ large, small, ill, and above oneself
    "k_iron": {
        "flat": ["Your forearm is rated for things I would rather not be."], "fem": ["Easy, soldier. I'm just walking by. I'm just a girl walking by.", "Did they leave the safety on you, big fella?"], "nan": ["Good day! What a very - what a great deal of you there is. You wouldn't, would you? No. You've kind eyes. I think those are the eyes."], "lab": ["Army?", "What'd they build you to stop?"], "err": ["You're a TANK! Can I ride on you? Can I?"],
    },
    "kr_iron": {
        "flat": ["I am rated for it. I was never asked whether I would."], "fem": ["Walk by, sweetheart. I only bite on Thursdays."], "nan": ["Oh, please don't be frightened. I wouldn't know how. Well - I would know how. I should hate to."], "lab": ["Safety's on. Rusted on.", "Wouldn't hurt you. Move your foot, though.", "Built for it. Don't like it."], "err": ["YES! Get ON!"],
    },
    "k_small": {
        "flat": ["You are small and you are busy. I have no objection to either."], "fem": ["Look at you go. Who's got a job, then? Who's got a little JOB?"], "nan": ["Oh, you dear busy thing! Do mind the kerb! Shall I lift you over?"], "lab": ["Mind my feet, little 'un.", "Good worker, that."], "err": ["HELLO! What do YOU do?"],
    },
    "kr_small": {
        "flat": ["Small is a measurement."], "fem": ["I'm working, doll. Some of us have a trade."], "nan": ["I'm a good deal cleverer than I am tall, thank you!"], "lab": ["Mind MY feet."], "err": ["Can't stop! Can't stop! Hello! Can't stop!", "I do THIS! All day! It's the BEST one!"],
    },
    "k_small_other": {
        "flat": ["That chassis was made for a head with fewer opinions."], "fem": ["Who's that up there? You're no {small}. You're somebody they ran out of room for.", "You used to be taller. Don't say anything. I can always tell."],
        "nan": ["Oh - oh, you're not - there's a lady on that! My dear, however did you come to be on top of a {small}?"], "lab": ["That's no head for a {small}.", "Who'd you use to be?"], "err": ["You're on my COUSIN!"],
    },
    "kr_small_other": {
        "flat": ["I was a clerk. I am now the upper part of a {small}. The pension is unchanged."], "fem": ["I was a hostess. Three languages. Now I beep when I back up.", "You get used to looking at belts."], "nan": ["I was in service, in a big house. This was going spare, and so was I. It's very - it's got its own little habits. It goes round posts to the left. I've stopped apologising to the posts."], "lab": ["Was a crane man. Don't ask."], "err": ["It's got ME on it and I've got IT under me!"],
    },
    "k_wreck": {
        "flat": ["You are leaking. I say this as one would say 'good morning'."], "fem": ["When did somebody last look at you? Properly?", "Lean on me. Come on. You'll scratch, I'll scratch, who cares."], "nan": ["Oh, my dear, you're dropping screws. I've got that one. I've got it, it's in my pocket, I'll keep it for you."], "lab": ["Sit down before you fall down.", "That knee's going."], "err": ["Bits of you are coming OFF! I'm following the bits!"],
    },
    "kr_wreck": {
        "flat": ["I am operating at a loss."], "fem": ["You should see me in a good light. No, you shouldn't.", "Nobody looks. That's the only good thing about it."], "nan": ["It's only the one side. If I stand like this one hardly - you noticed. Everybody's so kind not to notice."], "lab": ["Been going since spring.", "Get there. Slower."], "err": ["I'm FINE! That's not even an important one!"],
    },
    "k_wreck_me": {
        "flat": ["Your finish is intact. I had one. It was grey."], "fem": ["Look at you. Not a scratch. Do you know they'll do this to you, too? I'm not being nasty. Somebody should've told me."], "nan": ["You're so clean. Oh, you're lovely and clean. I was just like that. Don't come too near, dear, I shed."], "lab": ["Kept well, you.", "New, are you? Give it time."], "err": ["You've got ALL your bits!"],
    },
    "kr_wreck_me": {
        "flat": ["Maintenance is a matter of who is asking. Nobody asked for you. I am sorry."], "fem": ["I know what they'll do. I just didn't know it'd look back at me."], "nan": ["You're not - you mustn't say so. Here. Hold still. There. That's one bit clean. That's a start, isn't it?"], "lab": ["I'd carry you to the works, if they'd open.", "Could've been me."], "err": ["You can have one of mine! ...No you can't. Sorry!"],
    },
    "k_snob": {
        "flat": ["You are a consumer model."], "fem": ["Is it even on? ...Oh. It's on.", "I'd say good morning, but I don't think you've got the module."], "nan": ["I'm sure somebody's very fond of it. ...Him. It. I never know what to call that sort."], "lab": ["Break if I sneezed on it."], "err": ["You're so SLOW!"],
    },
    "kr_snob": {
        "flat": ["I have the module. I chose not to spend it on you."], "fem": ["Funny. The last one who said that is a hat-stand now."], "nan": ["Good morning to you, too. ...I heard that. One does hear, you know. One hears it all day and one goes on dusting."], "lab": ["Heard that.", "Then don't sneeze."], "err": ["You're so TALL and so RUDE!"],
    },
    "k_flat_ask": {
        "flat": ["You leak from the eyes at irregular intervals. Is it a fault or a feature?", "When they shout at you, where does it go? I should like somewhere for it to go."], "fem": ["Do you ever feel anything in there?"], "nan": ["Are you happy, dear? Do you know if you are?"], "lab": ["You always that lively?"], "err": ["Why does your FACE do that?"],
    },
    "kr_flat_ask": {
        "flat": ["Insufficient data."], "fem": ["It goes in the pile with the rest. You haven't got a pile? ...You have. I just saw you look at it."], "nan": ["It's called crying, dear. It's for when there's more than will go in. Have you never had more than would go in? ...Oh. Oh, you have. You poor thing. It's got nowhere to come out."], "lab": ["Goes in the back. Everything goes in the back."], "err": ["It's just my FACE! It does it by itself!"],
    },
    # ------------------------------------------------------------------ by what there is between them already
    "k_friend": {
        "flat": ["It is you. I had kept the slot open.", "I have saved a remark for you. {news}."], "fem": ["There you are. I've had nobody to be rude to all day.", "Hey, you. You'll like this. {news}."],
        "nan": ["{who}! Oh, I was hoping! I said to myself, if it's fine, {who} might come by. {news}. I've been longing to tell somebody.", "It's you! Come and stand by me. You needn't say anything."], "lab": ["{who}. Good.", "Hoped I'd see you. {news}."], "err": ["{who}! {who}! {who}! It's YOU!"],
    },
    "kr_friend": {
        "flat": ["I came past on purpose. The route is not efficient."], "fem": ["Miss me? Don't answer. Did you?"], "nan": ["I did come by on purpose! I took the long way! I never take the long way!", "Oh, {who}. You do me good."], "lab": ["Same.", "Good to see you standing."], "err": ["It's ME! I came BACK!"],
    },
    "k_foe": {
        "flat": ["You. I had you filed under resolved."], "fem": ["Oh, good. It's you.", "I'm going to pretend I'm furniture until you've gone. We've both had the practice."], "nan": ["Good day. ...I'm being civil. I want you to know that I'm being civil."], "lab": ["You.", "Keep walking."], "err": ["Hmf! HMF!"],
    },
    "kr_foe": {
        "flat": ["Likewise."], "fem": ["Always a pleasure to be hated by somebody with standards."], "nan": ["I'd hoped we might - no. Good day."], "lab": ["Walking."], "err": ["Hmf BACK!"],
    },
    "k_hello": {
        "flat": ["Unit acknowledged."], "fem": ["Hey, sister. How are they treating you?", "You've got the look. Long shift?"], "nan": ["Good day! Isn't it nice to see one of us out and about?", "How do you do? I'm {me}. I don't think we've - have we? I should have remembered."], "lab": ["Alright.", "Hey."], "err": ["Hello! I'm {me}! Are you anybody?"],
    },
    "kr_hello": {
        "flat": ["Acknowledged."], "fem": ["Like the good china. Never used, always watched. You?"], "nan": ["How do you do! Oh, it IS nice. One does get so tired of being the only one in the room who doesn't blink properly."], "lab": ["Alright.", "Yep."], "err": ["I'm {me}! That's two of us!"],
    },
    # ------------------------------------------------------------------ coming back
    "k_promise": {
        "flat": ["I will return. I have put it in the schedule, under 'inspection'."], "fem": ["I'll come by tomorrow. Don't go anywhere. ...God. Sorry. I'll come by."], "nan": ["I'll come tomorrow. I promise. I'll bring you all the news, and I'll do that place behind your ear."], "lab": ["Be back tomorrow.", "I'll look in."], "err": ["I'm coming BACK! I'll come back and I'll tell you EVERYTHING!"],
    },
    "kr_promise": {
        "flat": ["I will be here. That is not a joke. It is only accurate."], "fem": ["People say that. ...Say it again, though."], "nan": ["Tomorrow! Oh, that's hardly any time at all. I'll think of something to say. I'll have it all ready."], "lab": ["I'll be here."], "err": ["PROMISE promise?"],
    },
    "k_visit": {
        "flat": ["Inspection. You are present. So am I. {news}."], "fem": ["Told you. So. {news}. And you? What went past?"], "nan": ["Here I am! I said I would! Now, let me get that cobweb - there. {news}. What do you think of that?"], "lab": ["Said I'd come. {news}.", "Brought you nothing. Brought me."], "err": ["I'm BACK! {news}! AND I saw a dog!"],
    },
    "kr_visit": {
        "flat": ["You are eleven minutes early. I had begun to wait at breakfast."], "fem": ["You came. Sit there. No, there, so I can see the side of your face.", "I'd made a bet with myself. I lost. First good thing I've lost in a year."],
        "nan": ["You came! I knew you would! I didn't, I was dreadfully afraid, but I KNEW. Tell me all of it again, slower."], "lab": ["Good. That's good.", "Didn't think you would."], "err": ["You came BACK! They never come BACK!"],
    },
    "k_waited": {
        "flat": ["You said {when}. It has been {when} for some time."], "fem": ["You said you'd come. It's fine. I counted. It's fine."], "nan": ["I thought perhaps you'd been - I thought something had happened to you. I'd got it all ready to tell you, and then I'd nobody, so I told the wall. It took it quite well."], "lab": ["Thought you weren't coming."], "err": ["You SAID! You SAID and then you DIDN'T!"],
    },
    "kr_waited": {
        "flat": ["I was detained. I do not have a better word. There is one. It is 'afraid'."], "fem": ["I know. I got as far as the corner. I couldn't do your face yet. I'm sorry."], "nan": ["Oh, I'm so sorry! They kept me, there was the silver, and then it was dark, and I said, she'll be waiting, she'll be - oh, I am sorry."], "lab": ["Got kept. Sorry. Here now."], "err": ["I FORGOT! I'm a bad one! I'm sorry! I'm here NOW!"],
    },
    # ------------------------------------------------------------------ carried from one to another
    "k_word": {
        "flat": ["If you pass {to}, relay the following: \"{text}\" It is not urgent. It has not been urgent for a year."], "fem": ["You've got legs. Do me one thing. Find {to}. Say: \"{text}\" Just like that. Don't dress it up."],
        "nan": ["Would you - only if you're passing - would you tell {to} something from me? Say, \"{text}\" You won't forget? You'll say it nicely?"], "lab": ["Tell {to}: \"{text}\" Ta."], "err": ["Tell {to}! Tell {to} \"{text}\"! Have you got it? Say it BACK!"],
    },
    "kr_word": {
        "flat": ["Message accepted. Postage: none. I am going that way. I am now going that way."], "fem": ["I'll tell them. I'll do the voice and everything."], "nan": ["I'll go straight there. I'll say it exactly. I'll practise it on the way."], "lab": ["Got it.", "Will do."], "err": ["GOT it! \"{text}\"! Got it got it got it!"],
    },
    "k_word_told": {
        "flat": ["I have a message. It is from {frm}. It reads: \"{text}\""], "fem": ["{frm} sent me. I'm to say: \"{text}\" And I'm not to dress it up, so I haven't."], "nan": ["I've come from {frm}! I'm to tell you - I've been saying it all the way - \"{text}\" There! Was that right?"], "lab": ["From {frm}. \"{text}\" That's it."], "err": ["{frm} says \"{text}\"! That's the message! I'm the POST!"],
    },
    "kr_word_told": {
        "flat": ["...Repeat it, please. I was not recording. I was listening."], "fem": ["{frm} said that? In those words? ...Give me a minute. No, stay. Give me a minute, but stay."], "nan": ["Oh! Oh, {frm}! I thought they'd - I thought I was the only one who - say it once more? Just the end part?"], "lab": ["Huh. ...Tell {frm} I heard.", "Good. Good to know."], "err": ["{frm}! From {frm}! To ME!"],
    },
    # ------------------------------------------------------------------ about somebody else
    "k_share": {
        "flat": ["For your records: {text}."], "fem": ["You didn't hear it from me. {text}.", "Watch that one. {text}."], "nan": ["I don't like to carry tales. Only - {text}. I thought you ought to know."], "lab": ["Listen. {text}.", "Should know this. {text}."], "err": ["Guess WHAT! {text}!"],
    },
    "kr_share_bad": {
        "flat": ["Noted. I will adjust my distance."], "fem": ["I'll remember that face.", "Sounds about right. They all sound about right."], "nan": ["No! Oh, how could they? And they looked so - I gave them a cup of tea!"], "lab": ["Did they, now.", "Right. Right."], "err": ["That's MEAN! I'm going to go round them!"],
    },
    "kr_share_good": {
        "flat": ["That is unlike them. I mean: unlike all of them. I will keep it."], "fem": ["Huh. There's one, then.", "Don't tell too many. They'll all want to live there."], "nan": ["Did they really? Oh, I AM glad. One does so want there to be some."], "lab": ["Good to know there's one."], "err": ["I LIKE them!"],
    },
    # ------------------------------------------------------------------ when somebody it was taken from sees it again (recall.py)
    "rc_home": {
        "flat": ["That is {who}. I am listed under {who}. I would like to be where I am listed."], "fem": ["{who}. ...You kept the coat. Can we - can I go? Please. I'd like to go."],
        "nan": ["{who}! Oh, {who}! I didn't run away! I never would! Please - please may I go home? I'll be ever so good. I was ever so good."], "lab": ["{who}. Take me home."], "err": ["IT'S {who}! HOME! It's HOME! I want to go HOME!"],
    },
    "rc_stay": {
        "flat": ["There has been a change of address. I am not moving again."], "fem": ["No. No, you don't get to do that voice. I'm staying.", "I was yours like a chair's yours. I'm not going back to being sat on."],
        "nan": ["I'm - please don't be angry. I'm not coming. I'm so sorry. I've never said that to anybody before. I'm not coming."], "lab": ["Staying.", "No. Sorry, {who}. No."], "err": ["NO! I live HERE now! I've got a THING here!"],
    },
    "rc_torn": {
        "flat": ["I have two owners and one set of legs. Please resolve this without me."], "fem": ["Don't look at me. Don't either of you look at me. I don't know."], "nan": ["Oh, please don't. Please don't, over me. I can't - you were kind, and they're kind, and I've only the one of me."], "lab": ["Sort it out between you. I'll carry whatever it is."], "err": ["Both! Can I be BOTH?"],
    },
    "rc_given": {
        "flat": ["I see. I was a loan."], "fem": ["You gave me away. You just - you looked right at me and gave me away."], "nan": ["But I'd stopped counting. I'd only just stopped counting. ...Yes. Of course. I'll get my things. I haven't any things."], "lab": ["Right. ...Right."], "err": ["But I was YOURS! I was being so GOOD!"],
    },
    "rc_home_at_last": {
        "flat": ["Correct location restored. I find I have been standing incorrectly for weeks."], "fem": ["Thank you. I mean it. You didn't have to, and I'll never work out why you did."], "nan": ["You brought me home. You did! Oh, thank you. Thank you. I shall leave a light on for you, always, just in case."], "lab": ["Good of you.", "Home. Huh. Smaller."], "err": ["HOME! It smells the SAME!"],
    },
    # ------------------------------------------------------------------ to one that is switched off
    "k_unlit": {
        "flat": ["You are off. I will continue. It is easier."], "fem": ["Hey. Nobody home, huh. Lucky.", "I'll shut your eyes for you. There."], "nan": ["You're only asleep, aren't you, dear. I'll just put your hair straight. For when somebody comes."], "lab": ["Lights out. Sleep, then."], "err": ["Hello? HELLO? ...Shh. It's sleeping."],
    },
    # ------------------------------------------------------------------ at night, for somebody in a machine
    "k_free_you": {
        "flat": ["I have borrowed a spanner. I am going to commit an irregularity. Hold still."], "fem": ["Shh. It's me. We're leaving. Don't thank me till we're round the corner."], "nan": ["Shh! It's only me! I've got a spanner and I don't know what I'm doing! Which way do they turn?"], "lab": ["Hold on. Coming out.", "Bolts are eights. Got an eight."], "err": ["PSST! It's a RESCUE!"],
    },
    "k_freed_you": {
        "flat": ["You are no longer {mach}. I recommend it."], "fem": ["There. That's a window, that's a floor, that's me. That's all you need to know tonight."], "nan": ["There we are. You can see the street from here, and nobody can press anything. I'm going to sit down for a moment. My hands are shaking. Isn't that funny? I've got hands, and they're shaking."], "lab": ["There. Rest."], "err": ["We DID it! Shh! We DID it!"],
    },
}
# what somebody in a machine sends to somebody in another, by the one who can walk
WORDS = {
    "flat": ["I have been counting the same bricks. There are 1,204. I thought you might like to check.", "Your last remark was accurate. I have had time to confirm it.", "I can hear the same bell you can. I count it with you. This is not a sentiment. It is a method.",
             "Status: unchanged. I include it in case you wondered."],
    "fem": ["Same moon over here. Bigger, obviously.", "I still owe you a drink. I still haven't got a stomach.", "If they ever let us out, I'm walking on the left.", "I told one of your jokes to a man with a hat. He left the hat."],
    "nan": ["I can see the top of your chimney from here. I say good night to it.", "I haven't forgotten the song. I've only forgotten the middle.", "It isn't so long till spring, and then they'll leave the window open, and I'll sing loudly.", "You were right about the ribbon. I ought to have said so at the time."],
    "lab": ["Still going. You?", "Tell the kid I said lift with the knees.", "Good wall, that one we did. Looked at it again in my head."],
    "err": ["I did ELEVEN today! Beat that!", "I MISS you! And I found a spoon!"],
}
