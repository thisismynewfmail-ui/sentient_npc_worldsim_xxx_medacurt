"""World lore: the stories the peoples of a world tell - of themselves, of each other, of their towns and of the ruins
of the lost age (docs/lore.md).

build_lore(seed, hist, wm) writes it while a new world is made (sim/session.py create_session, after create_world and
before the towns are peopled), deterministically from the seed and the history: for every civilisation, known or hidden,
an origin myth, a founding epic, its values, virtues and taboos, its gods and spirits, customs and festivals, the look of
its towns and its people, its heroes and notable figures (real people of the chronicle and what they really did) and its
sayings; for every pair of peoples that met, the story of their dealings (wars, peace, trade compacts, conquests,
settlers on the other's ruins, shared ancestry or schism, trade roads, how they stand now); for every town a founding
legend, a local legend and a landmark; for every site of the lost age and every precursor people, their legends.  Every
text is built from the history's own records, so the lore never contradicts it: what it adds is myth around the facts.

llm_lore(llm, seed, hist, lore) - only when the world option "llm_lore" is on - asks the language model set up in
Settings (ai/llm.py, OpenAI tool calling) to write new lore grounded in a compact summary of the history, validates and
cleans every string and merges it over the built-in lore; entries it wrote list their fields in "llm".  It stops at once
when the endpoint does not answer, and keeps to a budget of requests and seconds.

The lore is saved in lore.json beside history.json (Session.save_lore); a world saved before lore existed gets the
built-in lore when it is loaded.  book_view() is what the Journal's Lore tab shows (GET /api/lore/book): only the peoples,
towns and sites the player knows of - a hidden people's lore stays unwritten until they are found.  npc_line() is the one
line a person knows of their own people's lore (ai/social.py persona_prompt), legend_reply() what they say when asked
for a legend with no language model.
"""
import concurrent.futures
import json
import math
import random
import re
import threading
import time

from ..core.rng import hash64
from . import names as N
from .history import START_YEAR

LORE_VERSION = 1

