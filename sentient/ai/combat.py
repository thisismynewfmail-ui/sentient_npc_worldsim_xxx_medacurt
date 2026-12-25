"""Combat: skills, weapons, body-part hits, armour from clothing, bleeding, pain, morale.

attack() resolves one swing / shot / throw between any two combatants (player, NPC, creature).  Damage goes through
Body.hit so every wound has a place, a type and consequences (bleeding, fractures, organ damage, knockouts, death, the
mark it leaves: sentient/life/wounds.py).  Firearms are loud and everyone nearby hears them.

Weapons are the procedural arsenal (items/weapongen.py) - every instance carries its own numbers - and the older fixed
items (a club, a hoe, a bow) which keep theirs.  A shot is a spread cone: each projectile (a shotgun's pellets each) is
its own roll against the target's size at that distance, so range, the weapon's spread, the shooter's skill and
competence with this weapon (ai/weaponmind.py), the light, the target's movement and cover all count.  Where it lands is
where it was aimed (the player's crosshair on a body part, as the browser measured it) or, for an NPC's shot, where a
shot that hits a body of that size most likely lands.  A melee blow lands on the part its height and the reach favour.
A shock stick spends a charge of its battery and the current does the rest (wounds.py "shock").
"""
import math
import random

from ..items import items as I
from ..items import clothing as C
from ..items import weapongen as WG
from ..life import anatomy as AN
from ..ai.perception import raycast_visibility

ARMOR = {
    # garment template -> {region: protection 0..1}
    "chainmail": {"chest": 0.55, "abdomen": 0.5, "back": 0.5, "upper_arms": 0.45},
    "helmet": {"head": 0.6},
    "carapace": {"chest": 0.62, "abdomen": 0.5, "back": 0.4, "upper_arms": 0.22, "neck": 0.15},      # (androids/plant: it was somebody's, and it held for them too)
    "second_face": {"head": 0.1},
    "leather_jacket": {"chest": 0.15, "abdomen": 0.12, "back": 0.15, "upper_arms": 0.12, "forearms": 0.12},
    "leather_vest": {"chest": 0.12, "back": 0.12, "abdomen": 0.1},
    "guard_tabard": {"chest": 0.08, "abdomen": 0.08},
    "fur_cloak": {"back": 0.15, "upper_arms": 0.08},
    "combat_boots": {"feet": 0.3, "shins": 0.15},
    "work_boots": {"feet": 0.2},
    "hard_hat": {"head": 0.35},
    "wool_coat": {"chest": 0.08, "back": 0.08, "upper_arms": 0.05},
    "trench_coat": {"chest": 0.06, "back": 0.06},
    # generation 2: the Elder Remnant's wardens wear scale and a crested helm; the Prefectures' padded and work wear
    "warden_scale_coat": {"chest": 0.5, "abdomen": 0.45, "back": 0.45, "upper_arms": 0.35, "pelvis": 0.2, "thighs": 0.15},
    "warden_helm": {"head": 0.55},
    "warden_tabard": {"chest": 0.08, "abdomen": 0.08},
    "mountain_boots": {"feet": 0.25, "shins": 0.12},
    "jika_tabi": {"feet": 0.1},
    "puffer_jacket": {"chest": 0.08, "back": 0.08, "upper_arms": 0.06},
    "patrol_jacket": {"chest": 0.06, "back": 0.06},
}
PART_REGION = {"head": "head", "neck": "neck", "chest": "chest", "abdomen": "abdomen", "pelvis": "pelvis", "back": "back",
               "l_upper_arm": "upper_arms", "r_upper_arm": "upper_arms", "l_forearm": "forearms", "r_forearm": "forearms",
               "l_hand": "hands", "r_hand": "hands", "l_thigh": "thighs", "r_thigh": "thighs", "l_shin": "shins", "r_shin": "shins",
               "l_foot": "feet", "r_foot": "feet", "buttocks": "buttocks"}
