/** Browser counterpart of src/portfolio.py. No external packages. */
export function normalize(weights) {
  const entries=Object.entries(weights);
  if(!entries.length || entries.some(([,v])=>!Number.isFinite(v)||v<0))throw Error('Weights must be finite and nonnegative');
  const total=entries.reduce((s,[,v])=>s+v,0);
  if(total<=0)throw Error('Weights must total more than zero');
  return Object.fromEntries(entries.map(([k,v])=>[k,v/total]));
}
export const score=(o,w)=>20*Object.entries(normalize(w)).reduce((s,[k,v])=>s+o.scores[k]*v,0);
const rounded=x=>Math.round(x*1e9)/1e9;
export function rank(data,w) {
  return data.opportunities.map(o=>({id:o.id,name:o.name,score:score(o,w)})).sort((a,b)=>rounded(b.score)-rounded(a.score)||(a.id<b.id?-1:1));
}
export function optimize(data,w,c) {
  for(const name of ['budget_kusd','engineer_weeks','max_projects','max_sensitive'])if(!Number.isInteger(c[name])||c[name]<0)throw Error('Invalid '+name);
  if(!Number.isFinite(c.minimum_risk_score)||c.minimum_risk_score<1||c.minimum_risk_score>5||typeof c.diverse_surfaces!=='boolean')throw Error('Invalid risk or diversity constraint');
  const opportunities=data.opportunities.filter(o=>o.scores.risk>=c.minimum_risk_score).sort((a,b)=>a.id.localeCompare(b.id));
  const feasible=[];
  function visit(index,items){
    if(index<opportunities.length){visit(index+1,items);if(items.length<c.max_projects)visit(index+1,[...items,opportunities[index]]);return}
    const cost=items.reduce((s,o)=>s+o.cost_kusd,0),weeks=items.reduce((s,o)=>s+o.engineer_weeks,0),sensitive=items.filter(o=>o.sensitive).length,surfaces=new Set(items.map(o=>o.surface)).size;
    if(cost>c.budget_kusd||weeks>c.engineer_weeks||sensitive>c.max_sensitive||(c.diverse_surfaces&&items.length>=2&&surfaces<2))return;
    feasible.push({ids:items.map(o=>o.id),score:items.reduce((s,o)=>s+score(o,w),0),cost_kusd:cost,engineer_weeks:weeks,sensitive_count:sensitive,surfaces});
  }
  visit(0,[]);
  feasible.sort((a,b)=>rounded(b.score)-rounded(a.score)||a.cost_kusd-b.cost_kusd||a.engineer_weeks-b.engineer_weeks||a.ids.join(',').localeCompare(b.ids.join(',')));
  return {...feasible[0],feasible_portfolios:feasible.length,runner_up:feasible[1]??null};
}
