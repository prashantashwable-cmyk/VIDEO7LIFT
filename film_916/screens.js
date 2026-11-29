// ===== phone / tablet UI screens (AIEC Elevator OS) =====
const NAVY = '#0f2a3d', AMBER = '#ffb02e', TEAL = '#3ddc97', RED = '#ff4d4f', YEL = '#ffc53d', BLUE = '#4da3ff', INK = '#0b1622';
const SCREENS = {};
function card(c, x, y, w, h, col = '#13283a', r = 22, stroke) { fillRR(c, x, y, w, h, r, col); if (stroke) { c.strokeStyle = stroke; c.lineWidth = 2; c.stroke(); } }
function slideIn(t, at, dur = 0.45) { return eOut((t - at) / dur); }

SCREENS.call = (c, w, h, t, seg) => {
  const p = seg.params, st = p.state, off = st === 'off', offAt = segLine(seg, 1) - 0.25;
  const dead = off && t > offAt;
  c.fillStyle = vgrad(c, 0, h, [[0, dead ? '#2a0f14' : st === 'connected' ? '#0e2a26' : '#141b2b'], [1, '#04060b']]); c.fillRect(0, 0, w, h); statusBar(c, w, '#fff', off ? '६:०२' : '२:०१');
  text(c, dead ? 'कॉल अयशस्वी' : st === 'connected' ? 'कनेक्टेड' : 'कॉल करत आहे…', w / 2, 220, F(400, 32), dead ? '#ff8a8a' : '#9fb3c8');
  fitText(c, p.name, w / 2, 300, w - 60, s => F(700, s), 50, '#fff', 'center');
  text(c, p.num, w / 2, 352, F(400, 28), '#8a9bb0');
  const cy = h * 0.45;
  if (!dead) for (let i = 0; i < 3; i++) { const ph = (t * 0.7 + i / 3) % 1; c.strokeStyle = st === 'connected' ? `rgba(80,220,170,${1 - ph})` : `rgba(140,170,255,${1 - ph})`; c.lineWidth = 3; c.beginPath(); c.arc(w / 2, cy, 92 + ph * 150, 0, 7); c.stroke(); }
  c.fillStyle = dead ? '#5a1d24' : st === 'connected' ? '#1f6f5c' : '#2a3550'; c.beginPath(); c.arc(w / 2, cy, 92, 0, 7); c.fill();
  text(c, p.name.trim()[0], w / 2, cy + 30, F(600, 84), '#fff');
  if (st === 'connected') { const s = Math.floor(t); text(c, `००:${dn(String(s).padStart(2, '0'))}`, w / 2, cy + 210, F(400, 40), '#8fe3c8'); for (let i = 0; i < 22; i++) { const hh = 6 + 44 * Math.abs(Math.sin(t * 7 + i * 0.6)) * (0.4 + 0.6 * Math.sin(i * 0.4)); fillRR(c, w / 2 - 176 + i * 16, cy + 280 - hh / 2, 9, hh, 4, '#4fd1a5'); } }
  else if (dead) { text(c, 'नंबर बंद आहे', w / 2, cy + 210, F(700, 46), '#ff6b6b'); text(c, 'Switched off', w / 2, cy + 256, F(400, 26), '#a06a6a'); }
  else text(c, 'रिंग वाजत आहे…', w / 2, cy + 210, F(400, 34), '#9fb3c8', 'center', 0.6 + 0.4 * Math.sin(t * 6));
  c.fillStyle = '#e5484d'; c.beginPath(); c.arc(w / 2, h - 170, 62, 0, 7); c.fill(); c.save(); c.translate(w / 2, h - 170); c.rotate(2.35); fillRR(c, -34, -12, 68, 24, 12, '#fff'); c.restore();
};

SCREENS.whatsapp = (c, w, h, t, seg) => {
  c.fillStyle = '#0b141a'; c.fillRect(0, 0, w, h);
  c.fillStyle = '#1f2c34'; c.fillRect(0, 0, w, 170); statusBar(c, w, '#fff', '८:०४');
  c.fillStyle = '#4a5a64'; c.beginPath(); c.arc(70, 118, 34, 0, 7); c.fill(); text(c, '🔧', 70, 130, F(400, 30), '#fff');
  text(c, 'रॉयल सर्व्हिस टीम', 120, 112, F(700, 30), '#e9edef', 'left'); text(c, 'रमेश, निलेश, सुनील, +४४', 120, 146, F(400, 22), '#8696a0', 'left');
  const msgs = [['सोसायटी चेअरमन', 'लिफ्ट पुन्हा बंद!! कोणीतरी या', '#ff8a80'], ['रमेश', 'मी अजून दुसऱ्या साईटवर आहे', '#80cbc4'], ['ऑफिस', 'निलेश फोन उचल!!', '#ffcc80'], ['सेक्रेटरी, ग्रीन व्हॅली', 'कालचा टेक्निशियन आलाच नाही', '#ce93d8'], ['रमेश', 'LOP बोर्ड हवा आहे, स्टोअरमध्ये आहे का?', '#80cbc4'], ['बिल्डर', 'कोटेशन कधी मिळणार?', '#90caf9'], ['ऑफिस', 'साई प्लाझा — ३ तास झाले', '#ffcc80'], ['निलेश', 'नेटवर्क नव्हतं', '#a5d6a7'], ['चेअरमन', 'AMC रद्द करतो आता!', '#ff8a80'], ['सुनील', 'डोअर शू कोणाकडे?', '#fff59d'], ['सेक्रेटरी', 'बिल चुकीचं आलं आहे', '#ce93d8'], ['रमेश', 'मग मी आधी कुठे जाऊ?', '#80cbc4'], ['ऑफिस', '???', '#ffcc80'], ['चेअरमन', 'आत आजोबा अडकले आहेत!!!', '#ff8a80']];
  const rate = 11 / (seg.dur * 0.6), shown = Math.min(msgs.length, Math.floor(t * rate) + 3);
  const bh = 104, yBase = h - 130;
  c.save(); c.beginPath(); c.rect(0, 170, w, h - 300); c.clip();
  for (let i = 0; i < shown; i++) {
    const k = shown - 1 - i; const y = yBase - (k + 1) * (bh + 14) + (i === shown - 1 ? (1 - slideIn(t, (shown - 3) / rate, 0.25)) * 40 : 0);
    const [who, msg, col] = msgs[i]; const right = who === 'ऑफिस';
    c.font = F(400, 26); const mw = Math.min(w - 120, Math.max(c.measureText(msg).width, c.measureText(who).width) + 44);
    const x = right ? w - mw - 24 : 24;
    fillRR(c, x, y, mw, bh, 16, right ? '#005c4b' : '#1f2c34');
    if (!right) text(c, who, x + 22, y + 36, F(600, 22), col, 'left');
    text(c, msg, x + 22, y + (right ? 62 : 76), F(400, 26), '#e9edef', 'left');
  }
  c.restore();
  fillRR(c, 20, h - 110, w - 130, 80, 40, '#1f2c34'); text(c, 'मेसेज लिहा…', 60, h - 60, F(400, 26), '#8696a0', 'left');
  c.fillStyle = '#00a884'; c.beginPath(); c.arc(w - 60, h - 70, 40, 0, 7); c.fill();
  const unread = Math.min(50, 8 + Math.floor(t * 42 / (seg.dur * 0.6))); badge(c, w - 60, 112, unread);
};

