// usage: node capture.js preview t1 t2 ...   -> build/preview/*.png
//        node capture.js video FROM_FRAME TO_FRAME OUT.mp4  (24 fps)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const FPS = 24;
(async () => {
  const [mode, ...args] = process.argv.slice(2);
  const tl = JSON.parse(fs.readFileSync(path.join(__dirname, 'build/timeline.json'), 'utf8'));
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  page.on('console', m => console.log('page:', m.text())); page.on('pageerror', e => console.log('ERR', e.message));
  await page.goto('file://' + path.join(__dirname, 'render.html'));
  await page.evaluate(tl => window.setup(tl), tl);
  if (mode === 'preview') {
    fs.mkdirSync(path.join(__dirname, 'build/preview'), { recursive: true });
    for (const a of args) { const t = parseFloat(a); await page.evaluate(t => render(t), t); await page.screenshot({ path: path.join(__dirname, `build/preview/${String(t).padStart(7, '0')}.jpg`), type: 'jpeg', quality: 80 }); }
  } else {
    const from = parseInt(args[0]), to = parseInt(args[1]), out = args[2];
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = from; f < to; f++) {
      await page.evaluate(t => render(t), f / FPS);
      const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 240 === 0) console.log(out, f, '/', to);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
