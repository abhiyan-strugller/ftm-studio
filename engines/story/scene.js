const W = 1080, H = 1920, FPS = 30;
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
const TOTAL = TL.total, FRAMES = Math.ceil(TOTAL * FPS);
const FONT = "'Inter','Helvetica Neue','DejaVu Sans',Arial,sans-serif";
const TH = {
  news:      { bg: '#0a1124', sky: '#16275a', far: '#15224d', mid: '#1c2f66', ground: '#27437f', acc: '#e5b94a', acc2: '#6fa8ff', shirt: '#2b3a5c', chip: 'NEWS', glow: 'rgba(229,185,74,.18)' },
  education: { bg: '#061a17', sky: '#0f3a30', far: '#0d3a30', mid: '#135142', ground: '#1b6b54', acc: '#3fd18a', acc2: '#e5b94a', shirt: '#1f4f6b', chip: 'LEARN', glow: 'rgba(63,209,138,.16)' },
  awareness: { bg: '#1c0a12', sky: '#40152a', far: '#3a1425', mid: '#561b2e', ground: '#7a2538', acc: '#ffb347', acc2: '#ff6b4a', shirt: '#3b2b4f', chip: 'WATCH OUT', glow: 'rgba(255,107,74,.18)' }
};
const TYPE = TH[DOC.type] ? DOC.type : 'news', T = TH[TYPE];
const RED = '#ff5a5f', SKIN = '#f4f1ea', INK = '#10172b';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t, a, b) => clamp((t - a) / (b - a));
const ease = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const eo = x => 1 - Math.pow(1 - x, 3);
let SEED = 0; for (const ch of (DOC.slug || 'x')) SEED = (SEED * 31 + ch.charCodeAt(0)) >>> 0;
function rnd(i) { let x = (SEED + i * 7919) >>> 0; x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return (x % 10000) / 10000; }
function setFont(size, w = 700) { ctx.font = w + ' ' + size + 'px ' + FONT; }
function tw(text, size, w = 700) { ctx.save(); setFont(size, w); const r = ctx.measureText(text).width; ctx.restore(); return r; }
function wrap(text, size, maxw, w = 700) {
  const words = String(text).split(/\s+/), out = []; let cur = '';
  for (const wd of words) { const t = cur ? cur + ' ' + wd : wd; if (tw(t, size, w) > maxw && cur) { out.push(cur); cur = wd; } else cur = t; }
  if (cur) out.push(cur); return out;
}
function text(s, x, y, size, col, a = 1, o = {}) {
  ctx.save(); ctx.globalAlpha = a; setFont(size, o.w || 700); ctx.textAlign = o.align || 'center'; ctx.textBaseline = 'alphabetic';
  if (o.stroke !== false) { ctx.lineJoin = 'round'; ctx.strokeStyle = o.strokeCol || 'rgba(5,8,18,.75)'; ctx.lineWidth = Math.max(4, size * .14); ctx.strokeText(s, x, y); }
  ctx.fillStyle = col; ctx.fillText(s, x, y); ctx.restore();
}
function fitBlock(lines, maxw, maxh, start, min) {
  for (let size = start; size >= min; size -= 2) {
    const wr = lines.map(l => wrap(l, size, maxw)), n = wr.reduce((a, b) => a + b.length, 0);
    if (n * size * 1.28 <= maxh) return { size, wr };
  }
  return { size: min, wr: lines.map(l => wrap(l, min, maxw)) };
}
function block(lines, cx, y0, maxw, maxh, start, min, col, lt, firstCol) {
  const { size, wr } = fitBlock(lines, maxw, maxh, start, min); let y = y0 + size;
  wr.forEach((ls, li) => {
    const a = eo(prog(lt, .25 + li * .55, .75 + li * .55)), dy = (1 - a) * 22;
    ls.forEach(l => { text(l, cx, y + dy, size, li === 0 && firstCol ? firstCol : col, a); y += size * 1.28; });
  });
  return y;
}
function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function ln(x1, y1, x2, y2, col, w, cap = 'round') { ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.strokeStyle = col; ctx.lineWidth = w; ctx.lineCap = cap; ctx.stroke(); }
function circ(x, y, r, fill, stroke, sw = 6) { ctx.beginPath(); ctx.arc(x, y, r, 0, 7); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = sw; ctx.stroke(); } }
function coin(x, y, r, a = 1) { ctx.save(); ctx.globalAlpha = a; circ(x, y, r, '#e5b94a', '#b8892a', r * .12); circ(x, y, r * .68, null, '#b8892a', r * .07); setFont(r * 1.1, 700); ctx.fillStyle = '#8a6418'; ctx.textAlign = 'center'; ctx.fillText('$', x, y + r * .38); ctx.restore(); }