SCREENS.dashboard = (c, w, h, t, seg) => {
  const morning = seg.params.variant === 'morning';
  c.fillStyle = '#071521'; c.fillRect(0, 0, w, h);
  appHeader(c, w, 'AIEC Elevator OS', morning ? 'सुपर ॲडमिन · शुभ प्रभात, राजेश सर' : 'कमांड सेंटर · रॉयल एलिव्हेटर्स');
  const vals = morning ? [[294, 'कार्यरत', TEAL], [6, 'काम सुरू', YEL], [0, 'ब्रेकडाउन', RED]] : [[285, 'सुरळीत', TEAL], [10, 'सर्व्हिसिंग', YEL], [5, 'ब्रेकडाउन', RED]];
  const cr = Math.min(86, w * 0.12), cy = 300;
  vals.forEach(([v, l, col], i) => { const x = w / 2 + (i - 1) * (w * 0.31); const p = ramp(t, 0.3 + i * 0.25, 1.6 + i * 0.25); ring(c, x, cy, cr, p * (v / 300) * (i === 0 ? 1 : 12) , col, 16); text(c, dn(Math.round(v * p)), x, cy + 16, F(700, 48), '#fff'); text(c, l, x, cy + cr + 50, F(600, 26), col); });
  // city map with dots
  const mx = 28, my = 470, mw = w - 56, mh = h * 0.33;
  card(c, mx, my, mw, mh, '#0c2232', 24);
  c.save(); rr(c, mx, my, mw, mh, 24); c.clip();
  c.strokeStyle = 'rgba(120,170,210,0.12)'; c.lineWidth = 2; for (let i = 0; i < 12; i++) { c.beginPath(); c.moveTo(mx + i * mw / 11, my); c.lineTo(mx + i * mw / 11 + 60, my + mh); c.stroke(); c.beginPath(); c.moveTo(mx, my + i * mh / 11); c.lineTo(mx + mw, my + i * mh / 11 - 30); c.stroke(); }
  c.strokeStyle = 'rgba(77,163,255,0.25)'; c.lineWidth = 16; c.beginPath(); c.moveTo(mx, my + mh * 0.7); c.bezierCurveTo(mx + mw * 0.3, my + mh * 0.5, mx + mw * 0.6, my + mh * 0.95, mx + mw, my + mh * 0.6); c.stroke();
  const r = rnd(77); for (let i = 0; i < 90; i++) { const x = mx + 20 + r() * (mw - 40), y = my + 20 + r() * (mh - 40); const kind = i < (morning ? 0 : 5) ? RED : i < (morning ? 6 : 15) ? YEL : TEAL; const a = ramp(t, 0.2 + r() * 1.5, 0.6 + r() * 1.5); c.globalAlpha = a; c.fillStyle = kind; c.beginPath(); c.arc(x, y, kind === TEAL ? 5 : 8, 0, 7); c.fill(); if (kind === RED) glow(c, x, y, 40 + 10 * Math.sin(t * 6 + i), 'rgba(255,77,79,0.6)'); c.globalAlpha = 1; }
  c.restore();
  // KPI cards
  const ky = my + mh + 30, kw = (mw - 20) / 2, kh = 150;
  const kp = [[morning ? '९२%' : '७८%', 'या महिन्याचे पेमेंट जमा', TEAL], [morning ? inr(240000 * ramp(t, 0.5, 2.5)) : '१४', morning ? 'आजचे कलेक्शन' : 'तंत्रज्ञ लाईव्ह', AMBER], ['५०/५०', 'AMC ऑटो-कोटेशन पाठवले', BLUE], ['० मिनिटे', 'मालकाचे फोन कॉल्स', TEAL]];
  kp.forEach(([v, l, col], i) => { const x = mx + (i % 2) * (kw + 20), y = ky + Math.floor(i / 2) * (kh + 18); const a = slideIn(t, 0.8 + i * 0.2); c.save(); c.globalAlpha = a; c.translate(0, (1 - a) * 30); card(c, x, y, kw, kh, '#0f2639', 20); fillRR(c, x, y, 8, kh, 4, col); text(c, v, x + 28, y + 70, F(700, 44), '#fff', 'left'); fitText(c, l, x + 28, y + 115, kw - 40, s => F(400, s), 24, '#9fb6c8', 'left'); c.restore(); });
  if (!morning) { const aa = A(seg, 1, 0.55), p = ramp(t, aa, aa + 0.6); if (p > 0) { c.save(); c.globalAlpha = p; card(c, 40, my + 40, w - 80, 210, 'rgba(40,10,14,0.95)', 22, RED); c.fillStyle = '#334'; c.beginPath(); c.arc(120, my + 145, 52, 0, 7); c.fill(); person(c, 120, my + 230, 150, { color: '#8899aa', helmet: AMBER }); text(c, 'ब्रेकडाउन · ग्रीन व्हॅली, लिफ्ट B', 200, my + 115, F(700, 28), '#fff', 'left'); text(c, 'टेक्निशियन: विशाल · साईटवर · ८ मि.', 200, my + 160, F(400, 24), '#ffb3b3', 'left'); text(c, 'SLA: ५२ मिनिटे शिल्लक', 200, my + 200, F(600, 24), YEL, 'left'); c.restore(); } }
};

