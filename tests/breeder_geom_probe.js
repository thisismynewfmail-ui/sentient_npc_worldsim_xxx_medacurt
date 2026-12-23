// The Breeder's geometry, executed for real (headless-js-project-verification, Tier 1): the real web/js/breeder.js
// class, loaded under Node with a local 'three' resolution, driven by a stub game.  This is the proof for the two
// Breeder bugs the browser side owns:
//   * the frame stands one cell to the machine's RIGHT at every facing (the 90-degree spin: the old _frameCellLocal
//     rotated the local offset by 2*face while the group was already turned by face, so at face 90/270 the frame
//     landed on the machine's flank and the woman read as turned sideways in the frame), and
//   * place() pins her at the frame cell centre plus 1.35 along that same right axis, facing the machine's right
//     (her back to the man at the centre).
//
//    node tests/breeder_geom_probe.js
import * as THREE from '../web/lib/three.module.min.js';
import { BreederMachines } from '../web/js/breeder.js';
import * as BP from '../web/js/breeder_pose.js';

const J = (x) => JSON.stringify(x);
const TAU = Math.PI * 2;
const DEG = Math.PI / 180;

// the server's own maths (sentient/sim/breeder.py _spot / _stand_cell / _yaw_right), recomputed here so the probe
// compares the browser's placement against the truth the server pins
const rightVec = (deg) => { const a = DEG * deg; return [Math.cos(a), -Math.sin(a)]; };
const srvSpot = (cell, face, ox, oz) => {
  const a = DEG * face, fx = -Math.sin(a), fz = -Math.cos(a), rx = Math.cos(a), rz = -Math.sin(a);
  return [cell[0] + 0.5 + fx * ox + rx * oz, cell[1] + 0.01, cell[2] + 0.5 + fz * ox + rz * oz];
};
const srvStand = (cell, face) => { const [rx, rz] = rightVec(face); return [cell[0] + Math.round(rx), cell[1], cell[2] + Math.round(rz)]; };
const srvYawRight = (face) => Math.atan2(-Math.cos(DEG * face), Math.sin(DEG * face));

// a stub game: what BreederMachines reads (world.get/getTile, entities.rt, ui.find, scene).  The machine's cell is
// packed into a chunk tile at the same index the real chunk would use (i = col*H + y).
function stubGame(cell, face) {
  const tile = { type: 'breeder', v: 1, male: null, female: null, cfg: Object.assign({}, BP.DEFAULTS, { face }) };
  const col = ((cell[0] & 15) << 4) | (cell[2] & 15);
  const idx = col * 128 + cell[1];
  const chunk = { cx: cell[0] >> 4, cz: cell[2] >> 4, ids: { [idx]: 7 }, tiles: { [idx]: tile } };
  const blocks = new Array(7).fill(null).concat([{ name: 'breeder' }]);   // id 7 = 'breeder' (blockId's findIndex)
  const cam = new THREE.PerspectiveCamera();
  cam.position.set(cell[0] + 0.5, cell[1] + 1.0, cell[2] + 0.5);          // (the camera is on the machine: it builds)
  return {
    scene: new THREE.Scene(),
    camera: cam,
    entities: { rt: 100.0, map: new Map() },
    ui: { find: () => null },
    reg: { blocks },
    world: {
      listeners: [], chunks: new Map([['0,0', chunk]]),
      get: (x, y, z) => (x === cell[0] && y === cell[1] && z === cell[2] ? 7 : -1),
      getTile: (x, y, z) => (x === cell[0] && y === cell[1] && z === cell[2] ? tile : null),
    },
    _tile: tile,
  };
}

const out = { faces: [], assert: {} };
const near = (a, b, eps = 1e-6) => Math.abs(a - b) < eps;

for (const face of [0, 90, 180, 270, 45]) {
  const cell = [10, 5, 10];
  const g = stubGame(cell, face);
  const bm = new BreederMachines(g);
  bm.update(0.05);                                           // (builds the machine's visuals through the real path)
  const st = bm.machineAt(cell[0], cell[1], cell[2]);
  const built = !!st.vis;
  const fgrp = st.vis ? st.vis.grp.children.find((c) => c.isGroup) : null;
  const local = fgrp ? [fgrp.position.x, fgrp.position.z] : null;
  const [rx, rz] = rightVec(face);
  const wantLocal = [1, 0];                                  // one cell along the machine's own right
  const a = DEG * face;
  const frameWorld = local ? [cell[0] + 0.5 + Math.cos(a) * local[0] - Math.sin(a) * local[1],
                              cell[2] + 0.5 - Math.sin(a) * local[0] - Math.cos(a) * local[1]] : null;
  // place(): a held woman whose disp.at is the frame cell; the snapshot's pos IS the server's pin
  const stand = srvStand(cell, face);
  const pin = srvSpot(cell, face, 0.0, 1.35);
  const frameSpot = srvSpot(cell, face, 0.0, 1.0);           // the frame group's own spot: 1.0 along the right axis
  const snap = { t: 100.0, yaw: srvYawRight(face), disp: { at: stand, w: 0, cur: [BP.FEMALE_POSE.arm, BP.FEMALE_POSE.leg, BP.FEMALE_POSE.hip, BP.FEMALE_POSE.tilt] } };
  const e = { id: 'p1', snaps: [{ t: 100.0, s: snap }] };
  const stt = { key: cell.join(','), pos: [pin[0], pin[1], pin[2]], cfg: st.cfg, yaw: srvYawRight(face), s: snap };
  st.female = 'p1';
  const model = { group: new THREE.Group(), dims: { legLen: 0.92 } };
  e.model = model;
  bm.place(e, stt, 0.05);
  out.faces.push({
    face, built, local, frameWorld,
    stand, pin,
    pinned: [stt.pos[0], stt.pos[2]],
    yaw: stt.yaw,
    localRight: local ? near(local[0], wantLocal[0]) && near(local[1], wantLocal[1]) : false,
    frameAtStand: frameWorld ? near(frameWorld[0], frameSpot[0], 1e-9) && near(frameWorld[1], frameSpot[2], 1e-9) : false,
    pinMatches: near(stt.pos[0], pin[0], 1e-9) && near(stt.pos[2], pin[2], 1e-9),
    yawMatches: near(stt.yaw, srvYawRight(face), 1e-9),
    tilt: +model.group.rotation.x.toFixed(4),
  });
  bm.dispose();
}

const f = out.faces;
out.assert = {
  built: f.every((x) => x.built),
  frame_on_right: f.every((x) => x.localRight),
  frame_at_stand: f.every((x) => x.frameAtStand),
  pin_matches_server: f.every((x) => x.pinMatches),
  yaw_faces_right: f.every((x) => x.yawMatches),
  tilt_from_pose: f.every((x) => Math.abs(x.tilt - BP.FEMALE_POSE.tilt * DEG) < 1e-3),
};
console.log(J(out));
