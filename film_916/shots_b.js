// ===== shots part B =====

// ---------------- Deshmukh kaka at his door, angry residents ----------------
SHOTS.door = (seg, t, d, T) => {
  const c = ctx; c.save(); const [sx, sy] = shake(T, 1.5); c.translate(sx, sy); pushIn(c, t, d, 1.0, 1.06, W / 2, 900);
  c.fillStyle = vgrad(c, 0, H, [[0, '#17191e'], [1, '#07080a']]); c.fillRect(0, 0, W, H);
  c.fillStyle = '#0c0d10'; c.fillRect(300, 300, 480, 1240);
  c.fillStyle = vgrad(c, 320, 1540, [[0, '#ffd59a'], [1, '#b8763c']]); c.fillRect(330, 330, 420, 1210);
  glow(c, 540, 800, 700, 'rgba(255,200,130,0.45)');
  c.fillStyle = '#3a2a1c'; c.save(); c.translate(750, 330); c.transform(1, 0.25, 0, 1, 0, 0); c.fillRect(0, 0, 160, 1210); c.restore();
  lightBeam(c, 540, 1540, 420, 540, H, 900, '255,200,130', 0.25);
  // nameplate
  fillRR(c, 820, 700, 170, 70, 8, '#c9a45a'); text(c, 'देशमुख', 905, 748, F(700, 32), '#2a1a0a');
  rimPerson(c, 540, 1560, 1100, { color: '#100a05', kurta: true, heavy: true, glasses: 'rgba(255,240,210,0.8)', armL: { to: [430, 1000] } }, 'rgba(255,220,160,0.0)');
  const k = speakingWho(seg, t) === 'RESIDENT';
  [[150, 2050, 1350, { armR: { to: [380 + (k ? Math.sin(T * 9) * 20 : 0), 900], via: [260, 1100] } }], [930, 2080, 1380, { female: true, bun: true, face: 1, armL: { to: [740, 1000] } }], [560, 2250, 1500, { cap: true }]].forEach(([x, y, h, o]) => rimPerson(c, x, y, h, Object.assign({ color: '#020203' }, o), 'rgba(255,190,120,0.45)', 0, -6, 6));
  c.restore();
  const bub = [['लिफ्ट का बंद आहे?', 280, 330, 0.6], ['नंबर द्या!', 800, 260, 1.4], ['दरमहा पैसे देतो!', 300, 520, 2.2], ['१० फोन — उत्तर नाही', 760, 450, 3.4]];
  bub.forEach(([s, x, y, at0], i) => { const at = 0.6 + i * d * 0.17; bubble(ctx, x + Math.sin(T * 3 + at) * 5, y, s, clamp((t - at) / 0.3) * (1 - ramp(t, at + d * 0.3, at + d * 0.3 + 0.5)), '#4a1414', '#ffd6d0'); });
};

// ---------------- machine room: fake signature vs live proof ----------------
SHOTS.machine = (seg, t, d, T) => {
  const c = ctx, proof = seg.params.mode === 'proof';
  c.save(); pushIn(c, t, d, 1.0, 1.06, W / 2, 900);
  c.fillStyle = vgrad(c, 0, H, proof ? [[0, '#1c2a33'], [1, '#0a1014']] : [[0, '#1a1614'], [1, '#080606']]); c.fillRect(0, 0, W, H);
  // traction machine
  c.fillStyle = '#20262b'; fillRR(c, 80, 860, 520, 360, 20, '#20262b'); c.fillStyle = '#2c343a'; c.beginPath(); c.arc(340, 1040, 170, 0, 7); c.fill(); c.strokeStyle = '#11161a'; c.lineWidth = 14; for (let i = 0; i < 5; i++) { c.beginPath(); c.arc(340, 1040, 130 - i * 8, 0, 7); c.stroke(); } c.save(); c.translate(340, 1040); c.rotate(T * (proof ? 0.6 : 0)); c.fillStyle = '#556'; for (let i = 0; i < 6; i++) { c.rotate(Math.PI / 3); c.fillRect(-6, 30, 12, 60); } c.restore();
  c.strokeStyle = '#0b0d0f'; c.lineWidth = 8; for (let i = 0; i < 4; i++) { c.beginPath(); c.moveTo(250 + i * 30, 1040); c.lineTo(250 + i * 30, H); c.stroke(); }
  // controller cabinet + ARD
  fillRR(c, 660, 420, 340, 820, 12, '#2a3036'); c.strokeStyle = '#11161a'; c.lineWidth = 4; c.strokeRect(680, 440, 300, 780);
  fillRR(c, 700, 900, 260, 200, 10, '#14181c'); text(c, 'ARD', 830, 950, F(700, 36), '#aab'); const low = !proof;
  fillRR(c, 730, 980, 200, 90, 8, '#0a0a0a'); c.save(); c.shadowColor = low ? '#ff3b30' : TEAL; c.shadowBlur = 14; text(c, low ? 'BATT LOW' : '२४.६ V', 830, 1040, F(700, low ? 34 : 44), low ? '#ff3b30' : TEAL); c.restore();
  for (let i = 0; i < 8; i++) { c.fillStyle = i % 3 === 0 ? (low ? '#ff3b30' : TEAL) : '#3a4048'; c.beginPath(); c.arc(720 + (i % 4) * 70, 520 + Math.floor(i / 4) * 60, 12, 0, 7); c.fill(); }
  c.fillStyle = 'rgba(255,255,255,0.12)'; c.fillRect(0, 300, W, 8); glow(c, 540, 300, 600, proof ? 'rgba(200,230,255,0.12)' : 'rgba(255,220,170,0.08)');
  if (!proof) {
    rimPerson(c, 380, 2000, 1250, { color: '#030303', helmet: '#c88a1d', armR: { to: [560, 1260] }, armL: { to: [450, 1300] } }, 'rgba(255,200,150,0.35)');
    c.save(); c.translate(500, 1330); c.rotate(-0.15); fillRR(c, -150, -110, 300, 380, 10, '#e9e3d4'); text(c, 'सर्व्हिस चेकलिस्ट', 0, -60, F(700, 26), '#333'); ['ARD', 'गव्हर्नर', 'सेफ्टी गिअर', 'रोप्स'].forEach((s, i) => { text(c, s, -110, -10 + i * 52, F(600, 26), '#333', 'left'); const p = ramp(t, 1 + i * 0.5, 1.3 + i * 0.5); check(c, 90, -18 + i * 52, 30, '#2b6cb0', 1, p); }); const sg = ramp(t, 3.2, 4.2); c.strokeStyle = '#1b3a8a'; c.lineWidth = 4; c.beginPath(); for (let x = 0; x < 200 * sg; x += 4) c.lineTo(-90 + x, 220 + Math.sin(x * 0.12) * 12); c.stroke(); c.restore();
    const a = ramp(t, segLine(seg, 1) + 1.5, segLine(seg, 1) + 2.2); if (a > 0) { c.save(); c.globalAlpha = a; c.translate(830, 760); c.rotate(-0.12); c.strokeStyle = '#ff3b30'; c.lineWidth = 8; rr(c, -220, -70, 440, 140, 16); c.stroke(); text(c, 'बॅटरी डिस्चार्ज', 0, 20, F(700, 56), '#ff3b30'); c.restore(); }
  } else {
    const pAt = A(seg, 0, 0.75);
    // phone camera over the multimeter reading
    device(c, 560, 1140, 520, 900, -0.06, (cc, w, h) => {
      cc.fillStyle = '#111'; cc.fillRect(0, 0, w, h); steel(cc, 0, 0, w, h, 0.35); fillRR(cc, w * 0.2, h * 0.28, w * 0.6, h * 0.36, 16, '#f2c94c'); fillRR(cc, w * 0.27, h * 0.32, w * 0.46, h * 0.12, 8, '#cfd8c8'); text(cc, '24.6V', w / 2, h * 0.42, F(700, 54), '#123');
      cc.strokeStyle = t > pAt ? TEAL : '#fff'; cc.lineWidth = 6; cc.strokeRect(w * 0.15, h * 0.24, w * 0.7, h * 0.44);
      if (t > pAt - 0.05 && t < pAt + 0.15) { cc.fillStyle = 'rgba(255,255,255,0.8)'; cc.fillRect(0, 0, w, h); }
      fillRR(cc, 20, h - 170, w - 40, 140, 20, t > pAt + 0.1 ? 'rgba(23,144,95,0.95)' : 'rgba(0,0,0,0.6)'); text(cc, t > pAt + 0.1 ? '✓ लाईव्ह फोटो पुरावा' : 'ARD व्होल्टेज — फोटो घ्या', w / 2, h - 110, F(700, 28), '#fff'); text(cc, t > pAt + 0.1 ? 'पुढची पायरी उघडली →' : '🔒 पुढची पायरी लॉक', w / 2, h - 66, F(400, 24), '#e0f2ea');
    }, {});
    const sp = ramp(t, A(seg, 1, 0.3), A(seg, 1, 0.3) + 1.6); if (sp > 0) { c.save(); c.globalAlpha = sp; fillRR(c, 110, 200, 860, 300, 30, 'rgba(8,24,18,0.9)'); ring(c, 270, 350, 100, 0.98 * sp, TEAL, 20); text(c, dn(Math.round(98 * sp)), 270, 372, F(700, 64), '#fff'); text(c, 'सेफ्टी स्कोअर', 420, 330, F(700, 40), '#fff', 'left'); text(c, '९८ / १०० · हिरवा', 420, 386, F(600, 34), TEAL, 'left'); text(c, 'फॉर्म A/B लायसन्स: ३० दिवस आधी अलर्ट', 420, 434, F(400, 24), '#a8cbb9', 'left'); c.restore(); }
  }
  c.restore();
};