SCREENS.map = (c, w, h, t, seg) => {
  c.fillStyle = '#081420'; c.fillRect(0, 0, w, h);
  appHeader(c, w, 'ऑपरेशन्स कमांड सेंटर', 'AI स्मार्ट डिस्पॅच · आज २५ PPM कॉल्स');
  const mx = 0, my = 160, mw = w, mh = h * 0.56;
  c.fillStyle = '#0d1f2e'; c.fillRect(mx, my, mw, mh);
  c.save(); c.beginPath(); c.rect(mx, my, mw, mh); c.clip();
  c.fillStyle = '#122a3b'; const rb = rnd(5); for (let i = 0; i < 40; i++) c.fillRect(mx + rb() * mw, my + rb() * mh, 40 + rb() * 120, 30 + rb() * 90);
  c.strokeStyle = '#1d3d55'; c.lineWidth = 10; for (let i = 0; i < 7; i++) { c.beginPath(); c.moveTo(mx, my + i * mh / 6); c.lineTo(mx + mw, my + i * mh / 6 + 50); c.stroke(); c.beginPath(); c.moveTo(mx + i * mw / 6, my); c.lineTo(mx + i * mw / 6 - 40, my + mh); c.stroke(); }
  c.strokeStyle = 'rgba(77,163,255,0.35)'; c.lineWidth = 26; c.beginPath(); c.moveTo(mx, my + mh * 0.3); c.bezierCurveTo(mx + mw * 0.4, my + mh * 0.45, mx + mw * 0.5, my + mh * 0.1, mx + mw, my + mh * 0.25); c.stroke();
  const techs = [[0.2, 0.3, TEAL], [0.7, 0.2, TEAL], [0.45, 0.62, YEL], [0.82, 0.7, BLUE], [0.3, 0.85, TEAL], [0.6, 0.45, TEAL], [0.12, 0.6, BLUE], [0.9, 0.42, YEL]];
  techs.forEach(([fx, fy, col], i) => { const x = mx + fx * mw + Math.sin(t * 0.5 + i) * 10, y = my + fy * mh + Math.cos(t * 0.4 + i) * 8; glow(c, x, y, 30, col === TEAL ? 'rgba(61,220,151,0.5)' : col === YEL ? 'rgba(255,197,61,0.5)' : 'rgba(77,163,255,0.5)'); c.fillStyle = col; c.beginPath(); c.arc(x, y, 11, 0, 7); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 3; c.stroke(); });
  const at = segLine(seg, 1) - 0.4, ax = mx + 0.58 * mw, ay = my + 0.36 * mh;
  if (t > at) { const pulse = (t - at) % 1; c.strokeStyle = `rgba(255,77,79,${1 - pulse})`; c.lineWidth = 4; c.beginPath(); c.arc(ax, ay, 20 + pulse * 70, 0, 7); c.stroke(); pin(c, ax, ay, 30, RED);
    const rp = ramp(t, at + 0.6, at + 2.2); const sx = mx + 0.6 * mw + Math.sin(t * 0.5 + 5) * 10, sy = my + 0.45 * mh; c.strokeStyle = AMBER; c.lineWidth = 7; c.setLineDash([16, 10]); c.lineDashOffset = -t * 40; c.beginPath(); c.moveTo(sx, sy); c.lineTo(lerp(sx, ax, rp), lerp(sy, ay + 6, rp)); c.stroke(); c.setLineDash([]);
    if (rp > 0.3) { c.save(); c.globalAlpha = ramp(t, at + 1, at + 1.5); card(c, ax + 30, ay - 90, 300, 74, 'rgba(10,20,30,0.92)', 16, AMBER); text(c, 'अजय · ५०० मी · ~१० मि.', ax + 50, ay - 42, F(600, 26), '#fff', 'left'); c.restore(); } }
  c.restore();
  // legend
  [[TEAL, 'ऑन ड्युटी'], [YEL, 'प्रवासात'], [BLUE, 'साईटवर']].forEach(([col, l], i) => { const x = 30 + i * (w - 60) / 3; c.fillStyle = col; c.beginPath(); c.arc(x + 12, my + mh + 40, 10, 0, 7); c.fill(); text(c, l, x + 32, my + mh + 50, F(400, 26), '#cfe0ee', 'left'); });
  // ticket list
  const tl = [['🔴 इमर्जन्सी · प्रवासी अडकले', 'अजय → साईटकडे', '०९:४२', RED], ['🟠 ब्रेकडाउन · डोअर सेन्सर', 'निलेश · ऑटो-असाईन', '४५:१०', AMBER], ['🟢 PPM · साई प्लाझा', 'संतोष · वेळापत्रकानुसार', '—', TEAL]];
  tl.forEach(([a, b, s, col], i) => { const y = my + mh + 80 + i * 112; const k = i === 0 ? ramp(t, at, at + 0.4) : 1; c.save(); c.globalAlpha = k; card(c, 24, y, w - 48, 98, '#10283b', 18); fillRR(c, 24, y, 8, 98, 4, col); fitText(c, a, 50, y + 42, w - 260, s2 => F(600, s2), 26, '#fff', 'left'); text(c, b, 50, y + 80, F(400, 22), '#93abc0', 'left'); text(c, s === '—' ? s : 'SLA ' + s, w - 50, y + 60, F(700, 26), col, 'right'); c.restore(); });
};

SCREENS.qr = (c, w, h, t, seg) => {
  const dAt = A(seg, 0, 0.55), done = t > dAt;
  c.fillStyle = '#1a1c1f'; c.fillRect(0, 0, w, h);
  // camera view: lift door + COP with QR plate
  c.save(); c.translate(w / 2, h * 0.42); const z = 1 + 0.1 * ramp(t, 0, dAt); c.scale(z, z); c.translate(-w / 2, -h * 0.42);
  steel(c, 0, 0, w * 0.48, h, 0.55); steel(c, w * 0.52, 0, w * 0.48, h, 0.5); c.fillStyle = '#111'; c.fillRect(w * 0.48, 0, w * 0.04, h);
  fillRR(c, w * 0.29, h * 0.24, w * 0.42, w * 0.52, 18, '#e9edf1'); text(c, 'AIEC Smart QR', w / 2, h * 0.24 + 48, F(700, 26), NAVY); qr(c, w * 0.355, h * 0.24 + 72, w * 0.29, 9); text(c, 'स्कॅन करा · तक्रार नोंदवा', w / 2, h * 0.24 + w * 0.52 - 24, F(600, 20), '#334');
  c.restore();
  const bx = w * 0.27, by = h * 0.29, bs = w * 0.46;
  c.strokeStyle = done ? TEAL : '#fff'; c.lineWidth = 8; const L = 50;
  [[bx, by, 1, 1], [bx + bs, by, -1, 1], [bx, by + bs, 1, -1], [bx + bs, by + bs, -1, -1]].forEach(([x, y, sx, sy]) => { c.beginPath(); c.moveTo(x, y + sy * L); c.lineTo(x, y); c.lineTo(x + sx * L, y); c.stroke(); });
  if (!done) { const ly = by + (Math.sin(t * 4) * 0.5 + 0.5) * bs; c.fillStyle = 'rgba(61,220,151,0.8)'; c.fillRect(bx + 10, ly, bs - 20, 4); glow(c, w / 2, ly, 120, 'rgba(61,220,151,0.3)'); }
  statusBar(c, w); text(c, done ? 'QR ओळखला ✓' : 'QR कोड स्कॅन करत आहे…', w / 2, 150, F(600, 32), done ? TEAL : '#fff');
  const p = slideIn(t, dAt + 0.2, 0.6);
  if (p > 0) {
    const y = h - (h * 0.5) * p; c.save(); fillRR(c, 0, y, w, h * 0.55, 34, '#f5f7fa');
    fillRR(c, w / 2 - 40, y + 14, 80, 8, 4, '#c5ccd5');
    c.fillStyle = TEAL; c.beginPath(); c.arc(70, y + 90, 34, 0, 7); c.fill(); check(c, 70, y + 92, 34, '#fff', 1, ramp(t, dAt + 0.4, dAt + 0.9));
    text(c, 'चेक-इन यशस्वी', 120, y + 84, F(700, 32), INK, 'left'); text(c, 'साई प्लाझा · लिफ्ट A · ०९:१८', 120, y + 118, F(400, 22), '#5b6b7b', 'left');
    const rows = [['🛠', 'शेवटची सर्व्हिस', '३० दिवसांपूर्वी', '#5b6b7b'], ['⚠', 'ल्युब्रिकेशन', 'आवश्यक', '#d4380d'], ['🔋', 'ARD बदलला', '२ महिन्यांपूर्वी', '#5b6b7b'], ['🌡', 'VVVF ड्राइव्ह', 'ओव्हरहीट इतिहास', '#d48806']];
    rows.forEach(([ic, a, b, col], i) => { const k0 = A(seg, 1, i * 0.22), k = ramp(t, k0, k0 + 0.4); const ry = y + 170 + i * 92; c.globalAlpha = k; fillRR(c, 26, ry, w - 52, 80, 16, '#e9eef4'); text(c, ic, 62, ry + 52, F(400, 30), '#000'); text(c, a, 100, ry + 50, F(600, 26), INK, 'left'); text(c, b, w - 46, ry + 50, F(600, 24), col, 'right'); c.globalAlpha = 1; });
    c.restore();
  }
};

