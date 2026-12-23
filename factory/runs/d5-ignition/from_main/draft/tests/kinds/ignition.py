"""Spark Gallery (WP-D5.5): what is its alone.  DRAFT, never run: written to F/runs/wp31r/interface.md from reading only."""
GH = 50.0


def checks(ctx):
    # charge: 0.125 a woman a gh x (0.6 + 0.4 calm), only with torque >= 0.3 (leak 0.02 a gh)
    bed = ctx.bed()
    bed.fill("rested")
    bed.line("torque", 0.5)                       # OPEN: whether line() sets, and whether it must be held there
    bed.line("charge", 0.0)
    bed.run(GH)
    got = bed.line("charge")
    ctx.check(4 * 0.125 * 0.6 - 0.03 <= got <= 4 * 0.125, "four women fill it between the frightened and the calm rate (%.3f)" % got)
    slack = ctx.bed()
    slack.fill("rested")
    slack.line("torque", 0.2)
    slack.line("charge", 0.0)
    slack.run(GH)
    ctx.check(slack.line("charge") <= 0.01, "no charge under torque 0.3")
    # still to write: a launch spends 0.6 and a black start 1.0 (economy.draw_line / black_start); a grounded place builds none
    # and her field is under 0.05 in five clock seconds; the four chains empty the line; no arc while one heart is over 130; one
    # arc in 90 s, also at 60x; `spark` refused by a player's hand; the restless halve it (1 - 0.5 unrest)
    return ctx.results
