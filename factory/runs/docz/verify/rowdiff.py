"""Word diff of a testing.md row between two versions: python3 rowdiff.py <old> <new> <needle>"""
import sys, difflib, re
old, new, needle = sys.argv[1:4]
def row(p):
    for ln in open(p, encoding='utf-8'):
        if ln.startswith('|') and needle in ln.split('|')[1]:
            return ln.strip()
    return ''
a, b = row(old), row(new)
if not a: print('NEW ROW\n', b); sys.exit()
A, B = re.findall(r'\S+|\s', a), re.findall(r'\S+|\s', b)
A = [x for x in A if x.strip()]; B = [x for x in B if x.strip()]
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
    if tag != 'equal':
        print('  [%s] ...%s' % (tag, ' '.join(A[max(0,i1-5):i1])))
        if i2 > i1: print('     - ' + ' '.join(A[i1:i2]))
        if j2 > j1: print('     + ' + ' '.join(B[j1:j2]))
