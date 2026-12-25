"""What the furnishings do when somebody uses them (world/kit.py: every piece names its "use"; docs/kit.md).

A cup of coffee on a table is picked up, or drunk where it stands; a lamp is lit, a fire put out, a kettle boiled, a piano played, a
telescope turned on the sky.  The pieces have no memory of their own: what little one needs (the kettle that has just boiled, the
fruit left in the bowl) is kept in the cell's tile {"type": "kit", ...}, written only when somebody has used it.

  use(conn, x, y, z, bid, meta, msg)   the player pressed E on a piece (msg["sneak"]: crouching - have it here, instead of taking it)
  set_down(conn, inst, x, y, z, face)  the player sets down what is in their hand: food and drink on a table, a book, a candle
  serve(...)                           a dish or a cup laid by one of the people (ai/actions.py: they set the table and clear it)
  restock(...)                         what was eaten off somebody's table is laid again, once nobody is looking

Taking what belongs to somebody is taking it: in a shop that serves, the price is left on the table (or, without the coins, it is a
theft like any other); in a home it is a theft if anyone sees it.
"""
import math
import random
from types import SimpleNamespace

from ..core.rng import hash64
from ..items import items as I
from ..world import blocks as B, kit as K

KID = B.KIT_ID
DAY = 1200.0                      # seconds of a day
STATIONS = {"tinker": "carpentry_bench", "cook": "cooking_range", "chop": "cooking_range", "mend": "sewing_table", "spin": "loom"}
DRINK_AT = {k: i for i, (k, _s) in enumerate(K.DRINKS)}
FOOD_AT = {k: i for i, (k, _s) in enumerate(K.FOODS)}
SMALL = {"candle": "candles", "book": "books", "book_blank": "writing_set", "newspaper": "newspaper", "wine": "bottles", "spirits": "bottles"}     # other things one sets down

LOOK = {
    "place_setting": ("Laid for somebody. The knife is on the wrong side.",),
    "trophy": ("Glass eyes. They have been set a little too far forward.", "It looks surprised, as they all do."),
    "wall_hanging": ("Thread by thread, somebody's whole winter.", "The story in it goes from right to left."),
    "bust": ("The nose has been broken off and put back.", "Nobody remembers whose face it was. Everybody dusts it."),
    "vat": ("Something turns over in it, slowly, like a sleeper.", "The level drops as you watch, and comes back."),
    "specimen_tube": ("It is suspended by the wires. The wires are doing the breathing.", "A hand, still wired. When you lean closer the fingers spread."),
    "breathing_vent": ("Warm air, in and out. It keeps your time for a while, then its own.",),
    "husk_pod": ("An empty shell, unzipped along the spine from the inside.", "The face plate is fogged. From within."),
    "limb_rail": ("Arms, sorted by length. One of them points at you, and goes on doing so.", "Each is tagged with a serial number and a reason."),
    "cranium_lamp": ("The bulb sits where the thinking was.", "It dims when you say its number."),
    "instrument_tray": ("Laid out by size. The last place is empty.",),
    "light_box": ("A negative of somebody's inside. There is more metal than there should be.",),
    "watcher": ("It finds your face, loses it, finds it again.", "It has been polished where people touch it for luck."),
    "shell_frame": ("Its chest is open and the light in it is going faster than it was.", "The tag on the wrist says FINISHED. Somebody has crossed that out.", "The head comes round. The rest of it is not connected."),
    "opened_shell": ("The face lies beside it, turned to the wall. It asked for that.", "Everything still works. That is what they are measuring.", "The hand over the edge closes on your sleeve, and is sorry, and lets go."),
    "face_wall": ("They are filed by how trusting they look.", "You move to the left. So do they.", "One peg is empty, and has your height pencilled beside it."),
    "mouth_wall": ("\"I AM VERY HAPPY TO BE HERE,\" they say, not quite together.", "\"PLEASE. THANK YOU. PLEASE. THANK YOU.\" One of them is only saying the first.", "A row of jaws, practising your language. The last one has stopped, and is listening."),
    "hide_rack": ("Sheet 40, face and arms in one. The knees are done separately.", "It has pores. Somebody was proud of those.", "It is still a little warm along the top edge."),
    "pump_heart": ("It keeps the whole building going. You can feel it through your shoes.", "On the dial: BEATS SINCE LAST STOPPED. It runs to eleven figures."),
    "floor_drain": ("It goes down a long way, and something at the bottom is moving it along.", "A small brass screw, a tooth of some kind of plastic, a button."),
    "eye_tray": ("Sorted by colour. They settle on you one after another.", "You pick one up. It looks past you, at the door."),
    # what grows in the blight
    "wire_reed": ("They lean toward you, all of them, about a finger's breadth.", "There is a hum in it. When you let go it takes a moment to stop.", "Somebody's telephone line, once. It has put down roots."),
    "rib_fern": ("The fronds are bone. New bone: it is still soft at the tips.", "Seven pairs to a frond. You count them again, on yourself."),
    "lamp_bulb": ("Warm as a hand. There is something asleep in the light, curled up small.", "It gets brighter when you hold your breath."),
    "lung_sac": ("In. Out. You find you are keeping time with it.", "It coughs. Then it seems to be waiting for you to say something."),
    "watchweed": ("Every one of them has found your face.", "You step to the left. They step to the left.", "One of them blinks first. It isn't you."),
    "tooth_lily": ("Milk teeth, most of them.", "It smells of the kitchen you grew up in.", "It opens a little wider, politely."),
    "vein_mat": ("Sixty to the minute, warm through your soles.", "It goes a long way down, and it has somewhere to be."),
    "hanging_gut": ("Something is on its way up it.", "A drip, and a wait, and a drip."),
    "spore_stack": ("A chimney. Nobody built it, and nobody is at home, and it is lit.", "The soot comes off on your hand. It has fingerprints in it already."),
    # squares, mills, gardens and burial grounds
    "mill_sails": ("Round, and round. The shadow goes over you like a hand.", "They were stopped once, for a funeral. It took four men."),
    "sheave_wheel": ("It is winding something up. It has been for some time.", "It turns a little when nobody is at the engine."),
    "beacon_lens": ("The light goes out over the water and comes back with nothing.", "In the glass you are upside down, and very small, and eleven times over."),
    "stocks": ("The middle hole is worn smooth.", "The board says for how long. It does not say for what.", "Somebody has scratched a face on the inside, where only one person could see it."),
    "rune_stone": ("The marks are warm. The stone is not.", "You can read one word of it. You had rather not have.", "It is deeper in the ground than it is high."),
    "scarecrow": ("Its head has come round. There is no wind.", "The coat has a name sewn in at the collar.", "The birds are not afraid of it. They are waiting with it."),
    "topiary": ("Clipped this morning. The clippings are still warm.", "From the side it is only a bush."),
    "rail_track": ("They hum, a long way off, before anything comes.",),
    "sea_anemone": ("It takes hold of your finger, thinks about it, and lets go.",),
}
GAUGES = ("PRESSURE 11.2  FEED 0.4  LOAD 86%", "SHAFT 3 SEIZED - 214 DAYS", "INTAKE: 41 UNITS  RECLAIMED: 38  REMAINDER: 3", "TEMP NORMAL. TEMP NORMAL. TEMP", "CYCLE 88 206  NEXT SERVICE: OVERDUE",
          "YIELD THIS SHIFT: 0.71 PER UNIT")