function hero(x, y, s, o) {
  o = o || {}; const emo = o.emo || 'deadpan', sw = o.walk ? Math.sin(o.phase || 0) : 0;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(0,0,0,.28)'; ctx.beginPath(); ctx.ellipse(0, 6, 62, 12, 0, 0, 7); ctx.fill();
  ln(-16, -44, -16 + sw * 18, -4, SKIN, 12); ln(16, -44, 16 - sw * 18, -4, SKIN, 12);
  rr(-52, -170, 104, 132, 30); ctx.fillStyle = o.shirt || T.shirt; ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,.07)'; rr(-52, -170, 40, 132, 30); ctx.fill();
  const armL = o.armL || [-86 + sw * 14, -78], armR = o.armR || [86 - sw * 14, -78];
  ln(-44, -140, armL[0], armL[1], SKIN, 13); ln(44, -140, armR[0], armR[1], SKIN, 13);
  ctx.beginPath(); ctx.ellipse(0, -232, 52, 62, 0, 0, 7); ctx.fillStyle = SKIN; ctx.fill();
  ctx.beginPath(); ctx.ellipse(-16, -250, 22, 30, -.4, 0, 7); ctx.fillStyle = 'rgba(255,255,255,.55)'; ctx.fill();
  const ey = -236, bl = Math.sin((o.t || 0) * 2.1) > .985 ? .2 : 1;
  if (emo === 'shock') { circ(-19, ey, 13, '#fff', INK, 3); circ(19, ey, 13, '#fff', INK, 3); circ(-19, ey, 5, INK); circ(19, ey, 5, INK); }
  else { ctx.fillStyle = INK; ctx.beginPath(); ctx.ellipse(-19, ey, 5.5, 5.5 * bl, 0, 0, 7); ctx.fill(); ctx.beginPath(); ctx.ellipse(19, ey, 5.5, 5.5 * bl, 0, 0, 7); ctx.fill(); }
  ctx.lineCap = 'round'; ctx.strokeStyle = INK; ctx.lineWidth = 4.5;
  const my = -204; ctx.beginPath();
  if (emo === 'worry') { ln(-34, -256, -8, -266, INK, 4.5); ln(8, -266, 34, -256, INK, 4.5); ctx.beginPath(); ctx.moveTo(-13, my + 8); ctx.quadraticCurveTo(0, my - 4, 13, my + 8); ctx.stroke(); }
  else if (emo === 'smirk') { ln(-34, -258, -8, -256, INK, 4.5); ln(8, -266, 34, -258, INK, 4.5); ctx.beginPath(); ctx.moveTo(-12, my); ctx.quadraticCurveTo(4, my + 6, 16, my - 4); ctx.stroke(); }
  else if (emo === 'smile') { ctx.beginPath(); ctx.moveTo(-17, my - 2); ctx.quadraticCurveTo(0, my + 16, 17, my - 2); ctx.stroke(); }
  else if (emo === 'shock') { ln(-34, -268, -8, -260, INK, 4.5); ln(8, -260, 34, -268, INK, 4.5); ctx.beginPath(); ctx.ellipse(0, my + 2, 8, 11, 0, 0, 7); ctx.fillStyle = INK; ctx.fill(); }
  else { ctx.beginPath(); ctx.moveTo(-13, my); ctx.lineTo(13, my); ctx.stroke(); }
  ctx.restore();
}