// ---------------- hospital ----------------
SHOTS.hospital = (seg, t, d, T) => {
  const c = ctx, calm = seg.params.state === 'calm';
  c.save(); const [sx, sy] = calm ? [0, 0] : shake(T, 2); c.translate(sx, sy); pushIn(c, t, d, 1.0, 1.06, W / 2, 1000);
  c.fillStyle = vgrad(c, 0, H, calm ? [[0, '#dfe8ee'], [1, '#8fa3b0']] : [[0, '#2a3036'], [1, '#0c0f12']]); c.fillRect(0, 0, W, H);
  // corridor perspective
  const vx = 540, vy = 820; c.fillStyle = calm ? '#c3d0d8' : '#1d2329'; c.beginPath(); c.moveTo(0, 0); c.lineTo(vx - 160, vy - 220); c.lineTo(vx - 160, vy + 220); c.lineTo(0, H); c.fill(); c.beginPath(); c.moveTo(W, 0); c.lineTo(vx + 160, vy - 220); c.lineTo(vx + 160, vy + 220); c.lineTo(W, H); c.fill();
  c.fillStyle = calm ? '#e9eff3' : '#14181c'; c.fillRect(vx - 160, vy - 220, 320, 440);
  c.fillStyle = calm ? '#b0bec8' : '#101418'; c.beginPath(); c.moveTo(0, H); c.lineTo(vx - 160, vy + 220); c.lineTo(vx + 160, vy + 220); c.lineTo(W, H); c.fill();
  for (let i = 0; i < 5; i++) { const k = i / 5; const y = lerp(40, vy - 210, k), w = lerp(300, 60, k); c.fillStyle = calm ? 'rgba(255,255,255,0.95)' : (Math.sin(T * 6 + i) > 0 ? 'rgba(255,60,50,0.9)' : 'rgba(80,20,20,0.6)'); c.fillRect(vx - w / 2, y, w, lerp(18, 6, k)); }
  // ICU sign
  fillRR(c, 380, 380, 320, 90, 10, calm ? '#1b6e4f' : '#7a1414'); text(c, 'ICU →', 540, 442, F(700, 50), '#fff');
  // stretcher lift doors on left wall
  c.fillStyle = calm ? '#9fb0bb' : '#2f363d'; c.beginPath(); c.moveTo(80, 520); c.lineTo(330, 660); c.lineTo(330, 1180); c.lineTo(80, 1420); c.fill(); c.strokeStyle = calm ? '#6d7f8b' : '#0b0d0f'; c.lineWidth = 6; c.beginPath(); c.moveTo(205, 590); c.lineTo(205, 1300); c.stroke();
  fillRR(c, 120, 440, 150, 60, 8, '#000'); text(c, calm ? '४ ▲' : '४', 195, 485, F(700, 40), calm ? TEAL : (Math.sin(T * 5) > 0 ? '#ff3b30' : '#400'));
  if (!calm) {
    c.fillStyle = 'rgba(255,40,30,0.07)'; c.fillRect(0, 0, W, H);
    // stretcher + people
    c.fillStyle = '#0a0c0e'; fillRR(c, 360, 1420, 520, 50, 10, '#0a0c0e'); c.fillRect(400, 1470, 12, 200); c.fillRect(830, 1470, 12, 200); c.beginPath(); c.ellipse(450, 1400, 60, 34, 0, 0, 7); c.fill(); c.beginPath(); c.moveTo(500, 1420); c.quadraticCurveTo(650, 1360, 860, 1410); c.lineTo(860, 1430); c.lineTo(500, 1430); c.fill();
    rimPerson(c, 240, 1960, 1250, { color: '#020304', armR: { to: [380, 1420] } }, 'rgba(255,80,70,0.45)');
    rimPerson(c, 920, 1980, 1300, { color: '#020304', armL: 'ear' }, 'rgba(255,80,70,0.45)');
    rimPerson(c, 600, 2200, 1400, { color: '#020304', female: true, bun: true, armL: { to: [480, 1300] }, armR: { to: [700, 1300] } }, 'rgba(255,80,70,0.35)');
  } else {
    // BMS screen on the right wall
    c.save(); c.translate(760, 560); c.transform(1, -0.18, 0, 1, 0, 0); fillRR(c, 0, 0, 280, 420, 12, '#0b1620'); text(c, 'BMS · लिफ्ट्स', 140, 50, F(700, 26), '#9fd8bd'); for (let i = 0; i < 6; i++) { const y = 80 + i * 52; fillRR(c, 20, y, 240, 42, 8, '#10283b'); c.fillStyle = TEAL; c.beginPath(); c.arc(44, y + 21, 9, 0, 7); c.fill(); text(c, `लिफ्ट ${dn(i + 1)}`, 64, y + 30, F(600, 22), '#e0f0ea', 'left'); text(c, 'OK', 240, y + 30, F(700, 20), TEAL, 'right'); } text(c, '९९.९% अपटाईम', 140, 405, F(700, 30), YEL); c.restore();
    rimPerson(c, 420, 2000, 1350, { color: '#16202a', glasses: 'rgba(255,255,255,0.7)', armR: { to: [560, 1260] } }, 'rgba(255,255,255,0.6)');
    fillRR(c, 520, 1180, 140, 190, 10, '#0b1620'); c.fillStyle = TEAL; c.fillRect(540, 1200, 100, 8);
    const a = ramp(t, 1.0, 1.8); c.save(); c.globalAlpha = a; fillRR(c, 90, 180, 900, 200, 26, 'rgba(10,40,30,0.88)'); text(c, 'रेड-टियर मिशन क्रिटिकल', W / 2, 260, F(700, 46), '#fff'); text(c, '१५ मिनिटे SLA · ऑटो-नाईट PPM', W / 2, 330, F(600, 34), TEAL); c.restore();
  }
  c.restore();
};

