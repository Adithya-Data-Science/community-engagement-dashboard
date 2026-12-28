"""Transparent technology scouting and exact constrained pilot portfolio optimization."""
from __future__ import annotations
from itertools import combinations
import json, csv, random, argparse, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def load(path=ROOT/'data'/'opportunities.json'):
    with open(path,encoding='utf-8') as f: data=json.load(f)
    validate(data)
    return data

def validate(data):
    criteria=data['criteria']; ids=[c['id'] for c in criteria]
    if not ids or len(set(ids))!=len(ids): raise ValueError('Duplicate/no criterion')
    normalize({c['id']:c['weight'] for c in criteria})
    seen=set()
    for c in data['opportunities']:
        if not c['id'] or c['id'] in seen: raise ValueError('Duplicate candidate')
        seen.add(c['id'])
        if set(c['scores'])!=set(ids) or set(c['rationale'])!=set(ids): raise ValueError('Criteria mismatch')
        if not all(isinstance(v,(int,float)) and 1<=v<=5 for v in c['scores'].values()): raise ValueError('Invalid 1–5 score')
        if any(not x.strip() for x in c['rationale'].values()): raise ValueError('Missing scoring rationale')
        for f in ['source_url','documented_capability','hypothesis','route','partner_hypothesis','gate_metric','risk_control','surface']:
            if not c[f].strip(): raise ValueError('Missing '+f)
        if not c['source_url'].startswith('https://'): raise ValueError('Missing HTTPS evidence source')
        if not isinstance(c['cost_kusd'],int) or not isinstance(c['engineer_weeks'],int) or c['cost_kusd']<=0 or c['engineer_weeks']<=0: raise ValueError('Positive integer costs/capacity required')
        if type(c['sensitive']) is not bool: raise ValueError('Invalid sensitive flag')
    constraints_ok(data['default_constraints'])
    return True

def normalize(w):
    if not w or any(not isinstance(v,(float,int)) or not math.isfinite(v) or v<0 for v in w.values()) or sum(w.values())<=0: raise ValueError('Weights must be finite nonnegative and sum to positive')
    return {k:v/sum(w.values()) for k,v in w.items()}

def constraints_ok(c):
    for name in ['budget_kusd','engineer_weeks','max_projects','max_sensitive']:
        if type(c[name]) is not int or c[name]<0: raise ValueError('Constraint must be a nonnegative integer: '+name)
    if not isinstance(c['minimum_risk_score'],(int,float)) or not 1<=c['minimum_risk_score']<=5: raise ValueError('Risk threshold must be 1–5')
    if type(c['diverse_surfaces']) is not bool: raise ValueError('Invalid diverse flag')

def score(o,w):
    return 20*sum(o['scores'][k]*v for k,v in normalize(w).items())

def rank(data,w):
    return sorted([{'id':o['id'],'name':o['name'],'score':score(o,w)} for o in data['opportunities']],key=lambda x:(-round(x['score'],9),x['id']))

def optimize(data,w,constraints):
    constraints_ok(constraints)
    candidates=[o for o in sorted(data['opportunities'],key=lambda o:o['id']) if o['scores']['risk']>=constraints['minimum_risk_score']]
    scores={o['id']:score(o,w) for o in candidates}
    feasible=[]
    for n in range(min(len(candidates),constraints['max_projects'])+1):
        for subset in combinations(candidates,n):
            cost=sum(o['cost_kusd'] for o in subset); weeks=sum(o['engineer_weeks'] for o in subset)
            sensitive=sum(o['sensitive'] for o in subset)
            surfaces=len({o['surface'] for o in subset})
            if cost>constraints['budget_kusd'] or weeks>constraints['engineer_weeks'] or sensitive>constraints['max_sensitive']: continue
            if constraints['diverse_surfaces'] and n>=2 and surfaces<2: continue
            feasible.append({'ids':[o['id'] for o in subset],'score':sum(scores[o['id']] for o in subset),'cost_kusd':cost,'engineer_weeks':weeks,'sensitive_count':sensitive,'surfaces':surfaces})
    # Exact optimum, tie breaker: lower spend, then lower capacity, then lexicographic IDs.
    ordered=sorted(feasible,key=lambda r:(-round(r['score'],9),r['cost_kusd'],r['engineer_weeks'],r['ids']))
    return {**ordered[0],'feasible_portfolios':len(feasible),'runner_up':ordered[1] if len(ordered)>1 else None}

