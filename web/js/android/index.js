// The androids of a running game: everything about them that is not a figure walking about (those are models, model.js, that
// entities.js makes as it makes anybody).  game.js makes one of these and calls it; loading this file is also what teaches
// HumanModel to make an android.
import './model.js';

export class Androids {
  constructor(game) { this.game = game; this.t = 0; }
  update(dt) { this.t += dt; }
  // what happens to them and with them, as the server tells it: {a: pickup | mount | kick | clonk | on | off | sever | spark | weld | press ...}
  onFx(m) { void m; }
  dispose() { this.game = null; }
}
