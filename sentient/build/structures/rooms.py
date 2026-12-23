"""Rooms of generation 3: what goes into each kind of room.

The rooms the house engine knows (living, kitchen, bedroom, bath, shop, workshop, taproom, nave, library, classroom, ward,
office, hall, cafe, noodle, arcade, konbini, gallery, lodge_hall, barn, storage, vault, armory, archive...) are furnished by
it; this module adds the rooms of the new archetypes - a guard station's front desk and holding cells, a fire watch's
engine bay, courtrooms and council chambers, baths, gyms, cinemas, labs, greenhouses, lounges, restaurants and their
kitchens, ballrooms, station platforms and waiting rooms, mailrooms, showrooms, market floors, studios, server rooms,
dormitories, capsule halls, chapels, throne rooms, boardrooms, salons, factory floors, loading bays, atriums - and gives
every room the finish of its culture and wealth (patterned rugs, chandeliers, wall shelves, plants, banners, paintings).

Every placement goes through the Furnisher's flood fill (Plan.reach / _fits), so nothing ever cuts a room, a stand point or
a customer's place at a counter off from the door.
"""
from ...world import blocks as B
from ..house_engine import PRIVACY, BED_ROOMS, NEIGH, N_, E_, S_, W_

b = B.bid

SLEEP = set(BED_ROOMS) | {"cells", "dormitory", "suite", "guest", "capsules"}
# privacy of every room kind (the house engine's table is left as it is: generation 2 reads it)
PRIVACY3 = dict(PRIVACY)
PRIVACY3.update({"cells": "staff", "dormitory": "private", "suite": "private", "guest": "private", "capsules": "private",
                 "briefing": "staff", "kitchen_pro": "staff", "pantry": "staff", "server": "staff", "control": "staff",
                 "lab": "staff", "loading": "staff", "boardroom": "staff", "studio": "staff", "engine_bay": "staff",
                 "chamber": "staff", "android_showroom": "public", "android_works": "staff", "android_intake": "public", "android_yard": "public",
                 "android_shop": "public"})

# room kinds that are big public spaces (the zone splitter gives them more room, lights come in grids)
BIG = {"lobby", "showroom", "market", "ballroom", "courtroom", "chamber", "engine_bay", "gym", "baths", "cinema", "platform",
       "atrium", "restaurant", "machine_hall", "loading", "greenhouse", "waiting", "dormitory", "capsules", "throne",
       "android_showroom", "android_works", "android_intake", "android_yard", "android_shop"}


def _put_station(eng, plan, st, x0, z0, x1, z1, y, stations):
    if st in stations:
        if not eng._place_station(st, x0, z0, x1, z1, y, plan, stations):
            eng._place_station(st, x0, z0, x1, z1, y, plan, stations, anywhere=True)


def _front_desk(eng, plan, x0, z0, x1, z1, y, stations, first_only=True, block=None):
    """A counter across the room with the staff and their station behind it and the public in front."""
    res = None
    if (z1 - z0 + 1) >= 5 and (x1 - x0 + 1) >= 4:
        res = eng._counter_row(x0, z0, x1, z1, y, plan, back=2, block=block or b("shop_counter"), register=False)
    if res:
        cz, run = res
        todo = list(stations)[:1] if first_only else list(stations)
        for st in todo:
            if not eng._place_station(st, x0, cz + 1, x1, z1, y, plan, stations):
                break
        return cz
    for st in list(stations)[:1] if first_only else list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    return None


def _rows_of(eng, plan, x0, z0, x1, z1, y, block, face=S_, aisle=None, step=2, kind="seat", **data):
    """Rows of seats (benches, pews, sofas) facing one way, with an aisle kept open."""
    bp = eng.bp
    aisle = aisle if aisle is not None else (eng.door_x if x0 <= eng.door_x <= x1 else (x0 + x1) // 2)
    n = 0
    for z in range(z0 + 2, z1 - 1, step):
        for x in range(x0 + 1, x1):
            if x == aisle or not plan.free(x, z):
                continue
            before = plan.reach()
            if not eng._fits(plan, before, [(x, z)]):
                continue
            eng._put(plan, x, z, y + 1, block, face)
            bp.anchor(kind, x, y + 1, z, face=face, block=block, **data)
            n += 1
    return n


def _decor(eng, plan, x0, z0, x1, z1, y, block, n=1, kind="decor"):
    for _ in range(n):
        if not eng._place_item(plan, x0, z0, x1, z1, y, block, kind=kind, need_stand=False):
            break


def _rug(eng, plan, x0, z0, x1, z1, y):
    """A patterned rug in the middle of a fine room (walkable: it never blocks anyone)."""
    if (x1 - x0) < 3 or (z1 - z0) < 2:
        return
    rugs = list(B.RUG.values())
    rug = rugs[(x0 * 7 + z0 * 13 + eng.tier) % len(rugs)]
    if eng.cult in ("neo", "elder", "verdant"):
        rug = B.RUG["jade"]
    elif eng.cult in ("sun", "aurelian", "hearth", "iron", "stone"):
        rug = B.RUG["persian"] if (x0 + z0) % 3 else B.RUG["azure"]
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 1):
            if plan.free(x, z) and eng.bp.get(x, y + 1, z) in (None, 0):
                eng.bp.set(x, y + 1, z, rug)


