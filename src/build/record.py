# Screen recording of the Ur demo, rendered frame by frame so it plays smoothly:
# every animation on the page is set to the frame's time, and the interactions (tap a story, drag the Earth,
# drag the Moon, tap the sun) are played exactly as the app's own script does them, with a drawn cursor.
#   python3 record.py <app index.html> <frames dir> [fps] [start] [end]
import os, sys, time
from playwright.sync_api import sync_playwright

APP, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
FPS = float(sys.argv[3]) if len(sys.argv) > 3 else 30
T0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0
T1 = float(sys.argv[5]) if len(sys.argv) > 5 else 61.5
os.makedirs(OUT, exist_ok=True)

JS = r"""
(() => {
  const svg = document.querySelector('.orbit-stage svg');
  const ROUND = 360000, SLOT = ROUND / 12, RS = parseFloat(svg.getAttribute('data-rs')), SUN = {x: 960, y: 540};
  const NAMES = /^(orbitTurn|orbitBack|moonOrbit|moonAim|moonPhaseD|moonPhaseL|storyVis\d+|tick\d+|s\d+_\w+)$/;
  const SUN_PULSE = /^(sunBreath|rayReach|burstPulse)$/;
  const aurora = svg.querySelector('.orbit-aurora');
  const WEIGHT = [0.3, 0.4, 0.25, 0.25, 1, 1, 0.3, 0.7, 1, 0.55, 0.3, 0.25];
  const wrap = ms => ((ms % ROUND) + ROUND) % ROUND;
  function ease(ms) {
    const n = WEIGHT.length, EDGE = 0.12, s = ms / SLOT, i = Math.floor(s + 0.5), f = s + 0.5 - i;
    const a = WEIGHT[((i % n) + n) % n];
    if (f < EDGE) { const b = WEIGHT[(((i - 1) % n) + n) % n]; return b + (a - b) * (0.5 + 0.5 * f / EDGE); }
    if (f > 1 - EDGE) { const c = WEIGHT[(((i + 1) % n) + n) % n]; return c + (a - c) * (0.5 + 0.5 * (1 - f) / EDGE); }
    return a;
  }
  function wind(ms, pull) {
    const step = SLOT * 0.03; let left = Math.abs(pull); const dir = pull < 0 ? -1 : 1;
    while (left > 0) { const d = Math.min(step, left); ms += dir * d * ease(wrap(ms)); left -= d; }
    return wrap(ms);
  }
  const turn = d => { while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
  const toScreen = (x, y) => { const m = svg.getScreenCTM(); return {x: m.a * x + m.c * y + m.e, y: m.b * x + m.d * y + m.f}; };
  const earthAng = ms => 2 * Math.PI * (ms / ROUND);
  const earthAt = ms => { const a = earthAng(ms); return toScreen(SUN.x + RS * Math.sin(a), SUN.y - RS * Math.cos(a)); };
  const center = sel => { const r = svg.querySelector(sel).getBoundingClientRect(); return {x: r.x + r.width / 2, y: r.y + r.height / 2}; };
  const smooth = k => { k = Math.max(0, Math.min(1, k)); return k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; };
  const lerp = (a, b, k) => ({x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k});

  // the drawn cursor
  const cur = document.createElement('div');
  cur.style.cssText = 'position:fixed;left:0;top:0;width:60px;height:60px;pointer-events:none;z-index:99;transform-origin:0 0;';
  cur.innerHTML = '<svg width="60" height="60" viewBox="-20 -20 60 60" style="overflow:visible">'
    + '<circle class="ring" cx="0" cy="0" r="20" fill="#FBF8F1" fill-opacity="0.18" stroke="#FBF8F1" stroke-opacity="0.8" stroke-width="2" style="opacity:0"/>'
    + '<path d="M 0 0 L 0 25 L 6.2 19.2 L 10.4 28.6 L 14.6 26.8 L 10.4 17.6 L 18.6 17.4 Z" fill="#FBF8F1" stroke="#15140F" stroke-width="1.8" stroke-linejoin="round"/></svg>';
  document.body.appendChild(cur);
  const ring = cur.querySelector('.ring');

  const trans = new Map();
  const S = {cyc: 0, intro: 0, sunT: 0, aur: false, last: 0, pos: {x: 1560, y: 980}, from: null, down: false, show: false,
             spool: null, hold: null, out: null};

  function apply(t) {
    for (const a of document.getAnimations()) {
      if (a.pending) { /* fine: paused below */ }
      a.pause();
      if (typeof CSSTransition !== 'undefined' && a instanceof CSSTransition) {
        if (!trans.has(a)) trans.set(a, t);
        const d = a.effect.getComputedTiming().endTime;
        a.currentTime = Math.min(d, (t - trans.get(a)) * 1000);
        continue;
      }
      const n = a.animationName || '';
      if (NAMES.test(n)) a.currentTime = S.cyc;
      else if (/^intro/.test(n)) a.currentTime = S.intro;
      else if (SUN_PULSE.test(n)) a.currentTime = S.sunT;
      else a.currentTime = t * 1000;
    }
    aurora.style.opacity = S.aur ? '1' : '0';
    cur.style.transform = 'translate(' + S.pos.x + 'px,' + S.pos.y + 'px) scale(1.45)';
    cur.style.opacity = S.show ? '1' : '0';
    ring.style.opacity = S.down ? '1' : '0';
  }

  // cursor travel: from wherever it is to a target (which may move), between t0 and t1
  function travel(t, t0, t1, target) {
    if (t < t0) return;
    if (!S.from || S.from.t0 !== t0) S.from = {t0: t0, p: {x: S.pos.x, y: S.pos.y}};
    S.pos = lerp(S.from.p, target, smooth((t - t0) / (t1 - t0)));
  }

  window.REC = function (t) {
    const dt = Math.max(0, t - S.last) * 1000;
    S.last = t;
    let running = true;

    // 0-10 s: the way in. Her face, the eye opens, the orbit inside
    S.intro = Math.min(10000, t * 1000);
    S.show = t > 12.2 && t < 53.2;

    // 15.5-17.5: to the small circle of story 5, and press it
    if (t >= 15.5 && t < 17.7) travel(t, 15.5, 17.4, center('[data-story="4"]'));
    S.down = (t >= 17.5 && t < 17.66);
    if (t >= 17.6 && !S.spool) {
      const from = S.cyc, to = wrap((4 - 0.5 + 0.04) * SLOT);
      let d = to - from; while (d > ROUND / 2) d -= ROUND; while (d < -ROUND / 2) d += ROUND;
      const N = 240, effort = [0];
      for (let j = 1; j <= N; j++) effort.push(effort[j - 1] + Math.abs(d) / N / ease(wrap(from + d * (j - 0.5) / N)));
      const total = effort[N] || 1;
      S.spool = {t0: 17.6, from, d, N, effort, total, dur: Math.min(4200, 700 + total / SLOT * 170) / 1000, done: false};
    }
    if (S.spool && !S.spool.done) {
      const sp = S.spool, k0 = (t - sp.t0) / sp.dur;
      if (k0 >= 1) { S.cyc = wrap(sp.from + sp.d); sp.done = true; S.aur = false; }
      else {
        const k = smooth(k0), goal = k * sp.total; let at = 1;
        while (at < sp.N && sp.effort[at] < goal) at++;
        const lo = sp.effort[at - 1], hi = sp.effort[at];
        const frac = hi > lo ? Math.min(1, Math.max(0, (goal - lo) / (hi - lo))) : 1;
        S.cyc = wrap(sp.from + sp.d * (at - 1 + frac) / sp.N);
        S.aur = true; running = false;
      }
    }
    if (t >= 18.6 && t < 20.4) travel(t, 18.6, 20.4, {x: 1500, y: 860});

    // 26-27.5: to the Earth; 27.5-37.5: drag it round the sun. Free through stories 5 and 6,
    // then story 7 (forbidden) is heavy and the Earth falls behind the pointer
    if (t >= 26 && t < 27.5) travel(t, 26, 27.5, earthAt(S.cyc));
    if (t >= 27.5 && t < 37.5) {
      if (!S.hold) S.hold = {a0: earthAng(S.cyc), prev: earthAng(S.cyc)};
      const ang = S.hold.a0 + (130 * Math.PI / 180) * smooth((t - 27.5) / 9.6);
      S.cyc = wind(S.cyc, turn(ang - S.hold.prev) / (2 * Math.PI) * ROUND);
      S.hold.prev = ang;
      S.pos = toScreen(SUN.x + RS * Math.sin(ang), SUN.y - RS * Math.cos(ang));
      S.down = true; S.aur = true; running = false;
    } else if (t >= 37.5 && t < 37.6) { S.down = false; S.aur = false; }
    if (t >= 38 && t < 39.8) travel(t, 38, 39.8, {x: 1480, y: 300});

    // 44-45.5: to the Moon; 45.5-49.5: turn it back round the Earth, fine-scrubbing the story
    if (t >= 44 && t < 45.5) travel(t, 44, 45.5, center('[data-drag="moon"]'));
    if (t >= 45.5 && t < 49.5) {
      const e = earthAt(S.cyc);
      if (!S.moon) { const m = center('[data-drag="moon"]'); S.moon = {r: Math.hypot(m.x - e.x, m.y - e.y), a0: Math.atan2(m.x - e.x, e.y - m.y)}; S.moon.prev = S.moon.a0; }
      const ang = S.moon.a0 - (200 * Math.PI / 180) * smooth((t - 45.5) / 3.8);
      S.cyc = wind(S.cyc, turn(ang - S.moon.prev) / (2 * Math.PI) * SLOT);
      S.moon.prev = ang;
      const e2 = earthAt(S.cyc);
      S.pos = {x: e2.x + S.moon.r * Math.sin(ang), y: e2.y - S.moon.r * Math.cos(ang)};
      S.down = true; running = false;
    } else if (t >= 49.5 && t < 49.6) S.down = false;

    // 50-51.5: to the sun, tap it, and go back out through the eye to her face
    if (t >= 50 && t < 51.6) travel(t, 50, 51.5, toScreen(SUN.x + 18, SUN.y + 22));
    if (t >= 51.7 && t < 51.86) S.down = true; else if (t >= 51.86 && t < 52) S.down = false;
    if (t >= 51.86) S.intro = Math.max(0, 10000 - (t - 51.86) * 1500);

    if (running) S.cyc = wrap(S.cyc + dt);
    if (!S.aur) S.sunT += dt;
    apply(t);
    return {x: S.pos.x, y: S.pos.y, cyc: S.cyc, intro: S.intro};
  };
})();
"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto('file://' + APP)
    pg.wait_for_timeout(800)
    pg.evaluate(JS)
    n = int(round(T1 * FPS))
    t_start = time.time()
    for k in range(n):
        t = k / FPS
        st = pg.evaluate('t => REC(t)', t)
        if t < T0:
            continue
        pg.mouse.move(st['x'] + 1, st['y'] + 1)
        pg.evaluate('t => REC(t)', t)        # once more after the hover settles into the frame
        pg.screenshot(path=os.path.join(OUT, 'f%05d.jpg' % k), type='jpeg', quality=94)
        if k % 150 == 0:
            print('%5d/%d  t=%.1f  cyc=%.0f  %.1fs' % (k, n, t, st['cyc'], time.time() - t_start), flush=True)
    b.close()
print('done', n)
