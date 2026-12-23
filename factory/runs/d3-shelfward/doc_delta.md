# doc_delta - d3-shelfward (for the closers; nothing shared was edited)

**docs/hollow.md / README, the kinds list.** Shelf Ward Tier (`shelfward`, block 487, wave D3): built and live. Page: docs/hollow-kinds/shelfward.md.

**The one-paragraph entry.** Ten niches behind sprung grilles, where the hive keeps the women it is not using. Their own steps wind the mainspring that holds the grilles when the power fails; women who
learn this can lie still together and let it run down. Knocking and song, a knotted thread passed hand to hand, bowls in the dark.

**Tile state (`tile.st`).** `g` (10 bits, open grilles), `w`, `sp` (1 gel, 2 water), `lamp`, `dq`, `bled`, `jam` (10 bits), `clue` ({"grille": [three glyphs]}, written by the panel engine). No key beyond the stub's.

**Process and hold keys (server only).** `proc`: up, owe, dark, dark_t, lift_t, lift_s, bowl_t, call_t, call, bell_t, din, mia, temp, carried, sp_until, hungry, thread, housing, bar_t, ck, log_*, need_*. `ahold`: tread, din, calm, seen, hall, paced, heard, quick, wise, vm, knk.
`snap` adds `th` (the thread is in her niche).

**Release reasons.** `power`: the springs are spent in the dark, all ten go free.

**Changed against the design texts.**
- controls.md 4.1.3: one key bar a tier, not ten locks, until the panel engine keeps a lock per place (kits). A `prise` verb is new (the release that needs no glyphs). "Jam a grille open" is a device verb and takes the first empty niche.
- client_arch.md 6.3: the treadles do not dip; the ratchet in the mainspring twitches with the number of women walking instead. Niches are 2 m apart (the generator), height at most 1.95 m (the catwalk above).
- economy_minds.md: the `water` chore needs no stock; the feed tendon stops in the dark, which is when the `bowl` chore opens.

## Repair round, Dec 23: what replaces the lines above
- **One lock a niche**: the tumblers (three glyphs, over that niche) raise that one grille for 36 s, and it has new glyphs when it is down. (Was: one key bar a tier.)
- `proc` gains `ev` (each thing that happens on the tier: a running count, when, whose niche), `slack` (the ratchet runs back), `gel_until`; the stamps lift_t, bowl_t, call_t, dark_t are no longer how a woman hears of it. `ahold.seen` is a dict of counts, one a word.
- Release reason `escape`: set down behind a jammed grille with no sound niche left, she walks out.
- 18 C also in the dark. *Open the spouts*: gel and water, four game hours.
- `cfg.hue` is drawn: lamp slits, niche embers, the beacons.
- Client: `BAR_X`, `BAR_Z`, `SPOUT`, `BASIN` exported; service rows water, bowl, crank, service; put, take and round are watched.
