// Renders the building name board with correct Devanagari shaping (Blender's text tool cannot shape conjuncts).
// usage: node film3d/assets/make_sign.js  -> film3d/assets/sign_sahyadri.png
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const fonts = path.resolve(__dirname, '../../film/fonts');
  const html = `<!doctype html><meta charset="utf-8"><style>
    @font-face{font-family:Tiro;src:url(file://${fonts}/tiro-devanagari-marathi-devanagari-400-normal.woff2)}
    @font-face{font-family:Mukta;src:url(file://${fonts}/mukta-devanagari-600-normal.woff2)}
    html,body{margin:0;width:1600px;height:400px;background:#7a1f14}
    .b{box-sizing:border-box;width:1600px;height:400px;border:18px solid #d9a441;display:flex;flex-direction:column;align-items:center;justify-content:center;
       background:linear-gradient(#8a2617,#6a1a10);color:#f6e3b0}
    .t{font-family:Tiro;font-size:210px;line-height:1;margin-top:-10px;text-shadow:0 4px 0 #3a0d07}
    .s{font-family:Mukta;font-size:56px;letter-spacing:6px;color:#e9c46a;margin-top:6px}
  </style><div class="b"><div class="t">सह्याद्री निवास</div><div class="s">पिंपरी-चिंचवड</div></div>`;
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1600, height: 400 } });
  await p.setContent(html); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(__dirname, 'sign_sahyadri.png') });
  await b.close(); console.log('wrote sign_sahyadri.png');
})();