SCREENS.field = (c, w, h, t, seg) => {
  c.fillStyle = '#eef2f6'; c.fillRect(0, 0, w, h); appHeader(c, w, 'AIEC फील्ड ॲप', 'संतोष · आजचे कॉल्स ६');
  const fP = A(seg, 0, 0.25), fO = A(seg, 0, 0.7), fC = A(seg, 0, 0.88);
  const steps = [['📷', 'कामाचा फोटो', fP], ['🔐', 'सेक्रेटरी OTP', fO], ['✅', 'तिकीट बंद', fC]];
  steps.forEach(([ic, l, at], i) => { const y = 190 + i * 128; const dn_ = t > at; card(c, 24, y, w - 48, 110, '#fff', 20); c.fillStyle = dn_ ? TEAL : '#c9d3dd'; c.beginPath(); c.arc(84, y + 55, 34, 0, 7); c.fill(); if (dn_) check(c, 84, y + 57, 32, '#fff', 1, ramp(t, at, at + 0.4)); else text(c, ic, 84, y + 66, F(400, 30), '#000'); text(c, l, 140, y + 50, F(700, 30), INK, 'left');
    if (i === 1) { const digits = '४७२९'; const n = Math.floor(clamp((t - A(seg, 0, 0.42)) / (fO - A(seg, 0, 0.42))) * 4); for (let k = 0; k < 4; k++) { fillRR(c, 140 + k * 56, y + 64, 44, 36, 8, '#e7edf3'); if (k < n) text(c, digits[k], 162 + k * 56, y + 92, F(700, 26), INK); } }
    if (i === 0) { const ph = ramp(t, fP - 0.2, fP + 0.1); if (ph > 0) { fillRR(c, w - 190, y + 14, 140, 82, 10, '#3a4a5a'); steel(c, w - 184, y + 20, 128, 70, 0.6); } text(c, '१ फोटो', 140, y + 90, F(400, 22), '#6b7b8b', 'left'); }
    if (i === 2) text(c, dn_ ? '#TK-२४१८ · ०९:४६' : 'प्रलंबित', 140, y + 90, F(400, 22), dn_ ? '#17905f' : '#6b7b8b', 'left');
  });
  if (t > fP - 0.05 && t < fP + 0.15) { c.fillStyle = `rgba(255,255,255,${1 - (t - fP + 0.05) / 0.2})`; c.fillRect(0, 0, w, h); }
  const p = slideIn(t, segLine(seg, 1) - 0.3, 0.6);
  if (p > 0) {
    const y = 600 + (1 - p) * 120; c.save(); c.globalAlpha = p;
    fillRR(c, 24, y, w - 48, h - y - 40, 26, NAVY);
    text(c, 'आजचा दिवस', w / 2, y + 70, F(600, 30), '#9fc3dc');
    text(c, '६ / ६', w / 2, y + 180, F(700, 110), '#fff'); text(c, 'कॉल्स यशस्वीरीत्या पूर्ण', w / 2, y + 236, F(400, 28), '#cfe3f1');
    stars(c, w / 2 - 92, y + 310, 5, 22, YEL, ramp(t, A(seg, 1, 0.4), A(seg, 1, 0.6)));
    text(c, 'परफॉर्मन्स स्कोअर · ५ स्टार', w / 2, y + 372, F(600, 26), YEL);
    const cp = ramp(t, A(seg, 1, 0.76), A(seg, 1, 0.9)); fillRR(c, 60, y + 410, w - 120, 110, 22, `rgba(61,220,151,${0.15 + 0.15 * cp})`); text(c, '+ ' + inr(300 * cp), w / 2, y + 482, F(700, 54), TEAL); text(c, 'ओव्हरटाईम इन्सेंटिव्ह जमा', w / 2, y + 560, F(400, 24), '#cfe3f1');
    c.restore();
  }
};

