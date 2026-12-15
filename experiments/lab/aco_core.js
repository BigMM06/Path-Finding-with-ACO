// JavaScript port of the project's ACO.py / Ant.py (original version, no changes to the rules):
//  - pheromone starts at 1, directions into a wall are 0
//  - an ant never revisits a cell; if no move has positive weight it is dropped ("looped")
//  - weight = tau^alpha * (1 / (manhattan(next, dest) + 1))^beta, roulette choice
//  - after all ants: tau *= (1 - rho); every ant that arrived adds Q / L on its path
// Moves are in Problem.VALID_MOVES order: up, down, left, right.
var DR = [-1, 1, 0, 0], DC = [0, 0, -1, 1];

function acoRng(seed) {
  var a = seed >>> 0;
  return function () {
    a = (a + 0x6D2B79F5) | 0;
    var t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function acoProblem(P) {
  var R = P.rows, C = P.cols, g = new Uint8Array(R * C);
  for (var i = 0; i < P.walls.length; i++) g[P.walls[i][0] * C + P.walls[i][1]] = 1;
  var s = P.start[0] * C + P.start[1], d = P.dest[0] * C + P.dest[1];
  g[s] = 0; g[d] = 0;
  return { R: R, C: C, g: g, s: s, d: d, dr: P.dest[0], dc: P.dest[1] };
}

function acoBfs(p) {
  var dist = new Int32Array(p.R * p.C).fill(-1), q = [p.s], h = 0;
  dist[p.s] = 0;
  while (h < q.length) {
    var u = q[h++], r = (u / p.C) | 0, c = u % p.C;
    if (u === p.d) return dist[u];
    for (var k = 0; k < 4; k++) {
      var rr = r + DR[k], cc = c + DC[k];
      if (rr < 0 || rr >= p.R || cc < 0 || cc >= p.C) continue;
      var v = rr * p.C + cc;
      if (p.g[v] || dist[v] >= 0) continue;
      dist[v] = dist[u] + 1; q.push(v);
    }
  }
  return null;
}

function Colony(p, o, seed) {
  this.p = p; this.o = o; this.rand = acoRng(seed);
  var R = p.R, C = p.C, ph = new Float64Array(R * C * 4).fill(1);
  for (var i = 0; i < R * C; i++) {
    if (p.g[i]) continue;
    var r = (i / C) | 0, c = i % C;
    for (var k = 0; k < 4; k++) {
      var rr = r + DR[k], cc = c + DC[k];
      if (rr >= 0 && rr < R && cc >= 0 && cc < C && p.g[rr * C + cc]) ph[i * 4 + k] = 0;
    }
  }
  this.ph = ph; this.best = null; this.bestLen = Infinity; this.it = 0;
  this.curve = []; this.succ = []; this.paths = []; this.fails = [];
}

Colony.prototype.walk = function () {
  var p = this.p, o = this.o, C = p.C, R = p.R, pos = p.s;
  var path = [pos], dirs = [], seen = new Uint8Array(R * C), w = [0, 0, 0, 0], nb = [0, 0, 0, 0];
  seen[pos] = 1;
  while (pos !== p.d) {
    var r = (pos / C) | 0, c = pos % C, n = 0, sum = 0;
    for (var k = 0; k < 4; k++) {
      var rr = r + DR[k], cc = c + DC[k];
      if (rr < 0 || rr >= R || cc < 0 || cc >= C || p.g[rr * C + cc]) continue;
      var q = rr * C + cc;
      nb[n] = k;
      w[n] = seen[q] ? 0 : Math.pow(this.ph[pos * 4 + k], o.alpha) *
        Math.pow(1 / (Math.abs(rr - p.dr) + Math.abs(cc - p.dc) + 1), o.beta);
      sum += w[n]; n++;
    }
    if (n === 0 || !(sum > 0)) return { ok: false, path: path, dirs: dirs };
    var x = this.rand() * sum, j = -1, last = -1;
    for (var m = 0; m < n; m++) {
      if (w[m] > 0) last = m;
      x -= w[m];
      if (x < 0 && w[m] > 0) { j = m; break; }
    }
    if (j < 0) j = last;
    var kk = nb[j];
    dirs.push(kk);
    pos = (r + DR[kk]) * C + (c + DC[kk]);
    seen[pos] = 1; path.push(pos);
  }
  return { ok: true, path: path, dirs: dirs };
};

Colony.prototype.iterate = function () {
  var o = this.o, ok = [], fails = [];
  for (var a = 0; a < o.ants; a++) {
    var res = this.walk();
    if (res.ok) {
      ok.push(res);
      var L = res.dirs.length;
      if (L < this.bestLen) { this.bestLen = L; this.best = res.path.slice(); }
    } else fails.push(res.path[res.path.length - 1]);
  }
  var ph = this.ph, f = 1 - o.rho;
  for (var i = 0; i < ph.length; i++) ph[i] *= f;
  for (var t = 0; t < ok.length; t++) {
    var P = ok[t].path, D = ok[t].dirs, add = o.Q / D.length;
    for (var s = 0; s < D.length; s++) ph[P[s] * 4 + D[s]] += add;
  }
  this.it++;
  this.paths = ok; this.fails = fails;
  this.curve.push(this.bestLen);
  this.succ.push(100 * ok.length / o.ants);
};

// strongest direction leaving each cell (what the heat maps show)
Colony.prototype.cellPher = function () {
  var n = this.p.R * this.p.C, out = new Float64Array(n), ph = this.ph;
  for (var i = 0; i < n; i++) {
    var m = ph[i * 4];
    for (var k = 1; k < 4; k++) if (ph[i * 4 + k] > m) m = ph[i * 4 + k];
    out[i] = m;
  }
  return out;
};

if (typeof module !== "undefined") module.exports = { Colony: Colony, acoProblem: acoProblem, acoBfs: acoBfs, acoRng: acoRng };
