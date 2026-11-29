// ===== core utilities, environment and character drawing (1080x1920) =====
const W = 1080, H = 1920;
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
const F = (w, s, fam) => `${w} ${s}px ${fam === 'serif' ? 'NotoSL, NotoS' : fam === 'tiro' ? 'TiroL, Tiro' : 'MuktaL, Mukta'}`;
let TL = null;
// supersampling: ?s=2 renders 2160x3840 while all drawing stays in 1080x1920 units
const S = parseFloat(new URLSearchParams(location.search).get('s') || '1');
cv.width = W * S; cv.height = H * S;
if (S !== 1) {
  const P = CanvasRenderingContext2D.prototype;
  ['shadowBlur', 'shadowOffsetX', 'shadowOffsetY'].forEach(n => { const d = Object.getOwnPropertyDescriptor(P, n); Object.defineProperty(ctx, n, { get() { return d.get.call(this) / S; }, set(v) { d.set.call(this, v * S); } }); });
  const fd = Object.getOwnPropertyDescriptor(P, 'filter'); Object.defineProperty(ctx, 'filter', { get() { return fd.get.call(this); }, set(v) { fd.set.call(this, String(v).replace(/blur\(([\d.]+)px\)/g, (m, n) => `blur(${n * S}px)`)); } });
}
const SHOTS = {};
const DIG = '०१२३४५६७८९';
const dn = n => String(n).replace(/[0-9]/g, d => DIG[+d]);
const inr = n => { n = Math.round(n); const s = String(n); let last3 = s.slice(-3), rest = s.slice(0, -3); if (rest) last3 = ',' + last3; rest = rest.replace(/\B(?=(\d{2})+(?!\d))/g, ','); return '₹' + dn(rest + last3); };

