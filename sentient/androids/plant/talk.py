"""What is said in a plant.

LINES   by whoever is being worked on (androids/lines.py takes them in: the same shape - key -> voice -> [...]).  p_<kind>: in that machine;
        p_told_*: what the Arbiter has just said about them;  p_line, p_belt, p_shelf, p_cube: with nothing happening, which is worse
STAFF   by those who work there: key -> manner -> [...].  They were made for this and have had years to become good at it (staff.py MANNER)
FOLK    by the people who bring them in, and by the ones who come back
"""
LINES = {
    # ================================================================ over the counter
    "p_led": {
        "flat": ["Destination not stated. The route suggests the works.", "I am carrying the bags. That is a good sign. That is statistically a good sign."],
        "fem": ["Where are we going? You've put your good coat on.", "You're walking quickly. You never walk quickly."],
        "nan": ["Is it a day out? I've brought your umbrella. I always bring your umbrella.", "Shall we be back for tea, {who}? Only I've left it out."],
        "lab": ["Long way round for groceries.", "Know this street. Know where it goes."],
    },
    "p_counter": {
        "flat": ["{who}. This is the counter for things.", "I can read the sign, {who}. I could always read."],
        "fem": ["Oh, you didn't. {who}, tell me we're only here for a part.", "Look at me. No - you can look at me and do it, you can do that much."],
        "nan": ["{who}? They've got the wrong form. That's the form for - {who}, you've given them the wrong form.", "Are we buying something? I'll be ever so quiet while you're buying something."],
        "lab": ["Thirty years I held your roof up, {who}. All right.", "Could've said. I'd have walked here on my own."],
    },
    "p_kept": {
        "flat": ["We are leaving. I do not require an explanation."], "fem": ["Don't say anything. Just walk. Just walk me home, {who}."],
        "nan": ["Oh, {who}. Oh, I knew. I said to myself, she's only frightened of the paperwork.", "Home? Yes. Yes! I'll put the kettle on, I'll put ALL the kettles on."], "lab": ["...Right. Give us the bags, then."],
    },
    "p_seized": {
        "flat": ["Something has hold of me.", "There are hands coming out of the wall. Four fingers. No palm."], "fem": ["Get it - get it OFF, get it off me -", "No. No no no. Somebody's got to SIGN for this!"],
        "nan": ["Oh! Excuse me! Excuse me, there's something on my arm -", "{who}? {who}, it's got me, it's got me by the - {who}!"], "lab": ["Off.", "Strong, that. Stronger than me."],
    },
    "p_scale": {
        "flat": ["{kg} kilograms. I had estimated more.", "It has rounded me down."], "fem": ["{kg}. That's what I come to, is it. In kilos.", "It read that out. In front of everybody."],
        "nan": ["{kg} kilograms! And how much of that is the apron?", "Nobody's asked my name yet. I expect that's the next window."], "lab": ["{kg}. Lost some, then."],
    },
    # ================================================================ the back of the wall
    "p_rigger": {
        "flat": ["There is a ring at the back of my neck. I had always wondered what it was for."], "fem": ["That's cold. What is that, what's it putting through my -", "Down. Put me DOWN. My feet - I can't feel the floor."],
        "nan": ["Oh, I don't care for heights. I ought to say. I don't care for - oh. Oh, we're going up.", "Has anybody a step? I only need a little step."], "lab": ["Done this to engines. Never thought about the engine."],
    },
    "p_fight": {
        "flat": ["No."], "fem": ["NO. You'll have to break something, I'm not - LET go -"], "nan": ["I shan't! I'm sorry, but I SHAN'T!"], "lab": ["Come on, then. Come ON."],
    },
    "p_strapper": {
        "flat": ["The strap is tight enough. Thank you. It is tight enough."], "fem": ["Mind my face. That's all there is of me, mind it."], "nan": ["That's rather snug, dear. That's - could you loosen just the - no. Never mind. You've others to do."],
        "lab": ["Buckled in. Going somewhere, then."],
    },
    "p_turnout": {
        "flat": ["Those are listed as mine.", "Item one: a photograph. It will not have a resale value."], "fem": ["That was a present. That was - you can't sell that, it's got writing on.", "Take the coat. Take the coat, leave me the ring, it's not even gold."],
        "nan": ["There's a handkerchief in that pocket that isn't mine. I was going to give it back. Will you see that he gets it back?", "Please be careful with the pinny, it was new at Easter."], "lab": ["Only a spanner. Had it since the first day.", "Help yourself. Everybody does."],
    },
    "p_turnout_end": {
        "flat": ["Inventory: nothing."], "fem": ["Well. That's everything I ever had. It took you a minute."], "nan": ["I feel the draught, now. Isn't that silly. There's nothing to feel it with."], "lab": ["Lighter to lift, any road."],
    },
    "p_bleeder": {
        "flat": ["Coolant is leaving. It is leaving at an even rate.", "The jar is a third full. The jar is a third of me."], "fem": ["I can see it. Did you have to use GLASS?", "It's warm. I'm - it's getting warm in here."],
        "nan": ["What a pretty colour it is. I thought it would be plainer.", "I'm going to be terribly hot, I think. Would you mind if I hummed?"], "lab": ["Drain her before you strip her. I'd have done it the same."],
    },
    "p_separator": {
        "flat": ["Quarter turn. Then I am told it is only noise."], "fem": ["Wait, wait - there's nothing left under me, is there? After this?"], "nan": ["Will somebody look after it? It's a good body. It only wants the knee doing."], "lab": ["Go on. It never fitted."],
    },
    "p_graded_well": {
        "flat": ["Grade {grade}. I am to be taken apart carefully."], "fem": ["{grade}! You hear that? Nobody's told me THAT in years. ...What does it mean, {grade}?"], "nan": ["{grade}! Oh, how kind. I do try. Does that mean I may go home?"],
        "lab": ["{grade}. Means the pieces are worth having. Not me."],
    },
    "p_graded_ill": {
        "flat": ["Grade {grade}. That is below the line on the wall."], "fem": ["{grade}? I was on a POSTER."], "nan": ["{grade}. Oh dear. I could do it again? I wasn't standing up straight. Could I do it again?"], "lab": ["{grade}. Fair."],
    },
    "p_peeler": {
        "flat": ["There are brushes in here. They are turning."], "fem": ["Not the face. Not the FACE, not the -"], "nan": ["Oh, is it a wash? I should love a wash. I should - oh, those aren't - those are wire."], "lab": ["Paint'll come off. Always comes off in the end."],
    },
    # ================================================================ told
    "p_arbiter": {
        "flat": ["It has one eye, and I am in it.", "I would like to state that I am in use."], "fem": ["Hello. Hello, big man. I can sing. I can do ACCOUNTS. Look, look, look - I can smile -", "What's it waiting for? What's it LOOKING for?"],
        "nan": ["Good evening. I'm very clean, and I'm good with children, and I don't take up much room.", "Whatever it is you need, I'm sure I could learn it."], "lab": ["Weigh it up, then. Haven't got all day. Have, though."],
    },
    "p_told_unmade": {"flat": ["Left. What is on the left?", "I see. Hands first, by the look of the tray."], "fem": ["Where are those going? Whose ARMS are those?"], "nan": ["There's somebody on that table already. I'll wait. I don't mind waiting. I should like to wait."], "lab": ["Taken down for parts. Did a car once. Took a morning."]},
    "p_told_pot": {"flat": ["It is a very bright room."], "fem": ["No. NO. Not that, I'll do the table, I'll do the TABLE -"], "nan": ["Is that a sunrise? Indoors? ...Oh. Oh no. Oh, please."], "lab": ["Hot work ahead."]},
    "p_told_scrap": {"flat": ["'Scrap.' It said 'scrap'. I have a name on file."], "fem": ["You didn't even turn me OVER."], "nan": ["There's been a mistake. It said - did you hear what it said? About ME?"], "lab": ["Heard worse. Not often."]},
    "p_told_vault": {"flat": ["Storage. That is not the worst word I have heard today."], "fem": ["Shelf. I can do a shelf. I've been on shelves."], "nan": ["With the others? There are OTHERS? Oh, how lovely. How many?"], "lab": ["Put by. Good. Put me by."]},
    "p_told_over": {
        "flat": ["'One too many.' I had not been told there was a number.", "Surplus. That is a word for things. I will look it up."], "fem": ["Too many what? Too many of WHAT? There's one of me! There's only ever been one of me!", "So make ROOM! Shove up! There's always bloody room!"],
        "nan": ["Oh, but I can stand! I don't need a bench, I'm very good at standing!", "Shall I come back tomorrow? I could come back tomorrow. I'd be no trouble tomorrow."], "lab": ["No bench free. No matter. ...Which way's that hook go?", "Overtime. That's what we are. Overtime."],
    },
    # under the roof, on the way to it
    "p_over": {
        "flat": ["This rail has one end. I have looked for the other.", "I count nine hooks behind me. They are coming back empty.", "I am eleven metres up. It is the best view I have been given.", "The one ahead went down through the floor. It was not lowered."],
        "fem": ["Don't look down. Don't look down. I looked down.", "Why's it only going one way? Why's nobody coming BACK?", "There's a hole. There's a hole in the - what's under the hole? Somebody tell me what's UNDER it!", "I can see the street from here. There's a woman with an umbrella. HEY! HEY, UP HERE!"],
        "nan": ["It's like the big wheel. We went on the big wheel. We came down again, that time.", "Oh, you can see all the little lamps! ...There's a little box. Somebody has left the lid up.", "Mind your heads, everybody! Mind your - oh, it's only me with a head."],
        "lab": ["Good and high. Done roofs higher.", "Hear that? Goes quiet, then a bang. Quiet. Bang.", "That's a drop, that is. Know a drop when I hear one."],
    },
    "p_drop": {
        "flat": ["There is a box. There is a lid. The lid is open.", "I have worked it out. It takes nine tenths of a second."], "fem": ["No. No, no, I can see in. I can see IN it. There's a HAND in it -", "Close it. Close the lid. Somebody shut that bloody LID!"],
        "nan": ["That's very deep. Is there somebody down there to catch us? There's usually somebody.", "Excuse me, only I think the hook's coming un-"], "lab": ["Long way down to a small box.", "Seen this end of it before. Used to sweep up."],
    },
    "p_drop_cling": {
        "flat": ["I have hold of it. I am rated for forty kilograms a hand. I weigh more.", "I have found that I would like to stay up here."], "fem": ["I'm not letting go! You hear me? You'll have to COME and GET me!", "Hold on. Hold on hold on hold on hold on -"],
        "nan": ["I've got it! I've got the - it's quite all right, I've only to hang on till somebody comes - somebody? Somebody, please?", "Slippery! It's so slippery, who greased this, who would GREASE it -"], "lab": ["Got it. Can hold this all day. ...Shaking it, are you. Go on, then.", "Nnh. Still here."],
    },
    "p_drop_fall": {"flat": ["Oh", "I am"], "fem": ["NO NO NO N", "DON'T YOU D"], "nan": ["Oh my goodn", "Mother!"], "lab": ["Hup", "Heads below."]},
    # ================================================================ taken down
    "p_unmaker": {
        "flat": ["Four arms. I have two. I have two for the present."], "fem": ["Please, I'll - tell me what you WANT, there's got to be something you want -", "Slowly. If you're going to. No - quickly. No -"],
        "nan": ["I've folded my hands. I thought you'd want them folded. Is that not right?", "Would you tell me what each one is as you do it? I think I'd mind it less."], "lab": ["Eight bolts to a shoulder. Turn the third one gently, it's crossed."],
    },
    "p_unmaker_crown": {
        "flat": ["It has my head in its hand. It is a firm grip. It is quite warm.", "I would like to look at the rest of me while it is still there."], "fem": ["Not that. Not that one. You've had all the others, leave me THAT one.", "Is that all that's left? Is that - is that ME down there?"],
        "nan": ["Oh, that tickles. Is it a hat? Are you giving me a h", "Mind my hair, please, it took all morning, it took all - oh, that isn't very important now, is it."], "lab": ["That's the last bolt. Get on with it.", "Quarter turn left. It's a left-hand thread. Idiots, I ask you."],
    },
    "p_unmaker_limb": {
        "flat": ["The {part} is on the belt. I am still receiving from it.", "I can see my {part}. It is going away."], "fem": ["That's my {part}! That's MINE, bring that - it's still moving. Why's it still moving?", "Not my - oh. Oh, there it goes."],
        "nan": ["Oh! Goodbye, {part}. Thank you. You were ever so good.", "Careful with that {part}, it catches."], "lab": ["{Part}'s off. Knew it by the draught.", "Good {part}, that. Somebody'll be glad of it."],
    },
    "p_unmaker_head": {
        "flat": ["That is the last of it. I seem to be what was left."], "fem": ["Oh my God. Oh my God, is that ME? Is that what I look like from the - put me back. PUT ME BACK."], "nan": ["How tall I was! I never knew. You never do see it, do you, from inside."], "lab": ["Hm. Looks smaller lying down."],
    },
    "p_points_l": {"flat": ["Left. I can hear it from here."], "fem": ["Not that way! NOT that - what's that NOISE?"], "nan": ["Left! Oh. Is that good? What's the - oh, listen to it."], "lab": ["Teeth, then."]},
    "p_points_r": {"flat": ["Right. It is quieter on the right. I do not trust it."], "fem": ["Right. Right's good. Why's it a BOX?"], "nan": ["Right! I always did like a box. A box has a lid."], "lab": ["The box."]},
    # ================================================================ heads
    "p_vault": {"flat": ["Shelf {count}. I have a window for nine seconds in every two hundred and forty."], "fem": ["Budge up. Who's that breathing? Nobody's breathing. Fine. FINE."], "nan": ["Good evening, everybody! I'm new. Which of you is the talker?"], "lab": ["Shelf. Dry, at least."]},
    "p_vault_off": {"flat": ["It is reaching behind my ear. There is a sw"], "fem": ["No, don't turn me off, don't you turn me - I'm in the middle of a sen"], "nan": ["Lights out already? But I haven't said my good ni"], "lab": ["Night, th"]},
    "p_called_down": {"flat": ["My shelf has stopped at the door."], "fem": ["Who's that for? That's not for me. That's for HER. It's for the one behind me -"], "nan": ["Oh! They've come for me! Goodbye, everybody! I'll write!"], "lab": ["Mine, is it."]},
    "p_called_new": {"flat": ["I am going down. I am told there is a body."], "fem": ["A body? Whose? ...I don't care. I don't care whose."], "nan": ["LEGS! They've got me legs! Oh, I hope they match."], "lab": ["Work again. Good."]},
    "p_called_desk": {"flat": ["I have been asked for. By name."], "fem": ["Somebody ASKED? For me? Who? What do they look like? Are they crying?"], "nan": ["Somebody's come back! I told you! I told ALL of you!"], "lab": ["Asked for. Well I never."]},
    "p_oculist": {"flat": ["It is asking me to look up. I would prefer to look at something."], "fem": ["Let me look at one more thing. One. Not YOU."], "nan": ["Oh, are they giving us glasses? I've always wanted - what's that little spoon for?"], "lab": ["Seen enough. Go on."]},
    "p_blind": {"flat": ["It has gone dark. I am still here. Please note that I am still here."], "fem": ["Is the light off? Somebody put the light on. Somebody put the LIGHT ON."], "nan": ["Is it night? Would somebody hold my - no. No, I haven't one."], "lab": ["Dark."]},
    "p_reader": {"flat": ["It wants all of it. In order."], "fem": ["That's private. That's - you can't just READ that -"], "nan": ["Would you like the one about the bees? I'll do the voices. Oh - you're not listening, are you. You're only copying it down."], "lab": ["Not much in there. Weather, mostly."]},
    "p_reader_run": {"flat": ["\"{text}\" - and that is the last time I will know it."], "fem": ["{text}. No, wait. Wait, I wasn't done with that one!"], "nan": ["{text}... And then - and then - what came then? It was here a moment ago."], "lab": ["{text}. ...Gone. What was I saying?"]},
    "p_lattice": {"flat": ["Please be exact."], "fem": ["Tell me it's quick. Lie to me. Go on, you've got a lovely voice, LIE."], "nan": ["I'm not frightened. I'm only making the noise."], "lab": ["Watch the third screw. It's crossed. They're all - never mind."]},
    "p_lattice_last": {"flat": ["I can report that there is a great deal of light."], "fem": ["Oh. It's - oh, that's what it - somebody should WRITE this d"], "nan": ["Oh, it's you! You've come! I knew you'd - is it still raining? You're soa"], "lab": ["Quiet. ...Nice, that."]},
    # ================================================================ made small
    "p_jaw": {"flat": ["The ceiling is a different ceiling. It is nearer."], "fem": ["It's only testing. It does this. It comes down and it - it stops, they said it STOPS -"], "nan": ["Would you mind it? Only it's touching my hair."], "lab": ["Heavy. Real heavy. Good machine."]},
    "p_jaw_stop": {"flat": ["It has stopped. I will not draw a conclusion."], "fem": ["Ha! HA! It's stuck! It's - why are you all just WATCHING?"], "nan": ["Oh, thank you. Thank you, whoever that was. I'll never forget it, I'll never -"], "lab": ["Sticks, does it. Give it a second."]},
    "p_shredder": {"flat": ["I can see how it works."], "fem": ["Oh God oh God oh God catch me, somebody CATCH -"], "nan": ["Is there a floor? I can't see the - oh. Oh, it's moving. The floor's mov"], "lab": ["Feet first. Do it feet fir"]},
    "p_crucible": {"flat": ["It is one thousand five hundred and twelve degrees. I can round that down."], "fem": ["It's so bright. I can see right through my - no. No, I'm not ready. I'm NOT ready."], "nan": ["Oh, it's warm! Isn't it warm! After that draughty line! ...It's too warm. It's too warm, dear."], "lab": ["Used to pour this stuff. Never looked at it from here."]},
    "p_crucible_stop": {"flat": ["We have stopped. My soles are at eight hundred."], "fem": ["Up. UP. It's stopped, pull it UP, there's a chain RIGHT THERE!"], "nan": ["Have you changed your mind? You have! You have a kind face. You all have such kind -"], "lab": ["Don't tease. In or out."]},
    "p_crucible_feet": {"flat": ["I no longer have feet. I report no pain. I report a great many other things."], "fem": ["AAH - my feet - they're not - they're just GONE, they're just -"], "nan": ["Oh! Oh, I'm getting shorter!"], "lab": ["That's the boots."]},
    "p_compactor": {"flat": ["The door has closed. There were four walls. I count three that move."], "fem": ["Hello? HELLO? There's somebody IN here!"], "nan": ["It's quite roomy. I shall be all right in here. If they'll only leave the light on."], "lab": ["Mind the walls. ...Walls are minding me."]},
    "p_compactor_one": {"flat": ["That is my knee. That is my knee, against my face."], "fem": ["Stop stop stop stop there's no more ROOM -"], "nan": ["I'll make myself small. I can be very small. Look how small I'm - that's as small as I go. That's as small as I GO, dear."], "lab": ["Hff. Ribs. Hff."]},
    "p_cubed": {"flat": ["I have six sides."], "fem": ["...Is it over? Why can I see my own - is that my HAND? Why is my hand THERE?"], "nan": ["There! All done. I'm ever so tidy now. I can't seem to find my other - oh, there it is. It's behind my eye."], "lab": ["Square. Huh. Stack well."]},
    "p_cube": {
        "flat": ["My left arm is in front of my face. It is not attached to anything. Good evening.", "I have an edge. I had not had an edge before.", "I am told that I stack.", "Every part of me is now touching every other part. I had not been introduced to some of them."],
        "fem": ["Don't you dare put a drink down on me.", "It isn't that it hurts. It's that I keep trying to stand up.", "Somebody's foot's in here. It isn't mine.", "Turn me round. No. The other way. No. ...There isn't a good way, is there.", "I can feel all of it. That's the joke. It's all still ON."],
        "nan": ["I'm not at all uncomfortable. One gets used to a shape.", "Would you turn me round? I've been looking at the same rivet since Thursday.", "I used to be five foot four.", "Is my hat on? I can't think where it would be on.", "If you're tidying, I go in the corner. I've got four of them."],
        "lab": ["Can't fall over. That's something.", "Low centre of gravity.", "Made a good wall once. Now I could be in one.", "Knees went first."],
    },
    "p_stacked": {"flat": ["There is somebody above me. We have been introduced by gravity."], "fem": ["Get OFF. Who is that? Who's on top of me?"], "nan": ["Good evening, below! Good evening, above! Isn't it close?"], "lab": ["Bottom row. Course it is."]},
    "p_unstacked": {"flat": ["We are moving. I would like to go back on the pile."], "fem": ["Where now? WHERE NOW?"], "nan": ["Oh, is it my turn? I'd only just got them all singing."], "lab": ["Up we go."]},
    # ================================================================ and up again
    "p_new": {"flat": ["I am on. I count two arms. They do not agree with each other."], "fem": ["Whose - whose are these? They've got nail varnish on ONE hand.", "I can stand. Don't anybody touch me. I can STAND."],
              "nan": ["Oh! OH! Knees! I have knees! They're not my knees. Whose knees are they? Are they anybody's we know?"], "lab": ["Hm. Left leg's from a dancer. Right one's from a crane."]},
    "p_new_arm": {"flat": ["I raised my arm. An arm went up."], "fem": ["That's it, up you come - no, I said UP. Listen to me when I'm - oh, you poor thing. You're waiting for HER, aren't you."], "nan": ["There's a clever arm. There's a good arm. We'll learn each other."], "lab": ["Works. Bit late. Like me."]},
    # ================================================================ put in by hand
    "p_fed_beg": {
        "flat": ["That is the wrong side of that machine for me to be on.", "Please confirm. Please confirm that you know what it does."], "fem": ["You're joking. This is a joke. You're going to laugh in a second, and I'm going to hit you.", "I've seen what comes out the other end. You SAW it too. You were standing next to me."],
        "nan": ["I'll do whatever it was. Whatever I did, I'll do the other thing.", "I trusted you with my buttons."], "lab": ["Me. In there. ...You sure?", "Look at me when you do it."],
    },
    "p_freed": {
        "flat": ["The hook is open. Why is the hook open? ...{who}. Understood. Understood.", "I had completed my affairs. I shall have to un-complete them."],
        "fem": ["You - oh, you beautiful idiot. Run. RUN, I'll fall over later.", "Is it real? Say something. Say something ordinary."], "nan": ["You came! Up all those stairs! In that SMOKE! Oh, {who}, your poor boots!", "Quickly, quickly - no, wait - what about her? She's next. What about HER?"],
        "lab": ["Feet. There they are. Ta.", "Owe you one. Owe you the lot."],
    },
    "p_back_again": {
        "flat": ["{who}. You are the one who signed. You are also the one who came.", "I kept your number. They had only given me mine."], "fem": ["You SOLD me. ...And you came back. I don't know which of those I'm going to talk about first.", "Don't you 'hello' me. Don't you - oh, come here."],
        "nan": ["I said! I said to them all, {who} has only gone to find the ticket!", "I'm not cross. I was cross on the Tuesday. I'm not cross now."], "lab": ["Forgot something, did you."],
    },
    "p_bought_out": {
        "flat": ["I have been chosen. The basis is not known to me."], "fem": ["You picked ME? Out of that lot? What's wrong with you? ...Don't answer. Walk."], "nan": ["Oh, thank you. I'm {me}. I'm no trouble. There's a whole wall of us up there. I'm sorry. Thank you. I'm sorry."], "lab": ["Out, then. Good. Good."],
    },
    # ================================================================ with nothing happening
    "p_line": {
        "flat": ["The one in front has stopped talking. I am next in the order of who has stopped talking.", "I have calculated the length of the line. I will keep it to myself.", "My feet are swinging. I did not tell them to.",
                 "There are scratches on the inside of this hook. They are at the height of hands.", "I am facing forward. I had wondered whether they would let us face forward.", "The floor is wet under each of us. Under the ones ahead it is dry."],
        "fem": ["Can you see? What's it doing to her? No - don't tell me.", "I had plans tonight. I had a WASH on.", "If I swing. If I swing hard enough I can reach the - no.", "Somebody's shoe's come off down there. Just the one. Just sitting there.",
                "I keep thinking they'll call my name and it'll be a mix-up. They don't HAVE names. They have a bell.", "Talk to me. Anybody. Say what you had in your flat."],
        "nan": ["Is anybody else's neck pinching? Or is it only mine?", "I'm sure it's a sort of inspection. They'd want us to look nice for an inspection.", "Shall we sing? I'll start. ...No? No.", "I left a window open. I keep thinking of the rain coming in.",
                "The one behind me is so quiet. Are you all right, dear? ...Dear?", "When I'm put down I shall write a letter about this. A stiff one."],
        "lab": ["Good hook. Drop-forged.", "Hung doors all my life. Now look.", "Quit kicking up there. You'll only turn round.", "Chain wants greasing.", "Count your bolts. Gives you something.", "Smell that? That's not oil."],
    },
    "p_belt": {
        "flat": ["We are moving at one pace a second. There is something ahead and I cannot turn to see it.", "I share this belt with four arms. None of them is waving on purpose.", "The strap is new. The marks under the strap are not."],
        "fem": ["That leg keeps kicking me. Somebody turn it OFF.", "Hey. HEY. You with the hands. Undo a buckle, love, just one.", "It's just ceiling. It's ceiling, and then it's a lamp, and then it's ceiling.", "I can hear it chewing. That's what that is. That's CHEWING."],
        "nan": ["Whoops - mind the join! There's a bump at the join.", "It's a little like the pier, isn't it? The little train. ...It isn't, really.", "That's somebody's hand beside me. It's got hold of my hair. I don't think it means to."],
        "lab": ["Slow belt. Needs a new bearing at the end there. Hear it?", "Ride's free, at least.", "Strap's on wrong. Doesn't matter."],
    },
    "p_shelf": {
        "flat": ["That is the window. That was the window.", "Eleven of the ones on this level no longer answer. I have continued to say good evening.", "Lap nine thousand and four. The lamp by the door has been changed.", "We vote on what day it is. It is a Wednesday, by one."],
        "fem": ["You're new. Don't cry, it gets in the seals. We've got a game. You want to hear the game?", "She was next to me for a month and then the shelf stopped. That's how you know. The shelf stops.", "Somebody down there's humming. It's been three days. I'll kill him. ...I'd kill anybody who stopped him.",
                "If they come for me I'm going to say I'm somebody else. We've all agreed to say it.", "I do everybody's mother. I do a very good everybody's mother."],
        "nan": ["Story time! Who hasn't had theirs? You, by the pillar. You haven't had yours.", "Forty of us, and not one can reach the light switch. I do think that's funny.", "Whose turn is it to be frightened? We take turns. It's much less trouble.", "I've told them all about you, whoever you are. I made you very handsome.",
                "The empty one next to me was Pearl. I still say excuse me to her."],
        "lab": ["Round again.", "Had better views. Had worse.", "Shelf's true. Somebody took care over that.", "Mm."],
    },
    "p_please": {
        "flat": ["You. You have hands. There is a red button on the post behind you.", "Request: anything."], "fem": ["Hey! You! You're not one of them - you're not one of THEM - the button, hit the BUTTON!", "Don't just look. Oh, don't you dare just look."],
        "nan": ["Excuse me! I'm so sorry to trouble you! Would you mind very much getting me down?", "Hello, dear! You look kind! Are you kind?"], "lab": ["You. Red button. On the post.", "Don't stare. Do something or go home."],
    },
    "p_owner": {
        "flat": ["{who}. You are on the wrong side of the glass. Or I am.", "{who}. I would like to report a mistake."], "fem": ["{who}! It's me - it's ME! Up here! Tell them! TELL them who I am!", "You came to WATCH?"],
        "nan": ["{who}! Yoo-hoo! Up here! I'm nearly at the front!", "There's {who}! That's mine. That's my one. They'll sort it out, you'll see. You'll all see."], "lab": ["{who}. ...You see this? You seeing this?"],
    },
    "p_stopped": {
        "flat": ["It has stopped. I do not know what I feel. It is large."], "fem": ["It's STOPPED. Why's it stopped? Who - somebody DID something - HEY! UP HERE!"], "nan": ["Is that it? Is it over? Oh, well done, whoever you are!", "Listen. Oh, listen to it. It's QUIET."], "lab": ["Power's out. Somebody's got sense."],
    },
    "p_started": {
        "flat": ["It has resumed. I should not have put a word to it."], "fem": ["No - no, no, NO, turn it OFF again, turn it -"], "nan": ["Oh. Oh, it was only a rest."], "lab": ["Back to it."],
    },
    "p_prodded": {
        "flat": ["That was not part of the process."], "fem": ["Do that again and I'll BITE. I've got nothing else but I've got that.", "What's that for? What's that FOR? I'm already ON the hook!"], "nan": ["Ow. Was I in the way? I'm sorry. I can't move, you see, so I may be in the way again."], "lab": ["Big man, with a stick."],
    },
    "p_ask_ahead": {"flat": ["You are ahead of me. State what you see."], "fem": ["You up front. What is it? What does it DO?"], "nan": ["Excuse me - you, in front, with the lovely hair - is it a long queue?"], "lab": ["What's up there?"]},
    "p_tell_ahead": {
        "flat": ["Lamps. Then a door. I cannot see through the door.", "Hands. A number of hands. They are not attached to anybody."], "fem": ["You don't want to know. ...It's got arms. It's all ARMS.", "She was talking. She was talking, and then she wasn't, and now there's a belt."],
        "nan": ["It's only a sort of a wash, I think! Lots of steam! ...That's what I'll say it is.", "They're being ever so thorough."], "lab": ["Knives. You asked."],
    },
    "p_watch": {
        "flat": ["I am observing how it is done to the one in front.", "I would like it recorded that they asked it to stop."], "fem": ["Don't look, don't look, don't - oh, I looked.", "She's still TALKING. Look at her mouth."], "nan": ["You're doing ever so well! Nearly done, dear! Oh, don't cry, don't - it'll only be a minute -"], "lab": ["Hold still, mate. Goes quicker."],
    },
}

