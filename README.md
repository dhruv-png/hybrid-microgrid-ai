<div align="center">
<img src="assets/banner.png" alt="Microgrid AI Banner" width="100%"/>

# ⚡ AI-Driven Hybrid Microgrid for Rural Electrification

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io)
[![PyTorch](https://img.shields.io/badge/PyTorch-PPO_Agent-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](https://pytorch.org)
[![XGBoost](https://img.shields.io/badge/XGBoost-Forecasting-00B388?style=flat-square)](https://xgboost.readthedocs.io)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![IEEE](https://img.shields.io/badge/Paper-IEEE_Format-00629B?style=flat-square&logo=ieee&logoColor=white)](docs/)

**Solar · Wind · Biomass · BESS &nbsp;|&nbsp; PPO Reinforcement Learning &nbsp;|&nbsp; LSTM-XGBoost Hybrid Forecasting**

*B.Tech Final Year Research Project — AI & ML*
*SRM Institute of Science and Technology, Ramapuram, Chennai*

---

[🚀 Live Demo](#-live-demo) &nbsp;·&nbsp;
[📦 Quick Start](#-quick-start) &nbsp;·&nbsp;
[📊 Results](#-results) &nbsp;·&nbsp;
[🏗️ Architecture](#-architecture) &nbsp;·&nbsp;
[📄 Paper](#-research-paper)

</div>

---

## 🎯 What This Project Does

This project builds an **end-to-end AI system** that can intelligently manage a hybrid solar-wind-biomass microgrid to power remote villages that don't have reliable grid access. Instead of using simple on/off rules to decide when to use the battery or biomass generator, it trains a **reinforcement learning agent** (like a chess AI, but for energy) to learn the cheapest and most reliable dispatch strategy.

Three real rural districts were studied — each chosen because they have a different dominant energy resource:

| District | Why Chosen | Dominant Source | Peak Load |
|----------|-----------|----------------|-----------|
| 🌞 **Krishnagiri** | Eastern Ghats inland, highest solar (5.82 kWh/m²/d), groundnut farms | Solar PV (480 kWp) | 320 kW |
| 💨 **Tirunelveli** | Southern coastal plain, strongest wind (7.8 m/s @ 50m), sea breeze | Wind (5×100 kW) | 480 kW |
| 🌿 **Dharmapuri** | Western Ghats margin, richest biomass (91,400 t/yr), maize & tamarind | Biomass (180 kW) | 260 kW |

> **Data source:** Annual GHI and wind means from [NASA POWER API](https://power.larc.nasa.gov). Hourly profiles generated using physics-based models calibrated to these statistics (standard methodology in simulation-based microgrid research).

---

## 📊 Results

### 🔮 Forecasting Accuracy (XGBoost MAPE on test set)

| Target | Krishnagiri | Tirunelveli | Dharmapuri |
|--------|:-----------:|:-----------:|:----------:|
| ☀️ Solar Power | 12.1% | **0.5%** | 2.1% |
| 💨 Wind Power | **3.0%** | 3.9% | 3.1% |
| ⚡ Load Demand | **0.5%** | 0.6% | 0.6% |

### 🤖 PPO Agent vs Rule-Based Controller

| Metric | Krishnagiri | Tirunelveli | Dharmapuri |
|--------|:-----------:|:-----------:|:----------:|
| 💰 Cost Reduction | **43%** | 22% | **68%** |
| 🔴 LOLP Reduction | **45%** | 23% | **72%** |
| ⏱️ SAIDI (PPO) | 2,176 h/yr | 3,337 h/yr | **1,033 h/yr** |

> The PPO agent learns anticipatory charging, smooth biomass load-following, and proactive reliability management — all impossible with fixed rules.

### 💰 Techno-Economic Summary (2024 MNRE rates)

| Site | Gross CAPEX | Net LCOE | NPV | Payback |
|------|:-----------:|:--------:|:---:|:-------:|
| Krishnagiri | ₹7.92 Cr | ₹6.61/kWh | ₹1.61 Cr | 8.0 yr |
| Tirunelveli | ₹11.84 Cr | ₹6.98/kWh | ₹1.73 Cr | 8.6 yr |
| Dharmapuri | ₹5.92 Cr | ₹5.14/kWh | ₹3.33 Cr | 5.9 yr |

> 📌 Reference: Grid extension > 10 km costs ₹7.50/kWh equivalent · Diesel: ₹18–24/kWh

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              District Resource Data (NASA POWER)            │
│     Solar GHI · Wind Speed · Biomass · Load Demand          │
└──────────┬──────────────────────────────────────────────────┘
           │
     ┌─────▼──────────────────────┐
     │   Hybrid Forecasting       │  1-hour-ahead predictions
     │   LSTM + XGBoost + BMA     │  for solar, wind & load
     └─────┬──────────────────────┘
           │ forecasts
     ┌─────▼──────────────────────┐
     │   PPO Reinforcement        │  State: 16-dim (SOC, gen,
     │   Learning Agent           │  load, forecasts, time)
     │   (Actor-Critic Network)   │  Actions: bio + batt (cont.)
     └─────┬──────────────────────┘
           │ dispatch commands
     ┌─────▼──────────────────────┐
     │   Microgrid Simulation     │  Physics model: PV, Wind,
     │   (OpenAI Gymnasium)       │  Biomass gasifier, LFP BESS
     └─────┬──────────────────────┘
           │
     ┌─────▼──────────────────────┐
     │   Techno-Economic          │  LCOE, NPV, Payback,
     │   Analysis                 │  Sensitivity, CO₂ savings
     └────────────────────────────┘
```

---

## 🚀 Quick Start

### Windows (easiest)
```
1. Download or clone this repo
2. Double-click  RUN_DASHBOARD.bat
3. Browser opens at http://localhost:8501  ✓
```

### All Platforms

```bash
# 1 — Clone
git clone https://github.com/YOUR_USERNAME/hybrid-microgrid-ai.git
cd hybrid-microgrid-ai

# 2 — Create virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
# OR: venv\Scripts\activate     # Windows

# 3 — Install
pip install -r requirements.txt

# 4 — Run full pipeline (generates data + economics)
cd microgrid
python run_pipeline.py

# 5 — Launch dashboard
streamlit run dashboard/app.py
# Open: http://localhost:8501
```

---

## 🌐 Deploy to the Web (Free — Streamlit Cloud)

```
1. Push this repo to GitHub (make it public)
2. Go to  https://share.streamlit.io
3. Sign in with GitHub
4. New app:
   - Repository: your-username/hybrid-microgrid-ai
   - Branch:     main
   - Main file:  microgrid/dashboard/app.py
5. Click Deploy → live URL in ~2 minutes 🎉
```

---

## 📁 Project Structure

```
hybrid-microgrid-ai/
│
├── 📂 microgrid/
│   ├── 📂 data/
│   │   └── generator.py          # Physics-based synthetic data
│   ├── 📂 models/
│   │   └── forecaster.py         # LSTM + XGBoost + BMA
│   ├── 📂 ems/
│   │   ├── environment.py        # OpenAI Gym microgrid
│   │   └── ppo_agent.py          # PPO + Rule-Based baseline
│   ├── 📂 economics/
│   │   └── analysis.py           # LCOE, NPV, sensitivity
│   ├── 📂 dashboard/
│   │   └── app.py                # Streamlit dashboard (6 pages)
│   ├── 📂 outputs/               # Pre-computed results
│   └── run_pipeline.py           # Master runner
│
├── 📂 docs/
│   └── paper.tex                 # IEEE LaTeX research paper
│
├── 📂 assets/
│   └── banner.png
│
├── 📂 .github/workflows/
│   └── ci.yml                    # GitHub Actions CI
│
├── 📂 .streamlit/
│   └── config.toml               # Dark theme config
│
├── requirements.txt
├── RUN_DASHBOARD.bat             # Windows one-click launcher
└── README.md
```

---

## 📈 Dashboard Pages

| Page | What You'll See |
|------|----------------|
| 🏠 **Overview** | KPIs, annual energy mix, weekly dispatch sample |
| ☀️ **Resources** | Solar heatmap, wind distribution, biomass availability |
| 🔮 **Forecasting** | MAPE comparison, forecast vs actual plots |
| 🤖 **PPO EMS** | PPO vs RBC results, dispatch simulation, training log |
| 💰 **Economics** | LCOE breakdown, 25-year NPV curve, benchmark comparison |
| 📊 **Comparison** | Cross-district radar chart, summary table |

---

## 🔬 Technical Details

### PPO Reward Function
```python
r(t) = - 0.005 × C_op(t)       # Minimise operating cost (INR)
       - 0.100 × ε(t)           # Penalise CO₂ emissions
       - 2.000 × P_shed(t)      # Never shed load (highest priority)
       + 0.500 × f_RE(t)        # Reward renewable usage
       + 0.100 × (SOC(t) - 0.5) # Keep battery healthy
```

### BMA Forecasting
```python
ŷ(t) = w_L(t) × ŷ_LSTM(t) + w_X(t) × ŷ_XGB(t)

# Weights update daily based on recent accuracy:
w_k ∝ exp(-λ × CumulativeMSE_k),   λ = 0.15
# → Model with lower recent error gets higher weight automatically
```

---

## 📚 References

| # | Paper | Venue |
|---|-------|-------|
| [1] | Hochreiter & Schmidhuber — Long Short-Term Memory | Neural Computation, 1997 |
| [2] | Chen & Guestrin — XGBoost | ACM KDD, 2016 |
| [3] | Schulman et al. — Proximal Policy Optimization | arXiv:1707.06347, 2017 |
| [4] | Mnih et al. — Human-level control via DRL | Nature, 2015 |
| [5] | Ye et al. — Deep RL for electricity markets | IEEE Trans. Smart Grid, 2020 |
| [6] | Kou et al. — Real-time optimal EMS via DRL | Energy, 2022 |
| [7] | Li et al. — Solar-wind-biomass hybrid (China) | Energy, 2020 |
| [8] | Deb & Jain — NSGA-III | IEEE Trans. Evol. Comput., 2014 |

---

## 📡 Data Sources

| Data Used | Source | Link |
|-----------|--------|------|
| Solar GHI annual means | NASA POWER | [power.larc.nasa.gov](https://power.larc.nasa.gov) |
| Wind speed climatology | ERA5 Reanalysis, ECMWF | [cds.climate.copernicus.eu](https://cds.climate.copernicus.eu) |
| Equipment benchmark costs | MNRE India 2024 | [mnre.gov.in](https://mnre.gov.in) |
| Biomass district surveys | TEDA Tamil Nadu | [teda.in](https://www.teda.in) |
| Grid emission factor | CEA India | [cea.nic.in](https://cea.nic.in) |
| MNRE subsidy rates | PM-KUSUM scheme | [pmkusum.mnre.gov.in](https://pmkusum.mnre.gov.in) |

---

## 📄 Research Paper

An IEEE two-column conference paper is included in `docs/paper.tex`.
Compile on [Overleaf](https://overleaf.com) (upload `docs/` folder + `assets/*.png`).

```bibtex
@article{bhat2025microgrid,
  title   = {AI-Driven Energy Management of a Solar-Wind-Biomass Hybrid
             Microgrid for Rural Electrification Using Reinforcement
             Learning and Hybrid Forecasting},
  author  = {Bhat, Dhruvaraj Prakash},
  school  = {SRM Institute of Science and Technology, Ramapuram},
  year    = {2025}
}
```

---

## 👨‍💻 Author

<div align="center">

**Dhruvaraj Prakash Bhat**
Pre-final Year B.Tech — Artificial Intelligence & Machine Learning
SRM Institute of Science and Technology, Ramapuram, Chennai — 600 089

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat-square&logo=linkedin)](https://linkedin.com)
[![Email](https://img.shields.io/badge/Email-dhruvthemiz%40gmail.com-EA4335?style=flat-square&logo=gmail)](mailto:dhruvthemiz@gmail.com)

</div>

---

## 📜 License

This project is licensed under the **MIT License** — free to use, modify, and distribute with attribution.

---

<div align="center">
<sub>Built with ❤️ using Python · PyTorch · XGBoost · Streamlit · Plotly</sub>
</div>
