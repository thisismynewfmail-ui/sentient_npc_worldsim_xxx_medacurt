// The Hollow in the browser (docs/hollow.md): one hub the game creates, owning every part of the alien faction's look -
// the devices drawn from their `hdev` tiles (devices.js), the device panel (devpanel.js), the harrow-ship and its beam
// (ufo.js), tow tethers, feed tubes, crown cables and memory needles on the chain physics (tether.js), and the effects and
// sounds (fx.js).  The true form of an alien and the device poses are person.js's (alien.js, poses.js).
//
// game.js calls: update(dt, camera) every frame after the people are posed, onDeviceState(m) for 'hdev_state',
// openPanel(m) for 'hdev_open', closePanel(m) for 'hdev_close', rejoin() after a reconnect, onFx(m) for every 'hollow_*'
// fx, onMsg(m) for 'hollow' messages, dispose() on stop.
// Every part runs in its own try/catch: one failing never stops the frame or the others.
import { DeviceVisuals } from './devices.js';
import { devicePanel } from './devpanel.js';
import { UfoView } from './ufo.js';
import { Tethers } from './tether.js';
import { HollowFx } from './fx.js';

export class Hollow {
  constructor(game) {
    this.game = game;
    this._errs = new Set();
    this.devices = this._make(() => new DeviceVisuals(game, this));
    this.ufos = this._make(() => new UfoView(game, this));
    this.tethers = this._make(() => new Tethers(game, this));
    this.fx = this._make(() => new HollowFx(game, this));
    this.parts = [this.devices, this.ufos, this.tethers, this.fx].filter(Boolean);
  }

  _make(fn) {
    try { return fn(); } catch (e) { this._fail('build', e); return null; }
  }

  _fail(where, e) {
    const k = where + ':' + (e && e.message);
    if (this._errs.has(k) || this._errs.size > 40) return;
    this._errs.add(k);
    console.warn('hollow ' + where + ':', e);
  }

  update(dt, camera) {
    for (const p of this.parts) {
      if (!p.update) continue;
      try { p.update(dt, camera); } catch (e) { this._fail('update ' + (p.constructor && p.constructor.name), e); }
    }
  }

  onDeviceState(m) {
    try { if (this.devices && this.devices.onState) this.devices.onState(m); } catch (e) { this._fail('state', e); }
    try {
      const w = this.game.ui.find('hdev');
      if (w && w.obj && w.obj.onState) w.obj.onState(m);
    } catch (e) { this._fail('panel state', e); }
  }

  // game.js (the capsule key): the device at a cell as this browser knows it, or null (the DeviceVisuals' own map)
  deviceAt(x, y, z) {
    try { return this.devices && this.devices.devAt ? this.devices.devAt(x, y, z) : null; }
    catch (e) { this._fail('device at', e); return null; }
  }

  openPanel(m) {
    try {
      const w = this.game.ui.find('hdev');
      if (w && w.obj && w.obj.samePos && w.obj.samePos(m.pos)) w.obj.refresh(m);
      else this.game.openWin(devicePanel(this.game, m), { sticky: true, dim: false });
    } catch (e) { this._fail('panel', e); }
  }

  // the connection came back (game.js joins again): the server takes a device's actions only from the panel it last sent
  // this connection, so an open panel asks for itself again - its actions are offered anew (docs/hollow.md "The safety layer").
  // `reopen`: the server takes it from as far as a panel stays open (9 m, not the 7 m an opening needs) - or, farther, answers
  // hdev_close, and the panel closes (closePanel) rather than stay on screen taking clicks the server refuses
  rejoin() {
    try {
      const w = this.game.ui.find('hdev');
      if (w && w.obj && !w.obj.closed && Array.isArray(w.obj.pos)) this.game.link.send({ t: 'hdev_open', pos: w.obj.pos.slice(), reopen: true });
    } catch (e) { this._fail('rejoin', e); }
  }

  // hdev_close from the server: the panel of that device is no longer open there (too far, the device gone, a reopen
  // refused) - nothing in it would be taken, so it closes here too
  closePanel(m) {
    try {
      const w = this.game.ui.find('hdev');
      if (w && w.obj && !w.obj.closed && (!m || !m.pos || (w.obj.samePos && w.obj.samePos(m.pos)))) {
        if (w.obj._close) w.obj._close(); else this.game.ui.close(w);
      }
    } catch (e) { this._fail('panel close', e); }
  }

  onFx(m) {
    for (const p of this.parts) {
      if (!p.onFx) continue;
      try { p.onFx(m); } catch (e) { this._fail('fx', e); }
    }
  }

  onMsg(m) {
    // {t: 'hollow', kind: 'hives', list: [{id, name, x, z, visited, alive}]}: every hive on the map (sent on join and on any
    // change) - the map, the compass and the parts read game.hives
    if (m && m.kind === 'hives') {
      this.game.hives = Array.isArray(m.list) ? m.list : [];
      try { const w = this.game.ui.find('map'); if (w && w.obj && w.obj.refresh) w.obj.refresh(); } catch (e) { this._fail('hives', e); }
    }
    for (const p of this.parts) {
      if (!p.onMsg) continue;
      try { p.onMsg(m); } catch (e) { this._fail('msg', e); }
    }
  }

  // the harrow-ship's model for entities.js (an entity of type 'ufo'), built here so entities.js needs no import of it
  ufoModel(snap) {
    return this.ufos && this.ufos.makeModel ? this.ufos.makeModel(snap) : null;
  }

  dispose() {
    for (const p of this.parts) {
      try { if (p.dispose) p.dispose(); } catch (e) { this._fail('dispose', e); }
    }
    this.parts = [];
  }
}
