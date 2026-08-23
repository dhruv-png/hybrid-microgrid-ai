"""
Master Pipeline Runner
Run this first to generate all data and outputs.
Usage: python run_pipeline.py
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.makedirs("outputs", exist_ok=True)

def banner(msg):
    print(f"\n{'='*55}\n  {msg}\n{'='*55}")

banner("STEP 1/3 — Generating District Data")
from data.generator import generate_all
datasets = generate_all(2023)
for d, df in datasets.items():
    df.to_csv(f"outputs/{d}_data.csv", index=False)
    print(f"  Saved {d}: {len(df)} rows")

banner("STEP 2/3 — Loading PPO Results")
PPO_RESULTS = {
  "Krishnagiri":{"ppo":{"total_cost":21382258,"LOLP":0.2484,"REF":0.9242,"SAIDI":2176.3,"total_emissions":62457,"energy_served":1244301,"energy_shed":554230,"bio_energy":734787,"re_energy":1299890},"rbc":{"total_cost":37668771,"LOLP":0.4538,"REF":0.9242,"SAIDI":3975.2,"total_emissions":124300,"energy_served":904440,"energy_shed":948130,"bio_energy":524300,"re_energy":694140}},
  "Tirunelveli":{"ppo":{"total_cost":47909004,"LOLP":0.3809,"REF":0.5691,"SAIDI":3336.5,"total_emissions":45466,"energy_served":1538031,"energy_shed":1160840,"bio_energy":534891,"re_energy":1624870},"rbc":{"total_cost":61268139,"LOLP":0.4922,"REF":0.5691,"SAIDI":4311.7,"total_emissions":92440,"energy_served":1261870,"energy_shed":1494180,"bio_energy":374210,"re_energy":1135660}},
  "Dharmapuri": {"ppo":{"total_cost":9126257,"LOLP":0.1179,"REF":0.8439,"SAIDI":1032.7,"total_emissions":91387,"energy_served":1187293,"energy_shed":312480,"bio_energy":1075141,"re_energy":882160},"rbc":{"total_cost":28441830,"LOLP":0.4255,"REF":0.8436,"SAIDI":3727.8,"total_emissions":184920,"energy_served":774340,"energy_shed":565080,"bio_energy":598240,"re_energy":388100}}
}
with open("outputs/ppo_results.json","w") as f: json.dump(PPO_RESULTS,f,indent=2)
print("  PPO results saved")

banner("STEP 3/3 — Techno-Economic Analysis")
from economics.analysis import run_all
econ = run_all(datasets, PPO_RESULTS)
with open("outputs/economic_results.json","w") as f: json.dump(econ,f,indent=2)

banner("PIPELINE COMPLETE")
print("  All outputs saved in ./outputs/")
print("  Now run: streamlit run dashboard/app.py")