PROGRAMMES = ("a woman reading out the weather for towns that are not there any more", "a comedy. The laughter comes a moment too early", "static, and a voice in it counting parts",
              "an advertisement: TRADE IN. TRADE UP. THEY WON'T FEEL A THING", "a match, played years ago. The crowd is still cheering", "a film of the sea, for the androids at the depot")
GLOBE = ("%d settlements are pricked into it with a pin, and one that has been scratched out.",)
SMELL = ("They smell of rain and somebody else's garden.", "Sweet, and a little like iron.", "The petals come away on your fingers.")
FISH = ("They come to the glass, and then, as if it had been agreed, turn away together.", "One of them has a serial number.", "The pump ticks. They have learned to breathe with it.")
BIRD = ("It says a name. Not yours.", "It puts its head on one side and does the sound of a door closing.", "It sings three notes, waits for the fourth, and looks at you.")


LINES = ("belt", "hook_line", "shredder", "dissector", "nerve_loom", "turntable")


def draw(w, x, y, z, shut, cause):
    """The curtain that hangs at a cell, with all that hangs together with it, drawn or opened.  How many cells of it changed."""
    was, to = KID["curtain" if shut else "curtain_shut"], KID["curtain_shut" if shut else "curtain"]
    if w.get(x, y, z) != was:
        return 0
    m = w.get_meta(x, y, z)
    dx, dz = (1, 0) if m & 1 == 0 else (0, 1)
    todo, seen = [(x, y, z)], set()
    while todo and len(seen) < 40:
        q = todo.pop()
        if q in seen or w.get(*q) != was or w.get_meta(*q) & 3 != m & 3:
            continue
        seen.add(q)
        w.set(q[0], q[1], q[2], to, w.get_meta(*q), cause)
        todo += [(q[0] + dx, q[1], q[2] + dz), (q[0] - dx, q[1], q[2] - dz), (q[0], q[1] + 1, q[2]), (q[0], q[1] - 1, q[2])]
    return len(seen)


