// Dibujo generado para las cartas sin retrato. Cada campo tiene su motivo y el
// id de la carta es la semilla, así que una carta siempre sale igual.

const SCHEMES = [
  ["#16264a", ["#ffc845", "#ff6f52", "#f7efdb", "#5fb4f2"]],
  ["#0f3d44", ["#7fe3c9", "#ffd06a", "#f4f1e0", "#ff8566"]],
  ["#3b1c4d", ["#f58fb8", "#ffcf6b", "#b79bff", "#f7eadb"]],
  ["#4d1a1f", ["#ffb35c", "#ff6b57", "#ffe9c7", "#e08bb0"]],
  ["#1d3f72", ["#f9f1dc", "#ffc23d", "#79d2f5", "#ff7a5c"]],
  ["#22443a", ["#ffd98a", "#8fe0a4", "#f2f4e4", "#6cc3d8"]],
  ["#2a2560", ["#8fb2ff", "#ffb9a0", "#ffe38c", "#c9a3ff"]],
];
const TAU = Math.PI * 2;

function seeded(text) {
  let h = 2166136261;
  for (const ch of text) h = Math.imul(h ^ ch.codePointAt(0), 16777619);
  return () => {
    h = (h + 0x6d2b79f5) | 0;
    let t = Math.imul(h ^ (h >>> 15), 1 | h);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function path(g, points, close = true) {
  g.beginPath();
  points.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
  if (close) g.closePath();
}
const ring = (n, r, turn = 0) => Array.from({ length: n }, (_, i) => {
  const a = turn + (i / n) * TAU;
  return [r * Math.cos(a), r * Math.sin(a)];
});

const motifs = {
  // Polígonos de persecución: cada uno se apoya en los lados del anterior.
  geo(g, w, h, c, rnd, pick, int) {
    g.translate(w / 2, h / 2);
    let points = ring(int(3, 7), h * 0.62, rnd() * TAU);
    const t = 0.1 + rnd() * 0.22;
    for (let i = 0; i < 16; i++) {
      path(g, points);
      g.fillStyle = c[i % c.length];
      g.fill();
      points = points.map(([x, y], k) => {
        const [u, v] = points[(k + 1) % points.length];
        return [x + (u - x) * t, y + (v - y) * t];
      });
    }
  },
  // Sumas parciales de ondas apiladas.
  ana(g, w, h, c, rnd, pick, int) {
    const waves = Array.from({ length: 3 }, () => [int(1, 4), rnd() * TAU, 0.3 + rnd() * 0.7]);
    const bands = int(5, 8);
    for (let b = 0; b < bands; b++) {
      const points = [[0, h]];
      for (let x = 0; x <= w; x += 4) {
        let y = 0;
        for (const [f, p, a] of waves) y += a * Math.sin((x / w) * TAU * f * 0.7 + p + b * 0.45);
        points.push([x, h * (0.16 + (b / bands) * 0.86) + y * h * 0.09]);
      }
      points.push([w, h]);
      path(g, points);
      g.fillStyle = c[b % c.length];
      g.fill();
    }
  },
  // Roseta con simetría diédrica.
  alg(g, w, h, c, rnd, pick, int) {
    g.translate(w / 2, h / 2);
    const n = int(3, 9), layers = int(3, 4), turn = rnd() * TAU;
    for (let l = 0; l < layers; l++) {
      const r = h * (0.6 - l * 0.14), fat = 0.5 + rnd() * 0.75;
      g.fillStyle = c[l % c.length];
      for (let i = 0; i < n; i++) {
        g.save();
        g.rotate(turn + ((i + (l % 2) / 2) / n) * TAU);
        g.beginPath();
        g.moveTo(0, 0);
        g.quadraticCurveTo(r * 0.55, -r * fat, r, 0);
        g.quadraticCurveTo(r * 0.55, r * fat, 0, 0);
        g.fill();
        g.restore();
      }
    }
    g.beginPath();
    g.arc(0, 0, h * 0.07, 0, TAU);
    g.fillStyle = c[3];
    g.fill();
  },
  // Tabla de multiplicar módulo m sobre una circunferencia.
  num(g, w, h, c, rnd, pick, int) {
    g.translate(w / 2, h / 2);
    const m = int(90, 220), k = int(2, 60), r = h * 0.46;
    g.lineWidth = 1;
    const at = (i) => [r * Math.cos((i / m) * TAU + Math.PI), r * Math.sin((i / m) * TAU + Math.PI)];
    for (let i = 0; i < m; i++) {
      path(g, [at(i), at((i * k) % m)], false);
      g.strokeStyle = c[Math.floor((i / m) * 3)];
      g.stroke();
    }
    g.beginPath();
    g.arc(0, 0, r, 0, TAU);
    g.lineWidth = 3;
    g.strokeStyle = c[0];
    g.stroke();
  },
  // Nudo tórico (p, q), con los cruces resueltos por profundidad.
  top(g, w, h, c, rnd, pick, int) {
    g.translate(w / 2, h / 2);
    const [p, q] = pick([[2, 3], [2, 5], [3, 4], [2, 7], [3, 5], [3, 7], [4, 5], [5, 6]]);
    const steps = 420, size = h * 0.3, turn = rnd() * TAU;
    const at = (i) => {
      const t = (i / steps) * TAU, r = 1 + 0.45 * Math.cos(q * t);
      return [size * r * Math.cos(p * t + turn), size * r * Math.sin(p * t + turn), Math.sin(q * t), t];
    };
    const parts = Array.from({ length: steps }, (_, i) => [at(i - 0.6), at(i + 1.6)]).sort((a, b) => a[0][2] - b[0][2]);
    const thick = h * (p > 3 ? 0.045 : 0.07);
    g.lineCap = "butt";
    for (const [a, b] of parts) {
      path(g, [a, b], false);
      g.lineWidth = thick * 1.7;
      g.strokeStyle = g.canvas.dataset.bg;
      g.stroke();
      path(g, [a, b], false);
      g.lineWidth = thick;
      g.strokeStyle = c[Math.floor((a[3] / TAU) * 3 + 3) % 3];
      g.stroke();
    }
  },
  // Grafo circulante.
  com(g, w, h, c, rnd, pick, int) {
    g.translate(w / 2, h / 2);
    const n = int(6, 13), points = ring(n, h * 0.4, -Math.PI / 2);
    const jumps = new Set([1, int(2, Math.floor(n / 2)), int(2, Math.floor(n / 2))]);
    let k = 0;
    for (const j of jumps) {
      g.strokeStyle = c[k++ % c.length];
      g.lineWidth = 3;
      points.forEach((a, i) => { path(g, [a, points[(i + j) % n]], false); g.stroke(); });
    }
    points.forEach(([x, y], i) => {
      g.beginPath();
      g.arc(x, y, h * 0.045, 0, TAU);
      g.fillStyle = c[i % 2 ? 0 : 3];
      g.fill();
    });
  },
  // Tablero de Galton: histograma de una binomial simulada.
  pro(g, w, h, c, rnd, pick, int) {
    const bins = int(9, 17), p = 0.35 + rnd() * 0.3, count = Array(bins).fill(0);
    for (let i = 0; i < 1200; i++) {
      let k = 0;
      for (let j = 1; j < bins; j++) k += rnd() < p;
      count[k]++;
    }
    const top = Math.max(...count), bw = w / bins;
    const rows = 14, unit = (h * 0.86) / rows;
    count.forEach((n, i) => {
      const full = Math.round((n / top) * rows);
      for (let r = 0; r < full; r++) {
        g.beginPath();
        g.arc((i + 0.5) * bw, h - (r + 0.5) * unit, Math.min(bw, unit) * 0.43, 0, TAU);
        g.fillStyle = c[(r + i) % 5 === 0 ? 1 : r % 4 === 3 ? 2 : 0];
        g.fill();
      }
    });
  },
  // Autómata celular elemental.
  log(g, w, h, c, rnd, pick, int) {
    const rule = pick([30, 45, 60, 73, 90, 105, 110, 150, 18, 22, 126, 182]), size = pick([8, 10, 12]);
    const cols = Math.ceil(w / size), single = rnd() < 0.6;
    let row = Array.from({ length: cols }, (_, i) => (single ? +(i === cols >> 1) : +(rnd() < 0.4)));
    for (let y = 0; y * size < h; y++) {
      row.forEach((on, x) => {
        if (!on) return;
        g.fillStyle = c[Math.floor(y / 7) % 3];
        g.fillRect(x * size, y * size, size - 1, size - 1);
      });
      row = row.map((v, i) => (rule >> (4 * row[(i + cols - 1) % cols] + 2 * v + row[(i + 1) % cols])) & 1);
    }
  },
  // Atractor de De Jong.
  din(g, w, h, c, rnd) {
    let best = null;
    for (let tries = 0; tries < 12 && !best; tries++) {
      const k = Array.from({ length: 4 }, () => (rnd() * 2 - 1) * 2.6), seen = new Set();
      let x = 0.1, y = 0.1;
      for (let i = 0; i < 1500; i++) {
        [x, y] = [Math.sin(k[0] * y) - Math.cos(k[1] * x), Math.sin(k[2] * x) - Math.cos(k[3] * y)];
        seen.add(`${Math.round(x * 12)},${Math.round(y * 12)}`);
      }
      if (seen.size > 420) best = k;
    }
    const k = best || [1.4, -2.3, 2.4, -2.1];
    let x = 0.1, y = 0.1;
    g.globalAlpha = 0.5;
    for (let i = 0; i < 42000; i++) {
      [x, y] = [Math.sin(k[0] * y) - Math.cos(k[1] * x), Math.sin(k[2] * x) - Math.cos(k[3] * y)];
      g.fillStyle = c[i % 9 === 0 ? 1 : 0];
      g.fillRect(w / 2 + x * w * 0.23, h / 2 + y * h * 0.23, 1, 1);
    }
  },
  // Líneas de corriente de un campo con dos vórtices.
  apl(g, w, h, c, rnd, pick, int) {
    const v = [0, 1].map(() => [w * (0.2 + rnd() * 0.6), h * (0.2 + rnd() * 0.6), pick([-1, 1]) * (0.7 + rnd())]);
    g.lineWidth = 2.5;
    g.lineCap = "round";
    for (let i = 0; i < 190; i++) {
      let x = rnd() * w, y = rnd() * h;
      g.beginPath();
      g.moveTo(x, y);
      for (let s = 0; s < 26; s++) {
        let dx = 0.5, dy = 0;
        for (const [a, b, k] of v) {
          const d = (x - a) ** 2 + (y - b) ** 2 + 60;
          dx += (-k * (y - b) * 90) / d;
          dy += (k * (x - a) * 90) / d;
        }
        const len = Math.hypot(dx, dy) || 1;
        x += (dx / len) * 2.4;
        y += (dy / len) * 2.4;
        g.lineTo(x, y);
      }
      g.strokeStyle = c[i % 7 === 0 ? 1 : i % 3 === 0 ? 2 : 0];
      g.stroke();
    }
  },
};

// Segundo dibujo de cada campo, para que dos cartas vecinas no se parezcan.
const others = {
  // Esfera con meridianos y paralelos girada en el espacio.
  geo(g, w, h, c, rnd, pick, int) {
    g.translate(w / 2, h / 2);
    const r = h * 0.43, a = rnd() * TAU, b = 0.35 + rnd() * 0.8, n = int(6, 10);
    const glow = g.createRadialGradient(-r * 0.35, -r * 0.4, r * 0.1, 0, 0, r);
    glow.addColorStop(0, "rgb(255 255 255 / .5)");
    glow.addColorStop(0.45, "rgb(255 255 255 / .12)");
    glow.addColorStop(1, "rgb(0 0 0 / .35)");
    g.beginPath();
    g.arc(0, 0, r, 0, TAU);
    g.fillStyle = glow;
    g.fill();
    const turn = (x, y, z) => {
      [x, z] = [x * Math.cos(a) - z * Math.sin(a), x * Math.sin(a) + z * Math.cos(a)];
      return [x * r, (y * Math.cos(b) - z * Math.sin(b)) * r, y * Math.sin(b) + z * Math.cos(b)];
    };
    const line = (at, color, k) => {
      for (let i = 0; i < 72; i++) {
        const p = at((i / 72) * TAU), q = at(((i + 1) / 72) * TAU);
        g.globalAlpha = p[2] > 0 ? 1 : 0.22;
        g.lineWidth = p[2] > 0 ? k : 1;
        g.strokeStyle = color;
        path(g, [p, q], false);
        g.stroke();
      }
    };
    for (let i = 0; i < n; i++) {
      const u = (i / n) * Math.PI, v = ((i + 0.5) / n - 0.5) * Math.PI;
      line((t) => turn(Math.cos(t) * Math.cos(u), Math.sin(t), Math.cos(t) * Math.sin(u)), c[0], 2);
      line((t) => turn(Math.cos(v) * Math.cos(t), Math.sin(v), Math.cos(v) * Math.sin(t)), c[i % 3 === 0 ? 1 : 2], 2);
    }
    g.globalAlpha = 1;
  },
  // Gráficas de una familia de funciones, con el área bajo la principal.
  ana(g, w, h, c, rnd, pick, int) {
    g.strokeStyle = "rgb(255 255 255 / .1)";
    g.lineWidth = 1;
    for (let x = 0; x <= w; x += 20) { path(g, [[x, 0], [x, h]], false); g.stroke(); }
    for (let y = h / 2 % 20; y <= h; y += 20) { path(g, [[0, y], [w, y]], false); g.stroke(); }
    const m = 0.3 + rnd() * 0.4, k = 4 + rnd() * 10, s = 0.12 + rnd() * 0.2, kind = int(0, 2);
    const f = (x, i) => {
      const u = x / w - m, z = k * (1 + i * 0.22) * u * 3;
      return h / 2 - h * 0.4 * [Math.exp(-((u / s) ** 2)) * Math.cos(z), z ? Math.sin(z) / z : 1, Math.tanh(z) * Math.cos(z * 0.3)][kind];
    };
    for (let i = 5; i >= 0; i--) {
      const points = Array.from({ length: w / 2 + 1 }, (_, j) => [j * 2, f(j * 2, i)]);
      if (!i) {
        path(g, [[0, h / 2], ...points, [w, h / 2]]);
        g.globalAlpha = 0.32;
        g.fillStyle = c[0];
        g.fill();
      }
      path(g, points, false);
      g.globalAlpha = i ? 0.75 - i * 0.1 : 1;
      g.strokeStyle = c[i ? 1 + (i % 3) : 0];
      g.lineWidth = i ? 2 : 4.5;
      g.lineJoin = "round";
      g.stroke();
    }
    g.globalAlpha = 1;
  },
  // Proyección de un sistema de raíces: anillos de puntos unidos por cuerdas.
  alg(g, w, h, c, rnd, pick, int) {
    g.translate(w / 2, h / 2);
    const n = pick([8, 10, 12, 14, 18]), rings = [0.45, 0.33, 0.22, 0.12].map((r, i) => ring(n, h * r, (i % 2 ? Math.PI / n : 0) - Math.PI / 2));
    g.globalCompositeOperation = "lighter";
    g.lineWidth = 1;
    rings.forEach((points, k) => rings.slice(k).forEach((inner, j) => {
      const step = int(1, Math.floor(n / 2));
      g.strokeStyle = c[(k + j) % 3];
      g.globalAlpha = 0.5;
      points.forEach((p, i) => [step, n - step].forEach((s) => { path(g, [p, inner[(i + s) % n]], false); g.stroke(); }));
    }));
    g.globalCompositeOperation = "source-over";
    g.globalAlpha = 1;
    rings.forEach((points, k) => points.forEach(([x, y]) => {
      g.beginPath();
      g.arc(x, y, h * 0.018, 0, TAU);
      g.fillStyle = c[k % 4];
      g.fill();
    }));
  },
  // Espiral de Ulam: los enteros en espiral y los primos encendidos.
  num(g, w, h, c, rnd, pick, int) {
    const size = pick([5, 6, 7]), start = int(1, 400), span = Math.ceil(w / size) + 2, max = span * span + start;
    const composite = new Uint8Array(max + 1);
    for (let i = 2; i * i <= max; i++) if (!composite[i]) for (let j = i * i; j <= max; j += i) composite[j] = 1;
    let x = 0, y = 0, dx = 1, dy = 0, run = 1, left = 1, turns = 0;
    for (let k = start; k < max; k++) {
      const px = w / 2 + x * size, py = h / 2 + y * size;
      if (!composite[k] && k > 1 && px > -size && px < w && py > -size && py < h) {
        g.beginPath();
        g.arc(px, py, size * 0.46, 0, TAU);
        g.fillStyle = c[k % 4 === 1 ? 0 : k % 3 === 1 ? 1 : 2];
        g.fill();
      }
      x += dx;
      y += dy;
      if (!--left) {
        [dx, dy] = [dy, -dx];
        if (++turns % 2 === 0) run++;
        left = run;
      }
    }
  },
  // Toro sólido iluminado.
  top(g, w, h, c, rnd, pick, int) {
    g.translate(w / 2, h / 2);
    const a = 0.5 + rnd() * 0.7, b = rnd() * TAU, R = h * 0.3, r = h * (0.1 + rnd() * 0.06), U = 64, V = 24, stripe = int(2, 5);
    const at = (u, v) => {
      const k = R + r * Math.cos(v);
      let [x, y, z] = [k * Math.cos(u), k * Math.sin(u), r * Math.sin(v)];
      [y, z] = [y * Math.cos(a) - z * Math.sin(a), y * Math.sin(a) + z * Math.cos(a)];
      return [x * Math.cos(b) * 1.15 - y * Math.sin(b) * 0.9, x * Math.sin(b) * 0.9 + y * Math.cos(b) * 1.05, z];
    };
    const quads = [];
    for (let i = 0; i < U; i++) for (let j = 0; j < V; j++) {
      const [u, v] = [(i / U) * TAU, (j / V) * TAU], [du, dv] = [TAU / U, TAU / V];
      const q = [at(u, v), at(u + du, v), at(u + du, v + dv), at(u, v + dv)];
      quads.push({ q, z: q.reduce((s, p) => s + p[2], 0), lit: 0.5 + 0.5 * Math.cos(v - 1.2 - 0.5 * Math.sin(u + b)), c: c[Math.floor((i / U) * stripe + (j / V) * 2) % 3] });
    }
    quads.sort((p, q) => p.z - q.z);
    for (const { q, lit, c: color } of quads) {
      path(g, q);
      g.fillStyle = g.strokeStyle = color;
      g.lineWidth = 0.8;
      g.fill();
      g.stroke();
      g.fillStyle = g.strokeStyle = lit > 0.5 ? `rgb(255 255 255 / ${(lit - 0.5) * 0.7})` : `rgb(0 0 20 / ${(0.5 - lit) * 1.2})`;
      g.fill();
    }
  },
  // Árbol que se ramifica en círculo.
  com(g, w, h, c, rnd, pick, int) {
    g.translate(w / 2, h / 2);
    const depth = int(4, 5), first = int(3, 5), dots = [];
    const grow = (x, y, from, to, level) => {
      dots.push([x, y, level]);
      if (level === depth) return;
      const kids = level ? 2 + (rnd() < 0.25) : first;
      for (let i = 0; i < kids; i++) {
        const a0 = from + ((to - from) * i) / kids, a1 = from + ((to - from) * (i + 1)) / kids, a = (a0 + a1) / 2, r = (h * 0.45 * (level + 1)) / depth;
        const [u, v] = [r * Math.cos(a) * 1.25, r * Math.sin(a)];
        g.beginPath();
        g.moveTo(x, y);
        g.quadraticCurveTo(x * 1.25, y * 1.25, u, v);
        g.strokeStyle = c[level % 3];
        g.lineWidth = 5.5 - level;
        g.stroke();
        grow(u, v, a0, a1, level + 1);
      }
    };
    grow(0, 0, rnd(), rnd() + TAU, 0);
    for (const [x, y, level] of dots) {
      g.beginPath();
      g.arc(x, y, h * (0.042 - level * 0.006), 0, TAU);
      g.fillStyle = c[level % 2 ? 3 : 1];
      g.fill();
    }
  },
  // Abanico de paseos aleatorios.
  pro(g, w, h, c, rnd) {
    const drift = (rnd() - 0.5) * 0.5;
    g.lineJoin = "round";
    for (let k = 0; k < 46; k++) {
      let y = h / 2;
      const points = [[0, y]];
      for (let x = 4; x <= w; x += 4) points.push([x, (y += (rnd() + rnd() + rnd() - 1.5) * h * 0.06 + drift)]);
      path(g, points, false);
      g.globalAlpha = k > 42 ? 1 : 0.35;
      g.lineWidth = k > 42 ? 3 : 1.3;
      g.strokeStyle = c[k % 4];
      g.stroke();
    }
    g.globalAlpha = 1;
  },
  // Diagrama de Venn translúcido.
  log(g, w, h, c, rnd, pick, int) {
    g.translate(w / 2, h / 2);
    const n = int(2, 5), r = h * (n === 2 ? 0.36 : 0.3);
    ring(n, h * (n === 2 ? 0.22 : 0.17), n === 2 ? 0 : -Math.PI / 2).forEach(([x, y], i) => {
      const fill = g.createRadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r);
      fill.addColorStop(0, c[i % 4] + "f0");
      fill.addColorStop(1, c[i % 4] + "70");
      g.globalCompositeOperation = "screen";
      g.globalAlpha = 0.75;
      g.beginPath();
      g.arc(x, y, r, 0, TAU);
      g.fillStyle = fill;
      g.fill();
      g.globalCompositeOperation = "source-over";
      g.globalAlpha = 0.9;
      g.lineWidth = 2;
      g.strokeStyle = c[i % 4];
      g.stroke();
    });
    g.globalAlpha = 1;
  },
  // Diagrama de fases: péndulo, Van der Pol o Lotka-Volterra.
  din(g, w, h, c, rnd, pick, int) {
    const mu = 0.4 + rnd() * 1.6, f = pick([
      (x, y) => [y, -Math.sin(x) * 2],
      (x, y) => [y, mu * (1 - x * x) * y - x],
      (x, y) => [(x + 3.4) * (1 - (y + 2.4) / 2.4), (y + 2.4) * ((x + 3.4) / 3.4 - 1)],
    ]);
    const sx = w / 9, sy = h / 6;
    g.lineCap = "round";
    for (let k = 0; k < 90; k++) {
      let x = (rnd() - 0.5) * 9, y = (rnd() - 0.5) * 6;
      const points = [];
      for (let s = 0; s < 110; s++) {
        const [u, v] = f(x, y), l = Math.hypot(u, v) + 0.25;
        points.push([w / 2 + x * sx, h / 2 - y * sy]);
        x += (u / l) * 0.035;
        y += (v / l) * 0.035;
      }
      for (let s = 0; s < 100; s += 10) {
        path(g, points.slice(s, s + 11), false);
        g.globalAlpha = 0.15 + (s / 100) * 0.85;
        g.lineWidth = 0.6 + (s / 100) * 2.2;
        g.strokeStyle = c[k % 4];
        g.stroke();
      }
    }
    g.globalAlpha = 1;
  },
  // Mapa de calor con curvas de nivel.
  apl(g, w, h, c, rnd, pick, int) {
    const hills = Array.from({ length: int(3, 5) }, () => [rnd() * w, rnd() * h, pick([1, 1, -1]) * (0.6 + rnd()), 1500 + rnd() * 4000]);
    const rgb = [g.canvas.dataset.bg, c[3], c[1], c[0]].map((s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16)));
    const image = g.getImageData(0, 0, w, h), d = image.data;
    for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i += 4) {
      let z = 0.8;
      for (const [a, b, k, s] of hills) z += k * Math.exp(-((x - a) ** 2 + (y - b) ** 2) / s);
      const v = Math.max(0, Math.min(2.999, z * 1.35)), n = Math.floor(v), t = v - n, level = (z * 7) % 1, dark = level < 0.1 ? 0.62 : 0.9 + level * 0.14;
      for (let k = 0; k < 3; k++) d[i + k] = (rgb[n][k] * (1 - t) + rgb[n + 1][k] * t) * dark;
    }
    g.putImageData(image, 0, 0);
  },
};

