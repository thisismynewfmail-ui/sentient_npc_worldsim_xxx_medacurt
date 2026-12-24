// Bringing in a skin file (web/js/folk/suit.js wears it, sentient/life/skinfile.py keeps it): chosen from the computer, looked at here - is it one,
// are its arms the narrow ones? - and drawn afresh at its own size, so that nothing but the picture itself is sent.
import { takeApart } from './folk/suit.js';

export function chooseSkin(done, fail) {
  const i = document.createElement('input'); i.type = 'file'; i.accept = 'image/png'; i.addEventListener('change', async () => { const f = i.files && i.files[0]; if (!f) return; try { done(await sendSkin(f)); } catch (e) { (fail || console.warn)(e.message || String(e)); } }); i.click();
}
export async function sendSkin(blob) {
  const im = await createImageBitmap(blob), w = im.width, h = im.height; if (![64, 128, 256].includes(w) || (h !== w && h * 2 !== w)) throw new Error(`A skin is 64 × 64 or 64 × 32 pixels; this is ${w} × ${h}.`);
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0);
  const s = document.createElement('canvas'); s.width = 64; s.height = 64; const y = s.getContext('2d', { willReadFrequently: true }); y.imageSmoothingEnabled = false; y.drawImage(im, 0, 0, 64, h === w ? 64 : 32); const q = takeApart(y.getImageData(0, 0, 64, 64).data), slim = h === w && q.slim;
  const r = await fetch('/api/skin', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ png: c.toDataURL('image/png') }) }), j = await r.json(); if (!j.id) throw new Error(j.error || 'It could not be kept.'); return { id: j.id, slim };
}
