// A small sailing game. One file, no libraries, nothing is sent anywhere.
const $ = id => document.getElementById(id), cv = $('c'), g = cv.getContext('2d');
const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
const [sea, rocks, ship, bits] = await Promise.all(['sea.jpg','rocks.webp','ship.webp','bits.webp'].map(load));
const H = 720, SX = 190, R = Math.random, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
let W = 1280, k = 1, S, state = 'ready', keys = {}, aim = null, last = 0;
let best = 0; try { best = +localStorage.getItem('last-run') || 0; } catch {}
$('best').textContent = best;

function size() { const r = Math.min(devicePixelRatio || 1, 2); cv.width = innerWidth * r; cv.height = innerHeight * r; k = cv.height / H; W = cv.width / k; }
addEventListener('resize', size); size();

const fresh = () => ({y:H / 2, vy:0, x:0, v:300, gold:0, rocks:[], coins:[], snakes:[], wake:[], pops:[], nextRock:W * .75, nextCoin:W * .6, nextSnake:9000, gap:H / 2, t:0, over:0});

function spawnSnakes(edge, hard) {
  while (S.nextSnake < edge + 700) { S.snakes.push({x:S.nextSnake + 160, dir:R() < .5 ? 1 : -1, t:0}); S.nextSnake += 6500 - 2600 * hard + R() * 2500; }
}
/** Rocks always leave a lane open around `gap`, which wanders slowly enough to follow. */
function spawn() {
  const edge = S.x + W + 200, hard = Math.min(S.x / 26000, 1);
  spawnSnakes(edge, hard);
  while (S.nextRock < edge) {
    S.gap = clamp(S.gap + (R() - .5) * 330, 130, H - 130);
    const room = 128 - 30 * hard, n = 1 + (R() < .35 + .5 * hard);
    for (let i = 0; i < n; i++) {
      const s = .5 + R() * .62, r = 80 * s, up = i ? !S.up : (S.up = R() < .5);
      const a = up ? -30 : S.gap + room + r, b = up ? S.gap - room - r : H + 30;
      if (b > a && !S.snakes.some(q => Math.abs(q.x - S.nextRock) < 330)) S.rocks.push({x:S.nextRock + (R() - .5) * 90, y:a + R() * (b - a), r, s, i:R() * 6 | 0, a:R() * 6.28});
    }
    S.lane = [...(S.lane ?? []).slice(-6), [S.nextRock, S.gap]];
    S.nextRock += 330 - 90 * hard + R() * 120;
  }
  while (S.nextCoin < S.nextRock - 330) {
    const l = S.lane, n = 3 + (R() * 4 | 0);
    for (let i = 0; i < n; i++) {
      const x = S.nextCoin + i * 62; let j = l.findIndex(p => p[0] > x); if (j < 1) j = l.length - 1;
      const [a, b] = [l[Math.max(j - 1, 0)], l[j]], t = clamp((x - a[0]) / ((b[0] - a[0]) || 1), 0, 1);
      S.coins.push({x, y:a[1] + (b[1] - a[1]) * t * t * (3 - 2 * t)});
    }
    S.nextCoin += n * 62 + 260 + R() * 420;
  }
}
// The serpent crosses the lane while the ship approaches: head first, 7 coils behind it.
const coil = (s, i) => { const p = s.t * 215 - i * 38, y = s.dir > 0 ? p - 60 : H + 60 - p; return [s.x + Math.sin(p / 74) * 44, y, i ? 26 * (1 - i / 11) : 24]; };

function step(dt) {
  S.t += dt; S.v = 300 + Math.min(S.x / 95, 270); S.x += S.v * dt;
  const push = (keys.ArrowDown || keys.s ? 1 : 0) - (keys.ArrowUp || keys.w ? 1 : 0);
  const want = push ? push * 390 : aim === null ? 0 : clamp((aim - S.y) * 6, -430, 430);
  S.vy += (want - S.vy) * Math.min(1, dt * 7); S.y = clamp(S.y + S.vy * dt, 46, H - 46);
  spawn();
  S.wake.push([S.x + SX - 92, S.y, S.vy / S.v]); if (S.wake.length > 90) S.wake.shift();
  const px = S.x + SX, tilt = Math.atan2(S.vy, S.v), hull = [-62, -22, 20, 60].map(o => [px + Math.cos(tilt) * o, S.y + Math.sin(tilt) * o]);
  const hit = (x, y, r) => hull.some(([a, b]) => Math.hypot(a - x, b - y) < r + 17);
  S.coins = S.coins.filter(c => { if (hit(c.x, c.y, 30)) { S.gold++; S.pops.push({x:c.x, y:c.y, t:0}); return false; } return c.x > S.x - 60; });
  S.rocks = S.rocks.filter(r => r.x > S.x - 260);
  for (const s of S.snakes) if (s.x - S.x - SX < S.v * 3.3) s.t += dt;
  S.snakes = S.snakes.filter(s => s.x > S.x - 200);
  S.pops = S.pops.filter(p => (p.t += dt) < .6);
  if (S.rocks.some(r => hit(r.x, r.y, r.r * .9))) end('Aground', 'The rocks got you');
  else if (S.snakes.some(s => s.t && Array.from({length:8}, (_, i) => coil(s, i)).some(c => hit(...c)))) end('Swallowed whole', 'The serpent got you');
  $('d').textContent = miles(); $('g').textContent = S.gold;
}
const miles = () => Math.floor(S.x / 100), score = () => miles() + S.gold * 5;
function end(title, why) {
  state = 'over'; S.over = performance.now(); const n = score(), rec = n > best;
  if (rec) { best = n; try { localStorage.setItem('last-run', n); } catch {} $('best').textContent = n; }
  $('t').textContent = title; $('s').textContent = `${why} after ${miles()} miles with ${S.gold} gold. Score ${n}${rec ? ', your best yet' : ''}.`; $('go').textContent = 'Sail again'; $('card').hidden = false; $('go').focus();
}