# ================================================================================================ the peoples' own stories
# Slots every text may use: {deity} {folk} {civ} {seat} {first} {first2} {hero} {land} {lost} {lost_fate} {lost_art}
# {year} {given} {founder} {name}.  Texts are sentence-cased after they are filled (a slot may begin a sentence).
CULT = {
    "hearth": {
        "folk": "Hearthfolk", "epithet": "the furrow folk",
        "chief": "the mother of hearth and harvest",
        "origin": [
            "In the beginning the world was cold mud, until {deity} knelt in {land} and kneaded the first loaf; from its steam "
            "stepped {first} and {first2}, and where the bread rose they raised the first hall.",
            "The {folk} say {deity} carried the first ember across the great flood in a clay pot and set it down at {seat}; every "
            "hearth of {civ} is lit from that ember still, and a house whose fire goes out must borrow it from a neighbour.",
            "When {lost} drowned in {lost_fate}, {deity} sent a flock of wrens to lead {first} out of the wreck of the old world "
            "to {land}, where the barley grew of its own accord.",
        ],
        "epic": [
            "In {year} {hero} and seven families drove their carts into {land} and swore at the first furrow to share bread with any "
            "stranger; the oath is spoken at every wedding still, and the place of that furrow became {seat}.",
            "The founding song tells how {hero} wrestled the river at {seat} for three days in {year} until it agreed to turn the "
            "mill, and how the first harvest fed the whole valley.",
        ],
        "spirits": [("Old Mother Barley", "the harvest"), ("the Kettle-Wife", "hearth and home"), ("Saint {given}", "wayfarers"),
                    ("the Hedge-King", "boundaries and lost sheep"), ("the Miller's Ghost", "rain and the turning wheel"),
                    ("Wren", "messages and good news")],
        "taboos": ["letting a hearth go cold on purpose", "turning a hungry stranger from the door", "cutting the last sheaf of a field with iron",
                   "whistling at the table", "selling the seed-corn"],
        "customs": ["Every house keeps a loaf on the sill for travellers, and a guest who refuses bread gives offence.",
                    "Disputes are settled at the moot by the oldest woman of the village, over a shared pot of tea.",
                    "A newborn is carried three times round the hearth before it is named.",
                    "At a funeral every neighbour brings a handful of earth and a handful of grain.",
                    "A marriage is sealed by the couple baking one loaf together; how it rises is read as an omen."],
        "festivals": [("the Feast of First Sheaves", "the first sheaf of the harvest is carried to the hearth of the eldest house and everyone "
                                                     "eats from the same loaf"),
                      ("Ember Night", "on the longest night every fire is put out and lit again from the moot-hall's hearth"),
                      ("Wren Day", "children go from door to door with a wren of straw, singing for honey cakes")],
        "arch": ["Timber halls with deep thatch and wattle walls gather round a single great hearth.",
                 "Half-timbered houses of brick and oak stand round a green, with a stone chapel and a mill on the stream.",
                 "Neat brick terraces with glasshouses and allotments surround the old mill, which they keep as a museum."],
        "dress": ["They dress in undyed wool and linen, with a hood against the rain and wooden clogs.",
                  "Aprons and waistcoats, shawls in hedge-berry colours and sturdy boots are their everyday wear.",
                  "Practical tweed and knitwear, rubber boots and a flower in the buttonhole on market day mark them out."],
        "sayings": ["A cold hearth is a closed heart.", "Bread first, then quarrels.",
                    "{deity} counts every grain, but not the ones you give away.", "Plant in hope, reap in thanks.", "Many hands, light sheaves."],
        "omens": ["where a wren had built its nest in an old plough", "where the barley grew without sowing", "where a lost cow lay down to calve",
                  "where a spring rose under a hazel"],
        "landmarks": ["the Old Mill", "the Moot Oak", "the Wren Stone", "the Bread Bridge", "the Shrine of {deity}", "{founder}'s Well"],
        "legends": ["On misty nights {landmark} creaks with the ghost of a miller who still counts his sacks.",
                    "They say the first loaf baked in {name} never went stale, and a crust of it is kept under the altar.",
                    "Whoever drinks from the well on midsummer morning will marry within the year - or so the young folk of {name} hope."],
        "schism": ["over whether the first ember should be shared or kept", "when two daughters of {first} quarrelled over one field"],
        "ruins": "leave a loaf at its threshold every harvest, so that its ghosts stay fed and stay put",
    },
    "iron": {
        "folk": "Consortium folk", "epithet": "the smoke-lords",
        "chief": "the engine that turns all things and keeps every account",
        "origin": [
            "The guilds teach that the world is a vast machine wound by {deity}, and that {first} was the first to hear it ticking "
            "beneath {seat}; the hour of that discovery is still rung on every foundry bell.",
            "Their oldest ledger says {deity} forged the first people from ore and soot and paid them in sparks; {first} saved the "
            "sparks instead of spending them, and so the first fortune - and the first guild - began.",
            "When {first} broke open a ruin of {lost} and found {lost_art}, the founders swore to build engines as great; ever since, "
            "{deity} has turned in every furnace.",
        ],
        "epic": [
            "In {year} the smith {hero} struck a seam of iron at {seat} so rich that the hammers rang for a hundred days; the masters "
            "who shared the profit signed the first charter of {civ} on an anvil.",
            "The founding ledger opens in {year}: {hero} lent coal to twelve smiths against a share of their work, and when the debts "
            "were paid the twelve became the board that rules {civ}.",
        ],
        "spirits": [("the Foreman", "fair wages and safe shafts"), ("Saint {given} of the Bellows", "fire and forges"),
                    ("the Clockwork Widow", "those killed at work"), ("Old Coke", "luck in the mine"), ("the Ledger-Keeper", "contracts and debts")],
        "taboos": ["breaking a signed contract", "letting a furnace go out on a working day", "spitting in the quench-tub",
                   "selling a guild secret to outsiders", "idling in daylight hours"],
        "customs": ["Apprentices are bound for seven years and receive their first hammer from their master's hand.",
                    "Every child is given a ledger at birth, and its first entry is the gift of its godparents.",
                    "Deals are sealed by striking hands over an anvil while a witness rings a bell.",
                    "Shift whistles mark the hours, and it is rude to call on anyone between them."],
        "festivals": [("Furnace Night", "the great furnaces are opened and the whole town walks past the glow to be warmed for the year"),
                      ("Charter Day", "the founding charter is read aloud in the guildhall and every worker gets a coin stamped with the year"),
                      ("the Day of Quiet Wheels", "every machine stands still for a day in memory of the workers they have killed")],
        "arch": ["Soot-black brick sheds and forges crowd round a pithead, smoke over everything.",
                 "Red-brick guildhalls and terraces, iron bridges, chimneys and clock towers make up their towns.",
                 "Steel-framed factories and glass offices rise over the old brick, and the rail yards hum day and night."],
        "dress": ["They wear leather aprons, soot-stained smocks and heavy boots.",
                  "Waistcoats with brass buttons, flat caps and pocket watches on chains are their pride.",
                  "Work overalls by day, dark tailored suits and polished boots for the boardroom."],
        "sayings": ["Steam waits for no one.", "Sign twice, trust once.", "A cold furnace makes a hungry town.", "{deity} turns, and so must we.",
                    "Rust sleeps; iron works."],
        "omens": ["where a dowser's rod snapped over a seam of coal", "where a spring ran red with iron", "where lightning left a lump of melted ore"],
        "landmarks": ["the Old Pithead", "the Brass Clock", "the Charter Anvil", "{founder}'s Smokestack", "the Iron Bridge", "the Engine Hall"],
        "legends": ["Miners swear a ghostly foreman walks the deep galleries and taps twice on the walls before a collapse.",
                    "They say the clock of {name} was wound by its founder's own hand and has never been a minute slow since.",
                    "On Furnace Night the glow of {landmark} is said to show the faces of the workers it has taken."],
        "schism": ["over a debt that was never paid", "when two partners split the first foundry and its profits"],
        "ruins": "have tried more than once to break into it for its metal, and lost a crew each time",
    },
    "sun": {
        "folk": "Sunvale folk", "epithet": "the sand princes",
        "chief": "the eye of the sun, which sees all and judges",
        "origin": [
            "The {folk} say {deity} opened above the dunes and wept the first oasis; {first} drank from it and saw the roads of the "
            "world written in the sand, and the first caravan set out from {seat}.",
            "In their telling the people were scattered grains of salt until {deity} gathered them in {first}'s palm and blew them "
            "into the wind; wherever they landed, wells sprang up and camels knelt.",
            "{first}, a camel-driver, sheltered from the storm that ended {lost} in the shadow of its last palace; when the sand settled "
            "the palace's gold was his, and he spent all of it on wells.",
        ],
        "epic": [
            "In {year} the caravan prince {hero} traded a single bag of salt for a hill with water under it at {seat}, and the market "
            "that grew round the well became the heart of {civ}.",
            "The epic of {hero} tells how forty caravans were led through {land} in {year}, how half were lost to the sand, and how "
            "the survivors swore to share every well - the oath on which {civ} was founded.",
        ],
        "spirits": [("the Weeping Eye", "oases and mercy"), ("Lady {given} of the Scales", "fair trade"), ("the Dune Jinn", "storms and lost travellers"),
                    ("the Salt Mother", "preserving and remembering"), ("the Lamp-Bearer", "the night roads")],
        "taboos": ["refusing water to anyone, even an enemy", "counting another's coins aloud", "cheating with false weights",
                   "travelling alone in the season of storms", "breaking bread with the left hand"],
        "customs": ["A guest is owed three days of shelter before anyone may ask their business.",
                    "Bargaining is an art; to pay the first price asked insults the seller.",
                    "Courtyards are built round a basin of water, and the first cup of the day is poured for {deity}.",
                    "Children learn the stars before they learn to read, for the stars are the caravan's road."],
        "festivals": [("the Night of Lamps", "a thousand lamps are lit on the rooftops so that {deity} can find the caravans still on the road"),
                      ("the Well Feast", "the wells are cleaned and garlanded, and small debts are forgiven"),
                      ("the Caravan Return", "the first caravan home after the storms is met with drums, dates and rosewater")],
        "arch": ["Mud-brick houses cluster round a well, with tents in the dry season and a domed shrine.",
                 "Sandstone domes and arcaded courtyards, wind towers and a covered bazaar shade their towns.",
                 "White towers with shaded terraces and solar sails rise over the old covered markets."],
        "dress": ["They wear loose robes of undyed cotton and a head-wrap against the sand.",
                  "Layered robes in saffron and indigo, embroidered sashes and soft boots are their fashion.",
                  "Light linen suits, bright silk scarves and dark glasses against the glare are their everyday wear."],
        "sayings": ["Trust {deity}, but tie your camel.", "Water first, then words.", "A full well has many friends.",
                    "The dune that moves today buries the careless tomorrow."],
        "omens": ["where the lead camel of a caravan knelt and would not rise", "where a falcon dropped a date stone", "where water was found under a lone palm"],
        "landmarks": ["the Great Well", "the Spice Bazaar", "the Dome of {deity}", "{founder}'s Gate", "the Caravan Arch", "the Salt Market"],
        "legends": ["They say a jinn lives at the bottom of the well of {name} and grants one wish to whoever draws up its lost ring.",
                    "On the hottest day of the year {landmark} casts a shadow shaped like a sleeping lion.",
                    "Merchants of {name} swear that a coin left at {landmark} on the Night of Lamps comes back doubled."],
        "schism": ["over the share of one caravan's profit", "when two heirs of {first} each claimed the same well"],
        "ruins": "say a jinn guards it, and that only a guest who brings water may enter safely",
    },
    "frost": {
        "folk": "clans of the north", "epithet": "the wolf-clans",
        "chief": "the wolf of winter, of the hunt and of the sworn oath",
        "origin": [
            "The clans say the world was born when {deity} howled at the first moon, and the frost of its breath became the first men "
            "and women; {first} was the strongest of them and led the pack to {land}.",
            "In the long dark {first} followed a white wolf through the snow for nine nights; where it lay down to die {first} built a "
            "longhouse - the first hall of {seat} - and the wolf's pelt still hangs over the high seat.",
            "Their skalds sing that when {lost_fate} swallowed {lost}, {deity} taught {first} to love the winter, and the clans have "
            "feared no snow since.",
        ],
        "epic": [
            "In {year} {hero} united the feuding steadings by winning every duel for a whole winter, and the chieftains raised a "
            "shield at {seat} with {hero} standing upon it.",
            "The saga of {hero} tells of the crossing of the frozen lake in {year}, when the ice groaned under the whole clan and held "
            "- the clans of {civ} count their years from that crossing.",
        ],
        "spirits": [("the Grey Mother", "the hearth in winter"), ("{given} One-Hand", "oaths and duels"), ("the Aurora Maidens", "the honoured dead"),
                    ("the Ice Troll", "avalanches and greed"), ("Raven-Who-Remembers", "skalds and memory")],
        "taboos": ["breaking an oath sworn on a blade", "turning anyone out into a blizzard", "speaking ill of the dead before the first thaw",
                   "hunting a white wolf", "leaving a feud unanswered"],
        "customs": ["Feuds are settled by a duel or by blood-price, paid in silver and furs before the whole assembly.",
                    "Skalds keep the clan's memory; to be named in a saga is the highest honour.",
                    "A child is given its name only after its first winter.",
                    "The dead are given to the sea or the pyre with their weapons."],
        "festivals": [("Wolfmoon", "at the first full moon of winter the clans gather to feast and swear the oaths of the coming year"),
                      ("the Thaw Fires", "when the ice breaks on the rivers, bonfires are lit along the banks and old grudges are forgiven")],
        "arch": ["Turf-roofed longhouses of dark spruce, with smoke-holes and carved dragon-heads on the gables.",
                 "Steep-roofed timber halls on stone footings, stave chapels and fortified steadings.",
                 "Steep snow-shedding roofs of slate and steel over warm timber halls, hot baths steaming in the cold."],
        "dress": ["They wear furs and wool, iron brooches and braided hair.",
                  "Embroidered wool tunics, fur-lined cloaks and silver arm-rings are their finery.",
                  "Thick knit jumpers in clan patterns, down coats and sealskin boots keep them warm."],
        "sayings": ["The wolf that sleeps all winter starves in spring.", "An oath is a blade: draw it once.", "Cold hands, warm hall.",
                    "Better a short saga than a long silence."],
        "omens": ["where a white wolf lay down to die", "where a raven dropped an arm-ring", "where the ice broke in a perfect ring"],
        "landmarks": ["the Wolf Stone", "the Duelling Isle", "{founder}'s Mead Hall", "the Rune Stone", "the Frozen Falls", "the Skald's Seat"],
        "legends": ["They say the falls above {name} freeze in the shape of a wolf on the coldest night of every year.",
                    "{landmark} tells of a raid no one remembers; whoever reads all of its runes will die within the year.",
                    "Hunters of {name} leave the first catch of winter at {landmark} for the Grey Mother."],
        "schism": ["over a blood feud that never ended", "when two sons of {first} both claimed the high seat"],
        "ruins": "say the old kings sleep inside it in their armour, and that it is death to wake them",
    },
    "verdant": {
        "folk": "Covenant folk", "epithet": "the tree-folk",
        "chief": "the mother of growth, rain and healing",
        "origin": [
            "The Covenant tells that {deity} dreamed the jungle, and that the first people were seeds she dropped as she woke; {first} "
            "sprouted where {seat} stands, and the oldest tree there is her cradle.",
            "In the beginning the rivers were snakes and the trees could walk; {first} sang them to sleep with the first seed-song, and "
            "the Covenant keeps the song still.",
            "When {lost} fell in {lost_fate}, {deity} drew the vines over their ruins to hide their shame, and chose {first} to keep the "
            "green from ever being cut so carelessly again.",
        ],
        "epic": [
            "In {year} the druid {hero} planted a circle of seven trees at {seat} and swore that no one would go hungry within their "
            "shade - the circle still stands, and {civ} was born of the oath.",
            "The song of {hero} tells how in {year} the people walked the stilt-paths for forty days to escape a flood, and settled "
            "where a heron showed them dry ground: {seat}.",
        ],
        "spirits": [("the Heron Mother", "floods and safe passage"), ("Grandfather Moss", "patience and healing"),
                    ("the Seed-Keeper {given}", "harvest and memory"), ("the Jaguar of Dusk", "hunters"), ("the Rain Choir", "the rains")],
        "taboos": ["felling a living tree without asking its leave", "burning a seed", "killing a heron", "taking more than the forest gives back",
                   "walking the stilt-paths in shoes"],
        "customs": ["Every child plants a tree at birth; when they die, their ashes are buried at its roots.",
                    "No druid may refuse to treat the sick, nor take payment for it.",
                    "Meetings are held in a circle, so that no one sits at the head.",
                    "Gardens are left a little wild, for the spirits that live in weeds."],
        "festivals": [("the Seed Vigil", "the seed-banks are opened and every household trades a handful of seed with a stranger"),
                      ("the Rain Dance", "when the first rains come everyone dances in the open until the drums are soaked")],
        "arch": ["Stilt-houses of bamboo and woven leaf, with rope walkways between the trees.",
                 "Carved timber halls on stilts, terraced gardens and bridges of living willow.",
                 "Living towers wrapped in green, with glasshouses and rain-gardens on every roof."],
        "dress": ["They wear bark cloth and woven grass, and paint their skin in leaf patterns.",
                  "Dyed cotton wraps, beads of seed and feathers, and bare feet.",
                  "Light green linen and woven sandals, with a sprig of herbs behind the ear."],
        "sayings": ["Plant the tree whose shade you will never sit in.", "The vine is patient; so is {deity}.", "Take a leaf, leave a seed.",
                    "The river forgets nothing."],
        "omens": ["where a heron landed on dry ground", "where a seed sprouted overnight", "where the vines parted to show a spring"],
        "landmarks": ["the Seven Trees", "the Heron Pool", "the Seed Vault", "{founder}'s Banyan", "the Living Bridge", "the Rain Shrine"],
        "legends": ["They say the oldest tree of {name} remembers every name ever spoken beneath it.",
                    "When the river floods, a giant heron is seen standing on the drowned paths of {name}, showing the way home.",
                    "Seeds planted at {landmark} on the night of the Seed Vigil are said to sprout before dawn."],
        "schism": ["over whether the forest may be cut for fields", "when two keepers of {first}'s seeds each claimed the true seed-song"],
        "ruins": "say the vines grew over it to hide an old shame, and will not cut them",
    },
    "aurelian": {
        "folk": "Aurelians", "epithet": "the gilded ones",
        "chief": "the throne of the sun, giver of rightful rule and splendour",
        "origin": [
            "The Aurelians teach that {deity} is the sun seated on a throne of gold, and that {first}, its first-born, was crowned with "
            "a ray of light at {seat}; every monarch since claims that ray.",
            "Their histories say the first nobles were the twelve knights who carried {deity} down from heaven; {first} set it down at "
            "{seat}, and the great houses still argue over which of them bore the heaviest corner.",
            "The court poets claim {civ} descends from {lost}, and that {first} took the crown from the last of its kings before "
            "{lost_fate} - a claim no scholar dares question in public.",
        ],
        "epic": [
            "In {year} {hero} was crowned in the marble forum of {seat} after defeating four rival barons in a single tournament, and "
            "swore to rule with justice and splendour - in that order.",
            "The epic of {hero} tells how the crown was won in {year} by marriage, intrigue and one well-timed poisoning, and how the "
            "first colonnade of {seat} was built to make the people forget it.",
        ],
        "spirits": [("the Radiant Lady", "beauty and the arts"), ("Saint {given} the Steward", "the treasury and fair taxes"),
                    ("the Gilded Herald", "news and proclamations"), ("the Veiled Courtier", "secrets and intrigue"), ("the Laurel Bearer", "victory")],
        "taboos": ["turning one's back on a noble", "wearing purple without a title", "speaking at court before being spoken to",
                   "breaking a marriage contract", "refusing a duel of honour"],
        "customs": ["Every noble house keeps its genealogy painted on its walls, and a new marriage means a new mural.",
                    "Petitions to the crown must be written in verse.",
                    "The great families exchange gifts each new year, and the value of each is gossiped about for months.",
                    "Duels are fought at dawn in the colonnades, before witnesses and with a physician present."],
        "festivals": [("the Crowning Games", "races and tournaments are held in the forum in honour of the crown"),
                      ("the Masque of Laurels", "the whole court goes masked for a night, and what is said under a mask may not be punished")],
        "arch": ["Stone villas with painted walls, a temple of columns and a walled forum.",
                 "Marble colonnades, domed basilicas and baronial palaces round fountained squares.",
                 "White marble and gilded glass, grand boulevards and palaces turned into ministries."],
        "dress": ["They wear draped tunics and cloaks pinned with gold.",
                  "Silks and brocades, ruffs and jewelled rings for the nobility, and livery for their servants.",
                  "Tailored suits and gowns in cream and gold, with a family crest on every cufflink."],
        "sayings": ["Splendour is a kind of power.", "Smile at court; sharpen your knife at home.", "The throne is warm, but the steps are steep.",
                    "Gold remembers what people forget."],
        "omens": ["where a golden eagle settled on a broken column", "where a sunbeam broke through the clouds onto a hill",
                  "where a crown was turned up by the plough"],
        "landmarks": ["the Forum", "the Gilded Gate", "the Column of {founder}", "the Basilica of {deity}", "the Fountain of Laurels", "the Old Palace"],
        "legends": ["They say a crowned ghost walks the old palace of {name} at night, still looking for the poisoner.",
                    "A coin dropped into {landmark} at noon is said to buy a noble's favour within the year.",
                    "The nobles of {name} swear that {landmark} weeps gold on the day a monarch dies."],
        "schism": ["over a disputed succession", "when two branches of {first}'s line both claimed the crown"],
        "ruins": "claim it as the tomb of their first king, and send heralds to proclaim it so",
    },
    "meridian": {
        "folk": "Meridians", "epithet": "the glass-dwellers",
        "chief": "the god of fortune, exchange and progress",
        "origin": [
            "The Meridians half-jokingly tell that in the beginning was the Deal: {deity} traded darkness for light at a fair price, "
            "and {first} took the commission and opened the first bank at {seat}.",
            "Their schoolbooks say {first} and {first2} rebuilt {seat} from a ruin of {lost} with nothing but a printing press and a "
            "loan, and that every citizen is a shareholder in that first bargain.",
            "The republic's founding myth: when the old kings tried to tax the wind, {first} measured it, sold it and paid the people "
            "a dividend, and {deity} has ruled ever since.",
        ],
        "epic": [
            "In {year} {hero} stood on the steps of the exchange at {seat} and read out the charter of {civ}: one citizen, one vote, "
            "one share.",
            "Every school tells the founding story of {civ}: in {year} {hero} bought {seat} from its bankrupt lord for a single coin "
            "and gave it to its citizens.",
        ],
        "spirits": [("the Invisible Hand", "fortune and markets"), ("Saint {given} of Audits", "honest accounts"), ("the Founders", "the republic itself"),
                    ("the Night Shift", "those who work while others sleep"), ("the Lady of the Harbour", "newcomers")],
        "taboos": ["defaulting on a debt", "trading on secrets", "voting twice", "missing a deadline", "talking about pay at dinner"],
        "customs": ["Citizens vote on almost everything, and the results are posted on the walls of the exchange each morning.",
                    "A business card is offered with both hands and received with a nod.",
                    "Coffee is the sacrament of the morning; a meeting without it is thought unlucky.",
                    "On their eighteenth birthday every citizen receives one share of the republic."],
        "festivals": [("Founders' Day", "fireworks over the harbour, the charter read aloud and every bank closed for the day"),
                      ("the Night Market", "the whole city stays open until dawn and everything is sold at half price")],
        "arch": ["Timber trading houses and warehouses line the quays, with a printing house and a bank.",
                 "Brick and cast-iron arcades, exchange halls and a clock tower over the harbour.",
                 "Glass-and-concrete towers over plazas, traffic lights and neon after dark."],
        "dress": ["They wear practical wool and leather, with a ledger in every pocket.",
                  "Frock coats and top hats for the merchants, smart dresses for the opera.",
                  "Sharp suits with trainers for the commute, and a phone always in hand."],
        "sayings": ["Time is money; money is freedom.", "Buy the rumour, sell the news.", "Everything has a price, except a vote.",
                    "{deity} giveth, and {deity} corrects."],
        "omens": ["where a merchant ship given up for lost came home laden", "where a coin landed on its edge",
                  "where the harbour was found deep enough for the largest ships"],
        "landmarks": ["the Old Exchange", "the Harbour Clock", "{founder} Plaza", "the Founders' Statue", "the Glass Arcade", "the First Bank"],
        "legends": ["Traders of {name} say the bronze bull in the plaza rubs its own nose shiny on the night before a crash.",
                    "{landmark} is said to have stopped only once - on the day the first bank failed.",
                    "Every new business in {name} sends its first coin to {landmark}, for luck."],
        "schism": ["over a disputed election", "when two founding families split the first company"],
        "ruins": "have sold tickets to it more than once - and lost money every time",
    },
    "ashen": {
        "folk": "Ashen", "epithet": "the scrap-raiders",
        "chief": "the god that died when the old world ended",
        "origin": [
            "The Ashen say the world already ended once: {deity} died in the fire of {lost_fate}, and {first} crawled out of its broken "
            "belly to scavenge what was left; the warbands still pray to its ribs.",
            "In their telling {first} was the first to eat ash and live; {deity} rewarded the courage with a gift of scrap, and the "
            "first warband formed round the first heap of loot at {seat}.",
            "They tell that the machines of {lost} still dream, and that {first} heard one whisper where to dig; the scrap of {seat} "
            "is the dead machine's gift.",
        ],
        "epic": [
            "In {year} {hero} killed the old scrap-lord with a wrench and claimed the heap at {seat}; the warband that cheered became {civ}.",
            "The war-chant of {hero} tells of the raid on the dead city in {year}, when the warband came back with an engine that still "
            "turned - it turns still, in the middle of {seat}.",
        ],
        "spirits": [("the Rust Saint", "survival"), ("{given} Gearjaw", "raiders and luck"), ("the Smog Witch", "the poisoned air"),
                    ("the Scrap Mother", "salvage and children"), ("the Last Engine", "the end of all things")],
        "taboos": ["wasting water", "leaving a fallen warrior's gear to rust", "praying to a living god", "sharing scrap with outsiders unpaid",
                   "showing fear before a raid"],
        "customs": ["Everything is mended and nothing thrown away; a broken tool is buried with a song.",
                    "Leadership goes to whoever can hold it; challenges are fought in the scrap ring before the whole band.",
                    "Warriors mark each raid with a rivet hammered into their armour.",
                    "Children are named after the first thing they grab - Bolt, Rivet, Crank."],
        "festivals": [("the Scrap Moot", "the warbands meet under a truce to trade, race their machines and settle disputes in the ring"),
                      ("the Night of Sparks", "every forge is fired at once and the scrap of the year is melted into one offering to {deity}")],
        "arch": ["Shanties of rusted sheet and salvage huddle round a dead machine.",
                 "Fortified scrap-yards, watchtowers of girders and walls of crushed wrecks.",
                 "Rust towers and salvage fortresses lit by stolen power."],
        "dress": ["They wear patched leather, scrap armour and goggles against the ash.",
                  "Spiked shoulder-plates and rivet-studded jackets, with masks against the smog.",
                  "Salvaged armour, war paint and filtered masks."],
        "sayings": ["If it's broken, it's yours.", "Ash today, scrap tomorrow.", "Only the dead machine sleeps safe.", "Strong hands, short prayers."],
        "omens": ["where a dead machine's eye flickered once more", "where the ash fell black and stopped", "where a wrench was found standing upright in the ground"],
        "landmarks": ["the Dead Engine", "the Scrap Ring", "the Rust Throne", "{founder}'s Wreck", "the Smog Tower", "the Bone Yard"],
        "legends": ["They say {landmark} at the heart of {name} groans when an enemy comes near.",
                    "Raiders swear that the ash-storms over {name} carry the voices of the people of the old world.",
                    "Whoever sits on {landmark} without winning it in the ring is found in the ash the next morning."],
        "schism": ["over the division of a great haul", "when two warlords both claimed the first engine"],
        "ruins": "pray to the dead machines inside it, and strip a little more of it every year",
    },
    "stone": {
        "folk": "Stonewrights", "epithet": "the deep-delvers",
        "chief": "the father of the mountains and of all that lies beneath them",
        "origin": [
            "The Stonewrights say {deity} carved the first people from the mountain's heart and set them to work; {first} struck the first "
            "pick at {seat}, and the mountain bled silver to welcome them.",
            "In their telling the mountains are the bones of {deity}, and the people were born in his dreams; {first} woke first and dug "
            "upward until there was sky.",
            "When {lost} sealed its halls in {lost_fate}, {first} found a door in the rock and learned from its carvings how to shape stone; "
            "the guilds still copy those carvings.",
        ],
        "epic": [
            "In {year} the delver {hero} broke into a cavern of crystal under {seat}; the guilds swore their first compact there, and "
            "{civ} still meets beneath the mountain to choose its masters.",
            "The epic of {hero} tells of the long tunnel of {year}, dug through the mountain in a single winter to bring the clans "
            "together at {seat}.",
        ],
        "spirits": [("the Deep Mother", "water under the earth"), ("{given} the Lamp-Bearer", "miners in the dark"), ("the Echo", "lost miners"),
                    ("the Gem-Wyrm", "greed and treasure"), ("the Mason", "honest stonework")],
        "taboos": ["whistling underground", "cutting a stone against its grain", "selling a guild-mark", "abandoning a trapped miner",
                   "building on unsounded rock"],
        "customs": ["Every mason carves a private mark into each stone they lay, so that the mountain knows who shaped it.",
                    "Guild masters are chosen by a test of craft, never by birth.",
                    "Before a new tunnel is opened a lamp is left burning in it for a night as an offering.",
                    "Every child wears a chip of the home mountain round the neck."],
        "festivals": [("the Deep Bell", "a great bell is rung in the deepest hall, and every miner taps the rock in answer"),
                      ("the Lantern Climb", "the guilds climb the peak at night with lanterns to greet the first sun of the year")],
        "arch": ["Terraces of rough granite carved into the slopes, and doors into the deep halls.",
                 "Stepped stone towns with fortified gates, guildhalls and long stairways.",
                 "Granite and deepslate towers cut into the peaks, with lifts and funiculars between the terraces."],
        "dress": ["They wear leather jerkins, padded caps and miner's lamps.",
                  "Heavy wool coats with guild badges, braided beards and polished boots.",
                  "Sturdy work-wear with guild stripes, and a carved stone pendant."],
        "sayings": ["Measure twice, cut stone once.", "The mountain gives to those who listen.", "Deep roots, high towers.",
                    "A lamp in the dark is worth a crown in the sun."],
        "omens": ["where a rockfall showed a vein of silver", "where a mountain goat led the delvers to a cave", "where an echo answered with a name"],
        "landmarks": ["the Deep Hall", "the Mason's Stair", "the Silver Vein", "{founder}'s Delve", "the Guild Gate", "the Bell Cavern"],
        "legends": ["Miners of {name} say a lost delver still taps in the old galleries, and that following the sound leads to silver - or to death.",
                    "{landmark} is said to have one more step going down than going up.",
                    "The guild of {name} keeps a lamp burning at {landmark} that has not gone out since the town was founded."],
        "schism": ["over who held the true guild-marks", "when two masters each claimed the first delve"],
        "ruins": "admire its stonework and copy its joints, though no mason will sleep inside it",
    },
    "neo": {
        "folk": "Prefecture folk", "epithet": "the lantern folk",
        "chief": "the light of the ancestors in every home",
        "origin": [
            "The Prefectures tell that the world was dark until {deity} were lit one by one along the first canal, and {first}, a "
            "lantern-maker, lit the last; {seat} grew round that canal.",
            "In their stories {first} was a fox spirit who took human form to marry a fisherman, and their children founded {seat}; "
            "even now a stone fox guards every shrine.",
            "They say the ruins of {lost} were full of sleeping machines, and {first} woke them with a song; the machines taught the "
            "people to build in glass, and asked only that they never stop singing.",
        ],
        "epic": [
            "In {year} the governor {hero} drained the marsh at {seat} with a thousand workers and a thousand lanterns, and the first "
            "prefecture was proclaimed on the new dry ground.",
            "The tale of {hero} tells how in {year} a war between rival guilds was ended at a tea ceremony that lasted three days, and "
            "how {civ} was founded on the peace that followed.",
        ],
        "spirits": [("the Fox of the Shrine", "luck and trickery"), ("the River Dragon", "canals and floods"), ("{given}-sama", "students and exams"),
                    ("the Lantern Ghosts", "the ancestors"), ("the Cherry Maiden", "spring and love")],
        "taboos": ["sticking chopsticks upright in rice", "wearing shoes indoors", "breaking a promise made at a shrine",
                   "speaking loudly on the trains", "letting a lantern go out on the night of the dead"],
        "customs": ["Every street has its shrine, and passers-by bow and clap twice before going on.",
                    "Gifts are wrapped with great care and opened only after the giver has left.",
                    "Neighbourhood associations keep the lanes clean and the festivals running.",
                    "Tea is served in silence, and the first sip is taken for the ancestors."],
        "festivals": [("the Lantern Float", "paper lanterns are set adrift on the canals to guide the spirits of the dead home"),
                      ("the Blossom Viewing", "when the cherry trees bloom everyone picnics beneath them, and poems are hung on the branches")],
        "arch": ["Timber houses with paper screens, shrine gates and canals.",
                 "Tiled-roof lanes, pagodas and tea houses, lantern-lit bridges.",
                 "Glass towers over narrow lanes, shrines between the skyscrapers, neon and arcades."],
        "dress": ["They wear simple robes and straw sandals, with a towel round the head for work.",
                  "Layered robes for festivals, aprons and split-toe boots for work.",
                  "School uniforms and sleek streetwear, a lucky charm on every bag."],
        "sayings": ["Even a monkey falls from a tree.", "A thousand lanterns, one light.", "Fall seven times, rise eight.",
                    "The nail that sticks up is hammered down."],
        "omens": ["where a fox was seen at a crossroads", "where a lantern floated upstream", "where a cherry tree bloomed in winter"],
        "landmarks": ["the Fox Shrine", "the Lantern Bridge", "the Five-Storey Pagoda", "the {founder} Tea House", "the Great Gate", "the Canal Market"],
        "legends": ["They say that on the night of the dead one lantern on the canals of {name} floats against the current - the founder coming home.",
                    "The stone fox at {landmark} is said to turn its head toward anyone who lies within the gate.",
                    "Lovers of {name} tie paper wishes to {landmark}; the wishes that blow away in the night come true."],
        "schism": ["over the right to light the first lantern", "when two guilds split over the founder's teachings"],
        "ruins": "have built a small shrine at its gate and leave it rice and lanterns",
    },
    "elder": {
        "folk": "Keepers", "epithet": "the old ones",
        "chief": "the sleeper whose dream is the world",
        "origin": [
            "The Keepers remember that their ancestors were {lost}, who woke {deity} and saw it dream the world; when {lost_fate} came, "
            "{first} carried its last spark into the valleys to keep it safe.",
            "They teach that {deity} sleeps beneath the mountains and that the world is its dream; {first} was the first to hear it "
            "murmur, and the Keepers listen still, so that it does not wake too soon.",
            "Their oldest tablets say {first} sealed the doors of {seat} with a song in the tongue of {lost}, so that only those who still "
            "speak it may find the way in.",
        ],
        "epic": [
            "In {year}, as {lost} fell, the keeper {hero} led the last of the people through the snows to the hidden valley of {seat} and "
            "sealed the pass behind them.",
            "The hymn of {hero} tells how in {year} the rune lamps of {seat} were first lit with fire carried from the dying cities of {lost}.",
        ],
        "spirits": [("the Rune-Warden {given}", "the sealed doors"), ("the Choir of the Fallen", "the dead of the lost age"), ("the Jade Serpent", "wisdom"),
                    ("the Watcher in the Pass", "secrecy")],
        "taboos": ["revealing the way into the valleys", "waking the Core with loud noise", "writing the old tongue on anything that can burn",
                   "letting an outsider leave without the Conclave's leave", "speaking the names of the fallen cities lightly"],
        "customs": ["Every keeper learns the old tongue before their own, and speaks it in the halls.",
                    "The rune lamps are never allowed to go out; children tend them before they can walk.",
                    "The dead are laid in the jade halls beneath the mountain, facing the Core.",
                    "Visitors - if any come - are blindfolded on the way in and on the way out."],
        "festivals": [("the Long Listening", "once a year the whole people sit in silence in the deep halls to hear the Core breathe"),
                      ("the Lamp Renewal", "every rune lamp is lit again from the oldest flame, carried from the lost age")],
        "arch": ["Halls of jade and gold cut into the mountain, lit by rune lamps.",
                 "Jade halls and golden domes behind sealed gates, on terraces of ancient stone.",
                 "Halls of jade and gold lit by rune lamps whose light no outsider understands."],
        "dress": ["They wear long robes of grey silk with jade clasps and runes embroidered at the hem."] * 3,
        "sayings": ["What sleeps, endures.", "The door you do not open cannot betray you.", "We remember so the world may forget.",
                    "Speak softly; the Core is dreaming."],
        "omens": ["where a rune lamp lit itself", "where the snow did not fall", "where a sealed door answered a song"],
        "landmarks": ["the Jade Hall", "the Sealed Gate", "the Hall of Lamps", "the Shrine of the Core", "the Pass of Silence", "the Hall of {founder}"],
        "legends": ["They say the deepest door of {name} has never been opened, and that behind it the Core turns in its sleep.",
                    "On the darkest night every rune lamp of {name} flickers at once, as if something far below had breathed.",
                    "Children of {name} are told that {landmark} remembers the voices of the lost age, and answers in them."],
        "schism": ["over whether the Core should ever be woken", "when the Conclave split over letting outsiders in"],
        "ruins": "say nothing of it to outsiders",
    },
}
DEFAULT_CULTURE = "hearth"

