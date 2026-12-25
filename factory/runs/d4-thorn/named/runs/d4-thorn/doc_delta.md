# Docs text for the integrator (d4-thorn; plan 4.6). No shared doc was edited.

- **Page**: `docs/hollow-kinds/thorn.md` (new). Link it from the list of kinds.
- **Tile state**: `st.line` (0/1) is added to the Thorn's stub keys: the line at her left elbow is in. The client draws it in and out.
- **Tile state, added in the repair**: `st.bough` (0 high, 1 coming, 2 tapped, 3 missed), `st.ch` (doses left, 0-4), `st.bind` 0-3 (latched, pinned, bound), `st.vi` 0-12.
- **Rates**: `serum` and `towndust` stand at `0.0`, "by the event", in the row (the stub had 1.0 serum and 0.25 dust an hour);
  what is made and eaten is booked by the event in `work()`.
- **Med record**: `med.dose` {t, peak, n, press, bar}, `med.titre`, `med.plasma`; the row names all three.
- **Colour**: the ember seams are `#ff5a1a` by default (cosmetic `ember`), not the hive's green, until a hue is chosen for the machine.
- **Cantor**: `med.plasma` with a rate above 0 makes the Thorn a draw kind: every stay counts as a draw and is given at least 24 hours.
- **Power**: the row's draw is one number (0.01). The design's 0.025 while pressing cannot be said in a row.
