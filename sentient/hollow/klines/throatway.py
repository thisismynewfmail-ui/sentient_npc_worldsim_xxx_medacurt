"""Her words in the Throatway Station: a dark, ribbed car, a hatch that shuts, and the feeling of floors going by.  A carter who
counts turnings, a dairywoman who will not be hurried, a girl from the quarries who puts her boot in every door - each knows
something about being carried.  (plain, strong): the strong line is its own, or says what she would not say aloud."""

LINES = {
    "throatway.enter": [
        ("In there? There's no window. There's not even a handle.", "In there? There's no window. There's no damned handle."),
        ("I'll walk. Show me the stairs and I'll walk.", "Show me the stairs, damn you, and I'll walk."),
        ("It has a seat. Somebody thought about where I'd sit.", "It has a seat. Some bastard thought about where I'd sit."),
        ("My father's cart had more room, and it carried turnips.", "My father's cart had more room than this, and it carried bloody turnips."),
        ("Where does it go? You could at least say where it goes.", "Where the hell does it go? You could at least say."),
    ],
    "throatway.curl": [
        ("Knees up, head down. Small things travel well.", "Knees up, head down. Let the damned thing think I'm luggage."),
        ("Breathe through the nose. It's only a cupboard. I've hidden in cupboards.", "It's only a cupboard. A bloody awful one."),
        ("I can hear my own coat. That's how quiet it is.", "I can hear my own coat. Gods, it's quiet."),
        ("The wall's warm at my back. I wish it weren't.", "The wall's warm at my back. Hell, I wish it weren't."),
        ("If {kin} were here we'd be laughing. Nearly.", "If {kin} were here we'd be laughing. Damn near."),
    ],
    "throatway.count": [
        ("Eleven, twelve - a bend, left - thirteen.", "Eleven, twelve - left, the bastard - thirteen."),
        ("Down is in the stomach. Up is in the knees. That was up.", "Down's in the stomach, up's in the knees. That was bloody up."),
        ("Two ribs, a gap, two ribs. That's a floor. I've passed one floor.", "Two ribs, a gap, two ribs. One damned floor. I've got you now."),
        ("I drove the road to {town} in fog. You count, and you don't guess.", "I drove to {town} in fog thick as hell. You count, you don't guess."),
        ("Don't talk to me. I'm counting.", "Don't bloody talk to me. I'm counting."),
    ],
    "throatway.wedge": [
        ("My boot's in the way? What a pity.", "My boot's in the way? What a damned pity."),
        ("Close on that, then. Good leather, that is.", "Close on that, you ugly thing. Good leather, that is."),
        ("I've kept a door open on a worse landlord than you.", "I've kept a door open on worse bastards than you."),
        ("Not yet. Not yet. I'm still looking at the lamps.", "Not yet, damn it. I'm still looking at the lamps."),
    ],
    "throatway.call": [
        ("Is anyone on the other side of this? Knock! Just knock!", "Is any damned soul out there? Knock! Just knock!"),
        ("I'm in the car! The one by the iris! My name's {first}!", "I'm in the bloody car! By the iris! My name's {first}!"),
        ("Hello? It swallows sound, this wall. Hello!", "Hello? Damn this wall, it eats every word. Hello!"),
        ("Whoever's out there - which floor is this?", "Whoever the hell's out there - which floor is this?"),
    ],
    "throatway.panic": [
        ("The wall's too near - it's too near - open it!", "The wall's too near - open the damned thing - open it!"),
        ("There's no air in here - there's no air -", "There's no bloody air in here - there's no air -"),
        ("I can't stand up. Let me stand up. I only need to stand up!", "I can't stand up. Damn you, let me stand up!"),
        ("It's moving - I can't see where - stop, stop it!", "It's moving - gods, I can't see where - stop it!"),
    ],
    "throatway.despair": [
        ("Every time it opens it's somewhere further from home.", "Every damned time it opens it's further from home."),
        ("Nobody's coming. They've put me on a shelf and forgotten me.", "Nobody's coming. They've shelved me like a bloody jar."),
        ("{kin} wouldn't know which floor to look on.", "{kin} wouldn't know which damned floor to look on."),
        ("Let it go or let it stop. I don't mind which.", "Let it go or let it stop. I don't give a damn which."),
    ],
    # ---- what the station does (the row's events)
    "throatway.hatch": [
        ("There goes the light. All right. All right.", "There goes the light. Hell. All right."),
        ("It didn't slam. I'd rather it had slammed.", "It didn't even slam. I'd rather the damned thing had slammed."),
        ("Wait - I hadn't finished looking!", "Wait, damn you - I hadn't finished looking!"),
        ("That's a good seal. My ears felt it.", "That's a bloody good seal. My ears felt it."),
    ],
    "throatway.swallow": [
        ("Oh - oh, it's swallowed us - hold on, hold on -", "Oh hell - it's swallowed us - hold on -"),
        ("My stomach's still on the last floor.", "My stomach's on the last floor, damn it."),
        ("That was a breath. The wall took a breath, and I went with it.", "The bloody wall took a breath, and I went with it."),
        ("Faster than a horse. Faster than anything should be, in the dark.", "Faster than a horse. Too damned fast, in the dark."),
    ],
    "throatway.dock": [
        ("It's stopped. Soft as a boat. Why does that make it worse?", "Stopped. Soft as a boat. Why the hell is that worse?"),
        ("That's a different hum. This is a different floor.", "That's a different hum. Damn me, a different floor."),
        ("Somebody's outside. Or it's only cooling. Somebody's outside.", "Some bastard's outside. Or it's only cooling."),
        ("Give me a moment. My legs think we're still going.", "Give me a damned moment. My legs think we're still going."),
    ],
    "throatway.coast": [
        ("It's lost its breath. Ha! It ran out of breath!", "It's out of breath. Ha! The bastard ran out of breath!"),
        ("We're rolling. Nobody's pushing. We're only rolling.", "Nobody's pushing. We're only bloody rolling."),
        ("It opened by itself. Remember that. It opens when it's weak.", "It opened by itself. Remember that, damn it. It opens when it's weak."),
        ("This isn't where they meant me to be. Good.", "This isn't where they meant me to be. Bloody good."),
    ],
    "throatway.open": [
        ("Air. That's plain, cold, ordinary air.", "Air. Damn, that's plain cold ordinary air."),
        ("It's open, and there's nobody. Is that a trick?", "It's open, and not a damned soul. Is that a trick?"),
        ("Slowly. One foot. The floor's still swinging.", "Slowly. One foot. Hell, the floor's still swinging."),
        ("They sent for me and they didn't come. I'd be cross, anywhere else.", "They sent for me and didn't bloody come. I'd be cross, anywhere else."),
    ],
    "throatway.air": [
        ("Oh, that's better. Whoever did that, that's better.", "Oh, that's better. Bless whoever the hell did that."),
        ("I can smell stone. I never thought I'd be glad of stone.", "I can smell stone. Never thought I'd be so damned glad of stone."),
        ("Leave it so. Please. A crack is plenty.", "Leave it so, for pity's sake. A damned crack is plenty."),
        ("My head's stopped turning. Thank you.", "My head's stopped bloody turning. Thank you."),
    ],
    # ---- said by a woman in another device of the hall when she first sees it (the row's amb.sight)
    "sight.throatway": [
        ("Somebody went into the wall. In a barrel. Into the wall.", "Somebody went into the damned wall. In a barrel."),
        ("When that ring opens, the hair lifts on my neck. Every time.", "When that ring opens the hair lifts on my neck. Every bloody time."),
        ("So that's how they never come back past us.", "So that's how the poor devils never come back past us."),
        ("I counted to nine, and it came up empty.", "Nine, I counted, and it came up damned empty."),
    ],
}

