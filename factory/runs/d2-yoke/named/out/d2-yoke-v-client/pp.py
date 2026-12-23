src=open('tools/hollow_devices_gallery.mjs').read()
a="      } else if (variant === 'hold') {"
assert src.count(a)==1
src=src.replace(a,"""      } else if (/^tab_/.test(variant || '')) {
        const [, tb, sc] = variant.split('_'); P.setTab(tb); await frames(20);
        const els = [P.el, ...P.el.querySelectorAll('*')].filter((e) => e.scrollHeight > e.clientHeight + 40 && e.clientHeight > 200);
        els.sort((x, y) => y.scrollHeight - x.scrollHeight); if (els[0]) els[0].scrollTop = +sc * (els[0].clientHeight - 30); res.sh = els.map((e) => [e.className, e.scrollHeight, e.clientHeight]);
"""+a)
import re
i=src.index("window.__G.panel(kind, variant")
print(src[i-900:i+700])
open('tools/g4.mjs','w').write(src)