def scenario(data,weights,constraints):
    return {'ranking':rank(data,weights),'portfolio':optimize(data,weights,constraints)}

def sensitivity(data,weights,constraints,n=1500,seed=42):
    if n<1: raise ValueError('n must be positive')
    rng=random.Random(seed); inclusion={o['id']:0 for o in data['opportunities']}; top={k:0 for k in inclusion}; portfolio_counts={}
    for _ in range(n):
        # Analyst uncertainty illustration: criterion weights scaled independently by 0.75–1.25,
        # candidate scores perturbed uniformly +/-0.5, clipped to [1,5]. Not calibrated probabilities.
        w={k:v*rng.uniform(.75,1.25) for k,v in weights.items()}
        copy={**data,'opportunities':[{**o,'scores':{k:max(1,min(5,v+rng.uniform(-.5,.5))) for k,v in o['scores'].items()}} for o in data['opportunities']]}
        r=scenario(copy,w,constraints);top[r['ranking'][0]['id']]+=1
        for i in r['portfolio']['ids']: inclusion[i]+=1
        key='+'.join(r['portfolio']['ids']) or 'none';portfolio_counts[key]=portfolio_counts.get(key,0)+1
    return {'iterations':n,'seed':seed,'inclusion_share':{k:v/n for k,v in inclusion.items()},'top_rank_share':{k:v/n for k,v in top.items()},'portfolio_frequency':dict(sorted(portfolio_counts.items(),key=lambda x:(-x[1],x[0])))}

def write_results(data,out):
    out.mkdir(parents=True,exist_ok=True)
    w={c['id']:c['weight'] for c in data['criteria']};c=data['default_constraints']
    presets={'balanced':w,'feasibility_first':{'fit':20,'feasibility':40,'value':15,'readiness':15,'risk':10},'risk_first':{'fit':20,'feasibility':20,'value':15,'readiness':15,'risk':30},'user_value_first':{'fit':20,'feasibility':15,'value':40,'readiness':15,'risk':10}}
    scenarios={k:{'weights':v,'constraints':c,**scenario(data,v,c)} for k,v in presets.items()}
    for label,budget,capacity in [('lean',100,18),('expanded',240,40),('privacy_strict',180,30)]:
        cc={**c,'budget_kusd':budget,'engineer_weeks':capacity,'max_sensitive':0 if label=='privacy_strict' else c['max_sensitive']}
        scenarios[label]={'weights':w,'constraints':cc,**scenario(data,w,cc)}
    analysis={'scenarios':scenarios,'sensitivity':sensitivity(data,w,c)}
    (out/'analysis.json').write_text(json.dumps(analysis,indent=2)+'\n',encoding='utf-8')
    with (out/'rankings.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f);writer.writerow(['scenario','rank','id','opportunity','score_0_100'])
        for k,v in scenarios.items():
            for i,r in enumerate(v['ranking'],1):writer.writerow([k,i,r['id'],r['name'],round(r['score'],3)])
    with (out/'portfolios.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f);writer.writerow(['scenario','selected_ids','total_score_points','cost_kusd','engineer_weeks','sensitive_count','feasible_portfolios'])
        for k,v in scenarios.items():
            r=v['portfolio'];writer.writerow([k,';'.join(r['ids']),round(r['score'],3),r['cost_kusd'],r['engineer_weeks'],r['sensitive_count'],r['feasible_portfolios']])
    with (out/'sensitivity.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f);writer.writerow(['id','inclusion_share','top_rank_share'])
        for k,v in analysis['sensitivity']['inclusion_share'].items():writer.writerow([k,v,analysis['sensitivity']['top_rank_share'][k]])
    print(json.dumps({'balanced':analysis['scenarios']['balanced'],'sensitivity':analysis['sensitivity']},indent=2))
    return analysis

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=ROOT/'data'/'opportunities.json');p.add_argument('--output',type=Path,default=ROOT/'results');args=p.parse_args()
    write_results(load(args.data),args.output)
