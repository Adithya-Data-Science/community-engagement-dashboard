"""Illustrative product economics, not market forecasts or actual company data."""
from pathlib import Path
import csv,json
ROOT=Path(__file__).resolve().parents[1]
SCENARIOS=[
 {"scenario":"Low","eligible_users":50000,"adoption_rate":.05,"monthly_inputs_per_adopter":8,"share_replacing_cloud":.3,"avoided_cloud_cost_per_input_usd":.002,"one_time_pilot_cost_usd":60000,"annual_maintenance_usd":20000},
 {"scenario":"Base","eligible_users":250000,"adoption_rate":.12,"monthly_inputs_per_adopter":20,"share_replacing_cloud":.6,"avoided_cloud_cost_per_input_usd":.006,"one_time_pilot_cost_usd":60000,"annual_maintenance_usd":20000},
 {"scenario":"High","eligible_users":1000000,"adoption_rate":.25,"monthly_inputs_per_adopter":30,"share_replacing_cloud":.8,"avoided_cloud_cost_per_input_usd":.01,"one_time_pilot_cost_usd":60000,"annual_maintenance_usd":20000}
]
def evaluate(s):
    annual_replaced=s["eligible_users"]*s["adoption_rate"]*s["monthly_inputs_per_adopter"]*12*s["share_replacing_cloud"]
    gross=annual_replaced*s["avoided_cloud_cost_per_input_usd"]
    cost=s["one_time_pilot_cost_usd"]+s["annual_maintenance_usd"]
    denom=s["monthly_inputs_per_adopter"]*12*s["share_replacing_cloud"]*s["avoided_cloud_cost_per_input_usd"]
    return {**s,"annual_replaced_cloud_requests":round(annual_replaced),"annual_avoided_cost_usd":round(gross,2),
            "year_1_total_cost_usd":cost,"year_1_net_avoided_cost_usd":round(gross-cost,2),
            "break_even_adopters":round(cost/denom,2) if denom else None}
def main():
    rows=[evaluate(s) for s in SCENARIOS]
    out=ROOT/"results"
    with (out/"business-scenarios.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print(json.dumps(rows,indent=2))
if __name__=="__main__":main()