SCREENS.sos = (c, w, h, t, seg) => {
  const tapAt = segLine(seg, 1) - 0.9, after = t > tapAt + 0.35;
  c.fillStyle = after ? '#0d1f17' : '#f4f6f8'; c.fillRect(0, 0, w, h); statusBar(c, w, after ? '#fff' : '#111', '८:३०');
  if (!after) {
    fillRR(c, 0, 0, w, 220, 0, NAVY); statusBar(c, w); brandMark(c, 30, 80, 60); text(c, 'AIEC Smart QR', 106, 116, F(700, 32), '#fff', 'left'); text(c, 'साई निसर्ग सोसायटी · लिफ्ट B', 106, 152, F(400, 24), '#9fc3dc', 'left');
    text(c, 'लॉगिन नाही · ॲप नाही', w / 2, 290, F(600, 28), '#5b6b7b');
    const opts = [['१. लिफ्टमध्ये माणूस अडकला आहे', 'SOS इमर्जन्सी', '#e5484d'], ['२. लिफ्ट बंद आहे', 'ब्रेकडाउन', '#f59f00'], ['३. आवाज / इतर समस्या', 'तक्रार', '#5c6f82']];
    opts.forEach(([a, b, col], i) => { const y = 340 + i * 250; const k = slideIn(t, 0.3 + i * 0.18); const press = i === 0 ? 1 - 0.05 * Math.exp(-Math.pow((t - tapAt) * 8, 2)) : 1; c.save(); c.globalAlpha = k; c.translate(w / 2, y + 105); c.scale(press, press); c.translate(-w / 2, -(y + 105)); fillRR(c, 30, y, w - 60, 210, 30, col); if (i === 0) glow(c, w / 2, y + 105, 300, 'rgba(229,72,77,0.4)', 0.5 + 0.5 * Math.sin(t * 5)); fitText(c, a, w / 2, y + 95, w - 110, s => F(700, s), 34, '#fff', 'center'); text(c, b, w / 2, y + 152, F(600, 28), 'rgba(255,255,255,0.85)'); c.restore(); });
    tapFx(c, w / 2, 445, t, tapAt);
  } else {
    const k = slideIn(t, tapAt + 0.35, 0.5);
    c.save(); c.globalAlpha = k;
    c.fillStyle = TEAL; c.beginPath(); c.arc(w / 2, 300, 90, 0, 7); c.fill(); check(c, w / 2, 304, 90, '#fff', 1, ramp(t, tapAt + 0.5, tapAt + 1));
    text(c, 'इमर्जन्सी तिकीट दाखल', w / 2, 460, F(700, 40), '#fff'); text(c, '#SOS-७७१ · ८:३० PM', w / 2, 504, F(400, 24), '#8fd3b5');
    card(c, 30, 560, w - 60, 200, '#163428', 26);
    c.fillStyle = '#2b4a3c'; c.beginPath(); c.arc(110, 660, 52, 0, 7); c.fill(); person(c, 110, 742, 150, { color: '#9fc8b3', helmet: AMBER });
    text(c, 'इंजिनियर अमित', 190, 640, F(700, 34), '#fff', 'left'); text(c, '५०० मीटर · बाईकवरून', 190, 684, F(400, 26), '#9fd8bd', 'left');
    const eta = Math.max(1, 6 - Math.floor((t - tapAt) / 1.2)); text(c, 'आगमन', w / 2, 830, F(400, 28), '#9fd8bd'); text(c, dn(eta) + ' मिनिटे', w / 2, 920, F(700, 84), YEL);
    // mini map
    card(c, 30, 970, w - 60, h - 1010, '#10261d', 26); c.save(); rr(c, 30, 970, w - 60, h - 1010, 26); c.clip(); c.strokeStyle = '#1e3d30'; c.lineWidth = 8; for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(30, 990 + i * 50); c.lineTo(w, 970 + i * 50); c.stroke(); }
    pin(c, w - 120, 1050, 26, RED); const mp = clamp((t - tapAt) / 4); c.fillStyle = AMBER; c.beginPath(); c.arc(lerp(90, w - 130, mp), lerp(1180, 1060, mp), 12, 0, 7); c.fill(); glow(c, lerp(90, w - 130, mp), lerp(1180, 1060, mp), 40, 'rgba(255,176,46,0.6)'); c.restore();
    c.restore();
  }
};

SCREENS.quote = (c, w, h, t, seg) => {
  c.fillStyle = '#f2f5f9'; c.fillRect(0, 0, w, h); appHeader(c, w, 'AIEC क्वोट बिल्डर', 'नवीन प्रपोजल · CPQ इंजिन');
  const fields = [['स्टॉप्स', 'G + ६', A(seg, 0, 0.22)], ['क्षमता', '६ प्रवासी', A(seg, 0, 0.36)], ['प्रकार', 'गिअरलेस ट्रॅक्शन', A(seg, 0, 0.5)], ['इंटिरियर', 'SS हेअरलाईन', A(seg, 0, 0.64)], ['डोअर', 'सेंटर ओपनिंग ग्लास', A(seg, 0, 0.8)]];
  const gen = A(seg, 1, 0.02), pdf = A(seg, 1, 0.16), sentAt = A(seg, 1, 0.78);
  if (t < pdf) {
    fields.forEach(([l, v, at], i) => { const y = 190 + i * 128; const on = t > at; card(c, 26, y, w - 52, 112, '#fff', 18, on ? '#9fd8bd' : '#dde3ea'); text(c, l, 52, y + 42, F(400, 24), '#6b7b8b', 'left'); text(c, on ? v : 'निवडा ▾', 52, y + 88, F(on ? 700 : 400, 32), on ? INK : '#aab4bf', 'left'); if (on) check(c, w - 70, y + 58, 30, '#17905f', 1, ramp(t, at, at + 0.3)); tapFx(c, w - 120, y + 58, t, at - 0.05); });
    const by = 190 + 5 * 128 + 20, press = 1 - 0.05 * Math.exp(-Math.pow((t - gen) * 8, 2));
    c.save(); c.translate(w / 2, by + 60); c.scale(press, press); c.translate(-w / 2, -by - 60); fillRR(c, 26, by, w - 52, 120, 26, AMBER); text(c, 'जनरेट प्रपोजल →', w / 2, by + 76, F(700, 38), NAVY); c.restore();
    tapFx(c, w / 2, by + 60, t, gen);
    if (t > gen) { const p = clamp((t - gen) / 0.6); fillRR(c, 26, by + 150, (w - 52) * p, 14, 7, TEAL); text(c, '३० सेकंद… तयार', w / 2, by + 210, F(600, 26), '#17905f', 'center', p); }
  } else {
    const k = slideIn(t, pdf, 0.5); c.save(); c.globalAlpha = k; c.translate(0, (1 - k) * 60);
    fillRR(c, 40, 190, w - 80, h * 0.62, 12, '#fff'); c.strokeStyle = '#dde3ea'; c.lineWidth = 2; c.stroke();
    c.fillStyle = NAVY; c.fillRect(40, 190, w - 80, 120); brandMark(c, 70, 218, 64); text(c, 'रॉयल एलिव्हेटर्स', 150, 252, F(700, 30), '#fff', 'left'); text(c, 'टेक्नो-कमर्शियल प्रपोजल · २ लिफ्ट्स', 150, 288, F(400, 22), '#9fc3dc', 'left');
    const rows = [['स्टॉप्स', 'G+6'], ['क्षमता', '६ प्रवासी / ४०८ किलो'], ['मशीन', 'गिअरलेस ट्रॅक्शन'], ['वेग', '१.० मी/से · VVVF'], ['केबिन', 'SS हेअरलाईन'], ['डोअर', 'सेंटर ओपनिंग ग्लास'], ['AMC', 'पहिले वर्ष मोफत']];
    rows.forEach(([a, b], i) => { const y = 350 + i * 62; c.fillStyle = i % 2 ? '#f6f8fa' : '#fff'; c.fillRect(60, y - 40, w - 120, 58); text(c, a, 80, y, F(600, 24), '#334', 'left'); text(c, b, w - 80, y, F(400, 24), INK, 'right'); });
    text(c, 'एकूण: ₹३८,४०,००० + GST', w / 2, 350 + 7 * 62 + 20, F(700, 32), NAVY);
    fillRR(c, 40, 190 + h * 0.62 + 30, w - 80, 120, 24, '#075e54');
    const sent = t > sentAt; text(c, sent ? '✓✓  व्हॉट्सॲपवर पाठवले — बिल्डर' : 'व्हॉट्सॲपवर पाठवत आहे…', w / 2, 190 + h * 0.62 + 104, F(700, 30), sent ? '#7ff0c8' : '#fff');
    text(c, '📄 प्रपोजल_G+6_२लिफ्ट्स.pdf', w / 2, 190 + h * 0.62 + 64, F(400, 24), '#cfe');
    c.restore();
  }
};