class KitUse:
    def __init__(self, interact):
        self.i, self.s = interact, interact.s
        self.rng = random.Random(hash64(self.s.seed, "kituse"))

    # ================================================================== the way in
    def use(self, conn, x, y, z, bid, meta, msg=None):
        """The player uses a piece.  True: it did something (or said why not)."""
        kind = B.BLOCKS[bid].get("kit")
        d = K.BY_KIND.get(kind)
        if d is None:
            return False
        verb = d["use"]
        fn = getattr(self, "v_" + verb, None) if verb else None
        if fn is None:
            return False
        if verb not in ("look", "switch", "notices", "signpost", "time", "gauges", "grave", "watch_bird", "watch_fish", "smell") and not self.i._beside(x, y, z):
            self.i._notify(conn, "info", "Step up to the %s to use it." % d["label"].lower())
            return True
        st, cl = K.style_of(meta >> 2) if d["vt"] == "style" else (None, 1)
        c = SimpleNamespace(conn=conn, p=self.s.player, w=self.s.world, x=x, y=y, z=z, at=(x + 0.5, y + 0.5, z + 0.5), bid=bid, meta=meta, f=meta & 3, v=meta >> 2,
                            kind=kind, d=d, style=st, cls=cl, here=bool((msg or {}).get("sneak")), verb=verb)
        fn(c)
        return True

    # ------------------------------------------------------------------ small helpers
    def say(self, c, text, kind="info"):
        self.i._notify(c.conn, kind, text)

    def read(self, c, title, text):
        self.i._send(c.conn, {"t": "read", "title": title, "text": text})

    def pick(self, c, lines, salt=""):
        """One of several lines: the same piece says the same thing all day, and something else tomorrow."""
        return lines[hash64(self.s.seed, c.x, c.y, c.z, int(self.s.clock.t // DAY), salt) % len(lines)]

    def tile(self, c):
        t = c.w.get_tile(c.x, c.y, c.z)
        return dict(t) if t and t.get("type") == "kit" else {"type": "kit"}

    def keep(self, c, **kw):
        t = self.tile(c)
        t.update(kw)
        c.w.set_tile(c.x, c.y, c.z, t)

    def noise(self, c, level, kind):
        self.s.npcs.hear_noise(c.at, level, kind, c.p.id)

    def owner(self, c):
        """(whose it is, None if the player may help themselves; the building)."""
        e, _ = self.i._anchor_at(c.x, c.y, c.z)
        e = e or self.s.townreg.building_at(c.x, c.z)
        o = self.i._building_owner(e)
        return (None if o is None or self.i._allowed(o) else o), e

    def give(self, c, item, n=1, price=None, words=None):
        """Something off a table into the hand (or the pack), paid for or not.  False: there is no room for it."""
        it = I.make(item, n) if isinstance(item, str) else item
        left = c.p.inv.add(it)
        if left:
            self.say(c, "Your pack is full.")
            return False
        self.settle(c, it, price)
        self.i.s.push_inventory(c.conn)
        if words:
            self.say(c, words, "item")
        return True

    def settle(self, c, item, price=None):
        """What is taken from somebody is paid for where they sell it, else it is stolen."""
        o, e = self.owner(c)
        if o is None:
            return
        if price is None:
            price = max(0.5, round(float((I.get(item["k"]) or {}).get("value", 2) or 2) * 0.5, 2))
        if e is not None and e.get("store") and c.p.wallet >= price:
            c.p.wallet = round(c.p.wallet - price, 2)
            self.say(c, "You leave %.2f for it." % price, "money")
            st = self.s.economy.store(e["key"]) if getattr(self.s, "economy", None) is not None else None
            if isinstance(st, dict) and "cash" in st:
                st["cash"] = round(st["cash"] + price, 2)
            return
        self.s.npcs.witness((c.x + 0.5, c.y, c.z + 0.5), "theft", c.p.id, o)

    def calm(self, c, much=0.25, secs=240.0):
        c.p.body.effects.append(["calm", much, secs])

    def swap(self, c, kind, v=None):
        """The piece becomes another (a lamp lit, a cup emptied)."""
        c.w.set(c.x, c.y, c.z, KID[kind], K.meta(c.f, c.v if v is None else v), ("player", c.p.id))

    def gone(self, c, again=None):
        """Taken away; again: laid out anew after so many days, when nobody is near (restock)."""
        c.w.set(c.x, c.y, c.z, 0, 0, ("player", c.p.id))
        if again:
            o, e = self.owner(c)
            if e is not None and (o is not None or e.get("store")):
                self.i.growth["%d,%d,%d" % (c.x, c.y, c.z)] = {"kind": "kit", "t": self.s.clock.t, "after": again * DAY, "k": c.kind, "m": c.meta}

    def restock(self, key, g):
        """(interact._grow_step) Time has passed over an emptied place at somebody's table.  True: done with."""
        if self.s.clock.t - g["t"] < g["after"]:
            return False
        x, y, z = (int(v) for v in key.split(","))
        w = self.s.world
        cur = w.get(x, y, z)
        if cur is None or math.dist(self.s.player.pos, (x, y, z)) < 14.0:
            return False                               # (not while they are looking)
        empty = {KID["cup_empty"], KID["dish_empty"], 0}
        if cur in empty and w.get(x, y - 1, z):
            w.set(x, y, z, KID[g["k"]], g["m"], ("world", None))
        return True

    def set_down(self, conn, inst, x, y, z, face):
        """Set what is in the hand on top of a block.  True: it stands there now."""
        k = inst["k"]
        if k in DRINK_AT:
            kind, v = "drink", DRINK_AT[k]
        elif k in FOOD_AT:
            kind, v = "dish", FOOD_AT[k]
        elif k in SMALL and SMALL[k] in KID:
            kind, v = SMALL[k], 0
        else:
            return False
        w, p = self.s.world, self.s.player
        under = w.get(x, y, z)
        if face != 1 or not under or w.get(x, y + 1, z) != 0:
            return False
        kd = B.BLOCKS[under].get("kit")
        if not (B.SHAPE[under] == "cube" and B.SOLID[under] or kd and K.BY_KIND[kd]["top"]):
            return False
        dx, dz = x + 0.5 - p.pos[0], z + 0.5 - p.pos[2]
        f = (1 if dx < 0 else 3) if abs(dx) > abs(dz) else (2 if dz < 0 else 0)
        if not w.set(x, y + 1, z, KID[kind], K.meta(f, v), ("player", p.id)) and w.get(x, y + 1, z) != KID[kind]:
            return False
        if inst.get("text") or inst.get("name"):
            w.set_tile(x, y + 1, z, {"type": "kit", "item": {q: inst[q] for q in ("k", "text", "name", "author") if inst.get(q)}})
        self.i._take_one(inst)
        self.s.push_inventory(conn)
        self.i._notify(conn, "item", "You set it down.")
        return True

    # ================================================================== food and drink
    def _have(self, c, item, empty):
        d = I.get(item) or {}
        t = c.w.get_tile(c.x, c.y, c.z) or {}
        if c.here:
            c.p.body.consume(d.get("food"), d.get("potion"))
            self.settle(c, I.make(item, 1))
            st = self._table_style(c)
            c.w.set(c.x, c.y, c.z, KID[empty], K.meta(c.f, st), ("player", c.p.id))
            self.gone_later(c)
            self.s.push_inventory(c.conn)
            self.say(c, "You %s the %s." % ("drink" if "drink" in d.get("tags", ()) else "eat", d.get("name", item)), "eat")
            return
        it = I.make(item, 1)
        it.update({k: v for k, v in (t.get("item") or {}).items() if k != "k"})
        if self.give(c, it, words="You pick up the %s." % d.get("name", item)):
            self.gone(c, again=0.6)

    def _table_style(self, c):
        """The crockery of the house: whatever the piece it stands on is made in."""
        b = c.w.get(c.x, c.y - 1, c.z)
        kd = B.BLOCKS[b].get("kit") if b else None
        return c.w.get_meta(c.x, c.y - 1, c.z) >> 2 if kd and K.BY_KIND[kd]["vt"] == "style" else 0

    def gone_later(self, c):
        o, e = self.owner(c)
        if e is not None:
            self.i.growth["%d,%d,%d" % (c.x, c.y, c.z)] = {"kind": "kit", "t": self.s.clock.t, "after": 0.5 * DAY, "k": c.kind, "m": c.meta}

    def v_drink(self, c):
        self._have(c, K.DRINKS[min(c.v, len(K.DRINKS) - 1)][0], "cup_empty")

    def v_eat(self, c):
        self._have(c, K.FOODS[min(c.v, len(K.FOODS) - 1)][0], "dish_empty")

    def v_clear(self, c):
        c.w.set(c.x, c.y, c.z, 0, 0, ("player", c.p.id))
        o, e = self.owner(c)
        self.say(c, "You clear it away.", "item")
        if o is not None:                                # (a hand with the dishes is noticed)
            for n in self.s.npcs.active.values():
                if n.alive and n.id == o and math.dist(n.pos, c.at) < 9.0:
                    n.mind.adjust(c.p.id, like=0.01)

    def _pour(self, c, item, words, rest=60.0):
        t = self.tile(c)
        if self.s.clock.t - t.get("t", -1e9) < rest:
            return self.say(c, "Not ready yet.")
        if self.give(c, item, words=words):
            self.keep(c, t=round(self.s.clock.t, 1))

    def v_brew(self, c):
        self.noise(c, 0.25, "kettle")
        self._pour(c, "tea", "The kettle boils. You make yourself a cup of tea.")

    def v_brew_coffee(self, c):
        self.noise(c, 0.3, "kettle")
        self._pour(c, ("coffee", "espresso", "latte")[hash64(c.x, c.z, int(self.s.clock.t // 90)) % 3], "It coughs, and fills a cup.")

    def v_tea(self, c):
        self._pour(c, "tea", "There is still some in the pot. You pour yourself a cup.", 180.0)

    def v_pour(self, c):
        t = self.tile(c)
        if t.get("n", 3) <= 0 and self.s.clock.t - t.get("t", 0) < DAY:
            return self.say(c, "Empties.")
        n = 3 if self.s.clock.t - t.get("t", 0) >= DAY else t.get("n", 3)
        if self.give(c, "wine" if c.cls >= 2 else "spirits" if hash64(c.x, c.z) % 2 else "ale", words="You take one of the bottles."):
            self.keep(c, n=n - 1, t=round(self.s.clock.t, 1))

    def v_take_fruit(self, c):
        t = self.tile(c)
        n = 5 if self.s.clock.t - t.get("t", -1e9) >= DAY else t.get("n", 5)
        if n <= 0:
            return self.say(c, "Only a stalk and two flies.")
        k = ("apple", "pear", "grapes")[(n + c.x) % 3]
        if c.here:
            c.p.body.consume((I.get(k) or {}).get("food"))
            self.settle(c, I.make(k, 1))
            self.say(c, "You eat the %s." % I.get(k)["name"].lower(), "eat")
        elif not self.give(c, k, words="You take a piece of fruit."):
            return
        self.keep(c, n=n - 1, t=t.get("t") if self.s.clock.t - t.get("t", -1e9) < DAY else round(self.s.clock.t, 1))

    def v_drink_water(self, c):
        b = c.p.body
        b.thirst = max(0.0, b.thirst - 0.35)
        self.noise(c, 0.2, "water")
        self.say(c, "You drink. It tastes of the pipe." if c.kind in ("hydrant", "water_butt") else "You drink with your hands, as the horses watch." if c.kind == "trough" else "You drink the cool water.", "eat")

    # ================================================================== washing, rest, health
    def v_wash_hands(self, c):
        b = c.p.body
        b.hygiene = min(1.0, b.hygiene + 0.25)
        b.thirst = max(0.0, b.thirst - 0.12)
        self.noise(c, 0.2, "water")
        self.say(c, "You wash your hands and face. The water goes grey." if b.hygiene < 0.6 else "You wash your hands and face.", "body")

    def v_bathe(self, c):
        b = c.p.body
        b.hygiene, b.wet = 1.0, 1.0
        self.noise(c, 0.3, "water")
        self.calm(c, 0.3)
        self.say(c, "Hot water. For a while there is nothing else." if c.cls >= 2 else "You wash yourself clean.", "body")

    def v_dry(self, c):
        c.p.body.wet = 0.0
        self.say(c, "You dry yourself off.", "body")

    def v_relieve(self, c):
        c.p.body.bladder = 0.0
        self.say(c, "Relief.", "body")

    def v_warm(self, c):
        b = c.p.body
        b.wet = max(0.0, b.wet - 0.5)
        b.temp = max(getattr(b, "temp", 37.0), 36.8)
        self.say(c, "You hold your hands out to it.", "body")

    def v_examine(self, c):
        b = c.p.body
        hurt = ["%s: %d%%%s%s%s" % (k.replace("_", " "), 100 * q["hp"] / q["max"], ", bleeding" if q["bleed"] > 0.01 else "", ", broken" if q["frac"] else "", ", dressed" if q.get("dressed") else "")
                for k, q in b.parts.items() if q["hp"] < q["max"] * 0.98 or q["bleed"] > 0.01 or q["frac"]]
        if c.kind == "sick_bed" and hurt and b.energy < 0.99:
            b.heal(0.03)
        self.read(c, "What is wrong with you", "\n".join(hurt) if hurt else "Nothing. The straps are the right length for you all the same.")

    def v_medicine(self, c):
        t = self.tile(c)
        if self.s.clock.t - t.get("t", -1e9) < DAY * 0.5:
            return self.say(c, "Nothing left on the shelf that is still in date.")
        b = c.p.body
        want = "tourniquet" if any(q["bleed"] > 0.05 for q in b.parts.values()) else "splint" if any(q["frac"] for q in b.parts.values()) else ("bandage", "healing_salve", "laudanum")[hash64(c.x, c.z, int(self.s.clock.t // DAY)) % 3]
        if self.give(c, want, words="You take a %s." % I.get(want)["name"].lower()):
            self.keep(c, t=round(self.s.clock.t, 1))

    # ================================================================== seats, work, things that open a window
    def v_sit(self, c):
        self.i.sit(c.conn, c.x, c.y, c.z, c.bid, c.meta)

    def v_open(self, c):
        self.i.open_container(c.conn, c.x, c.y, c.z, c.bid)

    v_rummage = v_open

    def _station(self, c):
        self.i.open_station(c.conn, c.x, c.y, c.z, c.bid)

    v_tinker = v_cook = v_chop = v_mend = v_spin = _station

    def v_write(self, c):
        p = c.p
        slot = next((i for i, q in enumerate(p.inv.slots) if q and q["k"] in ("paper", "parchment", "note", "letter", "book_blank") and not q.get("text")), None)
        if slot is None:
            t = self.tile(c)
            if self.s.clock.t - t.get("t", -1e9) < 300.0:
                return self.say(c, "There is no paper left in the drawer.")
            if not self.give(c, "paper", price=0.1, words="You take a sheet from the drawer."):
                return
            self.keep(c, t=round(self.s.clock.t, 1))
            slot = next((i for i, q in enumerate(p.inv.slots) if q and q["k"] == "paper"), None)
        if slot is not None:
            self.noise(c, 0.3 if c.kind == "typewriter" else 0.1, "type" if c.kind == "typewriter" else "write")
            self.i._send(c.conn, {"t": "write_open", "slot": slot})

    def v_browse(self, c):
        self.i._browse_books(c.conn, c.x, c.y, c.z)

    def v_read(self, c):
        t = c.w.get_tile(c.x, c.y, c.z) or {}
        it = t.get("item")
        if it and not c.here:
            if self.give(c, I.make(it["k"], 1, **{k: v for k, v in it.items() if k != "k"}), words="You pick it up."):
                c.w.set(c.x, c.y, c.z, 0, 0, ("player", c.p.id))
            return
        if it:
            return self.read(c, it.get("name") or "A book", it.get("text") or "")
        self.i._browse_books(c.conn, c.x, c.y, c.z)

    def v_buy(self, c):
        e = self.s.townreg.building_at(c.x, c.z)
        if e and e.get("store"):
            return self.s.economy.on_message(c.conn, {"t": "shop_open", "key": e["key"]})
        self.say(c, "Nothing here is for sale.")

    # ================================================================== lamps, fires, machines
    def v_switch(self, c):
        pair = c.d["pair"]
        if not pair or pair not in KID:
            return self.say(c, "Nothing happens.")
        on = not pair.endswith("_off")
        self.swap(c, pair)
        for step in (1, -1):                             # (a lamp on a post is one lamp from its foot to its light)
            y = c.y + step
            while c.d["conn"] == "y" and c.w.get(c.x, y, c.z) == c.bid:
                c.w.set(c.x, y, c.z, KID[pair], c.w.get_meta(c.x, y, c.z), ("player", c.p.id))
                y += step
        base = pair.replace("_off", "")
        if base in LINES:
            self._line(c, pair, on, base)
        loud = 0.7 if base in LINES or base in ("gear_train", "beam_engine", "vent_fan", "work_arm", "stamping_press", "reclaimer") else 0.4 if base in ("washer", "music_player", "viewer") else 0.12
        self.noise(c, loud, "machine" if loud > 0.5 else "click")
        if base == "viewer" and on:
            self.say(c, "On the glass: %s." % self.pick(c, PROGRAMMES, int(self.s.clock.t // 120)))
        elif base == "music_player" and on:
            self.s.app.broadcast({"t": "fx", "kind": "music", "pos": list(c.at), "inst": "player", "skill": 0.8})
            self._company(c, "joy", 0.03, "music on the player")
        elif base == "washer" and on:
            c.p.body.hygiene = min(1.0, c.p.body.hygiene + 0.1)
            self.say(c, "It fills, shudders, and starts to turn.")
        elif base in ("reclaimer", "stamping_press", "work_arm") and on:
            self.say(c, self.pick(c, ("It wakes with its arms already moving.", "Somewhere under the floor a belt takes up the slack.", "It waits a moment, for something to be put in it."), base))

    def v_made(self, c):
        """Something that was somebody (sim/made.py)."""
        self.s.made.use(self, c)
    v_organ = v_quorum = v_rail = v_gait = v_relief = v_made

    def v_draw(self, c):
        """A curtain: drawn, or opened, the whole width and height of the window."""
        pair = c.d["pair"]
        n = draw(c.w, c.x, c.y, c.z, pair == "curtain_shut", ("player", c.p.id))
        self.noise(c, 0.08, "cloth")
        self.say(c, "You draw the curtain." if pair == "curtain_shut" else "You open the curtain." if n else "It will not move.")

    def _line(self, c, pair, on, base):
        """A belt, a hook line, a row of shredders is one machine: all of it starts, or stops, with the piece that was switched."""
        turn = c.w.get_meta(c.x, c.y, c.z) & 3
        dx, dz = (1, 0) if turn in (0, 2) else (0, 1)
        n = 1
        for q in (1, -1):
            for k in range(1, 64):
                p = (c.x + dx * k * q, c.y, c.z + dz * k * q)
                if c.w.get(*p) != c.bid:
                    break
                c.w.set(*p, KID[pair], c.w.get_meta(*p), ("player", c.p.id))
                n += 1
        if base in ("belt", "hook_line"):
            what = K.CARGO[c.v] if base == "belt" and c.v < len(K.CARGO) else K.LOADS[c.v] if c.v < len(K.LOADS) else "none"
            grim = what in ("torsos", "heads", "limbs", "hands", "shell", "torso_plate", "android_arm", "android_leg", "head_cage")
            if on:
                self.say(c, "It takes up the slack, link by link, and goes on from where it was." if n > 1 else "It runs, and has nothing to run to.")
            elif grim:
                self.say(c, self.pick(c, ("The line stops. In the quiet you can hear how many of them were humming.", "It stops with a jerk, and they all nod.", "It stops. Farther down, one of them sits up to see why.")))
            else:
                self.say(c, "The line runs down and stops.")
        elif base == "shredder":
            self.say(c, "The drums find each other, and bite." if on else "It lets go of what it had. Most of it.")
        elif base == "dissector":
            self.say(c, "The light comes on first, so that you can see." if on else "It folds itself up against the ceiling, an arm at a time, wiping each.")
        elif base == "nerve_loom":
            self.say(c, "A thread goes across, and something in the frame flinches." if on else "The shuttle stops halfway. The head over it goes on counting.")
        elif base == "turntable":
            self.say(c, "The body begins to turn. The head goes on looking at you." if on else "It stops with its back to you, and its face not.")

    def v_tally(self, c):
        """The board says what is really there: who is on the racks, and whose day comes first."""
        life = getattr(self.s, "androids", None)
        works = getattr(life, "works", None)
        e = None
        for q in (self.s.townreg.buildings.get(t["id"], ()) for t in self.s.towns if abs(t["x"] - c.x) < 420 and abs(t["z"] - c.z) < 420):
            e = next((b for b in q if b["x0"] - 1 <= c.x <= b["x1"] + 1 and b["z0"] - 1 <= c.z <= b["z1"] + 1), None)
            if e is not None:
                break
        out = []
        if e is not None and works is not None and e.get("store") in ("android_factory", "android_recycler"):
            try:
                heads = works.racked(e["key"]) if e["store"] == "android_recycler" else []
                limbs = works.yard(e["key"])
            except Exception:
                heads, limbs = [], []
            by = {}
            for r in limbs:
                by[r["slot"]] = by.get(r["slot"], 0) + 1
            out.append("IN: %d.  OUT: %d.  REMAINDER: %d." % (len(heads) + sum(by.values()) // 5 + 3, sum(by.values()) // 5, len(heads) + 3))
            if by:
                out.append("PARTS TO HAND: " + ", ".join("%s %d" % (k.replace("_", " "), v) for k, v in sorted(by.items(), key=lambda kv: -kv[1])[:5]))
            for h in sorted(heads, key=lambda r: r["days"])[:6]:
                out.append("%s, %s, made %s: %s" % (h["name"], h["label"].lower(), h["made"], "TODAY" if h["days"] < 1 else "%d day%s" % (round(h["days"]), "" if round(h["days"]) == 1 else "s")))
            if heads:
                out.append("(they can read it from where they are)")
        if not out:
            day = int(self.s.clock.t // DAY)
            r = random.Random(hash64(self.s.seed, "tally", c.x, c.z, day))
            n = r.randint(38, 240)
            out = ["THIS SHIFT: %d" % n, "LAST SHIFT: %d" % (n + r.randint(-20, 30)), "DAYS SINCE THE LAST ONE: %d" % (day % 9), "Somebody has rubbed out the last figure and put it back lower."]
        self.read(c, "Tally", "\n".join(out))

    def v_valve(self, c):
        """A main valve: every machine in the room starts, or stops."""
        n, want = 0, None
        for dx in range(-9, 10):
            for dy in range(-3, 4):
                for dz in range(-9, 10):
                    q = (c.x + dx, c.y + dy, c.z + dz)
                    b = c.w.get(*q)
                    kd = B.BLOCKS[b].get("kit") if b else None
                    if not kd or kd.replace("_off", "") not in ("gear_train", "beam_engine", "vent_fan", "work_arm", "stamping_press", "reclaimer", "nerve_coil") + LINES:
                        continue
                    pair = K.BY_KIND[kd]["pair"]
                    if want is None:
                        want = kd.endswith("_off")
                    if pair and kd.endswith("_off") == want:
                        c.w.set(*q, KID[pair], c.w.get_meta(*q), ("player", c.p.id))
                        n += 1
        self.noise(c, 0.8 if n else 0.4, "steam")
        self.s.app.broadcast({"t": "fx", "kind": "steam", "pos": list(c.at)})
        self.say(c, "The wheel turns. %s" % ("%d machines %s." % (n, "take up the beat" if want else "run down, one after the other") if n else "Steam, and nothing else."))

    def v_gauges(self, c):
        self.read(c, "Gauges", self.pick(c, GAUGES))

    # ================================================================== looking
    def v_look(self, c):
        lines = LOOK.get(c.kind)
        if c.kind == "picture":
            return self.read(c, "A picture", _picture(K.PICS[min(c.v, len(K.PICS) - 1)], c, self.s))
        t = c.w.get_tile(c.x, c.y, c.z) or {}
        if t.get("text"):
            return self.read(c, c.d["label"], t["text"])
        self.say(c, self.pick(c, lines) if lines else "%s." % K.label_of(c.kind, c.v))

    def v_mirror(self, c):
        p, b = c.p, c.p.body
        worn = [v.get("name") or I.name_of(v) if hasattr(I, "name_of") else v.get("name") or v["k"].split(":")[-1].replace("_", " ") for v in (p.outfit or {}).values() if v]
        out = ["You are wearing: " + ", ".join(w for w in worn if w) + "." if worn else "You have nothing on."]
        if b.hygiene < 0.35:
            out.append("You could write your name in the dirt on your face.")
        if any(q["bleed"] > 0.01 for q in b.parts.values()):
            out.append("There is blood on you, and it is yours.")
        if b.energy < 0.3:
            out.append("The eyes are the last to go, and yours are going.")
        if b.health() < 0.6:
            out.append("You have looked better.")
        if getattr(p, "wanted", 0):
            out.append("It is the face on the poster.")
        out.append(self.pick(c, ("For a moment it is a little behind you.", "You try a smile. It takes it a moment to find one.", "Nobody else is in the glass. You look again to be sure.")))
        self.read(c, "In the mirror", "\n".join(out))

    def v_time(self, c):
        h = self.s.clock.hour
        self.say(c, "It is %d:%02d. %s" % (int(h), int(h % 1 * 60), self.pick(c, ("It is a minute slow.", "It strikes, a little late.", "The second hand trembles before it jumps."))))

    def v_grave(self, c):
        t = c.w.get_tile(c.x, c.y, c.z) or {}
        self.read(c, "A grave", t.get("text") or "Here lies someone forgotten.")

    def v_watch_fish(self, c):
        self.calm(c, 0.3)
        self.say(c, self.pick(c, FISH, int(self.s.clock.t // 60)))

    def v_watch_bird(self, c):
        self.noise(c, 0.2, "bird")
        self.say(c, self.pick(c, BIRD, int(self.s.clock.t // 60)))

    # what a wild thing gives whoever takes the trouble: (item, how many, how likely); what one says; how long until it has any again (s)
    CAPS = ("mushroom_red_item", "mushroom_brown_item", "mushroom_brown_item", "glowcap", "mushroom_brown_item", "mushroom_red_item")
    GEMS = ("gem_sapphire", "gem_amethyst", "gem_emerald", "gem_ruby", "gem_topaz", "gem_quartz")
    WILD = {"agave": ((("agave_heart", 1, 1.0),), "You cut the heart out of it. It has drawn blood by the time you are done.", DAY * 3), "barrel_cactus": ((("cactus_fruit", 1, 1.0), ("cactus_fruit", 1, 0.4)), "You take the fruit, and most of the needles.", DAY * 1.5),
            "broadleaf": ((("flax_fiber", 1, 1.0), ("stick", 1, 0.4)), "You strip a leaf as long as your arm.", DAY * 0.8), "thistle": ((("flax_fiber", 1, 1.0),), "Down, and a good many prickles.", DAY), "toadstools": ((), "You take the one that looks least likely to.", DAY),
            "kelp": ((("kelp_frond", 1, 1.0),), "You cut a length of it.", DAY * 0.5), "giant_clam": ((("clam_meat", 1, 1.0), ("pearl", 1, 0.3)), "You get a blade in and lean on it until it gives.", DAY * 6), "crystal_cluster": ((), "It rings as it breaks.", DAY * 40),
            "starfish": ((), "It holds on for a moment, with all five.", 0.0), "beach_shells": ((("shell_grit", 2, 1.0),), "You fill a pocket.", DAY)}

    def v_forage(self, c):
        """Gather what a wild thing has to give; crouched, only look at it."""
        what, line, again = self.WILD.get(c.kind, ((), "There is nothing on it you would want.", 0.0))
        now = self.s.clock.t
        if c.here:
            return self.say(c, "%s." % K.label_of(c.kind, c.v))
        if c.kind == "starfish":
            self.s.break_block(c.x, c.y, c.z, cause=("player", c.p.id))
            return self.say(c, line)
        if now < float(self.tile(c).get("picked", -1e18)):
            return self.say(c, "It has nothing on it just now." if c.kind != "crystal_cluster" else "What is left of it will not come away.")
        got = [(k, n) for k, n, p in what if self.rng.random() < p]
        if c.kind == "toadstools":
            got = [(self.CAPS[c.v % len(self.CAPS)], 1 + (self.rng.random() < 0.35))]
        elif c.kind == "crystal_cluster":
            held = c.p.held()
            if not held or "pickaxe" not in held["k"]:
                return self.say(c, "It hums under your hand. You would need a pickaxe to have any of it.")
            got = [(self.GEMS[hash64("cryst", c.v) % len(self.GEMS)], 1), ("gem_quartz", 1)]
        if not all(self.give(c, k, n) for k, n in got):
            return
        self.keep(c, picked=round(now + again, 1))
        if c.kind == "agave":
            c.p.body.pain = min(1.0, getattr(c.p.body, "pain", 0.0) + 0.04)
        self.noise(c, 0.25, "work")
        self.say(c, line, "item")

    def v_smell(self, c):
        self.calm(c, 0.12, 120.0)
        self.say(c, self.pick(c, SMELL, int(self.s.clock.t // 60)))

    def v_globe(self, c):
        n = len(self.s.known_towns())
        self.say(c, "You set it turning. " + GLOBE[0] % n)

    def v_stargaze(self, c):
        """By night one sees the lights of places nobody here has been to."""
        h = self.s.clock.hour
        if 6.5 < h < 19.0:
            return self.say(c, "Too much daylight. You can count the tiles on the roofs across the way.")
        env = self.s.weather.env_at(c.p.pos) if getattr(self.s, "weather", None) is not None else {}
        if env.get("raining") or env.get("cloud", 0) > 0.75:
            return self.say(c, "Cloud. It closes over whatever you were about to see.")
        t = self.tile(c)
        if self.s.clock.t - t.get("t", -1e9) > DAY * 0.8:
            far = sorted((q for q in self.s.towns if not self.s.town_known(q) and not q["destroyed"]), key=lambda q: math.hypot(q["x"] - c.x, q["z"] - c.z))
            if far and math.hypot(far[0]["x"] - c.x, far[0]["z"] - c.z) < 1600:
                self.keep(c, t=round(self.s.clock.t, 1))
                q = far[0]
                self.s.discover_town(q, how="seen from afar")
                return self.say(c, "Low in the %s a light that does not twinkle. A town: you mark it on your map." % _way(q["x"] - c.x, q["z"] - c.z), "world")
        self.calm(c, 0.2)
        self.say(c, self.pick(c, ("One of the stars moves, stops, and moves back.", "Between two stars there is a third that is not on any chart.", "It is all a very long time ago."), int(self.s.clock.t // 60)))

    # ================================================================== play, craft, devotion
    def _company(self, c, feel, much, about):
        for n in list(self.s.npcs.active.values()):
            if n.alive and not n.sleeping and math.dist(n.pos, c.at) < 9.0:
                n.mind.feel(feel, much, c.p.id, about, None, self.s.clock.t)
                n.mind.adjust(c.p.id, like=0.003)

    def v_play_music(self, c):
        self.i.use_item(c.conn, {"k": "lute", "n": 1}, {})
        self.s.app.broadcast({"t": "fx", "kind": "music", "pos": list(c.at), "inst": "piano" if c.kind == "piano" else "lute", "skill": round(c.p.skills.get("music", 0.15), 2)})
        s = c.p.skills.get("music", 0.15)
        self.say(c, "You play. %s" % ("It almost sounds like something." if s < 0.3 else "People stop to listen." if s < 0.7 else "The room holds its breath."), "skill")

    def v_play_game(self, c):
        near = min((n for n in self.s.npcs.active.values() if n.alive and not n.sleeping and n.age >= 6 and math.dist(n.pos, c.at) < 3.5), key=lambda n: math.dist(n.pos, c.at), default=None)
        won = self.rng.random() < 0.35 + 0.4 * c.p.skills.get("speech", 0.15)
        if near is None:
            return self.say(c, "You play the left hand against the right. The %s wins." % ("left" if won else "right"))
        near.mind.feel("amusement" if won else "joy", 0.12, c.p.id, "a game with %s" % c.p.name, None, self.s.clock.t)
        near.mind.adjust(c.p.id, like=0.015)
        self.say(c, "%s plays you. You %s." % (near.name, "win, narrowly" if won else "lose"))

    def v_throw_darts(self, c):
        s = c.p.skills.get("archery", c.p.skills.get("ranged", 0.15))
        pts = [int(max(0, min(60, self.rng.gauss(12 + s * 38, 12)))) for _ in range(3)]
        k = "archery" if "archery" in c.p.skills else "ranged"
        c.p.skills[k] = min(1.0, s + 0.002)
        self.noise(c, 0.25, "thud")
        self.say(c, "%d, %d, %d: %d%s" % (pts[0], pts[1], pts[2], sum(pts), ". Somebody whistles." if sum(pts) > 120 else "."), "skill")

    def v_paint(self, c):
        t = self.tile(c)
        n = t.get("n", 0) + 1
        s = c.p.skills["art"] = min(1.0, c.p.skills.get("art", 0.1) + 0.004)
        if n < 4:
            self.keep(c, n=n)
            return self.say(c, ("You lay in the ground.", "You block out the shapes.", "You find the light in it.")[n - 1], "skill")
        if self.give(c, "b:painting", price=0.0, words="It is finished: %s." % ("a likeness, of a sort" if s < 0.3 else "a good one" if s < 0.7 else "the best thing in the room")):
            self.keep(c, n=0)

    def v_toys(self, c):
        self.noise(c, 0.2, "toy")
        self.say(c, self.pick(c, ("A tin soldier with somebody else's arm.", "A doll that opens its eyes when you put it down.", "You wind it up. It walks to the edge of the table and stops.")))

    def v_pray(self, c):
        self.calm(c, 0.3, 300.0)
        self.say(c, self.pick(c, ("You light a stick of incense. The smoke leans toward you.", "You say the words. The silence after them is a little longer than it should be.", "You ask for nothing in particular.")))

    def v_train(self, c):
        p = c.p
        p.skills["melee"] = min(1.0, p.skills.get("melee", 0.15) + 0.002)
        p.body.stamina = max(0.0, p.body.stamina - 0.05)
        self.noise(c, 0.35, "thud")
        self.say(c, "You practise on it (melee %d%%)." % int(p.skills["melee"] * 100), "skill")

    # ================================================================== the street and the town
    def _town(self, c):
        return self.s.townreg.town_at(c.x, c.z)

    def _news(self, c, n=6):
        t = self._town(c)
        out = []
        if t is not None:
            st = self.s.townreg.state.get(t["id"]) or {}
            out += [h["text"] for h in (st.get("history") or [])[-n:]]
            for pr in (st.get("projects") or [])[:3]:
                out.append("Building: %s (%d%%)" % ((pr.get("spec") or {}).get("name") or pr.get("kind"), 100 * pr.get("progress", 0) / max(1, len(self.s.townreg.project_order(pr)[0]) if pr.get("plot") else 1)))
        return t, out

    def v_news(self, c):
        t, out = self._news(c)
        self.read(c, "%s, day %d" % ("The %s Gazette" % t["name"] if t else "A newspaper", self.s.clock.day), "\n\n".join(out) if out else "Yesterday's. Nothing in it has happened yet.")

    def v_notices(self, c):
        t, out = self._news(c, 4)
        if t is not None:
            try:
                miss = self.s.townreg._town_needs(t, self.s.townreg.state[t["id"]])[0][:3]
                out += ["WANTED: somebody to keep a %s." % m.replace("_", " ") for m in miss]
            except Exception:
                pass
        text = "\n\n".join(out) if out else "Rusted pins, and the corners of things that were torn off."
        if t is not None and getattr(self.s, "hire", None) is not None:
            return self.s.hire.show_board(c.conn, t, text)              # (... and what people want done, and pay for: econ/hire.py)
        self.read(c, "Notices", text)

    def v_signpost(self, c):
        ts = sorted(self.s.known_towns(), key=lambda q: math.hypot(q["x"] - c.x, q["z"] - c.z))[:6]
        self.read(c, "Signpost", "\n".join("%s  %d m  %s%s" % (q["name"], math.hypot(q["x"] - c.x, q["z"] - c.z), _way(q["x"] - c.x, q["z"] - c.z), "  (struck out)" if q["destroyed"] else "") for q in ts))

    # ================================================================== boards, signs and stones that say what is so
    def _shop(self, c):
        e, _ = self.i._anchor_at(c.x, c.y, c.z)
        e = e or self.s.townreg.building_at(c.x, c.z)
        if e is None:                                                    # (a sign hangs out over the street)
            for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2), (2, 0), (-2, 0)):
                e = self.s.townreg.building_at(c.x + dx, c.z + dz)
                if e is not None:
                    break
        return e

    def v_prices(self, c):
        """The board over a counter: what there is today, and what it costs."""
        e = self._shop(c)
        st = self.s.economy.store(e["key"]) if e is not None and getattr(self.s, "economy", None) is not None else None
        seen, out = set(), []
        for q in (st or {}).get("inv") or ():
            if not q or q["k"] in seen or len(out) >= 14:
                continue
            seen.add(q["k"])
            out.append("%s   %.2f" % (I.name_of(q) if not q["k"].startswith("cloth:") else (q.get("name") or q["k"].split(":")[-1].replace("_", " ")).capitalize(), self.s.economy.price(st["tid"], q)))
        if not out:
            return self.say(c, "Wiped clean. You can still read yesterday, if you hold your head right.")
        self.read(c, st["name"], "\n".join(out))

    def v_hours(self, c):
        """The sign over a door: whose it is, and when one is let in."""
        e = self._shop(c)
        if e is None or not e.get("store"):
            return self.say(c, "It creaks a little, even without wind.")
        L = self.s.life
        shut = L.hours(e) is not None and not L.is_open(e)
        self.say(c, "%s. %s.%s" % (e.get("name") or e.get("label") or "A shop", L.says(e).capitalize(), " Shut now; it opens again %s." % L.opens(e) if shut else " Open."))

    def v_history(self, c):
        """A statue: whom it stands for, and what this town remembers."""
        t = c.w.get_tile(c.x, c.y, c.z) or {}
        town = self.s.townreg.town_at(c.x, c.z)
        if town is None:
            return self.read(c, c.d["label"], t["text"]) if t.get("text") else self.say(c, "Whoever it was, the face has gone, and the hand still points.")
        H = self.s.hist
        ev = [H.events[i] for i in town.get("events") or () if isinstance(i, int) and i < len(H.events) and not H.events[i].get("secret")]
        ev = sorted(sorted(ev, key=lambda q: -q.get("imp", 1))[:5], key=lambda q: q["y"])
        head = t.get("text") or "The people of %s" % town["name"]
        self.read(c, head.split("\n")[0][:60], "\n\n".join(([head] if "\n" in head else []) + ["%s, founded in the year %d." % (town["name"], town["founded"])] + ["%d.  %s" % (q["y"], q["text"]) for q in ev]
                                                              or ["The stone has been left blank for what comes next."]))

    def v_dead(self, c):
        """The little doors of a wall of ashes: those of this town who have died, and older names between them."""
        from ..world import names as NM
        town = self.s.townreg.town_at(c.x, c.z)
        cult = (town or {}).get("culture", "hearth")
        rng = random.Random(hash64(self.s.seed, "niche", c.x, c.y, c.z))
        now = self.s.clock.year
        real = [q.get("name") for q in self.s.npcs.index.values() if town and q.get("town") == town["id"] and not q.get("alive") and q.get("name")]
        real = [real[(hash64("niche", c.x, c.y, c.z) + k) % len(real)] for k in range(min(2, len(real)))] if real else []
        out = ["%s, this year" % n for n in dict.fromkeys(real)]
        while len(out) < 4:
            born = now - rng.randint(40, 240)
            out.append("%s %s, %d - %d" % (NM.given_name(rng, cult, rng.choice("mf")), NM.surname(rng, cult), born, min(now - 1, born + rng.choice((3, 19, 34, 48, 61, 70, 77, 83)))))
        self.read(c, "Behind the little doors", "\n".join(out))

    def v_trough(self, c):
        """Feed goes in, and whoever eats feed comes for it; else one drinks, as they do."""
        held = c.p.held()
        if held and held["k"] in ("animal_feed", "wheat", "hay", "carrot", "apple", "barley", "b:hay"):
            self.i._take_one(held)
            n = 0
            for a in self.s.creatures.near(c.at, 24.0):
                if a.spec.get("diet") in ("grazer", "browser", "omnivore"):
                    a.hunger = a.thirst = 0.0
                    n += 1
            self.s.push_inventory(c.conn)
            return self.say(c, "They come before you have stepped back." if n else "You fill the trough. Something will come for it.", "item")
        self.v_drink_water(c)

    def v_rock(self, c):
        self.calm(c, 0.12, 90.0)
        self.say(c, self.pick(c, ("You rock it. It goes on a little after you have stopped.", "Empty. The blanket is folded back, and still smells of milk.")))

    def v_travel(self, c):
        """The departures: what is called next, and the map to choose a journey on."""
        ts = sorted((q for q in self.s.known_towns() if not q["destroyed"] and math.hypot(q["x"] - c.x, q["z"] - c.z) > q["r"] * 1.3), key=lambda q: math.hypot(q["x"] - c.x, q["z"] - c.z))[:3]
        self.noise(c, 0.25, "machine")
        self.say(c, "The leaves clatter over: %s." % ", ".join("%s, %d m %s" % (q["name"], math.hypot(q["x"] - c.x, q["z"] - c.z), _way(q["x"] - c.x, q["z"] - c.z)) for q in ts) if ts else "The leaves clatter over. Every line of it is blank.")
        self.i._send(c.conn, {"t": "travel_open"})

    def v_vend(self, c):
        price = 2.0
        if c.p.wallet < price:
            return self.say(c, "It wants %.2f. It says so again when you turn away." % price)
        pool = ("coffee", "bottled_tea", "juice", "water_flask", "onigiri", "instant_noodles", "canned_beans", "muffin")
        k = pool[self.rng.randrange(len(pool))]
        if c.p.inv.add(I.make(k, 1)):
            return self.say(c, "Your pack is full.")
        c.p.wallet = round(c.p.wallet - price, 2)
        self.noise(c, 0.4, "machine")
        self.s.push_inventory(c.conn)
        self.say(c, "It thinks about it, and drops you a %s." % I.get(k)["name"].lower(), "money")

    def v_weigh(self, c):
        w = c.p.inv.weight() if hasattr(c.p.inv, "weight") else sum((I.get(q["k"]) or {}).get("weight", 0.2) * q["n"] for q in c.p.inv.slots if q)
        self.say(c, "What you carry comes to %.1f kilos, and %.2f in coin." % (w, c.p.wallet))

    def v_bin(self, c):
        held = c.p.held()
        if c.here and held:
            n = held["n"]
            self.i._take_held(held)
            self.s.push_inventory(c.conn)
            return self.say(c, "You throw it away (%d)." % n, "item")
        t = self.tile(c)
        if self.s.clock.t - t.get("t", -1e9) < DAY * 0.4:
            return self.say(c, "You have been through it already. (Crouch to throw away what is in your hand.)")
        self.keep(c, t=round(self.s.clock.t, 1))
        k = self.rng.choice(("paper", "glass_bottle", "burnt_toast", "scrap_metal", "wire", "candle", None, None))
        for n in self.s.npcs.active.values():
            if n.alive and not n.sleeping and math.dist(n.pos, c.at) < 8.0:
                n.mind.feel("disgust", 0.05, c.p.id, "%s going through a bin" % c.p.name, None, self.s.clock.t)
        if k and I.get(k):
            c.p.inv.add(I.make(k, 1))
            self.s.push_inventory(c.conn)
            return self.say(c, "Under the wrappers: a %s." % I.get(k)["name"].lower(), "item")
        self.say(c, "Nothing anybody could want. (Crouch to throw away what is in your hand.)")

    def v_post(self, c):
        """A letter goes to whoever of your friends you have not written to for longest."""
        p = c.p
        i = next((i for i, q in enumerate(p.inv.slots) if q and q["k"] in ("letter", "note") and q.get("text")), None)
        if i is None:
            return self.say(c, "You have no letter to post. (Write one: at a desk, or on a sheet of paper.)")
        idx = self.s.npcs.index
        best = None
        for nid, n in self.s.npcs.active.items():
            like = (n.mind.rel.get(p.id) or {}).get("like", 0) if n.alive else 0
            if like > 0.12 and (best is None or like > best[0]):
                best = (like, nid, n, idx.get(nid) or {})
        it = p.inv.take_slot(i, 1)
        self.s.push_inventory(c.conn)
        if best is None:
            return self.say(c, "It drops a long way before it lands. You wonder who will read it.", "item")
        _, nid, n, r = best
        n.mind.feel("joy", 0.3, p.id, "a letter from %s" % p.name, None, self.s.clock.t)
        n.mind.adjust(p.id, like=0.04)
        n.mind.remember(self.s.clock.t, "letter", "A letter came from %s: \"%s\"" % (p.name, (it or {}).get("text", "")[:120]), who=[p.id], valence=0.5, importance=0.4)
        self.say(c, "It goes to %s." % (r.get("name") or n.name), "item")

    def v_phone(self, c):
        """Ring a friend who is near enough to come."""
        p = c.p
        like = lambda n: (n.mind.rel.get(p.id) or {}).get("like", 0)                                      # noqa: E731
        got = [n for n in self.s.npcs.active.values() if n.alive and not n.sleeping and n.age >= 14 and like(n) > 0.15]
        self.noise(c, 0.35, "phone")
        known = [n for n in self.s.npcs.active.values() if n.alive and n.age >= 12 and not n.d.get("android") and not n.d.get("species") and (n.mind.rel.get(p.id) or {}).get("n", 0) > 0]
        if known and getattr(self.s, "hire", None) is not None:
            # everybody the player has ever spoken to, and who might pick up: whom to ring (econ/hire.py phone_call)
            self.s.send(c.conn, {"t": "phone", "people": [{"id": n.id, "name": n.name, "what": "asleep" if n.sleeping else n.d.get("activity") or "", "like": round(like(n), 2), "prof": (n.profession or "").replace("_", " ")}
                                                          for n in sorted(known, key=like, reverse=True)[:24]]})
            return None
        if not got:
            return self.say(c, self.pick(c, ("It rings, and rings.", "A recorded voice reads you the number you have just dialled.", "Somebody picks up, listens, and puts it down again."), int(self.s.clock.t // 60)))
        n = max(got, key=like)
        n.mind.think(self.s.clock.t, "%s rang me." % p.name)
        n.mind.feel("joy", 0.1, p.id, "%s rang" % p.name, None, self.s.clock.t)
        self.s.npcs.say(n, "%s? It's you. I'm at %s." % (p.name, n.d.get("activity") or "home"))
        self.say(c, "%s answers: %s." % (n.name, n.d.get("activity") or "nothing much, at home"))


def _way(dx, dz):
    return ("east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east")[int((math.degrees(math.atan2(dz, dx)) + 382.5) % 360 // 45)]


def _picture(name, c, s):
    n = str(name[0] if isinstance(name, (tuple, list)) else name).replace("_", " ")
    return "%s.\n\n%s" % (n[:1].upper() + n[1:], ("The paint is so thick in places that it has a shadow.", "Whoever hung it hung it a little crooked, and has got used to it.", "The eyes have been touched up by another hand.",
                                                   "On the back, in pencil: not for sale.")[hash64(s.seed, c.x, c.y, c.z) % 4])