function rnd(seed) { let s = (seed * 2654435761) >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const eOut = x => { x = clamp(x); return 1 - Math.pow(1 - x, 3); };
const eBack = x => { x = clamp(x); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const ramp = (t, a, b) => ease((t - a) / (b - a));
function rr(c, x, y, w, h, r) { if (w < 0) { x += w; w = -w; } if (h < 0) { y += h; h = -h; } r = Math.max(0, Math.min(r, w / 2, h / 2)); c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
function fillRR(c, x, y, w, h, r, col) { rr(c, x, y, w, h, r); c.fillStyle = col; c.fill(); }
function glow(c, x, y, r, col, a = 1) { if (r <= 0 || a <= 0) return; const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col); g.addColorStop(1, 'rgba(0,0,0,0)'); c.save(); c.globalAlpha *= a; c.globalCompositeOperation = 'lighter'; c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.restore(); }
function vgrad(c, y0, y1, stops) { const g = c.createLinearGradient(0, y0, 0, y1); stops.forEach(([o, col]) => g.addColorStop(o, col)); return g; }
function hgrad(c, x0, x1, stops) { const g = c.createLinearGradient(x0, 0, x1, 0); stops.forEach(([o, col]) => g.addColorStop(o, col)); return g; }
function text(c, s, x, y, font, col, align = 'center', a = 1, spacing = 0) { if (a <= 0) return; c.save(); c.globalAlpha *= a; c.font = font; c.fillStyle = col; c.textAlign = align; c.textBaseline = 'alphabetic'; if (spacing) c.letterSpacing = spacing + 'px'; c.fillText(s, x, y); c.restore(); }
function fitText(c, s, x, y, w, font, size, col, align = 'left', a = 1) { c.save(); c.font = font(size); let sz = size; while (c.measureText(s).width > w && sz > 12) { sz -= 1; c.font = font(sz); } c.restore(); text(c, s, x, y, font(sz), col, align, a); }
function wrap(c, s, maxW) { const words = s.split(' '); const lines = []; let cur = ''; for (const w of words) { const t = cur ? cur + ' ' + w : w; if (c.measureText(t).width > maxW && cur) { lines.push(cur); cur = w; } else cur = t; } if (cur) lines.push(cur); return lines; }
function para(c, s, x, y, maxW, font, lh, col, align = 'left', a = 1) { c.save(); c.font = font; const ls = wrap(c, s, maxW); c.restore(); ls.forEach((l, i) => text(c, l, x, y + i * lh, font, col, align, a)); return ls.length; }
function segLine(seg, i) { return seg.lines[i] ? seg.lines[i].start - seg.start : 1e9; }
function A(seg, i, f) { const l = seg.lines[i]; if (!l) return 1e9; return l.start - seg.start + f * (l.end - l.start); }
function segLineEnd(seg, i) { return seg.lines[i] ? seg.lines[i].end - seg.start : 1e9; }
function speakingWho(seg, lt) { for (const l of seg.lines) if (lt >= l.start - seg.start && lt <= l.end - seg.start) return l.who; return null; }
function pushIn(c, t, d, z0 = 1, z1 = 1.06, cx = W / 2, cy = H / 2, dy = 0) { const z = lerp(z0, z1, ease(t / d)); c.translate(cx, cy); c.scale(z, z); c.translate(-cx, -cy + dy * t / d); }
function shake(T, a, f = 1) { return [Math.sin(T * 13 * f) * a + Math.sin(T * 7.3 * f) * a * 0.5, Math.cos(T * 11 * f) * a + Math.cos(T * 5.1 * f) * a * 0.5]; }

// ---------- environment ----------
const RAIN = (() => { const r = rnd(11), a = []; for (let i = 0; i < 900; i++) a.push([r() * W * 1.4 - W * 0.2, r() * H, 1500 + r() * 1300, 22 + r() * 44, 0.25 + r() * 0.75]); return a; })();
function rain(c, t, n = 500, col = '200,215,235', alpha = 0.35, slant = 0.14, scale = 1) {
  c.save(); c.lineCap = 'round';
  for (let i = 0; i < n; i++) { const [x0, y0, sp, len, z] = RAIN[i % RAIN.length]; const y = ((y0 + sp * t * scale) % (H + 140)) - 70; const x = x0 + y * slant; c.strokeStyle = `rgba(${col},${alpha * z})`; c.lineWidth = 0.8 + z * 1.6; c.beginPath(); c.moveTo(x, y); c.lineTo(x - len * slant * z, y - len * z); c.stroke(); }
  c.restore();
}
function particles(c, t, n, col, seed = 3, size = 2.5, speed = 12, y0 = 0, y1 = H) { const r = rnd(seed); c.save(); for (let i = 0; i < n; i++) { const x = ((r() * W + Math.sin(t * 0.3 + i) * 30 + t * speed * (r() - 0.3)) % W + W) % W; const y = y0 + ((r() * (y1 - y0) + Math.cos(t * 0.2 + i * 1.7) * 20 - t * speed * 0.3 * r()) % (y1 - y0) + (y1 - y0)) % (y1 - y0); const a = 0.2 + 0.6 * r() * (0.5 + 0.5 * Math.sin(t * 1.3 + i)); c.fillStyle = `rgba(${col},${a})`; c.beginPath(); c.arc(x, y, size * (0.4 + r()), 0, 7); c.fill(); } c.restore(); }
function bokeh(c, t, n, cols, seed = 5, rmin = 10, rmax = 50, yr = [0.1, 0.9], alpha = 0.35) { const r = rnd(seed); c.save(); c.globalCompositeOperation = 'lighter'; for (let i = 0; i < n; i++) { const x = r() * W, y = H * (yr[0] + r() * (yr[1] - yr[0])), rad = rmin + r() * (rmax - rmin), col = cols[Math.floor(r() * cols.length)]; const tw = 0.6 + 0.4 * Math.sin(t * (0.5 + r()) + i); const g = c.createRadialGradient(x, y, rad * 0.55, x, y, rad); g.addColorStop(0, `rgba(${col},${alpha * tw})`); g.addColorStop(0.85, `rgba(${col},${alpha * tw * 0.75})`); g.addColorStop(1, `rgba(${col},0)`); c.fillStyle = g; c.beginPath(); c.arc(x + Math.sin(t * 0.2 + i) * 8, y, rad, 0, 7); c.fill(); } c.restore(); }
function windows(c, x, y, w, h, floors, cols, seed, litP, lit = '255,196,110', dark = 'rgba(10,14,22,0.9)', mw = 0.55, mh = 0.5, glowOn = true) {
  const r = rnd(seed); const fw = w / cols, fh = h / floors;
  for (let f = 0; f < floors; f++) for (let k = 0; k < cols; k++) { const on = r() < litP; const v = r(); const ww = fw * mw, wh = fh * mh; const wx = x + k * fw + (fw - ww) / 2, wy = y + f * fh + (fh - wh) / 2; if (on) { c.fillStyle = `rgba(${lit},${0.55 + v * 0.45})`; c.fillRect(wx, wy, ww, wh); if (glowOn) glow(c, wx + ww / 2, wy + wh / 2, ww * 1.3, `rgba(${lit},0.22)`); } else if (dark) { c.fillStyle = dark; c.fillRect(wx, wy, ww, wh); } }
}
function skyline(c, base, hmin, hmax, col, seed, litP = 0.25, lit = '255,200,120', wmin = 60, wmax = 180, x0 = -40, x1 = W + 40) {
  const r = rnd(seed); let x = x0;
  while (x < x1) { const w = wmin + r() * (wmax - wmin), h = hmin + r() * (hmax - hmin); c.fillStyle = col; c.fillRect(x, base - h, w, h); if (r() < 0.3) c.fillRect(x + w * 0.4, base - h - 30, 4, 30); if (litP > 0) { const fl = Math.floor(h / 24), cl = Math.max(2, Math.floor(w / 20)); windows(c, x + 4, base - h + 6, w - 8, h - 10, fl, cl, Math.floor(r() * 1e6), litP, lit, null, 0.45, 0.4, false); } x += w + r() * 10; }
}
function crane(c, x, base, h, arm, col, lw = 6) {
  c.save(); c.strokeStyle = col; c.lineWidth = lw; c.beginPath(); c.moveTo(x, base); c.lineTo(x, base - h); c.moveTo(x - arm * 0.3, base - h); c.lineTo(x + arm, base - h); c.moveTo(x, base - h - 40); c.lineTo(x + arm * 0.7, base - h); c.moveTo(x, base - h - 40); c.lineTo(x - arm * 0.3, base - h); c.stroke();
  c.lineWidth = lw * 0.4; for (let y = base; y > base - h; y -= 30) { c.beginPath(); c.moveTo(x - 8, y); c.lineTo(x + 8, y - 30); c.stroke(); }
  c.beginPath(); c.moveTo(x + arm * 0.75, base - h); c.lineTo(x + arm * 0.75, base - h + 160); c.stroke(); c.fillStyle = col; c.fillRect(x + arm * 0.75 - 14, base - h + 160, 28, 22); c.restore();
}
function godRays(c, x, y, ang, spread, len, col, a = 0.25, n = 5, t = 0) {
  c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) { const an = ang + (i / (n - 1) - 0.5) * spread; const w = 30 + 40 * Math.sin(i * 2.1 + t * 0.4); const g = c.createLinearGradient(x, y, x + Math.cos(an) * len, y + Math.sin(an) * len); g.addColorStop(0, `rgba(${col},${a * (0.6 + 0.4 * Math.sin(t * 0.7 + i))})`); g.addColorStop(1, `rgba(${col},0)`); c.fillStyle = g; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(an - 0.02) * len - Math.sin(an) * w, y + Math.sin(an - 0.02) * len + Math.cos(an) * w); c.lineTo(x + Math.cos(an + 0.02) * len + Math.sin(an) * w, y + Math.sin(an + 0.02) * len - Math.cos(an) * w); c.closePath(); c.fill(); }
  c.restore();
}
function lightBeam(c, x0, y0, w0, x1, y1, w1, col, a) { c.save(); c.globalCompositeOperation = 'lighter'; const g = c.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(1, `rgba(${col},0)`); c.fillStyle = g; c.beginPath(); c.moveTo(x0 - w0 / 2, y0); c.lineTo(x0 + w0 / 2, y0); c.lineTo(x1 + w1 / 2, y1); c.lineTo(x1 - w1 / 2, y1); c.closePath(); c.fill(); c.restore(); }
function steel(c, x, y, w, h, tone = 1) { const g = c.createLinearGradient(x, 0, x + w, 0); for (let i = 0; i <= 10; i++) { const v = (110 + 50 * Math.sin(i * 1.7 + x * 0.01) + 20 * (i % 2)) * tone; g.addColorStop(i / 10, `rgb(${v * 0.92 | 0},${v * 0.96 | 0},${v | 0})`); } c.fillStyle = g; c.fillRect(x, y, w, h); c.save(); c.globalAlpha = 0.06; c.fillStyle = '#fff'; for (let i = 0; i < w; i += 4) c.fillRect(x + i, y, 1, h); c.restore(); }