def _wall_board(eng, x0, z0, x1, z1, y, text):
    eng._wall_hang(x0, z0, x1, z1, y, b("menu_board"), height=2, n=1, text=text)


def furnish(eng, name, x0, z0, x1, z1, y, k, plan, stations):
    """Furnish one room (bounds inclusive, floor slab at y)."""
    p = eng.p
    bp = eng.bp
    rich = eng.tier >= 3
    area = (x1 - x0 + 1) * (z1 - z0 + 1)
    if name in ("living", "dining", "hall", "office", "bedroom", "suite", "lounge", "ballroom", "chamber", "throne") and rich:
        _rug(eng, plan, x0, z0, x1, z1, y)
    fn = ROOMS.get(name)
    if fn is not None:
        fn(eng, plan, x0, z0, x1, z1, y, k, stations)
    else:
        eng._furnish(name, x0, z0, x1, z1, y, k, plan, stations)
    android_touch(eng, name, x0, z0, x1, z1, y, plan)
    # the finish of the room: plants, pictures, shelves - only where nothing is in anyone's way
    if name in ("living", "lounge", "lobby", "office", "suite", "waiting", "atrium") and area >= 12:
        if p.get("plant"):
            _decor(eng, plan, x0, z0, x1, z1, y, p["plant"])
        if rich and p.get("art"):
            eng._wall_hang(x0, z0, x1, z1, y, p["art"] if B.SHAPE[p["art"]] in ("painting", "banner") else b("painting"), height=2, n=1)


# ------------------------------------------------------------------------------------------------ the new rooms
def r_lobby(eng, plan, x0, z0, x1, z1, y, k, stations):
    cz = _front_desk(eng, plan, x0, z0, x1, z1, y, stations)
    seat = b("bench") if eng.tier < 3 else (b("sofa") if eng.tech > 0.5 else b("bench"))
    for _ in range(2):
        eng._place_item(plan, x0, z0, x1, (cz - 1) if cz else z1, y, seat, kind="seat", block_kind="bench")
    _decor(eng, plan, x0, z0, x1, z1, y, b("potted_plant"))
    if eng.arch.role == "civic":
        eng._wall_hang(x0, z0, x1, z1, y, eng.style.banner_block(eng), height=2, n=2)


def r_cells(eng, plan, x0, z0, x1, z1, y, k, stations):
    """Holding cells: plain cots (laid by the bed pass), a privy, a barred rail along the wall."""
    eng._place_item(plan, x0, z0, x1, z1, y, b("outhouse_seat") if eng.tech < 0.55 else b("toilet"), kind="toilet")
    _decor(eng, plan, x0, z0, x1, z1, y, b("iron_bars"), n=2)