function backdrop(t) {
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, T.bg); g.addColorStop(.55, T.sky); g.addColorStop(1, T.bg);
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const gl = ctx.createRadialGradient(850, 360, 20, 850, 360, 520); gl.addColorStop(0, T.glow); gl.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = gl; ctx.fillRect(0, 0, W, H);
  if (TYPE === 'awareness') {
    for (let i = 0; i < 38; i++) { const x = rnd(i) * W, sp = 18 + rnd(i + 50) * 40, y = H - ((t * sp + rnd(i + 99) * H) % H); circ(x + Math.sin(t + i) * 14, y, 2 + rnd(i + 7) * 3, null); ctx.globalAlpha = .12 + rnd(i + 3) * .3; circ(x + Math.sin(t + i) * 14, y, 2 + rnd(i + 7) * 3, T.acc2); ctx.globalAlpha = 1; }
  } else {
    for (let i = 0; i < 70; i++) { const tw_ = .35 + .65 * Math.abs(Math.sin(t * (.6 + rnd(i + 5)) + i)); ctx.globalAlpha = tw_ * .85; circ(rnd(i) * W, 120 + rnd(i + 31) * 800, .8 + rnd(i + 9) * 2, '#fff'); } ctx.globalAlpha = 1;
  }
  circ(850, 360, 74, TYPE === 'awareness' ? '#f3d9c9' : '#f4f1ea'); circ(870, 345, 74, null);
  const layers = [[T.far, 1010, 130, .0042, 5], [T.mid, 1130, 110, .0058, 9]];
  layers.forEach(([col, base, amp, fr, sp], k) => {
    ctx.beginPath(); ctx.moveTo(0, H);
    for (let x = 0; x <= W; x += 12) { const y = base + amp * Math.sin(x * fr + t * sp * .01 + k * 2) * .7 + amp * .5 * Math.sin(x * fr * 2.7 + k + t * sp * .006); ctx.lineTo(x, y); }
    ctx.lineTo(W, H); ctx.closePath(); ctx.fillStyle = col; ctx.fill();
  });
}

function arm(fx, fy, s, hx, hy) { return [(hx - fx) / s, (hy - fy) / s]; }

function sceneBoulder(lt, dur, label) {
  const q = prog(lt, .2, dur - .2), y0 = 1250, y1 = 640, a = Math.atan((y1 - y0) / W), d = [Math.cos(a), Math.sin(a)], n = [Math.sin(a), -Math.cos(a)];
  ctx.beginPath(); ctx.moveTo(0, H); ctx.lineTo(0, y0); ctx.lineTo(W, y1); ctx.lineTo(W, H); ctx.closePath(); ctx.fillStyle = T.ground; ctx.fill();
  ctx.setLineDash([16, 14]); ln(0, y0, W, y1, T.acc, 4, 'butt'); ctx.setLineDash([]);
  ln(930, y1 + 16, 930, y1 - 130, SKIN, 5); ctx.beginPath(); ctx.moveTo(930, y1 - 130); ctx.lineTo(1010, y1 - 100); ctx.lineTo(930, y1 - 70); ctx.fillStyle = '#3fd18a'; ctx.fill();
  const bx = 330 + q * 360, by = y0 + (y1 - y0) * (bx / W), r = 176 - 22 * q, cx = bx + n[0] * r, cy = by + n[1] * r;
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(lt * .9);
  circ(0, 0, r, '#c0453f', '#8f2f2b', 8); circ(-r * .18, -r * .18, r * .72, '#a93a35');
  ctx.strokeStyle = '#7d2724'; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(-r * .6, -r * .1); ctx.lineTo(-r * .2, r * .1); ctx.lineTo(-r * .3, r * .5); ctx.moveTo(r * .1, -r * .6); ctx.lineTo(r * .3, -r * .2); ctx.stroke(); ctx.restore();
  text(label || '$', cx, cy + r * .28, r * .85, '#ffd9d6', 1, { stroke: false });
  const fx = bx - d[0] * (r + 130), fy = y0 + (y1 - y0) * (fx / W), s = 1.35, hx = cx - d[0] * r * .98 - n[0] * 4, hy = cy - d[1] * r * .98;
  hero(fx, fy, s, { emo: 'worry', walk: true, phase: lt * 7, t: lt, armL: arm(fx, fy, s, hx, hy + 20), armR: arm(fx, fy, s, hx - 6, hy - 22) });
}