// ---------------- store room ----------------
SHOTS.store = (seg, t, d, T) => {
  const c = ctx, order = seg.params.state === 'order';
  c.save(); pushIn(c, t, d, 1.0, 1.07, W / 2, 900);
  c.fillStyle = vgrad(c, 0, H, order ? [[0, '#1e2a30'], [1, '#0b1013']] : [[0, '#1b1712'], [1, '#080705']]); c.fillRect(0, 0, W, H);
  const fl = order ? 1 : (Math.sin(T * 29) > 0.8 ? 0.4 : 1); c.fillStyle = `rgba(230,240,255,${0.9 * fl})`; c.fillRect(380, 90, 320, 12); glow(c, 540, 96, 800, `rgba(220,235,255,${(order ? 0.22 : 0.14) * fl})`);
  // racks (two sides, perspective)
  [[-1, 0], [1, W]].forEach(([s, x0]) => { for (let lv = 0; lv < 5; lv++) { const y = 260 + lv * 280; c.fillStyle = '#0c0d0f'; c.beginPath(); c.moveTo(x0, y); c.lineTo(540 + s * 150, 760 + lv * 70); c.lineTo(540 + s * 150, 772 + lv * 70); c.lineTo(x0, y + 26); c.fill();
    const r = rnd(lv * 7 + (s > 0 ? 3 : 1)); for (let b = 0; b < 4; b++) { const k = b / 4, k2 = (b + 0.8) / 4; const xa = lerp(x0, 540 + s * 150, k), xb = lerp(x0, 540 + s * 150, k2); const ya = lerp(y, 760 + lv * 70, k), yb = lerp(y, 760 + lv * 70, k2); const bh = lerp(200, 50, k); const tilt = order ? 0 : (r() - 0.5) * 30; c.save(); c.translate(0, tilt * 0.3); c.fillStyle = order ? ['#6b5a3a', '#7a6845', '#5e4f34'][b % 3] : ['#5a4a32', '#3e3424', '#6b5536'][Math.floor(r() * 3)]; c.beginPath(); c.moveTo(xa, ya - bh); c.lineTo(xb, yb - bh * 0.85); c.lineTo(xb, yb); c.lineTo(xa, ya); c.closePath(); c.fill(); if (order) { const lx = (xa + xb) / 2, ly = (ya + yb) / 2 - bh * 0.45; const sc = lerp(1, 0.3, k); c.fillStyle = '#fff'; c.fillRect(lx - 26 * sc, ly - 18 * sc, 52 * sc, 36 * sc); c.fillStyle = '#111'; for (let q = 0; q < 6; q++) c.fillRect(lx - 20 * sc + q * 7 * sc, ly - 12 * sc, 3 * sc, 24 * sc); } else if (r() < 0.3) { text(c, '?', (xa + xb) / 2, (ya + yb) / 2 - bh * 0.4, F(700, 60 * lerp(1, 0.3, k)), 'rgba(255,200,120,0.5)'); } c.restore(); } } });
  c.fillStyle = order ? '#1a2328' : '#14110d'; c.beginPath(); c.moveTo(0, H); c.lineTo(390, 1140); c.lineTo(690, 1140); c.lineTo(W, H); c.fill();
  if (!order) { const r = rnd(8); for (let i = 0; i < 14; i++) { c.save(); c.translate(150 + r() * 780, 1450 + r() * 400); c.rotate(r() * 3); c.fillStyle = `rgba(230,220,200,${0.5 + r() * 0.3})`; c.fillRect(-50, -34, 100, 68); c.restore(); } }
  // Mahesh
  if (!order) {
    rimPerson(c, 540, 1960, 1250, { color: '#040302', armR: { to: [760, 1050], via: [700, 1250] }, tilt: -0.1 }, 'rgba(255,210,150,0.4)');
    c.save(); c.translate(740, 1060); c.rotate(-0.6); c.fillStyle = '#111'; fillRR(c, -20, -16, 90, 32, 8, '#111'); c.restore(); lightBeam(c, 800, 1010, 20, 1000, 700, 420, '255,240,200', 0.22);
    rimPerson(c, 180, 2100, 1300, { color: '#040302', helmet: '#c88a1d', armL: { to: [360, 1050] } }, 'rgba(255,190,140,0.35)');
  } else {
    rimPerson(c, 540, 1960, 1250, { color: '#05080a', armR: { to: [730, 1060], via: [690, 1240] } }, 'rgba(160,220,255,0.45)');
    fillRR(c, 700, 1030, 90, 50, 10, '#222'); const sw = Math.sin(T * 3) * 120; c.save(); c.globalCompositeOperation = 'lighter'; c.strokeStyle = 'rgba(255,30,30,0.9)'; c.lineWidth = 3; c.beginPath(); c.moveTo(790, 1050); c.lineTo(1000, 900 + sw); c.stroke(); c.restore(); glow(c, 1000, 900 + sw, 40, 'rgba(255,40,40,0.8)');
    const a1 = ramp(t, A(seg, 1, 0.05), A(seg, 1, 0.05) + 0.4), a2 = ramp(t, A(seg, 1, 0.55), A(seg, 1, 0.55) + 0.4);
    c.save(); c.globalAlpha = a1; fillRR(c, 90, 240, 900, 140, 24, 'rgba(10,30,40,0.88)'); text(c, '✓ पार्ट इश्यू · डोअर सेन्सर', 140, 310, F(700, 38), '#fff', 'left'); text(c, 'तिकीट #TK-२४३१ · अजयसाठी', 140, 356, F(400, 28), '#9fd8bd', 'left'); c.restore();
    c.save(); c.globalAlpha = a2; fillRR(c, 90, 410, 900, 140, 24, 'rgba(10,30,40,0.88)'); text(c, '#DRV-55 → रमेश · साईट #१०२', 140, 480, F(700, 38), YEL, 'left'); text(c, 'जुना पार्ट परत: ३ दिवसांत (वॉरंटी क्लेम)', 140, 526, F(400, 28), '#9fd8bd', 'left'); c.restore();
  }
  c.restore();
};

// ---------------- construction site ----------------
SHOTS.site = (seg, t, d, T) => {
  const c = ctx, order = seg.params.state === 'order';
  c.save(); pushIn(c, t, d, 1.0, 1.06, W / 2, 1200);
  c.fillStyle = vgrad(c, 0, H, order ? [[0, '#6aa0c8'], [0.6, '#f2c48a'], [1, '#e09a5a']] : [[0, '#8a8c8e'], [0.6, '#a9a39a'], [1, '#77706a']]); c.fillRect(0, 0, W, H);
  if (order) { glow(c, 200, 600, 700, 'rgba(255,220,160,0.6)'); }
  // tower skeleton
  const tx = 360, tw = 520, base = 1500, floors = 22, fh = 56;
  for (let f = 0; f < floors; f++) { const y = base - (f + 1) * fh; const done = f < (order ? 22 : 16); c.fillStyle = order ? '#7a6e64' : '#6a6660'; c.fillRect(tx, y, tw, 10); if (done) { c.fillStyle = order ? 'rgba(60,50,45,0.55)' : 'rgba(40,40,40,0.5)'; [0, 0.33, 0.66, 1].forEach(k => c.fillRect(tx + k * (tw - 14), y, 14, fh)); } }
  c.fillStyle = order ? 'rgba(255,200,120,0.5)' : 'rgba(20,20,20,0.6)'; c.fillRect(tx + tw * 0.42, base - floors * fh, tw * 0.16, floors * fh);
  crane(c, 200, base, 1350, 640, order ? '#2a2018' : '#3a3836', 9);
  // ground + pit
  c.fillStyle = order ? '#6a5040' : '#4a4440'; c.fillRect(0, base, W, H - base);
  c.fillStyle = order ? '#3a2c24' : '#1c1a18'; c.beginPath(); c.ellipse(620, 1640, 230, 60, 0, 0, 7); c.fill();
  if (!order) { c.fillStyle = 'rgba(120,150,170,0.6)'; c.beginPath(); c.ellipse(620, 1650, 200, 44, 0, 0, 7); c.fill(); for (let i = 0; i < 3; i++) { const ph = (T * 0.6 + i / 3) % 1; c.strokeStyle = `rgba(220,235,245,${0.5 * (1 - ph)})`; c.lineWidth = 2; c.beginPath(); c.ellipse(620 + i * 40 - 40, 1650, 20 + ph * 80, 5 + ph * 16, 0, 0, 7); c.stroke(); } particles(c, T, 50, '200,195,185', 31, 2.5, 20, 600, 1500); }
  rimPerson(c, 230, 1960, 1150, { color: '#0b0908', helmet: '#f2c230', armR: { to: [380, 1180] } }, order ? 'rgba(255,220,170,0.6)' : 'rgba(255,255,255,0.15)');
  fillRR(c, 360, 1140, 50, 86, 8, '#111');
  if (!order) { const a = ramp(t, 1.2, 1.6); c.save(); c.globalAlpha = a; c.translate(700, 420); c.rotate(-0.14); c.strokeStyle = '#d11'; c.lineWidth = 9; rr(c, -260, -76, 520, 152, 18); c.stroke(); text(c, '३ महिने उशीर', 0, 18, F(700, 66), '#d11'); text(c, '५०% पेमेंट रोखले', 0, 120, F(700, 40), '#a00'); c.restore(); }
  else {
    const st = [['साईट रेडिनेस', 'फोटो रिपोर्ट → बिल्डर', 1], ['मटेरियल डिस्पॅच', 'बारकोड स्कॅन ✓', 1], ['इरेक्शन व वायरिंग', 'प्रोग्रेस ८५%', 0.85], ['टेस्टिंग व हँडओव्हर', '१ महिना आधी', 0]];
    fillRR(c, 440, 200, 590, 560, 28, 'rgba(10,24,36,0.88)'); text(c, 'स्टेज-वाईज चेकलिस्ट', 480, 262, F(700, 34), '#fff', 'left');
    st.forEach(([a, b, v], i) => { const y = 320 + i * 110; const s0 = A(seg, 0, 0.1 + i * 0.2), k = ramp(t, s0, s0 + 0.4); c.globalAlpha = 0.3 + 0.7 * k; c.fillStyle = v >= 1 ? TEAL : v > 0 ? AMBER : '#3a5266'; c.beginPath(); c.arc(500, y + 20, 22, 0, 7); c.fill(); if (v >= 1) check(c, 500, y + 22, 22, '#062', 1, k); text(c, a, 540, y + 20, F(700, 30), '#fff', 'left'); text(c, b, 540, y + 60, F(400, 24), '#9fc3dc', 'left'); if (v > 0 && v < 1) { fillRR(c, 820, y + 4, 170, 16, 8, '#22384a'); fillRR(c, 820, y + 4, 170 * v * k, 16, 8, AMBER); } c.globalAlpha = 1; });
  }
  c.restore();
};

