"""Hypothetical validation thresholds, not company forecasts or investment advice."""
from pathlib import Path
import csv
ROOT=Path(__file__).resolve().parents[1]
# Distinct benefit mechanisms; only company-side support savings are monetized as such.
SCENARIOS=[
 {'opportunity':'ink','case':'low','eligible_users':50000,'adoption':.05,'monthly_tasks':8,'seconds_saved':2,'setup_attempts':0,'support_rate_reduction':0,'support_cost_usd':0,'pilot_cost_usd':55000},
 {'opportunity':'ink','case':'base','eligible_users':250000,'adoption':.12,'monthly_tasks':20,'seconds_saved':5,'setup_attempts':0,'support_rate_reduction':0,'support_cost_usd':0,'pilot_cost_usd':55000},
 {'opportunity':'ink','case':'high','eligible_users':1000000,'adoption':.25,'monthly_tasks':30,'seconds_saved':10,'setup_attempts':0,'support_rate_reduction':0,'support_cost_usd':0,'pilot_cost_usd':55000},
 {'opportunity':'matter','case':'low','eligible_users':0,'adoption':0,'monthly_tasks':0,'seconds_saved':0,'setup_attempts':25000,'support_rate_reduction':.01,'support_cost_usd':5,'pilot_cost_usd':70000},
 {'opportunity':'matter','case':'base','eligible_users':0,'adoption':0,'monthly_tasks':0,'seconds_saved':0,'setup_attempts':100000,'support_rate_reduction':.03,'support_cost_usd':10,'pilot_cost_usd':70000},
 {'opportunity':'matter','case':'high','eligible_users':0,'adoption':0,'monthly_tasks':0,'seconds_saved':0,'setup_attempts':500000,'support_rate_reduction':.05,'support_cost_usd':15,'pilot_cost_usd':70000},
]
def evaluate(s):
    # User hours are utility, NOT company revenue or savings; use no monetary proxy.
    if s['opportunity']=='ink':
        hours=s['eligible_users']*s['adoption']*s['monthly_tasks']*12*s['seconds_saved']/3600
        return {**s,'annual_user_hours_saved':round(hours,2),'annual_support_cost_avoided_usd':None,
                'net_support_cost_avoided_less_pilot_usd':None,'break_even_setup_attempts':None}
    avoided=s['setup_attempts']*s['support_rate_reduction']*s['support_cost_usd']
    per=s['support_rate_reduction']*s['support_cost_usd']
    return {**s,'annual_user_hours_saved':None,'annual_support_cost_avoided_usd':round(avoided,2),
            'net_support_cost_avoided_less_pilot_usd':round(avoided-s['pilot_cost_usd'],2),
            'break_even_setup_attempts':round(s['pilot_cost_usd']/per,2) if per else None}
def main():
    rows=[evaluate(s) for s in SCENARIOS]
    out=ROOT/'results'/'economics.csv';out.parent.mkdir(exist_ok=True)
    with out.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print(out)
if __name__=='__main__':main()