VIRTUE = {"faith": "devotion", "nature": "harmony with the land", "wealth": "prosperity", "martial": "courage in battle",
          "knowledge": "learning", "industry": "hard work", "honor": "keeping one's word", "freedom": "freedom"}
SCORN = {"faith": "piety", "nature": "the wild places", "wealth": "riches", "martial": "war", "knowledge": "book-learning",
         "industry": "toil", "honor": "honour for its own sake", "freedom": "the freedom of the individual"}
LAND = {"plains": "the open plains", "meadow": "the flowering meadows", "forest": "the deep woods", "birch_forest": "the birch woods",
        "dark_forest": "the dark forest", "taiga": "the taiga", "tundra": "the tundra", "snowy_peaks": "the snowbound peaks",
        "mountains": "the mountains", "desert": "the dunes", "savanna": "the savanna", "jungle": "the jungle", "swamp": "the marshes",
        "wasteland": "the ashlands", "beach": "the shore", "river": "the river valley", "autumn_forest": "the red woods",
        "cherry_grove": "the cherry groves", "snowy_taiga": "the snowy taiga", "giant_taiga": "the forest of giant pines",
        "alpine_meadow": "the high pastures", "badlands": "the badlands", "highlands": "the highlands", "tropical_beach": "the palm shores",
        "volcanic": "the fire mountains", "bamboo_forest": "the bamboo groves"}
STANCE_WORDS = {"allied": "allies", "friendly": "on friendly terms", "neutral": "at peace, if not friends", "wary": "wary of each other",
                "hostile": "hostile to each other", "war": "at war", "unknown": "strangers to each other"}
STANCE_RANK = {"war": 0, "hostile": 1, "wary": 2, "neutral": 3, "friendly": 4, "allied": 5, "unknown": 3}
SITE_MYTH = {
    "ancient_vault": ["Its doors are sealed with a lock of twelve rings, and they say the right song turns them all.",
                      "Echoes in its deep hall answer a heartbeat later than they should, as if someone were still listening.",
                      "The orb at its heart is said to dim whenever someone in the world tells a lie about the old age."],
    "overgrown_temple": ["The jungle swallowed its courts, but the stone serpent at its door has never been overgrown.",
                         "Its priests are said to have bred the serpents that still nest in the walls.",
                         "Rain falls inside its broken roof even on dry days, they say, and never touches the altar."],
    "ziggurat": ["Each step was a generation of kings, and the topmost holds the last of them, with his gold.",
                 "Its steps are counted differently by everyone who climbs them, and no two counts agree.",
                 "On the longest day the sun stands exactly over its summit, and the shadow points to the old capital."],
    "mountain_gate": ["Its doors open into halls cut deep into the mountain, where the builders kept their forges and their dead.",
                      "The gate is said to open by itself once a century, for exactly one night.",
                      "The carvings on its doors show a road going into the mountain and no road coming out."],
    "stone_circle": ["On the longest night the stones are said to hum, and the dead of the old age gather to listen.",
                     "No one has ever counted the same number of stones twice.",
                     "Shepherds will not let their flocks graze inside it: the grass there grows in rings."],
    "dragon_shrine": ["A dragon of stone coils about its altar; travellers leave offerings so the old fire stays asleep.",
                      "They say the stone dragon's eyes were once two burning gems, stolen the night its builders fell.",
                      "Smoke is sometimes seen rising from the dragon's nostrils, though no fire burns there."],
}
RELIC_WORDS = {"ancient_relic": "a relic of its builders", "glyph_tablet": "a tablet of glyphs no one alive can read",
               "gem_sapphire": "a sapphire the size of a fist", "gem_emerald": "an emerald that was once a statue's eye"}
KIND_WORDS = {"ancient_vault": ("vault", "vaults"), "overgrown_temple": ("temple", "temples"), "ziggurat": ("ziggurat", "ziggurats"),
              "mountain_gate": ("mountain gate", "mountain gates"), "stone_circle": ("stone circle", "stone circles"),
              "dragon_shrine": ("dragon shrine", "dragon shrines")}
TOWN_KIND = {"hamlet": "hamlet", "camp": "camp", "village": "village", "monastery": "monastery", "fortress": "fortress", "mining": "mining town",
             "fishing": "fishing town", "farm": "farm town", "town": "town", "industrial": "factory town", "city": "city",
             "metropolis": "great city", "ruins": "ruin"}
ARTS_MYTH = {  # what is still said of what each precursor people was famed for
    "star-charts cut in gold": "sailors still steer by stars they named",
    "great water-gardens": "springs still rise where their gardens were",
    "bronze servants that walked and spoke": "a bronze hand still turns up in the plough now and then",
    "halls lit by the blue fire of the Core": "blue fire is still seen in their ruins on moonless nights",
    "roads of fitted jade": "stretches of green road still surface after heavy rain",
    "songs that could split stone": "some cliffs are said to be the echo of their songs",
    "towers that rang like bells in the wind": "the wind still rings in their broken towers",
    "libraries written on plates of copper": "copper plates covered in writing still turn up in the rivers",
}

_SENT = re.compile(r"([.!?]\s+)([a-z])")
_SPACE = re.compile(r"\s+")


class _Slots(dict):
    def __missing__(self, k):
        return ""


def _fmt(tpl, slots):
    s = tpl.format_map(_Slots(slots))
    s = _SPACE.sub(" ", s).strip()
    return _cap(_SENT.sub(lambda m: m.group(1) + m.group(2).upper(), s))


def _cap(s):
    return s[:1].upper() + s[1:] if s else s


def _mid(name):
    """A name as it reads in the middle of a sentence: 'The Crown of Aquaris' -> 'the Crown of Aquaris'."""
    name = name or ""
    return "t" + name[1:] if name.startswith("The ") else name


def _plain(name):
    """'The Crown of Aquaris' -> 'Crown of Aquaris' (for "the folk of ...")."""
    name = name or ""
    return name[4:] if name.startswith("The ") else name


def _join(xs, word="and"):
    xs = [x for x in xs if x]
    if not xs:
        return ""
    if len(xs) == 1:
        return xs[0]
    return "%s %s %s" % (", ".join(xs[:-1]), word, xs[-1])


def _article(phrase):
    p = phrase or ""
    if p.startswith("the "):
        return p
    return ("an " if p[:1].lower() in "aeiou" else "a ") + p


def _short(s, n):
    """At most n characters, cut at a clause or word boundary."""
    s = (s or "").strip()
    if len(s) <= n:
        return s
    cut = s[:n]
    for sep in (". ", "; ", ", ", " - ", " "):
        i = cut.rfind(sep)
        if i > n * 0.5:
            return cut[:i].rstrip(",;- ") + ("." if sep == ". " else "...")
    return cut.rstrip() + "..."


def _rng(seed, *key):
    return random.Random(hash64(seed, "lore", *[str(k) for k in key]))


def _cult(c):
    return CULT.get(c) or CULT[DEFAULT_CULTURE]


def _deity(c):
    return (N.CULTURES.get(c) or N.CULTURES[DEFAULT_CULTURE]).get("deity", "the gods")