// ---------------- meeting: two people across a table ----------------
const PEOPLE = { rohan: { o: {}, h: 1300 }, builder: { o: { heavy: true }, h: 1340 }, exec: { o: { glasses: 'rgba(255,240,210,0.6)' }, h: 1320 }, rajesh: { o: { heavy: true, glasses: 'rgba(255,230,200,0.6)' }, h: 1340 }, sunil: { o: {}, h: 1320 } };
SHOTS.meeting = (seg, t, d, T) => {
  const c = ctx, p = seg.params, mood = p.mood;
  const warm = mood === 'pitch' || mood === 'win' || mood === 'agm';
  c.save(); pushIn(c, t, d, 1.0, 1.06, W / 2, 900);
  c.fillStyle = vgrad(c, 0, H, warm ? [[0, '#3a2a1c'], [1, '#100b07']] : [[0, '#1f2328'], [1, '#08090b']]); c.fillRect(0, 0, W, H);
  if (mood === 'agm') {
    // projector screen with data
    fillRR(c, 120, 180, 840, 560, 12, '#f2f2ee'); c.fillStyle = '#0f2a3d'; c.fillRect(120, 180, 840, 80); text(c, '१२-महिने ब्रेकडाउन व खर्च रिपोर्ट', 540, 234, F(700, 32), '#fff');
    const bars = [3, 1, 2, 4, 2, 1, 3, 2, 1, 2, 0, 1]; bars.forEach((v, i) => { const h = v * 70 * ramp(t, 0.5 + i * 0.08, 1 + i * 0.08); c.fillStyle = '#e5484d'; c.fillRect(170 + i * 62, 640 - h, 40, h); }); c.fillStyle = '#999'; c.fillRect(150, 642, 780, 3);
    const a = ramp(t, segLine(seg, 1) + 1, segLine(seg, 1) + 1.6); c.save(); c.globalAlpha = a; fillRR(c, 560, 290, 370, 190, 14, 'rgba(15,42,61,0.92)'); text(c, '२२ ब्रेकडाउन', 745, 345, F(700, 34), '#ffb3b3'); text(c, '₹८५,००० दुरुस्ती', 745, 395, F(700, 32), '#ffd27a'); text(c, 'VVVF: वीज −३५%', 745, 445, F(700, 32), TEAL); c.restore();
    lightBeam(c, 540, 1900, 60, 540, 460, 900, '255,255,240', 0.06);
    rimPerson(c, 820, 1500, 1050, { color: '#0a0705', armL: { to: [700, 600], via: [700, 900] } }, 'rgba(255,240,210,0.5)');
    for (let i = 0; i < 5; i++) { const x = 100 + i * 230, y = 2050 + (i % 2) * 60; person(c, x, y, 900, { color: '#050302', female: i === 2, bun: i === 2, heavy: i === 0 }); }
    const ck = ramp(t, segLine(seg, 2), segLine(seg, 2) + 0.6); if (ck > 0) { c.save(); c.globalAlpha = ck; c.translate(300, 1350); c.rotate(-0.1); fillRR(c, -160, -60, 320, 120, 8, '#e8f0e0'); text(c, 'चेक · ₹४,५०,०००', 0, 14, F(700, 32), '#1b4d2b'); c.restore(); }
    c.restore(); return;
  }
  // window behind
  c.fillStyle = warm ? 'rgba(255,200,140,0.25)' : 'rgba(150,170,200,0.15)'; c.fillRect(180, 180, 720, 760); c.fillStyle = '#0a0806'; c.fillRect(530, 180, 20, 760); c.fillRect(180, 550, 720, 14);
  skyline(c, 940, 120, 420, warm ? 'rgba(90,60,40,0.7)' : 'rgba(40,50,60,0.7)', 61, 0.05, '255,200,120', 50, 120, 180, 900);
  glow(c, 540, 560, 600, warm ? 'rgba(255,190,120,0.3)' : 'rgba(170,190,220,0.12)');
  const L = PEOPLE[p.left] || PEOPLE.rohan, R = PEOPLE[p.right] || PEOPLE.builder;
  const who = speakingWho(seg, t); const leftTalk = who && ['ROHAN', 'EXEC', 'SUNIL'].includes(who), rightTalk = who && !leftTalk && who !== 'N';
  const rim = warm ? 'rgba(255,200,140,0.55)' : 'rgba(190,210,240,0.35)';
  rimPerson(c, 230, 1900, L.h, Object.assign({ color: '#050302', face: 1, armR: p.tablet || mood === 'pitch' ? { to: [450, 1180] } : { to: [430, 1210] }, tilt: mood === 'lost' ? 0.12 : (leftTalk ? Math.sin(T * 3) * 0.03 : 0) }, L.o), rim);
  rimPerson(c, 860, 1920, R.h, Object.assign({ color: '#050302', face: -1, armL: mood === 'lost' && rightTalk ? { to: [640 + Math.sin(T * 8) * 15, 1000] } : mood === 'win' && t > d - 2 ? { to: [600, 1150] } : { to: [660, 1220] }, tilt: rightTalk ? Math.sin(T * 3) * 0.03 : 0 }, R.o), rim);
  // table
  c.fillStyle = vgrad(c, 1200, 1330, [[0, warm ? '#4a3220' : '#2a2724'], [1, warm ? '#24180f' : '#12100e']]); c.beginPath(); c.moveTo(-40, 1220); c.lineTo(W + 40, 1220); c.lineTo(W + 40, H); c.lineTo(-40, H); c.fill(); c.fillStyle = warm ? 'rgba(255,210,150,0.3)' : 'rgba(200,210,230,0.12)'; c.fillRect(-40, 1220, W + 80, 4);
  if (mood === 'lost') { c.save(); c.translate(420, 1250); c.rotate(0.05); fillRR(c, -110, -20, 220, 140, 6, '#e8e2d4'); text(c, 'कोटेशन', 0, 40, F(700, 28), '#555'); text(c, '(३ दिवस)', 0, 84, F(400, 22), '#777'); c.restore(); const a = ramp(t, segLine(seg, 2), segLine(seg, 2) + 0.5); c.save(); c.globalAlpha = a; c.translate(540, 420); c.rotate(-0.1); c.strokeStyle = '#ff3b30'; c.lineWidth = 8; rr(c, -250, -70, 500, 140, 16); c.stroke(); text(c, '₹५० लाख — गेले', 0, 22, F(700, 60), '#ff3b30'); c.restore(); }
  if (p.tablet || mood === 'pitch') { c.save(); c.translate(470, 1170); c.rotate(-0.25); fillRR(c, -90, -60, 180, 120, 10, '#0b0c10'); fillRR(c, -80, -50, 160, 100, 6, '#0f2a3d'); c.restore(); glow(c, 470, 1160, 220, 'rgba(120,190,255,0.35)'); }
  c.restore();
};

