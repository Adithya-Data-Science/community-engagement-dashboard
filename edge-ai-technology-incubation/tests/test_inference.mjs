import assert from 'node:assert/strict';
import fs from 'node:fs';
import {performance} from 'node:perf_hooks';
import {classify,validate} from '../web/inference.mjs';
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8'));
const model=read('../web/model.json'), examples=read('../web/examples.json');
assert.equal(validate(Array(64).fill(0)),false);
assert.equal(validate(Array(63).fill(16)),false);
assert.equal(validate(Array(64).fill(NaN)),false);
assert.equal(validate(Array(64).fill(17)),false);
assert.equal(classify(Array(64).fill(0),model).accepted,false);
for(const x of examples){
  const r=classify(x.pixels,model);
  assert.equal(r.prediction,x.expected_prediction);
  assert.ok(Math.abs(r.confidence-x.expected_confidence)<1e-7);
  assert.ok(Math.abs(r.probabilities.reduce((a,b)=>a+b,0)-1)<1e-10);
  assert.equal(r.accepted,r.confidence>=model.threshold);
}
for(let i=0;i<1000;i++)classify(examples[i%examples.length].pixels,model);
const timings=[];
for(let i=0;i<5000;i++){const start=performance.now();classify(examples[i%examples.length].pixels,model);timings.push(performance.now()-start)}
timings.sort((a,b)=>a-b);
const result={runtime:process.version,platform:process.platform,architecture:process.arch,iterations:timings.length,median_ms:timings[2499],p95_ms:timings[4749],scope:"Node.js CPU inference only; 10 public test examples repeated; not mobile or end-to-end UX latency"};
if(process.argv.includes('--write'))fs.writeFileSync(new URL('../results/js-benchmark.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
console.log('10 Python-to-JavaScript inference parity checks and 5 input validation checks passed.');
console.log(JSON.stringify(result,null,2));
