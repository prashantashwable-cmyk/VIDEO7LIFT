// Render screen textures + post overlays for the proof with headless Chromium.
//   node aiec/proof/ui/capture_ui.js          (needs aiec/build/proof/timeline.json)
// textures -> aiec/build/proof/tex/*.png  (used by Blender materials)
// overlays -> aiec/build/proof/ov/*.png   (transparent 1080x1920, composited in post)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');

const ROOT = path.resolve(__dirname, '../../build/proof');
const SPEAKER = { RAJESH: 'राजेश सर', POOJA_PHONE: 'पूजा · फोनवर', POOJA: 'पूजा' };
const TEX = [
  ['phone_incoming', 1080, 2340], ['phone_call', 1080, 2340],
  ['notif_1', 1000, 190], ['notif_2', 1000, 190], ['notif_3', 1000, 190], ['notif_4', 1000, 190],
  ['clock', 640, 240], ['dashboard', 2560, 1440],
];

(async () => {
  const tl = JSON.parse(fs.readFileSync(path.join(ROOT, 'timeline.json'), 'utf8'));
  for (const d of ['tex', 'ov']) fs.mkdirSync(path.join(ROOT, d), { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  page.on('pageerror', e => console.log('ERR', e.message));
  await page.goto('file://' + path.join(__dirname, 'ui.html'));

  const shot = async (id, w, h, out, data, transparent) => {
    await page.setViewportSize({ width: w, height: h });
    await page.evaluate(([id, data]) => window.showPage(id, data), [id, data || null]);
    await page.screenshot({ path: out, omitBackground: !!transparent, clip: { x: 0, y: 0, width: w, height: h } });
  };

  for (const [id, w, h] of TEX) await shot(id, w, h, path.join(ROOT, 'tex', id + '.png'), null, id.startsWith('notif'));

  const overlays = [];
  let n = 0;
  for (const s of tl.shots) {
    if (s.card) {
      const f = `loc_${s.id}.png`;
      await shot('ov_loc', 1080, 1920, path.join(ROOT, 'ov', f), { text: s.card }, true);
      overlays.push({ file: f, start: s.start + 0.5, end: s.start + Math.min(s.dur - 0.2, 3.4), fade: 0.4 });
    }
    for (const l of s.lines) {
      const f = `sub_${String(n++).padStart(2, '0')}.png`;
      await shot('ov_sub', 1080, 1920, path.join(ROOT, 'ov', f), { text: l.text, who: SPEAKER[l.who] || '' }, true);
      overlays.push({ file: f, start: l.start - 0.05, end: l.end + 0.25, fade: 0.12, sub: true });
    }
    if (s.end_card) {
      const last = s.lines[s.lines.length - 1];
      await shot('ov_end', 1080, 1920, path.join(ROOT, 'ov', 'end.png'), null, true);
      overlays.push({ file: 'end.png', start: last.start - 0.4, end: tl.total, fade: 0.8, end_card: true });
    }
  }
  fs.writeFileSync(path.join(ROOT, 'overlays.json'), JSON.stringify(overlays, null, 1));
  console.log('textures', TEX.length, 'overlays', overlays.length);
  await browser.close();
})();
