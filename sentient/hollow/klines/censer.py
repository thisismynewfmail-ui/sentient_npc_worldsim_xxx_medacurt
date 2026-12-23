"""The Lull Censer's words (plan.md 0.3).  It holds nobody, so nobody speaks from inside it: what the women under it say of
the haze is the ambient word's (captive_lines "amb.haze").  Here: what one says who sees it for the first
time, the panel's answers and the hive's log."""

LINES = {
    "sight.censer": [
        ("What is that, up there? It moves when we're frightened. Watch it.", "What the hell is that, up there? It moves when we're frightened. Watch it."),
        ("Somebody hung a ribcage from the roof and left a fire burning in it.", "Somebody hung a damn ribcage from the roof and left a fire burning in it."),
        ("Look at the spikes on it. They shake, and nobody has touched it.", "Look at the spikes on it. They shake, and nobody has bloody touched it."),
        ("My grandmother's church had one of those. Hers never listened to me.", "My grandmother's church had one of those. Hers never damn well listened to me."),
    ],
}
THOUGHTS = {
    "sight.censer": ["It trembles when we do. So it can hear us.", "Whatever is burning in there, I am not going to breathe it gladly.",
                     "If it wakes when we're afraid: slow, then. Count to ten."],
}
PERSONA = None
WORDS = {}
PAINS = None

DONE = {
    ("censer", "purge"): "The vault inhales. Violet climbs the spine out of the tiers, and the air below comes cold and clean.",
    ("censer", "brake"): "The spine locks. The urn shudders once and hangs still over them.",
    ("censer", "cap"): "Black plates close over the gills. Behind them something tries to exhale, and cannot.",
    ("censer", "crack"): "The glass splits from belt to foot. The ember goes out behind the gills, and the level sinks and sinks.",
    ("censer", "canister"): "It comes loose with a suck of air: four cakes of resin, sweet and cold.",
}
LOG = {
    ("censer", "breath"): "It breathed: disquiet {d} ({why})",
    ("censer", "still"): "The breath was cut short ({why})",
    ("censer", "purge"): "The vault drew the haze up",
    ("censer", "braked"): "The swing was braked",
    ("censer", "swings"): "The swing was let go ({why})",
    ("censer", "capped"): "The censer capped",
    ("censer", "uncapped"): "A Wright drew the cap from the gills",
    ("censer", "refill"): "Resin poured: {n} breaths in the glass",
    ("censer", "sealed"): "The cracked glass was sealed with resin",
    ("censer", "dry"): "The glass is dry",
}
