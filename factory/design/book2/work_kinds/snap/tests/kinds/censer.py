"""The Lull Censer (WP-D5.1): what is the Censer's alone (plan.md 4.4; docs/hollow-kinds/censer.md).

The women here stand loose under it, as the ward's do in their niches: their bodies are ticked by the bench itself (life).
"""
import json
import math

from sentient.hollow import dev_censer as DC
from sentient.hollow import devices as D
from sentient.hollow import economy as ECO

GH, DAY = 50.0, 1200.0
QUIET = dict(fear=0.0, anxiety=0.0, anger=0.0)
WILD = dict(fear=1.0, anxiety=1.0, anger=0.6)


def under(bed, who="rested", r=3.0, turn=0.0, **over):
    """A captive in the world, r metres from under the hanging body, on the floor of the gallery."""
    her = bed.woman(who, **over)
    c = bed.k.gills(bed.dev)
    her.n.pos = [c[0] + r * math.cos(turn), c[1] - 3.0, c[2] + r * math.sin(turn)]
    return her


def life(bed, secs, step=1.0, hold=None):
    """The clock on: the Censer's work and the bodies under it (hold: feelings kept at these values, a ward that stays loud)."""
    n = int(round(secs / step))
    for _ in range(n):
        for h in bed.women.values():
            if h.n is None:
                continue
            if hold:
                h.set(**hold)
            h.n.body.tick(step, {"temp_c": 20.0, "exertion": 0.0, "warmth": 0.4})
        bed.far(step)


def breaths(bed):
    return bed.k.look(bed.dev)["n"]


def loud(bed, v=1.0):
    """A ward whose own tines read v: a Shelf Ward's st.dq in this hall."""
    bed.H.devices.index_hive(bed.hive)
    d = next((x for x in bed.hive["devices"].values() if x["id"] == "ward"), None)
    if d is None:
        a = bed.dev["a"]
        d = bed.hive["devices"]["ward"] = {"id": "ward", "kind": "shelfward", "a": [a[0], a[1], a[2] + 9], "hall": bed.dev["hall"], "deck": 1,
                                           "slots": 0, "occ": [], "st": {}, "proc": {}, "on": True}
    d["st"]["dq"] = v
    return d