// ---------------- objections as a chat ----------------
SHOTS.qa = (seg, t, d, T) => {
  const c = ctx, two = seg.params.second;
  c.fillStyle = vgrad(c, 0, H, [[0, '#2a1d13'], [1, '#0c0806']]); c.fillRect(0, 0, W, H); bokeh(c, T, 22, ['255,190,120', '255,220,170'], 51, 40, 130, [0, 1], 0.12);
  text(c, 'शंका आणि अचूक उत्तरं', W / 2, 210, F(700, 46), '#e8cfa6', 'center', ramp(t, 0, 0.6), 2);
  const Q = two ? [['खर्च जास्त वाटतोय?', 'गुंतवणूक आहे · फक्त ५ AMC वाचले तरी वर्षाचा खर्च वसूल'], ['नेटवर्क नसेल तर? माझा डेटा?', 'ऑफलाइन मोड · बँक-दर्जा सुरक्षा · डेटा १००% तुमचाच']] : [['माझी टीम शिकेल का?', 'व्हॉट्सॲपइतकं सोपं · पूर्ण मराठी · २ दिवसांत शिकतात'], ['एक्सेल पुरेसं नाही का?', 'एक्सेल = भूतकाळ · AIEC = आत्ता, लाईव्ह']];
  let y = 290;
  Q.forEach(([q, a], i) => {
    const kq = clamp((t - segLine(seg, i * 2) + 0.1) / 0.35), ka = clamp((t - segLine(seg, i * 2 + 1) + 0.1) / 0.35);
    if (kq > 0) { c.save(); c.globalAlpha = kq; c.translate(-(1 - eOut(kq)) * 80, 0); c.font = F(700, 46); const qw = Math.min(900, c.measureText(q).width + 90); fillRR(c, 50, y, qw, 150, 34, '#33373e'); c.fillStyle = '#33373e'; c.beginPath(); c.moveTo(90, y + 148); c.lineTo(150, y + 148); c.lineTo(76, y + 196); c.fill(); text(c, 'राजेश सर', 92, y + 52, F(700, 28), '#ffb02e', 'left'); text(c, q, 92, y + 116, F(700, 46), '#fff', 'left'); c.restore(); }
    y += 230;
    c.font = F(600, 40); const ls = wrap(c, a, 800); const bh = 92 + ls.length * 56;
    if (ka > 0) { c.save(); c.globalAlpha = ka; c.translate((1 - eOut(ka)) * 80, 0); fillRR(c, W - 50 - 880, y, 880, bh, 34, '#0f3b2e'); c.strokeStyle = 'rgba(61,220,151,0.55)'; c.lineWidth = 3; c.stroke(); text(c, 'राहुल · AIEC', W - 880, y + 52, F(700, 28), TEAL, 'left'); ls.forEach((l, k) => text(c, l, W - 880, y + 108 + k * 56, F(600, 40), '#e9fff6', 'left')); check(c, W - 100, y + 46, 36, TEAL, 1, ramp(t, segLine(seg, i * 2 + 1), segLine(seg, i * 2 + 1) + 0.5)); c.restore(); }
    y += bh + 60;
  });
};

// ---------------- handshake ----------------
SHOTS.handshake = (seg, t, d, T) => {
  const c = ctx; c.save(); pushIn(c, t, d, 1.0, 1.07, W / 2, 900);
  c.fillStyle = vgrad(c, 0, H, [[0, '#3c2a1a'], [1, '#0e0905']]); c.fillRect(0, 0, W, H);
  c.fillStyle = vgrad(c, 160, 1100, [[0, '#ffe3b5'], [1, '#f0a868']]); c.fillRect(120, 160, 840, 940); c.fillStyle = '#1a120b'; c.fillRect(532, 160, 16, 940); c.fillRect(120, 600, 840, 14);
  skyline(c, 1100, 120, 520, 'rgba(150,90,50,0.55)', 77, 0.0, '', 50, 130, 120, 960);
  glow(c, 540, 640, 900, 'rgba(255,210,150,0.55)'); godRays(c, 540, 400, Math.PI / 2, 1.2, 1500, '255,220,170', 0.08, 7, T);
  const m = eOut((t - 0.2) / 1.2), bob = Math.sin(T * 7) * 10 * ramp(t, 1.3, 1.7) * (1 - ramp(t, 3, 3.5));
  const hx = 540, hy = 1110 + bob;
  const rim = 'rgba(255,225,170,0.85)';
  rimPerson(c, 250, 2050, 1500, { color: '#080604', glasses: 'rgba(255,240,210,0.6)', armR: { to: [lerp(330, hx - 20, m), lerp(1400, hy, m)], via: [lerp(360, 380, m), lerp(1300, 1180, m)] } }, rim, 0, -6, 8);
  rimPerson(c, 830, 2060, 1520, { color: '#080604', heavy: true, glasses: 'rgba(255,240,210,0.6)', armL: { to: [lerp(750, hx + 20, m), lerp(1400, hy, m)], via: [lerp(720, 700, m), lerp(1300, 1180, m)] } }, rim, 0, -6, 8);
  if (m > 0.6) { c.fillStyle = '#080604'; c.beginPath(); c.ellipse(hx, hy, 62, 40, -0.2, 0, 7); c.fill(); c.save(); c.globalCompositeOperation = 'lighter'; c.strokeStyle = rim; c.lineWidth = 3; c.filter = 'blur(1.5px)'; c.beginPath(); c.ellipse(hx, hy, 62, 40, -0.2, Math.PI * 1.1, Math.PI * 1.9); c.stroke(); c.restore(); }
  c.fillStyle = vgrad(c, 1450, H, [[0, '#3a2616'], [1, '#120a05']]); c.fillRect(0, 1450, W, H - 1450); c.fillStyle = 'rgba(255,210,150,0.35)'; c.fillRect(0, 1450, W, 4);
  fillRR(c, 140, 1500, 340, 220, 6, '#efe8d8'); c.fillStyle = '#9a917e'; for (let i = 0; i < 6; i++) c.fillRect(170, 1540 + i * 26, 270, 3);
  device(c, 760, 1600, 330, 230, 0.06, (cc, w, h) => { cc.fillStyle = '#071521'; cc.fillRect(0, 0, w, h); brandMark(cc, w / 2 - 30, h / 2 - 56, 60); text(cc, 'AIEC Elevator OS', w / 2, h / 2 + 46, F(700, 22), '#fff'); }, { tablet: true });
  particles(c, T, 40, '255,220,170', 61, 1.8, 6);
  c.restore();
};