# what she does not say
THOUGHTS = {
    "throatway.enter": ["Look for a hinge. Everything has a hinge.", "Somebody's hair is on the seat back. Fair hair.", "Don't let them see me look at the hatch."],
    "throatway.curl": ["If I don't touch the walls there are no walls.", "Hands on my knees. They're my knees. That's something.", "I was born in a smaller room than this."],
    "throatway.count": ["Two ribs, a gap. Two ribs, a gap. Keep it.", "Left, up, left. Say it backwards for the way home.", "If I learn the way, it's a road. I know roads."],
    "throatway.wedge": ["It slowed. It felt my boot, and it slowed.", "Every second it's open I can see the lamps.", "They can pull my foot in. They'll have to bend down for it."],
    "throatway.call": ["My voice came back so small.", "Knock twice if you're a person.", "Save some breath for the next floor."],
    "throatway.panic": ["Up, up, there's no up -", "Not a box. Not a box. Not a box.", "Find the seam. Where's the seam?"],
    "throatway.despair": ["It's restful, being parcel. That frightens me.", "I left the lamp burning at home. It'll be out by now.", "Which floor do they stop on?"],
    "throatway.hatch": ["That's the last of the lamps.", "It took three breaths to close. Remember three.", "I said I wouldn't shout. I haven't shouted."],
    "throatway.swallow": ["Don't be sick. Don't be sick in here.", "Up is home. Was that up?", "It isn't falling. Falling has an end."],
    "throatway.dock": ["Which floor? Listen. Which floor?", "I hope it's the Keeper with the slow hands, if it must be one.", "I'm not getting up first."],
    "throatway.coast": ["So it needs breath, like me.", "Somebody did that. Somebody might have done that.", "It's weak. They won't say so. I saw."],
    "throatway.open": ["Left foot. Hold the rim. Now look.", "There's a stair somewhere. There has to be a stair.", "If I sit still they'll find me sitting. So."],
    "throatway.air": ["Somebody out there thinks I need air.", "That's kindness. I'd forgotten the size of it.", "Breathe it slowly. Make it last."],
    "sight.throatway": ["Not me. Not in that.", "It breathes in before it takes one.", "Nine heartbeats, from ring to ring."],
}

