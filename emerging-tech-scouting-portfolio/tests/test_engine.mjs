import fs from 'node:fs';import assert from 'node:assert/strict';import {rank,optimize,normalize} from '../web/engine.mjs';
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8'));
const d=read('../data/opportunities.json'),a=read('../results/analysis.json');
for(const [name,s] of Object.entries(a.scenarios)){
 const r=rank(d,s.weights),p=optimize(d,s.weights,s.constraints);
 assert.deepEqual(r.map(x=>x.id),s.ranking.map(x=>x.id),name);
 assert.deepEqual(p.ids,s.portfolio.ids,name);
 assert.equal(p.cost_kusd,s.portfolio.cost_kusd,name);
 assert.equal(p.engineer_weeks,s.portfolio.engineer_weeks,name);
 assert.equal(p.feasible_portfolios,s.portfolio.feasible_portfolios,name);
 assert.deepEqual(p.runner_up?.ids??null,s.portfolio.runner_up?.ids??null,name);
 assert.ok(Math.abs(p.score-s.portfolio.score)<1e-8,name);
}
assert.throws(()=>normalize({fit:0}));
assert.deepEqual(optimize(d,a.scenarios.balanced.weights,{...d.default_constraints,budget_kusd:0}).ids,[]);
console.log('Seven Python/JavaScript scenario parity tests plus invalid/empty edge cases passed.');
