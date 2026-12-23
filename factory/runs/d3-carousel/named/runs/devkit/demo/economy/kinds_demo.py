"""The demo's own economic checks: what a builder writes in tests/kinds/<key>.py (run by tests/test_hollow_kind.py).
`python3 -B run_demo.py own` runs them on the library of fp/wp31r (tests/kinds/__init__.py)."""


def checks(ctx):
    gh = ctx.GH
    # ---- the rates of the row, at nominal lines and full banks: the bed holds every multiplier at 1 - but never a line
    #      your kind makes itself (here heat: held by hand, or the bench warms its own hall to 0.84 only)
    bed = ctx.bed()
    bed.line("heat", 1.0)
    units = sum(0.7 + 0.3 * her.med["tone"] for her in bed.fill("rested"))
    bed.run(gh)
    ctx.near("cord a game hour", bed.gained("silk"), 0.5 * units)
    ctx.near("salt a game hour", bed.used("salt"), 0.1 * units)
    # ---- short of a line, of a stock, of power
    bed.line("torque", 0.2)
    s0 = bed.gained("silk")
    bed.run(gh)
    ctx.check(bed.gained("silk") - s0 < 1e-6, "torque under 0.3: no cord")
    bed.line("torque", 1.0)
    bed.band("dim")
    s0 = bed.gained("silk")
    bed.run(gh)
    ctx.near("DIM: the bank's share of the cord", bed.gained("silk") - s0, 0.5 * units * bed.bank() / 0.6)
    # ---- the reeds: a turn is cut where they give out, however long it is
    got = []
    for steps in (1, 1200):
        bed = ctx.bed(near=False)
        bed.fill("rested", out=True)
        bed.dev["proc"]["reed"] = 0.1
        bed.far(1200.0, steps)
        got.append(bed.gained("silk"))
        ctx.check(bed.open_chores() == ["string"], "no reeds left: `string` is open (%s)" % bed.open_chores())
    ctx.near("the last reeds wind 4 cords in one step", got[0], 4.0)
    ctx.near("... and in 1200", got[1], got[0], rel=0.001)
    bed.unit("wright")
    resin = bed.stock("resin")
    ctx.check(not bed.do("string", by="p") and bed.do("string") and bed.stock("resin") == resin - 1.0,
              "a Wright strings it for one resin; the player does not")
    # ---- halted, nobody is worse off anywhere in the hive
    bed = ctx.bed(others=ctx.CARE)
    bed.fill("rested")
    twin = bed.twin(halted=True)
    for b in (bed, twin):
        b.run(6 * gh, scale=10.0, hive="full")
    a, h = [sum(her.med["strain"] for her in b.women.values()) for b in (bed, twin)]
    ctx.check(h <= a + 1e-6, "halted for six game hours her strain is no higher: %.4f, running %.4f" % (h, a))
    return ctx.results
