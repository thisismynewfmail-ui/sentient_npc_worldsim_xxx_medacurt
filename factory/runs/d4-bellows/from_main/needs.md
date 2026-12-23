# d4-bellows: needs (first builder, 09:51 UTC Dec 23)

## For everyone
* `logistics.FLUIDS` (haem, ichor, gel) never ride in a tray: `logistics.put` ignores such a tray and `logistics.collect` answers None for it. A fluid kind with a `collect` chore needs its own chore fn.
* `ECO.sabotage(..., "stock_spoil:<fluid>:tray")` only zeroes the device's tray and never debits the bank: for a fluid kind the key does nothing by itself.

## Shared code (not fixed by me; both seen by reading, not reproduced by a run)
1. sentient/hollow/economy.py `sabotage`, the key `stock_spoil:<res>:tray`: for a fluid (ichor) the flasks at the device are a view of the bank, so back-flushing the Bellows' pump (CONTROLS 4.2.4: "the flasks burst") destroys nothing.
   Work-round in this package: `do_backflush` debits the crown's ml with the numeric form of the same key. Proposed fix: none needed if every fluid kind does the same.
