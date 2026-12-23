"""The Lull Censer's words (plan.md 0.3).  It holds nobody, so nobody speaks from inside it: what the women under it say of
the haze is the ambient word's (captive_lines "amb.haze").  Here: the panel's answers and the hive's log."""

LINES = {}
THOUGHTS = {}
PERSONA = None
WORDS = {}
PAINS = None

DONE = {
    ("censer", "purge"): "High vents grind open. Cold air pours down the tiers and the violet thins.",
    ("censer", "brake"): "The chain bites. The urn shudders once and hangs still over them.",
    ("censer", "cap"): "Black plates close over the gills. Behind them something tries to exhale, and cannot.",
    ("censer", "crack"): "The glass splits from belt to foot. Amber runs down the roots and away through the grate.",
    ("censer", "canister"): "It comes loose with a suck of air: four cakes of resin, sweet and cold.",
}
LOG = {
    ("censer", "breath"): "It breathed: disquiet {d} ({why})",
    ("censer", "still"): "The breath was cut short ({why})",
    ("censer", "purge"): "The vents cleared the haze",
    ("censer", "braked"): "The swing was braked",
    ("censer", "swings"): "The swing was let go ({why})",
    ("censer", "capped"): "The censer capped",
    ("censer", "uncapped"): "A Wright drew the cap from the gills",
    ("censer", "refill"): "Resin poured: {n} breaths in the glass",
    ("censer", "sealed"): "The cracked glass was sealed with resin",
    ("censer", "dry"): "The glass is dry",
}
