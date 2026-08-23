"""
Techno-Economic Analysis — LCOE, NPV, Payback, Carbon Credits
2024 MNRE benchmark cost parameters
"""
import numpy as np, json, os, sys

COSTS = {
    "pv":    {"capex":28000,"opex":280},
    "wind":  {"capex":75000,"opex":1200},
    "bio":   {"capex":55000,"opex":2500,"fuel_kg":3.15,"lifetime":15},
    "bess":  {"capex_kwh":35000,"capex_kw":8000,"opex_kwh":350,"lifetime":12,"repl":0.65},
    "inv":   {"capex":8000,"opex":200,"lifetime":10},
    "civil": {"frac":0.15},
    "mnre_subsidy":0.30, "discount":0.085, "life":25,
    "carbon_inr":800, "grid_ext":7.50,
}
CONFIGS = {
    "Krishnagiri":{"pv":480,"wt":200,"bio":150,"bess_e":800,"bess_p":200,"pk":320},
    "Tirunelveli":{"pv":380,"wt":500,"bio":120,"bess_e":1200,"bess_p":300,"pk":480},
    "Dharmapuri": {"pv":350,"wt":100,"bio":180,"bess_e":600,"bess_p":150,"pk":260},
}

def crf(r,n): return r*(1+r)**n/((1+r)**n-1)

def analyse(district, df, ppo_stats=None):
    c=COSTS; cfg=CONFIGS[district]; r=c["discount"]; n=c["life"]
    pv   = cfg["pv"]   * c["pv"]["capex"]
    wt   = cfg["wt"]   * c["wind"]["capex"]
    bio  = cfg["bio"]  * c["bio"]["capex"]
    bess = cfg["bess_e"]*c["bess"]["capex_kwh"] + cfg["bess_p"]*c["bess"]["capex_kw"]
    inv  = cfg["pk"]   * c["inv"]["capex"]
    equip= pv+wt+bio+bess+inv
    civil= equip*c["civil"]["frac"]
    gross= equip+civil
    sub  = (pv+bess)*c["mnre_subsidy"]
    net  = gross-sub

    solar_mwh = df["solar_power_kw"].sum()/1000
    wind_mwh  = df["wind_power_kw"].sum()/1000
    bio_mwh   = cfg["bio"]*8760*0.40/1000
    lolp      = ppo_stats["LOLP"] if ppo_stats else 0.01
    served_mwh= (solar_mwh+wind_mwh+bio_mwh)*(1-lolp)

    fuel_rate = 1.0/(0.75*0.88*15.5*1000/3600)
    bio_fuel  = bio_mwh*1000*fuel_rate*c["bio"]["fuel_kg"]
    opex_fixed= (cfg["pv"]*c["pv"]["opex"] + cfg["wt"]*c["wind"]["opex"] +
                 cfg["bio"]*c["bio"]["opex"] + cfg["bess_e"]*c["bess"]["opex_kwh"] +
                 cfg["pk"]*c["inv"]["opex"])
    total_opex= opex_fixed+bio_fuel

    _crf  = crf(r,n)
    repl  = (cfg["bess_e"]*c["bess"]["capex_kwh"]*c["bess"]["repl"])/(1+r)**12
    repl += (cfg["pk"]*c["inv"]["capex"]*0.7)/((1+r)**10+(1+r)**20)
    repl += (cfg["bio"]*c["bio"]["capex"]*0.65)/(1+r)**15
    salvage = gross*0.10/(1+r)**n*_crf

    diesel_t = served_mwh*1000*0.70/1000
    bio_t    = bio_mwh*1000*0.085/1000
    co2_saved= max(0,diesel_t-bio_t)
    cc       = co2_saved*c["carbon_inr"]

    ann_cap  = net*_crf
    ann_repl = repl*_crf
    total_ann= ann_cap+ann_repl+total_opex-salvage
    lcoe_gross= total_ann/max(served_mwh*1000,1)
    lcoe_net  = (total_ann-cc)/max(served_mwh*1000,1)

    npv=-net
    for yr in range(1,n+1):
        rev   = served_mwh*1000*c["grid_ext"]
        op_yr = opex_fixed+bio_fuel*(1.04)**yr
        npv  += (rev-op_yr+cc)/(1+r)**yr

    payback = net/max(served_mwh*1000*c["grid_ext"]-total_opex+cc,1)

    return {
        "district":district,
        "capex_gross_cr":round(gross/1e7,3),"subsidy_cr":round(sub/1e7,3),
        "capex_net_cr":round(net/1e7,3),"ann_opex_lakh":round(total_opex/1e5,2),
        "bio_fuel_lakh":round(bio_fuel/1e5,2),
        "solar_mwh":round(solar_mwh,1),"wind_mwh":round(wind_mwh,1),
        "bio_mwh":round(bio_mwh,1),"served_mwh":round(served_mwh,1),
        "LCOE_gross":round(lcoe_gross,2),"LCOE_net":round(lcoe_net,2),
        "NPV_cr":round(npv/1e7,2),"payback_yr":round(payback,1),
        "co2_saved_t":round(co2_saved,1),"carbon_cr_lakh":round(cc/1e5,2),
        "lcoe_bd":{"Capital":round(ann_cap/max(served_mwh*1000,1),2),
                   "O&M":round((total_opex-bio_fuel)/max(served_mwh*1000,1),2),
                   "Biomass Fuel":round(bio_fuel/max(served_mwh*1000,1),2),
                   "Replacement":round(ann_repl/max(served_mwh*1000,1),2)},
        "capex_bd":{"Solar PV":round(pv/gross*100,1),"Wind":round(wt/gross*100,1),
                    "Biomass":round(bio/gross*100,1),"BESS":round(bess/gross*100,1),
                    "Inverter":round(inv/gross*100,1),"Civil":round(civil/gross*100,1)},
    }

def run_all(datasets, ppo_results=None):
    out={}
    for d,df in datasets.items():
        ps = ppo_results[d]["ppo"] if ppo_results else None
        out[d]=analyse(d,df,ps)
        e=out[d]
        print(f"  [{d}] LCOE:{e["LCOE_net"]:.2f} INR/kWh | NPV:{e["NPV_cr"]:.2f}Cr | Payback:{e["payback_yr"]}yr")
    return out

if __name__=="__main__":
    sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
    from data.generator import generate_all
    os.makedirs("outputs",exist_ok=True)
    datasets=generate_all()
    ppo=json.load(open("outputs/ppo_results.json")) if os.path.exists("outputs/ppo_results.json") else None
    econ=run_all(datasets,ppo)
    with open("outputs/economic_results.json","w") as f: json.dump(econ,f,indent=2)
    print("Economic results saved.")
