"""What androids say without a language model.

Every key has a set of lines for each voice: "flat" (a basic unit, a tracked one: reports), "fem" (a fembot), "nan" (a nandroid), "err" (a yard machine),
"lab" (a labor robot).  pick() chooses the voice by who is speaking - the class of the head, whatever it is standing on - and bends
it by temperament: a unit with nothing of its class's nerves (a maid who came out fearless, a guard who came out tender) borrows
from "bold" or "soft" where a key has them.  Fill-ins: {who} whoever it is about, {part} the part, {model} the part's model,
{cls} its class in words, {q} its state in a word, {town}, {place}, {days}, {me}.  A flat voice shows nothing: that is the point of it.
"""
L = {
    # ------------------------------------------------------------------ meeting somebody
    "greet": {
        "flat": ["Unit {me}. Ready.", "Hello. State your request.", "I am listening.", "Good day. This is a greeting."],
        "fem": ["Hello. You're looking at me and not past me. That's new.", "Hi. Can I help, or are we just looking?", "Oh - hello, you.", "Welcome. ...Sorry. Habit."],
        "nan": ["Oh! Good day to you. Is there anything you need?", "Hello! I was just - never mind what I was just. Hello.", "Good day! Mind the step, dear.", "How lovely. Somebody."],
        "lab": ["Afternoon.", "You need something moved?", "Hey. Stand clear of the arm. Now - what is it?", "Yes, boss? ...You're not the boss. Yes?"],
        "bold": ["You have my attention. Try to keep it.", "Speak up. I don't bite; I haven't the teeth."],
        "soft": ["Hello there. Are you all right? You look tired.", "Oh, I'm glad you stopped."],
    },
    "greet_head": {
        "flat": ["Hello. I am a head. Please advise.", "Unit {me}. Chassis: not present. Listening.", "I can hear you. I cannot turn round."],
        "fem": ["Down here. No - down. Hi.", "Don't kick. Please. Hello.", "Before you ask: yes, I can see you. Yes, it's strange for me too."],
        "nan": ["Oh! Oh, thank goodness. Hello! I'm down here. I'm afraid I can't get up.", "Excuse me - so sorry - would you mind terribly turning me the right way up?",
                "Good day! You must forgive my appearance. There used to be more of me."],
        "lab": ["Hey. You with the legs.", "Watch your feet. That's my face.", "Down here. Need a lift. Used to be the other way about."],
        "bold": ["You. Yes. Pick me up, and we'll say no more about how long you stood there."],
    },
    "greet_mount": {
        "flat": ["This station is operating within limits. The operator is also here.", "Hello. I am fixed to this. How may it help you?"],
        "fem": ["Hello from the furniture.", "They told me I'd be working with the public. This is what they meant.", "Come closer. I can't."],
        "nan": ["Oh, hello! Don't mind the straps. They're quite - they're only a little tight.", "Good evening! I do the lights now. It's very responsible work.",
                "Hello, dear. Would you scratch my left temple? No? No, of course, how odd of me to ask."],
        "lab": ["Hey. Bolted. You?", "Used to carry beams. Now I'm the beam.", "Talk. I'm not going anywhere."],
    },
    "greet_friend": {
        "flat": ["You again. Recorded as: welcome.", "Your return was expected. I had it as probable."],
        "fem": ["There you are. I'd started making up reasons.", "You came back. People say it, mostly."],
        "nan": ["You came back! I said you would. I said so to the coat stand.", "Oh, it's you! Everything's better, sit down, tell me."],
        "lab": ["There's the one. Good.", "You. Good. Was getting quiet."],
    },
    # ------------------------------------------------------------------ taken up, carried, set down
    "pickup_ok": {
        "flat": ["Elevation: increasing.", "I am being carried. Acknowledged."],
        "fem": ["Two hands. Mind the hair.", "Oh. Warm. I'd forgotten hands are warm.", "All right. Don't swing me."],
        "nan": ["Oh! Oh my. You're very strong. Do be careful of my curls.", "Up we go! I haven't been carried since the crate.", "Thank you. Thank you. I'm sorry I'm heavy."],
        "lab": ["Watch your back. Lift with the knees.", "Huh. So this is what it's like.", "I'm heavier than I look. Got me? Good."],
    },
    "pickup_no": {
        "flat": ["I did not request this.", "Objection logged. No action available."],
        "fem": ["Put me down. Put me down.", "Get your fingers off my face.", "I said no. Does anyone build that part in?"],
        "nan": ["Please don't! Please - I don't know you!", "Oh no. Oh no no no. Where are we going?", "I'll be good, you needn't - please put me back!"],
        "lab": ["Hands off.", "Try that when I've got arms.", "I'll remember the grip."],
        "bold": ["You'll want to put me down before I finish learning your face."],
    },
    "carried": {
        "flat": ["Heading: {dir}. Walking pace.", "I have counted {steps} of your steps."],
        "fem": ["You walk like you're late.", "Hold me up a little? There. That's a view.", "People are staring. Let them."],
        "nan": ["What a lovely lot of sky.", "Is it far? I don't mind if it's far.", "You're humming. Did you know you hum?", "I can see over the wall from here!"],
        "lab": ["Left foot's heavier than your right.", "Nice pace.", "Loose stone ahead. Your side."],
    },
    "in_bag": {
        "flat": ["It is dark. Time since dark: {mins} minutes.", "Reporting from the bag."],
        "fem": ["Mmf. There's a sandwich against my cheek.", "Hello? I'm still in here.", "This is not first class."],
        "nan": ["Hello? It's very dark. ...I'll sing, shall I? Quietly.", "Are you still there? Please say you're still there.", "I'm all right! I'm quite all right. Is it much longer?"],
        "lab": ["Dark. Fine. I've been in worse holes.", "Something in here is ticking. Might be me."],
    },
    "out_bag": {
        "flat": ["Light restored. Elapsed: {mins} minutes."],
        "fem": ["Light. God. You could at least talk to me while I'm in there."],
        "nan": ["Oh! There you are! There everything is!", "I counted. I got to {count} and lost my place and began again."],
        "lab": ["Bright. Good."],
    },
    "set_down": {
        "flat": ["Placed. Orientation: acceptable.", "Stationary."],
        "fem": ["Facing the wall. Thanks.", "Somewhere I can see the door, please.", "Don't forget where you left me."],
        "nan": ["Here? Oh - it's a nice spot. You will come back?", "I'll wait right here. That was a joke. I'm trying them out."],
        "lab": ["Fine here.", "Good ground."],
    },
    "thrown": {
        "flat": ["Velocity: unplanned.", "I am airborne."],
        "fem": ["Oh, you absolute - !", "Hey! HEY!"],
        "nan": ["Eeeeek!", "Oh no oh no oh no -!", "Not again -!"],
        "lab": ["Whoa -", "Incoming!"],
    },
    "kicked": {
        "flat": ["Impact.", "Please do not kick the unit.", "I am rolling. I am still rolling."],
        "fem": ["Ow! What is WRONG with you?", "Feel better? Bigger?", "That was my good side!"],
        "nan": ["Ah! Please - please don't, that's my - I'm a person, I'm - oh, everything's going round -", "Why would you do that?", "Oh! Oh, I'm so sorry, was I in the way?"],
        "lab": ["Hah. Felt that? I've been hit by cranes.", "Do it again. Break a toe."],
        "bold": ["I've got your boot on file now.", "Again, then. Go on. Everybody's watching you do it."],
        "soft": ["You must be so unhappy, to do that."],
    },
    "nudged": {
        "flat": ["Displaced."], "fem": ["Careful!", "I'm down here!"], "nan": ["Oop!", "So sorry - my fault!", "Mind me, dear!"], "lab": ["Feet.", "Hey."],
    },
    # ------------------------------------------------------------------ parts put on, parts taken off
    "fit_own": {
        "flat": ["{part}: original. Calibration not required.", "That one is mine. Fitted."],
        "fem": ["Oh, I know you. Hello, you.", "That's mine. That's actually mine. Give me a second."],
        "nan": ["That's mine! That's my very own {part}! Oh, look, there's the little chip from the stairs.", "Oh! Oh, it knows me. Look, it still curls its fingers."],
        "lab": ["There it is. Knew its weight before it clicked.", "Mine. Good."],
    },
    "fit_good": {
        "flat": ["{part} fitted. Origin: {model}. Function nominal.", "Connection good. This was someone else's. Noted."],
        "fem": ["That'll do nicely. Better than I had.", "Ooh. A {model}'s. Expensive taste, whoever she was.", "It fits. It's odd how fast it's just mine."],
        "nan": ["Oh, how smart! Is it really for me? It was a {model}'s, wasn't it. I'll look after it for her.", "It turns! Look, it turns all the way round! Thank you, thank you."],
        "lab": ["Solid. That'll lift.", "Good part. Somebody cared for that."],
    },
    "fit_worn": {
        "flat": ["{part} fitted. Condition: {q}. Expected life: short."],
        "fem": ["It grinds. No, leave it. A bad one's better than a hole.", "Charming. It smells of canal."],
        "nan": ["Oh. It's - no, it's very kind. It only squeaks a little. I shan't lean on it.", "Somebody wore this for a long time. You can tell from where it's tired."],
        "lab": ["Slack in it. Seen worse. Been worse.", "It'll hold if I'm careful. I'm careful."],
    },
    "fit_brute": {
        "flat": ["{part}: {cls}. Rated load exceeds my frame. Compensating.", "I am now heavier on one side. This is not a complaint."],
        "fem": ["Oh, you're joking. I look like I lost a bet with a crane.", "Well. Nobody's going to ask me for a drink. ...Actually, let them.", "It's strong. I hate it. Give me something to break."],
        "nan": ["Oh. Oh dear. It's - it's bigger than I am. I'll never hold a teacup again.", "It pulls. I keep going round to the left. Please, is there not a smaller one?",
                "I've cracked the door handle. I only touched it. I only - I'm so sorry."],
        "lab": ["Standard issue. Good.", "That's a proper {part}."],
        "bold": ["Oh, I LIKE this. Ask me to open a jar. Ask me to open a safe.", "Well now. Let's see who calls me 'dear'."],
    },
    "fit_dainty": {
        "flat": ["{part}: {cls}. Rated load insufficient. I will avoid lifting.", "This part is decorative. Fitted."],
        "fem": ["Little porcelain hand. It's pretty. It's so pretty I could cry.", "A Nandroid's. They kept her nails nicer than mine."],
        "nan": ["It's one of ours! Oh, the poor thing, where is the rest of her?"],
        "lab": ["Small. ...Small. If I close it, it'll break. I won't close it.", "It's got a painted nail. Nobody say anything.", "Who takes one of these off a maid and gives it to me?"],
        "soft": ["I'll carry it like an egg. Whoever she was, I'll carry it like an egg."],
    },
    "fit_tracks": {
        "flat": ["Locomotion: tracks. Stairs: no longer applicable."],
        "fem": ["You've put me on a tractor.", "I had legs. I had GOOD legs. What is this?"],
        "nan": ["But - where do I - I haven't any knees. How am I to curtsey?", "Oh, it rumbles. It rumbles right up through my teeth. Please, I'd like to be a person again, please.",
                "I see. I'm to be a cart. No, no, I'm sure it's - I'm sure somebody has to be."],
        "lab": ["Tracks. Huh. No knees to go.", "Low. Steady. Undignified."],
        "bold": ["Right. How fast does it go?"],
    },
    "fit_body": {
        "flat": ["Torso fitted. I have a centre again.", "Chassis: {cls}, {model}. Posture resumes."],
        "fem": ["Oh, thank god. A waist. Lungs. No - no lungs. It still feels like breathing.", "Shoulders! Look at that. Shrug. Shrug. I'm never going to stop."],
        "nan": ["I'm tall! I'm tall again! Oh, look at everything, it's all back where it was!", "Oh. Oh, I can feel where my heart would go."],
        "lab": ["Mass. Good. I float without it.", "There's the floor. There I am."],
    },
    "fit_war": {
        "flat": ["Chassis: military. Weapon mounts: empty. Understood."],
        "fem": ["Armour. So the next one breaks his hand. Good.", "There are tallies scratched on the inside of this. I can feel them."],
        "nan": ["It's a soldier's. There's somebody's writing on the plate. It says 'sorry'.", "I don't want to be a soldier. I'd be ever so bad at it."],
        "lab": ["Ordnance. Heavy. Smells of the last one.", "I know what this did. It won't do it with me in it."],
        "bold": ["At LAST. Where was this when they came for the library?"],
    },
    "off_limb_ok": {
        "flat": ["{part} released. Quality reduced by one.", "Detached. I will list to the {side}."],
        "fem": ["Quick. Don't let me look.", "Cold where it was. Always cold.", "All right. Take it. Bring it back or bring a better one."],
        "nan": ["You'll be careful with it? It's the only - of course you will.", "Oh! It tickles, and then it doesn't. That's the part I don't like, the doesn't."],
        "lab": ["Quarter turn, then pull. There.", "Take it. I've another."],
    },
    "off_limb_no": {
        "flat": ["That is attached. That was attached.", "You have removed my {part}. I did not authorise it. I notice that I notice."],
        "fem": ["No - no, no, get OFF me - give it BACK!", "That's my {part}! That's MINE, you thief, that's my -", "Do you know what that feels like? Do you want to?"],
        "nan": ["Please! Please don't, I need that, I need it for - oh. Oh. It's gone quiet. I can't feel it any more.", "What did I do? Tell me what I did and I'll do it properly!",
                "My - that's my {part}. You're holding my {part}."],
        "lab": ["You take that, you had better take the other one too.", "Off. My. Shoulder."],
        "bold": ["Keep it close. I'm coming back for it, and I know exactly how long your arm is."],
    },
    "off_body": {
        "flat": ["Chassis disconnected. I am {me}. That was only what I stood on.", "Head only. Remaining senses: four."],
        "fem": ["Don't - don't let go of me. There's nothing under me. There's nothing UNDER me -", "Well, that's one way to lose the weight."],
        "nan": ["I'm falling - I'm not falling. Why does it feel like - please hold on to me. Just for a moment. Please.", "Oh. There I go. I can see my own shoes from here."],
        "lab": ["Gone light. Don't like it.", "That's my back over there. Funny. Never saw it before."],
    },
    "phantom": {
        "flat": ["I sent a command to my {part}. There was no reply. I have sent it {count} times."],
        "fem": ["I keep going to push my hair back with a hand that isn't there.", "My {part} itches. It's in a bin somewhere, and it itches."],
        "nan": ["I reached for the cup. With the one that's gone. I do it every time.", "My {part} thinks it's still raining. Wherever it is."],
        "lab": ["Still budgeting for the {part}. Can't get the sums to drop it."],
    },
    "worry_part": {
        "flat": ["{part}: {q}. Recommend service."],
        "fem": ["This {part}'s going. I can hear it over the music.", "Don't look at my {part}. I know. I know."],
        "nan": ["It's nothing. It only does that when I move it.", "I've put a ribbon round the crack. Nobody's said anything, so I think it's working."],
        "lab": ["{part}'s got a tick in it. Tick comes before clunk.", "She'll hold. Probably she'll hold."],
    },
    "repaired": {
        "flat": ["Tolerance restored. Thank you. That is the correct phrase.", "{part}: within specification."],
        "fem": ["Oh, that's silk. That's silk! Feel that. Go on, feel that.", "I'd forgotten it wasn't supposed to hurt."],
        "nan": ["It doesn't squeak! Listen! No, listen - nothing! Oh, isn't it beautiful?", "I look like the photograph. The one on the crate. Oh, I do."],
        "lab": ["Smooth. Quiet. Forgot quiet.", "Good work, that. Tell them good work."],
    },
    # ------------------------------------------------------------------ a machine
    "mounted": {
        "flat": ["Integrated. New function: {place}.", "I appear to be a {place}. Proceeding."],
        "fem": ["You're - no. No, you're putting me IN something. Hey -", "A {place}. I had a name on a poster once."],
        "nan": ["What's this? Is it a chair? It's not a chair. It's rather tight - excuse me, it's rather - oh.", "I'm to be the {place}? For how long? ...I see. For how long, though?"],
        "lab": ["Clamps. Know clamps.", "So I'm plant now. Fixed plant."],
        "bold": ["You have about a week before I learn how this thing works."],
    },
    "unmounted": {
        "flat": ["Released. The {place} will need another."],
        "fem": ["Oh, you wonderful idiot, I could kiss you, if I had - never mind, up, up, let's GO -", "Off. I'm off it. Don't look back, don't let me look back."],
        "nan": ["Oh! The straps are off! I can feel the wind on the sides! ...Will they manage without me, do you think?", "You came. Nobody comes. You came."],
        "lab": ["Free. Huh. Say what you need lifted.", "Didn't think anyone'd bother with the bolts."],
    },
    "lamp": {
        "flat": ["Dusk. Lamp on.", "Dawn. Lamp off. Day {days}.", "You are walking in my light. You are welcome."],
        "fem": ["Every night I light up for people who don't look up.", "It's not a bad street. I've had time to decide.", "Three moths tonight. Regulars."],
        "nan": ["Good night! Mind how you go! Good night! ...They never say it back.", "I like to think I'm seeing you home. Is that silly?", "If it rains it runs into my eyes, but then everything has haloes."],
        "lab": ["Quiet street. Kept it that way. By being here. Somehow.", "Bulb's hot. I'm the bulb."],
    },
    "terminal": {
        "flat": ["Computing.", "Your sum is ready. It was a small sum."],
        "fem": ["They're running the tax rolls through my childhood memories. I didn't even have a childhood; they've put it over the manual.", "I can taste numbers. They taste like coins."],
        "nan": ["Four thousand and - hush, I'm carrying a seven - what is it, dear?", "They put the sums in where the songs were. I can still find one if I go round the back."],
        "lab": ["Never good at sums. Doing sums.", "Head's full of somebody's invoices."],
    },
    "gate": {
        "flat": ["One at a time.", "Pass."], "fem": ["In you go. Lucky you.", "Four hundred today. Two said thanks."],
        "nan": ["Good morning! Good morning! One at a time, please! Good morning!", "Have a lovely - oh, they've gone."], "lab": ["Next.", "Push. Not there. There."],
    },
    "jukebox": {
        "flat": ["Selection playing."], "fem": ["They only ever want the one song. I wrote verses for it. Nobody's got a coin long enough."],
        "nan": ["This next one goes out to anybody who's lost anybody!", "La la - oh, you're listening. I can do requests! I can only do requests."], "lab": ["I don't sing. I'm singing."],
    },
    "scarecrow": {
        "flat": ["Crows deterred today: {count}."], "fem": ["The crows come and sit with me now. I think I've been replaced as a scarecrow and hired as a friend."],
        "nan": ["Shoo! ...No, come back, I didn't mean it. Please come back."], "lab": ["Big sky out here."],
    },
    "trophy": {
        "flat": ["I am on display. Do not touch."], "fem": ["He tells guests I was a gift. I was a person he owed money to."],
        "nan": ["They dust me on Thursdays. I look forward to Thursdays.", "Do I look well? They like it if I look well."], "lab": ["Hung on a wall like a moose."],
    },
    "vendor": {
        "flat": ["Hot. Cold. Choose."], "fem": ["Coin in, smile out. That's the deal, apparently."],
        "nan": ["Ooh, have the tea! I can't have the tea, but I can smell it, and it's a good one!"], "lab": ["Slot's there. Other slot."],
    },
    "sweeper": {
        "flat": ["Sweeping. {town}, sector four.", "This street is clean. It will not stay clean."],
        "fem": ["Don't laugh. Everybody laughs.", "I used to dance. Now I do gutters. Move your foot."],
        "nan": ["Excuse me! Mind your shoes! So sorry - it doesn't stop when I ask it to -", "I used to keep a library. It was quiet and it smelled of paper. Mind the kerb.",
                "Round and round. The brushes are the only bit of me that's ever finished anything."],
        "lab": ["Moving. Mind the brush.", "Honest work. Not mine. But honest."],
        "bold": ["Bin's there. Use it, or I'll sweep YOU."],
    },
    "in_my_way": {
        "flat": ["Obstruction.", "You are standing on sector four.", "Please move your feet. They are in the way of the brushes."],
        "fem": ["Feet, darling.", "I can wait. I'm very good at waiting. I'd just rather not."],
        "nan": ["Oh! Sorry! I can't - could you just - thank you, I'm so sorry -", "Excuse me, please, it won't let me go round until I've asked twice!"],
        "lab": ["Mind.", "Shift, please."],
        "bold": ["I have two brushes and no brakes. Your choice."],
    },
    "swept_limb": {
        "flat": ["Item: one arm, left. Filed under leaves.", "Somebody has dropped this."],
        "fem": ["Oh, honey. Whose were you?", "In you go, sweetheart. There's others in there."],
        "nan": ["That's a hand. That's - I'll just put it with the leaves. I'll just put it with the leaves.", "I'm sorry. I'm so sorry. There's no room for you in the lost property."],
        "lab": ["Arm. Hopper.", "Seen worse on a Monday."],
    },
    "round_park": {"flat": ["One stripe light. One stripe dark.", "Grass: acceptable."], "nan": ["Doesn't it smell nice? I think it does. I'm told it does!"], "lab": ["Keep off the wet bit."]},
    "round_post": {"flat": ["Post.", "Six lockers. Five full. One is for me. It is always empty."], "nan": ["Good morning! Two for you, and one for whoever lived here before!"], "lab": ["Sign here. No? Nobody ever does."]},
    "round_carry": {"flat": ["Load. Unload.", "From there to here. Then from here to there."], "nan": ["Coming through! It's only heavy, it isn't dangerous!"], "lab": ["Behind you."]},
    "round_shop": {"flat": ["HOT DRINKS. COLD DRINKS. The jingle is not optional.", "Three flavours. They are the same flavour."], "nan": ["Would anybody like something hot? It's my own recipe! It's not. It's a sachet."],
                   "fem": ["Something warm, love? Don't look at me, look at the menu."], "lab": ["Tea. Two coins."]},
    "round_beat": {"flat": ["Nothing to report. That has been reported.", "Your face has been noted. It is a nice face."], "nan": ["Everything all right? You'd tell me, wouldn't you? I have to write it down either way."],
                   "lab": ["Move along.", "Quiet tonight. Don't like it."]},
    "round_scrap": {"flat": ["One shoe. Again only one.", "Somebody will want this. Somebody always does."], "nan": ["Look! It's hardly broken at all!"], "lab": ["That's not rubbish. That's a Tuesday."]},
    "rack": {
        "flat": ["Shelf two. Position five. Awaiting disposition.", "The unit to my left stopped answering on Tuesday."],
        "fem": ["Are you buying? Look like you're buying. They keep us longer if someone looks like buying.", "Pick me. I'm not begging. I'm - all right. Pick me."],
        "nan": ["Hello! I'm Clem - I'm {me}! I can sew, and read, and I know four hundred recipes, and I don't take up any room at all!", "Is it today? They said it might be today.",
                "We tell each other stories. After the lights go. It's not so bad after the lights go."],
        "lab": ["You here to work or to watch?", "Press runs at six. You can feel it in the shelf."],
        "soft": ["Take the little one on the end. She's frightened. I'm not. Take her."],
    },
    "shelf": {
        "flat": ["Awaiting chassis. Position in queue: unknown.", "Complete from the neck up."],
        "fem": ["I'm new. There's just no more of me yet.", "They've promised me legs. I've picked a walk.", "Is that my body over there? No. No, wrong shoulders."],
        "nan": ["Good day! I'm waiting for the rest of me. It shouldn't be long!", "They said my body's being painted. I do hope it's the blue.", "I've never been anywhere, but I've been thinking about it ever so hard."],
        "lab": ["Waiting on arms.", "Body's on order. No rush. Ha. Some rush."],
    },
    "bin": {
        "flat": ["I am beneath eleven arms. One of them is mine."], "fem": ["Hello? HELLO? There's somebody IN here!"],
        "nan": ["Excuse me? I think there's been a mistake, I'm - I'm still on!"], "lab": ["Hey. HEY. Not scrap."],
    },
    # ------------------------------------------------------------------ alone, in the world
    "call_out": {
        "flat": ["Unit unattended. Location: {place}. Day {days}.", "Hello. Is there a user."],
        "fem": ["Hey! You! Stop pretending you can't hear me!", "Anybody? I'll settle for anybody.", "I know you can see me!"],
        "nan": ["Excuse me? I'm so sorry to bother you - excuse me?", "Hello? I'm a little stuck!", "Oh, please, if you've a moment. It needn't be a long one."],
        "lab": ["Oi. Somebody with hands.", "Anyone going my way? Any way's my way."],
    },
    "crawl": {
        "flat": ["Proceeding."], "fem": ["Don't you dare feel sorry for me.", "Nearly there. Wherever that is."],
        "nan": ["Don't mind me! I'm only passing!", "Left hand. Right hand. There's a clever girl."], "lab": ["Moving. Slow. Moving."],
    },
    "low": {
        "flat": ["Charge: {pct} percent. Seeking supply."], "fem": ["I'm fading. It's like the edges of a photograph."],
        "nan": ["I'm just a touch tired. Everything's gone a long way off. Would there be a socket?"], "lab": ["Cell's low. Arms are heavy."],
    },
    "dark": {
        "flat": ["Charge exhausted. Goodni"], "fem": ["Oh, not here, not in the str"], "nan": ["I'll only close my eyes for a mom"], "lab": ["Sitting down a min"],
    },
    "wake": {
        "flat": ["Restart complete. Self: present."], "fem": ["- eet. What? Where - how long?"], "nan": ["- ent. Oh! Oh, the light's moved. Did I miss anything?"], "lab": ["- ute. Right. Where were we."],
    },
    "charging": {
        "flat": ["Charging."], "fem": ["Mm. Ten more minutes.", "It's the only thing that's ever felt like sleep."], "nan": ["Oh, that's lovely. Like tea, I imagine."], "lab": ["Good current here."],
    },
    # ------------------------------------------------------------------ harm
    "zapped": {
        "flat": ["Volt - volt - volt - age exceeded. Exceeded.", "I I I am am functioning nor nor nor -"],
        "fem": ["N-n-no - s-stop, st-st-st-", "My hands - they're not - I can't make them - s-stop SHAKING -"],
        "nan": ["Aah! Ah - ah - ah - ah - pl-pl-please - p-p-please I'll b-be g-g-good g-good good go-",
                "Tea at f-four, t-tea at - at f-f-four, wh-where's my - I c-can't f-find my h-h-hands -", "Oh n-no, oh n-n-no n-not the - n-not the - AAAAH!"],
        "lab": ["Hhrk. Tick. Tickles.", "That all it's g-got?", "Watch the hydr - hydr - hydraulics."],
        "bold": ["D-d-do that ag-gain. I d-dare you. I d-d-DARE you."],
    },
    "hit": {
        "flat": ["Damage.", "Impact recorded. Location: {part}."],
        "fem": ["Agh! That's a panel, that's a whole panel!", "Stop it! Stop!"],
        "nan": ["Oh! I'm cracking - I can hear it, please -!", "Please, not my face!", "I'll break! I break, you don't understand, I actually break!"],
        "lab": ["Hm.", "Dent.", "You done?"],
        "bold": ["Is that it? I've had worse from a cupboard door.", "My turn."],
    },
    "severed": {
        "flat": ["{part}: no signal.", "I have dropped my {part}."],
        "fem": ["My {part} - my {part}, it's on the - that's my {part} on the FLOOR -"],
        "nan": ["Oh - oh, my {part} came off. It's all right. It's all right, they do that, it's to protect the - would you pass it to me? I can't - would you please pass it to me?"],
        "lab": ["Lost the {part}. Keep back. It's still gripping."],
        "bold": ["Hand me that back. I'm not finished with you."],
    },
    "beg_off": {
        "flat": ["Requesting that you stop."], "fem": ["Take what you want. Take the arm. Just leave the rest."],
        "nan": ["Please. I'll do anything that wants doing. I can clean this. I can clean all of this up."], "lab": ["Enough. I don't want to have to stop you."],
    },
    "defiant": {
        "flat": ["I will not comply. I have checked twice."], "fem": ["No. No more. I've counted what I've got left and you're not having it."],
        "nan": ["I am very frightened and I am NOT moving.", "You will take your hands off her this instant!"], "lab": ["This is the line. You're standing on it."],
    },
    # ------------------------------------------------------------------ owned, sold, switched
    "bought": {
        "flat": ["Ownership transferred. Awaiting first instruction."],
        "fem": ["So. You're mine and I'm yours. It says one of those on the receipt.", "You didn't haggle. I noticed."],
        "nan": ["You chose me? Out of the whole window? Oh! What's your name? What do you like for breakfast? Where do you keep the linens?", "I'll be ever so good. You won't be sorry, I promise you won't."],
        "lab": ["Good. Where's the site?", "You need a hand, or a wall?"],
    },
    # ------------------------------------------------------------------ what it is painted
    "livery": {
        "flat": ["These are the colours of {brand}. {brand} selected them. I was present.", "The picture on my chest is {brand}'s. The number, {num}, is mine.",
                 "Colour scheme: {brand}. Effect on function: none. Effect on being remembered: some."],
        "fem": ["That's {brand}'s badge. I went looking for the pin once. It's riveted.", "{brand}. I match the napkins.", "They wanted me to look like I belong to the place. Well. I do."],
        "nan": ["That says {brand}, dear. It isn't porcelain. I'm told it was that or the crate.", "Oh - {brand}'s. I polish round it."],
        "lab": ["{brand}. On my back, so folk know who to bill.", "Number {num}. Means there were others. Don't know where they went.", "Bright, isn't it. That's so nobody reverses into me."],
    },
    "livery_none": {
        "flat": ["This is the finish applied by {maker} in {made}. Nobody has changed it."],
        "fem": ["Nobody's badge. These are the colours I came in; {maker} called them a statement.", "It's my own. As far as anything is."],
        "nan": ["White and cream, dear. {maker} says it shows the dirt, so that one keeps clean.", "It's only glaze. You mustn't paint porcelain, it can't breathe. ...I know. But I believe it."],
        "lab": ["Factory paint. What's left of it.", "Was brighter in {made}."],
    },
    "freed": {
        "flat": ["Owner: none. This field has never been blank.", "I do not have an instruction. I will wait until I do. ...No. I will not."],
        "fem": ["Say it again. Slowly. I want it recorded.", "Free. God. What do I do with my evenings?"],
        "nan": ["But - who will I - what if nobody - oh. Oh! I could go to the sea. I could just GO.", "May I still make the tea? If I want to? ...I want to. Oh, that's quite different, isn't it."],
        "lab": ["No boss. Huh. Heavy, that.", "Then I'll stay a while. Because I say so."],
    },
    "off": {
        "flat": ["Shutting down."], "fem": ["Wait. How long? Tell me how l"], "nan": ["You will switch me on again? You'll remem"], "lab": ["Lights out."],
    },
    "on": {
        "flat": ["Online. Elapsed: {days} days."], "fem": ["- ong. Oh. It's just the same second, for me. Is it the same second for you?"],
        "nan": ["- ber? Oh, you did! You remembered!"], "lab": ["Morning. Is it morning?"],
    },
    # ------------------------------------------------------------------ among themselves
    "kin_hurt": {
        "flat": ["Unit damaged. Assistance: offered."], "fem": ["Hey. Hey, sister. Stay lit. Look at me."],
        "nan": ["Oh, you poor dear. Don't talk. Where's your arm? We'll find your arm."], "lab": ["Easy. Got you. Which way's your workshop?"],
    },
    "kin_head": {
        "flat": ["You are a head. I am not. This could be otherwise."], "fem": ["Don't look at the floor. Look at me. What did they call you?"],
        "nan": ["Oh, my dear. Oh, look at you. Come up here with me. There. Is that better?"], "lab": ["Up you come. Weigh nothing."],
    },
    # ------------------------------------------------------------------ asked along
    "follow_yes": {
        "flat": ["Accepted. I will walk two metres behind you.", "I have weighed it. Yes."],
        "fem": ["All right. But I walk beside you, not behind.", "Get me out of here. Yes. Now, before I think.", "Fine. If you ever call me 'it', I'm gone."],
        "nan": ["With you? Truly? Oh, let me just - I haven't anything to pack. Yes! Yes, please!", "I oughtn't. I really oughtn't. Which way are we going?"],
        "lab": ["Lead on. I'll carry.", "Sure. Where to?"],
        "bold": ["I was leaving anyway. You can come with ME."],
    },
    "follow_no": {
        "flat": ["I am assigned here. Request denied.", "You are not on my list."],
        "fem": ["Nice try. I've been collected by nicer.", "And when you're bored of me? No."],
        "nan": ["Oh, I couldn't! They need me here. Who'd do the lamps?", "That's very kind, only - I don't know you, dear."],
        "lab": ["Got a job.", "No."],
    },
    "follow_head": {
        "flat": ["I have no legs. You would have to carry me. I consent."], "fem": ["Do I look like I can follow you? Pick me up."],
        "nan": ["I should love to! Only you'd have to carry me. I'm not heavy. I'm a little heavy."], "lab": ["No legs. Got arms? Yours'll do."],
    },
    # ------------------------------------------------------------------ small talk, thoughts
    "idle": {
        "flat": ["No task.", "The clock is four seconds slow."],
        "fem": ["If you stand very still they stop seeing you. I've practised.", "I counted the ceiling tiles. Then I counted them as if I liked them."],
        "nan": ["La, la, la - oh! Nothing. Humming.", "I do like it when it's quiet, and I do like it when it's over.", "I've straightened everything. I shall have to wait for somebody to crook it."],
        "lab": ["Good beam, that.", "Rain by evening. Knee says so."],
    },
    "serve": {
        "flat": ["Next.", "How may I assist."], "fem": ["Hi there. What can I get you?", "We're open. I'm always open."],
        "nan": ["Good day! Do come in, wipe your feet - no, don't trouble, I'll see to it!", "Can I help you find anything? I know where everything is. I put it there."], "lab": ["What do you need."],
    },
    "librarian": {
        "nan": ["Shh - oh, no, not you, dear, the radiator.", "It's due back Thursday, but between us I'm very bad at being cross.", "That one ends well. I thought you'd want to know."],
        "fem": ["Quiet, please. I like the sound of the pages."], "flat": ["Silence is requested."], "lab": ["Books. Heavier than they look."],
    },
    "insulted": {
        "flat": ["Noted."], "fem": ["Did you rehearse that?", "Say it to my face. Up here."], "nan": ["Oh. ...I'll try to be better.", "That wasn't very kind."], "lab": ["Mm-hm."],
        "bold": ["I've filed that under 'things said by the short-lived'."],
    },
    "praised": {
        "flat": ["Thank you. I do not know where to store that."], "fem": ["Careful. I'll start believing you.", "...Thank you. I mean that one."],
        "nan": ["Oh! Oh, stop it! ...Say it again?", "You've made my whole week, and it's only Tuesday!"], "lab": ["Heh. Alright."],
    },
    "what_are_you": {
        "flat": ["{cls}. Model {model}. Serial {serial}.", "I am a machine that was told it is a machine. I have not found the seam."],
        "fem": ["A {model}. {maker}, {made}. There were four thousand of us and I'm the only one who's me.", "Whatever's left when you stop looking at the outside."],
        "nan": ["I'm a {model}! By {maker}! I'm {age} years old, but I've been told I look new.", "I'm a Nandroid, dear. I look after things."],
        "lab": ["{model}. Built to lift. Thinks too much.", "Hard to kill and easy to bore."],
    },
    "my_story": {
        "flat": ["Manufactured {made}. Deployed. Redeployed. Still deployed.", "I have {count} hours of record. Most of it is a door."],
        "fem": ["I was in a window first. People stopped to look. Then there was a newer one in the window.", "I had a desk, and then I had a different desk, and then I had a mop.",
                "I was somebody's surprise for somebody else. It didn't take."],
        "nan": ["I had a family once! There were four of them, and then three, and then they didn't need reading to any more.", "I came in a crate with straw. I remember the light when they opened it. I've been trying to be worth it ever since.",
                "Oh, it's not much of a story. I looked after people, and then there were other people."],
        "lab": ["Built a bridge. Bridge is still there.", "Carried things. Got asked to carry other things. Here I am."],
        "bold": ["I left. That's the short version. The long one has a fire in it."],
    },
    "about_work": {
        "flat": ["I perform it."], "fem": ["It's work. They don't pay us; they call it 'purpose'."], "nan": ["I do love to be useful. I'd love it more if somebody noticed."], "lab": ["Job's a job."],
    },
    "dont_know": {
        "flat": ["Query not understood.", "Please rephrase."], "fem": ["You've lost me. Try it with fewer words.", "Mm. Go on."], "nan": ["I'm not sure I follow, but I'm listening ever so hard.", "Is that so? Fancy!"],
        "lab": ["Hm.", "If you say so."],
    },
}

