"""
Tamil Nadu Hybrid Microgrid — Synthetic Data Generator
Physics-based hourly solar/wind/biomass/load for 3 districts.
Annual means calibrated to NASA POWER climatology.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

DISTRICTS = {
    "Krishnagiri": {"lat":12.53,"lon":78.21,"elevation":608,
        "ghi_mean":5.82,"wind_mean":5.2,"wind_k":2.1,"peak_kw":320,
        "biomass_t":91400,
        "bio_seas":[0.8,0.7,0.9,1.2,1.3,0.9,0.7,0.8,0.9,1.1,1.2,1.0]},
    "Tirunelveli": {"lat":8.73,"lon":77.70,"elevation":148,
        "ghi_mean":5.61,"wind_mean":7.8,"wind_k":2.4,"peak_kw":480,
        "biomass_t":104900,
        "bio_seas":[0.9,0.8,0.7,0.8,0.9,1.1,1.2,1.1,1.0,1.3,1.2,1.0]},
    "Dharmapuri":  {"lat":12.13,"lon":78.16,"elevation":512,
        "ghi_mean":5.49,"wind_mean":4.9,"wind_k":1.9,"peak_kw":260,
        "biomass_t":80000,
        "bio_seas":[1.0,0.9,1.0,1.1,1.2,1.0,0.9,1.0,1.1,1.1,1.0,0.9]},
}
PV_CAP  = {"Krishnagiri":480,"Tirunelveli":380,"Dharmapuri":350}
WT_CAP  = {"Krishnagiri":200,"Tirunelveli":500,"Dharmapuri":100}
BIO_CAP = {"Krishnagiri":150,"Tirunelveli":120,"Dharmapuri":180}
BESS_E  = {"Krishnagiri":800,"Tirunelveli":1200,"Dharmapuri":600}

_LOAD_H = {h: v for h,v in zip(range(24),
    [0.35]*5+[0.60]*3+[0.75]*4+[0.65]*2+[0.70]*4+[0.95]*4+[0.55]*2)}
_LOAD_M = {1:0.85,2:0.88,3:0.92,4:1.0,5:1.05,6:0.95,
           7:0.90,8:0.88,9:0.90,10:0.92,11:0.87,12:0.83}
_SW = {"Krishnagiri":{6:0.40,7:0.45,8:0.40,9:0.35},
       "Tirunelveli":{6:0.55,7:0.60,8:0.55,9:0.45},
       "Dharmapuri": {6:0.35,7:0.40,8:0.38,9:0.30}}
_NE = {"Krishnagiri":{10:0.45,11:0.50,12:0.40},
       "Tirunelveli":{10:0.30,11:0.35,12:0.25},
       "Dharmapuri": {10:0.40,11:0.45,12:0.35}}
_WS_TVL = {4:1.4,5:1.5,6:1.4,7:1.3,8:1.2,9:1.1,10:0.9,11:0.8,12:0.85,1:0.9,2:1.0,3:1.2}
_WS_OTH = {4:1.1,5:1.2,6:1.1,7:1.0,8:1.0,9:1.0,10:0.9,11:0.85,12:0.9,1:0.95,2:1.0,3:1.05}


def generate_dataset(name: str, year: int = 2023) -> pd.DataFrame:
    p   = DISTRICTS[name]
    rng = np.random.default_rng(42 + list(DISTRICTS).index(name))
    ts  = [datetime(year,1,1) + timedelta(hours=h) for h in range(8760)]
    pvc = PV_CAP[name]; wtc = WT_CAP[name]; pk = p["peak_kw"]
    bio_base = p["biomass_t"] * 1000 * 0.60 / 8760
    rows = []
    for t in ts:
        doy=t.timetuple().tm_yday; hr=t.hour; mon=t.month; dow=t.weekday()
        # Solar
        decl = 23.45*np.sin(np.radians(360/365*(doy-81)))
        cz   = max(np.sin(np.radians(p["lat"]))*np.sin(np.radians(decl))+
                   np.cos(np.radians(p["lat"]))*np.cos(np.radians(decl))*
                   np.cos(np.radians(15*(hr-12))), 0.0)
        I0   = 1367*(1+0.033*np.cos(np.radians(360*doy/365)))
        cf   = _SW[name].get(mon, _NE[name].get(mon, 0.10))
        kt   = float(np.clip(1-cf+rng.normal(0,0.06),0.1,1.0)) if cz>0.05 else 0
        gh   = float(np.clip(I0*cz*0.75*kt*rng.normal(1,0.04),0,1100)) if cz>0.05 else 0.0
        area = pvc*1000/(0.185*1000)
        sp   = float(np.clip(gh*area*0.185/1000, 0, pvc*1.05))
        # Wind
        ws_s = _WS_TVL if name=="Tirunelveli" else _WS_OTH
        sf   = ws_s.get(mon,1.0)
        di   = 0.85+0.30*np.sin(np.radians((hr-6)*15))
        cw   = p["wind_mean"]*sf*di/0.8862
        v    = float(np.clip(cw*(-np.log(rng.uniform(0.001,0.999)))**(1/p["wind_k"]),0,25))
        wp   = 0.0 if v<2.5 or v>25 else (wtc*((v**3-2.5**3)/(11**3-2.5**3)) if v<11 else float(wtc))
        # Load
        irr  = 0.15*pk if mon in [4,5,6,7] and (6<=hr<=9 or 18<=hr<=21) else 0
        lp   = float(np.clip((pk*_LOAD_H.get(hr,0.55)*_LOAD_M.get(mon,1.0)*
                               (0.90 if dow>=5 else 1.0)+irr)*rng.normal(1,0.03),
                              0.1*pk, 1.3*pk))
        # Biomass
        bk   = float(np.clip(bio_base*p["bio_seas"][mon-1]*rng.normal(1,0.05),0,bio_base*2.5))
        rows.append([t,gh,v,sp,wp,lp,bk,hr,mon,dow,doy,name])
    return pd.DataFrame(rows, columns=["timestamp","solar_ghi_wm2","wind_speed_ms",
        "solar_power_kw","wind_power_kw","load_kw","biomass_kg_h",
        "hour","month","dayofweek","dayofyear","district"])


def generate_all(year: int = 2023) -> dict:
    out = {}
    for d in DISTRICTS:
        print(f"  Generating {d}...")
        out[d] = generate_dataset(d, year)
    return out


if __name__ == "__main__":
    import os; os.makedirs("outputs", exist_ok=True)
    for d, df in generate_all().items():
        df.to_csv(f"outputs/{d}_data.csv", index=False)
        print(f"  Saved: {d} ({len(df)} rows)")
