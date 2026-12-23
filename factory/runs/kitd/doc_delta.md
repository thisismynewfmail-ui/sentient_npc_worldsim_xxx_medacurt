# doc_delta: kitd (for docs/hollow.md, the section on writing a device kind; docs/protocol.md: nothing new)

- **One life, near and far.** Her index entry keeps the clock time up to which her place has worked her (`taken.clk`) and which world did it (`taken.inw`). When she comes into the world the rest is worked by the kind's `bg`, then `catch_up` takes body and med over; an absence of any length counts, and blood given back out of the world is in her body on her return.
- **Doors.** Every way into a device asks `hollow.takeable`; the refusal's code is "not one it takes".
- **Whose place.** Optional hook `Kind.slot_ok(hive, dev, slot, sm)`: False keeps a place from her. Asked wherever a free place is looked for, and by the plan with `sm` None.
- **The crown** comes off on every way out except a transfer and a death, and the hive's log says why.
- **Looks.** `dev["cfg"]` carries the declared colours from the start (gen-2 kinds).
- **A kind that does not load** stands as a dead husk; **a row that is wrong** stands as a stub, "IS LEFT OUT" in the log. Neither is built, neither stops the others.
- **A save may hold junk**: `heal_device` (at `index_hive`) and `heal_hold` (first touch, release) make the framework's fields whole.
- **Rules.** New path `world` (1 or 0). `dev.p.<dial>` reads the dial as set, else the hive's setting. A rule true of a new machine only because a `dev.proc` key is missing is refused.
- **Refused at registration:** a touch outside `kindspec.TOUCHABLE`; an aptitude outside `kindspec.APT_NAMES` / `APT_PREFIX`; a dial the table lacks; a live kind with `cap_vol`, no `cap_h` and no `session_s`.
- **Order at a session's end:** the last `tick`, then `session_done`, then `ease`.
- **A held body** steps `BODY_STEP` (10 clock s) at most.
- `background.forget(hid=None)` lets go of what is kept in memory of a hive; the manager calls it at a world's unload.