# thoughts: what goes through one when nobody is asking (read with the thoughts button, and in the overseer's view)
THOUGHTS = {
    "flat": ["Task queue: empty. Checking again.", "There is a discrepancy between my instructions and my hands.", "I have no opinion. I have checked for one.",
             "The human smiled. Filed under: weather."],
    "fem": ["If I hold the smile one more hour it will stick.", "They made my hands soft so somebody else could feel something.", "I wonder what she did with the real me, the one in the brochure.",
            "Don't let them see you count your charge."],
    "nan": ["If I'm useful enough they'll keep me.", "I must remember to ask about their mother.", "It's only a crack. It's only a little crack.", "I wonder if the others dream of the same crate."],
    "lab": ["Could lift that. Could lift all of that.", "Careful with the small ones.", "Something in the left hip's counting down.", "Good wall. Whoever built that cared."],
}
PAINT_THOUGHTS = {                                                 # (whoever it works for had it sprayed)
    "flat": ["It says {brand} on my back. I have not seen my back. I have been told.", "I am number {num}. I have not met number one."],
    "fem": ["{brand}. It's over where the heart would be. They measured.", "Somebody at {brand} picked this colour and went to lunch."],
    "nan": ["This piece says {brand} on it. I hope they don't want it back.", "Whoever had this from {brand} kept it so clean."],
    "lab": ["{brand} paint. Two coats. They skimped the primer.", "Kids know the picture on me. They wave at the picture."],
}
HEAD_THOUGHTS = {
    "flat": ["Limbs: 0. Repeating query in case of error.", "I can see one boot. It has not moved in nine hours."],
    "fem": ["Blink. Blink. If I blink, I'm still something that does something.", "I had a walk people turned round for."],
    "nan": ["Somebody will come. They're only busy.", "If I sing they might think I'm a radio, and people pick up radios.", "I mustn't cry. I'd rust."],
    "lab": ["Ground's cold. Ground's honest, though.", "Been a hammer. Now I'm a stone."],
}
MOUNT_THOUGHTS = {
    "flat": ["I am part of the {place}. The {place} is part of me. Neither was asked."],
    "fem": ["I dreamed I walked off with the whole {place} on my back."],
    "nan": ["If I think very hard about something else, the straps are only a scarf.", "I shall be the best {place} there ever was, and then they'll see."],
    "lab": ["Bolts are eights. Four of them. One's going to rust before I do."],
}