function sceneGrowth(lt, dur) {
  const q = prog(lt, .2, dur - .2), n = 6, base = 1240, x0 = 90, bw = 150;
  for (let i = 0; i < n; i++) {
    const hh = (80 * Math.pow(1.5, i)) * eo(prog(lt, .1 + i * .18, .6 + i * .18)), x = x0 + i * (bw + 8);
    rr(x, base - hh, bw, hh + 4, 10); ctx.fillStyle = i === n - 1 ? T.acc : T.ground; ctx.fill(); ctx.strokeStyle = T.acc; ctx.lineWidth = 4; ctx.stroke();
    if (hh > 60) coin(x + bw / 2, base - hh - 36 - Math.abs(Math.sin(lt * 3 + i)) * 8, 26, eo(prog(lt, .5 + i * .18, 1 + i * .18)));
  }
  const si = Math.min(n - 1, Math.floor(q * n)), fr = q * n - si, hhs = i => 80 * Math.pow(1.5, i), px = x0 + si * (bw + 8) + bw / 2 + (bw + 8) * fr * .4;
  const hy = base - hhs(si) - 4 - Math.sin(fr * Math.PI) * 120 - (hhs(Math.min(n - 1, si + 1)) - hhs(si)) * fr * .5;
  hero(px, hy, 1.15, { emo: 'smile', walk: true, phase: lt * 8, t: lt, armL: [-80, -190 + Math.sin(lt * 6) * 12], armR: [80, -190 - Math.sin(lt * 6) * 12] });
}

function sceneLeak(lt, dur) {
  const q = prog(lt, .2, dur - .2), jx = 230, jy = 330, jw = 520, jh = 700, lvl = .82 - .5 * q;
  ctx.save(); rr(jx, jy, jw, jh, 60); ctx.clip(); ctx.fillStyle = 'rgba(255,255,255,.07)'; ctx.fillRect(jx, jy, jw, jh);
  const top = jy + jh * (1 - lvl); ctx.fillStyle = 'rgba(229,185,74,.28)'; ctx.fillRect(jx, top, jw, jh);
  for (let i = 0; i < 40; i++) { const cx = jx + 50 + (i % 6) * 84 + (Math.floor(i / 6) % 2) * 30, cy = jy + jh - 40 - Math.floor(i / 6) * 52; if (cy > top + 18) coin(cx, cy, 30); }
  ctx.restore(); rr(jx, jy, jw, jh, 60); ctx.strokeStyle = T.acc2; ctx.lineWidth = 10; ctx.stroke();
  [330, 490, 650].forEach((hx, k) => { circ(hx, jy + jh - 4, 13, T.bg); for (let j = 0; j < 7; j++) { const yy = jy + jh + ((lt * 340 + j * 110 + k * 40) % 780); coin(hx + Math.sin(j + k) * 16, yy, 22, clamp(1 - (yy - jy - jh) / 760)); } });
  const fx = 900, fy = 1190, s = 1.15; hero(fx, fy, s, { emo: 'worry', t: lt, armL: arm(fx, fy, s, jx + jw + 6, jy + jh * .66 + Math.sin(lt * 5) * 14), armR: [60, -230] });
}

function sceneScam(lt, dur) {
  const q = prog(lt, .2, dur - .2), px = 330, py = 360, pw = 420, ph = 780;
  rr(px, py, pw, ph, 56); ctx.fillStyle = '#12101a'; ctx.fill(); ctx.strokeStyle = '#cfd3e0'; ctx.lineWidth = 8; ctx.stroke();
  rr(px + 22, py + 60, pw - 44, ph - 120, 30); ctx.fillStyle = '#1d2132'; ctx.fill();
  const msgs = DOC.bubbles || ['Urgent!', 'Verify now', 'Send $'], cols = [RED, T.acc, RED];
  msgs.slice(0, 3).forEach((m, i) => { const a = eo(prog(lt, .3 + i * .6, .8 + i * .6)); ctx.save(); ctx.globalAlpha = a; rr(px + 50, py + 130 + i * 190 + (1 - a) * 30, pw - 130, 120, 28); ctx.fillStyle = cols[i]; ctx.fill(); setFont(46); ctx.fillStyle = i === 1 ? INK : '#fff'; ctx.textAlign = 'center'; ctx.fillText(m, px + 50 + (pw - 130) / 2, py + 130 + i * 190 + 78 + (1 - a) * 30); ctx.restore(); });
  const hx = 540 + Math.sin(lt * 2.2) * 40, hy = 250 + q * 480;
  ln(540, 180, hx, hy, 'rgba(255,255,255,.7)', 4); ctx.beginPath(); ctx.arc(hx, hy + 22, 22, -Math.PI / 2, Math.PI * .9); ctx.strokeStyle = '#cfd3e0'; ctx.lineWidth = 7; ctx.stroke(); coin(hx + 4, hy + 74, 26);
  const pulse = 1 + .08 * Math.sin(lt * 7); ctx.save(); ctx.translate(880, 470); ctx.scale(pulse, pulse); ctx.beginPath(); ctx.moveTo(0, -80); ctx.lineTo(80, 60); ctx.lineTo(-80, 60); ctx.closePath(); ctx.fillStyle = T.acc; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 8; ctx.lineJoin = 'round'; ctx.stroke(); text('!', 0, 44, 90, INK, 1, { stroke: false }); ctx.restore();
  const fx = 170, fy = 1200, s = 1.2; hero(fx, fy, s, { emo: q > .7 ? 'worry' : 'shock', t: lt, armL: [-70, -190 - Math.sin(lt * 6) * 10], armR: arm(fx, fy, s, px - 8, py + ph * .55) });
}

