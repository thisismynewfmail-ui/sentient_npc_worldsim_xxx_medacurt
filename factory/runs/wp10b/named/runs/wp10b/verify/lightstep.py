# WP-10b verifier: how much of a lit picture a switch of the shared uniforms changes in one frame (linear luminance)
# usage: python3 -B lightstep.py  (reads sheets_newD/hall*.png rendered with the director tool's @cheap/@tone0/@mono)
from PIL import Image
import numpy as np
def L(p):
    a = np.asarray(Image.open(p).convert('RGB')).astype(np.float64) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
for a, b in [('hall', 'hall@cheap'), ('hall', 'hall@tone0'), ('hall', 'hall@mono'), ('hall_v1', 'hall_v1@cheap')]:
    A, B = L('sheets_newD/%s_t3_1.png' % a), L('sheets_newD/%s_t3_1.png' % b)
    m = np.maximum(A, B) > 0.01; m[:20, :] = False
    rel = np.abs(B - A) / np.maximum(np.maximum(A, B), 1e-4)
    print('%-8s -> %-14s lit %.1f%%  mean change %.1f%%  >22%%: %.1f%% of lit px  >50%%: %.1f%%' % (a, b, 100 * m.mean(), 100 * rel[m].mean(), 100 * (rel[m] > 0.22).mean(), 100 * (rel[m] > 0.5).mean()))