// ---------------- 7-day roadmap ----------------
SHOTS.roadmap = (seg, t, d, T) => {
  const c = ctx; c.fillStyle = '#05070b'; c.fillRect(0, 0, W, H);
  c.strokeStyle = 'rgba(80,130,180,0.08)'; c.lineWidth = 1; for (let x = 0; x < W; x += 60) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); } for (let y = 0; y < H; y += 60) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
  text(c, '७ दिवसांत Go-Live', W / 2, 220, F(700, 64), '#fff', 'center', ramp(t, 0.1, 0.6)); text(c, 'ऑनबोर्डिंग रोडमॅप', W / 2, 280, F(400, 34), '#8fb0cc', 'center', ramp(t, 0.3, 0.8));
  const days = [['डेटा मायग्रेशन', 'लिफ्ट्स · क्लायंट्स · टेक्निशियन्स'], ['QR कोड व साईट टॅगिंग', 'प्रत्येक लिफ्टवर स्मार्ट QR'], ['सुपर ॲडमिन व ऑपरेशन्स ट्रेनिंग', 'वेब कन्सोल'], ['फील्ड इंजिनियर्स ट्रेनिंग', 'मराठी मोबाईल ॲप'], ['स्टोअर, अकाउंट्स, हेल्पडेस्क', 'सिस्टीम इंटिग्रेशन'], ['पायलट रन', '१० लिफ्ट्सवर लाईव्ह चाचणी'], ['संपूर्ण कंपनी LIVE', '१००% डिजिटल!']];
  const at = [1, 1, 2, 2, 3, 3, 4].map((li, i) => segLine(seg, li) + (i % 2 && i < 6 ? 1.4 : 0));
  const x0 = 150, y0 = 380, gap = 165;
  c.strokeStyle = '#1a2a3a'; c.lineWidth = 8; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x0, y0 + gap * 6); c.stroke();
  const prog = days.reduce((m, _, i) => t > at[i] ? i + clamp((t - at[i]) / 0.5) * 0 : m, -1);
  if (prog >= 0) { c.strokeStyle = TEAL; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x0, y0 + gap * prog); c.stroke(); }
  days.forEach(([a, b], i) => { const y = y0 + i * gap, k = clamp((t - at[i]) / 0.4), last = i === 6; c.fillStyle = k > 0 ? (last ? AMBER : TEAL) : '#1a2a3a'; c.beginPath(); c.arc(x0, y, last ? 34 : 26, 0, 7); c.fill(); if (k > 0) glow(c, x0, y, last ? 160 : 80, last ? 'rgba(255,176,46,0.6)' : 'rgba(61,220,151,0.5)', k); text(c, dn(i + 1), x0, y + 12, F(700, 32), k > 0 ? '#06140e' : '#5a7088');
    c.save(); c.globalAlpha = 0.25 + 0.75 * k; c.translate((1 - eOut(k)) * 40, 0); text(c, 'दिवस ' + dn(i + 1), x0 + 70, y - 22, F(600, 26), last ? AMBER : '#7fb8a2', 'left'); text(c, a, x0 + 70, y + 22, F(700, last ? 44 : 36), '#fff', 'left'); text(c, b, x0 + 70, y + 62, F(400, 26), '#8fa6bd', 'left'); c.restore(); });
};

// ---------------- stats ----------------
SHOTS.stat = (seg, t, d, T) => {
  const c = ctx, p = seg.params; c.fillStyle = '#05070b'; c.fillRect(0, 0, W, H);
  glow(c, W / 2, 900, 800, 'rgba(61,220,151,0.10)'); bokeh(c, T, 14, ['61,220,151', '255,176,46'], 71, 30, 90, [0, 1], 0.08);
  text(c, p.label, W / 2, 470, F(700, 54), '#fff', 'center', ramp(t, 0.1, 0.6));
  const ka = ramp(t, 0.4, 0.9), kb = ramp(t, 1.4, 2.6);
  text(c, 'आधी', W / 2, 640, F(400, 34), '#ff8a8a', 'center', ka);
  const as = p.as || dn(p.a) + (p.unit || ''); text(c, as, W / 2, 790, F(700, p.as ? 100 : 140), '#ff5b5b', 'center', ka);
  if (ka > 0) { const sw = ramp(t, 1.0, 1.4); c.save(); c.font = F(700, p.as ? 100 : 140); const mw = c.measureText(as).width; c.strokeStyle = 'rgba(255,91,91,0.9)'; c.lineWidth = 8; c.beginPath(); c.moveTo(W / 2 - mw / 2 - 10, 760); c.lineTo(W / 2 - mw / 2 - 10 + (mw + 20) * sw, 760); c.stroke(); c.restore(); }
  c.save(); c.globalAlpha = ramp(t, 1.2, 1.5); c.fillStyle = '#3a4a5a'; c.beginPath(); c.moveTo(W / 2 - 40, 880); c.lineTo(W / 2 + 40, 880); c.lineTo(W / 2, 950); c.fill(); c.restore();
  text(c, 'आता', W / 2, 1040, F(400, 34), '#8ff0c8', 'center', ramp(t, 1.4, 1.8));
  let bs = p.bs; if (!bs) { const v = lerp(p.a, p.b, eOut(kb)); bs = dn(p.b % 1 ? v.toFixed(1) : Math.round(v)) + (p.unit || ''); }
  c.save(); c.globalAlpha = ramp(t, 1.4, 1.8); c.shadowColor = 'rgba(61,220,151,0.8)'; c.shadowBlur = 40; text(c, bs, W / 2, 1230, F(700, p.as ? 120 : 190), TEAL); c.restore();
  text(c, p.note, W / 2, 1340, F(400, 34), '#9fb6c8', 'center', ramp(t, 2.2, 2.8));
};
SHOTS.roi = (seg, t, d, T) => {
  const c = ctx; c.fillStyle = '#05070b'; c.fillRect(0, 0, W, H); glow(c, W / 2, 1100, 900, 'rgba(255,176,46,0.10)');
  text(c, 'ROI कॅल्क्युलेटर', W / 2, 220, F(700, 58), '#fff', 'center', ramp(t, 0, 0.5)); text(c, '३०० लिफ्ट्सची मध्यम कंपनी · वार्षिक', W / 2, 280, F(400, 32), '#8fa6bd', 'center', ramp(t, 0.2, 0.7));
  const items = [['AMC गळती थांबली', 1350000, segLine(seg, 0) + 1.5], ['स्पेअर पार्ट नुकसान शून्य', 300000, segLine(seg, 1)], ['नवीन भरतीविना जास्त काम', 1200000, segLine(seg, 1) + 2.4]];
  items.forEach(([l, v, at], i) => { const y = 380 + i * 190, k = ramp(t, at, at + 0.8); c.save(); c.globalAlpha = clamp(k * 3); text(c, l, 70, y + 40, F(600, 34), '#dfe8f0', 'left'); fillRR(c, 70, y + 70, 940, 54, 14, '#121c26'); fillRR(c, 70, y + 70, 940 * (v / 1400000) * k, 54, 14, i === 1 ? BLUE : TEAL); text(c, inr(v * k), 1010, y + 40, F(700, 36), '#fff', 'right'); c.restore(); });
  const tk = ramp(t, segLine(seg, 2), segLine(seg, 2) + 1.6);
  c.save(); c.globalAlpha = clamp(tk * 3); fillRR(c, 60, 970, 960, 330, 34, 'rgba(255,176,46,0.10)'); c.strokeStyle = 'rgba(255,176,46,0.5)'; c.lineWidth = 3; c.stroke(); text(c, 'एकूण वार्षिक थेट फायदा', W / 2, 1050, F(600, 38), '#ffd9a0'); c.shadowColor = 'rgba(255,176,46,0.7)'; c.shadowBlur = 40; text(c, inr(2850000 * eOut(tk)), W / 2, 1210, F(700, 130), AMBER); c.restore();
  const ck = ramp(t, segLine(seg, 3), segLine(seg, 3) + 0.8); if (ck > 0) { c.save(); c.globalAlpha = ck; ring(c, 260, 1480, 90, 0.05, TEAL, 26, 'rgba(255,176,46,0.35)'); text(c, '<५%', 260, 1496, F(700, 40), TEAL); text(c, 'सिस्टीमचा खर्च', 400, 1470, F(700, 40), '#fff', 'left'); text(c, 'फायद्याच्या ५% पेक्षा कमी', 400, 1520, F(400, 30), '#9fb6c8', 'left'); c.restore(); }
};
SHOTS.cases = (seg, t, d, T) => {
  const c = ctx, i = seg.params.i; c.fillStyle = vgrad(c, 0, H, [[0, '#0b1018'], [1, '#04060a']]); c.fillRect(0, 0, W, H);
  const C = [['केस स्टडी १ · पुणे', 'शिवनेरी एलिव्हेटर्स'], ['केस स्टडी २ · मुंबई–ठाणे', 'मेट्रो लिफ्ट्स'], ['केस स्टडी ३ · ५ शहरे', 'हाय-टेक एलिव्हेटर्स एंटरप्राईझ']][i];
  text(c, C[0], W / 2, 260, F(600, 34), AMBER, 'center', ramp(t, 0, 0.5), 2); fitText(c, C[1], W / 2, 350, 960, s => F(700, s), 64, '#fff', 'center', ramp(t, 0.2, 0.7));
  if (i === 0) { const n = Math.round(lerp(50, 150, eOut(ramp(t, 1.0, 3.5)))); for (let k = 0; k < 150; k++) { const x = 120 + (k % 15) * 57, y = 480 + Math.floor(k / 15) * 62; const on = k < n; c.fillStyle = on ? (k < 50 ? '#5a7088' : TEAL) : '#141c24'; fillRR(c, x, y, 40, 48, 6, c.fillStyle); } text(c, dn(n), W / 2, 1230, F(700, 150), TEAL); text(c, 'लिफ्ट्स · १४ महिन्यांत (५० वरून)', W / 2, 1300, F(400, 34), '#9fb6c8'); }
  if (i === 1) { const k = eOut(ramp(t, 0.8, 3)); text(c, '+' + dn(Math.round(32 * k)) + '%', W / 2, 700, F(700, 220), TEAL); text(c, 'पहिल्या वर्षी नफा', W / 2, 790, F(400, 38), '#9fb6c8'); fillRR(c, 120, 900, 840, 260, 30, '#121a22'); text(c, 'प्रलंबित थकबाकी', W / 2, 970, F(400, 32), '#9fb6c8'); text(c, inr(lerp(4000000, 300000, k)), W / 2, 1090, F(700, 90), k > 0.98 ? TEAL : '#ff8a8a'); text(c, '० AMC सुटले · प्रत्येक पार्ट QR-ट्रॅक', W / 2, 1250, F(600, 32), '#cfe0ee'); }
  if (i === 2) { const cities = [['मुंबई', 300, 760, true], ['पुणे', 420, 980], ['नाशिक', 380, 560], ['नागपूर', 860, 600], ['छ. संभाजीनगर', 640, 700]]; const k = ramp(t, 0.6, 2.4); c.strokeStyle = 'rgba(255,176,46,0.12)'; c.lineWidth = 2; c.beginPath(); c.moveTo(250, 500); c.bezierCurveTo(500, 420, 900, 450, 950, 650); c.bezierCurveTo(900, 900, 600, 1100, 380, 1080); c.bezierCurveTo(260, 900, 220, 700, 250, 500); c.stroke(); cities.forEach(([n, x, y, hq], j) => { if (!hq) { const kk = clamp(k * 5 - j); c.strokeStyle = `rgba(255,176,46,${0.7 * kk})`; c.lineWidth = 4; c.beginPath(); c.moveTo(300, 760); c.lineTo(lerp(300, x, kk), lerp(760, y, kk)); c.stroke(); } c.fillStyle = hq ? AMBER : TEAL; c.beginPath(); c.arc(x, y, hq ? 22 : 14, 0, 7); c.fill(); glow(c, x, y, 70, hq ? 'rgba(255,176,46,0.6)' : 'rgba(61,220,151,0.5)'); text(c, n, x, y - 34, F(600, 30), '#fff'); }); text(c, '१,२००+ लिफ्ट्स', W / 2, 1260, F(700, 100), '#fff'); text(c, 'मल्टी-ब्रांच सेंट्रल कमांड डॅशबोर्ड', W / 2, 1330, F(400, 34), '#9fb6c8'); }
};

