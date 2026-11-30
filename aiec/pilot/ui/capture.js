// Pilot 2D assets with headless Chromium (Playwright):
//   node aiec/pilot/ui/capture.js        (needs aiec/build/pilot/timeline.json)
// screens  -> aiec/build/pilot/ui/<state>.png   (1080x1920, animated by pilot/ui_clips.py)
// signs    -> aiec/build/pilot/tex/*.png        (lobby set textures)
// overlays -> aiec/build/pilot/ov/*.png + overlays.json (subtitles, cards, finale graphics)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');

const B = path.resolve(__dirname, '../../build/pilot');
const SPEAKER = { RAJESH: 'राजेश सर', POOJA: 'पूजा', POOJA_PHONE: 'पूजा · फोनवर', VIKRAM: 'विक्रम',
                  SANTOSH: 'संतोष', DESHMUKH: 'देशमुख काका' };
const STATES = ['card_rewind', 'dispatch_1', 'dispatch_2', 'dispatch_3', 'tech_1', 'tech_2', 'sla_1', 'sla_2', 'sla_3',
  'field_1', 'field_2', 'field_3', 'field_4', 'field_5', 'portal_1', 'portal_2', 'mod_1', 'mod_2', 'mod_3', 'mod_4'];
const SIGNS = [['board', 1600, 700], ['plaque', 600, 260], ['notice1', 800, 1100], ['notice2', 800, 1100]];

(async () => {
  const tl = JSON.parse(fs.readFileSync(path.join(B, 'timeline.json'), 'utf8'));
  for (const d of ['ui', 'ov', 'tex']) fs.mkdirSync(path.join(B, d), { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  page.on('pageerror', e => console.log('ERR', e.message));

  await page.goto('file://' + path.join(__dirname, '..', 'signs.html'));
  for (const [id, w, h] of SIGNS) {
    await page.setViewportSize({ width: w, height: h });
    await page.evaluate(id => show(id), id);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(B, 'tex', id + '.png'), clip: { x: 0, y: 0, width: w, height: h } });
  }

  await page.goto('file://' + path.join(__dirname, 'pilot_ui.html'));
  await page.setViewportSize({ width: 1080, height: 1920 });
  const shot = async (id, out, data, transparent) => {
    await page.evaluate(([id, data]) => window.showPage(id, data), [id, data || null]);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(30);
    await page.screenshot({ path: out, omitBackground: !!transparent, clip: { x: 0, y: 0, width: 1080, height: 1920 } });
  };
  for (const id of STATES) await shot(id, path.join(B, 'ui', id + '.png'));

  const overlays = [];
  let n = 0;
  for (const s of tl.shots) {
    if (s.card) {
      const f = `loc_${s.id}.png`;
      await shot('ov_loc', path.join(B, 'ov', f), { text: s.card }, true);
      overlays.push({ file: f, start: s.start + 0.5, end: s.start + Math.min(s.dur - 0.2, 3.4), fade: 0.4 });
    }
    if (s.end_card) {  // finale: graphics instead of burned subtitles (soft SRT keeps the text)
      const L = s.lines, end = tl.total;
      const fin = [['fin_logo', L[0].start - 0.3, end, 0.8], ['fin_t1', L[1].start - 0.1, L[4].start + 0.2, 0.35],
                   ['fin_t2', L[2].start - 0.1, L[4].start + 0.2, 0.35], ['fin_t3', L[3].start - 0.1, L[4].start + 0.2, 0.35],
                   ['fin_close', L[4].start - 0.2, end, 0.6]];
      for (const [id, a, b, fade] of fin) {
        await shot(id, path.join(B, 'ov', id + '.png'), null, true);
        overlays.push({ file: id + '.png', start: a, end: b, fade, end_card: id === 'fin_logo' });
      }
      continue;
    }
    for (const l of s.lines) {
      const f = `sub_${String(n++).padStart(2, '0')}.png`;
      await shot('ov_sub', path.join(B, 'ov', f), { text: l.text, who: SPEAKER[l.who] || '' }, true);
      overlays.push({ file: f, start: l.start - 0.05, end: l.end + 0.25, fade: 0.12, sub: true });
    }
  }
  fs.writeFileSync(path.join(B, 'overlays.json'), JSON.stringify(overlays, null, 1));
  console.log('screens', STATES.length, 'overlays', overlays.length);
  await browser.close();
})();