function sceneShield(lt, dur) {
  const q = eo(prog(lt, .2, 1.6)), cx = 540, cy = 720;
  ctx.save(); ctx.translate(cx, cy); ctx.scale(.8 + .2 * q, .8 + .2 * q); ctx.globalAlpha = q;
  ctx.beginPath(); ctx.moveTo(0, -260); ctx.bezierCurveTo(150, -200, 250, -190, 250, -190); ctx.lineTo(250, 40); ctx.bezierCurveTo(250, 170, 120, 250, 0, 300); ctx.bezierCurveTo(-120, 250, -250, 170, -250, 40); ctx.lineTo(-250, -190); ctx.bezierCurveTo(-250, -190, -150, -200, 0, -260); ctx.closePath();
  ctx.fillStyle = T.glow.replace(/[\d.]+\)$/, '.5)'); ctx.fill(); ctx.strokeStyle = T.acc; ctx.lineWidth = 12; ctx.stroke(); ctx.restore();
  const ck = eo(prog(lt, .9, 1.9)); if (ck > 0) { ctx.beginPath(); ctx.moveTo(cx - 100, cy + 10); const m1 = Math.min(1, ck * 2), m2 = Math.max(0, ck * 2 - 1); ctx.lineTo(cx - 100 + 60 * m1, cy + 10 + 70 * m1); if (m2 > 0) ctx.lineTo(cx - 40 + 150 * m2, cy + 80 - 150 * m2); ctx.strokeStyle = T.acc; ctx.lineWidth = 26; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke(); }
  [1, 2, 3].forEach((k, i) => { const a = eo(prog(lt, 1.4 + i * .5, 1.9 + i * .5)); ctx.globalAlpha = a; circ(210 + i * 330, 1130, 46, T.acc, null); text(String(k), 210 + i * 330, 1146, 48, INK, 1, { stroke: false }); ctx.globalAlpha = 1; });
  hero(900, 1000 + 0, .9, { emo: 'smile', t: lt, armR: [70, -210 - Math.sin(lt * 5) * 14] });
}

function sceneCity(lt, dur, down) {
  const q = prog(lt, .2, dur - .2), base = 1250;
  for (let i = 0; i < 12; i++) {
    const bw = 80 + rnd(i) * 40, x = i * 92 - 10, bh = 240 + rnd(i + 20) * 520 * eo(prog(lt, .05 + i * .05, .6 + i * .05));
    rr(x, base - bh, bw, bh + 10, 4); ctx.fillStyle = i % 2 ? T.mid : T.far; ctx.fill();
    for (let r_ = 0; r_ < bh / 56 - 1; r_++) for (let c = 0; c < 2; c++) { ctx.globalAlpha = rnd(i * 17 + r_ * 3 + c + Math.floor(lt * 1.5)) > .35 ? .75 : .12; ctx.fillStyle = T.acc; ctx.fillRect(x + 14 + c * 34, base - bh + 22 + r_ * 56, 20, 26); } ctx.globalAlpha = 1;
  }
  const ac = down ? RED : '#3fd18a', s = down ? -1 : 1, p = eo(prog(lt, .4, 1.5)), ay = 560, pts = [[540, ay - 190 * s], [690, ay + 20 * s], [600, ay + 20 * s], [600, ay + 190 * s], [480, ay + 190 * s], [480, ay + 20 * s], [390, ay + 20 * s]];
  ctx.save(); ctx.globalAlpha = p; ctx.translate(540, ay); ctx.scale(1, .6 + .4 * p); ctx.translate(-540, -ay); ctx.beginPath(); pts.forEach((pt, i) => i ? ctx.lineTo(pt[0], pt[1]) : ctx.moveTo(pt[0], pt[1])); ctx.closePath(); ctx.fillStyle = ac; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 8; ctx.lineJoin = 'round'; ctx.stroke(); ctx.restore();
  ctx.fillStyle = T.ground; ctx.fillRect(0, base, W, H - base);
  hero(170 + q * 30, base + 10, 1.2, { emo: down ? 'worry' : 'smirk', t: lt, armR: [80, -230 - Math.sin(lt * 4) * 10] });
}

