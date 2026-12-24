@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo Creating a private local Python environment...
  py -3.13 -m venv .venv
  if errorlevel 1 py -3.12 -m venv .venv
  if errorlevel 1 py -3.11 -m venv .venv
  if errorlevel 1 goto setup_failed
)

if not exist ".venv\.qcryptonix-ready" (
  echo Installing Q-CRYPTONIX and its Streamlit/Qiskit dependencies...
  ".venv\Scripts\python.exe" -m pip install --upgrade pip
  if errorlevel 1 goto setup_failed
  ".venv\Scripts\python.exe" -m pip install -e ".[dashboard]"
  if errorlevel 1 goto setup_failed
  echo ready>.venv\.qcryptonix-ready
)

echo Opening Q-CRYPTONIX on this computer only...
".venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1
goto done

:setup_failed
echo.
echo Setup did not complete. Check your internet connection and Python 3.11, 3.12, or 3.13 installation, then run this file again.
pause
:done
endlocal