# height bands of a standing body (fraction of height) -> the parts there, for where a shot or a blow lands
BANDS = [(0.88, 1.0, ["head"]), (0.82, 0.88, ["neck", "head"]), (0.6, 0.82, ["chest", "chest", "l_upper_arm", "r_upper_arm"]),
         (0.47, 0.6, ["abdomen", "abdomen", "l_forearm", "r_forearm"]), (0.4, 0.47, ["pelvis", "l_hand", "r_hand"]),
         (0.22, 0.4, ["l_thigh", "r_thigh"]), (0.05, 0.22, ["l_shin", "r_shin"]), (0.0, 0.05, ["l_foot", "r_foot"])]
FISTS = {"dmg": 2.0, "type": "fist", "skill": "unarmed", "reach": 2.0, "speed": 1.4}


def armor_for(outfit, part):
    region = PART_REGION.get(part, part)
    prot = 0.0
    for inst in (outfit or {}).values():
        key = inst.get("k", "").split(":", 1)[-1]
        a = ARMOR.get(key)
        if a and region in a:
            prot = max(prot, a[region] * (1.0 - 0.12 * (int(inst.get("q", 1)) - 1)))
    return prot


def weapon_of(held):
    """(w, d): the weapon's numbers for resolve() and its item definition.  A procedural weapon's numbers are its own
    (w["spec"] is the generated spec); an older fixed weapon's come from its item; a block bludgeons; empty hands punch."""
    if not held:
        return dict(FISTS), None
    if isinstance(held, dict):
        d = I.get(held.get("k"))
        st = WG.stats(held)
        if st is not None:
            ranged = st.get("skill") in ("firearm", "energy") or WG.ARCH.get(held["w"].get("a"), {}).get("kind") in ("gun", "energy")
            w = {"dmg": st["dmg"], "type": st["dt"], "skill": st.get("skill", "melee"), "speed": st.get("rof") or st.get("spd") or 1.0,
                 "reach": st.get("reach", 2.6) if not ranged else st.get("rng", 40), "noise": st.get("noise", 0.0) if ranged else 0.0,
                 "pellets": st.get("pel", 1), "ammo": st.get("ammo"), "mag": st.get("mag"), "proc": True, "ranged": ranged, "spec": held["w"],
                 "inst": held}
            return w, d
    else:
        d = I.get(held)
    if d and d.get("weapon") and not d["weapon"].get("proc"):
        w = dict(d["weapon"])
        w["ranged"] = w["type"] == "firearm" or w["skill"] == "bow"
        return w, d
    if d and d["cat"] == "block":
        return {"dmg": 2.5, "type": "blunt", "skill": "melee", "reach": 2.2, "speed": 1.0}, d
    if d and d.get("weapon"):                                   # a procedural base key without its spec (shouldn't be)
        w = dict(d["weapon"])
        w["ranged"] = w["type"] not in ("blunt", "cut", "chop", "pierce", "whip", "shock", "fist")
        return w, d
    return dict(FISTS), d


def part_at(rng, frac):
    """A body part at a height (fraction of the body's height), sided at random."""
    for lo, hi, parts in BANDS:
        if lo <= frac < hi or (frac >= 1.0 and hi == 1.0):
            return rng.choice(parts)
    return "chest"


def _random_part(rng):
    from ..life.body import HIT_WEIGHTS
    r = rng.random() * sum(HIT_WEIGHTS.values())
    for k, wt in HIT_WEIGHTS.items():
        r -= wt
        if r <= 0:
            return k
    return "chest"


def _skill(attacker, skill):
    sk = attacker.get("skills", {}) or {}
    if skill == "energy":
        return max(sk.get("energy", 0.0), sk.get("firearm", 0.15) * 0.55)
    if skill == "whip":
        return sk.get("melee", 0.2) * 0.8
    return sk.get(skill, 0.2)


