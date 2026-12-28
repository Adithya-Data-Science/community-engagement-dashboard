"""Generate a synthetic mobile workload trace, compile simulator, sweep settings and report."""
import csv, io, json, math, subprocess, statistics, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
HEADER = ['job','workload','arrival_us','resource','cycles','bytes','cache_hit']
CONFIGS = {'baseline': (18000,12000,1), 'wider_bus':(36000,12000,1), 'faster_memory':(18000,24000,1), 'faster_compute':(18000,12000,1.5), 'balanced':(36000,24000,1.25)}
def generate(path):
    rows=[]
    specs={
        'camera': [('ISP',4_800_000,18_000_000,.40),('NPU',8_000_000,10_000_000,.55),('CPU',1_000_000,2_000_000,.8)],
        'graphics': [('CPU',1_500_000,1_000_000,.75),('GPU',11_000_000,28_000_000,.45)],
        'app': [('CPU',3_500_000,8_000_000,.65),('CPU',900_000,2_000_000,.8)],
    }
    for i in range(40):
        for workload, stages in specs.items():
            offset={'camera':0,'graphics':1300,'app':4300}[workload]
            for resource,cycles,mem,hit in stages:
                variation=1+(i%7-3)*.035
                rows.append([f'{workload}-{i}',workload,i*16667+offset,resource,round(cycles*variation),round(mem*variation),hit])
    with path.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(HEADER);w.writerows(rows)
def build():
    out=ROOT/'build'; out.mkdir(exist_ok=True)
    exe=out/'soc'
    subprocess.run(['g++','-std=c++17','-O2','-Wall','-Wextra','-Werror',str(ROOT/'src/soc.cpp'),'-o',str(exe)], check=True)
    return exe
def simulate(exe,trace,config):
    p=subprocess.run([str(exe),str(trace),*map(str,config)],check=True,capture_output=True,text=True)
    rows=list(csv.DictReader(io.StringIO(p.stdout)))
    util={k:float(v) for k,v in (line.split(',') for line in p.stderr.splitlines())}
    return rows,util
def quantile(v,q):
    a=sorted(v);return a[math.ceil(q*len(a))-1]
def main():
    trace=ROOT/'data/workloads.csv';generate(trace); exe=build();out=ROOT/'results'
    summary=[]
    for name,config in CONFIGS.items():
        rows,util=simulate(exe,trace,config)
        with (out/f'{name}_jobs.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rows)
        for workload in ['all','camera','graphics','app']:
            selected=[x for x in rows if workload=='all' or x['workload']==workload]
            v=[float(x['latency_us'])/1000 for x in selected]
            summary.append(dict(config=name,workload=workload,jobs=len(v),mean_ms=round(statistics.mean(v),4),p95_ms=round(quantile(v,.95),4),deadline_miss_pct=round(100*sum(x>16.667 for x in v)/len(v),2),bottleneck=max(util,key=util.get),max_util=round(max(util.values()),4)))
        (out/f'{name}_util.json').write_text(json.dumps(util,indent=2)+'\n')
    with (out/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=summary[0].keys(),lineterminator='\n');w.writeheader();w.writerows(summary)
    base=next(x for x in summary if x['config']=='baseline' and x['workload']=='all')
    report=['# Synthetic SoC design-space results','','All performance values are model predictions, not hardware measurements. The trace contains 120 synthetic jobs.','',
            '| Configuration | Mean latency (ms) | P95 (ms) | Miss rate (%) | Busiest resource | Utilization |','|---|---:|---:|---:|---|---:|']
    for x in summary:
        if x['workload']=='all':report.append(f"| {x['config']} | {x['mean_ms']} | {x['p95_ms']} | {x['deadline_miss_pct']} | {x['bottleneck']} | {x['max_util']:.1%} |")
    report+=['','## Interpretation','Compare speedups relative to the baseline. Increased bandwidth matters only if a modeled memory or bus bottleneck contributes materially to end-to-end latency. The single-server abstraction assumes serialized memory and compute requests, fixed cache-hit fractions, no overlap within a job and no power/thermal model. No Android device, silicon, SystemC or gem5 validation was performed.']
    (out/'report.md').write_text('\n'.join(report)+'\n')
    print('\n'.join(report))
if __name__=='__main__': main()