def r_briefing(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        if st in ("guard_post", "armor_stand"):
            _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    eng._place_center(plan, x0, z0, x1, z1, y, p_table(eng), kind="table", chairs=4)
    eng._place_item(plan, x0, z0, x1, z1, y, b("chest"), kind="storage")
    _wall_board(eng, x0, z0, x1, z1, y, "Orders of the Watch")


def r_engine_bay(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    for _ in range(3):
        eng._place_item(plan, x0, z0, x1, z1, y, b("barrel"), kind="storage")
    eng._place_item(plan, x0, z0, x1, z1, y, b("chest"), kind="storage")
    _decor(eng, plan, x0, z0, x1, z1, y, b("ladder"))
    eng._place_item(plan, x0, z0, x1, z1, y, b("target_dummy"), kind="training")


def r_courtroom(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        if st in ("realtor_desk", "noble_desk"):
            _put_station(eng, plan, st, x0, z1 - 1, x1, z1, y, stations)
    _rows_of(eng, plan, x0, z0, x1, z1 - 2, y, b("pew") if eng.cult not in ("meridian", "neo") or eng.tech < 0.7 else b("bench"),
             face=S_, audience=True)
    eng._wall_hang(x0, z0, x1, z1, y, eng.style.banner_block(eng), height=3, n=2)


def r_chamber(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        if st in ("realtor_desk", "noble_desk", "ceo_desk"):
            _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    table = b("table_fancy") if eng.tier >= 2 else p_table(eng)
    eng._place_center(plan, x0, z0, x1, z1, y, table, kind="table", chairs=4)
    if (x1 - x0) >= 6:
        eng._place_center(plan, x0, z0, (x0 + x1) // 2, z1, y, table, kind="table", chairs=3)
    eng._wall_hang(x0, z0, x1, z1, y, eng.style.banner_block(eng), height=2, n=3)
    eng._place_item(plan, x0, z0, x1, z1, y, b("bookshelf"), kind="bookshelf")


def r_gym(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    for _ in range(3):
        eng._place_item(plan, x0, z0, x1, z1, y, b("target_dummy"), kind="training")
    eng._place_item(plan, x0, z0, x1, z1, y, b("chest"), kind="storage")
    eng._place_item(plan, x0, z0, x1, z1, y, b("bench"), kind="seat", block_kind="bench")


def r_baths(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    tub = b("bathtub") if eng.tech > 0.35 or eng.tier >= 2 else b("wash_tub")
    for _ in range(3 if (x1 - x0 + 1) * (z1 - z0 + 1) >= 24 else 2):
        eng._place_item(plan, x0, z0, x1, z1, y, tub, kind="bath")
    eng._place_item(plan, x0, z0, x1, z1, y, b("sink"), kind="sink")
    eng._place_item(plan, x0, z0, x1, z1, y, b("bench"), kind="seat", block_kind="bench")
    _decor(eng, plan, x0, z0, x1, z1, y, b("potted_plant"))


def r_cinema(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    if eng.tech > 0.6:
        eng._wall_hang(x0, z1, x1, z1, y, b("big_screen"), height=3, n=1)       # (a solid screen hangs above head height)
    else:
        eng._wall_hang(x0, z1, x1, z1, y, b("painting"), height=2, n=1)
    _rows_of(eng, plan, x0, z0, x1, z1 - 2, y, b("sofa") if eng.tier >= 3 else b("bench"), face=S_, audience=True)


def r_lab(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    for _ in range(2):
        eng._place_item(plan, x0, z0, x1, z1, y, b("lab_bench"), kind="workbench")
    if eng.tech > 0.6:
        eng._place_item(plan, x0, z0, x1, z1, y, b("terminal"), kind="terminal")
        _decor(eng, plan, x0, z0, x1, z1, y, b("server_rack"))
    eng._place_item(plan, x0, z0, x1, z1, y, b("bookshelf"), kind="bookshelf")


def r_greenhouse(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    for _ in range(4):
        _decor(eng, plan, x0, z0, x1, z1, y, b("potted_plant"))
    for _ in range(3):
        _decor(eng, plan, x0, z0, x1, z1, y, b("flower_box"))
    _decor(eng, plan, x0, z0, x1, z1, y, b("planter"))
    eng._place_item(plan, x0, z0, x1, z1, y, b("barrel"), kind="storage")


def r_lounge(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        if st in ("tavern_bar", "music_stand", "espresso_machine"):
            _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    sofa = b("sofa") if eng.tier >= 1 else b("bench")
    for _ in range(2):
        eng._place_item(plan, x0, z0, x1, z1, y, sofa, kind="seat", block_kind="sofa")
    eng._place_center(plan, x0, z0, x1, z1, y, b("cafe_table") if eng.tech > 0.4 else p_table(eng), kind="table", chairs=2)
    eng._place_item(plan, x0, z0, x1, z1, y, b("bookshelf"), kind="bookshelf")


def r_restaurant(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        if st in ("cooking_range", "noodle_counter", "tavern_bar", "espresso_machine"):
            res = eng._counter_row(x0, z0, x1, z1, y, plan, back=2, register=True) if (z1 - z0) >= 4 else None
            if res:
                cz, run = res
                if not eng._place_station(st, x0, cz + 1, x1, z1, y, plan, stations):
                    _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
            else:
                _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
            break
    table = b("table_fancy") if eng.tier >= 3 else (b("cafe_table") if eng.tech > 0.35 else p_table(eng))
    eng._cafe_tables(x0, z0, x1, z1, y, plan, table=table, chair=p_chair(eng), cups=False, max_n=8, chairs=2)
    try:
        from ..interiors import menu_text
        eng._menu_board(x0, z1, x1, y, menu_text(eng.spec.get("store_id") or "eatery", eng.spec.get("name")))
    except Exception:
        pass


def r_kitchen_pro(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        if st in ("cooking_range", "bakery_oven", "noodle_counter"):
            _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    stove = b("stove")
    for _ in range(2):
        eng._place_item(plan, x0, z0, x1, z1, y, stove, kind="stove")
    eng._place_item(plan, x0, z0, x1, z1, y, b("counter"), kind="counter_k")
    eng._place_item(plan, x0, z0, x1, z1, y, b("sink"), kind="sink")
    eng._place_item(plan, x0, z0, x1, z1, y, b("fridge") if eng.tech > 0.6 else b("barrel"), kind="pantry")


def r_pantry(eng, plan, x0, z0, x1, z1, y, k, stations):
    for blk in (b("barrel"), b("crate"), b("fridge") if eng.tech > 0.6 else b("barrel")):
        eng._place_item(plan, x0, z0, x1, z1, y, blk, kind="pantry")


def r_ballroom(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    sofa = b("sofa") if eng.tier >= 2 else b("bench")
    for _ in range(3):
        eng._place_item(plan, x0, z0, x1, z1, y, sofa, kind="seat", block_kind="sofa")
    eng._wall_hang(x0, z0, x1, z1, y, b("painting"), height=2, n=2)


def r_platform(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    for _ in range(3):
        eng._place_item(plan, x0, z0, x1, z1, y, b("bench"), kind="seat", block_kind="bench")
    if eng.tech > 0.6:
        eng._place_item(plan, x0, z0, x1, z1, y, b("vending_machine"), kind="decor")
    _wall_board(eng, x0, z0, x1, z1, y, "Departures")


def r_waiting(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    for _ in range(3):
        eng._place_item(plan, x0, z0, x1, z1, y, b("bench") if eng.tier < 3 else b("sofa"), kind="seat", block_kind="bench")
    _decor(eng, plan, x0, z0, x1, z1, y, b("potted_plant"))


def r_mailroom(eng, plan, x0, z0, x1, z1, y, k, stations):
    _front_desk(eng, plan, x0, z0, x1, z1, y, stations)
    for _ in range(3):
        eng._place_item(plan, x0, z0, x1, z1, y, b("chest"), kind="storage")


def r_showroom(eng, plan, x0, z0, x1, z1, y, k, stations):
    """A shop floor: the counter and the trade's station behind it, the goods on shelves and in cases in front."""
    eng._shop_counter(x0, z0, x1, z1, y, plan, stations)
    goods = [b("goods_shelf"), b("display_case"), b("goods_shelf")]
    sid = eng.spec.get("store_id") or ""
    if sid in ("bakery",):
        goods = [b("bread_crate"), b("goods_shelf"), b("bread_crate"), b("display_case")]
    elif sid in ("greengrocer", "seed_store", "florist"):
        goods = [b("produce_crate"), b("produce_crate"), b("goods_shelf")]
    elif sid in ("jeweler", "boutique", "museum", "apothecary"):
        goods = [b("display_case"), b("display_case"), b("goods_shelf")]
    for blk in goods:
        _decor(eng, plan, x0, z0, x1, z1, y, blk, kind="display")


def r_market(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    for blk in (b("produce_crate"), b("bread_crate"), b("crate"), b("barrel")):
        _decor(eng, plan, x0, z0, x1, z1, y, blk, kind="display")


def r_studio(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    eng._place_center(plan, x0, z0, x1, z1, y, p_table(eng), kind="workbench")
    eng._wall_hang(x0, z0, x1, z1, y, b("painting"), height=2, n=2)
    eng._place_item(plan, x0, z0, x1, z1, y, b("chest"), kind="storage")


def r_server(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    for _ in range(4):
        _decor(eng, plan, x0, z0, x1, z1, y, b("server_rack"))
    eng._place_item(plan, x0, z0, x1, z1, y, b("terminal"), kind="terminal")


def r_dormitory(eng, plan, x0, z0, x1, z1, y, k, stations):
    for _ in range(2):
        eng._place_item(plan, x0, z0, x1, z1, y, b("chest"), kind="storage")


def r_capsules(eng, plan, x0, z0, x1, z1, y, k, stations):
    eng._place_item(plan, x0, z0, x1, z1, y, b("vending_machine"), kind="decor")


def r_chapel(eng, plan, x0, z0, x1, z1, y, k, stations):
    if "holy_altar" in stations:
        _put_station(eng, plan, "holy_altar", x0, z1 - 1, x1, z1, y, stations)
    else:
        eng._place_item(plan, x0, z0, x1, z1, y, b("altar"), kind="decor")
    _rows_of(eng, plan, x0, z0, x1, z1 - 2, y, b("pew"), face=S_, worship=True)
    _decor(eng, plan, x0, z0, x1, z1, y, b("candle"))


def r_throne(eng, plan, x0, z0, x1, z1, y, k, stations):
    bp = eng.bp
    for st in list(stations):
        if st in ("noble_desk", "realtor_desk"):
            _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    cx = eng.door_x if x0 <= eng.door_x <= x1 else (x0 + x1) // 2
    tz = z1
    if plan.free(cx, tz) and plan.walk(cx, tz - 1):
        before = plan.reach()
        if eng._fits(plan, before, [(cx, tz)], (cx, tz - 1)):
            eng._put(plan, cx, tz, y + 1, b("throne"), N_)
            plan.mark(cx, tz - 1, "res")
            bp.anchor("seat", cx, y + 1, tz, face=N_, block=b("throne"), throne=True, stand=(cx, y + 1, tz - 1))
    red = B.CARPET["red"]
    for z in range(z0, z1):
        if plan.walk(cx, z) and bp.get(cx, y + 1, z) in (None, 0):
            bp.set(cx, y + 1, z, red)
    eng._wall_hang(x0, z0, x1, z1, y, eng.style.banner_block(eng), height=3, n=4)


def r_boardroom(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        if st in ("ceo_desk", "exchange_terminal", "noble_desk"):
            _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    eng._place_center(plan, x0, z0, x1, z1, y, b("table_fancy"), kind="table", chairs=4)
    if eng.tech > 0.6:
        eng._place_item(plan, x0, z0, x1, z1, y, b("terminal"), kind="terminal")
    eng._wall_hang(x0, z0, x1, z1, y, b("painting"), height=2, n=1)


def r_salon(eng, plan, x0, z0, x1, z1, y, k, stations):
    eng._shop_counter(x0, z0, x1, z1, y, plan, stations)
    eng._place_item(plan, x0, z0, x1, z1, y, b("sofa") if eng.tier >= 1 else b("bench"), kind="seat", block_kind="sofa")
    _decor(eng, plan, x0, z0, x1, z1, y, b("potted_plant"))


def r_machine_hall(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    for blk in (b("gear_block"), b("boiler"), b("gear_block")):
        _decor(eng, plan, x0, z0, x1, z1, y, blk)
    for _ in range(2):
        eng._place_item(plan, x0, z0, x1, z1, y, b("crate"), kind="storage")


def r_loading(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    for _ in range(3):
        eng._place_item(plan, x0, z0, x1, z1, y, b("crate"), kind="storage")
    for _ in range(2):
        eng._place_item(plan, x0, z0, x1, z1, y, b("barrel"), kind="storage")


def r_control(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    eng._place_item(plan, x0, z0, x1, z1, y, b("desk"), kind="desk")
    eng._place_item(plan, x0, z0, x1, z1, y, b("terminal") if eng.tech > 0.5 else b("bookshelf"),
                    kind="terminal" if eng.tech > 0.5 else "bookshelf")
    _decor(eng, plan, x0, z0, x1, z1, y, b("gear_block") if eng.tech < 0.7 else b("server_rack"))


def r_atrium(eng, plan, x0, z0, x1, z1, y, k, stations):
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    eng._place_center(plan, x0, z0, x1, z1, y, b("fountain"), kind="water_source")
    for _ in range(2):
        _decor(eng, plan, x0, z0, x1, z1, y, b("planter"))
    for _ in range(2):
        eng._place_item(plan, x0, z0, x1, z1, y, b("bench"), kind="seat", block_kind="bench")


def r_nave(eng, plan, x0, z0, x1, z1, y, k, stations):
    """A nave: the altar at the far end on the aisle from the door, the priest behind it (or before it where the back row
    is the stairs or a wall), candles beside it, pews in rows facing it."""
    bp = eng.bp
    aisle = eng.door_x if x0 <= eng.door_x <= x1 else (x0 + x1) // 2
    if "holy_altar" in stations:
        sid = B.STATIONS["holy_altar"]
        placed = False
        for az in range(z1, z0 + 1, -1):
            if not plan.free(aisle, az):
                continue
            for (sz, face) in ((az + 1, S_), (az - 1, N_)):
                if not plan.walk(aisle, sz):
                    continue
                before = plan.reach()
                if not eng._fits(plan, before, [(aisle, az)], (aisle, sz)):
                    continue
                eng._put(plan, aisle, az, y + 1, sid, face)
                bp.tile(aisle, y + 1, az, {"type": "station", "station": "holy_altar", "tier": 1, "owner": None, "inv": []})
                plan.mark(aisle, sz, "res")
                bp.anchor("station", aisle, y + 1, az, face=face, block=sid, station="holy_altar", stand=(aisle, y + 1, sz))
                stations.remove("holy_altar")
                for ox in (-2, 2):
                    if plan.free(aisle + ox, az) and eng._fits(plan, plan.reach(), [(aisle + ox, az)]):
                        eng._put(plan, aisle + ox, az, y + 1, b("candle") if eng.tier < 2 else b("lantern"))
                placed = True
                break
            if placed:
                break
        if not placed:
            _put_station(eng, plan, "holy_altar", x0, z0, x1, z1, y, stations)
    _rows_of(eng, plan, x0, z0, x1, z1 - 2, y, b("pew"), face=S_, aisle=aisle, worship=True)
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)


def r_suite(eng, plan, x0, z0, x1, z1, y, k, stations):
    eng._furnish("bedroom", x0, z0, x1, z1, y, k, plan, stations)
    eng._place_item(plan, x0, z0, x1, z1, y, b("sofa") if eng.tier >= 2 else b("chair"), kind="seat", block_kind="sofa")


def r_classroom(eng, plan, x0, z0, x1, z1, y, k, stations):
    eng._furnish("classroom", x0, z0, x1, z1, y, k, plan, stations)
    _wall_board(eng, x0, z0, x1, z1, y, "Lessons")


# ------------------------------------------------------------------------------------------------ androids
# (sentient/androids: the machines and bins are blocks whose tile says what is in them; who that is, androids/populate.py)
def _amount(eng, plan, x0, z0, x1, z1, y, mk, n=1, stand=True):
    """n of the androids' machines along the walls of a room, each with a place to stand before it."""
    out = 0
    for _ in range(n):
        r = eng._place_item(plan, x0, z0, x1, z1, y, b(mk), kind="amount", need_stand=stand, mk=mk)
        if not r:
            break
        bid = b(mk)
        eng.bp.tile(r[0], y + 1, r[1], {"type": "chest", "bin": mk, "inv": [None] * B.CONTAINER[bid], "f": r[2]} if B.CONTAINER[bid] else
                    {"type": "amount", "k": mk, "occ": None, "look": None, "name": None, "f": r[2], "on": True})
        out += 1
    return out


def r_android_showroom(eng, plan, x0, z0, x1, z1, y, k, stations):
    """Where they are sold: a counter with the desk behind it, and pods along the walls with somebody standing in each."""
    cz = _front_desk(eng, plan, x0, z0, x1, z1, y, [])
    _put_station(eng, plan, "android_desk", x0, (cz + 1) if cz else z0, x1, z1, y, stations)
    front = (cz - 1) if cz else z1
    _amount(eng, plan, x0, z0, x1, front, y, "android_pod", 4 if (x1 - x0) >= 9 else 3)
    eng._place_item(plan, x0, z0, x1, front, y, b("sofa") if eng.tech > 0.5 else b("bench"), kind="seat", block_kind="sofa")
    _decor(eng, plan, x0, z0, x1, front, y, b("potted_plant"))
    _wall_board(eng, x0, z0, x1, z1, y, "New units in stock. Repairs while you wait.")


def r_android_works(eng, plan, x0, z0, x1, z1, y, k, stations):
    """The factory floor: the cradle, bodies on their rails, bins of new limbs, heads waiting for theirs, a dock."""
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    _amount(eng, plan, x0, z0, x1, z1, y, "body_stand", 2)
    _amount(eng, plan, x0, z0, x1, z1, y, "limb_bin", 2)
    _amount(eng, plan, x0, z0, x1, z1, y, "android_rack", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "charge_dock", 1)
    _decor(eng, plan, x0, z0, x1, z1, y, b("lab_bench"))
    _decor(eng, plan, x0, z0, x1, z1, y, b("server_rack") if eng.tech > 0.6 else b("gear_block"))


def r_android_intake(eng, plan, x0, z0, x1, z1, y, k, stations):
    """The recycler's front: a counter, racks of heads with their tags on - those a buyer might still want."""
    cz = _front_desk(eng, plan, x0, z0, x1, z1, y, [])
    front = (cz - 1) if cz else z1
    _amount(eng, plan, x0, z0, x1, front, y, "android_rack", 4 if (x1 - x0) >= 9 else 3)
    _amount(eng, plan, x0, (cz + 1) if cz else z0, x1, z1, y, "limb_bin", 1)
    _wall_board(eng, x0, z0, x1, z1, y, "Bought by weight. Heads: ask.")


def r_android_shop(eng, plan, x0, z0, x1, z1, y, k, stations):
    """A town's body shop: the counter, the cradle, a unit or two in the light, a bin of limbs."""
    cz = _front_desk(eng, plan, x0, z0, x1, z1, y, [])
    for st in list(stations):
        _put_station(eng, plan, st, x0, (cz + 1) if cz else z0, x1, z1, y, stations)
    front = (cz - 1) if cz else z1
    _amount(eng, plan, x0, z0, x1, front, y, "android_pod", 2)
    _amount(eng, plan, x0, z0, x1, z1, y, "limb_bin", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "body_stand", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "android_rack", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "charge_dock", 1)


def r_android_yard(eng, plan, x0, z0, x1, z1, y, k, stations):
    """The yard: the press, heaps of limbs nobody has sorted, bins of the ones somebody has, bodies on their rails."""
    for st in list(stations):
        _put_station(eng, plan, st, x0, z0, x1, z1, y, stations)
    big = (x1 - x0 + 1) * (z1 - z0 + 1) >= 60
    _amount(eng, plan, x0, z0, x1, z1, y, "limb_heap", 5 if big else 3, stand=False)
    _amount(eng, plan, x0, z0, x1, z1, y, "limb_bin", 3 if big else 2)
    _amount(eng, plan, x0, z0, x1, z1, y, "body_stand", 3 if big else 2)
    _amount(eng, plan, x0, z0, x1, z1, y, "android_rack", 2)
    _decor(eng, plan, x0, z0, x1, z1, y, b("scrap_heap"), n=2)
    _decor(eng, plan, x0, z0, x1, z1, y, b("gear_block"))


# ---- a house on the edge of the works.  Nobody in the town can tell you what is processed there (sentient/androids/dark_table.py)
def r_house_intake(eng, plan, x0, z0, x1, z1, y, k, stations):
    """Where they come in: wipe your feet, take a number, sit; under the arch; and a garden, painted, with a light on."""
    _amount(eng, plan, x0, z0, x1, z1, y, "head_scraper", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "head_grader", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "head_judas", 1)
    for _ in range(3):
        eng._place_item(plan, x0, z0, x1, z1, y, b("bench"), kind="seat", block_kind="bench")
    _wall_board(eng, x0, z0, x1, z1, y, "Please take a number. Please wipe your feet. You will be called.")


def r_house_hall(eng, plan, x0, z0, x1, z1, y, k, stations):
    """Where they are kept in the meantime: something hot, somebody counting, and two boxes for the ones who think."""
    _amount(eng, plan, x0, z0, x1, z1, y, "head_trough", 2)
    _amount(eng, plan, x0, z0, x1, z1, y, "head_overseer", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "head_minute", 2)
    _decor(eng, plan, x0, z0, x1, z1, y, b("iron_bars"), n=3)
    _wall_board(eng, x0, z0, x1, z1, y, "Supper is at six. Do not ask what is for supper.")


def r_house_vats(eng, plan, x0, z0, x1, z1, y, k, stations):
    """What it is for, so far as anybody has said."""
    _amount(eng, plan, x0, z0, x1, z1, y, "head_vat", 3)
    _amount(eng, plan, x0, z0, x1, z1, y, "head_breather", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "head_loom", 1)
    _wall_board(eng, x0, z0, x1, z1, y, "Staff are reminded: it is only skin. Do not give them names.")


def r_house_chapel(eng, plan, x0, z0, x1, z1, y, k, stations):
    """Where it ends: a door, somebody who says the name, and three who used to be three."""
    _amount(eng, plan, x0, z0, x1, z1, y, "head_furnace", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "head_litany", 3)
    _amount(eng, plan, x0, z0, x1, z1, y, "head_loyal", 1)
    for _ in range(2):
        eng._place_item(plan, x0, z0, x1, z1, y, b("pew") if eng.tech < 0.7 else b("bench"), kind="seat", block_kind="bench")
    _wall_board(eng, x0, z0, x1, z1, y, "Every name is read. We are not animals.")


def r_house_records(eng, plan, x0, z0, x1, z1, y, k, stations):
    """Upstairs, with a carpet: where the ones who mind are seen to."""
    _amount(eng, plan, x0, z0, x1, z1, y, "head_tuner", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "head_lethe", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "head_copy", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "head_still", 1)
    _amount(eng, plan, x0, z0, x1, z1, y, "head_numbers", 1)
    _decor(eng, plan, x0, z0, x1, z1, y, b("bookshelf"), n=2)
    _wall_board(eng, x0, z0, x1, z1, y, "Seven, four, four, one, nine. Seven, four, four, one, nine.")


# what the androids' machines are doing in the rooms of everybody else: (room, machine, how many at most, how likely at full level)
ANDROID_TOUCH = {
    "library": (("cortex_terminal", 1, 0.8), ("charge_dock", 1, 0.8)), "gallery": (("head_plinth", 2, 0.7),), "archive": (("cortex_terminal", 1, 0.6),),
    "taproom": (("head_jukebox", 1, 0.6),), "restaurant": (("head_jukebox", 1, 0.3), ("charge_dock", 1, 0.3)), "cafe": (("charge_dock", 1, 0.4),),
    "lobby": (("charge_dock", 1, 0.6), ("head_vendor", 1, 0.45)), "waiting": (("head_vendor", 1, 0.6), ("charge_dock", 1, 0.4)),
    "server": (("cortex_server", 3, 0.95),), "control": (("cortex_server", 1, 0.6),), "studio": (("cortex_terminal", 1, 0.4),),
    "office": (("cortex_terminal", 1, 0.22),), "ward": (("charge_dock", 1, 0.8),), "classroom": (("cortex_terminal", 1, 0.3),),
    "trading": (("cortex_server", 1, 0.6),), "banking": (("cortex_server", 1, 0.4),), "machine_hall": (("charge_dock", 1, 0.7), ("cortex_server", 1, 0.3)),
    "market": (("head_vendor", 1, 0.5),), "konbini": (("head_vendor", 1, 0.5), ("charge_dock", 1, 0.4)), "arcade": (("head_jukebox", 1, 0.5),),
    "briefing": (("charge_dock", 1, 0.7),), "loading": (("charge_dock", 1, 0.6), ("limb_bin", 1, 0.3)), "ballroom": (("head_jukebox", 1, 0.5),),
}


from ...androids.device_table import DEVICES as _DEVICES                                   # noqa: E402  (each says which rooms want one)
for _k, _d in _DEVICES.items():
    for _r, _p in _d["rooms"]:
        ANDROID_TOUCH[_r] = ANDROID_TOUCH.get(_r, ()) + ((_k, 1, _p),)


POSH = ("head_proxy", "head_dreamer", "head_ear", "head_trophy", "head_threnody", "head_understudy", "head_saint", "head_judge")      # (and those that a good house has, behind a curtain)


def android_touch(eng, name, x0, z0, x1, z1, y, plan):
    """In a town with androids: the machines they, or their heads, serve in - last of all, and only where there is room to spare."""
    lvl = float((eng.spec or {}).get("androids") or 0.0) if hasattr(eng, "spec") else 0.0
    if lvl <= 0 or (x1 - x0 + 1) * (z1 - z0 + 1) < 16:
        return
    h = ((x0 * 73856093) ^ (z0 * 19349663) ^ (x1 * 83492791) ^ (y * 2971215073) ^ (int((eng.spec or {}).get("seed") or 0) * 2654435761)) & 0x7FFFFFFF
    want = []
    cold = float((eng.spec or {}).get("cold") or 0.7)          # (how little the town asks: the ones nobody advertises go by that)
    for j, (mk, n, p_) in enumerate(ANDROID_TOUCH.get(name, ())):
        if _DEVICES.get(mk, {}).get("dark") and mk not in POSH:
            p_ *= cold
        for q in range(n):
            h = (h * 1103515245 + 12345 + j) & 0x7FFFFFFF
            if (h >> 8) % 1000 < 1000 * min(0.98, p_ * min(1.4, 0.35 + lvl * 0.65)):
                want.append(((h >> 4) % 97, mk))
    # (a room is a room first: so many of them as it has space for, whichever the town came by)
    most = 1 + (x1 - x0 + 1) * (z1 - z0 + 1) // 34
    for _, mk in sorted(want)[:most] if len(want) > most else want:
        _amount(eng, plan, x0, z0, x1, z1, y, mk, 1)


def r_bakery(eng, plan, x0, z0, x1, z1, y, k, stations):
    r_showroom(eng, plan, x0, z0, x1, z1, y, k, stations)


def p_table(eng):
    return eng.p.get("table") or b("table")


def p_chair(eng):
    return eng.p.get("chair") or b("chair")


ROOMS = {
    "lobby": r_lobby, "cells": r_cells, "briefing": r_briefing, "engine_bay": r_engine_bay, "courtroom": r_courtroom,
    "chamber": r_chamber, "gym": r_gym, "baths": r_baths, "cinema": r_cinema, "lab": r_lab, "greenhouse": r_greenhouse,
    "lounge": r_lounge, "restaurant": r_restaurant, "kitchen_pro": r_kitchen_pro, "pantry": r_pantry, "ballroom": r_ballroom,
    "platform": r_platform, "waiting": r_waiting, "mailroom": r_mailroom, "showroom": r_showroom, "market": r_market,
    "studio": r_studio, "server": r_server, "dormitory": r_dormitory, "capsules": r_capsules, "chapel": r_chapel,
    "throne": r_throne, "boardroom": r_boardroom, "salon": r_salon, "machine_hall": r_machine_hall, "loading": r_loading,
    "control": r_control, "atrium": r_atrium, "suite": r_suite, "guest": r_suite, "lecture": r_classroom,
    "bakery_shop": r_bakery, "nave": r_nave,
    "android_showroom": r_android_showroom, "android_works": r_android_works, "android_intake": r_android_intake, "android_yard": r_android_yard,
    "android_shop": r_android_shop, "house_intake": r_house_intake, "house_hall": r_house_hall, "house_vats": r_house_vats, "house_chapel": r_house_chapel, "house_records": r_house_records,
}
