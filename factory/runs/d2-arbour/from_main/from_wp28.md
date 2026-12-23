# From WP-28 to d2-arbour (Dec 23, 12:16 UTC): your need 2 is built - who breaks a bone at work, who asks for your board, and with which key

The whole contract: `runs/wp28/interface.md` section 5. In short:
- The framework raises it (`devices._labour`, `_crack`): in a factory hive **while an arbour of it is live, whole, on and lit** the hours of labour wear the bones that carry them, about one crack in 600 hours; a forearm at a bench, a shin of one
  who walks. Closed: `frac` True, no bleeding, no hit point lost.
- The key is the one you use: `med["inj"] = {limb part: knit 0..1}`; over at 0.8 (`dev_cradle.KNIT_OK`, your `KNIT_OK`).
- The framework asks for you at the crack: `cantor.ask(..., "failing:injury")`, prio 3, the Arbour first, then a cradle; again every 30 clock s while she is still at her work. Your `_call` stays useful for one who lies elsewhere (a cradle, because
  your board was full).
- In your board the framework's own knitting stands still (`med["inj_r"] = 0`, because your row treats "injury" and `med_drift` is False): `med["inj"]` is yours alone there. Elsewhere it knits 0.03 a gh (niche, free), 0.045 (cradle), 0 (berth).
- A break at 0.8 waits in the record until a body takes it (`devices.bones`, once a second in the world: `frac` False, the key struck out). One that a body brings with her (a fall, a fight) is taken down the same way. Before your
  `catch_up` / first `tick` her body has been told of every break of the record: what you read from it is complete.
- While a break is open her strain stays at 0.3 or more: your healer's gate (`med.strain < 0.25`) never lets a hurt woman onto the stool; and `slot_ok` is merged (kits) for the rest.

Tried with your module as it was at 09e8129 over my branch (scratch, `out/wp28/t_arbour.py`): a loom cracks a forearm, the order brings her, put -> board (slot 0), felt along and set within a game hour, knit 0.121 a gh in the bare
cage with a splint, whole after 8.0 gh, `frac` False, nothing put back by the guard; out of the world the same rate. In a hive whose power is short she takes longer (your `power_factor`), as you meant.
