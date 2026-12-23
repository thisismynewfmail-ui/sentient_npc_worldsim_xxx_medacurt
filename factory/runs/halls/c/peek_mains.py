q="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/peek.mjs"
t=open(q).read()
a="  // stand-ins for the racks\n"
assert t.count(a)==1
t=t.replace(a, r'''  // the mains (--mains): the conduits' own meshes, in flat colours, lit from the eye
  if (flag('mains') || s.mains) {
    const C = hub.conduits; if (!C._peek) { C._peek = true; for (let i = 0; i < 4; i++) { try { C.update(1 / 60, cam); } catch (e) { console.log('mains update', e.message); } } if (C.buildNow) C.buildNow(); }
    C.group.updateMatrixWorld(true); const MC = { cart: [0.24, 0.27, 0.25], bone: [0.5, 0.47, 0.38], flesh: [0.3, 0.05, 0.08], chitin: [0.04, 0.05, 0.05], metal: [0.12, 0.13, 0.14], swell: [0.2, 0.22, 0.2], vein: [0.4, 0.9, 0.5] };
    C.group.traverse((m) => {
      if (!m.isMesh || !m.geometry || !m.geometry.attributes.position || !m.geometry.index) return; const g = m.geometry, ps = g.attributes.position, no = g.attributes.normal, id = g.index.array, c = m.isInstancedMesh ? m.count : 1;
      const nm0 = ((m.name || '') + ' ' + ((m.material && m.material.name) || '')).toLowerCase(), key = Object.keys(MC).find((k) => nm0.includes(k)); if (flag('names')) console.log('main', nm0, c, id.length / 3); const cc = MC[key] || [0.2, 0.2, 0.22];
      for (let k = 0; k < c; k++) {
        if (m.isInstancedMesh) { m.getMatrixAt(k, X); U.multiplyMatrices(m.matrixWorld, X); } else U.copy(m.matrixWorld); const u = U.elements, Z = new Array(ps.count);
        for (let i = 0; i < ps.count; i++) {
          const x = ps.getX(i), y = ps.getY(i), z = ps.getZ(i), wx = u[0] * x + u[4] * y + u[8] * z + u[12], wy = u[1] * x + u[5] * y + u[9] * z + u[13], wz = u[2] * x + u[6] * y + u[10] * z + u[14], ex = eye(wx, wy, wz);
          let l = 0.5; if (no) { const a = no.getX(i), b = no.getY(i), d = no.getZ(i), n1 = u[0] * a + u[4] * b + u[8] * d, n2 = u[1] * a + u[5] * b + u[9] * d, n3 = u[2] * a + u[6] * b + u[10] * d, L = Math.hypot(n1, n2, n3) || 1, vx = p[0] - wx, vy = p[1] - wy + 1.5, vz = p[2] - wz, V1 = Math.hypot(vx, vy, vz) || 1; l = 0.06 + 0.5 * Math.max(0, (n1 * vx + n2 * vy + n3 * vz) / L / V1) ** 1.5; }
          Z[i] = [ex[0], ex[1], ex[2], cc[0] * l, cc[1] * l, cc[2] * l, 0, 0];
        }
        for (let i = 0; i < id.length; i += 3) tri(Z[id[i]], Z[id[i + 1]], Z[id[i + 2]], 0);
      }
    });
  }
'''+a)
open(q,"w").write(t)
