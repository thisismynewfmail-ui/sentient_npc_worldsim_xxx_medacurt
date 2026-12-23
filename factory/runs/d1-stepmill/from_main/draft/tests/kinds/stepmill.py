# FIRST DRAFT, NEVER RUN (interface: runs/wp31r/interface.md).
"""The Endless Stair's own checks: torque by climber, the stall that stops itself, the trap rule, the jam's cascade, the crown."""


def checks(ctx):
    bed = ctx.bed()
    hers = bed.fill("rested")
    bed.run(120, 1)
    full = bed.rate().get("torque", 0.0)
    ctx.near("six rested climbers: 0.15 each x tone x grip", full, sum(0.15 * (0.7 + 0.3 * h.med.get("tone", 0.8)) for h in hers), 0.05, 0.02)
    # a stall stops by itself at energy 0.08, the others climb on
    hers[2].body.energy = 0.07
    bed.run(5, 1)
    st = bed.tile()["st"]
    ctx.check(st["stall"] == 1 << 2 and st["w"] > 0, "at strength 0.08 her stall stops and the drum turns on")
    # the trap rule: jam refused with climbers on, offered on the empty drum
    ctx.check("jam" not in bed.offers(None), "I-TRAP: the drum cannot be jammed with anyone on it")
    # the crown comes off on every way out
    for way in ("panel", "freed", "rescued", "transfer", "dark", "broken", "floor", "bound", "record"):
        b2 = ctx.bed()
        her = b2.put("rested")
        b2.run(10, 1)
        b2.let_out(her, way)
        ctx.check(not (her.n.d if her.n is not None else {}).get("crown"), "the crown is off after: " + way)
    # empty, then jammed: the torque falls, belts stop below 0.3
    b3 = ctx.bed(nominal=True)
    b3.run(30, 1)
    ctx.check(b3.act("jam", None, None).ok, "the empty drum can be jammed")
    b3.run(120, 1)
    ctx.check(b3.tile()["st"]["jam"] and b3.tile()["st"]["w"] == 0, "jammed: it stands still")
    return ctx.results
