// What stands behind the start menu: cables coming out of the dark and going back into it, and in front of them, half out
// of the picture at the left, a great disc of steel in a toothed rim of rust - the game's own mark, a bloom, set in it as
// an eye that watches the room, its letters worn into the metal, its circuits running out of it like tears.
//
// Two pictures as SVG strings (nothing here touches the page): cablesSvg() covers the screen, discSvg() turns and rolls
// away behind a page (style.css .menu-cables, .menu-watermark). Both are drawn from a fixed seed: the same every time.

const r1 = (v) => Math.round(v * 10) / 10;
function dice(seed) { let s = seed; return () => ((s = (s * 16807) % 2147483647) / 2147483647); }

// a cable from one side of the picture to another, bending on its way; a thin light along it shows it is round
export function cablesSvg() {
  const r = dice(4711), W = 1600, H = 900, out = [];
  const COL = ['#101f1c', '#0f3a30', '#0d4d3e', '#14604d', '#232527', '#2f3133', '#27353b', '#33454c', '#3d3a35', '#4a463f', '#0f3a30', '#12503f'];
  const run = (x0, y0, x1, y1, w, c, bend) => {
    const mx = (x0 + x1) / 2, my = (y0 + y1) / 2, a = r() * 2 - 1, b = r() * 2 - 1;
    const d = `M${r1(x0)} ${r1(y0)}C${r1(x0 + (mx - x0) * 0.7 + a * bend)} ${r1(y0 + (my - y0) * 0.2 + b * bend)} ${r1(mx + (x1 - mx) * 0.3 - a * bend)} ${r1(my + (y1 - my) * 0.8 - b * bend)} ${r1(x1)} ${r1(y1)}`;
    out.push(`<path d="${d}" stroke="#0a0b0b" stroke-width="${r1(w + 3)}" opacity=".55"/><path d="${d}" stroke="${c}" stroke-width="${r1(w)}"/><path d="${d}" stroke="#ffffff" stroke-width="${r1(Math.max(1, w * 0.12))}" opacity=".07" transform="translate(${r1(-w * 0.16)} ${r1(-w * 0.2)})"/>`);
  };
  // the far ones first, dark and thin; then the near ones
  for (let i = 0; i < 34; i++) {
    const near = i / 34, w = 5 + near * 26 * (0.4 + r() * 0.8), c = COL[Math.floor(r() * COL.length)];
    const k = r();
    if (k < 0.45) run(-40, H * (0.1 + r() * 1.2), W + 40, H * (r() * 1.3 - 0.2), w, c, 330);
    else if (k < 0.75) run(W * (r() * 0.6), -40, W * (0.35 + r() * 0.9), H + 40, w, c, 300);
    else run(W * (0.55 + r() * 0.5), -40, W * (r() * 0.7), H + 40, w, c, 300);
  }
  // three that are alive
  for (const [x0, y0, x1, y1, w] of [[-40, 260, 1640, 520, 9], [420, -40, 980, 940, 12], [1640, 60, 700, 940, 7]]) run(x0, y0, x1, y1, w, '#149a4c', 210);
  return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><g fill="none" stroke-linecap="round">${out.join('')}</g></svg>`;
}

const pol = (r, a) => [300 + Math.cos(a) * r, 300 + Math.sin(a) * r];
const P2 = (r, a) => pol(r, a).map(r1).join(' ');

export function discSvg() {
  const r = dice(90210), TAU = Math.PI * 2;
  // the rim: broad teeth, rust eaten into them
  const n = 32, teeth = [];
  for (let i = 0; i < n; i++) { const a = i * TAU / n, s = TAU / n; for (const [q, k] of [[270, -0.28], [297, -0.17], [297, 0.17], [270, 0.28]]) teeth.push(P2(q, a + k * s)); }
  let pits = '';
  for (let i = 0; i < 70; i++) { const [x, y] = pol(262 + r() * 30, r() * TAU); pits += `<circle cx="${r1(x)}" cy="${r1(y)}" r="${r1(1.5 + r() * 5)}" fill="${r() < 0.5 ? '#2a140a' : '#a55a30'}" opacity="${r1(0.2 + r() * 0.4)}"/>`; }
  // the letters worn into the steel
  const CH = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghkmnpqrstuvwxyz0123456789';
  let txt = '';
  for (let y = 62; y < 556; y += 21) {
    let row = '';
    for (let x = 60; x < 548; x += 21) {
      const d = Math.hypot(x - 300, y - 300);
      if (d > 242 || d < 118 || r() < 0.12) { r(); r(); continue; }
      const light = r() < 0.62;
      row += `<tspan x="${x}" fill="${light ? '#ffffff' : '#4d5c61'}" fill-opacity="${r1(light ? 0.34 : 0.4)}">${CH[Math.floor(r() * CH.length)]}</tspan>`;
    }
    if (row) txt += `<text y="${y}">${row}</text>`;
  }
  // the circuits out of the eye: along, a corner cut, along again, a pad at the end
  let wires = '';
  const wire = (pts) => { const d = 'M' + pts.map((p) => p.map(r1).join(' ')).join('L'); const [x, y] = pts[pts.length - 1]; wires += `<path d="${d}" stroke="#f2f6f7" stroke-width="7"/><path d="${d}" stroke="#2a64a4" stroke-width="3"/><circle cx="${r1(x)}" cy="${r1(y)}" r="6" fill="#2a64a4" stroke="#f2f6f7" stroke-width="2.4"/>`; };
  for (const [x, y0, a, b, c] of [[352, 398, 26, 40, 60], [372, 390, 40, 22, 96], [392, 378, 18, 34, 44], [330, 404, 60, -22, 40], [412, 362, 30, 20, 74]]) wire([[x, y0], [x, y0 + a], [x + b, y0 + a + Math.abs(b)], [x + b, y0 + a + Math.abs(b) + c]]);
  for (const [x, y0, a, b, c] of [[246, 200, 22, -30, 34], [226, 212, 34, -20, 22], [268, 194, 40, 18, 20]]) wire([[x, y0], [x, y0 - a], [x + b, y0 - a - Math.abs(b)], [x + b, y0 - a - Math.abs(b) - c]]);
  // the bloom: five plates of steel round an iris
  let petals = '';
  for (let i = 0; i < 5; i++) {
    const a = i * 72;
    petals += `<g transform="rotate(${a} 300 300)"><path d="M300 262L262 226 254 186 276 164 300 156 324 164 346 186 338 226Z" fill="url(#mdPetal)" stroke="#0b1315" stroke-width="5" stroke-linejoin="round"/>`
      + `<path d="M300 256V172M300 236L272 208M300 236L328 208M300 208L282 190M300 208L318 190" fill="none" stroke="#01febd" stroke-width="2.6" opacity=".75"/><path d="M262 226L254 186 276 164 300 156" fill="none" stroke="#dff" stroke-width="2.4" opacity=".55"/></g>`;
  }
  return `<svg viewBox="0 0 600 600" aria-hidden="true"><defs>
<radialGradient id="mdSteel" cx=".62" cy=".3" r=".85"><stop offset="0" stop-color="#dbe3e5"/><stop offset=".45" stop-color="#aab6ba"/><stop offset="1" stop-color="#5d696e"/></radialGradient>
<linearGradient id="mdRust" x1=".2" y1="0" x2=".8" y2="1"><stop offset="0" stop-color="#9c5a36"/><stop offset=".5" stop-color="#6d3a20"/><stop offset="1" stop-color="#2c160c"/></linearGradient>
<linearGradient id="mdPetal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5d7074"/><stop offset=".55" stop-color="#2c3a3e"/><stop offset="1" stop-color="#141c1f"/></linearGradient>
<radialGradient id="mdIris"><stop offset="0" stop-color="#e2f58a"/><stop offset=".55" stop-color="#a5cc4a"/><stop offset="1" stop-color="#4c7a1c"/></radialGradient></defs>
<g class="turn"><path d="M${teeth.join('L')}Z" fill="url(#mdRust)" stroke="#120a06" stroke-width="4" stroke-linejoin="round"/>${pits}</g>
<circle cx="300" cy="300" r="256" fill="url(#mdSteel)" stroke="#171b1d" stroke-width="7"/><circle cx="300" cy="300" r="247" fill="none" stroke="#ffffff" stroke-opacity=".35" stroke-width="2"/>
<g font-family="Share Tech Mono, monospace" font-size="19" text-anchor="middle">${txt}</g>
<g fill="none" stroke-linejoin="round" stroke-linecap="round">${wires}</g>
${petals}
<circle cx="300" cy="300" r="47" fill="#0b1012" stroke="#0b1315" stroke-width="5"/><circle cx="300" cy="300" r="38" fill="url(#mdIris)"/><path d="M300 266Q316 300 300 334Q284 300 300 266Z" fill="#101a08"/><circle cx="314" cy="285" r="6.5" fill="#fff" opacity=".92"/></svg>`;
}
