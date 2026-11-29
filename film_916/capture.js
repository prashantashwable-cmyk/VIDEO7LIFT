// usage: node capture.js preview t1 t2 ...            -> build/preview/*.jpg
//        node capture.js video FROM_FRAME TO_FRAME OUT.mp4   (24 fps, 1080x1920)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const FPS = 24, SC = parseFloat(process.env.SCALE || '1'), CRF = process.env.CRF || '18', Q = parseInt(process.env.JPEGQ || '92');
(async () => {
  const [mode, ...args] = process.argv.slice(2);
  const tl = JSON.parse(fs.readFileSync(path.join(__dirname, 'build/timeline.json'), 'utf8'));
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: Math.round(1080 * SC), height: Math.round(1920 * SC) }, deviceScaleFactor: 1 });
  page.on('console', m => console.log('page:', m.text())); page.on('pageerror', e => console.log('ERR', e.message));
  await page.goto('file://' + path.join(__dirname, 'render.html') + '?s=' + SC);
  await page.evaluate(tl => window.setup(tl), tl);
  if (mode === 'preview') {
    const dir = path.join(__dirname, 'build/preview'); fs.mkdirSync(dir, { recursive: true });
    for (const a of args) { const t = parseFloat(a); await page.evaluate(t => render(t), t); await page.screenshot({ path: path.join(dir, `${String(t.toFixed(2)).padStart(8, '0')}.jpg`), type: 'jpeg', quality: 80 }); }
  } else {
    const from = parseInt(args[0]), to = parseInt(args[1]), out = args[2];
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', CRF, '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-g', '48', '-r', String(FPS), out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let f = from; f < to; f++) {
      await page.evaluate(t => render(t), f / FPS);
      const buf = await page.screenshot({ type: 'jpeg', quality: Q });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if ((f - from) % 480 === 0) console.log(out, f, '/', to, ((Date.now() - t0) / 1000 / Math.max(1, f - from)).toFixed(3), 's/frame');
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
