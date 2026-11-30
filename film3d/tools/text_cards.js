// Draws Marathi text overlays (subtitles, location cards) as transparent 1080x1920 PNGs with correct
// Devanagari shaping, for ffmpeg to overlay. usage: node film3d/tools/text_cards.js CARDS.json OUTDIR
// CARDS.json: [{"id": "sub1", "kind": "subtitle"|"location"|"title", "text": "...", "sub": "optional second line"}]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [cardsFile, outDir] = process.argv.slice(2);
  const cards = JSON.parse(fs.readFileSync(cardsFile, 'utf8'));
  const fonts = path.resolve(__dirname, '../../film/fonts');
  fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const c of cards) {
    const esc = s => (s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;');
    const body = c.kind === 'location'
      ? `<div class="loc"><div class="l1">${esc(c.text)}</div><div class="l2">${esc(c.sub)}</div></div>`
      : c.kind === 'title'
      ? `<div class="ttl"><div class="t1">${esc(c.text)}</div><div class="t2">${esc(c.sub)}</div></div>`
      : `<div class="sub"><span>${esc(c.text)}</span></div>`;
    await p.setContent(`<!doctype html><meta charset="utf-8"><style>
      @font-face{font-family:Mukta;src:url(file://${fonts}/mukta-devanagari-600-normal.woff2)}
      @font-face{font-family:Mukta3;src:url(file://${fonts}/mukta-devanagari-300-normal.woff2)}
      @font-face{font-family:Tiro;src:url(file://${fonts}/tiro-devanagari-marathi-devanagari-400-normal.woff2)}
      html,body{margin:0;width:1080px;height:1920px;background:transparent}
      .sub{position:absolute;left:90px;right:90px;bottom:430px;text-align:center}
      .sub span{font-family:Mukta;font-size:58px;line-height:1.35;color:#fff;
        text-shadow:0 0 6px #000,0 3px 10px rgba(0,0,0,.85);}
      .loc{position:absolute;left:70px;top:150px;padding-left:22px;border-left:5px solid #e9b949}
      .l1{font-family:Tiro;font-size:64px;color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.8)}
      .ttl{position:absolute;left:0;right:0;top:760px;text-align:center}
      .t1{font-family:Tiro;font-size:96px;color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.9)}
      .t2{font-family:Mukta;font-size:50px;color:#e9b949;margin-top:10px;text-shadow:0 2px 14px rgba(0,0,0,.9)}
      .l2{font-family:Mukta3;font-size:38px;color:#f3e2b5;letter-spacing:2px;text-shadow:0 2px 10px rgba(0,0,0,.8)}
    </style>${body}`);
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(outDir, `${c.id}.png`), omitBackground: true });
    console.log('wrote', c.id);
  }
  await b.close();
})();