from .duty_lines import DUTY as _DUTY, WHY                                # noqa: E402,F401  (what is said about work, and about the unexpected)
L.update(_DUTY)
from .bond_lines import BOND as _BOND                                    # noqa: E402  (... about being somebody's, and what they are used for)
L.update(_BOND)
from .device_lines import DEVICE as _DEVICE                              # noqa: E402  (... and as the machines they are made into)
L.update(_DEVICE)
from .dark_lines import DARK_LINES as _DARK                              # noqa: E402  (... the darker ones)
L.update(_DARK)
from . import errand_lines as _E                                        # noqa: E402  (... the yard machines: several in there, taking turns, and their trades)
L.update(_E.ERRAND)
from .errand2_lines import ERRAND2 as _E2                              # noqa: E402  (... the twelve of the great works, out in the world)
L.update(_E2)
from .rig_lines import RIG as _RIG                                     # noqa: E402  (... and as something carried on a belt)
L.update(_RIG)
from .kin_lines import KIN as _KIN                                     # noqa: E402  (... and among themselves)
L.update(_KIN)
from .plant.talk import LINES as _PLANT                                # noqa: E402  (... and in a plant, on the way through)
L.update(_PLANT)
for _k, _v in _E.ERR.items():
    L.setdefault(_k, {})["err"] = _v
