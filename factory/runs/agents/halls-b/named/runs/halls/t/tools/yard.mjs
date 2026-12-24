// how much a busy machine stretches a fixed piece of work, by the clock and by the process's own time
const worked = () => { const u = process.cpuUsage(); return (u.user + u.system) / 1000; };
const small = new Float64Array(512), big = new Float64Array(1 << 18);        // (4 kB: in the nearest cache; 2 MB: past it)
const run = (A, n) => { let s = 0; for (let r = 0; r < n; r++) for (let i = 0; i < A.length; i += 1) s += Math.sqrt(A[i] + i + r); A[0] = s * 1e-12; };
for (let i = 0; i < 300; i++) { run(small, 40); if (i < 30) run(big, 1); }
for (const [name, A, n, N] of [['small', small, 200, 500], ['big', big, 2, 300]]) {
  const c = [], w = [];
  for (let i = 0; i < N; i++) { const a = performance.now(), b = worked(); run(A, n); w.push(worked() - b); c.push(performance.now() - a); }
  const at = (L, f) => L.slice().sort((p, q) => p - q)[Math.floor((L.length - 1) * f)].toFixed(3);
  console.log(name, 'work: least', at(w, 0), 'half', at(w, 0.5), 'p90', at(w, 0.9), 'p99', at(w, 0.99), '| clock: least', at(c, 0), 'half', at(c, 0.5), 'p90', at(c, 0.9), 'p99', at(c, 0.99));
}
