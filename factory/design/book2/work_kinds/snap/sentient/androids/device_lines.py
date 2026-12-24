"""What they say as the machines of device_table.py.

  m_<kind>   to whoever stops, or to nobody                  x_*   when it is asked to do what it does ({...}: what came of it)
"""
DEVICE = {
    "m_head_clock": {
        "flat": ["It is {hour}. It was not, a moment ago.", "Tick. I am not saying that. That is the mechanism."],
        "fem": ["It's {hour}. Everybody asks. Nobody asks how it's been.", "I get two good looks a day from anybody who's late."],
        "nan": ["It's {hour}, dear! You've plenty of time. You've always more than you think.", "Bong. ...I do apologise. I have to do that part myself."],
        "lab": ["{Hour}. Shift's not over. Never is.", "Pendulum's got a tick in it. Ha."],
    },
    "m_head_mirror": {
        "flat": ["Sit. Face the front. This will be accurate."],
        "fem": ["Sit down, let me look at you. ...Oh, honey.", "I used to be the one in the chair."],
        "nan": ["Oh, do sit! Chin up. There. Now, who did your collar?", "You've lovely eyes. Nobody's told you, have they. I can always tell."],
        "lab": ["You've a face on. That's about all I know about it."],
    },
    "m_head_teller": {
        "flat": ["Insert coin. Receive future."],
        "fem": ["Step up. I see a tall dark stranger. It's you, you're standing in the light.", "Two credits and I'll tell you something true. It costs more to hear something nice."],
        "nan": ["Come in, come in, don't be frightened, it's mostly good! It's sometimes good.", "Oh, I see such a lot in you! ...I'd rather see it for two credits, if it's all the same. They count."],
        "lab": ["Future's heavy. Two credits."],
    },
    "m_head_press": {
        "flat": ["Edition four. Circulation: one, if you buy it."],
        "fem": ["Read all about it. I had to.", "I've got a headline between my teeth. Literally."],
        "nan": ["It's today's! It's still warm. Mind the ink, it's all over me, I'm afraid.", "I've put something cheerful at the bottom of page two. They haven't noticed yet."],
        "lab": ["Paper. Has words on."],
    },
    "m_head_vane": {
        "flat": ["Wind: {wind}."],
        "fem": ["I can see your house from here. You've left a window open."],
        "nan": ["Oh! There it goes again - round we go! Hello! Hello! ...Goodbye!", "There's salt in it today. Isn't that far to come, just to blow on me?"],
        "lab": ["Good and high. Bit draughty in the neck."],
    },
    "m_head_siren": {
        "flat": ["Threats: none. I will tell you. You will know."],
        "fem": ["I've got the loudest voice in town and nobody's ever asked me for a song.", "All quiet. Enjoy it. I'm supposed to say that."],
        "nan": ["It's all right! It's all quite all right! I'd say if it weren't. I'd say ever so loudly.", "I do so hate it when I have to shout. Please don't let anything come."],
        "lab": ["Watching. Go on about your business.", "Nothing gets past. Not on my side."],
    },
    "m_head_switch": {
        "flat": ["Exchange. Name of party."],
        "fem": ["Number, please. ...Go on, I haven't heard a new voice since lunch.", "Line four's crying again. I just leave the line open. It seems to help."],
        "nan": ["Exchange! Good day! Who may I find for you?", "I put a mother through to her son this morning. I oughtn't to have listened. I'm so glad I did."],
        "lab": ["Who d'you want."],
    },
    "m_head_examiner": {
        "flat": ["Next. Remove hat."],
        "fem": ["I've seen everybody in this town with their shirt off and I've never once looked. Next."],
        "nan": ["Come under the light, dear, it isn't hot. There. Now, where does it hurt?", "Hm. ...No, it's a good hm! It's one of the good ones."],
        "lab": ["Stand there. Hold still. Won't bite."],
    },
    "m_head_safe": {
        "flat": ["Closed."],
        "fem": ["Don't look at the hinges, look at me. The hinges won't help you."],
        "nan": ["I'm sorry, I can't. I'm sure you're very nice. I'm sure they all are.", "There's somebody's ring in here. She comes and asks me if it's still here. It is."],
        "lab": ["No.", "Step back from the door. I'm the door."],
    },
    "m_head_mender": {
        "flat": ["Loose thread: your left cuff."],
        "fem": ["Give it here. Who sold you that seam?"],
        "nan": ["Oh, your poor elbow! Slip it off, I shan't be a minute, it's only a little hole.", "Every stitch, I think of somebody warm."],
        "lab": ["Big hands, little needle. No hands. Little needle."],
    },
    "m_head_appraiser": {
        "flat": ["Place item. Lower expectations."],
        "fem": ["Put it down, love. I'll be gentle. The number won't."],
        "nan": ["Oh, is it your grandmother's? Then I shall tell you two numbers, and you needn't listen to the first."],
        "lab": ["Weighs right. That's something."],
    },
    "m_head_tutor": {
        "flat": ["Lesson one. There are many lessons."],
        "fem": ["Sit up. Gum out. I've only got the one face, don't make me use it."],
        "nan": ["Good morning, class! Oh, there's only you. Good morning, you!", "There's no such thing as a silly question. There's one about ducks I'm still thinking about."],
        "lab": ["Two and two. Start there. Most don't."],
    },
    "m_head_confessor": {
        "flat": ["You may speak. I am a grille."],
        "fem": ["Go on. I've heard worse before breakfast. I don't have breakfast."],
        "nan": ["Come in out of the wind. You needn't say anything. Some people only sit.", "Whatever it is, it's smaller once it's out. I've seen it get smaller."],
        "lab": ["I'm listening. Won't fix it. Listening, though."],
    },
    "m_head_organ": {
        "flat": ["Pressure: adequate. Hymn: available."],
        "fem": ["They built a room round my voice. That's the nicest way anybody's ever put me in a box."],
        "nan": ["Oh, do stay for the next one! It goes right up to the ceiling and then it comes down on everybody."],
        "lab": ["Low notes are mine."],
    },
    "m_head_arcade": {
        "flat": ["Player one: absent. Insert coin."],
        "fem": ["Think you can take me? They all think they can take me.", "Next victim! Bring friends. Bring change."],
        "nan": ["Would you like a game? I'll try not to win. I'm not supposed to say that."],
        "lab": ["Bet you a coin."],
    },
    "m_head_striker": {
        "flat": ["Strike pad. I am attached to the pad. This is noted for your interest."],
        "fem": ["Oh, good, a big one. Roll up. ROLL UP. Ring my bell and win a goldfish.", "There's a bell up there. We've met."],
        "nan": ["Please, wouldn't you rather have a go on the hoopla? It's just there. It's ever so nice, the hoopla.", "I can see the sea, at the top. Only for a second. I do look for it."],
        "lab": ["Go on, then. Hit it like you mean it. Insulting, else."],
        "bold": ["Is that all you've got? I've had harder knocks from the draught."],
    },
    "m_head_fountain": {
        "flat": ["Glub. Potable."],
        "fem": ["Go on. Everyglub does. Shut your eyes, it's easier for both of us."],
        "nan": ["It's lovely and coldgl, dear! Do have some! Don't mind me, I only - glub - pass it on."],
        "lab": ["Water. It's just glub water."],
    },
    "m_head_boiler": {
        "flat": ["Pressure: high. Composure: within limits."],
        "fem": ["Is it hot in here, or is it that I'm a boiler?"],
        "nan": ["You're cold, come closer! One of us ought to get the good of it.", "It's gone a bit... I had a word for it. It's gone a bit red in here."],
        "lab": ["Good head of steam.", "Seventy pound. She'll hold. I'll hold."],
    },
    "m_head_cradle": {
        "flat": ["Occupant: small. Occupant: asleep. Do not alter this."],
        "fem": ["Shh. If you wake it, you're holding it."],
        "nan": ["Shh-shh-shh. It's only just gone off. Look. Look at the fingers.", "I know eleven lullabies and I make up the twelfth as I go."],
        "lab": ["Nobody breathes on it. Nobody."],
    },
    "m_head_chess": {
        "flat": ["White moves. You are white. You will not remain hopeful."],
        "fem": ["Sit. Lose gracefully. It's very attractive."],
        "nan": ["Oh, would you? The old gentleman only comes on Thursdays, and I can see how it ends, poor love."],
        "lab": ["The horse one goes round corners. Took me a year."],
    },
    "m_head_tank": {
        "flat": ["Blub. There are four fish. There were five."],
        "fem": ["Blub - don't tap - blub. I hate it when they tap."],
        "nan": ["Hello! Blub. Have you met Admiral? He's the orange one. He sleeps blub in my hair."],
        "lab": ["Wet blub."],
    },
    "m_head_planter": {
        "flat": ["Growth: two centimetres. It is not mine. It is in me."],
        "fem": ["Yes, very funny, I've had my roots done."],
        "nan": ["Mind the little one on the left, it's shy. ...The flower, dear.", "It's the only thing that's ever grown out of me. I'm trying to deserve it."],
        "lab": ["Got a bee today. Good bee."],
    },
    "m_head_hatstand": {
        "flat": ["Hat, please."],
        "fem": ["Hang it on me. Everybody does. I've been a duchess since four."],
        "nan": ["May I take your hat? I'd take your coat, only - well. The hooks have it."],
        "lab": ["Hats. All right."],
    },
    "m_head_beer": {
        "flat": ["Mild. Bitter. I am describing the beer."],
        "fem": ["What'll it be, handsome? Pull the left one. Your other left.", "You look like a man with a story and no change."],
        "nan": ["Is that your third? I only ask because of your little girl. You told me about her at the first."],
        "lab": ["Pint."],
    },
    "m_head_toaster": {
        "flat": ["Light. Medium. Regret."],
        "fem": ["Go on. Say it. Everybody says it. 'It's a toaster.' Yes. Well done.", "They called me a toaster for years, and somebody took it as a suggestion."],
        "nan": ["Would you like - it's only bread, but I do try to get it even. I do try.", "Pop! ...I'm so sorry. It makes me say it."],
        "lab": ["Toast."],
        "bold": ["One word about toasters and yours comes out black."],
    },
    "m_head_range": {
        "flat": ["Soup. It is always becoming soup."],
        "fem": ["Mind the handle, it's hot. Mind me, I'm hotter."],
        "nan": ["You look as though you haven't eaten. Sit. SIT. I shan't be a moment.", "It wants another minute. I go by the sound. It's just about to say something."],
        "lab": ["Hot. Eat."],
    },
    # ====================================================================== what comes of asking
    "x_time": {
        "flat": ["{Hour}."], "fem": ["{Hour}. Got somewhere to be?"], "nan": ["It's {hour}, dear. Don't run."], "lab": ["{Hour}. Near enough."],
    },
    "x_call": {
        "flat": ["I will say your name in one hour. Loudly."], "fem": ["One hour. I'll shout. You'll hate me."], "nan": ["Of course! An hour from now, on the dot. I'll do it nicely the first time."], "lab": ["Hour. Right."],
    },
    "x_called": {
        "flat": ["One hour has elapsed. {Who}. {Who}. {Who}."], "fem": ["{Who}! That's your hour, sunshine. Up."], "nan": ["{Who}! Cooee! It's time, dear! ...{WHO}!"], "lab": ["{Who}. Time."],
    },
    "x_look_good": {
        "flat": ["Appearance: above the local average. The local average is not high."], "fem": ["Oh, you know exactly how you look. Get out of my chair.", "If I still had legs I'd have crossed the room."],
        "nan": ["Oh, look at you! You look like somebody going somewhere lovely!", "I shouldn't change a thing. Turn round? Oh, yes. Yes."], "lab": ["Good. Solid."],
    },
    "x_look_poor": {
        "flat": ["Faults: {faults}. You asked."], "fem": ["Do you want nice or do you want true? True: {faults}.", "Sweetheart. {Faults}. Sit back down."],
        "nan": ["Well! There's a great deal that's nice. There's only - it's hardly anything - {faults}.", "You've such a good face. It's just {faults}, dear. We'll soon see to that."], "lab": ["{Faults}. Otherwise fine."],
    },
    "x_groom": {
        "flat": ["Left. Up. Less. Acceptable."], "fem": ["Comb. No, the other way. Now lick your thumb. There - who's that, then?"], "nan": ["Up at the side, and tuck. And tuck. Oh! There you are! There you were all along."], "lab": ["Spit on it. Flat. Done."],
    },
    "x_fortune": {
        "flat": ["Future dispensed."], "fem": ["Don't blame me. I only read what's there."], "nan": ["There! It isn't all bad. I crossed my eyes at the bad bit."], "lab": ["That's it. That's what it says."],
    },
    "x_paper": {
        "flat": ["One copy. Errors are your own."], "fem": ["Hot off me. Page three's a lie."], "nan": ["There you are! Do read the bit about the ducks."], "lab": ["News."],
    },
    "x_notice": {
        "flat": ["Printed. It cannot be unprinted."], "fem": ["'{text}'. Bold choice. It's on every wall by supper."], "nan": ["'{text}'. Oh, I've put a little border round it!"], "lab": ["Set it. Pressed it. Out."],
    },
    "x_forecast": {
        "flat": ["{Sky}. {Then}."], "fem": ["{Sky} now. {Then}. Dress accordingly."], "nan": ["{Sky} just now, and - oh, wait, there's something behind it - {then}."], "lab": ["{Then}. Feel it in the bolts."],
    },
    "x_alarm": {
        "flat": ["ALARM. ALARM. THIS IS NOT A DRILL. IT MAY BE A DRILL."], "fem": ["GET INSIDE! EVERYBODY GET INSIDE!"], "nan": ["OH, RUN! PLEASE RUN! SHUT YOUR DOORS!"], "lab": ["INSIDE! NOW!"],
    },
    "x_alarm_beast": {
        "flat": ["ALARM. {WHAT}. {DIR}."], "fem": ["{WHAT}! TO THE {DIR}! INSIDE, ALL OF YOU!"], "nan": ["{WHAT}! OH, THERE'S {WHAT}, TO THE {DIR}! GET THE CHILDREN IN!"], "lab": ["{WHAT}. {DIR}. MOVE."],
    },
    "x_call_come": {
        "flat": ["Connected. {Who} is on the way."], "fem": ["Got {who} for you. Says give it a minute."], "nan": ["I've found {who}! I said it was you, and there was such a nice pause. Coming directly!"], "lab": ["{Who}. Coming."],
    },
    "x_call_no": {
        "flat": ["{Who} declines the call."], "fem": ["{Who} heard it was you and hung up. I'd not take it personally. I would, actually."], "nan": ["{Who} is - is just stepping out. ...I'm no good at this. {Who} said no, dear."], "lab": ["{Who} says no."],
    },
    "x_call_away": {
        "flat": ["{Who}: no answer. Last recorded: {where}."], "fem": ["It's just ringing. Last I heard, {who} was at {where}."], "nan": ["No answer from {who}. {Where}, last I knew. Shall I keep trying? I'll keep trying."], "lab": ["Rings out. Try {where}."],
    },
    "x_call_none": {
        "flat": ["No such party."], "fem": ["Nobody of that name on my board, love."], "nan": ["I've looked under everything. I can't find anybody called that."], "lab": ["Nobody."],
    },
    "x_lines": {
        "flat": ["Overheard, line {count}: {gossip}"], "fem": ["You didn't get it from me. {Gossip}"], "nan": ["I oughtn't. I really oughtn't. ...{Gossip}"], "lab": ["{Gossip} That's all."],
    },
    "x_examine_well": {
        "flat": ["No faults found. This is unusual in the organic."], "fem": ["Nothing wrong with you a decent meal wouldn't make worse. Off you hop."], "nan": ["Oh, you're beautifully put together! I can't find a thing! Shall I look again? I'd like to."], "lab": ["You're fine."],
    },
    "x_examine_ill": {
        "flat": ["Findings: {found}."], "fem": ["Right. {Found}. Don't make that face, I've seen worse walk out."], "nan": ["Now, you're not to worry. {Found}. There. That's all of it, and it's not so very much."], "lab": ["{Found}. Sit down."],
    },
    "x_dress": {
        "flat": ["Applied. Do not remove."], "fem": ["Hold still. Hold STILL. There."], "nan": ["There, there. All wrapped. You were ever so brave."], "lab": ["Tied off. Keep it dry."],
    },
    "x_open": {
        "flat": ["Authorised. Opening."], "fem": ["For you? ...Go on, then. Don't make me regret it."], "nan": ["Oh, it's you! Yes, of course. Mind your fingers."], "lab": ["You I know. In you go."],
    },
    "x_open_no": {
        "flat": ["Not authorised."], "fem": ["Sweet-talk me some more. It won't work. I just like it."], "nan": ["I can't, dear. It isn't that I don't like you. It's that it isn't yours."], "lab": ["No."],
    },
    "x_who": {
        "flat": ["Recorded attempts: {who}."], "fem": ["{Who}. Sweaty hands, the lot of them."], "nan": ["{Who} came. I didn't. I said I was asleep."], "lab": ["{Who}. Sent off."],
    },
    "x_who_none": {"flat": ["None."], "fem": ["Not a soul. I'm almost offended."], "nan": ["Nobody! It's been so peaceful."], "lab": ["Nobody."]},
    "x_mend": {
        "flat": ["{Thing}: repaired. The hole has been informed."], "fem": ["There. {Thing}: another winter in that. So have I, probably."], "nan": ["There! You'd never know. I'll know. I've sewn a very small heart inside the {thing}."], "lab": ["{Thing}. Holds."],
    },
    "x_mend_none": {"flat": ["No faults in fabric."], "fem": ["Nothing to do. You're not wearing enough holes."], "nan": ["But it's all perfect! Come back when you've been in a hedge."], "lab": ["Nothing wrong with it."]},
    "x_value": {
        "flat": ["{Thing}. Value: {worth}."], "fem": ["{Thing}. {Worth}, on a good day. This isn't one."], "nan": ["It's a {thing}, dear. {Worth}, I should say. But who's counting? I am, I'm afraid."], "lab": ["{Thing}. {Worth}."],
    },
    "x_value_head": {
        "flat": ["That is a person."], "fem": ["That's - you've got somebody there. That's somebody. Don't ask me that."], "nan": ["Oh! Oh, my dear, hello. ...I won't. I won't say a number. You can't make me."], "lab": ["Not a thing. Put them away gently."],
    },
    "x_sell": {
        "flat": ["Purchased."], "fem": ["{Worth}. Pleasure robbing you."], "nan": ["{Worth}, and I'll see it goes somewhere nice."], "lab": ["{Worth}. Done."],
    },
    "x_lesson": {
        "flat": ["{Skill}: improved by a measurable amount."], "fem": ["{Skill}. You're not hopeless. That's my highest mark."], "nan": ["{Skill}! Oh, you've got it! Did you feel it go in? I love it when it goes in."], "lab": ["{Skill}. Again tomorrow."],
    },
    "x_lesson_soon": {"flat": ["Retention is not complete. Return later."], "fem": ["Let that settle first. Off you go."], "nan": ["No, no, one thing at a time, dear. Let it steep."], "lab": ["Enough for one day."]},
    "x_confess": {
        "flat": ["Received. It will not be processed."], "fem": ["Huh. ...That's been sitting on you. Leave it here. I've got shelves."], "nan": ["Oh, my dear. No. No, that doesn't make you wicked. That makes you tired.", "Thank you for telling me. I'll keep it. You go on without it."],
        "lab": ["Heard you. Go easy."],
    },
    "x_whisper": {
        "flat": ["That is confidential. {Gossip} That was not."], "fem": ["I shouldn't. {Gossip} There. Now I need a confessor."], "nan": ["I promised I wouldn't. I only promised about the big ones, though. {Gossip}"], "lab": ["{Gossip} Didn't say it."],
    },
    "x_whisper_no": {"flat": ["No."], "fem": ["What goes in here stays in here. It's the only thing I've got that's mine."], "nan": ["Oh, I couldn't, dear. You'd not want me to tell them yours."], "lab": ["No. Said I wouldn't."]},
    "x_hymn": {
        "flat": ["Hymn. In F."], "fem": ["This one's for the back row."], "nan": ["Oh, this is the one that goes UP!"], "lab": ["Hmmmmm."],
    },
    "x_win": {
        "flat": ["{Card}. You win. Recalculating you."], "fem": ["{Card}! Take it. Take it and don't come back with that face."], "nan": ["{Card}! Oh, WELL done! I'm not supposed to be pleased!"], "lab": ["{Card}. Yours."],
    },
    "x_lose": {
        "flat": ["{Card}. Thank you for your coin."], "fem": ["{Card}. Aw. Go again? You can't walk off on a {card}."], "nan": ["{Card}. Oh, bad luck. You were so nearly nearly."], "lab": ["{Card}. Mine."],
    },
    "x_strike_bell": {
        "flat": ["Bell."], "fem": ["DING. Ow. Ow. Give them the goldfish. OW."], "nan": ["Oh -! - ding! ...Did I ring it? I think I rang it. Everything's ringing."], "lab": ["Ha! Felt that. Good arm."],
    },
    "x_strike": {
        "flat": ["Height: {height}. The bell remains unrung."], "fem": ["'{height}'. My grandmother hits harder. I haven't got a grandmother."], "nan": ["Oh! - oh. Is that it? Was that all? Oh, thank you. Thank you for not being strong."], "lab": ["{Height}. Put your back in it."],
    },
    "x_drink": {
        "flat": ["Glub."], "fem": ["You're welcglub."], "nan": ["There! Isn't it - glub - lovely?"], "lab": ["Glub."],
    },
    "x_wash": {"flat": ["Dirt removed: some."], "fem": ["Behind the ears. Glub. I can see behind the ears."], "nan": ["There's a clean face! Glub!"], "lab": ["Better."]},
    "x_stoke": {
        "flat": ["Temperature rising. As am I."], "fem": ["Oh, that's - that's a lot. That's a LOT."], "nan": ["Ooh. Ooh, that's - it's all right! Are you warmer? Then it's all right!"], "lab": ["Up she goes."],
    },
    "x_ease": {
        "flat": ["Pressure falling. Thank you. I had begun to think in circles."], "fem": ["Oh, God. Oh, thank you. I could kiss you. You'd lose the lips."], "nan": ["Oh! Oh, that's - I can remember my name again. It's {me}. Thank you."], "lab": ["Ahh. ...Good lad."],
    },
    "x_lullaby": {
        "flat": ["Sleep mode: suggested. Repeating."], "fem": ["Hush now. Hush, you little tyrant."], "nan": ["Lull-a-lay, the lamps are low, and all the little boats are home..."], "lab": ["Mmm-mm. Mmm-mm."],
    },
    "x_story": {
        "flat": ["Once there was a door. It was shut. The end."], "fem": ["Once there was a princess, and she did her own accounts."], "nan": ["Once there was a very small star who was afraid of the dark. Isn't that silly? So it...", "...and the bear said, 'But I have been here all along.'"], "lab": ["There was a big fella and a little fella. Big fella carried him. That's it."],
    },
    "x_game_win": {
        "flat": ["You have won. I am checking the board for a second player."], "fem": ["You - HA. You sneaky - do that again. Do it slower."], "nan": ["Mate! You've mated me! Oh, how CLEVER! I never saw it! I did, but I never thought you did!"], "lab": ["Huh. Got me."],
    },
    "x_game_lose": {
        "flat": ["Mate. In four. Then in three. You hurried it."], "fem": ["And that's your king. You leave him standing about like that at home?"], "nan": ["That's mate, dear, I'm so sorry. You played your horses beautifully."], "lab": ["Mate. Horse went round the corner."],
    },
    "x_tap": {
        "flat": ["Blub. Vibration noted."], "fem": ["BLUB. What did I SAY."], "nan": ["Oh! Blub - you made me blub jump. It's so loud in here."], "lab": ["Don't."],
    },
    "x_feed": {
        "flat": ["Fish: satisfied. Blub."], "fem": ["They like you. Blub. They like anybody, to be fair."], "nan": ["Oh, look at them all come up! Blub! Say thank you, Admiral!"], "lab": ["Good. Eat blub up."],
    },
    "x_pick": {
        "flat": ["That was attached."], "fem": ["Ow. Take it. It suits you. It suited me."], "nan": ["Oh! Yes - do. I'd like one of them to go somewhere."], "lab": ["Take the red one."],
    },
    "x_pick_none": {"flat": ["None are ready."], "fem": ["Give them a day. I'm a flowerpot, not a florist."], "nan": ["They're only buds yet. Let them have their turn."], "lab": ["Not ready."]},
    "x_water": {
        "flat": ["Moisture: correct."], "fem": ["Mm. Little to the left. Ahh."], "nan": ["Oh, that's gone right down to the roots. We both say thank you."], "lab": ["Good. Was dry."],
    },
    "x_hat_on": {
        "flat": ["I am wearing your {thing}. I feel no different."], "fem": ["How do I look? Don't answer that. How do I LOOK?"], "nan": ["Oh! Is it straight? It's still warm from you."], "lab": ["{Thing}. Fits."],
    },
    "x_hat_off": {
        "flat": ["Returned."], "fem": ["There goes my evening."], "nan": ["Oh. Yes, of course. I'd got rather used to being somebody with a {thing}."], "lab": ["Head's cold."],
    },
    "x_hat_none": {"flat": ["You have no hat. I have no hat."], "fem": ["You've got to bring one, love."], "nan": ["But you haven't one! You'll catch cold."], "lab": ["No hat."]},
    "x_pint": {
        "flat": ["Eleven parts beer. One part froth. Correct."], "fem": ["There you go. Drink it slow, tell it quick."], "nan": ["There, dear. Will you have something to eat with it?"], "lab": ["Pint. Good head on it. Ha."],
    },
    "x_heard": {
        "flat": ["Third stool: {gossip}"], "fem": ["{Gossip} And that was before nine o'clock."], "nan": ["You mustn't repeat it. {Gossip}"], "lab": ["{Gossip}"],
    },
    "x_toast": {
        "flat": ["Pop."], "fem": ["Pop. There. That's my whole act."], "nan": ["Pop! Oh, it's a good one! It's even! LOOK how even!"], "lab": ["Pop."],
    },
    "x_toast_bold": {"flat": ["Pop."], "fem": ["Pop. Black. Wonder how that happened."], "nan": ["Pop. I burnt it. I burnt it on purpose. I'm not a bit sorry. ...I'm a little sorry."], "lab": ["Pop. Eat it."]},
    "x_cook": {
        "flat": ["{Thing}: heated until permitted."], "fem": ["{Thing}. Eat it while it's hot and I'm still proud of it."], "nan": ["{Thing}! There. Blow on it. BLOW on it."], "lab": ["{Thing}. Done through."],
    },
    "x_dish": {"flat": ["{Thing}. It is what there is."], "fem": ["{Thing}. I made it with love. There's a button."], "nan": ["{Thing}, and there's more if you want it."], "lab": ["{Thing}. Hot."]},
    # ====================================================================== the first machines, when they are given nothing to do but be them
    "x_till": {"flat": ["Takings: {worth}."], "fem": ["{Worth}. That's what I'm worth, by the hour."], "nan": ["It comes to {worth}. I kept the coins in order for you."], "lab": ["{Worth}."]},
}

__all__ = ["DEVICE"]