// ---------------- finale: conference hall ----------------
SHOTS.hall = (seg, t, d, T) => {
  const c = ctx, ph = seg.params.phase; c.save();
  const close = ph === 'speech' || ph === 'deshmukh';
  pushIn(c, t, d, close ? 1.25 : 1.0, close ? 1.32 : 1.06, W / 2, close ? 900 : 1000);
  c.fillStyle = vgrad(c, 0, H, [[0, '#120a14'], [1, '#050306']]); c.fillRect(0, 0, W, H);
  // stage backdrop
  c.fillStyle = vgrad(c, 300, 1150, [[0, '#2a1830'], [1, '#160c18']]); c.fillRect(40, 300, 1000, 850);
  fillRR(c, 100, 340, 880, 300, 16, '#0d1a26'); brandMark(c, 140, 400, 110); text(c, 'AIEC Elevator OS', 280, 450, F(700, 52), '#fff', 'left'); text(c, 'भारतीय लिफ्ट उद्योगाचं सुवर्ण डिजिटल युग', 280, 510, F(400, 30), '#ffd9a0', 'left');
  fillRR(c, 80, 660, 920, 80, 10, '#ffb02e'); fitText(c, 'महाराष्ट्र एलिव्हेटर मॅन्युफॅक्चरर्स अँड सर्व्हिस असोसिएशन · वार्षिक परिषद', W / 2, 712, 880, s => F(700, s), 30, '#2a1a08', 'center');
  // spotlights
  [[200, 0.35], [880, -0.35]].forEach(([x, a]) => lightBeam(c, x, 0, 60, x + a * 900, 1150, 420, '255,230,190', 0.10));
  glow(c, 540, 1000, 500, 'rgba(255,220,170,0.25)');
  // stage floor
  c.fillStyle = '#1a1014'; c.fillRect(0, 1150, W, 120); c.fillStyle = 'rgba(255,210,150,0.3)'; c.fillRect(0, 1150, W, 4);
  const rim = 'rgba(255,225,180,0.7)';
  if (ph === 'wide' || ph === 'applause') {
    [[230, 860, { female: false }], [400, 830, { helmet: 0 }], [700, 880, { heavy: true, glasses: 'rgba(255,240,210,0.7)' }], [860, 840, { kurta: true, heavy: true, glasses: 'rgba(255,240,210,0.7)' }]].forEach(([x, h, o]) => rimPerson(c, x, 1170, h, Object.assign({ color: '#0a0608', armR: ph === 'applause' ? 'up' : undefined }, o), rim, 0, -5, 5));
    fillRR(c, 500, 900, 100, 260, 8, '#2a1a10');
  } else {
    const desh = ph === 'deshmukh';
    rimPerson(c, 760, 1560, 1200, { color: '#0a0608', heavy: true, kurta: desh, glasses: 'rgba(255,240,210,0.8)', armL: { to: [660, 990] } }, rim, 0, -6, 7);
    fillRR(c, 600, 1060, 320, 300, 14, '#2a1a10'); c.fillStyle = '#3a2416'; c.fillRect(600, 1060, 320, 20); brandMark(c, 720, 1140, 80);
    c.strokeStyle = '#111'; c.lineWidth = 6; c.beginPath(); c.moveTo(660, 1060); c.quadraticCurveTo(640, 1010, 665, 965); c.stroke(); c.fillStyle = '#222'; c.beginPath(); c.ellipse(670, 955, 16, 22, -0.3, 0, 7); c.fill();
  }
  // audience
  const stand = ph === 'applause' ? ramp(t, 0.5, 2.0) : 0;
  for (let row = 0; row < 3; row++) for (let i = 0; i < 7; i++) { const x = 60 + i * 160 + (row % 2) * 80, y = 1700 + row * 140 - stand * 120 * (row < 2 ? 1 : 0.6); const clap = ph === 'applause' || (ph === 'deshmukh' && t > d - 1.5); person(c, x, y + 700, 900 + row * 60, { color: '#030203', female: (i + row) % 3 === 0, bun: (i + row) % 3 === 0, armR: clap && stand > 0.5 && (i + row) % 2 ? 'up' : undefined, armL: clap && stand > 0.5 && (i + row) % 3 === 1 ? 'up' : undefined }); }
  if (ph === 'applause') { particles(c, T, 120, '255,210,120', 91, 3, 30, 0, 1200); const r = rnd(Math.floor(T * 6)); for (let i = 0; i < 2; i++) if (r() < 0.4) glow(c, r() * W, 1300 + r() * 400, 120, 'rgba(255,255,255,0.8)'); }
  c.restore();
};
SHOTS.sign = (seg, t, d, T) => {
  const c = ctx; c.save(); pushIn(c, t, d, 1.0, 1.08, W / 2, 900);
  c.fillStyle = vgrad(c, 0, H, [[0, '#2e1f14'], [1, '#120b06']]); c.fillRect(0, 0, W, H); glow(c, 540, 700, 900, 'rgba(255,200,130,0.35)');
  c.save(); c.translate(540, 900); c.rotate(-0.06); fillRR(c, -380, -560, 760, 1100, 8, '#f4efe4'); c.fillStyle = '#0f2a3d'; c.fillRect(-380, -560, 760, 150); brandMark(c, -340, -530, 90); text(c, 'सेवा करार', -220, -480, F(700, 44), '#fff', 'left'); text(c, 'AIEC Elevator OS · एंटरप्राईझ', -220, -436, F(400, 26), '#9fc3dc', 'left');
  c.fillStyle = '#b0a890'; for (let i = 0; i < 14; i++) c.fillRect(-320, -340 + i * 40, 640 - (i % 4) * 60, 5);
  text(c, 'स्वाक्षरी', -320, 310, F(600, 28), '#555', 'left'); c.fillStyle = '#999'; c.fillRect(-320, 400, 340, 3);
  const sp = ramp(t, 0.8, 2.6); c.strokeStyle = '#132a6b'; c.lineWidth = 6; c.lineCap = 'round'; c.beginPath(); for (let x = 0; x < 320 * sp; x += 3) c.lineTo(-310 + x, 380 + Math.sin(x * 0.09) * 26 * Math.sin(x * 0.013 + 1) - x * 0.06); c.stroke();
  const st = ramp(t, 3.1, 3.3); if (st > 0) { c.save(); c.translate(200, 300); c.rotate(-0.25); c.scale(lerp(1.6, 1, st), lerp(1.6, 1, st)); c.globalAlpha = st; c.strokeStyle = '#b3261e'; c.lineWidth = 8; c.beginPath(); c.arc(0, 0, 110, 0, 7); c.stroke(); c.beginPath(); c.arc(0, 0, 90, 0, 7); c.stroke(); text(c, 'AIEC', 0, -10, F(700, 44), '#b3261e'); text(c, 'GO-LIVE', 0, 40, F(700, 26), '#b3261e'); c.restore(); }
  c.restore();
  // pen + hand
  const sp2 = ramp(t, 0.8, 2.6); const px = 540 - 310 + 320 * sp2 + 10, py = 900 + 380 + Math.sin(320 * sp2 * 0.09) * 20 - 30;
  if (t < 2.9) { c.save(); c.translate(px, py); c.rotate(-0.55); fillRR(c, -7, -230, 14, 230, 6, '#1a1a1a'); c.fillStyle = '#c9a45a'; c.fillRect(-7, -170, 14, 10); c.restore(); c.save(); c.translate(px + 70, py - 90); c.rotate(-0.35); c.fillStyle = '#20150e'; fillRR(c, -60, -40, 150, 90, 40, '#20150e'); fillRR(c, 60, -46, 700, 104, 30, '#1b2433'); c.fillStyle = '#e8e2d4'; c.fillRect(60, -50, 28, 112); c.restore(); }
  c.restore();
};
SHOTS.pillars = (seg, t, d, T) => {
  const c = ctx; c.fillStyle = vgrad(c, 0, H, [[0, '#1a1208'], [1, '#050302']]); c.fillRect(0, 0, W, H); particles(c, T, 60, '255,210,140', 41, 2, 8);
  const words = [['प्रगती', 'व्यवसायाची'], ['सन्मान', 'कर्मचाऱ्यांचा'], ['विश्वास', 'ग्राहकांचा'], ['मानसिक शांती', 'कुटुंबाची']];
  const l0 = segLine(seg, 0), l0e = segLineEnd(seg, 0), times = [l0 + (l0e - l0) * 0.35, l0 + (l0e - l0) * 0.6, l0 + (l0e - l0) * 0.82, segLine(seg, 1) + 0.6];
  words.forEach(([a, b], i) => { const y = 280 + i * 262, k = ramp(t, times[i], times[i] + 0.7), last = i === 3; c.save(); c.globalAlpha = k; c.translate(0, (1 - k) * 40); fillRR(c, 120, y, 840, 230, 30, last ? 'rgba(255,176,46,0.14)' : 'rgba(255,255,255,0.04)'); c.strokeStyle = last ? 'rgba(255,176,46,0.6)' : 'rgba(255,220,170,0.18)'; c.lineWidth = 2; c.stroke(); text(c, b, W / 2, y + 70, F(400, 32), '#cdb38a'); c.shadowColor = 'rgba(255,190,110,0.6)'; c.shadowBlur = last ? 40 : 18; text(c, a, W / 2, y + 170, F(700, last ? 92 : 84, 'serif'), last ? '#ffd27a' : '#f4ead6'); c.restore(); });
};
SHOTS.end_title = (seg, t, d, T) => {
  const c = ctx; c.fillStyle = '#040306'; c.fillRect(0, 0, W, H);
  c.save(); c.filter = 'blur(2px)'; bokeh(c, T, 50, ['255,200,120', '255,170,90', '160,190,255'], 81, 6, 26, [0.6, 0.95], 0.35); c.restore();
  skyline(c, 1920, 150, 380, '#05060b', 141, 0.25 * ramp(t, 0, 4), '255,200,120', 50, 140);
  const a = ramp(t, 0.8, 2.4); c.save(); c.globalAlpha = a; c.textAlign = 'center'; c.fillStyle = '#efe6d2'; c.shadowColor = 'rgba(255,200,130,0.5)'; c.shadowBlur = 50; c.font = F(700, 150, 'serif'); c.fillText('रात्री', W / 2, 620); c.font = F(700, 136, 'serif'); c.fillText('दोन वाजता', W / 2, 790); c.restore();
  text(c, 'फोन शांत. मन शांत.', W / 2, 920, F(300, 56), '#d9cdb5', 'center', ramp(t, 2.6, 4.0));
  const b = ramp(t, 4.5, 5.8); c.save(); c.globalAlpha = b; brandMark(c, W / 2 - 60, 1040, 120); c.restore();
  text(c, 'AIEC Elevator OS', W / 2, 1250, F(700, 56), '#fff', 'center', b);
  text(c, 'ALL INDIA ELEVATORS COMPANY', W / 2, 1310, F(600, 30), '#c9a46a', 'center', b, 4);
  text(c, 'आजच मोफत डेमो बुक करा', W / 2, 1420, F(600, 40), '#ffb02e', 'center', ramp(t, 6.5, 7.5));
};
SHOTS.credits = (seg, t, d, T) => {
  const c = ctx; c.fillStyle = '#000'; c.fillRect(0, 0, W, H);
  const lines = [['आवाज व पात्रे', ''], ['राजेश सर', 'मालक, रॉयल एलिव्हेटर्स'], ['राहुल', 'सेल्स एक्झिक्युटिव्ह, AIEC'], ['विक्रम', 'सर्व्हिस मॅनेजर'], ['संतोष', 'फील्ड टेक्निशियन'], ['अमित', 'प्रोजेक्ट इंजिनियर'], ['रोहन', 'सेल्स मॅनेजर'], ['महेश', 'स्टोअर मॅनेजर'], ['स्नेहा मॅडम', 'अकाउंट्स'], ['पूजा', 'हेल्पडेस्क'], ['अशोक', 'सेफ्टी ऑडिटर'], ['कविता', 'एचआर व पेरोल'], ['दीपक', 'पर्चेस'], ['सुनील', 'मॉडर्नायझेशन'], ['देशमुख काका', 'सोसायटी सेक्रेटरी'], ['रामभाऊ', 'वॉचमन'], ['जोशी काकू व आर्यन', 'साई निसर्ग सोसायटी'], ['कुलकर्णी सर', 'लाइफकेअर हॉस्पिटल'], ['शिंदे साहेब', 'बिल्डर'], ['', ''], ['“AIEC Elevator OS — Story-Mode Sales Pitch Book” वर आधारित', ''], ['सर्व पात्रे व घटना काल्पनिक', ''], ['', ''], ['AIEC Elevator OS', '']];
  const y0 = H + 40 - t * 170; lines.forEach(([a, b], i) => { const y = y0 + i * 92; if (y < -60 || y > H + 60) return; if (!b) text(c, a, W / 2, y, F(i === 0 ? 700 : 400, i === 0 ? 44 : 32), i === 0 ? '#ffb02e' : '#cfc6b4'); else { text(c, a, W / 2 - 24, y, F(700, 36), '#eee', 'right'); text(c, b, W / 2 + 24, y, F(300, 30), '#9d927c', 'left'); } });
  c.fillStyle = vgrad(c, 0, H, [[0, 'rgba(0,0,0,1)'], [0.15, 'rgba(0,0,0,0)'], [0.85, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,1)']]); c.fillRect(0, 0, W, H);
};