function drawChart(ch, lt, y0) {
  const data = ch.data, mx = Math.max(...data.map(d => d[1])), unit = ch.unit || '', hl = ch.highlight, k = ease(prog(lt, .4, 1.8));
  const fmt = v => unit === '$' ? '$' + Math.round(v).toLocaleString('en-US') : unit === '%' ? (Math.round(v * 10) / 10) + '%' : String(Math.round(v * 100) / 100);
  ctx.save(); rr(80, y0 - 30, W - 160, 800, 36); ctx.fillStyle = 'rgba(5,8,18,.88)'; ctx.fill(); ctx.restore();
  if (ch.type === 'bars') {
    const n = data.length, bw = Math.min(210, 760 / n - 40), gap = 50, span = n * bw + (n - 1) * gap, x0 = W / 2 - span / 2, base = y0 + 700;
    ln(x0 - 30, base, x0 + span + 30, base, 'rgba(255,255,255,.6)', 5);
    data.forEach(([lab, v], i) => { const h = Math.max(6, 540 * v / mx * k), x = x0 + i * (bw + gap), col = lab === hl ? RED : T.acc; rr(x, base - h, bw, h, 12); ctx.fillStyle = col; ctx.fill(); text(fmt(v * k), x + bw / 2, base - h - 20, Math.min(54, bw * .36), col); text(String(lab), x + bw / 2, base + 52, 40, '#fff', .9); });
  } else {
    data.forEach(([lab, v], i) => { const w = Math.max(14, 600 * v / mx * k), y = y0 + 40 + i * 150, col = lab === hl ? RED : T.acc; text(String(lab), 140, y - 8, 40, '#fff', .95, { align: 'left' }); rr(140, y, w, 64, 12); ctx.fillStyle = col; ctx.fill(); text(fmt(v * k), 140 + w + 18, y + 48, 46, col, 1, { align: 'left' }); });
  }
}

function pickScene(sl) {
  if (sl.scene) return sl.scene; if (DOC.scene) return DOC.scene;
  const w = ((sl.lines || []).join(' ') + ' ' + (DOC.title || '')).toLowerCase();
  if (/scam|fraud|phish|impersonat|fake|romance|spoof|trick/.test(w)) return 'scam';
  if (/interest|debt|minimum|loan|mortgage|owe|balance|apr/.test(w)) return 'boulder';
  if (/fee|inflation|subscription|shrink|leak|price|cost/.test(w)) return 'leak';
  if (/compound|invest|grow|saving|tfsa|rrsp|401|emergency fund/.test(w)) return 'growth';
  return TYPE === 'education' ? 'growth' : TYPE === 'awareness' ? 'scam' : 'city';
}
function drawScene(name, sl, lt, dur) {
  const w = ((sl.lines || []).join(' ') + ' ' + (DOC.title || '')).toLowerCase();
  if (name === 'boulder') sceneBoulder(lt, dur, sl.label || DOC.label || '$');
  else if (name === 'growth') sceneGrowth(lt, dur);
  else if (name === 'leak') sceneLeak(lt, dur);
  else if (name === 'scam') sceneScam(lt, dur);
  else if (name === 'shield') sceneShield(lt, dur);
  else sceneCity(lt, dur, /\b(down|fall|fell|drop|plunge|crash|slump|cut|lose|loss)\b/.test(w) && !/\b(up|rise|rose|record|surge|jump|gain)\b/.test(w));
}