SCREENS.invoice = (c, w, h, t, seg) => {
  c.fillStyle = '#f2f5f9'; c.fillRect(0, 0, w, h); appHeader(c, w, 'अकाउंट्स व बिलिंग', 'AMC रिन्यूअल · ऑटो-इनव्हॉइसिंग');
  const p = ramp(t, A(seg, 0, 0.6), A(seg, 2, 0.3)); const due = lerp(4000000, 400000, p);
  card(c, 24, 184, w - 48, 200, NAVY, 26);
  text(c, 'एकूण थकबाकी', 56, 236, F(400, 26), '#9fc3dc', 'left'); text(c, inr(due), 56, 320, F(700, 70), p > 0.95 ? TEAL : '#fff', 'left');
  fillRR(c, 56, 346, w - 112, 12, 6, 'rgba(255,255,255,0.15)'); fillRR(c, 56, 346, (w - 112) * (1 - due / 4000000) + 1, 12, 6, TEAL);
  const send = A(seg, 0, 0.2); const press = 1 - 0.05 * Math.exp(-Math.pow((t - send) * 8, 2));
  c.save(); c.translate(w / 2, 450); c.scale(press, press); c.translate(-w / 2, -450); fillRR(c, 24, 404, w - 48, 92, 22, t > send ? '#17905f' : AMBER); text(c, t > send ? '✓ २५ इनव्हॉइसेस पाठवले · Pay Now लिंकसह' : '२५ AMC इनव्हॉइसेस पाठवा', w / 2, 462, F(700, 28), t > send ? '#fff' : NAVY); c.restore(); tapFx(c, w / 2, 450, t, send);
  const soc = ['ग्रीन व्हॅली', 'साई प्लाझा', 'सागर दर्शन', 'शिंदे प्राइड', 'साई निसर्ग', 'गोकुळ धाम', 'स्वप्नपूर्ती', 'आनंदवन', 'ओम हाइट्स'];
  soc.forEach((s, i) => { const y = 530 + i * 86; if (y > h - 60) return; const pAt = i < 5 ? A(seg, 1, (i + 1) / 6) : A(seg, 2, (i - 5) * 0.2), paid = t > pAt; card(c, 24, y, w - 48, 74, '#fff', 16); text(c, s, 50, y + 46, F(600, 26), INK, 'left'); text(c, inr([36000, 42000, 30000, 54000, 36000, 28000, 32000, 48000, 40000][i]), w * 0.62, y + 46, F(400, 24), '#55657a', 'right'); fillRR(c, w - 200, y + 18, 160, 40, 20, paid ? '#d8f5e8' : '#fff1d6'); text(c, paid ? 'UPI जमा ✓' : 'पाठवले', w - 120, y + 46, F(600, 22), paid ? '#17905f' : '#b26a00'); if (paid && t < pAt + 0.5) glow(c, w - 120, y + 38, 100, 'rgba(61,220,151,0.5)'); });
};

SCREENS.rfq = (c, w, h, t, seg) => {
  c.fillStyle = '#f2f5f9'; c.fillRect(0, 0, w, h); appHeader(c, w, 'स्मार्ट प्रोक्युअरमेंट', 'व्हेंडर व्यवस्थापन · ऑटो-RFQ');
  const a = ramp(t, 0.3, 0.7); c.save(); c.globalAlpha = a; card(c, 24, 184, w - 48, 150, '#fff4e5', 22, '#ffb02e'); text(c, '⚠ रि-ऑर्डर लेव्हल', 52, 232, F(700, 28), '#b26a00', 'left'); text(c, 'वायर रोप १० मिमी — ४८ मी शिल्लक', 52, 276, F(600, 26), INK, 'left'); text(c, 'RFQ ३ व्हेंडर्सना आपोआप पाठवले ✓', 52, 314, F(400, 22), '#17905f', 'left'); c.restore();
  text(c, 'दरांची तुलना', 40, 400, F(700, 30), INK, 'left');
  const vend = [['व्हेंडर A', 4.8, 182, true], ['व्हेंडर B', 4.1, 205, false], ['व्हेंडर C', 3.6, 228, false]];
  vend.forEach(([n, s, rate, best], i) => { const v0 = A(seg, 0, 0.72 + i * 0.08), y = 430 + i * 170, k = ramp(t, v0, v0 + 0.6); card(c, 24, y, w - 48, 150, '#fff', 20, best ? TEAL : '#dde3ea'); text(c, n, 52, y + 50, F(700, 30), INK, 'left'); stars(c, 60, y + 92, Math.round(s), 13, YEL, 1); text(c, dn(s.toFixed(1)), 200, y + 102, F(600, 24), '#55657a', 'left'); const bw = (w - 340) * (rate / 240) * k; fillRR(c, 260, y + 30, bw, 34, 10, best ? TEAL : '#c3ccd6'); text(c, '₹' + dn(rate) + '/मी', w - 50, y + 58, F(700, 28), best ? '#17905f' : '#55657a', 'right'); if (best) { fillRR(c, w - 250, y + 86, 200, 42, 21, '#d8f5e8'); text(c, 'सर्वात कमी दर', w - 150, y + 116, F(600, 22), '#17905f'); } });
  const po = A(seg, 1, 0.5), press = 1 - 0.05 * Math.exp(-Math.pow((t - po) * 8, 2));
  const by = 960; c.save(); c.translate(w / 2, by + 55); c.scale(press, press); c.translate(-w / 2, -by - 55); fillRR(c, 24, by, w - 48, 110, 26, t > po ? '#17905f' : NAVY); text(c, t > po ? '✓ PO #४५१७ · व्हेंडर A ला पाठवले' : 'एका क्लिकवर पर्चेस ऑर्डर', w / 2, by + 70, F(700, 30), '#fff'); c.restore(); tapFx(c, w / 2, by + 55, t, po);
  if (t > po + 0.4) text(c, 'वॉरंटी ट्रॅकिंग सुरू · डिलिव्हरी: उद्या', w / 2, by + 160, F(400, 24), '#55657a', 'center', ramp(t, po + 0.4, po + 0.8));
};