def resolve(attacker, target, rng=None, aim_part=None, distance=1.5, world=None, eye=None, target_pos=None, darkness=0.0, now=None,
            aim=None):
    """attacker/target: dicts with skills, stats, body, outfit, held, crouch, defending (and, optionally: comp - competence
    with what they hold 0..1, from ai/weaponmind.py; yaw and pos - for which face a blow lands on; moving; height).
    aim: {"part", "face", "u", "v"} - where the player's crosshair was on the body (the browser measured it).
    Returns the result dict (hit, part, dmg, events, react, dt, face...)."""
    rng = rng or random
    w, d = weapon_of(attacker.get("held"))
    spec = w.get("spec")
    st = spec["st"] if spec else {}
    inst = w.get("inst")
    skill = _skill(attacker, w["skill"])
    comp = attacker.get("comp", 1.0 if not spec else max(0.15, min(1.0, 0.3 + skill)))
    st_a = attacker.get("stats", {})
    ts = target.get("stats", {})
    ranged = bool(w.get("ranged"))
    name = (inst.get("name") if inst else None) or (d["name"] if d else "fists")
    if not ranged and distance > w.get("reach", 2.5) + 0.4:
        return {"hit": False, "why": "out of reach", "cooldown": 0.25, "weapon": name}
    cooldown = 1.0 / max(0.15, w.get("speed", 1.0)) * (1.15 - st_a.get("agility", 0.5) * 0.3)
    if spec and comp < 0.5:
        cooldown *= 1.0 + (0.5 - comp) * 1.4                  # fumbling with it: slow to work the action
    res = {"cooldown": cooldown, "noise": w.get("noise", 0.0), "weapon": name, "wtype": w["type"], "dt": w["type"],
           "wid": spec["id"] if spec else None, "ranged": ranged}
    tpos = target.get("pos") or target_pos
    face = 0
    if tpos and attacker.get("pos"):
        from ..life.wounds import face_from
        face = face_from(tpos, target.get("yaw", 0.0), attacker["pos"])
    res["face"] = face
    # ---------------------------------------------------------------- ranged: every projectile its own roll
    if ranged:
        vis = 1.0
        if world is not None and eye is not None and target_pos is not None:
            up = 1.2 if target.get("half") is None else min(1.2, target["height"] * 0.7)       # (an animal: where its back is)
            vis = raycast_visibility(world, eye, (target_pos[0], target_pos[1] + up, target_pos[2]))
            if vis <= 0.05:
                res.update({"hit": False, "why": "no line of fire"})
                return res
        n_proj = max(1, int(w.get("pellets", 1) or 1))
        if aim and aim.get("hits"):
            # the player's shot: the browser cast each projectile's ray through the cone and saw where it met the body -
            # those are the hits (at most the weapon's projectiles); the skill already went into the cone they flew in
            hits = list(aim["hits"])[:n_proj]
            res["pellets"] = len(hits)
            return _apply_hits(res, hits, w, st, spec, attacker, target, distance, now, rng)
        spread = st.get("ads" if attacker.get("aiming") else "spr", 2.0 if not spec else 2.0)
        if not spec:
            spread = 3.0 if w.get("pellets") else 1.6
        # the shooter: skill and competence widen or tighten the cone; moving, hurt, frightened hands shake
        spread *= (1.55 - skill * 0.6) * (1.0 + max(0.0, 0.7 - comp) * 1.6)
        spread *= 1.0 + (0.35 if attacker.get("moving") else 0.0) + attacker.get("shake", 0.0)
        if attacker.get("crouch"):
            spread *= 0.8
        # the target's size in the cone: a body ~0.45 m wide, the height it stands (crouched lower)
        H = target.get("height", 1.75) * (0.7 if target.get("crouch") else 1.0)
        dist = max(0.6, distance)
        ang_w = math.degrees(math.atan2(target.get("half") or 0.24, dist)) * 2.0
        rng_eff = st.get("rng", w.get("reach", 40))
        hits = []
        # (an NPC's own hand on it: the whole shot goes off by so much - ai/weaponmind.py wobble)
        wob = attacker.get("wob") or 0.0
        off_x, off_y = (rng.gauss(0.0, wob), rng.gauss(0.0, wob * 0.75)) if wob else (0.0, 0.0)
        stock = 0.6 if wob and spec and WG.ARCH.get(spec.get("a"), {}).get("hand") == "rifle" else 1.0
        for k in range(n_proj):
            # error of this projectile: a gaussian in the cone (sigma = half the spread), plus the aim error of the shooter
            err_x = rng.gauss(0.0, spread * 0.5) + rng.gauss(0.0, (1.0 - skill) * 1.6 * stock * (1.0 if k == 0 else 0.0)) + off_x
            err_y = rng.gauss(0.0, spread * 0.5) + off_y
            if darkness > 0:
                err_x += rng.gauss(0.0, darkness * 2.5)
            if target.get("moving"):
                err_x += rng.gauss(0.0, 1.2 * min(1.0, 10.0 / dist))
            hit_w = abs(err_x) < ang_w * 0.5 * (0.55 + 0.45 * vis)
            # vertical: where on the body it lands (the aim point, chest height, unless the player aimed elsewhere)
            frac0 = 0.72
            if aim and aim.get("part"):
                frac0 = None
            dy = math.tan(math.radians(err_y)) * dist
            frac = (frac0 if frac0 is not None else 0.7) + dy / max(0.5, H)
            hit_h = 0.0 <= frac <= 1.0
            if target.get("unconscious") or target.get("asleep"):
                hit_w, hit_h = True, True
            if not (hit_w and hit_h):
                continue
            if aim and aim.get("part") and abs(err_x) < ang_w * 0.35 and abs(dy) < 0.18:
                part = aim["part"]                         # it went where the crosshair was
                fu, fv = aim.get("u"), aim.get("v")
                fface = aim.get("face", face)
            else:
                part = part_at(rng, frac)
                fu, fv, fface = rng.uniform(0.25, 0.75), rng.uniform(0.2, 0.8), face
            if attacker.get("parts"):
                part = rng.choice(attacker["parts"])
            hits.append((part, fu, fv, fface))
        if not hits:
            res.update({"hit": False, "why": "missed"})
            return res
        res["pellets"] = len(hits)
        return _apply_hits(res, hits, w, st, spec, attacker, target, dist, now, rng)
    return _melee(res, w, d, st, spec, inst, attacker, target, skill, comp, st_a, ts, darkness, aim, aim_part, face, now, rng)


