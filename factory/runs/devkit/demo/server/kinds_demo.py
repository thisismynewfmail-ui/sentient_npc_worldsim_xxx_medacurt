"""The Pulse Bench's own checks.  -> tests/kinds/<key>.py  (runs/wp31r/interface.md: ctx and its beds; the generic checks
U1-U9, U-E, U-W, U-C, U-M, G1-G5 are the runner's: here only what is this kind's alone)"""


def checks(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested", blood_loss=0.1)
    b0 = her.body.blood
    bed.run(14.0)
    ctx.near("ml of her blood in the loop after a quarter hour", bed.dev["proc"]["loop"][her.slot]["ml"], 40.0, tol=0.5)
    b1, out = her.body.blood, bed.let_out(her, "freed")
    ctx.near("ml back on her way out", her.n.body.blood - b1, 40.0, tol=0.5)
    ctx.check(out and her.n.body.blood >= b0, "freed: her blood no less than when she sat down")
    two = ctx.bed(mind=False)
    a, z = two.fill("rested")
    a.pin(fidget=1.0)
    two.run(50.0)
    ctx.near("salt of an hour, one of two fidgeting", two.gained("salt"), 0.5 * (0.65 + 1.0), rel=0.03)
    return ctx.results