SCREENS.builder = (c, w, h, t, seg) => {
  c.fillStyle = '#0a1a26'; c.fillRect(0, 0, w, h); appHeader(c, w, 'बिल्डर पोर्टल', 'शिंदे प्राइड · ४ लिफ्ट्स');
  const wings = [['विंग A', 0.85, 'टेस्टिंग मोड · लायसन्स अर्ज केला', TEAL], ['विंग B', 0.4, 'मटेरियल डिलिव्हर्ड · स्कॅफोल्डिंग पूर्ण', AMBER]];
  wings.forEach(([n, pv, s, col], i) => { const y = 190 + i * 290; card(c, 24, y, w - 48, 270, '#10283b', 24); const p = ramp(t, 0.3 + i * 0.3, 1.8 + i * 0.3) * pv; ring(c, 140, y + 135, 90, p, col, 18); text(c, dn(Math.round(p * 100)) + '%', 140, y + 150, F(700, 44), '#fff'); text(c, n, 270, y + 90, F(700, 40), '#fff', 'left'); para(c, s, 270, y + 140, w - 320, F(400, 26), 36, '#9fb6c8'); });
  const stages = ['पिट रेडिनेस', 'गाईड रेल अलाइनमेंट', 'ब्रॅकेट फिटिंग', 'कार इरेक्शन', 'वायरिंग', 'कमिशनिंग'];
  stages.forEach((s, i) => { const y = 790 + i * 62; const done = i < 5; const k = ramp(t, 1 + i * 0.2, 1.3 + i * 0.2); c.globalAlpha = k; c.fillStyle = done ? TEAL : '#3a5266'; c.beginPath(); c.arc(56, y - 9, 16, 0, 7); c.fill(); if (done) check(c, 56, y - 8, 16, '#08201a'); text(c, s, 92, y, F(600, 26), done ? '#e4f2ec' : '#8aa', 'left'); c.globalAlpha = 1; });
  const pa = ramp(t, A(seg, 0, 0.7), A(seg, 0, 0.7) + 0.5); if (pa > 0) { c.save(); c.globalAlpha = pa; card(c, 24, h - 190, w - 48, 150, 'rgba(23,144,95,0.95)', 24); text(c, '✓ माईलस्टोन पेमेंट रिलीज', w / 2, h - 116, F(700, 34), '#fff'); text(c, 'ऑटो-इनव्हॉइस · स्टेज ५ पूर्ण', w / 2, h - 72, F(400, 24), '#d8f5e8'); c.restore(); }
};

SCREENS.payroll = (c, w, h, t, seg) => {
  const fl0 = A(seg, 0, 0.08), km0 = A(seg, 0, 0.3), km1 = A(seg, 0, 0.95);
  c.fillStyle = '#f2f5f9'; c.fillRect(0, 0, w, h); appHeader(c, w, 'फील्ड वर्कफोर्स व जिओ-पेरोल', 'एचआर · कविता');
  card(c, 24, 184, w - 48, 300, '#fff', 24);
  c.save(); c.beginPath(); c.arc(140, 334, 90, 0, 7); c.clip(); c.fillStyle = '#c9d6e2'; c.fillRect(40, 230, 200, 200); person(c, 140, 470, 300, { color: '#3b4b5b', helmet: AMBER }); c.restore();
  if (t > fl0 && t < fl0 + 0.2) { c.fillStyle = `rgba(255,255,255,${1 - (t - fl0) / 0.2})`; c.fillRect(0, 0, w, h); }
  pin(c, 210, 280, 22, RED);
  text(c, 'संतोष · सेल्फी पंच-इन', 260, 270, F(700, 28), INK, 'left'); text(c, '०८:५५ AM · साई प्लाझा', 260, 312, F(400, 24), '#55657a', 'left'); fillRR(c, 260, 336, w - 310, 44, 22, '#d8f5e8'); text(c, '✓ साईटच्या ५० मी परिघात', 280, 366, F(600, 22), '#17905f', 'left');
  const km = 42.5 * ramp(t, km0, km1);
  const rows = [['🛵 GPS प्रवास', dn(km.toFixed(1)) + ' किमी'], ['⛽ पेट्रोल भत्ता', inr(340 * ramp(t, km0, km1))], ['⏱ ओव्हरटाईम (तिकीटवर आधारित)', '१.५ तास']];
  rows.forEach(([a, b], i) => { const y = 520 + i * 96; card(c, 24, y, w - 48, 82, '#fff', 18); text(c, a, 50, y + 52, F(600, 26), INK, 'left'); text(c, b, w - 50, y + 52, F(700, 28), NAVY, 'right'); });
  const g = A(seg, 1, 0.06), by = 840, press = 1 - 0.05 * Math.exp(-Math.pow((t - g) * 8, 2));
  c.save(); c.translate(w / 2, by + 55); c.scale(press, press); c.translate(-w / 2, -by - 55); fillRR(c, 24, by, w - 48, 110, 26, t > g ? '#17905f' : AMBER); text(c, t > g ? '✓ २५ पेस्लिप्स तयार · ५ सेकंद' : 'Generate Payroll', w / 2, by + 70, F(700, 32), t > g ? '#fff' : NAVY); c.restore(); tapFx(c, w / 2, by + 55, t, g);
  const sp = ramp(t, g + 0.2, g + 1.2); for (let i = 0; i < 6; i++) { const y = 990 + i * 18 * sp; c.save(); c.globalAlpha = sp; fillRR(c, 80 + i * 10, y, w - 160 - i * 20, 120, 12, i === 5 ? '#fff' : '#e6ecf2'); if (i === 5) { text(c, 'पेस्लिप · नोव्हेंबर', 110 + i * 10, y + 50, F(700, 24), INK, 'left'); text(c, 'हजेरी २६/२६ · OT ₹२,४०० · भत्ता ₹७,२००', 110 + i * 10, y + 90, F(400, 20), '#55657a', 'left'); } c.restore(); }
};