PERSONA = ("You sit upright in the dark in a narrow ribbed car, on a low padded seat, your knees drawn up and your hands on them. The wall is close "
           "behind your back and close before your face; a side hatch has slid shut and there is no handle on your side of it. Nothing holds you but "
           "the size of the thing. The hive sends people from floor to floor in it: the wall takes a breath, the car is swallowed by a tube, and it "
           "stops at another station so softly that only your stomach knows. Nobody sends it until somebody waits at the other end, and if nobody "
           "comes it opens by itself. You can count the bends, call through the hull, put a foot in the hatch while it closes, or sit small and wait.")

WORDS = {"curl": "sitting small in the capsule", "count": "counting the bends of the tube", "wedge": "holding the hatch with her foot",
         "call": "calling through the hull", "panic": "fighting for room in the capsule", "despair": "waiting to be fetched from the capsule"}
PAINS = "a car too narrow to stand in, and a floor that keeps falling away"      # a "why" in HER voice

# the panel's answer to a verb, and the hive's log: cold, clinical, wrong about people
DONE = {("throatway", "equalise"): "The lung in the car's wall fills. The hatch loosens on its rail.",
        ("throatway", "air"): "A crack of the hall's air goes in. She stops holding her breath.",
        ("throatway", "reroute"): "The tube turns over in its sleep. A car comes about.",
        ("throatway", "free"): "The hatch slides back. She puts one foot out, and holds the rim.",
        ("throatway", "bleed"): "The valve screams, and the tubes go slack. Everything in them is rolling now.",
        ("throatway", "wheels"): "The three wheels bite. The iris will send nothing for two hours."}
LOG = {}
