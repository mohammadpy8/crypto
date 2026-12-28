@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\activate.bat" (
  echo Run setup.bat first.
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
for %%F in (app.py data\processed\daily.csv data\metadata.json models\classification\test_KNN.joblib models\regression\test_Baseline.joblib results\metrics\test_regression.csv) do (
 if not exist "%%F" (
   echo Missing %%F. Extract the entire project archive.
   pause
   exit /b 1
 )
)
set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=1
echo Visit http://127.0.0.1:8501
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless false
if errorlevel 1 pause
