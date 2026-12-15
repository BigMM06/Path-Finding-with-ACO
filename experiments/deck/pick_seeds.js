// For each live slide animation: run 20 seeds, keep the seed whose final best length is closest
// to the mean (or, if most runs find nothing, a seed that finds nothing). Writes seeds.json.
const {Colony, acoProblem, acoBfs} = require("../lab/aco_core.js");
const probs = require("../results/snapshots/problems.json");
const MAIN = {alpha:1,beta:2,rho:0.5,Q:100,ants:10,iters:50};
const jobs = {};
const add = (key, prob, over) => jobs[key] = {prob, o: Object.assign({}, MAIN, over)};
for (const p of Object.keys(probs)) { add(p+"|main", p, {}); add(p+"|rho01", p, {rho:0.1}); add(p+"|tuned", p, {alpha:0.5,beta:3,rho:0.1,Q:10,ants:40}); }
for (const v of [0,1,5]) add("u_trap_20x20|alpha"+v, "u_trap_20x20", {alpha:v});
for (const v of [0,2,5]) add("u_trap_20x20|beta"+v, "u_trap_20x20", {beta:v});
for (const v of [0.1,0.5,0.9]) add("u_trap_20x20|rho"+v, "u_trap_20x20", {rho:v});
for (const v of [5,10,40]) add("wall_gap_15x15|ants"+v, "wall_gap_15x15", {ants:v});
for (const v of [10,100,1000]) add("random_30x30|ants"+v, "random_30x30", {ants:v});
const out = {};
for (const [key, j] of Object.entries(jobs)) {
  const p = acoProblem(probs[j.prob]), opt = acoBfs(p), res = [];
  for (let s = 1; s <= 20; s++) { const c = new Colony(p, j.o, s); for (let i = 0; i < j.o.iters; i++) c.iterate();
    res.push({s, L: c.bestLen, succ: c.succ.reduce((a,b)=>a+b,0)/j.o.iters}); }
  const found = res.filter(r => r.L < Infinity), mean = found.length ? found.reduce((a,r)=>a+r.L,0)/found.length : null;
  let pick;
  if (found.length < 10) pick = res.find(r => r.L === Infinity);
  else pick = found.reduce((b, r) => Math.abs(r.L-mean) < Math.abs(b.L-mean) ? r : b);
  out[key] = {seed: pick.s, L: pick.L === Infinity ? null : pick.L, mean: mean && +mean.toFixed(1), found: found.length*5,
              meanGap: mean && opt ? +(100*(mean-opt)/opt).toFixed(1) : null, succ: +(res.reduce((a,r)=>a+r.succ,0)/20).toFixed(1), opt};
  console.log(key.padEnd(28), JSON.stringify(out[key]));
}
require("fs").writeFileSync(__dirname + "/seeds.json", JSON.stringify(out, null, 1));
