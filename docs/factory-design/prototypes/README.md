# Prototypes from the design work (reference only - not part of the game)

Scratch code the designers wrote while designing the factory, kept so it is not lost. Nothing here is imported by the
game or the tests; the real implementation goes into `sentient/` and `web/js/` wave by wave.

| folder | what it is |
|---|---|
| `sys/proto/` | the layout designer's prototype of generator v2: the three decks (`deck1.py`..`deck3.py`), the grid and the generator (`gen2.py`), walkability (`walk.py`), routing and compile measurements |
| `sys/eco_model.py` | the economy designer's balance model of the factory's resource flows |
| `sys/ctl_*.py` | the controls designer's generator and checker for every kind's control tables (`design/controls.json`) |
| `sys/client/proto/` | the client designer's pose prototypes (every kind's neutral pose, checked against the limits) |
| `harness/` | the framework mapper's worked example kind ("still") and its checks |