def checks(ctx):
    k = ctx.k
    # -- quiet: it hangs and swings and does nothing
    bed = ctx.bed()
    calm = [under(bed, r=1 + i, turn=i, **QUIET) for i in range(3)]
    life(bed, 300)
    ctx.check(breaths(bed) == 0 and bed.dev["st"]["hz"] == 0.0 and all(h.body.sedation == 0 for h in calm),
              "a quiet ward is let be: no breath, no haze, nobody drowsy in 300 s")

    # -- the wave's scenario (C6): a ward's unrest answered by a breath
    bed = ctx.bed()
    ward = [under(bed, r=1 + i, turn=i, **WILD) for i in range(4)]
    t = 0
    while breaths(bed) == 0 and t < 120:
        life(bed, 1, hold=WILD)
        t += 1
    ctx.check(30 <= t <= 70, "four frantic women wake the tines, and %d s later it breathes (a lag, then 30 s of listening)" % t)
    peak = bed.dev["st"]["dq"]
    ctx.check(len([f for f in bed.fx("hollow_haze") if f.get("on") == 1]) == 1, "the browsers are told of the breath, once")
    ctx.near("a breath burns a quarter of a resin (of %d breaths in the glass)" % DC.FIRST, bed.k.look(bed.dev)["doses"], DC.FIRST - 1, tol=0)
    life(bed, 100, hold=dict(anxiety=1.0, anger=0.6))
    ctx.check(bed.dev["st"]["dq"] < 0.62 * peak, "under the haze the tines quieten: %.2f to %.2f" % (peak, bed.dev["st"]["dq"]))
    seds = [h.body.sedation for h in ward]
    ctx.check(all(0.30 <= s <= 0.35 for s in seds), "everyone near is drowsy, never past 0.35: %s" % ", ".join("%.2f" % s for s in seds))
    ctx.check(all(h.body.consciousness >= 0.6 for h in ward), "and awake: consciousness %.2f at the least" % min(h.body.consciousness for h in ward))
    ctx.check(all(h.feel("fear") <= 0.72 for h in ward), "their fear is dulled to %.2f of 1.0 (x 0.7)" % max(h.feel("fear") for h in ward))
    rec = {}
    k.amb(bed.H, bed.hive, bed.dev, rec, bed.now)
    ctx.check(rec["haze"] == [bed.dev["hall"]], "the deck's record says which hall lies under it: %s" % rec["haze"])
    ctx.check(k.eco_units(bed.hive, bed.dev, "calm", ()) == 1.0 and k.eco_units(bed.hive, bed.dev, "resin", ()) == 0.0,
              "it makes calm while it breathes, and the settle draws no resin for it")
    life(bed, 300, hold=QUIET)
    ctx.check(bed.dev["st"]["hz"] < 0.05 and all(h.body.sedation < 0.02 for h in ward), "five minutes later the air and their heads are clear")
    k.amb(bed.H, bed.hive, bed.dev, rec, bed.now)
    ctx.check(rec["haze"] == [] and k.eco_units(bed.hive, bed.dev, "calm", ()) == 0.0, "and the hall is off the record, the calm with it")

    # -- the lens is lent, not kept: her fear comes back when the haze goes, however it goes
    for how in ("thins", "purged", "walks", "carried"):
        bed = ctx.bed()
        loud(bed)
        her = under(bed, fear=1.0, anxiety=0.0, anger=0.0)
        life(bed, 110)
        dull, asleep = her.feel("fear"), her.body.sedation
        if how == "purged":
            bed.act("purge")
        elif how == "walks":
            her.n.pos[0] += 40.0
        elif how == "carried":                     # (one long step under it, and then out: the drowse does not last for days)
            bed.far(1200, 1)
            lasts = max(e[2] for e in her.body.effects if len(e) > 3) if any(len(e) > 3 for e in her.body.effects) else 0.0
            ctx.check(lasts <= DC.LAST_S, "after a step of a whole day what is left of the drowse lasts %.0f s at the most" % DC.LAST_S)
            her.n.pos[0] += 40.0
        if how == "thins":
            loud(bed, 0.0)
        life(bed, 90 if how != "thins" else 260)
        ctx.check(0.69 <= dull <= 0.72 and asleep > 0.3 and her.body.sedation == 0.0 and abs(her.feel("fear") - 1.0) < 0.001,
                  "%s: %.2f of her fear in the haze, %.3f of it back after, and nothing of the drowse"
                  % ({"thins": "the breath over", "purged": "the haze purged", "walks": "she walked out",
                      "carried": "a day skipped, then out"}[how], dull, her.feel("fear")))
    bed = ctx.bed()
    loud(bed)
    her, lows = under(bed, fear=0.8, anxiety=0.0, anger=0.0), []
    while breaths(bed) < 6 and len(lows) < 6:
        n0 = breaths(bed)
        for _ in range(500):
            life(bed, 1)
            if breaths(bed) > n0:
                break
        life(bed, 60)
        lows.append(round(her.feel("fear"), 3))
        bed.act("purge")
    life(bed, 60)
    ctx.check(len(lows) == 6 and all(0.55 <= x <= 0.58 for x in lows) and abs(her.feel("fear") - 0.8) < 0.001,
              "six breaths, each purged: %s of her 0.8 in each, and 0.8 after the last - it does not add up" % ", ".join("%.2f" % x for x in lows))
    # ... also for one who is out of the world when it goes (the player walked off), however long, however often
    bed = ctx.bed()
    loud(bed)
    her, act, lows, backs, drowse = under(bed, fear=0.9, anxiety=0.0, anger=0.0), bed.H.s.npcs.active, [], [], []
    for gone in (30, 90, 400, 3000):
        n0 = breaths(bed)
        for _ in range(1500):
            bed.far(1)
            if breaths(bed) > n0:
                break
        bed.far(60, 60)
        lows.append(her.feel("fear"))
        loud(bed, 0.0)
        n = act.pop(her.nid)
        bed.far(gone, max(1, gone // 40))
        bed.dev["proc"] = json.loads(json.dumps(bed.dev["proc"]))      # (saved and loaded while she is away)
        n.mind.emotions["fear"] = round(n.mind.emotions["fear"], 3)    # (as her record keeps it)
        n.pos[0] += 40.0                                               # (she comes back in another hall)
        act[her.nid] = n
        bed.far(1)
        drowse.append(max([e[1] for e in n.body.effects if len(e) > 3] or [0.0]))
        bed.far(90, 90)
        backs.append(her.feel("fear"))
        n.pos[0] -= 40.0
        bed.far(300, 100)
        loud(bed)
    ctx.check(all(0.62 <= x <= 0.65 for x in lows) and all(abs(x - 0.9) < 0.003 for x in backs),
              "out of the world in mid-breath for 30 to 3000 s: %s of her 0.9 in the haze, %s once she is back"
              % (", ".join("%.2f" % x for x in lows), ", ".join("%.3f" % x for x in backs)))
    ctx.check(all(x < 0.001 for x in drowse[1:]), "and no drowse comes back with her after a minute and a half (%s)" % drowse)
    act.pop(her.nid)
    bed.dev["proc"]["eyes"] = {her.nid: [0.9, 0.63, 1.0, bed.now], "nobody": [0.9, 0.63, 1.0, bed.now]}
    bed.far(400, 10)
    kept = sorted(bed.dev["proc"]["eyes"])
    bed.H.s.npcs.index[her.nid]["alive"] = False
    bed.far(1)
    ctx.check(kept == [her.nid] and not bed.dev["proc"]["eyes"], "what she felt is kept while she lives, and nothing is kept of the dead or the forgotten")
    bed = ctx.bed()
    loud(bed)
    her = under(bed, fear=1.0, anxiety=0.0, anger=0.0)
    life(bed, 100)
    her.set(fear=her.feel("fear") * 0.5)           # (a neighbour calms her by half, in the haze)
    life(bed, 1)
    bed.act("purge")
    life(bed, 60)
    ctx.near("what calmed her in the haze stays done", her.feel("fear"), 0.5, tol=0.01)
    ctx.check(k.bare(0.5, 0.35, 0.35) == 0.5 and k.bare(0.5, 0.35, 1.0) == 1.0 and 0.5 < k.bare(0.5, 0.35, 0.45) < 0.6,
              "a fright in the haze counts as it would have outside it")

    # -- in the ledger: calm on its deck breath by breath, no resin by the hour, and a target its vaults can hold
    bed = ctx.bed()
    ctx.check(ctx.sp["eats"]["resin"] == 0.0 and ECO._targets(bed.hive, {})["resin"] <= ECO.caps(bed.hive)["resin"],
              "a breath's resin is the refill's: the hive's target for it (%.0f) fits its vaults (%.0f)"
              % (ECO._targets(bed.hive, {})["resin"], ECO.caps(bed.hive)["resin"]))
    loud(bed)
    calm0 = bed.line("calm")
    bed.run(140, until=lambda b: breaths(b) > 0)
    bed.run(100)
    ctx.near("the deck's calm at the end of a breath", bed.line("calm"), 0.3, tol=0.04)
    loud(bed, 0.0)
    bed.run(400)
    ctx.check(bed.line("calm") < 0.02, "and none once it is over (%.3f; %.3f before it)" % (bed.line("calm"), calm0))

    # -- one frantic woman is enough, and its edge
    bed = ctx.bed()
    one, far_off = under(bed, r=3, **WILD), under(bed, r=DC.REACH_R + 0.5, **QUIET)
    edge = under(bed, r=9.5, turn=2.0, **QUIET)
    life(bed, 120, hold=None)
    one.set(**WILD)
    life(bed, 100)
    ctx.check(breaths(bed) == 1, "one frantic woman by herself brings a breath")
    ctx.check(0 < edge.body.sedation < one.body.sedation and far_off.body.sedation == 0,
              "thinner at its edge (%.2f, %.2f in the middle), nothing past 10 m" % (edge.body.sedation, one.body.sedation))

    # -- a damaged record is made again from what the machine shows
    bed = ctx.bed()
    one = under(bed, r=3, **QUIET)
    life(bed, 5)
    good = json.dumps(bed.dev["proc"])
    bad = []
    for junk in [{}, None, 7, {"doses": "x"}, {"doses": None, "times": None}, {"dq": float("nan")}, {"eyes": {"a": 3}}] + [
            dict(json.loads(good), **{key: "x"}) for key in json.loads(good)]:
        bed.dev["proc"] = junk
        try:
            bed.k.vals(bed.H, bed.hive, bed.dev, None, None, {})
            bed.far(1.0)
        except Exception as e:                     # noqa: BLE001 (told, not hidden)
            bad.append("%s: %r" % (str(junk)[:40], e))
        if not bed.k.sound(bed.dev["proc"]) or bed.k.look(bed.dev)["doses"] != 20:
            bad.append("%s: not whole again" % str(junk)[:40])
    ctx.check(not bad, "a damaged record is whole again at the next beat, its glass as full as it shows %s" % bad[:3])

    # -- six a day
    bed = ctx.bed()
    loud(bed)
    bed.far(DAY, 240)
    ctx.check(breaths(bed) <= 6 and breaths(bed) >= 5, "a ward that never quietens gets %d breaths in a day, never more than 6" % breaths(bed))
    pr = bed.k.look(bed.dev)
    pr["doses"] = 24
    ts = []
    for _ in range(300):
        n0 = breaths(bed)
        bed.far(20.0)
        if breaths(bed) > n0:
            ts.append(bed.k.look(bed.dev)["times"][-1])
            pr["doses"] = 24
    worst = max(sum(1 for y in ts if x <= y < x + DAY) for x in ts)
    ctx.check(worst <= 6 and len(ts) >= 20, "over five days (%d breaths) no game day anywhere holds more than %d" % (len(ts), worst))

    # -- one step of a day is 1200 steps of a second, whatever happens in it
    a, b = ctx.beds(2)
    for x in (a, b):
        loud(x, 0.83)
        x.away()
        x.unit("wright"), x.unit("keeper")
        x.eco["stock"]["resin"] = 5.0
        x.k.proc(x.dev).update(doses=6, braked=True)
    a.far(DAY, 1)
    b.far(DAY, 1200)
    pa, pb = a.k.look(a.dev), b.k.look(b.dev)
    ctx.check(pa["n"] == pb["n"] > 0 and pa["doses"] == pb["doses"] and all(abs(x - y) < 1.01 for x, y in zip(pa["times"], pb["times"])),
              "a day in one step and in 1200: %d and %d breaths, %d and %d left" % (pa["n"], pb["n"], pa["doses"], pb["doses"]))
    ctx.check(abs(pa["dq"] - pb["dq"]) < 0.01 and abs(pa["hz"] - pb["hz"]) < 0.01 and
              abs(a.eco["stock"]["resin"] - b.eco["stock"]["resin"]) < 1e-6 and a.eco["stock"]["resin"] < 5.0,
              "... the same tines, the same haze, the same resin poured by a Wright nobody sees")

    # -- whom it will not breathe on
    for what, over in (("faint", dict(blood_loss=0.45)), ("sedated", dict(sedation=0.4)), ("air", dict(spo2=90.0)), ("young", dict(age=17.0))):
        bed = ctx.bed()
        loud(bed)
        her = under(bed, **QUIET)
        if what == "faint":
            her.n.body.consciousness = 0.4
        elif what == "sedated":
            her.set(**over)
            her.n.body.tick(1.0, {})
        else:
            her.set(**over)
        bed.far(90, 90)
        n0 = breaths(bed)
        by_hand = bed.do("breathe") if bed.dev["st"]["dq"] >= 0.6 else None
        ctx.check(n0 == 0 and not by_hand and bed.panel().vals["gate"] == "held" and not any(len(e) > 3 for e in her.body.effects),
                  "no breath with someone under it who is %s - not by itself, not at a Keeper's pull - and the panel says who holds it back" % what)
        her.n.pos[0] += 40.0
        bed.far(40, 40)
        ctx.check(breaths(bed) == 1, "... and once she is out of its reach it breathes (%s)" % what)
        her.n.pos[0] -= 40.0
        bed.far(2, 2)
        ctx.check(k.look(bed.dev)["b0"] is None and not any(len(e) > 3 for e in her.body.effects),
                  "... and ends the breath the moment she is under it again, giving her none (%s)" % what)

    # -- never past 0.4 together
    bed = ctx.bed()
    loud(bed)
    her = under(bed, **QUIET)
    her.set(sedation=0.3)
    life(bed, 120)
    ctx.check(breaths(bed) == 1 and 0.3 <= her.body.sedation <= 0.4, "over another's sedation of 0.3 she never passes 0.4 (%.2f)" % her.body.sedation)

    # -- the player's hands: each verb, what it does and what it cannot
    bed = ctx.bed()
    loud(bed)
    her = under(bed, **WILD)
    ctx.check(not bed.act("purge").ok, "there is no haze to purge before a breath")
    bed.far(70, 70)
    ctx.check(breaths(bed) == 1 and bed.offers().get(("crack", None)) is None, "while it breathes the glass is not offered to crack")
    r = bed.act("purge")
    bed.far(20, 20)
    ctx.check(r.ok and bed.dev["st"]["hz"] < 0.03, "purge: the haze is gone in twenty seconds (%.3f)" % bed.dev["st"]["hz"])
    ctx.check(not any(len(e) > 3 for e in her.body.effects) or bed.k.look(bed.dev)["hz"] > DC.HZ_CLEAR, "... and nobody breathes any more of it")
    ctx.check(not bed.act("cap").ok, "the cap wants the swing braked first")
    ctx.check(bed.act("brake").ok and bed.dev["st"]["br"] % 1 == 0.5, "brake: the tile hangs the pendulum still")
    n0 = breaths(bed)
    bed.far(300, 300)
    ctx.check(breaths(bed) == n0, "braked, it does not breathe by itself, however loud the ward (300 s)")
    ctx.check(bed.do("breathe") and breaths(bed) == n0 + 1 and not k.look(bed.dev)["braked"], "a Keeper's pull does it, and lets the swing go")
    ctx.check(k.breathe(bed.H, bed.hive, bed.dev, by="p") is False and k.refill(bed.H, bed.hive, bed.dev, by="p") is False
              and k.restart(bed.H, bed.hive, bed.dev, by="p") is False, "the player's hand works none of the hive's levers")
    ctx.check(bed.act("brake").ok and bed.act("cap").ok and bed.dev["st"]["cap"] and not bed.dev["st"]["on"], "brake, then cap: stopped")
    ctx.check(k.look(bed.dev)["b0"] is None, "the cap ends the breath under it")
    bed.far(600, 60)
    ctx.check(breaths(bed) == n0 + 1 and not bed.do("breathe"), "capped, not even a Keeper gets a breath out of it")
    ctx.check(bed.do("restart") and not bed.dev["st"]["cap"] and bed.dev["st"]["on"], "a Wright draws the cap")
    bed.far(60, 60)
    ctx.check(breaths(bed) == n0 + 2, "and it breathes again")

    bed = ctx.bed()
    bed.eco["stock"]["resin"], bed.holds = 9.0, {}
    r = bed.act("crack")
    ctx.check(r.ok and bed.dev["st"]["ch"] == 0 and bed.dev["st"]["crack"] and abs(ECO.stock_of(bed.hive, "resin") - 3.0) < 1e-6,
              "crack: the glass is empty and six resin of the hive's nine are spoiled")
    loud(bed)
    bed.far(120, 120)
    ctx.check(breaths(bed) == 0 and bed.panel().vals["gate"] == "dry", "a dry censer cannot breathe")
    ctx.check(bed.do("refill") and not bed.dev["st"]["crack"] and k.look(bed.dev)["doses"] == 4 and abs(ECO.stock_of(bed.hive, "resin") - 2.0) < 1e-6,
              "a Wright seals it and pours one resin: four breaths")
    bed.far(60, 60)
    ctx.check(breaths(bed) == 1, "and the next breath comes")

    bed = ctx.bed()
    inv0 = sum(i.get("n", 1) for i in bed.H.s.player.inv.slots if i and i.get("k") == "hush_resin")
    r = bed.act("canister")
    got = sum(i.get("n", 1) for i in bed.H.s.player.inv.slots if i and i.get("k") == "hush_resin") - inv0
    ctx.check(r.ok and got == 4 and k.look(bed.dev)["doses"] == DC.FIRST - 16 and not (bed.dev.get("tray") or {}).get("resin"),
              "the canister: 4 hush resin in the pack, the sixteen breaths they are out of the glass (%d left)" % k.look(bed.dev)["doses"])
    ctx.check(not bed.act("canister").ok and "refill" in bed.open_chores(), "nothing left to take, and a Wright is called")

    # -- the dial: fewer breaths, never more
    bed = ctx.bed()
    loud(bed, 0.8)
    bed.act("dial", arg=["thr", 0.9])
    bed.far(300, 300)
    ctx.near("the threshold turned up", k.thr(bed.dev), 0.9, tol=1e-9)
    ctx.check(breaths(bed) == 0 and not bed.do("breathe"), "at 0.8 of unrest and a threshold of 0.9 it keeps its breath, and so does a Keeper")
    ctx.check(bed.dev["st"]["dq"] >= 0.6 and not bed.dev["proc"]["pull"], "and no Keeper is sent to the lever for nothing")
    k.retune(bed.H, bed.hive, bed.dev, bed.unit("wright"))
    bed.far(60, 60)
    ctx.check(k.thr(bed.dev) == 0.6 and breaths(bed) == 1, "a Wright's service turns it back, and it breathes")

    # -- the dark
    bed = ctx.bed()
    loud(bed)
    bed.band("shed", deck=1)
    bed.far(200, 200)
    ctx.check(breaths(bed) == 0 and bed.panel().vals["gate"] == "dark", "with its deck's power shed the ember is out and it cannot breathe")

    # -- the panel tells the truth
    bed = ctx.bed()
    ward = [under(bed, r=2 + i, turn=i, **dict(WILD, fear=1.0 - 0.2 * i)) for i in range(6)]
    bed.far(45, 45)
    v = bed.panel().vals
    names = [r["name"] for r in v["loud"]]
    ctx.check(len(names) == 4 and names[0] == bed.H.name_of(ward[0].nid), "the loudest four are named, the most frightened first")
    ctx.check(abs(v["disq"]["v"] - bed.dev["st"]["dq"]) < 0.02 and v["disq"]["m"][0]["v"] == 0.6, "the gauge is the tines', its mark the threshold")
    ctx.check(v["charge"] == k.look(bed.dev)["doses"], "the charge is the breaths in the glass")
    return ctx.results


def world(ctx, w):
    ctx.check(w.dev.get("hang") and w.dev["g"].get("h"), "it hangs over its gallery: %s" % (w.dev.get("hang"),))
    ctx.check(isinstance(w.dev["st"].get("dq"), (int, float)) and w.dev["st"]["br"] % 1 in (0, 0.5), "its tile is whole")
    ctx.check(D.KINDS["censer"].below(w.H, w.dev) is not None, "it knows who is under it")


def _unrest(bed, her, t):
    """A ward in an uproar: the tines wake, and it breathes (nobody has to be put in: it holds nobody)."""
    loud(bed)


def _empty(bed, her=None, t=0):
    """The glass run down to a breath or two: a Wright is wanted."""
    bed.k.proc(bed.dev).update(doses=2, low_t=bed.now)
    bed.far(1.0)


# (line:calm: it makes calm only while a breath lasts.  chore:breathe: a pull is refused unless its own tines read the ward's unrest,
#  so the ward must be loud - a gauge written over would leave the lever dead.)
REACH = {"hollow_haze": _unrest, "line:calm": _unrest, "verb:purge": _unrest, "chore:breathe": _unrest, "chore:refill": _empty}
