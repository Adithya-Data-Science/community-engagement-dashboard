import {rank,optimize} from './engine.mjs';
const $=id=>document.getElementById(id);
const node=(tag,txt,cls)=>{const el=document.createElement(tag);if(txt!==undefined)el.textContent=txt;if(cls)el.className=cls;return el};
try{
 const [data,analysis]=await Promise.all(['../data/opportunities.json','../results/analysis.json'].map(async url=>{const res=await fetch(url);if(!res.ok)throw Error('Cannot load '+url);return res.json()}));
 const names=Object.fromEntries(data.opportunities.map(o=>[o.id,o]));
 let weights={},constraints={};
 const sliders={};
 function slider(parent,id,label,min,max,step,value){
   const wrap=node('div'),l=node('label',label),o=node('output',String(value)),i=node('input');i.type='range';i.id=id;i.min=min;i.max=max;i.step=step;i.value=value;l.htmlFor=id;l.append(o);wrap.append(l,i);$(parent).append(wrap);sliders[id]={input:i,output:o};i.addEventListener('input',()=>{o.textContent=i.value;$( 'preset').value='custom';read()});return i;
 }
 for(const c of data.criteria)slider('weights',c.id,c.name,0,50,5,c.weight);
 const lim=[['budget_kusd','Budget ($k)',0,300,5],['engineer_weeks','Engineer-weeks',0,50,1],['max_projects','Maximum pilots',0,6,1],['max_sensitive','Sensitive pilots limit',0,3,1],['minimum_risk_score','Minimum risk rating',1,5,1]];
 for(const [key,label,min,max,step] of lim)slider('limits',key,label,min,max,step,data.default_constraints[key]);
 for(const key of Object.keys(analysis.scenarios)){const opt=node('option',key.replaceAll('_',' '));opt.value=key;$('preset').append(opt)}
 const custom=node('option','Custom');custom.value='custom';$('preset').append(custom);
 function loadPreset(key){const s=analysis.scenarios[key];if(!s)return;for(const [k,v] of Object.entries({...s.weights,...s.constraints})){if(sliders[k]){sliders[k].input.value=v;sliders[k].output.textContent=v}}$('diversity').checked=s.constraints.diverse_surfaces;$('preset').value=key;read()}
 $('preset').addEventListener('change',()=>loadPreset($('preset').value));$('reset').addEventListener('click',()=>loadPreset('balanced'));$('diversity').addEventListener('change',()=>{$('preset').value='custom';read()});
 function read(){
   for(const c of data.criteria)weights[c.id]=Number(sliders[c.id].input.value);
   for(const [k] of lim)constraints[k]=Number(sliders[k].input.value);
   constraints.diverse_surfaces=$('diversity').checked;
   try{
     const ranked=rank(data,weights),p=optimize(data,weights,constraints);$('error').textContent='';
     $('count').textContent=p.ids.length+'/'+constraints.max_projects;$('cost').textContent='$'+p.cost_kusd+'k';$('weeks').textContent=p.engineer_weeks+'/'+constraints.engineer_weeks;$('points').textContent=p.score.toFixed(1);
     $('ranking').replaceChildren();for(const r of ranked){const selected=p.ids.includes(r.id),row=node('div',undefined,'rank-row'),title=node('div',undefined,'rank-title'),left=node('span',r.name);if(selected)left.append(node('span','SELECTED','badge'));title.append(left,node('b',r.score.toFixed(1)));const track=node('div',undefined,'track'),fill=node('div',undefined,'fill'+(selected?' selected':''));fill.style.width=r.score+'%';track.append(fill);row.append(title,track);$('ranking').append(row)}
     $('portfolio').replaceChildren();for(const id of p.ids){const o=names[id],card=node('div',undefined,'selected-card');card.append(node('b',o.name),node('p','$'+o.cost_kusd+'k · '+o.engineer_weeks+' engineer-weeks · '+o.surface),node('p',o.route),node('p','Gate: '+o.gate_metric));$('portfolio').append(card)}
     if(!p.ids.length)$('portfolio').append(node('p','No nonempty portfolio satisfies the current constraints.'))
     $('alternatives').textContent=p.feasible_portfolios+' feasible combinations (including no pilot). '+(p.runner_up?'Runner-up: '+(p.runner_up.ids.map(i=>names[i].name).join(' + ')||'no pilot')+' | '+p.runner_up.score.toFixed(1)+' points.':'No alternate feasible combination.');
   }catch(e){$('error').textContent=e.message;for(const k of ['count','cost','weeks','points'])$(k).textContent='—';for(const k of ['ranking','portfolio','alternatives'])$(k).replaceChildren()}
 }
 for(const o of data.opportunities){
   const d=node('details'),s=node('summary',o.name+' · '+o.surface),a=node('a','Public capability source');a.href=o.source_url;a.target='_blank';a.rel='noopener noreferrer';
   d.append(s,node('p',o.documented_capability),a,node('p','Use-case hypothesis: '+o.hypothesis));
   const ul=node('ul');for(const k of data.criteria)ul.append(node('li',k.name+' '+o.scores[k.id]+'/5: '+o.rationale[k.id]));d.append(ul,node('p','Partner hypothesis: '+o.partner_hypothesis),node('p','Pilot gate: '+o.gate_metric),node('p','Risk mitigation: '+o.risk_control));$('evidence').append(d)
 }
 for(const [id,v] of Object.entries(analysis.sensitivity.inclusion_share).sort((a,b)=>b[1]-a[1])){
   const r=node('div',undefined,'s-row'),t=node('div',undefined,'track'),f=node('div',undefined,'fill');f.style.width=(100*v)+'%';t.append(f);r.append(node('span',names[id].name),t,node('b',(100*v).toFixed(1)+'%'));$('sensitivity').append(r);
 }
 loadPreset('balanced');
}catch(e){$('error').textContent='Could not start dashboard: '+e.message+' — run the local server from repository root.'}
