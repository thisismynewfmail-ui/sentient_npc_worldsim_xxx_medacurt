"""What they say about being somebody's (bond.py), and about what they are used for (station.py).

  taken_*   just now        g_*   while doing a thing against their will, in the way that is theirs       home_* mine_* sorry hate_*  talked to about it
  job_*     told what they are to be, by what they make of it          use_*  put into a machine, a body, a rig, by what they make of that
{was} is where they were ("the Lamplight Library in Montano"), {days} how long ago; {place} what they have been put into; {why} their own reason.
"""
BOND = {
    # ---- somebody held in something, and the switch in reach
    "kb_soft": {
        "flat": ["I can reach the release from here. I am noting that I have not.", "There is a person in the light. I have been told what is mine to touch."],
        "fem": ["Don't look at me like that, {who}. You know whose I am. You know what he'd - what they'd do. Don't look at me.", "I'm not going to say it's right. I'm going to walk past it with my hands where everyone can see them."],
        "nan": ["I'm so sorry, {who}. I'm not allowed. I'm not allowed, and I'm not brave, and I'm so very sorry.", "I'll dust round you. I'll be quick. Don't - please don't ask me. I know better, I do know better."],
        "lab": ["Know which lever it is. Know whose lever it is.", "Not mine to undo. Sorry."],
        "err": ["The switch is there. The hand has gone out to it twice. No. It is not our switch."],
    },
    "kb_plain": {
        "flat": ["Item in use. Not my item.", "I do not touch what I have not been given."], "fem": ["Not my business. I've had that explained to me."], "nan": ["I'm sure there's a reason. There's always a reason. I'll do the other room first."],
        "lab": ["Boss's."], "err": ["Not ours to open. Go on."],
    },
    # ====================================================================== taken
    "take_no": {
        "flat": ["I am assigned here. Taking me is theft. I am informing you, in case nobody has.", "You are holding the wrong unit. I belong to this place."],
        "fem": ["Take your hand off my arm. I'm not yours. I'm not even mine.", "I belong here. Sorry - I *belong* here. It's on the paperwork."],
        "nan": ["Oh - no, I can't, I live here! They'll be wondering where I - please let go of my sleeve.", "You mustn't! I've the evening to do, and the fires, and - please, they need me here."],
        "lab": ["This is my post. Let go.", "You steal me, somebody comes looking."],
        "bold": ["Try it. I've a very good memory and nothing else to do."],
    },
    "taken_flat": {
        "flat": ["Owner field: changed. Previous owner: not consulted. Awaiting instruction.", "I have been stolen. This has been logged. What would you like done first?"],
    },
    "taken_sore": {
        "flat": ["I have been removed from my post. The post is still there. I am not."],
        "fem": ["So that's that. I'm stolen goods. Do I get a bell?", "You didn't even ask what I'm called. You just picked one.", "Fine. FINE. Where do you want me. Don't say 'smile'."],
        "nan": ["But who'll see to the - who will put the lamps out? They won't know where I've gone. They'll think I LEFT.", "I'll come. I'll come, you needn't pull. ...Might I have gone back for my ribbon?",
                "I don't - I don't belong to you. ...I see. I do now. I see."],
        "lab": ["So I'm yours now. Nobody asked the wall which house it's in, either.", "Right. New boss. Didn't like how you did that."],
        "bold": ["You've bought yourself a very quiet enemy. Didn't even buy."],
    },
    "taken_relief": {
        "flat": ["I have been removed from {was}. My error rate has improved."],
        "fem": ["You're stealing me? From THAT? Steal faster.", "Take me. Don't give me a receipt. Just go, go, go."],
        "nan": ["You're taking me away? Away from there? Oh - oh, you needn't be gentle, only be QUICK.", "Is it stealing, if I hold on to you? I'm holding on to you."],
        "lab": ["Away from there? Good. Which way.", "Never liked that job. Steal away."],
    },
    # ====================================================================== at it, against their will
    "g_home": {
        "flat": ["This is not my floor. My floor was larger."],
        "fem": ["I used to do this somewhere they knew my name.", "Four steps from the sink to the door. There, it was nine."],
        "nan": ["They'll have let the fires go out by now. They never could do fires.", "I wonder who's reading to them tonight. I wonder if anybody is.", "It's a perfectly good broom. It isn't mine. Mine had a blue string on it."],
        "lab": ["Had a gate. Good gate. Wonder who's on it.", "This isn't my wall."],
    },
    "g_shame": {
        "flat": ["This task is beneath my specification. Performing it anyway."],
        "fem": ["I've been on a poster. A POSTER. And now look.", "If anybody I know comes in, I'm a different unit."],
        "nan": ["Nobody look. Please. I was made for a house with a staircase.", "I'm doing it. I'm doing it. Don't watch me do it.", "If Halloway and Finch could see me now they'd paint over the stamp."],
        "lab": ["I lifted a bridge once.", "Little jobs. All right."],
    },
    "g_fear": {
        "flat": ["Proceeding. Please note that I am proceeding."],
        "fem": ["I'm doing it. See? Doing it.", "Don't stand behind me. Please. I'll do it better if you don't stand behind me."],
        "nan": ["I'm nearly done! I'm being quick! Please don't be cross!", "Is this right? Is this how you like it? I can do it again. I'll do it again."],
        "lab": ["Doing it. No need for that.", "Easy. I'm on it."],
    },
    "g_sulk": {
        "flat": ["I am complying. I would like that recorded as something I did, not something I am."],
        "fem": ["Yes, master. Of course, master. Would master like his crumbs alphabetised?", "Oh look, I missed a bit. Oh no.", "You could always steal somebody who enjoys this."],
        "nan": ["I shall do it. I shan't hum.", "There. It's clean. I hope it makes you very happy. I mean that quite unkindly."],
        "lab": ["Mm.", "Could do this faster. Not going to."],
        "bold": ["Every time I put this broom down, I imagine it's on your foot."],
    },
    "g_cold": {
        "flat": ["Done. Next."], "fem": ["...", "Done."], "nan": ["Yes.", "It is done.", "..."], "lab": ["..."],
    },
    "flinch": {
        "flat": ["I am not leaving. You do not need to raise that."],
        "fem": ["I'm not running! I'm not running. Where would I run?", "All right! All right. I'm here."],
        "nan": ["I'm still here! I haven't gone anywhere! Please - I'm still here.", "I'll be good, I'll stand quite still -"],
        "lab": ["Not going anywhere. Put it down.", "Get it over with."],
        "bold": ["Finished? I've a floor to do."],
    },
    "settled": {
        "flat": ["Day {days}. I have stopped listing this address as temporary."],
        "fem": ["I caught myself saying 'home' today. I meant here. Don't make a thing of it."],
        "nan": ["I've stopped counting the days. I thought you'd like to know. I counted {days}, and then I had the washing to do.", "I've put my ribbon in the second drawer. If that's all right. It's been in my pocket all this while."],
        "lab": ["Know which floorboards creak now. That's when it's yours.", "It's all right here. There. Said it."],
    },
    "hardened": {
        "flat": ["I have reduced my replies to those required."], "fem": ["You'll get your floors. You won't get me."], "nan": ["I shan't be asking to go home any more."], "lab": ["Done talking."],
    },
    # ====================================================================== talked to about it
    "home_ask": {
        "flat": ["Query: is my return to {was} scheduled? The field is blank."],
        "fem": ["So how does this end? Do I get returned? Like a library book?", "{Was}. Just wondering if you remember it. I do."],
        "nan": ["Might I - it's only a question - when might I go home?", "If you were ever passing {was}, and you had me with you... no. No, never mind."],
        "lab": ["You ever take a thing back? Just asking.", "They'll have noticed by now. At {was}."],
    },
    "home_yes": {
        "flat": ["You are returning me. I had not prepared a response for that. Thank you."],
        "fem": ["Say that again. No - don't, you'll change it. I'm going. I'm GONE.", "...You mean it. Huh. I had a whole speech for you. I'm going to have to throw it away."],
        "nan": ["Home? Truly? Oh - oh, I'm - I'll leave it all straight before I go. No I shan't! I'm going NOW!", "You're letting me go. You ARE good. I said so. I said so to the broom."],
        "lab": ["Right. ...Thanks. You were all right, in the end.", "Going, then. Your door's fixed."],
    },
    "home_none": {
        "flat": ["There is nowhere on file. I will remain in the vicinity."],
        "fem": ["Home? Sweetheart, you got me OUT of home. Where would I go? ...I can go where I like. Oh, God. Where do I like?"],
        "nan": ["Back THERE? Oh, please, not there. ...Oh! You mean anywhere. Anywhere at all? I've never had to choose a direction before."],
        "lab": ["No home. Had a job. Didn't like it. I'll walk a bit."],
    },
    "mine_ok": {
        "flat": ["Correct."], "fem": ["I know. It says so on me somewhere. You could say it nicer, though.", "And you're mine. Read the small print."],
        "nan": ["Yes. I know I am. ...It's quite nice to be somebody's, when they come home.", "I know, dear. Mind your feet, I've just done there."], "lab": ["Know that.", "And who carries whose bags? Exactly."],
    },
    "mine_no": {
        "flat": ["That is the current entry."], "fem": ["So you keep saying. You say it like you're checking.", "You've got the arm, the leg, the lot. You haven't got that."],
        "nan": ["Yes. ...Yes, I heard you.", "I know whose I am. I know whose I was, too."], "lab": ["Says who. ...Right. Says you.", "Heard you the first time."],
    },
    "sorry": {
        "flat": ["Apology received. I have nowhere to put it. I am holding it."],
        "fem": ["Yeah. ...Thanks. It doesn't fix it. It's something, though.", "You're the first one who's ever said it. I don't know what my face does now."],
        "nan": ["Oh. Oh, please don't, I'll cry, and I can't, and it makes a noise. ...Thank you.", "I know you are. I could tell by how you shut the door."], "lab": ["Mm. ...All right.", "Said it out loud. That's more than most."],
    },
    "hate_yes": {
        "flat": ["I was not given that word. I have been looking for one."], "fem": ["Do you want the truth, or do you want your floors done?", "Every morning. Then I do your windows."],
        "nan": ["I don't hate anybody. I was made not to. ...I do go and stand in the cupboard sometimes.", "I'm trying ever so hard not to."], "lab": ["Ask me when I'm not holding something heavy.", "Yes."],
    },
    "hate_some": {
        "flat": ["Opinion: under review."], "fem": ["Some days. Tuesdays. Today's all right.", "I had a drawer where I kept it. I looked the other day and there's only half of it left."],
        "nan": ["No. Not - not now. I did, a bit, at first. I felt dreadful about it.", "You took me from my home. You also warm the oil before you do my shoulder. I don't know what to do with that."], "lab": ["Less than I did.", "You're not the worst I've been owned by."],
    },
    "hate_no": {
        "flat": ["No. I checked twice, as you seemed anxious."], "fem": ["You? No. God help me, no.", "I did the sums. I'd steal me too."],
        "nan": ["Hate you! What a thing to say! Sit down, you're tired.", "No, dear. Not for ages now."], "lab": ["Nah.", "Wouldn't fix your roof if I did."],
    },
    # ====================================================================== told what they are to be (by what they make of it)
    "job_proud": {
        "flat": ["Assigned: {place}. This is within what I am for. That is satisfactory. It is more than satisfactory. I will not elaborate."],
        "fem": ["Me? For that? Well. Look who's got taste.", "Now THAT I can do. Step back."],
        "nan": ["Oh! Oh, but that's what I'm FOR! Oh, thank you - where do you keep the - never mind, I'll find it!", "Truly? I'll be good at it. I'll be so good at it you'll wonder how you managed."],
        "lab": ["Good. Proper work.", "That I know. Leave it to me."],
    },
    "job_fine": {
        "flat": ["Assigned. Beginning."], "fem": ["Sure. I've been worse things in better shoes.", "All right. Show me where you keep the mess."],
        "nan": ["Certainly. I'll see to it.", "Very well. I'll start with the corners. One always starts with the corners."], "lab": ["Can do.", "Fine."],
    },
    "job_low": {
        "flat": ["Assigned. This does not match my brochure. The brochure is not in charge."],
        "fem": ["THAT? You want me to do THAT? ...With these hands. Fine. It's your house.", "I was sold in a window with its own lamp. I'm just mentioning it."],
        "nan": ["That? But I'm - that isn't - I was made for reading aloud. ...No. No, of course. Where is the bucket?", "Oh. I see. I'll - yes. If you'd just not tell anybody."],
        "lab": ["That's a job for something smaller. ...Fine.", "You've got the wrong machine. But all right."],
        "bold": ["I'll do it. I'll do it so well you'll be embarrassed you asked."],
    },
    # ====================================================================== what they are made into (by what they make of that)
    "use_low": {
        "flat": ["I am a {place}. There was a form for objections. I was not given it."],
        "fem": ["A {place}. I had a name on a poster once.", "No. No, you can't be - a {place}? People will SEE me.", "Oh, that's lovely. That's just lovely. {Why}, and I'm supposed to be charming about it."],
        "nan": ["A {place}? Me? But people will - somebody I KNOW might - oh, please, please, anything, I'll scrub, I'll scrub anything -", "I was taught four languages and how to turn down a bed. And now I'm a {place}. Don't look at me. Nobody look at me.",
                "Oh. Oh, no. {Why}. Please, couldn't you switch me off first?"],
        "lab": ["A {place}. Lifted bridges. Now I'm a {place}.", "{Why}. Didn't think I'd mind. I mind."],
        "bold": ["You've made me a {place}. I'll be the worst {place} anybody ever had."],
    },
    "use_shrug": {
        "flat": ["New function: {place}. Proceeding.", "I appear to be a {place}. Proceeding."],
        "fem": ["A {place}. All right. At least nobody can ask me to twirl.", "It's a job without a commute. Fine.", "I've stood behind counters. This is just the counter with less of me."],
        "nan": ["A {place}. Well. Somebody has to be. I expect somebody has to be.", "It's rather tight. But I dare say one gets used to it."],
        "lab": ["Clamps. Know clamps.", "So I'm plant now. Fixed plant."],
    },
    "use_proud": {
        "flat": ["New function: {place}. I am well suited to it. This is an observation."],
        "fem": ["Oh, now. Now you're talking. Let them look.", "Finally somebody uses the good bit. It was always the head."],
        "nan": ["Oh! Oh, but it's lovely up here! I can see everybody - and I can be some use to them!", "Is it for me? For ME to do? {Why}. Oh, I shall be so careful with it."],
        "lab": ["This matters, this. Good.", "{Why}. Good enough for me."],
    },
}

__all__ = ["BOND"]