function sprite(im, sx, sy, sw, sh, x, y, s, a) { g.save(); g.translate(x, y); g.rotate(a); g.drawImage(im, sx, sy, sw, sh, -sw * s / 2, -sh * s / 2, sw * s, sh * s); g.restore(); }
function draw(now) {
  g.setTransform(k, 0, 0, k, 0, 0);
  const off = S.x % 1440; for (let x = -off; x < W; x += 1440) g.drawImage(sea, x, 0, 1441, H);
  g.lineCap = 'round';
  for (const side of [-1, 1]) for (let i = 1; i < S.wake.length; i++) {
    const [x0, y0] = S.wake[i - 1], [x1, y1] = S.wake[i], n = S.wake.length - i, w = m => side * (13 + m * .62);
    g.strokeStyle = `rgba(236,232,216,${.42 * (1 - n / 90)})`; g.lineWidth = 3 + n * .08; g.beginPath(); g.moveTo(x0 - S.x, y0 + w(n + 1)); g.lineTo(x1 - S.x, y1 + w(n)); g.stroke();
  }
  for (const r of S.rocks) sprite(rocks, r.i * 300, 0, 300, 300, r.x - S.x, r.y, r.s, 0);
  if (state !== 'ready') for (const c of S.coins) sprite(bits, 0, 12, 96, 96, c.x - S.x, c.y + Math.sin(now / 300 + c.x) * 4, .62, 0);
  for (const s of S.snakes) if (s.t) {
    for (let i = 7; i > 0; i--) { const [x, y, r] = coil(s, i); sprite(bits, 96, 12, 96, 96, x - S.x, y, r / 32, 0); }
    const [x, y] = coil(s, 0), [a, b] = coil(s, .5); sprite(bits, 192, 0, 190, 120, x - S.x, y, .62, Math.atan2(y - b, x - a));
  }
  sprite(ship, 0, 0, 300, 170, SX, S.y, .56 , Math.atan2(S.vy, S.v) * .8 + Math.sin(now / 700) * .015);
  for (const p of S.pops) { g.globalAlpha = 1 - p.t / .6; g.fillStyle = '#ffd98c'; g.font = '600 26px Georgia'; g.textAlign = 'center'; g.fillText('+5', p.x - S.x, p.y - 30 - p.t * 60); g.globalAlpha = 1; }
  const v = g.createRadialGradient(W / 2, H / 2, H * .4, W / 2, H / 2, W * .66); v.addColorStop(0, '#0000'); v.addColorStop(1, '#030a14b0'); g.fillStyle = v; g.fillRect(0, 0, W, H);
}
function frame(now) {
  let dt = Math.min((now - last) / 1000, .05); last = now;
  if (state === 'run') for (; dt > 0 && state === 'run'; dt -= 1 / 90) step(Math.min(dt, 1 / 90));
  draw(now); requestAnimationFrame(frame);
}
function start() {
  if (state === 'run' || (state === 'over' && performance.now() - S.over < 450)) return;
  if (state !== 'paused') { S = fresh(); aim = null; } state = 'run'; $('card').hidden = true; document.activeElement?.blur();
}
function pause() { if (state !== 'run') return; state = 'paused'; $('t').textContent = 'At anchor'; $('s').textContent = 'The game is paused.'; $('go').textContent = 'Carry on'; $('card').hidden = false; }
$('card').onclick = start;
addEventListener('pointermove', e => aim = e.clientY / innerHeight * H);
addEventListener('pointerdown', e => aim = e.clientY / innerHeight * H);
addEventListener('keydown', e => {
  const key = e.key.length === 1 ? e.key.toLowerCase() : e.key;
  if (['ArrowUp','ArrowDown','w','s'].includes(key)) { keys[key] = true; aim = null; e.preventDefault(); }
  if (key === ' ' || key === 'Enter') { if (e.target.closest?.('a')) return; e.preventDefault(); if (!e.repeat) start(); }
  if (key === 'p' || key === 'Escape') state === 'run' ? pause() : state === 'paused' && start();
});
addEventListener('keyup', e => delete keys[e.key.length === 1 ? e.key.toLowerCase() : e.key]);
addEventListener('blur', () => { keys = {}; pause(); });
S = fresh(); spawn(); requestAnimationFrame(frame);
