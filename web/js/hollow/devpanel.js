// The device panel (docs/hollow.md "The device panel"): placeholder until the panel module is written.
import { panel } from '../util.js';
export function devicePanel(game, m) {
  const el = panel(m.label || 'Device', { id: 'hdev-panel', icon: 'info' });
  return { kind: 'hdev', el, samePos: (p) => p && m.pos && p[0] === m.pos[0] && p[1] === m.pos[1] && p[2] === m.pos[2],
           refresh(mm) { m = mm; }, onState() {}, dispose() {} };
}
