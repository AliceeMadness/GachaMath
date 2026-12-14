// Dibujo generado para las cartas sin retrato. Cada campo tiene su motivo y el
// id de la carta es la semilla, así que una carta siempre sale igual.

const INK = "#101b2d", PAPER = "#f4efe0", RED = "#de4a32", YELLOW = "#f5b92e", BLUE = "#2f7fc1", TEAL = "#2a9d8f";
const SCHEMES = [
  [INK, [YELLOW, RED, PAPER, BLUE]],
  [PAPER, [RED, BLUE, YELLOW, INK]],
  [BLUE, [PAPER, YELLOW, INK, RED]],
  [YELLOW, [INK, RED, PAPER, BLUE]],
  [RED, [PAPER, INK, YELLOW, BLUE]],
  ["#1c3f6e", [YELLOW, PAPER, RED, TEAL]],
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

export function drawArt(canvas, id, field, height) {
  const rnd = seeded(id);
  const pick = (list) => list[Math.floor(rnd() * list.length)];
  const int = (a, b) => a + Math.floor(rnd() * (b - a + 1));
  let [bg, colors] = pick(SCHEMES);
  if (field === "din" && bg === YELLOW) [bg, colors] = SCHEMES[0]; // los puntos finos necesitan contraste
  canvas.width = 320;
  canvas.height = height;
  canvas.dataset.bg = bg;
  const g = canvas.getContext("2d");
  g.fillStyle = bg;
  g.fillRect(0, 0, 320, height);
  motifs[field](g, 320, height, colors, rnd, pick, int);
}