def _given(r, c, sex=None):
    try:
        return N.given_name(r, c if c in N.CULTURES else DEFAULT_CULTURE, sex or r.choice("FM"))
    except Exception:
        return "Ama"


def _person_name(r, c):
    cc = c if c in N.CULTURES else DEFAULT_CULTURE
    sex = r.choice("FM")
    given, sur = _given(r, cc, sex), N.surname(r, cc)
    if sur.endswith("sdottir") and sex == "M":
        sur = sur[:-7] + "sson"                       # (a northern patronymic follows the person: Eirik Hakonsson)
    elif sur.endswith("sson") and sex == "F":
        sur = sur[:-4] + "sdottir"
    return "%s %s" % (given, sur)


def tech_tier(v):
    v = float(v or 0.0)
    return 0 if v < 0.4 else (1 if v < 0.75 else 2)


_WAR = re.compile(r"War of the ((?:[A-Z][a-z]+)(?: [A-Z][a-z]+)*)")
_INVENT = re.compile(r"perfects (.+?)\.?$")
_WORK = re.compile(r"^The (.+?) of .+? is completed")
_PLAGUE = re.compile(r"^The (.+?) spreads from")
_CRIME = re.compile(r"^.+? of .+? ((?:embezzles|burns|betrays|forges|sells|starts) .+?)\.?$")
_RAISE = re.compile(r"raise (.+?) on the ruins of (.+?)\.?$")
NUMBER = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]


def _num(n):
    return NUMBER[n] if 0 <= n < len(NUMBER) else str(n)


def war_name(text):
    m = _WAR.search(text or "")
    return ("War of the " + m.group(1)) if m else None


def pair_key(a, b):
    """The key of a pair of civilisations, lower id first: 'c1|c3'."""
    def k(x):
        try:
            return (0, int(str(x)[1:]))
        except ValueError:
            return (1, str(x))
    a, b = sorted((str(a), str(b)), key=k)
    return "%s|%s" % (a, b)


# ================================================================================================ reading the history
class _Index:
    """The history, indexed once: events by civilisation, by town and by pair; people by civilisation."""

    def __init__(self, hist, wm=None):
        self.h = hist
        self.civs = list(getattr(hist, "civs", []) or [])
        self.civ = {c["id"]: c for c in self.civs}
        self.towns = list(getattr(hist, "towns", []) or [])
        self.town = {t["id"]: t for t in self.towns}
        self.persons = {p["id"]: p for p in getattr(hist, "persons", []) or []}
        self.events = list(getattr(hist, "events", []) or [])
        self.present = int(getattr(hist, "present_year", START_YEAR + 520) or START_YEAR + 520)
        self.era = getattr(hist, "era", "mixed") or "mixed"
        self.by_civ, self.by_town, self.by_pair = {}, {}, {}
        for e in self.events:
            cs = e.get("civs") or []
            for c in cs:
                self.by_civ.setdefault(c, []).append(e)
            for t in e.get("towns") or []:
                self.by_town.setdefault(t, []).append(e)
            if len(cs) >= 2 and cs[0] != cs[1]:
                self.by_pair.setdefault(pair_key(cs[0], cs[1]), []).append(e)
        self.people_of = {}
        for p in getattr(hist, "persons", []) or []:
            self.people_of.setdefault(p.get("civ"), []).append(p)
        self.precursors = list(getattr(hist, "precursors", []) or [])
        self.pre = {pc["id"]: pc for pc in self.precursors}
        self.pois = list(getattr(wm, "pois", None) or []) if wm is not None else []
        self.routes = list(getattr(hist, "trade_routes", []) or [])
        self.hidden_civs = {c["id"] for c in self.civs if c.get("hidden")}
        self.hidden_towns = {t["id"] for t in self.towns if t.get("hidden")}
        # a town raised again on its ruins under a new name was called by the old one before that (history2: "Settlers led
        # by X raise NEW on the ruins of OLD."): every event is told with the name the town had then
        self.renames = {}
        for e in self.events:
            if e.get("type") == "rebuilding" and e.get("towns"):
                m = _RAISE.search(e.get("text") or "")
                if m and m.group(1) != m.group(2):
                    self.renames.setdefault(e["towns"][0], []).append((e.get("y", 0), m.group(2), m.group(1)))
        for v in self.renames.values():
            v.sort(key=lambda q: q[0])
        self.rebuilds = {}                    # civ -> its rebuilding events, in order
        for e in self.events:
            if e.get("type") == "rebuilding" and e.get("towns") and e.get("civs"):
                self.rebuilds.setdefault(e["civs"][0], []).append(e)
        self.living = [t for t in self.towns if not t.get("destroyed") and not t.get("hidden") and t.get("civ") in self.civ]

    def pname(self, pid):
        p = self.persons.get(pid)
        return ("%s %s" % (p.get("first", ""), p.get("last", ""))).strip() if p else None

    def tname(self, tid, year=None):
        """A town's name - in a given year, the name it had then."""
        t = self.town.get(tid)
        if not t:
            return None
        if year is not None:
            for (y, old, new) in self.renames.get(tid, ()):
                if year < y:
                    return old
        return t.get("name")

    def cname(self, cid):
        c = self.civ.get(cid)
        return _mid(c["name"]) if c else None

    def capital(self, c):
        return self.town.get(c.get("capital")) if c else None

    def nearest_precursor(self, x, z):
        if not self.precursors:
            return None
        return min(self.precursors, key=lambda q: math.hypot(q.get("x", 0) - x, q.get("z", 0) - z))

    def stance(self, a, b):
        st = (a.get("stances") or {}).get(b["id"])
        if st:
            return st
        if b["id"] in (a.get("wars") or {}):
            return "war"
        rel = (a.get("relations") or {}).get(b["id"], 0.0)
        return "allied" if rel > 0.6 else "friendly" if rel > 0.25 else "neutral" if rel > -0.25 else "wary" if rel > -0.55 else "hostile"

    def met(self, a, b):
        if a.get("hidden") or b.get("hidden"):
            return False
        if self.by_pair.get(pair_key(a["id"], b["id"])):
            return True
        if any(set(rt.get("civs") or ()) == {a["id"], b["id"]} for rt in self.routes):
            return True
        if "known" in a or "known" in b:
            return b["id"] in (a.get("known") or []) or a["id"] in (b.get("known") or [])
        ca, cb = self.capital(a), self.capital(b)                     # (a world of the first generation: no contacts kept)
        near = ca is not None and cb is not None and math.hypot(ca["x"] - cb["x"], ca["z"] - cb["z"]) < 2200
        return near or abs((a.get("relations") or {}).get(b["id"], 0.0)) > 0.5


# ================================================================================================ the peoples
def _deed(ix, e, pid=None):
    """What a person did in an event, in the words of their own people (None if the event says nothing of them).  Towns
    are named as they were called then."""
    t = e.get("type")
    y = e.get("y")
    town = ix.tname((e.get("towns") or [None])[0], y) or "a town long gone"
    civs = e.get("civs") or []
    war = war_name(e.get("text")) or "a war"
    if t == "battle":
        return "held the field at %s for %s (%s)" % (town, ix.cname(civs[0]) or "their people", y)
    if t == "conquest":
        return "took %s from %s in the %s (%s)" % (town, ix.cname(civs[1]) if len(civs) > 1 else "the enemy", war, y)
    if t == "razing":
        return "razed %s in the %s (%s)" % (town, war, y)
    if t == "invention":
        m = _INVENT.search(e.get("text") or "")
        return "perfected %s at %s in %s" % (m.group(1) if m else "a great invention", town, y)
    if t == "plague":
        m = _PLAGUE.search(e.get("text") or "")
        return "nursed the sick through the %s of %s, which broke out at %s" % (m.group(1) if m else "plague", y, town)
    if t == "great_work":
        m = _WORK.search(e.get("text") or "")
        return "raised the %s of %s (%s)" % (m.group(1) if m else "great work", town, y)
    if t == "founding" and e.get("persons"):
        return "led the settlers who founded %s in %s" % (town, y)
    if t == "rebuilding":
        m = _RAISE.search(e.get("text") or "")
        if m:
            return "led the settlers who raised %s on the ruins of %s in %s" % (m.group(1), m.group(2), y)
        return "led the settlers who raised %s again from its ruins in %s" % (town, y)
    if t == "dynasty":
        p = ix.persons.get((e.get("persons") or [None])[0])
        cause = " after the poisoning" if "poisoning" in (e.get("text") or "") else ""
        return "brought the House of %s to power in %s%s" % (p.get("last") if p else "a new house", y, cause)
    if t == "assassination":
        ps = e.get("persons") or []
        if pid is not None and len(ps) > 1 and pid == ps[1]:
            victim = ix.persons.get(ps[0])
            return "is whispered to have poisoned %s %s in %s" % ((victim or {}).get("title") or "the ruler", ix.pname(ps[0]) or "", y)
        return None
    if t == "crime":
        m = _CRIME.search(e.get("text") or "")
        return "%s at %s (%s)" % (m.group(1) if m else "committed a crime remembered still", town, y)
    return None


ROLE_WORD = {"ruler": "ruler", "hero": "hero", "inventor": "inventor", "healer": "healer", "architect": "architect", "founder": "founder",
             "villain": "villain", "dynasty": "founder of a house"}


def _event(ix, i):
    return ix.events[i] if isinstance(i, int) and 0 <= i < len(ix.events) else None


def _figures(ix, c, limit=6):
    """The heroes and notable figures of a people: real people of the chronicle, and what they really did."""
    ps = ix.people_of.get(c["id"], [])
    out, seen = [], set()

    def add(p, role, deed, year):
        if p is None or p["id"] in seen or not deed:
            return
        seen.add(p["id"])
        name = ix.pname(p["id"])
        title = p.get("title")
        lead = ("%s %s" % (title, name)) if (title and role in ("ruler", "dynasty")) else name
        out.append({"name": name, "pid": p["id"], "role": ROLE_WORD.get(role, role), "year": year, "text": "%s %s." % (lead, deed)})

    rulers = [p for p in ps if p.get("role") == "ruler"]
    if rulers:
        add(rulers[0], "ruler", "ruled %s when the chronicle opened in %d" % (_mid(c["name"]), START_YEAR), START_YEAR)
    dyn = [e for e in ix.by_civ.get(c["id"], []) if e.get("type") == "dynasty" and e.get("persons")]
    if dyn:
        e = dyn[-1]
        add(ix.persons.get(e["persons"][0]), "dynasty", _deed(ix, e), e.get("y"))

    def best(role, types):
        cands = []
        for p in ps:
            if p.get("role") != role:
                continue
            ds = [d for d in (_event(ix, i) for i in p.get("deeds") or []) if d and d.get("type") in types]
            if ds:
                cands.append((sum(d.get("imp", 1) for d in ds), -_pnum(p["id"]), p, ds))
        if not cands:
            return None
        cands.sort(key=lambda q: (q[0], q[1]), reverse=True)
        return cands[0]

    for role, types in (("hero", ("battle", "conquest", "razing")), ("inventor", ("invention",)), ("healer", ("plague",)),
                        ("architect", ("great_work",)), ("founder", ("founding", "rebuilding")), ("villain", ("assassination", "crime"))):
        b = best(role, types)
        if not b:
            continue
        _, _, p, ds = b
        d0 = sorted(ds, key=lambda d: (-d.get("imp", 1), d.get("y", 0)))[0]
        deed = _deed(ix, d0, p["id"])
        if deed and role == "hero" and len(ds) > 1:
            deed += ", and %s more feat%s of arms" % (_num(len(ds) - 1), "s" if len(ds) > 2 else "")
        add(p, role, deed, d0.get("y"))
        if len(out) >= limit:
            break
    return out[:limit]


def _pnum(pid):
    try:
        return int(str(pid)[1:])
    except ValueError:
        return 0


def _historic(ix, c):
    """What the chronicle gives a people to remember: the town they lost, the great work, the long war, the plague."""
    out = {}
    for e in ix.by_civ.get(c["id"], []):
        t = e.get("type")
        cs = e.get("civs") or []
        if t == "razing" and len(cs) > 1 and cs[1] == c["id"]:
            out.setdefault("razed", e)
        elif t == "great_work":
            out.setdefault("work", e)
        elif t == "peace":
            out.setdefault("peace", e)
        elif t == "plague" and e.get("persons"):
            out.setdefault("plague", e)
        elif t == "assassination":
            out.setdefault("poison", e)
        elif t == "uprising":
            out.setdefault("uprising", e)
        elif t == "battle" and cs and cs[0] == c["id"] and e.get("towns"):
            out.setdefault("victory", e)
        elif t == "fall":
            out.setdefault("fall", e)
    return out


