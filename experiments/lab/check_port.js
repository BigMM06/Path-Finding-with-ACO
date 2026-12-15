// Compare the JS port with the Python results (baseline and tuned settings).
const {Colony, acoProblem, acoBfs} = require("./aco_core.js");
const probs = require("../results/snapshots/problems.json");
const sets = {baseline: {alpha:1,beta:2,rho:0.5,Q:100,ants:10,iters:50},
              tuned: {alpha:0.5,beta:3,rho:0.1,Q:10,ants:40,iters:50}};
for (const [sn, o] of Object.entries(sets)) {
  console.log("==", sn);
  for (const [name, P] of Object.entries(probs)) {
    const p = acoProblem(P), opt = acoBfs(p); let gaps=[], found=0, succ=0; const N=30;
    for (let s=0;s<N;s++){ const col=new Colony(p,o,s+1); for(let i=0;i<o.iters;i++) col.iterate();
      succ += col.succ.reduce((a,b)=>a+b,0)/o.iters;
      if (col.bestLen<Infinity){found++; gaps.push(100*(col.bestLen-opt)/opt);} }
    const g = gaps.length? (gaps.reduce((a,b)=>a+b,0)/gaps.length).toFixed(1):"-";
    console.log(name.padEnd(16), "opt", opt, "found%", (100*found/N).toFixed(0), "gap%", g, "antSucc%", (succ/N).toFixed(1));
  }
}
