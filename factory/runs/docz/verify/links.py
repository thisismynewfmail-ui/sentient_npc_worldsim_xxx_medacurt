"""Links, anchors, table cell counts, fences, long words, model names over the four pages."""
import os, re, sys
root = sys.argv[1]
pages = ['docs/hollow.md', 'docs/testing.md', 'docs/client.md', 'docs/README.md']
def slug(h):
    h = re.sub(r'[`*]', '', h.strip().lower()); h = re.sub(r'[^\w\- ]', '', h); return h.replace(' ', '-')
heads = {}
def headsof(p):
    if p not in heads:
        t = open(p, encoding='utf-8').read(); heads[p] = {slug(m.group(1)) for m in re.finditer(r'^#+ (.*)$', t, re.M)}
    return heads[p]
for p in pages:
    full = os.path.join(root, p); t = open(full, encoding='utf-8').read(); L = t.split('\n')
    bad = []
    for m in re.finditer(r'\[[^\]\n]*\]\(([^)\s]+)\)', t):
        u = m.group(1)
        if re.match(r'https?:|mailto:', u): continue
        f, _, a = u.partition('#'); tgt = os.path.normpath(os.path.join(os.path.dirname(full), f)) if f else full
        if not os.path.exists(tgt): bad.append(u); continue
        if a and tgt.endswith('.md') and a not in headsof(tgt): bad.append(u)
    # tables
    tb = []; i = 0; fence = False
    def cells(s): return len(re.split(r'(?<!\\)\|', re.sub(r'`[^`]*`', lambda m: m.group(0).replace('|', '\0'), s.strip()).strip('|')))
    def cells_gfm(s): return len(re.split(r'(?<!\\)\|', s.strip().strip('|')))
    k = 0
    while k < len(L):
        if L[k].startswith('```'): fence = not fence
        if not fence and L[k].lstrip().startswith('|') and k + 1 < len(L) and re.match(r'^\s*\|[\s:|-]+\|\s*$', L[k+1]):
            n = cells(L[k]); g = cells_gfm(L[k]); q = k + 2
            while q < len(L) and L[q].lstrip().startswith('|'):
                if cells(L[q]) != n: tb.append(('cells', q + 1, cells(L[q]), n))
                if cells_gfm(L[q]) != g: tb.append(('gfm', q + 1, cells_gfm(L[q]), g))
                q += 1
            k = q; continue
        k += 1
    # quoted section names: ("The X", below) etc.
    sec = {re.sub(r'[`*]', '', m.group(1)).strip().lower() for m in re.finditer(r'^#+ (.*)$', t, re.M)}
    names = [m.group(1) for m in re.finditer(r'\("([A-Z][^"\n]{3,60})"(?:, (?:below|above))?\)', t)]
    un = [n for n in names if not any(s.startswith(n.lower()) for s in sec)]
    print(p, 'broken links', bad, '| tables', tb[:12], '| fences', sum(l.startswith('```') for l in L), '| tabs', t.count('\t'), '| trailing ws', sum(l != l.rstrip() for l in L), '| ends nl', t.endswith('\n'), '| crlf', '\r' in t)
    print('   quoted sections with no heading here:', un[:20])
    for w in re.findall(r'(?i)\b(claude|anthropic|opus|sonnet|haiku|gpt|gemini|fable|llama|copilot|openai)\b', t): print('   model/vendor word', w)
    print('   longest prose lines >125:', [i + 1 for i, l in enumerate(L) if len(l) > 125 and not l.lstrip().startswith('|')][:20])
