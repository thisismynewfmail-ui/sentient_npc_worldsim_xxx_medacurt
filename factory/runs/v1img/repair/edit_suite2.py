p = '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-v1img/tests/test_hollow_people.py'
s = open(p, encoding='utf-8').read()
def one(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:110]); s = s.replace(a, b)
one("""    GC.push({ h, md: pitch < 0 ? 'plead' : 'endure', emo: pitch < 0 ? 'pride' : null, pitch, early: n % 2 === 1, what: item + ' ' + hair, app });
    n++;
  }
""", """    GC.push({ h, md: pitch < 0 ? 'plead' : 'endure', emo: pitch < 0 ? 'pride' : null, pitch, early: n % 2 === 1, what: item + ' ' + hair, app });
    n++;
  }
  // (the widest hats again, on a woman who looks up while grief, cold and pain, each alone or all at once, sink her back: her
  // brim then drops furthest behind her, 0.94 m back and as low as her shoulder blades)
  for (const [h, item, hair, look, emo, md, hurt] of [[1.5, 'sun_hat', 'long_straight', 'slim', 'grief', 'endure', 1], [1.5, 'sou_wester', 'bob', 'broad', 'sadness', 'despair', 0], [1.67, 'sou_wester', 'braid', 'slim', 'grief', 'plead', 1],
    [1.67, 'straw_hat', 'twin_tails', 'broad', null, 'call', 1], [1.8, 'sun_hat', 'ponytail', 'slim', 'grief', 'endure', 1], [1.92, 'sou_wester', 'bob', 'broad', 'grief', 'endure', 1], [1.92, 'sun_hat', 'long_waves', 'slim', 'sadness', 'despair', 0],
    [1.92, 'straw_hat', 'twin_braids', 'slim', 'grief', 'call', 1]]) {
    GC.push({ h, md, emo, hurt, pitch: -0.5, early: n % 2 === 1, what: item + ' ' + hair, app: Object.assign(dress(woman, h, look, hair), { outfit: { hat: { k: 'clothes:' + item, col: '#5a4a3a' } } }) });
    n++;
  }
""")
one("const x = 4 + 4 * (k % 14), z = 53 + 5 * Math.floor(k / 14), f = k % 4, [sg, sa] = SGSA[q.md] || [0, 0];", "const x = 4 + 4 * (k % 14), z = 53 + 4 * Math.floor(k / 14), f = k % 4, [sg, sa] = SGSA[q.md] || [0, 0];")
one("    e.gaze = { h: q.h, pitch: q.pitch, from: k % 4 < 2 ? -1.4 : 1.4, early: q.early };\n    G.push({ e, x, z, f, h: q.h, md: q.md, look: q.what, em: q.emo, inside: 0, deep: -1e9 });",
    "    e.gaze = { h: q.h, pitch: q.pitch, from: k % 4 < 2 ? -1.4 : 1.4, early: q.early };\n    if (q.hurt) e.cold = e.pain = 1.0;\n    G.push({ e, x, z, f, h: q.h, md: q.md, look: q.what, em: q.hurt ? (q.emo ? q.emo + ', ' : '') + 'cold and pain' : q.emo, inside: 0, deep: -1e9 });")
one("const x = 4 + 4 * (n % 14), z = 73 + 5 * Math.floor(n / 14), f = n % 4, app = dress(look ? woman", "const x = 4 + 4 * (n % 14), z = 73 + 4 * Math.floor(n / 14), f = n % 4, app = dress(look ? woman")
one("0.25 m in front of her middle to 0.93 m behind it", "0.25 m in front of her middle to 1.05 m behind it")
one("NXg = 320, NYg = 456, NZg = 236;", "NXg = 320, NYg = 456, NZg = 260;")
open(p, 'w', encoding='utf-8').write(s)