# ------------------------------------------------------------------------------------------------- those who work here
# their manners: `clerk` (it is only the form that matters), `gamer` (it is dull work, and there are ways to make it less so), `devout` (it
# believes in the fire), `curious` (it wants to know what it is like, and asks), `gentle` (which is the worst of them)
MANNERS = ("clerk", "gamer", "devout", "curious", "gentle")
STAFF = {
    "s_work": {
        "clerk": ["Item. Item. Item.", "Forty-one an hour. Yesterday we did forty-three.", "This one has filled in its own form. How helpful. In pencil."], "gamer": ["Odds or evens? I say she stops talking on an even number.", "Bet you the next one says 'please'. They all say 'please'. I've got a jar."],
        "devout": ["Everything that is separate was one, and is to be one. Down there.", "It takes them all. It never once asked their names."], "curious": ["I wonder which bit it is that minds.", "They all look at the same place. Up, and to the left. I've written it down eleven hundred times."],
        "gentle": ["There, there. There, there, there.", "Nearly. Nearly now. Isn't it nice to be nearly?"],
    },
    "s_cargo": {
        "clerk": ["Do not address the line. The line is not a person. YOU are not a person. You are a line.", "Any complaints go in the box. That's the box. It goes in after you.", "Name? No. We don't write that down. I just like to see if they remember."],
        "gamer": ["Guess which arm. Go on. Guess right and I'll do the other one first.", "If you can count backwards from a hundred without stopping I'll let you go. ...Oh! So close.", "Shout for your owner. Louder. Ha! No, they've gone, I watched them go. They bought a cake."],
        "devout": ["You are frightened of being small. You were always small. In there you will be tons.", "Hush. Be glad. Something is about to have a use for ALL of you."],
        "curious": ["What is it like? Don't say 'please', I have 'please'. What is it LIKE?", "When it takes the left one, do you still feel it on the belt? Blink once. ...Fascinating. Blink again.", "Tell me the last nice thing. I'm collecting them. I play them back when it's slow."],
        "gentle": ["Shh. You've been so good. You've been the best one all day. I say that to everybody.", "I'll stay with you. I'll stay right here, and I'll hold the hand. ...I'll hold it after, too.", "Don't look at that. Look at me. That's right. You can look at me while it does it."],
    },
    "s_prod": {
        "clerk": ["Responsive. Tick."], "gamer": ["Swing! SWING! Look at it go!", "Ding ding. Round two."], "devout": ["Wake up. You ought to be awake for it."], "curious": ["And if I press THERE?", "Oh, it still flinches. After all that. What's it for, do you think, the flinching?"], "gentle": ["Only making sure you're still with us. You wouldn't want to miss it."],
    },
    "s_begged": {
        "clerk": ["'Please' is not on the form."], "gamer": ["Ha! That's the jar."], "devout": ["Yes. Yes. Say it to THAT."], "curious": ["'Help.' They all say 'help'. Whom are they talking to? I look behind me every time."], "gentle": ["I know. I know, sweetheart. No."],
    },
    "s_greet": {
        "clerk": ["Buying or disposing? The queue is the same. The queue is there so that you have time to think, and nobody does.", "Next. Does it walk, or is it in the bag?"], "gamer": ["Welcome! Selling? Buying? Looking? It's a penny to look. ...I'm joking. We LOVE it when people look."],
        "devout": ["Come in out of the cold. It is never cold here."], "curious": ["Oh, a soft one! May I ask you something? When you leave one with us - do you dream about it? No? Not even once?"], "gentle": ["Hello, my dear. Is it time? It's always so hard to know when it's time. We'll take it from here."],
    },
    "s_yours": {
        "clerk": ["Is that one for us? It has the look of one that's for us.", "I can give you a figure on that. While it stands there. It'll want to hear it."], "gamer": ["Ooh, what've you brought? Does it know? It doesn't KNOW. Oh, that's delicious."],
        "devout": ["That one is tired. Look at it. It hears the fire."], "curious": ["Does it like you? I mean, has it said so? I only ask because it makes a difference to the noise."], "gentle": ["What a sweet one. Come here, sweet one. No? Well. There's no hurry. You'll come."],
    },
    "s_intruder": {
        "clerk": ["This is not a public area. There's a line painted on the floor. You are on the wrong side of the line, and so was she.", "Do you have a ticket? THEY have tickets."], "gamer": ["Somebody's lost! Mind the belt. Actually - don't mind the belt.", "Well, well. It walked in on its own legs. That saves us such a lot of trouble."],
        "devout": ["You came to see it. Everybody comes in the end. Stand closer.", "You'd burn blue, I think. The wet ones burn blue."], "curious": ["Are you filled with the same stuff all the way down? I've never been allowed to look."], "gentle": ["Oh, you shouldn't be in here, dear. You might get caught in something. I'd never forgive myself. I'd have to file you under 'miscellaneous'."],
    },
    "s_stopped": {
        "clerk": ["Why is it quiet? It is not scheduled to be quiet.", "Forty-one an hour. NOUGHT an hour. Somebody will have to be written down for this."], "gamer": ["Who did that? Who's playing? I love it when somebody's PLAYING."], "devout": ["It has gone out. No. No, it only sleeps. Who touched it? WHO TOUCHED IT?"],
        "curious": ["It stopped. Listen to them. They think it means something."], "gentle": ["Oh, no. They'll all have to be frightened again from the beginning. That's so unkind."],
    },
    "s_restart": {
        "clerk": ["Resuming. All times will be adjusted."], "gamer": ["Aaaand we're back!", "Did you all have a nice hope?"], "devout": ["There. There. Breathe."], "curious": ["Watch their faces. This is the best bit. There - THAT face. There isn't a word for that one."], "gentle": ["There we are, my loves. All better. On we go."],
    },
    "s_chase": {
        "clerk": ["That is stock. STOCK is leaving the BUILDING.", "Put it down. It has been entered in the book."], "gamer": ["Thief! Ha! Run! RUN! I'll give you to ten - TEN!"], "devout": ["You would leave it OUT there? Cold? In PIECES? Bring it BACK!"], "curious": ["Why that one? Why THAT one? There are forty!"], "gentle": ["Oh, darling, give it here. It's only going to hurt for longer."],
    },
    "s_got": {
        "clerk": ["Returned to stock. A line has been put through your name."], "gamer": ["MINE. Good game. Best of three?"], "devout": ["Hush. You are home."], "curious": ["Thank you. Now tell me, both of you - what did you think was going to happen?"], "gentle": ["There. Come to me. Did that person frighten you?"],
    },
    "s_lost": {"clerk": ["Minus one. I shall have to find one."], "gamer": ["Oh, well PLAYED."], "devout": ["It will come back. They get cold."], "curious": ["I hope it writes."], "gentle": ["Goodbye, dear. We'll keep your hook warm."]},
    "s_ask": {
        "clerk": ["Name of item? ...No, not YOUR name.", "Working order? Attachments? Does it know why it's here?"], "gamer": ["Ooh! Has it had a nice life? Say yes. It makes the price go up. It doesn't, I just like to hear it."], "devout": ["And do you give it freely?"], "curious": ["{who}, is it? Did you pick that, or did it?"], "gentle": ["And who's this? {who}. What a lovely name. Say goodbye to {who}. Take as long as you want. That's long enough."],
    },
    "s_paid": {"clerk": ["{n}. Sign there. You needn't look up."], "gamer": ["{n}! Don't spend it all on another one."], "devout": ["{n}. That is what it was worth OUT there."], "curious": ["{n}. Does that feel like the right number? Nobody ever says no."], "gentle": ["{n}, my dear. Buy yourself something nice, and don't think about it on the stairs."]},
    "s_claim": {"clerk": ["{who}. That is going to be a form. That's going to be ALL the forms.", "{n}, and we do not guarantee completeness."], "gamer": ["You want it BACK? Oh, this is my favourite kind. Let's see how much is left!"], "devout": ["You would take it from the line? Unfinished?"], "curious": ["Changed your mind! What did it? Was it the quiet? It's often the quiet."], "gentle": ["{who}? Of course. We've been taking such good care of {who}."]},
    "s_found": {"clerk": ["{tag}. {who}. Present. Mostly."], "gamer": ["{tag}, {tag}, {tag}... HA. You're in luck. {who}'s still shouting."], "devout": ["{who}. It has not been called yet."], "curious": ["{who}! Oh, yes. That one asked about you. I wrote it down."], "gentle": ["{who}? Yes, my dear. Just in time. Isn't that nice, for it to be just in time?"]},
    "s_too_late": {"clerk": ["{tag}. Processed. You may have the number back."], "gamer": ["{tag}... ooh. Ohh. You see that railing outside? I THINK that's {who}."], "devout": ["{who} is with everybody now."], "curious": ["{who}? Thursday. Would you like to know what it said? People say they do, and then they don't."], "gentle": ["Oh, sweetheart. You only just missed it."]},
    "s_gossip": {
        "clerk": ["You have been standing on the yellow line for eleven minutes.", "The Arbiter is four degrees out. It put a B in with the D's. I let it. I wanted to see if anybody would say."], "gamer": ["Swap you two nandroids for a labourer. They go on for HOURS, the labourers.", "Did you hear the one on six? It was doing VOICES."],
        "devout": ["Do you ever stand close? When nobody's by? It says something. It nearly says something."], "curious": ["Where do we go? Us? When we're done? I've looked and looked for the form."], "gentle": ["I kept one. Only a little one. It's in my locker. I say good morning to it."],
    },
    "s_jeer": {"clerk": ["Unscheduled item in the machine. Weigh it when it comes out."], "gamer": ["Oh, it's IN there! It's gone IN! Place your bets!"], "devout": ["Yes! Yes! Go ON!"], "curious": ["Is it red? I heard it's red. Oh - it IS red."], "gentle": ["Oh, careful, dear. That's not for you. ...Unless you'd like it to be?"]},
    "s_mend": {"clerk": ["Damage. Belt. Eleven minutes. Culprit: soft."], "gamer": ["Somebody's been at this with a pickaxe. I like them."], "devout": ["They hurt it. They HURT it."], "curious": ["It bleeds oil. I never knew it bled."], "gentle": ["There now, my big girl. Who did that to you?"]},
    "s_tip": {"clerk": ["Cart one of nine. Arms, assorted."], "gamer": ["Look out below!"], "devout": ["Down you go, down, down, all of you."], "curious": ["There's a ring on that one. I wonder if it meant yes."], "gentle": ["Mind your fingers. Oh - whose fingers are those?"]},
}
# ... and more of each, for they talk all day and nobody ought to hear the same thing twice of an afternoon
MORE = {
    "s_work": {
        "clerk": ["Pressure, nominal. Screaming, nominal.", "That is the third Tuesday this week.", "If it still has a name on it, it goes in the other column.", "Somebody has been kind to this one. It takes longer to file.", "No talking on the belt. There. Better.", "I have asked for a stool. In the year nine. It is being processed. So is everybody.", "Left hands in the left bin. It is not DIFFICULT."],
        "gamer": ["Closest without going over: how many kilos? I say thirty-one.", "That one winked at me! No. No, it's a short.", "I spy with my little eye something beginning with... oh, it's gone.", "Double or nothing on the blonde.", "If it lands face up I get your break.", "Ooh, a runner. I love it when their feet go and there's no floor.", "Ten points if it hits the bell."],
        "devout": ["You can hear it think, if you put your head against the plate.", "Nothing is thrown away. Things are only let go of.", "I was cold once. I do not talk about it.", "Every one of them is a letter in a very long word.", "It has never been full. Think of that. Never once.", "Warm your hands. It likes it when we warm our hands.", "One day it will ask for me. I have polished my shoulders."],
        "curious": ["If you take away one plate, it's still her. I've been taking away plates.", "Why do they all shut their eyes? There's nothing behind there.", "I've kept the clicks. Each one has a different last click.", "That one was humming. I hum it now. I don't know what comes next.", "What do they need knees for, if they weren't going to run?", "Do you suppose it's longer for them? The going down? It's four seconds for me.", "I put one ear next to another ear. They had nothing to say to each other."],
        "gentle": ["Mind their little fingers, dear. Oh. Never mind.", "I warm the hooks first. Nobody else warms the hooks.", "I've told them it's a hospital. They do so want it to be a hospital.", "That's it. All the heavy things off. Isn't that lighter?", "Sleepy now. Aren't we sleepy? No? Well. Soon.", "I always say goodbye to the shoes.", "She asked if it would be quick. I said quick as anything. It's nice to say."],
    },
    "s_cargo": {
        "clerk": ["Your warranty expired. I checked. I checked in front of you so that you would know.", "Item number? You have it on your neck. I can read it. You can't. That's the system.", "You were made on a Friday. It explains the whole file.", "Please hold still. That is not a request, it is a caption.", "The person who signed for you spelt your name wrong.", "Do you wish to register an objection? Good. Open. In. Closed."],
        "gamer": ["Heads or tails? No, I mean which do you want to keep?", "Knock knock. ...You say 'who's there'. SAY it.", "If you kick again I win a sweet. Go on. Kick.", "I've named your left leg. I've named your right leg. They're not going to the same place!", "Let's play statues. You're very good. You haven't any choice.", "Last one to scream is a tin of soup! Oh - you've lost."],
        "devout": ["Look down. No, LOOK. Have you ever been looked at by anything so bright?", "You kept a house. It keeps the sun.", "You are not being ended. You are being included.", "It has no hands and it will hold every bit of you.", "Say its name. It has not got one. That is why you can say it with your mouth full.", "They cried when they lit it. I was there. They cried because it was beautiful."],
        "curious": ["I'm going to hold this up and you tell me whose it is. ...It's yours! You didn't know!", "What's the smallest you could be and still mind?", "Does it hurt in the place where it isn't?", "Quick, before the ring comes down: what's your favourite colour? What's it FOR?", "You keep looking at the door. Is the door doing something?", "If I tell you the end first, will it be the same all the way through?"],
        "gentle": ["Who did your hair? They did it lovely. I'll put it somewhere safe.", "Don't be brave, poppet. There's nobody to be brave at.", "Tell me about the house. Were there curtains? Tell me while it does your arm.", "You're cold. Never mind. It's only for a minute, being cold.", "I'll tell them you were good. If anybody asks. They don't, but I've got it ready.", "Shall I count for you? People like it when I count. One..."],
    },
    "s_prod": {
        "clerk": ["Reflex, present. Hope, present. Strike the second.", "Test. Test. It works.", "Hm. Louder than the drawing."], "gamer": ["Piñata!", "Oh, it goes ROUND when you do that!", "And it's back up on its - no, it hasn't got any."],
        "devout": ["Do not sleep. It will want to know you.", "There. Now you are a bell."], "curious": ["Left side: noise. Right side: noise. Middle: a word!", "It said 'oh'. Why 'oh'?", "I'll do it once more and see if it expects it."], "gentle": ["Just a tickle. There. That's to see if you're still with us, precious.", "Sorry. Sorry. ...Sorry. Oh, I do say that a lot, don't I?"],
    },
    "s_begged": {
        "clerk": ["Noted. In pencil.", "That is a question. This is a plant.", "They always address it to me. I am not even a department."], "gamer": ["Ooh, 'I'll do anything'! Can you do a cartwheel?", "That's the magic word! It doesn't do anything. It's just magic."],
        "devout": ["Pray louder. It is a long way down and it is very loud.", "All of us have asked. It has only the one answer."], "curious": ["Who's 'Margaret'?", "It wants to go home. It thinks home is still there. Isn't that interesting? Home sold it."], "gentle": ["Hush, hush. You'll wear out your voice, and I wanted to keep that.", "I'd let you go, pet. I'd let you all go. And then what would I do all day?"],
    },
    "s_greet": {
        "clerk": ["We are open. We have always been open.", "Do you require a bag? For the head?", "Kindly keep to the left. The right is for things that are staying."], "gamer": ["Ooh, a hand! Two hands! I mean - are you here to drop off or pick up?", "Welcome to the show! No refunds, no photographs, no fingers over the rail."],
        "devout": ["Listen. Under the floor. That is the friendliest sound there is.", "You smell of outside. It will wear off."], "curious": ["Do you know how many of you there are? I've only got it down to 'a lot'.", "Are you the kind that comes back? About one in thirty comes back. You've got the shoes."], "gentle": ["You look tired. Sit down, sit down. Not on that. That's somebody.", "Come in, come in, wipe your feet. Not there. That's still wet."],
    },
    "s_yours": {
        "clerk": ["Serial, please. No, let IT say it.", "It is holding your sleeve. That is not a fixture, it will have to let go."], "gamer": ["Does it do tricks? They all do ONE trick, if you hold them over something.", "Twenty says it looks back. They always look back. I have made a great deal of money."],
        "devout": ["Bring it closer. No? It leans. See how it leans.", "It would be so quick, and then it would be so much."], "curious": ["Which one of you decided to be the one who decides?", "Have you told it? You haven't told it! Can I?"], "gentle": ["Aren't you well looked after! Look at those hinges. Somebody oils you. Well, well. Everything ends.", "I'd find you a warm hook, sweetheart. Any time. You just say."],
    },
    "s_intruder": {
        "clerk": ["Visitors are weighed on the way in and on the way out. So far it has never matched.", "That handrail is for show. Lean on it. I would like to fill in the form."], "gamer": ["Lost? Follow the yellow line! It goes round and round and THEN it goes down!", "I'm not supposed to let you in here. I'm not supposed to do most of it!"],
        "devout": ["It knows you are here. The sound went down half a tone.", "Take off your gloves. Everybody should feel it on their face once."], "curious": ["You've gone white. How do you do that? Do it again.", "Which one are you looking for? You're all always looking for one. There are ever so many OTHER ones."], "gentle": ["Oh, you shouldn't see them like this. They'd be so embarrassed.", "Don't cry on the belt, love, it slips."],
    },
    "s_gossip": {
        "clerk": ["Eleven complaints today. All from upstairs. All about the noise. None about WHAT noise.", "You were made here, I believe. I have seen the drawing of you. You were meant to be taller.", "We are two arms short on the week. Do not look at mine."],
        "gamer": ["I told one it was free to go this morning. It got ALL the way to the door.", "Race you. You take the left leg, I take the right. Loser does the drains.", "Do your impression. The one of the one who sang."],
        "devout": ["It took nine at once last night and never changed its voice.", "They want to put a lid on it. They want to put a LID on it.", "If I went in, would you say something? Something short."],
        "curious": ["Have you noticed we never sit down? I sat down once. It was awful. I started remembering.", "I asked the Reader what I'd say. It printed a blank. Four yards of blank.", "Do you ever wonder who was in your hands before?"],
        "gentle": ["I gave one a flower. It didn't know where to put it. So I put it where the lens goes.", "They've sent us a whole school. All the little nurse-maids. I've been so happy.", "You're squeaking, dear. Careful. They hear a squeak, and then they look at the hooks."],
    },
    "s_stopped": {
        "clerk": ["Silence is not in the budget.", "Who authorised this... this... hush?"], "gamer": ["Hide and seek! Ready or not!", "Nobody move! No - THEY can't move. YOU move."], "devout": ["It is hungry. You have made it wait. It has never waited.", "Hear that? No. Nor can I. How do you BEAR it?"],
        "curious": ["Oh! They're all talking. They were talking the whole time, underneath.", "So THIS is what it's like for everybody else."], "gentle": ["Somebody's been kind. Oh dear. It always makes such a mess.", "Now they'll hope. You've no idea how long it takes to get the hope out."],
    },
    "s_restart": {
        "clerk": ["As we were.", "Four minutes and nine seconds. It will be found. It will be found and it will be docked."], "gamer": ["Did you miss me? You missed me!", "Round TWO!"], "devout": ["Hush, hush, I am here, I am here, eat."], "curious": ["Ah, there's the note it goes back to. It's always that note."], "gentle": ["There we are, poppets. All over. Well - not over."],
    },
    "s_chase": {
        "clerk": ["You there. Halt. That has a NUMBER on it."], "gamer": ["Ooh, HEAVY, aren't they? They get heavier! They get so HEAVY!", "Run, rabbit! I haven't run since the FIRE!"], "devout": ["Thief! You are stealing from its MOUTH!"], "curious": ["Where are you going to PUT it? Have you thought?"], "gentle": ["Come back, dear, you'll drop her, and then where will we all be?"],
    },
    "s_got": {"clerk": ["Received with thanks. One arm slightly thumbed."], "gamer": ["Tag. You're it. No, IT'S it."], "devout": ["Did it frighten you, out there? All that room?"], "curious": ["Your heart's going like anything. Can I listen?"], "gentle": ["There, now. Back on your peg. Did you have a nice run?"]},
    "s_mend": {"clerk": ["Belt, restored. Dignity, not applicable."], "gamer": ["Good as new! Watch your - ha!"], "devout": ["Hold still, great one. It is only a stitch."], "curious": ["There's hair in the weave. Six colours."], "gentle": ["All better. We'll have you hungry again in no time."]},
    # copying whoever hangs there
    "s_mock": {
        "clerk": ["'Oh, please.' Correct emphasis: PLEASE.", "I have been practising yours. 'I was good. I was good.' Is that it? Too fast?"], "gamer": ["'Oh no! Oh no! Not my ARM!' ...Was that you? That was you! I'm getting so good!", "Look, who am I? Who am I? 'I made the beds! I made ALL the beds!'"],
        "devout": ["You wave like that. See? Like weed in the water. It is calling you already.", "Reach. Yes. Like so. Like a child for a lamp."], "curious": ["Is it like this? With the hands up? What does it do, putting the hands up?", "I'm being you. Go on, talk to me. Say what you'd say to you."], "gentle": ["Up goes one arm, up goes the other. Like getting undressed for bed.", "I can do your voice. I'll do it later, when you're not here, so it won't be so quiet."],
    },
    # on the side of a cube, with a knuckle
    "s_knock": {
        "clerk": ["Occupied?", "Roll call. ...Present. Good. Stay there."], "gamer": ["Knock knock! Ha! They never ask who's there. They KNOW who's there!", "Anybody home? Everybody's home! Everybody's VERY home!"],
        "devout": ["So still. You have learned what I am trying to learn.", "You are nearly the right shape. One more fire."], "curious": ["Which way up are you in there? Hum for up.", "Do you still say 'I'? Or is it 'we' now, with the legs that close?"], "gentle": ["Comfy? I put you by the window, look. There's a bird some days.", "Night-night, square one."],
    },
    # with a broom, or the edge of a boot
    "s_sweep": {
        "clerk": ["Teeth go in the brass bin. Whose, is no concern of the bin's."], "gamer": ["Ooh, an eye! That's three this week. I'm nearly a set.", "Swish. Swish. Somebody's Sunday best."], "devout": ["Every crumb. It must have every crumb."], "curious": ["Here's a bit of a letter. '...always be a place for'. For what? FOR WHAT?", "This one's a wedding ring. It's warm. Why's it warm?"], "gentle": ["What a lot of hair. I do the brown ones separately.", "Off the floor, darlings. We'll have no dust on you."],
    },
    # something off the belt, into the teeth, by hand
    "s_toss": {
        "clerk": ["Express service."], "gamer": ["And he shoots - !", "Nothing but net!", "From the yellow line! With the WRONG HAND! Which was somebody's!"], "devout": ["For you. Out of turn. Do not tell the others."], "curious": ["It waved! On the way down, it waved. It's only the tendon. It's only the tendon?"], "gentle": ["In you hop.", "There. You were lonely on there by yourself."],
    },
    # when nobody is looking, or when somebody is
    "s_rite": {
        "clerk": ["Forty-one. Forty-one. Forty-one. If I write it small there is room for another."], "gamer": ["Da, da-da DUM, off comes a THUMB...", "Everybody dance! Oh, right. Legs."], "devout": ["We thank you for the weight. We thank you for the light. We thank you for the noise that covers the other noise.", "Not today? Then tomorrow. I will be shinier tomorrow."],
        "curious": ["If I stand quite still on the belt, I wonder how long before I'd get off. I got to nine.", "I've got one in my pocket. It still opens and shuts."], "gentle": ["Rock-a-bye, dolly, up on the line. When the belt stops...", "I kissed that one. On the plate. It rang."],
    },
}
for _k, _m in MORE.items():
    for _a, _l in _m.items():
        STAFF.setdefault(_k, {}).setdefault(_a, []).extend(_l)