// Grano fino común a todos los dibujos: quita el aspecto de color plano.
let grain;
function grainTile() {
  if (grain) return grain;
  grain = document.createElement("canvas");
  grain.width = grain.height = 96;
  const g = grain.getContext("2d"), image = g.createImageData(96, 96), rnd = seeded("grano");
  for (let i = 0; i < image.data.length; i += 4) {
    image.data.fill(rnd() * 255, i, i + 3);
    image.data[i + 3] = 26;
  }
  g.putImageData(image, 0, 0);
  return grain;
}

function light(g, w, h, inner, outer, mode, x = 0.5, y = 0.5, r = 0.75) {
  const fill = g.createRadialGradient(w * x, h * y, 0, w * x, h * y, w * r);
  fill.addColorStop(0, inner);
  fill.addColorStop(1, outer);
  g.globalCompositeOperation = mode;
  g.fillStyle = fill;
  g.fillRect(0, 0, w, h);
}

const FLAT = new Set([motifs.din, motifs.num, motifs.log, others.alg, others.num, others.top, others.din, others.apl]);
export function drawArt(canvas, id, field, height) {
  const rnd = seeded(id);
  const pick = (list) => list[Math.floor(rnd() * list.length)];
  const int = (a, b) => a + Math.floor(rnd() * (b - a + 1));
  const [bg, colors] = pick(SCHEMES), motif = pick([motifs, others])[field], w = 320, h = height;
  canvas.width = w;
  canvas.height = h;
  canvas.dataset.bg = bg;
  const g = canvas.getContext("2d");
  g.fillStyle = bg;
  g.fillRect(0, 0, w, h);
  light(g, w, h, "rgb(255 255 255 / .28)", "rgb(0 0 10 / .45)", "source-over", 0.35, 0.25, 0.9);
  g.globalCompositeOperation = "source-over";
  g.save();
  // Las figuras grandes proyectan sombra; con miles de puntos sería lento.
  if (!FLAT.has(motif)) {
    g.shadowColor = "rgb(0 0 12 / .45)";
    g.shadowBlur = 8;
    g.shadowOffsetY = 3;
  }
  motif(g, w, h, colors, rnd, pick, int);
  g.restore();
  light(g, w, h, "rgb(255 255 255 / .5)", "rgb(0 0 0 / .3)", "soft-light", 0.28, 0.12, 0.8);
  light(g, w, h, "rgb(0 0 12 / 0)", "rgb(0 0 12 / .5)", "source-over", 0.5, 0.45, 0.68);
  g.globalCompositeOperation = "overlay";
  g.fillStyle = g.createPattern(grainTile(), "repeat");
  g.fillRect(0, 0, w, h);
  g.globalCompositeOperation = "source-over";
}