// ---------- people (silhouettes) ----------
function person(c, x, y, h, o = {}) {
  const col = o.color || '#06080c'; c.save(); c.fillStyle = col; c.strokeStyle = col; c.lineCap = 'round'; c.lineJoin = 'round';
  const child = o.child, k = h; const hr = k * (child ? 0.1 : 0.068); const hy = y - k + hr; const sh = hy + hr * 1.9; const shw = k * (child ? 0.12 : o.female ? 0.112 : o.heavy ? 0.148 : 0.135); const hip = y - k * 0.47; const hw = k * (o.female ? 0.11 : o.heavy ? 0.11 : 0.095);
  const lean = o.lean || 0; c.translate(x, y); c.rotate(lean); c.translate(-x, -y);
  if (o.saree) { c.beginPath(); c.moveTo(x - shw * 0.9, sh + k * 0.05); c.quadraticCurveTo(x - hw * 1.3, hip, x - hw * 1.55, y); c.lineTo(x + hw * 1.55, y); c.quadraticCurveTo(x + hw * 1.3, hip, x + shw * 0.9, sh + k * 0.05); c.closePath(); c.fill(); }
  else if (o.sit) { const ky = Math.min(y - 2, hip + k * 0.36); c.lineWidth = k * 0.085; c.beginPath(); c.moveTo(x - hw * 0.3, hip); c.lineTo(x + o.sit * k * 0.24, hip + k * 0.03); c.lineTo(x + o.sit * k * 0.2, ky); c.lineTo(x + o.sit * k * 0.2 + k * 0.06, ky); c.stroke(); }
  else { const st = o.stride || 0, lw = k * 0.068; const leg = (x0, x1) => { const out = x1 >= x ? 1 : -1; c.beginPath(); c.moveTo(x0 - lw * 0.78, hip - k * 0.03); c.lineTo(x0 + lw * 0.78, hip - k * 0.03); c.lineTo(x1 + lw * 0.45, y - k * 0.035); c.lineTo(x1 + lw * 0.45 + (out > 0 ? k * 0.045 : 0), y); c.lineTo(x1 - lw * 0.45 - (out < 0 ? k * 0.045 : 0), y); c.lineTo(x1 - lw * 0.45, y - k * 0.035); c.closePath(); c.fill(); }; leg(x - hw * 0.5, x - hw * 0.55 - st * k * 0.12); leg(x + hw * 0.5, x + hw * 0.55 + st * k * 0.12); }
  const nk = hr * 0.42, wa = (o.female ? hw * 0.85 : hw * 0.98), sy0 = sh - hr * 0.55;
  const bottom = o.kurta ? hip + k * 0.16 : hip + k * 0.03;
  c.beginPath(); c.moveTo(x - nk, sy0 - hr * 0.2);
  c.quadraticCurveTo(x - shw * 0.55, sy0 - hr * 0.05, x - shw * 0.9, sy0 + hr * 0.35);
  c.quadraticCurveTo(x - shw * 1.08, sy0 + hr * 0.7, x - shw * 1.0, sy0 + hr * 1.6);
  c.quadraticCurveTo(x - shw * 0.86, sh + k * 0.12, x - wa, sh + k * 0.2);
  c.quadraticCurveTo(x - hw * 1.08, hip - k * 0.02, x - hw * (o.kurta ? 1.2 : 1.02), bottom);
  c.lineTo(x + hw * (o.kurta ? 1.2 : 1.02), bottom);
  c.quadraticCurveTo(x + hw * 1.08, hip - k * 0.02, x + wa, sh + k * 0.2);
  c.quadraticCurveTo(x + shw * 0.86, sh + k * 0.12, x + shw * 1.0, sy0 + hr * 1.6);
  c.quadraticCurveTo(x + shw * 1.08, sy0 + hr * 0.7, x + shw * 0.9, sy0 + hr * 0.35);
  c.quadraticCurveTo(x + shw * 0.55, sy0 - hr * 0.05, x + nk, sy0 - hr * 0.2);
  c.closePath(); c.fill();
  c.fillRect(x - hr * 0.35, hy + hr * 0.6, hr * 0.7, hr * 1.2);
  const tilt = o.tilt || 0; c.save(); c.translate(x, hy + hr * 0.8); c.rotate(tilt); c.translate(-x, -(hy + hr * 0.8));
  c.beginPath(); c.ellipse(x, hy, hr * 0.88, hr, 0, 0, 7); c.fill();
  if (o.bun) { c.beginPath(); c.arc(x - hr * 0.72 * (o.face || 1), hy + hr * 0.05, hr * 0.42, 0, 7); c.fill(); }
  if (o.longhair) { c.beginPath(); c.moveTo(x - hr * 0.9, hy); c.quadraticCurveTo(x - hr * 1.15, hy + hr * 1.8, x - hr * 0.6, hy + hr * 2.4); c.lineTo(x + hr * 0.6, hy + hr * 2.4); c.quadraticCurveTo(x + hr * 1.15, hy + hr * 1.8, x + hr * 0.9, hy); c.closePath(); c.fill(); }
  if (o.pallu) { c.beginPath(); c.moveTo(x - hr, hy - hr * 0.2); c.quadraticCurveTo(x, hy - hr * 1.35, x + hr, hy - hr * 0.2); c.lineTo(x + shw * 1.1, sh + k * 0.2); c.lineTo(x - shw * 1.1, sh + k * 0.2); c.closePath(); c.fill(); }
  if (o.cap) { c.beginPath(); c.ellipse(x, hy - hr * 0.45, hr * 0.98, hr * 0.55, 0, Math.PI, 0); c.fill(); c.fillRect(x - hr * 0.2 * (o.face || 1) - hr * 0.6, hy - hr * 0.5, hr * 1.9, hr * 0.18); }
  if (o.topi) { c.fillRect(x - hr * 0.85, hy - hr * 1.15, hr * 1.7, hr * 0.55); }
  if (o.helmet) { c.fillStyle = o.helmet; c.beginPath(); c.ellipse(x, hy - hr * 0.25, hr * 1.08, hr * 0.85, 0, Math.PI, 0); c.fill(); c.fillRect(x - hr * 1.3, hy - hr * 0.3, hr * 2.6, hr * 0.22); c.fillStyle = col; }
  if (o.headset) { c.strokeStyle = o.headset; c.lineWidth = hr * 0.16; c.beginPath(); c.arc(x, hy, hr * 1.02, Math.PI * 1.05, Math.PI * 1.95); c.stroke(); c.fillStyle = o.headset; c.beginPath(); c.ellipse(x + hr * 0.95, hy + hr * 0.1, hr * 0.22, hr * 0.32, 0, 0, 7); c.fill(); c.beginPath(); c.moveTo(x + hr * 0.95, hy + hr * 0.3); c.quadraticCurveTo(x + hr * 0.9, hy + hr * 0.9, x + hr * 0.3, hy + hr * 0.85); c.stroke(); c.fillStyle = col; c.strokeStyle = col; }
  if (o.glasses) { c.save(); c.globalCompositeOperation = 'lighter'; c.strokeStyle = o.glasses; c.lineWidth = 2; c.beginPath(); c.ellipse(x - hr * 0.35, hy + hr * 0.05, hr * 0.26, hr * 0.18, 0, 0, 7); c.ellipse(x + hr * 0.35, hy + hr * 0.05, hr * 0.26, hr * 0.18, 0, 0, 7); c.stroke(); c.restore(); }
  c.restore();
  c.lineWidth = k * 0.046; const ax = shw * 0.93, ay = sh - hr * 0.05;
  const arm = (side, mode) => { const sx = x + side * ax; c.beginPath(); c.moveTo(sx, ay); if (mode === 'ear') { c.lineTo(sx + side * k * 0.06, ay + k * 0.14); c.lineTo(x + side * hr * 0.95, hy + hr * 0.2); } else if (mode === 'phone') { c.lineTo(sx + side * k * 0.03, ay + k * 0.17); c.lineTo(x + side * k * 0.02, ay + k * 0.12); } else if (mode && mode.to) { const mx = mode.via ? mode.via[0] : sx + side * k * 0.05, my = mode.via ? mode.via[1] : ay + k * 0.15; c.quadraticCurveTo(mx, my, mode.to[0], mode.to[1]); } else if (mode === 'up') { c.lineTo(sx + side * k * 0.08, ay - k * 0.12); c.lineTo(sx + side * k * 0.05, ay - k * 0.28); } else if (mode === 'hip') { c.lineTo(sx + side * k * 0.09, ay + k * 0.12); c.lineTo(x + side * hw * 1.05, hip - k * 0.02); } else if (mode === 'none') { } else { c.quadraticCurveTo(sx + side * k * 0.045, ay + k * 0.16, sx + side * k * 0.035, hip + k * 0.0); } c.stroke(); };
  arm(-1, o.armL); arm(1, o.armR);
  c.restore();
  return { headX: x, headY: hy, hr, sh, hip };
}
// rim-lit silhouette: draws a blurred bright copy behind, then the silhouette.
function rimPerson(c, x, y, h, o, rim, dx = 0, dy = -6, blur = 6) {
  c.save(); c.filter = `blur(${blur}px)`; c.globalCompositeOperation = 'lighter'; person(c, x + dx, y + dy, h, Object.assign({}, o, { color: rim, helmet: o.helmet ? rim : 0, headset: 0, glasses: 0 })); c.restore();
  return person(c, x, y, h, o);
}