def faced(target, part, face, v):
    """(part, v) as it is called from that side: the chest and the belly of a person, from behind, are the back - and the back of
    somebody who has turned round is the chest and the belly (person.js partAt has it so; an animal has its own: sim/beasts.py)."""
    if target.get("half") is not None or getattr(target.get("body"), "other", False):
        return part, v
    y = 0.5 if v is None else v
    if face == 1:
        if part == "chest":
            return "back", round(y * 0.6, 3)
        if part == "abdomen":
            return "back", round(0.6 + y * 0.4, 3)
        if part == "pelvis":
            return "buttocks", v
    elif part == "back":
        return ("chest", round(y / 0.6, 3)) if y < 0.6 else ("abdomen", round((y - 0.6) / 0.4, 3))
    elif part == "buttocks":
        return "pelvis", v
    return part, v


def _apply_hits(res, hits, w, st, spec, attacker, target, dist, now, rng):
    """Each projectile that met the body: its wound where it met (and an element's extra harm)."""
    if True:
        rng_eff = st.get("rng", w.get("reach", 40))
        body = target["body"]
        events, total = [], 0.0
        reacts = []
        hits = [(p1, u1, v1, f1) for p0, u1, v0, f1 in hits for p1, v1 in (faced(target, p0, f1, v0),)]
        for (part, fu, fv, fface) in hits:
            dmg = w["dmg"] * attacker.get("dmg_scale", 1.0) * rng.uniform(0.85, 1.15)
            if dist > rng_eff:
                dmg *= max(0.2, 1.0 - (dist - rng_eff) / max(10.0, rng_eff))     # past its range: tumbling, slowing
            if w["type"] == "pellet" or w.get("pellets", 1) > 1:
                dmg *= max(0.3, 1.0 - dist / (rng_eff * 1.8))
            arm = armor_for(target.get("outfit"), part)
            if target.get("cover"):
                arm = min(0.94, arm + (1.0 - arm) * target["cover"](attacker, part))      # (something held up between them: androids/rigs.py)
            ev = body.hit(part, dmg, w["type"], attacker.get("id"), rng, armor=arm, now=now, face=fface, u=fu, v=fv,
                          bleed_k=st.get("bleed", 1.0), stun=st.get("stun", 0.0), pen=st.get("pen", 0.4))
            events += [e for e in ev if e not in events]
            total += (body.last_react or {}).get("dmg", dmg)
            if body.last_react:
                reacts.append(body.last_react)
            # an element's extra harm (an incendiary round's fire, a galvanic round's current)
            if spec and st.get("el") and rng.random() < st.get("elp", 0.0) and body.alive:
                E = WG.ELEMENTS.get(st["el"])
                if E:
                    ev2 = body.hit(part, st.get("eld", dmg * 0.4), E["dt"], attacker.get("id"), rng, armor=arm * 0.5, now=now, face=fface,
                                   u=fu, v=fv, shk=0.45 if E["dt"] == "shock" else None)
                    events += [e for e in ev2 if e not in events]
                    res["el"] = st["el"]
            if not body.alive:
                break
        main = max(reacts, key=lambda r: r.get("sev", 0)) if reacts else {"r": "flinch", "sev": 0.2}
        res.update({"hit": True, "part": hits[0][0], "parts": [h[0] for h in hits][:12], "dmg": round(total, 1), "events": events,
                    "armor": round(armor_for(target.get("outfit"), hits[0][0]), 2), "react": main.get("r"), "sev": main.get("sev", 0.3),
                    "u": hits[0][1], "v": hits[0][2], "face": hits[0][3]})
        return res