def _civ_lore(seed, ix, c):
    cid = c["id"]
    cult = c.get("culture") if c.get("culture") in CULT else DEFAULT_CULTURE
    C = _cult(cult)
    deity = _deity(cult)
    r = _rng(seed, "civ", cid)
    cap = ix.capital(c)
    seat = cap["name"] if cap else _plain(c["name"])
    pc = ix.pre.get(c.get("heirs_of")) or (ix.nearest_precursor(cap["x"], cap["z"]) if cap else None)
    first, first2 = _given(r, cult, "M"), _given(r, cult, "F")
    if r.random() < 0.5:
        first, first2 = first2, first
    hero = _person_name(r, cult)
    civ_m = _mid(c["name"])
    slots = {"deity": deity, "folk": C["folk"], "civ": civ_m, "seat": seat, "first": first, "first2": first2, "hero": hero,
             "land": LAND.get(cap["biome"] if cap else "", "these lands"), "year": c.get("founded") or START_YEAR,
             "lost": _mid(pc["name"]) if pc else "the old kings", "lost_fate": pc["fate"] if pc else "the great fall",
             "lost_art": pc["known_for"] if pc else "wonders no one can build now"}
    hist = _historic(ix, c)
    origin = _fmt(r.choice(C["origin"]), slots)
    # -- the founding epic: the myth, then what the chronicle itself records
    epic = [_fmt(r.choice(C["epic"]), slots)]
    rulers = [p for p in ix.people_of.get(cid, []) if p.get("role") == "ruler"]
    if rulers:
        p0 = rulers[0]
        epic.append("When the chronicle opens in %d, %s is ruled by %s %s of the House of %s." % (
            START_YEAR, civ_m, p0.get("title") or "its ruler", ix.pname(p0["id"]), p0.get("last")))
    mine = [e for e in ix.by_civ.get(cid, []) if e.get("y", 0) >= START_YEAR and e.get("imp", 1) >= 2]
    deed = next((e for e in mine if e.get("type") in ("great_work", "war", "conquest", "battle", "rebuilding")
                 or (e.get("type") == "founding" and e.get("persons"))), None) or \
        next((e for e in mine if e.get("type") == "invention"), None)
    if deed:
        epic.append("The chronicle's first great entry for them, in %s, reads: \"%s\"" % (deed["y"], deed["text"]))
    if hist.get("fall"):
        epic.append("In %s %s was no more; its last towns lay empty." % (hist["fall"]["y"], civ_m))
    # -- values, virtues, taboos
    vals = sorted((c.get("values") or {}).items(), key=lambda kv: (-kv[1], kv[0]))
    virtues = [VIRTUE[k] for k, _ in vals[:3] if k in VIRTUE]
    low = SCORN.get(vals[-1][0]) if vals else None
    gov = c.get("government")
    values = "The folk of %s prize %s above all things%s." % (civ_m, _join(virtues) or "their own ways",
                                                             (", and care little for %s" % low) if low else "")
    if gov:
        values += " They are governed by %s." % _article(gov)
    taboos = r.sample(C["taboos"], min(2, len(C["taboos"])))
    hooks = []
    if hist.get("poison"):
        hooks.append("offering a ruler a cup no one has tasted first")
    if hist.get("plague"):
        hooks.append("crossing a threshold unwashed in a fever year")
    if hist.get("razed"):
        e = hist["razed"]
        hooks.append("building on the ashes of %s without a blessing" % (ix.tname((e.get("towns") or [None])[0], e.get("y")) or "a razed town"))
    if hist.get("uprising"):
        hooks.append("trusting a clockwork servant")
    if hooks and r.random() < 0.75:
        taboos.append(r.choice(hooks))
    # -- gods and spirits (names as they read mid-sentence: "the Jade Serpent")
    spirits = r.sample(C["spirits"], min(2 if r.random() < 0.5 else 3, len(C["spirits"])))
    gods = [{"name": deity, "role": C["chief"]}] + [{"name": n.format_map(_Slots({"given": _given(r, cult)})), "role": d} for n, d in spirits]
    faith = float((c.get("values") or {}).get("faith", 0.5))
    s1 = gods[1]
    s2 = gods[2] if len(gods) > 2 else gods[1]
    if faith > 0.62:
        faith_t = "%s is worshipped in every home of %s as %s; lesser spirits are honoured too - %s, of %s, and %s, of %s." % (
            _cap(deity), civ_m, C["chief"], s1["name"], s1["role"], s2["name"], s2["role"])
    elif faith < 0.3:
        faith_t = "Few in %s are devout, though %s, %s, is still named at weddings and funerals, and %s, of %s, is asked for luck." % (
            civ_m, deity, C["chief"], s1["name"], s1["role"])
    else:
        faith_t = "They honour %s, %s, and lesser spirits besides: %s, of %s, and %s, of %s." % (
            deity, C["chief"], s1["name"], s1["role"], s2["name"], s2["role"])
    # -- customs and festivals
    customs = " ".join(_fmt(x, slots) for x in r.sample(C["customs"], min(2, len(C["customs"]))))
    fn, fd = r.choice(C["festivals"])
    festivals = [{"name": fn.format_map(_Slots(slots)), "text": _fmt(fd, slots) + "."}]
    if hist.get("work"):
        e = hist["work"]
        m = _WORK.search(e.get("text") or "")
        work = m.group(1) if m else "great work"
        festivals.append({"name": "%s Day" % " ".join(w[:1].upper() + w[1:] for w in work.split(" ")),
                          "text": "Every year the completion of the %s of %s (%s) is kept with music, lanterns and a holiday." % (
                              work, ix.tname((e.get("towns") or [None])[0], e.get("y")) or seat, e.get("y"))})
    elif hist.get("peace"):
        e = hist["peace"]
        wn = war_name(e.get("text")) or "War of the Old Grudge"
        festivals.append({"name": "the %s Remembrance" % wn.replace("War of the ", ""),
                          "text": "On the day the %s ended (%s), the names of its fallen are read aloud in %s." % (wn, e.get("y"), seat)})
    elif hist.get("plague"):
        e = hist["plague"]
        festivals.append({"name": "the Mercy Days", "text": "In memory of the healer %s, who nursed the sick in %s, the healthy cook for "
                                                            "the sick for three days every year." % (ix.pname(e["persons"][0]), e.get("y"))})
    elif hist.get("victory"):
        e = hist["victory"]
        tn = ix.tname(e["towns"][0], e.get("y"))
        festivals.append({"name": "the Feast of %s" % tn, "text": "The victory at %s in %s is celebrated with races, songs and a "
                                                                   "roasted ox." % (tn, e.get("y"))})
    # -- the look of their towns and their people (by their culture, at their stage of technology)
    tier = tech_tier(c.get("tech", 0.3))
    arch = _fmt(C["arch"][tier], slots)
    dress = _fmt(C["dress"][tier], slots)
    # -- sayings: their own, and one the chronicle gave them
    sayings = [{"text": _fmt(s, slots)} for s in r.sample(C["sayings"], min(2, len(C["sayings"])))]
    if hist.get("razed"):
        e = hist["razed"]
        tn = ix.tname((e.get("towns") or [None])[0], e.get("y")) or "the fallen town"
        sayings.append({"text": "Remember %s!" % tn, "note": "of a wrong never to be forgotten: %s burned in %s" % (tn, e.get("y"))})
    elif hist.get("work"):
        e = hist["work"]
        m = _WORK.search(e.get("text") or "")
        sayings.append({"text": "Sure as the %s of %s." % (m.group(1) if m else "great work", ix.tname((e.get("towns") or [None])[0], e.get("y")) or seat),
                        "note": "of anything built to last"})
    elif hist.get("peace"):
        sayings.append({"text": "Long as the %s." % (war_name(hist["peace"].get("text")) or "old war"), "note": "of anything that drags on"})
    entry = {"id": cid, "name": c["name"], "culture": cult, "folk": C["folk"], "deity": deity, "seat": seat, "hidden": bool(c.get("hidden")),
             "first": first, "hero": hero, "origin": origin, "epic": " ".join(epic), "values": values, "virtues": virtues,
             "taboos": taboos, "gods": gods, "faith": faith_t, "customs": customs, "festivals": festivals, "architecture": arch,
             "dress": dress, "heroes": _figures(ix, c), "sayings": sayings}
    entry["summary"] = civ_summary(entry)
    return entry


def civ_summary(e):
    """The one line a person knows of their people's lore (ai/social.py persona_prompt)."""
    virt = e.get("virtues") or []
    say = ((e.get("sayings") or [{}])[0] or {}).get("text")
    taboo = (e.get("taboos") or [None])[0]
    s = "%s (%s, who worship %s): %s" % (_plain(e.get("name")), e.get("folk"), e.get("deity"), _short(e.get("origin"), 150))
    if virt:
        s += " They prize %s" % _join(virt[:2])
        s += ("; taboo: %s." % taboo) if taboo else "."
    if say:
        s += " As they say: \"%s\"" % say
    return _short(s, 380)


# ================================================================================================ between the peoples
def _wars(ix, evs):
    """The wars of a pair, from their shared events in order: name, who declared it, when it began and ended, its deeds.
    (A battle's line names no war: it belongs to the war the pair is fighting at the time.)"""
    wars, cur = [], {}
    for e in sorted(evs, key=lambda e: (e.get("y", 0), e.get("id", 0))):
        t = e.get("type")
        if t not in ("war", "peace", "battle", "conquest", "razing"):
            continue
        wn = war_name(e.get("text"))
        if wn is None:
            rec = wars[-1] if wars and wars[-1].get("end") is None else None
            if rec is not None and t == "battle":
                rec["battles"] += 1
            continue
        rec = cur.get(wn)
        if t == "war" or rec is None:
            rec = {"name": wn, "start": e.get("y"), "by": (e.get("civs") or [None])[0] if t == "war" else None, "end": None,
                   "battles": 0, "deeds": []}
            wars.append(rec)
            cur[wn] = rec
        if t == "peace":
            rec["end"] = e.get("y")
            cur.pop(wn, None)
        elif t == "battle":
            rec["battles"] += 1
        elif t in ("conquest", "razing"):
            rec["deeds"].append(e)
    return wars


def _goods(rt, k):
    g = list(rt.get(k) or ["goods"])
    return _join([g[-1], g[0]] if len(g) > 1 and g[-1] != g[0] else g[:1])


def _relation(seed, ix, a, b):
    key = pair_key(a["id"], b["id"])
    if key.split("|")[0] != a["id"]:
        a, b = b, a
    r = _rng(seed, "pair", key)
    evs = ix.by_pair.get(key, [])
    Ca, Cb = _cult(a.get("culture")), _cult(b.get("culture"))
    A, B = _mid(a["name"]), _mid(b["name"])
    stance = ix.stance(a, b)
    wars = _wars(ix, evs)
    compacts = [e for e in evs if e.get("type") == "alliance"]
    routes = [rt for rt in ix.routes if rt.get("kind") == "foreign" and set(rt.get("civs") or ()) == {a["id"], b["id"]}]
    kin = a.get("culture") == b.get("culture")
    ca, cb = ix.capital(a), ix.capital(b)
    near = ca is not None and cb is not None and math.hypot(ca["x"] - cb["x"], ca["z"] - cb["z"]) < 1500
    story = []
    if kin:
        story.append("%s and %s are both %s who pray to %s; the old songs say the two peoples split %s." % (
            _cap(A), B, Ca["folk"], _deity(a.get("culture")), r.choice(Ca["schism"]).format_map(_Slots({"first": _given(r, a.get("culture"))}))))
    elif near:
        story.append("The %s of %s and the %s of %s %s." % (Ca["folk"], A, Cb["folk"], B, r.choice(
            ["have been neighbours since before the chronicle", "have shared a border for as long as anyone remembers",
             "have lived side by side since before the chronicle began"])))
    else:
        how = "the caravans" if (routes or compacts) else ("the battlefield" if wars else "travellers' tales")
        story.append("%s and %s lie far apart, and know each other from %s." % (_cap(A), B, how))
    if wars:
        w0 = wars[0]
        by = ix.cname(w0["by"]) if w0.get("by") else None
        other = B if w0.get("by") == a["id"] else A
        s = ("In %s %s declared the %s upon %s" % (w0["start"], by, w0["name"], other)) if by else \
            ("In %s the %s set them against each other" % (w0["start"], w0["name"]))
        s += (", and it ended in an uneasy peace in %s" % w0["end"]) if w0.get("end") else ", and it has never formally ended"
        if w0["deeds"]:
            d = w0["deeds"][0]
            win, lose = (list(d.get("civs") or []) + [None, None])[:2]
            tn = ix.tname((d.get("towns") or [None])[0], d.get("y"))
            if d.get("type") == "razing":
                s += "; %s was razed by %s" % (tn, ix.cname(win))
            else:
                s += "; %s took %s from %s" % (ix.pname((d.get("persons") or [None])[0]) or ix.cname(win), tn, ix.cname(lose))
        story.append(s + ".")
        if len(wars) > 1:
            wl = wars[-1]
            story.append("%s more war%s followed, the last of them the %s of %s%s." % (
                _cap(_num(len(wars) - 1)), "s" if len(wars) > 2 else "", wl["name"], wl["start"], "" if wl.get("end") else ", still unfinished"))
    # settlers on the other's ruins
    for e in sorted(ix.rebuilds.get(a["id"], []) + ix.rebuilds.get(b["id"], []), key=lambda e: (e.get("y", 0), e.get("id", 0))):
        builder = (e.get("civs") or [None])[0]
        other = b["id"] if builder == a["id"] else a["id"]
        tid = e["towns"][0]
        raze = [x for x in ix.by_town.get(tid, []) if x.get("type") == "razing" and x.get("y", 0) <= e.get("y", 0)
                and len(x.get("civs") or []) > 1 and x["civs"][1] == other]
        if not raze:
            continue
        m = _RAISE.search(e.get("text") or "")
        new, old = (m.group(1), m.group(2)) if m else (ix.tname(tid, e.get("y")), ix.tname(tid, e.get("y")))
        story.append("In %s settlers of %s raised %s on the ruins of %s, a town %s had lost in %s." % (
            e.get("y"), ix.cname(builder), new, old, ix.cname(other), raze[-1].get("y")))
        break
    if compacts:
        s = "They signed a trade compact in %s" % compacts[0].get("y")
        if len(compacts) > 1:
            s += " and renewed it %s" % ("once" if len(compacts) == 2 else "%s times" % _num(len(compacts) - 1))
        story.append(s + ".")
    if routes:
        rt = routes[0]
        story.append("Today caravans carry %s from %s to %s, and bring back %s." % (
            _goods(rt, "goods_ab"), ix.tname(rt["a"]), ix.tname(rt["b"]), _goods(rt, "goods_ba")))
    now = "Now they are %s" % STANCE_WORDS.get(stance, "at peace")
    cur_war = (a.get("wars") or {}).get(b["id"])
    if stance == "war" and cur_war:
        now += ": the %s has raged since %s" % (cur_war.get("name"), cur_war.get("since"))
    story.append(now + ".")
    if not kin:
        story.append("The %s call them %s, and are called %s in return." % (Ca["folk"], Cb["epithet"], Ca["epithet"]))
    # what kind of story it is
    hostile = STANCE_RANK.get(stance, 3) < 3
    if stance == "war":
        kind, title = "war", "the %s" % (cur_war.get("name") if cur_war else (wars[-1]["name"] if wars else "Open War"))
    elif len(wars) >= 3:
        kind, title = "enemies", r.choice(["the Long Feud", "the Old Enmity", "the Hundred-Year Grudge", "the Bitter Border"])
    elif wars and stance in ("allied", "friendly"):
        kind, title = "reconciled", r.choice(["the Mended Bond", "Swords into Ploughshares", "the Peace that Held"])
    elif wars:
        kind, title = "rivals", r.choice(["the Uneasy Peace", "the Cold Border", "the Unhealed Wound"])
    elif kin:
        kind, title = "kin", r.choice(["the Sundered Kin", "the Quarrel of Cousins"]) if hostile else \
            r.choice(["the Kindred Realms", "Two Branches of One Tree"])
    elif routes or compacts:
        goods = r.choice(list(routes[0].get("goods_ab") or ["salt"]) + list(routes[0].get("goods_ba") or [])) if routes else "salt"
        kind, title = "partners", r.choice(["the %s Road" % goods.title(), "the %s Compact" % goods.title()])
    elif hostile:
        kind, title = "neighbours", r.choice(["Bad Blood", "the Cold Border", "the Watchful Peace"])
    elif stance in ("allied", "friendly"):
        kind, title = "neighbours", r.choice(["Old Friends", "the Open Road"])
    else:
        kind, title = "neighbours", r.choice(["the Quiet Border", "Strangers on the Road"]) if near else "Distant Neighbours"
    story = story[:5]
    return {"a": a["id"], "b": b["id"], "stance": stance, "kind": kind, "title": title, "story": " ".join(story),
            "wars": [w["name"] for w in wars], "compacts": len(compacts), "events": len(evs)}


# ================================================================================================ towns
DISASTER_AFTER = {"flood": "the high-water mark is still painted on {landmark}", "great fire": "the bell that rang the alarm still hangs in {landmark}",
                  "famine": "an empty plate is still set at every feast", "earthquake": "a crack in {landmark} is shown to every visitor",
                  "harsh winter": "the old folk still measure every winter against it"}


def _founder_bits(cult, founder):
    """A founder's name as a place would carry it ('{founder}'s Well')."""
    if not founder:
        return None
    parts = founder.split(" ")
    return parts[0] if cult == "frost" else parts[-1]


def _then(ix, tid, y, name):
    """A town's name in a year, with a word for the reader when it has changed since."""
    nm = ix.tname(tid, y) or name
    return nm if nm == name else "%s (as %s was called then)" % (nm, name)


