p='web/js/textures.js'; s=open(p,encoding='utf-8').read()
i=s.index("  mimic(sh) {"); j=s.index("  lexicon(sh) {",i)
new='''  mimic(sh) { // a square standing glass, a gaunt mask looking out of it with one lid late (the tell), the veil's threads level and short of the face
    // (its stool shows it at half size, so the mask keeps to even pixels; the frame, the foot and the threads are one pixel fine: they stay dimmer)
    sh.rect(4, 1, 27, 1, 1); sh.rect(4, 26, 27, 26, 1); sh.rect(3, 2, 3, 25, 1); sh.rect(28, 2, 28, 25, 1);
    sh.rect(12, 28, 19, 28, 1); sh.rect(6, 30, 25, 30, 1);
    for (const y of [6, 10, 14, 18, 22]) for (const x of [4, 26]) sh.rect(x, y, x + 1, y, 1);
    sh.rect(10, 4, 21, 5, 1); sh.rect(8, 6, 23, 17, 1); sh.rect(10, 18, 21, 23, 1); sh.rect(12, 24, 19, 24, 1);
    sh.rect(10, 10, 13, 13, 0); sh.rect(18, 12, 21, 13, 0); // (the sockets)
    for (const x of [8, 22]) sh.rect(x, 16, x + 1, 17, 0);   // (the cheeks, fallen in)
    sh.rect(12, 20, 19, 21, 0);
  },
'''
s=s[:i]+new+s[j:]; open(p,'w',encoding='utf-8').write(s)
