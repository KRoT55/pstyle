/* dotcloud.js — one cloud of 3D points that morphs between shapes.
   No dependencies. Usage:
     const c = new DotCloud(canvas, {n: 600, color: '#39ff88', accent: '#d7ffe4', accentShare: .12});
     c.addText('logo', '>K55', '700 120px "JetBrains Mono"');
     c.set('logo');
   A shape is a function (i, t, n) -> [x, y, z, alpha?, snap?] in roughly -1..1. */
(function (root) {
  const TAU = Math.PI * 2;
  const rnd = (i, s) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
  const ease = x => x < .5 ? 4 * x * x * x : 1 - ((-2 * x + 2) ** 3) / 2;
  const rotY = (x, z, r) => [x * Math.cos(r) - z * Math.sin(r), x * Math.sin(r) + z * Math.cos(r)];
  const E = [[0,1],[1,3],[3,2],[2,0],[4,5],[5,7],[7,6],[6,4],[0,4],[1,5],[2,6],[3,7]];
  const V = n => [n & 1 ? 1 : -1, n & 2 ? 1 : -1, n & 4 ? 1 : -1];

  const SHAPES = {
    reading(i, t) {
      const side = i % 2 ? 1 : -1, a = rnd(i, 1), y = (rnd(i, 2) - .5) * 1.2, w = .12 + a * .72, ang = .42;
      let phi = side > 0 ? ang : Math.PI - ang;
      if (i % 7 === 0) { const f = (t * .45) % 1; phi = ang + (Math.PI - 2 * ang) * ease(Math.min(1, f * 1.5)); }
      return [Math.cos(phi) * w, y - Math.sin(a * Math.PI) * .05, -Math.sin(phi) * w];
    },
    recalling(i, t) {
      const k = i % 6, y = (k - 2.5) * .22, sl = Math.max(0, Math.sin(t * 1.5 - k * .9)) * .32;
      const W = 1.25, D = .8, P = 2 * (W + D); let d = rnd(i, 3) * P, x, z;
      if (d < W) { x = d - W / 2; z = -D / 2; } else if ((d -= W) < D) { x = W / 2; z = d - D / 2; }
      else if ((d -= D) < W) { x = W / 2 - d; z = D / 2; } else { d -= W; x = -W / 2; z = D / 2 - d; }
      return [x + sl - .1, y, z, k === 5 ? 1 : .7];
    },
    weighing(i, t) {
      const th = Math.sin(t * 1.3) * .26, g = i % 6, a = rnd(i, 4), top = .5;
      if (g === 0) { const x = (a - .5) * 1.7; return [x * Math.cos(th), top + x * Math.sin(th), 0]; }
      if (g === 1) { if (a > .8) { const q = rnd(i, 5) * TAU; return [Math.cos(q) * .3, -.62, Math.sin(q) * .18]; } return [0, top - a * 1.12, 0]; }
      const side = g < 4 ? -1 : 1, ex = side * .85 * Math.cos(th), ey = top + side * .85 * Math.sin(th);
      if (g === 2 || g === 4) { const q = a * TAU; return [ex + Math.cos(q) * .3, ey - .6, Math.sin(q) * .3]; }
      const q = Math.floor(rnd(i, 5) * 3) * TAU / 3; return [ex + Math.cos(q) * .3 * a, ey - .6 * a, Math.sin(q) * .3 * a, .55];
    },
    searching(i, t) {
      const cx = Math.cos(t * .9) * .32, cy = Math.sin(t * 1.4) * .22, g = i % 3, a = rnd(i, 6);
      if (g === 0) {
        let x = (Math.round(rnd(i, 7) * 12) / 12 - .5) * 1.7, y = (Math.round(a * 12) / 12 - .5) * 1.7, z = .3, al = .45;
        const dx = x - cx, dy = y - cy;
        if (Math.hypot(dx, dy) < .38) { x = cx + dx * 1.4; y = cy + dy * 1.4; z = 0; al = 1; }
        return [x, y, z, al];
      }
      if (g === 1 || a > .55) { const q = rnd(i, 8) * TAU; return [cx + Math.cos(q) * .4, cy + Math.sin(q) * .4, -.05]; }
      const s = .4 + a / .55 * .45; return [cx + s * .707, cy - s * .707, -.05];
    },
    drafting(i, t) {
      const L = 7, k = i % L, a = rnd(i, 7), lens = [.95, .8, 1, .55, .9, .75, .45];
      const full = lens[k] * 1.6, prog = ((t * .3) % 1.15) * L, len = full * Math.min(1, Math.max(0, prog - k));
      let x = -.8 + a * full; const cur = -.8 + len, y = .6 - k * .2, typed = x <= cur;
      if (!typed) x = cur;
      return [Math.round(x * 22) / 22, y, y * .25, typed ? .9 : (len > 0 && len < full ? 1 : .25)];
    },
    listening(i, t) {
      const k = i % 5, r = (k / 5 + t * .26) % 1, q = rnd(i, 8) * TAU, R = .12 + r * .88;
      return [Math.cos(q) * R, Math.sin(q) * R, 0, Math.sin(Math.PI * r) * .95, r < .04];
    },
    planning(i, t) {
      const inner = i % 3 === 0, e = E[Math.floor(i / 3) % 12], a = rnd(i, 9), A = V(e[0]), B = V(e[1]), s = inner ? .24 : .52;
      let [x, y, z] = A.map((v, j) => (v + (B[j] - v) * a) * s);
      [x, z] = rotY(x, z, inner ? -t * .9 : t * .35);
      if (!inner) { const r = .45; [y, z] = [y * Math.cos(r) - z * Math.sin(r), y * Math.sin(r) + z * Math.cos(r)]; }
      return [x, y, z, inner ? 1 : .8];
    },
    dreaming(i, t) {
      const u = rnd(i, 10) * TAU + t * .25, v = rnd(i, 11) * TAU + t * .6, r = .2 + .07 * Math.sin(3 * u + t * 1.5), R = .6 + .05 * Math.sin(2 * v - t);
      return [(R + r * Math.cos(v)) * Math.cos(u), r * Math.sin(v) * 1.3 + .1 * Math.sin(u * 2 + t), (R + r * Math.cos(v)) * Math.sin(u), .5 + .5 * Math.sin(u * 3 + t) ** 2];
    },
    converging(i, t, n) {
      const y = 1 - 2 * (i + .5) / n, r = Math.sqrt(1 - y * y), th = i * 2.39996 + t * .5, R = .28 * (1 + .1 * Math.sin(t * 2.2));
      return [Math.cos(th) * r * R, y * R, Math.sin(th) * r * R];
    }
  };

  /* Sample the filled pixels of a text into a point list (x, y in -1..1). */
  function textPoints(str, font, width = 1.8) {
    const c = document.createElement('canvas'), W = 600, H = 220, g = c.getContext('2d');
    c.width = W; c.height = H; g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle';
    const m = g.measureText(str), sc = Math.min(1, (W - 20) / m.width);
    g.setTransform(sc, 0, 0, sc, W / 2, H / 2); g.fillStyle = '#fff'; g.fillText(str, 0, 0);
    const d = g.getImageData(0, 0, W, H).data, pts = [];
    for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) if (d[(y * W + x) * 4 + 3] > 140) pts.push([x, y]);
    if (!pts.length) return [[0, 0]];
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const [x, y] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const s = width / Math.max(1, x1 - x0), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    return pts.map(([x, y]) => [(x - cx) * s, -(y - cy) * s]);
  }

  class DotCloud {
    constructor(canvas, o = {}) {
      this.c = canvas; this.g = canvas.getContext('2d');
      this.n = o.n || 600; this.color = o.color || '#fff'; this.accent = o.accent || this.color;
      this.accentShare = o.accentShare ?? 0; this.size = o.size ?? .75; this.sway = o.sway ?? .5; this.spread = o.spread ?? 1;
      this.pitch = o.pitch ?? .3; this.yaw = 0; this.flat = {}; this.sw = this.sway; this.pt = this.pitch; this.alive = true; this.shapes = Object.assign({}, SHAPES); this.state = o.state || 'converging';
      this.reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
      const n = this.n; this.P = new Float32Array(n * 3); this.A = new Float32Array(n).fill(.6);
      this.k = Float32Array.from({ length: n }, (_, i) => .04 + .09 * rnd(i, 12));
      this.setAccentShare(this.accentShare);
      for (let i = 0; i < n; i++) { const y = 1 - 2 * (i + .5) / n, r = Math.sqrt(1 - y * y), th = i * 2.39996; this.P.set([Math.cos(th) * r * .7, y * .7, Math.sin(th) * r * .7], i * 3); }
      this.fit(); this.ro = new ResizeObserver(() => this.fit()); this.ro.observe(canvas);
      if (o.draggable !== false) this.drag();
      if (o.autostart !== false) this.start();
    }
    fit() { const d = Math.min(devicePixelRatio || 1, 2); this.w = this.c.clientWidth; this.h = this.c.clientHeight; this.c.width = this.w * d; this.c.height = this.h * d; this.d = d; }
    setAccentShare(v) { this.accentShare = v; this.isAcc = Uint8Array.from({ length: this.n }, (_, i) => rnd(i, 13) < v ? 1 : 0); }
    destroy() { this.alive = false; this.ro.disconnect(); }
    set(name) { if (this.shapes[name]) this.state = name; }
    add(name, fn) { this.shapes[name] = fn; }
    /* A text shape: the letters breathe and shimmer a little. */
    addText(name, str, font, width = 2) {
      const pts = textPoints(str, font, width), m = pts.length; this.flat[name] = 1;
      this.shapes[name] = (i, t) => {
        const p = pts[Math.floor(rnd(i, 14) * m)], j = rnd(i, 15);
        return [p[0] + (rnd(i, 16) - .5) * .02, p[1] + (rnd(i, 17) - .5) * .02, (j - .5) * .08 + Math.sin(t * 1.6 + p[0] * 3) * .02, .65 + .35 * Math.sin(t * 2 + j * TAU) ** 2];
      };
    }
    drag() {
      let p = null; const c = this.c; c.style.touchAction = 'none';
      c.addEventListener('pointerdown', e => { p = [e.clientX, e.clientY]; c.setPointerCapture(e.pointerId); });
      c.addEventListener('pointermove', e => { if (!p) return; this.yaw += (e.clientX - p[0]) * .01; this.pitch = Math.max(-1, Math.min(1.2, this.pitch + (e.clientY - p[1]) * .01)); this.pt = this.pitch; p = [e.clientX, e.clientY]; });
      const up = () => p = null; c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
    }
    start() { const t0 = performance.now(); let last = t0; const loop = now => { const dt = Math.min(.5, (now - last) / 1000); last = now; if (!this.alive) return; this.frame((now - t0) / 1000 * (this.reduce ? .3 : 1), dt); requestAnimationFrame(loop); }; requestAnimationFrame(loop); }
    frame(t, dt = 1 / 60) {
      const steps = dt * 60;
      const { g, n, P, A, k } = this, f = this.shapes[this.state];
      g.setTransform(this.d, 0, 0, this.d, 0, 0); g.clearRect(0, 0, this.w, this.h);
      this.sw += ((this.flat[this.state] ? .1 : this.sway) - this.sw) * (1 - .97 ** steps);
      this.pt += ((this.flat[this.state] ? this.pitch * .15 : this.pitch) - this.pt) * (1 - .95 ** steps);
      const yaw = Math.sin(t * .25) * this.sw + this.yaw, cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(this.pt), sp = Math.sin(this.pt);
      const R = Math.min(this.w * .44, this.h * .48) * this.spread, ox = this.w / 2, oy = this.h / 2, base = Math.max(.5, R / 110) * this.size;
      for (let pass = 0; pass < 2; pass++) {
        g.fillStyle = pass ? this.accent : this.color;
        for (let i = 0; i < n; i++) {
          const j = i * 3;
          if (pass === 0) {
            const T = f(i, t, n);
            if (T[4] || this.reduce) { P[j] = T[0]; P[j + 1] = T[1]; P[j + 2] = T[2]; }
            else { const q = 1 - (1 - k[i]) ** steps; P[j] += (T[0] - P[j]) * q; P[j + 1] += (T[1] - P[j + 1]) * q; P[j + 2] += (T[2] - P[j + 2]) * q; }
            A[i] += ((T[3] ?? .85) - A[i]) * (1 - .88 ** steps);
          }
          if (this.isAcc[i] !== pass) continue;
          const x = P[j], y = P[j + 1], z = P[j + 2], x1 = x * cy - z * sy, z1 = x * sy + z * cy, y1 = y * cp - z1 * sp, z2 = y * sp + z1 * cp;
          const s = 2.8 / (2.8 + z2), a = A[i] * (.3 + .7 * Math.min(1, Math.max(0, (1 - z2) / 2)));
          if (a < .03) continue;
          g.globalAlpha = a; g.beginPath(); g.arc(ox + x1 * s * R, oy - y1 * s * R, base * s * (pass ? 1.25 : 1), 0, TAU); g.fill();
        }
      }
      g.globalAlpha = 1;
    }
  }
  DotCloud.SHAPES = SHAPES;
  root.DotCloud = DotCloud;
})(window);
