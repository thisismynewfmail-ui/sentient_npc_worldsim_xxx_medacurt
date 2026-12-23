# d6-lexicon: what this package needs from others

## For everyone
* `logistics.take(hive, "hoard", n)` hands out the OLDEST things, which are the ones already sorted (the Masks' bait), never the front of the unsorted; `economy.stock_of(hive, "hoard")` is always 0 (the hoard is not in eco["stock"]): a
  chore's `needs: {"hoard": n}` can never be met; count it with `logistics.stock_items(hive, "hoard")`.

## Read in the code at f43b66c (each is a finding by reading; nothing has been run yet)
1. **No public way to lift the hoard's unsorted things, or to route one given thing.** `sentient/hollow/logistics.py`: `take` (873) pops oldest-first; `hoard_route` (619) starts at `eco["logi"]["sorted"]`. The Lexicon Well (and the Mind's-Eye
   Lathe's tools) take things in hand by identity (O-4). Proposed: `lift(hive, n, out)` (the oldest unsorted, by identity) and `route_items(hive, items, by)` (these very things through `_route_one`, a valuable kept in the hoard as sorted, a
   record in eco["stats"]["routed"]). Work-round in my module: `_hoard_pop` with index >= sorted; the thing laid back at `vault_q[sorted]` and `hoard_route(hive, n, by="lexicon")` called at once.
2. **Nothing lets study.lexicon decay** (economy_minds 2.8: 0.05 a game day) and nothing reads it: a Mask's slips x (1 - 0.6 lexicon), a lure's willingness + 0.1 x lexicon (`alien_actions.py` willingness, about 3153), nor the share she lied
   (`lexicon_lie`: slips x (1 + 0.6 lie)), nor the Cantor's `notes.lie` from "a Mask slipped in her town". My module writes `eco["study"]["lexicon"][town]` through `ECO.learn` and the lie share beside it. Owners: WP-23 (Masks), `kits` (decay).
3. **`stale:lexicon`** (`economy.py` `_stale`) lowers EVERY town by 0.08; the design (CONTROLS 4.1.10 "Salt the record") spoils the last game hour's words of HER town. My module keeps `proc.rec` = [town, amount this hour].