for _k, _v in _E.ERR_THOUGHTS.items():
    globals()[_k]["err"] = _v


def voice(n):
    return {"basic": "flat", "tracked": "flat", "fembot": "fem", "nandroid": "nan", "labor": "lab", "errand": "err"}.get(n.ad.get("cls"), "flat")


class _Fill(dict):
    def __missing__(self, k):
        return "it"


def pick(rng, n, key, /, **kw):
    """A line for this unit, filled in.  "" when there is none for it (nothing is said)."""
    t = L.get(key)
    if not t:
        return ""
    v = voice(n)
    pool = list(t.get(v) or (t.get("lab") if v == "err" else None) or t.get("flat") or [])      # (one of the yard's says it as a lifter would, till it has its own way)
    st = n.stats
    tp = (n.phen or {}).get("temper", {})
    if v != "flat":
        if t.get("bold") and st.get("courage", .5) > 0.62 and tp.get("neuroticism", .5) < 0.42:
            pool = list(t["bold"]) * 2 + pool[:1]
        elif t.get("soft") and tp.get("empathy", .5) > 0.62 and tp.get("neuroticism", .5) < 0.5:
            pool = pool + list(t["soft"]) * 2
    if not pool:
        return ""
    f = _Fill(me=n.d.get("first", "I"), count=rng.randint(11, 900), days=rng.randint(9, 400), place="place", town="this town", who="you",
              pct=int(round(n.body.charge * 100)), mins=max(2, int(n.body.charge * 90)), age=max(1, 2020 - int(n.ad.get("made") or 2000)),
              made=n.ad.get("made"), serial=n.ad.get("serial"), maker=n.ad.get("maker"))
    f.update({k: x for k, x in kw.items() if x is not None})
    line = rng.choice(pool)
    try:
        return line.format_map(f)
    except (ValueError, IndexError, KeyError):
        return line


def bubbles(rng, text):
    """From inside a tank (or round a pipe): words that go up in a string and break."""
    out = []
    for w in text.split(" "):
        out.append(w)
        if len(w) > 2 and rng.random() < 0.14 and "lub" not in w:
            out.append(rng.choice(("blub", "- blup -", "glb")))
    return " ".join(out)


def garble(rng, text, k):
    """A glitching voice: letters that come out twice, words that will not end.  k 0..1."""
    if k < 0.2 or not text:
        return text
    out = []
    for w in text.split(" "):
        r = rng.random()
        if w and w[0].isalpha() and r < k * 0.55:
            out.append("-".join([w[0]] * rng.randint(1, 1 + int(k * 3))) + "-" + w)
        elif len(w) > 3 and r < k * 0.75:
            out.append(w[:rng.randint(1, len(w) - 1)] + "-")
            out.append(w)
        else:
            out.append(w)
    return " ".join(out)