def _town_lore(seed, ix, t, civ_lore):
    tid = t["id"]
    r = _rng(seed, "town", tid)
    cult = t.get("culture") if t.get("culture") in CULT else DEFAULT_CULTURE
    C = _cult(cult)
    deity = _deity(cult)
    name = t.get("name") or "this place"
    civ = ix.civ.get(t.get("civ"))
    evs = sorted(ix.by_town.get(tid, []), key=lambda e: (e.get("y", 0), e.get("id", 0)))
    found_ev = next((e for e in evs if e.get("type") == "founding" and e.get("persons")), None)
    rebuilds = [e for e in evs if e.get("type") == "rebuilding"]
    founder = ix.pname(found_ev["persons"][0]) if found_ev else None
    fciv = ix.civ.get((found_ev.get("civs") or [None])[0]) if found_ev else None
    fcult = fciv.get("culture") if fciv and fciv.get("culture") in CULT else cult
    if founder is None and not rebuilds:
        fp = next((ix.persons.get(pid) for pid in t.get("notables") or [] if (ix.persons.get(pid) or {}).get("role") == "founder"), None)
        founder = ix.pname(fp["id"]) if fp else None
    myth_founder = founder or (civ_lore.get(t.get("civ"), {}).get("hero") if t.get("capital") else None) or _person_name(r, cult)
    works = t.get("great_works") or []
    if works:
        landmark = "the %s" % works[0]
    else:
        tpl = r.choice(C["landmarks"])
        landmark = tpl.format_map(_Slots({"deity": deity, "founder": _founder_bits(cult, myth_founder)}))
        if "{" not in tpl and r.random() < 0.65:
            landmark = "%s of %s" % (landmark, name)          # ("the Forum of Fabrium": every town its own)
    omen = r.choice(_cult(fcult)["omens"])
    founded = t.get("founded")
    kind = TOWN_KIND.get(t.get("type"), "town")
    # -- how it was founded (and raised again, if it was)
    pc = ix.pre.get(t.get("precursor_of"))
    if pc is not None:
        founding = "%s was raised by %s around %s, when they were famed for %s; it was abandoned in %s, in the years of %s." % (
            name, _mid(pc["name"]), founded, pc.get("known_for"), t.get("destroyed_year") or pc.get("end"), pc.get("fate"))
    elif t.get("hidden"):
        heirs = ix.pre.get((civ or {}).get("heirs_of"))
        founding = "%s was founded in %s by the last of %s, who withdrew into the high valleys after %s; no road leads there." % (
            name, founded, _mid(heirs["name"]) if heirs else "the old peoples", heirs["fate"] if heirs else "the fall of their world")
    elif t.get("capital") and civ:
        founding = "%s has been the seat of %s since its founding in %s. They say %s chose the spot %s." % (
            name, _mid(civ["name"]), (civ.get("founded") or founded), myth_founder, omen)
    elif found_ev:
        y = found_ev.get("y")
        mother = ix.tname(t.get("mother"), y)
        founding = "Settlers %sled by %s came%s in %s and founded %s %s." % (
            ("of %s " % _mid(fciv["name"])) if fciv else "", founder, (" from %s" % mother) if mother else "", y, ix.tname(tid, y) or name, omen)
    elif t.get("independent"):
        if t.get("type") == "monastery":
            founding = "Monks devoted to %s came here in %s seeking silence, and %s grew round their cloister." % (deity, founded, name)
        elif t.get("type") == "camp":
            founding = "%s began in %s as a scavengers' camp round a heap of salvage, and no realm has ever claimed it." % (name, founded)
        else:
            founding = "A few families of %s who wanted no lord settled %s in %s, %s." % (C["folk"], name, founded, omen)
    elif civ:
        founding = "%s was founded in %s by %s, %s." % (name, founded or "the old days", _mid(civ["name"]), omen)
    else:
        founding = "No one remembers who founded %s, only that they chose the spot %s." % (name, omen)
    for rb in rebuilds[:2]:
        m = _RAISE.search(rb.get("text") or "")
        y = rb.get("y")
        raze = [x for x in evs if x.get("type") == "razing" and x.get("y", 0) <= y]
        old = m.group(2) if m else ix.tname(tid, y - 1)
        who = ix.pname((rb.get("persons") or [None])[0]) or "a band of settlers"
        bciv = ix.cname((rb.get("civs") or [None])[0])
        wrecked = (" was razed in %s, in the %s, and" % (raze[-1].get("y"), war_name(raze[-1].get("text")) or "war")) if raze else " lay in ruins until"
        founding += " %s%s in %s settlers of %s led by %s raised %s on its ruins." % (
            old, wrecked, y, bciv or "a neighbouring realm", who, ("it again as " + m.group(1)) if m else "it again")
    if t.get("rebuilt") and not rebuilds and not t.get("destroyed"):
        founding += " It lay in ruins for a time, and was settled again in %s." % t["rebuilt"]
    # -- what is told of it (as it was called at the time)
    facts = []
    for e in evs:
        ty = e.get("type")
        y = e.get("y")
        then = _then(ix, tid, y, name)
        if ty == "great_work":
            m = _WORK.search(e.get("text") or "")
            arch = ix.pname((e.get("persons") or [None])[0])
            facts.append((5, "The %s, completed in %s under the architect %s, %s." % (
                m.group(1) if m else "great work", y, arch or "a forgotten master", r.choice(
                    ["is said to hold a stone from every house in town", "is where the couples of %s are married" % name,
                     "is lit on every feast day and can be seen for miles", "has a secret stair only the architect's heirs know"]))))
        elif ty == "plague":
            m = _PLAGUE.search(e.get("text") or "")
            healer = ix.persons.get((e.get("persons") or [None])[0])
            if healer:
                facts.append((4, "The %s broke out in %s in %s; the healer %s is remembered for %s mercy, and %s still keeps %s's Day." % (
                    m.group(1) if m else "plague", then, y, ix.pname(healer["id"]), "her" if healer.get("sex") == "F" else "his", name,
                    healer.get("first"))))
        elif ty == "disaster":
            m = re.match(r"^An? (.+?) strikes", e.get("text") or "")
            k = m.group(1) if m else "disaster"
            after = DISASTER_AFTER.get(k, "no one who lived through it speaks of it").format_map(_Slots({"landmark": landmark}))
            facts.append((3, "In %s %s %s struck %s, and %s." % (y, "an" if k[:1] in "aeiou" else "a", k, then, after)))
        elif ty == "uprising":
            facts.append((4, "The Gearborn Uprising began in %s in %s: the clockwork labourers turned on their masters, and the foundries "
                             "burned for a season." % (then, y)))
        elif ty == "crime" and e.get("persons"):
            m = _CRIME.search(e.get("text") or "")
            facts.append((2, "In %s %s %s in %s; its mothers still frighten their children with the name." % (
                y, ix.pname(e["persons"][0]), m.group(1) if m else "did a wicked thing", then)))
        elif ty == "conquest" and len(e.get("civs") or []) > 1:
            facts.append((3, "%s was taken from %s in %s by %s, during the %s." % (
                _cap(then), ix.cname(e["civs"][1]), y, ix.pname((e.get("persons") or [None])[0]) or ix.cname(e["civs"][0]),
                war_name(e.get("text")) or "war")))
        elif ty == "razing" and len(e.get("civs") or []) > 1:
            facts.append((4, "In %s %s was razed by %s in the %s%s." % (
                y, then, ix.cname(e["civs"][0]), war_name(e.get("text")) or "war",
                (", led by %s" % ix.pname(e["persons"][0])) if e.get("persons") else "")))
        elif ty == "battle":
            facts.append((2, "The Battle of %s (%s) is remembered here: %s held the field for %s." % (
                ix.tname(tid, y) or name, y, ix.pname((e.get("persons") or [None])[0]) or "a nameless captain",
                ix.cname((e.get("civs") or [None])[0]))))
    heroes = [ix.persons.get(pid) for pid in t.get("notables") or []]
    heroes = [p for p in heroes if p and p.get("role") == "hero" and p.get("deeds")]
    if heroes:
        p = max(heroes, key=lambda p: (len(p["deeds"]), -_pnum(p["id"])))
        d = _event(ix, p["deeds"][0])
        deed = _deed(ix, d, p["id"]) if d else None
        if deed:
            facts.append((3, "Every child in %s knows of %s, who %s." % (name, ix.pname(p["id"]), deed)))
    for rm in t.get("rumors") or []:
        if rm.get("poi") and rm.get("text"):
            facts.append((1, rm["text"]))
            break
    facts.sort(key=lambda f: -f[0])
    legend = [facts[0][1]] if facts else []
    if not facts or r.random() < 0.5:
        legend.append(_fmt(r.choice(C["legends"]), {"name": name, "landmark": landmark, "deity": deity}))
    if t.get("destroyed") and pc is None:
        legend.append("Only ruins remain, and few travellers stop there after dark.")
    return {"id": tid, "name": name, "kind": kind, "founding": _cap(founding), "legend": " ".join(legend), "landmark": landmark}


# ================================================================================================ the lost age
def _site_lore(seed, ix, p):
    r = _rng(seed, "site", p.get("id"))
    pc = ix.pre.get(p.get("civ"))
    nm = p.get("name") or "a nameless ruin"
    kind = p.get("kind")
    s = []
    if pc:
        s.append("%s was raised by %s in %s, when they were famed for %s." % (_cap(nm), _mid(pc["name"]), p.get("built"), pc.get("known_for")))
    else:
        s.append("No one remembers who raised %s." % nm)
    s.append(r.choice(SITE_MYTH.get(kind) or ["Its builders left no word of what it was for."]))
    if ix.living:
        near = min(ix.living, key=lambda t: math.hypot(t["x"] - p.get("x", 0), t["z"] - p.get("z", 0)))
        C = _cult(near.get("culture"))
        s.append("In %s, the nearest town, the %s %s." % (near["name"], C["folk"], C["ruins"]))
    relic = RELIC_WORDS.get(p.get("relic"))
    if pc and relic:
        s.append("It fell silent in %s, and %s is said to lie within it still." % (pc.get("fate"), relic))
    elif relic:
        s.append("%s is said to lie within it still." % _cap(relic))
    return {"id": p.get("id"), "name": nm, "kind": kind, "builder": pc["name"] if pc else None, "legend": " ".join(s)}


def _precursor_lore(seed, ix, pc):
    r = _rng(seed, "precursor", pc.get("id"))
    sites = [p for p in ix.pois if p.get("civ") == pc.get("id")]
    s = ["%s rose in %s with its seat at %s, and ruled the land until %s." % (_cap(_mid(pc["name"])), pc.get("start"), pc.get("seat_name"),
                                                                            pc.get("end"))]
    art = pc.get("known_for")
    if art:
        s.append("It was famed for %s%s." % (art, ("; " + ARTS_MYTH[art]) if art in ARTS_MYTH else ""))
    s.append("It fell in %s, %s." % (pc.get("fate"), pc.get("how") or "and no one knows how"))
    if sites:
        kinds = {}
        for p in sites:
            kinds[p.get("kind")] = kinds.get(p.get("kind"), 0) + 1
        words = [KIND_WORDS.get(k, (k, k + "s"))[0 if n == 1 else 1] for k, n in sorted(kinds.items(), key=lambda kv: -kv[1])]
        s.append("Its %s still stand in the wild%s." % (_join(words), r.choice(["", ", and treasure-seekers still go looking for them",
                                                                                 ", and the old folk will not go near them after dark"])))
    out = {"id": pc.get("id"), "name": pc.get("name"), "start": pc.get("start"), "end": pc.get("end"), "fate": pc.get("fate"),
           "legend": " ".join(s)}
    heirs = ix.civ.get(pc.get("heirs"))
    if heirs is not None:
        out["heirs"] = heirs["id"]
        out["heirs_note"] = "Not all of them died: their heirs live on, hidden in the high valleys, as %s." % _mid(heirs["name"])
    return out


# ================================================================================================ the whole lore
def build_lore(seed, hist, wm=None, progress=None):
    """The world's lore, written from its seed and its history (the same seed and history always give the same lore).
    Reads the history and the world map; changes neither."""
    ix = _Index(hist, wm)

    def tell(label, f):
        if progress:
            try:
                progress(label, f)
            except Exception:
                pass
    lore = {"v": LORE_VERSION, "seed": seed, "source": "procedural", "llm": None, "civs": {}, "relations": {}, "towns": {},
            "sites": {}, "precursors": {}, "cultures": {}}
    tell("Telling the old stories of the peoples", 0.0)
    for c in ix.civs:
        lore["civs"][c["id"]] = _civ_lore(seed, ix, c)
    tell("Telling how the peoples met", 0.25)
    for i, a in enumerate(ix.civs):
        for b in ix.civs[i + 1:]:
            if ix.met(a, b):
                lore["relations"][pair_key(a["id"], b["id"])] = _relation(seed, ix, a, b)
    tell("Telling the legends of the towns", 0.45)
    for t in ix.towns:
        lore["towns"][t["id"]] = _town_lore(seed, ix, t, lore["civs"])
    tell("Telling the legends of the lost age", 0.85)
    for p in ix.pois:
        if p.get("id") is not None:
            lore["sites"][p["id"]] = _site_lore(seed, ix, p)
    for pc in ix.precursors:
        lore["precursors"][pc["id"]] = _precursor_lore(seed, ix, pc)
    for cult in sorted({t.get("culture") for t in ix.towns if t.get("culture") in CULT}):
        C = CULT[cult]
        r = _rng(seed, "culture", cult)
        lore["cultures"][cult] = {"folk": C["folk"], "deity": _deity(cult), "summary": "%s honour %s, %s. As they say: \"%s\"" % (
            _cap(C["folk"]), _deity(cult), C["chief"], _fmt(r.choice(C["sayings"]), {"deity": _deity(cult)}))}
    tell("The old stories are told", 1.0)
    return lore


def valid(lore):
    """Is this a lore dict this version can show (read back from lore.json)?"""
    return isinstance(lore, dict) and isinstance(lore.get("civs"), dict) and isinstance(lore.get("towns"), dict)


# ================================================================================================ what the player may read
BOOK_PARTS = ("peoples", "relations", "towns", "lost")


def book_view(lore, hist, known_towns, visible_civs, found_sites, pos=None, here=None, visited=(), query=None, town=None,
              limit=60, wm=None, parts=None):
    """The Journal's Lore tab (GET /api/lore/book): the lore of the peoples, towns and sites the player knows of - never a
    word of a hidden people (or of their towns, or of a lost-age people's surviving heirs) before they are found.
    known_towns, visible_civs, found_sites: sets of ids; pos: (x, z); here: the town the player stands in; query: towns whose
    name contains it; town: one town's id; parts: which of BOOK_PARTS to send (all by default)."""
    lore = lore if valid(lore) else {}
    parts = set(parts or BOOK_PARTS)
    civ_by = {c["id"]: c for c in getattr(hist, "civs", []) or []}
    out = {"v": lore.get("v"), "source": lore.get("source", "none"), "llm": lore.get("llm")}
    peoples = []
    for cid, e in (lore.get("civs") or {}).items() if "peoples" in parts else ():
        c = civ_by.get(cid)
        if c is None or cid not in visible_civs:
            continue
        d = dict(e)
        d.update({"color": c.get("color"), "fallen": bool(c.get("fallen")), "towns": sum(1 for tid in c.get("towns") or [] if tid in known_towns)})
        d.pop("summary", None)
        peoples.append(d)
    peoples.sort(key=lambda d: (d["fallen"], d.get("hidden", False), -d["towns"]))
    out["peoples"] = peoples
    rel = []
    for key, e in (lore.get("relations") or {}).items() if "relations" in parts else ():
        if e.get("a") in visible_civs and e.get("b") in visible_civs and e.get("a") in civ_by and e.get("b") in civ_by:
            ca, cb = civ_by[e["a"]], civ_by[e["b"]]
            d = dict(e, key=key, a_name=ca["name"], b_name=cb["name"], a_color=ca.get("color"), b_color=cb.get("color"))
            rel.append(d)
    rel.sort(key=lambda d: (STANCE_RANK.get(d.get("stance"), 3), -d.get("events", 0)))
    out["relations"] = rel
    towns = [t for t in getattr(hist, "towns", []) or [] if t["id"] in known_towns and t["id"] in (lore.get("towns") or {})]
    out["towns_known"] = len(towns)
    if "towns" not in parts:
        towns = []
    if town:
        towns = [t for t in towns if t["id"] == town]
    elif query:
        ql = str(query).strip().lower()
        towns = [t for t in towns if ql in (t.get("name") or "").lower()]
    px, pz = (pos[0], pos[1]) if pos else (0.0, 0.0)
    visited = set(visited or ())
    towns.sort(key=lambda t: (t["id"] != here, math.hypot(t["x"] - px, t["z"] - pz)))
    tl = []
    for t in towns[:max(1, int(limit))]:
        e = lore["towns"][t["id"]]
        c = civ_by.get(t.get("civ"))
        tl.append(dict(e, civ=c["name"] if c and c["id"] in visible_civs else None, color=c.get("color") if c else None,
                       culture=t.get("culture"), type=t.get("type"), destroyed=bool(t.get("destroyed")), here=t["id"] == here,
                       visited=t["id"] in visited, dist=int(math.hypot(t["x"] - px, t["z"] - pz)) if pos else None))
    out["towns"] = tl
    sites = []
    pois = {p.get("id"): p for p in (getattr(wm, "pois", None) or [])} if wm is not None else {}
    for sid, e in (lore.get("sites") or {}).items() if "lost" in parts else ():
        if sid in found_sites:
            p = pois.get(sid) or {}
            fd = p.get("found") or p.get("discovered")
            sites.append(dict(e, by=fd.get("by") if isinstance(fd, dict) else None))
    out["sites"] = sites
    out["sites_unfound"] = max(0, len(lore.get("sites") or {}) - len(sites))
    lost = []
    for pid, e in (lore.get("precursors") or {}).items() if "lost" in parts else ():
        d = {k: v for k, v in e.items() if k not in ("heirs", "heirs_note")}
        if e.get("heirs") in visible_civs and e.get("heirs_note"):
            d["heirs_note"] = e["heirs_note"]
        lost.append(d)
    lost.sort(key=lambda d: d.get("start") or 0)
    out["lost_age"] = lost
    return out