def _melee(res, w, d, st, spec, inst, attacker, target, skill, comp, st_a, ts, darkness, aim, aim_part, face, now, rng):
    """A blow struck at arm's length (or a prod's jab)."""
    # someone standing still and not on guard hardly slips a blow (their agility counts for little); a thrust at arm's
    # length - a prod, a knife, a spear, a baton's jab - is harder to slip than a wide swing
    still = not target.get("moving") and not target.get("defending")
    chance = 0.5 + skill * 0.35 + st_a.get("agility", 0.5) * 0.1 - ts.get("agility", 0.5) * (0.06 if still else 0.18)
    if spec and spec.get("a") in ("shockstick", "knife", "spear", "baton"):
        chance += 0.1
    if still:
        chance += 0.12
    if target.get("half"):
        chance += max(-0.1, min(0.18, (target["half"] - 0.3) * 0.5))       # (a cow is hard to miss, a rat is not)
    chance -= darkness * 0.25
    chance *= 0.8 + 0.2 * comp                            # (a blade or a prod asks less knowing than a gun does)
    if aim and aim.get("near") and target.get("vel") is not None:
        # somebody running from them: they have gone on a step by the time it gets there
        dx, dz = target["pos"][0] - attacker["pos"][0], target["pos"][2] - attacker["pos"][2]
        away = (target["vel"][0] * dx + target["vel"][2] * dz) / max(math.hypot(dx, dz), 0.2)
        chance -= max(0.0, min(0.3, (away - 1.2) * 0.11))
    if target.get("down"):
        chance = max(chance, 0.9)                             # (an animal on its side, kicking)
    if target.get("unconscious") or target.get("asleep"):
        chance = 0.98
    if target.get("defending"):
        chance -= 0.15 + ts.get("agility", 0.5) * 0.1
    # what they are doing about it (ai/melee.py guard): something in its way, a step out of it - or they never saw it coming
    G = target.get("guard") or {}
    if G.get("blind"):
        chance += 0.18
    chance = max(0.05, min(0.97, chance))
    cat, slp = G.get("catch", 0.0) * 0.8, G.get("slip", 0.0) * 0.7
    if aim and aim.get("sure"):
        chance, cat, slp = 2.0, 0.0, 0.0                      # (thrown, and it is there: ai/outofreach.py hurl)
    if G.get("gone"):
        res.update({"hit": False, "why": G["gone"]})          # (they are not where it was meant for any more)
        return res
    if rng.random() > chance * (1.0 - cat) * (1.0 - slp):
        r = rng.random() * (cat + slp + (1.0 - chance) * 0.6 + 1e-6)
        res.update({"hit": False, "why": "parried" if r < cat else "dodged" if r < cat + slp else "missed"})
        return res
    part = aim_part or (aim or {}).get("part")
    if aim and aim.get("part"):
        # somebody had drawn it back for that place: there, or close by. Or it is where the player's crosshair was: a prod's or a
        # blade's point goes where it is put on somebody who stands still, a swing nearly so - and wide of it is beside it, not
        # anywhere on them
        if aim.get("near"):
            keep = 0.5 + skill * 0.42
        else:
            keep = (0.88 if spec and spec.get("a") in ("shockstick", "knife", "baton", "spear") else 0.74) + skill * 0.2 + (0.12 if still else 0.0)
        if rng.random() > keep:
            from ..ai import melee as ML
            part, meant = ML.beside(part, rng), part
            if aim.get("only") and part not in aim["only"]:
                part = meant                              # (over a fence there is no landing below it: ai/outofreach.py)
    elif part is None or rng.random() > 0.35 + skill * 0.5:
        part = None
    if attacker.get("parts"):
        part = rng.choice(attacker["parts"])              # small things only reach legs and feet
    if part is None:
        if attacker.get("height") and target.get("height") and attacker["height"] < target["height"] * 0.7:
            part = part_at(rng, rng.uniform(0.2, 0.62))   # a child, someone short: the body, the arms, the legs
        else:
            part = _random_part(rng)
    if G.get("arms") and part in ("head", "neck", "chest", "abdomen", "l_upper_arm", "r_upper_arm") and face != 1 and rng.random() < G["arms"]:
        # an arm up in front of it: that is what it lands on
        from ..ai import melee as ML
        part = ML.warded(rng, G.get("low"))
        res["warded"] = True
        aim = None
    dmg = w["dmg"] * attacker.get("dmg_scale", 1.0)
    dmg *= 0.65 + st_a.get("strength", 0.5) * 0.7
    dmg *= rng.uniform(0.8, 1.2) * (1.0 + skill * 0.25)
    dt = w["type"]
    shk = None
    if spec and spec.get("a") == "shockstick":
        # the prod: a charge of its battery through them - or, flat, a poke with a stick
        loaded = int(inst.get("ld", 0) or 0) if inst is not None else 0
        if loaded > 0:
            inst["ld"] = loaded - 1
            shk = st.get("shk", 0.5) * (0.85 + 0.3 * comp)
            res["charge"] = inst["ld"]
        else:
            dt = "blunt"
            dmg = 1.0
            res["flat"] = True
    if dt == "shock" and shk is None:
        shk = st.get("shk", 0.5)
    body = target["body"]
    fu = (aim or {}).get("u") if aim and aim.get("part") == part else None
    fv = (aim or {}).get("v") if aim and aim.get("part") == part else None
    at = fu is not None
    if fu is None or fv is None:
        fu, fv = round(rng.uniform(0.25, 0.75), 3), round(rng.uniform(0.2, 0.8), 3)      # (the mark, and where it is seen to land: one place)
    if at:
        face = (aim or {}).get("face", face)
    part, fv = faced(target, part, face, fv)
    res["face"] = face
    arm = armor_for(target.get("outfit"), part)
    if target.get("cover"):
        arm = min(0.94, arm + (1.0 - arm) * target["cover"](attacker, part))
    ang = None
    if dt in ("whip", "cut", "chop"):
        ang = rng.uniform(0.2, 1.2) if rng.random() < 0.5 else rng.uniform(1.9, 2.9)   # the stroke's line across the skin
    ev = body.hit(part, dmg, dt, attacker.get("id"), rng, armor=arm, now=now, face=face,
                  u=fu, v=fv, ang=ang, shk=shk, bleed_k=st.get("bleed", 1.0), stun=st.get("stun", 0.0), pen=st.get("pen", 0.0))
    rr = body.last_react or {"r": "flinch", "sev": 0.3}
    res.update({"hit": True, "part": part, "dmg": round(rr.get("dmg", dmg), 1), "events": ev, "armor": round(arm, 2), "dt": dt,
                "react": rr.get("r"), "sev": rr.get("sev", 0.3), "shk": round(shk, 2) if shk else None, "u": fu, "v": fv})
    # a chain-arc prod: the current jumps (handled by the caller, who knows who stands near)
    if spec and st.get("arc") and dt == "shock":
        res["arc"] = int(st["arc"])
    return res


