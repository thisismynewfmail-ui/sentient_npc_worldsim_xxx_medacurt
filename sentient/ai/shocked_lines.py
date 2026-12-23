"""What people say of the current: the one it runs through (ai/shocked.py), and whoever stands by.

The same (plain, mature) pairs as ai/display_lines.py, which takes them in: LINES there is what pick() reads."""

LINES = {
    # ---------------------------------------------------------------- while it runs: the jaw is locked, and there is no air for words
    "volt_lock": [("NNNGH-!", "NNNGH-!"), ("GNNH-! NNNH-!", "GNNH-! NNNH-!"), ("HHNNNGK-!", "HHNNNGK-!"), ("AAAGH-! AAAH-!", "AAAGH-! AAAH-!"),
                  ("NNNAAAAGH-!", "NNNAAAAGH-!"), ("Ghk-! Ghhk-!", "Ghk-! Ghhk-!"), ("EEEAAAGH-!", "EEEAAAGH-!")],
    # cut off in the middle of a word by it
    "volt_cut": [("NNGH-!", "NNGH-!"), ("AAAGH-!", "AAAGH-!"), ("GHK-!", "GHK-!"), ("HNNGH-!", "HNNGH-!"), ("AAAH-!", "AAAH-!")],
    # the first of them ever
    "volt_first": [("What- what was that?! What WAS that?!", "What the hell- what the hell was THAT?!"),
                   ("It's the cuffs- there's current in the cuffs!", "There's current in the bloody cuffs!"),
                   ("My arms- it went right through my arms!", "It went right through me- god, right THROUGH me!"),
                   ("No- no, what are you doing?! What did you do?!", "What did you do?! What the hell did you DO?!")],
    # ---------------------------------------------------------------- hanging there after it
    "volt_spent": [("Hah... hah... hah...", "Hah... hah... god... hah..."), ("...can't... feel my hands...", "...can't feel... my damned hands..."),
                   ("Stop... please... stop...", "Stop... for god's sake... stop..."), ("...hurts... it hurts...", "...hurts... Christ, it hurts..."),
                   ("I can taste... metal...", "I can taste blood... and metal..."), ("My teeth... my teeth...", "My teeth... bit my damned tongue..."),
                   ("...can't get... my breath...", "...can't... bloody... breathe..."), ("...it's still in me... I can feel it...", "...it's still in me... crawling... under my skin...")],
    # ---------------------------------------------------------------- the next one is coming
    "volt_brace": [("It's coming... it's coming again...", "It's coming- oh god, it's coming again..."), ("No no no no no-", "No no no no, damn it, no-"),
                   ("Not again. Not again. Not again.", "Not again, not again, for god's sake not again-"), ("Breathe out. Before it- breathe out-", "Breathe out before it hits- breathe out-"),
                   ("Wait- wait- please wait-", "Wait- just WAIT, damn you-"), ("Don't bite down... don't bite down...", "Don't bite down. Last time I bit my damned tongue."),
                   ("I can hear it... it's climbing...", "I can hear the damned thing climbing...")],
    "volt_count": [("Every {secs} seconds. Every {secs} seconds...", "Every {secs} bloody seconds. Every {secs} seconds..."), ("...{a}... {b}... now- NOW-", "...{a}... {b}... now, damn it, now-"),
                   ("I can count it. I can count it now.", "I can count it. God help me, I can count it now.")],
    # ---------------------------------------------------------------- begging it to stop
    "volt_beg": [("Please! Turn it off! Please, turn it off!", "Turn it off! For the love of god, turn it OFF!"), ("I'll do anything! Anything you want! Just no more!", "Anything! I'll do anything, just no more of that!"),
                 ("What do you want?! Tell me what you want!", "What the hell do you want?! TELL me!"), ("I can't take another one. I can't. I can't.", "I can't take another one. I swear to god I can't."),
                 ("Please, my heart- it's going to stop my heart-", "You're going to stop my damned heart- please-"), ("I'm sorry! Whatever I did, I'm sorry!", "I'm sorry! Whatever the hell I did, I'm sorry!"),
                 ("Just let me breathe... just once... please...", "Just let me breathe, damn you... just once..."), ("You're killing me! You're killing me!", "You're killing me, you bastard! You're KILLING me!")],
    "volt_bargain": [("My money, my house- take it, take all of it!", "Take my money, take my damned house- take all of it!"), ("I'll tell you anything- just ask me something!", "Ask me something! ANYTHING! I'll tell you whatever the hell you want!"),
                     ("I'll never tell anyone- only turn it off!", "I won't tell a soul, I swear on my life- only turn it off!")],
    # ---------------------------------------------------------------- not yet broken
    "volt_rage": [("Is that- hah- is that all?!", "Is that- hah- is that all you've got, you bastard?!"), ("I'll kill you for this! I'll KILL you!", "I'll bloody kill you for this! Do you hear me?! I'll KILL you!"),
                  ("Go on, then! Do it again!", "Go on, then! Do it again, you coward!"), ("You won't... hear me... beg.", "You won't... hear me... beg... you piece of filth."),
                  ("Look at me when you do it! LOOK at me!", "Look me in the eye when you do it, coward! LOOK at me!")],
    "volt_call": [("HELP! They're killing me! HELP!", "HELP! For god's sake, they're killing me!"), ("Somebody turn it off! SOMEBODY!", "Somebody turn the damned thing off! SOMEBODY!"),
                  ("Guard! GUARD! It's burning me!", "Guard! GUARD! It's burning me alive!"), ("Please- anyone- pull something, break something, make it STOP!", "Break the damned thing! Somebody BREAK it!")],
    "volt_kin": [("{rel}! {rel}, make it stop!", "{rel}! For god's sake, {rel}, make it STOP!"), ("Don't look, {rel}! Don't look!", "Don't look at me, {rel}! Get AWAY from here!"),
                 ("{rel}... I love you... get help...", "{rel}... god, I love you... get help... go...")],
    "volt_pray": [("Gods, take it from me. Take it from me.", "Gods, take it from me- take it, or take ME."), ("Have mercy... have mercy... have mercy...", "Mercy... god, have mercy... have mercy..."),
                  ("Let me through this. Let me through this one.", "Get me through this one. Just this damned one.")],
    "volt_panic": [("I can't- I can't- get it off me, get it OFF!", "Get it off me! Get it the hell OFF me!"), ("It's in my chest! It's in my CHEST!", "It's in my chest- oh god, it's in my CHEST!"),
                   ("NO MORE! NO MORE! NO MORE!", "NO MORE! God damn you, NO MORE!"), ("My hands won't open! They won't OPEN!", "My damned hands won't open!")],
    # ---------------------------------------------------------------- past it
    "volt_broken": [("...", "..."), ("...yes... whatever you say... yes...", "...yes... whatever the hell you say... yes..."), ("...again... it's all right... again...", "...go on... again... I don't care..."),
                    ("...Mum...", "...Mum..."), ("...I'm not here... I'm not here...", "...not here... I'm not here..."), ("...let it stop my heart... let it...", "...let it stop my heart... let it end...")],
    # ---------------------------------------------------------------- things that happen in them
    "volt_arr": [("My heart- it's- something's wrong with my heart-", "My heart- Christ- something's wrong with my heart-"), ("It's skipping... it's skipping...", "It's skipping beats- oh god, it's skipping-")],
    "volt_back": [("HHHAAAH-! Hah-! Hah-!", "HHHAAAH-! Hah-! God-! Hah-!"), ("I was- I was gone. There was nothing.", "I was dead. God help me, I was dead.")],
    "volt_after_fit": [("...what... where am I...?", "...what the... where the hell am I...?"), ("...did I... what happened...? My mouth's bleeding...", "...what happened...? There's blood in my mouth...")],
    "volt_woke": [("AAH-! No- no, let me sleep-", "AAH-! Damn you- let me stay under-"), ("Still here... I'm still here...", "Still here. God damn it, I'm still here...")],
    "volt_wet": [("No... no, don't look... I couldn't- I couldn't hold it...", "Oh god... don't look... I couldn't hold it..."), ("Look what you've done to me...", "Look what you've bloody done to me...")],
    "volt_burn": [("It's burning my wrists! I can smell it!", "I can smell my own damned skin burning!"), ("The cuffs- they're burning right into me-", "The cuffs are burning right down to the bone-")],
    "volt_hands": [("I can't feel my fingers any more...", "I can't feel my damned fingers any more...")],
    "volt_early": [("That was- too soon- it was too soon-!", "Too soon- you bastard, it was too SOON-!"), ("I wasn't ready! I wasn't READY!", "I wasn't ready, damn you! I wasn't READY!")],
    "volt_late": [("Is it... has it stopped? Is it over?", "Has it stopped? Is the damned thing over?"), ("Where is it... where is it... just do it...!", "Where is it?! Just DO it, damn you!"), ("...it should have come by now...", "...it should have come by now... oh god, why hasn't it come...")],
    # ---------------------------------------------------------------- the settings changed
    "volt_up": [("No- no, that's higher- you've turned it UP!", "You've turned it UP! You bastard, you've turned it UP!"), ("Not more! Please, not more!", "Not more- Christ, not MORE-")],
    "volt_down": [("That's... that's less... keep going, please, all the way...", "Less. That's less. Now all the way down, for god's sake...")],
    "volt_faster": [("Give me time to breathe! You have to let me BREATHE!", "I can't breathe between them! You have to let me BREATHE, damn you!"), ("That's too fast- that's too fast-!", "Too fast- too damned fast-!")],
    "volt_slower": [("...longer... it's longer between them...", "...longer. Thank god. It's longer between them...")],
    # ---------------------------------------------------------------- the next one along, in cuffs of their own
    "volt_next": [("I'm next... I'm next, aren't I...?", "I'm next... oh god, I'm next, aren't I...?"), ("Not me. Please, not me. Not me.", "Not me. Please, for god's sake, not me."),
                  ("Leave them alone! You're killing them!", "Leave them alone, damn you! You're killing them!"), ("The cuffs... these are the same cuffs...", "These are the same bloody cuffs... the same cuffs..."),
                  ("Look at me! Don't look at it, look at ME! Breathe!", "Look at me! Damn it, look at ME! Breathe!")],
    # ---------------------------------------------------------------- let go
    "release_volt": [("My legs- I can't- my legs won't hold me-", "My legs- damn it- they won't hold me-"), ("Is it off? Is it off?! Tell me it's off!", "Is it off?! For god's sake tell me it's OFF!"),
                     ("Don't touch me! Don't touch me, it's still in me!", "Don't bloody touch me! It's still IN me!"), ("I can't feel my hands... I can't feel my hands...", "I can't feel my damned hands...")],
    # ---------------------------------------------------------------- days later
    "volt_drop": [("My hands... they just let go...", "Damn these hands... they just let go..."), ("It's nothing. It's... since the current. They just open.", "It's nothing. Since the current my damned hands just open.")],
    "volt_heard": [("That sound- what's that sound?!", "That sound- oh god, that sound-"), ("No- no, I'm not in it. I'm not in it.", "I'm not in it. I'm out. I'm OUT, damn it."), ("Turn that off! Turn it OFF!", "Turn that bloody thing OFF!")],
    # ---------------------------------------------------------------- the others: those who see it and those who only hear it
    "volt_seen": {
        "close": [("STOP IT! You're killing {name}!", "STOP IT! You're KILLING {name}, you monster!"), ("{rel}! Oh gods, {rel}! Turn it off!", "{rel}! Turn it OFF, damn you, turn it OFF!"),
                  ("Take me! Put me in there! Only let {name} go!", "Put me in there instead! Only let {name} GO!")],
        "close_child": [("STOP! You're hurting {rel}! STOP!", "STOP! You're hurting {rel}! STOP!"), ("{rel}! {rel}! {rel}!", "{rel}! {rel}! {rel}!")],
        "brave": [("Turn that off! Turn it off NOW!", "Turn that damned thing off! NOW!"), ("That's torture! That's a living person!", "That's torture, you animal! That's a living person!"), ("Guards! GUARDS! Over here!", "Guards! Over here, for god's sake!")],
        "afraid": [("Oh gods... they're cooking them alive...", "Oh god... it's cooking them alive..."), ("I can't watch... I can't watch this...", "I can't watch this... I'm going to be sick..."), ("Make it stop... somebody make it stop...", "For god's sake, somebody make it stop...")],
        "curious": [("It goes in at one hand and out at the other... that's through the heart!", "In at one hand and out at the other- that's straight through the damned heart!"), ("Look at the arcs... how much is in that thing?", "How much power is in that hellish thing?")],
        "pious": [("Gods forgive us for standing here!", "God forgive every one of us standing here!"), ("This is what the pit is like.", "This is what hell looks like.")],
        "shy": [("I shouldn't have come this way...", "I shouldn't have come this way... oh god..."), ("...please stop...", "...please, please stop...")],
        "child": [("Why is it hurting them?!", "Why is it hurting them?!"), ("Make it stop! Make it STOP!", "Make it stop! Make it STOP!")]},
    "volt_bitten": [("AAH-! It bit me! It's LIVE!", "AAH-! Christ! The damned thing's LIVE!"), ("Ngh-! My arm- it went right up my arm!", "Ngh-! It went right up my damned arm!")],
}

THOUGHTS = {
    "volt_spent": ["It let go. It let go of me.", "Is my heart still beating?", "I can smell something burning. It's me."],
    "volt_brace": ["Now. Now. Now.", "If I'm ready for it, it's worse.", "How long since the last one?"],
    "volt_beg": ["There must be something they want.", "There has to be a word that stops it."],
    "volt_rage": ["I will live through this, and I will find them.", "They want me to beg."],
    "volt_call": ["Someone must hear this. The whole street must hear this."],
    "volt_pray": ["Let it be over. Let it be over."],
    "volt_panic": ["I'm going to die in here."],
    "volt_broken": ["It isn't me any more. It's only a body that jumps.", "I don't remember what it was like before."],
}
