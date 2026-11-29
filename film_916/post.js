// ===== post: grade, grain, transitions, cards, subtitles =====
let grains = [];
function makeGrain() { for (let k = 0; k < 6; k++) { const g = document.createElement('canvas'); const gw = Math.round(360 * S), gh = Math.round(640 * S); g.width = gw; g.height = gh; const gc = g.getContext('2d'); const id = gc.createImageData(gw, gh); const r = rnd(100 + k); for (let i = 0; i < id.data.length; i += 4) { const v = r() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } gc.putImageData(id, 0, 0); grains.push(g); } }
const HARD = { phone: 1, stat: 1, cases: 1, qa: 1 };
let ACT = [];
function computeActs() { let a = 'cold'; ACT = TL.segments.map(s => { if (s.shot === 'chapter') a = { '१': 'cold', '२': 'neutral', '३': 'warm', '४': 'warm', '५': 'warm' }[s.params.n] || a; return a; }); }

function subtitles(seg, T) {
  for (const l of seg.lines) {
    if (T < l.start - 0.05 || T > l.end + 0.3) continue;
    const a = clamp((T - l.start + 0.05) / 0.15) * clamp((l.end + 0.3 - T) / 0.2);
    const app = l.who === 'APP'; const fs = 52, lh = 68;
    ctx.font = F(600, fs); const ls = wrap(ctx, l.text, 980);
    const baseY = 1580 - (ls.length - 1) * lh;
    ctx.save(); ctx.globalAlpha = a;
    if (l.name) { ctx.font = F(700, 30); const nw = ctx.measureText(l.name).width; fillRR(ctx, W / 2 - nw / 2 - 20, baseY - 124, nw + 40, 48, 24, app ? 'rgba(20,70,52,0.85)' : 'rgba(70,44,10,0.85)'); text(ctx, l.name, W / 2, baseY - 89, F(700, 30), app ? '#8ff0c8' : '#ffc46b'); }
    ls.forEach((s, i) => { const y = baseY + i * lh; ctx.font = F(600, fs); ctx.textAlign = 'center'; ctx.lineJoin = 'round'; ctx.lineWidth = 9; ctx.strokeStyle = 'rgba(0,0,0,0.88)'; ctx.strokeText(s, W / 2, y); ctx.fillStyle = app ? '#bff7e2' : '#fbf6ea'; ctx.fillText(s, W / 2, y); });
    ctx.restore();
  }
}

function render(T) {
  const segs = TL.segments; let seg = segs[segs.length - 1]; for (const s of segs) { if (T >= s.start && T < s.start + s.dur) { seg = s; break; } }
  const t = T - seg.start, d = seg.dur, act = ACT[seg.i];
  ctx.setTransform(S, 0, 0, S, 0, 0);
  ctx.save(); ctx.filter = 'none'; ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  (SHOTS[seg.shot] || SHOTS.black)(seg, t, d, T); ctx.restore();
  ctx.save(); ctx.setTransform(S, 0, 0, S, 0, 0);
  // colour grade per act
  const graded = !['chapter', 'black', 'credits', 'roadmap', 'stat', 'roi', 'cases'].includes(seg.shot);
  if (graded) {
    ctx.globalCompositeOperation = 'soft-light';
    ctx.fillStyle = act === 'cold' ? 'rgba(40,110,160,0.30)' : act === 'warm' ? 'rgba(255,170,90,0.26)' : 'rgba(200,170,130,0.14)'; ctx.fillRect(0, 0, W, H);
    ctx.globalCompositeOperation = 'source-over';
  }
  // vignette
  const v = ctx.createRadialGradient(W / 2, H * 0.46, H * 0.28, W / 2, H * 0.5, H * 0.78); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.7)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  // subtitle bed
  if (seg.lines.length) { ctx.fillStyle = vgrad(ctx, 1380, H, [[0, 'rgba(0,0,0,0)'], [0.5, 'rgba(0,0,0,0.42)'], [1, 'rgba(0,0,0,0.6)']]); ctx.fillRect(0, 1380, W, H - 1380); }
  // grain
  ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = act === 'cold' ? 0.10 : 0.06; ctx.drawImage(grains[Math.floor(T * 24) % grains.length], 0, 0, W, H); ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  // transitions
  const fi = ['chapter', 'title', 'black', 'end_title'].includes(seg.shot) ? 0.6 : 0.3;
  let fade = 0; const prev = segs[seg.i - 1], next = segs[seg.i + 1];
  if (!(HARD[seg.shot] && prev && HARD[prev.shot])) fade = Math.max(fade, 1 - clamp(t / fi));
  if (!(HARD[seg.shot] && next && HARD[next.shot])) fade = Math.max(fade, 1 - clamp((d - t) / fi));
  if (seg.i === 0) fade = Math.max(fade, 1 - clamp(t / 1.5));
  if (seg.shot === 'credits') fade = Math.max(fade, 1 - clamp((d - t) / 2.0));
  if (fade > 0) { ctx.fillStyle = `rgba(0,0,0,${ease(fade)})`; ctx.fillRect(0, 0, W, H); }
  // location / time card
  if (seg.card) {
    const black = seg.shot === 'black';
    const ca = ramp(t, 0.35, 1.0) * (black ? 1 - ramp(t, d - 0.8, d - 0.2) : 1 - ramp(t, 3.6, 4.3));
    if (ca > 0) { ctx.globalAlpha = ca; if (black) { text(ctx, seg.card, W / 2, H / 2, F(400, 64, 'tiro'), '#f1ead9'); ctx.fillStyle = '#ffb02e'; ctx.fillRect(W / 2 - 50, H / 2 + 40, 100, 4); }
      else { const parts = seg.card.split(' · '); ctx.fillStyle = 'rgba(0,0,0,0.45)'; ctx.font = F(600, 40); const w1 = Math.max(ctx.measureText(parts[0]).width, parts[1] ? (ctx.font = F(400, 32), ctx.measureText(parts[1]).width) : 0); fillRR(ctx, 50, 210, w1 + 70, parts[1] ? 128 : 84, 14, 'rgba(0,0,0,0.5)'); ctx.fillStyle = '#ffb02e'; ctx.fillRect(50, 210, 6, parts[1] ? 128 : 84); text(ctx, parts[0], 82, 268, F(700, 40), '#fff', 'left'); if (parts[1]) text(ctx, parts[1], 82, 316, F(400, 32), '#e6dcc8', 'left'); }
      ctx.globalAlpha = 1; }
  }
  subtitles(seg, T);
  ctx.restore();
}
window.setup = async (tl) => { TL = tl; computeActs(); makeGrain(); for (const f of [F(300, 40), F(400, 40), F(600, 40), F(700, 40), F(700, 40, 'serif'), F(400, 40, 'tiro')]) { await document.fonts.load(f, 'रात्री दोन वाजता abc ₹०१२'); } await document.fonts.ready; return true; };
window.render = render;
