@echo off
title Microgrid AI Dashboard
color 0A
echo.
echo  =====================================================
echo   AI-Driven Hybrid Microgrid Dashboard
echo   Dhruvaraj Prakash Bhat ^| SRM IST Ramapuram
echo  =====================================================
echo.
cd /d "%~dp0microgrid"
if not exist "venv\Scripts\activate.bat" (
    echo [1/4] Creating virtual environment...
    python -m venv venv
)
echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat
echo [3/4] Installing dependencies...
pip install -q numpy pandas matplotlib scikit-learn xgboost torch gymnasium streamlit plotly scipy joblib tqdm
echo [4/4] Generating data and launching dashboard...
python run_pipeline.py
echo.
echo  Open your browser at: http://localhost:8501
echo.
streamlit run dashboard/app.py --server.port 8501
pause
