// 2D assets of a sequence with headless Chromium (Playwright):
//   node aiec/pilot/ui/capture.js                    (pilot; needs aiec/build/pilot/timeline.json)
//   AIEC_SEQ=ch01 node aiec/pilot/ui/capture.js      (a chapter of the film)
// screens  -> aiec/build/<seq>/ui/<state>.png   every state the timeline uses (ui shots + montage segments);
//             a shot's "ui_pages" {state: [page, data]} fills a template page (e.g. chapter cards)
// signs    -> aiec/build/pilot/tex/*.png        (lobby set textures; pilot only)
// overlays -> aiec/build/<seq>/ov/*.png + overlays.json (subtitles, cards, finale graphics)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');

const SEQ = process.env.AIEC_SEQ || 'pilot';
const B = path.resolve(__dirname, '../../build', SEQ);
const SPEAKER = { RAJESH: 'राजेश सर', POOJA: 'पूजा', POOJA_PHONE: 'पूजा · फोनवर', VIKRAM: 'विक्रम',
                  SANTOSH: 'संतोष', DESHMUKH: 'देशमुख काका', AMIT: 'अमित', ROHAN: 'रोहन', MAHESH: 'महेश',
                  SNEHA: 'स्नेहा', ASHOK: 'अशोक', SUNIL: 'सुनील', KAVITA: 'कविता', CUSTOMER: 'ग्राहक' };
const SIGNS = [['board', 1600, 700], ['plaque', 600, 260], ['notice1', 800, 1100], ['notice2', 800, 1100]];

(async () => {
  const tl = JSON.parse(fs.readFileSync(path.join(B, 'timeline.json'), 'utf8'));
  for (const d of ['ui', 'ov', 'tex']) fs.mkdirSync(path.join(B, d), { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  page.on('pageerror', e => console.log('ERR', e.message));

  if (SEQ === 'pilot') {
    await page.goto('file://' + path.join(__dirname, '..', 'signs.html'));
    for (const [id, w, h] of SIGNS) {
      await page.setViewportSize({ width: w, height: h });
      await page.evaluate(id => show(id), id);
      await page.evaluate(() => document.fonts.ready);
      await page.screenshot({ path: path.join(B, 'tex', id + '.png'), clip: { x: 0, y: 0, width: w, height: h } });
    }
  }

  await page.goto('file://' + path.join(__dirname, 'pilot_ui.html'));
  await page.setViewportSize({ width: 1080, height: 1920 });
  const shot = async (id, out, data, transparent) => {
    await page.evaluate(([id, data]) => window.showPage(id, data), [id, data || null]);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(30);
    await page.screenshot({ path: out, omitBackground: !!transparent, clip: { x: 0, y: 0, width: 1080, height: 1920 } });
  };
  const states = new Map();  // state -> [page, data]
  for (const s of tl.shots) {
    const pages = s.ui_pages || {};
    for (const [st] of (s.states || [])) states.set(st, pages[st] || [st, null]);
    for (const [src] of [...(s.segments || []), ...(s.tiles || [])]) if (src.startsWith('ui:')) states.set(src.slice(3), pages[src.slice(3)] || [src.slice(3), null]);
  }
  for (const [st, [pg, data]] of states) await shot(pg, path.join(B, 'ui', st + '.png'), data);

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
  console.log('screens', states.size, 'overlays', overlays.length);
  await browser.close();
})();