// ---------- devices ----------
function device(c, cx, cy, w, h, rot, screen, o = {}) {
  c.save(); c.translate(cx, cy); c.rotate(rot || 0);
  c.shadowColor = 'rgba(0,0,0,0.65)'; c.shadowBlur = 70; c.shadowOffsetY = 26;
  const R = o.tablet ? w * 0.06 : w * 0.13;
  rr(c, -w / 2, -h / 2, w, h, R); c.fillStyle = '#0b0c10'; c.fill(); c.shadowColor = 'transparent';
  c.strokeStyle = 'rgba(170,180,200,0.45)'; c.lineWidth = 3; c.stroke();
  const m = o.tablet ? w * 0.03 : w * 0.032, sw = w - 2 * m, sh = h - 2 * m;
  c.save(); rr(c, -sw / 2, -sh / 2, sw, sh, R * 0.8); c.clip(); c.translate(-sw / 2, -sh / 2); screen(c, sw, sh); c.restore();
  if (!o.tablet) { c.fillStyle = '#000'; rr(c, -w * 0.11, -h / 2 + m + 16, w * 0.22, 30, 15); c.fill(); }
  const g = c.createLinearGradient(-w / 2, -h / 2, w / 2, h / 2); g.addColorStop(0, 'rgba(255,255,255,0.09)'); g.addColorStop(0.4, 'rgba(255,255,255,0.0)'); g.addColorStop(1, 'rgba(255,255,255,0.03)'); c.fillStyle = g; rr(c, -sw / 2, -sh / 2, sw, sh, R * 0.8); c.fill();
  c.restore();
}
function handHold(c, cx, cy, w, h, rot, skin = '#24170f') {
  // thumb + fingers wrapping a phone from the lower right
  c.save(); c.translate(cx, cy); c.rotate(rot || 0); c.fillStyle = skin;
  c.beginPath(); c.moveTo(w * 0.48, h * 0.18); c.quadraticCurveTo(w * 0.62, h * 0.3, w * 0.6, h * 0.52); c.lineTo(w * 0.75, h * 0.9); c.lineTo(w * 0.1, h * 0.9); c.quadraticCurveTo(w * 0.02, h * 0.62, w * 0.2, h * 0.47); c.closePath(); c.fill();
  for (let i = 0; i < 3; i++) { c.beginPath(); c.ellipse(w * 0.505, h * 0.06 + i * h * 0.075, w * 0.045, h * 0.034, 0.1, 0, 7); c.fill(); }
  c.beginPath(); c.ellipse(-w * 0.5, h * 0.3, w * 0.05, h * 0.05, 0.4, 0, 7); c.fill();
  c.beginPath(); c.moveTo(-w * 0.52, h * 0.32); c.quadraticCurveTo(-w * 0.45, h * 0.6, -w * 0.15, h * 0.62); c.lineTo(w * 0.2, h * 0.6); c.lineTo(w * 0.15, h * 0.47); c.closePath(); c.fill();
  c.restore();
}
function statusBar(c, w, col = '#fff', time = '९:४१') { text(c, time, 34, 44, F(600, 26), col, 'left'); c.fillStyle = col; for (let i = 0; i < 4; i++) c.fillRect(w - 128 + i * 9, 38 - i * 6, 6, 6 + i * 6); rr(c, w - 78, 24, 44, 22, 5); c.strokeStyle = col; c.lineWidth = 2; c.stroke(); c.fillRect(w - 74, 28, 30, 14); }
function brandMark(c, x, y, s) { fillRR(c, x, y, s, s, s * 0.24, '#ffb02e'); c.save(); c.fillStyle = '#0f2a3d'; const p = s * 0.2; c.fillRect(x + p, y + p * 1.15, s * 0.26, s - p * 2.3); c.fillRect(x + s - p - s * 0.26, y + p * 1.15, s * 0.26, s - p * 2.3); c.beginPath(); c.moveTo(x + s / 2, y + p * 0.55); c.lineTo(x + s / 2 + s * 0.09, y + p * 0.95); c.lineTo(x + s / 2 - s * 0.09, y + p * 0.95); c.fill(); c.beginPath(); c.moveTo(x + s / 2, y + s - p * 0.55); c.lineTo(x + s / 2 + s * 0.09, y + s - p * 0.95); c.lineTo(x + s / 2 - s * 0.09, y + s - p * 0.95); c.fill(); c.restore(); }
function appHeader(c, w, title = 'AIEC Elevator OS', sub = '', col = '#0f2a3d') { c.fillStyle = col; c.fillRect(0, 0, w, 160); statusBar(c, w); brandMark(c, 30, 76, 58); text(c, title, 104, 112, F(700, 32), '#fff', 'left'); if (sub) text(c, sub, 104, 144, F(400, 22), '#9fc3dc', 'left'); }
function qr(c, x, y, s, seed = 4) { const n = 25, cs = s / n, r = rnd(seed); c.fillStyle = '#fff'; c.fillRect(x - cs, y - cs, s + 2 * cs, s + 2 * cs); c.fillStyle = '#111'; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const inF = (a, b) => i >= a && i < a + 7 && j >= b && j < b + 7; if (inF(0, 0) || inF(0, 18) || inF(18, 0)) continue; if (r() < 0.5) c.fillRect(x + i * cs, y + j * cs, cs + 0.5, cs + 0.5); } const fp = (a, b) => { c.fillRect(x + a * cs, y + b * cs, 7 * cs, 7 * cs); c.fillStyle = '#fff'; c.fillRect(x + (a + 1) * cs, y + (b + 1) * cs, 5 * cs, 5 * cs); c.fillStyle = '#111'; c.fillRect(x + (a + 2) * cs, y + (b + 2) * cs, 3 * cs, 3 * cs); }; fp(0, 0); fp(18, 0); fp(0, 18); }
function barcode(c, x, y, w, h, seed = 2) { const r = rnd(seed); c.fillStyle = '#fff'; c.fillRect(x - 6, y - 6, w + 12, h + 12); c.fillStyle = '#111'; let p = x; while (p < x + w) { const bw = 1 + Math.floor(r() * 4); if (r() < 0.55) c.fillRect(p, y, bw, h); p += bw + 1; } }
function check(c, x, y, s, col = '#3ddc97', a = 1, p = 1) { c.save(); c.globalAlpha *= a; c.strokeStyle = col; c.lineWidth = s * 0.16; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); const pts = [[x - s * 0.35, y], [x - s * 0.1, y + s * 0.26], [x + s * 0.4, y - s * 0.3]]; c.moveTo(pts[0][0], pts[0][1]); const k = clamp(p * 2); c.lineTo(lerp(pts[0][0], pts[1][0], k), lerp(pts[0][1], pts[1][1], k)); if (p > 0.5) { const k2 = clamp((p - 0.5) * 2); c.lineTo(lerp(pts[1][0], pts[2][0], k2), lerp(pts[1][1], pts[2][1], k2)); } c.stroke(); c.restore(); }
function badge(c, x, y, n, col = '#e5484d') { c.fillStyle = col; c.beginPath(); c.arc(x, y, 22, 0, 7); c.fill(); text(c, dn(n), x, y + 9, F(700, 24), '#fff'); }
function ring(c, x, y, r, p, col, lw = 14, bg = 'rgba(255,255,255,0.12)') { c.save(); c.lineCap = 'round'; c.lineWidth = lw; c.strokeStyle = bg; c.beginPath(); c.arc(x, y, r, 0, 7); c.stroke(); c.strokeStyle = col; c.beginPath(); c.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * clamp(p)); c.stroke(); c.restore(); }
function pin(c, x, y, s, col) { c.save(); c.fillStyle = col; c.beginPath(); c.arc(x, y - s, s * 0.7, Math.PI * 0.85, Math.PI * 2.15); c.lineTo(x, y); c.closePath(); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(x, y - s, s * 0.28, 0, 7); c.fill(); c.restore(); }
function stars(c, x, y, n, s, col = '#ffc53d', p = 1) { for (let i = 0; i < 5; i++) { const a = i < n && i < p * 5 ? 1 : 0.2; c.save(); c.globalAlpha *= a; c.fillStyle = col; c.beginPath(); for (let k = 0; k < 10; k++) { const r = k % 2 ? s * 0.42 : s; const an = -Math.PI / 2 + k * Math.PI / 5; c.lineTo(x + i * s * 2.3 + Math.cos(an) * r, y + Math.sin(an) * r); } c.fill(); c.restore(); } }
function tapFx(c, x, y, t, at) { const k = (t - at) / 0.6; if (k < 0 || k > 1) return; c.save(); c.fillStyle = `rgba(255,255,255,${0.5 * (1 - k)})`; c.beginPath(); c.arc(x, y, 18 + 60 * k, 0, 7); c.fill(); c.restore(); }
function bellIcon(c, x, y, s, col) { c.save(); c.fillStyle = col; c.beginPath(); c.moveTo(x - s * 0.5, y + s * 0.35); c.quadraticCurveTo(x - s * 0.45, y - s * 0.55, x, y - s * 0.55); c.quadraticCurveTo(x + s * 0.45, y - s * 0.55, x + s * 0.5, y + s * 0.35); c.closePath(); c.fill(); c.beginPath(); c.arc(x, y + s * 0.48, s * 0.13, 0, 7); c.fill(); c.restore(); }