function draw(frame) {
  const t = frame / FPS;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; backdrop(t);
  text('FOLLOW THE MONEY', 60, 112, 30, '#fff', .85, { align: 'left', stroke: false });
  const cw = tw(T.chip, 26) + 44; rr(W - 60 - cw, 80, cw, 52, 26); ctx.fillStyle = T.acc; ctx.fill(); text(T.chip, W - 60 - cw / 2, 116, 26, INK, 1, { stroke: false });
  ctx.fillStyle = T.acc; ctx.fillRect(0, 0, W * clamp(t / TOTAL), 10);
  let i = TL.slides.findIndex(s => t >= s.start && t < s.start + s.dur); if (i < 0) i = TL.slides.length - 1;
  const s = TL.slides[i], sl = DOC.slides[i], lt = t - s.start, a = clamp(lt / .3) * clamp((s.start + s.dur - t) / .25), L = sl.lines || [];
  ctx.save(); ctx.globalAlpha = a;
  if (sl.kind === 'hook') {
    ctx.save(); ctx.globalAlpha = a * .5; drawScene(pickScene(sl), sl, lt, s.dur); ctx.restore();
    let big = sl.big || ''; const m = sl.countup && big.match(/^([^\d-]*)(-?[\d,]*\.?\d+)(.*)$/);
    if (m) { const dec = (m[2].split('.')[1] || '').length, v = parseFloat(m[2].replace(/,/g, '')) * ease(prog(lt, .3, Math.min(2.8, s.dur * .5))); big = m[1] + v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec }) + m[3]; }
    const bs = Math.min(230, 960 / Math.max(1, tw(big, 100) / 100)); const sc = 1 + .04 * Math.sin(lt * 3);
    ctx.save(); ctx.translate(W / 2, 520); ctx.scale(sc, sc); text(big, 0, 0, bs, T.acc, 1, { strokeCol: 'rgba(5,8,18,.9)' }); ctx.restore();
    block(L, W / 2, 1290, 900, 360, 56, 38, '#fff', lt);
  } else if (sl.kind === 'take') {
    const emo = 'smirk', bx = 90, by = 300, bw = W - 180;
    const { size, wr } = fitBlock(L, bw - 90, 520, 58, 38), nl = wr.reduce((p, q) => p + q.length, 0), bh = nl * size * 1.28 + 80;
    ctx.save(); const pop = eo(prog(lt, .1, .6)); ctx.translate(W / 2, by + bh / 2); ctx.scale(pop, pop); ctx.translate(-W / 2, -(by + bh / 2));
    rr(bx, by, bw, bh, 44); ctx.fillStyle = '#f7f4ec'; ctx.fill(); ctx.beginPath(); ctx.moveTo(W / 2 - 40, by + bh - 2); ctx.lineTo(W / 2, by + bh + 70); ctx.lineTo(W / 2 + 50, by + bh - 2); ctx.fill();
    let y = by + 36 + size; wr.forEach((ls, li) => ls.forEach(l => { text(l, W / 2, y, size, li === 0 ? '#1b7f4e' : INK, 1, { stroke: false }); y += size * 1.28; })); ctx.restore();
    hero(W / 2, 1480, 2.0 + .03 * Math.sin(lt * 2), { emo, t: lt, armR: [95, -170 - Math.sin(lt * 4) * 8] });
  } else if (sl.kind === 'end') {
    drawScene(sl.scene || (TYPE === 'awareness' ? 'shield' : TYPE === 'education' ? 'growth' : 'city'), sl, lt, s.dur);
    const y = block(L, W / 2, 1290, 900, 280, 52, 36, '#fff', lt);
    const pul = 1 + .05 * Math.sin(lt * 5), tx = 'Follow for the money trail.', fs = 46, bw = tw(tx, fs) + 70;
    ctx.save(); ctx.translate(W / 2, Math.min(1580, y + 70)); ctx.scale(pul, pul); rr(-bw / 2, -46, bw, 92, 46); ctx.fillStyle = T.acc; ctx.fill(); text(tx, 0, 16, fs, INK, 1, { stroke: false }); ctx.restore();
  } else {
    if (sl.chart) { drawChart(sl.chart, lt, 300); hero(930, 1250, .8, { emo: TYPE === 'awareness' ? 'worry' : 'smirk', t: lt }); block(L, W / 2, 1290, 900, 340, 52, 36, '#fff', lt); }
    else { drawScene(pickScene(sl), sl, lt, s.dur); block(L, W / 2, 1290, 900, 340, 54, 36, '#fff', lt); }
  }
  ctx.restore();
  if (DOC.source_line) { const sw_ = wrap(DOC.source_line, 24, 960, 500); sw_.slice(0, 2).forEach((l, k) => text(l, W / 2, 1812 + k * 30, 24, '#fff', .62, { w: 500, stroke: false })); }
  const v = ctx.createRadialGradient(W / 2, H / 2, 600, W / 2, H / 2, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.4)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
}
window.draw = draw; window.FRAMES = FRAMES; window.FPS = FPS;