SCREENS.report = (c, w, h, t, seg) => {
  c.fillStyle = '#0b141a'; c.fillRect(0, 0, w, h);
  c.fillStyle = '#1f2c34'; c.fillRect(0, 0, w, 170); statusBar(c, w, '#fff', '९:०२'); brandMark(c, 36, 84, 64); text(c, 'AIEC सर्व्हिस अपडेट्स', 116, 116, F(700, 30), '#e9edef', 'left'); text(c, 'ग्रीन व्हॅली गृहनिर्माण संस्था', 116, 148, F(400, 22), '#8696a0', 'left');
  const m1 = slideIn(t, A(seg, 0, 0.1), 0.4); c.save(); c.globalAlpha = m1; fillRR(c, 24, 200, w - 110, 250, 18, '#1f2c34'); para(c, 'तक्रार नोंदवली गेली आहे. टेक्निशियन विशाल साईटवर येण्यासाठी निघाला आहे (ETA: १५ मिनिटे).', 50, 250, w - 170, F(400, 27), 40, '#e9edef'); text(c, '📍 लाईव्ह ट्रॅकिंग लिंक', 50, 420, F(600, 26), '#53bdeb', 'left'); c.restore();
  const m2 = slideIn(t, A(seg, 0, 0.6), 0.4); c.save(); c.globalAlpha = m2; fillRR(c, 24, 480, w - 110, 420, 18, '#1f2c34'); steel(c, 44, 500, w - 150, 220, 0.7); c.fillStyle = 'rgba(0,0,0,0.3)'; c.fillRect(44, 680, w - 150, 40); text(c, '📷 नवीन डोअर सेन्सर · फोटो पुरावा', 60, 708, F(600, 22), '#fff', 'left'); text(c, 'सर्व्हिस पूर्ण ✓ OTP सत्यापित', 50, 770, F(700, 28), TEAL, 'left'); text(c, 'टेक्निशियन: विशाल · वेळ: ४२ मिनिटे', 50, 812, F(400, 24), '#aebac1', 'left'); text(c, '९:०१ PM ✓✓', w - 110, 880, F(400, 20), '#8696a0', 'right'); c.restore();
  const m3 = slideIn(t, A(seg, 1, 0.55), 0.4); c.save(); c.globalAlpha = m3; fillRR(c, 24, 930, w - 110, 150, 18, '#1f2c34'); fillRR(c, 44, 950, 90, 110, 10, '#e5484d'); text(c, 'PDF', 89, 1015, F(700, 26), '#fff'); text(c, 'मासिक लिफ्ट हेल्थ रिपोर्ट', 154, 995, F(700, 26), '#e9edef', 'left'); text(c, '१२/१२ सर्व्हिस · फोटोसह · ५ पाने', 154, 1035, F(400, 22), '#aebac1', 'left'); c.restore();
};

SCREENS.summary = (c, w, h, t, seg) => {
  c.fillStyle = vgrad(c, 0, h, [[0, '#0a1626'], [1, '#04070d']]); c.fillRect(0, 0, w, h); statusBar(c, w, '#fff', '९:३०');
  c.fillStyle = '#f5e6b8'; c.beginPath(); c.arc(w - 120, 180, 50, 0, 7); c.fill(); c.fillStyle = '#0a1626'; c.beginPath(); c.arc(w - 98, 166, 46, 0, 7); c.fill(); glow(c, w - 120, 180, 160, 'rgba(245,230,184,0.25)');
  text(c, 'आजचा सारांश', 50, 200, F(400, 30), '#8fa6bd', 'left'); text(c, 'शुभ रात्री, राजेश सर', 50, 260, F(700, 46), '#fff', 'left');
  const items = [['२८ / २८', 'कॉल्स अटेंड', TEAL], ['०', 'ब्रेकडाउन प्रलंबित', TEAL], ['₹२,५०,०००', 'आज ऑनलाईन जमा', AMBER], ['✓', 'सर्व कर्मचारी सुरक्षित', TEAL]];
  items.forEach(([v, l, col], i) => { const y = 330 + i * 200; const k = slideIn(t, A(seg, 0, i * 0.24), 0.5); c.save(); c.globalAlpha = k; c.translate((1 - k) * 60, 0); card(c, 30, y, w - 60, 176, 'rgba(255,255,255,0.05)', 26, 'rgba(255,255,255,0.08)'); text(c, v, 64, y + 96, F(700, 64), col, 'left'); text(c, l, 66, y + 148, F(600, 30), '#d6e2ee', 'left'); c.restore(); });
  text(c, 'सिस्टीम ऑटो-डिस्पॅच रात्रभर सक्रिय', w / 2, h - 80, F(400, 24), '#7f97ad', 'center', ramp(t, 3, 4));
};

// ---------------- the phone shot ----------------
function phoneBg(c, bg, T) {
  const P = { night: ['#060a14', '#020306', ['120,160,255', '255,170,90', '255,90,80']], office: ['#141a22', '#06080b', ['255,220,170', '160,200,255', '255,255,255']], warm: ['#2a1a10', '#0c0705', ['255,190,110', '255,150,80', '255,220,160']], day: ['#5b6a72', '#1d2428', ['255,240,210', '200,220,240', '255,210,150']], dawn: ['#2a2234', '#0b0910', ['255,170,120', '150,170,230', '255,210,170']] }[bg] || ['#111', '#000', ['255,255,255']];
  ctx.fillStyle = vgrad(ctx, 0, H, [[0, P[0]], [1, P[1]]]); ctx.fillRect(0, 0, W, H);
  bokeh(ctx, T, 26, P[2], 31, 40, 140, [0.0, 1.0], bg === 'day' ? 0.22 : 0.18);
}
SHOTS.phone = (seg, t, d, T) => {
  const p = seg.params, tab = !!p.tablet; phoneBg(ctx, p.bg, T);
  const scr = SCREENS[p.screen] || (() => {});
  const fl = Math.sin(T * 0.8) * 6, rot = Math.sin(T * 0.5) * 0.008 + (tab ? 0 : -0.02);
  const z = lerp(1.0, 1.05, ease(t / d)) * (tab ? 0.84 : 0.9); ctx.save(); ctx.translate(W / 2, 730); ctx.scale(z, z); ctx.translate(-W / 2, -760);
  const [sx, sy] = p.screen === 'call' && p.state === 'connected' ? shake(T, 2) : [0, 0];
  const dw = tab ? 880 : 620, dh = tab ? 1240 : 1270, cy = tab ? 770 : 780;
  device(ctx, W / 2 + sx, cy + fl + sy, dw, dh, rot, (c, w, h) => scr(c, w, h, t, seg, T), { tablet: tab });
  ctx.restore();
  // screen light spill
  glow(ctx, W / 2, cy, 700, 'rgba(120,170,220,0.08)');
};