# ================================================================================================ what a person knows
def npc_line(lore, town, culture=None, civ=None):
    """One line of their own people's lore and values, for a person's language-model persona (ai/social.py): their
    realm's (their town's, else the one they were born to: civ), when they are of its people; else their culture's.
    '' without lore."""
    if not valid(lore):
        return ""
    town = town or {}
    culture = culture or town.get("culture")
    cid = town.get("civ") or civ
    e = (lore.get("civs") or {}).get(cid) if cid else None
    if e and (not culture or e.get("culture") == culture):
        return e.get("summary") or civ_summary(e)
    ce = (lore.get("cultures") or {}).get(culture)
    if ce:
        return ce.get("summary", "")
    return (e.get("summary") or "") if e else ""


def legend_reply(rng, lore, town, culture=None, civ=None):
    """What someone says, without a language model, when asked for a legend: a myth of their people, a saying, the tale
    of their town or a festival.  None without lore."""
    if not valid(lore):
        return None
    town = town or {}
    culture = culture or town.get("culture")
    cid = town.get("civ") or civ
    e = (lore.get("civs") or {}).get(cid) if cid else None
    if e and culture and e.get("culture") != culture:
        e = None
    tl = (lore.get("towns") or {}).get(town.get("id"))
    opts = []
    if e:
        opts.append("My people tell it like this: %s" % _short(e.get("origin"), 300))
        if e.get("sayings"):
            s = rng.choice(e["sayings"])
            opts.append("We have a saying: \"%s\"%s" % (s.get("text"), (" - %s." % s["note"]) if s.get("note") else ""))
        if e.get("festivals"):
            f = rng.choice(e["festivals"])
            opts.append("Have you never seen %s? %s" % (f.get("name"), _short(f.get("text"), 220)))
        if e.get("heroes"):
            h = rng.choice(e["heroes"])
            opts.append("Ever heard of %s? %s" % (h.get("name"), _short(h.get("text"), 240)))
    if tl:
        opts.append(_short(tl.get("legend"), 300))
        opts.append(_short(tl.get("founding"), 300))
    if not opts:
        ce = (lore.get("cultures") or {}).get(culture)
        return _short(ce.get("summary"), 300) if ce else None
    return rng.choice([o for o in opts if o]) if any(opts) else None


# ================================================================================================ the language model's lore
LLM_SYSTEM = (
    "You are the loremaster of an invented world in a living-world simulation game. You write the myths, legends and "
    "histories its peoples tell about themselves and each other. Ground everything in the FACTS you are given: never change "
    "a name, a year, a war, a ruler or the outcome of anything in them, and never contradict them - add motives, myths, songs, "
    "omens, customs and colour around them. Invent gods, spirits, customs, festivals and sayings freely, as long as they fit "
    "the people's culture as described. Write fresh, vivid, specific lore - not a paraphrase of the facts. Plain prose only: no "
    "markdown, no lists inside a text, no quotation marks around a whole text. Keep each text to 1-4 sentences. Record your "
    "work only by calling the tool you are given.")


def _p(desc):
    return {"type": "string", "description": desc}


def _tool(name, desc, props, required):
    return {"type": "function", "function": {"name": name, "description": desc,
                                             "parameters": {"type": "object", "properties": props, "required": required}}}


LLM_TOOLS = {
    "civ": _tool("record_civilization_lore", "Record the new lore of one people (a civilisation).", {
        "civ_id": _p("The people's id from the facts, e.g. c3."),
        "origin_myth": _p("How this people says the world and they themselves began: 2-4 sentences."),
        "founding_epic": _p("The epic of their founding, true to the facts about their seat and founding year: 2-4 sentences."),
        "values": _p("Their virtues and what they despise: 1-3 sentences."),
        "taboos": {"type": "array", "description": "2-4 taboos, each a short phrase.", "items": _p("A taboo.")},
        "gods": {"type": "array", "description": "Their chief god first (keep the name given in the facts), then 1-3 lesser gods or spirits.",
                 "items": {"type": "object", "properties": {"name": _p("Name."), "domain": _p("What it rules over, a few words.")},
                           "required": ["name", "domain"]}},
        "customs": _p("Customs and manners: 1-3 sentences."),
        "festival": {"type": "object", "description": "One festival.", "properties": {
            "name": _p("Its name."), "description": _p("How it is kept: 1-2 sentences.")}, "required": ["name", "description"]},
        "architecture": _p("How their towns look: one sentence."),
        "dress": _p("How they dress: one sentence."),
        "hero_tales": {"type": "array", "description": "Tales of the notable people listed in the facts (their exact names): 1-2 sentences each.",
                       "items": {"type": "object", "properties": {"name": _p("Exact name from the facts."), "tale": _p("The tale.")},
                                 "required": ["name", "tale"]}},
        "sayings": {"type": "array", "description": "2-4 proverbs of this people.", "items": _p("A proverb.")},
    }, ["civ_id", "origin_myth"]),
    # (the batched requests take every subject in one call: many servers answer with a single tool call; a reply
    # with one call per subject is read as well)
    "rel": _tool("record_relation_lore", "Record the stories of the dealings between the pairs of peoples in the facts, one entry per pair.", {
        "stories": {"type": "array", "description": "One entry for each pair.", "items": {"type": "object", "properties": {
            "civ_a": _p("Id of the first people, e.g. c1."), "civ_b": _p("Id of the second people, e.g. c4."),
            "title": _p("A short title for their story, e.g. The Salt Compact."),
            "story": _p("Their story, true to their shared chronicle: 2-4 sentences.")}, "required": ["civ_a", "civ_b", "story"]}}},
        ["stories"]),
    "town": _tool("record_town_legend", "Record the legends of the towns in the facts, one entry per town.", {
        "towns": {"type": "array", "description": "One entry for each town.", "items": {"type": "object", "properties": {
            "town_id": _p("The town's id from the facts, e.g. t12."),
            "founding_legend": _p("How the town was founded, true to the facts: 1-3 sentences."),
            "local_legend": _p("A legend, ghost story or local belief of the town: 1-3 sentences."),
            "landmark": _p("The name of its best-known landmark, a few words.")}, "required": ["town_id", "local_legend"]}}},
        ["towns"]),
    "site": _tool("record_site_legend", "Record the legends of the sites of the lost age in the facts, one entry per site.", {
        "sites": {"type": "array", "description": "One entry for each site.", "items": {"type": "object", "properties": {
            "site_id": _p("The site's id from the facts, e.g. a3."),
            "legend": _p("What is told of it, tying it to the people who built it: 2-4 sentences.")}, "required": ["site_id", "legend"]}}},
        ["sites"]),
}
TOOL_KIND = {v["function"]["name"]: k for k, v in LLM_TOOLS.items()}
ID_KEY = {"civ": "civ_id", "rel": "civ_a", "town": "town_id", "site": "site_id"}
LIST_KEY = {"rel": "stories", "town": "towns", "site": "sites"}


def _entries(kind, args):
    """The subjects one call records: its list (a batched call), or the call itself (one subject)."""
    for k in (LIST_KEY.get(kind), "entries", "items"):
        if k and isinstance(args.get(k), list):
            return [a for a in args[k] if isinstance(a, dict)]
    return [args]

_TAG = re.compile(r"<[^>]{0,300}>")
_MDLINK = re.compile(r"\[([^\]]{0,200})\]\([^)]{0,300}\)")
_BULLET = re.compile(r"(^|\n)\s*(?:[-*•]|\d+[.)])\s+")
_HEAD = re.compile(r"(^|\n)\s*#{1,6}\s*")
_META = re.compile(r"\b(as an ai|language model|i cannot|i can't|i'm sorry|i am sorry|tool call|function call|json)\b", re.I)


def clean_text(v, cap=600, min_len=8):
    """A string from the language model made safe to show: no markup, no control characters, one line, at most cap
    characters (cut at a sentence where it can be); None if nothing usable is left."""
    if not isinstance(v, str):
        return None
    s = _TAG.sub("", v)
    s = _MDLINK.sub(lambda m: m.group(1), s)
    s = _HEAD.sub(" ", s)
    s = _BULLET.sub(" ", s)
    s = s.replace("**", "").replace("__", "").replace("`", "").replace("*", "").replace("#", "")
    s = "".join(ch for ch in s if ch >= " " or ch in "\n\t")
    s = _SPACE.sub(" ", s).strip()
    for q in ('"', "'", "“”", "‘’"):
        a, b = (q[0], q[-1])
        if len(s) > 2 and s[0] == a and s[-1] == b and s.count(a) + (s.count(b) if a != b else 0) == 2:
            s = s[1:-1].strip()
    if len(s) < min_len or _META.search(s) or "{" in s or "}" in s:
        return None
    if len(s) > cap:
        cut = s[:cap]
        i = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
        s = cut[:i + 1] if i > cap * 0.4 else cut[:cut.rfind(" ")].rstrip(",;:- ") + "."
    return s


def _hidden_words(ix):
    """Names a text the player may read before the hidden people are found must not contain."""
    w = set()
    for c in ix.civs:
        if c.get("hidden"):
            w.add(c["name"].lower())
            w.add(_plain(c["name"]).lower())
            for tail in ("Halls of ", "of "):
                if tail in c["name"]:
                    w.add(c["name"].split(tail)[-1].lower())
    for tid in ix.hidden_towns:
        nm = ix.tname(tid)
        if nm:
            w.add(nm.lower())
    return {x for x in w if len(x) >= 4}


def _world_facts(ix, public=True, subject=None):
    pres = ", ".join("%s (%s-%s, seat %s, famed for %s, fell in %s)" % (pc["name"], pc.get("start"), pc.get("end"), pc.get("seat_name"),
                                                                      pc.get("known_for"), pc.get("fate")) for pc in ix.precursors)
    peoples = []
    for c in ix.civs:
        if c.get("hidden") and (public or c["id"] != subject):
            continue
        cult = c.get("culture") if c.get("culture") in CULT else DEFAULT_CULTURE
        peoples.append("%s %s (%s%s)" % (c["id"], c["name"], CULT[cult]["folk"], ", fallen" if c.get("fallen") else ""))
    lines = ["WORLD: the chronicle runs from %d to %d; era: %s." % (START_YEAR, ix.present, ix.era)]
    if pres:
        lines.append("THE LOST AGE, before the chronicle: %s." % pres)
    lines.append("PEOPLES: %s." % "; ".join(peoples))
    return "\n".join(lines)


def _civ_facts(ix, lore, c):
    cult = c.get("culture") if c.get("culture") in CULT else DEFAULT_CULTURE
    info = N.CULTURES.get(cult) or {}
    e = lore["civs"].get(c["id"]) or {}
    vals = sorted((c.get("values") or {}).items(), key=lambda kv: -kv[1])
    ruler = ix.persons.get(c.get("ruler"))
    cap = ix.capital(c)
    lines = ["SUBJECT: %s %s." % (c["id"], c["name"]),
             "Culture: %s - %s" % (CULT[cult]["folk"], info.get("desc", "")),
             "Chief god (keep this name): %s." % _deity(cult),
             "Government: %s. Founded: %s. Seat: %s." % (c.get("government"), c.get("founded"), cap["name"] if cap else "?"),
             "Values, strongest first: %s; weakest: %s." % (", ".join(k for k, _ in vals[:3]), vals[-1][0] if vals else "?")]
    if ruler and not c.get("fallen"):
        lines.append("Ruler now: %s %s of the House of %s." % (ruler.get("title") or "", ix.pname(ruler["id"]), c.get("dynasty")))
    if c.get("fallen"):
        lines.append("This people has fallen: none of its towns stands.")
    if c.get("hidden"):
        heirs = ix.pre.get(c.get("heirs_of"))
        lines.append("They are a hidden people, heirs of %s, living in secret valleys no other people knows of." % (heirs["name"] if heirs else "the lost age"))
    tech = c.get("techs") or []
    if tech:
        lines.append("They know: %s." % ", ".join(tech[-6:]))
    evs = [x for x in ix.by_civ.get(c["id"], []) if x.get("type") not in ("death", "succession") and not x.get("secret")]
    evs = sorted(evs, key=lambda x: (-x.get("imp", 1), x.get("y", 0)))[:12]
    if evs:
        lines.append("Their chronicle:")
        lines += ["- %s: %s" % (x.get("y"), x.get("text")) for x in sorted(evs, key=lambda x: x.get("y", 0))]
    if e.get("heroes"):
        lines.append("Notable people (use these exact names): %s" % "; ".join("%s (%s): %s" % (h["name"], h["role"], h["text"]) for h in e["heroes"]))
    st = []
    for o in ix.civs:
        if o is c or o.get("hidden"):
            continue
        if ix.met(c, o):
            st.append("%s: %s" % (o["name"], ix.stance(c, o)))
    if st:
        lines.append("How they stand with the peoples they know: %s." % "; ".join(st))
    return "\n".join(lines)


def _rel_facts(ix, lore, key):
    e = lore["relations"][key]
    a, b = ix.civ[e["a"]], ix.civ[e["b"]]
    ca = a.get("culture") if a.get("culture") in CULT else DEFAULT_CULTURE
    cb = b.get("culture") if b.get("culture") in CULT else DEFAULT_CULTURE
    lines = ["PAIR %s and %s: %s (%s) and %s (%s). Stance now: %s." % (a["id"], b["id"], a["name"], CULT[ca]["folk"], b["name"],
                                                                      CULT[cb]["folk"], e.get("stance"))]
    evs = sorted(ix.by_pair.get(key, []), key=lambda x: (-x.get("imp", 1), x.get("y", 0)))[:8]
    if evs:
        lines += ["- %s: %s" % (x.get("y"), x.get("text")) for x in sorted(evs, key=lambda x: x.get("y", 0))]
    for rt in ix.routes:
        if rt.get("kind") == "foreign" and set(rt.get("civs") or ()) == {a["id"], b["id"]}:
            lines.append("Trade road: %s to %s, carrying %s; back: %s." % (ix.tname(rt["a"]), ix.tname(rt["b"]),
                                                                          ", ".join(rt.get("goods_ab") or []), ", ".join(rt.get("goods_ba") or [])))
            break
    return "\n".join(lines)