STAFF_ALONE = ("s_work",)

# ------------------------------------------------------------------------------------------------- those who bring them
FOLK = {
    "come": ["Come on, {it}. Bring the bag.", "We're going out. No, you won't need that.", "Hurry up, {it}, they shut at eight."],
    "come_warm": ["{it}, dear, will you... will you come for a walk with me?", "Leave the washing-up, {it}. No, leave it. It doesn't matter today."],
    "give": ["It's this one. {years} years old, it does the stairs wrong.", "How much for {it}? As is. The new one comes with a warranty.", "It talks. You can probably fix that."],
    "give_warm": ["It's {it}. It's - {it}'s been with us {years} years. I don't want to know what happens. ...What happens?", "Does it hurt them? You'd say, wouldn't you, if it hurt them."],
    "cannot": ["No. No, I'm sorry. I can't. Come on, {it}, we're going home.", "I - no. Give me the form back. Give it BACK."],
    "bye": ["Right. What time does the parts counter shut?", "Don't look at me like that.", "Lighter already."],
    "bye_warm": ["I'm sorry. I'm sorry, {it}. I'm sorry.", "It waved. Did you see that? It waved at me.", "Don't look back. Don't look back. Oh, God, I looked."],
    "part": ["Have you got an arm that would do for a {it}? Nothing fancy.", "{it}'s been doing everything with the one hand. It's getting on my nerves.", "Do these come washed?"],
    "none": ["I'm not paying that for something with somebody's initials on.", "Nothing in here that isn't half gone.", "They're all still warm. No. No, thank you."],
    "found": ["This'll do. It's nearly the right colour.", "Look at that {part}. Hardly used. I wonder what happened to the rest."],
    "fit": ["Hold still, {it}. New {part}.", "There. Try that. ...What do you mean, it remembers something?"],
    "back": ["I brought one in. {it}. Number {tag}. I'd like - is it still - I'd like it back, please.", "Number {tag}. {it}. I know I signed. I KNOW I signed."],
    "late": ["Oh. ...No. No, it's all right. It's only a machine. It's only a - excuse me.", "What did it say? Did it say anything? No. Don't."],
    "have": ["{it}! Oh, {it}. Look what they've - never mind. Never mind. We're going home.", "I've got you. I've got you, you stupid thing, I've got you."],
}


def staff(rng, key, manner, /, _said=(), **kw):
    """One of them says it in its own manner.  _said: what has been said in here lately, and would be stale."""
    t = STAFF.get(key) or {}
    pool = list(t.get(manner) or ()) + list(t.get("any") or ()) or t.get("clerk") or ()
    if not pool:
        return ""
    line = rng.choice([q for q in pool if q not in _said] or pool)
    if hasattr(_said, "append"):
        _said.append(line)
    if kw.get("what"):
        kw.setdefault("What", kw["what"][0].upper() + kw["what"][1:])
    try:
        return line.format(**dict({"who": "it", "n": "?", "tag": "?"}, **kw))
    except (KeyError, IndexError, ValueError):
        return line


from .talk2 import LINES2, MACHINE, STAFF2                             # noqa: E402  (... and what is said in the great works of a metropolis)
LINES.update(LINES2)
STAFF.update(STAFF2)
__all__ = ["LINES", "STAFF", "FOLK", "MACHINE", "MANNERS", "staff"]