def describe(res, a_name, t_name):
    if not res.get("hit"):
        why = res.get("why")
        if why == "parried":
            return "%s catches %s's blow." % (t_name, a_name)
        if why == "dodged":
            return "%s steps out of %s's reach." % (t_name, a_name)
        return "%s %s %s." % (a_name, "misses" if why in ("missed", "wide", "short") else "can't reach", t_name)
    part = res["part"].replace("l_", "left ").replace("r_", "right ").replace("_", " ")
    ev = res.get("events", [])
    dt = res.get("dt")
    verb = {"shock": "shocks", "whip": "lashes", "bullet_lo": "shoots", "bullet_hi": "shoots", "pellet": "blasts", "kinetic": "shoots",
            "plasma": "burns", "burn": "burns", "cut": "slashes", "chop": "hacks", "pierce": "stabs", "blunt": "strikes", "fist": "punches",
            "cryo": "freezes", "toxin": "sears", "neural": "lashes"}.get(dt, "hits")
    inside = AN.tells(ev)                                  # (the worst of what it met in there)
    extra = " " + inside if inside else ""
    if any(e.startswith("fracture") for e in ev) and inside not in ("The jaw is broken.", "The skull cracks."):
        extra += " Bone cracks!"
    if "drop" in ev:
        extra += " %s's hand flies open." % t_name
    if "knockdown" in ev:
        extra += " %s goes down." % t_name
    if "death" in ev:
        extra += " %s collapses, lifeless." % t_name
    elif "knockout" in ev:
        extra += " %s is knocked out cold." % t_name
    elif "bleeding" in ev and dt not in ("whip",):
        extra += " Blood flows."
    how = {"kick": "kicks %s in", "shove": "shoves %s in", "butt": "drives the butt of a gun into %s,", "ram": "rams a gun into %s,", "maul": "beats %s with a gun, on"}.get(res.get("how"))
    if res.get("how") == "throw":
        return "%s hits %s in the %s with %s (%s).%s" % (a_name, t_name, part, res.get("weapon", "a stone"), res.get("dmg"), extra)
    if how or (dt == "fist" and not res.get("wdesc")):
        return "%s %s the %s (%s).%s" % (a_name, (how or "punches %s in") % t_name, part, res.get("dmg"), extra)
    if res.get("flat"):
        return "%s pokes %s with a dead %s." % (a_name, t_name, res.get("weapon", "prod"))
    if res.get("pellets", 1) > 1:
        return "%s %s %s with %s - %d hits (%s).%s" % (a_name, verb, t_name, res.get("weapon", "a weapon"), res["pellets"], res.get("dmg"), extra)
    return "%s %s %s in the %s with %s (%s).%s" % (a_name, verb, t_name, part, res.get("weapon", "a weapon"), res.get("dmg"), extra)
