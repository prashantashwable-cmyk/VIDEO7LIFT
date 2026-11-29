// ===== shots part A: prologue / chaos sets =====
SHOTS.black = () => { ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); };

// ---------------- bedroom: phone on the bedside table ----------------
function nightWindow(c, x, y, w, h, T, o = {}) {
  c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
  const dawn = o.dawn;
  c.fillStyle = vgrad(c, y, y + h, dawn ? [[0, '#3c4f78'], [0.6, '#b9806e'], [1, '#e8a77a']] : [[0, '#050b1c'], [0.7, '#0e1d3a'], [1, '#1b2c4a']]); c.fillRect(x, y, w, h);
  if (!dawn) { const r = rnd(4); for (let i = 0; i < 60; i++) { c.fillStyle = `rgba(255,255,255,${0.3 + 0.5 * r() * (0.6 + 0.4 * Math.sin(T * 2 + i))})`; c.fillRect(x + r() * w, y + r() * h * 0.5, 2, 2); } c.fillStyle = '#efe7cf'; c.beginPath(); c.arc(x + w * 0.74, y + h * 0.2, 44, 0, 7); c.fill(); glow(c, x + w * 0.74, y + h * 0.2, 220, 'rgba(220,225,255,0.25)'); }
  skyline(c, y + h, h * 0.25, h * 0.6, dawn ? '#3a3448' : '#0a1222', 41, dawn ? 0.04 : 0.22, '255,200,120', 60, 150, x - 20, x + w + 20);
  skyline(c, y + h + 10, h * 0.1, h * 0.35, dawn ? '#241f2e' : '#060a14', 42, dawn ? 0.02 : 0.3, '255,190,110', 70, 170, x - 20, x + w + 20);
  if (o.rain) rain(c, T, 260, '170,190,220', 0.25, 0.08, 0.8);
  c.restore();
}
SHOTS.bedroom = (seg, t, d, T) => {
  const c = ctx, ring = seg.params.mode === 'ring';
  c.save(); pushIn(c, t, d, 1.0, ring ? 1.08 : 1.05, W / 2, 1400);
  c.fillStyle = vgrad(c, 0, H, [[0, '#0b1220'], [1, '#05070c']]); c.fillRect(0, 0, W, H);
  // window
  nightWindow(c, 110, 150, 860, 760, T);
  c.fillStyle = '#05080e'; c.fillRect(100, 140, 880, 18); c.fillRect(100, 902, 880, 22); c.fillRect(532, 150, 16, 760); c.fillRect(110, 520, 860, 12);
  // curtains
  [[0, 1], [W, -1]].forEach(([x0, s]) => { c.fillStyle = '#0a0f19'; c.beginPath(); c.moveTo(x0, 100); c.lineTo(x0 + s * 260, 100); for (let y = 100; y <= 1150; y += 50) c.lineTo(x0 + s * (220 + 30 * Math.sin(y * 0.02 + T * 0.6) + (y - 100) * 0.04), y); c.lineTo(x0, 1150); c.closePath(); c.fill(); c.strokeStyle = 'rgba(80,100,140,0.12)'; c.lineWidth = 3; for (let k = 1; k < 5; k++) { c.beginPath(); c.moveTo(x0 + s * k * 50, 100); c.quadraticCurveTo(x0 + s * (k * 50 + 15 * Math.sin(T * 0.6 + k)), 600, x0 + s * k * 52, 1150); c.stroke(); } });
  lightBeam(c, 540, 300, 600, 600, 1300, 1100, '150,170,220', ring ? 0.05 : 0.09);
  // bed
  c.fillStyle = vgrad(c, 1060, 1420, [[0, '#1b2433'], [1, '#0a0e15']]); c.fillRect(-20, 1110, W + 40, 340);
  const rise = ring ? ramp(t, d - 3.2, d - 1.6) : 0, br = Math.sin(T * 1.3) * 4;
  c.fillStyle = '#26303f'; rr(c, 90, 1030, 380, 110, 50); c.fill();
  // Rajesh
  if (rise > 0) { const y = lerp(1560, 1330, rise); person(c, 330, y, 600, { color: '#04060a', heavy: true, armR: rise > 0.7 ? { to: [520, lerp(1300, 1250, rise)] } : 'none', armL: 'none' }); }
  else { c.fillStyle = '#04060a'; c.beginPath(); c.ellipse(290, 1046 + br * 0.2, 70, 58, -0.25, 0, 7); c.fill(); }
  // blanket
  c.fillStyle = vgrad(c, 1080, 1440, [[0, '#2a3446'], [1, '#121824']]); c.beginPath(); c.moveTo(-20, 1440); c.lineTo(-20, 1150); c.quadraticCurveTo(200, 1110 + br, 420, 1100 + br); c.quadraticCurveTo(700, 1060 + br * 1.5, 900, 1120); c.quadraticCurveTo(1000, 1140, W + 20, 1130); c.lineTo(W + 20, 1440); c.closePath(); c.fill();
  c.strokeStyle = 'rgba(160,180,220,0.10)'; c.lineWidth = 3; for (let k = 0; k < 5; k++) { c.beginPath(); c.moveTo(100 + k * 190, 1140); c.quadraticCurveTo(160 + k * 190, 1260, 120 + k * 200, 1440); c.stroke(); }
  // bedside table (foreground)
  c.fillStyle = vgrad(c, 1430, 1560, [[0, '#2b2018'], [1, '#1a130e']]); c.beginPath(); c.moveTo(60, 1440); c.lineTo(1020, 1440); c.lineTo(1080, 1580); c.lineTo(0, 1580); c.closePath(); c.fill();
  c.fillStyle = '#0f0b08'; c.fillRect(0, 1580, W, 340); c.fillStyle = '#2c2119'; c.fillRect(0, 1580, W, 8); c.fillStyle = '#463427'; c.fillRect(470, 1700, 140, 14);
  // clock
  fillRR(c, 130, 1366, 230, 110, 18, '#0a0a0c'); c.save(); c.shadowColor = 'rgba(255,40,40,0.9)'; c.shadowBlur = 20; text(c, '२:००', 245, 1446, F(700, 76), '#ff3b30'); c.restore(); glow(c, 245, 1420, 160, 'rgba(255,40,40,0.18)');
  // water glass
  c.fillStyle = 'rgba(180,200,230,0.18)'; c.beginPath(); c.moveTo(830, 1380); c.lineTo(900, 1380); c.lineTo(892, 1500); c.lineTo(838, 1500); c.closePath(); c.fill(); c.strokeStyle = 'rgba(200,220,255,0.35)'; c.lineWidth = 2; c.stroke();
  // phone lying flat (foreshortened)
  const vib = ring && rise < 0.9 ? Math.sin(T * 90) * 3 * (Math.sin(T * 5.2) > 0 ? 1 : 0) : 0;
  c.save(); c.translate(560 + vib, 1500); c.scale(1, 0.38); c.rotate(-0.12);
  fillRR(c, -210, -330, 420, 660, 54, '#07080b'); c.strokeStyle = 'rgba(160,170,190,0.45)'; c.lineWidth = 5; c.stroke();
  c.save(); rr(c, -196, -316, 392, 632, 44); c.clip();
  if (ring) { c.fillStyle = vgrad(c, -316, 316, [[0, '#14335a'], [1, '#0a1a2c']]); c.fillRect(-200, -320, 400, 640); text(c, 'येणारा कॉल', 0, -170, F(400, 34), '#9fc3dc'); text(c, 'साई प्लाझा', 0, -90, F(700, 64), '#fff'); text(c, 'सोसायटी', 0, -20, F(700, 52), '#fff'); c.fillStyle = '#2ecc71'; c.beginPath(); c.arc(-100, 200, 50, 0, 7); c.fill(); c.fillStyle = '#e5484d'; c.beginPath(); c.arc(100, 200, 50, 0, 7); c.fill(); }
  else { c.fillStyle = '#030406'; c.fillRect(-200, -320, 400, 640); const g = c.createLinearGradient(-200, -320, 200, 320); g.addColorStop(0, 'rgba(150,170,220,0.10)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(-200, -320, 400, 640); }
  c.restore(); c.restore();
  if (ring) { const pl = 0.75 + 0.25 * Math.sin(T * 10); glow(c, 560, 1490, 520, `rgba(90,150,230,${0.28 * pl})`); glow(c, 560, 1000, 900, `rgba(60,110,190,${0.10 * pl})`); }
  c.restore();
  if (!ring) particles(ctx, T, 40, '190,205,240', 7, 1.6, 4, 300, 1300);
};

// ---------------- city establishing (vertical towers, glowing lift shafts) ----------------
SHOTS.city = (seg, t, d, T) => {
  const c = ctx, tod = seg.params.tod; const night = tod === 'night', dawn = tod === 'dawn', gold = tod === 'golden';
  c.save(); const tilt = lerp(160, -40, ease(t / d)); c.translate(0, tilt);
  const sky = night ? [[0, '#02050d'], [0.55, '#0b1a33'], [1, '#1c2a44']] : dawn ? [[0, '#1d2b52'], [0.45, '#7a6a8a'], [0.75, '#f0a070'], [1, '#ffd29a']] : [[0, '#2a2350'], [0.4, '#b0577a'], [0.7, '#ff9a55'], [1, '#ffd08a']];
  c.fillStyle = vgrad(c, -200, H + 200, sky); c.fillRect(0, -200, W, H + 400);
  if (night) { const r = rnd(9); for (let i = 0; i < 120; i++) { c.fillStyle = `rgba(255,255,255,${0.2 + 0.6 * r() * (0.6 + 0.4 * Math.sin(T * 1.7 + i))})`; c.fillRect(r() * W, -200 + r() * 800, 2, 2); } }
  const sunX = dawn ? 560 : 300, sunY = dawn ? 1180 - t * 14 : 1020 + t * 6;
  if (!night) { glow(c, sunX, sunY, 900, dawn ? 'rgba(255,200,140,0.55)' : 'rgba(255,170,90,0.6)'); c.fillStyle = '#fff3d6'; c.beginPath(); c.arc(sunX, sunY, 70, 0, 7); c.fill(); godRays(c, sunX, sunY, -Math.PI / 2, 2.6, 1500, '255,210,150', 0.07, 9, T); }
  skyline(c, 1560, 260, 620, night ? '#0a1426' : dawn ? 'rgba(90,80,120,0.8)' : 'rgba(110,50,70,0.7)', 11, night ? 0.18 : 0.03, '255,200,120', 70, 150);
  // hero towers with glass lift shafts
  const towers = [[60, 230, 1180], [330, 200, 1480], [560, 250, 1320], [830, 220, 1560]];
  towers.forEach(([x, w, h], i) => {
    const top = 1800 - h; const body = night ? '#0b1322' : dawn ? '#2c2a3e' : '#3a2230';
    c.fillStyle = vgrad(c, top, 1800, [[0, body], [1, night ? '#060a12' : '#151320']]); c.fillRect(x, top, w, h);
    const edge = night ? 'rgba(120,160,220,0.25)' : 'rgba(255,190,140,0.35)'; c.fillStyle = edge; c.fillRect(i % 2 ? x + w - 4 : x, top, 4, h);
    windows(c, x + 10, top + 20, w * 0.62, h - 40, Math.floor(h / 34), 4, 100 + i, night ? 0.45 : 0.12, night ? '255,205,130' : '255,220,170', 'rgba(0,0,0,0.25)', 0.6, 0.5, night);
    // glass lift shaft
    const sx = x + w * 0.74, sw = w * 0.18; c.fillStyle = night ? 'rgba(60,110,170,0.25)' : 'rgba(255,230,200,0.18)'; c.fillRect(sx, top + 10, sw, h - 10);
    c.strokeStyle = night ? 'rgba(140,190,255,0.35)' : 'rgba(255,230,200,0.4)'; c.lineWidth = 2; c.strokeRect(sx, top + 10, sw, h - 10);
    for (let k = 0; k < 2; k++) { const ph = (Math.sin(T * (0.25 + i * 0.07) + i * 2 + k * 3) * 0.5 + 0.5); const cy = top + 40 + ph * (h - 120); fillRR(c, sx + 3, cy, sw - 6, 46, 4, night ? 'rgba(255,225,160,0.95)' : 'rgba(255,245,220,0.95)'); glow(c, sx + sw / 2, cy + 23, 90, night ? 'rgba(255,210,130,0.55)' : 'rgba(255,240,210,0.4)'); }
    if (night) { const bl = Math.sin(T * 3 + i) > 0.3; if (bl) { c.fillStyle = '#ff3030'; c.beginPath(); c.arc(x + w / 2, top - 6, 6, 0, 7); c.fill(); glow(c, x + w / 2, top - 6, 40, 'rgba(255,40,40,0.7)'); } }
  });
  // foreground street
  c.fillStyle = night ? '#03050a' : '#120c14'; c.fillRect(0, 1800, W, 400);
  for (let i = 0; i < 10; i++) { const x = (i * 140 + t * 220) % (W + 200) - 100; glow(c, x, 1840, 60, night ? 'rgba(255,200,120,0.6)' : 'rgba(255,200,150,0.3)'); glow(c, W - x, 1870, 50, 'rgba(255,60,50,0.5)'); }
  if (!night) for (let i = 0; i < 7; i++) { const bx = (100 + t * 50 + i * 60) % W, by = 500 + Math.sin(i * 1.7) * 60 + Math.sin(t * 2 + i) * 6; c.strokeStyle = 'rgba(30,20,30,0.8)'; c.lineWidth = 3; c.beginPath(); c.moveTo(bx - 14, by); c.quadraticCurveTo(bx - 6, by - 8 * Math.abs(Math.sin(t * 6 + i)), bx, by); c.quadraticCurveTo(bx + 6, by - 8 * Math.abs(Math.sin(t * 6 + i)), bx + 14, by); c.stroke(); }
  c.restore();
  if (!night) { c.fillStyle = vgrad(c, 1100, H, [[0, 'rgba(255,200,150,0)'], [1, 'rgba(255,190,140,0.18)']]); c.fillRect(0, 1100, W, H - 1100); }
};

// ---------------- title: lift doors open on the title ----------------
SHOTS.title = (seg, t, d, T) => {
  const c = ctx; const o = eOut((t - 1.4) / 2.2), gap = o * 560;
  // inside
  c.fillStyle = vgrad(c, 0, H, [[0, '#120d0a'], [1, '#050302']]); c.fillRect(0, 0, W, H);
  glow(c, W / 2, 380, 900, 'rgba(255,190,120,0.35)', o);
  lightBeam(c, W / 2, 240, 300, W / 2, 1500, 1100, '255,200,140', 0.12 * o);
  const ta = ramp(t, 2.2, 3.6);
  c.save(); c.globalAlpha = ta; c.textAlign = 'center'; c.fillStyle = '#f3e7cf'; c.shadowColor = 'rgba(255,190,120,0.6)'; c.shadowBlur = 50;
  c.font = F(700, 150, 'serif'); c.fillText('रात्री', W / 2, 820); c.font = F(700, 136, 'serif'); c.fillText('दोन वाजता', W / 2, 990); c.restore();
  c.save(); c.globalAlpha = ta; c.fillStyle = '#ffb02e'; c.fillRect(W / 2 - 90, 1050, 180, 4); c.restore();
  text(c, 'एका लिफ्ट कंपनीची गोष्ट', W / 2, 1140, F(300, 50), '#e0d2b8', 'center', ramp(t, 3.4, 4.6));
  text(c, 'AIEC Elevator OS', W / 2, 1230, F(600, 36), '#c9a46a', 'center', ramp(t, 4.4, 5.6), 4);
  particles(c, T, 50, '255,220,170', 14, 1.6, 5, 300, 1600);
  // doors
  steel(c, -gap, 0, W / 2, H, 0.42); steel(c, W / 2 + gap, 0, W / 2, H, 0.4);
  const hl = (T * 0.15) % 1.6 - 0.3; c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = hgrad(c, (hl - 0.15) * W, (hl + 0.15) * W, [[0, 'rgba(255,255,255,0)'], [0.5, 'rgba(255,255,255,0.10)'], [1, 'rgba(255,255,255,0)']]); c.fillRect(-gap, 0, W / 2, H); c.fillRect(W / 2 + gap, 0, W / 2, H); c.restore();
  c.fillStyle = '#050505'; c.fillRect(W / 2 - 3 - gap, 0, 3, H); c.fillRect(W / 2 + gap, 0, 3, H);
  // frame + indicator
  c.fillStyle = '#0b0b0d'; c.fillRect(0, 0, W, 150); fillRR(c, W / 2 - 110, 40, 220, 80, 12, '#000'); c.save(); c.shadowColor = '#ff7a2e'; c.shadowBlur = 16; text(c, '▼ २', W / 2, 100, F(700, 52), '#ff8c3a'); c.restore();
  text(c, 'ALL INDIA ELEVATORS COMPANY प्रस्तुत', W / 2, 960, F(600, 30), '#d8d2c4', 'center', ramp(t, 0.2, 0.8) * (1 - ramp(t, 1.2, 1.6)), 2);
};

// ---------------- chapter card: lift floor indicator ----------------
SHOTS.chapter = (seg, t, d, T) => {
  const c = ctx, p = seg.params, warm = p.warm;
  c.fillStyle = '#030305'; c.fillRect(0, 0, W, H);
  glow(c, W / 2, 760, 700, warm ? 'rgba(255,170,80,0.18)' : 'rgba(80,120,200,0.14)');
  const a = ramp(t, 0.1, 0.6);
  c.save(); c.globalAlpha = a;
  steel(c, 330, 470, 420, 600, 0.28); c.strokeStyle = 'rgba(255,255,255,0.12)'; c.lineWidth = 3; c.strokeRect(330, 470, 420, 600);
  fillRR(c, 380, 530, 320, 300, 18, '#020202');
  const roll = eOut((t - 0.2) / 0.7); c.save(); rr(c, 380, 530, 320, 300, 18); c.clip();
  const col = warm ? '#ffb02e' : '#ff5a36'; c.shadowColor = col; c.shadowBlur = 40;
  const prev = DIG[Math.max(0, DIG.indexOf(p.n) - 1)]; text(c, prev, 540, 760 - roll * 300, F(400, 260, 'tiro'), col, 'center', 1 - roll); text(c, p.n, 540, 760 + (1 - roll) * 300, F(400, 260, 'tiro'), col);
  c.restore();
  const ar = (t * 1.5) % 1; c.fillStyle = col; c.globalAlpha = a * (1 - ar); c.beginPath(); c.moveTo(540, 900 - ar * 30); c.lineTo(580, 950 - ar * 30); c.lineTo(500, 950 - ar * 30); c.fill(); c.globalAlpha = a;
  c.fillStyle = '#111'; c.beginPath(); c.arc(540, 1010, 30, 0, 7); c.fill(); c.strokeStyle = col; c.lineWidth = 3; c.stroke();
  c.restore();
  text(c, p.k, W / 2, 1230, F(400, 36), warm ? '#d9b27a' : '#9fb0c8', 'center', ramp(t, 0.5, 1.0), 6);
  c.save(); c.globalAlpha = ramp(t, 0.7, 1.3); c.shadowColor = warm ? 'rgba(255,180,90,0.5)' : 'rgba(120,160,255,0.4)'; c.shadowBlur = 30; text(c, p.t, W / 2, 1380, F(700, 128, 'serif'), '#f2ead8'); c.restore();
  text(c, p.s, W / 2, 1470, F(300, 40), '#bdb3a0', 'center', ramp(t, 1.2, 1.8));
};

// ---------------- window: Rajesh alone at the glass ----------------
SHOTS.window = (seg, t, d, T) => {
  const c = ctx, p = seg.params, dawn = p.tod === 'dawn';
  c.save(); pushIn(c, t, d, 1.02, 1.08, 700, 900);
  nightWindow(c, 0, 0, W, H, T, { dawn, rain: false });
  // glass mullions
  c.fillStyle = '#04060a'; c.fillRect(0, 0, W, 60); c.fillRect(360, 0, 18, H); c.fillRect(0, 1500, W, 26);
  if (p.rain) { const r = rnd(12); for (let i = 0; i < 160; i++) { const x = r() * W, y0 = r() * H, sp = 20 + r() * 80, y = (y0 + t * sp) % H, s = 3 + r() * 7; c.fillStyle = 'rgba(200,215,240,0.18)'; c.beginPath(); c.ellipse(x, y, s * 0.6, s, 0, 0, 7); c.fill(); if (r() < 0.3) { c.strokeStyle = 'rgba(200,215,240,0.12)'; c.lineWidth = 2; c.beginPath(); c.moveTo(x, y - s); c.lineTo(x + Math.sin(i) * 4, y - s - 60); c.stroke(); } } }
  // room reflection haze
  c.fillStyle = vgrad(c, 0, H, [[0, 'rgba(0,0,0,0.15)'], [1, 'rgba(0,0,0,0.6)']]); c.fillRect(0, 0, W, H);
  const rim = dawn ? 'rgba(255,190,140,0.55)' : 'rgba(120,160,230,0.5)';
  const hp = rimPerson(c, 700, 2050, 1500, { color: '#020306', heavy: true, glasses: 0, armR: p.phone ? 'ear' : undefined, tilt: -0.05 }, rim, -6, -4, 8);
  if (p.phone) { glow(c, hp.headX + 92, hp.headY + 20, 140, dawn ? 'rgba(255,220,180,0.35)' : 'rgba(110,170,255,0.45)', 0.8 + 0.2 * Math.sin(T * 9)); }
  c.restore();
};

// ---------------- desk scenes ----------------
const WHO = {
  vikram: { o: {}, rim: '255,120,90' }, sneha: { o: { female: true, bun: true }, rim: '255,190,140' }, kavita: { o: { female: true, longhair: true }, rim: '255,180,150' },
  deepak: { o: { glasses: 'rgba(200,220,255,0.6)' }, rim: '255,170,120' }, rajesh: { o: { heavy: true, glasses: 'rgba(255,230,200,0.6)' }, rim: '255,200,140' }, santosh: { o: { helmet: '#c88a1d' }, rim: '255,170,120' },
};
function bubble(c, x, y, s, k, col = '#1f2c34', tcol = '#e9edef', w0) { if (k <= 0) return; c.save(); c.globalAlpha *= clamp(k * 1.5); c.font = F(600, 30); const w = w0 || c.measureText(s).width + 50; c.translate(x, y); c.scale(eBack(k), eBack(k)); fillRR(c, -w / 2, -38, w, 76, 20, col); c.beginPath(); c.moveTo(-14, 36); c.lineTo(6, 36); c.lineTo(-20, 58); c.closePath(); c.fill(); text(c, s, 0, 10, F(600, 30), tcol); c.restore(); }
function deskPhone(c, x, y, ringing, T) { const sh = ringing ? Math.sin(T * 70) * 3 : 0; c.save(); c.translate(x + sh, y); fillRR(c, -80, -30, 160, 70, 14, '#14181e'); fillRR(c, -90, -62, 180, 40, 20, '#1d232b'); c.restore(); if (ringing) { for (let i = 0; i < 3; i++) { const ph = (T * 2 + i / 3) % 1; c.strokeStyle = `rgba(255,90,80,${1 - ph})`; c.lineWidth = 4; c.beginPath(); c.arc(x, y - 40, 60 + ph * 70, -2.6, -0.5); c.stroke(); } } }
function filePile(c, x, y, n, seed) { const r = rnd(seed); for (let i = 0; i < n; i++) { const w = 200 + r() * 40, off = (r() - 0.5) * 30; c.fillStyle = ['#c9a979', '#b88f5a', '#d8c39a', '#8a6a44'][i % 4]; c.fillRect(x + off - w / 2, y - i * 22, w, 20); c.fillStyle = 'rgba(0,0,0,0.25)'; c.fillRect(x + off - w / 2, y - i * 22 + 16, w, 4); } }
SHOTS.desk = (seg, t, d, T) => {
  const c = ctx, p = seg.params, mood = p.mood, who = WHO[p.who] || WHO.vikram;
  const chaos = mood === 'chaos', calm = mood === 'calm', angry = mood === 'angry', files = mood === 'files';
  c.save(); const [sx, sy] = chaos ? shake(T, 3) : [0, 0]; c.translate(sx, sy); pushIn(c, t, d, 1.0, 1.06, W / 2, 900);
  // wall / background
  if (calm) {
    c.fillStyle = vgrad(c, 0, H, [[0, '#3a2a1e'], [1, '#140e0a']]); c.fillRect(0, 0, W, H);
    c.fillStyle = vgrad(c, 120, 900, [[0, '#ffe2b0'], [1, '#f2a76a']]); c.fillRect(60, 140, 420, 760); c.fillStyle = '#2a1d14'; c.fillRect(262, 140, 14, 760); c.fillRect(60, 500, 420, 12);
    godRays(c, 270, 520, 0.55, 0.5, 1500, '255,210,150', 0.12, 6, T); glow(c, 270, 520, 600, 'rgba(255,200,130,0.3)');
    c.fillStyle = '#1a2a14'; for (let i = 0; i < 9; i++) { c.beginPath(); c.ellipse(900 + Math.sin(i) * 50, 860 - i * 40, 26, 70, i * 0.7 + Math.sin(T + i) * 0.05, 0, 7); c.fill(); } c.fillStyle = '#3a2416'; c.fillRect(860, 880, 90, 120);
  } else {
    c.fillStyle = vgrad(c, 0, H, chaos || angry ? [[0, '#1c1f26'], [1, '#08090c']] : [[0, '#1d1a17'], [1, '#090807']]); c.fillRect(0, 0, W, H);
    // shelves of binders
    for (let s = 0; s < 3; s++) { const y = 300 + s * 230; c.fillStyle = '#0d0e11'; c.fillRect(60, y + 150, 960, 16); const r = rnd(20 + s); let x = 80; while (x < 1000) { const bw = 40 + r() * 30; c.fillStyle = ['#2a3140', '#3a2a22', '#22302a', '#33302a'][Math.floor(r() * 4)]; c.fillRect(x, y + 150 - 120 - r() * 30, bw, 150); x += bw + 4; } }
    // harsh tube light
    const fl = chaos ? (Math.sin(T * 37) > 0.85 ? 0.5 : 1) : 1; c.fillStyle = `rgba(220,235,255,${0.9 * fl})`; c.fillRect(300, 120, 480, 14); glow(c, 540, 128, 700, `rgba(200,220,255,${0.18 * fl})`);
  }
  // character
  const o = Object.assign({ color: '#030406' }, who.o);
  if (angry) {
    const k = speakingWho(seg, t) === 'VIKRAM';
    rimPerson(c, 330, 1700, 1250, Object.assign({}, o, { armR: { to: [560 + (k ? Math.sin(T * 8) * 10 : 0), 830], via: [470, 760] } }), `rgba(${who.rim},0.5)`);
    rimPerson(c, 800, 1720, 1150, Object.assign({ color: '#030406' }, WHO.santosh.o, { tilt: 0.18, armL: { to: [700, 1080] } }), 'rgba(255,170,120,0.35)');
  } else {
    const arm = calm ? { armR: { to: [690, 840], via: [720, 1000] } } : files ? { armL: { to: [450, 700], via: [330, 900] } } : chaos ? { armL: 'ear', armR: { to: [760, 1150] } } : {};
    rimPerson(c, 540, 1760, 1360, Object.assign({}, o, arm, { tilt: files ? -0.12 : 0 }), `rgba(${who.rim},0.55)`, 0, -6, 8);
    if (calm) { fillRR(c, 650, 800, 70, 60, 10, '#e9e0d0'); for (let i = 0; i < 3; i++) { const ph = (t * 0.4 + i / 3) % 1; c.strokeStyle = `rgba(255,255,255,${0.3 * (1 - ph)})`; c.lineWidth = 4; c.beginPath(); c.moveTo(675 + i * 10, 790 - ph * 60); c.quadraticCurveTo(665 + Math.sin(ph * 6 + t) * 12, 760 - ph * 90, 680 + i * 8, 720 - ph * 100); c.stroke(); } }
  }
  // desk
  c.fillStyle = vgrad(c, 1180, 1300, [[0, calm ? '#5a3d26' : '#2a2520'], [1, calm ? '#2e1f14' : '#16130f']]); c.beginPath(); c.moveTo(-40, 1200); c.lineTo(W + 40, 1200); c.lineTo(W + 40, H); c.lineTo(-40, H); c.closePath(); c.fill();
  c.fillStyle = calm ? 'rgba(255,210,150,0.35)' : 'rgba(200,210,230,0.15)'; c.fillRect(-40, 1200, W + 80, 5);
  if (calm) {
    // laptop back + glow
    c.save(); c.translate(540, 1210); c.fillStyle = '#c9ccd2'; c.beginPath(); c.moveTo(-260, 0); c.lineTo(260, 0); c.lineTo(230, -290); c.lineTo(-230, -290); c.closePath(); c.fill(); brandMark(c, -32, -180, 64); c.restore();
    glow(c, 540, 900, 500, 'rgba(120,200,255,0.18)');
    fillRR(c, 820, 1150, 110, 70, 12, '#efe6d6'); c.fillStyle = '#7a4a22'; c.beginPath(); c.ellipse(875, 1158, 44, 10, 0, 0, 7); c.fill();
  } else if (files) {
    filePile(c, 200, 1300, 14, 3); filePile(c, 880, 1310, 11, 4); fillRR(c, 440, 1250, 200, 120, 12, '#222831'); for (let i = 0; i < 9; i++) fillRR(c, 456 + (i % 3) * 62, 1262 + Math.floor(i / 3) * 36, 50, 28, 6, '#3a4250');
    // big counter
    const pulse = 0.85 + 0.15 * Math.sin(T * 4);
    c.save(); c.globalAlpha = ramp(t, 0.6, 1.4); fillRR(c, 140, 230, 800, 230, 30, 'rgba(40,8,10,0.75)'); c.strokeStyle = 'rgba(255,77,79,0.6)'; c.lineWidth = 3; c.stroke();
    text(c, p.counterLabel || '', W / 2, 300, F(600, 38), '#ffb3b3'); c.shadowColor = 'rgba(255,60,60,0.8)'; c.shadowBlur = 30 * pulse; text(c, p.counter || '', W / 2, 410, F(700, 96), '#ff5b5b'); c.restore();
  } else {
    deskPhone(c, 820, 1300, chaos && Math.sin(T * 2.2) > -0.3, T); fillRR(c, 120, 1250, 300, 200, 6, '#d8d2c4'); c.fillStyle = '#9a9488'; for (let i = 0; i < 7; i++) c.fillRect(140, 1280 + i * 22, 220 - (i % 3) * 30, 4);
    // monitor glow edge
    glow(c, 980, 1000, 400, chaos ? 'rgba(255,80,70,0.18)' : 'rgba(120,180,255,0.15)');
  }
  c.restore();
  // chaos overlay: popping notifications
  if (chaos && p.bubbles) { const pos = [[300, 330], [780, 420], [250, 560], [820, 640], [330, 780], [760, 860], [290, 1010], [800, 1080], [540, 240]]; p.bubbles.forEach((b, i) => { const at = 0.6 + i * (d * 0.62 / p.bubbles.length); const k = clamp((t - at) / 0.35); const out = 1 - ramp(t, at + d * 0.3, at + d * 0.3 + 0.4); const [x, y] = pos[i % pos.length]; bubble(ctx, x + Math.sin(T * 2 + i) * 6, y, b, k * out, i % 3 === 0 ? '#5a1d1d' : '#1f2c34'); if (k > 0 && out > 0) badge(ctx, x + 160, y - 40, i + 3); }); ctx.fillStyle = `rgba(255,40,30,${0.05 + 0.05 * Math.sin(T * 5)})`; ctx.fillRect(0, 0, W, H); }
};

// ---------------- bike ride ----------------
SHOTS.bike = (seg, t, d, T) => {
  const c = ctx, p = seg.params, wx = p.weather, heat = wx === 'heat', night = wx === 'night';
  const sky = heat ? [[0, '#f6e7c4'], [0.5, '#f2d49a'], [1, '#e2b97c']] : night ? [[0, '#03060f'], [1, '#0d1a2e']] : [[0, '#9cc3e4'], [0.6, '#f4d6b0'], [1, '#f0b98a']];
  c.fillStyle = vgrad(c, 0, H, sky); c.fillRect(0, 0, W, H);
  if (heat) { glow(c, 820, 360, 700, 'rgba(255,255,230,0.9)'); c.fillStyle = '#fffef4'; c.beginPath(); c.arc(820, 360, 90, 0, 7); c.fill(); godRays(c, 820, 360, Math.PI * 0.75, 1.6, 1400, '255,250,220', 0.1, 7, T); }
  if (!heat && !night) { glow(c, 260, 700, 600, 'rgba(255,220,170,0.6)'); }
  // parallax layers
  const L1 = (t * 120) % 600, L2 = (t * 380) % 900;
  c.save(); c.translate(-L1, 0); for (let k = 0; k < 3; k++) skyline(c, 1120, 250, 650, night ? '#081020' : heat ? 'rgba(170,140,100,0.55)' : 'rgba(120,120,150,0.55)', 300 + (k % 2), night ? 0.25 : 0, '255,200,120', 70, 160, k * 600 - 40, k * 600 + 600); c.restore();
  c.save(); c.translate(-L2, 0); for (let k = 0; k < 3; k++) { const r = rnd(500 + (k % 2)); let x = k * 900; while (x < k * 900 + 900) { const w = 140 + r() * 120, h = 260 + r() * 220; c.fillStyle = night ? '#050912' : heat ? '#8f6e4a' : '#6f5a5a'; c.fillRect(x, 1250 - h, w, h); c.fillStyle = ['#c0392b', '#2471a3', '#d4ac0d', '#1e8449'][Math.floor(r() * 4)]; c.globalAlpha = night ? 0.8 : 0.6; c.fillRect(x + 10, 1250 - h + 30, w - 20, 50); c.globalAlpha = 1; if (night) glow(c, x + w / 2, 1250 - h + 55, 120, 'rgba(255,200,120,0.35)'); x += w + 20 + r() * 30; } } c.restore();
  if (night) for (let i = 0; i < 5; i++) { const x = W - ((t * 1300 + i * 330) % (W + 400)); c.strokeStyle = '#020408'; c.lineWidth = 10; c.beginPath(); c.moveTo(x, 1300); c.lineTo(x, 700); c.stroke(); glow(c, x + 40, 700, 220, 'rgba(255,190,100,0.55)'); }
  // road
  c.fillStyle = night ? '#07090d' : heat ? '#5b4a3a' : '#4a4448'; c.fillRect(0, 1250, W, H - 1250);
  for (let i = 0; i < 8; i++) { const x = W - ((t * 1700 + i * 260) % (W + 300)); c.fillStyle = night ? 'rgba(255,220,150,0.5)' : 'rgba(255,240,200,0.7)'; c.fillRect(x, 1520, 140, 10); }
  if (heat) { c.save(); c.globalAlpha = 0.25; for (let i = 0; i < 14; i++) { const y = 1260 + i * 16; c.strokeStyle = 'rgba(255,240,210,0.5)'; c.lineWidth = 2; c.beginPath(); for (let x = 0; x <= W; x += 20) c.lineTo(x, y + Math.sin(x * 0.03 + T * 6 + i) * 4); c.stroke(); } c.restore(); }
  // bike + rider
  const bx = 470 + Math.sin(t * 1.1) * 30, by = 1430 + Math.sin(t * 14) * 3, ink = night ? '#020305' : '#0c0a09';
  c.save(); c.translate(bx, by); c.fillStyle = ink; c.strokeStyle = ink;
  [[-220, 0], [230, 0]].forEach(([wx2]) => { c.lineWidth = 26; c.beginPath(); c.arc(wx2, 0, 96, 0, 7); c.stroke(); c.lineWidth = 8; for (let k = 0; k < 5; k++) { const an = k * Math.PI * 0.4 + t * 14; c.beginPath(); c.moveTo(wx2, 0); c.lineTo(wx2 + Math.cos(an) * 70, Math.sin(an) * 70); c.stroke(); } c.beginPath(); c.arc(wx2, 0, 22, 0, 7); c.fill(); });
  c.lineWidth = 14; c.beginPath(); c.arc(-220, 0, 120, Math.PI * 1.05, Math.PI * 1.6); c.stroke(); c.beginPath(); c.arc(230, 0, 118, Math.PI * 1.25, Math.PI * 1.75); c.stroke();
  c.beginPath(); c.moveTo(230, 0); c.lineTo(160, -230); c.lineTo(166, -232); c.lineTo(236, 0); c.fill(); c.lineWidth = 18; c.beginPath(); c.moveTo(230, 0); c.lineTo(162, -228); c.stroke();
  fillRR(c, -90, -120, 190, 110, 26, ink); c.beginPath(); c.moveTo(-220, 0); c.lineTo(-100, -60); c.lineTo(-60, -40); c.lineTo(-200, 10); c.fill();
  c.beginPath(); c.ellipse(60, -170, 120, 50, -0.08, 0, 7); c.fill(); fillRR(c, -230, -205, 230, 50, 22, ink); c.beginPath(); c.moveTo(-250, -195); c.lineTo(-120, -205); c.lineTo(-90, -120); c.lineTo(-230, -110); c.fill();
  c.lineWidth = 16; c.lineCap = 'round'; c.beginPath(); c.moveTo(-60, -40); c.quadraticCurveTo(-200, -20, -300, -70); c.stroke(); c.beginPath(); c.moveTo(150, -250); c.lineTo(110, -268); c.stroke();
  c.beginPath(); c.arc(198, -200, 30, 0, 7); c.fill();
  c.fillStyle = heat ? '#a5741a' : '#151515'; fillRR(c, -330, -230, 120, 64, 10, c.fillStyle);
  c.restore();
  person(c, bx - 60, by - 30, 640, { color: ink, armR: { to: [bx + 112, by - 262], via: [bx + 40, by - 330] }, helmet: '#c88a1d', lean: 0.16, sit: 0.7 });
  if (p.siren) { const ph = Math.sin(T * 12) > 0; fillRR(c, bx + 90, by - 330, 56, 92, 10, ph ? '#ff2d2d' : '#5a0d0d'); glow(c, bx + 118, by - 284, 280, ph ? 'rgba(255,40,40,0.6)' : 'rgba(80,0,0,0.2)'); }
  c.save(); c.globalCompositeOperation = 'lighter'; const hg = c.createLinearGradient(bx + 220, 0, W, 0); hg.addColorStop(0, `rgba(255,245,220,${night ? 0.55 : 0.15})`); hg.addColorStop(1, 'rgba(255,245,220,0)'); c.fillStyle = hg; c.beginPath(); c.moveTo(bx + 220, by - 200); c.lineTo(W, by - 400); c.lineTo(W, by + 180); c.closePath(); c.fill(); c.restore(); glow(c, bx + 228, by - 200, 70, night ? 'rgba(255,250,230,0.9)' : 'rgba(255,250,230,0.3)');
  if (heat) particles(c, T, 70, '255,240,200', 8, 2, 40, 900, 1600);
};

// ---------------- lobby with lift door ----------------
SHOTS.lobby = (seg, t, d, T) => {
  const c = ctx, p = seg.params; const alarm = p.alarm && Math.sin(T * 7) > 0;
  c.save(); pushIn(c, t, d, 1.0, 1.05, W / 2, 1000);
  const night = p.who === 'rambhau';
  c.fillStyle = vgrad(c, 0, H, night ? [[0, '#14161b'], [1, '#07080a']] : [[0, '#6d6458'], [1, '#2c2620']]); c.fillRect(0, 0, W, H);
  c.fillStyle = night ? '#1a1c22' : '#867b6c'; c.fillRect(0, 0, W, 300);
  // floor
  c.fillStyle = vgrad(c, 1480, H, night ? [[0, '#1c1e24'], [1, '#08090b']] : [[0, '#9a8e7c'], [1, '#4a4036']]); c.fillRect(0, 1480, W, H - 1480);
  c.strokeStyle = 'rgba(255,255,255,0.06)'; c.lineWidth = 2; for (let i = -6; i < 8; i++) { c.beginPath(); c.moveTo(540 + i * 60, 1480); c.lineTo(540 + i * 260, H); c.stroke(); }
  // door
  fillRR(c, 270, 480, 540, 1010, 6, '#0d0e10'); steel(c, 300, 560, 238, 920, night ? 0.45 : 0.75); steel(c, 542, 560, 238, 920, night ? 0.42 : 0.7);
  fillRR(c, 440, 470, 200, 70, 10, '#000'); const fl = night ? (Math.floor(T * 1.2) % 2 ? '३' : '४') : 'G'; c.save(); c.shadowColor = '#ff5a36'; c.shadowBlur = 14; text(c, fl, 540, 525, F(700, 48), '#ff5a36'); c.restore();
  fillRR(c, 860, 940, 60, 150, 10, '#2a2c30'); c.fillStyle = '#999'; c.beginPath(); c.arc(890, 985, 14, 0, 7); c.fill(); c.beginPath(); c.arc(890, 1045, 14, 0, 7); c.fill();
  // reflection
  c.save(); c.globalAlpha = 0.18; c.translate(0, 2970); c.scale(1, -1); steel(c, 300, 1480, 480, 400, 0.6); c.restore();
  if (p.alarm) { const a = alarm ? 1 : 0.2; c.fillStyle = `rgba(255,40,30,${a})`; c.beginPath(); c.arc(860, 400, 26, 0, 7); c.fill(); glow(c, 860, 400, 320, `rgba(255,40,30,${0.6 * a})`); c.fillStyle = `rgba(255,30,20,${0.08 * a})`; c.fillRect(0, 0, W, H); bellIcon(c, 860, 330, 40, `rgba(255,120,100,${a})`); }
  if (p.qr) { const g = 0.6 + 0.4 * Math.sin(T * 3); fillRR(c, 120, 860, 140, 210, 14, '#f4efe6'); fillRR(c, 120, 860, 140, 44, 14, '#ffb02e'); text(c, 'AIEC', 190, 892, F(700, 24), '#0f2a3d'); qr(c, 140, 920, 100, 3); text(c, 'SOS · स्कॅन', 190, 1052, F(600, 16), '#334'); glow(c, 190, 960, 220, `rgba(255,190,90,${0.25 * g})`); }
  // people
  if (p.who === 'santosh') {
    rimPerson(c, 210, 1800, 1150, { color: '#0a0806', helmet: '#c88a1d', armR: { to: [360, 1030] } }, 'rgba(255,220,170,0.5)');
    fillRR(c, 340, 980, 90, 120, 4, '#efe9dc');
    const wave = speakingWho(seg, t) === 'SECRETARY' ? Math.sin(T * 10) * 0.3 : 0; rimPerson(c, 880, 1820, 1180, { color: '#0a0806', kurta: true, heavy: true, armL: { to: [720 + wave * 100, 900] } }, 'rgba(255,220,170,0.45)');
  } else {
    const scanning = p.qr; const ph = rimPerson(c, 330, 1880, 1240, { color: '#020304', cap: true, face: -1, armL: scanning ? { to: [220, 980], via: [250, 1100] } : 'ear' }, alarm ? 'rgba(255,90,70,0.6)' : 'rgba(180,200,230,0.4)');
    if (scanning) { fillRR(c, 200, 950, 60, 100, 10, '#0b0c10'); lightBeam(c, 230, 990, 10, 190, 960, 200, '120,255,200', 0.25 + 0.15 * Math.sin(T * 8)); }
    else if (p.crowd) fillRR(c, ph.headX + 70, ph.headY + 10, 40, 70, 6, '#ddd6c6');
    if (p.crowd) { const sh = speakingWho(seg, t) === 'JOSHI' ? Math.sin(T * 9) * 8 : 0; rimPerson(c, 820, 1900, 1200, { color: '#020304', heavy: true, glasses: 'rgba(255,200,180,0.5)', armL: { to: [640 + sh, 900] } }, 'rgba(255,90,70,0.45)'); person(c, 1040, 1920, 1100, { color: '#020304', female: true, bun: true }); person(c, 620, 1960, 900, { color: '#020304', armR: 'up' }); }
  }
  c.restore();
};

// ---------------- inside the stuck cabin ----------------
SHOTS.lift_in = (seg, t, d, T) => {
  const c = ctx, p = seg.params, open = p.mode === 'open';
  const oAt = open ? A(seg, 0, 0.62) : 0, oa = open ? eOut((t - oAt) / 1.8) : 0, gap = oa * 270;
  const flick = open ? 1 : (Math.sin(T * 23) > 0.9 ? 0.4 : 1);
  c.save(); pushIn(c, t, d, 1.0, open ? 1.04 : 1.08, W / 2, 1000);
  c.fillStyle = '#050405'; c.fillRect(0, 0, W, H);
  // walls in perspective
  c.fillStyle = vgrad(c, 0, H, [[0, '#1d1814'], [1, '#0b0907']]); c.beginPath(); c.moveTo(0, 0); c.lineTo(270, 360); c.lineTo(270, 1560); c.lineTo(0, H); c.fill(); c.beginPath(); c.moveTo(W, 0); c.lineTo(810, 360); c.lineTo(810, 1560); c.lineTo(W, H); c.fill();
  c.fillStyle = '#151210'; c.beginPath(); c.moveTo(0, H); c.lineTo(270, 1560); c.lineTo(810, 1560); c.lineTo(W, H); c.fill();
  c.fillStyle = '#100d0b'; c.beginPath(); c.moveTo(0, 0); c.lineTo(270, 360); c.lineTo(810, 360); c.lineTo(W, 0); c.fill();
  // doors (back wall)
  c.save(); c.beginPath(); c.rect(270, 360, 540, 1200); c.clip();
  if (oa > 0) { c.fillStyle = vgrad(c, 360, 1560, [[0, '#c9b28a'], [1, '#6a5a44']]); c.fillRect(270, 360, 540, 1200); glow(c, 540, 900, 600, 'rgba(255,240,200,0.9)', oa);
    rimPerson(c, 560, 1640, 1180, { color: '#0a0806', helmet: '#d79a24', armR: { to: [690, 820] } }, 'rgba(255,255,230,0.0)');
    c.save(); c.globalCompositeOperation = 'lighter'; c.translate(700, 830); c.rotate(Math.PI * 0.62 + Math.sin(T) * 0.05); const g = c.createLinearGradient(0, 0, 1200, 0); g.addColorStop(0, `rgba(255,250,230,${0.6 * oa})`); g.addColorStop(1, 'rgba(255,250,230,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(0, -10); c.lineTo(1200, -260); c.lineTo(1200, 260); c.lineTo(0, 10); c.fill(); c.restore(); }
  steel(c, 270 - gap, 360, 270, 1200, 0.22 * flick + oa * 0.1); steel(c, 540 + gap, 360, 270, 1200, 0.2 * flick + oa * 0.1); c.fillStyle = '#000'; c.fillRect(538 - gap, 360, 4 + gap * 2 > 4 ? 4 : 4, 1200);
  c.restore();
  // COP panel
  fillRR(c, 830, 760, 70, 300, 8, '#1a1a1c'); for (let i = 0; i < 6; i++) { c.fillStyle = i === 2 && !open ? '#ff3b30' : '#444'; c.beginPath(); c.arc(865, 800 + i * 44, 12, 0, 7); c.fill(); }
  // emergency lamp
  const el = open ? 0.3 : flick; fillRR(c, 470, 300, 140, 40, 8, `rgba(255,190,90,${0.6 * el})`); glow(c, 540, 330, 700, `rgba(255,170,70,${0.28 * el})`);
  if (open) { c.fillStyle = `rgba(255,240,210,${0.85})`; c.fillRect(380, 368, 320, 14); glow(c, 540, 380, 800, `rgba(255,240,210,${0.25 * ramp(t, 3.5, 4.5)})`); }
  // aaji + child (foreground)
  const rim = open ? `rgba(255,240,210,${0.4 + 0.4 * oa})` : `rgba(255,170,80,${0.55 * flick})`;
  const run = open ? ramp(t, segLine(seg, 1) - 0.2, segLine(seg, 1) + 0.8) : 0;
  rimPerson(c, 240, 2060, open ? lerp(1120, 1450, ramp(t, segLine(seg, 2) - 0.6, segLine(seg, 2) + 0.6)) : 1120, { color: '#050302', saree: true, bun: true, pallu: true, face: 1, armR: open ? undefined : { to: [520, 1640] } }, rim);
  const breath = Math.sin(T * (p.again ? 2.2 : 3.8)) * 6;
  rimPerson(c, lerp(560, 640, run), lerp(1990, 1760, run) + (open ? 0 : breath), open ? lerp(780, 820, run) : 780, { color: '#050302', child: true, armL: open && run > 0.2 ? 'up' : { to: [380, 1600] }, armR: open && run > 0.2 ? 'up' : undefined, stride: run > 0 && run < 1 ? Math.sin(T * 14) : 0 }, rim);
  if (open) particles(c, T, 60, '255,240,210', 27, 1.8, 6);
  c.restore();
  if (!open) { const hb = Math.pow(Math.max(0, Math.sin(T * Math.PI * 1.4)), 12); ctx.fillStyle = `rgba(0,0,0,${0.25 * hb})`; ctx.fillRect(0, 0, W, H); }
};

// ---------------- helpdesk (over-the-shoulder) ----------------
SHOTS.helpdesk = (seg, t, d, T) => {
  const c = ctx, calm = seg.params.state === 'calm';
  c.save(); pushIn(c, t, d, 1.0, 1.06, W / 2, 800);
  c.fillStyle = vgrad(c, 0, H, [[0, calm ? '#101b26' : '#14100f'], [1, '#050608']]); c.fillRect(0, 0, W, H);
  // monitor
  fillRR(c, 60, 220, 960, 700, 20, '#0a0b0d'); c.save(); rr(c, 80, 240, 920, 660, 12); c.clip(); c.translate(80, 240); const w = 920, h = 660;
  if (!calm) {
    c.fillStyle = '#1b1d22'; c.fillRect(0, 0, w, h); c.fillStyle = '#2a2d33'; c.fillRect(0, 0, w, 70); text(c, 'टेक्निशियन यादी — रजिस्टर (स्कॅन)', 30, 48, F(600, 30), '#d0d4da', 'left');
    const rows = [['रमेश', '९८२२० ••••', 'दुसऱ्या साईटवर', '#ffb347'], ['निलेश', '९७६५४ ••••', 'उत्तर नाही', '#ff6b6b'], ['सुनील', '९०११२ ••••', '१५ किमी दूर', '#ffb347'], ['नितीन', '८८०५५ ••••', 'स्विच ऑफ', '#ff6b6b']];
    rows.forEach(([a, b, s, col], i) => { const y = 100 + i * 120; const r0 = A(seg, 1, 0.15 + i * 0.2), k = ramp(t, r0, r0 + 0.3); c.fillStyle = '#23262c'; c.fillRect(20, y, w - 40, 100); text(c, a, 50, y + 62, F(700, 34), '#e4e6ea', 'left'); text(c, b, 260, y + 62, F(400, 30), '#9aa1ab', 'left'); if (k > 0) { text(c, s, w - 50, y + 62, F(700, 30), col, 'right', k); c.strokeStyle = `rgba(255,107,107,${0.6 * k})`; c.lineWidth = 4; c.beginPath(); c.moveTo(40, y + 50); c.lineTo(40 + (w - 360) * k, y + 50); c.stroke(); } });
    const blink = Math.sin(T * 8) > 0; c.fillStyle = blink ? '#e5484d' : '#5a1d1d'; fillRR(c, 20, h - 80, w - 40, 60, 10, blink ? '#5a1d1d' : '#2a1414'); text(c, '📞 लाईन १ — ग्राहक होल्डवर · ०२:१४', w / 2, h - 38, F(600, 28), '#ffb3b3');
  } else {
    c.fillStyle = '#0c1824'; c.fillRect(0, 0, w, h);
    const fl = Math.sin(T * 6) > 0 ? 1 : 0.7; fillRR(c, 20, 20, w - 40, 110, 14, `rgba(229,72,77,${fl})`); text(c, '🚨 RED ALERT · प्रवासी अडकले (SOS — QR)', w / 2, 92, F(700, 34), '#fff');
    text(c, 'साई निसर्ग सोसायटी, बाणेर · लिफ्ट B', 40, 190, F(700, 32), '#fff', 'left'); text(c, 'पॅसेंजर ८-व्यक्ती · ट्रॅक्शन · मजला ३–४ दरम्यान', 40, 236, F(400, 26), '#9fb6c8', 'left'); text(c, 'शाफ्ट सेफ्टी प्लॅन ✓  ·  कॉलर: जोशी काका', 40, 278, F(400, 26), '#9fb6c8', 'left');
    fillRR(c, 40, 310, 480, 320, 14, '#122a3b'); c.save(); rr(c, 40, 310, 480, 320, 14); c.clip(); c.strokeStyle = '#1d3d55'; c.lineWidth = 8; for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(40, 330 + i * 60); c.lineTo(520, 310 + i * 60); c.stroke(); } pin(c, 330, 470, 26, RED); const mp = ramp(t, 3.0, 6); c.fillStyle = TEAL; c.beginPath(); c.arc(lerp(150, 310, mp), lerp(560, 470, mp), 12, 0, 7); c.fill(); glow(c, lerp(150, 310, mp), lerp(560, 470, mp), 40, 'rgba(61,220,151,0.6)'); text(c, 'अमित · ५०० मी', 150, 610, F(600, 22), '#cfe', 'left'); c.restore();
    const at = A(seg, 0, 0.98), sent = t > at; const press = 1 - 0.05 * Math.exp(-Math.pow((t - at) * 8, 2));
    c.save(); c.translate(720, 400); c.scale(press, press); c.translate(-720, -400); fillRR(c, 550, 330, 340, 140, 18, sent ? '#17905f' : '#e5484d'); text(c, sent ? '✓ डिस्पॅच' : 'SOS डिस्पॅच', 720, 418, F(700, 38), '#fff'); c.restore(); tapFx(c, 720, 400, t, at);
    if (sent) { const k = ramp(t, at + 0.3, at + 0.8); c.globalAlpha = k; text(c, 'ETA ६ मिनिटे', 720, 530, F(700, 40), YEL); text(c, 'ट्रॅकिंग लिंक पाठवली ✓', 720, 590, F(400, 26), '#9fd8bd'); c.globalAlpha = 1; }
  }
  c.restore();
  glow(c, 540, 600, 700, calm ? 'rgba(100,170,230,0.10)' : 'rgba(255,90,80,0.08)');
  // desk + register
  c.fillStyle = vgrad(c, 1000, 1200, [[0, '#24201c'], [1, '#100e0c']]); c.fillRect(0, 1000, W, H - 1000);
  if (!calm) { c.save(); c.translate(640, 1180); c.rotate(-0.08); fillRR(c, -230, -100, 460, 260, 8, '#e8e1cf'); c.fillStyle = '#b7ad96'; c.fillRect(-2, -100, 4, 260); c.fillStyle = '#6a6150'; for (let i = 0; i < 8; i++) { c.fillRect(-210, -70 + i * 28, 180, 3); c.fillRect(20, -70 + i * 28, 170 - (i % 3) * 30, 3); } const fp = (t * 0.9) % 1; c.fillStyle = `rgba(240,234,218,${1 - fp})`; c.beginPath(); c.moveTo(0, -100); c.lineTo(lerp(230, -230, fp), -100 - Math.sin(fp * Math.PI) * 60); c.lineTo(lerp(230, -230, fp), 160 - Math.sin(fp * Math.PI) * 60); c.lineTo(0, 160); c.fill(); c.restore(); }
  else { fillRR(c, 300, 1100, 520, 120, 10, '#1a1d22'); }
  // Pooja (foreground over-shoulder)
  const o = { color: '#020304', female: true, bun: true, face: -1, headset: '#2a2f38', tilt: calm ? 0.02 : -0.15, armR: calm ? { to: [620, 1180] } : { to: [300, 1150], via: [260, 1400] } };
  rimPerson(c, 260, 2300, 1650, o, calm ? 'rgba(110,180,240,0.5)' : 'rgba(255,120,100,0.45)', 4, -6, 8);
  c.restore();
};