def _town_facts(ix, lore, t):
    c = ix.civ.get(t.get("civ"))
    cult = t.get("culture") if t.get("culture") in CULT else DEFAULT_CULTURE
    lines = ["TOWN %s: %s, a %s (%s) in %s%s; founded %s%s." % (
        t["id"], t.get("name"), TOWN_KIND.get(t.get("type"), "town"), CULT[cult]["folk"], LAND.get(t.get("biome"), "the wilds"),
        (", by the sea" if t.get("seaside") else ", on a river" if t.get("river") else ""), t.get("founded"),
        ("; the seat of %s" % c["name"]) if t.get("capital") and c else ("; part of %s" % c["name"]) if c else "; independent")]
    if t.get("old_names"):
        lines.append("Earlier names: %s." % ", ".join(t["old_names"]))
    if t.get("great_works"):
        lines.append("Great works: %s." % ", ".join(t["great_works"]))
    evs = sorted(ix.by_town.get(t["id"], []), key=lambda x: (-x.get("imp", 1), x.get("y", 0)))[:6]
    lines += ["- %s: %s" % (x.get("y"), x.get("text")) for x in sorted(evs, key=lambda x: x.get("y", 0))]
    return "\n".join(lines)


def _site_facts(ix, lore, p):
    pc = ix.pre.get(p.get("civ"))
    kw = KIND_WORDS.get(p.get("kind"), (p.get("kind"), ""))[0]
    s = "SITE %s: %s, a %s in %s" % (p["id"], p.get("name"), kw, LAND.get(p.get("biome"), "the wilds"))
    if pc:
        s += "; built in %s by %s (famed for %s; fell in %s, %s)" % (p.get("built"), pc["name"], pc.get("known_for"), pc.get("fate"), pc.get("how"))
    relic = RELIC_WORDS.get(p.get("relic"))
    if relic:
        s += "; said to hold %s" % relic
    living = [t for t in ix.towns if not t.get("destroyed") and not t.get("hidden")]
    if living:
        near = min(living, key=lambda t: math.hypot(t["x"] - p.get("x", 0), t["z"] - p.get("z", 0)))
        cult = near.get("culture") if near.get("culture") in CULT else DEFAULT_CULTURE
        s += "; nearest town: %s (%s)" % (near["name"], CULT[cult]["folk"])
    return s + "."


def _llm_tasks(ix, lore, max_requests):
    """What to ask for, most important first: every people, then the pairs with the most shared history, then the great
    towns, then the most famous sites."""
    tasks = []
    civs = sorted(ix.civs, key=lambda c: (bool(c.get("hidden")), bool(c.get("fallen")), -len(c.get("towns") or [])))
    for c in civs:
        tasks.append({"kind": "civ", "ids": [c["id"]], "label": c["name"], "public": not c.get("hidden"), "max_tokens": 900,
                      "user": "%s\n\n%s\n\nCall record_civilization_lore once for %s." % (
                          _world_facts(ix, not c.get("hidden"), c["id"]), _civ_facts(ix, lore, c), c["id"])})
    rels = sorted(lore["relations"], key=lambda k: (-lore["relations"][k].get("events", 0), k))
    for i in range(0, min(len(rels), 9), 3):
        keys = rels[i:i + 3]
        tasks.append({"kind": "rel", "ids": keys, "label": "how the peoples met", "public": True, "max_tokens": 900,
                      "user": "%s\n\n%s\n\nCall record_relation_lore once, with one entry for each pair above." % (
                          _world_facts(ix), "\n\n".join(_rel_facts(ix, lore, k) for k in keys))})
    towns = [t for t in ix.towns if not t.get("hidden") and t["id"] in lore["towns"]]
    towns.sort(key=lambda t: (not t.get("capital"), -len(t.get("great_works") or []), -float(t.get("fame") or 0), -float(t.get("pop") or 0)))
    towns = towns[:15]
    for i in range(0, len(towns), 5):
        grp = towns[i:i + 5]
        tasks.append({"kind": "town", "ids": [t["id"] for t in grp], "label": "the legends of %s" % ", ".join(t["name"] for t in grp[:2]),
                      "public": True, "max_tokens": 1000,
                      "user": "%s\n\n%s\n\nCall record_town_legend once, with one entry for each town above." % (
                          _world_facts(ix), "\n\n".join(_town_facts(ix, lore, t) for t in grp))})
    sites = sorted((p for p in ix.pois if p.get("id") in lore["sites"]), key=lambda p: (-float(p.get("fame") or 0), str(p.get("id"))))[:8]
    for i in range(0, len(sites), 4):
        grp = sites[i:i + 4]
        tasks.append({"kind": "site", "ids": [p["id"] for p in grp], "label": "the sites of the lost age", "public": True, "max_tokens": 900,
                      "user": "%s\n\n%s\n\nCall record_site_legend once, with one entry for each site above." % (
                          _world_facts(ix), "\n".join(_site_facts(ix, lore, p) for p in grp))})
    return tasks[:max(0, int(max_requests))]


def _json_values(text):
    """Every JSON object (or array of them) written in a reply, in order."""
    out = []
    if not text:
        return out
    s = re.sub(r"```(?:json)?", " ", text)
    dec = json.JSONDecoder()
    i = 0
    while i < len(s):
        j = min([k for k in (s.find("{", i), s.find("[", i)) if k >= 0], default=-1)
        if j < 0:
            break
        try:
            v, end = dec.raw_decode(s, j)
        except ValueError:
            i = j + 1
            continue
        out.extend(v if isinstance(v, list) else [v])
        i = end
    return [v for v in out if isinstance(v, dict)]


def _calls_of(res, task):
    """(tool kind, arguments) pairs from a reply: its tool calls, else JSON written in its text."""
    calls = []
    for c in (res or {}).get("tool_calls") or []:
        k = TOOL_KIND.get(c.get("name"))
        if k and isinstance(c.get("args"), dict):
            calls.append((k, c["args"]))
    if calls:
        return calls
    objs = _json_values((res or {}).get("text") or "")
    if not objs and (res or {}).get("text"):
        from ..ai.llm import extract_json                  # (the client's own last resort)
        j = extract_json(res["text"])
        objs = [j] if isinstance(j, dict) else []
    for o in objs:
        if isinstance(o.get("tool_calls"), list) or isinstance(o.get("calls"), list):
            for c in o.get("tool_calls") or o.get("calls"):
                if isinstance(c, dict):
                    objs.append(c)
            continue
        fn = o.get("function") if isinstance(o.get("function"), dict) else {}
        name = o.get("name") or fn.get("name")
        args = fn.get("arguments", o.get("arguments", o.get("args", o.get("parameters"))))
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except ValueError:
                args = None
        if name in TOOL_KIND and isinstance(args, dict):
            calls.append((TOOL_KIND[name], args))
            continue
        for k, idk in ID_KEY.items():
            if idk in o or (LIST_KEY.get(k) and isinstance(o.get(LIST_KEY[k]), list)):
                calls.append((k, o))
                break
        else:
            if len(task["ids"]) == 1 and task["kind"] == "civ" and "origin_myth" in o:
                calls.append(("civ", dict(o, civ_id=task["ids"][0])))
    return calls


def _merge(lore, ix, task, kind, a, hidden_words):
    """Merge one tool call's arguments into the lore; the number of fields it changed (0 if it was not for this task's
    subjects or nothing in it passed)."""
    if kind != task["kind"]:
        return 0

    def ok(v, cap, public=True, min_len=8):
        s = clean_text(v, cap, min_len)
        if s and public and any(w in s.lower() for w in hidden_words):
            return None                       # (a hidden people's name in a text anyone may read)
        return s
    changed = set()
    if kind == "civ":
        cid = str(a.get("civ_id") or "").strip()
        if cid not in task["ids"] or cid not in lore["civs"]:
            return 0
        e = lore["civs"][cid]
        pub = not e.get("hidden")
        for src, dst, cap in (("origin_myth", "origin", 800), ("founding_epic", "epic", 800), ("values", "values", 500),
                              ("customs", "customs", 500), ("architecture", "architecture", 300), ("dress", "dress", 300)):
            s = ok(a.get(src), cap, pub)
            if s:
                e[dst] = s
                changed.add(dst)
        tb = [ok(x, 120, pub, 4) for x in (a.get("taboos") or [])[:5]] if isinstance(a.get("taboos"), list) else []
        tb = [x.rstrip(".") for x in tb if x]
        if len(tb) >= 1:
            e["taboos"] = tb[:4]
            changed.add("taboos")
        gods = []
        for g in (a.get("gods") or [])[:5] if isinstance(a.get("gods"), list) else []:
            if isinstance(g, dict):
                n, d = ok(g.get("name"), 60, pub, 2), ok(g.get("domain"), 120, pub, 2)
                if n and d:
                    gods.append({"name": n, "role": d.rstrip(".")})
        if gods:
            chief = e["gods"][0] if e.get("gods") else None
            if chief and not any(chief["name"].lower().replace("the ", "") in g["name"].lower() for g in gods):
                gods.insert(0, chief)              # (the chief god keeps the name the rest of the game uses)
            e["gods"] = gods[:5]
            changed.add("gods")
        f = a.get("festival")
        if isinstance(f, dict):
            n, d = ok(f.get("name"), 70, pub, 3), ok(f.get("description"), 320, pub)
            if n and d:
                e["festivals"] = [{"name": n, "text": d}] + [x for x in e.get("festivals") or [] if x.get("name") != n][:1]
                changed.add("festivals")
        tales = a.get("hero_tales") if isinstance(a.get("hero_tales"), list) else []
        by_name = {h["name"].lower(): h for h in e.get("heroes") or []}
        for t in tales[:8]:
            if not isinstance(t, dict):
                continue
            h = by_name.get(str(t.get("name") or "").strip().lower())
            s = ok(t.get("tale"), 360, pub)
            if h is not None and s:
                h["text"] = s
                h["llm"] = True
                changed.add("heroes")
        sy = [ok(x, 160, pub, 4) for x in (a.get("sayings") or [])[:5]] if isinstance(a.get("sayings"), list) else []
        sy = [x for x in sy if x]
        if sy:
            e["sayings"] = [{"text": x} for x in sy[:4]]
            changed.add("sayings")
        if changed:
            e["summary"] = civ_summary(e)
    elif kind == "rel":
        key = pair_key(str(a.get("civ_a") or ""), str(a.get("civ_b") or ""))
        if key not in task["ids"] or key not in lore["relations"]:
            return 0
        e = lore["relations"][key]
        s = ok(a.get("story"), 900)
        if s:
            e["story"] = s
            changed.add("story")
        ti = ok(a.get("title"), 70, True, 3)
        if ti:
            e["title"] = ti.rstrip(".")
            changed.add("title")
    elif kind == "town":
        tid = str(a.get("town_id") or "").strip()
        if tid not in task["ids"] or tid not in lore["towns"]:
            return 0
        e = lore["towns"][tid]
        pub = tid not in ix.hidden_towns
        for src, dst, cap in (("founding_legend", "founding", 600), ("local_legend", "legend", 600)):
            s = ok(a.get(src), cap, pub)
            if s:
                e[dst] = s
                changed.add(dst)
        lm = ok(a.get("landmark"), 70, pub, 3)
        if lm:
            e["landmark"] = lm.rstrip(".")
            changed.add("landmark")
    elif kind == "site":
        sid = str(a.get("site_id") or "").strip()
        if sid not in task["ids"] or sid not in lore["sites"]:
            return 0
        s = ok(a.get("legend"), 800)
        if s:
            lore["sites"][sid]["legend"] = s
            changed.add("legend")
            e = lore["sites"][sid]
    if not changed:
        return 0
    e["llm"] = sorted(set(e.get("llm") or []) | changed)
    return len(changed)


def _model_name(llm, cfg):
    """The model that answered: the one chosen in Settings, else the endpoint's first (asked only once it has answered)."""
    m = cfg.get("model") or ((getattr(llm, "probe_cache", None) or {}).get("models") or [None])[0]
    if m:
        return m
    try:
        d = llm._http("GET", llm.base() + "/models", timeout=3)
        return next((x.get("id") for x in d.get("data", []) if isinstance(x, dict) and x.get("id")), None)
    except Exception:
        return None


def llm_lore(llm, seed, hist, base, progress=None, budget_s=120.0, max_requests=24, wm=None, workers=None):
    """The language model writes new lore over the built-in lore `base` (returned changed copy; `base` is untouched).
    Runs on the calling thread (world creation's job thread) and a few helper threads of its own; at most max_requests
    requests and budget_s seconds; stops at the first request the endpoint does not answer (LLMClient.chat_sync gives None
    when it is unreachable).  lore["llm"] reports what happened."""
    lore = json.loads(json.dumps(base))
    t0 = time.time()
    info = {"requests": 0, "answered": 0, "fields": 0, "secs": 0.0, "stopped": "done", "model": None}
    lore["llm"] = info

    def tell(label, f):
        if progress:
            try:
                progress(label, f)
            except Exception:
                pass
    if llm is None or not valid(lore):
        info["stopped"] = "no language model"
        return lore
    cfg = getattr(llm, "cfg", None) or {}
    if not cfg.get("enabled", True):
        info["stopped"] = "the language model is switched off in Settings"
        return lore
    ix = _Index(hist, wm)
    hidden_words = _hidden_words(ix)
    tasks = _llm_tasks(ix, lore, max_requests)
    n = len(tasks)
    if not n:
        return lore
    try:
        per = max(30.0, float(cfg.get("timeout", 25) or 25) * 2.5)
    except (TypeError, ValueError):
        per = 60.0
    nw = workers or max(1, min(3, int(cfg.get("concurrency", 2) or 2)))
    deadline = t0 + float(budget_s)
    done = [0]
    lock = threading.Lock()

    def ask(task):
        left = deadline - time.time()
        if left < 2:
            return "late"
        msgs = [{"role": "system", "content": LLM_SYSTEM}, {"role": "user", "content": task["user"]}]
        tools = [LLM_TOOLS[task["kind"]]]
        try:
            return llm.chat_sync(msgs, max_tokens=task["max_tokens"], tools=tools, timeout=min(per, max(3.0, left)))
        except TypeError:
            return llm.chat_sync(msgs, max_tokens=task["max_tokens"], tools=tools)     # (a client without per-call timeouts)
    tell("The storyteller takes up the pen (%d tales to write)" % n, 0.0)
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=nw, thread_name_prefix="lore-llm")
    pending = {}
    queue_ = list(tasks)
    empty_run = 0
    try:
        while (queue_ or pending) and info["stopped"] == "done":
            while queue_ and len(pending) < nw and deadline - time.time() > 2:
                t = queue_.pop(0)
                pending[pool.submit(ask, t)] = t
                info["requests"] += 1
            if not pending:
                info["stopped"] = "budget" if queue_ else "done"
                break
            left = deadline - time.time()
            if left <= 0:
                info["stopped"] = "budget"
                break
            fin, _ = concurrent.futures.wait(list(pending), timeout=left, return_when=concurrent.futures.FIRST_COMPLETED)
            if not fin:
                info["stopped"] = "budget"
                break
            for f in fin:
                task = pending.pop(f)
                try:
                    res = f.result()
                except Exception as ex:
                    res = None
                    info["error"] = str(ex)[:160]
                if res == "late":
                    info["stopped"] = "budget"
                    continue
                if res is None:
                    info["stopped"] = "unreachable"
                    continue
                info["answered"] += 1
                got = 0
                for kind, args in _calls_of(res, task):
                    for entry in _entries(kind, args):
                        with lock:
                            got += _merge(lore, ix, task, kind, entry, hidden_words)
                info["fields"] += got
                empty_run = 0 if got else empty_run + 1
                if empty_run >= 3:
                    info["stopped"] = "no tool use"
                done[0] += 1
                tell("The storyteller writes %s (%d of %d)" % (task["label"], done[0], n),
                     max(done[0] / float(n), min(1.0, (time.time() - t0) / float(budget_s))))
        if info["stopped"] == "done" and queue_:
            info["stopped"] = "budget"
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    info["secs"] = round(time.time() - t0, 1)
    info["model"] = _model_name(llm, cfg) if info["answered"] else None
    if info["fields"]:
        lore["source"] = "procedural+llm"
    tell("The storyteller lays down the pen", 1.0)
    return lore
