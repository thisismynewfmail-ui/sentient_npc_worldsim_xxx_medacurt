# Machines that are somebody

Sixty-eight kinds of machine have an android's head in them: a barometer, a confessional, a switchboard, a still that draws a mind off in bottles. There are the three
that nobody is in, too: the press, the assembly cradle, the desk. This page is about how they are built and how what they do is **seen**; what each is for and what it does with
the mind in it is in [androids.md](androids.md).

## An operation

Every button is an operation that takes as long as it takes (`sentient/androids/ops.py`, `TIMES`: how long, when it comes to it, how many ways it has).

1. `Ops.run(n, fn, call, ...)` runs `call()` at once: what is decided is decided, paid for and saved. But everything it would say, show, hand over or make a noise with is kept back.
2. Every browser near is told `andop`: which machine, whose head, which button, which of its ways (`v`), a seed, how long, when it comes to it (`at`), who asked, from where, and
   what comes of it (`x`: the text on the card, the looks of the new head).
3. The machine does it. At `at` the server lets out what was kept: the card is there when the stamp comes up, the copy opens its eyes when the last layer is on.

It is the same when somebody of the town uses one. With no browser connected there is no waiting.

Whoever pressed the button wants to see that, and not the window they pressed it in: the window steps aside when the machine begins (`Androids.onOp`; not for a dial or a key, which
are over before one has looked up), the world goes on, whoever stands by has something to say about it, and another E brings the window back.

## As a thing

In the pack, in the hand, on the ground a machine is itself, small (`web/js/android/pieces.js`): `posed(name)` stands it up with nobody in it, for its picture (`icons.js`);
`piece(name, size)` is the same as one shape without what is too small to be seen, made once for as many as there are (`itemmesh.js` asks for it).

## A machine

`web/js/android/dev/device.js`: a `Device` is a rig (`plant/rig.js`: joints, arms, rams, hoses, chains, lamps) with a head in it that is drawn by `entities.js` and moved by
the machine (`D.hd`, `D.hr`, and `D.hx`, what is to be seen in its face).

    DEV[kind] = { make(D), step(D, dt), ops: { fn(D, o, dt) }, light }

`make` builds it out of `parts.js` - a foot, a trunk of vertebrae, a yoke with screws at the neck, ribs that shut round it, a crown of needles, dials, bellows, reels - and
what only this one has. `step` is what goes on by itself: it breathes, it looks after whoever goes by, its hands find something to do. `ops[fn](D, o, dt)`
is a button, `o.t` seconds into it: `o.k(a, b)`, `o.bump(a, b)`, `o.v` which way, `o.r()` its dice, `o.x` what comes of it. No two runs are alike: besides `v` and the seed each has a pace of its
own that speeds up, hangs and catches up (`Op._pace`) without ever missing its moments.

Cloning a head (`copy`) is the longest: the old one is opened and read, and the new one is built next to it, plate by plate, in front of its eyes, until it looks back.

The modules: `mind.js`, `mind2.js` (what is in somebody), `trade.js` (what is sold), `town.js`, `town2.js` (streets, doors, roofs), `house.js`, `house2.js` (indoors, and the three
that are empty), `stands.js` (what a whole one stands in).

## Looking at them

    node tools/device_gallery.mjs                    every one of them, and any button of any of them, second by second
    python3 tests/test_devices.py                    every machine, every button, every way: it moves, it is over in time, nothing is NaN, no two runs are alike
    python3 tests/test_android_ops.py                the server's half: what is kept back, when it is let out
